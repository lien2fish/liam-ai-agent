#!/usr/bin/env python3
"""整集配音驗收：每句丟回 Whisper large-v3，查發音和數字。

    python3 finance_shorts/check_vo.py uk-01            # 全部
    python3 finance_shorts/check_vo.py uk-01 3 17 40    # 只驗這幾句（1 起算）

為什麼不直接用 check_say.py：
  1. 一次一句、每次重載模型，整集 80 句太慢
  2. check_say 把「數字對不上」歸成可忽略（Whisper 常把中文數字轉成阿拉伯數字），
     等於數字從來沒被驗過。這裡把原文的每個數字換算後，逐一確認聽寫結果裡有出現

發音判斷沿用 check_say 的拼音比對（同音異字不算錯），但聲調要一樣（12-21 起）。
比對對象是 say（實際唸的字），不是字幕。
有錯回傳 exit 1。
"""

import json, os, re, subprocess, sys, tempfile
from difflib import SequenceMatcher
from pathlib import Path

VENV = os.path.expanduser("~/聲音素材/tts/.venv/bin/python")
if os.path.exists(VENV) and sys.executable != VENV:
    os.execv(VENV, [VENV, os.path.abspath(__file__)] + sys.argv[1:])

ROOT = Path(__file__).resolve().parent
PUNCT = "，。、！？；：「」『』（）·　 ,.!?;:\n\t～—–-／/"
CN = {
    "零": 0,
    "〇": 0,
    "一": 1,
    "二": 2,
    "兩": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}
# 12-21 tw-08 實測：主計總處被寫成「主計總署」8 次
WHISPER_HABIT = {"主計總署": "主計總處"}
UNIT = {"十": 10, "百": 100, "千": 1000, "萬": 10000, "億": 100000000}


def cn_int(s):
    total, section, cur = 0, 0, 0
    for ch in s:
        if ch in CN:
            cur = CN[ch]
        elif ch in ("萬", "億"):
            total += (section + cur) * UNIT[ch]
            section = cur = 0
        else:
            section += (cur or 1) * UNIT[ch]
            cur = 0
    return total + section + cur


def numbers(text):
    """原文或聽寫裡的數字，統一成字串集合（去千分位、中文數字換算、年份逐字唸也認得）。"""
    out = set()
    # 「245 億」「37.5 萬」只核對前面的數字，萬／億當分隔，不乘進去
    t = text.replace(",", "").replace("萬", " ").replace("億", " ")
    for n in re.findall(r"\d+(?:\.\d+)?", t):
        out.add(n.rstrip("0").rstrip(".") if "." in n else n)
    for m in re.finditer(
        r"[零〇一二兩三四五六七八九十百千萬億]+(?:點[零〇一二三四五六七八九]+)?", t
    ):
        w = m.group()
        if w in ("一",):
            continue
        whole, _, frac = w.partition("點")
        if whole and all(c in CN for c in whole) and len(whole) >= 3:  # 二零二六 → 2026
            out.add("".join(str(CN[c]) for c in whole))
        try:
            v = str(cn_int(whole)) if whole else "0"
        except KeyError:
            continue
        out.add(v + ("." + "".join(str(CN[c]) for c in frac) if frac else ""))
    return out


D = "零一二三四五六七八九"


def cn_variants(n):
    """原文數字的國字唸法（含「兩百」「二零二六」這類寫法），用來在沒有標點的聽寫裡直接找。"""
    whole, _, frac = n.partition(".")
    out = set()

    def read(x):
        x = int(x)
        if x == 0:
            return ["零"]
        parts, zero = [], False
        for unit, name in ((1000, "千"), (100, "百"), (10, "十"), (1, "")):
            d, x = divmod(x, unit)
            if d:
                if zero:
                    parts.append("零")
                parts.append(D[d] + name)
                zero = False
            elif parts:
                zero = True
        s = "".join(parts)
        if s.startswith("一十"):
            s = s[1:]
        return [s, s.replace("二千", "兩千").replace("二百", "兩百")]

    if int(whole) < 10000:
        out.update(read(whole))
    if len(whole) == 4:
        out.add("".join(D[int(c)] for c in whole))
    if frac:
        out = {w + "點" + "".join(D[int(c)] for c in frac) for w in out}
    return out


def trailing_noise(wav, mlx_whisper):
    """最後一個字唸完後多出來的聲音秒數（-40dB 以上才算聲音）"""
    r = mlx_whisper.transcribe(
        str(wav),
        path_or_hf_repo="mlx-community/whisper-large-v3-mlx",
        language="zh",
        condition_on_previous_text=False,
        word_timestamps=True,
    )
    words = [w for s in r["segments"] for w in s.get("words", [])]
    end = words[-1]["end"] if words else 0
    dur = float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(wav),
            ]
        )
    )
    log = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(wav),
            "-af",
            "silencedetect=n=-40dB:d=0.12",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    ).stderr
    marks = [
        (k, float(v)) for k, v in re.findall(r"silence_(start|end): ([\d.]+)", log)
    ]
    sound, late, t, quiet = 0.0, 0.0, 0.0, False
    # 靜音一路到檔尾時 ffmpeg 不會印 silence_end，這時不用補檔尾
    closing = [] if marks and marks[-1][0] == "start" else [("start", dur)]
    for k, v in marks + closing:
        if k == "start":
            seen_gap = quiet
            if seen_gap:
                sound += max(0.0, v - max(t, end + 0.5))
            # 雜音緊接在最後一個字後面、中間沒停頓的（us-03 第 79 句）：Whisper 的字尾時間最多早約 0.5 秒，超過 1 秒還有聲音就算
            late += max(0.0, v - max(t, end + 1.0))
            t = v
        else:
            quiet = quiet or (v - t >= 0.3 and v > end)
            t = v
    return max(sound, late)


def spots(line, raw):
    """逐字比對 say 和聽寫，回傳 (problems, warns, 標到的 say 位置)。Whisper 和 vo_jury 的兩個模型共用。"""
    from vo_lint import toned as _toned  # 繁轉簡＋財經破音字補表，兩支共用

    py = lambda s: "".join(c for c in "".join(_toned(s)) if not c.isdigit())
    # 整句一起轉拼音（破音字要靠前後文判斷），再逐字對位；輕聲不比
    toned = lambda s: [p for c, p in zip(s, _toned(s)) if c not in PUNCT]
    clean = lambda s: "".join(c for c in s if c not in PUNCT)
    problems, warns, at = [], [], []

    def flag(a, b, msg):
        problems.append(msg)
        at.append((a, b))

    heard = clean(raw)
    # 跟實際餵給 TTS 的 say 比，不是跟字幕比：say 常改寫字幕（12-21 tw-09 88 句有 84 句不同），
    # 拿字幕比會一直誤報，真的唸錯反而被淹掉。替代表（線場、夜霧…）是 say.py 之後才套，同音不影響比對
    ref = clean(line.get("say", line["text"]))
    # Whisper 習慣把日期寫成「日」，唸的是「號」不算錯
    # 只換日期裡的「日」：日圓聽成號圓不能放行（Codex 12-21 審查）
    date = lambda x: re.sub(r"(?<=[0-9零〇一二兩三四五六七八九十])日", "號", x)
    heard_cmp, ref = date(heard), date(ref)
    # Whisper 自己的習慣寫法（不存在的機關名），不是唸錯
    for a, b in WHISPER_HABIT.items():
        heard_cmp = heard_cmp.replace(a, b)
    tr = toned(line.get("say", line["text"]))
    th = toned(raw)
    sm = SequenceMatcher(None, ref, heard_cmp, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        s_, g_ = ref[i1:i2], heard_cmp[j1:j2]
        # say 寫國字數字、Whisper 寫阿拉伯數字（代一千↔貸1000），數字上面已逐一比對，這裡比字時拿掉
        if tag == "replace":
            s_ = re.sub(r"百分之|[零〇一二兩三四五六七八九十百千萬億點]", "", s_)
            g_ = re.sub(r"[0-9.%,]", "", g_)
            if not s_ and not g_:
                continue
        # 拿掉數字後字的位置會跑掉，聲調比對要逐字對位，只在沒拿掉東西時做
        aligned = s_ == ref[i1:i2] and g_ == heard_cmp[j1:j2]
        if tag == "insert" and sum("一" <= c <= "鿿" for c in g_) >= 4:
            flag(i1, i2, f"多出原文沒有的聲音「{g_[:20]}」")
            continue
        if tag == "equal" or not any("一" <= c <= "鿿" for c in s_):
            continue
        if not g_ or not any("一" <= c <= "鿿" for c in g_):
            # 以前直接略過；漏唸是真的瑕疵，但 Whisper 也常自己漏字，先列 ⚠️ 給人抽聽
            # 國字數字被寫成阿拉伯數字不算，數字由上面另外逐一比對
            rest = re.sub(r"[零〇一二兩三四五六七八九十百千萬億點]", "", s_)
            if sum("一" <= c <= "鿿" for c in rest) >= 2:
                warns.append(f"「{s_}」沒聽到（漏唸或 Whisper 漏寫）")
            continue
        if len(s_) >= 4 and len(g_) <= len(s_) // 2:
            warns.append(f"「{s_}」只聽到「{g_}」")
            continue
        ps, pg = py(s_), py(g_)
        if aligned and len(tr) == len(ref) and len(th) == len(heard_cmp):
            # 用整句算出的拼音（有前後文），單字拿出來算會把「銀航→銀行」的行判成 xing
            ps = "".join(x.rstrip("012345") for x in tr[i1:i2])
            pg = "".join(x.rstrip("012345") for x in th[j1:j2])
        if ps == pg and len(s_) == len(g_) and aligned:
            if len(tr) != len(ref) or len(th) != len(heard_cmp):
                continue
            # 拼音一樣但聲調不同＝多半是破音字或聲調唸錯（實施→試施），以前拿掉聲調比，全部漏掉
            off = [
                (s_[k], tr[i1 + k], th[j1 + k])
                for k in range(len(s_))
                if tr[i1 + k][-1:].isdigit()
                and th[j1 + k][-1:].isdigit()
                and tr[i1 + k] != th[j1 + k]
                # 三聲連讀：三聲字後面接三聲，本來就唸成二聲（只有→直有），不算錯
                and not (
                    tr[i1 + k][-1] == "3"
                    and th[j1 + k][-1] == "2"
                    and i1 + k + 1 < len(tr)
                    and tr[i1 + k + 1][-1:] == "3"
                )
            ]
            if off:
                flag(
                    i1,
                    i2,
                    f"「{s_}」聽成「{g_}」聲調不同（"
                    + "、".join(f"{c} {a}→{b}" for c, a, b in off)
                    + "）",
                )
            continue
        if len(s_) <= 2:
            # 一兩個字的差異不用相似度放行（漲→場 0.80 會被吞掉）；只容許台灣口音的平翹舌、前後鼻音（聲→申、薪→興）
            flat = lambda x: re.sub(r"([zcs])h", r"\1", x).replace("ng", "n")
            if flat(ps) == flat(pg):
                continue
        elif ps == pg or SequenceMatcher(None, ps, pg).ratio() >= 0.78:
            continue
        flag(i1, i2, f"「{s_}」聽成「{g_}」")

    return problems, warns, at


ASR2 = os.path.expanduser("~/聲音素材/asr2/.venv/bin/python")


def jury_check(eid, only, ep, flagged):
    """Whisper 會把唸錯的字照語意寫回正確的字。再請 Paraformer、Breeze 各聽一次，
    兩個都聽到別的音、Whisper 卻沒報的位置，列 ⚠️ 並剪成試聽檔給人聽。
    12-21 實測 tw-08／09：這種位置 10 處有 4 處真的唸錯（稅、類似、跟著、抵稅），Whisper 全漏；
    另外 6 處是誤報，所以只列抽聽、不擋關。單一模型的意見不採（Paraformer 不認得青安、保險）。"""
    import opencc

    r = subprocess.run(
        ["taskpolicy", "-b", ASR2, str(ROOT / "vo_jury.py"), eid, *only],
        capture_output=True,
        text=True,
    )
    if r.returncode:
        print(
            f"\n⚠️ 第二聽寫沒跑成（{r.stderr.strip().splitlines()[-1:]}），只有 Whisper 的結果"
        )
        return
    # 整集一起列：fix_vo 每輪只重驗重抽的句子，清單要包含之前驗過、音檔沒變的句子
    adir = ROOT / eid / "audio"
    stamp = lambda i: (lambda st: f"{st.st_mtime_ns}-{st.st_size}")(
        (adir / f"l{i}.mp3").stat()
    )
    wf = adir / "_whisper_at.json"
    wat = json.loads(wf.read_text()) if wf.exists() else {}
    for i, at in flagged.items():
        wat[str(i)] = {"stamp": stamp(i), "at": at}
    wf.write_text(json.dumps(wat, ensure_ascii=False))
    heard = json.loads((adir / "_jury.json").read_text())
    s2t = opencc.OpenCC("s2tw")
    hit = lambda x, ys: any(x[0] <= d and c <= x[1] for c, d in ys)
    clean = lambda s: "".join(c for c in s if c not in PUNCT)
    found = []
    for k, v in sorted(heard.items(), key=lambda kv: int(kv[0])):
        i = int(k)
        if i > len(ep["lines"]) or not (adir / f"l{i}.mp3").exists():
            continue
        if v["stamp"] != stamp(i) or wat.get(k, {}).get("stamp") != stamp(i):
            continue
        line = ep["lines"][i - 1]
        at_p = spots(line, s2t.convert(v["paraformer"]))[2]
        at_b = spots(line, s2t.convert(v["breeze"]))[2]
        ref = clean(line.get("say", line["text"]))
        for a, b in at_p:
            if hit((a, b), at_b) and not hit((a, b), wat[k]["at"]):
                w = ref[a:b]
                if not any(f[0] == i and f[1] == w for f in found):
                    found.append((i, w, v["paraformer"], v["breeze"]))
    if not found:
        print("\n✅ 另外兩個聽寫模型沒有共同疑點")
        return
    print(f"\n⚠️ 另外兩個模型都聽到別的音、Whisper 沒報（約四成是真錯，請抽聽）：")
    tmp = Path(tempfile.mkdtemp())
    ff = lambda *a: subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", *a], check=True
    )
    # 先各自轉成 wav 再接：直接接 mp3 會因時間戳不連續狂印 dts 警告
    ff(
        "-f",
        "lavfi",
        "-i",
        "sine=f=880:d=0.25",
        "-af",
        "volume=0.3,apad=pad_dur=0.6",
        "-ar",
        "24000",
        "-ac",
        "1",
        str(tmp / "beep.wav"),
    )
    parts, notes = [], []
    for n, (i, w, p, b) in enumerate(found, 1):
        line = ep["lines"][i - 1]
        print(f"   {n:>2}. 第{i:>2}句「{w}」｜{line.get('say', line['text'])[:40]}")
        notes.append(f"{n}. 第{i}句 注意「{w}」：{line.get('say', line['text'])}")
        ff(
            "-i",
            str(adir / f"l{i}.mp3"),
            "-ar",
            "24000",
            "-ac",
            "1",
            str(tmp / f"{n}.wav"),
        )
        parts += [f"file '{tmp / 'beep.wav'}'", f"file '{tmp / f'{n}.wav'}'"]
    lst = tmp / "list.txt"
    lst.write_text("\n".join(parts) + "\n")
    out = adir / "_抽聽.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(lst),
            "-ar",
            "24000",
            "-ac",
            "1",
            "-c:a",
            "libmp3lame",
            "-q:a",
            "3",
            str(out),
        ],
        check=True,
    )
    (adir / "_抽聽_對照表.txt").write_text(
        "每句前有一聲嗶，聽「注意」那個詞有沒有唸成別的字。唸錯的用 vo_lint.py miss 記下來。\n\n"
        + "\n".join(notes)
        + "\n"
    )
    print(f"   試聽檔：{out}\n   對照表：{adir / '_抽聽_對照表.txt'}")


def main():
    eid, *only = [a for a in sys.argv[1:] if a != "--no-jury"]
    ep = json.loads((ROOT / "scripts.json").read_text())["episodes"][eid]
    import mlx_whisper
    from pypinyin import lazy_pinyin, Style

    clean = lambda s: "".join(c for c in s if c not in PUNCT)
    bad = 0
    flagged = {}
    for i, line in enumerate(ep["lines"], 1):
        if only and str(i) not in only:
            continue
        wav = ROOT / eid / "audio" / f"l{i}.mp3"

        def listen():
            r = mlx_whisper.transcribe(
                str(wav),
                path_or_hf_repo="mlx-community/whisper-large-v3-mlx",
                language="zh",
                condition_on_previous_text=False,
                # 用阿拉伯數字寫時 Whisper 常把小數點吞掉（3.1%→31%），用國字提示才看得出有沒有唸「點」
                initial_prompt="以下是繁體中文旁白，數字用國字寫，例如百分之三點一、一百六十九點五、三十七點五萬。",
            )
            return "".join(s["text"] for s in r["segments"])

        # 數字要用保留標點的原文抓：拿掉標點後「百分之四，一年」會黏成「四一」被當成一個數
        raw = listen()
        heard = clean(raw)
        problems, warns = [], []

        want = numbers(line["text"]) - {"1"}
        miss = sorted(
            n
            for n in want
            if n not in numbers(raw) and not any(v in raw for v in cn_variants(n))
        )
        # 只差小數點的，多半是 Whisper 寫法不穩定（同一段音檔時有時無），重聽兩次再判
        for _ in range(2):
            if not any("." in n and n.replace(".", "") in numbers(raw) for n in miss):
                break
            again = listen()
            miss = [n for n in miss if n not in numbers(again)]
        dotted = [n for n in miss if "." in n and n.replace(".", "") in numbers(raw)]
        if dotted:
            warns.append(f"小數點待確認 {dotted}（三次聽寫都沒寫出小數點）")
        if [n for n in miss if n not in dotted]:
            problems.append(f"數字沒聽到 {[n for n in miss if n not in dotted]}")

        # 12-11 tw-08 第 12、100 句：克隆配音唸完後多生成 1.5～4 秒雜音，Whisper 不是聽不到、
        # 就是被下面的比對當成「多出來的字」略過，整句過關。改看最後一個字唸完後，隔一段靜音又出現的聲音
        tail = trailing_noise(wav, mlx_whisper)
        if tail >= 0.4:
            problems.append(f"唸完後還有 {tail:.1f} 秒聲音，可能是多生成的雜音")

        p2, w2, at = spots(line, raw)
        problems += p2
        warns += w2
        flagged[i] = at
        mark = "🔴" if problems else ("⚠️" if warns else "✅")
        bad += bool(problems)
        print(f"{mark} 第{i:>2}句 {line['text'][:28]}")
        for p in problems + warns:
            print(f"      {p}　｜聽到：{heard[:60]}")
    if "--no-jury" not in sys.argv and os.path.exists(ASR2):
        jury_check(eid, only, ep, flagged)
    print(f"\n{'全部通過' if not bad else f'{bad} 句有問題'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

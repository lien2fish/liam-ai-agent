#!/usr/bin/env python3
"""配音前掃稿：把稿子裡容易唸錯的地方先挑出來，單獨試唸、回聽，錯了在配音前就改 say。

    python3 finance_shorts/vo_lint.py tw-09            # 只列出要試唸的詞
    python3 finance_shorts/vo_lint.py tw-09 --test     # 逐句試唸＋回聽（克隆配音，要跑 taskpolicy -b）
    python3 finance_shorts/vo_lint.py miss 實施 試施 tw-09   # 記一筆漏掉的錯音（你或觀眾聽出來的）

挑什麼（2026-12-21 Lien 同意 B、E）：
  1. 破音字（銀行／行為、成長／長期、還款／還是…）：克隆配音最常錯在這裡，而 check_vo 以前不比聲調，全部漏掉
  2. 錯音紀錄.json 裡記過的詞：曾經漏到成品的，每一集都重測，不會錯第二次
  3. 發音替代表的「待驗證」詞（擬、給、能、變…）
試唸通過的破音字用法記進 發音已驗證.json，下一集遇到同樣用法就跳過，所以會越跑越快。
錯音紀錄的詞不進快取，每次都測。有錯回傳 exit 1。
"""

import datetime, json, os, re, subprocess, sys, tempfile
from difflib import SequenceMatcher
from pathlib import Path

VENV = os.path.expanduser("~/聲音素材/tts/.venv/bin/python")
if os.path.exists(VENV) and sys.executable != VENV:
    os.execv(VENV, [VENV, os.path.abspath(__file__)] + sys.argv[1:])

import opencc
from pypinyin import lazy_pinyin, load_phrases_dict, Style

# pypinyin 的詞庫是簡體，繁體直接丟進去破音字常判錯（銀行還款→hai2），先轉簡體；
# 轉了還判錯的財經常用詞補在這裡（12-21 實測）。check_vo.py 也用這個 toned()
T2S = opencc.OpenCC("t2s")
_huan = "款本钱贷债清"
load_phrases_dict(
    {
        "还" + c: [["huán"], [p]]
        for c, p in zip(_huan, ["kuǎn", "běn", "qián", "dài", "zhài", "qīng"])
    }
)
load_phrases_dict(
    {
        w + "还": [[a], ["huán"]]
        for w, a in [("偿", "cháng"), ("归", "guī"), ("退", "tuì"), ("返", "fǎn")]
    }
)
for z in "着著":
    load_phrases_dict(
        {
            w + z: [[a], ["zhe"]]
            for w, a in [
                ("随", "suí"),
                ("接", "jiē"),
                ("跟", "gēn"),
                ("有", "yǒu"),
                ("靠", "kào"),
                ("沿", "yán"),
                ("凭", "píng"),
                ("看", "kàn"),
                ("味", "wèi"),
            ]
        }
    )

ROOT = Path(__file__).resolve().parent
TTS = Path.home() / "聲音素材/tts"
VERIFIED = TTS / "發音已驗證.json"
MISSES = TTS / "錯音紀錄.json"
FIXTABLE = TTS / "發音替代表.json"
SPLIT = r"[，。、！？；：「」『』（）,.!?;:\s～—–\-－／/]+"
# 財經稿常見、讀音會跟著詞改變的字。為、了、的、得、和、一、不太常見又很少唸錯，不列
HET = set(
    "行長重率差還調降便量供處應數藏轉參著興少漲曾擔強折傳空載薄背盛散省劃朝稱創卡"
)


def toned(s):
    t = T2S.convert(s)
    if len(t) != len(s):
        t = s
    return lazy_pinyin(t, style=Style.TONE3, errors=lambda x: list(x))


def bare(p):
    return p.rstrip("012345")


def load(p):
    return json.loads(p.read_text()) if p.exists() else {}


def items(eid):
    ep = json.loads((ROOT / "scripts.json").read_text())["episodes"][eid]
    done, misses = load(VERIFIED), load(MISSES)
    pending = load(FIXTABLE).get("_待驗證", {})
    # 待驗證的單字（能、給）到處都是，列進來會淹掉真正要測的；單字錯音靠 check_vo 抓
    known = [w for w in misses if not w.startswith("_")] + [
        w for w in pending if not w.startswith("_") and len(w) >= 2
    ]
    out = []
    for i, line in enumerate(ep["lines"], 1):
        for clause in re.split(SPLIT, line.get("say", line["text"])):
            if not clause:
                continue
            tp = toned(clause)
            if len(tp) != len(clause):
                continue
            for k, c in enumerate(clause):
                if c not in HET:
                    continue
                word = clause[max(0, k - 1) : k + 2]
                key = f"{c}|{word}|{tp[k]}"
                if key in done:
                    continue
                out.append(
                    dict(
                        line=i,
                        clause=clause,
                        char=c,
                        pos=k,
                        word=word,
                        read=tp[k],
                        key=key,
                        cache=True,
                    )
                )
            for w in known:
                for m in re.finditer(re.escape(w), clause):
                    for k in range(m.start(), m.end()):
                        out.append(
                            dict(
                                line=i,
                                clause=clause,
                                char=clause[k],
                                pos=k,
                                word=w,
                                read=tp[k],
                                key=f"錯音|{w}|{k - m.start()}",
                                cache=False,
                            )
                        )
    # 同一個用法只測一次，挑最短的短句（上下文越少，Whisper 越難靠語意猜回正確的字）
    best = {}
    for it in out:
        if it["key"] not in best or len(it["clause"]) < len(best[it["key"]]["clause"]):
            best[it["key"]] = it
    return list(best.values())


def heard_ok(it, raw):
    """把試唸的短句和聽寫逐字對齊（跟 check_vo 同一套），看目標字被聽成什麼。
    True＝聽寫寫回同一個字，或同音同調的字；False＝同音不同調（破音字／聲調唸錯）；
    None＝聽成別的音或漏掉，一樣算沒過。
    聽寫寫回同一個字＝Whisper 認為唸對（它會靠語意猜回原字，這是本方法的極限）。"""
    clause, k = it["clause"], it["pos"]
    heard = "".join(c for c in raw if not re.match(SPLIT, c))
    hp = toned(heard)
    if len(hp) != len(heard):
        return None, heard
    for tag, i1, i2, j1, j2 in SequenceMatcher(
        None, clause, heard, autojunk=False
    ).get_opcodes():
        if not i1 <= k < i2:
            continue
        if tag == "equal":
            return True, heard
        if tag != "replace" or i2 - i1 != j2 - j1:
            return None, heard
        got, want = hp[j1 + k - i1], it["read"]
        if bare(got) != bare(want):
            return None, heard
        return (not want[-1:].isdigit()) or got == want, heard
    return None, heard


def test(eid):
    todo = items(eid)
    if not todo:
        print("沒有要試唸的詞")
        return 0
    import mlx_whisper

    done = load(VERIFIED)
    clauses = list(dict.fromkeys(it["clause"] for it in todo))
    print(f"試唸 {len(clauses)} 個短句（{len(todo)} 處）", flush=True)
    bad = 0
    with tempfile.TemporaryDirectory() as td:
        for clause in clauses:
            subprocess.run(
                ["python3", str(TTS / "say.py"), clause, "-o", f"{td}/x"],
                check=True,
                capture_output=True,
            )
            raw = "".join(
                s["text"]
                for s in mlx_whisper.transcribe(
                    f"{td}/x_000.wav",
                    path_or_hf_repo="mlx-community/whisper-large-v3-mlx",
                    language="zh",
                    condition_on_previous_text=False,
                    initial_prompt="以下是繁體中文旁白。",
                )["segments"]
            )
            for it in (t for t in todo if t["clause"] == clause):
                ok, heard = heard_ok(it, raw)
                if ok:
                    if it["cache"]:
                        done[it["key"]] = {
                            "句": clause,
                            "集": eid,
                            "日": str(datetime.date.today()),
                        }
                    continue
                bad += 1
                why = "聲調不對" if ok is False else "沒聽到這個詞"
                print(
                    f"🔴 第{it['line']:>2}句「{it['word']}」的「{it['char']}」應唸 {it['read']}，{why}　｜試唸：{clause}　聽到：{heard}",
                    flush=True,
                )
    VERIFIED.write_text(json.dumps(done, ensure_ascii=False, indent=1) + "\n")
    print(
        f"\n{'全部通過' if not bad else f'{bad} 處要改 say（換同音字或改寫），改完再跑一次'}"
    )
    return 1 if bad else 0


def miss(word, heard_as, eid):
    m = load(MISSES)
    m.setdefault(
        "_說明",
        "漏到成品或審查才抓到的錯音。vo_lint.py 每一集都會重測這些詞，不進快取。",
    )
    m[word] = {
        "聽成": heard_as,
        "集": eid,
        "日": str(datetime.date.today()),
        "解法": "",
    }
    MISSES.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n")
    print(
        f"已記：{word}（聽成 {heard_as}，{eid}）。找到替代字後寫進 發音替代表.json，並在這裡填「解法」"
    )


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "miss":
        sys.exit(miss(*a[1:4]))
    if "--test" in a:
        sys.exit(test(a[0]))
    found = items(a[0])
    for it in found:
        print(
            f"第{it['line']:>2}句「{it['word']}」{it['char']} {it['read']}　｜{it['clause']}"
        )
    print(
        f"\n{len(found)} 處、{len(set(i['clause'] for i in found))} 個短句要試唸（加 --test 實際跑）"
    )

#!/usr/bin/env python3
"""連老闆「海鮮冷知識」Short 自動開工：本機排程啟動 Claude Code 照 RUNBOOK_SEAFOOD.md 做一支。

    python3 hyperframes_trial/auto_seafood.py install     # 裝排程（週一、週五 00:50）並立刻自我測試
    python3 hyperframes_trial/auto_seafood.py uninstall   # 停掉排程
    python3 hyperframes_trial/auto_seafood.py status      # 排程狀態、試跑進度、最近紀錄
    python3 hyperframes_trial/auto_seafood.py run         # 排程實際呼叫的入口（會真的做片並排程上片）

2026-12-17 Lien 定：每週 2 支、自動排程＋LINE 通知回「停」撤、題目從核准題庫挑、YT＋IG＋FB。
排程、用量等待、電池檢查沿用金錢怪物的 finance_shorts/auto_shorts.py。
"""
import datetime, json, os, plistlib, re, shutil, subprocess, sys, time
from pathlib import Path

HF = Path(__file__).resolve().parent
REPO = HF.parent
sys.path.insert(0, str(REPO / "finance_shorts"))
import auto_shorts as A  # noqa: E402

LABEL = "com.lien.seafood.shorts"
PLIST = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
STATE = Path.home() / "Library/Logs/seafood_shorts"
APP = Path.home() / "Applications/SeafoodShorts.app"
SLOTS = [(1, 0, 50), (5, 0, 50)]  # 週一、週五；金錢怪物是週日／二／四 00:20，錯開
TRIAL_LIMIT = 6  # 試跑支數，做滿就停下來等 Lien 看成果
TIMEOUT = 3 * 3600
MONEY_LOCK = Path.home() / "Library/Logs/moneymonster/lock"
MONEY_WAIT = 5 * 3600

PROMPT = (
    "你現在是本機排程啟動的無人值守工作，沒有人在電腦前，不要提問。"
    "照 hyperframes_trial/RUNBOOK_SEAFOOD.md 做一支連老闆「海鮮冷知識」Short，做到排程上片與收尾為止；"
    "做不成就照該檔「收工回報」處理。最後一行一定要輸出 AUTO_SEAFOOD_RESULT。"
)
SELFTEST_PROMPT = (
    "這是排程的自我測試，不要做任何更動、不要上傳。"
    "讀 hyperframes_trial/RUNBOOK_SEAFOOD.md 與 hyperframes_trial/題庫.md，"
    "跑 `python3 hyperframes_trial/seafood_tools.py slot` 與 `ffprobe -version`，"
    "然後只輸出一行：AUTO_SEAFOOD_SELFTEST: ok 下一題＝<題庫第一個 ✅ 的題目，沒有就寫「無核准題目」> 下一個可發＝<日期>"
)
ALLOWED = [
    "Read",
    "Edit",
    "Write",
    "Glob",
    "Grep",
    "Skill",
    "WebSearch",
    "WebFetch",
    "Bash(python3 *)",
    "Bash(taskpolicy -b python3 *)",
    "Bash(taskpolicy -b bash hyperframes_trial/*/gen_vo.sh*)",
    "Bash(taskpolicy -b ffmpeg *)",
    "Bash(ffprobe *)",
    "Bash(ffmpeg *)",
    "Bash(env -u NODE_OPTIONS npx --yes hyperframes@0.8.30 check *)",
    "Bash(env -u NODE_OPTIONS codex exec -s read-only *)",
    "Bash(~/bin/gh workflow run line_notify.yml *)",
    f"Bash({Path.home()}/bin/gh workflow run line_notify.yml *)",
    "Bash(git status*)",
    "Bash(git diff*)",
    "Bash(git log*)",
    "Bash(git add hyperframes_trial/*)",
    "Bash(git commit *)",
    "Bash(git push origin main)",
    "Bash(git pull --rebase --autostash origin main)",
    "Bash(grep *)",
    "Bash(ls *)",
    "Bash(mkdir *)",
    "Bash(cp *)",
    "Bash(mv hyperframes_trial/*)",
    "Bash(trash hyperframes_trial/*)",
]
RESULT = re.compile(r"^AUTO_SEAFOOD_RESULT: (.+)$", re.M)


def log(msg):
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "auto_seafood.log", "a") as f:
        f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")
    print(msg)


def done_count():
    f = STATE / "done.txt"
    return len(f.read_text().splitlines()) if f.exists() else 0


def claude(prompt, timeout):
    cmd = [
        "caffeinate",
        "-i",
        "claude",
        "--model",
        A.MODEL,
        "-p",
        prompt,
        "--permission-mode",
        "acceptEdits",
        "--allowedTools",
        *ALLOWED,
    ]
    return A.spawn(cmd, timeout)


def alive(lock):
    if not lock.exists():
        return False
    pid = lock.read_text().strip()
    return (
        pid.isdigit()
        and subprocess.run(["kill", "-0", pid], capture_output=True).returncode == 0
    )


def run():
    STATE.mkdir(parents=True, exist_ok=True)
    if (STATE / "selftest").exists():
        (STATE / "selftest").unlink()
        out, timed_out = claude(SELFTEST_PROMPT, 600)
        ok = "AUTO_SEAFOOD_SELFTEST: ok" in out and not timed_out
        (STATE / "selftest_result.txt").write_text(
            ("OK\n" if ok else "FAIL\n") + out[-3000:]
        )
        log(f"自我測試 {'通過' if ok else '失敗'}")
        return

    if done_count() >= TRIAL_LIMIT:
        if not (STATE / "trial_notified").exists():
            (STATE / "trial_notified").touch()
            A.line(
                f"📋 海鮮冷知識自動產片試跑 {TRIAL_LIMIT} 支做完了，排程已自動暫停。要不要繼續，等你開對話決定。"
            )
        log("試跑支數已滿，不開工")
        return

    lock = STATE / "lock"
    if lock.exists() and not alive(lock):
        lock.unlink()
        log("上一輪中途消失（鎖檔留著、程序已不在），這輪照常開工")
        A.line("⚠️ 海鮮冷知識上一輪中途消失、沒有做完，這輪接著做。")
    if alive(lock):
        log("上一輪還在跑，這輪跳過")
        return
    waited = 0
    while alive(MONEY_LOCK) and waited < MONEY_WAIT:  # 12-21 撞期被跳過：改成等金錢怪物做完再開工
        if waited == 0:
            log(f"金錢怪物 Short 正在做，最多等 {MONEY_WAIT // 3600} 小時")
        subprocess.run(["caffeinate", "-i", "sleep", "300"])
        waited += 300
    for why, busy in [
        (f"金錢怪物 Short 等了 {MONEY_WAIT // 3600} 小時還沒做完", alive(MONEY_LOCK)),
        (
            "電腦正在渲染別的影片",
            bool(
                subprocess.run(
                    ["pgrep", "-f", "hf_render|hyperframes"], capture_output=True
                ).stdout
            ),
        ),
        (f"沒接電源而且電量低於 {A.MIN_BATTERY}%", A.on_low_battery()),
    ]:
        if busy:
            log(f"{why}，這輪跳過")
            A.line(f"⏭️ 海鮮冷知識這輪沒開工：{why}。")
            return

    lock.write_text(str(os.getpid()))
    try:
        log("開工")
        for _ in range(2):
            w = A.h5_wait()
            if not w:
                break
            log(f"5 小時額度已用 {w[1]:.0f}%，先等 {w[0] // 60} 分鐘重置再開工")
            subprocess.run(["caffeinate", "-i", "sleep", str(w[0])])
            lock.touch()
        for attempt in range(A.MAX_LIMIT_RETRIES + 1):
            out, timed_out = claude(PROMPT, TIMEOUT)
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
            (STATE / f"run_{stamp}.txt").write_text(out)
            if RESULT.search(out) or "hit your" not in out:
                break
            wait = A.limit_wait(out)
            if not wait or wait > A.MAX_LIMIT_WAIT or attempt == A.MAX_LIMIT_RETRIES:
                log("撞到 Claude 用量上限，等不到恢復，這輪停在這裡")
                A.line(
                    "⏸️ 海鮮冷知識撞到 Claude 用量上限、這輪等不到恢復，下一輪會接著做。"
                )
                return
            log(f"撞到用量上限，{wait // 60} 分鐘後接著做")
            subprocess.run(["caffeinate", "-i", "sleep", str(wait)])
            lock.touch()
        result = RESULT.findall(out)
        if result and result[-1].startswith("ok"):
            with open(STATE / "done.txt", "a") as f:
                f.write(f"{stamp} {result[-1]}\n")
            log(f"完成：{result[-1]}（試跑第 {done_count()}／{TRIAL_LIMIT} 支）")
        elif result:
            log(f"沒做成：{result[-1]}")
        else:
            why = "超過 3 小時被中止" if timed_out else "中途結束、沒有回報結果"
            log(f"異常：{why}")
            A.line(
                f"🔴 海鮮冷知識自動產片異常：{why}。紀錄在 ~/Library/Logs/seafood_shorts/"
            )
    finally:
        if lock.exists() and lock.read_text().strip() == str(os.getpid()):
            lock.unlink()


def install():
    STATE.mkdir(parents=True, exist_ok=True)
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    APP.parent.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(APP, ignore_errors=True)
    script = (
        'try\n do shell script "/usr/bin/nohup /usr/bin/python3 " & quoted form of "%s"'
        ' & " run >> " & quoted form of "%s" & " 2>&1 &"\nend try'
        % (Path(__file__).resolve(), STATE / "run_stdout.log")
    )
    r = subprocess.run(
        ["osacompile", "-o", str(APP), "-e", script], capture_output=True, text=True
    )
    if r.returncode:
        sys.exit(f"❌ 啟動用的 App 沒建成：{r.stderr.strip()}")
    PLIST.write_bytes(
        plistlib.dumps(
            {
                "Label": LABEL,
                "ProgramArguments": [str(APP / "Contents/MacOS/applet")],
                "WorkingDirectory": str(REPO),
                "StartCalendarInterval": [
                    {"Weekday": w, "Hour": h, "Minute": m} for w, h, m in SLOTS
                ],
                "StandardOutPath": str(STATE / "launchd.out"),
                "StandardErrorPath": str(STATE / "launchd.err"),
                "AbandonProcessGroup": True,
            }
        )
    )
    dom = f"gui/{os.getuid()}"
    subprocess.run(["launchctl", "bootout", f"{dom}/{LABEL}"], capture_output=True)
    r = subprocess.run(
        ["launchctl", "bootstrap", dom, str(PLIST)], capture_output=True, text=True
    )
    if r.returncode:
        sys.exit(f"❌ 排程沒裝上：{r.stderr.strip()}")
    print(
        "✅ 排程已裝好，現在由排程本身跑一次自我測試（不做片、不上傳），最多等 10 分鐘…"
    )
    print("   如果跳出「SeafoodShorts 想要取用下載項目檔案夾」之類的視窗，請按允許。")
    res = STATE / "selftest_result.txt"
    res.unlink(missing_ok=True)
    (STATE / "selftest").touch()
    subprocess.run(["launchctl", "kickstart", f"{dom}/{LABEL}"], capture_output=True)
    for _ in range(130):
        if res.exists():
            break
        time.sleep(5)
    if not res.exists():
        sys.exit(
            "❌ 自我測試 10 分鐘內沒有結果，看 ~/Library/Logs/seafood_shorts/launchd.err"
        )
    text = res.read_text()
    if text.startswith("OK"):
        print(
            "✅ 自我測試通過：" + [l for l in text.splitlines() if "SELFTEST" in l][-1]
        )
        status()
    else:
        print("❌ 自我測試失敗，排程先停用。輸出：\n" + text)
        uninstall()
        sys.exit(1)


def uninstall():
    subprocess.run(
        ["launchctl", "bootout", f"gui/{os.getuid()}/{LABEL}"], capture_output=True
    )
    PLIST.unlink(missing_ok=True)
    shutil.rmtree(APP, ignore_errors=True)
    print("已停掉排程")


def status():
    r = subprocess.run(
        ["launchctl", "print", f"gui/{os.getuid()}/{LABEL}"],
        capture_output=True,
        text=True,
    )
    days = "日一二三四五六"
    when = "、".join(f"週{days[w]} {h:02d}:{m:02d}" for w, h, m in SLOTS)
    print(f"排程：{'已啟用' if r.returncode == 0 else '未啟用'}（{when}）")
    print(f"試跑進度：{done_count()}／{TRIAL_LIMIT} 支")
    f = STATE / "auto_seafood.log"
    if f.exists():
        print("最近紀錄：\n" + "\n".join(f.read_text().splitlines()[-8:]))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"install": install, "uninstall": uninstall, "status": status, "run": run}[cmd]()

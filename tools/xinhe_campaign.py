"""炘和檔期工作流程：每個品項照固定階段推進，每一步寫進度日誌，中斷後從斷點接著做。

用法：
  python3 tools/xinhe_campaign.py init   <檔期資料夾> --name 2027春節 --items 錢母福印 咖啡禮盒
  python3 tools/xinhe_campaign.py add    <檔期資料夾> <品項>
  python3 tools/xinhe_campaign.py set    <檔期資料夾> <品項> <階段> <狀態> [備註]
  python3 tools/xinhe_campaign.py status <檔期資料夾>

進度存在 <檔期資料夾>/進度.json，每次寫入都重產給人看的 進度.md。
階段名稱可以只打開頭幾個字（例：「定價」「管道」）。
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

PHASES = [
    ("選品", "確認品項內容、規格、供應商與供貨量"),
    ("進價與毛利", "進價、各售價下的毛利，寫進方案檔"),
    ("定價", "原價、優惠價、適用對象｜Lien 決定"),
    ("DM", "DM 圖與文字，事實全部對回供應商資料"),
    ("管道文案", "各群組／私訊／官網文案，過 xinhe-reviewer 審稿"),
    ("發布", "貼到群組或對外發出｜Lien 親自"),
    ("收單", "訂單建進 Notion 個人銷售"),
    ("出貨", "宅配、專人送達或面交"),
    ("收款對帳", "每張訂單收款完成"),
]
LIEN_GATES = {"定價", "發布"}
STATUSES = ["待做", "進行中", "等Lien", "完成", "略過"]
DONE = {"完成", "略過"}
ICON = {"待做": "⬜", "進行中": "🔄", "等Lien": "🙋", "完成": "✅", "略過": "➖"}


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def state_path(folder):
    return Path(folder).expanduser() / "進度.json"


def load(folder):
    p = state_path(folder)
    if not p.exists():
        sys.exit(f"❌ {p} 不存在，先跑 init")
    return json.loads(p.read_text())


def new_item():
    return {name: {"status": "待做", "note": "", "updated": ""} for name, _ in PHASES}


def match_phase(text):
    hits = [name for name, _ in PHASES if name.startswith(text)]
    if len(hits) != 1:
        sys.exit(
            f"❌ 階段「{text}」對不到唯一一個，可用：{'、'.join(n for n, _ in PHASES)}"
        )
    return hits[0]


def next_phase(item):
    return next((name for name, _ in PHASES if item[name]["status"] not in DONE), None)


def render(state):
    lines = [
        f"# {state['name']}｜檔期進度",
        "",
        f"> 由 `tools/xinhe_campaign.py` 產生，不要手改；改進度用 `set`。最後更新 {now()}",
        "",
    ]
    waiting = [
        (i, p, v)
        for i, it in state["items"].items()
        for p, v in it.items()
        if v["status"] == "等Lien"
    ]
    lines += ["## 🙋 等 Lien 決定", ""]
    lines += [f"- **{i}｜{p}**：{v['note']}" for i, p, v in waiting] or ["（沒有）"]
    lines += [
        "",
        "## 各品項",
        "",
        "| 品項 | 下一步 | " + " | ".join(n for n, _ in PHASES) + " |",
        "|---|---|" + "---|" * len(PHASES),
    ]
    for i, it in state["items"].items():
        nxt = next_phase(it) or "全部完成"
        lines.append(
            f"| {i} | {nxt} | "
            + " | ".join(ICON[it[n]["status"]] for n, _ in PHASES)
            + " |"
        )
    lines += ["", "## 階段說明", ""]
    lines += [f"{k + 1}. **{n}**：{d}" for k, (n, d) in enumerate(PHASES)]
    lines += ["", "## 日誌（新的在上）", ""]
    lines += [
        f"- {e['time']}｜{e['item']}｜{e['phase']} → {ICON[e['status']]}{e['status']}"
        + (f"：{e['note']}" if e["note"] else "")
        for e in reversed(state["log"])
    ]
    return "\n".join(lines) + "\n"


def save(folder, state):
    p = state_path(folder)
    p.write_text(json.dumps(state, ensure_ascii=False, indent=1))
    (p.parent / "進度.md").write_text(render(state))


def cmd_init(a):
    if state_path(a.folder).exists():
        sys.exit("❌ 進度.json 已存在，不覆蓋")
    save(
        a.folder, {"name": a.name, "items": {i: new_item() for i in a.items}, "log": []}
    )
    print(f"✅ 建立 {a.name}：{'、'.join(a.items)}")


def cmd_add(a):
    s = load(a.folder)
    if a.item in s["items"]:
        sys.exit(f"❌ 已有品項 {a.item}")
    s["items"][a.item] = new_item()
    save(a.folder, s)
    print(f"✅ 加入 {a.item}")


def cmd_set(a):
    s = load(a.folder)
    if a.item not in s["items"]:
        sys.exit(f"❌ 沒有品項「{a.item}」，現有：{'、'.join(s['items'])}")
    if a.status not in STATUSES:
        sys.exit(f"❌ 狀態只能是：{'、'.join(STATUSES)}")
    phase = match_phase(a.phase)
    if phase in LIEN_GATES and a.status == "完成" and not a.note:
        sys.exit(f"❌ 「{phase}」要 Lien 決定，標完成時備註寫他定了什麼")
    s["items"][a.item][phase] = {"status": a.status, "note": a.note, "updated": now()}
    s["log"].append(
        {
            "time": now(),
            "item": a.item,
            "phase": phase,
            "status": a.status,
            "note": a.note,
        }
    )
    save(a.folder, s)
    print(f"✅ {a.item}｜{phase} → {a.status}")
    cmd_status(a)


def cmd_status(a):
    s = load(a.folder)
    print(f"\n{s['name']}")
    for i, it in s["items"].items():
        nxt = next_phase(it)
        bar = "".join(ICON[it[n]["status"]] for n, _ in PHASES)
        print(f"  {i}：{bar}  下一步 → {nxt or '全部完成'}")
    waiting = [
        f"{i}｜{p}：{v['note']}"
        for i, it in s["items"].items()
        for p, v in it.items()
        if v["status"] == "等Lien"
    ]
    if waiting:
        print("🙋 等 Lien：\n  " + "\n  ".join(waiting))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("folder")
    p.add_argument("--name", required=True)
    p.add_argument("--items", nargs="+", required=True)
    p = sub.add_parser("add")
    p.add_argument("folder")
    p.add_argument("item")
    p = sub.add_parser("set")
    p.add_argument("folder")
    p.add_argument("item")
    p.add_argument("phase")
    p.add_argument("status")
    p.add_argument("note", nargs="?", default="")
    p = sub.add_parser("status")
    p.add_argument("folder")
    a = ap.parse_args()
    {"init": cmd_init, "add": cmd_add, "set": cmd_set, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    main()

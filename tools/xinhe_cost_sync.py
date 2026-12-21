"""桌面「商品與供應商主檔」的參考進價 → LINE 助理 KV（xinhe_costs），報價時算毛利用。

進價是商業機密，只存在桌面 xlsx 與 Cloudflare KV，不進任何 repo。
主檔補了進價之後重跑一次：

    /usr/bin/python3 tools/xinhe_cost_sync.py          # 只印要同步幾項
    /usr/bin/python3 tools/xinhe_cost_sync.py --apply  # 寫進 KV

（homebrew 的 python3 沒有 openpyxl，要用 /usr/bin/python3）
"""

import csv
import json
import subprocess
import sys
from pathlib import Path

import openpyxl

SRC = Path.home() / "Desktop/01_炘和管理顧問/00_共用與開業準備/商品與供應商主檔.xlsx"
WORKER_DIR = Path(__file__).resolve().parent.parent / "line_assistant"

if SRC.with_suffix(".numbers").exists():
    print(
        f"⚠️ 資料夾裡也有 {SRC.with_suffix('.numbers').name}——Numbers 存檔後 xlsx 不會更新，確認你改的是哪一份"
    )

ws = openpyxl.load_workbook(SRC, read_only=True, data_only=True)["商品"]
it = ws.iter_rows(values_only=True)
head = next(it)
i_name, i_cost = head.index("品名"), head.index("參考進價")
costs = {}
for r in it:
    name, cost = r[i_name], r[i_cost]
    if name and isinstance(cost, (int, float)) and cost > 0:
        costs[str(name).strip()] = cost

print(f"主檔有進價的品項：{len(costs)} 項")

# Lien 在對話裡陸續報的進價記在這份（2026-12-09 起）；同品名以最新日期為準，蓋過主檔。
# 不寫進主檔：主檔有毛利率公式，openpyxl 存檔會清掉公式快取值（2026-08-25 弄丟過兩批價格）。
LOG_CSV = SRC.parent / "進價紀錄.csv"
if LOG_CSV.exists():
    latest = {}
    with LOG_CSV.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            name, cost = (r.get("品名") or "").strip(), (r.get("進價") or "").replace(",", "").strip()
            try:
                cost = float(cost)
            except ValueError:
                continue
            if name and cost > 0 and r.get("日期", "") >= latest.get(name, ("", 0))[0]:
                latest[name] = (r.get("日期", ""), cost)
    for name, (_, cost) in latest.items():
        costs[name] = int(cost) if cost == int(cost) else cost
    print(f"進價紀錄.csv：{len(latest)} 項（合併後共 {len(costs)} 項）")
if "--apply" not in sys.argv:
    sys.exit("（只印，加 --apply 才寫進 KV）")

subprocess.run(
    [
        "npx",
        "wrangler",
        "kv",
        "key",
        "put",
        "--binding",
        "CHAT",
        "--remote",
        "xinhe_costs",
        json.dumps(costs, ensure_ascii=False),
    ],
    cwd=WORKER_DIR,
    check=True,
)
print(f"✅ 已寫入 KV xinhe_costs：{len(costs)} 項")

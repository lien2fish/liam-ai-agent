"""policies.json 產出前檢查：❌ 錯誤會擋下產出，⚠️ 提醒照樣產出。

用法：python3 check.py <policies.json>
render.py 每次產出前會自動跑一次。
"""

import json
import re
import sys
from pathlib import Path

import products

HERE = Path(__file__).parent
ROC = re.compile(r"^\d{2,3}/\d{2}/\d{2}$")
REQUIRED = ["company", "product", "policy_no", "applicant", "insured", "start"]
# 金額單位的合理區間：超出多半是單位填錯（例：萬元欄填成元）
SANE = {
    "萬元": (0.1, 5000),
    "萬元/次": (0.1, 500),
    "萬元/月": (0.1, 50),
    "萬元/年": (0.1, 500),
    "萬元/側": (0.1, 100),
    "元/天": (100, 50000),
    "元/日": (100, 50000),
    "元/次": (100, 500000),
}


def run(data, std):
    errors, warns = [], []
    items = {(s["id"], it["name"]): it for s in std["slots"] for it in s["items"]}
    members = {m["id"] for m in data.get("members", [])}
    lib = products.load_lib()
    slots = {s["id"] for s in std["slots"]}
    for s in data.get("hide_slots", []):
        if s not in slots:
            errors.append(f"hide_slots 的「{s}」不是九宮格的格子")
    groups = {}
    for i, p in enumerate(data.get("policies", [])):
        tag = f"#{i + 1} {p.get('product', '?')}"
        for k in REQUIRED:
            if not p.get(k):
                errors.append(f"{tag}：缺 {k}")
        if p.get("insured") and p["insured"] not in members:
            errors.append(f"{tag}：被保險人「{p['insured']}」不在 members")
        if p.get("start") and not ROC.match(p["start"]):
            errors.append(f"{tag}：生效日「{p['start']}」要寫成民國 115/05/29")
        if "pay_years" not in p:
            errors.append(f"{tag}：缺 pay_years（彈性繳填 null）")
        for k in ("premium_main", "premium_riders"):
            if k in p and not isinstance(p[k], (int, float)):
                errors.append(f"{tag}：{k} 要是數字")
        if p.get("planned_exit") and not p.get("until_year"):
            errors.append(f"{tag}：預計解約要填 until_year（最後繳費的民國年）")
        groups.setdefault(p.get("policy_no"), []).append(p)

        cov = p.get("coverage") or []
        if not cov:
            k = products.key_of(p) if p.get("company") and p.get("product") else None
            if k and k in lib:
                e = lib[k]
                if e.get("base_units") and not p.get("units"):
                    errors.append(
                        f"{tag}：條款庫有這個商品，但要填 units 才能換算（條款庫基準 {e['base_units']:g}）"
                    )
                if (
                    e.get("clause_version")
                    and p.get("clause_version")
                    and e["clause_version"] != p["clause_version"]
                ):
                    warns.append(
                        f"{tag}：條款版次跟條款庫不同（{p['clause_version']} ≠ {e['clause_version']}），要重查條款"
                    )
            else:
                warns.append(f"{tag}：還沒有九宮格資料，條款庫也沒有（鍵 {k}）")
        for c in cov:
            ctag = f"{tag}｜{c.get('slot')}／{c.get('item')}"
            it = items.get((c.get("slot"), c.get("item")))
            if not it:
                errors.append(f"{ctag}：格子或項目名稱對不到 standards.json")
                continue
            kinds = [k for k in ("value", "range", "text") if k in c]
            if len(kinds) != 1:
                errors.append(
                    f"{ctag}：value／range／text 要剛好填一種（現在是 {kinds or '都沒有'}）"
                )
                continue
            if "range" in c:
                r = c["range"]
                if not (isinstance(r, list) and len(r) == 2 and r[0] <= r[1]):
                    errors.append(f"{ctag}：range 要是 [最小, 最大]")
            v = c.get("value")
            if v is not None and not isinstance(v, (int, float)):
                errors.append(f"{ctag}：value 要是數字或 null")
            elif isinstance(v, (int, float)):
                lo, hi = SANE.get(it.get("unit"), (None, None))
                if lo is not None and not lo <= v <= hi:
                    warns.append(f"{ctag}：{v:,} {it['unit']} 不太合理，確認單位")
            if v is None and "value" in c:
                warns.append(f"{ctag}：待補")
            if not c.get("basis") and "text" not in c:
                warns.append(f"{ctag}：沒寫條款依據 basis")
    for no, ps in groups.items():
        if len({(p.get("applicant"), p.get("insured")) for p in ps}) > 1:
            warns.append(f"保單 {no}：主附約的要保人／被保險人不一致")
    return errors, warns


def report(errors, warns):
    for e in errors:
        print(f"❌ {e}")
    for w in warns:
        print(f"⚠️ {w}")
    if not errors and not warns:
        print("✅ 檢查通過")


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    std = json.loads((HERE / "standards.json").read_text(encoding="utf-8"))
    errors, warns = run(data, std)
    report(errors, warns)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

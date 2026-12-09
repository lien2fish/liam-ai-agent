"""商品條款庫：同一個商品（＋計劃別）的給付只查一次條款，之後的客戶直接套用。

products.json 以「公司/代號」為鍵（沒有代號用商品全名），有計劃別再加「｜計劃」。
每筆記 base_units（條款庫數字是以幾單位／多少保額算的）；客戶保單填 units，
render.py 會把 value 與 range 依 units / base_units 換算。text 不換算。

用法：
  python3 products.py save <policies.json> [--force]   從已完成的客戶保單收進條款庫
  python3 products.py list
  python3 products.py show <鍵>

⚠️ 收進來的 text 若含這位客戶才有的金額（例：依他的保費算出的身故金），收完要手動改成通用寫法。
條款庫只放公開的條款內容，不放客戶姓名、保單號碼、保費。
"""

import argparse
import json
import re
from pathlib import Path

LIB = Path(__file__).with_name("products.json")


def code_of(product):
    m = re.search(r"（([A-Za-z0-9]+)）\s*$", product or "")
    return m.group(1) if m else None


def key_of(p):
    base = f"{p['company']}/{code_of(p['product']) or p['product']}"
    return f"{base}｜{p['plan']}" if p.get("plan") else base


def load_lib():
    return json.loads(LIB.read_text(encoding="utf-8")) if LIB.exists() else {}


def expand(p, lib):
    """客戶保單沒有 coverage 時，從條款庫換算出來；找不到回傳 None。"""
    e = lib.get(key_of(p))
    if not e:
        return None
    base, units = e.get("base_units"), p.get("units")
    ratio = units / base if base and units else 1
    out = []
    for c in e["coverage"]:
        c = dict(c)
        scale = c.pop("scale", True) and base and units
        if scale and ratio != 1 and (c.get("value") is not None or c.get("range")):
            c["basis"] = c.get("basis", "") + f"（條款庫 {base:g} → 本保單 {units:g}，已換算）"
        if scale and c.get("value") is not None:
            c["value"] = round(c["value"] * ratio, 4)
        if scale and c.get("range"):
            c["range"] = [round(x * ratio) for x in c["range"]]
        if c.get("text") and base and units and units != base:
            c["text"] += f"（條款庫以 {base:g} 單位計，實際依 {units:g} 單位換算）"
        out.append(c)
    return out


def save(path, force):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    lib = load_lib()
    added, texts = [], []
    for p in data["policies"]:
        if not p.get("coverage_done") or not p.get("coverage"):
            continue
        k = key_of(p)
        if k in lib and not force:
            continue
        cov = []
        for c in p["coverage"]:
            c = {
                kk: vv
                for kk, vv in c.items()
                if kk in ("slot", "item", "value", "range", "text", "basis")
            }
            if not p.get("units"):
                c["scale"] = False
            cov.append(c)
            if c.get("text"):
                texts.append(f"{k}｜{c['item']}：{c['text']}")
        lib[k] = {
            "company": p["company"],
            "product": p["product"],
            "plan": p.get("plan"),
            "base_units": p.get("units"),
            "clause_version": p.get("clause_version"),
            "coverage": cov,
        }
        added.append(k)
    LIB.write_text(
        json.dumps(dict(sorted(lib.items())), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"收進 {len(added)} 筆：" + "、".join(added) if added else "沒有新的商品")
    if texts:
        print("\n⚠️ 以下 text 請確認沒有這位客戶專屬的金額：")
        print("\n".join(f"  {t}" for t in texts))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("save")
    s.add_argument("json")
    s.add_argument("--force", action="store_true")
    sub.add_parser("list")
    sh = sub.add_parser("show")
    sh.add_argument("key")
    a = ap.parse_args()
    if a.cmd == "save":
        save(a.json, a.force)
    elif a.cmd == "list":
        for k, e in load_lib().items():
            print(
                f"{k}\t基準 {e.get('base_units') or '計劃別'}\t{len(e['coverage'])} 項\t{e.get('clause_version') or ''}"
            )
    else:
        print(json.dumps(load_lib().get(a.key), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

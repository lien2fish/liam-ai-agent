# 保單整理產生器

一份保單資料（`policies.json`）→ 家庭保單整理網頁（內部版＋`_客戶版`），客戶版再轉 A4 PDF。完整流程與規則見 skill `policy-review`。

⛔ **客戶資料與產出的網頁只放客戶資料夾**（`~/Desktop/02_鉅鑫管理顧問/磊山保經/保單體檢表/<客戶>/`），不進任何 repo。本目錄只有程式與標準。

## 流程

1. 客戶紙本保單＋批註單拍照，放進客戶資料夾
2. Claude 讀照片 → 寫 `policies.json`（每張保單一筆，照片檔名記在 `sources`）
3. Lien 核對 `flags` 與「待確認事項」
4. 條款庫（`products.json`）有的商品：只填 `units`（或 `plan`），九宮格自動換算；沒有的才翻條款補 `coverage`，補完把 `coverage_done` 設為 `true`
5. `python3 tools/policy_review/render.py <客戶資料夾>/policies.json --pdf` → 先跑檢查（❌ 會擋下），再出內部版、客戶版與客戶版 PDF（舊 PDF 自動備份成 `.bak.pdf`）
6. 新查完的商品收進條款庫：`python3 tools/policy_review/products.py save <客戶資料夾>/policies.json`，收完把 text 裡這位客戶專屬的金額改成通用寫法

| 程式 | 用途 |
|---|---|
| `render.py` | 產出網頁；`--pdf` 連 PDF 一起；`--today` 模擬檢視日期 |
| `check.py` | 單獨跑檢查：欄位、日期格式、項目名稱、range、金額單位合理性、條款版次 |
| `products.py` | 條款庫 `save`／`list`／`show` |
| `to_pdf.js` | HTML → A4 PDF（自己找 playwright-core，或設 `PW_CORE`）|

## policies.json

| 欄位 | 說明 |
|---|---|
| `family`／`advisor` | 標題、顧問名 |
| `fx` | 外幣匯率，例 `{"USD": 30}` |
| `members[]` | `{id, name}`，保單的 `insured` 對到 `id` |
| `hide_slots[]` | 這位客戶不顯示的九宮格格子，例 `["失能扶助"]` |
| `internal_pages[]` | 只放內部版的分析頁 `{nav, title, html}` |
| `policies[]` | 見下表 |

| 保單欄位 | 說明 |
|---|---|
| `company` `product` `policy_no` `applicant` `insured` | 基本資料 |
| `start` | 民國日期 `"101/04/26"` |
| `pay_years` | 繳費年期；`1`＝一年期（每年續保）；`null`＝彈性繳 |
| `currency` | 預設 `TWD`；外幣保費填原幣金額 |
| `kind` / `type` | `保障／儲蓄／投資`；險種型態（自由文字） |
| `premium_main` | 主約年繳，只在繳費年期內計入 |
| `include_main` | 投資型彈性繳設 `false`，主約不計入年繳 |
| `premium_riders` | 附約年繳，主約繳清後仍持續計入；有終止年就填 `riders_until_year` |
| `premium_note` | 顯示在保費下方的備註 |
| `status` | `有效`（預設）／`待確認`／`有效（已確認）`／`失效`／`解約` |
| `endorsements[]` | 批註單 `{date, content}` |
| `coverage[]` | `{slot, item, value, basis}`；`slot`／`item` 要對到 `standards.json`。`value` 改成 `range: [min, max]`＝依附表的區間、`text`＝依條款文字、`value: null`＝待補 |
| `coverage_done` | 這張保單的條款細項補完了沒 |
| `units` | 單位數或保額（萬）；條款庫依此換算 value 與 range |
| `plan` | 計劃別（例 `計劃三`），條款庫的鍵會加上它，不換算 |
| `clause_version` | 條款備查文號／版次；跟條款庫不同時檢查會提醒 |
| `flags[]` | 資料矛盾或待查事項，會列在最上面（客戶版拿掉）|
| `advisor_note` | 顧問註記（客戶版拿掉）|
| `planned_exit` | `true`＝預計解約：兩版都標示，九宮格出「解約後」，另有解約前後對比頁 |
| `until_year` | 最後一個要繳費的民國年（預計解約、續保到期用）|
| `sources[]` | 對應的照片檔名 |

## standards.json

九宮格的格子、細項，以及缺口標準（`min`）。**目前是草案**，Lien 定案後改這份檔案，並把 `standards_status` 改掉。
燈號：≥ 標準 ✓ 足夠／≥ 一半 ⏳ 偏低／低於一半 ✖ 不足；資料不完整一律顯示「待補」。

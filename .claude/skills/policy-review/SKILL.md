---
name: policy-review
description: 保單體檢／保單整理——客戶紙本保單＋批註單＋條款照片 → policies.json → 家庭保單整理（保單總表、保障九宮格、解約前後對比、保費走勢、繳費月曆），出內部版與客戶版 PDF。Lien 丟保單照片、說「保單體檢」「保單整理」「九宮格」、要評估解約或改客戶版版面時載入。
---

# 保單體檢

程式在 `tools/policy_review/`：`render.py`（產出）、`check.py`（檢查）、`products.py`＋`products.json`（條款庫）、`to_pdf.js`、`standards.json`，欄位說明在 `README.md`。

⛔ **客戶資料只放 `~/Desktop/02_鉅鑫管理顧問/磊山保經/保單體檢表/<客戶>/`**：照片、`policies.json`、HTML、PDF 都不進任何 repo，也不放雲端、不發布 artifact。這份 skill 與記憶不寫客戶姓名、保單號碼、金額。
⛔ 交給客戶的只有 **PDF**（Lien 12-03 定：「放網站暫時不用」）。要改成網頁連結先問。

## 流程

| 步驟 | 做法 |
|---|---|
| 1 收照片 | Lien 一份一份傳。HEIC 用 `sips -s format jpeg` 轉；歪的用 `sips -r` 或 PIL 轉正。照片放客戶資料夾 `保單照片/` |
| 2 抽基本資料 | 每張保單一筆：公司、商品全名＋代號、保單號碼、要保人、被保險人、生效日、繳費年期、主約／附約年繳、批註單。主約與附約分開成多筆，用同一個 `policy_no` 串起來 |
| 3 算九宮格 | **先查條款庫** `python3 tools/policy_review/products.py list`：有的商品只填 `units`（單位數／保額萬）或 `plan`，不用寫 coverage，產出時自動換算。沒有的才依條款逐項填 `coverage`，`basis` 寫條次與算法。手術／處置附表太長就上網找條款（見下）|
| 4 產出 | `python3 tools/policy_review/render.py <客戶資料夾>/policies.json --pdf` → 先檢查（❌ 擋下、⚠️ 照出），再出內部版、客戶版、客戶版 PDF，印出頁數；舊 PDF 自動備份成 `.bak.pdf` |
| 5 收進條款庫 | 新查完的商品 `products.py save <policies.json>`；它列出的 text 若含這位客戶專屬金額（依他的保費算的），手動改成通用寫法 |
| 6 驗收 | 用 pymupdf 把每頁轉成 PNG 自己看過，再 `open` 給 Lien：九宮格在一頁內、月曆沒被切開、欄位沒有斷字 |
| 7 追蹤 | 有預計解約就在 Lien 的 Google 日曆建提醒：**辦理期限前一個月**早上 09:00，跳出通知加 Email，設成私人。標題寫「王○明」這種遮一字的名字，不寫保單號碼和金額；內容寫要辦什麼、期限、辦完要改 status。預計解約的保單辦完後，把 `status` 改成 `解約` 重跑。⚠️ 重出舊客戶的 PDF 時用 `--today` 帶原交件日，不然檢視日期會變 |

## 條款查證（最容易出錯的地方）

- **代號會看錯**（實例：把 HPSI2 讀成 HPS25）。代號、金額都要對到官方條款原文才算數。
- 現售商品：南山官網 portal-api 的 File 連結。停售商品：finfo 的 S3（`finfo-production-public.s3...amazonaws.com/products/<公司>/pdf/<商品>_條款_<日期>.pdf`），WebSearch 用「商品全名＋條款 pdf」找。
- **一定比對備查文號與版次**；跟保單版本不同時在 `flags` 註明「資料待核」，並請 Lien 確認。文號填進 `clause_version`，條款庫會記下來，下次版次不同時檢查會提醒。
- 條款庫的數字照樣是條款原文算的，但**同名商品不同版次給付可能不同**——沒填版次的保單，套用前看一眼條款首頁文號。
- 附表照片逐項解析容易錯位（項目編號黏在金額上），改用名稱查找＋掃金額。
- 最小～最大值算完再對一次（曾錯過一次處置最低額、一次手術最高額）。

## policies.json 要點（完整欄位見 README）

| 用途 | 欄位 |
|---|---|
| 給付填法 | `value` 數字／`range: [min, max]`（手術、處置、縫合這類依附表的）／`text`（依條款）／`value: null`（待補）|
| 只給顧問看 | `advisor_note`（顧問註記）、`flags`（資料待核）——客戶版自動拿掉 |
| 預計解約 | `planned_exit: true`＋`until_year`（最後繳費的民國年）。兩版都保留並標「預計解約」，九宮格出紅字「解約後」，另有「解約前後對比」頁 |
| 只放內部版的分析頁 | 頂層 `internal_pages: [{nav, title, html}]`（例：某張保單整份解約評估）|
| 隱藏某格 | 頂層 `hide_slots: ["失能扶助"]`（這位客戶沒有就拿掉）|

## Lien 定過的呈現規則

- 保單總數＝**不同保單號碼的份數**，不是主附約項數。
- 總表只放：保單號碼、要保人、被保險人、主約名稱、生效日、繳費滿期日、總保費（今年）。
- 九宮格同項目＝**各保單合計**；附表類給付寫最小～最大合計。
- 九宮格的來源明細：網頁用「看來源保單」展開；PDF 點不開，所以列印時改成附錄「保障來源明細」，類別、項目欄不斷行。
- 月曆每項只寫「公司＋商品名」，不寫人名。
- 保費走勢圖下方固定顯示各年度保費，金額相同的年度合併，附變動原因（預計解約／繳費期滿／續保期滿）。
- 投資型主約彈性繳不計入年繳（刻意的）。
- 以 Lien 個人名義（不放炘和、不放磊山）。
- 缺口標準 `standards.json` 的 `min` 仍是**草案**，Lien 還沒定，不要當成建議講給客戶。

## 地雷

- `pip3 install` 被 PEP 668 擋 → 在 scratchpad 開 venv 裝 pypdf／pillow／pymupdf。
- `to_pdf.js` 自己找 `~/.npm/_npx` 裡能啟動的 playwright-core；都不行就 `npx playwright install chromium`，或設 `PW_CORE`。
- PDF 用 scale 0.9；改字級或版面後要重看九宮格是否還在一頁、總頁數有沒有暴增。
- 手機版 media query 限 `screen`，不然 A4 列印會掉進手機版面。
- 覆蓋客戶版 PDF 前先備份成 `.bak_<日期>`，回報位置；Lien 確認後再清。

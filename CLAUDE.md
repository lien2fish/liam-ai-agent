# Liam AI Agent 專案

## 身份與背景
- **使用者**：Lien（企業主 / 管理顧問）
- **公司**：**炘和管理顧問**（新主體，新紀錄一律記炘和）；鉅鑫管理顧問有限公司（舊紀錄留作歷史）
- **品牌**：鑫酒坊（葡萄酒）、鑫茶坊（茶葉，已併入炘和）、匠鑫私廚、龜吼現流活海產
- **核心價值**：炘和只提供最高品質

## 工作目錄
所有開發與任務的根目錄：`/Users/lien/Downloads/Liam AI agent`

## 語言規則
- 一律使用**繁體中文**回覆
- 技術術語、程式碼保留英文原文
- 回覆簡潔有力，重點優先

## 技術環境
- **Shell**：bash（不是 zsh）
- **啟動指令**：`cc`（alias，自動進入此目錄並啟動 Claude Code with NO_FLICKER）
- **設定檔**：`~/.bashrc`（PATH + aliases）、`~/.bash_profile`（引入 .bashrc）
- **Node.js**：v24.21.0，透過 nvm 安裝（`~/.nvm`）。⚠️ **MCP server 的 `command` 一律寫 `npx` 不要寫死版本路徑**——2026-09-10 因 node 從 v24.15.0 升到 v24.21.0，`~/.claude.json` 裡三個 server 的絕對路徑全部 ENOENT，firecrawl／filesystem／playwright 一起連不上
- **`gh` CLI**：v2.98.0，2026-08-27 裝於 `~/bin/`（**不經 Homebrew**，macOS 12 已不被 brew 支援）。
  `~/bin/gh` 是 wrapper，執行時經 `git credential` 取 PAT 注入 `GH_TOKEN`；本體是 `~/bin/gh-bin`。
  ⚠️ **`gh auth status` 會警告缺 `read:org`，那是正常的不用修**——PAT 只有 `repo`+`workflow`，
  而 `gh auth login` 硬性要求 `read:org`，所以刻意不走 gh 自己的認證儲存。
  ⚠️ 讀 Actions 失敗 traceback **只有 gh 做得到**（免金鑰 API 讀 log 回 403），詳見 `ops-rescue` skill。
  ⛔ 不可用 `gh workflow run` 觸發 `daily_post`／`ig_story_teaser`／`ig_comment_reply`／`yt_auto_post`。

## MCP 工具（已安裝，scope: user）
| 工具 | 套件 | 說明 |
|------|------|------|
| firecrawl | `firecrawl-mcp` | 抓取任何網頁內容，API Key 已設定於環境變數。**免費方案每月 1,000 點，每月 1 日 17:30 重置**（讀一頁 1 點、搜尋 2 點；10 月爆量到 1,042 點用完）。⛔ **一般讀網頁先用內建 WebFetch／WebSearch 或 `curl`**，Firecrawl 只留給：① Google 熱搜（`firecrawl-trends`，金錢怪物選題，無替代）② 擋爬蟲或要跑 JavaScript 才有內容的網站 ③ 前兩者都抓不到時。查餘額用 `firecrawl_credit_usage`（不扣點）。連兩個月不夠用再考慮 Hobby 月繳 US$19（2026-10-31 官網價），不要年繳 |
| filesystem | `@modelcontextprotocol/server-filesystem` | **實際只開 `~/Downloads/Liam AI agent`**（啟動參數寫的是 `~/Downloads`，但 MCP roots protocol 會拿 workspace 根目錄蓋過參數——2026-09-10 實測連 `~/Downloads` 本身都被擋。設定成 Downloads 是當天從 Desktop／Documents／Downloads 縮小的，Desktop 有敏感檔案，Documents 是空的）。⚠️ 這只管 MCP 這個 server，**內建 Read／Edit／Bash 不受此限**，不要誤以為個資已經隔離 |
| playwright | `@playwright/mcp` | 控制 Chromium 瀏覽器。args＝`--isolated --browser chromium`。**`--isolated`**（2026-09-10 起）每次開全新暫存 profile，不會接管你已登入私人帳號的瀏覽器（也代表它看不到任何登入狀態，要登入的操作一律走 Safari）。⚠️ **`--browser chromium` 不能拿掉**——預設會去找系統的 `/Applications/Google Chrome.app`，這台沒裝 Chrome，一拿掉就 launch 失敗。用的是 playwright 自帶的 chromium，裝在 `~/Library/Caches/ms-playwright/`（`npx playwright install chromium`，約 95MB）。⚠️ **換機器要重裝**——這個目錄不跟著 git 走，2026-09-10 搬到 M5 Air 就是因此整個開不起來 |
| ~~notion-mcp~~ | — | ⛔ **這個 server 不存在**（2026-09-10 查證：`~/.claude.json` 的 `mcpServers` 只有 playwright／firecrawl／filesystem 三個）。Notion 走的是 **claude.ai 帳號層連接器**，不在專案設定裡、也不受 scope: user 管，工具名前綴是 `mcp__claude_ai_Notion__*`。同層還有 Canva／Gmail／Google Calendar／Google Drive 四個連接器 |

- ⛔ **google-workspace MCP 已於 2026-08-27 移除**：`@presto-ai/google-workspace-mcp` 借用 Gemini CLI 的 Workspace OAuth client，token 從未寫入本機，導致每次開 session 都跳一次授權頁（scope 含 gmail.modify、drive 全權）。Gmail／行事曆改走 GitHub Actions 自己的 Secret 與 Claude 內建連接器，不要重裝
- 查看 MCP 狀態：`/mcp`

## 已授權工具權限（settings.json allow 清單）

### MCP 工具已允許功能
| 工具 | 已允許的操作 |
|------|-------------|
| filesystem | write_file |
| playwright | navigate、screenshot、snapshot、click、type、press_key、evaluate、resize、close |
| firecrawl | map、scrape、crawl、agent、agent_status |
| ~~notion-mcp~~ | ⛔ **失效條目**：`API-post-search`／`API-get-self`／`API-post-page` 對應的 server 已不存在（舊自架 Notion MCP 的命名），留著不會有作用也不會出錯。現行 claude.ai Notion 連接器**不在這份 allow 清單裡**，走連接器自己的授權 |

### Bash 指令已允許
| 類別 | 允許的指令 |
|------|-----------|
| npm/Node | `npm list *`、`npx --version`、`node -e ...` |
| Python | `python3 *`、`pip3 install *`、`pip3 --version` |
| 系統工具 | `curl *`、`osascript *`、`open *`、`trash *`、`mv`、`cp`、`mkdir`、`sort`、`env`、`chmod +x` |
| 安全鑰匙圈 | `security find-generic-password *`、`security find-internet-password *` |
| Cron/Shell | `crontab *`、`/bin/bash *`、`bash` |
| 其他 | `log show *`、`convert --version`、`npm cache *`、`xargs du -ch`、`kill <PID>` |

### 內建工具已允許
- `Edit`（無限制，可編輯所有路徑）

### WebFetch 已允許網域
- `raw.githubusercontent.com`

### 技能（Skill）
- `schedule`

## 安全設定（已配置，請勿修改）
- `rm` 已 alias 為 `trash`，刪除會進垃圾桶而非永久刪除
- 永久刪除請用 `rm!`
- `~/.claude/settings.json` 已封鎖危險指令：`rm -rf`、`sudo`、`dd`、`mkfs`、`diskutil erase`、`chmod 777`、`git reset --hard`、`git push --force`、`git clean -f`、`git branch -D`、`shutdown`、`reboot`、`truncate`、`: >`
- 權限模式：**acceptEdits**（檔案編輯自動通過；遇到清單外新工具彈一次確認，允許後自動加入清單）
- **不可用 `dontAsk`**：此模式會靜默封鎖所有需確認的操作（包含 allow 清單內的 Edit），導致任務中斷卡死

---

## 技能索引（Skills）

**專案細節與地雷全部搬進 skills，本檔只留通則。** 遇到下列工作時先載入對應 skill，不要憑印象動手：

| Skill | 什麼時候載入 |
|-------|-------------|
| **`safe-commit`** | **任何東西要進版控之前**——commit、push、新增資料檔。判斷敏感等級、決定該進哪個 repo、實際查證目的地公開程度。含 2026-08-21 客戶名單外洩事件的止血流程 |
| **`secrets-ops`** | **動任何金鑰之前**——新增／輪替 API key、token、密碼，或判斷「是不是過期了」。21 把金鑰的爆炸半徑、到期規律、`scripts/set_secret.py` 用法、Cloudflare Worker secret 的坑 |
| **`ops-rescue`** | **自動化掛了**——任務沒跑、報告沒出、提醒沒收到。含症狀對照、共用金鑰連鎖失效、手機能不能修 |
| **`seafood-brand`** | **任何對外的海鮮內容**——IG 發文與留言、影片腳本、海報與酒單文案、官網簡報。產地事實界線（有自家漁船 ✅／本人出海 ❌）、五條不可編造紅線、品牌口吻，以及只有 Lien 知道的待補知識清單 |
| `reel` | 剪短影音／長影音（連老闆海鮮、樂器演奏、甜點頻道長片） |
| `voice-clone` | 用克隆聲音做旁白／配音；TTS 唸錯字時也看這裡 |
| `ig-fb-auto` | IG+FB 發文、IG 留言回覆、限動預告、IG Token 更新 |
| `youtube-lien` | 連老闆／甜點頻道上傳排程、標題與 hashtag、Shorts 留言通知 |
| `youtube-auto` | The Unknown Hour 自動影片、Finn's Why 動畫 |
| `print-cmyk` | 惜食防水布、歷史發展牆、乾貨牆、捐款卡等大圖送印 |
| `poster` | 鮮味聚海報、A1 表揚海報、圓形徽章 |
| `vector-ai` | 點陣圖轉向量 .ai、六邊形理監事牌換姓名 |
| `crm-order` | 訂單建檔、客戶資料、回購提醒、名片數位化 |
| `insurance` | 產險保單到期、壽險拜訪、生日提醒 |
| `policy-review` | **保單體檢**：客戶保單照片→九宮格／總表／解約前後對比→客戶版 PDF |
| `market-finance` | **股市問答**（給我報告、燈號、能不能進場、護盤／外資新聞查證）、股市日報、個人資產負債表 |
| `gmail-ops` | Gmail 清理／新聞摘要腳本、OAuth 重新授權 |
| `meeting-minutes` | 會議錄音轉會議記錄 PDF |
| `company-docs` | 報價單、發票、合約等正式文件（公司統編／帳戶） |
| `xinhe-product` | Lien 丟商品圖要上**炘和**官網或做炘和 IG 貼文——查證規則、商品 JSON、兩道人工確認關卡 |
| `xinhe-campaign` | **炘和禮盒檔期**（春節／端午／中秋）：九階段進度日誌 `tools/xinhe_campaign.py`，開工先跑 status、定價與發布是 Lien 關卡 |
| 子代理 `xinhe-reviewer` | **炘和任何對外文案發出前**：機密外洩、事實對來源、海鮮／酒／食品／保險紅線、口吻。只審不改 |
| `memory-extract` | Lien 說「萃取記憶」，或週報提醒有對話尚未萃取——從工作日誌挑出沒記下來的偏好與決定，**勾選後才寫入** |
| `codex-delegate`（全域，在 `~/.claude/skills/`）| 考慮把工作交給 Codex、要不要先跟它討論、派工／審核／收尾流程，或派工紀錄滿 10 筆要檢視門檻 |

- **新增 Skill 的判準：連續三次在不同對話講同一件事，就寫成 Skill。**
- 封存專案與歷史紀錄見 `docs/archive/封存專案與歷史紀錄.md`（不主動提及）。
- **找「以前講過什麼」先跑 `python3 scripts/find_context.py 關鍵字`**——一次搜記憶、skill、規則、知識庫、決策、工作日誌，附出處行號（`--in 記憶,日誌`、`--since 7`、`--full N`）。
- **大量改記憶之後跑 `python3 scripts/memory_doctor.py --quiet`**，❌ 要歸零；報「不同步」就跑 `~/liam-workspace/sync_workspace.sh push`。
- **Playwright 程序累積就跑 `python3 scripts/cleanup_mcp.py`**（`--dry-run` 先看、`--all` 連最新那組也清）。`npx @playwright/mcp` 每開一個 session 疊一份伺服器、舊的不退出，瀏覽器也常留著，一個月約累積 1GB（2026-09-11 與 10-08 各清過一次）。⚠️ **自己手動清的話一律比對 `comm` 不要比對 `args`**——Claude Code 的 `zsh -c` 命令字串只要提到 `ms-playwright/chromium` 就會被 grep 比對中，10-08 就是這樣殺掉自己的工作殼（exit code 144）。

---

## 社群平台自動化總覽

| 平台 | 類型 | 排程 | 狀態 |
|------|------|------|------|
| IG + FB | 每日發文（**奇數日影片／偶數日靜態圖**）| 每天 08:37 | ✅ 運行中 |
| IG | 留言自動回覆 | 每 30 分鐘 | ✅ 運行中 |
| YouTube | Shorts 留言通知（不回覆） | 每天 08:39 | ✅ 運行中 |
| YouTube | 手動上傳＋排定發布（連老闆／泥馬的真心話） | 手動觸發 | ✅ 見下方 |
| TikTok | — | — | 手動，不自動化 |

---

## GitHub Actions 自動化總覽（2026-06-02 更新）

所有雲端自動化任務均透過 GitHub Actions 執行，不依賴本機開機。

### 🕐 全部排程改由 Cloudflare Worker 計時（2026-08-29 完成）

**沒有任何一支 workflow 還有 `schedule`。** 下表的時間全部由 Worker `liam-scheduler`
（`scheduler_worker/`）按時打 `workflow_dispatch`，GitHub 只負責執行。

原因（2026-08-29 實測 20 支的延遲）：**沒有一支準時**，延遲中位 37~689 分、最糟 23 小時；
`ig_comment_reply` 每天只跑掉該跑的 44%；連 `schedule_watchdog` 自己中位都遲到 10 小時
——安全網跟被監控者同一條命。而手動 dispatch 一律秒開 ⇒ **執行沒問題，壞的只有計時**。

- ⛔ **不要把 cron 加回任何一支**——兩邊都留會一天觸發兩次，`daily_post` 會發兩則限動，IG 刪不掉。
- 改時間要同時改 `scheduler_worker/worker.js` 的 `SCHEDULE` 與 `wrangler.toml` 的 `crons`，
  只改一邊會**靜默失效**（對不到 key 就什麼都不做也不報錯）。README 有交叉檢查指令，
  會一併檢查「有沒有時段沒 cron 打得到」「有沒有同一分鐘重複觸發」「有沒有時段沒人稽核」。
- ⛔ **cron 的 `:30` 一律交給 `*/30` 那條**。別的條目再放 `:30` 會在同一分鐘送出兩次
  scheduled 事件——稽核推兩則通知、留言回覆跑兩次。
- 週期性任務寫在 `SCHEDULE` 的值裡：`{ wf, dow: 1 }` 只在 UTC 週一、`{ wf, dom: 1 }` 只在每月 1 日。
- 稽核分兩輪（UTC 02:30 查台灣早上那批、12:30 查下午兩支＋留言回覆）。
  **只查已經過去的時段**——同一輪查還沒到的任務會每天誤報一次。
- `schedule_watchdog` **已退休**：它靠讀 workflow 的 cron 判斷誰該跑，現在讀不到任何 cron。
- 驗證：`curl -H "Authorization: Bearer <NOTIFY_TOKEN>" https://liam-scheduler.lien2fish.workers.dev/selftest`

⚠️ **時間點刻意避開整點與 :00/:15/:30/:45**（2026-08-27 調整）——這個習慣在 Worker 上已不必要
（Cloudflare 準時），但改回整點沒有好處，維持現狀即可。

| Workflow 檔案 | 任務 | 排程 |
|--------------|------|------|
| `daily_post.yml` | IG+FB 每日發文。**2026-08-28 起單雙日交替**：奇數日出解說動畫（`instagram/explainer_video.py`：`zh-TW-YunJheNeural` 男聲旁白＋逐句字幕），偶數日出原本的靜態卡片。**2026-09-06 起插圖改分件生成**：Claude 在 JSON 給 `layers`（背景／中景／前景各一件），各層依 `motion` 各自運動——`water` 緩流＋折射、`seaweed` 底端固定往上擺、`swim` 橫向游動＋尾擺、`drift` 上升、`still` 幾乎不動。⛔ **不會自己移動的東西不准給 swim/drift**，swim 素材必須畫成朝左（畫面由右往左游）。⚠️ **從單張插圖切圖層行不通**（實測單一連通塊佔前景 90.7%），所以要分件就得一開始分開生。三道防呆任一不成立即退回單張：題材沒前後景 Claude 不給 layers／結構不合格／任一件切不出白底。**先試分件、成功就不生單張**，順序顛倒會白花一張錢。⛔ **辨別型題目一律退回靜態圖**（分類或內容關鍵詞命中）——AI 插圖畫不出辨別特徵，配錯圖比沒圖更糟。影片出任何差錯也退回靜態圖並推 LINE。⚠️ 字型要走跨平台偵測，寫死 macOS 路徑在雲端會全滅。**FB 粉絲專頁限動 2026-10-28 起改走專頁 `photo_stories`／`video_stories`**（原 `cross_post_ids` 從未生效），專頁 token 用 IG_TOKEN 現換；FB 失敗只推 LINE、不影響 IG | 每天 08:37（2026-08-28 Lien 指定，原 08:07）|
| `ig_comment_reply.yml` | IG 留言自動回覆 | **每 30 分鐘**（2026-08-28 從 */5 降頻）。⚠️ */5 每天該跑 288 次、實測只跑到 24 次；08-27 起整個 repo 的排程一起被降到幾乎不觸發，高頻排程是最可疑的原因。**不要改回 */5** |
| `ig_story_teaser.yml` | IG 限動 Reels 預告（從已發布 Reels 剪 3 秒＋「Reels完整版～」，30 天不重複） | 每天 18:08（接 Reels 18:00） |
| `ig_reel_scheduled.yml` | **IG Reels 預約發布**（2026-10-28 建）。Graph API 沒有 publishAt，所以影片放 R2 `ig-reels`（亂數檔名、45 天自動刪）、清單放私人 repo `liam-workspace/ig_schedule/queue.json`，到期才發。本機排程：`python3 instagram/reel_schedule.py add 影片.mp4 發文案.md "YYYY-MM-DD HH:MM"`（只收 :00／:30），另有 `list`／`cancel <id>`／`probe <id>`（只轉檔不發布）。**預設同步發 FB 粉絲專頁 Reels**（`--no-fb` 只發 IG），走專頁自己的 `video_reels` API、專頁 token 用 IG_TOKEN 現換；FB 失敗只通知不影響 IG。⚠️ **不要用 `cross_post_ids`**——`daily_post` 帶著它跑了兩個月，10-28 查專頁一則限動都沒有。⛔ 呼叫 IG 前先把狀態推上 repo，推不上就不發；超過 2 小時不補發；任何錯誤不自動重試、推 LINE。發完抓回來比長度，再經 Worker `/r2/delete` 刪檔（Bearer NOTIFY_TOKEN）。⚠️ R2 的公開網址會擋 urllib 預設 UA（403） | 每 :00／:30（`EVERY_30MIN`）|
| `gmail_automation.yml` | Gmail 清理 + 新聞摘要 | 每天 08:13。**2026-09-03 起清理報告改寄 Email 不 commit**——報告列出各寄件者清了幾封，某銀行 >0 就等於對外證實是該行客戶，而 repo 是 public。只有新聞摘要與其 PDF 進版控 |
| `notion_monthly_report.yml` | **炘和月報**（2026-11-16 起跑 `xinhe_crm/monthly_report.py`：上月個人銷售＋炘和訂單，依營業線、分個人／公司，報表頁建在炘和主頁下；`--dry-run` 只印不建）| 每月 1 日 08:57（以下為鉅鑫版舊紀錄：**2026-07-02 修**：CRM 於 06-26 整併後，`notion_crm/monthly_report.py` 原引用不存在的 `DB["sales"]` 且欄位名對不上，已改讀「全品牌銷售紀錄」統一DB `38bf4149-a6aa-81db-9b89-c47410857a2c`，欄位＝金額/出貨日期/客戶名稱）|
| `market_daily.yml` | 每日股市全面分析報告（舊版，Gemini）| 每天 **12:07**（台灣），自動 commit 報告。**2026-11-12 起與新版平行跑 10 個交易日，比對沒問題就停** |
| `market_evening.yml` | **台股盤後日報**（2026-11-12 建，與 Codex 討論定案）。數字全由程式算：證交所官方收盤／法人／融資／估值＋Yahoo 歷史與海外；隔日與 5 日收盤區間用波動調整後的歷史分布，`market/forecast_log.json` 每天結算命中率；分批燈號（年線／外資／費半）。**公開版** `reports/盤後日報_*.md` 不含持股；**私人版**（持股來自 Secret `MARKET_HOLDINGS`）只走 Email PDF＋Notion「📊 台股盤後日報」；燈號改變才推 LINE。⚠️ 不可把持股寫進 config 或公開報告。重跑同一天不會重複寄（`delivered` 紀錄） | 每天 21:37（融資約 21:00 公布，最多再等 60 分）|
| `market_morning.yml` | **台股早盤修正**：依昨夜費半修正今日收盤區間，推 LINE 一則。基準用晚報記下的官方收盤（Yahoo 常晚一天）| 每天 08:41（休市日自動跳過）|
| `seafood_prices.yml` | 漁獲市場行情追蹤 | 每天 09:37 |
| ~~`yt_comment_monitor.yml`~~ | **2026-09-02 停用**：功能被 `yt_channel_report` 的留言區塊涵蓋（且日報看全部影片、不只 Shorts）。兩支各自通知同一批留言＝同一則收兩封信。保留 `workflow_dispatch` 當後路 | 已從 Worker 排程移除 |
| `yt_comment_reply.yml` | **YouTube 留言自動回覆**（只剩連老闆；**甜點頻道與金錢怪物 2026-10-28 取消**，profile 保留）。只回知識與閒聊，價格／訂購／到貨沿用 IG 的 `NEEDS_HUMAN` 護欄留給人工。⚠️ 判斷「回過沒有」是問 API 這串底下有沒有本頻道的回覆，**不用狀態檔**——狀態檔一遺失就整批重回，而 YouTube 回覆刪不掉。⚠️ 輸出端另有護欄：產季／價格／到貨黑名單、不得冒出留言沒提到的品項名、不得有數字（首次實測三則全部編產季）| **每小時一次**（掛在 `*/30` 的 `:00`）|
| `policy_expiry_check.yml` | 產險保單到期提醒 | 每天 08:17，自動 commit 報告|
| `life_visit_reminder.yml` | 壽險客戶固定拜訪提醒（**2026-11-16 起讀炘和客戶中有「保單類型」的人**，拜訪後在炘和客戶填「上次拜訪日」）| 每天 08:43，讀Notion算下次拜訪日，本週到期Email（**無commit，客戶個資只走Email**）|
| `birthday_reminder.yml` | **炘和客戶生日提醒**（2026-11-16 起讀炘和客戶，含保險客戶；勾「拒絕行銷」者跳過）| 每天 08:23，未來7天內生日則Email（含歲數，無commit）|
| `repurchase_reminder.yml` | **炘和客戶回購提醒**（2026-11-16 起讀炘和客戶「最後下單日」；LINE 行動隊列挑未下單者；勾「拒絕行銷」者一律跳過）| 每天 09:07，超60天未回購則 Email（**2026-08-21 起無commit，客戶個資只走Email**——原本每天 commit 報告，已累積 56 份含姓名與手機的報告在公開 repo）|
| `xinhe_morning_brief.yml` | **炘和業務晨報**（2026-12-09 建）：讀 Notion「炘和開發名單」＋炘和客戶＋個人銷售，推 LINE 一則（今天找誰＋開場白對話框＋超過 7 天未收款＋8 萬門檻）。LINE 回 `/聯絡 姓名 內容 下次M/D` 更新名單。**不 commit**（含客戶姓名電話）| 每天 08:07 |
| `weekly_revenue_sprint.yml` | 營收衝刺週報（本週壽險該接觸名單＋話術：A組未來14天生日切入、B組壽產保單健檢每週輪替6位；**2026-11-16 起讀炘和客戶中有保單類型者，勾「拒絕行銷」者跳過**。話術 11-16 改炘和版：談保單只說「我是連傳正」（炘和不經手保險），海鮮只說「跟龜吼在地共捕漁船長期合作」，不放折扣）| 每週一 08:03，Email（**無commit，客戶個資只走Email**）|
| `yt_auto_post.yml` | YouTube 自動影片（宇宙/古文明未解之謎，無人臉，頻道=The Unknown Hour；Shorts 週二/五、長片週日）| ⛔ **2026-09-06 起頻道停止上傳**（Lien 決定，長片與 Shorts 都停，**等新機到手再討論方向**）。程式、skill、workflow 全部保留。**兩道閘**：① Worker 的 `SCHEDULE` 與 `AUDITS["02:30"]` 移除 02:07（09-05，**要 `wrangler deploy` 才生效**）② workflow 加 `confirm` 輸入，job 條件 `confirm == 'yes'`——Worker 的 dispatch 只送 `{ref:"main"}` 不帶 inputs，所以**即使 Worker 沒部署也不會再產片**。手動要出：Run workflow 填 `yes`。停的依據：開台 66 天只到 11 訂閱／2,738 觀看、近 19 天 +1 訂閱、留言全 0、與五品牌零關聯；同期泥馬的真心話開台 20 天就 5,431 觀看 |
| `yt_channel_report.yml` | **三個頻道**每日表現日報：The Unknown Hour／連老闆-產地到餐桌／泥馬的真心話（2026-09-02 擴充）。含觀看・讚・留言數與新留言。三個頻道**依序跑在同一個 job**——並行會在 commit 那步互相 rebase 打架；狀態檔與報告檔用 `YT_REPORT_PROFILE` 區隔 | 每天 08:33 |
| `claude_task_runner.yml` | Claude 任務讀取器（列出GitHub Issue中標記`claude-task,pending`的待辦） | 手動觸發（workflow_dispatch） |
| `rotary_birthday_reminder.yml` | 中城網路扶輪社社友生日提醒（剛好前14天Email一次；資料=私人repo `liam-workspace/rotary/中城網路社友通訊錄.json` 71位，用`WORKSPACE_PAT` checkout，**個資不進公開repo、無commit**） | 每天 08:27|
| `festival_reminder.yml` | **節慶送禮備料提醒**（13 個商業檔期，節前 60 天寄 Email，含品項／客單價／三品牌火力；春節 120 天、中秋 90 天、端午 75 天另在各自備料起點多一封，一年 16 封）。資料表＝`festivals/festivals.json`。農曆走 `lunardate==0.2.2`，**每次執行先拿 6 個官方公告日期自我驗證，對不上就寄 🔴 警告信並讓 run 變紅、不寄任何提醒**。⚠️ 觸發是「剛好命中那一天」不是「≤」，漏跑就補 `workflow_dispatch`（只寄給自己，補跑安全）。⚠️ 冬至是節氣不是農曆日，以 12/21 近似。`festival_today` 輸入可模擬任一天實際寄信驗證 | 每天 08:29 |
| `token_expiry_check.yml` | **IG／FB／Notion 金鑰失效與到期檢查**（2026-09-10 納入 Notion）（不寫死日期，每天問 `debug_token` 實際狀態；剩 30/21/14/10/7/5/3/2/1 天時提醒，失效或缺權限則 🔴 並讓 run 變紅）。**Email＋LINE 雙通道**，通知內容依實際壞掉的項目分流（影響範圍與修法提示各自對應）。⚠️ **Notion 那段一定要實際打資料庫**——只驗 secret 有效抓不到「integration 還在但被移出頁面」那種死法（`users/me` 回 200、業務查詢全 404）| 每天 08:47 |
| `weekly_review.yml` | **AI 工作週報**（上週做了什麼＋可精進＋自動化健康＋下期建議，Email 附正式 PDF）。資料＝私人repo `daily/` 工作日誌＋公開repo git log＋Actions runs API＋`TODO.md` diff；**報告只進私人repo `liam-workspace/reviews/`，不進公開repo** | 每週一 08:53（錯開 08:03 營收週報）|
| `schedule_watchdog.yml` | **已退休，下面是留給日後復活用的說明。** 排程巡邏（GitHub 的 schedule 會誤點、負載高時整次跳過。檢查今天該跑的有沒有跑，超過 2 小時寬限仍沒跑就自動 `workflow_dispatch` 補觸發，並回頭確認真的多出一次 run 才算成功）。⛔ **`daily_post`／`ig_story_teaser`／`yt_auto_post` 只通知不補跑**——自動補跑等於自動對外發布，發出去 API 刪不掉。時間表直接讀各 workflow 的 cron，改排程不用同步兩邊。⚠️ **巡邏自己也會被延遲**——若在 08:19 之前才執行，代表這輪是前一天被延到跨夜的班次，會改查「昨天」並**只通知不補跑**（隔夜才觸發只會產出對不上日期的東西）。2026-08-28 修：20:19 那班延到隔天 06:17 才到，原本會去查新的一天而回報「都跑了」，前一天的漏跑沒有任何一輪查過 | **2026-08-29 退休**（保留 `workflow_dispatch` 當後路）|

### GitHub Secrets 總覽
| Secret | 用途 |
|--------|------|
| `ANTHROPIC_API_KEY` | Claude API Key。2026-06-26 新增，Console 已儲值（**預付制、非訂閱**，與 Claude Code 訂閱是兩筆帳）。**2026-09-10 已輪替一次**（舊金鑰已於 Console 刪除），本機備份於 `config/.anthropic_key`。四處在用：IG 發文文案＋畫圖 prompt（`instagram/generate_post.py`，**Sonnet 5**）、YouTube 影片腳本（`youtube_auto/generate_script.py`，**Sonnet 5**）、AI 工作週報（`scripts/weekly_review.py`，**Sonnet 5**，每週一次約 6K token）。手機助理（Haiku 4.5）已寫好但**未接通、不計費**。模型常數 `CLAUDE_MODEL` 在各腳本頂端。⚠️ **Sonnet 5 起 `content[0]` 可能是 thinking block**，解析回應一律遍歷找 `type == "text"` |
| `GEMINI_KEY` | Gemini AI Key（claude-workspace-495009，**2.5-flash** 模型）。**注意：實為免費額度，未開通Cloud Billing**（2026-06-23實測證實，`2.5-flash`限20次/天、`2.5-pro`免費額度0），所有共用此Key的自動化共用同一日額度池，理論上會互搶額度 |
| `OPENAI_API_KEY` | OpenAI 生圖（IG 插圖＋YouTube 場景圖），`gpt-image-2`（**2026-09-05 從 `gpt-image-1-mini` 遷移**，舊模型 2026-12-01 停用）。2026-08-06 設定，預付制需儲值。本機備份於 `config/.openai_key` |
| `HF_TOKEN` | （已停用）Hugging Face FLUX→Pollinations→OpenAI，兩任前身皆因免費額度取消而汰換 |
| `IG_TOKEN` | Instagram Graph API（到期 2026-07-16）|
| `IG_ID` | Instagram 帳號 ID |
| `FB_PAGE_TOKEN` | Facebook Page Token（`expires_at`＝0，但**「永不過期」不等於不會失效**——2026-08-25 隨 user session 被作廢一起死掉。用 user token 打 `GET /{page-id}?fields=access_token` 重簽即可。⚠️ 目前**沒有任何腳本真的用到它**，FB 跨發走 IG 的 `cross_post_ids`）|
| `FB_PAGE_ID` | Facebook Page ID |
| `GMAIL_CLIENT_ID` | Gmail OAuth |
| `GMAIL_CLIENT_SECRET` | Gmail OAuth |
| `GMAIL_REFRESH_TOKEN` | Gmail OAuth |
| `NOTION_TOKEN` | Notion API Token（internal integration secret，`ntn_` 開頭）。**2026-09-10 整個 integration 被刪除導致全部 401**，已重建並輪替；本機備份於 `config/.notion_token`。⚠️ **授權靠父頁面繼承**——只要把 integration 連上「鉅鑫管理顧問 CRM」，底下客戶總表／銷售紀錄／壽險名單／庫存／漁獲行情／市場日報全部涵蓋，不必逐個資料庫連。⚠️ **Cloudflare Worker 也有同一把**，只換 GitHub 會讓 LINE 助理的 `/客戶` `/庫存` 靜默失效 |
| `XINHE_NOTION_TOKEN` | **炘和專用** Notion 金鑰（2026-11-16 建，integration「炘和助理」，只連「炘和管理顧問」頁＋「個人銷售」）。同一把也在 Cloudflare `liam-assistant`（LINE 建單）與本機 `config/.xinhe_notion_token`——**輪替要三處一起換**。用在：回購／生日／壽險拜訪／營收週報／月報 5 支 workflow。⛔ 不可改用鉅鑫的 `NOTION_TOKEN` |
| `YT_API_KEY` | YouTube Data API v3 金鑰（無到期問題；連老闆留言通知＋The Unknown Hour 頻道日報共用）|
| `YT_CHANNEL_ID` | YouTube 頻道 ID（連老闆-產地到餐桌）|
| `YT_OAUTH_CLIENT_ID` / `YT_OAUTH_CLIENT_SECRET` / `YT_OAUTH_REFRESH_TOKEN` | The Unknown Hour 自動上傳 OAuth（scope youtube.upload，同意畫面已發Production不過期）2026-06-29設 |
| `GMAIL_APP_PASSWORD` | Gmail App 密碼，供 YouTube 留言通知＋頻道日報＋回購提醒寄信用 |
| `LINE_NOTIFY_URL` | liam-assistant Worker 網址，供 `line_assistant/notify.py` 推 LINE（2026-08-25 新增）|
| `LINE_NOTIFY_TOKEN` | 與 Worker secret `NOTIFY_TOKEN` 同值。**2026-08-25 輪替過一次**（舊值沒留存，當時無人使用）|
| `WORKSPACE_PAT` | 存取私人 repo `liam-workspace` 的 PAT。**與 keychain 的主 PAT 是同一把**（scope `repo`+`workflow`、四個 repo 全可讀寫、永不過期）——**爆炸半徑不只一個系統，詳見 `secrets-ops`**。⚠️ **2026-09-06 已輪替一次**（舊值曾以明文出現在 remote URL 與對話紀錄，已撤銷）；本機 remote 不再內嵌憑證，一律走 keychain。用途：扶輪社生日提醒 checkout 個資、YouTube 自動影片 checkout 授權配樂（`assets/bgm/`）、hyperframes 試算取衛星影像素材 |

---

## 手機助理（LINE，2026-08-24 上線）

✅ **已接通並實測可用。** Cloudflare Worker `liam-assistant`
（`https://liam-assistant.lien2fish.workers.dev`），LINE 官方帳號「Liam 助理」，
白名單只認 Lien 一個 LINE user ID。前身是 Telegram 版，帳號無法使用而改接 LINE；
資料夾 `line_assistant/`（原 `telegram_bot/`，2026-08-24 改名，實測沒有任何腳本 import 它）。

**部署與維運在 `line_assistant/README.md`**，導入客戶的流程與定價在 `line_assistant/導入手冊.md`。

⚠️ **程式碼不含商業資訊。** 身分、品牌、Notion 欄位、workflow 清單全部在
`line_assistant/profile.js`（範本＝`profile.example.js`）。要改助理的語氣、加減功能、
換欄位對照，**改 profile.js，不要改 worker.js**。沒設定的區塊會自動關掉對應的
工具與指令。

⚠️ **`wrangler secret put` 不能在 Claude Code 的對話框裡跑。**
那裡沒有互動終端機，互動提示讀到空值也照樣印「✨ Success」，
結果是 secret 存成**空字串**而毫無徵兆（2026-08-24 因此卡了三輪）。
一律開 Terminal.app 跑；或非互動地用 `printf '%s' "$(tr -d '\r\n' < 檔案)" | npx wrangler secret put NAME`。

⚠️ **LINE 額度**：reply（對話回覆）不計額度、無上限；push（`/notify` 推播）
計入輕用量方案的 **200 則／月**。推播只接失敗警報與需要決策的事。

| 項目 | 說明 |
|------|------|
| 程式 | `line_assistant/worker.js`（單檔，raw fetch，無 npm 依賴，同 `travel_worker` 風格）|
| 指令 | `/客戶 /買 /庫存 /待辦 /筆記 /跑 /查`（簡寫 `/c /s /i /t /n /r /k`）|
| `/查` | 查 16 個排程任務健康度，純唯讀。含「**不穩定**」分類——只看最後一次的話，時好時壞的任務會顯示成正常（月報最近 5 次失敗 3 次就是這樣被漏掉的）|
| ⛔ 保護 | **`/跑` 不接受會對外發布的四個任務**（IG發文／IG留言回覆／限動預告／YouTube影片）——斜線指令不經過 AI、沒有確認步驟。要發走自然語言或電腦 |
| 推播 | `line_assistant/notify.py` — 任何腳本 `from line_assistant.notify import notify` 即可用；**未設環境變數時靜默跳過**，不會弄壞既有流程。⚠️ **2026-08-25 修**：原本用 urllib 預設 User-Agent，**被 Cloudflare 回 403 擋掉**，而 `silent_fail` 會把它吞掉——等於推播從來沒送出去過也不會有人發現。已改送 `User-Agent: liam-notify/1`。⚠️ `/notify` 連打會被限流（回 500／連線中斷），測試要隔開 |
| 能做 | 記待辦、口述存知識庫（含語音轉文字）、查客戶／銷售／庫存、接收自動化推播 |
| **兩種模式** | **斜線指令**（`/客戶` `/買` `/庫存` `/待辦` `/筆記`，含 `/c /s /i /t /n` 簡寫）直達 Notion／GitHub，**零 API 成本**；**自然語言與語音**才走 Claude。日常九成操作免費，**估**月費約 NT$10（2026-08-24 上線，尚未累積實際帳單）|
| 建訂單 | **2026-11-16 起可以，記炘和**：打「訂單」拿格式→填好傳回→確認卡→ `/確認` 才寫，不經過 AI。寫 Notion「個人銷售（未開發票）」＋「炘和客戶」，金鑰用 `XINHE_NOTION_TOKEN`（⛔不用鉅鑫那把）；回電腦跑 `/usr/bin/python3 tools/xinhe_line_orders_sync.py`（加 `--apply` 才寫）補進桌面個人帳務表。⚠️ homebrew 的 python3 沒有 openpyxl |
| 不做 | 跑腳本、剪片、送印 |
| 白名單 | 只認 `LINE_USER_ID`，其他人傳訊息一律靜默忽略。**兩道驗證皆 fail closed**（簽章＋user ID），26 項邊界測試涵蓋 |
| 知識庫 | 寫進私人 repo `liam-workspace/knowledge/{seafood,wine,tea,business,misc}/` |

⚠️ **模型**（成本為估算，尚未累積實際帳單）：`wrangler.toml` 的 `MODEL` ＝ `claude-haiku-4-5`。
每則固定輸入 1,683 token（工具定義 1,179＋system 504）。**換模型只改那一行**——
`effort` 參數由 `worker.js` 的 `EFFORT_OK` 正則自動開關（Haiku 4.5／Sonnet 4.5 收到 effort 會 400）。
知識筆記整理品質變差就升 `claude-sonnet-5`，判斷訊號見 README。

**三個庫存 DB 的欄位名互不相同**（鑫酒藏無「單位」、鑫海產叫「數量單位」、
價格分別是進價／零售價／進價），`worker.js` 的 `INV_FIELDS` 各給一組對照。
**不要假設三個品牌欄位一樣**——2026-08-24 就是這樣讓 `/庫存` 印出一片空白。

**日後可考慮**：LINE 官方帳號能直接對客戶開放，變成訂單與詢問的入口。
但那要獨立的 prompt 與工具集，**不可與私人助理共用同一條路徑**（工具查得到客戶資料）。

---

## 對外發布的 Plugin（2026-08-25 建立）

⛔ **2026-11-02 Lien 決定：暫不開源、不公開給別人用**，兩個 plugin repo 都已改私人。不要主動提議再公開；`liam-ai-agent` 維持公開（改私人會讓 IG 發文的 raw.githubusercontent 素材網址失效，且 Actions 月用量約 4,900 分超過私人免費額度 2,000）。

獨立 repo **`lien2fish/lien-plugins`**（🔒 **2026-11-02 改私人**，MIT），五個 Claude Code plugin：
`line-assistant`／`print-cmyk`／`reel`／`safe-commit`／`voice-clone`。
本機 clone 在 `~/lien-plugins/`。

另一個獨立 repo **`lien2fish/lien-mode`**（🔒 **2026-11-02 建、同日改私人**，MIT）：仿 pstack 形式的工作原則包——`/lien-mode` 入口＋12 條原則＋`fact-gate`＋`second-opinion`，內容取自本檔與 USER.md 的規則、去識別化。本機在 `~/lien-mode/`；lien-plugins 的 marketplace 以 github source 指向它，**只改 lien-mode repo 那一份**。⚠️ 自我介紹寫了品類（海鮮／酒／茶／私廚）但不寫公司與品牌名；個資外洩事件只寫教訓不寫件數。社群預覽圖 `assets/social-preview.png` 要在 GitHub Settings 手動上傳（沒有 API）

```
/plugin marketplace add lien2fish/lien-plugins
```

⚠️ **plugin 版是去識別化過的通用版本，跟 `.claude/skills/` 的原版是兩份東西。**

| | `.claude/skills/`（本機） | `lien-plugins`（公開） |
|---|---|---|
| 內容 | 特定檔名、路徑、客戶資訊——留著才有用 | 只有通用 know-how |
| `safe-commit` | 詳載本專案的外洩事故 | **改寫成不指名的案例**（無 repo 名／公司名／日期）|
| `print-cmyk` | 惜食廚房各面牆、志工表單網址 | 拿掉全部特定資訊 |

**改動要同步時，判斷該進哪一份**：特定細節進本機、通用教訓進 plugin。
散布前一律重跑一次去識別化檢查——`safe-commit` 那份直接散布等於自己公告公司外洩過客戶資料。

---

## 跨裝置存取（電腦＋手機 Claude Code，2026-07-06 建立）

雙 repo 架構，讓手機也能讀改任務/記憶/待辦：

| repo | 可見性 | 內容 |
|------|--------|------|
| `lien2fish/liam-ai-agent`（本 repo）| 🌐 公開 | 任務腳本、tools/、workflows |
| `lien2fish/liam-workspace` | 🔒 私人 | 記憶(`memory/`)、`MEMORY.md`、`DISCUSSIONS.md`(決策摘要)、`TODO.md`、`plans/`、`PHONE_START.md` |

- **敏感資料（客戶/財務/身分證）只進私人 repo**，永不進公開庫；身分證等最高敏感原始檔維持純本機、不進任何 repo。
- 本機 clone：`~/liam-workspace/`；同步腳本 `~/liam-workspace/sync_workspace.sh`（`push`＝本機→repo、`pull`＝repo→本機並先備份）。
- **同步方式＝手動**（2015 Air 記憶體吃緊，不掛 SessionStart 自動同步 hook）。使用者說「手機改過了」→ 跑 `pull`；本機記憶更新後 → `push`。
- **例外：`daily/` 工作日誌自動 push**（`scripts/session_log.py` 的 `push_daily()`，SessionEnd 背景 detach 執行，只 add `daily/`）。週報 workflow 每週一在雲端讀這份日誌，不自動推就會讀到舊資料。失敗一律靜默，不影響 session 結束。
- 手機：claude.ai/code 登入同帳號→授權兩個 repo→開 `liam-workspace` 貼 `PHONE_START.md` 開場提示。
- 詳見 memory `project_cross_device_workspace.md`。

---

## 瀏覽器操作原則

- **一律使用 Safari**：`open -a Safari "URL"`
- **不使用 Playwright Chromium**（除非純粹截圖分析，與登入無關）
- Google OAuth 授權流程：啟動 `python3 /tmp/oauth_capture2.py &`（port 8888）→ 開 Safari 授權 → code 自動寫入 `/tmp/yt_oauth_code.txt`

---

## Claude Code 工具設定（2026-05-24 建立）

### PostToolUse Hook — Python 自動格式化
每次編輯 `.py` 檔案後，自動執行 `black` 格式化。
- black 安裝位置：`/Users/lien/Library/Python/3.9/bin/black`（已加入 PATH）
- 設定於 `~/.claude/settings.json` → `hooks.PostToolUse`

### 自訂 Slash Commands（`~/.claude/commands/`）
| 指令 | 說明 |
|------|------|
| `/morning` | 每日早報（行事曆、Gmail、新聞摘要）|
| `/commit-push-pr` | 自動 add → AI生成commit訊息 → push → 開PR |
| `/verify` | 驗證當前腳本或任務是否正常運作 |
| `/simplify` | 審視並重構程式碼（不改功能，只改結構）|

### Git Worktrees（平行作業）
Boris Cherny 風格的多工設定，`worktree.sh` 管理：

| 快捷指令 | 目錄 | 說明 |
|---------|------|------|
| `cc` / `w1` | `Liam AI agent/`（main）| 主工作區 |
| `w2` | `Liam AI agent/work/2` | 平行任務 2 |
| `w3` | `Liam AI agent/work/3` | 平行任務 3 |
| `w4` | `Liam AI agent/work/4` | 平行任務 4 |
| `w5` | `Liam AI agent/work/5` | 平行任務 5 |

```bash
wt init    # 建立 work/2 ~ work/5
wt list    # 列出所有 worktree
wt clean   # 清除額外 worktree
```

---

## 剪輯短影音／長影音

三套獨立工具：`tools/reel_maker.py`（海鮮實拍）、`tools/music_reel.py`（樂器演奏）、
`tools/dessert_longform.py`（甜點頻道）。**規格、config 寫法、所有地雷都在 `reel` skill**，
要剪片時載入它，不要憑印象動手——三者音訊處理哲學相反，混用會毀掉產線。

渲染前一律先跑 `python3 tools/reel_check.py <config>`，修完 ❌ 才 build。

⚠️**剪片暫存不會自清、會把硬碟塞爆**（2026-08-03 實測）：每跑一次就在系統暫存區
`/private/var/folders/nx/*/T/tmp*/` 留下整套 `seg*.mp4`＋`joined.mp4`＋`.wav`，
三天累積 **394 份共 23.7GB**，把 113GB 磁碟壓到只剩 146MB。連帶災情：**iCloud 會自動
evict Desktop 上的檔案**（志工照片變 `.icloud` stub）、Bash 連寫 output 都失敗。
查用量 `du -sh /private/var/folders/*/*/T`，清完空間一放出來 iCloud 檔案通常會自己回來。

---

## 知識型動畫：兩套工具的分工（2026-09-07 定）

**不是重複的兩套，是兩種不同的內容形態。**

| | `hyperframes_trial/`（HTML＋GSAP） | `tools/knowledge_short.py --insert` |
|---|---|---|
| 產出 | 1 支 30 秒**完整影片**（含旁白、字卡、品牌標記、片尾）| 4~5 段各 4~5 秒的**無字卡圖解片段** |
| 怎麼用 | 直接上傳當 Shorts | **剪進口播影片當 B-roll** |
| 旁白 | edge-tts | 沒有——旁白是 Lien 本人講 |
| 字卡 | 有 | **刻意拿掉**，會跟口播搶注意力 |
| 渲染 | 只能走 GitHub Actions（2015 Air 跑不動）| 本機幾秒出一格 |

```
獨立知識短片  →  HyperFrames   →  直接發 Shorts（不用出鏡）
你的口播影片  →  Python --insert  →  剪進去當示意圖（維持「人在現場講」的識別度）
```

### 🔴 HyperFrames 本機渲染規則（通用，所有產線適用）

⛔ **本機渲染一律走 `tools/hf_render.py`，不要手打 `npx hyperframes render`。**

```bash
python3 tools/hf_render.py <專案目錄> [其他 render 參數]   # 命令列
from hf_render import render; render(pdir)                 # 程式內（先把 tools/ 加進 sys.path）
```

它固定帶三條規則，以後要調整只改這一支：

| 規則 | 做法 | 為什麼（實測） |
|---|---|---|
| 抽格限流 | `HYPERFRAMES_FFMPEG_PATH` → `tools/ffmpeg_gate.py`：抽格同時 ≤2、每個 2 核；x264 編碼（最後合成）限 2 執行緒（2026-11-01 加，原本單一 ffmpeg 吃約 9 核；同日 4→2，4 執行緒滿載約 380% 仍讓無風扇的 M5 Air 發燙。環境變數 `FFMPEG_GATE_ENC_THREADS` 可暫時覆寫）；其餘原樣放行 | HyperFrames 0.8.30 **對每段 `<video>` 同時開一個 ffmpeg、沒上限**。限 2 個後 186 段 42.6 秒、0.5GB |
| 強制 SDR | `--sdr` | 素材（影片或圖片）只要混到**一段** HDR，整支就切成 HDR 分層合成：1 小時 39 分→**17 分**，而且 HDR 版畫面發灰 |
| 限制 Chrome | `--workers 2`（2026-11-04 Lien 指示 3→2，渲染時機身仍發燙）| 預設 auto 會開滿核心數的 Chrome，M5 Air 沒有風扇，長時間滿載會過熱 |
| 限制加速轉檔 | `podcast_wide.speed_up()` 用 `taskpolicy -b` 跑（2026-11-04 起，排到省電核心；這段沒有逾時問題，跟渲染不同），x264 加 `-threads 2`（要放在 `-c:v libx264` 後面；11-01 從 4 降為 2，與合成一致） | 渲染完的 1.2 倍速轉檔是另外直接呼叫 ffmpeg、不經過 hf_render，2026-10-29 單一程序吃到約 9 核、機身發燙。跑到一半要降溫用 `taskpolicy -b -p <pid>` |
| 全部影片工具 | 所有直接呼叫 ffmpeg 的 x264 編碼一律 `-threads 2`（放在 `libx264` 後面）：`tools/` 的 reel_maker／music_reel／dessert_*／reel_outro／overlay_fx／paper_mask／knowledge_short、`finance_shorts/` 的 make_shorts／broll、`design/crab_dm.py`。**新寫的 ffmpeg 呼叫也照這條** | 2026-11-01 Lien 指示「都一起降」：4 執行緒滿載約 380%，無風扇 M5 Air 仍發燙 |
| 電池溫度監測 | 每 30 秒讀一次電池溫度記進 `<專案>/render_temp.log`；**達 40°C 就「停 4 秒、跑 4 秒」間歇暫停整個渲染程序樹，降到 37°C 恢復全速**（`HF_TEMP_LIMIT` 可暫時覆寫）。渲染結束印出最高溫與暫停秒數。中途被中斷會整組結束，不留停住或殘留的 Chrome／ffmpeg（2026-11-06 加） | 2026-11-06 Lien 擔心發熱傷電池。當天實測：循環 16 次、容量 100%，這幾週含渲染的電池最高溫 38°C；強迫降溫的成品與正常版 SSIM 0.999。不整段停住是因為 hyperframes 有 10 秒逾時 |
| 渲染中不睡眠 | `hf_render.render()` 與 `podcast_wide.speed_up()` 開始時呼叫 `stay_awake()`：`caffeinate -i -s -w <本程式>`——閒置不睡、插電蓋上螢幕也不睡；本程式結束或當掉就自動恢復平常的休眠設定（2026-11-24 加）。⚠️ **沒插電又蓋上螢幕還是會睡**（系統硬性規定），渲染會暫停、掀開後接著跑。長渲染開始前先確認有沒有插電，沒插電就先提醒 Lien | 11-24 gt-01 轉速時電腦用電池閒置睡著，12:05～13:25 整段停住。插電蓋上可以，但別悶在包包裡（無風扇，溫度保護會讓渲染變慢） |
| TTS／Whisper 低優先 | 克隆配音（`tts.py`、`say.py`、`fix_vo.py`）與 Whisper 回聽（`check_vo.py`、`check_say.py`）一律 `taskpolicy -b python3 ...` 跑。⚠️ **渲染不要加**——`hf_render.py` 掛 `taskpolicy -b` 會讓 hyperframes 檢查逾時（navigation timeout 10 秒） | MLX 跑在 GPU、沒有執行緒參數可限；2026-11-01 tw-03 一次產 93 句加回聽，Lien 反映電腦變燙 |

**事件經過（2026-10-27）**：金錢怪物 es-01（186 段 b-roll）渲染時開到 130 個 ffmpeg、吃掉 36GB，整台兩度強制重開。
Activity Monitor 會把子程序算在終端機頭上，所以看起來像「cmux 吃了 30 多 GB」。跟 Codex 無關。

- 已接上：`finance_shorts/` 的 `build.py`、`slides.py`、`podcast.py`、`podcast_wide.py`；`proposal_video`、`collab_video` 產生的 `package.json` 裡的 `render`。各集的舊試做 `render.py`（`mw-01-*`）沒有改
- 渲染一律背景跑；**崩過一次不要原樣重跑**，先查 `/Library/Logs/DiagnosticReports/JetsamEvent-*.ips`
- `pkill` 主程式殺不到底下的 ffmpeg／Chrome 子程序，中止渲染要連子程序一起清
- 驗收：`ffprobe -show_entries stream=color_transfer` 要是 `bt709`
- 雲端 workflow `hyperframes_trial.yml` 不受影響（跑在 GitHub runner 上）

⛔ **不要因為「看起來重複」就砍掉其中一套。**
⛔ **`knowledge_short.py` 的 `vessel-02` 已停用**——它把 AI 生成的「衛星風格」圖
配上「這是從太空拍下來的」旁白。已由 HyperFrames 版（真實 NASA VIIRS 影像）取代。
理由寫在腳本的 `BLOCKED` 裡，四個入口都會擋。

---

## 開發原則
- 所有檔案操作預設在此資料夾進行
- 不寫不必要的註解，程式碼命名清楚就是最好的說明
- 不過度抽象化，解決當下問題為主
- 不加多餘的錯誤處理，除非是真實的邊界情況

## 回覆風格
- 直接給結論，不囉嗦
- 商業分析附具體數據與建議
- 文案符合高端品牌調性
- 表格優先於長段文字

# 行為解碼 Behavior Decoded · paper-shorts

這個 repo 讓 AI 自己經營一個頻道，不需要人工審核：

- **短片**（每天）：每天挑一篇「用計算方法研究人類行為」的新論文，做成中文、英文兩支直式短影音，台灣晚上 7 點上到 YouTube Shorts、Instagram Reels 和 Threads。
- **長片 Behavior Decoded Tonight**（**暫停中**，原本每週五）：主持人 Kai 和來賓 Anne 的深夜脫口秀，5–8 分鐘講一篇論文，上到同一個 YouTube 頻道，見 [podcast/README.md](podcast/README.md)。
- **把關**（取代人工審核）：另一個 Claude 對照論文逐句查核腳本；影片做好後檢查長度、聲音、黑畫面，再抽畫面給 Claude 看（字被切掉、缺字、語言錯、數字和腳本不符、角色或畫面壞掉）。任何一關沒過，那天就不上片，並開 issue 通知你。
- **自由發文**：每天由 Claude 決定要不要發，把已經做過的論文接上時事或補充重點：Threads 純文字（每天最多 2 則）、IG 圖文輪播（每週最多 3 則）。同樣先查核、圖片先給 Claude 看過才發。
- **股市篇串文**（行為解碼・股市篇）：把股市當成一個巨大的人類決策資料庫，每天三則 Threads 純文字：08:00「📈 盤前心理學」講一個研究發現或偏誤；12:00「🏭 產業前沿」講一篇前沿技術論文對產業可能的影響（只講技術和產業，不點名公司），或一篇研究技術分析到底有沒有用的論文；21:00「🌙 盤後研究室」換個角度講早上那篇研究（或把當天大盤新聞標題接到研究上）。用 Sonnet 寫，每則花多少錢記在 `data/stock_history.json` 和決策紀錄，run 的 Summary 會顯示當天累計。每則都根據真實論文（台灣全市場交易資料、Robinhood、注意力與情緒研究等），先查核再發，第一則回覆附出處。**只做教育、不給投資建議**：不提個股、代號、ETF，不喊買賣、不預測行情，每則結尾附「研究分享，不是投資建議」。
- **經營**：每支影片底下第一則留言附論文 citation；每 4 小時自動回覆留言（每次都會通知你檢查結果）；每天讀後台數據（觀看、觀看時長、留存、新增訂閱、IG／Threads insights），每週由 Claude 寫經營策略，選論文、寫腳本和自由發文時會參考；每篇為什麼發都記在 [`data/decisions.md`](data/decisions.md)；每週 Claude 拿過去的決策對照實際成效自我檢討，寫成「學到的教訓」，之後做決定時會先找出類似的過去貼文和它們的成效再決定。

The channel runs itself with no human review: daily shorts and a weekly English talk show, each script fact-checked against the paper by a second Claude pass and each video checked by Claude looking at its frames, with comments answered every 4 hours and channel analytics read daily to steer what comes next.

## 流程 How it works

| 步驟 | 做法 | 程式 |
|---|---|---|
| 選論文 | arXiv（cs.SI、cs.CY、physics.soc-ph、econ.GN、cs.HC）＋ Nature Human Behaviour、Nature Computational Science、PNAS、Science Advances、EPJ Data Science、Journal of Computational Social Science 的 RSS，去掉做過的，由 Claude 挑一篇；也讀本週新聞頭條（台灣、美國、科技、科學），品質相近時優先挑和時事有關的；也會參考後台數字、每週策略和觀眾回饋，但只在品質相近時當作參考 | `shorts/papers.py`、`shorts/news.py` |
| 寫腳本 | Claude 讀論文全文 PDF（arXiv，或透過 Unpaywall 找到的開放取用版本；讀不到全文的論文不選），寫 6–9 個場景，每句都有中文旁白和英文字幕，並指定畫面類型；有連到時事時，開場從那則新聞切入（只講到標題的程度，不編細節）；後台數字、策略和觀眾回饋只用來調整怎麼講（開場、哪裡講慢一點），不改論文內容 | `shorts/script.py` |
| 腳本格式 | 兩種輪流（`SCRIPT_FORMAT`，預設 `alternate`：台灣日期單數日用 answer_first、雙數日用 classic，方便比較）。**answer_first**：第一句就講研究發現（附數字或對比），接著講「他們怎麼知道的」，沒有「誰做的研究」那一幕（出處在說明欄和第一則留言）。**classic**：原本的順序（問題 → 研究出處 → 方法 → 發現）。兩種的長度都是「故事需要多長就多長、不灌水」，上限是 playbook 的 `max_seconds`（預設 120 秒，可用 `MAX_SECONDS` 覆蓋）。設成 `answer_first` 或 `classic` 可固定一種；後台數據每支短片都標了 `format` | `shorts/script.py` |
| 配音 | 中英文都用 Gemini 3.8 Flash TTS 的 Achird（和脫口秀主持人 Kai 同一個聲音）；Gemini 失敗時整支改用備援聲音（有 `GOOGLE_TTS_API_KEY` 用 Google，沒有用 Edge）；再疊一層程式產生的背景音 | `shorts/tts.py` |
| 畫面 | 依頭像配色的「資料軌跡」風格：人群點陣、網路擴散、步驟流程、長條、時間線、散佈圖、對比卡，逐格繪製後用 ffmpeg 輸出 1080×1920 | `shorts/visuals.py`、`shorts/render.py` |
| 查核 | 另一個 Claude 對照論文逐句查核（數字、因果說法、中英文一致、時事連結），有問題就改，最多兩輪；還不過就那天不上片 | `shorts/script.py` `fact_check` |
| 看畫面 | 每種語言抽 8 張畫面給 Claude 看，有明顯問題就不上片（`VISUAL_CHECK=off` 可關掉） | `shorts/look.py` |
| 上傳 | 影片先放到 GitHub Release，IG 和 Threads 從那個網址抓；YouTube 直接上傳並標示 AI 生成內容 | `shorts/publish/` |
| 留言 | 一般問答／稱讚：用留言者的語言根據論文摘要回覆；垃圾留言：隱藏；敏感或學術爭議：不回覆，私下通知（長片和自由發文的留言也一起處理）。值得參考的回饋（想看的主題、看不懂的地方、有趣的角度）由 Claude 改寫成一句摘要存到 `state` 分支 `feedback.jsonl`（不存原文和留言者），選論文、寫腳本和自由發文時會參考 | `shorts/comments.py` |
| 後台數據 | 每天讀所有貼文的數字存到 `state` 分支 `analytics/`（`report.md` 可直接看），每週 Claude 寫 `strategy.md`，選論文和寫腳本時會讀；舊的策略都留在 `strategy_log.md` | `shorts/analytics.py` |
| 自我檢討 | 類似 RAG 的記憶：每篇貼文的決策（論文、標題、開場句、為什麼選、時事）和之後的成效（各平台觀看、看完比例、新增訂閱、觀眾回饋摘要）合在一起，和同類貼文的中位數比較（發文未滿 3 天不評）。選論文、寫腳本、規劃自由發文和脫口秀前，先檢索最相似的過去貼文，加上目前最好和最差的幾篇一起給 Claude 看。每週寫策略前，Claude 先自我檢討：上週的策略建議有沒有照做、照做的貼文有沒有比較好，把教訓（附證據和信心程度，不再成立的會標「淘汰」）寫進 `state` 分支 `analytics/lessons.md`，舊的留在 `lessons_log.md`。`python -m shorts recall "主題"` 可看檢索結果 | `shorts/memory.py` |
| 決策紀錄 | 每次發文後重寫 [`data/decisions.md`](data/decisions.md)：每篇短影音、脫口秀、自由發文為什麼發、參考了哪些數據或觀眾回饋（改寫，不引用原文），最新的在最上面 | `shorts/journal.py` |

## 排程 Workflows

| Workflow | 時間 | 開關 |
|---|---|---|
| `revise.yml` | 你在「今晚上片」issue 留言寫修改意見時（不是 OK、也不是「不要上」）自動觸發：Claude 改腳本、重做三支影片，在 issue 貼新版本 | 只有 repo 擁有者的留言會觸發 |
| `suggest.yml` | （目前暫停，只能手動執行）原本週一到週六 19:30（台灣）：找和當天論文相關的中文和英文公開 Threads 貼文，各起草最多 3 則以研究發現為主的留言，寄到你的信箱。**不會自動貼**，你自己決定要不要貼 | 需要 Threads 的 `threads_keyword_search` 權限才會自動找貼文；沒有的話信裡會附搜尋連結和通用草稿 |
| `publish.yml` | 每天 14:00 做影片（含 AI 查核和看畫面）並開「今晚上片」issue；19:00 上中英文（台灣時間）。自動準備只在 13:00–18:30、自動上片只在 18:00–23:30。GitHub 排程若晚到時段外，不會半夜上片；若當天沒準備或已核准的集數還沒上，workflow 會失敗並開／更新通知 issue。手動：`mode=delete` 刪掉某集的貼文，`episode=` 重做某集 | repo variable `AUTO_PUBLISH=true` 才會自動跑。預設不用審核：每天開一則「今晚上片」issue 當紀錄，沒回覆就照常上片，回「不要上」才會擋下。想恢復人工審核，設 variable `REVIEW_REQUIRED=true` |
| `comments.yml` | 每 4 小時（台灣 00:23、04:23、08:23、12:23、16:23、20:23）；每次跑完在「留言檢查紀錄」issue 留一行數字通知你（不含留言內容） | repo variable `AUTO_REPLY=true` 才會自動跑；手動執行預設只分類不動作 |
| `maintenance.yml` | 每週一 | 續期 IG/Threads token 並寫回 Secrets；重新啟用排程，避免 GitHub 60 天無活動自動停用 |
| `podcast.yml` | **暫停中**（原本每週五 04:00 UTC） | 長片 Behavior Decoded Tonight 已暫停：排程拿掉了，程式都保留。要恢復，把 `podcast.yml` 裡兩行 cron 的註解拿掉即可。手動執行仍然可以跑 |
| `analytics.yml` | 每天 09:30（台灣） | 讀所有貼文（短影音、脫口秀、自由發文）的後台數字，存到 `state` 分支 `analytics/report.md`，每週由 Claude 先自我檢討過去決策和成效（`lessons.md`），接著**自己調整頻道策略設定（playbook，見下）**，再寫經營策略（留言數會扣掉我們自己的 citation 留言來看）。每週寫完會把自我檢討、策略設定的變更、策略和數據摘要寄到你的信箱（用 `ALERT_EMAIL_*`）。手動執行勾 `strategy` 可立刻重寫兩者並寄信，只勾 `email` 則直接寄目前的報告 |
| `social.yml` | 每天 11:30（台灣） | 自由發文：Threads 純文字、IG 圖文。repo variable `SOCIAL_AUTO=true` 才會自動跑；手動執行預設只產生草稿和圖片（放 pre-release），不發。上限用 `MAX_THREADS_PER_DAY`、`MAX_IG_PER_WEEK` 改 |
| `stocks.yml` | 每天 08:00、12:00、21:00（台灣）；但受 Threads 每日上限限制（見下） | 股市篇串文：Claude 選研究和角度、根據論文寫、另一個 Claude 對照論文和「不給投資建議」規則查核，再發到 Threads，第一則回覆附出處。repo variable `STOCKS_AUTO=true` 才會自動跑；手動執行預設只產生草稿（顯示在 run 的 Summary），勾 `post` 才會發。研究來源：`data/stock_library.json`（精選經典，可自己加；每天早上那篇會先用 Semantic Scholar 搜一個主題，忙線時改用 Crossref，把 2 篇被引用 30 次以上、跟金融有關的新研究加進來；用滿 3 次的研究和超過 40 篇時最舊的會自動淘汰；可選 secret `SEMANTIC_SCHOLAR_API_KEY`）、arXiv q-fin／econ 近 120 天、頻道期刊 RSS 裡和金融有關的論文 |
| `sample.yml` | 手動，或 commit 訊息含 `[sample]` | 只產生樣片，放在 pre-release，不上傳任何平台 |

**Threads 每日上限**：`THREADS_DAILY_CAP`（預設 2）是整個 Threads 帳號一天（台灣日期）的則數，其中一則留給晚上 7 點的短片，股市篇和自由發文共用剩下的，先發先佔（通常是 08:00 那則股市篇）。超過就跳過，而且在呼叫 Claude 之前就跳過，不花錢。自由發文只用 `PUBLISH_LANGS` 裡的語言（預設只有中文）。

**頻道策略設定（playbook，`shorts/playbook.py`）**：以前寫死在程式裡的策略，現在檢討可以自己改（每 3 天檢討一次，和每週策略分開），改了下一支短片／下一則貼文就照新的做。能改的只有這些：腳本格式（`alternate`／`classic`／`answer_first`）、開場第一句的寫法、方法講多深、結尾（邀請追蹤或接回開場循環播放）、選論文時多看重「跟觀眾日常有關」、偏好和暫避的題材、Threads 每日總則數、自由發文 Threads／IG 的上限、股市篇開哪幾個時段。預設值就是現在的做法；改過的值存在 `state` 分支 `analytics/playbook.json`，每次變更（理由、證據、要看哪個數字、哪天檢討）記在 `analytics/playbook_log.md`，下一次檢討會先判斷上次的改動有沒有用，沒用就改回來。護欄寫在程式裡：任 7 天內最多改 2 項、同一項改完至少 7 天不能再改（改回原值除外）、A/B 測試期間（到 2026-12-02）不能動腳本格式、值一定要在允許範圍內。**永遠不在 playbook 裡**：查核和正確性規則、股市篇「不給投資建議」的規則和聲明、發文語言（`PUBLISH_LANGS`）、發文時間、品牌、帳號和金錢相關設定。你可以隨時接手：repo variable `PLAYBOOK_AUTO=off` 讓它只在信裡提建議、不自動套用；`PLAYBOOK_PINNED=ending,stock_slots`（逗號分隔欄位名）鎖住某幾項；設了 `SCRIPT_FORMAT`、`THREADS_DAILY_CAP`、`MAX_THREADS_PER_DAY`、`MAX_IG_PER_WEEK` 這些 repo variable 時，以你設的為準，檢討也不會去改那一項。`python -m shorts playbook` 列出目前設定和哪些項目現在能改。

開關在 [Settings → Variables](../../settings/variables/actions)：`AUTO_PUBLISH`、`PODCAST_AUTO`、`AUTO_REPLY`、`SOCIAL_AUTO`、`STOCKS_AUTO` 設成 `true` 才會自動跑；`REVIEW_REQUIRED=true` 恢復人工審核；`VISUAL_CHECK=off` 關掉看畫面；`PODCAST_DAY`（0＝週一）和 `PODCAST_HOUR_UTC` 改長片上片時間（預設週五 12:00 UTC＝台灣 20:00）。

## Secrets

| 名稱 | 用途 |
|---|---|
| `ANTHROPIC_API_KEY` | 選論文、寫腳本、查核、看畫面、分類與回覆留言、寫經營策略 |
| `GEMINI_API_KEY` | 配音（Gemini 3.8 Flash TTS，要開付費；免費方案一天只有 10 次） |
| `GOOGLE_TTS_API_KEY` | 選用：Gemini 配音失敗時的備用配音 |
| `YOUTUBE_CLIENT_ID` / `YOUTUBE_CLIENT_SECRET` / `YOUTUBE_REFRESH_TOKEN` | YouTube 上傳、留言和後台數據（refresh token 要有 `youtube.force-ssl` 和 `yt-analytics.readonly` 兩個權限） |
| `PODCAST_YOUTUBE_*` | 選用：長片要上到另一個頻道時才設，沒設就用上面那組 |
| `IG_USER_ID` / `IG_ACCESS_TOKEN` | Instagram Reels 與留言 |
| `THREADS_USER_ID` / `THREADS_ACCESS_TOKEN` | Threads 貼文與回覆 |
| `GH_PAT` | 把續期後的 token 寫回 Secrets；在私人 repo 開通知 issue |
| `ALERT_EMAIL_USER` / `ALERT_EMAIL_APP_PASSWORD` / `ALERT_EMAIL_TO` | 選用：用 Gmail 寄敏感留言通知 |

敏感留言：詳細內容放在私人 repo `paper-shorts-inbox` 的 issue（或 email），再由 Actions bot 在這個 repo 開一則只含連結的 issue，GitHub 才會通知你（自己的 token 開的 issue 不會通知自己）。私人 repo 名稱可用 variable `ALERT_REPO` 改。

有 `GEMINI_API_KEY` 時，短片中英文都用 Gemini 的 Achird（和 podcast 主持人 Kai 同一個聲音）。沒有這把 key 時，才用 repo variable `TTS_VOICE_ZH`、`TTS_VOICE_EN` 設定的聲音（Google 聲音名稱，或結尾是 `Neural` 的 Edge 聲音）。

## 隱私 Privacy

這個 repo 是公開的，所以 Actions 紀錄只會印出數量，不會印留言內容、留言者名稱、token 或完整網址。已處理留言的紀錄存在 `state` 分支，只存雜湊值。詳見 [PRIVACY.md](PRIVACY.md)。

## 本機測試 Local

```bash
pip install -r requirements.txt pytest
python -m pytest -q tests
TTS_PROVIDER=silent python -m shorts make --paper-json tests/fixtures/paper.json --script-json tests/fixtures/script.json
```
需要 Noto Sans CJK 字型（Ubuntu：`fonts-noto-cjk`）和 ffmpeg。

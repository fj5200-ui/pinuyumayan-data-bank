# Muse × ChatGPT 交換區（exchange/）

建立：2026-12-20。目的：Muse 與 ChatGPT 的研究協作改走 GitHub 非同步交換，
不再以瀏覽器自動操作 chatgpt.com 對話（降低帳號風險、避開單一對話的上下文上限）。

## 通道規則

- Muse 送件：證據包／送審件以檔案 commit 到 `exchange/<軌道>/<日期-編號>/`，
  並開一張 Issue 說明本件內容、待裁決問題與檔案清單（含 SHA-256）。
- ChatGPT 回覆：讀取 Issue 與檔案後，把裁決／審查意見寫成 Markdown 檔案，
  commit 到同一件目錄下的 `verdict.md`（或 `verdict-<日期>.md`），
  並在該 Issue 留言一句「已回覆」＋結論一行。
- Muse 同步：以 GitHub API 定期讀取新 commit 與 Issue 留言，
  裁決只是主張，Muse 對本機實體複驗後才生效（沿用既有查證紀律）。
- 軌道：`culture/`（文化研究與中央庫工程）、`gis/`（GIS 資料）、`s3/`（語料與 TTS）。
- 紅線不變：全部紀錄維持 review_required / not_cleared；部落不混、語別不混；
  未授權辭典不上線；文化內容標「待族人審核」；不發布、不授予訓練權利。

## 待裁決時效

Issue 開立後即為待辦；ChatGPT 於其研究工作時段處理即可，不需即時。
緊急程度寫在 Issue 標題前綴：[P0] 優先、無前綴一般。

# 卑南族文化資料庫｜Pinuyumayan Data Bank

2026-12-02 初始版本。獨立文化資料中心，供歷史文化、祭儀、服飾、歌謠及未來族語研究使用。這是可追溯的來源索引及匯入基礎，不是完整文化資料庫、部落審定成果或已驗收的正式網站。

## 目前內容

- records.json：178 筆來源索引（歷史 43、祭儀 32、服飾 65、歌謠 38）；2026-12-06 R25 查核快照，後續以 records.json 實數為準。
- research/：另有依批次保存的族語、工藝及文化補證 JSON；未納入四分類根索引的獨立研究不計入上述數量。
- sources.json：7 項官方開放資料集及 1 項 API 服務。
- schema.sql：SQLite 結構。
- build_db.py：從版本管理的 JSON 重建 SQLite 並檢查資料完整性。
- import_candidates.py：匯入自行下載的官方 JSON 至待審核區，不自動發布。
- GOVERNANCE.md：文化、權利及資料審核規則。
- .gitignore：不追蹤本機資料庫、原始下載、金鑰或私人資料。

## 使用方式

Python 3（標準函式庫，SQLite 須支援 JSON 函式）：

```sh
python build_db.py
python import_candidates.py 35292 nmp.json
```

資料庫預設為 pinuyumayan.sqlite3。若已有資料庫，建置程式拒絕覆寫；另指定 --db 路徑建立新版本。待審核候選不應遺失。來源頁及授權詳見 sources.json；下載失敗時請回官方頁核對。

```sql
SELECT category, COUNT(*) FROM records GROUP BY category;
SELECT * FROM import_candidates WHERE status='review_required';
```

## 公開範圍與限制

公開的只有書目／典藏索引、原創短摘要、來源連結及程式碼；沒有原始影音、歌詞、祭文、文獻全文、會員資料或憑證。source_verified 僅表示上一輪查得來源頁／索引；不等同文化事實已經交叉驗證。所有索引的內容發布及 AI 訓練仍須審核。不同部落不可混用；空部落欄位代表未確定，而不是全族通用。詳見 GOVERNANCE.md。

大型官方 JSON 尚未完整下載；文化小辭典目前僅有索引，PDF 未核讀；文化記憶庫 API 尚未申請金鑰或呼叫。沒有將資料自動接入正式 PostgreSQL、S3 或研究排程。此庫不宣告第三方資料具有統一授權；以各來源及個別素材權利為準。

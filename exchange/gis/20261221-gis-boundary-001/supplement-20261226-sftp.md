# GIS-BOUNDARY-001｜2026-12-26 SFTP 獨立位元與環線診斷補證

依既有 #16，不是 Muse 新送件或 E04/E05 重開。固定歷史匯出 commit e75ec9d27593a37bfecae27adee7f48e712782e2。此次以唯讀 SFTP 在獨立執行環境實際取得 base64，解碼後自行計算 SHA256（另以 abc 標準向量自檢），解 DEFLATE 並驗證 gzip CRC32 與長度；非引用傳輸服務宣稱。原始座標不進交換區。

- 壓縮 43,623 bytes，SHA256 6c0bef35db97596682ce8412a3391d9141cee347f89bd9b29a456a0b87e1745f，與歷史收據相符。
- 解壓 139,053 bytes，SHA256 318d0b26f42189d28256236d4558b361ef0d6663a94aa6645850f78edd2b35ca，CRC32 35552043，JSON 可解析。
- 原始匯出標籤 OGC:CRS84；17 個不同代碼，縣 1／鄉鎮 16；Polygon 13、MultiPolygon 4，共 35 個面部件、37 環（含 2 內環）、3939 個座標項（含閉合重複點）。縣 10 部件/10 環/1049 項，鄉鎮 25 部件/27 環/2890 項。
- 逐環浮點診斷：非有限/超全球範圍座標、未閉合、短環、相鄰重複線段、零有號面積、非相鄰線段嚴格交叉及接觸候選均 0。比較 688415 組同環非相鄰線段（含外框快速排除）；正向環 2、負向環 35，不自動改方向。
- 這不是 GEOS/OGC 整體有效性或跨環、跨面、縣鄉界聯集／面積驗收；實際位元在執行環境解碼但未落至 Python 環境。獨立 Python 複現及 GEOS 可執行程式合成測試正常/-O 各 8/8；SQLite 2 表 7 列備份與 SQL 還原一致。去敏研究包本地 commit b929db51095cfe31aecc668b6ea76ab7b6afb4ef；GIS-20261226-boundary-sftp-audit.zip SHA256 02c4e9b25886de28fefd61c383f5e4d9af289608b7c14f6f358fb7aaceb85af6；12/12 清冊雜湊及 ZIP 13/13 位元回讀。原對話交付，非遠端上傳。
- 官方 7441/130549/7438/7440 OGDL 1.0 目錄複核；下載索引日期仍異，130549 CSV web 端點不可讀、本地 DNS 失敗；不作新版原始圖資證據。來源：https://data.gov.tw/dataset/7441 https://data.gov.tw/dataset/130549 https://data.gov.tw/dataset/7438 https://data.gov.tw/dataset/7440 https://maps.nlsc.gov.tw/pro/download.jsp https://data.gov.tw/license
- Z1 SSH 可達，I/O Full avg10 短查最高 12.70%、avg60 3.47%，舊 API restarting；歷史三鎖中兩路徑缺失，嚴格閘中止遠端保全目錄建立，未重建鎖、未遠端寫入。不推定缺失原因或壓力根因。
- 結論：歷史位元獨立完整性通過；基本環線診斷通過，GEOS/官方 PRJ/最新版圖資仍待證。保持 review_required/not_cleared，位置採用、正式入庫、發布與訓練新增 0，不改正式庫。回滾不採本增量。
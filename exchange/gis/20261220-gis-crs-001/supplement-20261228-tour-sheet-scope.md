# GIS-CRS-001｜導覽服務來源及範圍增量補證
2026-12-28 02:54 時段 Asia/Taipei；純研究、非 Muse 送審裁決。固定原 request commit b08c9f2cff6d5d8e7917a03f4ce6447d334dcf1e、blob f702aec69a7325a7c28462aa67e4e69eec53282f。延續 R306/R387，非新派工。

- 台糖文物館官方頁頁尾更新 2026-12-23，明列廠區導覽開放資料試算表連結，供查閱引用。網頁讀取 Sheet/CSV export 均未得；透過已授權唯讀 Sheets 連接取得該公開連結的 metadata 及單頁工作表 A1:Z1000 非空回應：5欄、1表頭、1資料列。文件 modified_time 為 2025-06-24T06:19:11.980Z，非服務有效日期或逐欄更新日。
- Sheet 泛稱廠區導覽、週一至五 09:00–16:00、起價1000、10人門檻，與文物館頁的時段及預約連結相符，與園區頁 08:30–16:00 及不同預約連結不相同。僅同提供者關聯候選，無穩定服務 ID，不能把 Sheet 認作獨立來源或自動覆蓋園區導覽。開團人數與最低費用分開；不足10人最低計費並非已確認可成團。導覽不等同自由參觀時段。
- 81301/16862/41592 三項既有 OGDL 1.0 目錄複核，前兩原始 CSV 本輪 web 讀取失敗；站內兩頁 CC0 1.0 宣告有例外，外部 Sheet 精確授權/版本未核定，不自動套用 OGDL 或 CC 標章。無新增原始座標、位置採用或媒體核定。17 點來源 CRS 待補不變。
- 官方來源： https://www.taisugar.com.tw/chinese/Attractions_detail.aspx?n=10048&p=132&s=133&t1=&t2= ; https://www.taisugar.com.tw/Chinese/Attractions_detail.aspx?n=10048&s=132 ; https://www.taisugar.com.tw/chinese/CP.aspx?n=10188&s=1843 ; https://data.gov.tw/dataset/81301 ; https://data.gov.tw/dataset/16862 ; https://data.gov.tw/dataset/41592 ; https://data.gov.tw/license 。不附試算表原始列、個人聯繫資訊或原始坐標。
- Z1 歷史匯出 commit e75ec9d27593a37bfecae27adee7f48e712782e2，manifest 3/3；完整傳輸本機 DNS error 6，後續 CPU Some avg10 2.59% 觸發2%閘門，未啟動本輪探測容器或重型施工；Beta HTTPS 200，未干預服務。歷史 GEOS 新增0。
- 本地合成正常/-O 各15項 PASS；前輪 ZIP manifest20/20；獨立 SQLite 3表16列，3/3完整性、備份與SQL還原逐列一致；ZIP 23成員逐位元回讀，local commit cdf87110df74fe045a93f4581b7a5b336f2e01d0，ZIP SHA256 cf4cd5c84925b8d9022a72b39e5bfd2c4aaf9bff5c757539395d8017cbfa5b0f（原對話交付，不上傳原始列至GitHub）。
- 回滾：不採本增量，既有研究保持；review_required/not_cleared，R279 E04 不重開、R33待核准；不發布、不訓練、不改正式庫/產品/main/S3/排程/費用。MAIN 採用及 MANAGER 複驗待確認。

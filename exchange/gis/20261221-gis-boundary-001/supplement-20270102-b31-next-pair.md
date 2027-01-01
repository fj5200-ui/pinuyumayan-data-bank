# B31 增量研究補證｜2027-01-02 Asia/Taipei
GIS-BOUNDARY-001 / INT-Z1-CORE-GIS-01；非新送審裁決，不重開 E04。
- B30 本機 commit 542aeaaa89e99b1fbd4bf1c8f1d9fb3942042ff7，35/35 清冊相符；歷史第26/37組 GEOS interior_line，2378頂點、6項引擎控制、0.499秒。1629外框排除不計精確驗收，不代表現行縣界核定。
- 7777 歷史第三方固定鏡像快照 SHA256 33280e0f0724fbe962d35833a49e88e5b56197bd7ea8cff77a4366bb869a0ab9 相符；檔內 UpdateTime 2026-09-26T14:30:03+08:00，6226全國列，286臺東地址篩選列、16/16行政區有列、286來源ID、重複ID群0。名稱/簡介/座標數值範圍/服務狀態/圖片欄各286，街道地址284、營業時間3、網站5、交通5、面形0、別名0；非獨立地點或權利核定。歷史鏡像授權及CRS待證；圖片欄286不代表已授權。累計景點/餐飲/旅宿歷史欄位研究2014來源列，未跨來源去重。
- 官方目錄7777、10367、7441均OGDL 1.0，原授權 https://data.gov.tw/license 。7777 中文目錄V2.1（2026-09-15），英文仍V1.0/V2.0（2026-12-01），目錄日期非快照版。觀光署V2.1 PDF封面截圖成功，文件日期2025-11，版本紀錄V2.0為2022-11（與2023-01發布索引分離）。景點WGS84及至少5位小數係V2.1文字規格，不推定歷史CRS；景點簡介、圖片、服務狀態改必填，Tags選填。V2.0 PDF及V2.1第64頁截圖未取得。官方來源 https://data.gov.tw/dataset/7777 、https://data.gov.tw/en/datasets/7777 、https://data.gov.tw/dataset/10367 、https://data.gov.tw/dataset/7441 、https://media.taiwan.net.tw/Upload/觀光資料標準V2.1.pdf 。
- 90次程式測試（正常/最佳化）及6項GEOS控制通過；SQLite收據備份/SQL還原2列一致；56/56資源閘門，最高CPU Some 0.36%、I/O Full及Memory Full 0%；隔離容器已移除。未執行PostgreSQL還原及效能A/B。
- 本機 commit 9b4676d219b9e03a0a01b9cc88dc24adae2dacd9，33/33成果雜湊相符。拓撲收據 SHA256 fcb90f0e17a6c9d80cfc2dfe6d4c030bff0f0f17df5ab67678e9b5fb52b5a6fc；景點收據 e61b7efdd85bae2fa9d3bca516c572ea639008afa5625254c033a4d31e2b30e5；來源清冊 f7e83c53234f9b37035f3b17087fc19823676e919453adb91688e1ffa9c9c5d9。
- 新增可採用位置、核定媒體、正式入庫、發布均0。維持 review_required / not_cleared；不授訓練權、不改正式庫、不干預產品。剩11組拓撲、觀光歷史來源鏈/CRS、逐筆現況與媒體核權；MAIN採用及MANAGER複驗待確認。

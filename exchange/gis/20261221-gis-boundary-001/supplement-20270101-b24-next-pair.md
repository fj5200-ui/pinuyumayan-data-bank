# B24｜歷史拓撲第19組及文化資產來源口徑補證
2027-01-01 23:54–23:57 Asia/Taipei；INT-Z1-CORE-GIS-01；研究限定。
- B23 29/29檔案SHA256重核；由18組歷史錨點續驗1組，GEOS interior_line，19/37（剩18），兩條路線解析16528頂點；原1629外框排除不計精確驗收。GEOS 3.15.1-CAPI-1.21.2，6/6控制，0.4513秒（單組引擎階段），25秒上限、0.25 CPU、128MiB、無網路唯讀，容器確認移除。SQLite研究收據備份及SQL還原2/2列一致，非PostgreSQL還原。
- 單組銜接參數化驗證新增6個測試，保留前序驗證；初次命令無python及測試字串語法錯誤，改python3及修正語法後，batch 32/32、audit 7/7、heritage 6/6，各正常/最佳化模式，合計90次測試執行。非兩倍效能證據。26/26資源閘門通過（CPU some最高0.90%、I/O full 0%、memory full 0%）；33檔SHA256校驗（以實際清冊為準）。
- 本機研究commit 63db6dd2a464dc090714c1655b4cffd975ff3de5；拓撲收據 SHA256 85ccbce76ec49066849571d0ba024791bdba5e74c82a6d3ea8e6ac225813baa3；文化資產目錄觀察清冊 SHA256 35b7c7acff9de59fc2f76a150cec9cae708f4bcac8e1973aafbdb8656c936dc7。
- 文化資產局六資料集目錄 OGDL 1.0（均2026-09-07目錄更新）：https://data.gov.tw/dataset/6246 、https://data.gov.tw/dataset/6965 、https://data.gov.tw/dataset/6966 、https://data.gov.tw/dataset/6402 、https://data.gov.tw/dataset/6967 、https://data.gov.tw/dataset/114131 。未下載原始JSON，未核CRS，保留原署名，不把OGDL推及外部媒體。
- https://nchdb.boch.gov.tw/city/TAITUNG/ 類別顯示值加總103（古物19案/22件），https://culture.taitung.gov.tw/heritage 顯示126；14類中6類計數相異，差23只是顯示值差，非遺漏23處或版本異動證據。以案件ID、類別、公告版本對帳；開放參觀、現況、原始範圍、位置和媒體權利分離。官方地圖僅參考，公告優先：https://nchdb.boch.gov.tw/assets/advanceSearch?view=map 。不收集敏感座標、地籍或受限原文。
- 無新增核定位置、正式入庫、發布或訓練；B24僅歷史拓撲研究錨點，非現行縣界/部落領域核定。原始超時根因仍未證立。維持 review_required / not_cleared；不重開E04，不另派工，不改產品。MAIN採用及MANAGER獨立複驗待確認。回滾不採用B24即可，保留B23及歷史證據。

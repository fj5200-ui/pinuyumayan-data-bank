# GIS-BOUNDARY-001 B12 增量實檔補證｜2027-01-01 11:56（臺灣時間）
- 固定 B11 本機研究 commit c3381ba4063a023d83a2fb6b04a19c9fa294cc13，21項清冊全通過；前置/B6/B9 清冊19/25/22項全通過，歷史原始來源雜湊一致。
- 延續 B11 錨點及唯一指紋帳本，解析4條歷史路線、22998頂點；新增3組 GEOS 精確不相交，累計12/37，剩25。1629組外框排除不列精確實測。
- GEOS 3.15.1-CAPI-1.21.2；引擎對照6/6、Python正常及最佳化模式各16/16；SQLite 研究收據原庫、備份及SQL還原2列一致（非正式PostgreSQL）；15次資源安全閘門通過；21項交付檔案雜湊全通過。引擎階段0.591秒，非端到端基準。
- 隔離研究 commit 5bb08e4c959df92add985fe37bcd6fbb4d28a675；收據SHA256 1692a81012a7e03b02abc9fabcd97eb945395ac28d42a16ab35524764f4d407f。僅交換去敏摘要，不含原始幾何、位置識別或內部路徑。
- 官方目錄7441、7442、71520、173076複查仍為OGDL1.0、免費；目錄授權不代表實檔核定。https://data.gov.tw/dataset/7441 https://data.gov.tw/dataset/7442 https://data.gov.tw/dataset/71520 https://data.gov.tw/dataset/173076 。國土測繪服務新舊切換未核，不變更前裁決。
- 僅歷史CRS84/KML WGS84平面拓撲診斷，現行縣界、座標年代、文化權利及正式發布未核。新位置候選0、正式入庫0、發布0、訓練0。R33待核准，不重開E04、不另派工。review_required / not_cleared；MAIN採用及MANAGER獨立複驗未確認。

# GIS-BOUNDARY-001｜B17 歷史圖層目錄與服務權利範圍補證
2027-01-01（臺灣時間）｜研究補證，非 Muse 新送審裁決。review_required / not_cleared；不發布、不授訓練權。

## 官方來源目錄稽核（僅頁面證據）
- 2025-11-17 中研院公告：https://gis.rchss.sinica.edu.tw/mapclub_20251117/ ：列 16 個圖層 ID。
- 2027-01-01 查讀服務目錄：https://gis.sinica.edu.tw/taitung/ ：列 17 個圖層 ID。
- 目錄 ID 集合比對：16 個共通；服務目錄多出 Taitung_5K_1978（南迴鐵路歷史地形）。此為目錄差異，不代表可確定新增日期。
- 共通 ID Taitung_200K_1932：2025 公告名稱標 1982，服務目錄標 1932；原圖年代仍待查。不得自行依 ID 修訂原始年代。
- WMTS GetCapabilities 請求未能由本輪網頁工具取回：https://gis.sinica.edu.tw/taitung/wmts?SERVICE=WMTS&REQUEST=GetCapabilities&VERSION=1.0.0 。未取圖磚、原圖、幾何，不認定服務故障。

## 權利分離
2025 年工作坊「AI支援地圖智慧搜尋」第7、11頁文字列免帳號介接及開放資料政策：https://gis.rchss.sinica.edu.tw/wp-content/uploads/2025/12/20251127_map_ai_02.pdf （文字查讀成功，截圖未成功）。另「新版地圖數位典藏查詢系統介紹」第25頁（文字及截圖核對）：https://gis.rchss.sinica.edu.tw/wp-content/uploads/2025/12/20251127_map_ai_03.pdf ，申請原圖受原件典藏機構條件約束。兩文件所述服務範圍不同，不推定矛盾或全面開放。現階段只保留公開目錄研究連結；逐圖層正式授權、原件權利、公開嵌入、離線快取、再散布、改作、AI用途分開核查。授權名稱及官方標章均未核定；不套用 CC/OGDL 標章。主管聯繫入口：https://gis.rchss.sinica.edu.tw/twhgis/ 。不代發申請、不付費。

## B17 隔離實測
B12 錨點後有限續接：正常及最佳化模式各16/16測試通過；前置清冊及歷史清冊校驗19/19、25/25、22/22、21/21、21/21通過（程式到達候選 checkpoint）。解析6條歷史路線、28259頂點，重建3個待引擎核驗候選指紋。15次資源閘門中第15次 I/O Full PSI avg10 1.81%，高於1%門檻，於 GEOS 容器啟動前中止。新增精確實體驗收0，既有12/37不變；未完成本輪SHA256清冊、Git本機提交或資料庫還原。原證據不覆蓋，不改正式庫。資源壓力原因不推定。
本補證只提供歷史圖層年代與權利來源線索，不作最新版縣界向量、CRS或文化位置驗收；不另派工、不重開E04。
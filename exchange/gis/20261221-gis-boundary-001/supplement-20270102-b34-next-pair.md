# B34｜2027-01-02 GIS 增量研究（去敏）
- B33 原本機 commit c2d8269b0b0dcfce529eaaaa6d0b80206af8e951；40/40 歷史檔案 SHA256 通過。本輪第29/37組歷史精確拓撲為 geos_disjoint；6,717 頂點，GEOS 3.15.1，六項引擎控制通過，執行及清理0.5317秒；不代表新版行政界或原始CRS核定。
- 78次既有程式測試＋12次部落範圍測試通過（正常及最佳化模式）。資源安全51/51，CPU some最高1.21%，I/O full及memory full最高0%，隔離容器已移除。拓撲及綜合SQLite各2列備份／還原一致。PostgreSQL未還原。
- R317歷史私有投影187列，3/3清冊校驗；Unicode Latin辨識後仍185欄位疑似倒置、2不明；15行政區代碼名稱組。卑南族來源列10筆皆疑似倒置；不核定實體身分、不指派方言、不認定領域或位置；未重取原始資料。
- 官方目錄7093、156632、164237、7064為OGDL 1.0；7064中文資源標示2025、英文標示20161130，欄位數9與7，不視為同一版本。來源：https://data.gov.tw/dataset/7093 、https://data.gov.tw/dataset/156632 、https://data.gov.tw/dataset/164237 、https://data.gov.tw/dataset/7064 、https://data.gov.tw/en/datasets/7064 、https://data.gov.tw/license 。行政區族語分布不得當作部落語別；僅目錄、未下載原檔。
- 本機研究commit d9b324c8d21391cafd751bcd67813d08184b666c；37/37成果雜湊；拓撲收據SHA256 3ff6b73abefaa5eef6cec1b4abd0251bf31aa862b2517a7272cad24b95f224ef；部落範圍收據SHA256 d07e97cf9dadf32f7c8400fcaa7942c0331d782a4a3d317dc90e690de269a9fa；授權清冊SHA256 5a6deacf07b26c95b8a565805c8749dc952e1d915a2100ad1154a16e10e968aa。
- review_required / not_cleared；新增正式入庫、核定位置、語別及媒體0；未改產品/正式庫/S3，未重開E04，未另派工。保留B33作回滾錨點。
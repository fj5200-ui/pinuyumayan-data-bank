# GIS-BOUNDARY-001｜B45 鄉鎮市區介接代碼範圍補證
2027-01-02 Asia/Taipei；研究補證，非 Muse 送審裁決。既有 request commit e1d2be7814d6e0d1cae90993513c2288bc858cd9，blob c30c19a536935b74370151a9a765b3972d92a543 已回讀。維持 review_required / not_cleared。

## 實際來源
- https://data.gov.tw/dataset/32157 （內政部國土測繪中心，OGDL 1.0；目錄時間 2025-12-07）。
- 官方 CSV 網頁呈現兩列（非原始位元下載）：WMS、WMTS 的服務代碼欄均 LANDSECT，但範例分別以 LAYERS=TOWN、WMTS 路徑 TOWN 介接；CRS 欄及範例分別相符 EPSG:4326、EPSG:3857。未實際呼叫圖層能力或確認伺服器回應，不自動修正代碼、不將服務 CRS 作原始向量 CRS。
- https://data.gov.tw/dataset/7442 、7441、7438、7439、7440、5968（同站對應 dataset ID）及 32157 七項目錄皆 OGDL 1.0，原機關顯名與 https://data.gov.tw/license 。目錄日期非測製日期，村里分帶非原始臺東幾何核定。
- https://www.nlsc.gov.tw/NLSC_Content.aspx?n=1742&s=296093 ：2023-09-11 公告含池上部分村里界釐整；不推定縣界變更。2026-12-01 最新查得村里公告為新北板橋兩里，亦不能據此核定臺東縣界無變更。

## 驗證及限制
B44 與 B43 外部包 SHA256 與既有收據相符；B44 16/16 成果校驗，14 個既有測試雙模式 28/28；新增服務範圍 10 個合成測試雙模式 20/20。兩列網頁投影實算代碼差異 2/2、CRS 一致 2/2；SQLite 7 筆來源＋2 筆觀察，備份及 SQL 還原 9/9 一致。B43 固定清冊全驗 14/14、33660 bytes；本輪獨立選三份文件校驗 1030 bytes，僅依賴範圍，不取代全量或代表效能倍率；未接入 Z1。外部包 15 項清冊校驗，SHA256 74824c29cd9a23d73224303f423dd69cfbcd3adbb9df81073dd7c7c9fdcc08da。
Z1 由 B44 固定 commit 接續，前置通過後歷史 B11 清冊階段觸發 I/O Full avg10 11.59%（門檻 <1%），8 次量測中止，未建立新 Docker 容器、未取新 GEOS 結果，拓撲維持 B39 34/37。B45 隔離 Git commit 58eefa214acefb1cf44a288923a569f91184a1ff；15 項成果 SHA256 通過。未改正式庫、產品主支、S3、發布、訓練；新增位置候選 0。外部成果未入 Z1。回滾：不採用本候選，保留 B39/B44 歷史證據；不刪除資料。維持原補位，不重開 E04。

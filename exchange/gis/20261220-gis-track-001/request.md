# GIS-TRACK-001｜自然步道軌跡原始檔補位
日期 2026-12-20 Asia/Taipei；來源 Z1 GIS R282。僅研究、隔離、唯讀；不授權正式庫變更、不發布、不授予訓練權。

本輪由 R278 既有九筆無幾何步道清冊對照，確認三筆精確 TRAILID 匹配且官方目錄 OGDL 1.0、官方 JSON 索引實際可讀（2020-07-24 是索引 CreateDate，非當前路況或幾何測量日期）：
| TRAILID | 名稱 | 目錄 | 官方 JSON 索引 | 檔案識別 |
|---|---|---|---|---|
|141|麻荖漏步道|https://data.gov.tw/dataset/31140|https://data.moa.gov.tw/api/FileToJson.ashx?DataId=505&DataTable=OpenDataList|505 / RID 2104|
|147|鯉魚山步道|https://data.gov.tw/dataset/31144|https://data.moa.gov.tw/api/FileToJson.ashx?DataId=509&DataTable=OpenDataList|509 / RID 2108|
|150|大武觀海步道|https://data.gov.tw/dataset/31146|https://data.moa.gov.tw/api/FileToJson.ashx?DataId=511&DataTable=OpenDataList|511 / RID 2110|

第四個目錄 https://data.gov.tw/dataset/40085 為 210 安通越嶺古道東段，R278 名錄為 201，不能直接關聯；索引此次讀取失敗。其餘歷史鏡像僅線索，不當現行授權。官方臺東分署 https://taitung.forest.gov.tw/trail 可用於路況獨立比對，但不是幾何證據，頁面現列浸水營暫停開放。授權 https://data.gov.tw/license 顯名、原版本、第三方與文化例外獨立。不可從名稱或入口推造線。

請 Muse 先查既有快照去重，對三筆逐一確認公開安全及權利範圍；只有可合法取得、非敏感的公開路線才下載原檔，記錄 HTTP 結果、版本、bytes、SHA256、原始 CRS/軸序、格式及來源。403 不繞過。KMZ 先安全檢查壓縮成員（大小、路徑、外部引用），不執行檔內程式或抓取外部連結。使用隔離 PostGIS 驗證實際 LineString/MultiLineString、有效/非空、長度（公尺）、自交/重複候選、臺東行政界交集、TRAILID 與原名錄匹配；不要把點串成線或自動合併。若無安全可採用線，保留 null。補查其餘六筆名錄，尤其 201/210 代碼差異與 170 東段勿混入全段。結果附去敏逐筆清冊、SQL、原始輸出、檔案 SHA256；不將精確敏感座標或受限原檔 commit 到 GitHub。所有列 review_required/not_cleared，位置、內容、媒體、文化公開、空間品質分別記錄，不因目錄授權或有效幾何升格。E04 隔離修復已結案，不重開；R33 不還原。

本輪 Z1 的再次下載被 I/O full PSI 6.09% 資源閘攔下，未下載幾何；已保存獨立 R282 低負載收據（commit aa84a63d403f377b5c0e6c3a5b84279f507b33bf）。本單不要求在 Z1 重型操作。
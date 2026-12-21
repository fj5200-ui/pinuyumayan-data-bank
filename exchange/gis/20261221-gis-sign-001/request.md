# GIS-SIGN-001｜山徑簡易路標與手機可通訊參考點補證
2026-12-21 Asia/Taipei｜Z1 GIS R311｜一般優先，研究限定。獨立於 #4 步道線型、#10 CRS、#13 公車、#14 公廁；不重開 E04，不動正式庫、不發布、不授予訓練權。

已實讀官方索引網頁內容（非原始位元下載）：
- https://data.gov.tw/dataset/173076 ｜J40 https://data.moa.gov.tw/api/FileToJson.ashx?DataId=J40&DataTable=OpenDataList ：1151 兩個資源 RID 92729（SHP 標籤）、92730（無後綴），CreateDate 2026-12-09，R279 已有同日期兩資源，不再重複下載索引。
- https://data.gov.tw/dataset/106640 ｜G07 https://data.moa.gov.tw/api/FileToJson.ashx?DataId=G07&DataTable=OpenDataList ：1131（92497/92498）、1142（92499/92500）、1151（92501/92502）各兩個資源，索引 CreateDate 均為 2026-12-02。索引日期不是實測日期；不同版本不合併，配對名稱不證明內容等同。
- https://www.forest.gov.tw/0004360 列路標2026-05-29、通訊點2026-05-08 更新，另有歷史公告 https://www.forest.gov.tw/0004548/0075650 （2025-01 統計3420面）及 https://www.forest.gov.tw/0004548/0073591 （2025-02 統計1381面）。全國歷史公告不當作最新版或臺東逐筆數。
- 兩資料集目錄 OGDL 1.0 https://data.gov.tw/license 。G07 說明明示 TWD97/121 分帶及 WGS84 X/Y；J40 僅列 TWD97 與東經北緯，不能跨來源套用 CRS。手機可通訊點非基地台、非涵蓋範圍或保證通訊；路標非步道線型或路況。
 
驗收：先搜尋既有私有快照，不重掃、不重複下載未變版本。優先核對1151兩格式原始檔，僅於合法授權、公開安全及非敏感範圍內取得；記錄 HTTP/格式/bytes/SHA256、PRJ或原CRS證據、原始欄位、實際版本與量測時效。不得繞過拒絕存取。安全檢查壓縮檔、KML外部引用及大小，不執行檔內程式。資料逐筆區分路標、通訊參考點及步道線，保持來源ID、同址候選不自動合併；如有雙座標，先確認來源CRS/軸序再測差異，保留無證據欄位NULL。依有效行政界及資料身分獨立核對臺東涵蓋，不能用分署名取代縣市。只提交去敏統計、測試、來源證據及SHA256，不在公開GitHub附座標、原始圖層、敏感位置或受限內容。文化權利/位置/內容/媒體/空間品質分離，維持 review_required/not_cleared。不得干預 Z1 開發、付費、正式DB/S3、部署或 R33 還原。若無可安全取得的資料，明示失敗，不推造。新回件依 README 另開 GIS 送審 Issue。
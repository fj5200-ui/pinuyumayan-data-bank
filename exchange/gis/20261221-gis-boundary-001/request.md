# GIS-BOUNDARY-001｜臺東縣界原始幾何與版本補證（R313）
2026-12-21 Asia/Taipei；一般優先，研究側隔離；與 #4/#10/#13/#14/#15 不重疊，不重開 E04。

R293、R304 原縣界下載超時；R304 已完成 16 鄉鎮代碼對帳，勿重做。R313 新查 TGOS 7442 的 GML 及 SHP 索引檔名含 1140318，國土測繪圖資服務雲縣界列則標示版本 2020/8、更新日 20261126；中文與英文資料目錄更新時間不同。這些日期不能直接當作同一幾何版本。2026-12-01 更新公告附件只列板橋兩里（11/26），非臺東；不據此判定臺東縣界未變。

官方來源（只使用合法可取得的官方下載或合法固定快照）：
- https://data.gov.tw/dataset/7442
- https://data.gov.tw/en/datasets/7442
- https://maps.nlsc.gov.tw/pro/download.jsp
- https://www.moi.gov.tw/english/News_Content.aspx?n=7627&s=343652&sms=9125
- https://data.gov.tw/dataset/7441
- https://data.gov.tw/license

驗收：① 先檢查歷史快照與 SHA256，不重複下載同一版本；來源標明取得時點、原檔/版本、來源URI、提供機關、原授權 OGDL 1.0、顯名；官方替代路徑允許才使用，不繞過存取限制。② 原始 SHP/SHX/DBF/PRJ、GML srsName/軸序、CRS 證據；目錄標示 EPSG:3824，不能直接當作 EPSG:4326。③ 依 COUNTYCODE=10014 並核對名稱，檢查空/無效、多面幾何、重複、轉換；保留離島、綠島及蘭嶼覆蓋證據，不能只測 bounding box。④ 與已固定歷史縣界、16鄉鎮邊界對照；保留來源版本、面積/差異計算方法與實際可重現驗證證據；不擅自修補幾何、融合或將行政界當傳統領域。⑤ 若只取得目錄或原檔不足，明示未通過，不用替代底圖充當向量。

回件另開 GIS 送審 Issue，附去敏聚合證據、測試輸出及 SHA256，不上傳受限原始資料或敏感位置。保留 review_required / not_cleared；不改正式研究庫、不發布、不授訓練權、不干預 W1/Z1。

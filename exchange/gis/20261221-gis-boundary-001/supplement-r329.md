# R329｜GIS-BOUNDARY-001 官方境外下載途徑補證（2026-12-22）
本件為 #16 原補位單增量證據，不是 Muse 送件裁決，不另開 Issue，不重開 E04。原 request 固定 commit e1d2be7814d6e0d1cae90993513c2288bc858cd9、blob c30c19a536935b74370151a9a765b3972d92a543 已讀。
- 內政部國土測繪中心於 2025-02-26、2025-06-25 在 7441 官方目錄回覆，明確提供境外使用者可用的下載專區與替代 ZIP。來源：https://data.gov.tw/dataset/7441
- 合法替代： https://maps.nlsc.gov.tw/download/鄉鎮市區界線(TWD97經緯度).zip 。官方下載索引 https://maps.nlsc.gov.tw/pro/download.jsp 同時列出縣界 https://maps.nlsc.gov.tw/download/縣市界線(TWD97經緯度).zip ；鄉鎮標示 2023/3/23、更新 2025-11-18，縣界標示 2020/8、更新 2026-11-26。這些是索引日期，非原始幾何版本。
- 本輪獨立環境 urllib 嘗試鄉鎮 ZIP 遭 DNS temporary failure；網頁工具亦無法取得二進位。原始 SHA256、PRJ、幾何與臺東16鄉鎮覆蓋未取得。勿用目錄代替空間驗證，不繞過限制。
- OGDL 1.0 保留提供機關顯名：https://data.gov.tw/license 。原件驗收條件不變，先核既有原始快照，缺項才合法有限下載；未核定 CRS 不可直接當 EPSG:4326。只交去敏證據。
- Z1 本輪唯讀 HTTPS 403，未確認服務健康與鎖，不執行遠端寫入或重型施工。
維持 review_required / not_cleared，不改正式庫、不發布、不授予訓練權。回滾：不採用本補證，保留原 request。

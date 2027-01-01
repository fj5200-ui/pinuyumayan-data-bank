# GIS-NLSC-001｜2027-01-01 圖資服務介接期程與資料授權分離

研究增量，非 Muse 送審裁決；不重開 E04，不新增派工。查證日 2027-01-01（臺灣）。

## 官方證據及範圍
1. 2025-11-07 國土測繪中心規劃說明會簡報第10頁（文字及頁面截圖均核對）：預定2027-01-01正式營運；舊免申請服務預定2027-06-30關閉，並規劃自2026-11-01停止更新；新路徑規劃採服務金鑰。這是當時規劃，不是今日實際服務切換證明。原文件：https://ws.moi.gov.tw/Download.ashx?n=5ZyL5Zyf5ris57mq5ZyW6LOH57ay6Lev5pyN5YuZ6KiC6Zax5LuL5o6l54ef6YGL6KaP5YqD6Kqq5piO5pyDXzExNDExMDYucGRm&u=LzAwMS9VcGxvYWQvNDAwL3JlbGZpbGUvOTAwOS8zMzM0ODYvNmFkMjA1ZjUtYTI0MC00MGU5LWIyODktMmE3N2JiNThmN2U1LnBkZg%3D%3D
2. 2026-11-26 較新公告明示商用訂閱申請受理至2027-05-31、介接效期至2027-06-30，之後改由訂閱入口網處理：https://www.nlsc.gov.tw/NLSC_Content.aspx?n=11987&s=343525&sms=11699 。適用商用訂閱申請，不能外推每一種免申請服務。
3. 本日可讀官網服務介紹仍分免申請 WMS/WMTS、開放 API 與需申請服務：https://maps.nlsc.gov.tw/S09SOA/pro/intro.jsp 。網頁可讀不等於圖層端點可用、最新或可合法再散布；未實測任何新舊端點、未註冊或付費。
4. 7441、7442、32157、32158 官方目錄仍標 OGDL 1.0；向量檔與服務介接目錄分離：https://data.gov.tw/dataset/7441 https://data.gov.tw/dataset/7442 https://data.gov.tw/dataset/32157 https://data.gov.tw/dataset/32158 。原授權：https://data.gov.tw/license 。不將開放資料授權直接套到服務帳戶、圖磚或其他來源。

## 研究判定
服務契約應獨立記錄 access_status、freshness_verified_at、service_terms_uri、endpoint_generation、auth_required、cost_status；未知留空且不升級。新舊端點未經實測，切換狀態未核。維持固定版本合法向量研究路徑；不得自行開通付費服務、變更產品 API、金鑰、正式圖層或部署。無新增原始幾何、獨立地點、位置候選或正式發布，無個人資料及精確座標。review_required / not_cleared；不授予訓練權。
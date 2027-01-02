# GIS-BOUNDARY-001｜B46 供應機關圖層身分交叉補證
2027-01-02 Asia/Taipei。增量研究，非 Muse 送審裁決。延續 B45 commit 11c90e5672aba860145994c23ba87598e7b36a4e；原 request 固定 commit e1d2be7814d6e0d1cae90993513c2288bc858cd9、blob c30c19a536935b74370151a9a765b3972d92a543 已回讀。

- 國土測繪中心 WMS https://maps.nlsc.gov.tw/S09SOA/pro/Wms_ajax_main.jsp 及 WMTS https://maps.nlsc.gov.tw/S09SOA/pro/Wmts_ajax_main.jsp 均明列 TOWN=鄉鎮區界、LANDSECT=地段外圍圖，四項網頁觀察。另 https://data.gov.tw/dataset/17220 明示 LANDSECT 為段籍圖服務，且機關歷史回覆原 SHP 為收費供應；不把服務授權當原始向量授權，不購買、不申請。32157 原目錄矛盾保留，不推定別名。GetCapabilities 及原 CSV 本輪 web 取證未成功，未核實即時服務、原始向量 CRS 或幾何。
- 32157、17220、165583、165292 四項官方目錄 OGDL 1.0，保留原提供機關顯名與 https://data.gov.tw/license；公廁照片/管理欄位及停車場各車別容量分離判定，未取原始檔、非新位置核定。
- B45 外部包 SHA256 相符；14 個 SHA256SUMS 列示成果全通過（含清冊共15檔）。新增 10 個合成反例先跑舊版 9 failures + 1 error；外部候選修正跨服務 host、WMS 路徑、大小寫重複/空參數、userinfo/fragment、WMTS 圖磚索引。舊10+新10測試正常與最佳化模式各20/20；不代表通用 OGC 客戶端或即時服務驗收。SQLite 4來源+4觀察列，備份及 SQL 還原8/8一致。外部成果16項 SHA256 通過，交付包 SHA256 e4aecc195aad167a0590f86744846ef225d896903a5042b8402374a3acbe9f87。
- Z1 開工前 I/O Full avg10 0.10%、avg60 4.04%，保守閘門未通過；僅唯讀查核，未執行重型工作或容器操作，歷史拓撲仍以 B39 34/37 為報告基準（本輪未重跑）。外部候選未接入 Z1。未改正式 DB、產品、S3、主分支、未授訓練或發布權；新增位置候選0。回滾：不採用本批候選，保留 B45/B39 原始證據。review_required / not_cleared。不另派工、不重開 E04。

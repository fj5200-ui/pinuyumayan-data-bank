# GIS-CRS-001 增量補證｜2026-12-27 02:54 Asia/Taipei
範圍：既有 #10；無 Muse 新送審、不重開 E04。固定 R277 原始 99567 JSON，Z1 持久共享鎖下唯讀、單次官方 HTTPS 取檔（2 MB 上限）。
- 舊 SHA256 8ac8a5d8e01e6657df705ad74ad1255b80315762ba611fbd54b27e7156c47c2b；新 SHA256 7aa3378ceb906bc2272b4f23184b1d607f19af04531fa36c2e16d3adad4d2529；HTTP 200、725980 bytes，實測 02:53:34。
- 22 群組、616/616 正規化縣市/名稱/地址比較鍵相符，新增/移除 0；全國僅 1 列 FAX 差異。臺東 16/16 完全一致；名稱、地址、經緯度、Intro、URL、Area、TEL 均有值；全球值域 16/16，CRS 欄聲明未見。比較鍵非原機關穩定 ID，不自動合併或判定實體。
- 99567 https://data.gov.tw/dataset/99567 原始入口 https://plisnet.nlpi.edu.tw/api/API/LibraryInfoData ，國立公共資訊圖書館、OGDL 1.0 https://data.gov.tw/license 。同機關名錄 https://plisnet.nlpi.edu.tw/Frontend/LibraryFamily/Index 顯示 2026-12-24 15:52；不能將名錄日期視作 JSON 或 CRS 更新日期。位置/簡介/文化與媒體獨立，不複製原文或私聯絡資訊。
- 本機研究包 GIS-20261227-library-delta-audit.zip SHA256 49f8f754d6a5946ba916b0f108a0436a6e53b54fa0be78a5104cc209be9f447c；本機 commit fb768ce6cfb3562b140cce43b131b4a1381a0f80；合成回歸正常/最佳化各11/11，SQLite 1表1列備份及SQL還原一致。原始新 JSON 未持久保存或本機重跑；不是獨立位置證明。
- 17 筆 source_crs 仍待核，R279 E04 不重開，R33 不還原，review_required/not_cleared，新增位置核准/正式入庫/發布/訓練均0。無原始座標、聯絡資料、受限資料於本文件。
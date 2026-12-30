# GIS-CRS-001｜2026-12-30 國資圖原始名錄版本增量補證

- 固定 request：b08c9f2cff6d5d8e7917a03f4ce6447d334dcf1e，blob f702aec69a7325a7c28462aa67e4e69eec53282f。非新送審裁決，不覆蓋歷史。
- 2026-12-30 官方公共圖書館家族頁名錄時間標示 2026-12-28 18:13（https://plisnet.nlpi.edu.tw/Frontend/LibraryFamily/Index）；非原始 API 測製時間。故於資源閘安全及互斥鎖下，對 https://plisnet.nlpi.edu.tw/api/API/LibraryInfoData 執行一次有限下載（HTTP 200, 726401 bytes, JSON；無 ETag/Last-Modified）。與 R235 2026-12-15 固定原始快照比較。
- 舊 SHA256 8ac8a5d8e01e6657df705ad74ad1255b80315762ba611fbd54b27e7156c47c2b；新 SHA256 008c9fcb57f66e4d5a444275d6287f8d0f2ac39b428727f5aa2c7d348d26145b。全國616列；臺東16列、16鄉鎮，名稱＋行政區候選鍵交集16/16，新增/缺失0；Name/Area/Address/Longitude/Latitude/URL/Intro 七欄112組原始值比較無差異，16/16座標有限且粗略值域通過、地址及簡介來源均16/16。不是官方識別碼、獨立地理證據或 CRS 聲明。全國檔案位元不同的原因未逐列調查。
- 父版清冊14/14，正常/-O各9/9，SQLite收據1列與來源7列各自備份/SQL還原一致；22/22成果 SHA256、Z1 git clean。隔離 commit 1f28be8b199b3b6b0e69206051accbe3dfbe9225，receipt SHA256 ef3dae8bf524da004b451e6ac82a357647fdd96551af6dc732a13253916f50f3；source-observations SHA256 4283474f888af84fee2cec03063ee3812f21c1b92e074759fe7ede241e85733e。
- 原授權 OGDL 1.0（https://data.gov.tw/dataset/99567，https://data.gov.tw/license），國立公共資訊圖書館顯名。原檔只存隔離研究主機，不傳交換區；不含座標/私有原始資料。17點CRS仍0/17、東糖原始座標仍未核，無新增位置採用候選，review_required/not_cleared，不發布、不訓練、不重開E04、不另派工。回滾：不採用本增量，保留R235/R283。

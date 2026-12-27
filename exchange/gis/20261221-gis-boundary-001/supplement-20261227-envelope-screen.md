# GIS-BOUNDARY-001 增量補證｜2026-12-27
研究側；非新送審裁決，不重開 E04。

固定歷史行政界匯出 43,623 bytes，SHA256 6c0bef35db97596682ce8412a3391d9141cee347f89bd9b29a456a0b87e1745f；Z1 在既有研究共享鎖內核對清冊 3/3，原始 16 鄉鎮共 25 個 polygon components，OGC:CRS84。唯讀、有限時執行標準庫包絡盒排除；各組全部 component pairs 嚴格分離才算排除，接觸不排除。120 組中 92 組包絡盒分離；其中 14 組已有 GEOS 收據、78 組是新增 bbox-only 排除證據。歷史 GEOS 收據仍 17 組（14 disjoint、1 touch、2 positive overlap），原始幾何 GEOS 仍 10/17。合計分層 17 GEOS 收據、78 bbox-only、25 未解；不能把 95 組稱為 GEOS 驗收，25 組亦非全部正重疊。R386 既有掃描線近似 23 組正重疊結果另存，未逐組比較，不能覆蓋。原始法定界線、PRJ、最新版本、面積及縣鄉聯集仍待驗。無原始座標上傳。

本地固定前輪證據台帳 ZIP SHA256 34dbb4d60d037cec2e8981ce30ec6788ee0563b342d31e07c92d7891148339b9，18/18 成員驗證，交叉對照無舊 touch/overlap 被包絡盒誤排除；24 項合成測試（正常/-O 各12），SQLite 2表124列備份與 SQL 還原相符。新本機 commit 9a1c9ee4b5d8547c35732e2a3320dbcac5ec45c9；交付 ZIP GIS-20261227-boundary-bbox-audit.zip SHA256 f7b7c5a438c83e970b93a6ae8a0d120dcb4483eba083ad5ea88815dac4b5c8d3（原對話，未上傳 Z1）。

Z1 07:58:35 CPU some avg10 0.16%、I/O full avg10 0%、42717 MiB 可用、369 GiB 磁碟、Beta HTTP200；兩歷史鎖未見，仍不放行重型施工。下一步先精確檢驗剩餘25組，再完成103組未做 GEOS 配對及7筆幾何、最新版原始圖資。回滾：不採本增量台帳，保留全部前證。review_required/not_cleared，不改正式庫、產品、S3，不發布、不授訓練權。
# GIS-BOUNDARY-001 B26｜2027-01-02 Asia/Taipei
review_required / not_cleared；不發布、不訓練；非 E04 重開。
B25 31/31 manifest 校驗後以通用 single receipt 銜接；歷史拓撲 20→21/37，新增 interior_line 1，GEOS 3.15.1-CAPI-1.21.2，0.563 s（非同輸入 A/B），6/6 引擎控制，歷史幾何非現行行政界核定。原始來源雜湊沿用 B25。外框排除 1629 不計精確驗收。研究收據 SHA256 3b5cd804286d3495539ebc1b6ab0459d181f22920f61c3ac7c91684bf57f1b76。
隔離回歸 32+7+7 個案例各正常／最佳化模式通過，共92次；SQLite 2/2列備份還原一致；安全閘門28/28，CPU some PSI max 0.03%，IO full 0%，memory full 0%；25秒、0.25 CPU、128 MiB、無網路，容器已移除。成果 manifest 30/30；本機 Git 9c8bfa5c921521b31666e50c1a3d7f094c228164。
## 停車來源增量（#20，不另派工）
既有 165292 目錄重查；新增本輪查證的五個 TDX 目錄：161174、161173、174352 靜態標示4小時；174353、174357 動態標示1分鐘。均原 OGDL 1.0，來源 https://data.gov.tw/dataset/165292 、https://data.gov.tw/dataset/161174 、https://data.gov.tw/dataset/161173 、https://data.gov.tw/dataset/174352 、https://data.gov.tw/dataset/174353 、https://data.gov.tw/dataset/174357 。提供者顯名，原授權 https://data.gov.tw/license 。174353/174357 中英文目錄日期不同（2025-08-04 / 2026-09-03），不推定原始版本。靜態名錄、路段、格位、容量和即時空位獨立。TDX API服務條件 https://tdx.transportdata.tw/api-service/swagger/basic/945f57da-f29d-4dfd-94ec-c35d9f62be7d ，未呼叫API、未付費；目錄授權不等同服務無限制。
六筆目錄，原始檔/位置/媒體/正式入庫/發布均0，未與全庫去重。來源清冊 SHA256 e6129a63ffd7b2b7b690e353f93658d246de1de16618aeee48ffbedee1a6db76。B20 超時根因、現行縣界、17點CRS、全庫矩陣、正式PostGIS仍未核定。MAIN可評估欄位分離；回滾為不採用本增量、保留B25；不改產品或正式庫。

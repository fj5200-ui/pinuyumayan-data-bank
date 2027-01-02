# GIS-BOUNDARY-001｜B37 歷史拓撲增量
2027-01-02 Asia/Taipei｜review_required / not_cleared；非 E04 重開，不發布、不訓練、不改正式庫。
B36 32/32 manifest 驗證、固定本機 Git c496e55f1bbc2133bca470484424ae0ebab98c31，延伸第32/37組，新增 interior_line 1，GEOS 3.15.1-CAPI-1.21.2，4339頂點，0.533 s（非相同輸入 A/B）。外框排除1629組不計精確驗收。SQLite收據2/2列備份及還原一致；拓撲32、稽核7、停車6個案例各正常/最佳化模式均通過（90次），6項GEOS控制。50/50安全閘門，CPU some PSI最大0.16%、IO full及memory full最大0%；隔離容器已確認不存在。33/33成果雜湊，隔離本機Git 4f739987d58bd6bb572b95d364361bb1f11304de；收據SHA256 5fcdf70a242f2804696c6545384ab973154865fc85afc9f4cc2d49e1f63d068e。
7442目錄https://data.gov.tw/dataset/7442 OGDL 1.0，2025-12-16詮釋資料；GML連結本輪網頁取證失敗，原始位元/CRS/最新版離島覆蓋未核。與B36 ZIP超時分開記錄。歷史幾何不得作現行縣界核定；PostgreSQL未還原，不改正式庫。回滾為不採用本增量，保留B36。

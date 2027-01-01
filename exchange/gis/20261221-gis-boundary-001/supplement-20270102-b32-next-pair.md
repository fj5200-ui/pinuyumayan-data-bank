# B32 增量研究補證｜2027-01-02 Asia/Taipei
GIS-BOUNDARY-001 / INT-Z1-CORE-GIS-01；非新送審裁決、不重開 E04。
- B31 本機 commit 9b4676d219b9e03a0a01b9cc88dc24adae2dacd9，33/33 清冊相符；歷史第27/37組 GEOS geos_disjoint，2378轉換頂點、6項引擎控制、0.393秒（含容器執行及清理，非純GEOS基準）。1629外框排除不計精確驗收，現行縣界未核定。
- 三份歷史觀光快照 SHA256 3/3 相符，臺東地址篩選2014來源列（景點286、旅宿1648、餐飲80）。NFKC/大小寫/臺台/空白正規化，非空街道加鄉鎮；原數值座標精確相同只作候選。名稱相同38組77列，跨類3組7列4對；地址相同41組92列，跨類10組23列13對；名稱+地址相同17組34列，跨類2組4列2對；原數值座標相同31組89列，跨類0。各規則可重疊，禁止相加為獨立地點或自動合併。歷史CRS、鏡像授權及營運現況仍待核。僅存去敏統計，不交換名稱、地址、座標或受限原始資料。
- 7777/7779/7780/10367 官方目錄4/4 OGDL 1.0，原授權 https://data.gov.tw/license ；重查不計新增獨立來源。觀光署2022年年報HTML確認V2.0修訂及七類資料，https://admin.taiwan.net.tw/upload/contentFile/auser/b/annual_2022_htm/02_4_Enhancing-Tourism-Information-Services-with-Digital-Technology.html 。V2.0 PDF直開失敗；不推定歷史CRS。TDX觀光API索引說明會員金鑰及計次/計量不計入，實際頁僅JS殼，未呼叫、未註冊、未付費。https://tdx.transportdata.tw/api-service/swagger/tourism/0aed433a-9e95-404d-974c-4e70e29ae460
- 86次程式測試（拓撲64、稽核14、跨來源8）及6項GEOS控制通過；拓撲與跨來源收據均實際SQLite備份/SQL還原一致，各2列。105/105資源閘門，CPU Some最高0.16%，I/O Full及Memory Full 0%；隔離容器已移除。未執行PostgreSQL還原及效能A/B。
- 本機 commit 76e4f6057b1a5b2ffe3aed4eb1e468d9fe7c0e62，39/39成果雜湊相符。拓撲收據 SHA256 e6a2df23c265fca2ff922b4f65b256bf4537cb93361bdd4caf1ed7f45235f23c；跨來源收據 4354605a94c404bc36ae5f1cc40d0d64c2178bf03e960065cb95f007d3ca78d7；來源清冊 dc9316af53b5c01a002ebd04650293dff4ca337f2582138b7c392eaf2a625755。
- 新增核定位置、媒體、正式入庫、發布、自動合併均0。維持 review_required / not_cleared；不授訓練權、不改正式庫、不干預產品。剩10組拓撲、逐筆候選核身分、歷史CRS與媒體核權；MAIN採用及MANAGER獨立複驗待確認。

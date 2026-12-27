# GIS-TOILET-001｜歷史公廁欄位分母與共址設備語義補證
2026-12-27 Asia/Taipei；既有 #14 增量，不是 Muse 送審裁決。
- Z1 20:52:37 共享鎖內唯讀，固定 R05 510 列安全投影 SHA256 1cbb29b03d3ba8924fcaa11451e75e3afc41f1de308d73aea8db6b6173b3728e 一致。CPU Some avg10 0.27→0.27%、IO Full 0→0%、memory Full 0→0%、可用42229→42226MiB，disk451GiB。無正式寫入。
- 16/16 鄉鎮有歷史資料列，12個安全投影欄位各510/510非空且全為字串；地址、村里各510/510；510/510度數範圍有效，不等於CRS、點面或公開核定。370個數值座標組，跨鄉鎮同座標組0；64共址組中18組同時含尿布檯原值0/1（歷史0:454，1:56），不可用任一列或群組最大值推斷每個廁間現況；不自動合併。原始879列中排除369列不重新蒐集。
- 歷史比較程式的 str(v or '') 對整數0與缺值會碰撞；本批原值均字串，未證實歷史誤判。另建研究參考函式分離0、1、未知與非法，正常/-O各15合成測試通過；非原始程式原位修補。
- 30794目錄2026-12-27 01:12；FAC_P_07詳頁12-16 03:16:04、FAC_P_29詳頁12-16 03:17:29，後兩與30794同上游；165583目錄2025-05-20 13:37。四個目錄均OGDL-1.0，保留原機關顯名與 https://data.gov.tw/license；實檔日期、照片/CRS另核。ESMS服務頁僅事實摘要。165583 ODS網頁工具不可取得；未再呼叫此前限額端點，不將空預覽當0筆。
- 本機 SQLite 3表30列，備份/SQL還原一致，前輪ZIP 18/18 SHA，新ZIP 19成員回讀；local commit de4987e36b7ef3d91647e62ff04d6b99b541537d；GIS-20261227-toilet-field-scope.zip SHA256 9a42cc1495b73a85a70ef04cc92d78017c067422f61a280dbd5b3b95c06653b7（對話交付，去敏聚合轉錄，未上傳Z1）。新增地點、位置候選、媒體、正式入庫、發布、訓練均0。review_required/not_cleared；不重開E04、R33待核准；回滾不採用本增量。無原始坐標、來源ID、私人資料。
來源：https://data.gov.tw/dataset/30794 、https://data.moenv.gov.tw/dataset/detail/FAC_P_07 、https://data.moenv.gov.tw/dataset/detail/FAC_P_29 、https://data.gov.tw/dataset/165583 。
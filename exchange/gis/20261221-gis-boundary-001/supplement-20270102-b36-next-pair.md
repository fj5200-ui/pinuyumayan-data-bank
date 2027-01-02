# B36｜歷史拓撲及官方縣界下載補證
2027-01-02 Asia/Taipei。承接 B35，不重開 E04、不重複派工。
- B35 38/38 manifest 相符；B36 實測 GEOS 3.15.1 第31/37組 interior_line，4,339頂點，容器執行及清理0.499秒；6/6引擎控制通過，SQLite 2/2列還原一致。
- batch/audit/county_scope 兩模式共84次程式測試通過（64+14+6）；49/49資源閘門，32/32成果雜湊；隔離容器已移除。
- 7442、7441、7438、130549 四項目錄重查皆 OGDL 1.0；原提供機關顯名，非新增四個獨立來源。國土測繪圖資服務雲縣界版本標示2020/8、更新2026-11-26；鄉鎮2023-03-23、村里2026-11-26；目錄EPSG:3824 不作原始PRJ或EPSG:4326證明。130549 為2017起歷史村里界索引，不能代替原始縣界。
- 官方縣界ZIP有限請求 curl 28、HTTP000、0 bytes，原始PRJ、最新幾何及離島覆蓋未核；130549 CSV 網頁取讀亦失敗。未重複下載、未繞過限制。
- 本機研究 commit c496e55f1bbc2133bca470484424ae0ebab98c31；拓撲收據 SHA256 a4228032b342aed3bc6855a1f33a2792e0eec64bb458b42e308a746fbcbc5bfc；下載收據 SHA256 98385b064a8cfe09147256c142222f67488794ffccb65a04e3f32992fecf4699；來源清冊 SHA256 0e3b7a8875c3a57e92524f879f8ccc5ca5c2f764a7d29ed952f4c62c1d177b5b。
- 來源：https://data.gov.tw/dataset/7442 、https://data.gov.tw/dataset/7441 、https://data.gov.tw/dataset/7438 、https://data.gov.tw/dataset/130549 、https://maps.nlsc.gov.tw/pro/download.jsp 、https://data.gov.tw/license 。
- 只交去敏統計；review_required/not_cleared；新增位置候選/發布/訓練0，不改正式庫、產品、S3。未獨立完成最新縣界驗收，MANAGER/MAIN 採用待確認。

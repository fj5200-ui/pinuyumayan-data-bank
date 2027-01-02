# B42｜清理生命週期候選整合與縣界介接範圍補證
2027-01-02（Asia/Taipei）；GIS-BOUNDARY-001，INT-Z1-CORE-GIS-01。
- 重核 B39 34/34、B41 Z1 16/16、B41外部包9/9檔案。B39仍為拓撲基準34/37。B42 在第6次資源閘門 I/O Full PSI avg10=1.08%（門檻<1%）中止，未到Docker建立階段；5/6閘門通過。不得推定壓力來源，未啟動新引擎或改產品。
- 新隔離候選將run拆為有限時create、完整ID與專屬名稱/標籤/唯讀掛載查驗、再檢資源、start；清理以完整ID操作，stop後及rm前再次核對；未確認建立且查無容器視為creation_uncertain，不視為已清理；不force、不刪volume。既有映像宣告資料卷以1MiB tmpfs候選替代。原B41保留。
- Z1既有程式78次測試、同一Z1候選新增mock生命週期20次通過；外部隔離合成測試42次通過（含既有身分測試，與Z1重疊，不當作獨立實體驗收）。Z1 21/21成果雜湊通過，獨立本機commit 94033a3c9383cf5e034b394493601ff6a974e898。真實Docker create/start/cleanup與延遲建立仍未驗收，候選不取代B39。
- 官方32158 CSV網頁可見2列服務：CITY WMS EPSG:4326、CITY WMTS EPSG:3857；僅服務輸出座標，不等於7442原始向量CRS，亦不證明幾何或版別。7442原始SHP/GML未取得；官方2026-12更新公告的附件文字列為2026-11-26兩筆新北村里異動，附件截圖未取得，不據此推定臺東縣界無異動。
- 32158/7442/6402/6246/114131/177346六個官方目錄均標OGDL 1.0。前三類文化資產欄位涉及位置、公告、內容與媒體，另依文化及第三方權利審查；客家資料不得推定為卑南族。只核目錄/服務CSV可見列，未下載原始文化資料、媒體或座標；未與全庫來源清冊去重。來源：https://data.gov.tw/dataset/32158 https://data.gov.tw/dataset/7442 https://data.gov.tw/dataset/6402 https://data.gov.tw/dataset/6246 https://data.gov.tw/dataset/114131 https://data.gov.tw/dataset/177346 https://data.gov.tw/license https://www.nlsc.gov.tw/en/NLSC_Content.aspx?n=2109&s=343649&sms=10297
- 新增原始地理資料、正式位置候選、媒體授權、發布、訓練核准均0。維持review_required/not_cleared。不重開E04、不改正式庫、不另派工。回滾：不採候選，保持B39；安全閘門通過後才做真實生命週期及剩餘3組驗證。

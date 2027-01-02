# B39｜歷史拓撲第34組與醫療資料補證
2027-01-02 Asia/Taipei。延續 B38，非最新縣界核定、非 E04 重開。
- B38 34/34 檔案雜湊相符；歷史候選本輪 1 組 GEOS 3.15.1 interior_line，累計 34/37（尚餘3）；4968 頂點轉換；引擎及清理 0.529 秒。既有1629外框排除不計入精確驗收。
- 32+32拓撲、7+7稽核、4+4醫療合成測試均通過；6項引擎控制、SQLite備份及還原2列一致；56次資源安全閘門通過；CPU Some/IO Full/Memory Full avg10 最大值0.60%/0.18%/0.00%；自身容器已移除。B39 34/34 檔案雜湊相符。
- 168341官方目錄2027-01-02更新，檔案標示07:00:39；實際有限下載 curl 56 / HTTP 000 / 0 bytes，未取得新版。R286 2026-12-20歷史CSV原始SHA256驗證相符，重解析37494來源列，臺東地址篩選270筆，16鄉鎮名稱覆蓋（另1筆鄉鎮未辨識），270唯一來源ID；非最新營運或空間驗證。醫療、診所、藥局、國小來源5個目錄均OGDL 1.0（15393/168341/39283/6134/6087）；保留原授權，藥局個人欄不納入，健保合約/開業/地址/位置/服務時效分開。
- 官方來源：https://data.gov.tw/dataset/168341 、https://data.gov.tw/dataset/15393 、https://data.gov.tw/dataset/39283 、https://data.gov.tw/dataset/6134 、https://data.gov.tw/dataset/6087 、https://data.gov.tw/license 。
- Z1隔離本機提交 1dbc9f3a56d6a9737de84c1608cecdaf2e5589b9；拓撲收據 SHA256 1f27cfa29d4fd3fa137733b501c66162c487bf67c42d32c1e788f81c99cdc633；醫療收據 SHA256 bc64ed202e8ee7bab7014e875de164122ac2a2a9630275c76883199b70dff25c；來源清冊 SHA256 f5cf0dd1ae1fba126ad6a05f4182370d11a4484cd1bd837c3616ae6eb11327e6。
- 新增正式入庫、發布、核定位置、訓練權均0。未執行PostgreSQL還原或全庫重新統計。review_required/not_cleared；不修改正式庫、平台 main、S3或產品服務。只提供去敏統計；不另派工。
# GIS-SIGN-001｜B44 通訊參考點業者時態及驗證範圍補證
2027-01-02 Asia/Taipei｜去敏研究增量｜review_required / not_cleared；非新派工、非正式發布。
## 來源與裁定
- 106640 https://data.gov.tw/dataset/106640 與 G07 https://data.moa.gov.tw/open_detail.aspx?id=G07 ：中文目錄列4家歷史/現行業者欄位，目錄更新2026-12-02 16:23；英文目錄 https://data.gov.tw/en/datasets/106640 列5家，含台灣之星。兩者是目錄描述差異，非原始DBF/CSV實測，不能推定現行訊號。
- 173076 https://data.gov.tw/dataset/173076 ：2026-12-09 10:11目錄；路標參考、非路況或線型；J40來源頁本輪開啟失敗，未取得原檔。
- 160533 https://data.gov.tw/dataset/160533 ：數位發展部2020–2023改善計畫，2025-04-29 15:47目錄；工程改善點不等同通訊實測或即時涵蓋。不下載位置。
- 三項目錄均 OGDL 1.0 https://data.gov.tw/license ，保留原機關顯名；不自動套CC標章、不推定文化/媒體權。
- 台灣之星2023-12-01併入台灣大哥大：https://corp.taiwanmobile.com/press-release/news/press_20231201_405633.html；亞太電信2023-12-15併入遠傳：https://enterprise.fetnet.net/content/ebu/tw/news-service/2023/annoucement/annoucement2023.html。法人承繼不等同個別點位訊號延續。保留原業者、觀測日期、原始狀態、法人承繼及合併日期；現行涵蓋預設未知。
## 實測及限制
B43外部包SHA256 a6a716911112f344bda74abfaf850c09f579263a305b18db8d0ae1d799ab9068，14/14檔案重新校驗。B44外部研究候選正常/最佳化14+14次測試通過；同一B43固定manifest下3個依賴檔2739 bytes、全量14檔33660 bytes（不含manifest本身），局部驗證不能代替歷史全量校驗；未接入Z1、未測相同範圍速度。
Z1 B43固定版本複驗後B44獨立重試98/98程式測試通過；第7次執行期gate I/O Full avg10=1.08%超過1%門檻，中止於建立容器前。拓撲仍34/37、B39基準不變、真實Docker生命週期未驗收。B44外部SQLite 5列兩表備份/SQL還原一致，16/16成果SHA256通過，外部包SHA256 b06cc8294ae3790d9b1e27f27c31dd57d52d5117a32870474af0a5af4a4d7bf4。外部與Z1交付獨立。實際新原始點位0、媒體0、位置核定0、發布0；三目錄未全庫去重。保留既有#15 49.8095m差異與PRJ待核，不重開E04，不干預產品，不授訓練權。
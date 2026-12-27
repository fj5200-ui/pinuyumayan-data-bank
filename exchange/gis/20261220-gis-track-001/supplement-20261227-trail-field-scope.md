# GIS-TRACK-001｜步道高程單位及行程範圍補證
2026-12-27 Asia/Taipei；既有補位單增量，非 Muse 新送審裁決，不重開 E04。
- 208 綠島阿眉山：官方個別頁 https://recreation.forest.gov.tw/Trail/RT?tr_id=208&typ= 2026-12-26 顯示開放；敘述「276尺」與同頁景觀欄276公尺不一致，結構欄位海拔170–277公尺、落差107公尺數學一致。尺的語義未核，不自動換算或修正；276公尺山峰主張不等於277公尺路線最高值。原文與事實主張分欄，不核定測量基準。
- 同頁去回各0.94公里，推導行程1.88公里，不能把步道全長0.94當往返；非GIS實測長度。209個別頁 https://recreation.forest.gov.tw/Trail/RT?tr_id=209&typ=3 2026-12-27 顯示開放，長220公尺；不推定往返。
- 分署 https://taitung.forest.gov.tw/travel/trail 本輪7列（6開、1暫停），208/209缺列既有R375已記，非封閉或完整縣域名錄；園區 https://recreation.forest.gov.tw/Forest/RA?typ_id=0700001 榕蔭子步道因風災暫停，與全園/分署列表分離。170東段仍暫停、須另行公告，不因2026-12-31到期自動開放。
- 71520、71522、31143三個目錄原OGDL 1.0（農業部，https://data.gov.tw/license），各JSON連結本輪網頁工具未能取得；40084目錄開啟失敗，不更新其授權。五個官網頁再利用權待核，僅研究事實摘要，不複製媒體。
- 本機正常/-O各13/13合成測試，SQLite 2表24列備份/SQL還原一致，父coverage ZIP 21/21清冊通過。新交付GIS-20261227-trail-field-scope.zip SHA256 93aaecfc436f071b018861ee96d7a06d69186e555084f0ee23d5c8f2c825509f；local commit f2e9215af044b20e23d7294491895826153fae8b（原對話交付，未上傳Z1）。非實檔GIS驗收。
- 歷史行政界遠端清冊3/3通過、傳輸ready但本機DNS error6，GEOS仍10/17、17/120；本輪不啟容器，不改正式庫。
所有記錄 review_required/not_cleared；無新增位置候選、幾何、核定媒體、發布或訓練。請既有#4補證時納入單位、量測對象和距離語義，不另派工。回滾不採用此增量。

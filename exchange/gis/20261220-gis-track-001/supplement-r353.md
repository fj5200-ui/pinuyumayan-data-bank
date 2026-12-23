# R353｜GIS-TRACK-001 安通 201/210 代碼補證
查證：2026-12-23 Asia/Taipei；既有 request commit dc5102780e5954e0ae46f24250b71374b28c3f06 / blob 6f98b60a473a8481571a115a5372b637f9c7a8df。非新補位單，非 Muse 送件裁決。

- 林務局《台灣山林悠遊網開放資料列表及內容》更新日期 2022-03-18，解析文字第9頁列201為安通越嶺古道東段，第10頁列210同名，備註「早期誤增，可略」。來源：https://recreation.forest.gov.tw/Files/Service/Document/%E6%9E%97%E5%8B%99%E5%B1%80%E5%8F%B0%E7%81%A3%E5%B1%B1%E6%9E%97%E6%82%A0%E9%81%8A%E7%B6%B2%E9%96%8B%E6%94%BE%E8%B3%87%E6%96%99%E5%88%97%E8%A1%A8%E5%8F%8A%E5%85%A7%E5%AE%B9.pdf 。兩頁截圖工具均失敗，未取得 PDF 位元檔或 SHA256，僅解析文字證據。
- 現行官方東段頁 https://recreation.forest.gov.tw/Trail/RT?tr_id=201&typ=1 使用201；西段頁 https://recreation.forest.gov.tw/Trail/RT?tr_id=153 使用153，應獨立。201頁長4.04公里，屬官方聲明非獨立測量。
- https://data.gov.tw/dataset/40085 仍以210標示 KMZ，OGDL 1.0，目錄更新2025-12-23 14:09。其 JSON 資源 https://data.moa.gov.tw/api/FileToJson.ashx?DataId=869&DataTable=OpenDataList 本輪仍無法取得；未下載幾何。
- 判定：201為現行頁面識別，210有官方歷史誤增證據；列歷史誤增關聯候選，不自動合併原始紀錄、不移轉210的KMZ至201，不刪除210，不與153混合。原始軌跡、版本、CRS、拓撲、空間關聯仍待實測。此補證不代替 Muse 隔離複驗。
- 所有資料 review_required / not_cleared，位置/媒體/發布/訓練均不核定；不動正式庫、不重開E04、不改R33。
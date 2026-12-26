# GIS-TRANSIT-001 增量補證｜2026-12-27

固定原研究單 bbac1ce377f8dfe6bf6f154343f67b2eac54f4d7，blob 4cfd54a0d3a3c661fa27188ddb2d78c34633f80b。不是 Muse 送審裁決，不重開 E04。

## 新證據與限制
- 交通部觀光署台灣好行時刻表 https://www.taiwantrip.com.tw/Frontend/Route/Schedule?routeId=R0012 ：去程8列、回程7列，共15個方向/站序觀察。
- 公路局 https://www.taiwanbus.tw/eBUSPage/Query/QueryResult.aspx?lan=C&rn=1687945746354&rno=8168A ：搜尋索引呈現14個連續站序，直接頁未提供動態清單；不宣稱即時API實測。以臺/台窄正規化，僅共用折返標籤即可將15個方向觀察對齊14個連續顯示序，15/15映射；首尾仍保留不同運行事件。此為顯示契約，不證明實體站位相同。
- 臺東縣政府2025-10-31消息 https://tour.taitung.gov.tw/zh-tw/news/details/6185 使用舊站名；現行兩種網頁觀察使用新名。尚無正式改名公告、同一StopUID或站位測量，兩個別名候選不合併。
- 93967 https://data.gov.tw/dataset/93967 與102885 https://data.gov.tw/dataset/102885 均目錄OGDL 1.0，原署名及 https://data.gov.tw/license 保留。前者目錄不列永久站牌ID，後者列stopuid/stopid/authorityid/stationid/stationgroupid及versionid。兩者原檔未取得；網頁內容/媒體權利另核，不複製原文。原生應用植物園非法緯度仍不採用。
- Z1 06:54:51 I/O full avg10 76.20%、avg60 73.12%，CPU some 0.01%，Beta HTTP200；不執行重型施工，未查證壓力來源。

## 本機實測
手工轉錄公開站名事實（非原始API），正常/-O各12項測試通過，SQLite三表49列（5來源、29顯示觀察、15映射）備份/SQL還原逐列一致、3份 integrity ok，16項SHA256及ZIP CRC通過。本機commit 52fede563302538d630475d2a67e1eeecfd97ead；ZIP SHA256 5e33f354627426915f5943b8d4bfa4aa9631d84b4d999bcc546d94d7cc45fef7。未上傳Z1或公開原始資料。

結論：新增顯示對帳證據，仍待實體站牌ID/CRS/來源權利；不自動合併、不另派工。正式入庫/發布/訓練0，review_required/not_cleared；回滾不採用增量、保留歷史。

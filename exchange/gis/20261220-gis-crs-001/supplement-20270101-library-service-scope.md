# GIS-CRS-001｜2027-01-01 圖書館服務範圍與時效補證（B15）

## CONTEXT
本件延續 #10；非新 Muse 送審裁決。既有原始名錄補證固定 commit 5b09751e978bd35742e21dd14a53b551bdaf9355（16/16候選及112組欄位原值相同）；此次不重下載，不把相同提供者名錄當獨立地理證據。17筆來源 CRS 仍未核定。

## 本輪官方證據（查證日期 2027-01-01）
- 國立公共資訊圖書館 https://plisnet.nlpi.edu.tw/Frontend/LibraryFamily/LibraryDetail?LIID=Lib0000507 ：異動日期 2026-02-09，平日（週二至五）09:00–18:30、週末09:00–17:30，假日隔日休館表述；電話尾碼0378。保留歷史原值，不覆蓋。
- 臺東縣政府文化處場館頁 https://culture.taitung.gov.tw/facility/%E8%87%BA%E6%9D%B1%E7%B8%A3%E7%AB%8B%E5%9C%96%E6%9B%B8%E9%A4%A8 ：平日（週二至五）09:00–21:00、週末09:00–17:30，週一、國定假日及月底休館；電話尾碼0331。兩個電話用途未核，不判定舊號失效。
- 文化處2027年1月號 https://culture.taitung.gov.tw/magazine/116-01 ，內頁索引 https://embed-rech-01.dialog.cm/taitung.culture/docs/116_1_ ，第48頁文字擷取：一般館藏時段與地方場館頁一致，自修區週二至日08:00–21:00，多媒體及探索館週二至日09:00–17:00，自助取還書區標全天候。元旦休館公告；不把一般館舍休館自動擴及全天候設備，設備當日實際運作未查。月刊與地方場館頁同提供者，非獨立實地證據；原圖/完整月刊未下載。
- 99567 https://data.gov.tw/dataset/99567 ，國立公共資訊圖書館，OGDL 1.0、免費、詮釋資料更新2026-07-16；欄位包括經緯度、地址及簡介，但未列開放時間或 CRS。https://data.gov.tw/license 顯名義務；不將資料集授權延伸到月刊、網站照片或藝術作品。網站與月刊的原文及媒體授權未另核，只記公開事實及來源。
- 館方網站 https://libwww.ccl.ttct.edu.tw/ 本輪網頁讀取失敗，不推定服務停止。

## PLAN / DECISIONS
一般館舍與個別服務區域分開；常態時段、日期例外、資料時間與實際營運狀態分開。較新主管機關的2027年1月資料作研究候選，不刪除國資圖舊值。平日結束時間相差150分鐘；地址在兩個機關頁面一致，但非 CRS 證明。欄位候選不等於發布。以下純合成函式只驗證範圍與日期優先順序、同範圍矛盾留空，不解析星期、假日、跨日時段，亦不接入產品。

```js
function evaluate(records, scope, day, date) {
  const matches = records.filter(r => r.scope === scope && r.day === day && r.from <= date && (!r.to || date <= r.to));
  const exact = matches.filter(r => r.kind === "date_exception" && r.date === date);
  const ordinary = matches.filter(r => r.kind === "regular");
  const picked = exact.length ? exact : ordinary;
  const values = [...new Set(picked.map(r => r.value))];
  return { status: values.length === 0 ? "missing" : values.length === 1 ? "candidate" : "conflict", value: values.length === 1 ? values[0] : null, publication: "not_cleared" };
}
(scope,day,value,extra={})=>({scope,day,value,kind:"regular",from:"2027-01-01",to:"2027-01-31",...extra})
const rows=[
  {
    "scope": "main",
    "day": "weekday",
    "value": "09:00–21:00",
    "kind": "regular",
    "from": "2027-01-01",
    "to": "2027-01-31"
  },
  {
    "scope": "main",
    "day": "weekend",
    "value": "09:00–17:30",
    "kind": "regular",
    "from": "2027-01-01",
    "to": "2027-01-31"
  },
  {
    "scope": "study",
    "day": "weekday",
    "value": "08:00–21:00",
    "kind": "regular",
    "from": "2027-01-01",
    "to": "2027-01-31"
  },
  {
    "scope": "media",
    "day": "weekday",
    "value": "09:00–17:00",
    "kind": "regular",
    "from": "2027-01-01",
    "to": "2027-01-31"
  },
  {
    "scope": "self_service",
    "day": "weekday",
    "value": "24h",
    "kind": "regular",
    "from": "2027-01-01",
    "to": "2027-01-31"
  },
  {
    "scope": "main",
    "day": "weekday",
    "value": "closed",
    "kind": "date_exception",
    "from": "2027-01-01",
    "to": "2027-01-31",
    "date": "2027-01-01"
  }
];
```
本輪隔離 JS 測試（合成、非真實服務探測）：
- regular main: PASS
- weekend: PASS
- study independent: PASS
- media independent: PASS
- exception exact date: PASS
- exception no scope inheritance: PASS
- unknown scope fail closed: PASS
- expired month: PASS
- same-scope contradiction: PASS
- candidate not publication: PASS
合計 10/10。不改正式資料或產品。
## 資源與限制
Z1 I/O safety gate 未通過；重型幾何、全庫雜湊及還原均未執行。研究僅在獨立環境進行。本輪新增原始地理列、位置候選、發布、訓練權均為0，17點CRS仍待核。維持 review_required/not_cleared。無新的送審件、不另派工、不重開E04。回滾：不採用本補證，保持原版；不刪除歷史。

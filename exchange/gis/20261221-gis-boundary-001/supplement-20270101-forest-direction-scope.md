# GIS-BOUNDARY-001｜林道方向、里程與拓撲判定範圍補證
查證：2027-01-01（Asia/Taipei）。B12 仍為歷史精確拓撲錨點 12/37；B13 首次資源安全檢查未通過，新增實體配對 0。以下為不占用 Z1 的公開來源及本輪合成測試，不是新原始圖資驗收。

## 來源證據
- 農業部林道分布圖 38213：https://data.gov.tw/dataset/38213 ，目錄 OGDL 1.0、免費、詮釋資料更新 2026-10-12 11:30。搜尋索引顯示 2024-03-13 機關回覆確認端點資料與線段方向需分別處理，並稱方向調整作業進行中；2026-10-15 機關回覆表示曾修正圖資下載開啟問題。直接頁面擷取未呈現這些回覆，故此兩條屬搜尋索引所見機關回覆，未獨立核實原始版本修正結果。
- 農業部林道清單 9806：https://data.gov.tw/dataset/9806 ，目錄 OGDL 1.0、免費、詮釋資料更新 2025-12-23 11:09；具編號、原編碼、起訖點、端點坐標及不同長度欄位，提供 JSON/CSV/XML。目錄更新時間不等於圖資版本，未下載或新增入庫。
- 授權：https://data.gov.tw/license 。保留提供機關顯名，未選擇轉採 CC BY，不使用 CC 標章。沒有媒體權利或文化核定推論。

## 本輪合成回歸（非 Z1、非真實林道）
Shapely 2.1.2；合成線段長度 5、同一中途點的正反向投影里程 1 與 4（無量綱）。六項檢查全部通過：幾何拓撲相等、總長相同、與合成矩形 DE-9IM 相同、中途點投影里程不同、兩里程合計等於總長、端點對調。
重現：
```python
from shapely.geometry import LineString, box, Point
from math import isclose
l=LineString([(0,0),(2,0),(2,3)])
r=LineString(list(l.coords)[::-1])
p=Point(1,0)
assert l.equals(r)
assert isclose(l.length,r.length)
assert l.relate(box(1,-1,3,1))==r.relate(box(1,-1,3,1))
assert not isclose(l.project(p),r.project(p))
assert isclose(l.project(p)+r.project(p),l.length)
assert l.coords[0]==r.coords[-1] and l.coords[-1]==r.coords[0]
```
所有數字皆合成測試數據，非地理點位。

## 裁定
拓撲/長度通過不得提升里程方向、通行現況、CRS 或位置發布狀態。後續比對原始版本、編碼、端點身份、CRS/軸序、里程方向與長度欄位語義；方向未核保持 unknown，不自動 reverse 或融合。既有案件內補證，無新派工。維持 review_required / not_cleared；不改正式庫、不發布、不訓練。
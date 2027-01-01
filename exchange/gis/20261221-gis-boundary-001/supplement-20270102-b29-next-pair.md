# B29 歷史拓撲與餐飲快照欄位補證（2027-01-02，臺灣時間）

GIS-BOUNDARY-001 / INT-Z1-CORE-GIS-01。B28 28項清冊校驗通過；接續第24組，interior_line，累計24/37（64.86%），GEOS 3.15.1-CAPI-1.21.2 六項控制通過，0.540秒，5716頂點；SQLite兩列備份/SQL還原一致。歷史外框排除1629組不計入精確驗收，不核定現行界線或文化範圍。

餐飲歷史V2.0官方下載快照7779，來源更新2026-12-05T02:30:30+08:00，原檔SHA256 b654ffb75fd58b0cb3749af89de037108daebfd20ee16176a59456c3d665add7 與歷史清冊一致。全國4648列，臺東依來源地址文字篩選80列、80個非空唯一來源ID（非獨立地點），11/16鄉鎮有資料；80/80名稱、簡介、街道地址、座標數值範圍及ServiceStatus非空；Images、ServiceTimeInfo、Geometry、WebsiteURL非空均0/80。無新原檔下載，未核定CRS、時效、文化或媒體，未完成景點/旅宿地區覆蓋。現行7777/7780/7779目錄V2.1與OGDL 1.0（https://data.gov.tw/license）不回填歷史原檔授權。

正常/最佳化模式90次程式測試通過；46次資源閘門通過，CPU Some最高1.08%、I/O Full最高0.08%、Memory Full 0%；隔離GEOS容器已確認移除。成果清冊校驗通過，本機研究commit f1d3ca8db58fd1660eb083775098567a24427c58；拓撲收據SHA256 34f24cdad054ff7cd4eea0b5695f98cef5bc608a85206fa4a35feddc5d7b5e42；餐飲收據SHA256 7d0c452b28ce1f8d7f994664b7ce91b0a1d2344e403f3c34ea68e5e371cfd1a3。

本件僅去敏增量，無原始座標/個資，不重複派工；review_required/not_cleared，不發布、不訓練、不改正式資料庫或產品。不採用B29即可沿用B28，不刪資料。MAIN採用與獨立複驗待確認。

# B30 增量研究補證｜2027-01-02 Asia/Taipei
GIS-BOUNDARY-001 / INT-Z1-CORE-GIS-01；非新送審裁決，不重開 E04。
- B29 固定本機 commit f1d3ca8db58fd1660eb083775098567a24427c58；實際 SHA256SUMS 32/32 相符，前報 31 為計數誤差。保留初次預期數錯誤失敗紀錄並按實際清冊修正。
- 歷史幾何候選第25/37組 GEOS 判定 geos_disjoint；本輪處理8094頂點，6個引擎控制測試通過，0.469秒；既有1629外框排除不計精確驗收。不是現行界線核定。
- 7780 歷史 V2.0 旅宿快照（2026-12-05）SHA256 c6139e7af942aad0e376023a752c0002dfba143e7ee456235d5a683e6cdb1023 匹配，15691全國列，1648臺東地址篩選列、16/16行政區有列、1648不同來源ID、重複來源ID群0；名稱/簡介/街道地址/座標範圍/服務狀態/登記證欄/無障礙房數欄均1648非空，圖片欄320、網站324、營業時間及面形0。非獨立地點、非營運核定、非媒體授權；原始CRS及歷史授權鏈未核。
- 7780（https://data.gov.tw/dataset/7780）現行 V2.1、10367（https://data.gov.tw/dataset/10367）標準索引皆 OGDL 1.0（https://data.gov.tw/license）；10367 官方 CSV 指向 V2.0 PDF，發布年月112年1月，兩版 PDF 本輪未成功讀取。現行旅宿營運資格另查主管機關名錄。
- 正常/最佳化程式測試90次、GEOS控制6項；SQLite研究收據備份及SQL還原2列相符；資源閘門100/100，最高CPU Some 0.47%、I/O Full 0%、Memory Full 0%；研究容器已移除。未做PostgreSQL還原及效能A/B。
- 隔離本機 commit 542aeaaa89e99b1fbd4bf1c8f1d9fb3942042ff7；35項成果雜湊相符。
- 拓撲收據 SHA256 7865cf3dee37d6d4a9a25cf6ede17fdad125dc4b6980dbd2378408e76f973fd2；旅宿收據 00fb04e79f0ea0a4522aa1dfcd83ae8616b829ab7b4183cead4f971aa9e215d9；清冊 0ca1c09c484d1885fa35baf629c398d5ef2a271dc6965e26ac1013cbd3601e01。
- 下一步：剩12組歷史候選、景點快照篩選、旅宿CRS及登記現況/權利補證。無原始座標、受限資料、私密資訊上傳。維持 review_required / not_cleared；新增可採用位置、核定媒體、正式入庫、發布皆0。MAIN採用及MANAGER複驗待確認。

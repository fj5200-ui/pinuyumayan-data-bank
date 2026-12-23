# R365｜行政界 WMS 服務索引 CSV 格式補證（非裁決）
2026-12-24 Asia/Taipei；既有 #16 增量，不重開 E04、不新增派工。固定開工交換區 commit 9d5404fc712f1ce6ddac157fc2118d3abcd26fb8。
- 176214 官方 CSV：https://data.gov.tw/dataset/176214 ，Z1 HTTP 200、1994 bytes，SHA256 58484cc087da6189f44b0ea2966178e59f7ec79e8c61e63e19fd6cdf703f29de（診斷重取同雜湊）。兩個標題列之外六筆資料，6/6 實際九欄而非六欄；URL 中 BBOX 逗號未用 CSV 引號包覆，普通 DictReader 截斷 URL，SRS/LAYERS/FORMAT 等遺失。離線特定規則重組後 6/6 符合 WMS 1.1.1、GetMap、SRS EPSG:4326、Village、PNG 與四值 BBOX 數值範圍；僅修復候選，不覆寫來源、不發送 WMS 請求。服務 CRS 非原始向量 CRS，例示 BBOX 非臺東行政區幾何。
- 173809、173810 兩項 112 年製圖草案索引各 359 bytes、各一筆實際文件索引，SHA256 分別 fd2e36787c34039a9dd8e8bcf5dea31da2595cf23fe4826308696b0f2cf04362、5e885db72a968a125bd088d28d0bf213e1c5f92b5f32af44221f730a584a0a53。原 PDF 未取得，不把草案當核定文件。三份公開索引本地重建位元與 Z1 實算 SHA256 全相符；原授權 OGDL 1.0、內政部國土測繪中心顯名。
- 7442 官方 2025-05-23、2024-02-22 回覆以龜山島、金門為例說明行政界可能包括海域，不能用陸域面積直接否決行政界；非臺東實測。https://data.gov.tw/dataset/7442?page=1 、https://data.gov.tw/dataset/7442?page=4 。
- R304 13/13、R266 6/6、R364 10/10 歷史成員雜湊通過；本地正常及 -O 各15/15測試，SQLite備份重開3來源/8觀察全相符。本地研究 commit 6d2d1d4782a3a4e48a42dd2b16ff0576680bac09，ZIP SHA256 288c7052628a62fbc4abd0f8045dcabea5fa9769d4bacb9f5c53bf1d31c4998e（完整包僅本對話交付）。
- 原縣界向量、原始 CRS、16鄉鎮及離島空間覆蓋仍未核；位置候選與發布新增0。維持 review_required/not_cleared，不改正式庫、不授訓練權。回滾：不採用本補證，既有基準不變。

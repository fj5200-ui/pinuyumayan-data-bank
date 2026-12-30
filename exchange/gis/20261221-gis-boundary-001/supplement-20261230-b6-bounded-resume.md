# GIS-BOUNDARY-001｜2026-12-30 B6 有限續驗補證

研究限定｜review_required / not_cleared；非正式縣界驗收，非發布或訓練權利。延續 #16 既有補位，不開新件、不重開 E04。

- B5 父版 commit 951243540aaf504cece0723a82cccf80cc4211ad；30/30 清冊驗證。固定歷史來源及 prefilter 19 項清冊重核，重算首組 B5 指紋相符。
- B6 每次最多掃描八條路線、三組新配對；本次實際轉換 8 條、17108 頂點，取得 2 組新配對（皆 GEOS disjoint）；歷史 37 組外框候選累計 3/37，剩 34 組。1629 外框排除仍非 GEOS 精確驗證。未公開路線身分、原始資料或座標。
- GEOS 3.15.1-CAPI-1.21.2，6 合成引擎對照通過；正常/-O 各 12/12，SQLite 備份／SQL 還原 3 列一致。15 次資源閘門取樣全通過，最高 CPU Some 0.64%，I/O Full / Memory Full 0%；專屬容器已確認移除。
- Z1 獨立研究 commit 736f7079c13d2ab74221bfd1f937dc44d7c972d4，25 項清冊；receipt SHA256 b67d3bb97fd98b1417eb661f6c3d365c65a23f213d3fae6ae4d4f5c3021e521e，manifest SHA256 bd99e79dff3e4e4fac2ad4d43d17dce598edeceb74758e763b1b991b9acd28be。
- 後續資源取樣 CPU Some 2.45% 超既有 2% 門檻，來源補證改在本地保存，未寫入 Z1。未歸因開發容器。Beta 前後 HTTP 200。
- 五既有官方目錄均 OGDL 1.0：40454、99567、FAC_P_29、165583、30794。原始新資料 0、位置候選 0、媒體核定 0、發布／訓練 0；中文/英文目錄版本差異非原檔改版證據。來源連結 https://data.gov.tw/dataset/40454 https://data.gov.tw/dataset/99567 https://data.moenv.gov.tw/dataset/detail/FAC_P_29 https://data.gov.tw/dataset/165583 https://data.gov.tw/dataset/30794 https://data.gov.tw/license 。
- 限制：歷史 CRS84 與 KML WGS84 平面診斷，不是新版縣界、測製年代、位置精度或文化核定；未做 34 組剩餘候選或正式 PostGIS 還原。續跑須以 B6 末筆指紋重核、不得把已核定配對重計。回滾：保留 B5 及原始 prefilter，B6 僅研究增量。未動正式庫、main 產品分支、S3、開發服務、部署、排程或費用。

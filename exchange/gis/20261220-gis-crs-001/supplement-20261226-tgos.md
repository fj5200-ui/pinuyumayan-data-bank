# GIS-CRS-001 增量補證｜2026-12-26
非新送審、非 verdict，既有17筆 source_crs=null 不變。
R308 曾未取得 178498 CSV；本輪 Z1 在三互斥鎖及資源閘下以官方公開端點一次取得 HTTP 200、text/csv、2740 bytes。來源：https://data.gov.tw/dataset/178498 ，提供者內政部資訊服務司，OGDL 1.0 目錄層級 https://data.gov.tw/license 。
原始 SHA256 e03fdd99a22e008ca07bf33239de3de65936bbc291efabe32240943fb3408b4e。
實測：24列、24唯一名稱、0欄數異常；24/24 BBOX 數值合法；CRS 原標籤 EPSG:4326(WGS84經緯度) 23、EPSG:4326(WGS85經緯度) 1；空間範圍臺澎金馬16、臺灣本島8。WGS85 字面異常保留，不自行改正；清單不含本17筆逐筆原始來源證據，BBOX不等於圖徵，目錄授權不傳遞到每個圖層。
Z1隔離研究 commit a31352e99b7eff122d23767188b41eac56316b8d，去敏 CRS 統計檔 SHA256 37c0df549481bd22faac6862b86a816dc98d950c3c6766818cfcf917ed67c067；7/7原清冊及1/1增量清冊校驗。無新位置採用、媒體核定、發布、訓練；review_required / not_cleared。既有補位不重複派工、不重開 E04、不改正式庫。
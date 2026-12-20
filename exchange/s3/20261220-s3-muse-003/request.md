# S3-MUSE-003｜P0 媒體與解碼收據關聯

基線：49,535 交付物件（41,193 audio/wav、8,220 audio/mpeg、122 audio/mp4），既有全文 SHA-256 checkpoint 49,535/49,535 非新解碼；歷史解碼49,217及修復318為待綁定證據，不先假定兩集合互斥或現版均吻合。

先查既有作業、鎖與安全條件，唯讀固定 delivery.sqlite3、decoded-objects.jsonl、repair-objects.jsonl 及衍生收據版本與 SHA-256。按唯一物件/來源 ID、版本、SHA-256、bytes、格式及完整解碼結果逐筆關聯，列出 exact_match、missing、conflict、duplicate、changed、needs_decode，提供分母及集合交集/去重；122 audio/mp4 以既有 ffprobe 軌道證據分列，未觀測者標未知，不以 MIME 或副檔名代替。若只缺收據先補索引，僅對變更/缺失者在原1%啟動、2%執行 PSI、三鎖、低併發及有限窗口下執行必要完整解碼，遇阻停止並回報 checkpoint。不得重掃已核本體、安裝工具、重製、刪除、公開、授予訓練權利或改正式庫。不要與 S3 排程重型工作競爭。

交付去敏摘要、清冊與腳本指紋、逐列證據受控路徑或摘要 hash、未匹配例外、實際時間、PSI/鎖與失敗原因。語言、文化和授權維持 review_required/not_cleared。回件依 exchange/README.md，勿把私有物件路徑或內容上傳公共 repo。

# 消費途徑清單與撤權阻擋約束（CULTURE-004-E02 必查 1）

原則：`rights.revocation_blocks` 的效力必須跨越**所有**讀得到 `core.records`
內容的途徑。只在公開視圖擋、其他途徑直查底表，等於沒擋。本清單逐項盤點
本原型目前的消費途徑與狀態；新途徑上線前必須依文末約束條款驗收。

## 消費途徑清單（2026-12-20 E02 盤點）

| # | 途徑 | 主體 | 阻擋狀態 | 證據 |
|---|------|------|----------|------|
| 1 | `published_views.records`（v3.1 版視圖） | core.records | **已驗證** | 視圖條件含 `NOT EXISTS(active revocation_blocks)`；E02 實測：合成 approved+cleared 紀錄加阻擋後，superuser 與 API 角色皆不可見，合法解除後恢復可見。註：正式庫目前仍是 v2 視圖（無阻擋條件），v3.1 視圖待裁決套用 |
| 2 | API 唯讀角色 `rdc_api_readonly` | core.records | **已驗證** | 僅授 `published_views` SELECT；E01 實測私有表 15/15 DENIED、寫入與 pg_read_file 亦 DENIED；只能經視圖讀取，故繼承 #1 的阻擋 |
| 3 | 瀏覽包匯出（Space `browse-pack/records.json`） | core.records | **已存在・未接阻擋（受約束）** | 產製方式為直查 core.records 欄位白名單匯出（不出 raw 全文、不出詞彙原文、不出精確座標），產製時點早於阻擋表存在，且全批紀錄皆 review_required/not_cleared、Space 為研究側內部瀏覽、非公開發布。目前正式庫尚無任何阻擋列（v3.1 未套用），故無現存暴露；**下次重新產製前必須實際排除 active 阻擋紀錄，否則不得產製——標示、註記或狀態欄揭露不得代替排除**（見約束 C3）。E03 已逐筆盤點 12 筆限制性證據紀錄在現行包內的實際欄位與內容層級（見 E03 收據）：全數在包、皆屬白名單後設層級（摘要＋研究註記＋授權文字字串），無 raw 全文/詞彙/媒體本體；其處置依 C3 第 2 款 |
| 4 | `published_views.corpus_objects` | corpus.corpus_objects | **未建置-受約束** | 語料尚未匯入（0 筆）；視圖以自身 license_status 把關。revocation_blocks 以 core record_id 為鍵，不適用於語料物件；語料匯入時必須自帶等效撤權機制（見約束 C4） |
| 5 | `published_views.assets` | media.assets | **未建置-受約束** | 媒體資產尚未匯入（0 筆）；同 #4 |
| 6 | `published_views.gis_features` | gis.features | **已驗證（獨立機制）** | GIS 不用 revocation_blocks；其權利把關為 rights_records 逐筆證據＋E04 六重條件閘門（圖層連動、證據缺失/矛盾預設禁止、fuzzed 封鎖），已於 GIS-R279-E04 在隔離副本六項實測通過並經 GIS 軌裁決採納為升版基準 |
| 7 | 匯入器 / 原地升級器 | core.records（寫入方） | **已驗證** | 只 upsert `active=true`（偵測到限制證據時），程式碼全數 grep 確認無寫入 `active=false` 的路徑；E02 實測：來源在新批次重新標示 cleared，匯入後既有阻擋仍 active（不解除、不覆蓋） |
| 8 | 網站智慧助手 RAG 檢索 | 未來途徑 | **未建置-受約束** | 尚不存在；上線前須依約束 C1–C2 驗收 |
| 9 | AI 訓練資料匯出 | 未來途徑 | **未建置-受約束** | 尚不存在；且全批 ai_training_status=not_cleared，本來即不得匯出；上線前須依約束驗收 |
| 10 | 搜尋索引 / 快取 | 未來途徑 | **未建置-受約束** | 尚不存在；索引與快取必須有阻擋同步與失效機制（見約束 C5） |

## 約束條款（對未來途徑與重新產製具拘束力）

- **C1（阻擋繼承）**：任何新消費途徑不得直查 `core.records` 底表對外提供
  內容；必須經查阻擋的視圖層，或在自身查詢中實作等效的
  `NOT EXISTS(active revocation_blocks)` 條件，並以「已核准＋已清權＋遭
  阻擋」的合成紀錄實測不可見後才准上線。
- **C2（預設禁止）**：途徑無法證明已接阻擋檢查時，預設不得上線；「之後
  再補」不成立。
- **C3（匯出類）**：任何批次匯出（瀏覽包、語料包、訓練包、備份對外提供
  等）在產製當下必須**實際排除** active 阻擋紀錄，並在產製紀錄中註明
  排除筆數與 ID；**以標示、註記、加註狀態欄或其他揭露方式呈現阻擋紀錄，
  不構成排除**——匯出物中不得出現遭 active 阻擋紀錄的任何欄位內容。
  匯出物一旦產製，後續新增的阻擋不溯及既往——故匯出物不得作為長期公開
  來源，公開面必須回到即時查阻擋的視圖層。12 筆限制性證據紀錄
  （E01/E02 標旗、C-TBC-8764 等，完整清單見 E03 收據）目前在現行瀏覽包
  內屬後設層級揭露（正式庫尚未套用 v3.1、尚無 active 阻擋，故非違反本
  條）；v3.1 套用正式庫後，該 12 筆即成 active 阻擋，次一版瀏覽包產製
  時必須依本條全數實際排除，不得以其「僅後設資料」為由保留。
- **C4（異主體）**：corpus/media 等非 core 主體上線時，必須有自己的撤權
  紀錄與視圖排除機制，效力比照 revocation_blocks（即時生效、解除需本地
  審核留痕），不得以「已用 license_status 把關」代替撤權層。
- **C5（索引/快取）**：搜尋索引與快取屬於衍生副本：阻擋生效後必須能即時
  失效對應條目（或查詢時回查阻擋狀態）；無法即時失效的索引/快取不得收錄
  受權利治理的內容欄位。
- **C6（解除治理）**：阻擋解除只認本地審核，且**只能**經受控程序
  `rights.release_block()` 執行，執行會話的 DB 角色必須是專屬審核角色
  `rights_reviewer` 的成員或管理者（E03／`revocation_governance_v33.sql`
  以 EXECUTE 收斂＋函式內角色閘＋守衛觸發器三層強制）；**無「等效
  UPDATE」例外**——任何角色不得以直接 UPDATE/DELETE 繞過受控程序更動
  解除狀態。審核者身分由 DB 角色/會話保證：`released_by` 由函式以
  `current_user` 寫入，**不採信呼叫端以參數自稱的身分**。解除須
  released_at / release_reason / release_evidence 齊備（DB CHECK
  強制；released_by 由函式寫入必然非空）；匯入器、升級器與任何自動
  流程不得解除；來源重新標示 cleared 不構成解除理由。解除與重新阻擋
  事件全數留存於 append-only 的 `rights.revocation_events`，不得覆寫。

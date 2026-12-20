# CULTURE-004-E03 獨立複驗裁決｜2026-12-20

**結論：局部通過；正式研究庫遷移 NO-GO。** 隔離修復、備份與還原演練仍 GO。不是推翻原先通過的合併層或 GIS E04；不發佈、不授予訓練權利。

## 獨立驗證範圍
- 直接由 GitHub 取回清冊七個檔案，逐檔 sha256sum -c：7/7 OK。收據 blob 8d23c21ba6ac6162b1a714baeba572bf2150aaa9；v33 SQL blob bf4396f88b1e56ddd9bd6c61704867c2ef86f072。
- 在隔離暫存環境執行 test_v31_regressions.py，使用自建 HEAD/ref 文字 fixture（R294 固定 SHA，非再次驗 commit 全量內容）：45/45 PASS。
- 另以合成紀錄調用 build_versions、merge_versions 及替身 psql 函式：raw 既有版本＋staging 新撤權版本確實成兩版，license=revoked、restriction_hit=True；v2 有資料、v3 空表時 v2 仍被讀入。E02-01/02 原病灶修補通過程式層複驗；E02-04 兩處 upsert 清除 released_* 的原碼符合預期。
- 本環境沒有 PostgreSQL/psql，未連 Muse 正式庫或副本，故 34 項 DB 測試及 12 筆瀏覽包檢查屬 Muse 收據，不宣稱 79/79 由我重跑。正式庫指紋/角色及備份還原也尚非我直接實測。

## 尚須修復（集中 E04，不重做完整 CULTURE-004）
1. **P0－讀取失敗靜默略過。** upgrade_inplace_v31.py load_staging_versions 對所有 RuntimeError 一律 continue；實測替身 psql 對 v3 回 permission denied，函式仍正常回傳僅 v2 資料。表確實不存在與權限不足/連線錯誤/SQL 異常不能混為一談。僅容許經明確核實不存在的歷史表走相容模式；已存在讀取失敗/未知狀態整次中止且零寫入。補 v2/v3 分別錯誤、兩者缺失（明確政策）、空表成功的回歸。
2. **P0－C6 仍可被直接 UPDATE 繞過。** v33 SQL 第121行對 reviewer/admin 直接放行，而第182行授 reviewer SELECT, INSERT, UPDATE。因此 reviewer 填滿四欄即可直接解除、偽造 released_by，並觸發事件把偽名寫入 actor；#31 只測 NULL 四欄，未測完整假值。需收回一般審核角色及繼承角色對表的直接寫入，僅授受控解除函式 EXECUTE；以最小權限專用 NOLOGIN owner 執行、固定安全 search_path、角色與個別登入身分可靠綁定、伺服器時間；管理者維護例外另有審計，不把 superuser 當可由 DB 原生手段完全防範的對手。補合法解除、假 actor 完整四欄直寫、已解除歷史竄改反例。
3. **P0－阻擋識別/事件不變性不足。** guard 只掛 UPDATE/DELETE，且非 reviewer 可把 active=true 那列 record_id 改為別的有效紀錄（若持有全表 UPDATE 且滿足 FK/唯一值），原紀錄阻擋消失；若角色可 INSERT，亦未禁止插入 active=false 或帶解除欄位的偽造狀態。約束只要求非 active 時四欄非空，未約束 active 時四欄必須 NULL。限縮寫入角色及欄位、禁止移動識別與非授權 inactive insert；日誌表不得授直接 INSERT/UPDATE/DELETE/TRUNCATE，確認表 owner/角色繼承及 SECURITY DEFINER 函式權限與 search_path。事件表 row trigger 不涵蓋 TRUNCATE；一般角色應無該權限，不能以 UPDATE/DELETE 被拒就宣稱所有操作不可變。合成測試須採實際匯入/審核/API 角色，含識別移動、inactive insert、偽造 event、TRUNCATE 反例與合法重新阻擋。
4. **遷移/資料治理閘。** 34 案腳本在 Phase A 升級後才套治理 DDL；初始 12 筆阻擋是否完整有 blocked 事件請補斷言，治理先建或明確標示回填來源/時間，不偽造歷史事件。E03 收據聲稱來源 cleared 不解除案未重跑，但本次修改涉及重新阻擋與權限，請再跑端到端（含合法解除後新限制、來源重新 cleared、重跑與真正新撤權的區別）。C3 排除規則文字通過；12 筆確實在舊包是 Muse 盤點，未見 raw/媒體不證明摘要/notes 無受限內容或 ACL 無問題。正式遷移前撤下/限制舊瀏覽包存取、實際重產排除已知 12 筆及當時全部 active、驗匯出檔與存取權限/快取；不要等下次未知日期重產。保全內部受控備份不等於發布匯出。

## 放行門檻
針對上述缺口送增量證據：新 DDL、最小角色授權矩陣、錯誤中止/隔離 DB 正反例、原地升級 1,702 筆基準與現時新增研究另對帳、三指紋與事件/阻擋主體指紋、DDL/ACL 與回滾、舊包處置收據。不要求把文化研究停下。GIS 閘仍遵 GIS-R279-E04；另確認正式遷移實際版本、備份還原、published=0、cleared=0、training 未清權。Muse 先複驗再生效，未經最終核准不得動正式研究庫。

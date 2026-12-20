-- 撤權阻擋治理 v3.4（CULTURE-004-E04：修 E03 裁決 P0-2、P0-3）
-- 取代 v33。E03 裁決（GitHub 交換區 Issue #1 verdict）指出 v33 兩處仍可繞：
-- P0-2：守衛觸發器對 rights_reviewer 直接放行（v33 第121行）且表授
--   SELECT, INSERT, UPDATE（第182行）——reviewer 填滿完整四欄即可直接
--   UPDATE 解除、偽造 released_by，事件觸發器還把偽名寫入 actor。
-- P0-3：守衛只掛 UPDATE/DELETE 且不防識別移動（record_id 改指另一筆，
--   原紀錄阻擋消失）、不防 inactive insert（直接插入 active=false＋解除
--   欄位的偽造狀態）、active 列未約束 released_* 必須全 NULL；事件表
--   TRUNCATE 不受列觸發器涵蓋，不可僅以 UPDATE/DELETE 被拒宣稱不可變。
--
-- v34 修法（最小權限＋受控函式唯一解除路徑）：
-- 1) 專用治理 owner 角色 rights_governance_owner（NOLOGIN）：受控函式
--    （release_block、log_revocation_event）改為 SECURITY DEFINER 且
--    OWNER 為此角色、固定 search_path。表層授權：reviewer 對阻擋表只剩
--    SELECT（v33 的 INSERT/UPDATE 明確收回）；reviewer 對 release_block
--    只剩 EXECUTE。阻擋表實際寫入只剩：治理 owner（經函式/事件觸發器）
--    與匯入/升級流程角色（由部署端以欄位級 GRANT 限縮，見 E04 測試矩陣；
--    record_id 不在任何流程角色的可更新欄位內）。
-- 2) release_block() 身分綁定：SECURITY DEFINER 內 current_user 為函式
--    owner，故改以 session_user 為執行身分——session_user 是實際登入
--    身分，函式驗其為 rights_reviewer 成員或 superuser；released_by 一律
--    寫 session_user（呼叫端無 actor 參數可自稱）；released_at 一律伺服
--    器時間 now()（廢除 v33 的 p_released_at 參數，呼叫端不得指定）。
--    函式內 set_config('rights.release_ctx','release_block', true) 作為
--    守衛觸發器的受控路徑憑證（交易內有效）。
-- 3) 守衛觸發器 v34（BEFORE INSERT OR UPDATE OR DELETE）：
--    - INSERT：新列必須 active=true 且 released_* 四欄全 NULL，否則拒絕
--      （禁止 inactive insert 與帶解除欄位的偽造狀態）。
--    - UPDATE：record_id 變更一律拒絕（識別不可移動，含管理者一般
--      UPDATE；superuser 停用觸發器屬管理權限，不在本治理防範範圍，
--      與 verdict 口徑一致）。解除方向（active true→false、已解除列的
--      released_* 竄改）僅在 rights.release_ctx='release_block'（即經
--      release_block 函式）時放行，其餘一律拒絕——v33「reviewer/admin
--      直接放行」條款刪除。
--    - DELETE：一律拒絕（阻擋列不刪，解除以 active=false 表示，歷史
--      在事件表）。
--    - TRUNCATE：BEFORE TRUNCATE 陳述級觸發器一律拒絕（阻擋表與事件表
--      皆然），補上列觸發器涵蓋不到的路徑。
-- 4) CHECK 補強：active=true 時 released_* 四欄必須全 NULL
--    （revocation_blocks_active_clean_chk）；v32 的 inactive 完整性
--    CHECK 保留。
-- 5) 事件表權限收斂：PUBLIC 與一般角色的 INSERT/UPDATE/DELETE/TRUNCATE
--    全數收回；寫入只經 log_revocation_event（DEFINER、治理 owner）；
--    append-only 觸發器擴及 TRUNCATE。
-- 6) 治理先建與回填標示（verdict 第 4 項）：既有阻擋列若尚無 blocked
--    事件（治理晚於阻擋建立），補登一筆回填事件，actor 明標
--    'system-backfill-v34'、reason 註明回填來源與原 blocked_at；事件時間
--    為補登當下伺服器時間，不偽造為原始阻擋時間。
--
-- 本檔僅於隔離副本套用；正式庫未套用，待裁決。冪等可重跑。

-- ---------- 0) 角色 ----------
DO $$
BEGIN
IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'rights_reviewer') THEN
CREATE ROLE rights_reviewer NOLOGIN;
END IF;
IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'rights_governance_owner') THEN
CREATE ROLE rights_governance_owner NOLOGIN;
END IF;
END $$;

-- ---------- 1) 解除四欄＋雙向 CHECK ----------
ALTER TABLE rights.revocation_blocks
ADD COLUMN IF NOT EXISTS released_by TEXT,
ADD COLUMN IF NOT EXISTS released_at TIMESTAMPTZ,
ADD COLUMN IF NOT EXISTS release_reason TEXT,
ADD COLUMN IF NOT EXISTS release_evidence JSONB;

ALTER TABLE rights.revocation_blocks
DROP CONSTRAINT IF EXISTS revocation_blocks_release_complete_chk;
ALTER TABLE rights.revocation_blocks
ADD CONSTRAINT revocation_blocks_release_complete_chk CHECK (
active
OR (released_by IS NOT NULL AND btrim(released_by) <> ''
AND release_reason IS NOT NULL AND btrim(release_reason) <> ''
AND released_at IS NOT NULL
AND release_evidence IS NOT NULL
AND jsonb_typeof(release_evidence) = 'array'
AND jsonb_array_length(release_evidence) > 0)
);

-- E04/P0-3：active 列的解除四欄必須全 NULL（v33 只約束 inactive 側）
ALTER TABLE rights.revocation_blocks
DROP CONSTRAINT IF EXISTS revocation_blocks_active_clean_chk;
ALTER TABLE rights.revocation_blocks
ADD CONSTRAINT revocation_blocks_active_clean_chk CHECK (
NOT active
OR (released_by IS NULL AND released_at IS NULL
AND release_reason IS NULL AND release_evidence IS NULL)
);

-- ---------- 2) append-only 事件表（含 TRUNCATE 防線） ----------
CREATE TABLE IF NOT EXISTS rights.revocation_events (
event_id BIGSERIAL PRIMARY KEY,
record_id TEXT NOT NULL,
event_type TEXT NOT NULL CHECK (event_type IN ('blocked', 'released', 'reblocked')),
actor TEXT,
reason TEXT,
evidence JSONB,
at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION rights.revocation_events_append_only()
RETURNS trigger AS $$
BEGIN
RAISE EXCEPTION 'rights.revocation_events 為 append-only：禁止 % ', TG_OP;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS revocation_events_no_mutate ON rights.revocation_events;
CREATE TRIGGER revocation_events_no_mutate
BEFORE UPDATE OR DELETE ON rights.revocation_events
FOR EACH ROW EXECUTE FUNCTION rights.revocation_events_append_only();

DROP TRIGGER IF EXISTS revocation_events_no_truncate ON rights.revocation_events;
CREATE TRIGGER revocation_events_no_truncate
BEFORE TRUNCATE ON rights.revocation_events
FOR EACH STATEMENT EXECUTE FUNCTION rights.revocation_events_append_only();

-- ---------- 3) 事件自動記錄（DEFINER＋治理 owner＋固定 search_path） ----
CREATE OR REPLACE FUNCTION rights.log_revocation_event()
RETURNS trigger AS $$
BEGIN
IF TG_OP = 'INSERT' THEN
INSERT INTO rights.revocation_events (record_id, event_type, actor, reason, evidence)
VALUES (NEW.record_id, 'blocked', session_user,
array_to_string(NEW.reason_types, ','), NEW.evidence);
ELSIF OLD.active AND NOT NEW.active THEN
INSERT INTO rights.revocation_events (record_id, event_type, actor, reason, evidence)
VALUES (NEW.record_id, 'released', NEW.released_by,
NEW.release_reason, NEW.release_evidence);
ELSIF NOT OLD.active AND NEW.active THEN
INSERT INTO rights.revocation_events (record_id, event_type, actor, reason, evidence)
VALUES (NEW.record_id, 'reblocked', session_user,
array_to_string(NEW.reason_types, ','), NEW.evidence);
END IF;
RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;
ALTER FUNCTION rights.log_revocation_event() OWNER TO rights_governance_owner;
ALTER FUNCTION rights.log_revocation_event() SET search_path = rights, pg_catalog;

DROP TRIGGER IF EXISTS revocation_blocks_log_event ON rights.revocation_blocks;
CREATE TRIGGER revocation_blocks_log_event
AFTER INSERT OR UPDATE ON rights.revocation_blocks
FOR EACH ROW EXECUTE FUNCTION rights.log_revocation_event();

-- ---------- 4) 守衛觸發器 v34 ----------
CREATE OR REPLACE FUNCTION rights.guard_revocation_blocks()
RETURNS trigger AS $$
BEGIN
IF TG_OP = 'INSERT' THEN
IF NOT NEW.active THEN
RAISE EXCEPTION 'guard: 禁止直接插入 inactive 阻擋列（解除只能經 rights.release_block）';
END IF;
IF NEW.released_by IS NOT NULL OR NEW.released_at IS NOT NULL
OR NEW.release_reason IS NOT NULL OR NEW.release_evidence IS NOT NULL THEN
RAISE EXCEPTION 'guard: 新阻擋列的 released_* 必須全 NULL';
END IF;
RETURN NEW;
END IF;
IF TG_OP = 'DELETE' THEN
RAISE EXCEPTION 'guard: 阻擋列不得刪除（解除以 active=false 表示，歷史存於事件表）';
END IF;
-- UPDATE
IF NEW.record_id IS DISTINCT FROM OLD.record_id THEN
RAISE EXCEPTION 'guard: record_id 為阻擋識別，不得變更（識別移動禁止）';
END IF;
IF current_setting('rights.release_ctx', true) = 'release_block' THEN
RETURN NEW;  -- 受控路徑：release_block() 已驗身分與參數
END IF;
IF OLD.active AND NOT NEW.active THEN
RAISE EXCEPTION 'guard: 解除阻擋只能經 rights.release_block()（受控程序）';
END IF;
IF NOT OLD.active AND NOT NEW.active
AND (NEW.released_by IS DISTINCT FROM OLD.released_by
OR NEW.released_at IS DISTINCT FROM OLD.released_at
OR NEW.release_reason IS DISTINCT FROM OLD.release_reason
OR NEW.release_evidence IS DISTINCT FROM OLD.release_evidence) THEN
RAISE EXCEPTION 'guard: 已解除列的解除紀錄欄位不得竄改（歷史存於事件表）';
END IF;
RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS revocation_blocks_guard ON rights.revocation_blocks;
CREATE TRIGGER revocation_blocks_guard
BEFORE INSERT OR UPDATE OR DELETE ON rights.revocation_blocks
FOR EACH ROW EXECUTE FUNCTION rights.guard_revocation_blocks();

CREATE OR REPLACE FUNCTION rights.revocation_blocks_no_truncate()
RETURNS trigger AS $$
BEGIN
RAISE EXCEPTION 'rights.revocation_blocks 禁止 TRUNCATE（識別與事件不變性）';
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS revocation_blocks_no_truncate ON rights.revocation_blocks;
CREATE TRIGGER revocation_blocks_no_truncate
BEFORE TRUNCATE ON rights.revocation_blocks
FOR EACH STATEMENT EXECUTE FUNCTION rights.revocation_blocks_no_truncate();

-- ---------- 5) release_block() v34：DEFINER＋session 身分＋伺服器時間 ----
-- 簽名變更（v33→v34）：廢除 p_released_at（時間一律伺服器 now()）；
-- released_by 一律 session_user（實際登入身分），無 actor 參數可自稱。
DROP FUNCTION IF EXISTS rights.release_block(TEXT, TEXT, JSONB, TIMESTAMPTZ);
DROP FUNCTION IF EXISTS rights.release_block(TEXT, TEXT, TEXT, JSONB, TIMESTAMPTZ);
CREATE OR REPLACE FUNCTION rights.release_block(
p_record_id TEXT, p_reason TEXT, p_evidence JSONB)
RETURNS VOID AS $$
DECLARE
v_actor TEXT := session_user;
BEGIN
IF NOT (pg_has_role(v_actor, 'rights_reviewer', 'member')
OR EXISTS (SELECT 1 FROM pg_roles
WHERE rolname = v_actor AND rolsuper)) THEN
RAISE EXCEPTION 'release_block: 僅限 rights_reviewer 角色或管理者執行解除（session 身分 %）', v_actor;
END IF;
IF p_reason IS NULL OR btrim(p_reason) = '' THEN
RAISE EXCEPTION 'release_block: release_reason (解除理由) 不可空白'; END IF;
IF p_evidence IS NULL OR jsonb_typeof(p_evidence) <> 'array'
OR jsonb_array_length(p_evidence) = 0 THEN
RAISE EXCEPTION 'release_block: release_evidence (權利證據) 必須是非空 JSON 陣列'; END IF;
PERFORM set_config('rights.release_ctx', 'release_block', true);
UPDATE rights.revocation_blocks
SET active = false, released_by = v_actor,
release_reason = p_reason, release_evidence = p_evidence,
released_at = now(), updated_at = now()
WHERE record_id = p_record_id AND active;
IF NOT FOUND THEN
RAISE EXCEPTION 'release_block: % 無有效阻擋可解除', p_record_id; END IF;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;
ALTER FUNCTION rights.release_block(TEXT, TEXT, JSONB)
OWNER TO rights_governance_owner;
ALTER FUNCTION rights.release_block(TEXT, TEXT, JSONB)
SET search_path = rights, pg_catalog;

-- ---------- 6) 權限收斂（最小權限矩陣） ----------
GRANT USAGE ON SCHEMA rights TO rights_reviewer, rights_governance_owner;
-- 治理 owner：函式執行所需的表層權限（經 DEFINER 函式行使，不對外）
GRANT SELECT, INSERT, UPDATE ON rights.revocation_blocks TO rights_governance_owner;
GRANT SELECT, INSERT ON rights.revocation_events TO rights_governance_owner;
GRANT USAGE, SELECT ON SEQUENCE rights.revocation_events_event_id_seq
TO rights_governance_owner;
-- reviewer：阻擋表唯讀＋函式 EXECUTE（v33 的 INSERT/UPDATE 明確收回）
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON rights.revocation_blocks FROM PUBLIC;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON rights.revocation_blocks FROM rights_reviewer;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON rights.revocation_events FROM PUBLIC;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON rights.revocation_events FROM rights_reviewer;
GRANT SELECT ON rights.revocation_blocks TO rights_reviewer;
GRANT SELECT ON rights.revocation_events TO rights_reviewer;
REVOKE ALL ON FUNCTION rights.release_block(TEXT, TEXT, JSONB) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION rights.release_block(TEXT, TEXT, JSONB) TO rights_reviewer;

-- ---------- 7) 回填：治理晚於阻擋建立時，補登 blocked 事件（誠實標示） ----
INSERT INTO rights.revocation_events (record_id, event_type, actor, reason, evidence)
SELECT b.record_id, 'blocked', 'system-backfill-v34',
'governance v34 backfill: 此阻擋建立於事件表之前，事件時間為補登時間（非原始阻擋時間）；原 blocked_at='
|| b.blocked_at::text,
b.evidence
FROM rights.revocation_blocks b
WHERE NOT EXISTS (SELECT 1 FROM rights.revocation_events e
WHERE e.record_id = b.record_id AND e.event_type = 'blocked');

COMMENT ON TABLE rights.revocation_events IS
'撤權事件歷程（E03 起，E04 收斂）：blocked/released/reblocked 由觸發器自動寫入；UPDATE/DELETE/TRUNCATE 由觸發器全面拒絕；直接 INSERT/UPDATE/DELETE/TRUNCATE 權限已收回（PUBLIC 與一般角色），寫入只經 log_revocation_event（治理 owner 的 DEFINER 函式）。治理晚於阻擋建立的紀錄以 actor=system-backfill-v34 補登 blocked 事件，reason 註明回填來源，事件時間為補登時間不偽造。';

COMMENT ON TABLE rights.revocation_blocks IS
'撤權阻擋層（V3-07）：匯入器/升級器偵測到限制證據即 upsert active=true（重新阻擋時一併清除 released_* 四欄），不改 core 內容欄位。解除治理（E04/v34 最小權限）：rights_reviewer 對本表僅 SELECT，解除唯一路徑為 rights.release_block()（治理 owner 的 SECURITY DEFINER 函式、固定 search_path）：函式以 session_user 驗 rights_reviewer 成員身分、released_by 寫 session_user、released_at 寫伺服器時間。守衛觸發器：record_id 不得變更、禁止 inactive insert 與帶解除欄位的新列、DELETE/TRUNCATE 一律拒絕、解除方向僅受控函式路徑放行。CHECK 雙向約束：inactive 列四欄齊備、active 列四欄全 NULL。匯入器不得自動解除；來源重新標示 cleared 不構成解除；升級器重跑於證據未變時尊重已治理解除（見 upgrade_inplace_v32）。消費約束見 docs/consumption-paths-and-revocation-constraints.md。';

-- 撤權阻擋治理 v3.3（CULTURE-004-E03：修 E02-03、E02-04）
-- 取代 v32（revocation_governance_v32.sql）；v32 的解除四欄＋CHECK 全部保留
-- （本檔冪等重述），E03 新增三層：
--
-- v32 的 release_block() 是 SECURITY INVOKER、無角色
-- 檢查、EXECUTE 預設授 PUBLIC——任何連得上的人都能呼叫它解除，或直接
-- UPDATE 阻擋表（只要四欄填齊）。v33 改為：
-- 1) 專屬審核角色 rights_reviewer（NOLOGIN 群組角色）：release_block 的
-- EXECUTE 只授該角色（REVOKE FROM PUBLIC），表 UPDATE 只授該角色。
-- 2) release_block() 函式內再驗一次角色：current_user 必須是
-- rights_reviewer 成員或 superuser（管理者），否則 raise。
-- 3) 守衛觸發器 guard_revocation_blocks：任何「解除方向」的異動
-- （active true→false、已解除列的 released_* 被竄改、DELETE 刪列）
-- 若執行者不是 rights_reviewer 成員/superuser，DB 層直接拒絕——
-- 繞過函式直改資料表也擋。阻擋方向（INSERT、重新阻擋 false→true、
-- active 列的證據更新）不受此限，匯入器/升級器照常運作。
-- 4) 審核者身分由 DB 會話保證：v32 的 release_block 收 p_released_by
-- 參數、採信呼叫端自稱——v33 廢除該參數，released_by 一律由函式以
-- current_user 寫入（與約束文件 C6 一致：解除只認授權角色＋受控程序
-- release_block，無「等效 UPDATE」例外）。
--
-- v32 的解除資料只存在阻擋列的 released_* 四
-- 欄，重新阻擋若不清欄會被舊資料污染（已由匯入器/升級器 upsert 清除，
-- 見 E03 程式修補）；清除後歷史必須留存——新增 append-only 事件表
-- rights.revocation_events：阻擋/解除/重新阻擋三種事件由觸發器自動寫入
-- （解除事件快照 released_by/reason/evidence），UPDATE/DELETE 由觸發器
-- 全面拒絕（任何角色，含表擁有者；僅 superuser 停用觸發器可繞，屬管理
-- 權限不在本治理範圍）。
--
-- 本檔僅於隔離副本套用；正式庫未套用，待裁決。

-- ---------- 0) 專屬審核角色 ----------
DO $$
BEGIN
IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'rights_reviewer') THEN
CREATE ROLE rights_reviewer NOLOGIN;
END IF;
END $$;

-- ---------- 1) 解除四欄＋CHECK（v32 原文，冪等） ----------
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

-- ---------- 2) append-only 事件表 ----------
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

REVOKE UPDATE, DELETE ON rights.revocation_events FROM PUBLIC;

-- 事件自動記錄（SECURITY DEFINER：以表擁有者身分寫入，呼叫者無需對事件
-- 表有任何寫入權限；事件內容取自阻擋列的新舊值，無法由呼叫者偽造）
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

DROP TRIGGER IF EXISTS revocation_blocks_log_event ON rights.revocation_blocks;
CREATE TRIGGER revocation_blocks_log_event
AFTER INSERT OR UPDATE ON rights.revocation_blocks
FOR EACH ROW EXECUTE FUNCTION rights.log_revocation_event();

-- ---------- 3) 守衛觸發器：解除方向異動僅限審核角色/管理者 ----------
CREATE OR REPLACE FUNCTION rights.guard_revocation_blocks()
RETURNS trigger AS $$
DECLARE
is_admin BOOLEAN;
is_reviewer BOOLEAN;
BEGIN
SELECT rolsuper INTO is_admin FROM pg_roles WHERE rolname = current_user;
is_reviewer:= pg_has_role(current_user, 'rights_reviewer', 'member');
IF COALESCE(is_admin, false) OR is_reviewer THEN
IF TG_OP = 'DELETE' THEN RETURN OLD; ELSE RETURN NEW; END IF;
END IF;
IF TG_OP = 'DELETE' THEN
RAISE EXCEPTION 'guard: 刪除撤權阻擋列僅限 rights_reviewer 角色或管理者';
END IF;
IF OLD.active AND NOT NEW.active THEN
RAISE EXCEPTION 'guard: 解除阻擋僅限 rights_reviewer 角色（經 rights.release_block）或管理者';
END IF;
IF NOT OLD.active AND NOT NEW.active
AND (NEW.released_by IS DISTINCT FROM OLD.released_by
OR NEW.released_at IS DISTINCT FROM OLD.released_at
OR NEW.release_reason IS DISTINCT FROM OLD.release_reason
OR NEW.release_evidence IS DISTINCT FROM OLD.release_evidence) THEN
RAISE EXCEPTION 'guard: 已解除列的解除紀錄欄位僅限 rights_reviewer 角色或管理者修改';
END IF;
RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS revocation_blocks_guard ON rights.revocation_blocks;
CREATE TRIGGER revocation_blocks_guard
BEFORE UPDATE OR DELETE ON rights.revocation_blocks
FOR EACH ROW EXECUTE FUNCTION rights.guard_revocation_blocks();

-- ---------- 4) release_block()：角色閘＋身分由會話寫入＋參數驗證 ----------
-- 簽名變更（v32→v33）：廢除 p_released_by 參數（不採信呼叫端自稱身分）；
-- 舊 5 參數版若已存在先 DROP，避免新舊並存造成 GRANT/REVOKE 對象混淆。
DROP FUNCTION IF EXISTS rights.release_block(TEXT, TEXT, TEXT, JSONB, TIMESTAMPTZ);
CREATE OR REPLACE FUNCTION rights.release_block(
p_record_id TEXT, p_reason TEXT,
p_evidence JSONB, p_released_at TIMESTAMPTZ DEFAULT now())
RETURNS VOID AS $$
BEGIN
IF NOT (pg_has_role(current_user, 'rights_reviewer', 'member')
OR EXISTS (SELECT 1 FROM pg_roles
WHERE rolname = current_user AND rolsuper)) THEN
RAISE EXCEPTION 'release_block: 僅限 rights_reviewer 角色或管理者執行解除';
END IF;
IF p_reason IS NULL OR btrim(p_reason) = '' THEN
RAISE EXCEPTION 'release_block: release_reason (解除理由) 不可空白'; END IF;
IF p_evidence IS NULL OR jsonb_typeof(p_evidence) <> 'array'
OR jsonb_array_length(p_evidence) = 0 THEN
RAISE EXCEPTION 'release_block: release_evidence (權利證據) 必須是非空 JSON 陣列'; END IF;
IF p_released_at IS NULL THEN
RAISE EXCEPTION 'release_block: released_at (日期) 不可為 NULL'; END IF;
UPDATE rights.revocation_blocks
SET active = false, released_by = current_user,
release_reason = p_reason, release_evidence = p_evidence,
released_at = p_released_at, updated_at = now()
WHERE record_id = p_record_id AND active;
IF NOT FOUND THEN
RAISE EXCEPTION 'release_block: % 無有效阻擋可解除', p_record_id; END IF;
END;
$$ LANGUAGE plpgsql;

-- ---------- 5) 權限收斂 ----------
GRANT USAGE ON SCHEMA rights TO rights_reviewer;
REVOKE ALL ON FUNCTION rights.release_block(TEXT, TEXT, JSONB, TIMESTAMPTZ) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION rights.release_block(TEXT, TEXT, JSONB, TIMESTAMPTZ)
TO rights_reviewer;
GRANT SELECT, INSERT, UPDATE ON rights.revocation_blocks TO rights_reviewer;
GRANT SELECT ON rights.revocation_events TO rights_reviewer;

COMMENT ON TABLE rights.revocation_events IS
'撤權事件歷程（E03，append-only）：blocked/released/reblocked 由觸發器自動寫入，解除事件快照審核者/理由/證據；UPDATE/DELETE 由觸發器全面拒絕。重新阻擋清除阻擋列的 released_* 後，歷史查本表。';

COMMENT ON TABLE rights.revocation_blocks IS
'撤權阻擋層（V3-07）：匯入器/升級器偵測到限制證據即 upsert active=true（重新阻擋時一併清除 released_* 四欄，E03/E02-04），不改 core 內容欄位。解除治理（E02＋E03）：僅 rights_reviewer 角色或管理者得經 rights.release_block() 解除，released_by/released_at/release_reason/release_evidence 四欄齊備才合法（CHECK 強制），守衛觸發器擋下其他角色的解除方向異動與刪列；解除/阻擋事件全數留存於 rights.revocation_events（append-only）。匯入器不得自動解除；來源重新標示 cleared 不構成解除。消費約束：任何讀取 core.records 內容的途徑在上線前必須證明已排除 active 阻擋紀錄，見 docs/consumption-paths-and-revocation-constraints.md。';

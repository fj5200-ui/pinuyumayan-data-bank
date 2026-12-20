#!/usr/bin/env python3
"""CULTURE-004-E04 DB 層回歸：修 E03 裁決 P0-1（DB 實證）、P0-2、P0-3
＋verdict 第 4 項（治理先建/回填標示、T8 端到端、重跑 vs 新撤權區別）。

需要四個資料庫（皆為隔離副本，正式庫只讀查指紋）：
  --dsn         主測副本 puyuma_rdc_e04（v34 治理先建 → v32 升級器 → 角色矩陣）
  --orig-dsn    對照副本 puyuma_rdc_e04orig（舊 v31 升級器 → v33 → 假 actor
                直寫重現 → 套 v34 收回＋回填標示）
  --scratch-dsn 刮痕副本 puyuma_rdc_e04scratch（P0-1：缺表相容＋壞表中止零寫入）
  --formal-dsn  正式庫 puyuma_rdc（僅唯讀指紋）
用法（以 postgres 身分執行，使 psql peer 認證通過）：
  python3 test_e04_db_regressions.py --dsn dbname=puyuma_rdc_e04 \
    --orig-dsn dbname=puyuma_rdc_e04orig --scratch-dsn dbname=puyuma_rdc_e04scratch \
    --formal-dsn dbname=puyuma_rdc --new-dir <dir with v32 files> \
    --old-dir <verification-bundle-culture-004-e03> --schema-dir <schema dir> \
    --fake-repo <mini .git fixture>
任一 FAIL 以 exit 1 結束；每案自動編號，總結印實數。
"""
import argparse, json, os, subprocess, sys

FAILURES = []
N = [0]

def check(name, cond, detail=""):
    N[0] += 1
    print(f"{'PASS' if cond else 'FAIL'} #{N[0]:02d} {name}" +
          ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        FAILURES.append(name)

def psql(dsn, sql, role=None, authz=None):
    cmd = ["psql", dsn, "-v", "ON_ERROR_STOP=1", "-qAt"]
    if authz:
        cmd += ["-c", f"SET SESSION AUTHORIZATION {authz}"]
    elif role:
        cmd += ["-c", f"SET ROLE {role}"]
    cmd += ["-c", sql]
    return subprocess.run(cmd, capture_output=True, text=True)

def q(dsn, sql, role=None, authz=None):
    r = psql(dsn, sql, role=role, authz=authz)
    if r.returncode != 0:
        raise RuntimeError(f"psql failed: {sql[:80]}... :: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()

def apply_sql(dsn, schema_dir, fname):
    r = subprocess.run(["psql", dsn, "-v", "ON_ERROR_STOP=1", "-q",
                        "-f", os.path.join(schema_dir, fname)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"apply {fname} failed: {r.stderr.strip()[-600:]}")

FP_SQL = {
    "core_full": """SELECT encode(digest(convert_to(string_agg(rh, '' ORDER BY id), 'UTF8'), 'sha256'), 'hex') FROM (
      SELECT id, encode(digest(convert_to(jsonb_build_object(
        'id', id, 'category', category, 'title', title, 'institution', institution,
        'source_url', source_url, 'source_identifier', source_identifier,
        'record_type', record_type, 'summary', summary, 'tribes', tribes,
        'dialect', dialect, 'indigenous_term', indigenous_term, 'year', year,
        'text_license', text_license, 'media_license', media_license,
        'license_status', license_status, 'publication_status', publication_status,
        'ai_training_status', ai_training_status, 'source_batch', source_batch,
        'source_commit', source_commit, 'source_checked_on', source_checked_on,
        'raw', raw)::text, 'UTF8'), 'sha256'), 'hex') AS rh FROM core.records) s""",
    "core_content": """SELECT encode(digest(convert_to(string_agg(rh, '' ORDER BY id), 'UTF8'), 'sha256'), 'hex') FROM (
      SELECT id, encode(digest(convert_to(jsonb_build_object(
        'id', id, 'category', category, 'title', title, 'institution', institution,
        'source_url', source_url, 'source_identifier', source_identifier,
        'record_type', record_type, 'summary', summary, 'tribes', tribes,
        'dialect', dialect, 'indigenous_term', indigenous_term, 'year', year,
        'text_license', text_license, 'media_license', media_license,
        'source_batch', source_batch, 'source_commit', source_commit,
        'source_checked_on', source_checked_on, 'raw', raw)::text, 'UTF8'), 'sha256'), 'hex') AS rh FROM core.records) s""",
    "core_rights": """SELECT encode(digest(convert_to(string_agg(rh, '' ORDER BY id), 'UTF8'), 'sha256'), 'hex') FROM (
      SELECT id, encode(digest(convert_to(jsonb_build_object(
        'id', id, 'license_status', license_status,
        'publication_status', publication_status,
        'ai_training_status', ai_training_status)::text, 'UTF8'), 'sha256'), 'hex') AS rh FROM core.records) s""",
}
BASELINE = {
    "core_full": "301ad09fc0c8c0f41d645705e81fd5c297c40409aa11ef9fbc9a042482944498",
    "core_content": "981f1efe0a5d92e69e77750d37db7f126cca65dddc5a9358c93ffc0b8b9c4fcc",
    "core_rights": "b81e4f3e4f1c28605fc52b8e2aa11bf3d6aed9613835c43dd35f46fb553446b1",
}
EXPECTED_BLOCKED = ["C-TBC-8764", "H-NMTH-2005.005.0010", "H-TITV-217563",
                    "L-KLOKAH-703", "L-MOE-TSMhiResource-004011-00006",
                    "PYL-KLOKAH-24537", "TCMB-716057", "TCMB-716064",
                    "TCMB-716068", "podcast-apple-1000651407579",
                    "podcast-apple-1000655001697", "yt-XdFsWy4HmBM"]

def fingerprints(dsn):
    return {k: q(dsn, sql) for k, sql in FP_SQL.items()}

def run_upgrader(script_dir, script, dsn, tag, expect_ok=True):
    out = f"/tmp/e04work/upgrade_{tag}.sql"
    r = subprocess.run(["python3", os.path.join(script_dir, script),
                        "--dsn", dsn, "--sql-out", out],
                       capture_output=True, text=True)
    if expect_ok and r.returncode != 0:
        raise RuntimeError(f"upgrader {tag} failed: {r.stderr.strip()[-800:]}")
    return r

BLOCK_UPSERT_01 = """INSERT INTO rights.revocation_blocks
    (record_id, reason_types, evidence, source_batch, source_date, first_blocked_run, last_seen_run)
    VALUES ('SYNTH-E04-01', ARRAY['license_restriction']::text[],
            '[{"type":"license_restriction","field":"license_status","value":"revoked"}]'::jsonb,
            'B-E04', '2026-12-20', 'e04-manual', 'e04-manual')
    ON CONFLICT (record_id) DO UPDATE SET
        active = true, reason_types = EXCLUDED.reason_types,
        evidence = EXCLUDED.evidence, source_batch = EXCLUDED.source_batch,
        source_date = EXCLUDED.source_date,
        last_seen_run = EXCLUDED.last_seen_run, updated_at = now(),
        released_by = NULL, released_at = NULL,
        release_reason = NULL, release_evidence = NULL;"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dsn", required=True)
    ap.add_argument("--orig-dsn", required=True)
    ap.add_argument("--scratch-dsn", required=True)
    ap.add_argument("--formal-dsn", required=True)
    ap.add_argument("--new-dir", required=True)
    ap.add_argument("--old-dir", required=True)
    ap.add_argument("--schema-dir", required=True)
    ap.add_argument("--fake-repo", required=True)
    args = ap.parse_args()
    dsn, odsn, sdsn, fdsn = args.dsn, args.orig_dsn, args.scratch_dsn, args.formal_dsn

    # ============ Phase A：治理先建 → v32 升級器全量基線（e04） ============
    fp0 = fingerprints(dsn)
    for k in ("core_full", "core_content", "core_rights"):
        check(f"A baseline fingerprint {k} matches E01", fp0[k] == BASELINE[k], fp0[k])
    apply_sql(dsn, args.schema_dir, "revocation_blocks_v31.sql")
    apply_sql(dsn, args.schema_dir, "revocation_governance_v34.sql")
    # API 唯讀角色（叢集重建後不存在；鏡像 003 的授權，僅副本所屬）
    q(dsn, """DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='rdc_api_readonly') THEN
            CREATE ROLE rdc_api_readonly NOLOGIN; END IF; END $$;""")
    q(dsn, "GRANT USAGE ON SCHEMA published_views TO rdc_api_readonly")
    q(dsn, "GRANT SELECT ON ALL TABLES IN SCHEMA published_views TO rdc_api_readonly")

    r = run_upgrader(args.new_dir, "upgrade_inplace_v32.py", dsn, "e04_pristine")
    st = json.loads(r.stdout)
    check("A upgrade: license_changed == 0", st["license_changed"] == 0, st["license_changed"])
    check("A upgrade: training_changed == 0", st["training_changed"] == 0, st["training_changed"])
    check("A upgrade: blocked set == expected 12",
          sorted(st["blocked_ids"]) == EXPECTED_BLOCKED, st["blocked_ids"])
    check("A upgrade: staging_fed_records == 260",
          st["staging_fed_records"] == 260, st["staging_fed_records"])
    check("A upgrade: v3_versions verified-missing disclosed (compat mode)",
          st["staging_tables_skipped_missing"] == ["staging.v3_versions"],
          st["staging_tables_skipped_missing"])
    check("A upgrade: releases_respected empty on first run",
          st["releases_respected_ids"] == [], st["releases_respected_ids"])
    fp1 = fingerprints(dsn)
    check("A fingerprints unchanged after upgrade", fp1 == fp0, fp1)
    n = q(dsn, """SELECT count(*) FROM rights.revocation_events
        WHERE event_type='blocked' AND actor <> 'system-backfill-v34'""")
    check("A governance-first: 12 blocked events live-logged (not backfilled)",
          n == "12", n)
    n = q(dsn, """SELECT count(*) FROM rights.revocation_events
        WHERE actor = 'system-backfill-v34'""")
    check("A governance-first: zero backfill events", n == "0", n)
    missing = q(dsn, """SELECT count(*) FROM rights.revocation_blocks b
        WHERE NOT EXISTS (SELECT 1 FROM rights.revocation_events e
            WHERE e.record_id = b.record_id AND e.event_type = 'blocked')""")
    check("A every block has a blocked event (verdict item 4 assertion)",
          missing == "0", missing)

    r = subprocess.run(["python3", os.path.join(args.new_dir, "test_v31_regressions.py"),
                        args.fake_repo], capture_output=True, text=True)
    n_unit = r.stdout.count("PASS #")
    check("A unit regressions (v3.1 merge layer) 45/45",
          r.returncode == 0 and n_unit == 45, f"rc={r.returncode} pass={n_unit}")
    r = subprocess.run(["python3", os.path.join(args.new_dir, "test_e04_staging_read.py")],
                       capture_output=True, text=True)
    n_stub = r.stdout.count("PASS #")
    check("A P0-1 unit contrast (old silent vs new abort) 7/7",
          r.returncode == 0 and n_stub == 7, f"rc={r.returncode} pass={n_stub}")

    # ============ Phase B：P0-1 DB 實證（scratch） ============
    r = run_upgrader(args.new_dir, "upgrade_inplace_v32.py", sdsn, "e04_scratch_ok")
    st = json.loads(r.stdout)
    check("B missing v3_versions table: compat run succeeds, blocked == 12",
          sorted(st["blocked_ids"]) == EXPECTED_BLOCKED, st["blocked_ids"])
    runs_before = q(sdsn, "SELECT count(*) FROM staging.v3_runs")
    blocks_before = q(sdsn, "SELECT count(*) FROM rights.revocation_blocks")
    fp_s0 = fingerprints(sdsn)
    q(sdsn, "CREATE TABLE staging.v3_versions (record_id TEXT)")
    r = run_upgrader(args.new_dir, "upgrade_inplace_v32.py", sdsn, "e04_scratch_bad",
                     expect_ok=False)
    check("B existing-but-broken v3_versions: upgrader aborts nonzero",
          r.returncode != 0, r.returncode)
    check("B abort reason names the table (no silent skip)",
          "StagingVersionsError" in r.stderr and "staging.v3_versions" in r.stderr,
          r.stderr.strip()[-300:])
    check("B abort is zero-write (v3_runs unchanged)",
          q(sdsn, "SELECT count(*) FROM staging.v3_runs") == runs_before)
    check("B abort is zero-write (blocks unchanged)",
          q(sdsn, "SELECT count(*) FROM rights.revocation_blocks") == blocks_before)
    check("B abort is zero-write (core fingerprints unchanged)",
          fingerprints(sdsn) == fp_s0)
    q(sdsn, "DROP TABLE staging.v3_versions")

    # ============ Phase C-orig：v33 假 actor 直寫重現 → v34 收回＋回填 ======
    r = run_upgrader(args.old_dir, "upgrade_inplace_v31.py", odsn, "e04_orig_base")
    st_old = json.loads(r.stdout)
    check("C-orig old upgrader baseline: blocked == 12",
          sorted(st_old["blocked_ids"]) == EXPECTED_BLOCKED, st_old["blocked_ids"])
    apply_sql(odsn, args.schema_dir, "revocation_blocks_v31.sql")
    apply_sql(odsn, args.schema_dir, "revocation_governance_v33.sql")
    q(odsn, """DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='e04_reviewer33') THEN
            CREATE ROLE e04_reviewer33 NOLOGIN; END IF; END $$;""")
    q(odsn, "GRANT rights_reviewer TO e04_reviewer33")
    q(odsn, """INSERT INTO core.records (id, category, title, license_status,
        publication_status, ai_training_status, source_batch, raw)
      VALUES ('SYNTH-E04-90', 'history', 'E04對照案90', 'cleared', 'approved',
        'not_cleared', 'B-E04',
        '{"id":"SYNTH-E04-90","title":"E04對照案90"}'::jsonb)
      ON CONFLICT (id) DO NOTHING;""")
    q(odsn, BLOCK_UPSERT_01.replace("SYNTH-E04-01", "SYNTH-E04-90"))
    r = psql(odsn, """UPDATE rights.revocation_blocks SET active=false,
        released_by='fake-auditor', released_at=now(), release_reason='forged',
        release_evidence='[{"k":1}]'::jsonb WHERE record_id='SYNTH-E04-90'""",
             role="e04_reviewer33")
    check("C-orig v33 DEFECT: reviewer direct UPDATE with full fake fields succeeds",
          r.returncode == 0, r.stderr.strip()[-200:])
    row = q(odsn, """SELECT coalesce(released_by,'') FROM rights.revocation_blocks
        WHERE record_id='SYNTH-E04-90'""")
    check("C-orig v33 DEFECT: forged released_by persisted", row == "fake-auditor", row)
    n = q(odsn, """SELECT count(*) FROM rights.revocation_events
        WHERE record_id='SYNTH-E04-90' AND event_type='released'
        AND actor='fake-auditor'""")
    check("C-orig v33 DEFECT: forged name written into event log actor", n == "1", n)
    apply_sql(odsn, args.schema_dir, "revocation_governance_v34.sql")
    q(odsn, BLOCK_UPSERT_01.replace("SYNTH-E04-01", "SYNTH-E04-90"))
    r = psql(odsn, """UPDATE rights.revocation_blocks SET active=false,
        released_by='fake-auditor', released_at=now(), release_reason='forged',
        release_evidence='[{"k":1}]'::jsonb WHERE record_id='SYNTH-E04-90'""",
             role="e04_reviewer33")
    check("C-orig v34: same direct UPDATE now permission denied (grant revoked)",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])
    n = q(odsn, """SELECT count(*) FROM rights.revocation_events
        WHERE actor = 'system-backfill-v34' AND event_type='blocked'""")
    check("C-orig v34 backfill: 12 pre-governance blocks got labeled backfill events",
          n == "12", n)

    # ============ Phase C：v34 角色矩陣與不變性（e04） ============
    q(dsn, """DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='e04_reviewer') THEN
            CREATE ROLE e04_reviewer LOGIN; END IF;
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='e04_importer') THEN
            CREATE ROLE e04_importer NOLOGIN; END IF;
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='e04_wide') THEN
            CREATE ROLE e04_wide NOLOGIN; END IF;
      END $$;""")
    q(dsn, "GRANT rights_reviewer TO e04_reviewer")
    q(dsn, "GRANT USAGE ON SCHEMA rights TO e04_importer, e04_wide")
    q(dsn, "GRANT SELECT ON rights.revocation_blocks TO e04_importer")
    q(dsn, "GRANT INSERT ON rights.revocation_blocks TO e04_importer")
    q(dsn, """GRANT UPDATE (active, reason_types, evidence, source_batch,
        source_date, last_seen_run, updated_at, released_by, released_at,
        release_reason, release_evidence)
        ON rights.revocation_blocks TO e04_importer""")
    q(dsn, "GRANT SELECT ON rights.revocation_events TO e04_importer")
    q(dsn, "GRANT SELECT, UPDATE, DELETE ON rights.revocation_blocks TO e04_wide")
    q(dsn, """INSERT INTO core.records (id, category, title, license_status,
        publication_status, ai_training_status, source_batch, raw)
      VALUES ('SYNTH-E04-01', 'history', 'E04合成案01', 'cleared', 'approved',
        'not_cleared', 'B-E04',
        '{"id":"SYNTH-E04-01","title":"E04合成案01"}'::jsonb)
      ON CONFLICT (id) DO NOTHING;""")
    n = q(dsn, "SELECT count(*) FROM published_views.records WHERE id='SYNTH-E04-01'")
    check("C synth visible before block", n == "1", n)
    q(dsn, BLOCK_UPSERT_01)
    n = q(dsn, "SELECT count(*) FROM published_views.records WHERE id='SYNTH-E04-01'")
    check("C synth hidden after block", n == "0", n)

    FAKE = """UPDATE rights.revocation_blocks SET active=false,
        released_by='fake-auditor', released_at=now(), release_reason='forged',
        release_evidence='[{"k":1}]'::jsonb WHERE record_id='SYNTH-E04-01'"""
    r = psql(dsn, FAKE, authz="e04_reviewer")
    check("C P0-2 reviewer direct UPDATE (full fake fields) permission denied",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])
    r = psql(dsn, """INSERT INTO rights.revocation_blocks
        (record_id, active, released_by, released_at, release_reason, release_evidence)
        VALUES ('SYNTH-E04-XX', false, 'fake-auditor', now(), 'forged',
        '[{"k":1}]'::jsonb)""", authz="e04_reviewer")
    check("C P0-3 reviewer inactive INSERT permission denied",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])
    r = psql(dsn, """INSERT INTO rights.revocation_blocks
        (record_id, active, released_by, released_at, release_reason, release_evidence)
        VALUES ('SYNTH-E04-XX', false, 'fake-auditor', now(), 'forged',
        '[{"k":1}]'::jsonb)""", role="e04_importer")
    check("C P0-3 importer inactive INSERT rejected by guard",
          r.returncode != 0 and "guard:" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, """INSERT INTO rights.revocation_blocks
        (record_id, active, released_by)
        VALUES ('SYNTH-E04-XX', true, 'preset')""", role="e04_importer")
    check("C P0-3 importer active INSERT with preset released_by rejected",
          r.returncode != 0 and ("guard:" in r.stderr or "active_clean" in r.stderr),
          r.stderr.strip()[-200:])
    r = psql(dsn, """UPDATE rights.revocation_blocks SET record_id='TCMB-716057'
        WHERE record_id='SYNTH-E04-01'""", role="e04_importer")
    check("C P0-3 identity move by importer denied (record_id not in column grant)",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])
    r = psql(dsn, """UPDATE rights.revocation_blocks SET record_id='TCMB-716057'
        WHERE record_id='SYNTH-E04-01'""", role="e04_wide")
    check("C P0-3 identity move by full-UPDATE role rejected by guard trigger",
          r.returncode != 0 and "guard:" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, FAKE, role="e04_wide")
    check("C P0-2 release-direction UPDATE by full-UPDATE role rejected by guard",
          r.returncode != 0 and "guard:" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, "SELECT rights.release_block('SYNTH-E04-01','x','[{\"k\":1}]'::jsonb)",
             role="rdc_api_readonly")
    check("C API readonly role cannot call release_block",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])
    r = psql(dsn, "SELECT count(*) FROM rights.revocation_blocks", role="rdc_api_readonly")
    check("C API readonly role cannot read blocks table directly",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])

    r = psql(dsn, """SELECT rights.release_block('SYNTH-E04-01',
        'E04測試解除：本地審核通過', '[{"type":"local_review","note":"e04"}]'::jsonb)""",
             authz="e04_reviewer")
    check("C reviewer releases via release_block() (session identity)",
          r.returncode == 0, r.stderr.strip()[-200:])
    row = q(dsn, """SELECT active::text || '|' || coalesce(released_by,'') || '|' ||
        (released_at > now() - interval '1 hour')::text || '|' ||
        (release_evidence IS NOT NULL)::text
        FROM rights.revocation_blocks WHERE record_id='SYNTH-E04-01'""")
    check("C released_by = session_user identity, released_at = server time",
          row == "false|e04_reviewer|true|true", row)
    n = q(dsn, """SELECT count(*) FROM rights.revocation_events
        WHERE record_id='SYNTH-E04-01' AND event_type='released'
        AND actor='e04_reviewer'""")
    check("C released event actor = real reviewer identity (unforgeable)",
          n == "1", n)
    n = q(dsn, "SELECT count(*) FROM published_views.records WHERE id='SYNTH-E04-01'")
    check("C synth visible again after release", n == "1", n)

    r = psql(dsn, """UPDATE rights.revocation_blocks SET release_reason='tampered'
        WHERE record_id='SYNTH-E04-01'""", role="e04_importer")
    check("C released-history tamper by importer rejected by guard",
          r.returncode != 0 and "guard:" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, """INSERT INTO rights.revocation_events
        (record_id, event_type, actor) VALUES ('SYNTH-E04-01','released','fake')""",
             role="e04_importer")
    check("C forged event INSERT by importer permission denied",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])
    r = psql(dsn, "UPDATE rights.revocation_events SET reason='tamper' WHERE record_id='SYNTH-E04-01'")
    check("C events UPDATE rejected (append-only) even for superuser session",
          r.returncode != 0 and "append-only" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, "DELETE FROM rights.revocation_events WHERE record_id='SYNTH-E04-01'")
    check("C events DELETE rejected (append-only) even for superuser session",
          r.returncode != 0 and "append-only" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, "TRUNCATE rights.revocation_events")
    check("C events TRUNCATE rejected by statement trigger (superuser session)",
          r.returncode != 0 and "append-only" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, "TRUNCATE rights.revocation_blocks", role="e04_importer")
    check("C blocks TRUNCATE by importer permission denied",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])
    r = psql(dsn, "TRUNCATE rights.revocation_events", role="e04_importer")
    check("C events TRUNCATE by importer permission denied",
          r.returncode != 0 and "permission denied" in r.stderr,
          r.stderr.strip()[-200:])
    r = psql(dsn, "DELETE FROM rights.revocation_blocks WHERE record_id='SYNTH-E04-01'",
             role="e04_wide")
    check("C block DELETE by full-UPDATE role rejected by guard (no deletes)",
          r.returncode != 0 and "guard:" in r.stderr, r.stderr.strip()[-200:])

    # 重新阻擋（匯入器路徑，SET ROLE 匯入器身分執行 upsert）
    r = psql(dsn, BLOCK_UPSERT_01, role="e04_importer")
    check("C importer re-block upsert succeeds", r.returncode == 0,
          r.stderr.strip()[-200:])
    row = q(dsn, """SELECT active::text || '|' || (released_by IS NULL)::text || '|' ||
        (released_at IS NULL)::text || '|' || (release_reason IS NULL)::text || '|' ||
        (release_evidence IS NULL)::text
        FROM rights.revocation_blocks WHERE record_id='SYNTH-E04-01'""")
    check("C re-block clears released_* four fields",
          row == "true|true|true|true|true", row)
    n = q(dsn, """SELECT count(*) FROM rights.revocation_events
        WHERE record_id='SYNTH-E04-01' AND event_type='reblocked'""")
    check("C reblocked event logged", n == "1", n)
    n = q(dsn, "SELECT count(*) FROM published_views.records WHERE id='SYNTH-E04-01'")
    check("C synth hidden again after re-block", n == "0", n)

    # ---- T8 端到端：來源 cleared 不解除（verdict 第 4 項重跑） ----
    q(dsn, """INSERT INTO staging.import_test_versions (record_id, seq, batch_label,
        research_date, file_path, is_main, raw)
      VALUES ('SYNTH-E04-01', 0, 'B-E04-CLEAR', '2026-12-20', 'clear.json', true,
        '{"id":"SYNTH-E04-01","title":"E04合成案01","license_status":"cleared",
          "evidence_status":"source_verified"}'::jsonb)""")
    r = run_upgrader(args.new_dir, "upgrade_inplace_v32.py", dsn, "e04_t8a")
    n = q(dsn, """SELECT count(*) FROM rights.revocation_blocks
        WHERE record_id='SYNTH-E04-01' AND active""")
    check("C T8a source re-marked cleared does NOT release an active block",
          n == "1", n)

    # ---- 重跑 vs 新撤權（E04 新：尊重已治理解除） ----
    r = psql(dsn, """SELECT rights.release_block('TCMB-716068',
        'E04測試：重跑區別驗證', '[{"type":"local_review","note":"e04-rerun"}]'::jsonb)""",
             authz="e04_reviewer")
    check("C setup: TCMB-716068 legally released for rerun test",
          r.returncode == 0, r.stderr.strip()[-200:])
    r = run_upgrader(args.new_dir, "upgrade_inplace_v32.py", dsn, "e04_rerun")
    st = json.loads(r.stdout)
    check("C rerun with unchanged evidence respects the legal release",
          "TCMB-716068" in st["releases_respected_ids"], st["releases_respected_ids"])
    n = q(dsn, """SELECT count(*) FROM rights.revocation_blocks
        WHERE record_id='TCMB-716068' AND NOT active""")
    check("C rerun: TCMB-716068 still released (not silently re-blocked)",
          n == "1", n)
    n = q(dsn, """SELECT count(*) FROM rights.revocation_events
        WHERE record_id='TCMB-716068' AND event_type='reblocked'""")
    check("C rerun: no reblocked event fabricated", n == "0", n)
    real_changed = [x for x in st["license_changed_ids"]
                    if not x.startswith("SYNTH-")]
    check("C rerun: no real-record license changes", real_changed == [], real_changed)
    q(dsn, """INSERT INTO staging.import_test_versions (record_id, seq, batch_label,
        research_date, file_path, is_main, raw)
      SELECT 'TCMB-716068', 99, 'B-E04-NEW', '2026-12-20', 'e04-new-evidence.json',
        true, (raw || '{"license_status":"revoked",
        "evidence_status":"source_text_and_rights_read"}'::jsonb)
      FROM staging.import_test_versions WHERE record_id='TCMB-716068' LIMIT 1""")
    r = run_upgrader(args.new_dir, "upgrade_inplace_v32.py", dsn, "e04_newrevoke")
    st = json.loads(r.stdout)
    check("C genuinely new revocation evidence re-blocks despite prior release",
          "TCMB-716068" in st["blocked_ids"], st["blocked_ids"])
    row = q(dsn, """SELECT active::text || '|' || (released_by IS NULL)::text
        FROM rights.revocation_blocks WHERE record_id='TCMB-716068'""")
    check("C new-revocation re-block active with released_* cleared",
          row == "true|true", row)
    n = q(dsn, """SELECT count(*) FROM rights.revocation_events
        WHERE record_id='TCMB-716068' AND event_type='reblocked'""")
    check("C new-revocation reblocked event logged", n == "1", n)

    q(dsn, "REVOKE ALL ON rights.revocation_blocks FROM e04_wide")
    q(dsn, "REVOKE USAGE ON SCHEMA rights FROM e04_wide")
    q(dsn, "DROP ROLE e04_wide")

    # ============ Phase D：正式庫未動 ============
    fpf = fingerprints(fdsn)
    check("D formal DB fingerprints unchanged (all three scopes)",
          fpf == BASELINE, fpf)

    print(f"\n==== E04 DB regressions: {N[0]} checks, {len(FAILURES)} failures ====")
    if FAILURES:
        print("FAILED:", FAILURES)
        sys.exit(1)

if __name__ == "__main__":
    main()

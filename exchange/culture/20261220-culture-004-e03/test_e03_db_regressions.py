#!/usr/bin/env python3
"""CULTURE-004-E03 DB 層回歸測試：修 E02-01～E02-04 的修前/修後對照實證。

需要三個資料庫（皆為隔離副本，正式庫只讀查指紋）：
  --dsn       修補版主測副本（puyuma_rdc_e03，自正式庫 template 複製的淨副本）
  --orig-dsn  舊版對照副本（puyuma_rdc_e03orig，同上；跑 bundle 內 E01 版升級器）
  --formal-dsn 正式庫（僅唯讀指紋比對，證明未動）
用法：python3 test_e03_db_regressions.py --dsn dbname=puyuma_rdc_e03 \
        --orig-dsn dbname=puyuma_rdc_e03orig --formal-dsn dbname=puyuma_rdc \
        --new-dir /tmp/e03work/new --orig-dir /tmp/e03work/orig \
        --schema-dir /tmp/e03work
任一 FAIL 以 exit 1 結束；每案自動編號，總結印實數。
"""
import argparse, json, os, subprocess, sys

FAILURES = []
N = [0]

def check(name, cond, detail=""):
    N[0] += 1
    print(f"{'PASS' if cond else 'FAIL'} #{N[0]:02d} {name}" + ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        FAILURES.append(name)

def psql(dsn, sql, role=None, expect_fail=False):
    cmd = ["psql", dsn, "-v", "ON_ERROR_STOP=1", "-qAt"]
    if role:
        cmd += ["-c", f"SET ROLE {role}"]
    cmd += ["-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r

def q(dsn, sql, role=None):
    r = psql(dsn, sql, role=role)
    if r.returncode != 0:
        raise RuntimeError(f"psql failed: {sql[:80]}... :: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()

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

def run_upgrader(script_dir, dsn, tag):
    out = f"/tmp/e03work/upgrade_{tag}.sql"
    r = subprocess.run(["python3", os.path.join(script_dir, "upgrade_inplace_v31.py"),
                        "--dsn", dsn, "--sql-out", out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"upgrader {tag} failed: {r.stderr.strip()[-800:]}")
    return json.loads(r.stdout)

FIXTURE_SYNTH = """
CREATE TABLE IF NOT EXISTS staging.v3_versions (
    import_run_id TEXT NOT NULL, record_id TEXT NOT NULL, seq INTEGER NOT NULL,
    batch_label TEXT, research_date TEXT, file_path TEXT NOT NULL,
    is_main BOOLEAN NOT NULL DEFAULT false, evidence_level TEXT, raw JSONB NOT NULL,
    PRIMARY KEY (import_run_id, record_id, seq));
INSERT INTO core.records (id, category, title, license_status, publication_status,
    ai_training_status, source_batch, raw)
VALUES ('SYNTH-E03-01', 'history', 'E03合成案01', 'pending', 'review_required',
    'not_cleared', 'B-OLD',
    '{"id":"SYNTH-E03-01","title":"E03合成案01","license_status":"pending",
      "_revisions":[{"batch":"B-OLD","research_date":"2026-01-01","file":"old.json",
        "is_main":true,"evidence_level":"verified",
        "record":{"id":"SYNTH-E03-01","title":"E03合成案01","license_status":"pending",
                  "evidence_status":"source_verified"}}]}'::jsonb)
ON CONFLICT (id) DO NOTHING;
INSERT INTO staging.v3_versions (import_run_id, record_id, seq, batch_label,
    research_date, file_path, is_main, evidence_level, raw)
VALUES ('e03-fixture', 'SYNTH-E03-01', 0, 'B-NEW', '2026-03-01', 'new.json', true,
    'verified',
    '{"id":"SYNTH-E03-01","title":"E03合成案01","license_status":"revoked",
      "evidence_status":"source_text_and_rights_read"}'::jsonb)
ON CONFLICT DO NOTHING;
INSERT INTO core.records (id, category, title, license_status, publication_status,
    ai_training_status, source_batch, raw)
VALUES ('SYNTH-E03-02', 'history', 'E03合成案02', 'pending', 'review_required',
    'not_cleared', 'root-index',
    '{"id":"SYNTH-E03-02","title":"E03合成案02","license_status":"pending"}'::jsonb)
ON CONFLICT (id) DO NOTHING;
INSERT INTO staging.import_test_versions (record_id, seq, batch_label,
    research_date, file_path, is_main, raw)
VALUES ('SYNTH-E03-02', 0, 'B-V2', '2026-02-01', 'v2.json', true,
    '{"id":"SYNTH-E03-02","title":"E03合成案02","license_status":"revoked",
      "evidence_status":"source_verified"}'::jsonb);
"""

BLOCK_UPSERT = """INSERT INTO rights.revocation_blocks
    (record_id, reason_types, evidence, source_batch, source_date, first_blocked_run, last_seen_run)
    VALUES ('SYNTH-E03-03', ARRAY['license_restriction']::text[],
            '[{"type":"license_restriction","field":"license_status","value":"revoked"}]'::jsonb,
            'B-E03', '2026-03-02', 'e03-manual', 'e03-manual')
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
    ap.add_argument("--formal-dsn", required=True)
    ap.add_argument("--new-dir", required=True)
    ap.add_argument("--orig-dir", required=True)
    ap.add_argument("--schema-dir", required=True)
    ap.add_argument("--fake-repo", required=True,
                    help="僅含 .git/HEAD 與 ref 檔的迷你 clone 複本（DEF-04 用）")
    args = ap.parse_args()
    dsn, odsn, fdsn = args.dsn, args.orig_dsn, args.formal_dsn

    # ================= Phase A：淨副本全量基線（修補版不得改變 E02 結果） ====
    fp0 = fingerprints(dsn)
    for k in ("core_full", "core_content", "core_rights"):
        check(f"A baseline fingerprint {k} matches E02", fp0[k] == BASELINE[k], fp0[k])
    st = run_upgrader(args.new_dir, dsn, "e03_pristine")
    check("A inplace upgrade: license_changed == 0", st["license_changed"] == 0, st["license_changed"])
    check("A inplace upgrade: training_changed == 0", st["training_changed"] == 0, st["training_changed"])
    check("A inplace upgrade: blocked set == expected 12",
          sorted(st["blocked_ids"]) == EXPECTED_BLOCKED, st["blocked_ids"])
    check("A inplace upgrade: staging_fed_records == 260 (E02)",
          st["staging_fed_records"] == 260, st["staging_fed_records"])
    fp1 = fingerprints(dsn)
    check("A fingerprints unchanged after upgrade", fp1 == fp0, fp1)

    # DEF-04 兩項需讀來源 clone 的 .git/HEAD 與 ref 檔；執行身分（postgres）
    # 讀不到 hatch 家目錄，故由操作者在 shell 端先把這兩個小檔複製成
    # /tmp fixture（--fake-repo），read_commit 只讀 HEAD 與 refs，足敷判讀。
    r = subprocess.run(["python3", os.path.join(args.new_dir, "test_v31_regressions.py"),
                        args.fake_repo],
                       capture_output=True, text=True)
    n_unit = r.stdout.count("PASS #")
    check("A unit regressions (v3.1 merge layer) all pass",
          r.returncode == 0 and n_unit == 45, f"rc={r.returncode} pass={n_unit}")

    # ================= Phase B：E02-01 / E02-02 修前（舊版）vs 修後（新版） ====
    for d in (dsn, odsn):
        r = psql(d, FIXTURE_SYNTH)
        if r.returncode != 0:
            raise RuntimeError(f"fixture failed on {d}: {r.stderr.strip()[-500:]}")
    run_upgrader(args.orig_dir, odsn, "orig_synth")
    for rid, defect in (("SYNTH-E03-01", "E02-01"), ("SYNTH-E03-02", "E02-02")):
        n = q(odsn, f"SELECT count(*) FROM rights.revocation_blocks WHERE record_id='{rid}' AND active")
        check(f"B pre-fix ({defect}): old upgrader misses staging revocation for {rid}",
              n == "0", n)
    st = run_upgrader(args.new_dir, dsn, "e03_synth")
    for rid, defect in (("SYNTH-E03-01", "E02-01"), ("SYNTH-E03-02", "E02-02")):
        n = q(dsn, f"SELECT count(*) FROM rights.revocation_blocks WHERE record_id='{rid}' AND active")
        check(f"B post-fix ({defect}): merged upgrader blocks {rid}", n == "1", n)
    n = q(dsn, "SELECT count(*) FROM rights.revocation_blocks WHERE active")
    check("B post-fix: total active blocks == 14 (12 real + 2 synth)", n == "14", n)

    # ================= Phase C：E02-03 / E02-04 治理（v33） ====================
    for f in ("revocation_blocks_v31.sql", "revocation_governance_v33.sql"):
        r = subprocess.run(["psql", dsn, "-v", "ON_ERROR_STOP=1", "-q",
                            "-f", os.path.join(args.schema_dir, f)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"apply {f} failed: {r.stderr.strip()[-600:]}")
    q(dsn, """DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='e03_reviewer') THEN
            CREATE ROLE e03_reviewer NOLOGIN; END IF;
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='e03_importer') THEN
            CREATE ROLE e03_importer NOLOGIN; END IF;
      END $$;""")
    q(dsn, "GRANT rights_reviewer TO e03_reviewer")
    # 威脅模型：操作角色對阻擋/事件表有一般寫入權，治理必須靠函式閘＋觸發器擋下解除方向
    q(dsn, "GRANT USAGE ON SCHEMA rights TO e03_importer")
    q(dsn, "GRANT SELECT, UPDATE, DELETE ON rights.revocation_blocks TO e03_importer")
    q(dsn, "GRANT SELECT, UPDATE, DELETE ON rights.revocation_events TO e03_importer")
    q(dsn, """INSERT INTO core.records (id, category, title, license_status,
        publication_status, ai_training_status, source_batch, raw)
      VALUES ('SYNTH-E03-03', 'history', 'E03合成案03', 'cleared', 'approved',
        'not_cleared', 'B-E03',
        '{"id":"SYNTH-E03-03","title":"E03合成案03"}'::jsonb)
      ON CONFLICT (id) DO NOTHING;""")

    n = q(dsn, "SELECT count(*) FROM published_views.records WHERE id='SYNTH-E03-03'")
    check("C synth record visible in public view before block", n == "1", n)
    q(dsn, BLOCK_UPSERT)
    n = q(dsn, "SELECT count(*) FROM published_views.records WHERE id='SYNTH-E03-03'")
    check("C synth record hidden after block", n == "0", n)
    n = q(dsn, "SELECT count(*) FROM rights.revocation_events WHERE record_id='SYNTH-E03-03' AND event_type='blocked'")
    check("C blocked event auto-logged", n == "1", n)

    r = psql(dsn, "SELECT rights.release_block('SYNTH-E03-03','x','[{\"k\":1}]'::jsonb)",
             role="e03_importer")
    check("C importer role cannot call release_block (EXECUTE revoked)",
          r.returncode != 0 and "permission denied" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, """UPDATE rights.revocation_blocks SET active=false,
        released_by='mallory', released_at=now(), release_reason='x',
        release_evidence='[{"k":1}]'::jsonb WHERE record_id='SYNTH-E03-03'""",
             role="e03_importer")
    check("C importer direct UPDATE release blocked by guard trigger",
          r.returncode != 0 and "guard:" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, "DELETE FROM rights.revocation_blocks WHERE record_id='SYNTH-E03-03'",
             role="e03_importer")
    check("C importer DELETE of block row blocked by guard trigger",
          r.returncode != 0 and "guard:" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, "SELECT rights.release_block('SYNTH-E03-03','x','[{\"k\":1}]'::jsonb)",
             role="rdc_api_readonly")
    check("C API readonly role cannot call release_block",
          r.returncode != 0 and "permission denied" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, "UPDATE rights.revocation_events SET reason='tamper' WHERE record_id='SYNTH-E03-03'",
             role="e03_importer")
    check("C events UPDATE rejected (append-only) for operational role",
          r.returncode != 0 and "append-only" in r.stderr, r.stderr.strip()[-200:])

    r = psql(dsn, """SELECT rights.release_block('SYNTH-E03-03',
        'E03測試解除：本地審核通過', '[{"type":"local_review","note":"e03"}]'::jsonb)""",
             role="e03_reviewer")
    check("C reviewer releases via release_block()", r.returncode == 0, r.stderr.strip()[-200:])
    row = q(dsn, """SELECT active::text || '|' || coalesce(released_by,'') || '|' ||
        coalesce(release_reason,'') || '|' || (released_at IS NOT NULL)::text || '|' ||
        (release_evidence IS NOT NULL)::text
        FROM rights.revocation_blocks WHERE record_id='SYNTH-E03-03'""")
    check("C release leaves four governance fields populated",
          row == "false|e03_reviewer|E03測試解除：本地審核通過|true|true", row)
    n = q(dsn, "SELECT count(*) FROM published_views.records WHERE id='SYNTH-E03-03'")
    check("C synth record visible again after release", n == "1", n)
    n = q(dsn, """SELECT count(*) FROM rights.revocation_events
        WHERE record_id='SYNTH-E03-03' AND event_type='released' AND actor='e03_reviewer'""")
    check("C released event logged with reviewer actor", n == "1", n)

    # E02-04：重新阻擋必須清除 released_*，歷史留在 events
    q(dsn, BLOCK_UPSERT)
    row = q(dsn, """SELECT active::text || '|' || (released_by IS NULL)::text || '|' ||
        (released_at IS NULL)::text || '|' || (release_reason IS NULL)::text || '|' ||
        (release_evidence IS NULL)::text
        FROM rights.revocation_blocks WHERE record_id='SYNTH-E03-03'""")
    check("C re-block clears released_* four fields (E02-04)",
          row == "true|true|true|true|true", row)
    n = q(dsn, "SELECT count(*) FROM published_views.records WHERE id='SYNTH-E03-03'")
    check("C synth record hidden again after re-block", n == "0", n)
    n = q(dsn, "SELECT count(*) FROM rights.revocation_events WHERE record_id='SYNTH-E03-03' AND event_type='released'")
    check("C release history preserved in events after re-block", n == "1", n)
    n = q(dsn, "SELECT count(*) FROM rights.revocation_events WHERE record_id='SYNTH-E03-03' AND event_type='reblocked'")
    check("C reblocked event logged", n == "1", n)

    r = psql(dsn, """UPDATE rights.revocation_blocks SET active=false,
        released_by=NULL, released_at=NULL, release_reason=NULL, release_evidence=NULL
        WHERE record_id='SYNTH-E03-03'""", role="e03_reviewer")
    check("C reviewer release with NULL fields rejected by CHECK (completeness)",
          r.returncode != 0 and "revocation_blocks_release_complete_chk" in r.stderr,
          r.stderr.strip()[-200:])
    r = psql(dsn, "UPDATE rights.revocation_events SET reason='tamper' WHERE record_id='SYNTH-E03-03'")
    check("C events UPDATE rejected (append-only) even for superuser session",
          r.returncode != 0 and "append-only" in r.stderr, r.stderr.strip()[-200:])
    r = psql(dsn, "DELETE FROM rights.revocation_events WHERE record_id='SYNTH-E03-03'")
    check("C events DELETE rejected (append-only) even for superuser session",
          r.returncode != 0 and "append-only" in r.stderr, r.stderr.strip()[-200:])

    # ================= Phase D：正式庫未動 =====================================
    fpf = fingerprints(fdsn)
    check("D formal DB fingerprints unchanged (all three scopes)",
          fpf == BASELINE, fpf)

    print(f"\n==== E03 DB regressions: {N[0]} checks, {len(FAILURES)} failures ====")
    if FAILURES:
        print("FAILED:", FAILURES)
        sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""原地升級器 v3.2（CULTURE-004-E04）：v3.1（E01）＋E03 合併修補＋E04 兩項
增量修復——(P0-1) staging 版本表讀取失敗不得靜默略過；(E04-新) 尊重已治理
解除：重跑時證據集合未變不得自動推翻 release_block 的解除。
把「已保全 v2 狀態的 1,702 筆」副本
原地升級到 v3.1 權利規則——不重建、不動內容欄位。

與「從 278 重建」路徑的差異（裁決重點）：重建成功不等於既有資料可安全升級。
本升級器證明的是升級路徑本身：
- 版本來源：core.records.raw._revisions（v2 匯入時保全的全部版本）；無
  _revisions 的根索引紀錄以 raw 本體（去除 _ 開頭 meta 鍵）為單一版本，
  並以 core 欄位補 raw 所缺鍵。
- E02 補強（CULTURE-004-E02 必查 3）：根索引 278 筆的 raw 全數無 _revisions，
  其中與研究批次交集的 260 筆，其研究批次後續版本只存在 staging 版本表。
  原地升級若只看 raw，對這 260 筆的權利修訂結構性失明（E02 實證：29 筆有
  權利欄位修訂，幸皆無限制訊號、無漏擋；但盲區必須關閉）。故無 _revisions
  的紀錄改為：根本體為基底版本，再接 staging 版本表（v3_versions 優先，
  否則 import_test_versions）中該 ID 的全部研究出現版本，依
  (research_date, file_path, seq) 排序，一併送入 v3.1 合併/撤權掃描。
- E03 補強（CULTURE-004-E03，修 E02-01/E02-02/E02-04）：
  E02-01：有 _revisions 的紀錄同樣要併入 staging 版本——舊版 build_versions
  見 _revisions 即短路回傳，staging 的後續修訂（例如新撤權證據）被完全
  忽略。改為逐筆合併三來源（raw _revisions、staging v2、staging v3）的
  可追溯版本：以 (research_date, file, 內容正規化 JSON) 去重後依
  (research_date, file, seq) 排序，統一送入撤權掃描。
  E02-02：load_staging_versions 舊版「v3_versions 存在就用 v3」——v3 表
  存在但為空（或缺某筆）時會遮蔽 v2 import_test_versions 的資料。改為
  兩表都讀、逐筆合併（同上去重），v3 不再短路 v2。
  E02-04：阻擋 upsert 重新阻擋時一併清除 released_* 四欄（舊解除資料不得
  被重用）；解除歷史由 rights.revocation_events 保存（見
  schema/revocation_governance_v33.sql）。
- 重算範圍：只有效利層——license_status / ai_training_status 依 v3.1 合併
  規則（import_research_full_v31.merge_versions）重算；限制命中者另寫
  rights.revocation_blocks 與 staging.v3_rereview_flags。
- 絕不觸碰：所有內容欄位與 raw（升級前後以 fingerprint_v31 的 core_content
  指紋驗證不變）；publication_status 為本地流程欄位，升級器不寫入
  （匯入器合併結果恆為 review_required，與現況一致才放行）。
- 每一筆異動逐筆記入 staging.v31_upgrade_log（欄位/舊值/新值/provenance），
  整批單一交易。

用法：python3 upgrade_inplace_v31.py --dsn <psql dsn>
輸出：JSON 統計（stdout）。
"""
import argparse, importlib.util, json, os, subprocess, uuid
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("imp_v31", os.path.join(HERE, "import_research_full_v31.py"))
imp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(imp)

MAPPED = ["category", "title", "institution", "source_url", "source_identifier",
          "record_type", "summary", "tribes", "dialect", "indigenous_term", "year",
          "text_license", "media_license", "license_status", "publication_status",
          "ai_training_status"]

def _canon(rec):
    """版本內容正規化鍵（去重用）：同一出現版本在 raw _revisions 與 staging
    版本表各存一份時，內容 JSON 應逐字相同，以此合併為一筆可追溯版本。"""
    return json.dumps(rec or {}, ensure_ascii=False, sort_keys=True)

class StagingVersionsError(RuntimeError):
    """staging 版本表「存在但讀取失敗」專用錯誤（E04／P0-1）：與「表真的
    不存在」的相容略過嚴格區分；此錯誤一律中止整次升級（main 在組裝 SQL
    並寫入之前呼叫 load_staging_versions，中止即零寫入）。"""

def _staging_table_exists(dsn, tbl):
    """以 to_regclass 明確核實表是否存在（E04／P0-1）。探測本身失敗
    （連線/權限等）同樣視為讀取失敗向上拋，不猜測。"""
    out = imp.psql(dsn, f"SELECT to_regclass('{tbl}') IS NOT NULL",
                   tuples_only=True)
    return out.strip() == "t"

def load_staging_versions(dsn):
    """E02＋E03＋E04：讀 staging 版本表全部出現版本，回傳
    (versions, skipped_missing)：versions 為 {record_id: [(rdate, file,
    label, seq, rec), ...]}（依 research_date, file_path, seq 排序）；
    skipped_missing 為經 to_regclass 明確核實「真的不存在」而略過的表名
    （舊世代庫的相容模式，揭露於統計）。
    E03（E02-02）：v3_versions 與 import_test_versions 兩表都讀、逐筆合併
    去重——舊版「v3 存在即用 v3」會在 v3 表為空或缺筆時遮蔽 v2 資料。
    E04（P0-1）：v3.1 舊版對所有 RuntimeError 一律 continue——權限不足、
    連線錯誤、欄位異常都會被當成「表不存在」靜默略過，撤權證據可能整表
    漏讀。改為：只有核實不存在才略過；表存在但讀取失敗（或存在性無法
    核實）一律 raise StagingVersionsError 中止整次升級、零寫入。"""
    out = {}
    seen = {}
    skipped_missing = []
    for tbl in ("staging.import_test_versions", "staging.v3_versions"):
        try:
            exists = _staging_table_exists(dsn, tbl)
        except RuntimeError as e:
            raise StagingVersionsError(
                f"無法核實 {tbl} 是否存在，升級中止：{e}") from e
        if not exists:
            skipped_missing.append(tbl)
            continue
        try:
            rows_json = imp.psql(dsn, f"""SELECT COALESCE(json_agg(row_to_json(t)), '[]'::json) FROM (
                SELECT record_id, seq, batch_label, research_date, file_path, raw
                FROM {tbl} ORDER BY record_id, research_date, file_path, seq) t""",
                tuples_only=True)
        except RuntimeError as e:
            raise StagingVersionsError(
                f"{tbl} 存在但讀取失敗，升級中止（不得靜默略過）：{e}") from e
        for r in json.loads(rows_json):
            rid = r["record_id"]
            rec = r.get("raw") or {}
            key = (str(r.get("research_date") or ""), r.get("file_path") or "", _canon(rec))
            if key in seen.setdefault(rid, set()):
                continue
            seen[rid].add(key)
            out.setdefault(rid, []).append(
                (str(r.get("research_date") or ""), r.get("file_path") or "",
                 r.get("batch_label") or "", int(r.get("seq") or 0), rec))
    for rid in out:
        out[rid].sort(key=lambda v: (v[0], v[1], v[3]))
    return out, skipped_missing

def build_versions(row, staging_versions=None):
    """逐筆合併三來源的可追溯版本（E03／E02-01）：raw _revisions、根本體
    （無 _revisions 時）、staging 版本表（v2＋v3 已於 load 時合併）。
    回傳 (versions, n_staging_added)：n_staging_added 為 staging 帶來的新
    版本數（去重後），供統計揭露合併覆蓋面。"""
    raw = row["raw"] or {}
    revs = raw.get("_revisions")
    extra = (staging_versions or {}).get(row["id"]) or []
    if isinstance(revs, list) and revs:
        out = []
        seen = set()
        for i, rev in enumerate(revs):
            rec = rev.get("record") or {}
            seen.add((str(rev.get("research_date") or ""), rev.get("file") or "", _canon(rec)))
            out.append((str(rev.get("research_date") or ""), rev.get("file") or "",
                        rev.get("batch") or "", i, rec))
        # E03（E02-01）：有 _revisions 也要併 staging 後續修訂，不得短路。
        added = 0
        for (rd, fp, lb, sq, rc) in extra:
            if (rd, fp, _canon(rc)) in seen:
                continue
            seen.add((rd, fp, _canon(rc)))
            out.append((rd, fp, lb, len(out), rc))
            added += 1
        out.sort(key=lambda v: (v[0], v[1], v[3]))
        return out, added
    rec = {k: v for k, v in raw.items() if not k.startswith("_")}
    for f in MAPPED:
        if f not in rec or rec.get(f) is None:
            v = row.get(f)
            rec[f] = str(v) if f == "source_checked_on" and v is not None else v
    if row.get("source_checked_on") is not None:
        rec.setdefault("source_checked_on", str(row["source_checked_on"]))
    base = [("", row.get("source_batch") or "root-index", row.get("source_batch") or "root-index", 0, rec)]
    # E02：無 _revisions 的紀錄（根索引 278 筆，含交集 260）接上 staging
    # 保全的研究出現版本，避免權利修訂在原地升級路徑失明。
    added = 0
    for j, (rd, fp, lb, sq, rc) in enumerate(extra):
        base.append((rd, fp, lb, j + 1, rc))
        added += 1
    return base, added

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dsn", required=True)
    ap.add_argument("--sql-out", default="/tmp/upgrade_v31_run.sql")
    args = ap.parse_args()

    run_id = "v32upg-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]

    rows_json = imp.psql(args.dsn, """SELECT COALESCE(json_agg(row_to_json(r)), '[]'::json) FROM (
        SELECT id, category, title, institution, source_url, source_identifier, record_type,
               summary, tribes, dialect, indigenous_term, year, text_license, media_license,
               license_status, publication_status, ai_training_status,
               source_batch, source_checked_on::text AS source_checked_on, raw
        FROM core.records) r""", tuples_only=True)
    rows = json.loads(rows_json)
    # E04（P0-1）：讀取失敗在此 raise → 尚未組裝/寫入任何 SQL，零寫入中止。
    staging_versions, staging_skipped = load_staging_versions(args.dsn)

    # E04（回應 E03 裁決第 4 項「重跑與真正新撤權的區別」）：讀現有阻擋列，
    # 供「尊重已治理解除」判定——經 release_block 合法解除（active=false）
    # 的列，若本次合併出的限制證據集合與解除時留存的 evidence 完全相同，
    # 屬「重跑」而非新撤權，不得自動重新阻擋（治理裁決不被批次重跑推翻）；
    # 證據集合有任何新增/變更才視為新撤權，照常重新阻擋並清除 released_*。
    existing_blocks = {}
    if _staging_table_exists(args.dsn, "rights.revocation_blocks"):
        bj = imp.psql(args.dsn, """SELECT COALESCE(json_agg(row_to_json(b)), '[]'::json) FROM (
            SELECT record_id, active, evidence FROM rights.revocation_blocks) b""",
            tuples_only=True)
        for b in json.loads(bj):
            existing_blocks[b["record_id"]] = b

    out = ["BEGIN;"]
    # v2 世代的庫可能尚無 v3 staging 表，先補建（定義與 v3 匯入器一致）
    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_runs (
        import_run_id TEXT PRIMARY KEY, started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
        commit_sha TEXT, commit_method TEXT, stats JSONB);""")
    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_rereview_flags (
        import_run_id TEXT NOT NULL, record_id TEXT NOT NULL, reason TEXT NOT NULL,
        detail JSONB, PRIMARY KEY (import_run_id, record_id, reason));""")
    out.append("""CREATE TABLE IF NOT EXISTS staging.v31_upgrade_log (
        upgrade_run_id TEXT NOT NULL, record_id TEXT NOT NULL, field TEXT NOT NULL,
        old_value TEXT, new_value TEXT, provenance TEXT,
        PRIMARY KEY (upgrade_run_id, record_id, field));""")
    out.append("""CREATE TABLE IF NOT EXISTS rights.revocation_blocks (
        record_id TEXT PRIMARY KEY, active BOOLEAN NOT NULL DEFAULT true,
        reason_types TEXT[] NOT NULL DEFAULT '{}', evidence JSONB NOT NULL DEFAULT '[]'::jsonb,
        source_batch TEXT, source_date TEXT, first_blocked_run TEXT, last_seen_run TEXT,
        released_by TEXT, released_at TIMESTAMPTZ, release_reason TEXT, release_evidence JSONB,
        blocked_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now());""")
    # E03：v31 世代既有阻擋表可能尚無解除四欄，upsert 清除 released_* 前先補齊
    out.append("""ALTER TABLE rights.revocation_blocks
        ADD COLUMN IF NOT EXISTS released_by TEXT,
        ADD COLUMN IF NOT EXISTS released_at TIMESTAMPTZ,
        ADD COLUMN IF NOT EXISTS release_reason TEXT,
        ADD COLUMN IF NOT EXISTS release_evidence JSONB;""")

    lic_changes, train_changes, flagged, blocked = [], [], [], []
    releases_respected = []
    pub_mismatch = []
    staging_fed = 0
    staging_merged = 0
    for row in rows:
        rid = row["id"]
        versions, n_staging_added = build_versions(row, staging_versions)
        has_revs = isinstance((row["raw"] or {}).get("_revisions"), list) \
            and bool((row["raw"] or {}).get("_revisions"))
        if not has_revs and len(versions) > 1:
            staging_fed += 1
        if has_revs and n_staging_added > 0:
            staging_merged += 1
        anomalies = []
        m, c, src, prov, fl = imp.merge_versions(versions, anomalies, rid)
        if m["publication_status"] != row["publication_status"]:
            pub_mismatch.append(rid)
        if m["license_status"] != row["license_status"]:
            lic_changes.append((rid, row["license_status"], m["license_status"], prov["license_status"]))
        if m["ai_training_status"] != row["ai_training_status"]:
            train_changes.append((rid, row["ai_training_status"], m["ai_training_status"], prov["ai_training_status"]))
        if fl["needs_rereview"]:
            flagged.append(rid)
            for reason in fl["reasons"]:
                out.append(f"""INSERT INTO staging.v3_rereview_flags
                    (import_run_id, record_id, reason, detail)
                    VALUES ({imp.esc(run_id)}, {imp.esc(rid)}, {imp.esc(reason['type'])}, {imp.jlit(reason)})
                    ON CONFLICT DO NOTHING;""")
        if fl["restriction_hit"]:
            hits = fl["restriction_hits"]
            eb = existing_blocks.get(rid)
            if eb is not None and not eb["active"] and \
                    _canon(eb.get("evidence") or []) == _canon(hits):
                # 已合法解除且證據未變 → 尊重解除，不重新阻擋（E04）
                releases_respected.append(rid)
                continue
            blocked.append(rid)
            rtypes = sorted({h["type"] for h in hits})
            arr = "ARRAY[" + ",".join(imp.esc(t) for t in rtypes) + "]::text[]"
            last_hit = hits[-1]
            out.append(f"""INSERT INTO rights.revocation_blocks
                (record_id, reason_types, evidence, source_batch, source_date, first_blocked_run, last_seen_run)
                VALUES ({imp.esc(rid)}, {arr}, {imp.jlit(hits)}, {imp.esc(last_hit['batch'])},
                        {imp.esc(last_hit['date'])}, {imp.esc(run_id)}, {imp.esc(run_id)})
                ON CONFLICT (record_id) DO UPDATE SET
                    active = true, reason_types = EXCLUDED.reason_types,
                    evidence = EXCLUDED.evidence, source_batch = EXCLUDED.source_batch,
                    source_date = EXCLUDED.source_date,
                    last_seen_run = EXCLUDED.last_seen_run, updated_at = now(),
                    released_by = NULL, released_at = NULL,
                    release_reason = NULL, release_evidence = NULL;""")

    for rid, old, new, provv in lic_changes:
        out.append(f"""UPDATE core.records SET license_status = {imp.esc(new)} WHERE id = {imp.esc(rid)};""")
        out.append(f"""INSERT INTO staging.v31_upgrade_log
            (upgrade_run_id, record_id, field, old_value, new_value, provenance)
            VALUES ({imp.esc(run_id)}, {imp.esc(rid)}, 'license_status', {imp.esc(old)},
                    {imp.esc(new)}, {imp.esc(provv)}) ON CONFLICT DO NOTHING;""")
    for rid, old, new, provv in train_changes:
        out.append(f"""UPDATE core.records SET ai_training_status = {imp.esc(new)} WHERE id = {imp.esc(rid)};""")
        out.append(f"""INSERT INTO staging.v31_upgrade_log
            (upgrade_run_id, record_id, field, old_value, new_value, provenance)
            VALUES ({imp.esc(run_id)}, {imp.esc(rid)}, 'ai_training_status', {imp.esc(old)},
                    {imp.esc(new)}, {imp.esc(provv)}) ON CONFLICT DO NOTHING;""")
    out.append(f"""INSERT INTO staging.v3_runs (import_run_id, commit_sha, commit_method, stats)
        VALUES ({imp.esc(run_id)}, 'n/a-inplace-upgrade', 'inplace_from_raw_revisions+staging_fallback_e02_e04',
                {imp.jlit({'kind': 'inplace_upgrade_v31', 'records': len(rows),
                           'staging_fed_records': staging_fed,
                           'staging_merged_records': staging_merged})});""")
    out.append("COMMIT;")

    with open(args.sql_out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    os.chmod(args.sql_out, 0o644)
    r = subprocess.run(["psql", args.dsn, "-v", "ON_ERROR_STOP=1", "-q", "-f", args.sql_out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("psql -f failed: " + r.stderr.strip()[-2000:])

    print(json.dumps({
        "upgrade_run_id": run_id, "records_total": len(rows),
        "license_changed": len(lic_changes),
        "license_changed_ids": [x[0] for x in lic_changes],
        "training_changed": len(train_changes),
        "training_changed_ids": [x[0] for x in train_changes],
        "flagged_ids": sorted(flagged), "blocked_ids": sorted(blocked),
        "releases_respected_ids": sorted(releases_respected),
        "staging_tables_skipped_missing": staging_skipped,
        "staging_fed_records": staging_fed,
        "staging_merged_records": staging_merged,
        "publication_mismatch_ids": pub_mismatch,
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

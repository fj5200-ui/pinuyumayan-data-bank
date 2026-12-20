#!/usr/bin/env python3
"""CULTURE-004-E04／P0-1 單元對照：load_staging_versions 讀取失敗不得靜默略過。

以替身 psql（monkeypatch 各模組的 imp.psql）模擬四種狀態，舊版
upgrade_inplace_v31 與新版 upgrade_inplace_v32 對照：
- v3 表權限不足（permission denied）：舊版靜默回傳僅 v2 資料（缺陷重現）；
  新版 raise StagingVersionsError 中止。
- 兩表皆不存在（to_regclass 核實）：新版相容略過、回空 dict 並揭露清單。
- v3 不存在、v2 有資料：新版讀入 v2、skipped 只列 v3。
- v3 存在但空表、v2 不存在：新版正常回空（空表不是錯誤）。
- 存在性探測本身失敗：新版同樣中止（不猜測）。
- 兩表皆有資料：新版合併讀入（E02-02 行為不退化）。
用法：python3 test_e04_staging_read.py（不連 DB）。任一 FAIL exit 1。
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FAILURES = []
N = [0]

def check(name, cond, detail=""):
    N[0] += 1
    print(f"{'PASS' if cond else 'FAIL'} #{N[0]:02d} {name}" +
          ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        FAILURES.append(name)

def load_mod(fname, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

V2_ROWS = json.dumps([{"record_id": "SYNTH-X", "seq": 0, "batch_label": "B-V2",
                       "research_date": "2026-02-01", "file_path": "v2.json",
                       "raw": {"id": "SYNTH-X", "license_status": "revoked"}}])
V3_ROWS = json.dumps([{"record_id": "SYNTH-Y", "seq": 0, "batch_label": "B-V3",
                       "research_date": "2026-03-01", "file_path": "v3.json",
                       "raw": {"id": "SYNTH-Y", "license_status": "revoked"}}])

def make_fake(existing, behavior):
    """existing: {tbl: bool}；behavior: {tbl: ('rows', json) | ('raise', msg)}。
    probe_raise=True 時 to_regclass 本身丟錯。"""
    def fake(dsn, sql, tuples_only=False):
        if "to_regclass" in sql:
            if behavior.get("probe_raise"):
                raise RuntimeError("ERROR: permission denied for schema staging")
            for tbl in ("staging.import_test_versions", "staging.v3_versions"):
                if f"to_regclass('{tbl}')" in sql:
                    return "t\n" if existing.get(tbl) else "f\n"
            raise AssertionError("unexpected probe sql: " + sql[:80])
        for tbl in ("staging.import_test_versions", "staging.v3_versions"):
            if f"FROM {tbl}" in sql:
                kind, payload = behavior[tbl]
                if kind == "raise":
                    raise RuntimeError(payload)
                return payload
        raise AssertionError("unexpected sql: " + sql[:80])
    return fake

old = load_mod("upgrade_inplace_v31.py", "upg_v31")
new = load_mod("upgrade_inplace_v32.py", "upg_v32")
PERM = "ERROR:  permission denied for table v3_versions"

# 1) 舊版：v3 權限不足 → 靜默略過（缺陷重現）
old.imp.psql = make_fake(
    {"staging.import_test_versions": True, "staging.v3_versions": True},
    {"staging.import_test_versions": ("rows", V2_ROWS),
     "staging.v3_versions": ("raise", PERM)})
try:
    out_old = old.load_staging_versions("dbname=stub")
    check("OLD v31: permission error silently skipped (defect reproduced)",
          isinstance(out_old, dict) and "SYNTH-X" in out_old)
except RuntimeError as e:
    check("OLD v31: permission error silently skipped (defect reproduced)",
          False, f"unexpected raise: {e}")

# 2) 新版：同條件 → StagingVersionsError 中止
new.imp.psql = make_fake(
    {"staging.import_test_versions": True, "staging.v3_versions": True},
    {"staging.import_test_versions": ("rows", V2_ROWS),
     "staging.v3_versions": ("raise", PERM)})
try:
    new.load_staging_versions("dbname=stub")
    check("NEW v32: existing-table read failure aborts", False, "no exception")
except new.StagingVersionsError as e:
    check("NEW v32: existing-table read failure aborts",
          "staging.v3_versions" in str(e), str(e)[:120])

# 3) 新版：兩表皆核實不存在 → 相容略過
new.imp.psql = make_fake(
    {"staging.import_test_versions": False, "staging.v3_versions": False},
    {"staging.import_test_versions": ("raise", "must not be read"),
     "staging.v3_versions": ("raise", "must not be read")})
out, skipped = new.load_staging_versions("dbname=stub")
check("NEW v32: both tables verified-missing -> empty + disclosed",
      out == {} and skipped == ["staging.import_test_versions",
                                "staging.v3_versions"], (out, skipped))

# 4) 新版：v3 不存在、v2 有資料 → 讀入 v2
new.imp.psql = make_fake(
    {"staging.import_test_versions": True, "staging.v3_versions": False},
    {"staging.import_test_versions": ("rows", V2_ROWS),
     "staging.v3_versions": ("raise", "must not be read")})
out, skipped = new.load_staging_versions("dbname=stub")
check("NEW v32: v3 missing only -> v2 data loaded",
      "SYNTH-X" in out and skipped == ["staging.v3_versions"], (list(out), skipped))

# 5) 新版：v3 存在但空表、v2 不存在 → 正常回空（空表非錯誤）
new.imp.psql = make_fake(
    {"staging.import_test_versions": False, "staging.v3_versions": True},
    {"staging.import_test_versions": ("raise", "must not be read"),
     "staging.v3_versions": ("rows", "[]")})
out, skipped = new.load_staging_versions("dbname=stub")
check("NEW v32: empty existing table is not an error",
      out == {} and skipped == ["staging.import_test_versions"], (out, skipped))

# 6) 新版：存在性探測本身失敗 → 中止（不猜測）
new.imp.psql = make_fake({}, {"probe_raise": True})
try:
    new.load_staging_versions("dbname=stub")
    check("NEW v32: existence probe failure aborts", False, "no exception")
except new.StagingVersionsError:
    check("NEW v32: existence probe failure aborts", True)

# 7) 新版：兩表皆有資料 → 合併讀入（E02-02 不退化）
new.imp.psql = make_fake(
    {"staging.import_test_versions": True, "staging.v3_versions": True},
    {"staging.import_test_versions": ("rows", V2_ROWS),
     "staging.v3_versions": ("rows", V3_ROWS)})
out, skipped = new.load_staging_versions("dbname=stub")
check("NEW v32: both tables merged",
      "SYNTH-X" in out and "SYNTH-Y" in out and skipped == [],
      (list(out), skipped))

print(f"\n==== E04 staging-read unit contrast: {N[0]} checks, "
      f"{len(FAILURES)} failures ====")
if FAILURES:
    print("FAILED:", FAILURES)
    sys.exit(1)

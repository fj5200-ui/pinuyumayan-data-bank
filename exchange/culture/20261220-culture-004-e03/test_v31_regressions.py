#!/usr/bin/env python3
"""CULTURE-004-E01 回歸測試：合成版本直打 v3.1 合併函式（不連 DB）。
涵蓋 v3 全部回歸（DEF-01～04，凡 v3.1 規則變更者已更新期望值並註明）
＋ CULT-V3-01～07 單元層。每案自動編號印出，總結印出實數項數，
任一 FAIL 以 exit 1 結束。
用法：python3 test_v31_regressions.py [repo_clone_path]
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("imp_v31", os.path.join(HERE, "import_research_full_v31.py"))
imp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(imp)

FAILURES = []
N = [0]

def check(name, cond, detail=""):
    N[0] += 1
    print(f"{'PASS' if cond else 'FAIL'} #{N[0]:02d} {name}" + ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        FAILURES.append(name)

def V(rdate, label, rec):
    return (rdate, label + ".json", label, 0, rec)

def claims(fl, field):
    return [c for c in fl["source_claims"] if c["field"] == field]

# ================= v3 既有回歸（規則未變者期望值不變） =================

# ---- DEF-02 撤權案例：舊 cleared（已驗證）＋新 revoked → 受限＋需重審 ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-REV", "title": "合成撤權案例", "category": "history",
                           "evidence_status": "source_verified", "license_status": "cleared",
                           "ai_training_status": "cleared", "publication_status": "review_required"}),
    V("2026-02-01", "B2", {"id": "SYNTH-REV", "title": "合成撤權案例", "category": "history",
                           "evidence_status": "source_text_and_rights_read", "license_status": "revoked",
                           "ai_training_status": "cleared", "publication_status": "review_required"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-REV")
check("DEF-02 revocation: license_status becomes revoked", m["license_status"] == "revoked", m["license_status"])
check("DEF-02 revocation: ai_training forced not_cleared", m["ai_training_status"] == "not_cleared", m["ai_training_status"])
check("DEF-02 revocation: needs_rereview flagged", fl["needs_rereview"] is True)
check("DEF-02 revocation: provenance restriction_priority", prov["license_status"] == "restriction_priority", prov["license_status"])
check("DEF-02 revocation: publication stays review_required", m["publication_status"] == "review_required")

# ---- DEF-02 禁止發布案例：來源 approved 不授予＋後版 withdrawn 觸發旗標 ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-PUB", "title": "合成發布案例", "category": "songs",
                           "evidence_status": "source_verified", "license_status": "pending",
                           "publication_status": "approved"}),
    V("2026-02-01", "B2", {"id": "SYNTH-PUB", "title": "合成發布案例", "category": "songs",
                           "evidence_status": "source_verified", "license_status": "pending",
                           "publication_status": "withdrawn"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-PUB")
check("DEF-02 publish: source approved NOT granted locally", m["publication_status"] == "review_required", m["publication_status"])
check("DEF-02 publish: source claim recorded", any(cl["value"] == "approved" and cl["disposition"] == "recorded_as_source_claim_not_granted" for cl in fl["source_claims"]))
check("DEF-02 publish: withdrawn triggers rereview", fl["needs_rereview"] is True)

# ---- DEF-02 禁止訓練案例：cultural_restrictions 含禁止訓練 → 強制 not_cleared ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-TRAIN", "title": "合成訓練案例", "category": "language",
                            "evidence_status": "source_verified", "license_status": "cleared",
                            "ai_training_status": "cleared", "publication_status": "review_required"}),
    V("2026-02-01", "B2", {"id": "SYNTH-TRAIN", "title": "合成訓練案例", "category": "language",
                            "evidence_status": "source_text_and_rights_read", "license_status": "cleared",
                            "ai_training_status": "cleared", "publication_status": "review_required",
                            "cultural_restrictions": "禁止訓練 no_training"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-TRAIN")
check("DEF-02 training: ai_training forced not_cleared", m["ai_training_status"] == "not_cleared", m["ai_training_status"])
check("DEF-02 training: license also restricted by same hit", m["license_status"] == "restricted", m["license_status"])
check("DEF-02 training: needs_rereview flagged", fl["needs_rereview"] is True)

# ---- DEF-01 已驗證優先 ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-VER", "title": "未查證標題", "category": "history",
                           "evidence_status": "metadata_verified"}),
    V("2026-02-01", "B2", {"id": "SYNTH-VER", "title": "已查證標題", "category": "history",
                           "evidence_status": "source_text_and_rights_read"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-VER")
check("DEF-01: verified value wins over earlier unverified", m["title"] == "已查證標題", m["title"])
check("DEF-01: provenance verified", prov["title"] == "verified", prov["title"])

versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-VER2", "title": "已查證標題", "category": "history",
                            "status": "source_verified"}),
    V("2026-02-01", "B2", {"id": "SYNTH-VER2", "title": "未查證改寫", "category": "history",
                            "evidence_status": "direct_metadata_oembed"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-VER2")
check("DEF-01 reverse: earlier verified kept", m["title"] == "已查證標題", m["title"])

versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-UNV", "title": "僅後設資料標題", "category": "history",
                            "evidence_status": "metadata_verified"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-UNV")
check("DEF-01 fallback: value still used", m["title"] == "僅後設資料標題", m["title"])
check("DEF-01 fallback: provenance marked unverified_fallback", prov["title"] == "unverified_fallback", prov["title"])

# ---- DEF-03 整數年份 ----
anomalies = []
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-YEAR", "title": "合成年份案例", "category": "history",
                            "evidence_status": "source_verified", "year": 1985, "period": 1950}),
]
m, c, src, prov, fl = imp.merge_versions(versions, anomalies, "SYNTH-YEAR")
check("DEF-03: int year normalized to '1985'", m["year"] == "1985", repr(m["year"]))
check("DEF-03: int period normalized to '1950'", m["period"] == "1950", repr(m["period"]))
check("DEF-03: no anomaly for int year", len(anomalies) == 0, anomalies)

anomalies = []
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-YEAR2", "title": "合成年份異常", "category": "history",
                            "evidence_status": "source_verified", "year": {"circa": 1985}}),
]
m, c, src, prov, fl = imp.merge_versions(versions, anomalies, "SYNTH-YEAR2")
check("DEF-03: bad type year becomes None", m["year"] is None, repr(m["year"]))
check("DEF-03: anomaly recorded (not silent)", len(anomalies) == 1 and anomalies[0]["field"] == "year", anomalies)

# ---- DEF-04 commit 讀取 ----
repo = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/workspace/research_notes/pinuyumayan-data-bank")
sha, method = imp.read_commit(repo)
check("DEF-04: commit read from .git refs", sha == "9392dc3731cb6d49d2e014beae2c0a214f3130b8", (sha, method))
check("DEF-04: method is git_ref_file", method == "git_ref_file", method)
sha2, method2 = imp.read_commit("/tmp")
check("DEF-04: unreadable repo marked unverified", sha2 is None and method2.startswith("unverified"), (sha2, method2))

# ================= CULT-V3-01～07 新增回歸 =================

# ---- V3-01：來源 license cleared 只記 claim（v3 的 DEF-02 對照組期望值在此變更：
#      v3 預期 cleared 保留，v3.1 依裁決改為不授予） ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-OK", "title": "合成正常案例", "category": "history",
                           "evidence_status": "source_verified", "license_status": "cleared",
                           "ai_training_status": "cleared", "publication_status": "review_required"}),
    V("2026-02-01", "B2", {"id": "SYNTH-OK", "title": "合成正常案例", "category": "history",
                           "evidence_status": "source_verified", "license_status": "cleared",
                           "ai_training_status": "cleared", "publication_status": "review_required"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-OK")
check("V3-01: source license cleared NOT written locally (pending)", m["license_status"] == "pending", m["license_status"])
check("V3-01: license claim recorded as source claim", len(claims(fl, "license_status")) == 1 and claims(fl, "license_status")[0]["value"] == "cleared", fl["source_claims"])
check("V3-01: provenance source_claim_not_granted", prov["license_status"] == "source_claim_not_granted", prov["license_status"])
check("V3-01: no rereview flag for pure claim", fl["needs_rereview"] is False)

# ---- V3-02：來源 ai_training cleared 只記 claim ----
check("V3-02: source ai_training cleared NOT written locally", m["ai_training_status"] == "not_cleared", m["ai_training_status"])
check("V3-02: ai_training claim recorded as source claim", len(claims(fl, "ai_training_status")) == 1 and claims(fl, "ai_training_status")[0]["value"] == "cleared", fl["source_claims"])

# ---- V3-03：限制訊號藏在陣列/巢狀結構 ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-ARR", "title": "合成陣列限制", "category": "rituals",
                           "evidence_status": "source_verified", "license_status": "pending",
                           "publication_status": "review_required",
                           "restrictions": ["一般公開", "禁止發布"]}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-ARR")
check("V3-03: restriction inside list detected", fl["restriction_hit"] is True, fl)
check("V3-03: license restricted by list hit", m["license_status"] == "restricted", m["license_status"])

versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-NEST", "title": "合成巢狀限制", "category": "rituals",
                           "evidence_status": "source_verified", "license_status": "pending",
                           "publication_status": "review_required",
                           "allowed_use": {"scope": {"note": "已撤權 revoked by holder"}}}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-NEST")
check("V3-03: restriction inside nested dict detected", fl["restriction_hit"] is True, fl)

# ---- V3-04：withdrawn 只出現在 publication_status，也要同步阻擋 license/training ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-WD", "title": "合成撤回案例", "category": "songs",
                           "evidence_status": "source_verified", "license_status": "pending",
                           "ai_training_status": "cleared", "publication_status": "review_required"}),
    V("2026-02-01", "B2", {"id": "SYNTH-WD", "title": "合成撤回案例", "category": "songs",
                           "evidence_status": "source_verified", "license_status": "pending",
                           "ai_training_status": "cleared", "publication_status": "withdrawn"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-WD")
check("V3-04: publish-only withdrawn restricts license", m["license_status"] == "restricted", m["license_status"])
check("V3-04: publish-only withdrawn forces training not_cleared", m["ai_training_status"] == "not_cleared", m["ai_training_status"])
check("V3-04: restriction_hit flagged for block table", fl["restriction_hit"] is True)

# ---- V3-05：同值先未驗證、後經新版本驗證 → 標記升級 ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-UPG", "title": "同一標題", "category": "history",
                           "evidence_status": "metadata_verified"}),
    V("2026-02-01", "B2", {"id": "SYNTH-UPG", "title": "同一標題", "category": "history",
                           "evidence_status": "source_text_and_rights_read"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-UPG")
check("V3-05: same value kept", m["title"] == "同一標題", m["title"])
check("V3-05: provenance upgraded to verified", prov["title"] == "verified", prov["title"])
check("V3-05: source upgraded to verifying batch", src["title"] == "B2", src["title"])

# ---- V3-06：否定語意不得判為已驗證 ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-NEG1", "title": "否定案例一", "category": "history",
                            "evidence_status": "not_source_verified"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-NEG1")
check("V3-06: 'not_source_verified' judged unverified", prov["title"] == "unverified_fallback", prov["title"])

versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-NEG2", "title": "否定案例二", "category": "history",
                            "evidence_status": "尚未核實 source_text_and_rights_read"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-NEG2")
check("V3-06: '尚未核實 …' judged unverified", prov["title"] == "unverified_fallback", prov["title"])

versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-NEG3", "title": "否定案例三", "category": "history",
                            "evidence_status": "not_page_verified"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-NEG3")
check("V3-06: 'not_page_verified' judged unverified", prov["title"] == "unverified_fallback", prov["title"])

versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-POS", "title": "正例對照", "category": "history",
                            "evidence_status": "source_text_and_rights_read"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-POS")
check("V3-06: positive control still verified", prov["title"] == "verified", prov["title"])

# ---- V3-07（單元層）：撤權案必須產生 restriction_hit（阻擋表寫入鉤子） ----
versions = [
    V("2026-01-01", "B1", {"id": "SYNTH-BLK", "title": "合成阻擋案例", "category": "history",
                           "evidence_status": "source_verified", "license_status": "cleared",
                           "publication_status": "review_required"}),
    V("2026-02-01", "B2", {"id": "SYNTH-BLK", "title": "合成阻擋案例", "category": "history",
                           "evidence_status": "source_verified", "license_status": "revoked",
                           "publication_status": "review_required"}),
]
m, c, src, prov, fl = imp.merge_versions(versions, [], "SYNTH-BLK")
check("V3-07 unit: revocation sets restriction_hit (block hook)", fl["restriction_hit"] is True)
check("V3-07 unit: restriction_hits carry evidence", len(fl["restriction_hits"]) >= 1 and fl["restriction_hits"][0]["value"] == "revoked", fl["restriction_hits"])

print(f"TOTAL: {N[0]} checks")
print("RESULT:", "ALL PASS" if not FAILURES else f"{len(FAILURES)} FAILURES: {FAILURES}")
sys.exit(1 if FAILURES else 0)

#!/usr/bin/env python3
"""GitHub data-bank research/ 全量匯入器 v3.1（文化軌補位單 CULTURE-004-E01）
在 v3 基礎上修復 ChatGPT 第二輪反例實測抓到的七項追加缺陷（CULT-V3-01～07）：

- V3-01（P0）來源 license_status='cleared'/'approved' 等「授予型值」不得直接寫入
  本地 license_status：一律只記 source claim（比照 publication 的處置），本地
  license 恆由本地流程決定；匯入器合併結果遇授予型值時降為 'pending' 並標
  provenance='source_claim_not_granted'。
- V3-02（P0）來源 ai_training_status='cleared' 同理：只記 source claim，
  本地恆 not_cleared（本地核准流程才可變更，本匯入器不做本地核准）。
- V3-03（P0）限制訊號掃描深入陣列與巢狀結構：掃描欄位家族的值若為 list/dict，
  遞迴展開全部字串再比對（v3 只看頂層字串，藏在 restrictions 陣列裡的
  「禁止發布」會漏偵測）。
- V3-04（P0）任一限制訊號命中（不限欄位，含 publication_status 的 withdrawn）
  即同步三效：license 降受限、training 強制 not_cleared、publication 阻擋
  （本地恆 review_required 且寫入撤權阻擋表）；v3 對 publish-only 命中只標重審。
- V3-05（P1）candidates() 連續重複同值時，若後出現的版本已驗證，升級該候選的
  verified 旗標與出處（v3 以首次出現的未驗證旗標為準，標記永不升級）。
- V3-06（P1）evidence_level 否定語意排除：evidence_status 含否定片語
  （not_verified / unverified / 未查證 / 尚未核實 / 未驗證 等）整體判未驗證
  （fail-closed）；strong token 出現處若緊貼否定前綴（not_page_verified 等）
  該處不算命中。
- V3-07（P0）撤權對既有紀錄即時生效：匯入器對「任一限制命中」的 id（含已存在
  core 的既有 id）一律 upsert rights.revocation_blocks（獨立撤權阻擋表，不改
  core 內容欄位）；published_views.records 加查阻擋表（見
  schema/revocation_blocks_v31.sql），已發布紀錄遭撤權後立即退出公開視圖。
  E03 補強（E02-04）：重新阻擋的 upsert 一併清除 released_* 四欄，舊解除
  資料不得被重用；解除歷史改由 rights.revocation_events（append-only）
  保存，見 schema/revocation_governance_v33.sql。

其餘 v3 規則（DEF-01～05）與 v2 保全規則不變。

（以下為 v3 原始說明）
GitHub data-bank research/ 全量匯入器 v3（文化軌補位單 CULTURE-004）
在 v2 基礎上修復 ChatGPT 以合成資料實測抓到的五項缺陷：

- DEF-02（P0）授權改「限制性證據優先」：任一版本的 license_status / text_license /
  media_license / ai_training_status / publication_status / cultural_restrictions /
  allowed_use 出現限制訊號（revoked / withdrawn / restricted / rights_reserved /
  permission_required / prohibited / no_training / 禁止 等），該紀錄 license_status
  立即降為受限值、ai_training_status 強制 not_cleared，並標 needs_rereview；
  舊 cleared 不得蓋過撤權。來源資料不得直接授予本地 approved：來源的
  publication_status 非 review_required 值只記為 source_claim，本地一律
  review_required（本地審核才可變更，本匯入器不做本地審核）。
- DEF-01（P1）「第一個非空值」改為「第一個已驗證值」：版本已驗證的判準是
  status='source_verified' 或 evidence_status 命中已查證訊號（來源本文/頁面/
  權利頁實際讀取或驗證，見 evidence_level 的 STRONG_TOKENS）；僅 metadata /
  oembed / index-only 等弱訊號版本的值只入歷程，不進主欄位。若某欄位所有版本
  皆未驗證，取第一個非空值但標記 provenance='unverified_fallback'（透明揭露，
  不靜默冒充已驗證）。
- DEF-03（P1）year / period 型別正規化：int / integral float 轉字串、str 去空白；
  其他型別記入 staging.v3_anomalies，不再靜默轉 NULL。
- DEF-04（P1）commit SHA 不寫死：純文字讀取來源 clone 的 .git/HEAD 與 refs
  （或 packed-refs），不執行 git；取不到或格式不符標 'unverified'，
  或以 --commit-verified 由操作者帶入已驗證值（收據須註明取得方式）。
- DEF-05（P1）staging 改追加式快照：所有 v3 staging 表帶 import_run_id，
  絕不 TRUNCATE；每一輪匯入是一個可回溯的 run。

其餘 v2 保全規則不變：空值不覆蓋、衝突雙邊留痕（raw._import_meta.conflicts）、
全部版本存 _revisions 與 staging 版本表、授權變更逐次記錄、
corrections / open_questions 獨立保全、core 只 INSERT 新 id 不覆蓋既有列、
交集差異只記錄不回寫。未知授權永不自動轉為允許。

安全方式：只以 json.load 純資料解析，絕不執行來源 repo 任何程式、不對 repo 跑 git。
用法：python3 import_research_full_v3.py --repo <clone路徑> --dsn <psql dsn>
輸出：JSON 統計（stdout）。
"""
import argparse, glob, json, os, re, subprocess, uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone

# 衝突時保留第一個已驗證值的欄位（文化描述＋授權文字）
VERIFIED_FIRST_FIELDS = ["category", "title", "institution", "record_type", "summary",
                         "tribes", "dialect", "indigenous_term", "year",
                         "text_license", "media_license"]
# 衝突時取最新非空值的欄位（來源指標與查核日期）
LATEST_FIELDS = ["source_url", "source_identifier", "source_checked_on"]
LICENSE_FIELDS = ["license_status", "text_license", "media_license"]
ALL_MAPPED = VERIFIED_FIRST_FIELDS + LATEST_FIELDS + LICENSE_FIELDS

# DEF-02：限制訊號（子字串比對，大小寫不敏感）
RESTRICTION_TOKENS = ["revoked", "withdrawn", "restricted", "rights_reserved",
                      "permission_required", "prohibited", "not_permitted",
                      "do_not_publish", "no_publish", "no_training",
                      "training_prohibited", "training_not_permitted",
                      "禁止發布", "禁止訓練", "禁止使用", "撤權", "撤銷授權"]
# 掃描限制訊號的欄位家族
RESTRICTION_SCAN_FIELDS = ["license_status", "text_license", "media_license",
                           "ai_training_status", "publication_status",
                           "cultural_restrictions", "allowed_use", "restrictions"]
# 訓練限制專屬訊號（出現在任一掃描欄位即強制 not_cleared 並標旗）
TRAINING_RESTRICTION_TOKENS = ["no_training", "training_prohibited",
                               "training_not_permitted", "禁止訓練"]

# V3-01/V3-02：來源「授予型值」——只記 source claim，本地不得直接採用
GRANTING_LICENSE_VALUES = {"cleared", "approved", "granted", "license_cleared",
                           "permitted", "allowed"}
GRANTING_TRAINING_VALUES = {"cleared", "approved", "granted", "permitted",
                            "allowed"}

# DEF-01：已查證訊號（evidence_status 子字串）；metadata_only 明確排除
STRONG_TOKENS = ["source_verified", "source_text_and_rights_read",
                 "_text_read", "text_read", "_page_read", "page_read",
                 "_rights_read", "rights_read", "rights_verified",
                 "_text_verified", "text_verified", "pdf_text",
                 "crosscheck", "cross_checked", "crosscheck",
                 "visually_verified", "visual_verified", "visually_observed",
                 "playback_verified", "license_verified",
                 "labels_verified", "labels_read", "label_read",
                 "catalog_text", "source_read", "article_read", "entry_read",
                 "record_read", "pages_read", "sources_read",
                 "text_and_rights", "and_rights_read", "notice_verified",
                 "page_verified", "policy_pages_verified", "index_verified",
                 "html_reference_verified", "link_identity_verified",
                 "permission_record_verified", "certificate_visually_verified"]

SHA_RE = re.compile(r"^[0-9a-f]{40}$")

def psql(dsn, sql, tuples_only=False):
    cmd = ["psql", dsn, "-v", "ON_ERROR_STOP=1", "-q"]
    if tuples_only:
        cmd += ["-At"]
    cmd += ["-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    return r.stdout

def esc(s):
    if s is None:
        return "NULL"
    return "'" + str(s).replace("'", "''") + "'"

def jlit(obj):
    return "'" + json.dumps(obj, ensure_ascii=False).replace("'", "''") + "'::jsonb"

def s(v):
    return v if isinstance(v, str) else None

def is_empty(v):
    return v is None or v == "" or v == []

# ---------- DEF-04：commit 取得（純文字讀取，不執行 git） ----------
def read_commit(repo):
    """回傳 (sha_or_None, method)。method: git_ref_file / git_packed_refs /
    git_head_detached / unverified:<reason>。"""
    gitdir = os.path.join(repo, ".git")
    try:
        head = open(os.path.join(gitdir, "HEAD"), encoding="utf-8").read().strip()
    except OSError:
        return None, "unverified:no_git_head"
    if head.startswith("ref:"):
        ref = head[4:].strip()
        refpath = os.path.join(gitdir, ref)
        if os.path.exists(refpath):
            try:
                sha = open(refpath, encoding="utf-8").read().strip()
            except OSError:
                return None, "unverified:ref_unreadable"
            return (sha, "git_ref_file") if SHA_RE.match(sha) else (None, "unverified:ref_bad_format")
        try:
            packed = open(os.path.join(gitdir, "packed-refs"), encoding="utf-8").read()
        except OSError:
            return None, "unverified:ref_not_found"
        for line in packed.splitlines():
            parts = line.split(" ", 1)
            if len(parts) == 2 and parts[1].strip() == ref:
                sha = parts[0].strip()
                return (sha, "git_packed_refs") if SHA_RE.match(sha) else (None, "unverified:packed_bad_format")
        return None, "unverified:ref_not_found"
    if SHA_RE.match(head):
        return head, "git_head_detached"
    return None, "unverified:head_bad_format"

# ---------- DEF-01＋V3-06：證據等級（否定語意 fail-closed） ----------
# 否定片語：evidence_status 含任一片語 → 整體判未驗證（即使同時含 strong token，
# 保守方向優先；出處仍可走 unverified_fallback，不冒充已驗證）。
NEGATION_PHRASES = ["not_verified", "unverified", "not_source_verified",
                    "no_source_verified", "not_checked", "not_read",
                    "未查證", "尚未核實", "未核實", "未驗證", "尚未驗證",
                    "未確認", "尚未確認", "並未查證", "未曾查證"]

def _token_hit(e, tok):
    """strong token 在 e 中的「非否定」出現才算命中：出現處緊貼否定前綴
    （not_page_verified / no_source_verified / non-… 等）時該處不算，
    繼續找下一處。"""
    start = 0
    while True:
        i = e.find(tok, start)
        if i < 0:
            return False
        prefix = e[:i].rstrip("_- ")
        last_seg = re.split(r"[_\-\s]", prefix)[-1] if prefix else ""
        if last_seg in ("not", "no", "non", "never"):
            start = i + 1
            continue
        return True

def evidence_level(rec):
    """回傳 'verified' / 'unverified'。判準：status='source_verified'，
    或 evidence_status 含已查證訊號（來源本文/頁面/權利頁實際讀取或驗證）；
    'metadata_only' 明確排除；僅 metadata/oembed/index 等弱訊號視為未驗證；
    含否定片語（V3-06）整體未驗證。"""
    st = rec.get("status")
    if isinstance(st, str) and st.strip() == "source_verified":
        return "verified"
    ev = rec.get("evidence_status")
    if not isinstance(ev, str) or not ev.strip():
        return "unverified"
    e = ev.lower()
    if "metadata_only" in e:
        return "unverified"
    if any(np in e for np in NEGATION_PHRASES):
        return "unverified"
    if any(_token_hit(e, tok) for tok in STRONG_TOKENS):
        return "verified"
    return "unverified"

# ---------- DEF-03：時間欄位正規化 ----------
def normalize_temporal(v):
    """回傳 (normalized_str_or_None, anomaly_reason_or_None)。
    空值回 (None, None)（空值不是異常）；型別不合才記異常。"""
    if v is None:
        return None, None
    if isinstance(v, bool):
        return None, "bool_not_temporal"
    if isinstance(v, int):
        return str(v), None
    if isinstance(v, float):
        return (str(int(v)), None) if v.is_integer() else (None, "non_integral_number")
    if isinstance(v, str):
        t = v.strip()
        return (t if t else None), None
    return None, "unexpected_type:" + type(v).__name__

def raw_field(rec, field, anomalies=None, rid=None, label=None):
    """取一版紀錄的欄位原值（正規化成可比對/可入欄形式）。
    year/period 走 DEF-03 正規化；轉換異常記入 anomalies（不靜默 NULL）。"""
    v = rec.get(field)
    if field == "tribes":
        return v if isinstance(v, list) else []
    if field in ("year", "period"):
        nv, reason = normalize_temporal(v)
        if reason is not None and anomalies is not None:
            anomalies.append({"record_id": rid, "field": field,
                              "raw_value": v, "reason": reason, "batch": label})
        return nv
    if field == "license_status":
        return s(v) or "pending"
    if field == "publication_status":
        return s(v) or "review_required"
    if field == "ai_training_status":
        return s(v) or "not_cleared"
    return s(v)

def has_restriction(value, tokens=RESTRICTION_TOKENS):
    """字串值是否含限制訊號。"""
    if not isinstance(value, str):
        return False
    low = value.lower()
    return any(tok in low for tok in tokens)

def iter_strings(value):
    """遞迴展開 list/dict 內全部字串（V3-03：限制訊號可能藏在陣列元素或
    巢狀物件裡，如 restrictions: ["禁止發布"]、allowed_use: {"note": "撤權"}）。"""
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from iter_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from iter_strings(item)

def scan_restrictions(versions):
    """掃描全部版本的限制訊號（深入陣列/巢狀，V3-03）。回傳 dict：
    license_hit: (value, field, batch, date) 取「最晚出現的限制值」決定受限值；
    training_hit / publish_hit: 同格式；
    any_hit: 任一命中即 True（V3-04 三效同步的觸發條件）。"""
    license_hit = None
    training_hit = None
    publish_hit = None
    for rdate, rel, label, idx, rec in versions:
        for field in RESTRICTION_SCAN_FIELDS:
            raw_v = rec.get(field)
            if raw_v is None:
                continue
            for v in iter_strings(raw_v):
                if not v:
                    continue
                if has_restriction(v):
                    if field in ("license_status", "text_license", "media_license",
                                 "cultural_restrictions", "allowed_use", "restrictions"):
                        license_hit = (v, field, label, rdate)  # 後者覆蓋前者 → 最晚限制值
                    if field == "publication_status":
                        publish_hit = (v, field, label, rdate)
                    if field == "ai_training_status":
                        # 訓練欄位本身出現限制值（如 not_cleared 以外之受限語）亦記為授權面命中
                        license_hit = license_hit or (v, field, label, rdate)
                if has_restriction(v, TRAINING_RESTRICTION_TOKENS):
                    training_hit = (v, field, label, rdate)
    return {"license": license_hit, "training": training_hit, "publish": publish_hit,
            "any": (license_hit is not None or training_hit is not None
                    or publish_hit is not None)}

def merge_versions(versions, anomalies=None, rid=None):
    """versions: [(rdate, rel, label, idx, rec), ...] 已由舊到新排序。
    回傳 (merged, conflicts, field_sources, field_provenance, flags)。
    flags: {'needs_rereview': bool, 'reasons': [...], 'source_claims': [...]}"""
    merged, sources, provenance, conflicts = {}, {}, {}, []
    flags = {"needs_rereview": False, "reasons": [], "source_claims": [],
             "restriction_hit": False, "restriction_hits": []}

    def candidates(field):
        """非空值序列（去連續重複）：(value, verified, label, rdate)。
        V3-05：同值連續重複時，若後出現版本已驗證，升級該候選的 verified
        旗標與出處（同值經後續版本驗證後，unverified_fallback 標記必須清除）。"""
        seen = []
        for rdate, rel, label, idx, rec in versions:
            v = raw_field(rec, field, anomalies, rid, label)
            if is_empty(v):
                continue
            ver = evidence_level(rec) == "verified"
            if seen and seen[-1][0] == v:
                if ver and not seen[-1][1]:
                    seen[-1] = (v, True, label, rdate)
                continue
            seen.append((v, ver, label, rdate))
        return seen

    # --- 描述/授權文字欄位：第一個已驗證值優先（DEF-01） ---
    for field in VERIFIED_FIRST_FIELDS:
        seen = candidates(field)
        if not seen:
            # candidates 已掃過全部版本（異常已記錄），此處取預設值不再重複記異常
            merged[field] = raw_field(versions[-1][4], field, None, rid, versions[-1][2])
            sources[field] = versions[-1][2]
            provenance[field] = "empty_default"
            continue
        verified = [c for c in seen if c[1]]
        if verified:
            kept = verified[0]
            provenance[field] = "verified"
        else:
            kept = seen[0]
            provenance[field] = "unverified_fallback"
        merged[field] = kept[0]
        sources[field] = kept[2]
        for other in seen:
            if other[0] != kept[0]:
                conflicts.append({"field": field,
                                  "resolution": "kept_first_verified" if verified else "kept_first_unverified_fallback",
                                  "kept": {"value": kept[0], "batch": kept[2], "date": kept[3]},
                                  "other": {"value": other[0], "batch": other[2], "date": other[3],
                                            "other_verified": other[1]}})

    # --- 來源指標欄位：最新非空值（v2 語義不變） ---
    for field in LATEST_FIELDS:
        seen = candidates(field)
        if not seen:
            merged[field] = raw_field(versions[-1][4], field, None, rid, versions[-1][2])
            sources[field] = versions[-1][2]
            provenance[field] = "empty_default"
            continue
        kept = seen[-1]
        merged[field] = kept[0]
        sources[field] = kept[2]
        provenance[field] = "latest_nonempty"
        for other in seen[:-1]:
            if other[0] != kept[0]:
                conflicts.append({"field": field, "resolution": "latest_nonempty",
                                  "kept": {"value": kept[0], "batch": kept[2], "date": kept[3]},
                                  "other": {"value": other[0], "batch": other[2], "date": other[3]}})

    # --- period：正規化後同描述欄位規則（core 無專欄，入 _import_meta） ---
    seen = candidates("period")
    if seen:
        verified = [c for c in seen if c[1]]
        kept = verified[0] if verified else seen[0]
        merged["period"] = kept[0]
        provenance["period"] = "verified" if verified else "unverified_fallback"
    else:
        merged["period"] = None
        provenance["period"] = "empty_default"

    # --- 授權狀態：來源授予只記 claim（V3-01）＋限制證據優先三效同步（DEF-02/V3-04） ---
    restr = scan_restrictions(versions)
    seen_lic = candidates("license_status")
    verified_lic = [c for c in seen_lic if c[1]]
    if verified_lic:
        lic_kept = verified_lic[0]
        merged["license_status"] = lic_kept[0]
        sources["license_status"] = lic_kept[2]
        provenance["license_status"] = "verified"
    elif seen_lic:
        lic_kept = seen_lic[0]
        merged["license_status"] = lic_kept[0]
        sources["license_status"] = lic_kept[2]
        provenance["license_status"] = "unverified_fallback"
    else:
        lic_kept = None
        merged["license_status"] = "pending"
        sources["license_status"] = versions[-1][2]
        provenance["license_status"] = "empty_default"
    # V3-01：授予型值（cleared/approved 等）不得直接成為本地 license_status
    if isinstance(merged["license_status"], str) and \
            merged["license_status"].strip().lower() in GRANTING_LICENSE_VALUES:
        flags["source_claims"].append(
            {"field": "license_status", "value": merged["license_status"],
             "batch": sources["license_status"],
             "date": lic_kept[3] if lic_kept else None,
             "disposition": "recorded_as_source_claim_not_granted"})
        merged["license_status"] = "pending"
        provenance["license_status"] = "source_claim_not_granted"
    if restr["any"]:
        # V3-04：任一限制命中即同步生效（license 降受限；training/publication 在下方同步）
        if restr["license"] is not None and restr["license"][1] == "license_status":
            # 受限值：限制出現在 license_status 本身，採該限制值；否則標 restricted
            merged["license_status"] = restr["license"][0]
        else:
            merged["license_status"] = "restricted"
        first_hit = restr["license"] or restr["training"] or restr["publish"]
        sources["license_status"] = first_hit[2]
        provenance["license_status"] = "restriction_priority"
        flags["needs_rereview"] = True
        flags["restriction_hit"] = True
        for key, rtype in (("license", "license_restriction"),
                           ("training", "training_restriction"),
                           ("publish", "publication_restriction")):
            if restr[key] is not None:
                hv, hf, hb, hd = restr[key]
                reason = {"type": rtype, "field": hf, "value": hv, "batch": hb, "date": hd}
                flags["reasons"].append(reason)
                flags["restriction_hits"].append(reason)
        conflicts.append({"field": "license_status", "resolution": "restriction_priority",
                          "kept": {"value": merged["license_status"], "batch": first_hit[2],
                                   "date": first_hit[3]},
                          "other": {"value": lic_kept[0] if lic_kept else None,
                                    "batch": lic_kept[2] if lic_kept else None,
                                    "date": lic_kept[3] if lic_kept else None}})

    # --- 訓練狀態：來源 cleared 只記 claim（V3-02）；任一限制命中強制 not_cleared（V3-04） ---
    seen_ai = candidates("ai_training_status")
    ai_val = seen_ai[-1][0] if seen_ai else "not_cleared"
    ai_prov = "latest_nonempty"
    if isinstance(ai_val, str) and ai_val.strip().lower() in GRANTING_TRAINING_VALUES:
        flags["source_claims"].append(
            {"field": "ai_training_status", "value": ai_val,
             "batch": seen_ai[-1][2] if seen_ai else versions[-1][2],
             "date": seen_ai[-1][3] if seen_ai else None,
             "disposition": "recorded_as_source_claim_not_granted"})
        ai_val = "not_cleared"
        ai_prov = "source_claim_not_granted"
    if restr["any"]:
        ai_val = "not_cleared"
        ai_prov = "restriction_priority"
    merged["ai_training_status"] = ai_val
    sources["ai_training_status"] = seen_ai[-1][2] if seen_ai else versions[-1][2]
    provenance["ai_training_status"] = ai_prov

    # --- 發布狀態：來源不得直接授予 approved（DEF-02）；限制命中已在上方同步標旗（V3-04） ---
    merged["publication_status"] = "review_required"
    sources["publication_status"] = "local_default"
    provenance["publication_status"] = "local_default"
    for rdate, rel, label, idx, rec in versions:
        pv = raw_field(rec, "publication_status")
        if pv != "review_required":
            flags["source_claims"].append({"field": "publication_status", "value": pv,
                                           "batch": label, "date": rdate,
                                           "disposition": "recorded_as_source_claim_not_granted"})
    return merged, conflicts, sources, provenance, flags

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dsn", required=True)
    ap.add_argument("--commit-verified", default=None,
                    help="操作者帶入的已驗證 commit（DEF-04 後備；收據須註明來源）")
    ap.add_argument("--sql-out", default="/tmp/import_research_v3_run.sql")
    args = ap.parse_args()

    commit, commit_method = read_commit(args.repo)
    if commit is None and args.commit_verified:
        if SHA_RE.match(args.commit_verified.strip()):
            commit, commit_method = args.commit_verified.strip(), "operator_supplied_verified"
        else:
            commit_method = "unverified:operator_value_bad_format"
    if commit is None:
        commit, commit_method = "unverified", commit_method

    run_id = "v31-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]

    base = os.path.join(args.repo, "research")
    files = sorted(glob.glob(base + "/**/*.json", recursive=True))

    file_meta, occ, corrections, open_questions, corr_anomalies = [], [], [], [], []
    for f in files:
        data = json.load(open(f, encoding="utf-8"))
        if not isinstance(data, dict):
            continue
        rel = os.path.relpath(f, base)
        label = data.get("batch_id") or rel
        rdate = str(data.get("research_date") or "")
        recs = data.get("records") or []
        for i, r in enumerate(recs):
            if isinstance(r, dict) and r.get("id"):
                occ.append((rdate, rel, label, i, r))
        for key, sink in (("corrections", corrections), ("open_questions", open_questions)):
            entries = data.get(key)
            if entries is None:
                n = 0
            elif isinstance(entries, list):
                n = len(entries)
                for j, e in enumerate(entries):
                    sink.append((label, rdate, rel, j, e))
            else:
                n = 1
                corr_anomalies.append({"file": rel, "key": key, "type": type(entries).__name__})
                sink.append((label, rdate, rel, 0, entries))
            if key == "corrections":
                nc = n
            else:
                no = n
        file_meta.append((rel, label, rdate, len(recs), nc, no))
    occ.sort(key=lambda o: (o[0], o[1], o[3]))

    by_id = defaultdict(list)
    for o in occ:
        by_id[o[4]["id"]].append(o)

    anomalies = []
    merged_by_id, conflicts_by_id, sources_by_id = {}, {}, {}
    prov_by_id, flags_by_id = {}, {}
    for rid, versions in by_id.items():
        m, c, src, prov, fl = merge_versions(versions, anomalies, rid)
        merged_by_id[rid] = m
        conflicts_by_id[rid] = c
        sources_by_id[rid] = src
        prov_by_id[rid] = prov
        flags_by_id[rid] = fl

    # 授權變更事件（逐版比對；v3 追加 import_run_id 並保留 v2 語義）
    license_changes = []
    for rid, versions in by_id.items():
        for field in LICENSE_FIELDS:
            prev = None
            for rdate, rel, label, idx, rec in versions:
                v = raw_field(rec, field, None, rid, label)
                if prev is not None and v != prev[0]:
                    license_changes.append((rid, field, prev[0], v, prev[1], prev[2], label, rdate))
                prev = (v, label, rdate)

    # 既有 core 列快照（差異比對用；不覆蓋）
    core_json = psql(args.dsn, """SELECT COALESCE(json_agg(row_to_json(r)), '[]'::json) FROM (
        SELECT id, category, title, institution, source_url, source_identifier, record_type,
               summary, tribes, dialect, indigenous_term, year, text_license, media_license,
               license_status, publication_status, ai_training_status,
               source_checked_on::text AS source_checked_on
        FROM core.records) r""", tuples_only=True)
    core_rows = {row["id"]: row for row in json.loads(core_json)}
    core_ids_before = set(core_rows)

    new_ids = sorted(set(by_id) - core_ids_before)
    overlap_ids = sorted(set(by_id) & core_ids_before)

    diff_fields = ["category", "title", "institution", "source_url", "source_identifier",
                   "record_type", "summary", "tribes", "dialect", "indigenous_term", "year",
                   "text_license", "media_license", "license_status", "publication_status",
                   "ai_training_status", "source_checked_on"]
    diffs, per_field = [], Counter()
    for rid in overlap_ids:
        mapped = merged_by_id[rid]
        crow = core_rows[rid]
        for f in diff_fields:
            cv, rv = crow.get(f), mapped.get(f)
            same = ((cv or []) == (rv or [])) if f == "tribes" else ((cv or None) == (rv or None))
            if not same:
                diffs.append((rid, f, cv, rv))
                per_field[f] += 1
    diff_ids = sorted({d[0] for d in diffs})

    # ---- 產生 SQL（DEF-05：追加式快照，無 TRUNCATE） ----
    out = ["BEGIN;"]
    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_runs (
        import_run_id TEXT PRIMARY KEY, started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
        commit_sha TEXT, commit_method TEXT, stats JSONB);""")
    out.append(f"""INSERT INTO staging.v3_runs (import_run_id, commit_sha, commit_method)
        VALUES ({esc(run_id)}, {esc(commit)}, {esc(commit_method)});""")

    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_files (
        import_run_id TEXT NOT NULL, file_path TEXT NOT NULL, batch_label TEXT,
        research_date TEXT, record_count INTEGER, corrections_count INTEGER,
        open_questions_count INTEGER, PRIMARY KEY (import_run_id, file_path));""")
    for rel, label, rdate, nr, nc, no in file_meta:
        out.append(f"""INSERT INTO staging.v3_files
            (import_run_id, file_path, batch_label, research_date, record_count, corrections_count, open_questions_count)
            VALUES ({esc(run_id)}, {esc(rel)}, {esc(label)}, {esc(rdate)}, {nr}, {nc}, {no})
            ON CONFLICT DO NOTHING;""")

    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_versions (
        import_run_id TEXT NOT NULL, record_id TEXT NOT NULL, seq INTEGER NOT NULL,
        batch_label TEXT, research_date TEXT, file_path TEXT NOT NULL,
        is_main BOOLEAN NOT NULL DEFAULT false, evidence_level TEXT, raw JSONB NOT NULL,
        PRIMARY KEY (import_run_id, record_id, seq));""")
    for rid in sorted(by_id):
        versions = by_id[rid]
        for seq, (rdate, rel, label, idx, rec) in enumerate(versions):
            out.append(f"""INSERT INTO staging.v3_versions
                (import_run_id, record_id, seq, batch_label, research_date, file_path, is_main, evidence_level, raw)
                VALUES ({esc(run_id)}, {esc(rid)}, {seq}, {esc(label)}, {esc(rdate)}, {esc(rel)},
                        {'true' if seq == len(versions) - 1 else 'false'},
                        {esc(evidence_level(rec))}, {jlit(rec)})
                ON CONFLICT DO NOTHING;""")

    for tbl, rows in (("staging.v3_corrections", corrections),
                      ("staging.v3_open_questions", open_questions)):
        out.append(f"""CREATE TABLE IF NOT EXISTS {tbl} (
            import_run_id TEXT NOT NULL, batch_label TEXT, research_date TEXT,
            file_path TEXT NOT NULL, seq INTEGER NOT NULL, entry JSONB NOT NULL,
            PRIMARY KEY (import_run_id, file_path, seq));""")
        for label, rdate, rel, j, e in rows:
            entry = e if isinstance(e, (dict, list)) else {"text": e}
            out.append(f"""INSERT INTO {tbl} (import_run_id, batch_label, research_date, file_path, seq, entry)
                VALUES ({esc(run_id)}, {esc(label)}, {esc(rdate)}, {esc(rel)}, {j}, {jlit(entry)})
                ON CONFLICT DO NOTHING;""")

    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_license_changes (
        import_run_id TEXT NOT NULL, record_id TEXT NOT NULL, field TEXT NOT NULL,
        from_value TEXT, to_value TEXT, from_batch TEXT, from_date TEXT,
        to_batch TEXT, to_date TEXT,
        PRIMARY KEY (import_run_id, record_id, field, from_batch, to_batch));""")
    for rid, field, fv, tv, fl, fd, tl, td in license_changes:
        out.append(f"""INSERT INTO staging.v3_license_changes
            (import_run_id, record_id, field, from_value, to_value, from_batch, from_date, to_batch, to_date)
            VALUES ({esc(run_id)}, {esc(rid)}, {esc(field)}, {esc(fv)}, {esc(tv)}, {esc(fl)}, {esc(fd)},
                    {esc(tl)}, {esc(td)}) ON CONFLICT DO NOTHING;""")

    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_overlap_diffs (
        import_run_id TEXT NOT NULL, record_id TEXT NOT NULL, field TEXT NOT NULL,
        core_value JSONB, research_value JSONB,
        PRIMARY KEY (import_run_id, record_id, field));""")
    for rid, f, cv, rv in diffs:
        out.append(f"""INSERT INTO staging.v3_overlap_diffs
            (import_run_id, record_id, field, core_value, research_value)
            VALUES ({esc(run_id)}, {esc(rid)}, {esc(f)}, {jlit(cv)}, {jlit(rv)})
            ON CONFLICT DO NOTHING;""")

    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_anomalies (
        import_run_id TEXT NOT NULL, record_id TEXT, field TEXT, raw_value JSONB,
        reason TEXT, batch_label TEXT);""")
    seen_anom = set()
    for a in anomalies:
        key = (a["record_id"], a["field"], json.dumps(a["raw_value"], ensure_ascii=False, sort_keys=True), a["reason"])
        if key in seen_anom:
            continue
        seen_anom.add(key)
        out.append(f"""INSERT INTO staging.v3_anomalies
            (import_run_id, record_id, field, raw_value, reason, batch_label)
            VALUES ({esc(run_id)}, {esc(a['record_id'])}, {esc(a['field'])},
                    {jlit(a['raw_value'])}, {esc(a['reason'])}, {esc(a['batch'])});""")

    out.append("""CREATE TABLE IF NOT EXISTS staging.v3_rereview_flags (
        import_run_id TEXT NOT NULL, record_id TEXT NOT NULL, reason TEXT NOT NULL,
        detail JSONB, PRIMARY KEY (import_run_id, record_id, reason));""")
    flag_rows = 0
    for rid in sorted(flags_by_id):
        fl = flags_by_id[rid]
        if fl["needs_rereview"]:
            for reason in fl["reasons"]:
                out.append(f"""INSERT INTO staging.v3_rereview_flags
                    (import_run_id, record_id, reason, detail)
                    VALUES ({esc(run_id)}, {esc(rid)}, {esc(reason['type'])}, {jlit(reason)})
                    ON CONFLICT DO NOTHING;""")
                flag_rows += 1

    # ---- V3-07：撤權阻擋表（新舊 id 一律 upsert；不改 core 內容欄位） ----
    out.append("""CREATE TABLE IF NOT EXISTS rights.revocation_blocks (
        record_id TEXT PRIMARY KEY,
        active BOOLEAN NOT NULL DEFAULT true,
        reason_types TEXT[] NOT NULL DEFAULT '{}',
        evidence JSONB NOT NULL DEFAULT '[]'::jsonb,
        source_batch TEXT, source_date TEXT,
        first_blocked_run TEXT, last_seen_run TEXT,
        released_by TEXT, released_at TIMESTAMPTZ,
        release_reason TEXT, release_evidence JSONB,
        blocked_at TIMESTAMPTZ NOT NULL DEFAULT now(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT now());""")
    # E03（E02-04）：既有阻擋表可能尚無解除四欄，upsert 清除 released_* 前先補齊
    out.append("""ALTER TABLE rights.revocation_blocks
        ADD COLUMN IF NOT EXISTS released_by TEXT,
        ADD COLUMN IF NOT EXISTS released_at TIMESTAMPTZ,
        ADD COLUMN IF NOT EXISTS release_reason TEXT,
        ADD COLUMN IF NOT EXISTS release_evidence JSONB;""")
    block_rows = 0
    for rid in sorted(flags_by_id):
        fl = flags_by_id[rid]
        if not fl["restriction_hit"]:
            continue
        hits = fl["restriction_hits"]
        rtypes = sorted({h["type"] for h in hits})
        arr = "ARRAY[" + ",".join(esc(t) for t in rtypes) + "]::text[]"
        last_hit = hits[-1]
        out.append(f"""INSERT INTO rights.revocation_blocks
            (record_id, reason_types, evidence, source_batch, source_date,
             first_blocked_run, last_seen_run)
            VALUES ({esc(rid)}, {arr}, {jlit(hits)}, {esc(last_hit['batch'])},
                    {esc(last_hit['date'])}, {esc(run_id)}, {esc(run_id)})
            ON CONFLICT (record_id) DO UPDATE SET
                active = true, reason_types = EXCLUDED.reason_types,
                evidence = EXCLUDED.evidence, source_batch = EXCLUDED.source_batch,
                source_date = EXCLUDED.source_date,
                last_seen_run = EXCLUDED.last_seen_run, updated_at = now(),
                released_by = NULL, released_at = NULL,
                release_reason = NULL, release_evidence = NULL;""")
        block_rows += 1

    for rid in new_ids:
        versions = by_id[rid]
        rdate, rel, label, idx, rec = versions[-1]
        m = merged_by_id[rid]
        raw_full = dict(rec)
        raw_full["_revisions"] = [
            {"batch": lb, "research_date": rd, "file": rp, "is_main": (i == len(versions) - 1),
             "evidence_level": evidence_level(rc), "record": rc}
            for i, (rd, rp, lb, _ix, rc) in enumerate(versions)
        ]
        raw_full["_import_meta"] = {
            "pipeline": "research_full_import_v31", "commit": commit, "commit_method": commit_method,
            "merge_rule": "v3.1: restriction-evidence priority any-hit sync (DEF-02/V3-04, deep scan V3-03); first verified value (DEF-01, repeat-upgrade V3-05, negation-aware V3-06); source granting values recorded as claims only (V3-01/V3-02); revocations enforced via rights.revocation_blocks (V3-07)",
            "main_batch": label, "main_file": rel, "version_count": len(versions),
            "field_sources": sources_by_id[rid],
            "field_provenance": prov_by_id[rid],
            "conflicts": conflicts_by_id[rid],
            "needs_rereview": flags_by_id[rid]["needs_rereview"],
            "rereview_reasons": flags_by_id[rid]["reasons"],
            "source_claims": flags_by_id[rid]["source_claims"],
            "period_normalized": m.get("period"),
            "note": "raw 主體為最新批次原始 JSON；core 欄位為 v3 合併結果；正規化未覆寫原值",
        }
        out.append(f"""INSERT INTO core.records
            (id, category, title, institution, source_url, source_identifier, record_type,
             summary, tribes, dialect, indigenous_term, year, text_license, media_license,
             license_status, publication_status, ai_training_status,
             source_batch, source_commit, source_checked_on, raw)
            VALUES ({esc(rid)}, {esc(m['category'])}, {esc(m['title'])},
                    {esc(m['institution'])}, {esc(m['source_url'])}, {esc(m['source_identifier'])},
                    {esc(m['record_type'])}, {esc(m['summary'])}, {jlit(m['tribes'])},
                    {esc(m['dialect'])}, {esc(m['indigenous_term'])}, {esc(m['year'])},
                    {esc(m['text_license'])}, {esc(m['media_license'])}, {esc(m['license_status'])},
                    {esc(m['publication_status'])}, {esc(m['ai_training_status'])},
                    {esc(label)}, {esc(commit)}, {esc(m['source_checked_on'])}, {jlit(raw_full)})
            ON CONFLICT (id) DO NOTHING;""")
    out.append("COMMIT;")

    with open(args.sql_out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    os.chmod(args.sql_out, 0o644)

    r = subprocess.run(["psql", args.dsn, "-v", "ON_ERROR_STOP=1", "-q", "-f", args.sql_out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("psql -f failed: " + r.stderr.strip()[-2000:])

    prov_counter = Counter()
    for prov in prov_by_id.values():
        for f, p in prov.items():
            prov_counter[f + ":" + p] += 1
    stats = {
        "import_run_id": run_id, "commit": commit, "commit_method": commit_method,
        "files": len(file_meta), "occurrences": len(occ), "unique_ids": len(by_id),
        "corrections_entries": len(corrections), "open_questions_entries": len(open_questions),
        "corrections_anomalies": corr_anomalies,
        "core_ids_before": len(core_ids_before), "new_ids_attempted": len(new_ids),
        "overlap_ids": len(overlap_ids), "overlap_diff_ids": len(diff_ids),
        "overlap_diff_field_counts": dict(per_field.most_common()),
        "merge_conflict_ids": sum(1 for c in conflicts_by_id.values() if c),
        "merge_conflicts_total": sum(len(c) for c in conflicts_by_id.values()),
        "license_change_events": len(license_changes),
        "rereview_flagged_ids": sum(1 for fl in flags_by_id.values() if fl["needs_rereview"]),
        "rereview_flag_rows": flag_rows,
        "revocation_blocks_upserted": block_rows,
        "temporal_anomalies": len(seen_anom),
        "field_provenance_counts": dict(prov_counter.most_common()),
        "source_claims_total": sum(len(fl["source_claims"]) for fl in flags_by_id.values()),
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

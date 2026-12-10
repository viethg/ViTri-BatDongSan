# TP. HCM: sửa một lần hai cờ không đạt precision 0,8 (decision_log điểm 295–296). Không sửa src/lib/regex_extract.py (Đà Nẵng giữ nguyên).
#   co_mat_tien: bỏ lần nhắc "mặt tiền" chỉ bề ngang ("mặt tiền 4m", "mặt tiền rộng 4,2m"), chỉ khoảng cách tới mặt tiền ("ra/cách/sát/gần mặt tiền"),
#                hoặc mặt tiền của hẻm/khu ("mặt tiền hẻm", "mặt tiền khu"). Giữ "mặt phố", "mtkd", "mặt tiền đường"...
#   co_khu_do_thi: bỏ "khu dân cư" chung chung; chỉ giữ "khu đô thị", "kđt", "kdc", "(trong|thuộc|tại|nằm trong) khu dân cư";
#                  bỏ lần nhắc đứng sau "gần/cạnh/sát/kế/đối diện/giáp/cách/ngay" (khu lân cận).
# Chạy: python src/w4/hcm_regex_v2.py → data/interim/hcm_regex_v2.parquet (id, co_mat_tien, co_khu_do_thi)
import re, sys
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import regex_extract as rex

_MT = re.compile(r"mặt tiền|mặt phố|\bmt\b|\bmtkd\b")
_MT_SAU_XAU = re.compile(r"^\s*(?:rộng|ngang|thực tế|nhà)?\s*[:=]?\s*\d|^\s*(?:hẻm|hxh|hxt|kiệt|ngõ|ngách|khu|nội bộ)")
_MT_TRUOC_XAU = re.compile(r"(?:ra|cách|sát|gần|bước|tới|đến|vô|vào|từ)\s*(?:\S+\s+){0,2}$")
_KDT = re.compile(r"khu đô thị|\bkđt\b|\bkdc\b|(?:trong|thuộc|tại|nằm trong)\s+khu dân cư")
_KDT_TRUOC_XAU = re.compile(r"(?:gần|cạnh|sát|kế|đối diện|giáp|cách|ngay|công viên)\s*(?:\S+\s+){0,2}$")

def mat_tien(t):
    for m in _MT.finditer(t):
        if _MT_SAU_XAU.search(t[m.end():m.end() + 25]) or _MT_TRUOC_XAU.search(t[max(0, m.start() - 25):m.start()]): continue
        return 1
    return 0

def khu_do_thi(t):
    return int(any(not _KDT_TRUOC_XAU.search(t[max(0, m.start() - 25):m.start()]) for m in _KDT.finditer(t)))

if __name__ == "__main__":
    for s, v in [("mặt tiền 4,25m thuận lợi", 0), ("vài bước ra mặt tiền", 0), ("cách mặt tiền chỉ 30m", 0), ("mặt tiền hẻm xh", 0), ("bán nhà mặt tiền đường bùi tá hán", 1),
                 ("mtkd nguyễn văn tố", 1), ("nhà mặt phố trần quang khải", 1), ("mặt tiền khu tân định ngang 7m", 0)]:
        assert mat_tien(s) == v, s
    for s, v in [("khu dân cư sầm uất", 0), ("gần công viên kdc nam long", 0), ("nằm trong khu dân cư phú mỹ", 1), ("kdc phú mỹ vạn phát hưng", 1), ("khu đô thị sala", 1)]:
        assert khu_do_thi(s) == v, s
    d = pd.read_parquet("data/processed/df_scope_hcm.parquet", columns=["id", "name", "description"])
    T = [rex.norm_text(a, b) for a, b in zip(d["name"], d["description"])]
    out = pd.DataFrame({"id": d.id, "co_mat_tien": [mat_tien(t) for t in T], "co_khu_do_thi": [khu_do_thi(t) for t in T]})
    out.to_parquet("data/interim/hcm_regex_v2.parquet")
    old = pd.read_parquet("data/interim/hcm_tab_features.parquet")
    print(f"co_mat_tien: bản 1 {old.co_mat_tien.mean():.1%} → bản 2 {out.co_mat_tien.mean():.1%}; co_khu_do_thi: bản 1 {old.co_khu_do_thi.mean():.1%} → bản 2 {out.co_khu_do_thi.mean():.1%}")

# W4 chung cư, mục 5.2 spec: đặc trưng regex và đo độ chính xác (decision_log điểm 246). PHÉP ĐO; chỉ phần CV.
#   python src/w4/cc_regex.py mau   → cache/w4/chung_cu/cc_regex_doc_50.txt (50 tin CV, seed 42; KHÔNG in kết quả regex)
#   python src/w4/cc_regex.py cham  → so với data/labels/w4/cc_nhan_regex_50.csv: precision/recall; cache/w4/chung_cu/cc_regex_doc_cheo_10.txt; results/w4/log_cc_regex.txt
#   python src/w4/cc_regex.py tinh  → data/interim/cc_regex_features.parquet (mọi tin của df_scope_cc; chỉ dùng phần CV cho mô hình)
# Văn bản chấm = tiêu đề + " . " + 1.500 ký tự đầu của mô tả (cùng đoạn văn bản đã đọc tay).
import re, sys, unicodedata
import numpy as np, pandas as pd

CHE_DO = sys.argv[1]
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
S = pd.read_parquet("data/processed/df_scope_cc.parquet")
van_ban = lambda s: (NFC(s["name"]) + " . " + NFC(s.description)[:1500]).lower()

# ---------- regex bản 1 (spec mục 5.2, như cc_chuan_bi.py mục 6) ----------
SO_TANG = re.compile(r"(?:tầng|lầu)\s*(?:số\s*)?(\d{1,2})\b(?!\s*(?:tầng|hầm|nổi|block|tòa|toà|thang))")
RX = {"tang_chu_cao": r"tầng\s*cao", "tang_chu_trung": r"tầng\s*trung", "tang_chu_thap": r"tầng\s*thấp",
      "view_bien": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:trực\s*diện\s*)?biển", "view_song": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:trực\s*diện\s*)?sông",
      "view_tp": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:thành\s*phố|pháo\s*hoa|núi|cầu)",
      "ph_so": r"sổ\s*(?:hồng|đỏ)", "ph_lau_dai": r"lâu\s*dài", "ph_50nam": r"50\s*năm", "ph_hdmb": r"hđmb|hợp\s*đồng\s*mua\s*bán",
      "nt_day_du": r"(?:full|đầy\s*đủ|trọn\s*bộ)\s*nội\s*thất|nội\s*thất\s*(?:đầy\s*đủ|cao\s*cấp)", "nt_co_ban": r"bàn\s*giao\s*thô|nội\s*thất\s*cơ\s*bản",
      "can_goc": r"căn\s*góc", "studio": r"studio", "duplex": r"duplex|penthouse|thông\s*tầng", "condotel": r"condotel|officetel|căn\s*hộ\s*khách\s*sạn",
      "cho_thue": r"đang\s*cho\s*thuê|dòng\s*tiền"}
NHAN = ["tang_so", "tang_nhom"] + [k for k in RX if not k.startswith("tang_chu")]
def dac_trung(t):
    o = {k: int(bool(re.search(p, t))) for k, p in RX.items()}
    so = [int(x) for x in SO_TANG.findall(t) if 1 <= int(x) <= 60]
    o["tang_so"] = so[0] if so else np.nan
    o["tang_nhom"] = ("thap" if so[0] <= 5 else "cao" if so[0] >= 15 else "trung") if so else \
                     ("cao" if o["tang_chu_cao"] else "trung" if o["tang_chu_trung"] else "thap" if o["tang_chu_thap"] else "")
    return o

if CHE_DO == "tinh":
    F = pd.DataFrame([dac_trung(van_ban(r)) for _, r in S.iterrows()])
    F.insert(0, "id", S.id.values)
    F.to_parquet("data/interim/cc_regex_features.parquet")
    print("đã ghi data/interim/cc_regex_features.parquet", F.shape); sys.exit(0)

cv = S[S.tap == "cv"]
mau = cv.iloc[np.sort(np.random.default_rng(42).choice(len(cv), 50, replace=False))]
if CHE_DO == "mau":
    with open("cache/w4/chung_cu/cc_regex_doc_50.txt", "w", encoding="utf-8") as fh:
        print("50 tin phần CV (seed 42). Gán nhãn: tầng của căn (số 1–60, hoặc nhóm thấp/trung/cao); view biển/sông/thành phố; "
              "pháp lý sổ/lâu dài/50 năm/HĐMB; nội thất đầy đủ/cơ bản; căn góc; studio; duplex/penthouse; condotel; đang cho thuê.\n", file=fh)
        for k, (_, r) in enumerate(mau.iterrows(), 1):
            print(f"===== R{k}/50 | {r.id} =====\n{van_ban(r)}\n", file=fh)
    print("đã ghi cache/w4/chung_cu/cc_regex_doc_50.txt"); sys.exit(0)

# ---------- chấm ----------
LOG = open("results/w4/log_cc_regex.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
Lb = pd.read_csv("data/labels/w4/cc_nhan_regex_50.csv", encoding="utf-8-sig").fillna({"tang_nhom": ""})
assert list(Lb.id) == list(mau.id)
P = pd.DataFrame([dac_trung(van_ban(r)) for _, r in mau.iterrows()])
say(f"Regex chung cư bản 1, 50 tin phần CV (seed 42); văn bản = tiêu đề + 1.500 ký tự đầu của mô tả")
say(f"{'đặc trưng':12s} {'nhãn=1':>6s} {'regex=1':>7s} {'TP':>3s} {'precision':>9s} {'recall':>7s}")
kq = []
for k in [x for x in NHAN if x not in ("tang_so", "tang_nhom")]:
    y, p = Lb[k].astype(int).values, P[k].astype(int).values
    tp = int(((y == 1) & (p == 1)).sum())
    pr = tp / p.sum() if p.sum() else np.nan; rc = tp / y.sum() if y.sum() else np.nan
    kq.append(dict(dac_trung=k, nhan_1=int(y.sum()), regex_1=int(p.sum()), TP=tp, precision=pr, recall=rc))
    say(f"{k:12s} {int(y.sum()):>6d} {int(p.sum()):>7d} {tp:>3d} {pr:>9.2f} {rc:>7.2f}")
# tầng: số khớp đúng; nhóm khớp đúng
ys, ps = Lb.tang_so, P.tang_so
co_p = ps.notna(); co_y = ys.notna()
tp_so = int((co_p & co_y & (ys == ps)).sum())
say(f"{'tang_so':12s} {int(co_y.sum()):>6d} {int(co_p.sum()):>7d} {tp_so:>3d} {tp_so / max(co_p.sum(), 1):>9.2f} {tp_so / max(co_y.sum(), 1):>7.2f}")
kq.append(dict(dac_trung="tang_so", nhan_1=int(co_y.sum()), regex_1=int(co_p.sum()), TP=tp_so, precision=tp_so / max(co_p.sum(), 1), recall=tp_so / max(co_y.sum(), 1)))
yn, pn = Lb.tang_nhom.astype(str), P.tang_nhom.astype(str)
tp_n = int(((yn != "") & (pn != "") & (yn == pn)).sum())
say(f"{'tang_nhom':12s} {int((yn != '').sum()):>6d} {int((pn != '').sum()):>7d} {tp_n:>3d} {tp_n / max((pn != '').sum(), 1):>9.2f} {tp_n / max((yn != '').sum(), 1):>7.2f}")
kq.append(dict(dac_trung="tang_nhom", nhan_1=int((yn != "").sum()), regex_1=int((pn != "").sum()), TP=tp_n, precision=tp_n / max((pn != "").sum(), 1),
               recall=tp_n / max((yn != "").sum(), 1)))
K = pd.DataFrame(kq); K.to_csv("results/w4/cc_regex_do_chinh_xac.csv", index=False, encoding="utf-8-sig")
say("precision < 0,8 (sửa regex một lần, rồi bỏ nếu vẫn không đạt): " + (", ".join(K[K.precision < 0.8].dac_trung) or "không có"))
src = open("cache/w4/chung_cu/cc_regex_doc_50.txt", encoding="utf-8").read()
bl = re.findall(r"(===== R(\d+)/50 .*?)(?=\n===== R|\Z)", src, re.S)
with open("cache/w4/chung_cu/cc_regex_doc_cheo_10.txt", "w", encoding="utf-8") as fh:
    print("Đọc chéo regex: 10 tin (seed 43) trong 50, kèm nhãn LLM (N) và kết quả regex (R); chỉ in đặc trưng có N hoặc R khác 0. Ghi lại chỗ nào nhãn sai.\n", file=fh)
    for i in sorted(np.random.default_rng(43).choice(50, 10, replace=False)):
        diff = []
        for k in NHAN:
            n_, r_ = Lb.iloc[i][k], P.iloc[i][k]
            n_ = "" if (isinstance(n_, float) and np.isnan(n_)) or n_ == 0 else n_; r_ = "" if (isinstance(r_, float) and np.isnan(r_)) or r_ == 0 else r_
            if n_ != "" or r_ != "": diff.append(f"{k}: N={n_} R={r_}{'' if str(n_) == str(r_) else '  ← LỆCH'}")
        print(f"{bl[i][0].strip()}\n  >> " + "\n  >> ".join(diff or ["(không có đặc trưng nào)"]) + "\n", file=fh)
say("Đã ghi cache/w4/chung_cu/cc_regex_doc_cheo_10.txt")
LOG.close()

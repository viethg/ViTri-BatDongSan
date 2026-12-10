# Vinhomes V5: regex chung cư (phép đo; nhật ký V5). Chỉ phần CV.
#   python src/vin/vin_regex.py mau   → cache/vin/vin_regex_doc_50.txt (văn bản, KHÔNG in kết quả regex), data/labels/vin/vin_nhan_regex_50.csv (khung trống)
#   python src/vin/vin_regex.py cham  → chấm nhãn mù; results/vin/vin_regex_do_chinh_xac.csv, log_vin_regex.txt; cache/vin/vin_regex_kiem_15.txt (người dùng kiểm)
#   python src/vin/vin_regex.py tinh  → data/interim/vin/vin_regex_features.parquet (đặc trưng đạt)
import re, sys, json, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w4")
CHE_DO = sys.argv[1]
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
van_ban = lambda r: (NFC(r["name"]) + " . " + NFC(r.description)[:1500]).lower()
DAC = ["tang_so", "tang_nhom", "view_bien", "view_song", "view_tp", "view_ho", "ph_so", "ph_lau_dai", "ph_50nam", "ph_hdmb", "nt_day_du", "nt_co_ban",
       "can_goc", "studio", "duplex", "condotel", "cho_thue"]
S = pd.read_parquet("data/processed/df_scope_vin.parquet")
cv = S[S.tap == "cv"].reset_index(drop=True)
mau = cv.iloc[np.sort(np.random.default_rng(42).choice(len(cv), 50, replace=False))]

if CHE_DO == "mau":
    Path("cache/vin").mkdir(parents=True, exist_ok=True)
    with open("cache/vin/vin_regex_doc_50.txt", "w", encoding="utf-8") as fh:
        print("50 tin căn hộ (phần CV, seed 42). Văn bản = tiêu đề + 1.500 ký tự đầu của mô tả. Gán nhãn theo docs/vin/prompt_doc_mu_regex.md.\n", file=fh)
        for k, (_, r) in enumerate(mau.iterrows(), 1):
            print(f"===== T{k}/50 | {r.id} =====\n{van_ban(r)}\n", file=fh)
    f = Path("data/labels/vin/vin_nhan_regex_50.csv")
    assert not f.exists(), "file nhãn đã có: không ghi đè"
    pd.DataFrame({"id": mau.id.values, **{c: "" for c in DAC}, "ghi_chu": ""}).to_csv(f, index=False, encoding="utf-8-sig")
    print("đã ghi cache/vin/vin_regex_doc_50.txt và khung", f); sys.exit(0)

# ---------- regex: nguyên văn src/w4/cc_regex_v2.py (exec đoạn định nghĩa, như hn_che.py) + view_ho (V5) ----------
src = open("src/w4/cc_regex_v2.py", encoding="utf-8").read()
doan = src[src.index("# ---------- bản 1"):src.index("cv = S[S.tap")]
G = {"re": re, "np": np}; exec(doan, G)
RX1, dac_trung_v2 = G["RX1"], G["dac_trung_v2"]
RX_HO = r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:trực\s*diện\s*)?(?:hồ|biển\s*hồ|công\s*viên)"
def dac_trung(t):
    o = {k: int(bool(re.search(p, t))) for k, p in RX1.items()}
    o.update(dac_trung_v2(t)); o["view_ho"] = int(bool(re.search(RX_HO, t)))
    return o

if CHE_DO == "cham":
    LOG = open("results/vin/log_vin_regex.txt", "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    Lb = pd.read_csv("data/labels/vin/vin_nhan_regex_50.csv", encoding="utf-8-sig")
    assert list(Lb.id) == list(mau.id)
    Lb["tang_nhom"] = Lb.tang_nhom.fillna("").astype(str).str.strip()
    P = pd.DataFrame([dac_trung(van_ban(r)) for _, r in mau.iterrows()])
    say("Regex Vinhomes (V9), 50 tin phần CV seed 42; nhãn mù: phiên kiến trúc sư (không xem code). Mã: cc_regex_v2.py nguyên văn + view_ho.")
    say(f"{'đặc trưng':12s} {'nhãn=1':>6s} {'regex=1':>7s} {'TP':>3s} {'precision':>9s} {'recall':>7s} kết luận")
    kq = []
    for k in DAC:
        if k == "tang_so":
            y, p = pd.to_numeric(Lb.tang_so, errors="coerce"), P.tang_so; cy, cp = y.notna(), p.notna(); tp = int((cy & cp & (y == p)).sum()); n1, r1 = int(cy.sum()), int(cp.sum())
        elif k == "tang_nhom":
            y, p = Lb.tang_nhom, P.tang_nhom.astype(str); tp = int(((y != "") & (y == p)).sum()); n1, r1 = int((y != "").sum()), int((p != "").sum())
        else:
            y, p = pd.to_numeric(Lb[k], errors="coerce").fillna(0).astype(int).values, P[k].astype(int).values; tp = int(((y == 1) & (p == 1)).sum()); n1, r1 = int(y.sum()), int(p.sum())
        pr = tp / r1 if r1 else np.nan; rc = tp / n1 if n1 else np.nan
        if not r1 and not n1: kl = "BỎ (không đo được: nhãn và regex đều 0)"
        elif not r1: kl = "BỎ (regex không bắt tin nào)"
        else: kl = "GIỮ" if pr >= 0.8 else "BỎ (precision < 0,8; chưa sửa)"
        kq.append(dict(dac_trung=k, nhan_1=n1, regex_1=r1, TP=tp, precision=pr, recall=rc, ket_luan=kl))
        say(f"{k:12s} {n1:>6d} {r1:>7d} {tp:>3d} {pr:>9.2f} {rc:>7.2f} {kl}")
    K = pd.DataFrame(kq); K.to_csv("results/vin/vin_regex_do_chinh_xac.csv", index=False, encoding="utf-8-sig")
    giu = list(K[K.ket_luan == "GIỮ"].dac_trung)
    json.dump({"giu": giu}, open("results/vin/vin_regex_giu.json", "w", encoding="utf-8"), ensure_ascii=False)
    say("Giữ: " + (", ".join(giu) or "không có") + " | Bỏ: " + ", ".join(K[K.ket_luan != "GIỮ"].dac_trung))
    src_t = open("cache/vin/vin_regex_doc_50.txt", encoding="utf-8").read()
    bl = re.findall(r"(===== T(\d+)/50 .*?)(?=\n===== T|\Z)", src_t, re.S)
    with open("cache/vin/vin_regex_kiem_15.txt", "w", encoding="utf-8") as fh:
        print("Người dùng kiểm 15 tin (default_rng(43).choice(50, 15)) trong 50 tin đọc mù. N = nhãn phiên kiến trúc sư; R = regex. Chỉ in đặc trưng có N hoặc R khác 0.\n"
              "Ghi ý kiến vào data/labels/vin/vin_regex_kiem_15.csv (cột: id, dac_trung, N_dung (1/0), R_dung (1/0), ghi_chu).\n", file=fh)
        for i in sorted(np.random.default_rng(43).choice(50, 15, replace=False)):
            dd = []
            for k in DAC:
                n_, r_ = Lb.iloc[i][k], P.iloc[i][k]
                bl0 = lambda v: v is None or (isinstance(v, float) and np.isnan(v)) or v in (0, "0", "", "nan")
                n_ = "" if bl0(n_) else n_; r_ = "" if bl0(r_) else r_
                if n_ != "" or r_ != "":
                    dd.append(f"{k}: N={n_} R={r_}{'' if str(n_).replace('.0', '') == str(r_).replace('.0', '') else '  ← LỆCH'}")
            print(f"{bl[i][0].strip()}\n  >> " + "\n  >> ".join(dd or ["(không có đặc trưng nào)"]) + "\n", file=fh)
    say("Đã ghi cache/vin/vin_regex_kiem_15.txt (không vào git)"); LOG.close(); sys.exit(0)

if CHE_DO == "tinh":
    giu = json.load(open("results/vin/vin_regex_giu.json", encoding="utf-8"))["giu"]
    F = pd.DataFrame([dac_trung(van_ban(r)) for _, r in S.iterrows()])[giu]
    if "tang_nhom" in F: F["tang_nhom"] = F.tang_nhom.map({"thap": 0, "trung": 1, "cao": 2})
    F.insert(0, "id", S.id.values)
    F.to_parquet("data/interim/vin/vin_regex_features.parquet")
    print("đã ghi data/interim/vin/vin_regex_features.parquet", F.shape, list(F.columns))

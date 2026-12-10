# W4 chung cư: regex bản 2 cho 8 đặc trưng không đạt ở bản 1 (decision_log điểm 257–258). PHÉP ĐO; chỉ phần CV.
# Sửa MỘT lần; chấm trên 50 tin MỚI của phần CV (seed 44, bỏ 50 tin của mẫu bản 1); đặc trưng nào precision < 0,8 thì bỏ, không sửa lần hai.
#   python src/w4/cc_regex_v2.py mau   → cache/w4/chung_cu/cc_regex_doc_50_v2.txt (KHÔNG in kết quả regex)
#   python src/w4/cc_regex_v2.py cham  → so với data/labels/w4/cc_nhan_regex_50_v2.csv; results/w4/cc_regex_v2_do_chinh_xac.csv, log_cc_regex_v2.txt;
#                                        cache/w4/chung_cu/cc_regex_v2_doc_cheo_10.txt
#   python src/w4/cc_regex_v2.py tinh  → data/interim/cc_regex_features.parquet (bộ cuối: đặc trưng đạt ở bản 1 + đặc trưng bản 2 đạt)
# Văn bản = tiêu đề + " . " + 1.500 ký tự đầu của mô tả, chữ thường (như bản 1).
import re, sys, json, unicodedata
import numpy as np, pandas as pd

CHE_DO = sys.argv[1]
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
S = pd.read_parquet("data/processed/df_scope_cc.parquet")
van_ban = lambda s: (NFC(s["name"]) + " . " + NFC(s.description)[:1500]).lower()

# ---------- bản 1: các đặc trưng đã đạt (giữ nguyên chữ) ----------
RX1 = {"view_bien": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:trực\s*diện\s*)?biển", "view_song": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:trực\s*diện\s*)?sông",
       "view_tp": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:thành\s*phố|pháo\s*hoa|núi|cầu)", "ph_so": r"sổ\s*(?:hồng|đỏ)", "ph_lau_dai": r"lâu\s*dài",
       "nt_co_ban": r"bàn\s*giao\s*thô|nội\s*thất\s*cơ\s*bản", "can_goc": r"căn\s*góc", "condotel": r"condotel|officetel|căn\s*hộ\s*khách\s*sạn"}

# ---------- bản 2: 8 đặc trưng sửa một lần ----------
LOAI_CAN = r"(?:studio|\d\s*\+?\s*(?:pn|br)|\d\s*phòng\s*ngủ|penthouse|duplex|dual\s*key|thông\s*tầng|shophouse|sky\s*villa|garden\s*villa)"
def trong_danh_sach(t, a, b):
    """Đoạn quanh [a, b) có loại căn khác ngay trước/sau (≤ 15 ký tự, cách bằng dấu phẩy, gạch, 'và', '/'): đang liệt kê loại căn của dự án."""
    truoc, sau = t[max(0, a - 18):a], t[b:b + 18]
    return bool(re.search(LOAI_CAN + r"\s*(?:,|/|-|–|và|\+|đến|)\s*$", truoc) or re.search(r"^\s*(?:,|/|-|–|và|\+|đến)\s*" + LOAI_CAN, sau))
def co_khop(t, pat, loai_tru):
    return any(not loai_tru(t, m.start(), m.end()) for m in re.finditer(pat, t))
NN = r"(?:người|kh|khách(?:\s*hàng)?|cá\s*nhân)\s*(?:quốc\s*tịch\s*)?nước\s*ngoài"
R2 = {
    "ph_50nam": lambda t: co_khop(t, r"50\s*năm", lambda t, a, b: bool(re.search(NN, t[max(0, a - 45):b + 45]))),
    "ph_hdmb": lambda t: co_khop(t, r"hđmb|hợp\s*đồng\s*mua\s*bán", lambda t, a, b: bool(
        re.search(r"(?:giá\s*trị|vay|%|ký|kí|thanh\s*toán|đóng|thể\s*hiện|trong)\s*(?:\S+\s*){0,2}$", t[max(0, a - 22):a]) or re.search(r"^\s*[:\-]?\s*\d", t[b:b + 6]))),
    "nt_day_du": lambda t: co_khop(t, r"(?:full|đầy\s*đủ|trọn\s*bộ)\s*nội\s*thất|nội\s*thất\s*(?:đầy\s*đủ|cao\s*cấp)",
                                   lambda t, a, b: bool(re.search(r"liền\s*tường|dính\s*tường", t[max(0, a - 20):b + 25]) or re.search(r"(?:tặng|gói)\s*(?:\S+\s*){0,2}$", t[max(0, a - 15):a]))),
    "studio": lambda t: co_khop(t, r"studio", trong_danh_sach),
    "duplex": lambda t: co_khop(t, r"duplex|penthouse|thông\s*tầng", trong_danh_sach),
    "cho_thue": lambda t: bool(re.search(r"đang\s*(?:cho\s*thuê|có\s*(?:khách|hợp\s*đồng)\s*thuê)|sẵn\s*(?:hợp\s*đồng\s*thuê|khách\s*thuê|hđ\s*thuê)|đang\s*thuê\s*\d|hợp\s*đồng\s*thuê\s*\d", t)),
}
# tầng của căn: "tầng 12", "tầng: 12a", "lầu 5"; mã căn kiểu "c4-16-09", "b - 27 - 12", "a.10.09"; loại: tầng của tòa nhà, dải tầng, tiến độ thi công
TANG = re.compile(r"(?:tầng|lầu)\s*(?:số\s*)?[:\-]?\s*(\d{1,2})a?\b")
MA_CAN = re.compile(r"(?<![\w])[a-z]{1,2}\d?\s*[-.]\s*(\d{1,2})a?\s*[-.]\s*\d{2}a?(?![\w])")
def tang_so(t):
    for m in TANG.finditer(t):
        a, b = m.start(), m.end(); n = int(m.group(1))
        if not 1 <= n <= 60: continue
        if re.match(r"\s*(?:tầng|hầm|nổi|block|tòa|toà|thang|/\s*\d|[-–,]\s*\d|đến|tới)", t[b:b + 12]): continue
        if re.search(r"(?:thi\s*công|xây(?:\s*dựng)?|bê\s*tông|đổ|cất\s*nóc|hoàn\s*thiện)\s*(?:\S+\s*){0,3}$", t[max(0, a - 30):a]): continue
        if re.search(r"(?:từ|các|gồm|cao)\s*$", t[max(0, a - 8):a]): continue
        return n
    for m in MA_CAN.finditer(t):
        n = int(m.group(1))
        if 1 <= n <= 60: return n
    return np.nan
def tang_nhom(t, so):
    if so == so: return "thap" if so <= 5 else "cao" if so >= 15 else "trung"
    if re.search(r"tầng\s*trệt", t): return "thap"
    for nhom, pat in [("cao", r"tầng\s*cao"), ("trung", r"tầng\s*trung"), ("thap", r"tầng\s*thấp")]:
        for m in re.finditer(pat, t):
            if re.search(r"(?:nhiều|các|suất|quỹ|giỏ\s*hàng|từ|những|còn)\s*(?:\S+\s*){0,3}$", t[max(0, m.start() - 25):m.start()]): continue
            return nhom
    return ""
DAC8 = ["ph_50nam", "ph_hdmb", "nt_day_du", "studio", "duplex", "cho_thue", "tang_so", "tang_nhom"]
def dac_trung_v2(t):
    o = {k: int(f(t)) for k, f in R2.items()}
    o["tang_so"] = tang_so(t); o["tang_nhom"] = tang_nhom(t, o["tang_so"])
    return o

cv = S[S.tap == "cv"]
cu = set(cv.iloc[np.sort(np.random.default_rng(42).choice(len(cv), 50, replace=False))].id)
cv2 = cv[~cv.id.isin(cu)]
mau = cv2.iloc[np.sort(np.random.default_rng(44).choice(len(cv2), 50, replace=False))]

if CHE_DO == "mau":
    with open("cache/w4/chung_cu/cc_regex_doc_50_v2.txt", "w", encoding="utf-8") as fh:
        print("50 tin MỚI phần CV (seed 44; không trùng mẫu bản 1). Gán nhãn 8 đặc trưng: tầng của căn (số 1–60) và nhóm (thấp ≤ 5 / trung / cao ≥ 15); "
              "pháp lý 50 năm; HĐMB (là tình trạng pháp lý); nội thất đầy đủ; studio; duplex/penthouse/thông tầng (căn đang bán); đang cho thuê.\n", file=fh)
        for k, (_, r) in enumerate(mau.iterrows(), 1):
            print(f"===== V{k}/50 | {r.id} =====\n{van_ban(r)}\n", file=fh)
    print("đã ghi cache/w4/chung_cu/cc_regex_doc_50_v2.txt"); sys.exit(0)

if CHE_DO == "cham":
    LOG = open("results/w4/log_cc_regex_v2.txt", "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    Lb = pd.read_csv("data/labels/w4/cc_nhan_regex_50_v2.csv", encoding="utf-8-sig").fillna({"tang_nhom": ""})
    assert list(Lb.id) == list(mau.id)
    P = pd.DataFrame([dac_trung_v2(van_ban(r)) for _, r in mau.iterrows()])
    say("Regex bản 2, 50 tin MỚI phần CV (seed 44); văn bản = tiêu đề + 1.500 ký tự đầu của mô tả")
    say(f"{'đặc trưng':12s} {'nhãn=1':>6s} {'regex=1':>7s} {'TP':>3s} {'precision':>9s} {'recall':>7s} kết luận")
    kq = []
    for k in DAC8:
        if k == "tang_so":
            y, p = Lb.tang_so, P.tang_so; cy, cp = y.notna(), p.notna(); tp = int((cy & cp & (y == p)).sum()); n1, r1 = int(cy.sum()), int(cp.sum())
        elif k == "tang_nhom":
            y, p = Lb.tang_nhom.astype(str), P.tang_nhom.astype(str); tp = int(((y != "") & (y == p)).sum()); n1, r1 = int((y != "").sum()), int((p != "").sum())
        else:
            y, p = Lb[k].astype(int).values, P[k].astype(int).values; tp = int(((y == 1) & (p == 1)).sum()); n1, r1 = int(y.sum()), int(p.sum())
        pr = tp / r1 if r1 else np.nan; rc = tp / n1 if n1 else np.nan
        kl = "GIỮ" if (r1 and pr >= 0.8) else ("BỎ (regex không bắt tin nào)" if not r1 else "BỎ")
        kq.append(dict(dac_trung=k, nhan_1=n1, regex_1=r1, TP=tp, precision=pr, recall=rc, ket_luan=kl))
        say(f"{k:12s} {n1:>6d} {r1:>7d} {tp:>3d} {pr:>9.2f} {rc:>7.2f} {kl}")
    K = pd.DataFrame(kq); K.to_csv("results/w4/cc_regex_v2_do_chinh_xac.csv", index=False, encoding="utf-8-sig")
    json.dump({"giu_v2": list(K[K.ket_luan == "GIỮ"].dac_trung)}, open("results/w4/cc_regex_v2_giu.json", "w", encoding="utf-8"), ensure_ascii=False)
    say("Giữ (bản 2): " + (", ".join(K[K.ket_luan == "GIỮ"].dac_trung) or "không có") + " | Bỏ: " + (", ".join(K[K.ket_luan != "GIỮ"].dac_trung) or "không có"))
    src = open("cache/w4/chung_cu/cc_regex_doc_50_v2.txt", encoding="utf-8").read()
    bl = re.findall(r"(===== V(\d+)/50 .*?)(?=\n===== V|\Z)", src, re.S)
    with open("cache/w4/chung_cu/cc_regex_v2_doc_cheo_10.txt", "w", encoding="utf-8") as fh:
        print("Đọc chéo regex bản 2: 10 tin (seed 45) trong 50, kèm nhãn LLM (N) và regex (R); chỉ in đặc trưng có N hoặc R khác 0.\n", file=fh)
        for i in sorted(np.random.default_rng(45).choice(50, 10, replace=False)):
            dd = []
            for k in DAC8:
                n_, r_ = Lb.iloc[i][k], P.iloc[i][k]
                n_ = "" if (isinstance(n_, float) and np.isnan(n_)) or n_ == 0 else n_; r_ = "" if (isinstance(r_, float) and np.isnan(r_)) or r_ == 0 else r_
                if n_ != "" or r_ != "": dd.append(f"{k}: N={n_} R={r_}{'' if str(n_) == str(r_) else '  ← LỆCH'}")
            print(f"{bl[i][0].strip()}\n  >> " + "\n  >> ".join(dd or ["(không có đặc trưng nào)"]) + "\n", file=fh)
    say("Đã ghi cache/w4/chung_cu/cc_regex_v2_doc_cheo_10.txt"); LOG.close(); sys.exit(0)

if CHE_DO == "tinh":
    giu = json.load(open("results/w4/cc_regex_v2_giu.json", encoding="utf-8"))["giu_v2"]
    rows = []
    for _, r in S.iterrows():
        t = van_ban(r); o = {k: int(bool(re.search(p, t))) for k, p in RX1.items()}
        v2 = dac_trung_v2(t); o.update({k: v2[k] for k in giu})
        rows.append(o)
    F = pd.DataFrame(rows)
    if "tang_nhom" in F: F["tang_nhom"] = F.tang_nhom.map({"thap": 0, "trung": 1, "cao": 2})   # thứ bậc; trống → NaN
    F.insert(0, "id", S.id.values)
    F.to_parquet("data/interim/cc_regex_features.parquet")
    print("đã ghi data/interim/cc_regex_features.parquet", F.shape, list(F.columns))

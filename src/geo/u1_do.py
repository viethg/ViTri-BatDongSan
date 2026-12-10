# geo_u U1: pipeline vị trí cấp căn (E+) giúp nhiều nhất ở đâu so với vị trí cấp đơn vị (U). PHÉP ĐO, KHÔNG học mô hình.
# Khai báo: decision_log.md điểm 481; giao việc docs/giao_viec/20261207_geo_u.md. Phân tích sau, chỉ mô tả.
#
# Dữ liệu (chỉ đọc):
#   CV       : data/interim/geo_q/q1_oof.parquet  (38.480 tin phần phát triển; dự đoán ngoài fold, fold seed 42; họ cơ bản B)
#   Kiểm tra : data/interim/geo_q/q3_du_doan.parquet (tập kiểm tra cuối mới, ĐÃ chấm) — chỉ xem chiều, không Holm, không chọn gì theo nó
#   Chia nhóm: q_scope (Area, Property Type, hcm_cu, Price để quy ra tiền), q1_osm_E (tọa độ từng căn: n_poi_500m, kc_trung_tam_m)
#   KHÔNG đọc Description, 4 cột người đăng; KHÔNG in dữ liệu từng tin.
#
# Các lựa chọn chốt TRƯỚC khi chạy (chỗ spec chưa nói rõ; ghi lại trong báo cáo):
#   a. Δ = MdAPE(B,E+) − MdAPE(B,U), điểm %; âm = E+ tốt hơn. E++ không có dự đoán theo tin ở fold seed 42 → CV chỉ làm E+ − U;
#      trên tập kiểm tra có cột (B,E++) → chỉ báo thêm MdAPE của E++.
#   b. Điểm cắt tercile (phân vị 33,33 và 66,67) tính trên phần phát triển, áp NGUYÊN cho tập kiểm tra. Nhóm 1: x ≤ q33; nhóm 2: q33 < x ≤ q67; nhóm 3: x > q67.
#      Tercile tính gộp 18 vùng (không tính riêng từng vùng).
#   c. Cách 4, 5 dùng đặc trưng theo tọa độ TỪNG CĂN (q1_osm_E), không phải tọa độ đơn vị.
#   d. Cách 6: giá dự đoán của U = exp((B,U)), triệu đồng/m² (đúng biến mục tiêu của mô hình), không dùng giá thật.
#   e. Cách 8: ở kịch bản đơn vị chưa thấy, đơn vị của tin cần đoán không có tin nào trong phần học của fold →
#      lấy "số tin của đơn vị" = số tin của đơn vị trong chính tập đang xét (CV: phần phát triển; kiểm tra: tập kiểm tra, vì đơn vị hai tập không trùng).
#   f. Bootstrap 1.000 lần theo đơn vị, seed 42, trọng số đa thức trên TOÀN BỘ đơn vị của tập (như q_mo_hinh.Boot); chỉ số từng nhóm tính
#      trong cùng một lần lấy mẫu → KTC của chênh giữa hai nhóm giữ được tương quan (một đơn vị có thể có tin ở cả hai nhóm).
#   g. Chênh giữa các nhóm = Δ của nhóm giảm sai số NHIỀU nhất − Δ của nhóm giảm ÍT nhất (theo ước lượng điểm ở CV); p hai phía bootstrap.
#      Holm bước xuống trên 8 cách chia: xếp theo p (p = 0 tính là 2/1000; hòa thì xếp theo |chênh|/độ lệch chuẩn bootstrap), bước i dùng mức 0,05/(8 − i);
#      "đạt" = KTC ở mức Holm không chứa 0 và mọi bước trước đều đạt. Tập kiểm tra: cùng cặp nhóm như CV, chỉ ghi cùng/ngược chiều.
#   h. Δ tiền/căn = Δ MdAPE / 100 × giá trung vị của nhóm (triệu đồng).
import sys, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from q_lib import Log, GOC_DL

log = Log("results/geo/u_log.txt")
t0 = time.time()
log(f"===== geo_u U1 {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
B_LAN, SEED, A, B_ = 1000, 42, "(B,E+)", "(B,U)"

# ---------------- nạp ----------------
S = pd.read_parquet(GOC_DL + "q_scope.parquet", columns=["listing_id", "Price", "Area", "Property Type", "hcm_cu", "unit", "tap"]).set_index("listing_id")
O = pd.read_parquet(GOC_DL + "q1_osm_E.parquet", columns=["listing_id", "n_poi_500m", "kc_trung_tam_m"]).set_index("listing_id")
assert S.index.is_unique and O.index.is_unique


def nap(f, tap, cot):
    D = pd.read_parquet(GOC_DL + f, columns=["listing_id", "unit", "y"] + cot)
    assert D.listing_id.is_unique and (S.loc[D.listing_id, "tap"] == tap).all() and (S.loc[D.listing_id, "unit"].values == D.unit.values).all()
    for c in ["Price", "Area", "Property Type", "hcm_cu"]:
        D[c] = S.loc[D.listing_id, c].values
    for c in O.columns:
        D[c] = O.loc[D.listing_id, c].values
    assert np.abs(np.log(D.Price / D.Area) - D.y).max() < 1e-9
    assert not D[cot + ["Area", "n_poi_500m", "kc_trung_tam_m"]].isna().any().any()
    D["gia_U"] = np.exp(D[B_])                                   # triệu đồng/m², giá DỰ ĐOÁN của U
    D["so_tin_dv"] = D.unit.map(D.unit.value_counts()).values
    return D


CV = nap("q1_oof.parquet", "phat_trien", [B_, A])
KT = nap("q3_du_doan.parquet", "kiem_tra", [B_, A, "(B,E++)"])
log(f"CV: {len(CV):,} tin, {CV.unit.nunique():,} đơn vị. Kiểm tra: {len(KT):,} tin, {KT.unit.nunique():,} đơn vị. Đơn vị trùng giữa hai tập: {len(set(CV.unit) & set(KT.unit))}")

# ---------------- 8 cách chia (điểm cắt tính trên CV) ----------------
so = lambda v, k=1: f"{v:,.{k}f}".replace(",", "X").replace(".", ",").replace("X", ".")
CAT = {c: np.percentile(CV[c].values, [100 / 3, 200 / 3]) for c in ["kc_trung_tam_m", "n_poi_500m", "gia_U", "Area"]}
for c, q in CAT.items():
    log(f"Điểm cắt tercile {c} (trên CV): {q[0]:.4g}; {q[1]:.4g}")


def ba(x, q):
    return np.where(x <= q[0], 0, np.where(x <= q[1], 1, 2))


q = CAT
p0, p1 = int(q["n_poi_500m"][0]), int(q["n_poi_500m"][1])
CACH = [
    ("1. Loại bất động sản", lambda D: (D["Property Type"] != "Đất").astype(int).values, ["Đất", "Nhà riêng"]),
    ("2. Vùng", lambda D: (~D.hcm_cu.values).astype(int), ["TP. HCM cũ", "Ngoài TP. HCM cũ"]),
    ("3. Loại đơn vị", lambda D: D.unit.str.contains("|~phuong|", regex=False).astype(int).values, ["Đơn vị cấp đường", "Đơn vị = cả phường"]),
    ("4. Khoảng cách tới trung tâm vùng", lambda D: ba(D.kc_trung_tam_m.values, q["kc_trung_tam_m"]),
     [f"Gần (≤ {so(q['kc_trung_tam_m'][0] / 1000)} km)", f"Vừa ({so(q['kc_trung_tam_m'][0] / 1000)}–{so(q['kc_trung_tam_m'][1] / 1000)} km)",
      f"Xa (> {so(q['kc_trung_tam_m'][1] / 1000)} km)"]),
    ("5. Số điểm tiện ích trong 500 m quanh căn", lambda D: ba(D.n_poi_500m.values, q["n_poi_500m"]),
     [f"Ít (≤ {p0} điểm)" if p0 > 0 else "Không có điểm nào", f"Vừa ({p0 + 1}–{p1} điểm)", f"Nhiều (> {p1} điểm)"]),
    ("6. Phân khúc giá (giá dự đoán khi chỉ biết đơn vị)", lambda D: ba(D.gia_U.values, q["gia_U"]),
     [f"Thấp (≤ {so(q['gia_U'][0])} triệu/m²)", f"Vừa ({so(q['gia_U'][0])}–{so(q['gia_U'][1])} triệu/m²)", f"Cao (> {so(q['gia_U'][1])} triệu/m²)"]),
    ("7. Diện tích", lambda D: ba(D.Area.values, q["Area"]),
     [f"Nhỏ (≤ {so(q['Area'][0], 0)} m²)", f"Vừa ({so(q['Area'][0], 0)}–{so(q['Area'][1], 0)} m²)", f"Lớn (> {so(q['Area'][1], 0)} m²)"]),
    ("8. Số tin của đơn vị", lambda D: np.where(D.so_tin_dv.values <= 2, 0, np.where(D.so_tin_dv.values <= 9, 1, 2)), ["1–2 tin", "3–9 tin", "≥ 10 tin"]),
]


# ---------------- bootstrap theo đơn vị (toàn tập), chỉ số theo nhóm ----------------
class BootNhom:
    def __init__(s, D):
        s.cl, uni = pd.factorize(D.unit.values); K = len(uni)
        s.Wt = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=B_LAN).astype(np.float32)
        s.ape = {c: np.abs(np.exp(D[c].values - D.y.values) - 1) for c in D.columns if c.startswith("(")}

    def diem(s, c, m):
        a = s.ape[c][m]
        return np.median(a) * 100, (a <= .10).mean() * 100

    def lap(s, c, m):
        """B × 2 (MdAPE, PPE10) của mô hình c trên các tin thuộc mặt nạ m."""
        idx = np.flatnonzero(m); a = s.ape[c][idx]; o = np.argsort(a, kind="stable"); a = a[o]; cl = s.cl[idx][o]
        out = []
        for i in range(0, B_LAN, 100):
            W = s.Wt[i:i + 100][:, cl].astype(np.float64); cs = np.cumsum(W, 1); N = cs[:, -1]
            assert (N > 0).all()
            out.append(np.c_[a[(cs >= N[:, None] / 2).argmax(1)] * 100, (W @ (a <= .10)) / N * 100])
        return np.vstack(out)


kc = lambda dd, a=.05: (np.percentile(dd, 100 * a / 2), np.percentile(dd, 100 * (1 - a / 2)))


def do_tap(D, ten_tap):
    bt = BootNhom(D); rows = []; LAP = {}
    ds = [("0. Gộp", np.zeros(len(D), int), ["Tất cả"])] + [(t, f(D), nh) for t, f, nh in CACH]
    for ten, g, nhan in ds:
        for j, nh in enumerate(nhan):
            m = g == j
            if not m.any():                                         # nhóm rỗng (tập kiểm tra không có TP. HCM cũ) → không kiểm được
                LAP[(ten, j)] = np.full(B_LAN, np.nan)
                rows.append(dict(tap=ten_tap, cach_chia=ten, thu_tu=j, nhom=nh, n=0, n_don_vi=0)); continue
            (mu, pu), (me, pe) = bt.diem(B_, m), bt.diem(A, m)
            dd = bt.lap(A, m) - bt.lap(B_, m); LAP[(ten, j)] = dd[:, 0]
            lo, hi = kc(dd[:, 0]); plo, phi = kc(dd[:, 1]); gia = float(np.median(D.Price.values[m]))
            r = dict(tap=ten_tap, cach_chia=ten, thu_tu=j, nhom=nh, n=int(m.sum()), n_don_vi=int(D.unit[m].nunique()), gia_trung_vi_trieu=gia,
                     MdAPE_U=mu, MdAPE_Ep=me, MdAPE_Epp=bt.diem("(B,E++)", m)[0] if "(B,E++)" in bt.ape else np.nan,
                     dMdAPE=me - mu, dMdAPE_lo=lo, dMdAPE_hi=hi, PPE10_U=pu, PPE10_Ep=pe, dPPE10=pe - pu, dPPE10_lo=plo, dPPE10_hi=phi,
                     tien_trieu_moi_can=(me - mu) / 100 * gia, tien_lo=lo / 100 * gia, tien_hi=hi / 100 * gia)
            rows.append(r)
    return pd.DataFrame(rows), LAP


Rc, Lc = do_tap(CV, "CV"); log(f"CV xong {time.time() - t0:.0f} s")
Rk, Lk = do_tap(KT, "kiểm tra"); log(f"Kiểm tra xong {time.time() - t0:.0f} s")
R = pd.concat([Rc, Rk], ignore_index=True)
R.to_csv("results/geo/u_bang.csv", index=False, encoding="utf-8-sig")

# ---------------- chênh giữa các nhóm + Holm (CV); chiều trên tập kiểm tra ----------------
ch = []
for ten, _, nhan in CACH:
    c = Rc[Rc.cach_chia == ten].set_index("thu_tu"); k = Rk[Rk.cach_chia == ten].set_index("thu_tu")
    a, b = int(c.dMdAPE.idxmin()), int(c.dMdAPE.idxmax())           # a: giảm sai số nhiều nhất; b: ít nhất
    dd = Lc[(ten, a)] - Lc[(ten, b)]; est = c.dMdAPE[a] - c.dMdAPE[b]; lo, hi = kc(dd)
    p = min(1.0, 2 * min((dd >= 0).mean(), (dd <= 0).mean()))
    co_kt = bool((k.n > 0).all()); kk = k[k.n > 0]
    dk = Lk[(ten, a)] - Lk[(ten, b)]; ek = k.dMdAPE[a] - k.dMdAPE[b]; klo, khi = kc(dk) if co_kt else (np.nan, np.nan)
    ch.append(dict(cach_chia=ten, nhom_giam_nhieu=nhan[a], nhom_giam_it=nhan[b], d_nhieu=c.dMdAPE[a], d_it=c.dMdAPE[b], chenh=est, chenh_lo=lo, chenh_hi=hi,
                   p=p, z=abs(est) / dd.std(), _dd=dd,
                   thu_tu_CV=" < ".join(nhan[i] for i in c.dMdAPE.sort_values().index), thu_tu_KT=" < ".join(nhan[i] for i in kk.dMdAPE.sort_values().index),
                   kt_d_nhieu=k.dMdAPE[a], kt_d_it=k.dMdAPE[b], kt_chenh=ek, kt_chenh_lo=klo, kt_chenh_hi=khi,
                   cung_chieu=("cùng" if np.sign(ek) == np.sign(est) else "ngược") if co_kt else "không kiểm được",
                   cung_thu_tu=("cùng" if list(c.dMdAPE.sort_values().index) == list(k.dMdAPE.sort_values().index) else "khác") if co_kt else "không kiểm được"))
C = pd.DataFrame(ch)
C["p_tinh"] = C.p.clip(lower=2 / B_LAN)
C = C.sort_values(["p_tinh", "z"], ascending=[True, False]).reset_index(drop=True)
m = len(C); con = True; padj = 0.0
for i in range(m):
    a = 0.05 / (m - i); lo, hi = kc(C.loc[i, "_dd"], a)
    padj = max(padj, min(1.0, (m - i) * C.loc[i, "p_tinh"]))
    dat = con and not (lo <= 0 <= hi); con = dat
    C.loc[i, ["buoc_holm", "muc_holm", "chenh_lo_holm", "chenh_hi_holm", "p_holm", "dat_holm"]] = [i + 1, a, lo, hi, padj, dat]
C = C.drop(columns=["_dd", "p_tinh"]).sort_values("cach_chia").reset_index(drop=True)
C.to_csv("results/geo/u_chenh.csv", index=False, encoding="utf-8-sig")

pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 60)
cot = ["cach_chia", "nhom", "n", "n_don_vi", "MdAPE_U", "MdAPE_Ep", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "PPE10_U", "PPE10_Ep", "dPPE10", "gia_trung_vi_trieu", "tien_trieu_moi_can"]
log("CV:\n" + Rc[cot].round(2).to_string(index=False))
log("Kiểm tra (mô tả):\n" + Rk[cot + ["MdAPE_Epp"]].round(2).to_string(index=False))
log("Chênh giữa các nhóm (CV, Holm) và chiều trên tập kiểm tra:\n" + C[["cach_chia", "nhom_giam_nhieu", "nhom_giam_it", "chenh", "chenh_lo", "chenh_hi", "p", "buoc_holm",
    "chenh_lo_holm", "chenh_hi_holm", "p_holm", "dat_holm", "kt_chenh", "kt_chenh_lo", "kt_chenh_hi", "cung_chieu", "cung_thu_tu"]].round(3).to_string(index=False))
log("Thứ tự nhóm (Δ từ âm nhất):\n" + C[["cach_chia", "thu_tu_CV", "thu_tu_KT"]].to_string(index=False))
C["dat_holm"] = C.dat_holm.astype(bool)
log(f"Số cách chia đạt Holm ở CV: {int(C.dat_holm.sum())}/8; trong đó cùng chiều trên tập kiểm tra: {int((C.dat_holm & (C.cung_chieu == 'cùng')).sum())}; "
    f"không kiểm được trên tập kiểm tra: {int((C.cung_chieu == 'không kiểm được').sum())}")
log(f"U1 xong {time.time() - t0:.0f} s")

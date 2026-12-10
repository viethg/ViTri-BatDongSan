# Phiên đêm 07/12, việc V1: kiểm độc lập geo_r. Code viết lại, KHÔNG gọi q_mo_hinh / r_lib.
# Chỉ phần phát triển: lọc q_scope theo cột tap == "phat_trien" ngay khi đọc (pyarrow filters). Không đọc data/lockbox/, không đọc q3_du_doan.
# (a) R1 bản (b): hiệu ứng cố định đơn vị giải bằng LSQR thưa với biến giả đơn vị (đường tính khác geo_r: geo_r khử trung bình + statsmodels);
#     sai số chuẩn gom cụm tự viết (CR1). Thêm 3 phép nhạy: không chặn 1–99%, chỉ tin có đơn vị cấp đường, C4 theo độ lệch chuẩn trong đơn vị.
# (b) R2: phần mức giảm còn lại ở R = 50 m (E+, gộp) từ OOF của geo_r; bootstrap riêng (seed 7).
# (c) R3: E++ − E+ ở fold seed 44 từ q9_oof_s44; bootstrap riêng (seed 7).
# Chạy: python src/geo/dem_kiem_r.py → in số tổng hợp (không in dữ liệu từng tin), ghi bảng ra đường dẫn DEM_OUT (thư mục tạm)
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy.sparse.linalg import lsqr

G = "data/interim/geo_q/"
b = pd.read_parquet(G + "q_scope.parquet", filters=[("tap", "==", "phat_trien")],
                    columns=["listing_id", "Price", "Area", "Property Type", "Width", "Length", "Bedrooms", "Floors", "Direction",
                             "unit", "hcm_cu", "tap", "ten_khong_hem"])
assert len(b) == 38480 and (b.tap == "phat_trien").all()
print("Phần phát triển:", len(b), "tin,", b.unit.nunique(), "đơn vị")
y = np.log(b.Price / b.Area).values


def dt(f, cols):
    o = pd.read_parquet(G + f, columns=["listing_id"] + cols).set_index("listing_id")
    return o.loc[b.listing_id.values].reset_index(drop=True)


A = dt("q2_A.parquet", ["A1__di_khong_hem_m"]); V = dt("q1_vimo_E.parquet", ["gan_hem", "kc_duong_lon_m"])
E = dt("q2_E.parquet", [f"E{i}__{t}" for i, t in [(5, "kenh_rach_trong_100m"), (2, "cong_nghiep_trong_300m"), (3, "nghia_trang_trong_300m"),
                                                   (4, "cao_toc_trunk_trong_100m"), (6, "song_ho_trong_200m"), (7, "cong_vien_xanh_trong_300m"),
                                                   (8, "chua_nha_tho_trong_100m")]])
C = dt("q2_C.parquet", ["C1__closeness_500m", "C4__mat_do_giao_lo_300m"])
X = pd.DataFrame({"A1": A.iloc[:, 0] / 100, "gan_hem": V.gan_hem.astype(float), "kc_duong_lon": V.kc_duong_lon_m / 100})
for c in E.columns:
    X[c.split("__")[0]] = E[c].astype(float)
sd = {}
for k, c in [("C1", "C1__closeness_500m"), ("C4", "C4__mat_do_giao_lo_300m")]:
    v = C[c].astype(float); sd[k] = v.std(ddof=0); X[k] = (v - v.mean()) / sd[k]
ok = np.isfinite(X.values).all(1)
print("Loại vì thiếu biến vị trí:", int((~ok).sum()))


def kiem_soat(chan=True):
    K = pd.DataFrame({"ln_area": np.log(b.Area.values), "la_dat": (b["Property Type"] == "Đất").astype(float).values})
    if chan == "bac":   # biến kiểm soát linh hoạt: mỗi biến số thành 10 bậc (thập phân vị) + bậc "thiếu"
        P = [pd.get_dummies(pd.qcut(np.log(b.Area.values), 10, labels=False, duplicates="drop"), prefix="dt", drop_first=True, dtype=float)]
        for c in ["Width", "Length", "Bedrooms", "Floors"]:
            v = b[c].astype(float)
            q = pd.qcut(v, 10, labels=False, duplicates="drop").astype("float").fillna(-1)
            P.append(pd.get_dummies(q, prefix=c, drop_first=True, dtype=float))
        K = pd.concat([K[["la_dat"]]] + P, axis=1)
        return pd.concat([K, pd.get_dummies(b.Direction.fillna("thiếu"), prefix="h", drop_first=True, dtype=float)], axis=1)
    for c in ["Width", "Length", "Bedrooms", "Floors"]:
        v = b[c].astype(float).values; thieu = np.isnan(v)
        v = np.where(thieu, np.nanmedian(v), v)
        if chan:
            lo, hi = np.nanpercentile(b[c].astype(float).values, [1, 99]); v = np.clip(v, lo, hi)
        K[c] = v; K[c + "_thieu"] = thieu.astype(float)
    return pd.concat([K, pd.get_dummies(b.Direction.fillna("thiếu"), prefix="h", drop_first=True, dtype=float)], axis=1)


def fe(m, chan=True, bien=None):
    """OLS hiệu ứng cố định đơn vị bằng LSQR thưa (biến giả đơn vị), đơn vị ≥ 2 tin. SE gom cụm CR1 trên dữ liệu khử trung bình."""
    bien = bien or list(X.columns)
    u = b.unit.values[m]; vc = pd.Series(u).value_counts(); k2 = pd.Series(u).map(vc).values >= 2
    Xm = pd.concat([X.loc[m, bien].reset_index(drop=True), kiem_soat(chan)[m].reset_index(drop=True)], axis=1)[k2]
    yy = y[m][k2]; uu = u[k2]
    keep = [c for c in Xm.columns if Xm[c].groupby(uu).transform(lambda s: s.max() - s.min()).max() > 1e-12]
    Xm = Xm[keep]
    cl, uni = pd.factorize(uu); n, p, g = len(yy), Xm.shape[1], len(uni)
    D = sp.csr_matrix((np.ones(n), (np.arange(n), cl)), shape=(n, g))
    M = sp.hstack([sp.csr_matrix(Xm.values), D]).tocsr()
    sol = lsqr(M, yy, atol=1e-12, btol=1e-12, iter_lim=20000)[0]
    beta = sol[:p]
    # SE gom cụm: khử trung bình theo đơn vị (định lý FWL), bánh mì kẹp
    Z = Xm.values - pd.DataFrame(Xm.values).groupby(cl).transform("mean").values
    e = (yy - M @ sol)
    Q = np.linalg.inv(Z.T @ Z)
    S = np.zeros((p, p))
    gs = pd.DataFrame(Z * e[:, None]).groupby(cl).sum().values
    S = gs.T @ gs
    adj = g / (g - 1) * (n - 1) / (n - p)
    se = np.sqrt(np.diag(Q @ S @ Q) * adj)
    out = pd.DataFrame({"bien": keep, "beta": beta, "se": se})
    out = out[out.bien.isin(bien)].copy()
    out["pct"] = (np.exp(out.beta) - 1) * 100
    out["lo"] = (np.exp(out.beta - 1.96 * out.se) - 1) * 100; out["hi"] = (np.exp(out.beta + 1.96 * out.se) - 1) * 100
    out["n_tin"] = n; out["n_dv"] = g
    return out


rows = []
for ten, m in [("Gộp", ok), ("TP. HCM cũ", ok & b.hcm_cu.values), ("Ngoài TP. HCM cũ", ok & ~b.hcm_cu.values)]:
    o = fe(m); o["phep"] = "R1b"; o["pham_vi"] = ten; rows.append(o)
o = fe(ok, chan=False); o["phep"] = "R1b_khong_chan"; o["pham_vi"] = "Gộp"; rows.append(o)
o = fe(ok, chan="bac"); o["phep"] = "R1b_kiem_soat_bac"; o["pham_vi"] = "Gộp"; rows.append(o)
duong = ~b.unit.str.contains("|~phuong|", regex=False).values
print(f"Tin có đơn vị cấp đường (không phải mức phường): {duong.mean():.1%}")
o = fe(ok & duong); o["phep"] = "R1b_chi_don_vi_duong"; o["pham_vi"] = "Gộp"; rows.append(o)
R = pd.concat(rows, ignore_index=True)

# C4 tính theo độ lệch chuẩn TRONG đơn vị
k2 = b.unit.map(b.unit.value_counts()).values >= 2
c4 = C["C4__mat_do_giao_lo_300m"].astype(float).values
sd_trong = np.sqrt(np.nanmean((c4 - pd.Series(c4).groupby(b.unit.values).transform("mean").values)[ok & k2] ** 2))
bC4 = R[(R.phep == "R1b") & (R.pham_vi == "Gộp") & (R.bien == "C4")].beta.iloc[0]
print(f"C4: độ lệch chuẩn toàn bộ {sd['C4']:.2f} giao lộ; trong đơn vị (căn bậc hai trung bình bình phương lệch) {sd_trong:.2f}; "
      f"+1 độ lệch chuẩn trong đơn vị ≈ {(np.exp(bC4 * sd_trong / sd['C4']) - 1) * 100:+.1f}%")
c1 = C["C1__closeness_500m"].astype(float).values
print(f"C1 closeness: trung vị {np.nanmedian(c1):.2f}, p99 {np.nanpercentile(c1, 99):.2f}, độ lệch chuẩn {sd['C1']:.2f}")

# so với file của geo_r
g = pd.read_csv("results/geo/r1_anh_huong.csv", encoding="utf-8-sig")
g = g[g.ban == "b"][["pham_vi", "bien", "pct", "pct_lo", "pct_hi", "n_tin"]]
S = R[R.phep == "R1b"].merge(g, on=["pham_vi", "bien"], suffixes=("", "_r"))
S["lech_pct"] = S.pct - S.pct_r
pd.set_option("display.width", 220)
print("\n(a) R1 bản (b), tự tính vs geo_r (gộp):")
print(S[S.pham_vi == "Gộp"][["bien", "pct", "lo", "hi", "pct_r", "pct_lo", "pct_hi", "lech_pct", "n_tin", "n_tin_r"]].round(2).to_string(index=False))
print("Lệch tuyệt đối lớn nhất (mọi phạm vi, điểm %):", round(S.lech_pct.abs().max(), 4))
for ph in ["R1b_khong_chan", "R1b_kiem_soat_bac", "R1b_chi_don_vi_duong"]:
    print(f"\nNhạy {ph}:"); print(R[R.phep == ph][["bien", "pct", "lo", "hi", "n_tin", "n_dv"]].round(2).to_string(index=False))


# ---------- (b) R2 ở 50 m ----------
def mdape(yy, p):
    return np.median(np.abs(np.exp(p - yy) - 1)) * 100


q1 = pd.read_parquet(G + "q1_oof.parquet", columns=["listing_id", "unit", "y", "(B,U)", "(B,E+)"])
assert len(q1) == 38480
r0 = pd.read_parquet("results/geo/r2_oof/R0.parquet"); r50 = pd.read_parquet("results/geo/r2_oof/R50.parquet")
P = q1.merge(r0, on="listing_id", suffixes=("", "_R0")).merge(r50, on="listing_id", suffixes=("", "_R50"))
assert len(P) == 38480
print(f"\n(b) R0 (B,E+) khớp q1_oof: lệch dự đoán lớn nhất {np.abs(P['(B,E+)'] - P['(B,E+)_R0']).max():.2e}")
yy = P.y.values
mU, m0, m50 = mdape(yy, P["(B,U)"].values), mdape(yy, P["(B,E+)_R0"].values), mdape(yy, P["(B,E+)_R50"].values)
cl = (mU - m50) / (mU - m0) * 100
rng = np.random.default_rng(7); cf, uni = pd.factorize(P.unit.values); bs = []
idx_by = pd.Series(np.arange(len(P))).groupby(cf).apply(np.array).values
for _ in range(300):
    ii = np.concatenate(idx_by[rng.integers(0, len(uni), len(uni))])
    a, c0, c5 = (mdape(yy[ii], P[k].values[ii]) for k in ["(B,U)", "(B,E+)_R0", "(B,E+)_R50"])
    bs.append((a - c5) / (a - c0) * 100)
print(f"R2 E+ gộp: U {mU:.3f}, R0 {m0:.3f}, R50 {m50:.3f} → còn lại {cl:.1f}% [bootstrap riêng 300 lần: {np.percentile(bs, 2.5):.1f}; {np.percentile(bs, 97.5):.1f}]")
r2 = pd.read_csv("results/geo/r2_nhieu.csv", encoding="utf-8-sig")
print("geo_r:", r2[(r2.pham_vi == "Gộp") & (r2.muc == "(B,E+)") & (r2.R_m == 50)][["MdAPE_U", "MdAPE", "con_lai_pct", "con_lai_lo", "con_lai_hi"]].round(2).to_string(index=False))

# ---------- (c) R3 ----------
Q = pd.read_parquet(G + "q9_oof_s44.parquet")
assert len(Q) == 38480 and Q.listing_id.isin(b.listing_id).all()
yy = Q.y.values; d = mdape(yy, Q["(B,E++)"].values) - mdape(yy, Q["(B,E+)"].values)
cf, uni = pd.factorize(Q.unit.values); idx_by = pd.Series(np.arange(len(Q))).groupby(cf).apply(np.array).values
rng = np.random.default_rng(7); bs = []
for _ in range(300):
    ii = np.concatenate(idx_by[rng.integers(0, len(uni), len(uni))])
    bs.append(mdape(yy[ii], Q["(B,E++)"].values[ii]) - mdape(yy[ii], Q["(B,E+)"].values[ii]))
print(f"\n(c) R3 seed 44 E++ − E+ gộp: {d:.3f} điểm % [bootstrap riêng 300 lần: {np.percentile(bs, 2.5):.2f}; {np.percentile(bs, 97.5):.2f}]")
r3 = pd.read_csv("results/geo/r3_on_dinh.csv", encoding="utf-8-sig")
print("geo_r:", r3[(r3.pham_vi == "Gộp") & (r3.phep == "(B,E++) − (B,E+)")][["dMdAPE", "dMdAPE_lo", "dMdAPE_hi"]].round(3).to_string(index=False))
import os; R.to_csv(os.environ.get("DEM_OUT", "dem_kiem_r.csv"), index=False, encoding="utf-8-sig")
print("\nĐã ghi bảng R1 tự tính (DEM_OUT)")

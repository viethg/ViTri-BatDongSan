# Phiên đêm 07/12, việc V1c: kiểm độc lập geo_t. Không đọc data/lockbox/ và q3_du_doan.
# (a) CV: Δ MdAPE nhóm D và cả gói so với E++ từ OOF geo_t (data/interim/geo_t/t2_oof/*.npy). Chỉ số tin của từng fold lấy từ
#     file dự đoán geo_s (cùng M.chia, cùng phần phát triển) → đồng thời kiểm nền E++ của hai tab trùng nhau.
# (b) T9: MdAPE U, E++, E+++ và hiệu, từ file dự đoán do geo_t ghi (data/interim/geo_t/t9_du_doan.parquet, có cột y).
# Bootstrap riêng 300 lần theo đơn vị (seed 7). Chạy: python src/geo/dem_kiem_t.py
import numpy as np, pandas as pd
b = pd.read_parquet("data/interim/geo_q/q_scope.parquet", filters=[("tap", "==", "phat_trien")], columns=["Price", "Area", "unit", "tap", "hcm_cu"])
assert len(b) == 38480 and (b.tap == "phat_trien").all()
y = np.log(b.Price / b.Area).values; n = len(y)
md = lambda yy, p: np.median(np.abs(np.exp(p - yy) - 1)) * 100

def boot(yy, pa, pb, unit, B=300):
    cf, uni = pd.factorize(unit); ix = pd.Series(np.arange(len(yy))).groupby(cf).apply(np.array).values
    r = np.random.default_rng(7); bs = []
    for _ in range(B):
        i = np.concatenate(ix[r.integers(0, len(uni), len(uni))]); bs.append(md(yy[i], pa[i]) - md(yy[i], pb[i]))
    return md(yy, pa) - md(yy, pb), np.percentile(bs, 2.5), np.percentile(bs, 97.5)

TB = pd.read_csv("results/geo/t_bang.csv", encoding="utf-8-sig")
print("cột t_bang:", list(TB.columns)[:12])
for seed in (42, 43):
    P = {}; nen_s = np.full(n, np.nan)
    for f in range(5):
        z = np.load(f"data/interim/geo_s/du_doan/nen_s{seed}_f{f}.npz"); te = z["te"]; nen_s[te] = z["p"]
        for g in ("nen", "D", "GOI"):
            P.setdefault(g, np.full(n, np.nan))[te] = np.load(f"data/interim/geo_t/t2_oof/{g}_s{seed}_f{f}.npy")
    assert not any(np.isnan(v).any() for v in P.values())
    print(f"seed {seed}: nền E++ geo_t {md(y, P['nen']):.3f}%; lệch dự đoán lớn nhất so với nền geo_s {np.abs(P['nen'] - nen_s).max():.2e}")
    for g in ("D", "GOI"):
        d, lo, hi = boot(y, P[g], P["nen"], b.unit.values)
        print(f"  {g} − E++: {d:+.3f} [{lo:+.2f}; {hi:+.2f}]")
        if seed == 42 and g == "D":
            for ten, m in [("TP. HCM cũ", b.hcm_cu.values), ("ngoài", ~b.hcm_cu.values)]:
                d2 = md(y[m], P[g][m]) - md(y[m], P["nen"][m]); print(f"    {ten}: {d2:+.3f}")

T = pd.read_parquet("data/interim/geo_t/t9_du_doan.parquet")
print(f"\nT9: {len(T)} tin, {T.unit.nunique()} đơn vị, {T.vung.nunique()} vùng")
yy = T.y.values
for k in ("U", "E++", "E+++"):
    print(f"  MdAPE {k}: {md(yy, T[k].values):.3f}%")
for a, c in [("E+++", "E++"), ("E+++", "U"), ("E++", "U")]:
    d, lo, hi = boot(yy, T[a].values, T[c].values, T.unit.values)
    print(f"  {a} − {c}: {d:+.3f} [{lo:+.2f}; {hi:+.2f}]")

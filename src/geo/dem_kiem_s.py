# Phiên đêm 07/12, việc V1b: kiểm độc lập geo_s. Tính lại Δ MdAPE so với E++ từ file dự đoán ngoài fold do geo_s ghi
# (data/interim/geo_s/du_doan/*.npz), y tự tính từ q_scope lọc tap == "phat_trien" (cùng thứ tự với M.nap). Không đọc tập kiểm tra.
# Bootstrap riêng 300 lần theo đơn vị (seed 7). Chạy: python src/geo/dem_kiem_s.py
import numpy as np, pandas as pd
D = "data/interim/geo_s/du_doan/"
b = pd.read_parquet("data/interim/geo_q/q_scope.parquet", filters=[("tap", "==", "phat_trien")], columns=["Price", "Area", "unit", "tap"])
assert len(b) == 38480 and (b.tap == "phat_trien").all()
y = np.log(b.Price / b.Area).values; n = len(y)
md = lambda yy, p: np.median(np.abs(np.exp(p - yy) - 1)) * 100

def gom(kt, seed, khoa="p"):
    p = np.full(n, np.nan); seen = np.zeros(n, int)
    for f in range(5):
        z = np.load(f"{D}{kt}_s{seed}_f{f}.npz", allow_pickle=True)
        te = z["te"]; p[te] = z[khoa]; seen[te] += 1
    assert (seen == 1).all(), "fold không phủ đúng một lần"
    return p

cf, uni = pd.factorize(b.unit.values); ix = pd.Series(np.arange(n)).groupby(cf).apply(np.array).values
def hieu(pa, pb):
    d = md(y, pa) - md(y, pb); r = np.random.default_rng(7); bs = []
    for _ in range(300):
        i = np.concatenate(ix[r.integers(0, len(uni), len(uni))]); bs.append(md(y[i], pa[i]) - md(y[i], pb[i]))
    return d, np.percentile(bs, 2.5), np.percentile(bs, 97.5)

S = pd.read_csv("results/geo/s_bang.csv", encoding="utf-8-sig")
for seed in (42, 43):
    nen = gom("nen", seed)
    print(f"seed {seed}: MdAPE E++ {md(y, nen):.3f}")
    for ten, pa, ma in [("S1 attention K=20", gom("S1", seed, "p_K20"), "S1"), ("S1 bản 1/khoảng cách K=20", gom("S1", seed, "idw_K20"), None),
                        ("S1 phép giả (giá xáo)", gom("S1", seed, "gia_K20"), None), ("S3", gom("S3", seed), "S3"), ("S2", gom("S2", seed), "S2")]:
        if np.isnan(pa).any():
            print(f"  {ten}: có NaN ({np.isnan(pa).sum()}), bỏ"); continue
        d, lo, hi = hieu(pa, nen)
        g = S[(S.ky_thuat == ma) & (S.seed == f"s{seed}")] if ma else None
        gs = f" | geo_s {g.dMdAPE.iloc[0]:+.3f} [{g.dMdAPE_lo.iloc[0]:+.2f}; {g.dMdAPE_hi.iloc[0]:+.2f}]" if g is not None and len(g) else ""
        print(f"  {ten}: Δ MdAPE {d:+.3f} [{lo:+.2f}; {hi:+.2f}]{gs}")

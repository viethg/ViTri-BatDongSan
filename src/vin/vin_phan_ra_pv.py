# Vinhomes V4: tách phương sai ln(giá/m²) lồng nhau: đại đô thị → phân khu → trong phân khu (phép mô tả; chỉ phần CV). Nhật ký V4.
# Chạy: python src/vin/vin_phan_ra_pv.py → results/vin/vin_phan_ra_pv.csv, results/vin/log_vin_phan_ra_pv.txt
import numpy as np, pandas as pd
SEED = 42
LOG = open("results/vin/log_vin_phan_ra_pv.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
S = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["id", "tap", "tinh", "dai_do_thi", "phan_khu", "ro_pk", "y"])
S = S[S.tap == "cv"].reset_index(drop=True)

def tach(y, d, p, w=None):
    """w: trọng số tin (bootstrap). Trả % (thô: dt, pk, trong; đã trừ: dt, pk, trong)."""
    w = np.ones(len(y)) if w is None else w
    m = w > 0; y, d, p, w = y[m], d[m], p[m], w[m]
    N = w.sum(); ybar = (w * y).sum() / N
    df = pd.DataFrame({"y": y, "d": d, "p": p, "w": w}); df["wy"] = df.w * df.y
    gd = df.groupby("d")[["w", "wy"]].sum(); md = gd.wy / gd.w
    gp = df.groupby("p").agg(w=("w", "sum"), wy=("wy", "sum"), d=("d", "first")); mp = gp.wy / gp.w
    sst = (w * (y - ybar) ** 2).sum()
    ss_d = (gd.w * (md - ybar) ** 2).sum()
    ss_p = (gp.w * (mp - md.reindex(gp.d).values) ** 2).sum()
    ss_w = (w * (y - mp.reindex(p).values) ** 2).sum()
    assert np.isclose(ss_d + ss_p + ss_w, sst)
    D, P = len(gd), len(gp); s2 = ss_w / (N - P)
    c_d, c_p = ss_d - (D - 1) * s2, ss_p - (P - D) * s2; c_w = sst - c_d - c_p
    return 100 * np.array([ss_d, ss_p, ss_w, c_d, c_p, c_w]) / sst, D, P, sst / N

rows = []
TAP = [("(A) mọi tin phần CV", S), ("(B) tin rõ phân khu", S[S.ro_pk == 1])]
TAP += [(f"(A) {t}", S[S.tinh == t]) for t in ["Hà Nội", "Hồ Chí Minh", "Hưng Yên"]]
TAP += [(f"(B) {t}", S[(S.ro_pk == 1) & (S.tinh == t)]) for t in ["Hà Nội", "Hồ Chí Minh"]]
for ten, M in TAP:
    y, d, p = M.y.values, M.dai_do_thi.values, M.phan_khu.values
    v, D, P, var = tach(y, d, p)
    cd = pd.factorize(d)[0]; K = cd.max() + 1
    Wd = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
    B = np.array([tach(y, d, p, Wd[b][cd])[0] for b in range(1000)])
    lo, hi = np.percentile(B, 2.5, axis=0), np.percentile(B, 97.5, axis=0)
    rows.append(dict(tap=ten, n=len(M), so_dai_do_thi=D, so_phan_khu=P, phuong_sai_y=var,
                     **{f"{k}": v[i] for i, k in enumerate(["tho_dt", "tho_pk", "tho_trong", "dt", "pk", "trong"])},
                     **{f"{k}_lo": lo[i] for i, k in enumerate(["tho_dt", "tho_pk", "tho_trong", "dt", "pk", "trong"])},
                     **{f"{k}_hi": hi[i] for i, k in enumerate(["tho_dt", "tho_pk", "tho_trong", "dt", "pk", "trong"])}))
    r = rows[-1]
    say(f"{ten}: n {len(M):,}, {D} đại đô thị, {P} phân khu, phương sai y {var:.4f} | đã trừ: giữa đại đô thị {r['dt']:.1f}% [{r['dt_lo']:.1f}; {r['dt_hi']:.1f}], "
        f"giữa phân khu trong đại đô thị {r['pk']:.1f}% [{r['pk_lo']:.1f}; {r['pk_hi']:.1f}], trong phân khu {r['trong']:.1f}% [{r['trong_lo']:.1f}; {r['trong_hi']:.1f}] | "
        f"thô: {r['tho_dt']:.1f} / {r['tho_pk']:.1f} / {r['tho_trong']:.1f}%")
pd.DataFrame(rows).to_csv("results/vin/vin_phan_ra_pv.csv", index=False, encoding="utf-8-sig")
r = rows[0]
dung = lambda x, a, b: "TRONG khoảng" if a <= x <= b else "NGOÀI khoảng"
say(f"\nSo ước đoán (tập A, bản đã trừ): giữa đại đô thị {r['dt']:.1f}% vs 35–55% → {dung(r['dt'], 35, 55)}; giữa phân khu {r['pk']:.1f}% vs 10–25% → {dung(r['pk'], 10, 25)}; "
    f"trong phân khu {r['trong']:.1f}% vs 30–50% → {dung(r['trong'], 30, 50)}")
LOG.close()

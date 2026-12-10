# Phiên ba (NK7 phần b): độ ổn định của K6 qua 5 tổ hợp seed và kiểm giải thích 1 bằng (B,U_nhiễu). CHỈ in hiệu R², không in R² từng mô hình.
# Chạy: python src/kaggle/kg8_on_dinh.py → results/kaggle/kg8_on_dinh.csv
import sys, time
sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb, psutil
from sklearn.model_selection import GroupKFold
from kg_lib import load_scope
from kg_osm import chuan_bi
from eval_lib import _shrink
from p1_model_lib import PARAMS_V4
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
t0 = time.time()
d = load_scope()
v = pd.read_parquet("data/interim/kaggle/kg3_vi_tri.parquet")
assert (v.listing_id.values == d.listing_id.values).all()
d["unit"], d["tap"] = v.unit.values, v.tap.values
osm_bo = chuan_bi()
E = d[["X", "Y"]].values
U = d.groupby("unit")[["X", "Y"]].transform("mean").values
r_u = pd.Series(np.hypot(*(E - U).T)).groupby(d.unit.values).transform("median").values      # độ tản thực của đơn vị
print(f"Độ tản R_u (trung vị khoảng cách tới tâm đơn vị), theo tin: trung vị {np.median(r_u):.0f} m, p75 {np.percentile(r_u, 75):.0f} m; R_u = 0: {(r_u == 0).mean():.1%} tin")
def xao(s):
    rng = np.random.default_rng(s); ex = E.copy()
    for u, idx in sorted(d.groupby("unit").indices.items()):
        ex[idx] = ex[idx[rng.permutation(len(idx))]]
    return ex
def nhieu(s):
    rng = np.random.default_rng(s)
    rr = r_u * np.sqrt(rng.random(len(E))); th = rng.random(len(E)) * 2 * np.pi
    return U + np.c_[rr * np.cos(th), rr * np.sin(th)]

# kiểm đường ống: OSM tính lại ở U và EX (seed 42) phải trùng kg5
OU = osm_bo(U, d.listing_id.values)
for k, F in [("U", OU), ("EX", osm_bo(xao(42), d.listing_id.values))]:
    ref = pd.read_parquet(f"data/interim/kaggle/kg5_osm_{k}.parquet")
    assert np.allclose(F.drop(columns="listing_id").values, ref.drop(columns="listing_id").values, equal_nan=True), k
print(f"Kiểm: OSM tính lại ở U và EX (seed 42) trùng kg5 ({time.time() - t0:.0f} s)")

cv = (d.tap == "cv").values
b = d[cv].reset_index(drop=True); unit = b.unit.values; ph = b.phuong.values
y = np.log(b.Price / b.Area).values
X0 = pd.DataFrame({"ln_area": np.log(b.Area), "la_dat": (b["Property Type"] == "Đất").astype(int), "Width": b.Width, "Length": b.Length,
                   "Bedrooms": b.Bedrooms, "Floors": b.Floors, "Direction": b.Direction.fillna("thiếu").astype("category"),
                   "Position": b.Position.fillna("thiếu").astype("category"), "Alley Width": b["Alley Width"],
                   "Road Type": b["Road Type"].fillna("thiếu").astype("category")})
BASE = {"B": ["ln_area", "la_dat", "Width", "Length", "Bedrooms", "Floors", "Direction"]}
BASE["B+D"] = BASE["B"] + ["Position", "Alley Width", "Road Type"]
loc = lambda F: F[cv].reset_index(drop=True).drop(columns="listing_id")
LU = loc(OU)
cl, uni = pd.factorize(unit); K = len(uni)
Wr = np.random.default_rng(42).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, cl]
N = Wr.sum(1); SST = Wr @ y ** 2 - (Wr @ y) ** 2 / N
r2 = lambda p: 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()
r2b = lambda p: 1 - Wr @ ((y - p) ** 2) / SST

rows = []
for s in [42, 43, 44, 45, 46]:
    LOC = {"U": LU, "E_xáo": loc(osm_bo(xao(s), d.listing_id.values)), "U_nhiễu": loc(osm_bo(nhieu(s), d.listing_id.values))}
    folds = list(GroupKFold(5, shuffle=True, random_state=s).split(np.arange(len(b)), groups=unit))
    te_ph = []
    for tr, te in folds:
        fit = lambda i: (y[i].mean(), _shrink(y[i] - y[i].mean(), ph[i]))
        app = lambda m, i: m[0] + pd.Series(ph[i]).map(m[1]).fillna(0).values
        etr = np.empty(len(tr))
        for a, c in GroupKFold(5, shuffle=True, random_state=s).split(tr, groups=unit[tr]):
            etr[c] = app(fit(tr[a]), tr[c])
        te_ph.append((etr, app(fit(tr), te)))
    P = {}
    for fam, lev in [("B", "U"), ("B", "E_xáo"), ("B+D", "U"), ("B+D", "E_xáo"), ("B", "U_nhiễu")]:
        Xf = pd.concat([X0[BASE[fam]], LOC[lev]], axis=1)
        p = np.full(len(b), np.nan)
        for (tr, te), (etr, ete) in zip(folds, te_ph):
            m = lgb.LGBMRegressor(**{**PARAMS_V4, "random_state": s}).fit(Xf.iloc[tr].assign(te_phuong=etr), y[tr])
            p[te] = m.predict(Xf.iloc[te].assign(te_phuong=ete))
        P[f"({fam},{lev})"] = p
    for ten, a, c in [("K6 họ B", "(B,E_xáo)", "(B,U)"), ("K6 họ B+D", "(B+D,E_xáo)", "(B+D,U)"),
                      ("U_nhiễu − U", "(B,U_nhiễu)", "(B,U)"), ("E_xáo − U_nhiễu", "(B,E_xáo)", "(B,U_nhiễu)")]:
        dd = r2b(P[a]) - r2b(P[c])
        rows.append(dict(seed=s, phep=ten, so_sanh=f"{a} − {c}", dR2=r2(P[a]) - r2(P[c]), lo=np.percentile(dd, 2.5), hi=np.percentile(dd, 97.5)))
    print(f"seed {s} xong ({time.time() - t0:.0f} s)", flush=True)

T = pd.DataFrame(rows)
T.to_csv("results/kaggle/kg8_on_dinh.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 200)
print("\nHiệu R² theo seed (KTC 95% bootstrap theo đơn vị):")
print(T.pivot(index="seed", columns="phep", values="dR2").round(4).to_string())
print(T.round(4).to_string(index=False))
k6 = T[T.phep == "K6 họ B"].set_index("seed").dR2
assert abs(k6[42] - 0.0107) < 0.00005, f"seed 42 không khớp NK6: {k6[42]:.5f}"
print(f"\nKiểm: K6 họ B ở seed 42 = {k6[42]:+.4f}, khớp NK6 (+0,0107).")
npos = int((k6 > 0).sum()); gap = T[T.phep == "E_xáo − U_nhiễu"].dR2.mean()
print(f"K6 họ B dương ở {npos}/5 seed; trung bình 5 seed: K6 họ B {k6.mean():+.4f}, K6 họ B+D {T[T.phep == 'K6 họ B+D'].dR2.mean():+.4f}, "
      f"U_nhiễu − U {T[T.phep == 'U_nhiễu − U'].dR2.mean():+.4f}, E_xáo − U_nhiễu {gap:+.4f}")
if npos <= 3:
    print("LUẬT NK7: K6 đổi dấu ở ≥ 2 seed → THIẾT KẾ KHÔNG ĐỦ ỔN ĐỊNH TRÊN MẪU NÀY. DỪNG.")
elif abs(gap) <= 0.005:
    print("LUẬT NK7: K6 dương ở ≥ 4/5 seed và |E_xáo − U_nhiễu| ≤ 0,005 → GIẢI THÍCH 1 ĐƯỢC CHẤP NHẬN. Làm (a).")
else:
    print("LUẬT NK7: K6 dương ở ≥ 4/5 seed nhưng |E_xáo − U_nhiễu| > 0,005 → giải thích 1 KHÔNG được chấp nhận. DỪNG và báo.")
print(f"Tổng thời gian {time.time() - t0:.0f} s")

# Phiên ba (NK6 mục H, NK7, NK8): MỞ TẬP KHÓA MỘT LẦN. Học trên toàn phần CV, chấm (B,U), (B,E), (B,E+), (B+D,U), (B+D,E+),
# (B,E_xáo) [NK7], (B+D,E), (B+D,E_xáo) [NK8] trên tập khóa. E_xáo: xáo seed 42 của kg5.
# Mức giá phường: tin học nhận giá trị ngoài fold trong (GroupKFold 5 theo đơn vị), tin khóa nhận giá trị từ toàn phần CV.
# Chạy: python src/kaggle/kg7_tap_khoa.py → results/kaggle/kg7_tap_khoa.csv
import sys, time, hashlib
sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb, psutil
from sklearn.model_selection import GroupKFold
from kg_lib import load_scope
from eval_lib import _shrink
from p1_model_lib import PARAMS_V4
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
SEED = 42
assert hashlib.md5(open("results/kaggle/kg_tap_khoa.csv", "rb").read()).hexdigest() == "2d4a0c0b038642cbd107f2fbd5df7201"
d = load_scope()
v = pd.read_parquet("data/interim/kaggle/kg3_vi_tri.parquet")
assert (v.listing_id.values == d.listing_id.values).all()
for c in ["unit", "tap", "gan_hem", "kc_khong_hem_m", "kc_duong_lon_m", "cap_khong_hem"]:
    d[c] = v[c].values
y = np.log(d.Price / d.Area).values
X = pd.DataFrame({"ln_area": np.log(d.Area), "la_dat": (d["Property Type"] == "Đất").astype(int), "Width": d.Width, "Length": d.Length,
                  "Bedrooms": d.Bedrooms, "Floors": d.Floors, "Direction": d.Direction.fillna("thiếu").astype("category"),
                  "Position": d.Position.fillna("thiếu").astype("category"), "Alley Width": d["Alley Width"],
                  "Road Type": d["Road Type"].fillna("thiếu").astype("category")})
VIMO = ["gan_hem", "kc_khong_hem_m", "kc_duong_lon_m", "cap_khong_hem"]
for c in VIMO:
    X[c] = d[c].values
for k in ["U", "E", "EX"]:
    o = pd.read_parquet(f"data/interim/kaggle/kg5_osm_{k}.parquet"); assert (o.listing_id.values == d.listing_id.values).all()
    OSMC = [c for c in o.columns if c != "listing_id"]
    for c in OSMC:
        X[f"{k}__{c}"] = o[c].values
BASE = {"B": ["ln_area", "la_dat", "Width", "Length", "Bedrooms", "Floors", "Direction"]}
BASE["B+D"] = BASE["B"] + ["Position", "Alley Width", "Road Type"]
LEV = {"U": [f"U__{c}" for c in OSMC], "E": [f"E__{c}" for c in OSMC], "E+": [f"E__{c}" for c in OSMC] + VIMO, "E_xáo": [f"EX__{c}" for c in OSMC]}
tr = np.flatnonzero(d.tap.values == "cv"); te = np.flatnonzero(d.tap.values == "khoa")
print(f"Học: {len(tr):,} tin CV; chấm: {len(te):,} tin khóa, {d.unit[te].nunique()} đơn vị")
ph, unit = d.phuong.values, d.unit.values
fit = lambda i: (y[i].mean(), _shrink(y[i] - y[i].mean(), ph[i]))
app = lambda m, i: m[0] + pd.Series(ph[i]).map(m[1]).fillna(0).values
etr = np.empty(len(tr))
for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=unit[tr]):
    etr[c] = app(fit(tr[a]), tr[c])
ete = app(fit(tr), te)
pred = {}
for fam, lev in [("B", "U"), ("B", "E"), ("B", "E+"), ("B+D", "U"), ("B+D", "E+"), ("B", "E_xáo"), ("B+D", "E"), ("B+D", "E_xáo")]:
    cols = BASE[fam] + LEV[lev]
    m = lgb.LGBMRegressor(**PARAMS_V4).fit(X.iloc[tr][cols].assign(te_phuong=etr), y[tr])
    pred[f"({fam},{lev})"] = m.predict(X.iloc[te][cols].assign(te_phuong=ete))
def danh_gia(mask, nhan):
    yt = y[te][mask]
    def chi_so(p):
        ape = np.abs(np.exp(p - yt) - 1)
        return dict(R2=1 - ((yt - p) ** 2).sum() / ((yt - yt.mean()) ** 2).sum(), MdAPE=np.median(ape) * 100, PPE10=(ape <= .1).mean() * 100, PPE20=(ape <= .2).mean() * 100)
    cl, uni = pd.factorize(unit[te][mask]); K = len(uni)
    Wr = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, cl]
    def boot(p):
        ape = np.abs(np.exp(p - yt) - 1); N = Wr.sum(1); my = Wr @ yt / N
        o = np.argsort(ape); cs = np.cumsum(Wr[:, o], 1)
        return dict(R2=1 - Wr @ ((yt - p) ** 2) / (Wr @ yt ** 2 - N * my ** 2), MdAPE=ape[o][(cs >= cs[:, -1:] / 2).argmax(1)] * 100,
                    PPE10=Wr @ (ape <= .1) / N * 100, PPE20=Wr @ (ape <= .2) / N * 100)
    P = {k: p[mask] for k, p in pred.items()}
    BT = {k: boot(p) for k, p in P.items()}
    M = pd.DataFrame([{"tap": nhan, "mo_hinh": k, **chi_so(p), "R2_lo": np.percentile(BT[k]["R2"], 2.5), "R2_hi": np.percentile(BT[k]["R2"], 97.5)} for k, p in P.items()])
    rows = []
    for ten, a, c in PHEP:
        r = {"tap": nhan, "phep": ten, "so_sanh": f"{a} − {c}"}
        for m in ["R2", "MdAPE", "PPE10", "PPE20"]:
            dd = BT[a][m] - BT[c][m]
            r |= {f"d{m}": chi_so(P[a])[m] - chi_so(P[c])[m], f"d{m}_lo": np.percentile(dd, 2.5), f"d{m}_hi": np.percentile(dd, 97.5)}
        rows.append(r)
    H = pd.DataFrame(rows)
    num = BT["(B,E+)"]["R2"] - BT["(B,U)"]["R2"]; den = BT["(B+D,U)"]["R2"] - BT["(B,U)"]["R2"]
    rp = (chi_so(P["(B,E+)"])["R2"] - chi_so(P["(B,U)"])["R2"]) / (chi_so(P["(B+D,U)"])["R2"] - chi_so(P["(B,U)"])["R2"])
    return M, H, (rp, np.percentile(num / den, 2.5), np.percentile(num / den, 97.5))

PHEP = [("K2 chính, họ B", "(B,E)", "(B,E_xáo)"), ("K2 chính, họ B+D", "(B+D,E)", "(B+D,E_xáo)"), ("K2 phụ", "(B,E)", "(B,U)"),
        ("K3", "(B,E+)", "(B,E)"), ("K4 phụ", "(B,E+)", "(B+D,U)"), ("K4 tử số", "(B,E+)", "(B,U)"), ("K4 mẫu số", "(B+D,U)", "(B,U)"),
        ("K5 (đọc thận trọng)", "(B+D,E+)", "(B+D,U)"), ("K5 phụ", "(B+D,E+)", "(B+D,E_xáo)")]
pd.set_option("display.width", 250)
n_u = pd.Series(unit[te]).map(pd.Series(unit[te]).value_counts()).values
out = []
for mask, nhan in [(np.ones(len(te), bool), "tập khóa"), (n_u >= 2, "tập khóa, đơn vị ≥ 2 tin")]:
    M, H, k4 = danh_gia(mask, nhan)
    print(f"\n=== {nhan}: {mask.sum():,} tin, {pd.Series(unit[te][mask]).nunique()} đơn vị ===")
    print(M.round(4).to_string(index=False)); print(H.round(4).to_string(index=False))
    print(f"K4 tỉ lệ: {k4[0]:.1%} [KTC {k4[1]:.1%}; {k4[2]:.1%}]")
    out += [M, H.assign(k4_ti_le=k4[0], k4_lo=k4[1], k4_hi=k4[2])]
pd.concat(out).to_csv("results/kaggle/kg7_tap_khoa.csv", index=False, encoding="utf-8-sig")
print("Mở tập khóa lúc", time.strftime("%Y-%m-%d %H:%M:%S"))

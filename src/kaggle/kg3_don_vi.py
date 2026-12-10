# Phiên ba, bản 2 (nhật ký NK6 mục A, B, C, F): số đo thêm của Phần 1, đơn vị, tập khóa, đặc trưng vi mô. KHÔNG dùng giá.
# Chạy: python src/kaggle/kg3_don_vi.py → data/interim/kaggle/kg3_vi_tri.parquet, results/kaggle/kg_tap_khoa.csv, results/kaggle/kg3_phan1_them.csv
import sys, hashlib
sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from scipy.stats import rankdata
from kg_lib import roads, nearest, load_scope
from street_norm import norm_key

SEED = 42
HEM = r"(?i)^(hẻm|kiệt|ngõ|ngách|hxh)\b"
d = load_scope()
R = roads()
ten = R[R.co_ten].reset_index(drop=True)
ten["hem"] = ten.ten.str.contains(HEM, regex=True)
nh = ten[~ten.hem].reset_index(drop=True)
lon = R[R.lon].reset_index(drop=True)
print(f"Way có tên {len(ten):,}: hẻm {int(ten.hem.sum()):,}, không phải hẻm {len(nh):,}; đường lớn {len(lon):,}")
XY = d[["X", "Y"]].values

# ---------- vi mô (F) ----------
_, i_ten = nearest(XY, ten)
d["gan_hem"] = ten.hem.values[i_ten].astype(int)
d["kc_khong_hem_m"], i_nh = nearest(XY, nh)
d["kc_duong_lon_m"], _ = nearest(XY, lon)
d["cap_khong_hem"] = nh.cap.values[i_nh]
d["ten_khong_hem"] = nh.ten.values[i_nh]

# ---------- số đo thêm Phần 1 (A) ----------
def auc(score, pos):
    r = rankdata(score); n1 = pos.sum(); n0 = len(pos) - n1
    return (r[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
def ci(score, pos, B=1000):
    rng = np.random.default_rng(SEED); o = []
    for _ in range(B):
        i = rng.integers(0, len(score), len(score)); o.append(auc(score[i], pos[i]))
    return np.percentile(o, [2.5, 97.5])
s = d[d.Position.isin(["Đường chính", "Trong hẻm"])]
rows = []
for loai, t in [("Gộp", s), ("Đất", s[s["Property Type"] == "Đất"]), ("Nhà riêng", s[s["Property Type"] == "Nhà riêng"])]:
    pos = (t.Position == "Trong hẻm").values
    for bien in ["kc_khong_hem_m", "gan_hem"]:
        a = auc(t[bien].values, pos); lo, hi = ci(t[bien].values, pos)
        rows.append(dict(loai=loai, bien=bien, n_dc=int((~pos).sum()), n_th=int(pos.sum()), AUC=a, lo=lo, hi=hi,
                         tv_dc=np.median(t[bien].values[~pos]), tv_th=np.median(t[bien].values[pos]),
                         tb_dc=t[bien].values[~pos].mean(), tb_th=t[bien].values[pos].mean()))
T = pd.DataFrame(rows)
print("\nAUC (lớp dương = Trong hẻm; với gan_hem: tb_ = tỉ lệ gần hẻm):"); print(T.round(3).to_string(index=False))

# tên đường trong Location ↔ way OSM cùng khóa
d["k_loc"] = d.duong_location.map(lambda v: norm_key(v) if isinstance(v, str) else "")
ten["k"] = ten.ten.map(norm_key)
co = d.k_loc != ""
kc = np.full(len(d), np.nan)
for k, idx in d[co].groupby("k_loc").groups.items():
    w = ten[ten.k == k]
    if len(w):
        kc[idx] = nearest(XY[idx], w.reset_index(drop=True))[0]
d["kc_duong_location_m"] = kc
m = co & ~np.isnan(kc)
print(f"\nTin có tên đường trong Location: {int(co.sum()):,} ({co.mean():.1%}); có way OSM cùng khóa: {int(m.sum()):,} ({m.sum() / co.sum():.1%})")
print(f"  khoảng cách tới way cùng tên: trung vị {np.median(kc[m]):.1f} m, p25 {np.percentile(kc[m], 25):.1f}, p75 {np.percentile(kc[m], 75):.1f}, < 50 m: {(kc[m] < 50).mean():.1%}, < 300 m: {(kc[m] < 300).mean():.1%}")
for p in ["Đường chính", "Trong hẻm"]:
    mm = m & (d.Position == p).values
    print(f"  {p}: n = {int(mm.sum()):,}, trung vị {np.median(kc[mm]):.1f} m, < 50 m: {(kc[mm] < 50).mean():.1%}")
same = m & (d.k_loc.values == d.ten_khong_hem.map(norm_key).values)
print(f"  tên đường không phải hẻm gần nhất trùng tên trong Location: {same.sum() / m.sum():.1%} (trên tin có way cùng khóa)")
T.to_csv("results/kaggle/kg3_phan1_them.csv", index=False, encoding="utf-8-sig")

# ---------- đơn vị (B) ----------
d["unit"] = np.where(d.kc_khong_hem_m <= 300, d.ten_khong_hem.map(norm_key) + "|" + d.phuong, "~phuong|" + d.phuong)
n_u = d.unit.map(d.unit.value_counts())
print(f"\nĐơn vị: {d.unit.nunique():,} (mức phường: {d.unit.str.startswith('~').sum():,} tin = {d.unit.str.startswith('~').mean():.1%}, "
      f"{d.unit[d.unit.str.startswith('~')].nunique()} đơn vị); phường {d.phuong.nunique()}")
vc = d.unit.value_counts()
print("Số tin mỗi đơn vị: trung vị", vc.median(), "| p75", vc.quantile(.75), "| max", vc.max(),
      "| phân bố:", pd.cut(vc, [0, 1, 3, 9, 1e9], labels=["1", "2–3", "4–9", "≥10"]).value_counts().sort_index().to_dict())
print("Tỉ lệ tin theo cỡ đơn vị:", pd.cut(n_u, [0, 1, 3, 9, 1e9], labels=["1", "2–3", "4–9", "≥10"]).value_counts(normalize=True).sort_index().round(3).to_dict())

# ---------- tập khóa (C) ----------
tang = pd.cut(vc, [0, 1, 3, 9, 1e9], labels=["1", "2–3", "4–9", "≥10"])
rng = np.random.default_rng(SEED); khoa = []
for t in ["1", "2–3", "4–9", "≥10"]:
    us = np.array(sorted(tang.index[tang == t]))
    us = us[rng.permutation(len(us))]
    khoa += list(us[:int(round(0.2 * len(us)))])
d["tap"] = np.where(d.unit.isin(khoa), "khoa", "cv")
print(f"Tập khóa: {len(khoa):,}/{d.unit.nunique():,} đơn vị, {(d.tap == 'khoa').sum():,} tin; phần CV {(d.tap == 'cv').sum():,} tin")
K = d.loc[d.tap == "khoa", ["unit", "listing_id"]].sort_values(["unit", "listing_id"])
K.to_csv("results/kaggle/kg_tap_khoa.csv", index=False, encoding="utf-8-sig")
print("md5 results/kaggle/kg_tap_khoa.csv:", hashlib.md5(open("results/kaggle/kg_tap_khoa.csv", "rb").read()).hexdigest())

cols = ["listing_id", "phuong", "unit", "tap", "X", "Y", "gan_hem", "kc_khong_hem_m", "kc_duong_lon_m", "cap_khong_hem", "kc_duong_location_m"]
d[cols].to_parquet("data/interim/kaggle/kg3_vi_tri.parquet")
print("Đã lưu data/interim/kaggle/kg3_vi_tri.parquet")

# Đối chứng tọa độ và tổng hợp kết quả mô hình. Chạy sau step_baseline, step_osm_eval, step_sat_eval.
# Đối chứng: OSM giúp vì nội dung (tiện ích, biển, sông...) hay chỉ vì ngầm cho biết vị trí? So với mô hình chỉ thêm tọa độ đơn vị.
# Chạy: python W2/step_summary.py → W2/eval/summary_table.csv, W2/eval/oof_xy.parquet. Sau đó python W2/fig_summary.py để vẽ hình.
import sys
sys.path.insert(0, "W2")
import numpy as np, pandas as pd, geopandas as gpd, lightgbm as lgb
from eval_lib import *

b = load_base()
folds = load_folds()
y = b.y.values
o = pd.read_parquet("W2/listing_osm_features.parquet").sort_values("scope_row")
OSM = [c for c in o.columns if c not in ("scope_row", "id")]
for c in OSM:
    b[c] = o[c].values
# tọa độ đơn vị = trung bình các điểm lấy mẫu; tin mức phường = trung bình phường theo số tin
pts = gpd.read_file("W2/unit_points.gpkg").to_crs(32649)
xy = pd.DataFrame({"unit_id": pts.unit_id, "x": pts.geometry.x, "y_utm": pts.geometry.y}).groupby("unit_id").mean()
meta = gpd.read_file("W2/units_geom.gpkg").set_index("unit_id")[["ward", "n_tin"]]
t = xy.join(meta)
wm = t.groupby("ward").apply(lambda g: pd.Series({"x": np.average(g.x, weights=g.n_tin), "y_utm": np.average(g.y_utm, weights=g.n_tin)}), include_groups=False)
has = b.unit_id.isin(xy.index).values
b["x"] = np.where(has, b.unit_id.map(xy.x), b.phuong.map(wm.x))
b["y_utm"] = np.where(has, b.unit_id.map(xy.y_utm), b.phuong.map(wm.y_utm))
print("Thiếu tọa độ:", int(b.x.isna().sum()))

from features import FLAGS, TAB   # danh sách đặc trưng dùng chung (W2/features.py)
for c in ["loai", "huong"]:
    b[c] = b[c].astype("category")
PARAMS = dict(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
              colsample_bytree=0.8, random_state=SEED, n_jobs=8, verbose=-1)


def direct(features, scheme, use_loc):
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds(folds, scheme):
        Xtr, Xte = b.iloc[tr][features], b.iloc[te][features]
        if use_loc:
            Ltr, Lte = location_features(b.iloc[tr], b.iloc[te], y[tr], scheme)
            Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        p[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, y[tr]).predict(Xte)
    return p


o6 = pd.read_parquet("W2/eval/oof_baseline.parquet")
o7 = pd.read_parquet("W2/eval/oof_osm.parquet")
os_ = pd.read_parquet("W2/eval/oof_sat.parquet")
rows, xyo = [], pd.DataFrame({"scope_row": b.scope_row, "id": b.id})
for s in SCHEMES:
    P = {"Diện tích + loại hình": o6[f"{s}|M0"].values,
         "Thêm mức giá khu vực": o6[f"{s}|M3"].values,
         "Đặc trưng bảng, không vị trí": o6[f"{s}|M4"].values,
         "Bảng + mức giá khu vực (mốc)": o6[f"{s}|M6"].values,
         "Bảng + tọa độ": direct(TAB + ["x", "y_utm"], s, False),
         "Mốc + tọa độ": direct(TAB + ["x", "y_utm"], s, True),
         "Mốc + ảnh Sentinel-2": os_[f"{s}|S ssl4eo_224"].values,
         "Mốc + OSM": o7[f"{s}|M7"].values,
         "Mốc + OSM + ảnh Sentinel-2": os_[f"{s}|O ssl4eo_224"].values,
         "Mốc + OSM + tọa độ": direct(TAB + OSM + ["x", "y_utm"], s, True)}
    xyo[f"{s}|bang_xy"] = P["Bảng + tọa độ"]
    xyo[f"{s}|moc_xy"] = P["Mốc + tọa độ"]
    xyo[f"{s}|moc_osm_xy"] = P["Mốc + OSM + tọa độ"]
    mask = ~np.isnan(P["Mốc + OSM"])
    cl = (b.phuong if s == "fold_ward" else b.unit_cv).values[mask]
    bs = bootstrap_r2(y[mask], {k: v[mask] for k, v in P.items()}, cl, base="Mốc + tọa độ").set_index("mô_hình")
    for k, p in P.items():
        m = metrics(y[mask], p[mask])
        r = bs.loc[k]
        rows.append(dict(kịch_bản=SCHEME_VI[s], mô_hình=k, n=int(mask.sum()), R2=m["R2"], R2_lo=r.R2_lo, R2_hi=r.R2_hi, so_voi_moc_toa_do=r.dR2, so_lo=r.dR2_lo, so_hi=r.dR2_hi, MdAPE_pct=m["MdAPE_pct"], MAE_ln=m["MAE_ln"]))
        print(f"{SCHEME_VI[s]:17s} {k:30s} R²={m['R2']:.4f} [{r.R2_lo:.4f}, {r.R2_hi:.4f}] so với mốc + tọa độ {r.dR2:+.4f} [{r.dR2_lo:+.4f}, {r.dR2_hi:+.4f}] MdAPE={m['MdAPE_pct']:.1f}%", flush=True)
S = pd.DataFrame(rows)
S.to_csv("W2/eval/summary_table.csv", index=False, encoding="utf-8-sig")
xyo.to_parquet("W2/eval/oof_xy.parquet")


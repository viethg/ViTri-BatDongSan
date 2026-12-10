# Đo phần OSM thêm được so với mô hình mốc, trên đúng fold cố định.
# M7 = M6 + OSM (cùng một mô hình); M8 = hai bước theo phần dư (như paper gốc): bước 1 là M6, bước 2 dự đoán phần dư từ OSM;
# M9 = bảng + OSM, không có mức giá vị trí (để biết OSM có thay được mức giá khu vực ở nơi chưa có dữ liệu không).
# Chạy: python W2/step_osm_eval.py  → W2/eval/results.csv (thêm dòng), W2/eval/oof_osm.parquet, W2/eval/osm_groups.csv, W2/eval/osm_importance.csv
import sys, time
sys.path.insert(0, "W2")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import *

b = load_base()
folds = load_folds()
o = pd.read_parquet("W2/listing_osm_features.parquet").sort_values("scope_row")
assert (o.id.values == b.id.values).all()
OSM = [c for c in o.columns if c not in ("scope_row", "id")]
for c in OSM:
    b[c] = o[c].values
y = b.y.values
base_oof = pd.read_parquet("W2/eval/oof_baseline.parquet")
from features import FLAGS, TAB   # danh sách đặc trưng dùng chung (W2/features.py)
for c in ["loai", "huong"]:
    b[c] = b[c].astype("category")
PARAMS = dict(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
              colsample_bytree=0.8, random_state=SEED, n_jobs=8, verbose=-1)
# bước 2: mô hình nhỏ, chỉ học khác biệt GIỮA đơn vị từ đặc trưng cấp đơn vị
STEP2 = dict(n_estimators=250, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.7, subsample_freq=1,
             colsample_bytree=0.5, reg_lambda=5.0, random_state=SEED, n_jobs=8, verbose=-1)


def direct(features, scheme, use_loc=True):
    p = np.full(len(b), np.nan)
    last = None
    for f, tr, te in iter_folds(folds, scheme):
        Xtr, Xte = b.iloc[tr][features].copy(), b.iloc[te][features].copy()
        if use_loc:
            Ltr, Lte = location_features(b.iloc[tr], b.iloc[te], y[tr], scheme)
            Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        last = lgb.LGBMRegressor(**PARAMS).fit(Xtr, y[tr])
        p[te] = last.predict(Xte)
    return p, last


def two_step(osm_cols, scheme):
    """Bước 1 (bảng + vị trí) dự đoán ngoài fold trong tập huấn luyện → phần dư → bước 2 học phần dư từ OSM."""
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds(folds, scheme):
        dtr = b.iloc[tr]
        res = np.zeros(len(tr))
        for a, c in inner_splits(dtr, scheme):
            La, Lc = location_features(dtr.iloc[a], dtr.iloc[c], y[tr][a], scheme)
            m = lgb.LGBMRegressor(**PARAMS).fit(dtr.iloc[a][TAB].join(La), y[tr][a])
            res[c] = y[tr][c] - m.predict(dtr.iloc[c][TAB].join(Lc))
        Ltr, Lte = location_features(dtr, b.iloc[te], y[tr], scheme)
        s1 = lgb.LGBMRegressor(**PARAMS).fit(dtr[TAB].join(Ltr), y[tr])
        s2 = lgb.LGBMRegressor(**STEP2).fit(dtr[osm_cols], res)
        p[te] = s1.predict(b.iloc[te][TAB].join(Lte)) + s2.predict(b.iloc[te][osm_cols])
    return p


rows, out = [], pd.DataFrame({"scope_row": b.scope_row, "id": b.id})
for s in SCHEMES:
    t0 = time.time()
    m6 = base_oof[f"{s}|M6"].values
    m4 = base_oof[f"{s}|M4"].values
    p7, model = direct(TAB + OSM, s)
    p8 = two_step(OSM, s)
    p9, _ = direct(TAB + OSM, s, use_loc=False)
    P = {"M4 Đặc trưng bảng, không vị trí": m4, "M6 Đầy đủ: gốc + regex + vị trí": m6, "M7 M6 + OSM": p7, "M8 M6 rồi OSM theo phần dư": p8, "M9 Bảng + OSM, không mức giá vị trí": p9}
    mask = ~np.isnan(m6)
    cl = (b.phuong if s == "fold_ward" else b.unit_cv).values[mask]        # phường chưa thấy: lấy lại mẫu theo phường
    bs = bootstrap_r2(y[mask], {k: v[mask] for k, v in P.items()}, cl, base="M6 Đầy đủ: gốc + regex + vị trí")
    sub = (b.muc_vi_tri == "duong_phuong").values & mask
    for k, p in P.items():
        out[f"{s}|{k.split()[0]}"] = p
        m, r = metrics(y[mask], p[mask]), bs[bs["mô_hình"] == k].iloc[0]
        ms = metrics(y[sub], p[sub])
        print(f"{SCHEME_VI[s]:17s} {k:37s} R²={m['R2']:.4f} [{r.R2_lo:.4f}, {r.R2_hi:.4f}] so với M6 {r.dR2:+.4f} [{r.dR2_lo:+.4f}, {r.dR2_hi:+.4f}] MdAPE={m['MdAPE_pct']:.1f}% | chỉ tin mức đường×phường R²={ms['R2']:.4f} | theo fold " +
              " ".join(f"{metrics(y[te], p[te])['R2']:.3f}" for _, _, te in iter_folds(folds, s)), flush=True)
        if k.split()[0] in ("M7", "M8", "M9"):
            rows.append(dict(mô_hình=k, kịch_bản=SCHEME_VI[s], n=int(mask.sum()), R2=m["R2"], R2_lo=r.R2_lo, R2_hi=r.R2_hi, MAE_ln=m["MAE_ln"], MdAPE_pct=m["MdAPE_pct"]))
    print(f"   ({time.time() - t0:.0f} giây)", flush=True)
    if s == "fold_unit":
        imp = pd.Series(model.booster_.feature_importance("gain"), index=model.feature_name_).sort_values(ascending=False)
        imp = (imp / imp.sum() * 100).round(2)
        imp.rename("gain_pct").to_csv("W2/eval/osm_importance.csv", encoding="utf-8-sig")
        print("Độ quan trọng (gain %), top 20:", imp.head(20).to_dict())
record(rows)
out.to_parquet("W2/eval/oof_osm.parquet")

# ---------- đóng góp từng nhóm OSM (chỉ thêm MỘT nhóm vào M6) ----------
GR = {"Tiện ích (POI)": [c for c in OSM if c.startswith("n_") and "cong_trinh" not in c],
      "Khoảng cách (biển, sông, trung tâm...)": [c for c in OSM if c.startswith("kc_")],
      "Công trình": [c for c in OSM if "cong_trinh" in c],
      "Sử dụng đất": [c for c in OSM if c.startswith("ti_le_dat")],
      "Đường (cấp, mật độ, chiều dài)": ["cap_duong", "chieu_dai_don_vi_m", "so_diem", "dai_duong_250m_km", "dai_duong_500m_km"],
      "Phường (diện tích, mật độ dân số)": ["dt_phuong_km2", "mat_do_dan_so"]}
print("\nThêm MỘT nhóm OSM vào M6: hiệu R² so với M6")
g_rows = []
for s in ["fold_unit", "fold_ward"]:
    P = {"M6": base_oof[f"{s}|M6"].values}
    for g, cols in GR.items():
        P[g] = direct(TAB + cols, s)[0]
    cl = (b.phuong if s == "fold_ward" else b.unit_cv).values
    bs = bootstrap_r2(y, P, cl, base="M6")
    for _, r in bs.iterrows():
        if r["mô_hình"] != "M6":
            print(f"  {SCHEME_VI[s]:17s} {r['mô_hình']:40s} ({len(GR[r['mô_hình']])} cột): {r.dR2:+.4f} [{r.dR2_lo:+.4f}, {r.dR2_hi:+.4f}]", flush=True)
            g_rows.append(dict(kịch_bản=SCHEME_VI[s], nhóm=r["mô_hình"], dR2=r.dR2, lo=r.dR2_lo, hi=r.dR2_hi))
pd.DataFrame(g_rows).to_csv("W2/eval/osm_groups.csv", index=False, encoding="utf-8-sig")
print("Xong")

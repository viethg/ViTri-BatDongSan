# Giai đoạn 3/4 (PROTOCOL bản 1, mục 2): chạy thang v0–v5 trên PHẦN CV của df_scope_p1. KHÔNG đụng tập kiểm tra cuối:
# mọi fold lấy từ iter_folds_p1 (chỉ tap == "cv"), mức giá khu vực tính chỉ từ tập học của fold, không dự đoán tin nào của tập khóa.
#   Bước 2: v0–v5 × kịch bản chính (5 lần chia fold_don_vi_s42..s46) + 3 kịch bản phụ (lần chia có sẵn).
#   Bước 4: dòng phụ (a) OSM hai bước theo phần dư trên nền v3; (b) bảng + tọa độ, không mức giá khu vực (kịch bản chính s42 + 3 phụ).
#   Bước 5: phép thử mô tả (tầng 3) trên kịch bản chính s42: bỏ từng nhóm khỏi v2; thêm từng nhóm OSM vào v3.
# Mỗi lần chạy (một bậc × một lần chia): lưu OOF (chỉ dòng CV) kèm md5 vào results/w2/oof_p1/, ghi một dòng results/w2/registry.csv.
# Phần so sánh, luật giữ/bỏ, hình: src/w2/p1_ladder_report.py (đọc OOF bằng read_oof, kiểm md5).
# Chạy: python src/w2/p1_ladder.py [buoc2|buoc4|buoc5 ...]  (mặc định cả ba) → log results/w2/log_p1_ladder.txt
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold
from eval_lib import (load_p1, iter_folds_p1, location_features_p1, metrics, save_oof, record_registry, SEED, ROOT)
from features import LADDER, CAT_P1, FLAGS, PHONG, OSM_P1, V2, V3

STEPS = sys.argv[1:] or ["buoc2", "buoc4", "buoc5"]
OUT = ROOT / "results/w2/oof_p1"
OUT.mkdir(exist_ok=True)
LOG = open(ROOT / "results/w2/log_p1_ladder.txt", "a", encoding="utf-8")


def say(s=""):
    print(s, flush=True)
    LOG.write(s + "\n"); LOG.flush()


# ---------- cấu hình (giữ như archive/w2_archive/step_baseline.py và step_osm_eval.py) ----------
PARAMS = dict(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
              colsample_bytree=0.8, random_state=SEED, n_jobs=8, verbose=-1)
STEP2 = dict(n_estimators=250, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.7, subsample_freq=1,
             colsample_bytree=0.5, reg_lambda=5.0, random_state=SEED, n_jobs=8, verbose=-1)   # bước 2 của cách hai bước (như M8 cũ)
MAIN = [f"fold_don_vi_s{s}" for s in range(42, 47)]                       # kịch bản chính, 5 lần chia
AUX = {"fold_ngau_nhien": "ngau_nhien", "fold_phuong": "phuong", "fold_thoi_gian": "thoi_gian"}
SCHEME = {**{c: "don_vi" for c in MAIN}, **AUX}                         # cột fold → kịch bản
INNER_GROUP = {"don_vi": "nhom_don_vi", "phuong": "phuong"}               # fold trong theo nhóm của kịch bản (như location_features_p1)

b = load_p1(with_osm=True, with_sat=True)
for c in CAT_P1:
    b[c] = b[c].astype("category")
y = b.y.values
CV = (b.tap == "cv").values
assert CV.sum() == 43187 and (~CV).sum() == 8324
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | bước {STEPS} | lightgbm {lgb.__version__} | phần CV {CV.sum():,} tin =====")
say(f"Tham số LightGBM (v1–v5): {PARAMS}")
say(f"Tham số bước 2 của cách hai bước: {STEP2}")

_loc_cache = {}


def loc_feats(col, f, tr, te):
    """Mức giá khu vực (quận, phường, đơn vị) tính trong fold; giống nhau cho mọi bậc nên tính một lần mỗi (lần chia, fold)."""
    if (col, f) not in _loc_cache:
        assert CV[tr].all() and CV[te].all()
        _loc_cache[(col, f)] = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], SCHEME[col])
    return _loc_cache[(col, f)]


def run_gbm(cols, col, use_loc=True, params=PARAMS):
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds_p1(b, col):
        Xtr, Xte = b.iloc[tr][cols], b.iloc[te][cols]
        if use_loc:
            Ltr, Lte = loc_feats(col, f, tr, te)
            Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        p[te] = lgb.LGBMRegressor(**params).fit(Xtr, y[tr]).predict(Xte)
    return p


def run_linear(col):
    """v0: hồi quy tuyến tính ln diện tích × loại hình (như M0 cũ)."""
    p = np.full(len(b), np.nan)
    d = pd.get_dummies(b.loai.astype(str), drop_first=True).astype(float)
    X = pd.concat([b[["ln_area"]], d, d.mul(b.ln_area, axis=0).add_suffix("_x_dt")], axis=1).values
    for f, tr, te in iter_folds_p1(b, col):
        p[te] = LinearRegression().fit(X[tr], y[tr]).predict(X[te])
    return p


def run_two_step(col, base_pred):
    """Dòng phụ (a): bước 1 = v3 (dự đoán ngoài fold của chính v3 trên fold ngoài); phần dư của tập học lấy từ fold trong
    (v3 + mức giá khu vực tính lại trong fold trong); bước 2 = mô hình nhỏ học phần dư từ OSM_P1 (như M8 cũ)."""
    p = np.full(len(b), np.nan)
    sch = SCHEME[col]
    for f, tr, te in iter_folds_p1(b, col):
        dtr, ytr = b.iloc[tr], y[tr]
        res = np.zeros(len(tr))
        g = dtr[INNER_GROUP.get(sch, "nhom_tai_san")].values
        for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=g):
            La, Lc = location_features_p1(dtr.iloc[a], dtr.iloc[c], ytr[a], sch)
            m = lgb.LGBMRegressor(**PARAMS).fit(dtr.iloc[a][V3].join(La), ytr[a])
            res[c] = ytr[c] - m.predict(dtr.iloc[c][V3].join(Lc))
        s2 = lgb.LGBMRegressor(**STEP2).fit(dtr[OSM_P1], res)
        p[te] = base_pred[te] + s2.predict(b.iloc[te][OSM_P1])
    return p


def save_run(tag, col, p, note=""):
    """Lưu OOF (chỉ dòng có dự đoán, đều thuộc phần CV) + một dòng registry."""
    m = ~np.isnan(p)
    assert CV[m].all(), "có dự đoán cho tin ngoài phần CV"
    path = OUT / f"{tag}__{col}.parquet"
    save_oof(pd.DataFrame({"scope_row": b.scope_row.values[m], "id": b.id.values[m], "y": y[m], "pred": p[m]}), path)
    r = metrics(y[m], p[m])
    record_registry([dict(bac=tag, kich_ban=SCHEME[col], lan_chia=col, seed=SEED, n=int(m.sum()), R2=r["R2"], MdAPE_pct=r["MdAPE_pct"],
                          oof_path=str(path.relative_to(ROOT)).replace("\\", "/"), ghi_chu=note)])
    return r


def load_pred(tag, col):
    t = pd.read_parquet(OUT / f"{tag}__{col}.parquet")
    p = np.full(len(b), np.nan)
    p[t.scope_row.values] = t.pred.values
    assert (b.scope_row.values[t.scope_row.values] == t.scope_row.values).all()
    return p


ALL = MAIN + list(AUX)
# ---------- Bước 2: thang v0–v5 ----------
if "buoc2" in STEPS:
    for col in ALL:
        for v, spec in LADDER.items():
            t0 = time.time()
            p = run_linear(col) if spec["model"] == "tuyen_tinh" else run_gbm(spec["cols"], col, spec["loc"])
            r = save_run(v, col, p, f"{len(spec['cols'])} cột" + (" + 4 cột mức giá khu vực" if spec["loc"] else ""))
            say(f"{col:18s} {v}: R² {r['R2']:.4f}  MdAPE {r['MdAPE_pct']:.2f}%  ({time.time() - t0:.0f} giây)")

# ---------- Bước 4: dòng phụ ----------
SIDE_COLS = ["fold_don_vi_s42"] + list(AUX)
if "buoc4" in STEPS:
    for col in SIDE_COLS:
        t0 = time.time()
        r = save_run("phu_osm_hai_buoc", col, run_two_step(col, load_pred("v3", col)), "v3 rồi OSM_P1 theo phần dư (bước 2: STEP2)")
        say(f"{col:18s} phụ OSM hai bước: R² {r['R2']:.4f}  MdAPE {r['MdAPE_pct']:.2f}%  ({time.time() - t0:.0f} giây)")
        t0 = time.time()
        r = save_run("phu_bang_toa_do", col, run_gbm(V3, col, use_loc=False), "cột v3 (bảng + tọa độ), không mức giá khu vực")
        say(f"{col:18s} phụ bảng + tọa độ, không mức giá: R² {r['R2']:.4f}  MdAPE {r['MdAPE_pct']:.2f}%  ({time.time() - t0:.0f} giây)")

# ---------- Bước 5: phép thử mô tả (tầng 3), kịch bản chính s42 ----------
DROP_V2 = {"co_tu_mo_ta": FLAGS, "do_rong_duong": ["ln_road"], "thang_dang": ["thang_idx"], "so_tang": ["floor_count"],
           "mat_tien": ["mt_tren_can_dt"], "phong_ngu_tam": PHONG, "huong_nha": ["huong"], "co_toa_can_ho": ["co_toa_can_ho"]}
OSM_GROUPS = {"khoang_cach": [c for c in OSM_P1 if c.startswith("kc_")],
              "tien_ich": [c for c in OSM_P1 if c.startswith("n_") and "cong_trinh" not in c],
              "cong_trinh": [c for c in OSM_P1 if "cong_trinh" in c],
              "su_dung_dat": [c for c in OSM_P1 if c.startswith("ti_le_dat")],
              "duong": ["cap_duong", "chieu_dai_don_vi_m", "so_diem", "dai_duong_250m_km", "dai_duong_500m_km"],
              "phuong": ["dt_phuong_km2", "mat_do_dan_so", "dac_trung_muc_phuong"]}
assert sorted(sum(OSM_GROUPS.values(), [])) == sorted(OSM_P1), "6 nhóm OSM phải phủ đúng 53 cột"
if "buoc5" in STEPS:
    col = "fold_don_vi_s42"
    for g, cols in DROP_V2.items():
        assert set(cols) <= set(V2)
        t0 = time.time()
        r = save_run(f"v2_bo_{g}", col, run_gbm([c for c in V2 if c not in cols], col), f"v2 bỏ {len(cols)} cột: {','.join(cols)}")
        say(f"{col:18s} v2 bỏ {g} ({len(cols)} cột): R² {r['R2']:.4f}  ({time.time() - t0:.0f} giây)")
    for g, cols in OSM_GROUPS.items():
        t0 = time.time()
        r = save_run(f"v3_them_{g}", col, run_gbm(V3 + cols, col), f"v3 thêm {len(cols)} cột OSM: {','.join(cols)}")
        say(f"{col:18s} v3 thêm OSM {g} ({len(cols)} cột): R² {r['R2']:.4f}  ({time.time() - t0:.0f} giây)")
say("Xong")

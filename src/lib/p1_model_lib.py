# Hàm dùng chung cho các script chạy mô hình của giai đoạn 4 (cùng cách với src/w2/p1_ladder.py của giai đoạn 3).
# Chỉ PHẦN CV: fold lấy từ iter_folds_p1; có assert chặn mọi dự đoán/tập học ngoài phần CV.
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import (load_p1, iter_folds_p1, location_features_p1, metrics, save_oof, record_registry, SEED, ROOT)
from features import CAT_P1

PARAMS_V4 = dict(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
                 colsample_bytree=0.8, random_state=SEED, n_jobs=8, verbose=-1)          # như step_baseline.py / p1_ladder.py
MAIN = [f"fold_don_vi_s{s}" for s in range(42, 47)]
AUX = {"fold_ngau_nhien": "ngau_nhien", "fold_phuong": "phuong", "fold_thoi_gian": "thoi_gian"}
SCHEME = {**{c: "don_vi" for c in MAIN}, **AUX}
OUT = ROOT / "results/w2/oof_p1"


class Data:
    def __init__(self):
        b = load_p1(with_osm=True, with_sat=False)
        for c in CAT_P1:
            b[c] = b[c].astype("category")
        self.b, self.y = b, b.y.values
        self.cv = (b.tap == "cv").values
        assert self.cv.sum() == 43187
        self._loc = {}

    def loc_feats(self, col, f, tr, te, key=""):
        """Mức giá khu vực trong fold; lưu đệm theo (lần chia, fold, khóa tập học)."""
        k = (col, f, key)
        if k not in self._loc:
            assert self.cv[tr].all() and self.cv[te].all()
            self._loc[k] = location_features_p1(self.b.iloc[tr], self.b.iloc[te], self.y[tr], SCHEME[col])
        return self._loc[k]

    def run_gbm(self, cols, col, params, drop_train=None, key="", keep_models=False):
        """OOF của LightGBM + mức giá khu vực. drop_train: mảng bool (dài như b), True = bỏ khỏi tập học (tập kiểm tra giữ đủ)."""
        b, y = self.b, self.y
        p = np.full(len(b), np.nan)
        models = []
        for f, tr, te in iter_folds_p1(b, col):
            if drop_train is not None:
                tr = tr[~drop_train[tr]]
            Ltr, Lte = self.loc_feats(col, f, tr, te, key)
            Xtr, Xte = b.iloc[tr][cols].join(Ltr), b.iloc[te][cols].join(Lte)
            m = lgb.LGBMRegressor(**params).fit(Xtr, y[tr])
            p[te] = m.predict(Xte)
            if keep_models:
                models.append((f, te, m, Xte))
        return (p, models) if keep_models else p

    def save_run(self, tag, col, p, note="", seed=SEED):
        m = ~np.isnan(p)
        assert self.cv[m].all(), "có dự đoán cho tin ngoài phần CV"
        path = OUT / f"{tag}__{col}.parquet"
        save_oof(pd.DataFrame({"scope_row": self.b.scope_row.values[m], "id": self.b.id.values[m], "y": self.y[m], "pred": p[m]}), path)
        r = metrics(self.y[m], p[m])
        record_registry([dict(bac=tag, kich_ban=SCHEME[col], lan_chia=col, seed=seed, n=int(m.sum()), R2=r["R2"], MdAPE_pct=r["MdAPE_pct"],
                              oof_path=str(path.relative_to(ROOT)).replace("\\", "/"), ghi_chu=note)])
        return r


def osm_groups():
    """6 nhóm OSM như src/w2/p1_ladder.py (giai đoạn 3), phủ đủ 53 cột."""
    from features import OSM_P1
    G = {"khoang_cach": [c for c in OSM_P1 if c.startswith("kc_")],
         "tien_ich": [c for c in OSM_P1 if c.startswith("n_") and "cong_trinh" not in c],
         "cong_trinh": [c for c in OSM_P1 if "cong_trinh" in c],
         "su_dung_dat": [c for c in OSM_P1 if c.startswith("ti_le_dat")],
         "duong": ["cap_duong", "chieu_dai_don_vi_m", "so_diem", "dai_duong_250m_km", "dai_duong_500m_km"],
         "phuong": ["dt_phuong_km2", "mat_do_dan_so", "dac_trung_muc_phuong"]}
    assert sorted(sum(G.values(), [])) == sorted(OSM_P1)
    return G

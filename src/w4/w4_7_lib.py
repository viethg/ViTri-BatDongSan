# Thư viện chung cho 7a–7c (decision_log điểm 311–315; docs/w4/SPEC_NHA_DAT_7ABC.md). Nền v7 như src/w4/w4_2b_phep_thu.py.
# Chỉ PHẦN CV, fold_don_vi_s42. PCA văn bản 32 chiều khớp trong từng fold, chỉ trên tin học.
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.decomposition import PCA
from eval_lib import read_oof, iter_folds_p1, location_features_p1, SEED, ROOT
from features import V6, V6_PARAMS
import p1_model_lib as M

COL, K = "fold_don_vi_s42", 32
TXT = [f"txt_{i:02d}" for i in range(K)]
CHO_CU = ["n_cho_sieu_thi_500m", "n_cho_sieu_thi_1000m", "kc_cho_m", "kc_cho_m_min"]


def nap():
    """D (p1_model_lib.Data), V (vector văn bản theo dòng của D.b; NaN ngoài phần CV)."""
    D = M.Data(); b = D.b
    vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet", columns=["scope_row"])
    E = np.load(ROOT / "cache/w4/2b_vec_che.npy")
    assert E.shape == (len(vb), 768) and len(vb) == 43187
    pos = pd.Series(np.arange(len(b)), index=b.scope_row.values).loc[vb.scope_row.values].values
    V = np.full((len(b), 768), np.nan, dtype=np.float32); V[pos] = E
    assert np.isfinite(V[D.cv]).all() and np.isnan(V[~D.cv]).all()
    return D, V


def ap_7a(b):
    """b mới: cột POI theo định nghĩa 7a (data/interim/osm_7a_p1.parquet) và hướng nhà đã gộp; trả (b7a, danh sách cột thay V6)."""
    O = pd.read_parquet(ROOT / "data/interim/osm_7a_p1.parquet").set_index("scope_row").loc[b.scope_row]
    assert (O.id.values == b.id.values).all()
    b2 = b.copy()
    moi = [c for c in O.columns if c != "id"]
    for c in moi:
        b2[c] = O[c].values
    b2["huong"] = b2.huong.astype(str).str.replace(r"\s*-\s*", " ", regex=True).astype("category")
    # 4 cột "chợ" cũ → 8 cột mới (điểm 312). kc_cho_m, kc_cho_m_min trùng tên cột cũ nhưng định nghĩa mới (chỉ marketplace), nên phải GIỮ.
    # Lần chạy đầu (25/11) dùng `[c for c in moi if c not in V6]` nên bỏ nhầm hai cột này (81 cột thay vì 83); đã sửa, decision_log điểm 320.
    MOI8 = ["n_cho_500m", "n_cho_1000m", "kc_cho_m", "kc_cho_m_min", "n_sieu_thi_500m", "n_sieu_thi_1000m", "kc_sieu_thi_m", "kc_sieu_thi_m_min"]
    assert set(MOI8) <= set(moi)
    i = V6.index(CHO_CU[0])
    cols = [c for c in V6[:i] if c not in CHO_CU] + MOI8 + [c for c in V6[i:] if c not in CHO_CU]
    assert set(cols) == (set(V6) - set(CHO_CU)) | set(MOI8) and len(cols) == len(set(cols)) == len(V6) + 4
    return b2, cols


def khung(D, V, b, cols, tr, te, Ltr, Lte):
    """X học / X kiểm tra: cột bảng + mức giá khu vực + 32 PCA văn bản (PCA khớp trên tr)."""
    pca = PCA(K, random_state=SEED).fit(V[tr])
    Ttr = pd.DataFrame(pca.transform(V[tr]), columns=TXT, index=b.index[tr])
    Tte = pd.DataFrame(pca.transform(V[te]), columns=TXT, index=b.index[te])
    return b.iloc[tr][cols].join(Ltr).join(Ttr), b.iloc[te][cols].join(Lte).join(Tte)


def chay_lgb(D, V, b, cols, params=V6_PARAMS):
    """OOF (dài như b; NaN ngoài phần CV) của LightGBM trên cột + mức giá khu vực + PCA văn bản."""
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds_p1(b, COL):
        Ltr, Lte = D.loc_feats(COL, f, tr, te)
        Xtr, Xte = khung(D, V, b, cols, tr, te, Ltr, Lte)
        p[te] = lgb.LGBMRegressor(**params).fit(Xtr, D.y[tr]).predict(Xte)
    return p


def oof_luu(D, tag):
    bcv = D.b[D.cv]
    d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[bcv.scope_row]
    assert np.allclose(d.y.values, D.y[D.cv]) and d.pred.notna().all()
    return d.pred.values

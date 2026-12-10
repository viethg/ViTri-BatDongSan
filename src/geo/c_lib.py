# geo_c: hàm chung cho trục làm nhiễu tọa độ (bộ Kaggle TP. HCM, CHỈ phần CV, phân tích sau).
# Đặc trưng: 28 cột OSM dùng nguyên kg_osm.chuan_bi (bản chép của kg5); 4 cột vi mô chép nguyên kg3_don_vi.py mục F.
# Mô hình: đúng kg6_mo_hinh.py (cột, mức giá phường trong fold lồng, fold, PARAMS_V4), chỉ đổi n_jobs = 4.
import sys
sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import GroupKFold
from kg_lib import roads, nearest
from eval_lib import _shrink
from p1_model_lib import PARAMS_V4

SEED = 42
PARAMS = {**PARAMS_V4, "n_jobs": 4}
COT_SCOPE = ["listing_id", "Price", "Area", "Property Type", "Width", "Length", "Bedrooms", "Floors", "Position", "Direction",
             "Alley Width", "Road Type", "phuong"]          # KHÔNG Description, KHÔNG cột người đăng (cũng không có trong file này)
VIMO = ["gan_hem", "kc_khong_hem_m", "kc_duong_lon_m", "cap_khong_hem"]
BASE = {"B": ["ln_area", "la_dat", "Width", "Length", "Bedrooms", "Floors", "Direction"]}
BASE["B+D"] = BASE["B"] + ["Position", "Alley Width", "Road Type"]


def nap_cv(n_thu=None):
    """Phần CV theo đúng thứ tự kg6 (thứ tự kg_scope lọc tap == cv). Dòng tập kiểm tra cuối KHÔNG được nạp (lọc khi đọc)."""
    v = pd.read_parquet("data/interim/kaggle/kg3_vi_tri.parquet")
    khoa = pd.read_csv("results/kaggle/kg_tap_khoa.csv", usecols=["listing_id"], encoding="utf-8-sig")
    assert set(khoa.listing_id) == set(v.listing_id[v.tap == "khoa"])
    v = v[v.tap == "cv"].reset_index(drop=True)
    s = pd.read_parquet("data/interim/kaggle/kg_scope.parquet", columns=COT_SCOPE, filters=[("listing_id", "in", v.listing_id.tolist())])
    assert len(s) == len(v) and s.listing_id.is_unique
    s = s.set_index("listing_id").loc[v.listing_id.values].reset_index()
    assert (s.phuong.values == v.phuong.values).all()
    for c in ["unit", "X", "Y"] + VIMO:
        s[c] = v[c].values
    if n_thu:
        s = s.iloc[:n_thu].reset_index(drop=True)
    return s


def dich(XY, R, seed):
    """Dịch mỗi điểm một vector đều trong đĩa bán kính R mét (UTM)."""
    if R == 0:
        return XY.copy()
    rng = np.random.default_rng(seed)
    r = R * np.sqrt(rng.random(len(XY))); t = 2 * np.pi * rng.random(len(XY))
    return XY + np.c_[r * np.cos(t), r * np.sin(t)]


def chuan_bi_vi_mo():
    """Chép nguyên kg3_don_vi.py mục F (vi mô), gói thành hàm."""
    HEM = r"(?i)^(hẻm|kiệt|ngõ|ngách|hxh)\b"
    R = roads()
    ten = R[R.co_ten].reset_index(drop=True)
    ten["hem"] = ten.ten.str.contains(HEM, regex=True)
    nh = ten[~ten.hem].reset_index(drop=True)
    lon = R[R.lon].reset_index(drop=True)

    def vi_mo(XY):
        F = pd.DataFrame(index=range(len(XY)))
        _, i_ten = nearest(XY, ten)
        F["gan_hem"] = ten.hem.values[i_ten].astype(int)
        F["kc_khong_hem_m"], i_nh = nearest(XY, nh)
        F["kc_duong_lon_m"], _ = nearest(XY, lon)
        F["cap_khong_hem"] = nh.cap.values[i_nh]
        return F
    return vi_mo


# ---------- mô hình (đúng kg6) ----------
def khung(b):
    y = np.log(b.Price / b.Area).values
    X = pd.DataFrame({"ln_area": np.log(b.Area), "la_dat": (b["Property Type"] == "Đất").astype(int), "Width": b.Width, "Length": b.Length,
                      "Bedrooms": b.Bedrooms, "Floors": b.Floors, "Direction": b.Direction.fillna("thiếu").astype("category"),
                      "Position": b.Position.fillna("thiếu").astype("category"), "Alley Width": b["Alley Width"],
                      "Road Type": b["Road Type"].fillna("thiếu").astype("category")})
    return X, y


def chia(b, y):
    unit = b.unit.values; ph = b.phuong.values
    def enc_fit(p, yy):
        mu = yy.mean(); return mu, _shrink(yy - mu, p)
    def enc_apply(m, p):
        mu, mp = m; return mu + pd.Series(p).map(mp).fillna(0).values
    def te_phuong(tr, te):
        out_tr = np.empty(len(tr))
        for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=unit[tr]):
            out_tr[c] = enc_apply(enc_fit(ph[tr[a]], y[tr[a]]), ph[tr[c]])
        return out_tr, enc_apply(enc_fit(ph[tr], y[tr]), ph[te])
    FOLDS = list(GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(b)), groups=unit))
    return FOLDS, [te_phuong(tr, te) for tr, te in FOLDS]


def oof(X, y, cols, FOLDS, TE):
    p = np.full(len(y), np.nan)
    for (tr, te), (etr, ete) in zip(FOLDS, TE):
        Xtr = X.iloc[tr][cols].assign(te_phuong=etr); Xte = X.iloc[te][cols].assign(te_phuong=ete)
        p[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, y[tr]).predict(Xte)
    assert not np.isnan(p).any()
    return p


def gan_vi_tri(X, F, tien_to, OSMC, vimo=False):
    """Thêm cột vị trí (x, y_utm + 28 OSM [+ 4 vi mô]) với tên như kg6; trả danh sách cột."""
    cols = []
    for c in OSMC:
        X[f"{tien_to}__{c}"] = F[c].values; cols.append(f"{tien_to}__{c}")
    if vimo:
        for c in VIMO:
            X[f"{tien_to}__vm_{c}"] = F[c].values; cols.append(f"{tien_to}__vm_{c}")
    return cols


def chi_so(yy, p):
    ape = np.abs(np.exp(p - yy) - 1)
    return dict(R2=1 - ((yy - p) ** 2).sum() / ((yy - yy.mean()) ** 2).sum(), MdAPE=np.median(ape) * 100)

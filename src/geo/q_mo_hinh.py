# geo_q: mô hình như kg6/geo_c (LightGBM PARAMS_V4, n_jobs = 3; mức giá phường trong fold lồng; GroupKFold 5 theo đơn vị)
# + biến tỉnh (vùng, dạng phân loại); khóa phường gồm mã vùng. Chỉ số, bootstrap theo đơn vị (chia khúc cho đỡ RAM).
import sys
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import GroupKFold
from eval_lib import _shrink
from p1_model_lib import PARAMS_V4
from q_lib import GOC_DL

PARAMS = {**PARAMS_V4, "n_jobs": 3}
VIMO = ["gan_hem", "kc_khong_hem_m", "kc_duong_lon_m", "cap_khong_hem"]
BASE = {"B": ["ln_area", "la_dat", "Width", "Length", "Bedrooms", "Floors", "Direction"]}
BASE["B+D"] = BASE["B"] + ["Position", "Alley Width", "Road Type"]
COT_SCOPE = ["listing_id", "Price", "Area", "Property Type", "Width", "Length", "Bedrooms", "Floors", "Position", "Direction",
             "Alley Width", "Road Type", "phuong_k", "unit", "vung", "vung_ma", "hcm_cu", "tap", "X", "Y", "kg_cu"]


def nap(tap=("phat_trien",)):
    """Tin của q_scope theo tap; KHÔNG nạp tập kiểm tra cuối trừ khi gọi rõ (chỉ Q3)."""
    s = pd.read_parquet(GOC_DL + "q_scope.parquet", columns=COT_SCOPE)
    return s[s.tap.isin(tap)].reset_index(drop=True)


def khung(b, co_vung=True):
    y = np.log(b.Price / b.Area).values
    X = pd.DataFrame({"ln_area": np.log(b.Area), "la_dat": (b["Property Type"] == "Đất").astype(int), "Width": b.Width, "Length": b.Length,
                      "Bedrooms": b.Bedrooms, "Floors": b.Floors, "Direction": b.Direction.fillna("thiếu").astype("category"),
                      "Position": b.Position.fillna("thiếu").astype("category"), "Alley Width": b["Alley Width"],
                      "Road Type": b["Road Type"].fillna("thiếu").astype("category")})
    if co_vung:
        X["vung"] = pd.Categorical(b.vung_ma)
    return X, y


def gan(X, F, tien_to, cols):
    out = []
    for c in cols:
        X[f"{tien_to}__{c}"] = F[c].values; out.append(f"{tien_to}__{c}")
    return out


def nap_dt(b, ten):
    """Đọc file đặc trưng theo listing_id, đúng thứ tự b."""
    o = pd.read_parquet(GOC_DL + ten)
    o = o.set_index("listing_id").loc[b.listing_id.values].reset_index()
    return o


def _enc_fit(p, yy):
    mu = yy.mean(); return mu, _shrink(yy - mu, p)


def _enc_apply(m, p):
    mu, mp = m; return mu + pd.Series(p).map(mp).fillna(0).values


def te_phuong(ph, unit, y, tr, te, seed):
    out_tr = np.empty(len(tr))
    for a, c in GroupKFold(5, shuffle=True, random_state=seed).split(tr, groups=unit[tr]):
        out_tr[c] = _enc_apply(_enc_fit(ph[tr[a]], y[tr[a]]), ph[tr[c]])
    return out_tr, _enc_apply(_enc_fit(ph[tr], y[tr]), ph[te])


def chia(b, y, seed):
    unit = b.unit.values; ph = b.phuong_k.values
    FOLDS = list(GroupKFold(5, shuffle=True, random_state=seed).split(np.arange(len(b)), groups=unit))
    return FOLDS, [te_phuong(ph, unit, y, tr, te, seed) for tr, te in FOLDS]


def fit_pred(Xtr, ytr, Xte):
    return lgb.LGBMRegressor(**PARAMS).fit(Xtr, ytr).predict(Xte)


def oof(X, y, cols, FOLDS, TE, them=None):
    """them(k, tr, te) → (DataFrame cho tr, DataFrame cho te): cột tính trong fold (nhóm F)."""
    p = np.full(len(y), np.nan)
    for k, ((tr, te), (etr, ete)) in enumerate(zip(FOLDS, TE)):
        Xtr = X.iloc[tr][cols].assign(te_phuong=etr); Xte = X.iloc[te][cols].assign(te_phuong=ete)
        if them is not None:
            atr, ate = them(k, tr, te)
            Xtr = pd.concat([Xtr.reset_index(drop=True), atr.reset_index(drop=True)], axis=1)
            Xte = pd.concat([Xte.reset_index(drop=True), ate.reset_index(drop=True)], axis=1)
        p[te] = fit_pred(Xtr, y[tr], Xte)
    assert not np.isnan(p).any()
    return p


def chi_so(yy, p):
    ape = np.abs(np.exp(p - yy) - 1)
    return dict(R2=1 - ((yy - p) ** 2).sum() / ((yy - yy.mean()) ** 2).sum(), MdAPE=np.median(ape) * 100, PPE10=(ape <= .10).mean() * 100)


class Boot:
    """Bootstrap 1.000 lần theo đơn vị (trọng số đa thức như kg6), tính theo khúc 100 lần."""
    def __init__(s, unit, y, B=1000, seed=42):
        s.cl, uni = pd.factorize(unit); K = len(uni)
        s.Wt = np.random.default_rng(seed).multinomial(K, np.ones(K) / K, size=B).astype(np.float32)
        s.y = y

    def _met(s, p, Wr):
        y = s.y
        ape = np.abs(np.exp(p - y) - 1); r2 = (y - p) ** 2
        N = Wr.sum(1); my = (Wr @ y) / N
        sst = Wr @ (y ** 2) - N * my ** 2
        o = np.argsort(ape); cs = np.cumsum(Wr[:, o], 1)
        med = ape[o][(cs >= cs[:, -1:] / 2).argmax(1)]
        return np.c_[1 - (Wr @ r2) / sst, med * 100, (Wr @ (ape <= .1)) / N * 100]

    def met(s, p):
        out = []
        for i in range(0, len(s.Wt), 100):
            Wr = s.Wt[i:i + 100][:, s.cl].astype(np.float64)
            out.append(s._met(p, Wr))
        return np.vstack(out)           # B × 3 (R2, MdAPE, PPE10)


def hieu(y, pa, pb, bt, ten, alpha=0.05):
    """Δ = a − b; KTC phân vị ở mức 1 − alpha; p hai phía bootstrap cho ΔMdAPE và ΔR²."""
    A, Bm = chi_so(y, pa), chi_so(y, pb)
    da = bt.met(pa) - bt.met(pb)
    row = {"phep": ten}
    for j, m in enumerate(["R2", "MdAPE", "PPE10"]):
        dd = da[:, j]
        row |= {f"d{m}": A[m] - Bm[m], f"d{m}_lo": np.percentile(dd, 100 * alpha / 2), f"d{m}_hi": np.percentile(dd, 100 * (1 - alpha / 2)),
                f"p_{m}": min(1.0, 2 * min((dd >= 0).mean(), (dd <= 0).mean()))}
    row["_dd"] = da
    return row

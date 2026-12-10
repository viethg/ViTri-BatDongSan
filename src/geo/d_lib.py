# geo_d: hàm chung — nạp dữ liệu (chỉ phần CV, chỉ cột cần), mặt nạ độ thưa (như src/w4/duong_cong_thua.py), chạy mô hình, k của bộ mã hóa,
# bootstrap theo nhóm đơn vị (R², trung vị có trọng số, trung bình có trọng số).
import sys, math
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/geo")
import unicodedata
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import GroupKFold
from eval_lib import LocationEncoder, _shrink, SEED, ROOT
from p1_model_lib import PARAMS_V4

PARAMS = {**PARAMS_V4, "n_jobs": 4}
MUC = [1.0, 0.25, 0.10, 0.02]
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
COT_DF = ["id", "y", "area", "property_type_name", "quan", "phuong", "don_vi", "published_at", "house_direction"]   # không name, description


# ---------- TP. HCM, Hà Nội (bộ HF): dựng b bằng đúng đoạn code của src/w4/hcm_mo_hinh.py (như hn_mo_hinh.py), đọc có lọc ----------
def nap_hf(tp, fold_col="fold_don_vi_s42"):
    src = open(ROOT / "src/w4/hcm_mo_hinh.py", encoding="utf-8").read()
    dung = src[src.index("d = pd.read_parquet"):src.index("def loc(tr, te, nhom):")]
    dung = dung.replace('say(f"Phần CV', '_ = (f"Phần CV').replace('say(f"h1:', '_ = (f"h1:')
    f_folds = "results/w4/hcm_folds.parquet"
    if tp == "hn":
        for a, b_ in [("data/processed/df_scope_hcm.parquet", "data/processed/df_scope_hn.parquet"), ("results/w4/hcm_folds.parquet", "results/w4/hn/hn_folds.parquet"),
                      ("results/w4/hcm_groups.parquet", "results/w4/hn/hn_groups.parquet"), ("data/interim/hcm_tab_features.parquet", "data/interim/hn_tab_features.parquet")]:
            assert dung.count(a) == 1, a; dung = dung.replace(a, b_)
        f_folds = "results/w4/hn/hn_folds.parquet"
    t = pd.read_parquet(ROOT / f_folds, columns=["id", "tap"])
    ids = t.id[t.tap == "cv"].tolist(); del t

    class _PD:                                   # pandas, nhưng read_parquet chỉ nạp dòng phần CV (và chỉ cột cần của df_scope)
        def __getattr__(self, k):
            return getattr(pd, k)
        def read_parquet(self, path, *a, **kw):
            cols = COT_DF if "df_scope" in str(path) else None
            return pd.read_parquet(path, columns=cols, filters=[("id", "in", ids)])
    g = {"np": np, "pd": _PD(), "ROOT": ROOT, "NFC": NFC, "BO": ["co_mat_tien", "co_khu_do_thi"]}
    exec("from features import V1, V2, CAT_P1\n" + dung, g)
    b, F, y, H2 = g["b"], g["F"], g["y"], g["H2"]
    assert len(b) == len(ids) and (F.tap == "cv").all()
    assert "co_gan_bien" in H2
    L0 = [c for c in H2 if c != "co_gan_bien"]
    return b, y, F[fold_col].values, {"L0": (L0, False), "K1": (L0, True), "K5": (H2, True)}


def loc_hf(b, y, trk, te):
    """Như loc() của hcm_mo_hinh.py: mức giá khu vực trong fold, fold trong theo nhóm đơn vị, chỉ trên phần học đã cắt."""
    grp = b.nhom_don_vi.values
    sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(trk)), groups=grp[trk])
    parts = [LocationEncoder().fit(b.iloc[trk[a]], y[trk[a]]).transform(b.iloc[trk[c]]) for a, c in sp]
    return pd.concat(parts).loc[b.index[trk]], LocationEncoder().fit(b.iloc[trk], y[trk]).transform(b.iloc[te])


# ---------- TP. HCM bộ Kaggle (như kg6 / geo_c) ----------
def nap_kg(fold_seed=SEED):
    from c_lib import nap_cv, khung, gan_vi_tri, BASE, VIMO
    b = nap_cv()
    X, y = khung(b)
    o = pd.read_parquet("data/interim/kaggle/kg5_osm_E.parquet", filters=[("listing_id", "in", b.listing_id.tolist())])
    o = o.set_index("listing_id").loc[b.listing_id.values].reset_index()
    for c in VIMO:
        o[c] = b[c].values
    OSMC = [c for c in o.columns if c not in ["listing_id"] + VIMO]          # x, y_utm + 28 OSM
    cXY = gan_vi_tri(X, o[["x", "y_utm"]], "E", ["x", "y_utm"])
    cE = gan_vi_tri(X, o, "E", OSMC); cEp = gan_vi_tri(X, o, "E", OSMC, vimo=True)
    c28 = [c for c in cE if c not in cXY]
    L0 = BASE["B+D"]
    MH = {"L0": (L0, False), "K1": (L0, True), "K2": (L0 + cXY, False), "K3": (L0 + c28, False), "K5": (L0 + cEp, True)}
    FOLDS = list(GroupKFold(5, shuffle=True, random_state=fold_seed).split(np.arange(len(b)), groups=b.unit.values))   # chỉ lần chia ngoài đổi seed
    fold = np.empty(len(b), int)
    for f, (tr, te) in enumerate(FOLDS):
        fold[te] = f
    b = b.rename(columns={"listing_id": "id"})
    b["nhom_don_vi"] = b.unit.values
    return b, X, y, fold, MH


def te_phuong_kg(b, y, trk, te):
    """Như te_phuong của kg6 (mức giá phường, _shrink, fold trong theo đơn vị), trên phần học đã cắt."""
    unit, ph = b.unit.values, b.phuong.values
    def enc_fit(p, yy):
        mu = yy.mean(); return mu, _shrink(yy - mu, p)
    def enc_apply(m, p):
        mu, mp = m; return mu + pd.Series(p).map(mp).fillna(0).values
    out_tr = np.empty(len(trk))
    for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(trk, groups=unit[trk]):
        out_tr[c] = enc_apply(enc_fit(ph[trk[a]], y[trk[a]]), ph[trk[c]])
    return out_tr, enc_apply(enc_fit(ph[trk], y[trk]), ph[te])


# ---------- độ thưa ----------
def giu(grp, p, seed=42):
    """Như duong_cong_thua.giu: giữ ⌈p·K⌉ nhóm đầu của hoán vị default_rng(seed) trên thứ tự xuất hiện."""
    uniq = pd.unique(grp); K = len(uniq)
    perm = np.random.default_rng(seed).permutation(K)
    return np.isin(grp, uniq[perm[:math.ceil(p * K)]]), math.ceil(p * K), K


def mo_ta_muc(b, fold, keep):
    tr_n, ph_n, mo_coi = [], [], 0
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        trk = tr[keep[tr]]; ph = set(b.phuong.values[trk])
        tr_n.append(len(trk)); ph_n.append(len(ph)); mo_coi += int((~np.isin(b.phuong.values[te], list(ph))).sum())
    return dict(tin_hoc_min=min(tr_n), tin_hoc_max=max(tr_n), phuong_co_tin_hoc_min=min(ph_n), phuong_co_tin_hoc_max=max(ph_n),
                so_phuong=b.phuong.nunique(), tin_kt_phuong_khong_con_tin_hoc=mo_coi)


# ---------- k của cấp phường trong bộ mã hóa ----------
def k_cua(res, grp):
    """Chép phần ước phương sai của _shrink: trọng số co của nhóm n tin = n/(n+k), k = s2w/between."""
    s = pd.DataFrame({"r": res, "g": grp}).groupby("g").r.agg(["mean", "count", "var"])
    dfw = (s["count"] - 1).clip(lower=0)
    s2w = (s["var"].fillna(0) * dfw).sum() / max(dfw.sum(), 1)
    between = max(np.average(s["mean"] ** 2, weights=s["count"]) - (s2w * len(s) / s["count"].sum()), 1e-6)
    return s2w / between


def k_phuong_loc(quan, phuong, y):
    """LocationEncoder: phần dư sau cấp quận → k ở cấp phường."""
    r = y - y.mean()
    m = _shrink(r, quan)
    r = r - pd.Series(quan).map(m).fillna(0).values
    return k_cua(r, phuong)


# ---------- bootstrap theo nhóm đơn vị ----------
def trong_so(grp, B=1000, seed=SEED):
    cl = pd.factorize(grp)[0]; KC = cl.max() + 1
    W = np.random.default_rng(seed).multinomial(KC, np.ones(KC) / KC, size=B).astype(np.float64)
    return cl, W


def r2_boot(y, p, cl, W):
    KC = W.shape[1]
    n = np.bincount(cl, minlength=KC); sy = np.bincount(cl, y, KC); syy = np.bincount(cl, y * y, KC)
    N, SY, SYY = W @ n, W @ sy, W @ syy
    return 1 - (W @ np.bincount(cl, (y - p) ** 2, KC)) / (SYY - SY ** 2 / N)


def tb_boot(v, cl, W, mask=None):
    """Trung bình có trọng số của v (trên mask) cho từng lần lặp."""
    KC = W.shape[1]; m = np.ones(len(v), bool) if mask is None else mask
    return (W @ np.bincount(cl[m], v[m], KC)) / (W @ np.bincount(cl[m], minlength=KC))


def tv_boot(v, cl, W, mask=None, lo=50):
    """Trung vị có trọng số của v (trên mask) cho từng lần lặp; chia lô để vừa bộ nhớ."""
    m = np.ones(len(v), bool) if mask is None else mask
    vv, cc = v[m], cl[m]; o = np.argsort(vv); vv, cc = vv[o], cc[o]
    out = []
    for i in range(0, W.shape[0], lo):
        cs = np.cumsum(W[i:i + lo][:, cc].astype(np.float32), 1)
        out.append(vv[(cs >= cs[:, -1:] / 2).argmax(1)])
    return np.concatenate(out)


def chi_so(y, p):
    ape = np.abs(np.exp(p - y) - 1)
    return dict(R2=1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum(), MdAPE=np.median(ape) * 100)

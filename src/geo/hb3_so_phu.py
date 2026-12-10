# geo_hb số phụ: Δ MdAPE khi thêm cột H1 (trong_hanh_lang, kc_truc_m) hoặc H2 (kc_sap_co_m, gan_sap_co_500m, kc_hien_co_cung_cap_m)
#   Đà Nẵng: L3 S1 (như a0_L3: L0 + tọa độ + OSM + mức giá khu vực, V6_PARAMS, n_jobs 3, fold_don_vi_s42); nền tính lại, so a_oof/a0_L3__S1.
#   Bộ thứ hai: E++ (t_lib.khung_epp, fold seed 42, 38.480 tin); nền tính lại, so OOF nền geo_t (t2_oof/nen_s42_f*.npy).
# Lựa chọn (ghi trước): kc_truc_m = NaN khi cách đầu đường băng gần nhất > 10 km; cột H2 chỉ tính trong ranh Đà Nẵng / TP. HCM cũ, ngoài để NaN.
# Ra: results/geo/hb_oof/*.npy|parquet, results/geo/hb_so_phu.csv. Chạy: python src/geo/hb3_so_phu.py
import sys, pickle
sys.path.insert(0, "src/geo")
from hb_lib import *
import hb2_ha_tang as H2

OO = RES + "hb_oof/"; os.makedirs(OO, exist_ok=True)
log = Log(RES + "hb_so_phu_log.txt")
log(f"\n===== hb3 số phụ {time.strftime('%Y-%m-%d %H:%M:%S')} | RAM trống {ram_trong():.1f} GB =====")
HINH = pickle.load(open(GOC + "h1_hinh.pkl", "rb"))


def cot_h1(tp, x, y):
    R = HINH[tp]["R"]; P = np.c_[x, y]; tr = np.zeros(len(P), bool); de = np.full(len(P), np.inf); da = np.full(len(P), np.inf)
    for r in R:
        for E, O in [(r["A"], r["B"]), (r["B"], r["A"])]:
            u = (E - O) / np.linalg.norm(E - O); v = P - E
            doc = v @ u; ng = np.abs(v[:, 0] * u[1] - v[:, 1] * u[0])
            tr |= (doc >= 0) & (doc <= 6000) & (ng <= 500); de = np.minimum(de, np.linalg.norm(v, axis=1)); da = np.minimum(da, ng)
    tr &= ~shapely.contains_xy(HINH[tp]["poly"], x, y)
    return pd.DataFrame({"trong_hanh_lang": tr.astype(float), "kc_truc_m": np.where(de <= 10000, da, np.nan)})


def cot_h2(tp, x, y, trong):
    S, gS, Hh, gH = H2.nap_hinh(tp)
    XY = np.c_[x, y]; u, inv = np.unique(XY[trong], axis=0, return_inverse=True)
    KH = H2.kc_hien_co(u, Hh, gH); kc, cap, kh = H2.cot_sap(u, gS, S.cap.values, KH)
    out = pd.DataFrame({"kc_sap_co_m": np.nan, "gan_sap_co_500m": np.nan, "kc_hien_co_cung_cap_m": np.nan}, index=range(len(x)))
    idx = np.flatnonzero(trong)
    out.loc[idx, "kc_sap_co_m"] = kc[inv.ravel()]; out.loc[idx, "gan_sap_co_500m"] = (kc[inv.ravel()] <= 500).astype(float)
    out.loc[idx, "kc_hien_co_cung_cap_m"] = kh[inv.ravel()]
    return out


rows = []
# ---------------- Đà Nẵng, L3 S1 ----------------
import lightgbm as lgb
from eval_lib import load_p1, iter_folds_p1, location_features_p1, metrics
from features import V2, XY as XYC, OSM_P1, CAT_P1, V6_PARAMS
from n_lib import nap_dn as nap_dn_n, boot, doc_ktc
b = load_p1(with_osm=True, with_sat=False)
for c in CAT_P1:
    b[c] = b[c].astype("category")
y = b.y.values; cv = (b.tap == "cv").values
xy = pd.read_parquet("data/interim/unit_xy_p1.parquet").set_index("scope_row").loc[b.scope_row.values]
X1 = cot_h1("dn", xy.x.values, xy.y_utm.values)
X2 = cot_h2("dn", xy.x.values, xy.y_utm.values, np.isfinite(xy.x.values))
for c in X1.columns:
    b[c] = X1[c].values
for c in X2.columns:
    b[c] = X2[c].values
log(f"Đà Nẵng: trong hành lang (mọi tin CV) {int(b.trong_hanh_lang.values[cv].sum()):,}; gần đường sắp có ≤ 500 m {int(np.nansum(b.gan_sap_co_500m.values[cv])):,}")
L0 = [c for c in V2 if c not in ("co_gan_bien", "co_khu_do_thi")]
P6 = dict(V6_PARAMS, n_jobs=3)
BAN = {"nen": L0 + XYC + OSM_P1, "h1": L0 + XYC + OSM_P1 + list(X1.columns), "h2": L0 + XYC + OSM_P1 + list(X2.columns)}
loc = {}; P = {}
for ten, cols in BAN.items():
    f = f"{OO}dn_{ten}.npy"
    if os.path.exists(f):
        P[ten] = np.load(f); continue
    cho_ram(log, 1.5); t0 = time.time(); p = np.full(len(b), np.nan)
    for k, tr, te in iter_folds_p1(b, "fold_don_vi_s42"):
        if k not in loc:
            loc[k] = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], "don_vi")
        Ltr, Lte = loc[k]
        p[te] = lgb.LGBMRegressor(**P6).fit(b.iloc[tr][cols].join(Ltr), y[tr]).predict(b.iloc[te][cols].join(Lte))
    P[ten] = p[cv]; np.save(f + ".tmp.npy", P[ten]); os.replace(f + ".tmp.npy", f)
    log(f"  dn {ten}: MdAPE {metrics(y[cv], P[ten])['MdAPE_pct']:.3f}% ({time.time() - t0:.0f} s)")
goc = pd.read_parquet("results/geo/a_oof/a0_L3__S1.parquet")
assert (goc.scope_row.values == b.scope_row.values[cv]).all()
log(f"Kiểm tái tạo L3 S1: MdAPE tính lại {metrics(y[cv], P['nen'])['MdAPE_pct']:.3f}% so với đã lưu {metrics(y[cv], goc.pred.values)['MdAPE_pct']:.3f}%; "
    f"lệch dự đoán lớn nhất {np.abs(P['nen'] - goc.pred.values).max():.2e}")
D = nap_dn_n()
M_, Hh = boot(D.df.y.values, D.df.dien_tich.values, D.cum("S1"), P, [("h1", "nen"), ("h2", "nen")])
for (a, c_), h in Hh.items():
    rows.append(dict(tp="Đà Nẵng", mo_hinh="L3 S1", them=a, MdAPE_nen=M_[c_]["MdAPE"], MdAPE_moi=M_[a]["MdAPE"], dMdAPE=h["dMdAPE"],
                     dMdAPE_lo=h["dMdAPE_lo"], dMdAPE_hi=h["dMdAPE_hi"], doc=doc_ktc(h["dMdAPE_lo"], h["dMdAPE_hi"])))
    log(f"  Đà Nẵng + {a}: Δ MdAPE {h['dMdAPE']:+.3f} [{h['dMdAPE_lo']:+.3f}; {h['dMdAPE_hi']:+.3f}]")
del b, loc

# ---------------- bộ thứ hai, E++ ----------------
import r_lib, q_mo_hinh as M, t_lib as T
bq = r_lib.nap_dev()
X, yq, COLS = T.khung_epp(bq)
OE = M.nap_dt(bq, "q1_osm_E.parquet")
Y1 = cot_h1("hcm", OE.x.values, OE.y_utm.values)
Y2 = cot_h2("hcm", OE.x.values, OE.y_utm.values, bq.hcm_cu.values.astype(bool))
for c in Y1.columns:
    X[c] = Y1[c].values
for c in Y2.columns:
    X[c] = Y2[c].values
log(f"Bộ thứ hai: trong hành lang {int(Y1.trong_hanh_lang.sum()):,}; gần đường sắp có ≤ 500 m (TP. HCM cũ) {int(np.nansum(Y2.gan_sap_co_500m)):,}")
FOLDS, TE = M.chia(bq, yq, 42)
PQ = {}
for ten, cols in {"nen": COLS, "h1": COLS + list(Y1.columns), "h2": COLS + list(Y2.columns)}.items():
    f = f"{OO}q_{ten}.npy"
    if os.path.exists(f):
        PQ[ten] = np.load(f); continue
    cho_ram(log, 1.5); t0 = time.time()
    PQ[ten] = M.oof(X, yq, cols, FOLDS, TE); np.save(f + ".tmp.npy", PQ[ten]); os.replace(f + ".tmp.npy", f)
    log(f"  E++ {ten}: MdAPE {M.chi_so(yq, PQ[ten])['MdAPE']:.3f}% ({time.time() - t0:.0f} s)")
g = np.full(len(yq), np.nan)
for k in range(5):
    g[FOLDS[k][1]] = np.load(f"data/interim/geo_t/t2_oof/nen_s42_f{k}.npy")
log(f"Kiểm tái tạo E++: MdAPE tính lại {M.chi_so(yq, PQ['nen'])['MdAPE']:.3f}% so với geo_t {M.chi_so(yq, g)['MdAPE']:.3f}%; lệch dự đoán lớn nhất {np.nanmax(np.abs(PQ['nen'] - g)):.2e}")
for pv, m in [("Gộp", np.ones(len(bq), bool)), ("TP. HCM cũ", bq.hcm_cu.values.astype(bool))]:
    bt = M.Boot(bq.unit.values[m], yq[m])
    for a in ["h1", "h2"]:
        h = M.hieu(yq[m], PQ[a][m], PQ["nen"][m], bt, a); h.pop("_dd")
        rows.append(dict(tp=f"Bộ thứ hai ({pv})", mo_hinh="E++", them=a, MdAPE_nen=M.chi_so(yq[m], PQ["nen"][m])["MdAPE"], MdAPE_moi=M.chi_so(yq[m], PQ[a][m])["MdAPE"],
                         dMdAPE=h["dMdAPE"], dMdAPE_lo=h["dMdAPE_lo"], dMdAPE_hi=h["dMdAPE_hi"], doc=doc_ktc(h["dMdAPE_lo"], h["dMdAPE_hi"])))
        log(f"  {pv} + {a}: Δ MdAPE {h['dMdAPE']:+.3f} [{h['dMdAPE_lo']:+.3f}; {h['dMdAPE_hi']:+.3f}]")
ghi_csv(pd.DataFrame(rows), RES + "hb_so_phu.csv")
log("đã ghi results/geo/hb_so_phu.csv")

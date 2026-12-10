# Vinhomes: thang c0 → c5 (nhật ký V10; SPEC_VIN bản 2 mục 6, S3, S5). Chỉ PHẦN CV; không đụng tập khóa.
#   python src/vin/vin_mo_hinh.py c0c2   → c0, c1, c2 (3 kịch bản + độ nhạy S3)
#   python src/vin/vin_mo_hinh.py c3     → c3 (cần data/interim/vin/vin_osm_pk.parquet)
#   python src/vin/vin_mo_hinh.py c4     → 40 cấu hình (kịch bản chính), cấu hình chọn trên 2 kịch bản phân tích
#   python src/vin/vin_mo_hinh.py c5     → c5 + bộ kiểm rò rỉ
# Kết quả: results/vin/oof/<bậc>__<kịch bản>.parquet, results/vin/vin_thang.csv (ghi thêm), results/vin/log_vin_mo_hinh.txt (ghi thêm)
import ctypes, json, sys, time, hashlib
from pathlib import Path
import numpy as np, pandas as pd, lightgbm as lgb
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
from sklearn.model_selection import GroupKFold
from p1_model_lib import PARAMS_V4
from eval_lib import LocationEncoder
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
SEED = 42
OOF = Path("results/vin/oof"); OOF.mkdir(parents=True, exist_ok=True)
LOG = open("results/vin/log_vin_mo_hinh.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
md5 = lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()
assert md5("data/processed/df_scope_vin.parquet") == "a9f9e266674d165e16f2fa80ab481751" and md5("results/vin/vin_folds.parquet") == "0989688524bc5f40d2d8742f020048d9"

# ---------- dữ liệu ----------
S = pd.read_parquet("data/processed/df_scope_vin.parquet")
F = pd.read_parquet("results/vin/vin_folds.parquet"); assert (F.id.values == S.id.values).all()
for c in [c for c in F.columns if c.startswith("fold_")]: S[c] = F[c].values
cv = (S.tap == "cv").values; ro = (S.ro_pk == 1).values
y = S.y.values
REG = pd.read_parquet("data/interim/vin/vin_regex_features.parquet"); assert (REG.id.values == S.id.values).all()
REGEX = [c for c in REG.columns if c != "id"]
X = pd.DataFrame({"ln_dien_tich": np.log(S.area.values),
                  "so_phong_ngu": pd.to_numeric(S.bedroom_count, errors="coerce").values,
                  "so_phong_tam": pd.to_numeric(S.bathroom_count, errors="coerce").values,
                  "huong_nha": pd.Categorical(S.house_direction.fillna("(trống)")),
                  "huong_ban_cong": pd.Categorical(S.balcony_direction.fillna("(trống)")),
                  "thang_idx": ((S.published_at.dt.year - 2025) * 12 + S.published_at.dt.month - 6).values,
                  "tinh": pd.Categorical(S.tinh)})
X[REGEX] = REG[REGEX].values
C0 = list(X.columns)
TD = pd.read_csv("data/labels/vin/toa_do_phan_khu.csv", encoding="utf-8-sig").set_index("phan_khu")
from pyproj import Transformer
UTM = Transformer.from_crs(4326, 32648, always_xy=True)
la, lo = TD.vi_do.reindex(S.phan_khu).values, TD.kinh_do.reindex(S.phan_khu).values
xx, yy = UTM.transform(np.nan_to_num(lo, nan=0), np.nan_to_num(la, nan=0))
X["x"] = np.where(np.isfinite(la), xx, np.nan); X["y_utm"] = np.where(np.isfinite(la), yy, np.nan)
XY = ["x", "y_utm"]
LOCDF = pd.DataFrame({"quan": S.quan.values, "phuong": S.dai_do_thi.values, "unit_cv": S.phan_khu.values}, index=S.index)
TE = ["te_quan", "te_dt", "te_pk", "n_pk_hoc", "n_dt_hoc", "n_quan_hoc"]   # n_dt_hoc, n_quan_hoc: thêm sau lần 1 (V10, lỗi thiết kế)
OSM = []
if Path("data/interim/vin/vin_osm_pk.parquet").exists():
    O = pd.read_parquet("data/interim/vin/vin_osm_pk.parquet").set_index("phan_khu")
    OSM = [c for c in O.columns if c not in ("kc_metro_m_ii",)]
    for c in OSM + ["kc_metro_m_ii"]: X[c] = O[c].reindex(S.phan_khu).values

# kịch bản: (tin kiểm tra/học, cột fold, nhóm fold trong, cụm bootstrap, tin chỉ học)
gk_nhay = np.where(ro, "pk" + S.nhom_pk.astype(str), "cr:" + S.phan_khu)
KB = {"chinh": dict(m=cv & ro, fold="fold_pk_s42", nhom=S.nhom_pk.values, cum=S.nhom_pk.values, them=None),
      "dt": dict(m=cv, fold="fold_dt", nhom=S.nhom_dt.values, cum=S.nhom_dt.values, them=None),
      "ts": dict(m=cv, fold="fold_ts_s42", nhom=S.nhom_tai_san.values, cum=S.phan_khu.values, them=None),
      "nhay": dict(m=cv & ro, fold="fold_pk_s42", nhom=gk_nhay, cum=S.nhom_pk.values, them=cv & ~ro)}

def folds(k):
    d = KB[k]; v = S[d["fold"]].values
    for f in sorted(np.unique(v[d["m"]])):
        te = np.flatnonzero(d["m"] & (v == f)); tr = np.flatnonzero(d["m"] & (v != f))
        if d["them"] is not None: tr = np.union1d(tr, np.flatnonzero(d["them"]))
        assert cv[tr].all() and cv[te].all()
        yield f, tr, te

def dem(fit, app):
    """số tin của tập khớp cùng đại đô thị, cùng tỉnh|quận với từng tin áp dụng"""
    o = pd.DataFrame(index=LOCDF.index[app])
    for col, ten in [("phuong", "n_dt_hoc"), ("quan", "n_quan_hoc")]:
        o[ten] = LOCDF[col].iloc[app].map(LOCDF[col].iloc[fit].value_counts()).fillna(0).values
    return o

_te = {}
def te_feats(k, f, tr, te):
    if (k, f) not in _te:
        g = KB[k]["nhom"][tr]; parts = []
        for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=g):
            parts.append(LocationEncoder().fit(LOCDF.iloc[tr[a]], y[tr[a]]).transform(LOCDF.iloc[tr[c]]))
        cnt_parts = []
        for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=g):
            cnt_parts.append(dem(tr[a], tr[c]))
        A = pd.concat(parts).loc[LOCDF.index[tr]]; B = LocationEncoder().fit(LOCDF.iloc[tr], y[tr]).transform(LOCDF.iloc[te])
        CA = pd.concat(cnt_parts).loc[LOCDF.index[tr]]; CB = dem(tr, te)
        ren = dict(zip(["te_quan", "te_phuong", "te_unit", "n_unit_train"], TE[:4]))
        a_, b_ = np.c_[A.rename(columns=ren)[TE[:4]].values, CA.values], np.c_[B.rename(columns=ren)[TE[:4]].values, CB.values]
        for M_ in (a_, b_):                       # sửa lần 2 (V10): cấp không có tin trong tập khớp → NaN, không dùng mức dự phòng của cấp cha
            for i_te, i_n in [(0, 5), (1, 4), (2, 3)]: M_[M_[:, i_n] == 0, i_te] = np.nan
        _te[(k, f)] = (a_, b_)
    return _te[(k, f)]

TXT = {}   # (k, f) → (điểm tin học, điểm tin kiểm tra); điền ở chế độ c5
def chay(k, cols, params, te_on, txt=None):
    p = np.full(len(S), np.nan)
    for f, tr, te in folds(k):
        Xtr, Xte = X.iloc[tr][cols].reset_index(drop=True), X.iloc[te][cols].reset_index(drop=True)
        if te_on:
            a, b = te_feats(k, f, tr, te); Xtr[TE] = a; Xte[TE] = b
        if txt is not None:
            a, b = txt[(k, f)]; Xtr["diem_van_ban"] = a; Xte["diem_van_ban"] = b
        p[te] = lgb.LGBMRegressor(**params).fit(Xtr, y[tr]).predict(Xte)
    m = KB[k]["m"]; assert np.isfinite(p[m]).all() and np.isnan(p[~m]).all()
    return p

# ---------- độ đo, bootstrap ----------
def W_of(k):
    c = pd.factorize(KB[k]["cum"][KB[k]["m"]])[0]; K = c.max() + 1
    return np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, c]
_W = {}
def r2w(yy, pp, W):
    sw = W.sum(1); my = (W * yy).sum(1) / sw
    return 1 - (W * (yy - pp) ** 2).sum(1) / (W * (yy[None, :] - my[:, None]) ** 2).sum(1)
def wq(v, W, q=0.5):
    o = np.argsort(v); v, W = v[o], W[:, o]; c = np.cumsum(W, 1); c /= c[:, -1:]
    return v[np.minimum((c < q).sum(1), len(v) - 1)]
def do(k, p):
    m = KB[k]["m"]; yy, pp = y[m], p[m]; e = np.exp(pp - yy) - 1; a = np.abs(e)
    if k not in _W: _W[k] = W_of(k)
    W = _W[k]; R = r2w(yy, pp, W); md = wq(a, W) * 100; p10 = (W * (a < 0.10)).sum(1) / W.sum(1) * 100
    return dict(n=int(m.sum()), R2=1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum(), R2_lo=np.percentile(R, 2.5), R2_hi=np.percentile(R, 97.5),
                MdAPE=np.median(a) * 100, MdAPE_lo=np.percentile(md, 2.5), MdAPE_hi=np.percentile(md, 97.5), MdPE=np.median(e) * 100,
                PPE10=(a < 0.10).mean() * 100, PPE10_lo=np.percentile(p10, 2.5), PPE10_hi=np.percentile(p10, 97.5), PPE20=(a < 0.20).mean() * 100,
                MAE=np.abs(np.exp(pp) - np.exp(yy)).mean(), RMSE_log=np.sqrt(((yy - pp) ** 2).mean())), R
def luu(bac, k, p, note=""):
    m = KB[k]["m"]
    pd.DataFrame({"id": S.id.values[m], "y": y[m], "pred": p[m]}).to_parquet(OOF / f"{bac}__{k}.parquet")
    r, R = do(k, p)
    row = dict(thoi_diem=time.strftime("%Y-%m-%d %H:%M"), bac=bac, kich_ban=k, **r, ghi_chu=note)
    f = Path("results/vin/vin_thang.csv"); pd.DataFrame([row]).to_csv(f, mode="a", header=not f.exists(), index=False, encoding="utf-8-sig")
    say(f"  {bac:6s} [{k:5s}] n {r['n']:,} | MdAPE {r['MdAPE']:.2f}% [{r['MdAPE_lo']:.2f}; {r['MdAPE_hi']:.2f}] | MdPE {r['MdPE']:+.2f}% | PPE10 {r['PPE10']:.1f}% "
        f"[{r['PPE10_lo']:.1f}; {r['PPE10_hi']:.1f}] | PPE20 {r['PPE20']:.1f}% | MAE {r['MAE']:.2f} tr/m² | R² {r['R2']:.4f} [{r['R2_lo']:.4f}; {r['R2_hi']:.4f}] | RMSE log {r['RMSE_log']:.4f}")
    return R
def so(ten, k, Ra, Rb, pa, pb, nguong, loai):
    m = KB[k]["m"]; yy = y[m]
    d = (1 - ((yy - pa[m]) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()) - (1 - ((yy - pb[m]) ** 2).sum() / ((yy - yy.mean()) ** 2).sum())
    lo, hi = np.percentile(Ra - Rb, [2.5, 97.5])
    if loai == "QĐ":
        kl = ("GIỮ" if d >= nguong else "KTC trên 0 nhưng ΔR² < 0,005 → không giữ") if lo > 0 else ("làm kém → không giữ" if hi < 0 else "KTC chứa 0 → không giữ")
    else: kl = "(phân tích) " + ("trên 0" if lo > 0 else "dưới 0" if hi < 0 else "chứa 0")
    say(f"  {loai} {ten} [{k}]: ΔR² {d:+.4f} [{lo:+.4f}; {hi:+.4f}] → {kl}")
    f = Path("results/vin/vin_so_sanh.csv")
    pd.DataFrame([dict(thoi_diem=time.strftime("%Y-%m-%d %H:%M"), so_sanh=ten, kich_ban=k, loai=loai, dR2=d, dR2_lo=lo, dR2_hi=hi, ket_luan=kl)]).to_csv(
        f, mode="a", header=not f.exists(), index=False, encoding="utf-8-sig")
    return kl.startswith("GIỮ")
def doc(bac, k):
    o = pd.read_parquet(OOF / f"{bac}__{k}.parquet"); p = np.full(len(S), np.nan); p[np.flatnonzero(KB[k]["m"])] = o.pred.values
    assert (o.id.values == S.id.values[KB[k]["m"]]).all(); return p
def trang_thai():
    f = Path("results/vin/vin_trang_thai.json"); return json.load(open(f, encoding="utf-8")) if f.exists() else {}
def ghi_tt(d):
    t = trang_thai(); t.update(d); json.dump(t, open("results/vin/vin_trang_thai.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
KBS = ["chinh", "dt", "ts", "nhay"]
CHE_DO = sys.argv[1]
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | vin_mo_hinh.py {CHE_DO} =====")
say(f"Phần CV: {int(cv.sum()):,} tin; kịch bản chính {int(KB['chinh']['m'].sum()):,}; cột c0 ({len(C0)}): {', '.join(C0)}")

if CHE_DO == "c0c2":
    P, R = {}, {}
    for bac, cols, te_on in [("c0", C0, False), ("c1", C0, True)]:
        for k in KBS:
            t0 = time.time(); P[(bac, k)] = chay(k, cols, PARAMS_V4, te_on); R[(bac, k)] = luu(bac, k, P[(bac, k)], f"{time.time() - t0:.0f}s")
    say("Phép so:")
    g1 = so("c1 − c0", "chinh", R[("c1", "chinh")], R[("c0", "chinh")], P[("c1", "chinh")], P[("c0", "chinh")], 0.0, "QĐ")
    base1 = "c1" if g1 else "c0"
    for k in KBS:   # c2 dựng trên bậc giữ gần nhất (luật V10; sửa 29/11: bản trước luôn dựng trên c1)
        t0 = time.time(); P[("c2", k)] = chay(k, C0 + XY, PARAMS_V4, g1); R[("c2", k)] = luu("c2", k, P[("c2", k)], f"nền {base1}; {time.time() - t0:.0f}s")
    g2 = so(f"c2 − {base1}", "chinh", R[("c2", "chinh")], R[(base1, "chinh")], P[("c2", "chinh")], P[(base1, "chinh")], 0.005, "QĐ")
    for k in ["dt", "ts"]:
        so("c1 − c0", k, R[("c1", k)], R[("c0", k)], P[("c1", k)], P[("c0", k)], 0, "PT")
        so(f"c2 − {base1}", k, R[("c2", k)], R[(base1, k)], P[("c2", k)], P[(base1, k)], 0, "PT")
    ghi_tt({"c1_giu": bool(g1), "c2_giu": bool(g2), "nen_c3": "c2" if g2 else base1, "te_on": bool(g1), "xy_on": bool(g2)})
    say(f"Nền của c3: {'c2' if g2 else base1}")
def cot_nen(tt, bac):
    """cột và cờ mức giá khu vực của bậc giữ gần nhất trước `bac`"""
    cols = list(C0) + (XY if tt.get("xy_on") else [])
    if bac in ("c4", "c5") and tt.get("c3_giu"): cols += OSM
    return cols, bool(tt.get("te_on"))

if CHE_DO == "c3":
    tt = trang_thai(); assert OSM, "chưa có vin_osm_pk.parquet"
    nen = tt["nen_c3"]; cols, te_on = cot_nen(tt, "c3")
    say(f"c3 = {nen} + {len(OSM)} cột OSM (kc_metro_m bản (i)); nền {nen}")
    P, R = {}, {}
    for k in KBS:
        P[k] = chay(k, cols + OSM, PARAMS_V4, te_on); R[k] = luu("c3", k, P[k], f"nền {nen}")
    Rb = {k: do(k, doc(nen, k))[1] for k in KBS}
    g = so(f"c3 − {nen}", "chinh", R["chinh"], Rb["chinh"], P["chinh"], doc(nen, "chinh"), 0.005, "QĐ")
    for k in ["dt", "ts"]: so(f"c3 − {nen}", k, R[k], Rb[k], P[k], doc(nen, k), 0, "PT")
    cols_ii = cols + [c for c in OSM if c != "kc_metro_m"] + ["kc_metro_m_ii"]
    p2 = chay("chinh", cols_ii, PARAMS_V4, te_on); R2 = luu("c3_metro_ii", "chinh", p2, "độ nhạy: mọi ga, kể cả quy hoạch")
    so("c3_metro_ii − c3 (độ nhạy)", "chinh", R2, R["chinh"], p2, P["chinh"], 0, "PT-mô tả")
    ghi_tt({"c3_giu": bool(g), "nen_c4": "c3" if g else nen})
    say(f"Nền của c4: {'c3' if g else nen}")

if CHE_DO == "c4":
    tt = trang_thai(); nen = tt["nen_c4"]; cols, te_on = cot_nen(tt, "c4")
    CF = pd.read_csv("results/w2/p1_v6_cauhinh.csv", encoding="utf-8-sig")
    par = lambda r: dict(n_estimators=int(r.n_estimators), learning_rate=float(r.learning_rate), num_leaves=int(r.num_leaves), min_child_samples=int(r.min_child_samples),
                         subsample=float(r.subsample), subsample_freq=1, colsample_bytree=float(r.colsample_bytree), reg_lambda=float(r.reg_lambda), random_state=SEED, n_jobs=8, verbose=-1)
    say(f"c4: 40 cấu hình trên cột của {nen} ({len(cols)} cột, mức giá khu vực {'có' if te_on else 'không'})")
    rows = []
    for r in CF.itertuples():
        t0 = time.time(); pp = chay("chinh", cols, par(r), te_on); m = KB["chinh"]["m"]
        r2 = 1 - ((y[m] - pp[m]) ** 2).sum() / ((y[m] - y[m].mean()) ** 2).sum()
        rows.append(dict(cau_hinh=r.cau_hinh, R2=r2, MdAPE=np.median(np.abs(np.exp(pp[m] - y[m]) - 1)) * 100, giay=time.time() - t0))
        say(f"    {r.cau_hinh}: R² {r2:.4f} | MdAPE {rows[-1]['MdAPE']:.2f}% | {rows[-1]['giay']:.0f} s")
        pd.DataFrame(rows).to_csv("results/vin/vin_c4_40.csv", index=False, encoding="utf-8-sig")
    best = max(rows, key=lambda d: d["R2"])["cau_hinh"]; pb = par(CF[CF.cau_hinh == best].iloc[0])
    say(f"  Chọn {best} (R² cao nhất ở kịch bản chính; số này lạc quan vì chọn trên chính nó)")
    P, R = {}, {}
    for k in KBS: P[k] = chay(k, cols, pb, te_on); R[k] = luu("c4", k, P[k], f"{best}; nền {nen}")
    Rb = {k: do(k, doc(nen, k))[1] for k in KBS}
    g = so(f"c4 − {nen}", "chinh", R["chinh"], Rb["chinh"], P["chinh"], doc(nen, "chinh"), 0.0, "QĐ")
    for k in ["dt", "ts"]: so(f"c4 − {nen}", k, R[k], Rb[k], P[k], doc(nen, k), 0, "PT")
    ghi_tt({"c4_giu": bool(g), "c4_cau_hinh": best, "c4_params": pb, "nen_c5": "c4" if g else nen})
    say(f"Nền của c5: {'c4' if g else nen}")

if CHE_DO == "c5":
    import re, w6_7e_lib as W7
    from sklearn.linear_model import Ridge
    tt = trang_thai(); nen = tt["nen_c5"]; cols, te_on = cot_nen(tt, "c5")
    params = tt["c4_params"] if tt.get("c4_giu") else PARAMS_V4
    VB = pd.read_parquet("cache/vin/van_ban_che.parquet").set_index("id")
    txt = np.full(len(S), "", dtype=object); txt[cv] = VB.van_ban.reindex(S.id.values[cv]).values
    assert all(isinstance(t, str) and t for t in txt[cv])
    CO6 = ["chinh_chu", "ban_gap", "kinh_doanh", "view", "phap_ly_yeu", "dong_tien"]
    def co(tx):
        for c in CO6: X[f"dc_{c}"] = [1.0 if re.search(W7.CO[c][1], t) else 0.0 for t in tx]
    co(txt); DC = [f"dc_{c}" for c in CO6]
    say(f"c5 = {nen} + điểm Ridge TF-IDF (7e, lồng trong fold) + 6 cờ; tham số {('c4 ' + tt.get('c4_cau_hinh', '')) if tt.get('c4_giu') else 'PARAMS_V4'}; "
        "tỉ lệ cờ (phần CV): " + ", ".join(f"{c} {X[c].values[cv].mean():.1%}" for c in DC))
    def diem(k, txt_):
        out = {}; b = pd.DataFrame({"nhom_don_vi": KB[k]["nhom"]})
        for f, tr, te in folds(k): out[(k, f)] = W7.diem_mot(b, txt_, y, tr, te)
        return out
    P, R = {}, {}
    for k in KBS:
        t0 = time.time(); T5 = diem(k, txt); P[k] = chay(k, cols + DC, params, te_on, txt=T5); R[k] = luu("c5", k, P[k], f"nền {nen}; {time.time() - t0:.0f}s")
    Rb = {k: do(k, doc(nen, k))[1] for k in KBS}
    mm = KB["chinh"]["m"]; r2 = lambda pp: 1 - ((y[mm] - pp[mm]) ** 2).sum() / ((y[mm] - y[mm].mean()) ** 2).sum()
    dR = r2(P["chinh"]) - r2(doc(nen, "chinh"))
    say("Bộ kiểm rò rỉ (mô tả):")
    vec = W7.tfidf(); Xt = vec.fit_transform(txt[mm]); rg = Ridge(alpha=3.0).fit(Xt, y[mm])
    voc = np.array(vec.get_feature_names_out()); o = np.argsort(rg.coef_); df_ = np.asarray((Xt > 0).sum(0)).ravel()
    CT = pd.DataFrame([dict(chieu=c, cum=voc[i], he_so=rg.coef_[i], so_tin=int(df_[i])) for c, idx in [("âm", o[:30]), ("dương", o[::-1][:30])] for i in idx])
    CT.to_csv("results/vin/vin_c5_cum_tu.csv", index=False, encoding="utf-8-sig")
    say("  (1) 30 cụm dương lớn nhất: " + "; ".join(CT[CT.chieu == "dương"].cum))
    say("      30 cụm âm lớn nhất: " + "; ".join(CT[CT.chieu == "âm"].cum))
    say(f"      cụm còn chữ số: {int(CT.cum.str.contains(r'[0-9]').sum())}")
    fv = S.fold_pk_s42.values; tm = pd.DataFrame({"t": txt[mm], "f": fv[mm]})
    nf = tm.groupby("t").f.nunique()
    say(f"  (2) văn bản đã che giống hệt trải ≥ 2 fold: {int((nf > 1).sum())} văn bản, {int(tm.t.isin(nf.index[nf > 1]).sum())} tin")
    vc = tm.t.value_counts(); mau = tm.t.isin(vc.index[vc >= 5]).values
    keep = np.flatnonzero(mm)[~mau]; yk = y[keep]
    r2k = lambda pp: 1 - ((yk - pp[keep]) ** 2).sum() / ((yk - yk.mean()) ** 2).sum()
    say(f"  (3) tin mẫu (văn bản lặp ≥ 5 lần): {int(mau.sum())} tin ({mau.mean():.1%}); bỏ khỏi phép chấm: ΔR² c5 − {nen} = {r2k(P['chinh']) - r2k(doc(nen, 'chinh')):+.4f} (toàn bộ: {dR:+.4f})")
    rng = np.random.default_rng(SEED); txt_g = txt.copy()
    for f in np.unique(fv[mm]):
        ii = np.flatnonzero(mm & (fv == f)); txt_g[ii] = txt[ii[rng.permutation(len(ii))]]
    Tg = diem("chinh", txt_g); co(txt_g)
    pg = chay("chinh", cols + DC, params, te_on, txt=Tg); luu("c5_gia", "chinh", pg, "phép giả: văn bản xáo trong fold")
    co(txt)
    dg = r2(pg) - r2(doc(nen, "chinh"))
    say(f"  (4) phép giả: ΔR² (c5 giả − {nen}) = {dg:+.4f} → {'ĐẠT' if abs(dg) <= 0.002 else 'KHÔNG ĐẠT'} (ngưỡng |ΔR²| ≤ 0,002)")
    if dR > 0.02: say("  ΔR² c5 > 0,02: theo luật, kiểm rò rỉ (1)–(4) ở trên trước khi áp luật giữ.")
    g = so(f"c5 − {nen}", "chinh", R["chinh"], Rb["chinh"], P["chinh"], doc(nen, "chinh"), 0.005, "QĐ")
    for k in ["dt", "ts"]: so(f"c5 − {nen}", k, R[k], Rb[k], P[k], doc(nen, k), 0, "PT")
    ghi_tt({"c5_giu": bool(g), "c5_gia_dR2": float(dg), "bac_cuoi": "c5" if g else nen})
    say(f"Bậc cuối: {'c5' if g else nen}")
LOG.close()

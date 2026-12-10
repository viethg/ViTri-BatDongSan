# Thư viện chung luồng geo_a (docs/giao_viec/20261205_geo_a.md; nhật ký docs/geo/NHAT_KY_geo_a.md).
# Nhà đất Đà Nẵng, CHỈ PHẦN CV (tập kiểm tra cuối: chỉ cột tap của load_p1 để loại).
# Bốn kịch bản: S1 đơn vị chưa thấy, S2 phường chưa thấy, S3_10 / S3_02 độ thưa (giữ 10% / 2% nhóm đơn vị trong phần học).
# Mọi đầu ra ghi tạm rồi os.replace; có rồi thì đọc lại (chạy tiếp được khi máy tắt).
import sys, os, json, time, math, hashlib, re, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd
from eval_lib import load_p1, iter_folds_p1, location_features_p1, metrics, git_commit, md5_file, SEED, ROOT
from features import V2, V6, XY, OSM_P1, SAT_P1, CAT_P1, V6_PARAMS

THU = os.environ.get("GEO_THU") == "1"          # chạy thử: 1 fold, mẫu nhỏ, 30 cây, đầu ra ở results/geo/a_thu/
OUT = ROOT / "results/geo"; OUT_THU = OUT / "a_thu"
OOF = (OUT_THU if THU else OUT) / "a_oof"; DIEM = (OUT_THU if THU else OUT) / "a_diem"
KQ = OUT_THU if THU else OUT                      # nơi ghi bảng kết quả a*.csv
for _d in (OUT, OOF, DIEM, KQ):
    _d.mkdir(parents=True, exist_ok=True)
PARAMS = dict(V6_PARAMS, n_jobs=6)
if THU:
    PARAMS["n_estimators"] = 30
VT = ["co_gan_bien", "co_khu_do_thi"]
L0 = [c for c in V2 if c not in VT]; assert len(L0) == 22
TXT = [f"txt_{i:02d}" for i in range(32)]
KB = {"S1": dict(col="fold_don_vi_s42", scheme="don_vi", muc=1.0, ten="S1 có lịch sử giá (đơn vị chưa thấy)"),
      "S2": dict(col="fold_phuong", scheme="phuong", muc=1.0, ten="S2 khu chưa có tin (phường chưa thấy)"),
      "S3_10": dict(col="fold_don_vi_s42", scheme="don_vi", muc=0.10, ten="S3 độ thưa 10%"),
      "S3_02": dict(col="fold_don_vi_s42", scheme="don_vi", muc=0.02, ten="S3 độ thưa 2%")}
NHOM_KB = {"don_vi": "nhom_don_vi", "phuong": "phuong"}


def ghi_parquet(df, path, meta=None):
    path = os.fspath(path); tmp = path + ".tmp"
    df.to_parquet(tmp, index=False); os.replace(tmp, path)
    if meta is not None:
        ghi_json(meta, path + ".json")


def ghi_json(obj, path):
    path = os.fspath(path); tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=str)
    os.replace(tmp, path)


def ghi_csv(df, path):
    path = os.fspath(path); tmp = path + ".tmp"
    df.to_csv(tmp, index=False, encoding="utf-8-sig"); os.replace(tmp, path)


class Log:
    def __init__(self, path):
        self.f = open(path, "a", encoding="utf-8")
    def __call__(self, *a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=self.f, flush=True)


class Du:
    """Dữ liệu dùng chung: b (mọi tin, thứ tự load_p1), y, mặt nạ cv; văn bản đã che, vector câu, 15 cột điều chế (chỉ phần CV)."""
    def __init__(self, sat=True):
        b = load_p1(with_osm=True, with_sat=sat)
        for c in CAT_P1:
            b[c] = b[c].astype("category")
        self.b, self.y = b, b.y.values
        self.cv = (b.tap == "cv").values; assert self.cv.sum() == 43187
        self.bcv = b[self.cv].reset_index(drop=True); self.yc = self.y[self.cv]
        self.uniq = pd.unique(b.nhom_don_vi.values[self.cv]); self.K = len(self.uniq)
        self._V = self._txt = None; self._loc = {}; self._folds = {}

    # ---------- kịch bản ----------
    def giu(self, p, seed=42):
        """Như duong_cong_thua.giu: giữ ⌈p·K⌉ nhóm đơn vị đầu của hoán vị default_rng(seed)."""
        if p >= 1.0:
            return np.ones(len(self.b), bool)
        perm = np.random.default_rng(seed).permutation(self.K)
        return np.isin(self.b.nhom_don_vi.values, self.uniq[perm[:math.ceil(p * self.K)]])

    def folds(self, kb):
        if kb not in self._folds:
            k = KB[kb]; keep = self.giu(k["muc"])
            F = [(f, tr[keep[tr]], te) for f, tr, te in iter_folds_p1(self.b, k["col"])]
            if THU:
                rng = np.random.default_rng(0); f, tr, te = F[0]
                F = [(f, np.sort(rng.choice(tr, min(len(tr), 4000), replace=False)), np.sort(rng.choice(te, 1500, replace=False)))]
            self._folds[kb] = F
        return self._folds[kb]

    def loc(self, kb, f, tr, te):
        if (kb, f) not in self._loc:
            assert self.cv[tr].all() and self.cv[te].all()
            self._loc[(kb, f)] = location_features_p1(self.b.iloc[tr], self.b.iloc[te], self.y[tr], KB[kb]["scheme"])
        return self._loc[(kb, f)]

    def cum(self, kb):
        """Nhóm bootstrap của kịch bản trên phần CV (S2: phường; còn lại: nhóm đơn vị)."""
        return self.bcv[NHOM_KB[KB[kb]["scheme"]]].values

    # ---------- văn bản ----------
    def V(self):
        if self._V is None:
            vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet", columns=["scope_row"])
            E = np.load(ROOT / "cache/w4/2b_vec_che.npy"); assert E.shape == (len(vb), 768)
            pos = pd.Series(np.arange(len(self.b)), index=self.b.scope_row.values).loc[vb.scope_row.values].values
            V = np.full((len(self.b), 768), np.nan, dtype=np.float32); V[pos] = E
            assert np.isfinite(V[self.cv]).all()
            self._V = V
        return self._V

    def txt(self):
        if self._txt is None:
            vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[self.b.scope_row.values[self.cv]]
            assert (vb.id.values == self.b.id.values[self.cv]).all()
            t = np.array([None] * len(self.b), dtype=object)
            t[self.cv] = [unicodedata.normalize("NFC", s).lower() for s in vb.van_ban.values]
            self._txt = t
        return self._txt

    def them_dc(self):
        import w6_7e_lib as E
        if E.DC_COLS[0] in self.b.columns:
            return E.DC_COLS
        E.kiem_trung()
        DC = E.dieu_che(self.b[self.cv], self.txt()[self.cv])
        for c in E.DC_COLS:
            self.b[c] = np.nan; self.b.loc[self.b.index[self.cv], c] = DC[c].values
        return E.DC_COLS


# ---------- điểm Ridge TF-IDF (cấu hình 7e), nhiều biến thể cột trên cùng một ma trận ----------
def _tfidf():
    from sklearn.feature_extraction.text import TfidfVectorizer
    return TfidfVectorizer(lowercase=True, token_pattern=r"(?u)<số>|<đv>|\b\w+\b", ngram_range=(1, 3), min_df=20, max_df=0.5,
                           max_features=50000, sublinear_tf=True, norm="l2", dtype=np.float32)


def _khop_cham(txt, y, a_idx, c_idx, bien_the, alpha=3.0):
    """bien_the: {tên: None (toàn từ vựng) | ("chi", set cụm) | ("bo", set cụm)}. Trả {tên: điểm của c_idx}."""
    from sklearn.linear_model import Ridge
    vec = _tfidf(); Xa = vec.fit_transform(txt[a_idx]); Xc = vec.transform(txt[c_idx])
    ten = vec.get_feature_names_out(); out = {}
    for k, bt in bien_the.items():
        if bt is None:
            m = np.ones(len(ten), bool)
        else:
            trong = np.isin(ten, list(bt[1]))
            m = trong if bt[0] == "chi" else ~trong
        if m.sum() == 0:
            out[k] = np.full(len(c_idx), float(np.mean(y[a_idx]))); continue
        out[k] = Ridge(alpha=alpha).fit(Xa[:, m], y[a_idx]).predict(Xc[:, m])
    return out


def diem_ridge(D, kb, bien_the, nhan, log=print, xao=False):
    """Điểm Ridge cho mọi fold ngoài của kịch bản: tin học từ 5 fold trong lồng nhau (nhóm của kịch bản), tin kiểm tra từ toàn tin học.
    Lưu mỗi fold ngoài một file results/geo/a_diem/<kb>__<nhan>__f<f>.parquet (cột scope_row, vai_tro, + một cột mỗi biến thể).
    xao=True: phép giả — xáo văn bản giữa các tin trong phần học (seed 42) trước khi khớp.
    Trả {tên biến thể: {f: (s_tr, s_te)}}."""
    from sklearn.model_selection import GroupKFold
    txt, y = D.txt(), D.y; g = D.b[NHOM_KB[KB[kb]["scheme"]]].values
    out = {k: {} for k in bien_the}
    for f, tr, te in D.folds(kb):
        p = DIEM / f"{kb}__{nhan}__f{f}.parquet"
        if p.exists():
            d = pd.read_parquet(p)
            if set(bien_the) <= set(d.columns):
                h, k_ = d[d.vai_tro == "hoc"], d[d.vai_tro == "kiem_tra"]
                assert (h.scope_row.values == D.b.scope_row.values[tr]).all() and (k_.scope_row.values == D.b.scope_row.values[te]).all()
                for k in bien_the:
                    out[k][f] = (h[k].values, k_[k].values)
                continue
        t0 = time.time()
        t_use = txt
        if xao:
            t_use = txt.copy(); rng = np.random.default_rng(SEED); t_use[tr] = txt[tr][rng.permutation(len(tr))]
        s_tr = {k: np.full(len(tr), np.nan) for k in bien_the}
        for a_i, c_i in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=g[tr]):
            r = _khop_cham(t_use, y, tr[a_i], tr[c_i], bien_the)
            for k in bien_the:
                s_tr[k][c_i] = r[k]
        s_te = _khop_cham(t_use, y, tr, te, bien_the)
        d = pd.concat([pd.DataFrame({"scope_row": D.b.scope_row.values[tr], "vai_tro": "hoc", **{k: s_tr[k] for k in bien_the}}),
                       pd.DataFrame({"scope_row": D.b.scope_row.values[te], "vai_tro": "kiem_tra", **{k: s_te[k] for k in bien_the}})])
        assert np.isfinite(d[list(bien_the)].values).all()
        ghi_parquet(d, p, {"kb": kb, "nhan": nhan, "fold": int(f), "bien_the": list(bien_the), "alpha": 3.0, "xao": xao, "git": git_commit()})
        for k in bien_the:
            out[k][f] = (s_tr[k], s_te[k])
        log(f"  Ridge {kb} {nhan} fold {f}: {len(bien_the)} biến thể, {time.time() - t0:.0f} giây")
    return out


def diem_ridge_s1_cu(D):
    """Điểm Ridge v8 đã lưu (cache/w4/7e_diem_ridge__fold_don_vi_s42.parquet)."""
    d = pd.read_parquet(ROOT / "cache/w4/7e_diem_ridge__fold_don_vi_s42.parquet"); out = {}
    for f, tr, te in D.folds("S1"):
        h = d[(d.fold == f) & (d.vai_tro == "hoc")]; k = d[(d.fold == f) & (d.vai_tro == "kiem_tra")]
        assert (h.scope_row.values == D.b.scope_row.values[tr]).all() and (k.scope_row.values == D.b.scope_row.values[te]).all()
        out[f] = (h.diem.values, k.diem.values)
    return out


# ---------- LightGBM theo kịch bản ----------
def chay(D, kb, ten, cols, loc=True, them=(), log=print, ghi_chu=""):
    """OOF (dài như phần CV) của LightGBM. them: danh sách hàm (D, kb, f, tr, te) → (DataFrame học, DataFrame kiểm tra), nối theo thứ tự.
    Có file results/geo/a_oof/<ten>__<kb>.parquet thì đọc lại."""
    import lightgbm as lgb
    p_file = OOF / f"{ten}__{kb}.parquet"
    if p_file.exists():
        d = pd.read_parquet(p_file); assert (d.scope_row.values == D.bcv.scope_row.values).all()
        return d.pred.values
    t0 = time.time(); b = D.b; p = np.full(len(b), np.nan)
    for f, tr, te in D.folds(kb):
        Xtr, Xte = b.iloc[tr][cols], b.iloc[te][cols]
        if loc:
            Ltr, Lte = D.loc(kb, f, tr, te); Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        for h in them:
            Etr, Ete = h(D, kb, f, tr, te); Xtr, Xte = Xtr.join(Etr), Xte.join(Ete)
        p[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, D.y[tr]).predict(Xte)
    pc = p[D.cv]; assert THU or np.isfinite(pc).all()
    mm = np.isfinite(pc); r = metrics(D.yc[mm], pc[mm])
    ghi_parquet(pd.DataFrame({"scope_row": D.bcv.scope_row.values, "y": D.yc, "pred": pc}), p_file,
                {"ten": ten, "kb": kb, "so_cot": int(Xtr.shape[1]), "cot": list(Xtr.columns), "R2": r["R2"], "MdAPE_pct": r["MdAPE_pct"],
                 "params": {k: v for k, v in PARAMS.items()}, "git": git_commit(), "ghi_chu": ghi_chu,
                 "md5": {q: md5_file(q) for q in ["data/processed/df_scope_p1.parquet", "results/w2/folds_p1.parquet", "results/w2/groups_p1.parquet"]}})
    log(f"  {ten:28s} {kb:6s} R² {r['R2']:.4f} MdAPE {r['MdAPE_pct']:.2f}% ({Xtr.shape[1]} cột, {time.time() - t0:.0f} giây)")
    return pc


def h_txt_pca(D, kb, f, tr, te):
    from sklearn.decomposition import PCA
    V = D.V(); pca = PCA(32, random_state=SEED).fit(V[tr])
    return (pd.DataFrame(pca.transform(V[tr]), columns=TXT, index=D.b.index[tr]),
            pd.DataFrame(pca.transform(V[te]), columns=TXT, index=D.b.index[te]))


def h_ridge(S, cot="txt_ridge"):
    """S: {f: (s_tr, s_te)}."""
    def h(D, kb, f, tr, te):
        s_tr, s_te = S[f]
        return pd.DataFrame({cot: s_tr}, index=D.b.index[tr]), pd.DataFrame({cot: s_te}, index=D.b.index[te])
    return h


def h_cot(cols):
    def h(D, kb, f, tr, te):
        return D.b.iloc[tr][cols], D.b.iloc[te][cols]
    return h


def h_vec_pca(E, ten, k=32):
    """E: mảng (dài như b) vector vị trí; PCA k chiều khớp trên tin học của fold."""
    def h(D, kb, f, tr, te):
        from sklearn.decomposition import PCA
        pca = PCA(k, random_state=SEED).fit(E[tr]); c = [f"{ten}_{i:02d}" for i in range(k)]
        return (pd.DataFrame(pca.transform(E[tr]), columns=c, index=D.b.index[tr]),
                pd.DataFrame(pca.transform(E[te]), columns=c, index=D.b.index[te]))
    return h


# ---------- đánh giá: R², MdAPE, PPE10 kèm KTC bootstrap theo nhóm, hiệu theo cặp, p xấp xỉ chuẩn ----------
def danh_gia(yc, cum, P: dict, cap: list, B=1000, seed=SEED):
    """P: {tên: dự đoán (dài như yc)}; cap: [(a, c)] → hiệu a − c. Bootstrap multinomial theo cụm (như bootstrap_r2), seed 42.
    Trả (bảng từng mô hình, bảng hiệu). Không giữ ma trận B × n."""
    from scipy.stats import norm
    cl = pd.factorize(cum)[0]; Kc = cl.max() + 1
    W = np.random.default_rng(seed).multinomial(Kc, np.ones(Kc) / Kc, size=B).astype(float)
    n = np.bincount(cl, minlength=Kc).astype(float); sy = np.bincount(cl, yc, Kc); syy = np.bincount(cl, yc * yc, Kc)
    N, SY, SYY = W @ n, W @ sy, W @ syy; sst = SYY - SY ** 2 / N
    stat, diem = {}, {}
    for k, p in P.items():
        p = np.asarray(p); ape = np.abs(np.exp(p - yc) - 1) * 100
        r2 = 1 - (W @ np.bincount(cl, (yc - p) ** 2, Kc)) / sst
        ppe = (W @ np.bincount(cl, (ape < 10).astype(float), Kc)) / N * 100
        o = np.argsort(ape); ao = ape[o]; clo = cl[o]; md = np.empty(B)
        for i in range(B):
            cw = np.cumsum(W[i][clo]); md[i] = ao[np.searchsorted(cw, cw[-1] / 2)]
        stat[k] = dict(R2=r2, MdAPE=md, PPE10=ppe)
        diem[k] = dict(R2=metrics(yc, p)["R2"], MdAPE=np.median(ape), PPE10=np.mean(ape < 10) * 100)
    M = pd.DataFrame([{"mo_hinh": k, **{f"{m}{s}": v for m in ["R2", "MdAPE", "PPE10"]
                                         for s, v in [("", diem[k][m]), ("_lo", np.percentile(stat[k][m], 2.5)), ("_hi", np.percentile(stat[k][m], 97.5))]}}
                      for k in P])
    rows = []
    for a, c in cap:
        r = dict(so_sanh=f"{a} − {c}", a=a, c=c)
        for m in ["R2", "MdAPE", "PPE10"]:
            d = stat[a][m] - stat[c][m]; dp = diem[a][m] - diem[c][m]; sd = d.std(ddof=1)
            r |= {f"d{m}": dp, f"d{m}_lo": np.percentile(d, 2.5), f"d{m}_hi": np.percentile(d, 97.5),
                  f"p_{m}": float(2 * norm.sf(abs(dp) / sd)) if sd > 0 else (0.0 if dp != 0 else 1.0)}
        rows.append(r)
    return M, pd.DataFrame(rows)


def doc_ktc(lo, hi, tot_hon_khi_duong=True):
    if lo > 0:
        return "có đóng góp" if tot_hon_khi_duong else "làm kém"
    if hi < 0:
        return "làm kém" if tot_hon_khi_duong else "có đóng góp"
    return "không phân biệt được với 0"


def holm(p):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p); adj = np.empty(m); cur = 0.0
    for i, j in enumerate(o):
        cur = max(cur, min(1.0, (m - i) * p[j])); adj[j] = cur
    return adj

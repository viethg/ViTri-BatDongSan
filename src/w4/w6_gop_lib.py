# Gộp khai phá vào v8 (decision_log điểm 354): hàm tạo đặc trưng T06, T07, T08 của phiên khai phá.
# Phần giữa hai dòng mốc NGUYÊN VĂN do src/w4/w6_gop_tao_lib.py sinh bằng ast.get_source_segment từ
# experiments/khai_pha/kp_lib.py và kp_y_tuong.py (không chép tay). kiem_nguyen_van() trích lại và so từng ký tự.
# Khác duy nhất so với khai phá: CACHE (tiêu đề đã che) ở cache/w4/gop/ (tính lại, kiểm hàm che tái tạo văn bản đã che).
import ast, sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.decomposition import PCA, TruncatedSVD
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import Ridge
from sklearn.feature_extraction.text import TfidfVectorizer
from eval_lib import iter_folds_p1, SEED, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L

CACHE = ROOT / "cache/w4/gop"; CACHE.mkdir(parents=True, exist_ok=True)
KP = ROOT / "experiments/khai_pha"
NGUON = [("kp_lib.py", ["Ctx", "fit_predict", "lay_che"]),
         ("kp_y_tuong.py", ["_nho", "tieu_de_che", "TOKEN", "_tfidf", "cot_t06", "cot_ridge_tfidf", "y_cot"])]
Y_IDS = ["T06", "T07", "T08"]
MOC_DAU = "# ===== " + "NGUYÊN VĂN (sinh bởi src/w4/w6_gop_tao_lib.py; không sửa tay) ====="
MOC_CUOI = "# ===== " + "HẾT NGUYÊN VĂN ====="


def trich():
    """Trả đoạn mã nguyên văn: các định nghĩa trong NGUON, rồi Y_KP = {id: y_cot(...)} và COT = {id: hàm cột} của T06–T08."""
    out = []
    for fn, names in NGUON:
        src = (KP / fn).read_text(encoding="utf-8"); tree = ast.parse(src)
        for nm in names:
            nodes = [n for n in tree.body if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == nm)
                     or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == nm for t in n.targets))]
            assert len(nodes) == 1, (fn, nm)
            out.append(ast.get_source_segment(src, nodes[0]))
    src = (KP / "kp_y_tuong.py").read_text(encoding="utf-8"); tree = ast.parse(src)
    calls = {}
    for n in tree.body:
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, "attr", "") == "append":
            c = n.value.args[0]
            if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "y_cot" and c.args[0].value in Y_IDS:
                calls[c.args[0].value] = c
    assert sorted(calls) == Y_IDS
    out.append("Y_KP = {\n" + "".join(f'    "{k}": {ast.get_source_segment(src, calls[k])},\n' for k in Y_IDS) + "}")
    out.append("COT = {\n" + "".join(f'    "{k}": {ast.get_source_segment(src, calls[k].args[5])},\n' for k in Y_IDS) + "}")
    return "\n\n\n".join(out)


def kiem_nguyen_van():
    s = Path(__file__).read_text(encoding="utf-8")
    i = s.index("\n" + MOC_DAU + "\n") + len(MOC_DAU) + 2; j = s.index("\n" + MOC_CUOI + "\n")
    assert s[i:j] == trich(), "đoạn nguyên văn trong w6_gop_lib.py khác mã khai phá"
    return True


# ---------- v8 trong khung Ctx: điểm Ridge 7e đã lưu + 15 cột điều chế ----------
def nap_diem(b, col):
    """cache/w4/7e_diem_ridge__<col>.parquet → {fold: (tr, s_tr, te, s_te)} theo thứ tự iter_folds_p1; kiểm md5 với .json."""
    import json, hashlib
    p = ROOT / f"cache/w4/7e_diem_ridge__{col}.parquet"
    assert hashlib.md5(p.read_bytes()).hexdigest() == json.load(open(str(p) + ".json", encoding="utf-8"))["md5_file"], p
    d = pd.read_parquet(p); out = {}
    for f, tr, te in iter_folds_p1(b, col):
        h = d[(d.fold == f) & (d.vai_tro == "hoc")]; k = d[(d.fold == f) & (d.vai_tro == "kiem_tra")]
        assert (h.scope_row.values == b.scope_row.values[tr]).all() and (k.scope_row.values == b.scope_row.values[te]).all()
        out[f] = (tr, h.diem.values, te, k.diem.values)
    return out


def them_dieu_che(ctx):
    """Thêm 15 cột điều chế của 7e vào ctx.b (phần CV), đúng như w6_7e_ben.py: văn bản đã che, NFC, chữ thường."""
    sys.path.insert(0, str(ROOT / "src/w4")); import w6_7e_lib as E
    E.kiem_trung()
    txt = [unicodedata.normalize("NFC", t).lower() for t in ctx.van_ban[ctx.pos_cv]]
    DC = E.dieu_che(ctx.b.iloc[ctx.pos_cv], txt)
    for c in E.DC_COLS:
        ctx.b[c] = np.nan; ctx.b.loc[ctx.b.index[ctx.pos_cv], c] = DC[c].values
    return E.DC_COLS


def chay_mo_hinh(ctx, col, S=None, dc_cols=None, them=(), params=V6_PARAMS, memo=None):
    """v7 (+ txt_ridge từ S) (+ 15 cột điều chế) (+ các cột COT[t] theo thứ tự `them`). Trả dự đoán theo thứ tự ctx.bcv.
    memo: dict giữ cột COT[t] theo (t, col, fold) để dùng lại giữa các mô hình cùng văn bản (tất định nên không đổi kết quả)."""
    p = np.full(len(ctx.b), np.nan)
    for f, tr, te in iter_folds_p1(ctx.b, col):
        ytr = ctx.ytr(tr)
        Xtr, Xte = ctx.khung(col, f, tr, te)
        if S is not None:
            tr2, s_tr, te2, s_te = S[f]; assert (tr2 == tr).all() and (te2 == te).all()
            Xtr = Xtr.assign(txt_ridge=s_tr); Xte = Xte.assign(txt_ridge=s_te)
        if dc_cols:
            Xtr = Xtr.join(ctx.b.iloc[tr][dc_cols]); Xte = Xte.join(ctx.b.iloc[te][dc_cols])
        for t in them:
            k = (t, col, f)
            if memo is not None and k in memo:
                A, B = memo[k]
            else:
                A, B = COT[t](ctx, col, f, tr, te, ytr)
                if memo is not None: memo[k] = (A, B)
            Xtr = Xtr.join(A); Xte = Xte.join(B)
        p[te] = fit_predict(Xtr, ytr, Xte, params)
    pc = p[ctx.cv]; assert np.isfinite(pc).all()
    return pc


# ===== NGUYÊN VĂN (sinh bởi src/w4/w6_gop_tao_lib.py; không sửa tay) =====
class Ctx:
    """Dữ liệu dùng chung. self._y chỉ được đọc qua tham số ytr của hàm ý tưởng (không truyền y của tin kiểm tra)."""

    def __init__(self):
        self.D, self.V = L.nap()
        self.b = self.D.b
        self.cv = self.D.cv
        self._y = self.D.y
        self.pos_cv = np.flatnonzero(self.cv)
        self.bcv = self.b[self.cv].reset_index(drop=True)
        self._pca = {}
        self._cache = {}
        # văn bản đã che (chỉ phần CV), theo dòng của b; "" ngoài phần CV
        vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet")
        pos = pd.Series(np.arange(len(self.b)), index=self.b.scope_row.values).loc[vb.scope_row.values].values
        assert (self.b.id.values[pos] == vb.id.values).all()
        self.van_ban = np.full(len(self.b), "", dtype=object); self.van_ban[pos] = vb.van_ban.values
        # cột gốc phụ (chỉ phần CV): tiêu đề, mô tả, dự án, chiều sâu, ngày đăng
        S = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["name", "description", "project_name", "house_depth", "published_at", "id"])
        S = S.iloc[self.b.scope_row.values[self.pos_cv]]
        assert (S.id.values == self.b.id.values[self.pos_cv]).all()
        self.goc = pd.DataFrame(index=self.b.index)
        for c in ["name", "description", "project_name", "house_depth", "published_at"]:
            col = pd.Series([None] * len(self.b), index=self.b.index, dtype=object if c != "published_at" else "datetime64[ns]")
            col.iloc[self.pos_cv] = S[c].values
            self.goc[c] = col
        self.goc["house_depth"] = pd.to_numeric(self.goc.house_depth, errors="coerce")

    # ---------- khung v7 ----------
    def pca(self, col, f, tr, te, K):
        k = (col, f, K)
        if k not in self._pca:
            if K == 768:
                self._pca[k] = (self.V[tr], self.V[te])
            else:
                p = PCA(K, random_state=SEED).fit(self.V[tr])
                self._pca[k] = (p.transform(self.V[tr]), p.transform(self.V[te]))
        return self._pca[k]

    def khung(self, col, f, tr, te, K=32, cols=V6, loc=True):
        """X học / X kiểm tra của v7 (K = 32 dùng đúng L.khung). K = 0: không văn bản (v6)."""
        b = self.b
        Ltr, Lte = self.D.loc_feats(col, f, tr, te)
        if K == 32 and loc:
            return L.khung(self.D, self.V, b, cols, tr, te, Ltr, Lte)
        Xtr, Xte = b.iloc[tr][cols], b.iloc[te][cols]
        if loc:
            Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        if K:
            A, B = self.pca(col, f, tr, te, K)
            ten = [f"txt_{i:02d}" for i in range(K)] if K != 768 else [f"vec_{i:03d}" for i in range(768)]
            Xtr = Xtr.join(pd.DataFrame(A, columns=ten, index=b.index[tr]))
            Xte = Xte.join(pd.DataFrame(B, columns=ten, index=b.index[te]))
        return Xtr, Xte

    def ytr(self, tr):
        assert self.cv[tr].all()
        return self._y[tr]

    def tach_trong(self, tr):
        """5 fold trong (vị trí tương đối trong tr), như location_features_p1."""
        import hashlib
        k = ("trong", hashlib.md5(np.ascontiguousarray(tr).tobytes()).hexdigest())
        if k not in self._cache:
            g = self.b.nhom_don_vi.values[tr]
            self._cache[k] = list(GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=g))
        return self._cache[k]

    def long_nhau(self, tr, te, ytr, fit_apply):
        """fit_apply(idx_khop, y_khop, idx_ap) -> mảng (n_ap, m). Trả (A_tr ngoài fold trong, A_te khớp trên toàn tr)."""
        out_tr = None
        for a, c in self.tach_trong(tr):
            v = np.asarray(fit_apply(tr[a], ytr[a], tr[c]), dtype=float)
            v = v.reshape(len(c), -1)
            if out_tr is None:
                out_tr = np.full((len(tr), v.shape[1]), np.nan)
            out_tr[c] = v
        out_te = np.asarray(fit_apply(tr, ytr, te), dtype=float).reshape(len(te), -1)
        return out_tr, out_te


def fit_predict(Xtr, ytr, Xte, params, w=None, init_tr=None):
    m = lgb.LGBMRegressor(**params)
    m.fit(Xtr, ytr, sample_weight=w, init_score=init_tr)
    return m.predict(Xte)


def lay_che():
    """Hàm che số của src/w4/w4_2b_che.py: chỉ lấy import, hằng regex và hàm che (không chạy phần đọc dữ liệu/ghi log của script)."""
    path = ROOT / "src/w4/w4_2b_che.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    keep = []
    het = min(n.lineno for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "b" for t in n.targets))
    for n in [n for n in tree.body if n.lineno < het]:                 # chỉ phần định nghĩa trước `b = load_p1()`
        if isinstance(n, ast.Import) and all(a.name in ("re", "unicodedata", "sys") for a in n.names):
            keep.append(n)
        elif isinstance(n, ast.Assign):
            names = [x for t in n.targets for x in (t.elts if isinstance(t, ast.Tuple) else [t])]
            if all(isinstance(x, ast.Name) and x.id.isupper() and x.id not in ("LOG", "CACHE") for x in names):
                keep.append(n)
        elif isinstance(n, ast.FunctionDef) and n.name == "che":
            keep.append(n)
    ns = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(path), "exec"), ns)
    return ns["che"]


def _nho(ctx, key, fn):
    if key not in ctx._cache:
        ctx._cache[key] = fn()
    return ctx._cache[key]


def tieu_de_che(ctx):
    """Tiêu đề che bằng đúng hàm che của w4_2b_che.py; kiểm che(tiêu đề + ' . ' + mô tả) trùng văn bản đã che đã lưu (mọi tin phần CV)."""
    def tinh():
        f = CACHE / "tieu_de_che.parquet"
        if f.exists():
            d = pd.read_parquet(f)
            assert (d.scope_row.values == ctx.b.scope_row.values[ctx.pos_cv]).all()
        else:
            che = lay_che()
            name = ctx.goc.name.values[ctx.pos_cv]; desc = ctx.goc.description.values[ctx.pos_cv]
            ten = ["" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x) for x in name]
            mo = ["" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x) for x in desc]
            lech = sum(che(a + " . " + m) != v for a, m, v in zip(ten, mo, ctx.van_ban[ctx.pos_cv]))
            assert lech == 0, f"hàm che lấy ra không tái tạo văn bản đã che: lệch {lech} tin"
            d = pd.DataFrame({"scope_row": ctx.b.scope_row.values[ctx.pos_cv], "tieu_de": [che(a) for a in ten]})
            d.to_parquet(f)
        out = np.full(len(ctx.b), "", dtype=object); out[ctx.pos_cv] = d.tieu_de.values
        return out
    return _nho(ctx, "tieu_de", tinh)


TOKEN = r"(?u)<số>|<đv>|\b\w+\b"


def _tfidf(ctx, col, f, tr, te, nguon, ngram, min_df, maxf):
    k = ("tfidf", nguon, col, f)
    if k not in ctx._cache:
        txt = ctx.van_ban if nguon == "vb" else tieu_de_che(ctx)
        v = TfidfVectorizer(token_pattern=TOKEN, lowercase=True, ngram_range=ngram, min_df=min_df, max_df=0.5, max_features=maxf,
                            sublinear_tf=True, dtype=np.float32)
        Mtr = v.fit_transform(txt[tr]); Mte = v.transform(txt[te])
        for kk in [kk for kk in ctx._cache if isinstance(kk, tuple) and kk[0] == "tfidf" and kk[1] == nguon and kk != k]:
            del ctx._cache[kk]                                             # giữ bộ nhớ: chỉ một fold mỗi nguồn
        ctx._cache[k] = (Mtr, Mte)
    return ctx._cache[k]


def cot_t06(ctx, col, f, tr, te, ytr):
    Mtr, Mte = _tfidf(ctx, col, f, tr, te, "vb", (1, 2), 20, 50000)
    s = TruncatedSVD(64, random_state=SEED).fit(Mtr)
    ten = [f"svd_{i:02d}" for i in range(64)]
    return (pd.DataFrame(s.transform(Mtr), columns=ten, index=ctx.b.index[tr]), pd.DataFrame(s.transform(Mte), columns=ten, index=ctx.b.index[te]))


def cot_ridge_tfidf(nguon, ngram, min_df, maxf, trong, ten):
    def cot(ctx, col, f, tr, te, ytr):
        Mtr, Mte = _tfidf(ctx, col, f, tr, te, nguon, ngram, min_df, maxf)
        def hang(i):                                                   # vị trí trong b → dòng của Mtr (tr tăng dần)
            return np.searchsorted(tr, i)
        def fa(i, yy, j):
            X = Mtr[hang(i)]; t = yy
            if trong:
                u = ctx.b.unit_cv.values[i]; s = pd.Series(yy).groupby(u)
                n = s.transform("size").values; t = yy - s.transform("mean").values
                X, t = X[n >= 2], t[n >= 2]
            m = Ridge(alpha=3.0).fit(X, t)
            return m.predict(Mte if j is te else Mtr[hang(j)])
        assert (np.diff(tr) > 0).all()
        A, B = ctx.long_nhau(tr, te, ytr, fa)
        return pd.DataFrame(A, columns=[ten], index=ctx.b.index[tr]), pd.DataFrame(B, columns=[ten], index=ctx.b.index[te])
    return cot


def y_cot(id, ten, tk, nham, nhom_kiem, cot_fn, K=32):
    """Ý dạng 'v7 + cột'. cot_fn(ctx, col, f, tr, te, ytr) -> (DataFrame chỉ số tr, DataFrame chỉ số te)."""
    def run(ctx, col, f, tr, te, ytr, params):
        Xtr, Xte = ctx.khung(col, f, tr, te, K=K)
        A, B = cot_fn(ctx, col, f, tr, te, ytr)
        return fit_predict(Xtr.join(A), ytr, Xte.join(B), params)
    return dict(id=id, ten=ten, tk=tk, nham=nham, nhom_kiem=nhom_kiem, run=run)


Y_KP = {
    "T06": y_cot("T06", "TF-IDF → SVD 64 chiều", True, "T", None, cot_t06),
    "T07": y_cot("T07", "TF-IDF + Ridge, mục tiêu phần dư trong đơn vị", True, "T", None, cot_ridge_tfidf("vb", (1, 2), 20, 50000, True, "diem_tfidf_trong")),
    "T08": y_cot("T08", "TF-IDF tiêu đề + Ridge", True, "T", None, cot_ridge_tfidf("td", (1, 3), 10, 30000, False, "diem_tieu_de")),
}


COT = {
    "T06": cot_t06,
    "T07": cot_ridge_tfidf("vb", (1, 2), 20, 50000, True, "diem_tfidf_trong"),
    "T08": cot_ridge_tfidf("td", (1, 3), 10, 30000, False, "diem_tieu_de"),
}
# ===== HẾT NGUYÊN VĂN =====

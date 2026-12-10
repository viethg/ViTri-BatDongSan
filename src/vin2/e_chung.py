# vin2_e: thư viện chung (giao việc docs/giao_viec/20261205_vin2_e.md). Import không ghi file.
# - Tập phát triển cuốn chiếu (R): mốc t ∈ 11/2025…03/2026; học mọi tin đăng trước ngày 1 tháng t, kiểm tra tin trong tháng t thuộc phân khu
#   đã có ≥ 1 tin ở phần học (bỏ "(chưa rõ)"). (i) sửa: 5 fold của vin2_a (results/vin2/d_fold_ts_sua.parquet).
# - Mọi tệp ghi kiểu tạm rồi os.replace; mọi bước kiểm tệp đã có trước khi tính (máy có thể tắt nguồn giữa chừng).
# - Cài đặt d1, d2, d6, d7 chép từ src/vin2/d_khai_pha.py (không import file đó vì nó ghi log vin2_d khi import); d2' = d2 khớp khoảng trễ.
import json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import GroupKFold
sys.path.insert(0, "src/vin2"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import d_chung as D
SEED, OUT = D.SEED, D.OUT
MOC = ["2025-11", "2025-12", "2026-01", "2026-02", "2026-03"]
E = OUT / "e_tam"; E.mkdir(parents=True, exist_ok=True)          # phần lẻ (từng mốc), cache

class Log:
    def __init__(self, ten="log_e.txt"): self.f = open(OUT / ten, "a", encoding="utf-8")
    def __call__(self, *a):
        s = f"[{time.strftime('%H:%M:%S')}] " + " ".join(str(x) for x in a); print(s, flush=True); print(s, file=self.f, flush=True)

def ghi(obj, path):
    """ghi an toàn: tệp tạm cùng thư mục → os.replace"""
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True); tmp = path.with_name(path.name + ".tmp")
    if isinstance(obj, pd.DataFrame):
        if path.suffix == ".parquet": obj.to_parquet(tmp, index=False)
        else: obj.to_csv(tmp, index=False, encoding="utf-8-sig")
    elif isinstance(obj, np.ndarray):
        with open(tmp, "wb") as fh: np.save(fh, obj)
    else: tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    with open(tmp, "rb+") as fh: os.fsync(fh.fileno())
    os.replace(tmp, path)

def nap(log):
    G = D.nap(log.f); S, cv = G["S"], G["cv"]
    assert "fold_ts_sua" in S
    pub = S.published_at.values; ro = S.ro_pk.values == 1
    G["thang"] = S.published_at.dt.strftime("%Y-%m").values
    tach = {}
    for m in MOC:
        t0 = np.datetime64(m + "-01"); t1 = np.datetime64((pd.Timestamp(m + "-01") + pd.offsets.MonthBegin(1)).strftime("%Y-%m-%d"))
        tr = cv & (pub < t0); pk_hoc = set(S.phan_khu.values[tr & ro])
        te0 = cv & (pub >= t0) & (pub < t1)
        te = te0 & ro & S.phan_khu.isin(pk_hoc).values
        tach[m] = (np.flatnonzero(tr), np.flatnonzero(te), dict(hoc=int(tr.sum()), thang=int(te0.sum()), bo_chua_ro=int((te0 & ~ro).sum()),
                                                                bo_pk_moi=int((te0 & ro & ~S.phan_khu.isin(pk_hoc).values).sum()), kiem_tra=int(te.sum())))
    f = S.fold_ts_sua.values
    for k in range(5): tach[f"isua_{k}"] = (np.flatnonzero(cv & (f != k)), np.flatnonzero(cv & (f == k)), {})
    G["tach"] = tach
    BOC = pd.read_parquet(OUT / "d_boc.parquet").set_index("id"); N = len(S)
    def cot(col, src=BOC):
        a = np.full(N, None, dtype=object); a[cv] = [v if isinstance(v, str) else None for v in src[col].reindex(S.id[cv]).values]; return a
    G["toa_regex"], G["cum_regex"] = cot("toa"), cot("cum_toa")
    G["cot_boc"] = cot
    return G

# ---------- d1: mức giá theo tòa (chép d_khai_pha, tham số hóa nguồn tòa) ----------
K_CO = 10
def _k(a, b): return None if b is None else f"{a}||{b}"
def f_d1(G, tr, te, toa, cum):
    y, pk, ddt, gop = G["y"], G["S"].phan_khu.values, G["S"].dai_do_thi.values, G["S"].gop.values
    KT = np.array([_k(a, b) for a, b in zip(pk, toa)], dtype=object); KC = np.array([_k(a, b) for a, b in zip(pk, cum)], dtype=object)
    def fit(idx):
        st = {}
        for ten, keys in [("ddt", ddt), ("pk", pk), ("cum", KC), ("toa", KT)]:
            s = pd.DataFrame({"k": keys[idx], "y": y[idx]}).dropna(subset=["k"]).groupby("k").y.agg(["sum", "count"])
            st[ten] = (s["sum"].to_dict(), s["count"].to_dict())
        st["g"] = y[idx].mean(); return st
    def app(st, rows):
        o, n = np.empty(len(rows)), np.zeros(len(rows))
        for j, i in enumerate(rows):
            m = st["g"]
            for ten, k in [("ddt", ddt[i]), ("pk", pk[i]), ("cum", KC[i]), ("toa", KT[i])]:
                if k is None: continue
                s, c = st[ten][0].get(k, 0.0), st[ten][1].get(k, 0); m = (s + K_CO * m) / (c + K_CO)
                if ten == "toa": n[j] = c
            o[j] = m
        return np.c_[o, n]
    a = np.full((len(tr), 2), np.nan)
    for ai, ci in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=gop[tr]): a[ci] = app(fit(tr[ai]), tr[ci])
    b = app(fit(tr), te)
    return pd.DataFrame(a, columns=["te_toa", "n_toa_hoc"]), pd.DataFrame(b, columns=["te_toa", "n_toa_hoc"])

# ---------- d2 / d2': giá căn so sánh. tre=True: chỉ dùng tin đăng trước ngày 1 tháng của tin cần tính (khớp khoảng trễ) ----------
def f_d2(G, tr, te, toa, tre=True):
    S, y, ngay, gop = G["S"], G["y"], G["ngay"], G["S"].gop.values
    pk, area = S.phan_khu.values, S.area.values
    dau_thang = ((S.published_at.dt.to_period("M").dt.start_time - pd.Timestamp("2025-01-01")).dt.total_seconds() / 86400).values
    P = pd.DataFrame({"i": tr, "pk": pk[tr], "t": ngay[tr]}).sort_values(["pk", "t"], kind="stable")
    grp = {k: g.i.values for k, g in P.groupby("pk", sort=False)}
    def comp(q):
        out = np.full((len(q), 5), np.nan)
        for j, i in enumerate(q):
            idx = grp.get(pk[i])
            if idx is None: continue
            tt = ngay[idx]; cut = dau_thang[i] if tre else ngay[i]
            b = np.searchsorted(tt, cut, "left")
            if b == 0: out[j, 1] = 0; continue
            pr = idx[:b]; ok = gop[pr] != gop[i]; pr = pr[ok]; tp = tt[:b][ok]
            if not len(pr): out[j, 1] = 0; continue
            w = tp >= ngay[i] - 90; out[j, 1] = w.sum()
            if w.any(): out[j, 0] = np.median(y[pr[w]])
            if toa[i] is not None:
                wt = w & (toa[pr] == toa[i]); out[j, 3] = wt.sum()
                if wt.any(): out[j, 2] = np.median(y[pr[wt]])
            if len(pr) >= 3:
                k = min(10, len(pr)); d = np.abs(area[pr] - area[i]); sel = np.argpartition(d, k - 1)[:k]; out[j, 4] = np.median(y[pr[sel]])
        return pd.DataFrame(out, columns=["ss_pk90", "ss_pk90_n", "ss_toa90", "ss_toa90_n", "ss_10_dt"])
    return comp(tr), comp(te)

# ---------- d7: lọc phần học (chép d_khai_pha) ----------
def loc_d7(G, tr):
    X, y, COLS, gop = G["X"], G["y"], G["COLS"], G["S"].gop.values
    r = np.full(len(tr), np.nan)
    for ai, ci in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=gop[tr]):
        r[ci] = y[tr[ci]] - lgb.LGBMRegressor(**G["PARAMS"]).fit(X.iloc[tr[ai]][COLS].reset_index(drop=True), y[tr[ai]]).predict(X.iloc[tr[ci]][COLS].reset_index(drop=True))
    med = np.median(r); mad = 1.4826 * np.median(np.abs(r - med))
    return np.abs(r - med) <= 3 * mad

# ---------- chạy một cấu hình trên mọi mốc (R) + 5 fold (i) sửa; ghi từng mốc ----------
def chay(G, ma, log, params=None, toa_llm=None, moc=None, thu_muc=None):
    """ma: các ý nối '+', trong {d1, d1L, d2l, d6, d7}. d1L = d1 với cột tòa bổ sung LLM (toa_llm = (toa, cum)).
    params: tham số LightGBM thay PARAMS (E4). Trả DataFrame (id, moc, y, pred) đã gộp; từng mốc ghi ở e_tam/<thu_muc>/<moc>.parquet."""
    y_ = set(ma.split("+")) - {"c3"}; S, X, y, COLS = G["S"], G["X"], G["y"], G["COLS"]
    d = E / (thu_muc or ma.replace("+", "_")); out = []
    for m in (moc or list(G["tach"])):
        f = d / f"{m}.parquet"
        if f.exists(): out.append(pd.read_parquet(f)); continue
        tr, te, _ = G["tach"][m]; t0 = time.time()
        if "d7" in y_:
            fm = E / "cache_d7" / f"{m}.npy"
            if fm.exists(): k = np.load(fm)
            else: k = loc_d7(G, tr); ghi(k, fm)
            tr = tr[k]
        Xtr, Xte = X.iloc[tr][COLS].reset_index(drop=True), X.iloc[te][COLS].reset_index(drop=True)
        toa, cum = (toa_llm if "d1L" in y_ else (G["toa_regex"], G["cum_regex"]))
        if "d1" in y_ or "d1L" in y_:
            A, B = f_d1(G, tr, te, toa, cum)
            for c in A: Xtr[c] = A[c].values; Xte[c] = B[c].values
        if "d2l" in y_:
            A, B = f_d2(G, tr, te, G["toa_regex"], tre=True)
            for c in A: Xtr[c] = A[c].values; Xte[c] = B[c].values
        pr = dict(params or G["PARAMS"])
        if "d6" in y_ and params is None: pr["objective"] = "regression_l1"
        p = lgb.LGBMRegressor(**pr).fit(Xtr, y[tr]).predict(Xte)
        o = pd.DataFrame({"id": S.id.values[te], "moc": m, "y": y[te], "pred": p}); ghi(o, f); out.append(o)
        log(f"    {ma} [{m}] {len(te):,} tin, {time.time() - t0:.0f} s")
    return pd.concat(out, ignore_index=True)

# ---------- so sánh theo cặp trên (R): khối phân khu × tháng; đối chiếu cụm phân khu; từng tháng; (i) sửa ----------
def so_sanh(G, a, b):
    """a, b: DataFrame (id, moc, y, pred) của hai cấu hình (cùng tin). Δ = a − b."""
    pk = G["S"].set_index("id").phan_khu
    R_ = lambda o: o[o.moc.isin(MOC)].reset_index(drop=True); I_ = lambda o: o[o.moc.str.startswith("isua")].reset_index(drop=True)
    ra, rb = R_(a), R_(b); assert (ra.id.values == rb.id.values).all() and (ra.moc.values == rb.moc.values).all()
    pkr = pk.reindex(ra.id).values
    kh = D.so_cap(ra.y.values, ra.pred.values, rb.pred.values, np.char.add(pkr.astype(str), "|" + ra.moc.values.astype(str)))
    cu = D.so_cap(ra.y.values, ra.pred.values, rb.pred.values, pkr)
    md = lambda o: np.median(np.abs(np.exp(o.pred.values - o.y.values) - 1)) * 100
    thang = {m: md(ra[ra.moc == m]) - md(rb[rb.moc == m]) for m in MOC}
    ia, ib = I_(a), I_(b); ia = ia.set_index("id").loc[ib.id].reset_index()
    d_i = md(ia) - md(ib)
    hai = ra.moc.isin(["2026-02", "2026-03"]).values
    return dict(d_R=kh["dMdAPE"], d_R_lo=kh["d_lo"], d_R_hi=kh["d_hi"], p_R=kh["p"], d_R_lo_pk=cu["d_lo"], d_R_hi_pk=cu["d_hi"],
                so_thang_am=int(sum(v < 0 for v in thang.values())), **{f"d_{m}": v for m, v in thang.items()}, d_isua=d_i,
                d_02_03=md(ra[hai]) - md(rb[hai]), MdAPE_R_a=md(ra), MdAPE_R_b=md(rb), MdAPE_isua_a=md(ia))

def luat_giu(r): return (r["d_R_hi"] < 0) and (r["so_thang_am"] >= 3) and (r["d_isua"] < 0)

def chi_so_day_du(G, o):
    """chỉ số như vin2_a trên (R) gộp, từng tháng, 02–03/2026, (i) sửa; KTC MdAPE theo khối phân khu × tháng (R) / phân khu ((i))"""
    pk = G["S"].set_index("id").phan_khu; rows = []
    R_ = o[o.moc.isin(MOC)]
    def cs(ten, d, khoi):
        cum = pk.reindex(d.id).values.astype(str); cum = np.char.add(cum, "|" + d.moc.values.astype(str)) if khoi else cum
        r = D.chi_so(d.y.values, d.pred.values, cum); rows.append(dict(tap=ten, **r))
    cs("(R) gộp", R_, True)
    for m in MOC: cs(m, R_[R_.moc == m], False)
    cs("02–03/2026", R_[R_.moc.isin(["2026-02", "2026-03"])], True)
    cs("(i) sửa", o[o.moc.str.startswith("isua")], False)
    return pd.DataFrame(rows)

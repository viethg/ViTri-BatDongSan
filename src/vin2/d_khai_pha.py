# vin2_d mục 3: khai phá đợt 1 — mỗi ý thêm riêng lẻ vào c3; cuối cùng gộp các ý được giữ.
#   python src/vin2/d_khai_pha.py c3 d1 d2 ... [d1+d3 ...]   (mã nối bằng "+" = chạy gộp)
# Ra: results/vin2/d_oof/<mã>__<tập>.parquet (id, y, pred) — ghi ngay khi xong từng ý; đã có file thì bỏ qua (chạy tiếp được). Log: results/vin2/log_d.txt
# Tập: (ii) học ≤ 31/01/2026, kiểm tra 02–03/2026 thuộc phân khu đã có tin; (i) sửa: 5 fold gộp nhóm tài sản ∪ cùng căn.
# Nguyên tắc: không làm sạch, không lọc phần kiểm tra; mọi mã hóa mục tiêu, giá căn so sánh, chỉ số tháng chỉ từ phần học (lồng khi đặc trưng của tin học dùng y).
import re, sys, time, unicodedata
from pathlib import Path
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import GroupKFold
import d_chung as D
say = D.Log("log_d.txt")
OOF = D.OUT / "d_oof"; OOF.mkdir(exist_ok=True)
G = D.nap(say.f)
S, X, y, cv, COLS, PARAMS = G["S"], G["X"], G["y"], G["cv"], G["COLS"], G["PARAMS"]
assert "fold_ts_sua" in S, "chạy src/vin2/d_tap_do.py trước"
N = len(S); ngay = G["ngay"]; gop = S.gop.values; pk = S.phan_khu.values; ddt = S.dai_do_thi.values; area = S.area.values
thang = S.published_at.dt.strftime("%Y-%m").values
BOC = pd.read_parquet(D.OUT / "d_boc.parquet").set_index("id")
toa = np.full(N, None, dtype=object); cum = np.full(N, None, dtype=object)
toa[cv] = [v if isinstance(v, str) else None for v in BOC.toa.reindex(S.id[cv]).values]
cum[cv] = [v if isinstance(v, str) else None for v in BOC.cum_toa.reindex(S.id[cv]).values]
K_CO = 10   # hệ số co của mã hóa mục tiêu (số tin giả của cấp cha), cố định trước khi chạy

def inner(tr):
    return list(GroupKFold(5, shuffle=True, random_state=D.SEED).split(tr, groups=gop[tr]))

# ---------- d1: mức giá theo tòa (tòa → cụm → phân khu → đại đô thị → chung), lồng ----------
def _k(a, b): return None if b is None else f"{a}||{b}"
KEY_TOA = np.array([_k(a, b) for a, b in zip(pk, toa)], dtype=object); KEY_CUM = np.array([_k(a, b) for a, b in zip(pk, cum)], dtype=object)
def te_fit(idx):
    yy = y[idx]; st = {}
    for ten, keys in [("ddt", ddt), ("pk", pk), ("cum", KEY_CUM), ("toa", KEY_TOA)]:
        s = pd.DataFrame({"k": keys[idx], "y": yy}).dropna(subset=["k"]).groupby("k").y.agg(["sum", "count"])
        st[ten] = (s["sum"].to_dict(), s["count"].to_dict())
    st["g"] = yy.mean(); return st
def te_apply(st, rows):
    o_pk, o_toa, n_toa = np.empty(len(rows)), np.empty(len(rows)), np.zeros(len(rows))
    for j, i in enumerate(rows):
        m = st["g"]
        for ten, k in [("ddt", ddt[i]), ("pk", pk[i])]:
            s, c = st[ten][0].get(k, 0.0), st[ten][1].get(k, 0); m = (s + K_CO * m) / (c + K_CO)
        o_pk[j] = m
        for ten, k in [("cum", KEY_CUM[i]), ("toa", KEY_TOA[i])]:
            if k is None: continue
            s, c = st[ten][0].get(k, 0.0), st[ten][1].get(k, 0); m = (s + K_CO * m) / (c + K_CO)
            if ten == "toa": n_toa[j] = c
        o_toa[j] = m
    return o_pk, o_toa, n_toa
def f_d1(tr, te, chi_pk=False):
    a = np.full((len(tr), 3), np.nan)
    for ai, ci in inner(tr): a[ci] = np.c_[te_apply(te_fit(tr[ai]), tr[ci])]
    b = np.c_[te_apply(te_fit(tr), te)]
    cols = ["te_pk", "te_toa", "n_toa_hoc"]
    A, B = pd.DataFrame(a, columns=cols), pd.DataFrame(b, columns=cols)
    keep = ["te_pk"] if chi_pk else ["te_toa", "n_toa_hoc"]
    return A[keep], B[keep]

# ---------- d2: giá căn so sánh (chỉ tin phần học đăng TRƯỚC tin cần đoán; bỏ tin cùng nhóm gộp) ----------
def comp(pool, q):
    out = np.full((len(q), 5), np.nan)
    P = pd.DataFrame({"i": pool, "pk": pk[pool], "t": ngay[pool]}).sort_values(["pk", "t"], kind="stable")
    grp = {k: g.i.values for k, g in P.groupby("pk", sort=False)}
    for j, i in enumerate(q):
        idx = grp.get(pk[i])
        if idx is None: continue
        tt = ngay[idx]; b = np.searchsorted(tt, ngay[i], "left")
        if b == 0: continue
        pr = idx[:b]; ok = gop[pr] != gop[i]; pr = pr[ok]; tp = tt[:b][ok]
        if not len(pr): continue
        w = tp >= ngay[i] - 90
        if w.any(): out[j, 0] = np.median(y[pr[w]]); out[j, 1] = w.sum()
        else: out[j, 1] = 0
        if toa[i] is not None:
            wt = w & (toa[pr] == toa[i]); out[j, 3] = wt.sum()
            if wt.any(): out[j, 2] = np.median(y[pr[wt]])
        if len(pr) >= 3:
            k = min(10, len(pr)); d = np.abs(area[pr] - area[i]); sel = np.argpartition(d, k - 1)[:k]; out[j, 4] = np.median(y[pr[sel]])
    return pd.DataFrame(out, columns=["ss_pk90", "ss_pk90_n", "ss_toa90", "ss_toa90_n", "ss_10_dt"])
def f_d2(tr, te): return comp(tr, tr), comp(tr, te)

# ---------- d3: chỉ số giá tháng theo đại đô thị → khử xu hướng mục tiêu ----------
# Chọn khử xu hướng mục tiêu (không đưa vào làm đặc trưng): cây quyết định không ngoại suy được đặc trưng nằm ngoài khoảng học,
# còn khử xu hướng thì cộng lại chỉ số của tháng cần đoán một cách tường minh. Ngoại suy cho tháng ngoài khoảng học: GIỮ MỨC THÁNG CUỐI
# có tin học của đại đô thị đó (chọn trước khi chạy; ghi trong nhật ký) — xu hướng tuyến tính 3 tháng cuối nhạy với nhiễu tháng.
K_THANG = 30
def _fe(idx):
    """hồi quy y ~ hiệu ứng cố định phân khu + tháng; → Series hiệu ứng tháng (căn giữa theo số tin), Series số tin/tháng"""
    d = pd.DataFrame({"pk": pk[idx], "m": thang[idx], "y": y[idx]})
    ms = sorted(d.m.unique()); P = pd.get_dummies(d.pk).values.astype(float); M = pd.get_dummies(d.m)[ms].values.astype(float)[:, 1:]
    beta = np.linalg.lstsq(np.c_[P, M], d.y.values, rcond=None)[0]
    e = pd.Series(np.r_[0.0, beta[P.shape[1]:]], index=ms); n = d.m.value_counts().reindex(ms)
    return e - (e * n).sum() / n.sum(), n
def chi_so_thang(idx):
    eg, ng = _fe(idx); out = {}
    for g in np.unique(ddt[idx]):
        ii = idx[ddt[idx] == g]
        if len(ii) >= 50 and len(np.unique(thang[ii])) >= 2 and len(np.unique(pk[ii])) >= 1:
            ed, nd = _fe(ii); egc = eg.reindex(ed.index); egc = egc - (egc * nd).sum() / nd.sum()
            out[g] = (nd * ed + K_THANG * egc) / (nd + K_THANG)
        else:
            out[g] = eg.copy()
    return out, eg
def tra_chi_so(cs, eg, rows):
    v = np.empty(len(rows))
    for j, i in enumerate(rows):
        s = cs.get(ddt[i], eg); m = thang[i]
        if m in s.index: v[j] = s[m]
        else:
            truoc = [k for k in s.index if k <= m]; v[j] = s[truoc[-1]] if truoc else s.iloc[0]
    return v

# ---------- d4: đặc điểm w5 (regex + LLM; bỏ phần giu_lai) ----------
def w5_frame():
    PH = pd.read_parquet("data/processed/w5/df_cc_b0b.parquet", columns=["id", "phan"])
    duoc = set(PH.id[PH.phan.isin(["kham_pha", "kiem_chung"])])
    CC = ["can_goc", "view", "noi_that", "nguoi_dang", "uu_dai", "tinh_trang"]
    Rg = pd.read_parquet("data/processed/w5/dac_diem_regex.parquet", columns=["id"] + CC + ["loai_can"])
    Ll = pd.read_parquet("data/processed/w5/dac_diem_llm_tat_ca.parquet", columns=["id"] + CC)
    Rg = Rg[Rg.id.isin(duoc)].drop_duplicates("id").set_index("id"); Ll = Ll[Ll.id.isin(duoc)].drop_duplicates("id").set_index("id")
    ids = S.id.values; F = pd.DataFrame(index=range(N))
    co_llm = pd.Series(ids).isin(Ll.index).values
    for c in CC:
        v = np.where(co_llm, Ll[c].reindex(ids).values, Rg[c].reindex(ids).values)
        v = np.where(cv, v, None)
        F[f"w5_{c}"] = pd.Categorical(v)
    F["w5_loai_can"] = pd.Categorical(np.where(cv, Rg.loai_can.reindex(ids).values, None))
    for c in ["w5_can_goc", "w5_uu_dai"]: F[c] = F[c].map({"co": 1.0, "khong_ro": 0.0, "khong": 0.0}).astype(float)
    return F, co_llm, pd.Series(ids).isin(Rg.index).values
W5 = None
def f_d4(tr, te):
    return W5.iloc[tr].reset_index(drop=True), W5.iloc[te].reset_index(drop=True)

# ---------- d5: văn bản (TF-IDF + Ridge trên tin V, văn bản đã che số như c5), điểm ngoài fold lồng ----------
TXT = None
def f_d5(tr, te):
    import w6_7e_lib as W7
    b = pd.DataFrame({"nhom_don_vi": gop})
    a, c = W7.diem_mot(b, TXT, y, tr, te)
    return pd.DataFrame({"diem_van_ban": a}), pd.DataFrame({"diem_van_ban": c})

# ---------- d7: làm sạch phần học — bỏ tin học có phần dư ngoài fold (c3, fold trong theo nhóm gộp) > 3 × MAD chuẩn hóa ----------
def loc_d7(tr):
    r = np.full(len(tr), np.nan)
    for ai, ci in inner(tr):
        r[ci] = y[tr[ci]] - lgb.LGBMRegressor(**PARAMS).fit(X.iloc[tr[ai]][COLS].reset_index(drop=True), y[tr[ai]]).predict(X.iloc[tr[ci]][COLS].reset_index(drop=True))
    med = np.median(r); mad = 1.4826 * np.median(np.abs(r - med))
    return np.abs(r - med) <= 3 * mad

# ---------- d8: thêm chung cư không phải V cùng quận vào phần học (cờ la_v) ----------
NV = None
def nap_nv():
    from pathlib import Path as _P
    f = D.OUT / "d_nonv.parquet"
    if f.exists(): return pd.read_parquet(f)
    PH = pd.read_parquet("data/processed/w5/df_cc_b0b.parquet", columns=["id", "phan"])
    giu = set(PH.id[PH.phan == "giu_lai"])
    cols = ["id", "name", "description", "quan", "tinh", "y", "area", "bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "published_at", "la_V"]
    M = pd.read_parquet("data/processed/w5/df_cc_hn_hcm.parquet", columns=cols)
    n0 = len(M); M = M[~M.la_V.astype(bool)]; n1 = len(M); M = M[~M.id.isin(giu)]; n2 = len(M)
    M = M[~M.id.isin(set(S.id))]; quan_v = set(S.quan[cv]); M = M[M.quan.isin(quan_v)]; n3 = len(M)
    M = M[np.isfinite(M.y) & (M.area > 0)].reset_index(drop=True)
    say(f"  d8: df_cc_hn_hcm {n0:,} → bỏ tin V {n0 - n1:,} → bỏ giu_lai {n1 - n2:,} → cùng quận với tin V {n3:,} → y, diện tích hợp lệ {len(M):,}")
    # đặc trưng regex của c3 (nguyên văn src/vin/vin_regex.py → cc_regex_v2) cho tin không phải V
    src = open("src/vin/vin_regex.py", encoding="utf-8").read()
    doan = src[src.index("# ---------- regex: nguyên văn"):src.index('if CHE_DO == "cham"')]
    GG = {"re": re, "np": np, "pd": pd}; exec(doan, GG); dac = GG["dac_trung"]
    NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
    vb = lambda n, d: (NFC(n) + " . " + NFC(d)[:1500]).lower()
    giu_c = [c for c in G["REGEX"]]
    Fr = pd.DataFrame([dac(vb(n, d)) for n, d in zip(M["name"], M.description)])[giu_c]
    if "tang_nhom" in Fr: Fr["tang_nhom"] = Fr.tang_nhom.map({"thap": 0, "trung": 1, "cao": 2})
    for c in giu_c: M[c] = Fr[c].values
    M = M.drop(columns=["name", "description"]); M.to_parquet(f)
    return M
def xay_x_chung():
    """khung đặc trưng chung V + không V (cột c3 + la_v), danh mục phân loại hợp nhất"""
    Xv = X[COLS].copy(); Xv["la_v"] = 1.0
    Xn = pd.DataFrame(index=range(len(NV)))
    Xn["ln_dien_tich"] = np.log(NV.area.values); Xn["so_phong_ngu"] = pd.to_numeric(NV.bedroom_count, errors="coerce").values
    Xn["so_phong_tam"] = pd.to_numeric(NV.bathroom_count, errors="coerce").values
    Xn["huong_nha"] = NV.house_direction.fillna("(trống)").values; Xn["huong_ban_cong"] = NV.balcony_direction.fillna("(trống)").values
    Xn["thang_idx"] = ((NV.published_at.dt.year - 2025) * 12 + NV.published_at.dt.month - 6).values; Xn["tinh"] = NV.tinh.values
    for c in G["REGEX"]: Xn[c] = NV[c].values
    for c in COLS:
        if c not in Xn: Xn[c] = np.nan
    Xn["la_v"] = 0.0
    XA = pd.concat([Xv.reset_index(drop=True), Xn[Xv.columns]], ignore_index=True)
    for c in ["huong_nha", "huong_ban_cong", "tinh"]: XA[c] = pd.Categorical(XA[c].astype(str))
    return XA

# ---------- chạy một cấu hình ----------
def chay(ma, tap):
    y_ = set(ma.split("+")) - {"c3"}
    f = OOF / f"{ma}__{tap}.parquet"
    if f.exists(): say(f"  {ma} [{tap}]: đã có, bỏ qua"); return
    t0 = time.time(); ids, ys, ps, info = [], [], [], []
    XA = xay_x_chung() if "d8" in y_ else None
    for tr, te in D.tach(G, tap):
        if "d7" in y_:
            k = loc_d7(tr); info.append(f"d7 bỏ {int((~k).sum())}/{len(tr)} tin học"); tr = tr[k]
        if XA is not None: Xtr, Xte = XA.iloc[tr][COLS + ["la_v"]].reset_index(drop=True), XA.iloc[te][COLS + ["la_v"]].reset_index(drop=True)
        else: Xtr, Xte = X.iloc[tr][COLS].reset_index(drop=True), X.iloc[te][COLS].reset_index(drop=True)
        ytr = y[tr].copy(); off = np.zeros(len(te))
        for d, fn in [("d1", f_d1), ("d1pk", lambda a, b: f_d1(a, b, chi_pk=True)), ("d2", f_d2), ("d4", f_d4), ("d5", f_d5)]:
            if d in y_:
                A, B = fn(tr, te)
                for c in A.columns: Xtr[c] = A[c].values; Xte[c] = B[c].values
        if "d3" in y_:
            cs, eg = chi_so_thang(tr); ytr = ytr - tra_chi_so(cs, eg, tr); off = tra_chi_so(cs, eg, te)
        if "d8" in y_:
            nv = np.flatnonzero((NV.published_at.values < np.datetime64("2026-02-01")) if tap == "ii" else np.ones(len(NV), bool))
            Xn = XA.iloc[N + nv][COLS + ["la_v"]].reset_index(drop=True)
            for c in Xtr.columns:
                if c not in Xn: Xn[c] = np.nan
            yn = NV.y.values[nv].copy()
            if "d3" in y_:   # tin không V: dùng chỉ số tháng chung của tin V phần học
                def _lay(m):
                    if m in eg.index: return eg[m]
                    tr_ = [k for k in eg.index if k <= m]; return eg[tr_[-1]] if tr_ else eg.iloc[0]
                yn = yn - np.array([_lay(m) for m in NV.published_at.dt.strftime("%Y-%m").values[nv]])
            Xtr = pd.concat([Xtr, Xn[Xtr.columns]], ignore_index=True); ytr = np.r_[ytr, yn]; info.append(f"d8 thêm {len(nv):,} tin không V")
        params = dict(PARAMS, objective="regression_l1") if "d6" in y_ else PARAMS
        p = lgb.LGBMRegressor(**params).fit(Xtr, ytr).predict(Xte[Xtr.columns]) + off
        ids.append(S.id.values[te]); ys.append(y[te]); ps.append(p)
    o = pd.DataFrame({"id": np.concatenate(ids), "y": np.concatenate(ys), "pred": np.concatenate(ps)})
    o = o.set_index("id").loc[S.id.values[np.isin(np.arange(N), np.concatenate([te for _, te in D.tach(G, tap)]))]].reset_index()
    o.to_parquet(f)
    say(f"  {ma} [{tap}] xong {time.time() - t0:.0f} s" + (" | " + "; ".join(info[:2]) + (" …" if len(info) > 2 else "") if info else ""))

if __name__ == "__main__":
    MA = sys.argv[1:]
    say(f"\n===== d_khai_pha.py {' '.join(MA)} | {time.strftime('%Y-%m-%d %H:%M')} | n_jobs {PARAMS['n_jobs']} =====")
    need = set("+".join(MA).split("+"))
    if "d4" in need:
        W5, co_llm, co_rg = w5_frame()
        for ten, m in [("phần CV", cv), ("(ii) kiểm tra", G["te2"]), ("(ii) học", G["tr2"])]:
            say(f"  d4 độ phủ w5 {ten}: có LLM {co_llm[m].mean():.1%}, có regex {co_rg[m].mean():.1%}, không có (giu_lai hoặc ngoài w5) {(~co_rg[m] & ~co_llm[m]).mean():.1%}")
    if "d5" in need:
        VB = pd.read_parquet("cache/vin/van_ban_che.parquet").set_index("id")
        TXT = np.full(N, "", dtype=object); TXT[cv] = VB.van_ban.reindex(S.id.values[cv]).values
        assert all(isinstance(t, str) and t for t in TXT[cv])
    if "d8" in need:
        NV = nap_nv()
        Vv = pd.read_parquet("data/processed/w5/df_cc_hn_hcm.parquet", columns=["id", "y"]).set_index("id").y
        com = S.id[cv & S.id.isin(Vv.index)]
        assert np.allclose(Vv.reindex(com).values, S.set_index("id").y.reindex(com).values), "thang y của hai bộ khác nhau"
    for ma in MA:
        for tap in ["ii", "i_sua"]: chay(ma, tap)

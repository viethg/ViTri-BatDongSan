# geo_o O1 + O2: khoảng giá 80% và xếp hạng khu từ dự đoán ngoài fold ĐÃ CÓ (không học mô hình mới).
# Giao việc docs/giao_viec/20261206_geo_o.md; decision_log.md điểm 467. Chỉ phần CV.
# Nguồn dự đoán: Đà Nẵng geo_a (results/geo/a_oof/a0_L1|L3__S1|S3_10|S3_02|S2) + geo_n bổ sung (results/geo/n_oof/n5_dn_L1|L3__ngau_nhien);
#   TP. HCM, Hà Nội: chia ngẫu nhiên n5_<tp>_K1|K5__ngau_nhien; S2 geo_g g_oof/<tp>_S2_K1|K3|K5_p100.
# O1: phần dư e = y − pred (thang ln). Tin ở fold f: [pred + q10, pred + q90], q10/q90 = phân vị của e trên các fold khác (cùng tình huống, cùng mô hình).
# O2: đơn vị (≥ 3 tin trong phần chấm) và phường (≥ 10 tin): trung vị y, trung vị pred → Spearman, độ đúng nhóm 20% đắt nhất.
# KTC 95%: bootstrap 1.000 lần theo nhóm của tình huống (S2: phường; còn lại: nhóm đơn vị; xếp hạng phường: phường), seed 42,
#   cùng ma trận trọng số cho mọi mô hình → hiệu theo cặp. Trong mỗi lần lặp, q10/q90 tính lại có trọng số.
# Trước khi đo: MdAPE từ dự đoán đọc vào phải khớp results/geo/n_bang_slide.csv (lệch ≤ 0,05 điểm %), lệch thì dừng.
import sys, math
sys.path.insert(0, "src/geo")
from n_lib import *
from scipy.stats import rankdata

log = Log(KQ / "o_log.txt")
log(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | o1_do =====")
T = pd.read_csv(KQ / "n_bang_slide.csv")
TEN_TH = {"S0": "đường đã có giao dịch (chia ngẫu nhiên)", "S1": "đủ lịch sử giá", "S3_10": "còn 10% lịch sử",
          "S3_02": "còn 2% lịch sử", "S2": "khu mới (phường chưa có tin)"}
MO_TA = {"L1": "+ mức giá khu vực", "L3": "+ mức giá khu vực + tọa độ + OSM",
         "K1": "+ mức giá khu vực", "K3": "+ OSM (không mức giá khu vực)", "K5": "+ mức giá khu vực + tọa độ + OSM"}
MUC = {"S0": 1.0, "S1": 1.0, "S3_10": 0.10, "S3_02": 0.02, "S2": 1.0}


# ---------------- nạp khung: y, diện tích, nhóm, phường, đơn vị, fold ----------------
def khung_dn():
    from eval_lib import load_p1
    b = load_p1()
    uniq = pd.unique(b.nhom_don_vi.values[(b.tap == "cv").values]); K = len(uniq)
    b = b[b.tap == "cv"].reset_index(drop=True); assert len(b) == 43187
    df = pd.DataFrame({"scope_row": b.scope_row.values, "y": b.y.values, "dien_tich": np.exp(b.ln_area.values),
                       "nhom": b.nhom_don_vi.values, "phuong": b.phuong.values, "don_vi": b.unit_cv.values})
    fold = {"S0": b.fold_ngau_nhien.values, "S1": b.fold_don_vi_s42.values, "S3_10": b.fold_don_vi_s42.values,
            "S3_02": b.fold_don_vi_s42.values, "S2": b.fold_phuong.values}
    keep = {}
    for th, p in MUC.items():      # như a_lib.Du.giu: giữ ⌈p·K⌉ nhóm đơn vị đầu của hoán vị default_rng(42)
        if p >= 1:
            keep[th] = np.ones(len(df), bool)
        else:
            perm = np.random.default_rng(42).permutation(K)
            keep[th] = np.isin(df.nhom.values, uniq[perm[:math.ceil(p * K)]])
    src = {}
    for th in MUC:
        for m in ("L1", "L3"):
            src[(th, m)] = f"results/geo/n_oof/n5_dn_{m}__ngau_nhien.parquet" if th == "S0" else f"results/geo/a_oof/a0_{m}__{th}.parquet"
    return df, "scope_row", fold, keep, src


def khung_hf(tp):
    k = pd.read_parquet(ROOT / f"results/geo/g_oof/{tp}_khung.parquet", columns=["id", "y", "nhom", "phuong", "fold_phuong"])
    nn = pd.read_parquet(ROOT / f"results/geo/n_oof/n5_{tp}_khung_ngau_nhien.parquet").set_index("id").loc[k.id.values]
    assert np.abs(nn.y.values - k.y.values).max() < 1e-9
    s = pd.read_parquet(ROOT / f"data/processed/df_scope_{tp}.parquet", columns=["id", "area", "y"], filters=[("id", "in", k.id.tolist())]).set_index("id").loc[k.id.values]
    assert np.abs(s.y.values - k.y.values).max() < 1e-9
    gf = {"hcm": "results/w4/hcm_groups.parquet", "hn": "results/w4/hn/hn_groups.parquet"}[tp]
    g = pd.read_parquet(ROOT / gf, columns=["id", "don_vi", "nhom_don_vi"], filters=[("id", "in", k.id.tolist())]).set_index("id").loc[k.id.values]
    assert (g.nhom_don_vi.values == k.nhom.values).all()
    df = pd.DataFrame({"id": k.id.values, "y": k.y.values, "dien_tich": s.area.values, "nhom": k.nhom.values,
                       "phuong": k.phuong.values, "don_vi": g.don_vi.values})
    fold = {"S0": nn.fold_ngau_nhien.values, "S2": k.fold_phuong.values}
    keep = {th: np.ones(len(df), bool) for th in fold}
    src = {("S0", m): f"results/geo/n_oof/n5_{tp}_{m}__ngau_nhien.parquet" for m in ("K1", "K5")}
    src |= {("S2", m): f"results/geo/g_oof/{tp}_S2_{m}_p100.parquet" for m in ("K1", "K3", "K5")}
    return df, "id", fold, keep, src


def doc_pred(df, khoa, path):
    d = pd.read_parquet(ROOT / path)
    pos = pd.Index(df[khoa].values).get_indexer(d[khoa].values)
    if (pos < 0).any() or len(d) != len(df):
        raise ValueError(f"{path}: không khớp khung ({int((pos < 0).sum())} tin lạ, {len(d)} so với {len(df)})")
    p = np.full(len(df), np.nan); p[pos] = d.pred.values
    yy = np.full(len(df), np.nan); yy[pos] = d.y.values
    if np.nanmax(np.abs(yy - df.y.values)) > 1e-6 or not np.isfinite(p).all():
        raise ValueError(f"{path}: y lệch nguồn hoặc thiếu dự đoán")
    return p


def mdape_mong_doi(bo, th, m):
    """MdAPE đã ghi ở n_bang_slide.csv cho (bộ, tình huống, mô hình); None nếu không có dòng."""
    if bo == "dn":
        r = T[(T.phan == ("f" if th == "S0" else "a")) & (T.bo == "dn") & (T.tinh_huong == th) & (T.chi_tieu == m)]
        return float(r.MdAPE.iloc[0]) if len(r) else None
    if th == "S0":
        r = T[(T.phan == "f") & (T.bo == bo) & (T.tinh_huong == "S0") & (T.chi_tieu == m)]
        return float(r.MdAPE.iloc[0]) if len(r) else None
    r = T[(T.phan == "b") & (T.bo == bo) & (T.tinh_huong == "S2")]
    c = f"MdAPE_{m}"
    if len(r) and c in r.columns and np.isfinite(r[c].iloc[0]):
        return float(r[c].iloc[0])
    g = pd.read_csv(KQ / "g2_bang.csv"); g = g[(g.ma == bo) & (g.kich_ban == "S2") & (g.tap == "tat_ca")]
    return float(g[c].iloc[0]) if len(g) else None


# ---------------- O1: khoảng 80% tính chéo giữa fold, có trọng số bootstrap ----------------
def wq(es, cw, a):
    """Phân vị a của mẫu đã sắp es với tổng tích lũy trọng số cw."""
    return es[min(np.searchsorted(cw, a * cw[-1]), len(es) - 1)]


class Khoang:
    def __init__(self, e, fold, cl):
        self.F = []
        for f in np.unique(fold):
            te, ot = np.flatnonzero(fold == f), np.flatnonzero(fold != f)
            o = np.argsort(e[ot], kind="stable"); ot_s = ot[o]
            o2 = np.argsort(e[te], kind="stable"); te_s = te[o2]
            self.F.append(dict(f=f, es=e[ot_s], clo=cl[ot_s], et=e[te_s], clt=cl[te_s], n=len(te)))

    def tinh(self, w=None):
        """Trả: q10, q90, tổng trọng số kiểm tra, trọng số được phủ — theo fold."""
        R = []
        for F in self.F:
            wo = np.ones(len(F["es"])) if w is None else w[F["clo"]]
            wt = np.ones(len(F["et"])) if w is None else w[F["clt"]]
            cw = np.cumsum(wo); q10, q90 = wq(F["es"], cw, 0.10), wq(F["es"], cw, 0.90)
            ct = np.concatenate([[0.0], np.cumsum(wt)])
            lo, hi = np.searchsorted(F["et"], q10, "left"), np.searchsorted(F["et"], q90, "right")
            R.append((q10, q90, ct[-1], ct[hi] - ct[lo]))
        return np.array(R)


def tom_khoang(R, gmd):
    """Độ phủ (%), độ rộng trung vị theo % giá dự đoán, độ rộng (triệu đồng) cho căn giá gmd — trung vị theo tin (hằng trong fold)."""
    q10, q90, wt, wc = R.T
    phu = wc.sum() / wt.sum() * 100

    def wmed(v):
        o = np.argsort(v); cw = np.cumsum(wt[o]); return v[o][np.searchsorted(cw, cw[-1] / 2)]
    return phu, wmed((np.exp(q90 - q10) - 1) * 100), wmed(gmd * (np.exp(q90) - np.exp(q10))), wmed(np.exp(q10)), wmed(np.exp(q90))


# ---------------- O2: xếp hạng ----------------
def bang_xh(df, P, cap, nmin, cl_col):
    """Một dòng mỗi khu (cap: cột đơn vị hoặc phường) có ≥ nmin tin: trung vị y, trung vị dự đoán của từng mô hình, nhóm bootstrap."""
    g = df.groupby(cap)
    n = g.size(); ok = n[n >= nmin].index
    out = pd.DataFrame({"n": n.loc[ok], "y_md": g.y.median().loc[ok]})
    for m, p in P.items():
        out[m] = pd.Series(p, index=df.index).groupby(df[cap]).median().loc[ok]
    cl = df.groupby(cap)[cl_col].agg(lambda s: s.mode().iloc[0]).loc[ok]
    vuot = int((df[df[cap].isin(ok)].groupby(cap)[cl_col].nunique() > 1).sum())
    out["cum"] = cl.values
    return out, vuot


def chi_so_xh(y, p, w=None):
    if w is not None:
        rep = w.astype(int); y, p = np.repeat(y, rep), np.repeat(p, rep)
    ry, rp = rankdata(y), rankdata(p)
    sp = np.corrcoef(ry, rp)[0, 1]
    N = len(y); k = math.ceil(0.2 * N)
    if w is None:
        top_p = np.argsort(-p, kind="stable")[:k]; top_y = set(np.argsort(-y, kind="stable")[:k])
        dd = np.mean([i in top_y for i in top_p]) * 100
    else:
        ty, tp = ry > N - k, rp > N - k
        dd = ty[tp].mean() * 100 if tp.any() else np.nan
    return sp, dd


def ktc(v):
    v = np.asarray(v); v = v[np.isfinite(v)]
    return np.percentile(v, 2.5), np.percentile(v, 97.5)


# ---------------- chạy ----------------
CAU_BO = {"dn": (khung_dn, [("L3", "L1")]), "hcm": (lambda: khung_hf("hcm"), [("K5", "K1"), ("K3", "K1")]),
          "hn": (lambda: khung_hf("hn"), [("K5", "K1"), ("K3", "K1")])}
ROWS, KIEM, TER, XH_CT = [], [], [], []
for bo, (nap, caps) in CAU_BO.items():
    t0 = time.time(); df, khoa, FOLD, KEEP, SRC = nap()
    gmd = float(np.median(np.exp(df.y.values) * df.dien_tich.values))
    log(f"\n[{bo}] {len(df):,} tin phần CV; {df.nhom.nunique():,} nhóm đơn vị; {df.don_vi.nunique():,} đơn vị; {df.phuong.nunique()} phường; "
        f"giá cả căn trung vị {gmd:,.0f} triệu ({time.time() - t0:.0f} giây)")
    for th in FOLD:
        ms = [m for (t, m) in SRC if t == th]
        P = {m: doc_pred(df, khoa, SRC[(th, m)]) for m in ms}
        # đối chiếu MdAPE
        for m, p in P.items():
            md = float(np.median(np.abs(np.exp(p - df.y.values) - 1)) * 100); mo = mdape_mong_doi(bo, th, m)
            lech = None if mo is None else md - mo
            KIEM.append(dict(bo=bo, tinh_huong=th, mo_hinh=m, MdAPE_doc=md, MdAPE_n_bang=mo, lech=lech, nguon=SRC[(th, m)]))
            log(f"  kiểm {bo} {th} {m}: MdAPE đọc {md:.4f}% | n_bang_slide {mo if mo is None else round(mo, 4)} | lệch {lech if lech is None else f'{lech:+.5f}'}")
            if lech is None:
                log(f"    (không có dòng đối chiếu trong n_bang_slide.csv / g2_bang.csv)")
            elif abs(lech) > 0.05:
                ghi_csv(pd.DataFrame(KIEM), KQ / "o_kiem_mdape.csv")
                raise SystemExit(f"DỪNG: MdAPE {bo} {th} {m} lệch {lech:+.4f} điểm % > 0,05")
        cum_col = "phuong" if th == "S2" else "nhom"
        cl = pd.factorize(df[cum_col].values)[0]; Kc = cl.max() + 1
        W = np.random.default_rng(SEED).multinomial(Kc, np.ones(Kc) / Kc, size=B).astype(float)
        fold = FOLD[th]
        # ---- O1 ----
        KH = {m: Khoang(df.y.values - p, fold, cl) for m, p in P.items()}
        D = {m: tom_khoang(KH[m].tinh(), gmd) for m in P}
        S = {m: np.empty((B, 3)) for m in P}
        t1 = time.time()
        for i in range(B):
            for m in P:
                S[m][i] = tom_khoang(KH[m].tinh(W[i]), gmd)[:3]
        for m in P:
            R0 = KH[m].tinh(); wr = (np.exp(R0[:, 1] - R0[:, 0]) - 1) * 100
            lo = {j: ktc(S[m][:, j]) for j in range(3)}
            ROWS.append(dict(phan="khoang_80", bo=bo, tinh_huong=th, ten_tinh_huong=TEN_TH[th], muc_pct=MUC[th] * 100, mo_hinh=m, mo_ta=MO_TA[m],
                             n=len(df), nhom_bootstrap=cum_col, so_nhom=Kc,
                             do_phu_pct=D[m][0], do_phu_lo=lo[0][0], do_phu_hi=lo[0][1],
                             do_rong_pct=D[m][1], do_rong_lo=lo[1][0], do_rong_hi=lo[1][1],
                             do_rong_fold_min=wr.min(), do_rong_fold_max=wr.max(),
                             do_rong_trieu=D[m][2], do_rong_trieu_lo=lo[2][0], do_rong_trieu_hi=lo[2][1],
                             gia_can_md=gmd, he_so_duoi=D[m][3], he_so_tren=D[m][4], nguon=SRC[(th, m)]))
            log(f"  O1 {bo} {th} {m}: phủ {D[m][0]:.1f}% [{lo[0][0]:.1f}; {lo[0][1]:.1f}]; rộng {D[m][1]:.1f}% [{lo[1][0]:.1f}; {lo[1][1]:.1f}] "
                f"(fold {wr.min():.1f}–{wr.max():.1f}); {D[m][2] / 1000:.2f} tỷ/căn {gmd / 1000:.2f} tỷ [{lo[2][0] / 1000:.2f}; {lo[2][1] / 1000:.2f}]")
        for a, c in caps:
            if a in P and c in P:
                d1 = S[a][:, 1] - S[c][:, 1]; d2 = S[a][:, 2] - S[c][:, 2]; d0 = S[a][:, 0] - S[c][:, 0]
                ROWS.append(dict(phan="khoang_80", bo=bo, tinh_huong=th, ten_tinh_huong=TEN_TH[th], muc_pct=MUC[th] * 100, mo_hinh=f"{a} − {c}",
                                 mo_ta=f"{MO_TA[a]} so với {MO_TA[c]}", n=len(df), nhom_bootstrap=cum_col, so_nhom=Kc,
                                 do_phu_pct=D[a][0] - D[c][0], do_phu_lo=ktc(d0)[0], do_phu_hi=ktc(d0)[1],
                                 do_rong_pct=D[a][1] - D[c][1], do_rong_lo=ktc(d1)[0], do_rong_hi=ktc(d1)[1],
                                 do_rong_trieu=D[a][2] - D[c][2], do_rong_trieu_lo=ktc(d2)[0], do_rong_trieu_hi=ktc(d2)[1], gia_can_md=gmd,
                                 nguon=f"{SRC[(th, a)]} ; {SRC[(th, c)]}"))
                log(f"  O1 {bo} {th} {a} − {c}: rộng {D[a][1] - D[c][1]:+.1f} điểm % [{ktc(d1)[0]:+.1f}; {ktc(d1)[1]:+.1f}]; "
                    f"{(D[a][2] - D[c][2]) / 1000:+.2f} tỷ [{ktc(d2)[0] / 1000:+.2f}; {ktc(d2)[1] / 1000:+.2f}]")
        log(f"  (bootstrap khoảng {time.time() - t1:.0f} giây)")
        # ---- O1 bản phụ: tercile số tin cùng phường trong phần học của fold ----
        if th == "S2":
            log("  bản phụ tercile: không áp dụng ở S2 (phường của tin cần đoán không có tin nào trong phần học → mọi tin có số tin cùng phường = 0)")
        else:
            nph = np.zeros(len(df))
            for f in np.unique(fold):
                te = fold == f; tr = (~te) & KEEP[th]
                cnt = df.phuong[tr].value_counts()
                nph[te] = df.phuong[te].map(cnt).fillna(0).values
            c1, c2 = np.quantile(nph, [1 / 3, 2 / 3])
            ter = np.where(nph <= c1, 0, np.where(nph <= c2, 1, 2))
            for m, p in P.items():
                e = df.y.values - p
                q10, q90 = np.empty(len(df)), np.empty(len(df))
                for f in np.unique(fold):
                    for t in range(3):
                        o = (fold != f) & (ter == t); tt = (fold == f) & (ter == t)
                        if o.sum() < 50 or not tt.any():
                            q10[tt], q90[tt] = np.nan, np.nan; continue
                        q10[tt], q90[tt] = np.quantile(e[o], [0.1, 0.9])
                R0 = KH[m].tinh(); qg10 = np.empty(len(df)); qg90 = np.empty(len(df))
                for (r, F) in zip(R0, KH[m].F):
                    qg10[fold == F["f"]], qg90[fold == F["f"]] = r[0], r[1]
                for t in range(3):
                    mm = ter == t; ok = mm & np.isfinite(q10)
                    TER.append(dict(bo=bo, tinh_huong=th, mo_hinh=m, tercile=t + 1, so_tin_cung_phuong_min=float(nph[mm].min()),
                                    so_tin_cung_phuong_max=float(nph[mm].max()), n=int(mm.sum()),
                                    phu_khoang_chung_pct=float(np.mean((e[mm] >= qg10[mm]) & (e[mm] <= qg90[mm])) * 100),
                                    rong_khoang_chung_pct=float(np.median(np.exp(qg90[mm] - qg10[mm]) - 1) * 100),
                                    phu_khoang_rieng_pct=float(np.mean((e[ok] >= q10[ok]) & (e[ok] <= q90[ok])) * 100) if ok.any() else np.nan,
                                    rong_khoang_rieng_pct=float(np.median(np.exp(q90[ok] - q10[ok]) - 1) * 100) if ok.any() else np.nan,
                                    MdAPE=float(np.median(np.abs(np.exp(-e[mm]) - 1)) * 100)))
            log(f"  tercile số tin cùng phường (phần học): ngưỡng {c1:.0f} / {c2:.0f}")
        # ---- O2: xếp hạng đơn vị, phường ----
        for cap, nmin, clc in [("don_vi", 3, cum_col), ("phuong", 10, "phuong")]:
            X, vuot = bang_xh(df, P, cap, nmin, clc)
            clx = pd.factorize(X.cum.values)[0]; Kx = clx.max() + 1
            Wx = np.random.default_rng(SEED).multinomial(Kx, np.ones(Kx) / Kx, size=B)
            Dx = {m: chi_so_xh(X.y_md.values, X[m].values) for m in P}
            Sx = {m: np.array([chi_so_xh(X.y_md.values, X[m].values, Wx[i][clx]) for i in range(B)]) for m in P}
            ten_cap = "xep_hang_don_vi" if cap == "don_vi" else "xep_hang_phuong"
            for m in P:
                l0, l1 = ktc(Sx[m][:, 0]), ktc(Sx[m][:, 1])
                ROWS.append(dict(phan=ten_cap, bo=bo, tinh_huong=th, ten_tinh_huong=TEN_TH[th], muc_pct=MUC[th] * 100, mo_hinh=m, mo_ta=MO_TA[m],
                                 n=int(X.n.sum()), so_khu=len(X), nhom_bootstrap=clc, so_nhom=Kx, khu_vuot_nhom=vuot,
                                 spearman=Dx[m][0], spearman_lo=l0[0], spearman_hi=l0[1],
                                 top20_dung_pct=Dx[m][1], top20_dung_lo=l1[0], top20_dung_hi=l1[1], nguon=SRC[(th, m)]))
                log(f"  O2 {ten_cap} {bo} {th} {m}: {len(X)} khu (≥ {nmin} tin; {Kx} nhóm bootstrap; khu thuộc > 1 nhóm: {vuot}); "
                    f"Spearman {Dx[m][0]:.3f} [{l0[0]:.3f}; {l0[1]:.3f}]; nhóm 20% đắt nhất đúng {Dx[m][1]:.1f}% [{l1[0]:.1f}; {l1[1]:.1f}]")
            for a, c in caps:
                if a in P and c in P:
                    d0 = Sx[a][:, 0] - Sx[c][:, 0]; d1 = Sx[a][:, 1] - Sx[c][:, 1]
                    ROWS.append(dict(phan=ten_cap, bo=bo, tinh_huong=th, ten_tinh_huong=TEN_TH[th], muc_pct=MUC[th] * 100, mo_hinh=f"{a} − {c}",
                                     mo_ta=f"{MO_TA[a]} so với {MO_TA[c]}", n=int(X.n.sum()), so_khu=len(X), nhom_bootstrap=clc, so_nhom=Kx,
                                     spearman=Dx[a][0] - Dx[c][0], spearman_lo=ktc(d0)[0], spearman_hi=ktc(d0)[1],
                                     top20_dung_pct=Dx[a][1] - Dx[c][1], top20_dung_lo=ktc(d1)[0], top20_dung_hi=ktc(d1)[1],
                                     nguon=f"{SRC[(th, a)]} ; {SRC[(th, c)]}"))
                    log(f"  O2 {ten_cap} {bo} {th} {a} − {c}: Spearman {Dx[a][0] - Dx[c][0]:+.3f} [{ktc(d0)[0]:+.3f}; {ktc(d0)[1]:+.3f}]; "
                        f"top 20% {Dx[a][1] - Dx[c][1]:+.1f} [{ktc(d1)[0]:+.1f}; {ktc(d1)[1]:+.1f}]")
        log(f"  [{bo} {th}] xong ({time.time() - t0:.0f} giây từ đầu bộ)")
    del df

ghi_csv(pd.DataFrame(ROWS), KQ / "o_bang.csv")
ghi_csv(pd.DataFrame(KIEM), KQ / "o_kiem_mdape.csv")
ghi_csv(pd.DataFrame(TER), KQ / "o_khoang_tercile.csv")
log(f"\nGhi o_bang.csv ({len(ROWS)} dòng), o_kiem_mdape.csv ({len(KIEM)} dòng), o_khoang_tercile.csv ({len(TER)} dòng). Lệch MdAPE lớn nhất: "
    f"{max(abs(k['lech']) for k in KIEM if k['lech'] is not None):.5f} điểm %. Xong o1.")

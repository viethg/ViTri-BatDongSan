# TP. HCM h8s (decision_log điểm 361): h8 nhưng TF-IDF loại khỏi từ vựng (i) mọi n-gram chứa "tỏi" hoặc "lít"; (ii) mọi n-gram chứa cặp liền "<số> củ" hoặc "<số> k".
# Không loại "củ", "k" đứng riêng, không loại "vuông". Lớp che và vector của h7 giữ nguyên. Loại cột trước rồi mới chuẩn hóa l2 (như phép bỏ cụm giá của 7e).
#   a  : (2) quét cụm từ giá trên từ vựng TF-IDF (luật dừng áp trên từ vựng h8s); (3) gần trùng và tin mẫu trên OOF h8; (3b) phần giảm sai số của h8 ở 906 tin lóng giá.
#   qd : (4) QĐ h8s − h7 (luật như 7e, kể cả điều khoản > 0,02); báo thêm h8s − h8.
#   gia: (5) phép giả xáo văn bản cho h8s (h7 + điểm Ridge h8s trên văn bản đã xáo).
# Điểm 362: phần qd/gia tính điểm Ridge bằng TF-IDF nhanh (src/w4/w6_tfidf_nhanh.py, kho đếm cache/w4/hcm_h8/kho_dem_cv.npz); đã kiểm lệch 0 so với cách cũ.
# Chạy: python src/w4/w6_h8s.py a|qd|gia → results/w4/h8s_*.csv, log_h8s.txt; OOF results/w4/oof_hcm/h8s__fold_don_vi_s42.parquet
import sys, time, re, ast, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from pathlib import Path
from sklearn.decomposition import PCA
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import Ridge
from sklearn.preprocessing import normalize
from eval_lib import bootstrap_r2, metrics, LocationEncoder, git_commit, SEED, ROOT
from features import V6_PARAMS
import w6_7e_lib as E7
from w6_phan_ra import phan_ra

MODE = sys.argv[1]; assert MODE in ("a", "qd", "gia")
COL, K = "fold_don_vi_s42", 32
LOG = open(ROOT / "results/w4/log_h8s.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | {MODE} | điểm 361 | commit {git_commit()} =====")
def lay(path, names):
    """Định nghĩa nguyên văn (hàm / gán) từ một script, không chạy phần còn lại."""
    src = Path(ROOT / path).read_text(encoding="utf-8"); tree = ast.parse(src); ns = {"np": np, "re": re}
    nodes = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in names) or
             (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in names for t in n.targets))]
    exec(compile(ast.Module(body=nodes, type_ignores=[]), path, "exec"), ns); return ns

# ---- dữ liệu như w6_h8_phep_thu.py (đoạn dựng b của hcm_mo_hinh.py) ----
src = open(ROOT / "src/w4/hcm_mo_hinh.py", encoding="utf-8").read()
dung = src[src.index("d = pd.read_parquet"):src.index("def loc(tr, te, nhom):")]
dung = dung.replace('say(f"Phần CV', '_ = (f"Phần CV').replace('say(f"h1:', '_ = (f"h1:')
g = {"np": np, "pd": pd, "ROOT": ROOT, "NFC": lambda s: unicodedata.normalize("NFC", str(s)).strip(), "BO": ["co_mat_tien", "co_khu_do_thi"]}
exec("from features import V1, V2, CAT_P1\n" + dung, g)
b, F, y, H2 = g["b"], g["F"], g["y"], g["H2"]
vb = pd.read_parquet(ROOT / "cache/w4/hcm/h7_van_ban_che.parquet"); assert (vb.id.values == b.id.values).all()
goc = vb.van_ban.values; txt = np.array([unicodedata.normalize("NFC", t).lower() for t in goc], dtype=object); del vb
fold = F[COL].values
def oof(tag):
    d = pd.read_parquet(ROOT / f"results/w4/oof_hcm/{tag}__{COL}.parquet"); assert (d.id.values == b.id.values).all() and np.allclose(d.y.values, y); return d.pred.values
P = {"h7": oof("h7"), "h8": oof("h8")}
CACHE = ROOT / "cache/w4/hcm_h8"; CACHE.mkdir(parents=True, exist_ok=True)
LONG_GIA = re.compile(r"<số>\s*(?:tỏi|củ|k|lít)(?![\wÀ-ỹ²])", re.I)          # 906 tin lóng giá (điểm 360)
LG = np.array([bool(LONG_GIA.search(t)) for t in goc])
assert LG.sum() == 906, f"số tin lóng giá {LG.sum()} khác 906 (điểm 360)"


def loai_h8s(ng):
    """True nếu n-gram bị loại khỏi từ vựng h8s."""
    t = ng.split(" ")
    return ("tỏi" in t) or ("lít" in t) or any(t[i] == "<số>" and t[i + 1] in ("củ", "k") for i in range(len(t) - 1))


def tfidf_s(a_txt):
    """TF-IDF cấu hình 7e, norm=None, khớp trên a_txt; trả (vectorizer, mặt nạ cột giữ)."""
    v = E7.tfidf(); v.set_params(norm=None); Xa = v.fit_transform(a_txt)
    return v, Xa, ~np.array([loai_h8s(t) for t in v.get_feature_names_out()])


def kc(t_, a_idx, c_idx):
    v, Xa, giu = tfidf_s(t_[a_idx]); Xc = v.transform(t_[c_idx])
    return Ridge(alpha=3.0).fit(normalize(Xa[:, giu]), y[a_idx]).predict(normalize(Xc[:, giu]))


def so_sanh(PP, ten, base="h7", mask=None, chi_so=False):
    m = np.ones(len(y), bool) if mask is None else mask; yy = y[m]
    bs = bootstrap_r2(yy, {base: PP[base][m], ten: PP[ten][m]}, b.nhom_don_vi.values[m], base=base).set_index("mô_hình")
    r2 = lambda p: 1 - ((yy - p[m]) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
    r = dict(mo_hinh=ten, nen=base, R2_nen=r2(PP[base]), R2=r2(PP[ten]), dR2=r2(PP[ten]) - r2(PP[base]), dR2_lo=bs.loc[ten, "dR2_lo"], dR2_hi=bs.loc[ten, "dR2_hi"])
    if chi_so:
        cl = pd.factorize(b.nhom_don_vi.values[m])[0]; KC = cl.max() + 1
        W = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)
        def cs(p, w):
            ape = np.abs(np.exp(p - yy) - 1) * 100; o = np.argsort(ape); cw = np.cumsum(w[o])
            return dict(MdAPE=ape[o][np.searchsorted(cw, cw[-1] / 2)], MAE=np.average(np.abs(np.exp(p) - np.exp(yy)), weights=w),
                        PPE10=np.average(ape < 10, weights=w) * 100, PPE20=np.average(ape < 20, weights=w) * 100)
        one = np.ones(len(yy)); a, b0 = cs(PP[ten][m], one), cs(PP[base][m], one)
        BA = pd.DataFrame([cs(PP[ten][m], w[cl]) for w in W]); BB = pd.DataFrame([cs(PP[base][m], w[cl]) for w in W])
        for k in ["MdAPE", "MAE", "PPE10", "PPE20"]:
            r |= {f"{k}_nen": b0[k], k: a[k], f"d{k}": a[k] - b0[k], f"d{k}_lo": np.percentile(BA[k] - BB[k], 2.5), f"d{k}_hi": np.percentile(BA[k] - BB[k], 97.5)}
    return r


def in_dong(r):
    s = f"{r['mo_hinh']} − {r['nen']}: R² {r['R2_nen']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}]"
    if "dMdAPE" in r: s += "".join(f" | Δ{k} {r[f'd{k}']:+.2f} [{r[f'd{k}_lo']:+.2f}; {r[f'd{k}_hi']:+.2f}]" for k in ["MdAPE", "MAE", "PPE10", "PPE20"])
    return s


if MODE == "a":
    say(f"Tin có lóng giá (<số> tỏi/củ/k/lít): {LG.sum():,}")
    # ---------- 2. quét từ vựng ----------
    t0 = time.time(); v, X, giu = tfidf_s(txt); ng = v.get_feature_names_out()
    Xn = normalize(X[:, giu]); rd = Ridge(alpha=3.0).fit(Xn, y); ngs = ng[giu]; cf = rd.coef_; tong = np.abs(cf).sum()
    so_tin = np.asarray((X[:, giu] > 0).sum(0)).ravel()
    ns7 = lay("src/w4/kiem_7e_trung_thuc.py", ["GIA", "SO_CHU", "la_gia"])
    DVG = {"tỷ", "tỉ", "triệu", "tr", "nghìn", "ngàn", "củ", "tỏi", "lít", "k"}; so_tu = {"<số>"} | set(ns7["SO_CHU"])
    def lien(t):
        t = t.split(" "); return any(t[i] in so_tu and t[i + 1] in DVG for i in range(len(t) - 1))
    m_lien_full = np.array([lien(t) for t in ng])
    say(f"Từ vựng đầy đủ: {len(ng):,} cụm; h8s loại {(~giu).sum():,} cụm; cụm có số liền đơn vị giá trong từ vựng đầy đủ: {m_lien_full.sum():,} ({time.time() - t0:.0f} giây)")
    say("  Ví dụ cụm bị loại: " + ", ".join(ng[~giu][:15]))
    m_gia = np.array([ns7["la_gia"](t) for t in ngs]); toks = [t.split(" ") for t in ngs]
    m_dv = np.array([bool(set(t) & DVG) for t in toks]); m_lien = np.array([lien(t) for t in ngs]); ti_dv = np.abs(cf[m_dv]).sum() / tong
    Q = pd.DataFrame({"cum_tu": ngs, "so_tin": so_tin, "he_so": cf, "la_gia_7e": m_gia, "co_don_vi_gia": m_dv, "so_lien_don_vi": m_lien})
    Q[Q.la_gia_7e | Q.co_don_vi_gia].sort_values("he_so", key=np.abs, ascending=False).to_csv(ROOT / "results/w4/h8s_quet.csv", index=False, encoding="utf-8-sig")
    say(f"Từ vựng h8s: {len(ngs):,} cụm. Cụm la_gia của 7e: {m_gia.sum():,}, {np.abs(cf[m_gia]).sum() / tong:.1%} tổng |hệ số| (Đà Nẵng 4,1%)")
    for w in sorted(DVG):
        k = np.array([w in t for t in toks]); say(f"  '{w}': {k.sum():4d} cụm, |hệ số| lớn nhất {np.abs(cf[k]).max() if k.any() else 0:.3f}")
    say(f"Cụm có đơn vị giá: {m_dv.sum():,} ({ti_dv:.2%} tổng |hệ số|); cụm có số liền đơn vị giá: {m_lien.sum():,}")
    for r in Q[Q.co_don_vi_gia].sort_values("he_so", key=np.abs, ascending=False).head(15).itertuples():
        say(f"    {r.cum_tu:30s} số tin {r.so_tin:7,}  hệ số {r.he_so:+.3f}{'  (SỐ LIỀN ĐƠN VỊ)' if r.so_lien_don_vi else ''}")
    say("20 cụm có |hệ số| lớn nhất (từ vựng h8s):")
    for r in Q.sort_values("he_so", key=np.abs, ascending=False).head(20).itertuples():
        say(f"    {r.cum_tu:30s} số tin {r.so_tin:7,}  hệ số {r.he_so:+.3f}")
    del X, Xn
    if m_lien.any() or ti_dv >= 0.01:
        say(f"DỪNG ở mục 2: {m_lien.sum()} cụm có số liền đơn vị giá; cụm có đơn vị giá {ti_dv:.2%} |hệ số| (ngưỡng 1%)."); LOG.close(); sys.exit(3)
    say("Mục 2 sạch.")

    # ---------- 3. gần trùng và tin mẫu; 3b. 906 tin lóng giá ----------
    gan_trung = lay("src/w4/cham_tap_khoa.py", ["gan_trung"])["gan_trung"]
    V = np.load(ROOT / "cache/w4/hcm/h7_vec_che.npy"); area = np.exp(b.ln_area.values); unit = b.unit_cv.values
    DUP = np.zeros(len(b), bool); MAU = np.zeros(len(b), bool); t0 = time.time()
    for f in range(5):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        assert not np.isin(unit[te], unit[tr]).any()
        DUP[te] = gan_trung(V, area, tr, te)
        mm = {}
        for i in tr:
            if len(goc[i]) >= 50: mm.setdefault(goc[i], set()).add(unit[i])
        MAU[te] = [len(goc[i]) >= 50 and len(mm.get(goc[i], set()) - {unit[i]}) > 0 for i in te]
    say(f"Gần trùng: {DUP.sum():,} tin; tin mẫu: {MAU.sum():,} tin ({time.time() - t0:.0f} giây)")
    sse_tong = ((y - P["h7"]) ** 2).sum() - ((y - P["h8"]) ** 2).sum(); rows = []
    for ten, M in [("toàn bộ", np.ones(len(b), bool)), ("gần trùng: CÓ", DUP), ("gần trùng: KHÔNG", ~DUP), ("tin mẫu: CÓ", MAU), ("tin mẫu: KHÔNG", ~MAU),
                   ("lóng giá: CÓ", LG), ("lóng giá: KHÔNG", ~LG)]:
        r = dict(nhom=ten, n=int(M.sum()), **so_sanh(P, "h8", mask=M))
        r["phan_giam_SSE"] = (((y[M] - P["h7"][M]) ** 2).sum() - ((y[M] - P["h8"][M]) ** 2).sum()) / sse_tong
        if not ten.startswith("lóng"):
            _, Hp = phan_ra(b[M].reset_index(drop=True), y[M], {"h7": P["h7"][M], "h8": P["h8"][M]}, base="h7"); h = Hp.iloc[0]
            r |= dict(d_giua=h.d_giua, d_giua_lo=h.d_giua_lo, d_giua_hi=h.d_giua_hi, d_trong=h.d_trong, d_trong_lo=h.d_trong_lo, d_trong_hi=h.d_trong_hi)
        rows.append(r)
        s = f"  {ten:18s} n {r['n']:7,} | R² {r['R2_nen']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] | phần giảm SSE {r['phan_giam_SSE']:.1%}"
        if "d_giua" in r: s += f" | Δgiữa {r['d_giua']:+.4f} [{r['d_giua_lo']:+.4f}; {r['d_giua_hi']:+.4f}] | Δtrong {r['d_trong']:+.4f} [{r['d_trong_lo']:+.4f}; {r['d_trong_hi']:+.4f}]"
        say(s)
    T = pd.DataFrame(rows); T.to_csv(ROOT / "results/w4/h8s_hoc_thuoc.csv", index=False, encoding="utf-8-sig"); Ti = T.set_index("nhom"); dung = False
    for ten in ["gần trùng", "tin mẫu"]:
        k, c = Ti.loc[ten + ": KHÔNG"], Ti.loc[ten + ": CÓ"]
        say(f"{ten}: nhóm KHÔNG ΔR² {k.dR2:+.4f} → {'≥ 0,02: loại khả năng học thuộc' if k.dR2 >= 0.02 else '< 0,02: KHÔNG loại được'}; "
            f"nhóm CÓ chiếm {c.phan_giam_SSE:.1%} phần giảm SSE → {'≥ 50%: DỪNG' if c.phan_giam_SSE >= 0.5 else '< 50%'}")
        dung |= (k.dR2 < 0.02) or (c.phan_giam_SSE >= 0.5)
    c = Ti.loc["lóng giá: CÓ"]
    say(f"3b. 906 tin lóng giá chiếm {c.phan_giam_SSE:.2%} phần giảm SSE (tỉ lệ số tin {LG.mean():.2%}; ngưỡng dừng 3,5%) → {'DỪNG' if c.phan_giam_SSE >= 0.035 else 'không dồn'}")
    dung |= c.phan_giam_SSE >= 0.035
    if dung:
        say("DỪNG ở mục 3 / 3b."); LOG.close(); sys.exit(3)
    say("Phần A sạch: được chạy phần B.")

else:
    E = np.load(ROOT / "cache/w4/hcm/h7_vec_che.npy"); TXT = [f"txt_{i:02d}" for i in range(K)]
    E7.kiem_trung(); DC = E7.dieu_che(b, txt)
    for c in E7.DC_COLS: b[c] = DC[c].values
    def loc(tr, te):
        sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=b["nhom_don_vi"].values[tr])
        parts = [LocationEncoder().fit(b.iloc[tr[a]], y[tr[a]]).transform(b.iloc[tr[c]]) for a, c in sp]
        return pd.concat(parts).loc[b.index[tr]], LocationEncoder().fit(b.iloc[tr], y[tr]).transform(b.iloc[te])
    ten = "h8s" if MODE == "qd" else "h8s_gia"
    import scipy.sparse as sp, w6_tfidf_nhanh as TN
    z = np.load(CACHE / "kho_dem_cv.npz", allow_pickle=True); Ck = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"])); Pk = Ck.copy(); Pk.data = z["pos"]
    assert Ck.shape[0] == len(b); kho = dict(C=Ck, names=z["names"], P=Pk); del z
    if MODE == "gia":                                                  # xáo văn bản = xáo dòng của kho đếm (cùng hoán vị)
        pi = np.random.default_rng(SEED).permutation(len(txt)); kho = dict(C=Ck[pi], names=kho["names"], P=Pk[pi])
    giu_cot = ~np.array([loai_h8s(t) for t in kho["names"]]); say(f"Kho đếm: {Ck.shape[1]:,} cụm; h8s loại {(~giu_cot).sum()} cụm của kho")
    if MODE == "gia": say("Đã xáo văn bản giữa các tin phần CV (seed 42); chỉ điểm Ridge h8s, không 15 cột điều chế (như phép giả của 7e).")
    p = np.full(len(b), np.nan); t0 = time.time()
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        fz = CACHE / f"diem_{ten}_f{f}.npz"
        if fz.exists():
            z = np.load(fz); assert (z["tr"] == tr).all() and (z["te"] == te).all(); s_tr, s_te = z["s_tr"], z["s_te"]
        else:
            s_tr, s_te = TN.diem_mot(kho, y, b.nhom_don_vi.values, tr, te, giu_cot=giu_cot); np.savez(fz, tr=tr, te=te, s_tr=s_tr, s_te=s_te)
        Ltr, Lte = loc(tr, te); pca = PCA(K, random_state=SEED).fit(E[tr])
        Xtr = b.iloc[tr][H2].join(Ltr).join(pd.DataFrame(pca.transform(E[tr]), columns=TXT, index=b.index[tr])).assign(txt_ridge=s_tr)
        Xte = b.iloc[te][H2].join(Lte).join(pd.DataFrame(pca.transform(E[te]), columns=TXT, index=b.index[te])).assign(txt_ridge=s_te)
        if MODE == "qd":
            Xtr = Xtr.join(b.iloc[tr][E7.DC_COLS]); Xte = Xte.join(b.iloc[te][E7.DC_COLS])
        p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
        say(f"  fold {f}: xong ({time.time() - t0:.0f} giây)")
    pd.DataFrame({"id": b.id, "y": y, "pred": p}).to_parquet(ROOT / f"results/w4/oof_hcm/{ten}__{COL}.parquet")
    P[ten] = p
    if MODE == "qd":
        r = so_sanh(P, "h8s", chi_so=True)
        if r["dR2_lo"] > 0 and r["dR2"] >= 0.005:
            r["ket_luan"] = ("QUA LUẬT nhưng ΔR² > 0,02: chỉ GIỮ khi phép giả (mục 5) đạt" if r["dR2"] > 0.02 else "GIỮ → h8s là bậc cuối TP. HCM")
        else:
            r["ket_luan"] = "KHÔNG GIỮ → h7 giữ nguyên"
        r2 = so_sanh(P, "h8s", base="h8", chi_so=True); r2["ket_luan"] = "mô tả"
        pd.DataFrame([r, r2]).to_csv(ROOT / "results/w4/h8s.csv", index=False, encoding="utf-8-sig")
        say(in_dong(r) + f" → {r['ket_luan']}"); say(in_dong(r2) + " (mô tả)")
        M, H = phan_ra(b, y, {k: P[k] for k in ["h7", "h8", "h8s"]}, base="h7")
        M.to_csv(ROOT / "results/w4/h8s_phan_ra.csv", index=False, encoding="utf-8-sig"); H.to_csv(ROOT / "results/w4/h8s_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
        for x in M.itertuples():
            say(f"  {x.mo_hinh}: giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] | trong {x.trong:.4f} [{x.trong_lo:.4f}; {x.trong_hi:.4f}] | phần giữa {x.phan_giua_pct:.1f}%")
        for x in H.itertuples():
            say(f"  {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}]")
    else:
        r = so_sanh(P, "h8s_gia"); r["ket_luan"] = "đạt (|ΔR²| ≤ 0,002)" if abs(r["dR2"]) <= 0.002 else "KHÔNG đạt (|ΔR²| > 0,002): báo người dùng"
        pd.DataFrame([r]).to_csv(ROOT / "results/w4/h8s_gia.csv", index=False, encoding="utf-8-sig"); say(in_dong(r) + f" → {r['ket_luan']}")
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()

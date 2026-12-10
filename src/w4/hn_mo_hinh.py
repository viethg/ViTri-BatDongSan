# Hà Nội nhà đất: thang 2 bậc (docs/w4/SPEC_HA_NOI.md bản 2 S2; decision_log điểm 366, 370). Chỉ PHẦN CV, fold_don_vi_s42, V6_PARAMS.
#   hn_nen = cột H2 của TP. HCM (V2 bỏ co_mat_tien, co_khu_do_thi; điểm 297) + mức giá khu vực trong fold (fold trong theo nhóm đơn vị).
#   hn_7e  = hn_nen + điểm Ridge TF-IDF văn bản đã che (cấu hình 7e, từ vựng bỏ cụm lóng giá như h8s; lồng 5 fold trong theo nhóm đơn vị) + 15 cột điều chế.
#   Điểm Ridge tính bằng src/w4/w6_tfidf_nhanh.py (tách cụm một lần; đã kiểm lệch 0 so với TfidfVectorizer ở TP. HCM).
#   qd  : QĐ hn_7e − hn_nen (KTC > 0 và ΔR² ≥ 0,005; > 0,02 thì chỉ giữ khi 'kiem' đạt). ΔMdAPE, ΔMAE, ΔPPE10/20 [KTC]; phân rã giữa/trong.
#   kiem: kiểm rò rỉ như h8s: quét từ vựng; gần trùng (văn bản đã che trùng nguyên văn một tin học, diện tích ±1%) và tin mẫu (≥ 50 ký tự, đơn vị khác);
#         phép giả (xáo văn bản, hn_nen + điểm Ridge trên văn bản đã xáo; |ΔR²| ≤ 0,002).
# Chạy: python src/w4/hn_mo_hinh.py qd|kiem → results/w4/hn/hn_*.csv, log_hn_mo_hinh.txt; OOF results/w4/hn/oof/
import sys, time, re, ast, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from pathlib import Path
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import Ridge
from sklearn.preprocessing import normalize
from eval_lib import bootstrap_r2, metrics, LocationEncoder, git_commit, SEED, ROOT
from features import V6_PARAMS
import w6_7e_lib as E7
import w6_tfidf_nhanh as TN
from w6_h8s_lib import loai_h8s, kiem_h8s_lib
from w6_phan_ra import phan_ra

MODE = sys.argv[1]; assert MODE in ("qd", "kiem")
COL = "fold_don_vi_s42"; OUT = ROOT / "results/w4/hn"; OOF = OUT / "oof"; OOF.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_hn_mo_hinh.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | {MODE} | điểm 370 | commit {git_commit()} =====")

# ---- dữ liệu: đoạn dựng b của src/w4/hcm_mo_hinh.py, chỉ đổi đường dẫn sang Hà Nội ----
src = open(ROOT / "src/w4/hcm_mo_hinh.py", encoding="utf-8").read()
dung = src[src.index("d = pd.read_parquet"):src.index("def loc(tr, te, nhom):")]
dung = dung.replace('say(f"Phần CV', '_ = (f"Phần CV').replace('say(f"h1:', '_ = (f"h1:')
for a, b_ in [("data/processed/df_scope_hcm.parquet", "data/processed/df_scope_hn.parquet"), ("results/w4/hcm_folds.parquet", "results/w4/hn/hn_folds.parquet"),
              ("results/w4/hcm_groups.parquet", "results/w4/hn/hn_groups.parquet"), ("data/interim/hcm_tab_features.parquet", "data/interim/hn_tab_features.parquet")]:
    assert dung.count(a) == 1, a; dung = dung.replace(a, b_)
g = {"np": np, "pd": pd, "ROOT": ROOT, "NFC": lambda s: unicodedata.normalize("NFC", str(s)).strip(), "BO": ["co_mat_tien", "co_khu_do_thi"]}
exec("from features import V1, V2, CAT_P1\n" + dung, g)
b, F, y, H2 = g["b"], g["F"], g["y"], g["H2"]
vb = pd.read_parquet(ROOT / "cache/w4/hn/van_ban_che.parquet"); assert (vb.id.values == b.id.values).all()
goc = vb.van_ban.values; txt = np.array([unicodedata.normalize("NFC", t).lower() for t in goc], dtype=object); del vb
fold = F[COL].values; grp = b.nhom_don_vi.values
say(f"Phần CV Hà Nội: {len(b):,} tin; {b.nhom_don_vi.nunique():,} nhóm đơn vị; {b.phuong.nunique()} phường; phương sai y {y.var():.4f}; cột H2 {len(H2)}")
E7.kiem_trung(); DC = E7.dieu_che(b, txt)
for c in E7.DC_COLS: b[c] = DC[c].values
kiem_h8s_lib()
t0 = time.time(); KHO = TN.dem(txt); GIU = ~np.array([loai_h8s(t) for t in KHO["names"]])
say(f"Kho đếm: {KHO['C'].shape[1]:,} cụm (≥ 20 văn bản); loại {(~GIU).sum()} cụm lóng giá ({time.time() - t0:.0f} giây)")

def loc(tr, te):
    sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=grp[tr])
    parts = [LocationEncoder().fit(b.iloc[tr[a]], y[tr[a]]).transform(b.iloc[tr[c]]) for a, c in sp]
    return pd.concat(parts).loc[b.index[tr]], LocationEncoder().fit(b.iloc[tr], y[tr]).transform(b.iloc[te])
def chay(ten, kho=None, dc=False, nen=True):
    """hn_nen (+ điểm Ridge từ kho) (+ 15 cột điều chế). Trả (dự đoán hn_nen nếu nen, dự đoán mô hình)."""
    p0, p = np.full(len(b), np.nan), np.full(len(b), np.nan); t0 = time.time()
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        Ltr, Lte = loc(tr, te); Xtr, Xte = b.iloc[tr][H2].join(Ltr), b.iloc[te][H2].join(Lte)
        if nen: p0[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
        if kho is not None:
            s_tr, s_te = TN.diem_mot(kho, y, grp, tr, te, giu_cot=GIU)
            Xtr = Xtr.assign(txt_ridge=s_tr); Xte = Xte.assign(txt_ridge=s_te)
            if dc: Xtr = Xtr.join(b.iloc[tr][E7.DC_COLS]); Xte = Xte.join(b.iloc[te][E7.DC_COLS])
            p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
        say(f"  {ten} fold {f}: xong ({time.time() - t0:.0f} giây)")
    return p0, p
def luu(tag, p): pd.DataFrame({"id": b.id, "y": y, "pred": p}).to_parquet(OOF / f"{tag}__{COL}.parquet")
def nap(tag):
    d = pd.read_parquet(OOF / f"{tag}__{COL}.parquet"); assert (d.id.values == b.id.values).all() and np.allclose(d.y.values, y); return d.pred.values

cl = pd.factorize(grp)[0]; KC = cl.max() + 1
W = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)
def cs(p, w, yy):
    ape = np.abs(np.exp(p - yy) - 1) * 100; o = np.argsort(ape); cw = np.cumsum(w[o])
    return dict(MdAPE=ape[o][np.searchsorted(cw, cw[-1] / 2)], MAE=np.average(np.abs(np.exp(p) - np.exp(yy)), weights=w),
                PPE10=np.average(ape < 10, weights=w) * 100, PPE20=np.average(ape < 20, weights=w) * 100)
def so_sanh(PP, ten, base="hn_nen", mask=None, chi_so=False):
    m = np.ones(len(y), bool) if mask is None else mask; yy = y[m]
    bs = bootstrap_r2(yy, {base: PP[base][m], ten: PP[ten][m]}, grp[m], base=base).set_index("mô_hình")
    r2 = lambda p: 1 - ((yy - p[m]) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
    r = dict(mo_hinh=ten, nen=base, R2_nen=r2(PP[base]), R2=r2(PP[ten]), dR2=r2(PP[ten]) - r2(PP[base]), dR2_lo=bs.loc[ten, "dR2_lo"], dR2_hi=bs.loc[ten, "dR2_hi"])
    if chi_so:
        one = np.ones(len(yy)); a, b0 = cs(PP[ten][m], one, yy), cs(PP[base][m], one, yy)
        BA = pd.DataFrame([cs(PP[ten][m], w[cl[m]], yy) for w in W]); BB = pd.DataFrame([cs(PP[base][m], w[cl[m]], yy) for w in W])
        for k in ["MdAPE", "MAE", "PPE10", "PPE20"]:
            r |= {f"{k}_nen": b0[k], k: a[k], f"d{k}": a[k] - b0[k], f"d{k}_lo": np.percentile(BA[k] - BB[k], 2.5), f"d{k}_hi": np.percentile(BA[k] - BB[k], 97.5)}
    return r
def in_dong(r):
    s = f"{r['mo_hinh']} − {r['nen']}: R² {r['R2_nen']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}]"
    if "dMdAPE" in r: s += "".join(f" | Δ{k} {r[f'd{k}']:+.2f} [{r[f'd{k}_lo']:+.2f}; {r[f'd{k}_hi']:+.2f}]" for k in ["MdAPE", "MAE", "PPE10", "PPE20"])
    return s

if MODE == "qd":
    p0, p7 = chay("hn_nen + hn_7e", KHO, dc=True)
    luu("hn_nen", p0); luu("hn_7e", p7); P = {"hn_nen": p0, "hn_7e": p7}
    for k, v in P.items():
        m = metrics(y, v); say(f"{k}: R² {m['R2']:.4f} | MdAPE {m['MdAPE_pct']:.2f}%")
    r = so_sanh(P, "hn_7e", chi_so=True)
    if r["dR2_lo"] > 0 and r["dR2"] >= 0.005:
        r["ket_luan"] = "QUA LUẬT nhưng ΔR² > 0,02: chỉ GIỮ khi kiểm rò rỉ (chế độ kiem) đạt" if r["dR2"] > 0.02 else "GIỮ → bậc cuối Hà Nội = hn_7e"
    else:
        r["ket_luan"] = "KHÔNG GIỮ → bậc cuối Hà Nội = hn_nen"
    pd.DataFrame([r]).to_csv(OUT / "hn_qd.csv", index=False, encoding="utf-8-sig"); say(in_dong(r) + f" → {r['ket_luan']}")
    M, H = phan_ra(b, y, P, base="hn_nen")
    M.to_csv(OUT / "hn_phan_ra.csv", index=False, encoding="utf-8-sig"); H.to_csv(OUT / "hn_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
    for x in M.itertuples():
        say(f"  {x.mo_hinh}: giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] | trong {x.trong:.4f} [{x.trong_lo:.4f}; {x.trong_hi:.4f}] | phần giữa {x.phan_giua_pct:.1f}%")
    for x in H.itertuples():
        say(f"  {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}]")
else:
    P = {"hn_nen": nap("hn_nen"), "hn_7e": nap("hn_7e")}; dung = False
    # 1. quét từ vựng (như w6_h8s.py a, mục 2), trên từ vựng sau khi loại cụm lóng giá
    src7 = Path(ROOT / "src/w4/kiem_7e_trung_thuc.py").read_text(encoding="utf-8"); ns7 = {}
    for n in ast.parse(src7).body:
        if (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("GIA", "SO_CHU") for t in n.targets)) or (isinstance(n, ast.FunctionDef) and n.name == "la_gia"):
            exec(compile(ast.Module(body=[n], type_ignores=[]), "kiem_7e", "exec"), ns7)
    all_idx = np.arange(len(b)); Xa, _, keep = TN.tfidf_tu_dem(KHO, all_idx, all_idx[:1], norm=None); gk = GIU[keep]
    Xn = normalize(Xa[:, gk]); cf = Ridge(alpha=3.0).fit(Xn, y).coef_; ngs = KHO["names"][keep][gk]; tong = np.abs(cf).sum()
    DVG = {"tỷ", "tỉ", "triệu", "tr", "nghìn", "ngàn", "củ", "tỏi", "lít", "k"}; so_tu = {"<số>"} | set(ns7["SO_CHU"])
    toks = [t.split(" ") for t in ngs]
    m_lien = np.array([any(t[i] in so_tu and t[i + 1] in DVG for i in range(len(t) - 1)) for t in toks]); m_dv = np.array([bool(set(t) & DVG) for t in toks])
    m_gia = np.array([ns7["la_gia"](t) for t in ngs]); ti_dv = np.abs(cf[m_dv]).sum() / tong
    pd.DataFrame({"cum_tu": ngs, "he_so": cf, "la_gia_7e": m_gia, "co_don_vi_gia": m_dv, "so_lien_don_vi": m_lien})[lambda q: q.la_gia_7e | q.co_don_vi_gia].sort_values(
        "he_so", key=np.abs, ascending=False).to_csv(OUT / "hn_kiem_quet.csv", index=False, encoding="utf-8-sig")
    say(f"Quét: từ vựng {len(ngs):,} cụm; la_gia {m_gia.sum():,} ({np.abs(cf[m_gia]).sum() / tong:.1%} |hệ số|); có đơn vị giá {m_dv.sum():,} ({ti_dv:.2%}); số liền đơn vị giá {m_lien.sum()}")
    say("  20 cụm |hệ số| lớn nhất: " + "; ".join(f"{ngs[i]} {cf[i]:+.2f}" for i in np.argsort(-np.abs(cf))[:20]))
    if m_lien.any() or ti_dv >= 0.01: say("DỪNG ở mục quét."); dung = True
    # 2. gần trùng (văn bản đã che trùng nguyên văn + diện tích ±1%) và tin mẫu
    area = np.exp(b.ln_area.values); unit = b.unit_cv.values; DUP = np.zeros(len(b), bool); MAU = np.zeros(len(b), bool)
    for f in range(5):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f); assert not np.isin(unit[te], unit[tr]).any()
        mm, aa = {}, {}
        for i in tr:
            if len(goc[i]) >= 50: mm.setdefault(goc[i], set()).add(unit[i])
            aa.setdefault(goc[i], []).append(area[i])
        MAU[te] = [len(goc[i]) >= 50 and len(mm.get(goc[i], set()) - {unit[i]}) > 0 for i in te]
        DUP[te] = [any(abs(a - area[i]) <= 0.01 * area[i] for a in aa.get(goc[i], ())) for i in te]
    say(f"Gần trùng (văn bản đã che trùng + diện tích ±1%): {DUP.sum():,} tin; tin mẫu: {MAU.sum():,} tin")
    sse = ((y - P["hn_nen"]) ** 2).sum() - ((y - P["hn_7e"]) ** 2).sum(); rows = []
    for ten, M_ in [("gần trùng: CÓ", DUP), ("gần trùng: KHÔNG", ~DUP), ("tin mẫu: CÓ", MAU), ("tin mẫu: KHÔNG", ~MAU)]:
        if M_.sum() < 30: rows.append(dict(nhom=ten, n=int(M_.sum()))); say(f"  {ten}: n {int(M_.sum())} (< 30)"); continue
        r = dict(nhom=ten, n=int(M_.sum()), **so_sanh(P, "hn_7e", mask=M_)); r["phan_giam_SSE"] = (((y[M_] - P["hn_nen"][M_]) ** 2).sum() - ((y[M_] - P["hn_7e"][M_]) ** 2).sum()) / sse
        rows.append(r); say(f"  {ten:18s} n {r['n']:7,} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] | phần giảm SSE {r['phan_giam_SSE']:.1%}")
    T = pd.DataFrame(rows).set_index("nhom"); T.to_csv(OUT / "hn_kiem_hoc_thuoc.csv", encoding="utf-8-sig")
    for ten in ["gần trùng", "tin mẫu"]:
        k, c = T.loc[ten + ": KHÔNG"], T.loc[ten + ": CÓ"]; pc = c.get("phan_giam_SSE", 0.0); pc = 0.0 if pd.isna(pc) else pc
        ok = (k.dR2 >= 0.02) and (pc < 0.5); say(f"{ten}: nhóm KHÔNG ΔR² {k.dR2:+.4f}; nhóm CÓ {pc:.1%} phần giảm SSE → {'đạt' if ok else 'DỪNG'}"); dung |= not ok
    # 3. phép giả
    pi = np.random.default_rng(SEED).permutation(len(b)); KG = dict(C=KHO["C"][pi], names=KHO["names"], P=KHO["P"][pi])
    say("Phép giả: xáo văn bản giữa các tin (seed 42); chỉ điểm Ridge, không 15 cột điều chế.")
    _, pg = chay("hn_7e-giả", KG, dc=False, nen=False); luu("hn_7e_gia", pg); P["hn_7e-giả"] = pg
    r = so_sanh(P, "hn_7e-giả"); r["ket_luan"] = "đạt (|ΔR²| ≤ 0,002)" if abs(r["dR2"]) <= 0.002 else "KHÔNG đạt"
    pd.DataFrame([r]).to_csv(OUT / "hn_kiem_gia.csv", index=False, encoding="utf-8-sig"); say(in_dong(r) + f" → {r['ket_luan']}")
    dung |= abs(r["dR2"]) > 0.002
    say("Kết luận kiểm rò rỉ: " + ("CÓ MỤC KHÔNG ĐẠT → không giữ hn_7e cho tới khi người dùng quyết" if dung else "mọi mục đạt → GIỮ hn_7e, bậc cuối Hà Nội = hn_7e"))
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()

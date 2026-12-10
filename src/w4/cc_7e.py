# Chung cư Đà Nẵng: QĐ c3_7e − c3 (decision_log điểm 382). Chỉ PHẦN CV, fold_du_an_s42, tham số PARAMS_V4 như c3.
#   c3    = cột của c3 (như phần chung cư của src/w4/cham_tap_khoa.py; tính lại phải khớp OOF c3b, lệch ≤ 1e-9).
#   c3_7e = c3 + điểm Ridge TF-IDF văn bản đã che (cấu hình 7e, từ vựng bỏ cụm lóng giá như h8s; lồng 5 fold trong theo nhóm dự án) + 15 cột điều chế.
#   Điểm Ridge tính bằng src/w4/w6_tfidf_nhanh.py. Văn bản: cache/w4/cc/van_ban_che.parquet (src/w4/cc_che.py).
#   qd  : QĐ (KTC > 0 và ΔR² ≥ 0,005; > 0,02 thì chỉ giữ khi 'kiem' đạt). ΔMdAPE, ΔMAE, ΔPPE10/20 [KTC]. Bootstrap theo nhóm dự án.
#   kiem: như src/w4/hn_mo_hinh.py kiem: quét từ vựng; gần trùng và tin mẫu theo dự án; phép giả (|ΔR²| ≤ 0,002).
# Chạy: python src/w4/cc_7e.py qd|kiem → results/w4/cc/cc_7e_*.csv, log_cc_7e.txt; OOF results/w4/cc/oof/
import sys, time, ast, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w2"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from pathlib import Path
from sklearn.linear_model import Ridge
from sklearn.preprocessing import normalize
from eval_lib import bootstrap_r2, metrics, git_commit, SEED, ROOT
from p1_model_lib import PARAMS_V4
import w6_7e_lib as E7
import w6_tfidf_nhanh as TN
from w6_h8s_lib import loai_h8s, kiem_h8s_lib

MODE = sys.argv[1]; assert MODE in ("qd", "kiem")
COL = "fold_du_an_s42"; OUT = ROOT / "results/w4/cc"; OOF = OUT / "oof"; OOF.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_cc_7e.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | {MODE} | điểm 382 | commit {git_commit()} =====")

# ---- dữ liệu: như phần chung cư của cham_tap_khoa.py (X dựng trên toàn phạm vi, danh mục lấy từ phần CV), rồi chỉ giữ phần CV ----
S = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet"); F = pd.read_parquet(ROOT / "results/w4/cc_folds.parquet")
VB = pd.read_parquet(ROOT / "data/interim/cc_vi_tri_b.parquet"); assert (F.id.values == S.id.values).all() and (VB.id.values == S.id.values).all()
cvm = (S.tap == "cv").values
X = pd.DataFrame({"ln_dien_tich": np.log(S.area.values), "so_phong_ngu": pd.to_numeric(S.bedroom_count, errors="coerce").values,
                  "so_phong_tam": pd.to_numeric(S.bathroom_count, errors="coerce").values,
                  "huong_nha": S.house_direction.fillna("(trống)").astype("category").values,
                  "huong_ban_cong": S.balcony_direction.fillna("(trống)").astype("category").values,
                  "thang_idx": ((S.published_at.dt.year - 2025) * 12 + S.published_at.dt.month - 6).values})
for c in ["huong_nha", "huong_ban_cong"]:
    X[c] = pd.Categorical(X[c].astype(str), categories=sorted(X.loc[cvm, c].astype(str).unique()))
X[["x", "y_utm"]] = VB[["x", "y_utm"]].values
cv = np.flatnonzero(cvm); S = S.iloc[cv].reset_index(drop=True); X = X.iloc[cv].reset_index(drop=True); fold = F[COL].values[cv]
y = S.y.values; grp = S.nhom_du_an.values
unit = np.where(S.du_an.astype(str).values != "", S.du_an.astype(str).values, "(không dự án) " + S.id.astype(str).values)   # tin không có dự án: mỗi tin một đơn vị (mỗi tin vốn là một nhóm riêng)
vb = pd.read_parquet(ROOT / "cache/w4/cc/van_ban_che.parquet"); assert (vb.id.values == S.id.values).all()
goc = vb.van_ban.values; txt = np.array([unicodedata.normalize("NFC", t).lower() for t in goc], dtype=object); del vb
say(f"Phần CV chung cư: {len(S):,} tin; {S.du_an.nunique():,} dự án; {pd.Series(grp).nunique():,} nhóm dự án; phương sai y {y.var():.4f}")
# 15 cột điều chế (đầu vào từ cột gốc; với căn hộ phần lớn trống)
area = S.area.values.astype(float); mt = pd.to_numeric(S.frontage_width, errors="coerce").values
B = pd.DataFrame({"ln_area": np.log(area), "mt_tren_can_dt": mt / np.sqrt(area), "floor_count": pd.to_numeric(S.floor_count, errors="coerce").values})
E7.kiem_trung(); DC = E7.dieu_che(B, txt)
for c in E7.DC_COLS: X[c] = DC[c].values
say("Cột điều chế, tỷ lệ có giá trị / tỷ lệ bằng 1: " + "; ".join(f"{c[3:]} {DC[c].notna().mean():.1%}" + (f"/{(DC[c] == 1).mean():.1%}" if c not in ("dc_do_sau_lo", "dc_dien_tich_san") else "")
                                                       for c in E7.DC_COLS))
kiem_h8s_lib()
t0 = time.time(); KHO = TN.dem(txt); GIU = ~np.array([loai_h8s(t) for t in KHO["names"]])
say(f"Kho đếm: {KHO['C'].shape[1]:,} cụm (≥ 20 văn bản); loại {(~GIU).sum()} cụm lóng giá ({time.time() - t0:.0f} giây)")
C3 = ["ln_dien_tich", "so_phong_ngu", "so_phong_tam", "huong_nha", "huong_ban_cong", "thang_idx", "x", "y_utm"]

def chay(ten, kho=None, dc=False, nen=True):
    p0, p = np.full(len(S), np.nan), np.full(len(S), np.nan); t0 = time.time()
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        Xtr, Xte = X.iloc[tr][C3], X.iloc[te][C3]
        if nen: p0[te] = lgb.LGBMRegressor(**PARAMS_V4).fit(Xtr, y[tr]).predict(Xte)
        if kho is not None:
            s_tr, s_te = TN.diem_mot(kho, y, grp, tr, te, giu_cot=GIU)
            Xtr = Xtr.assign(txt_ridge=s_tr); Xte = Xte.assign(txt_ridge=s_te)
            if dc: Xtr = Xtr.join(X.iloc[tr][E7.DC_COLS]); Xte = Xte.join(X.iloc[te][E7.DC_COLS])
            p[te] = lgb.LGBMRegressor(**PARAMS_V4).fit(Xtr, y[tr]).predict(Xte)
        say(f"  {ten} fold {f}: xong ({time.time() - t0:.0f} giây)")
    return p0, p
def luu(tag, p): pd.DataFrame({"id": S.id, "y": y, "pred": p}).to_parquet(OOF / f"{tag}__{COL}.parquet")
def nap(tag):
    d = pd.read_parquet(OOF / f"{tag}__{COL}.parquet"); assert (d.id.values == S.id.values).all() and np.allclose(d.y.values, y); return d.pred.values

cl = pd.factorize(grp)[0]; KC = cl.max() + 1
W = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)
def cs(p, w, yy):
    ape = np.abs(np.exp(p - yy) - 1) * 100; o = np.argsort(ape); cw = np.cumsum(w[o])
    return dict(MdAPE=ape[o][np.searchsorted(cw, cw[-1] / 2)], MAE=np.average(np.abs(np.exp(p) - np.exp(yy)), weights=w),
                PPE10=np.average(ape < 10, weights=w) * 100, PPE20=np.average(ape < 20, weights=w) * 100)
def so_sanh(PP, ten, base="c3", mask=None, chi_so=False):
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
    p0, p7 = chay("c3 + c3_7e", KHO, dc=True)
    o = pd.read_parquet(ROOT / "results/w4/oof_cc/c3b__fold_du_an_s42.parquet").set_index("id").loc[S.id]
    l3 = np.abs(o.pred.values - p0).max(); say(f"Kiểm c3: lệch lớn nhất so với OOF c3b đã lưu {l3:.2e}"); assert l3 <= 1e-9, "c3 không khớp OOF: dừng"
    luu("c3", p0); luu("c3_7e", p7); P = {"c3": p0, "c3_7e": p7}
    for k, v in P.items():
        m = metrics(y, v); say(f"{k}: R² {m['R2']:.4f} | MdAPE {m['MdAPE_pct']:.2f}%")
    r = so_sanh(P, "c3_7e", chi_so=True)
    if r["dR2_lo"] > 0 and r["dR2"] >= 0.005:
        r["ket_luan"] = "QUA LUẬT nhưng ΔR² > 0,02: chỉ GIỮ khi kiểm rò rỉ (chế độ kiem) đạt" if r["dR2"] > 0.02 else "GIỮ → bậc cuối chung cư = c3_7e"
    else:
        r["ket_luan"] = "KHÔNG GIỮ → bậc cuối chung cư = c3"
    pd.DataFrame([r]).to_csv(OUT / "cc_7e_qd.csv", index=False, encoding="utf-8-sig"); say(in_dong(r) + f" → {r['ket_luan']}")
else:
    P = {"c3": nap("c3"), "c3_7e": nap("c3_7e")}; dung = False
    # 1. quét từ vựng (như hn_mo_hinh.py kiem)
    src7 = Path(ROOT / "src/w4/kiem_7e_trung_thuc.py").read_text(encoding="utf-8"); ns7 = {}
    for n in ast.parse(src7).body:
        if (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("GIA", "SO_CHU") for t in n.targets)) or (isinstance(n, ast.FunctionDef) and n.name == "la_gia"):
            exec(compile(ast.Module(body=[n], type_ignores=[]), "kiem_7e", "exec"), ns7)
    all_idx = np.arange(len(S)); Xa, _, keep = TN.tfidf_tu_dem(KHO, all_idx, all_idx[:1], norm=None); gk = GIU[keep]
    Xn = normalize(Xa[:, gk]); cf = Ridge(alpha=3.0).fit(Xn, y).coef_; ngs = KHO["names"][keep][gk]; tong = np.abs(cf).sum()
    DVG = {"tỷ", "tỉ", "triệu", "tr", "nghìn", "ngàn", "củ", "tỏi", "lít", "k"}; so_tu = {"<số>"} | set(ns7["SO_CHU"])
    toks = [t.split(" ") for t in ngs]
    m_lien = np.array([any(t[i] in so_tu and t[i + 1] in DVG for i in range(len(t) - 1)) for t in toks]); m_dv = np.array([bool(set(t) & DVG) for t in toks])
    m_gia = np.array([ns7["la_gia"](t) for t in ngs]); ti_dv = np.abs(cf[m_dv]).sum() / tong
    pd.DataFrame({"cum_tu": ngs, "he_so": cf, "la_gia_7e": m_gia, "co_don_vi_gia": m_dv, "so_lien_don_vi": m_lien})[lambda q: q.la_gia_7e | q.co_don_vi_gia].sort_values(
        "he_so", key=np.abs, ascending=False).to_csv(OUT / "cc_7e_kiem_quet.csv", index=False, encoding="utf-8-sig")
    say(f"Quét: từ vựng {len(ngs):,} cụm; la_gia {m_gia.sum():,} ({np.abs(cf[m_gia]).sum() / tong:.1%} |hệ số|); có đơn vị giá {m_dv.sum():,} ({ti_dv:.2%}); số liền đơn vị giá {m_lien.sum()}")
    say("  20 cụm |hệ số| lớn nhất: " + "; ".join(f"{ngs[i]} {cf[i]:+.2f}" for i in np.argsort(-np.abs(cf))[:20]))
    if m_lien.any() or ti_dv >= 0.01: say("DỪNG ở mục quét."); dung = True
    # 2. gần trùng (văn bản đã che trùng nguyên văn + diện tích ±1%) và tin mẫu (≥ 50 ký tự, dự án khác), theo dự án
    DUP = np.zeros(len(S), bool); MAU = np.zeros(len(S), bool)
    for f in range(5):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f); assert not np.isin(unit[te], unit[tr]).any()
        mm, aa = {}, {}
        for i in tr:
            if len(goc[i]) >= 50: mm.setdefault(goc[i], set()).add(unit[i])
            aa.setdefault(goc[i], []).append(area[i])
        MAU[te] = [len(goc[i]) >= 50 and len(mm.get(goc[i], set()) - {unit[i]}) > 0 for i in te]
        DUP[te] = [any(abs(a - area[i]) <= 0.01 * area[i] for a in aa.get(goc[i], ())) for i in te]
    say(f"Gần trùng (văn bản đã che trùng + diện tích ±1%): {DUP.sum():,} tin; tin mẫu: {MAU.sum():,} tin")
    sse = ((y - P["c3"]) ** 2).sum() - ((y - P["c3_7e"]) ** 2).sum(); rows = []
    for ten, M_ in [("gần trùng: CÓ", DUP), ("gần trùng: KHÔNG", ~DUP), ("tin mẫu: CÓ", MAU), ("tin mẫu: KHÔNG", ~MAU)]:
        if M_.sum() < 30: rows.append(dict(nhom=ten, n=int(M_.sum()))); say(f"  {ten}: n {int(M_.sum())} (< 30)"); continue
        r = dict(nhom=ten, n=int(M_.sum()), **so_sanh(P, "c3_7e", mask=M_)); r["phan_giam_SSE"] = (((y[M_] - P["c3"][M_]) ** 2).sum() - ((y[M_] - P["c3_7e"][M_]) ** 2).sum()) / sse
        rows.append(r); say(f"  {ten:18s} n {r['n']:7,} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] | phần giảm SSE {r['phan_giam_SSE']:.1%}")
    T = pd.DataFrame(rows).set_index("nhom"); T.to_csv(OUT / "cc_7e_kiem_hoc_thuoc.csv", encoding="utf-8-sig")
    for ten in ["gần trùng", "tin mẫu"]:
        k, c = T.loc[ten + ": KHÔNG"], T.loc[ten + ": CÓ"]; pc = c.get("phan_giam_SSE", 0.0); pc = 0.0 if pd.isna(pc) else pc
        ok = (k.dR2 >= 0.02) and (pc < 0.5); say(f"{ten}: nhóm KHÔNG ΔR² {k.dR2:+.4f}; nhóm CÓ {pc:.1%} phần giảm SSE → {'đạt' if ok else 'DỪNG'}"); dung |= not ok
    # 3. phép giả
    pi = np.random.default_rng(SEED).permutation(len(S)); KG = dict(C=KHO["C"][pi], names=KHO["names"], P=KHO["P"][pi])
    say("Phép giả: xáo văn bản giữa các tin (seed 42); chỉ điểm Ridge, không 15 cột điều chế.")
    _, pg = chay("c3_7e-giả", KG, dc=False, nen=False); luu("c3_7e_gia", pg); P["c3_7e-giả"] = pg
    r = so_sanh(P, "c3_7e-giả"); r["ket_luan"] = "đạt (|ΔR²| ≤ 0,002)" if abs(r["dR2"]) <= 0.002 else "KHÔNG đạt"
    pd.DataFrame([r]).to_csv(OUT / "cc_7e_kiem_gia.csv", index=False, encoding="utf-8-sig"); say(in_dong(r) + f" → {r['ket_luan']}")
    dung |= abs(r["dR2"]) > 0.002
    say("Kết luận kiểm rò rỉ: " + ("CÓ MỤC KHÔNG ĐẠT → không giữ c3_7e cho tới khi người dùng quyết" if dung else "mọi mục đạt → GIỮ c3_7e, bậc cuối chung cư = c3_7e"))
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()

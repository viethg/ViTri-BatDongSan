# Hà Nội nhà đất: 2 PT MÔ TẢ (decision_log điểm 403). Bậc cuối Hà Nội vẫn là hn_7e; không giữ/bỏ gì.
#   hn_pca    = hn_nen + 32 thành phần PCA của vector câu (văn bản đã che), PCA(32, random_state=42) khớp trong từng fold CHỈ trên tin học (như v7, h7).
#   hn_pca_7e = hn_pca + điểm Ridge TF-IDF (cấu hình 7e, từ vựng bỏ cụm lóng giá như hn_7e) + 15 cột điều chế.
# Chỉ PHẦN CV, fold_don_vi_s42, V6_PARAMS. Dữ liệu, cột H2, mức giá khu vực, kho đếm và cách so sánh: như src/w4/hn_mo_hinh.py (nạp nguyên văn đoạn dựng b
# và các hàm, không chạy thang lại). Kiểm: hn_nen chạy lại theo đường này khớp OOF đã lưu (≤ 1e-9).
# So sánh (KTC 95%, bootstrap 1.000 lần theo nhóm đơn vị, seed 42): hn_pca − hn_nen; hn_pca_7e − hn_pca; hn_pca_7e − hn_7e. Phân rã giữa/trong đơn vị.
# Phép giả (chỉ khi hn_pca − hn_nen > 0,02): xáo vector câu giữa các tin (cùng hoán vị seed 42 như phép giả của hn_7e), hn_nen + PCA vector đã xáo; |ΔR²| ≤ 0,002.
# Chạy: python src/w4/hn_pca.py → results/w4/hn/hn_pca.csv, hn_pca_phan_ra*.csv, hn_pca_gia.csv, log_hn_pca.txt; OOF results/w4/hn/oof/
import sys, time, gc, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.decomposition import PCA
from eval_lib import metrics, git_commit, SEED, ROOT
from features import V6_PARAMS

COL, K = "fold_don_vi_s42", 32; OUT = ROOT / "results/w4/hn"; OOF = OUT / "oof"
LOG = open(OUT / "log_hn_pca.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | hn_pca, hn_pca_7e (PT mô tả, điểm 403) | commit {git_commit()} =====")

# ---- nạp đoạn dựng dữ liệu và các hàm của hn_mo_hinh.py (nguyên văn; bỏ phần chạy theo chế độ) ----
src = open(ROOT / "src/w4/hn_mo_hinh.py", encoding="utf-8").read()
dau = src[src.index("import sys, time"):src.index('MODE = sys.argv[1]')]
than = src[src.index("COL = \"fold_don_vi_s42\""):src.index('if MODE == "qd":')]
than = than.replace('LOG = open(OUT / "log_hn_mo_hinh.txt", "a", encoding="utf-8")', "")
than = "".join(l for l in than.splitlines(keepends=True) if "{MODE}" not in l)          # bỏ dòng tiêu đề log của hn_mo_hinh
assert "log_hn_mo_hinh" not in than and "MODE" not in than
KHO_DONG = 't0 = time.time(); KHO = TN.dem(txt); GIU = ~np.array([loai_h8s(t) for t in KHO["names"]])\n'
i_k = than.index(KHO_DONG); i_k2 = than.index("\n", than.index("say(f\"Kho đếm:", i_k)) + 1
kho_doan, than = than[i_k:i_k2], than[:i_k] + than[i_k2:]          # dựng kho đếm SAU khi tính PCA (đỡ RAM)
g = {"__name__": "hn_mo_hinh_nap", "say": say}
exec(dau, g); g["say"] = say; exec(than.replace("def say(*a):", "def _say_cu(*a):"), g)
b, y, fold, grp, H2 = g["b"], g["y"], g["fold"], g["grp"], g["H2"]
loc, so_sanh, in_dong, luu, nap, TN, E7 = g["loc"], g["so_sanh"], g["in_dong"], g["luu"], g["nap"], g["TN"], g["E7"]
phan_ra = g["phan_ra"]; g["LOG"] = LOG

# ---- vector câu: PCA trong từng fold trên tin học; tính trước rồi giải phóng vector (tiết kiệm RAM) ----
vb = pd.read_parquet(ROOT / "cache/w4/hn/van_ban_che.parquet", columns=["id"])
E = np.load(ROOT / "cache/w4/hn/vec_che.npy", mmap_mode="r")
assert E.shape == (len(b), 768) and (vb.id.values == b.id.values).all(), "thứ tự vector khác thứ tự phần CV"
TXT = [f"txt_{i:02d}" for i in range(K)]; pi = np.random.default_rng(SEED).permutation(len(b))   # hoán vị như phép giả hn_7e
Z, ZG, pv = {}, {}, []
for f in sorted(np.unique(fold)):
    tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f); t0 = time.time()
    Etr = np.asarray(E[tr]); pca = PCA(K, random_state=SEED).fit(Etr); pv.append(float(pca.explained_variance_ratio_.sum()))
    Z[f] = (pca.transform(Etr), pca.transform(np.asarray(E[te]))); del Etr
    Eg = np.asarray(E[pi[tr]]); pg = PCA(K, random_state=SEED).fit(Eg)                   # tin thứ i nhận vector của tin pi[i]
    ZG[f] = (pg.transform(Eg), pg.transform(np.asarray(E[pi[te]]))); del Eg; gc.collect()
    say(f"  fold {f}: PCA giữ {pv[-1]:.1%} phương sai (bộ giải {getattr(pca, "_fit_svd_solver", "?")}; {time.time() - t0:.0f} giây)")
del E; gc.collect()
exec(kho_doan, g); KHO, GIU = g["KHO"], g["GIU"]

def chay(ten, ZZ, ridge=False, nen=False):
    p0, p = np.full(len(b), np.nan), np.full(len(b), np.nan); t0 = time.time()
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        Ltr, Lte = loc(tr, te); Xtr, Xte = b.iloc[tr][H2].join(Ltr), b.iloc[te][H2].join(Lte)
        if nen: p0[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
        Xtr = Xtr.join(pd.DataFrame(ZZ[f][0], columns=TXT, index=b.index[tr])); Xte = Xte.join(pd.DataFrame(ZZ[f][1], columns=TXT, index=b.index[te]))
        if ridge:
            s_tr, s_te = TN.diem_mot(KHO, y, grp, tr, te, giu_cot=GIU)
            Xtr = Xtr.assign(txt_ridge=s_tr).join(b.iloc[tr][E7.DC_COLS]); Xte = Xte.assign(txt_ridge=s_te).join(b.iloc[te][E7.DC_COLS])
        p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
        say(f"  {ten} fold {f}: xong ({time.time() - t0:.0f} giây)")
    return p0, p

p0, pp = chay("hn_nen (kiểm) + hn_pca", Z, nen=True)
l0 = np.abs(p0 - nap("hn_nen")).max(); say(f"Kiểm hn_nen chạy lại khớp OOF đã lưu: lệch lớn nhất {l0:.2e}"); assert l0 <= 1e-9, "hn_nen không khớp: dừng"
luu("hn_pca", pp)
_, ppe = chay("hn_pca_7e", Z, ridge=True); luu("hn_pca_7e", ppe)
P = {"hn_nen": nap("hn_nen"), "hn_7e": nap("hn_7e"), "hn_pca": pp, "hn_pca_7e": ppe}
for k, v in P.items():
    m = metrics(y, v); say(f"{k}: R² {m['R2']:.4f} | MdAPE {m['MdAPE_pct']:.2f}%")
R = []
for ten, base, uoc in [("hn_pca", "hn_nen", "+0,010 đến +0,030"), ("hn_pca_7e", "hn_pca", "+0,035 đến +0,055"), ("hn_pca_7e", "hn_7e", "0 đến +0,005")]:
    r = so_sanh(P, ten, base=base, chi_so=True); r["uoc_doan"] = uoc; R.append(r); say(in_dong(r) + f" | ước đoán ghi trước {uoc}")
pd.DataFrame(R).to_csv(OUT / "hn_pca.csv", index=False, encoding="utf-8-sig")
M, H = phan_ra(b, y, P, base="hn_nen")
_, H2b = phan_ra(b, y, {"hn_pca": pp, "hn_pca_7e": ppe}, base="hn_pca"); _, H3 = phan_ra(b, y, {"hn_7e": P["hn_7e"], "hn_pca_7e": ppe}, base="hn_7e")
H = pd.concat([H, H2b, H3], ignore_index=True)
M.to_csv(OUT / "hn_pca_phan_ra.csv", index=False, encoding="utf-8-sig"); H.to_csv(OUT / "hn_pca_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
for x in M.itertuples():
    say(f"  {x.mo_hinh}: giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] | trong {x.trong:.4f} [{x.trong_lo:.4f}; {x.trong_hi:.4f}] | phần giữa {x.phan_giua_pct:.1f}%")
for x in H.itertuples():
    say(f"  {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}]")

if R[0]["dR2"] > 0.02:
    say("hn_pca − hn_nen > 0,02 → phép giả: xáo vector câu giữa các tin (seed 42), hn_nen + PCA của vector đã xáo.")
    _, pg = chay("hn_pca-giả", ZG); luu("hn_pca_gia", pg); P["hn_pca-giả"] = pg
    r = so_sanh(P, "hn_pca-giả", base="hn_nen"); r["ket_luan"] = "đạt (|ΔR²| ≤ 0,002)" if abs(r["dR2"]) <= 0.002 else "KHÔNG đạt"
    pd.DataFrame([r]).to_csv(OUT / "hn_pca_gia.csv", index=False, encoding="utf-8-sig"); say(in_dong(r) + f" → {r['ket_luan']}")
else:
    say(f"hn_pca − hn_nen {R[0]['dR2']:+.4f} ≤ 0,02 → không chạy phép giả (theo luật ghi trước).")
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()

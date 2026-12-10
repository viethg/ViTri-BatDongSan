# Phép ĐO (không tính phép thử; decision_log điểm 348): 7e − v7 có phải do học thuộc văn bản? Chỉ chấm lại trên OOF đã lưu ở fold_don_vi_s42.
# Ba cách tách tin kiểm tra (mỗi fold: tin kiểm tra so với tin học của chính fold đó):
#  1. gần trùng: có tin học với cos vector văn bản đã che ≥ 0,97 VÀ diện tích lệch ≤ 1% (hàm gan_trung chép nguyên văn từ src/w4/cham_tap_khoa.py);
#  2. tin mẫu: văn bản đã che (≥ 50 ký tự) trùng nguyên văn một tin học thuộc đơn vị khác;
#  3. tên đường xuyên phường: khóa tên đường (phần trước "|" của unit_cv) có xuất hiện trong tin học (tất yếu ở phường khác).
# Mỗi nhóm: n, ΔR² [KTC], ΔMdAPE [KTC] (bootstrap theo cặp 1.000 lần theo nhóm đơn vị, seed 42), phần giảm SSE của nhóm / tổng. Nhóm 3: thêm G*.
# Chạy: python src/w4/do_7e_hoc_thuoc.py → results/w4/7e_hoc_thuoc.csv, 7e_hoc_thuoc_phan_ra.csv, log_7e_hoc_thuoc.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, read_oof, SEED, ROOT

LOG = open(ROOT / "results/w4/log_7e_hoc_thuoc.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)


def gan_trung(V, area, tr, te, nguong=0.97, lech_dt=0.01):      # chép nguyên văn src/w4/cham_tap_khoa.py
    Vn = V / np.linalg.norm(V, axis=1, keepdims=True)
    o = np.argsort(area[tr], kind="stable"); at, Vt = area[tr][o], Vn[tr][o]
    ate = area[te]; uniq, inv = np.unique(ate, return_inverse=True); thu_tu = np.argsort(inv, kind="stable"); ranh = np.searchsorted(inv[thu_tu], np.arange(len(uniq) + 1))
    co = np.zeros(len(te), bool)
    for k, a in enumerate(uniq):
        j0, j1 = np.searchsorted(at, a * (1 - lech_dt), "left"), np.searchsorted(at, a * (1 + lech_dt), "right")
        if j1 <= j0: continue
        idx = thu_tu[ranh[k]:ranh[k + 1]]
        for s in range(0, len(idx), 2000):
            ii = idx[s:s + 2000]; co[ii] = ((Vn[te[ii]] @ Vt[j0:j1].T) >= nguong).any(1)
    return co


b = load_p1(); cv = (b.tap == "cv").values; B = b[cv].reset_index(drop=True); y = B.y.values; n = len(B)
P = {}
for k, tag in [("v7", "w4_2b_D_txt"), ("7e", "w6_7e")]:
    d = read_oof(f"results/w2/oof_p1/{tag}__fold_don_vi_s42.parquet").set_index("scope_row").loc[B.scope_row]
    assert np.allclose(d.y.values, y) and d.pred.notna().all(); P[k] = d.pred.values
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[B.scope_row]
assert (vb.id.values == B.id.values).all(); txt = vb.van_ban.values
E = np.load(ROOT / "cache/w4/2b_vec_che.npy")
pos = pd.Series(np.arange(len(vb)), index=pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet", columns=["scope_row"]).scope_row.values).loc[B.scope_row].values
V = E[pos]; area = np.exp(B.ln_area.values)
fold = B.fold_don_vi_s42.values; unit = B.unit_cv.values; duong = np.array([u.split("|")[0] for u in unit])

DUP = np.zeros(n, bool); MAU = np.zeros(n, bool); DXP = np.zeros(n, bool)
for f in range(5):
    tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
    DUP[te] = gan_trung(V, area, tr, te)
    m = {}
    for i in tr:
        if len(txt[i]) >= 50: m.setdefault(txt[i], set()).add(unit[i])
    MAU[te] = [len(txt[i]) >= 50 and len(m.get(txt[i], set()) - {unit[i]}) > 0 for i in te]
    DXP[te] = np.isin(duong[te], np.unique(duong[tr]))
    assert not np.isin(unit[te], unit[tr]).any()
say(f"Gần trùng: {DUP.sum():,} tin (so với 289 của lần chạy thử script chấm)"); assert DUP.sum() == 289
say(f"Tin mẫu (văn bản đã che ≥ 50 ký tự trùng nguyên văn tin học đơn vị khác): {MAU.sum():,} tin")
say(f"Tên đường có trong tin học (ở phường khác): {DXP.sum():,} tin; không có: {(~DXP).sum():,}")

ape = {k: np.abs(np.exp(v - y) - 1) * 100 for k, v in P.items()}
sse_giam_tong = ((y - P["v7"]) ** 2).sum() - ((y - P["7e"]) ** 2).sum()
def do(mask, ten):
    yy = y[mask]; cl = pd.factorize(B.nhom_don_vi.values[mask])[0]; K = cl.max() + 1
    W = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
    n_ = np.bincount(cl, minlength=K); sy = np.bincount(cl, yy, K); syy = np.bincount(cl, yy * yy, K)
    N, SY, SYY = W @ n_, W @ sy, W @ syy; sst = SYY - SY ** 2 / N
    R = {k: 1 - (W @ np.bincount(cl, (yy - v[mask]) ** 2, K)) / sst for k, v in P.items()}
    r2 = {k: 1 - ((yy - v[mask]) ** 2).sum() / ((yy - yy.mean()) ** 2).sum() for k, v in P.items()}
    def wmed(v, w):
        o = np.argsort(v); c = np.cumsum(w[o]); return v[o][np.searchsorted(c, c[-1] / 2)]
    dm = []
    for wk in W:
        w = wk[cl]; dm.append(wmed(ape["7e"][mask], w) - wmed(ape["v7"][mask], w))
    dR = R["7e"] - R["v7"]
    sse = ((yy - P["v7"][mask]) ** 2).sum() - ((yy - P["7e"][mask]) ** 2).sum()
    out = dict(nhom=ten, n=int(mask.sum()), R2_v7=r2["v7"], R2_7e=r2["7e"], dR2=r2["7e"] - r2["v7"], dR2_lo=np.percentile(dR, 2.5), dR2_hi=np.percentile(dR, 97.5),
               MdAPE_v7=np.median(ape["v7"][mask]), dMdAPE=np.median(ape["7e"][mask]) - np.median(ape["v7"][mask]),
               dMdAPE_lo=np.percentile(dm, 2.5), dMdAPE_hi=np.percentile(dm, 97.5), phan_giam_SSE=sse / sse_giam_tong)
    say(f"  {ten:42s} n {out['n']:6,} | R² {out['R2_v7']:.4f} → {out['R2_7e']:.4f} | ΔR² {out['dR2']:+.4f} [{out['dR2_lo']:+.4f}; {out['dR2_hi']:+.4f}] | "
        f"ΔMdAPE {out['dMdAPE']:+.2f} [{out['dMdAPE_lo']:+.2f}; {out['dMdAPE_hi']:+.2f}] | phần giảm SSE {out['phan_giam_SSE']:.1%}")
    return out

rows = []
say("\n=== 7e − v7 theo nhóm ===")
rows.append(do(np.ones(n, bool), "toàn bộ"))
for ten, M in [("1. gần trùng", DUP), ("2. tin mẫu", MAU), ("3. tên đường có trong tin học", DXP)]:
    rows.append(do(M, ten + ": CÓ")); rows.append(do(~M, ten + ": KHÔNG"))
T = pd.DataFrame(rows); T.to_csv(ROOT / "results/w4/7e_hoc_thuoc.csv", index=False, encoding="utf-8-sig")

# đọc theo luật ghi trước (điểm 348)
say("\n=== Đọc (ghi trước) ===")
Ti = T.set_index("nhom")
for ten in ["1. gần trùng", "2. tin mẫu"]:
    k, c = Ti.loc[ten + ": KHÔNG"], Ti.loc[ten + ": CÓ"]
    say(f"{ten}: nhóm KHÔNG ΔR² {k.dR2:+.4f} → {'≥ 0,01: loại khả năng học thuộc' if k.dR2 >= 0.01 else '< 0,01: KHÔNG loại được'}; "
        f"nhóm CÓ chiếm {c.phan_giam_SSE:.1%} phần giảm SSE → {'DỒN Ở NHÓM CÓ: dừng, báo người dùng' if c.phan_giam_SSE >= 0.5 else 'không dồn'}")

# G* cho nhóm 3 (như w4_2b_phep_thu.py)
pr = []
for ten, M in [("CÓ", DXP), ("KHÔNG", ~DXP)]:
    Bm = B[M]; yy = y[M]; g_code, g_uni = pd.factorize(Bm.nhom_don_vi); NG = len(g_uni)
    rng = np.random.default_rng(SEED); Wg = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(1000)]).astype(float)
    Vy = yy.var()
    for mh in ["v7", "7e"]:
        r = yy - P[mh][M]
        dd = pd.DataFrame({"u": Bm.unit_cv.values, "g": g_code, "r": r})
        s = dd.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), q=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
        n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.q.values, s.g.values
        def tinh(c):
            N, J = (c * n_j).sum(), c.sum()
            G = (c * t_j ** 2 / n_j).sum(); Tt = (c * (q_j - t_j ** 2 / n_j)).sum(); S = (c * q_j).sum()
            s2 = Tt / (N - J); Gs = G - J * s2
            return dict(Gs_NV=Gs / (N * Vy), trong_NV=(Tt + J * s2) / (N * Vy), Gs_S=Gs / S, S_NV=S / (N * Vy))
        o = tinh(np.ones(len(s))); q = pd.DataFrame([tinh(w[g_j]) for w in Wg])
        pr.append(dict(nhom=f"tên đường có trong tin học: {ten}", mo_hinh=mh, n=int(M.sum()), mot_tru_R2=o["S_NV"], giua=o["Gs_NV"],
                       giua_lo=np.percentile(q.Gs_NV, 2.5), giua_hi=np.percentile(q.Gs_NV, 97.5), trong=o["trong_NV"], phan_giua_pct=o["Gs_S"] * 100))
PR = pd.DataFrame(pr); PR.to_csv(ROOT / "results/w4/7e_hoc_thuoc_phan_ra.csv", index=False, encoding="utf-8-sig")
say("\n=== Phân rã G* theo nhóm 3 (thang phương sai y của từng nhóm) ===")
for x in PR.itertuples():
    say(f"  {x.nhom:38s} {x.mo_hinh}: 1 − R² {x.mot_tru_R2:.4f} = giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] + trong {x.trong:.4f}; phần giữa {x.phan_giua_pct:.1f}%")
LOG.close()

# TP. HCM h8 − h7 (decision_log điểm 357). Phần CV TP. HCM, fold_don_vi_s42, nhóm đơn vị (như h7).
# h8 = h7 + đúng cấu hình 7e: điểm Ridge TF-IDF văn bản đã che (lồng 5 fold trong theo nhóm đơn vị) + 15 cột điều chế; hàm của src/w4/w6_7e_lib.py.
# Dữ liệu, cột, mức giá khu vực, PCA: đúng như src/w4/hcm_h7_phep_thu.py (cùng đoạn dựng b lấy từ hcm_mo_hinh.py).
#   chinh: kiểm h7 chạy lại lệch ≤ 1e-9 so với OOF đã lưu; h8; so với h7 (ΔR², ΔMdAPE, ΔMAE, ΔPPE10/20 kèm KTC; phân rã giữa/trong).
#   gia  : CHỈ khi h8 được giữ: xáo văn bản giữa các tin (default_rng(42)), h7 + điểm Ridge trên văn bản đã xáo (như phép giả của 7e), so với h7.
# Chạy: python src/w4/w6_h8_phep_thu.py chinh|gia → results/w4/h8*.csv, log_h8.txt; OOF results/w4/oof_hcm/h8__fold_don_vi_s42.parquet
import sys, time, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.decomposition import PCA
from sklearn.model_selection import GroupKFold
from eval_lib import bootstrap_r2, metrics, LocationEncoder, git_commit, SEED, ROOT
from features import V6_PARAMS
import w6_7e_lib as E7
from w6_phan_ra import phan_ra

MODE = sys.argv[1]; assert MODE in ("chinh", "gia")
COL, K = "fold_don_vi_s42", 32
LOG = open(ROOT / "results/w4/log_h8.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | {MODE} | điểm 357 | commit {git_commit()} =====")

# ---- dữ liệu như hcm_h7_phep_thu.py (cùng đoạn dựng b của hcm_mo_hinh.py; không chạy thang) ----
src = open(ROOT / "src/w4/hcm_mo_hinh.py", encoding="utf-8").read()
dung = src[src.index("d = pd.read_parquet"):src.index("def loc(tr, te, nhom):")]
dung = dung.replace('say(f"Phần CV', '_ = (f"Phần CV').replace('say(f"h1:', '_ = (f"h1:')
g = {"np": np, "pd": pd, "ROOT": ROOT, "NFC": lambda s: unicodedata.normalize("NFC", str(s)).strip(), "BO": ["co_mat_tien", "co_khu_do_thi"]}   # BO: điểm 297
exec("from features import V1, V2, CAT_P1\n" + dung, g)
b, F, y, H2 = g["b"], g["F"], g["y"], g["H2"]
def loc(tr, te):
    sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=b["nhom_don_vi"].values[tr])
    parts = [LocationEncoder().fit(b.iloc[tr[a]], y[tr[a]]).transform(b.iloc[tr[c]]) for a, c in sp]
    return pd.concat(parts).loc[b.index[tr]], LocationEncoder().fit(b.iloc[tr], y[tr]).transform(b.iloc[te])
vb = pd.read_parquet(ROOT / "cache/w4/hcm/h7_van_ban_che.parquet")
E = np.load(ROOT / "cache/w4/hcm/h7_vec_che.npy")
assert E.shape == (len(vb), 768) and (vb.id.values == b.id.values).all(), "thứ tự vector/văn bản khác thứ tự phần CV"
TXT = [f"txt_{i:02d}" for i in range(K)]
txt = np.array([unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values], dtype=object); del vb
E7.kiem_trung()
DC = E7.dieu_che(b, txt)
for c in E7.DC_COLS: b[c] = DC[c].values
h7 = pd.read_parquet(ROOT / f"results/w4/oof_hcm/h7__{COL}.parquet")
assert (h7.id.values == b.id.values).all() and np.allclose(h7.y.values, y)
fold = F[COL].values
say(f"Phần CV TP. HCM: {len(b):,} tin; {b.nhom_don_vi.nunique():,} nhóm đơn vị. Cột 15 điều chế: tỉ lệ cờ = 1 "
    + ", ".join(f"{c[3:]} {DC[c].mean():.1%}" for c in E7.DC_COLS[2:]))

CACHE = ROOT / "cache/w4/hcm_h8"; CACHE.mkdir(parents=True, exist_ok=True)
def chay(txt_dung, voi_dc, ten):
    """h7 (+ điểm Ridge trên txt_dung) (+ 15 cột điều chế). Điểm Ridge lưu theo fold ở cache để chạy tiếp nếu đứt."""
    p7, p, sc = np.full(len(b), np.nan), np.full(len(b), np.nan), np.full(len(b), np.nan); t0 = time.time()
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        Ltr, Lte = loc(tr, te)
        Xtr, Xte = b.iloc[tr][H2].join(Ltr), b.iloc[te][H2].join(Lte)
        pca = PCA(K, random_state=SEED).fit(E[tr])
        Xtr = Xtr.join(pd.DataFrame(pca.transform(E[tr]), columns=TXT, index=b.index[tr]))
        Xte = Xte.join(pd.DataFrame(pca.transform(E[te]), columns=TXT, index=b.index[te]))
        if ten == "h8": p7[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)       # mốc h7 chạy lại
        fz = CACHE / f"diem_{ten}_f{f}.npz"
        if fz.exists():
            z = np.load(fz); assert (z["tr"] == tr).all() and (z["te"] == te).all(); s_tr, s_te = z["s_tr"], z["s_te"]
        else:
            s_tr, s_te = E7.diem_mot(b, txt_dung, y, tr, te); np.savez(fz, tr=tr, te=te, s_tr=s_tr, s_te=s_te)
        sc[te] = s_te; Xtr = Xtr.assign(txt_ridge=s_tr); Xte = Xte.assign(txt_ridge=s_te)
        if voi_dc:
            Xtr = Xtr.join(b.iloc[tr][E7.DC_COLS]); Xte = Xte.join(b.iloc[te][E7.DC_COLS])
        p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
        say(f"  fold {f}: xong ({time.time() - t0:.0f} giây)")
    return p7, p, sc

cl = pd.factorize(b.nhom_don_vi.values)[0]; KC = cl.max() + 1
W = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)      # cùng bộ trọng số với bootstrap_r2
def cs(p, w):
    ape = np.abs(np.exp(p - y) - 1) * 100; o = np.argsort(ape); cw = np.cumsum(w[o])
    return dict(MdAPE=ape[o][np.searchsorted(cw, cw[-1] / 2)], MAE=np.average(np.abs(np.exp(p) - np.exp(y)), weights=w),
                PPE10=np.average(ape < 10, weights=w) * 100, PPE20=np.average(ape < 20, weights=w) * 100)
def so_sanh(P, ten, chi_so=True):
    bs = bootstrap_r2(y, {"h7": P["h7"], ten: P[ten]}, b.nhom_don_vi.values, base="h7").set_index("mô_hình")
    d = metrics(y, P[ten])["R2"] - metrics(y, P["h7"])["R2"]
    r = dict(mo_hinh=ten, R2_h7=metrics(y, P["h7"])["R2"], R2=metrics(y, P[ten])["R2"], dR2=d, dR2_lo=bs.loc[ten, "dR2_lo"], dR2_hi=bs.loc[ten, "dR2_hi"])
    if chi_so:
        one = np.ones(len(y)); a, b0 = cs(P[ten], one), cs(P["h7"], one)
        BA = pd.DataFrame([cs(P[ten], w[cl]) for w in W]); BB = pd.DataFrame([cs(P["h7"], w[cl]) for w in W])
        for m in ["MdAPE", "MAE", "PPE10", "PPE20"]:
            r |= {f"{m}_h7": b0[m], m: a[m], f"d{m}": a[m] - b0[m], f"d{m}_lo": np.percentile(BA[m] - BB[m], 2.5), f"d{m}_hi": np.percentile(BA[m] - BB[m], 97.5)}
    return r

if MODE == "chinh":
    p7, p8, s8 = chay(txt, True, "h8")
    lech = np.abs(p7 - h7.pred.values).max(); say(f"Kiểm mốc h7 chạy lại: lệch lớn nhất {lech:.2e}"); assert lech <= 1e-9, "h7 không khớp OOF đã lưu: dừng"
    pd.DataFrame({"id": b.id, "y": y, "pred": p8}).to_parquet(ROOT / f"results/w4/oof_hcm/h8__{COL}.parquet")
    say(f"Điểm Ridge riêng (tin kiểm tra, gộp 5 fold): R² {metrics(y, s8)['R2']:.4f}")
    P = {"h7": h7.pred.values, "h8": p8}
    r = so_sanh(P, "h8")
    r["ket_luan"] = "GIỮ → h8 là bậc cuối TP. HCM" if (r["dR2_lo"] > 0 and r["dR2"] >= 0.005) else "KHÔNG GIỮ → h7 giữ nguyên"
    pd.DataFrame([r]).to_csv(ROOT / "results/w4/h8.csv", index=False, encoding="utf-8-sig")
    say(f"h8 − h7 (QĐ): R² {r['R2_h7']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}]"
        + "".join(f" | Δ{m} {r[f'd{m}']:+.2f} [{r[f'd{m}_lo']:+.2f}; {r[f'd{m}_hi']:+.2f}]" for m in ["MdAPE", "MAE", "PPE10", "PPE20"]) + f" → {r['ket_luan']}")
    say(f"(ước đoán ghi trước +0,005 đến +0,02)")
    M, H = phan_ra(b, y, P, base="h7")
    M.to_csv(ROOT / "results/w4/h8_phan_ra.csv", index=False, encoding="utf-8-sig"); H.to_csv(ROOT / "results/w4/h8_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
    for x in M.itertuples():
        say(f"  {x.mo_hinh}: giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] | trong {x.trong:.4f} [{x.trong_lo:.4f}; {x.trong_hi:.4f}] | phần giữa {x.phan_giua_pct:.1f}%")
    for x in H.itertuples():
        say(f"  {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}]")
else:
    T = pd.read_csv(ROOT / "results/w4/h8.csv", encoding="utf-8-sig"); assert T.ket_luan.iloc[0].startswith("GIỮ"), "h8 không được giữ: không chạy phép giả"
    t2 = txt[np.random.default_rng(SEED).permutation(len(txt))]
    say("Đã xáo văn bản giữa các tin phần CV (seed 42); PCA văn bản và 15 cột điều chế không dùng (như phép giả của 7e: chỉ điểm Ridge).")
    _, pg, _ = chay(t2, False, "gia")
    P = {"h7": h7.pred.values, "h8-giả": pg}; r = so_sanh(P, "h8-giả", chi_so=False)
    r["ket_luan"] = "đạt (|ΔR²| ≤ 0,002)" if abs(r["dR2"]) <= 0.002 else "KHÔNG đạt (|ΔR²| > 0,002): báo người dùng"
    pd.DataFrame([r]).to_csv(ROOT / "results/w4/h8_gia.csv", index=False, encoding="utf-8-sig")
    say(f"h8-giả − h7: ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] → {r['ket_luan']}")
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()

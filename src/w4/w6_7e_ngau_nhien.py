# PT ghi trước (decision_log điểm 365): 7e − v7 ở kịch bản CHIA NGẪU NHIÊN của Đà Nẵng (cột fold_ngau_nhien của results/w2/folds_p1.parquet,
# 5 fold GroupKFold theo nhóm tài sản; kịch bản "ngẫu nhiên" của tuần 2–3). Phần CV nhà đất, V6_PARAMS.
#   v7 = V6 + mức giá khu vực trong fold (kịch bản ngau_nhien: fold trong theo nhóm tài sản) + 32 PCA văn bản khớp trong fold (w4_7_lib.khung).
#   7e = v7 + điểm Ridge TF-IDF (lồng 5 fold trong theo NHÓM TÀI SẢN) + 15 cột điều chế. TF-IDF tách cụm một lần (w6_tfidf_nhanh.py).
#   Kiểm: (i) điểm Ridge fold 0 của s42 bằng cách mới khớp điểm 7e đã lưu (≤ 1e-6); (ii) v6 chạy lại ở kịch bản này khớp OOF v6 đã lưu (≤ 1e-9);
#   không có OOF v7 đã lưu ở kịch bản này (ghi rõ).
# Chạy: python src/w4/w6_7e_ngau_nhien.py → results/w4/7e_ngau_nhien*.csv, log_7e_ngau_nhien.txt; OOF results/w2/oof_p1/{w4_2b_D_txt,w6_7e}__fold_ngau_nhien
import sys, time, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import iter_folds_p1, bootstrap_p1, metrics, read_oof, git_commit, SEED, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L
import w6_7e_lib as E
import w6_tfidf_nhanh as TN
from w6_gop_lib import nap_diem
from w6_phan_ra import phan_ra

LOG = open(ROOT / "results/w4/log_7e_ngau_nhien.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | 7e − v7 chia ngẫu nhiên (điểm 365) | commit {git_commit()} =====")
COL = "fold_ngau_nhien"
D, V = L.nap(); b = D.b; cv = D.cv; y = D.y; pos_cv = np.flatnonzero(cv)
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[b.scope_row.values[cv]]
assert (vb.id.values == b.id.values[cv]).all()
txt = np.array([unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values], dtype=object); del vb
E.kiem_trung(); DC = E.dieu_che(b[cv], txt)
for c in E.DC_COLS:
    b[c] = np.nan; b.loc[b.index[cv], c] = DC[c].values
t0 = time.time(); KHO = TN.dem(txt); say(f"Kho đếm phần CV: {KHO['C'].shape[0]:,} văn bản × {KHO['C'].shape[1]:,} cụm ({time.time() - t0:.0f} giây)")
yk = y[cv]; k_of = lambda idx: np.searchsorted(pos_cv, idx)

# ---- kiểm (i): cách mới tái tạo điểm 7e đã lưu, fold 0 của s42 ----
S42 = nap_diem(b, "fold_don_vi_s42"); f0, tr0, te0 = next(iter_folds_p1(b, "fold_don_vi_s42"))
s_tr, s_te = TN.diem_mot(KHO, yk, b.nhom_don_vi.values[cv], k_of(tr0), k_of(te0))
l1 = max(np.abs(s_tr - S42[f0][1]).max(), np.abs(s_te - S42[f0][3]).max())
say(f"Kiểm (i): điểm Ridge fold 0 s42 bằng cách mới, lệch lớn nhất so với điểm 7e đã lưu {l1:.2e}"); assert l1 <= 1e-6, "cách mới không khớp: dừng"

# ---- v6 (kiểm ii), v7, 7e ở kịch bản chia ngẫu nhiên ----
P = {k: np.full(len(b), np.nan) for k in ["v6", "v7", "7e"]}; t0 = time.time()
g_ts = b.nhom_tai_san.values[cv]
for f, tr, te in iter_folds_p1(b, COL):
    Ltr, Lte = D.loc_feats(COL, f, tr, te)
    P["v6"][te] = lgb.LGBMRegressor(**V6_PARAMS).fit(b.iloc[tr][V6].join(Ltr), y[tr]).predict(b.iloc[te][V6].join(Lte))
    Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
    P["v7"][te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
    s_tr, s_te = TN.diem_mot(KHO, yk, g_ts, k_of(tr), k_of(te))                 # lồng theo nhóm tài sản (điểm 365)
    Xtr = Xtr.assign(txt_ridge=s_tr).join(b.iloc[tr][E.DC_COLS]); Xte = Xte.assign(txt_ridge=s_te).join(b.iloc[te][E.DC_COLS])
    P["7e"][te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
    say(f"  fold {f}: xong ({time.time() - t0:.0f} giây)")
bcv = b[cv].reset_index(drop=True); yc = y[cv]
o6 = read_oof(f"results/w2/oof_p1/v6__{COL}.parquet").set_index("scope_row").loc[bcv.scope_row]
l6 = np.abs(o6.pred.values - P["v6"][cv]).max(); say(f"Kiểm (ii): v6 chạy lại lệch lớn nhất so với OOF v6 đã lưu ở kịch bản này {l6:.2e}"); assert l6 <= 1e-9, "v6 không khớp: dừng"
say("Không có OOF v7 đã lưu ở kịch bản chia ngẫu nhiên; v7 chạy mới ở đây.")
D.save_run("w4_2b_D_txt", COL, P["v7"], "W6 điểm 365: v7 ở kịch bản chia ngẫu nhiên"); D.save_run("w6_7e", COL, P["7e"], "W6 điểm 365: 7e ở kịch bản chia ngẫu nhiên")
Pc = {k: v[cv] for k, v in P.items()}

# ---- phép so, như w6_7e_phep_thu.py ----
bs = bootstrap_p1(yc, {"v7": Pc["v7"], "7e": Pc["7e"]}, bcv, "ngau_nhien", base="v7").set_index("mô_hình")
cl = pd.factorize(bcv.nhom_don_vi.values)[0]; KC = cl.max() + 1
W = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)
def cs(p, w):
    ape = np.abs(np.exp(p - yc) - 1) * 100; o = np.argsort(ape); cw = np.cumsum(w[o])
    return dict(MdAPE=ape[o][np.searchsorted(cw, cw[-1] / 2)], MAE=np.average(np.abs(np.exp(p) - np.exp(yc)), weights=w),
                PPE10=np.average(ape < 10, weights=w) * 100, PPE20=np.average(ape < 20, weights=w) * 100)
one = np.ones(len(yc)); a, b0 = cs(Pc["7e"], one), cs(Pc["v7"], one)
BA = pd.DataFrame([cs(Pc["7e"], w[cl]) for w in W]); BB = pd.DataFrame([cs(Pc["v7"], w[cl]) for w in W])
d = metrics(yc, Pc["7e"])["R2"] - metrics(yc, Pc["v7"])["R2"]
r = dict(phep="7e − v7, chia ngẫu nhiên", loai="PT", R2_v6=metrics(yc, Pc["v6"])["R2"], R2_v7=metrics(yc, Pc["v7"])["R2"], R2_7e=metrics(yc, Pc["7e"])["R2"],
         dR2=d, dR2_lo=bs.loc["7e", "dR2_lo"], dR2_hi=bs.loc["7e", "dR2_hi"], dR2_kich_ban_chinh=0.0179)
for m in ["MdAPE", "MAE", "PPE10", "PPE20"]:
    r |= {f"{m}_v7": b0[m], f"{m}_7e": a[m], f"d{m}": a[m] - b0[m], f"d{m}_lo": np.percentile(BA[m] - BB[m], 2.5), f"d{m}_hi": np.percentile(BA[m] - BB[m], 97.5)}
r["doc_gia_thuyet"] = "đúng giả thuyết (ΔR² ≤ +0,009)" if d <= 0.009 else "SAI giả thuyết (ΔR² > +0,009)"
pd.DataFrame([r]).to_csv(ROOT / "results/w4/7e_ngau_nhien.csv", index=False, encoding="utf-8-sig")
say(f"R²: v6 {r['R2_v6']:.4f} | v7 {r['R2_v7']:.4f} | 7e {r['R2_7e']:.4f}")
say(f"7e − v7 (chia ngẫu nhiên): ΔR² {d:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] | kịch bản chính +0,0179 [+0,0134; +0,0233]"
    + "".join(f" | Δ{m} {r[f'd{m}']:+.2f} [{r[f'd{m}_lo']:+.2f}; {r[f'd{m}_hi']:+.2f}]" for m in ["MdAPE", "MAE", "PPE10", "PPE20"]) + f" → {r['doc_gia_thuyet']}")
M, H = phan_ra(bcv, yc, {"v7": Pc["v7"], "7e": Pc["7e"]}, base="v7")
M.to_csv(ROOT / "results/w4/7e_ngau_nhien_phan_ra.csv", index=False, encoding="utf-8-sig"); H.to_csv(ROOT / "results/w4/7e_ngau_nhien_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
for x in M.itertuples():
    say(f"  {x.mo_hinh}: giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] | trong {x.trong:.4f} [{x.trong_lo:.4f}; {x.trong_hi:.4f}] | phần giữa {x.phan_giua_pct:.1f}%")
for x in H.itertuples():
    say(f"  {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}] "
        f"(kịch bản chính: Δgiữa −0,0119, Δtrong −0,0060)")
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()

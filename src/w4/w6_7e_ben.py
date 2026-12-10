# decision_log điểm 352. Ba bước, theo thứ tự; dừng cứng theo --han HH:MM (mỗi lần chia chỉ bắt đầu nếu ước xong trước hạn).
#  phan_ra : KTC cho hiệu phần giữa / phần trong (7e − v7) trên OOF đã lưu (sửa theo kiểm toán).
#  s42     : tính lại điểm Ridge s42, lưu cache/w4/7e_diem_ridge__fold_don_vi_s42.parquet (+md5); chạy lại 7e, lệch ≤ 1e-9 so với OOF 7e.
#  te_duong: 2 PT: (a) v7 + te_duong − v7; (b) v8 (= 7e) + te_duong − v8. ΔR² [KTC], phân rã giữa/trong (KTC cho hiệu).
#  ben     : độ bền 7e − v7 ở s43…s46 (spec 7e mục 5); lưu điểm Ridge từng lần chia.
# Chạy: python src/w4/w6_7e_ben.py --han 22:50 → results/w4/7e_ben*.csv, 7e_te_duong*.csv, 7e_phan_ra_hieu.csv, log_7e_ben.txt
import sys, time, datetime, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import iter_folds_p1, bootstrap_p1, metrics, read_oof, git_commit, SEED, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L
import w6_7e_lib as E
from w6_phan_ra import phan_ra

hh, mm = map(int, sys.argv[sys.argv.index("--han") + 1].split(":"))
HAN = datetime.datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0).timestamp()
LOG = open(ROOT / "results/w4/log_7e_ben.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
COMMIT = git_commit()
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | điểm 352 | commit {COMMIT} | hạn {hh:02d}:{mm:02d} =====")

D, V = L.nap(); b = D.b; cv = D.cv; y = D.y
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[b.scope_row.values[cv]]
assert (vb.id.values == b.id.values[cv]).all()
txt = np.array([None] * len(b), dtype=object); txt[cv] = [unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values]
E.kiem_trung(); DC = E.dieu_che(b[cv], txt[cv])
for c in E.DC_COLS:
    b[c] = np.nan; b.loc[b.index[cv], c] = DC[c].values
yc = y[cv]; bcv = b[cv].reset_index(drop=True)

def oof(tag, col):
    d = read_oof(f"results/w2/oof_p1/{tag}__{col}.parquet").set_index("scope_row").loc[bcv.scope_row]
    assert np.allclose(d.y.values, yc) and d.pred.notna().all(); return d.pred.values

def chay(col, S=None, dc=False, td=False):
    """v7 (+ điểm Ridge từ S) (+ 15 cột điều chế) (+ te_duong)."""
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds_p1(b, col):
        Ltr, Lte = D.loc_feats(col, f, tr, te)
        Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
        if S is not None:
            tr2, s_tr, te2, s_te = S[f]; assert (tr2 == tr).all() and (te2 == te).all()
            Xtr = Xtr.assign(txt_ridge=s_tr); Xte = Xte.assign(txt_ridge=s_te)
        if dc:
            Xtr = Xtr.join(b.iloc[tr][E.DC_COLS]); Xte = Xte.join(b.iloc[te][E.DC_COLS])
        if td:
            v_tr, v_te = E.te_duong(b.iloc[tr], y[tr], b.iloc[te]); Xtr = Xtr.assign(te_duong=v_tr); Xte = Xte.assign(te_duong=v_te)
        p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
    return p[cv]

def so(P, base, ten):
    bs = bootstrap_p1(yc, P, bcv, "don_vi", base=base).set_index("mô_hình")
    d = metrics(yc, P[ten])["R2"] - metrics(yc, P[base])["R2"]
    md = metrics(yc, P[ten])["MdAPE_pct"] - metrics(yc, P[base])["MdAPE_pct"]
    return dict(R2_nen=metrics(yc, P[base])["R2"], R2=metrics(yc, P[ten])["R2"], dR2=d, lo=bs.loc[ten, "dR2_lo"], hi=bs.loc[ten, "dR2_hi"], dMdAPE=md)

# ---------- 1. KTC cho hiệu phần giữa / trong (7e − v7), OOF đã lưu ----------
C42 = "fold_don_vi_s42"
P42 = {"v7": oof("w4_2b_D_txt", C42), "7e": oof("w6_7e", C42)}
M, H = phan_ra(bcv, yc, P42, base="v7"); H.to_csv(ROOT / "results/w4/7e_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
for x in M.itertuples():
    say(f"G* {x.mo_hinh}: giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] | trong {x.trong:.4f} [{x.trong_lo:.4f}; {x.trong_hi:.4f}] | phần giữa {x.phan_giua_pct:.1f}%")
for x in H.itertuples():
    say(f"Hiệu {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}]")

# ---------- 2a. điểm Ridge s42: tính lại, lưu, kiểm lệch ≤ 1e-9 ----------
t0 = time.time()
S42 = E.diem_ridge(b, txt, y, C42)
md5 = E.luu_diem(b, S42, C42, COMMIT)
p = chay(C42, S42, dc=True); lech = np.abs(p - P42["7e"]).max()
say(f"s42: điểm Ridge lưu (md5 {md5}); 7e chạy lại lệch lớn nhất {lech:.2e} ({time.time() - t0:.0f} giây)")
assert lech <= 1e-9, "7e s42 không khớp — dừng"

# ---------- 2b. PT mức giá theo tên đường ----------
t0 = time.time()
P42["v7+te_duong"] = chay(C42, td=True)
P42["v8+te_duong"] = chay(C42, S42, dc=True, td=True)
rows = [dict(phep="(a) v7 + te_duong − v7", **so(P42, "v7", "v7+te_duong")), dict(phep="(b) v8 + te_duong − v8", **so(P42, "7e", "v8+te_duong"))]
for r in rows:
    r["doc"] = "có đóng góp" if r["lo"] > 0 else ("làm kém" if r["hi"] < 0 else "không phân biệt được với 0")
    say(f"{r['phep']}: R² {r['R2_nen']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['lo']:+.4f}; {r['hi']:+.4f}] | ΔMdAPE {r['dMdAPE']:+.2f} → {r['doc']}")
say(f"Đọc (a): te_duong lấy lại {rows[0]['dR2'] / 0.0173:.0%} mức tăng của 7e-txt (+0,0173). ({time.time() - t0:.0f} giây)")
pd.DataFrame(rows).to_csv(ROOT / "results/w4/7e_te_duong.csv", index=False, encoding="utf-8-sig")
Ma, Ha = phan_ra(bcv, yc, {"v7": P42["v7"], "v7+te_duong": P42["v7+te_duong"]}, base="v7")
Mb, Hb = phan_ra(bcv, yc, {"7e": P42["7e"], "v8+te_duong": P42["v8+te_duong"]}, base="7e")
pd.concat([Ma, Mb]).to_csv(ROOT / "results/w4/7e_te_duong_phan_ra.csv", index=False, encoding="utf-8-sig")
pd.concat([Ha, Hb]).to_csv(ROOT / "results/w4/7e_te_duong_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
for x in pd.concat([Ha, Hb]).itertuples():
    say(f"  {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}]")

# ---------- 3. độ bền s43…s46 ----------
ben = []; t_lan = None
for s in [43, 44, 45, 46]:
    col = f"fold_don_vi_s{s}"
    can = t_lan if t_lan else 17 * 60
    if time.time() + can > HAN:
        say(f"{col}: DỪNG trước khi bắt đầu (ước {can / 60:.0f} phút, vượt hạn {hh:02d}:{mm:02d}); để sáng mai."); break
    t0 = time.time()
    S = E.diem_ridge(b, txt, y, col); md5 = E.luu_diem(b, S, col, COMMIT)
    P = {"v7": chay(col), "7e": chay(col, S, dc=True)}
    r = dict(lan_chia=col, **so(P, "v7", "7e")); ben.append(r)
    pd.DataFrame(ben).to_csv(ROOT / "results/w4/7e_ben.csv", index=False, encoding="utf-8-sig")
    t_lan = time.time() - t0
    say(f"{col}: v7 {r['R2_nen']:.4f} → 7e {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['lo']:+.4f}; {r['hi']:+.4f}] | ΔMdAPE {r['dMdAPE']:+.2f} | điểm Ridge md5 {md5} ({t_lan:.0f} giây)")
if ben:
    T = pd.DataFrame(ben)
    say(f"Độ bền: {len(T)}/4 lần chia xong; ΔR² trung bình {T.dR2.mean():+.4f} (nhỏ nhất {T.dR2.min():+.4f}); KTC > 0 ở {(T.lo > 0).sum()}/{len(T)}; ≥ 0,005 ở {(T.dR2 >= 0.005).sum()}/{len(T)}")
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()

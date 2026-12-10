# Phép C (docs/w4/SPEC_DO_ABC.md mục 3; decision_log điểm 414): văn bản khi dữ liệu giá thưa. PHÉP PHÂN TÍCH.
# Mở rộng src/w4/duong_cong_thua.py (không sửa file đó; chép đúng cách rút mức giu() và cắt phần học). Phần CV nhà đất, fold_don_vi_s42, PARAMS_V4.
# K1 = L0 + mức giá khu vực; K5 = V5 + mức giá khu vực; K1T, K5T = + điểm Ridge TF-IDF văn bản đã che (w6_7e_lib.diem_mot, học lồng trong fold, chỉ trên
# phần học đã cắt) + 15 cột điều chế (w6_7e_lib.dieu_che). Không có 32 thành phần vector câu.
# Điểm lưu: cache/w4/do_abc_c/*.npy (chạy lại thì bỏ qua phần đã có). Tùy chọn --chi_100_2: chỉ chạy mức 100% và 2% (seed 42) rồi dừng.
# Chạy: python src/w4/abc_c_thua_van_ban.py → results/w4/do_abc/{c_thua_van_ban.csv, c_do_nhay.csv, c_phan_ra.csv, c_kiem_ro_ri.csv, log_c.txt},
#        figures/fig_w6_abc_c_thua.png; OOF results/w2/oof_p1/w6abc_C_*
import sys, time, math, json, hashlib, unicodedata, datetime
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import load_p1, read_oof, iter_folds_p1, location_features_p1, git_commit, SEED, ROOT
from features import V2, V5, CAT_P1
import p1_model_lib as M
import w6_7e_lib as E
import abc_lib as A
from w6_phan_ra import phan_ra

OUT = ROOT / "results/w4/do_abc"; CK = ROOT / "cache/w4/do_abc_c"; CK.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_c.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
t_all = time.time()
COL = "fold_don_vi_s42"
VT = ["co_gan_bien", "co_khu_do_thi"]; L0 = [c for c in V2 if c not in VT]; assert len(L0) == 22
COLS = {"K1": L0, "K5": V5}
MUC = [1.0, 0.25, 0.10, 0.05, 0.02]

b = load_p1(with_osm=True, with_sat=True)
for c in CAT_P1:
    b[c] = b[c].astype("category")
y = b.y.values; cv = (b.tap == "cv").values; assert cv.sum() == 43187
folds = list(iter_folds_p1(b, COL))
uniq = pd.unique(b.nhom_don_vi.values[cv]); K = len(uniq)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | phép C (điểm 414) | commit {git_commit()} | {K:,} nhóm đơn vị ở phần CV =====")

def giu(seed, p):                      # nguyên văn duong_cong_thua.py
    perm = np.random.default_rng(seed).permutation(K)
    return np.isin(b.nhom_don_vi.values, uniq[perm[:math.ceil(p * K)]])

# ---------- văn bản đã che, 15 cột điều chế (như w6_7e_phep_thu.py) ----------
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[b.scope_row.values[cv]]
assert (vb.id.values == b.id.values[cv]).all()
txt = np.array([None] * len(b), dtype=object); txt[cv] = [unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values]
E.kiem_trung()
DC = pd.DataFrame(np.nan, index=b.index, columns=E.DC_COLS); DC.iloc[np.flatnonzero(cv)] = E.dieu_che(b[cv], txt[cv]).values
# phép giả: tin i nhận văn bản và 15 cột điều chế của tin π(i) (hoán vị trên phần CV)
cvp = np.flatnonzero(cv); pi = np.random.default_rng(SEED).permutation(len(cvp))
txt_x = txt.copy(); txt_x[cvp] = txt[cvp[pi]]
DC_x = DC.copy(); DC_x.iloc[cvp] = DC.iloc[cvp[pi]].values
VB = {"that": (txt, DC), "xao": (txt_x, DC_x)}

_loc = {}
def ck(ten):
    return CK / (ten + ".npy")

def chay(m, seed, p, van_ban=None):
    """OOF trên phần CV của mô hình m (K1/K5) ở mức p, seed rút seed; van_ban None | 'that' | 'xao'."""
    ten = f"{m}{'T' if van_ban else ''}{'_xao' if van_ban == 'xao' else ''}_s{seed}_p{int(round(p * 100)):03d}"
    if ck(ten).exists(): return np.load(ck(ten))
    keep = giu(seed, p); pr = np.full(len(b), np.nan); t0 = time.time()
    for i, (f, tr, te) in enumerate(folds):
        trk = tr[keep[tr]]
        Xtr, Xte = b.iloc[trk][COLS[m]], b.iloc[te][COLS[m]]
        kk = (seed, p, f)
        if kk not in _loc: _loc[kk] = location_features_p1(b.iloc[trk], b.iloc[te], y[trk], "don_vi")
        Ltr, Lte = _loc[kk]; Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        if van_ban:
            T_, D_ = VB[van_ban]; kd = ("ridge", van_ban, seed, p, f)
            if kd not in _loc: _loc[kd] = E.diem_mot(b, T_, y, trk, te, alpha=3.0, seed=SEED)
            s_tr, s_te = _loc[kd]
            Xtr = Xtr.assign(txt_ridge=s_tr).join(D_.iloc[trk]); Xte = Xte.assign(txt_ridge=s_te).join(D_.iloc[te])
        pr[te] = lgb.LGBMRegressor(**M.PARAMS_V4).fit(Xtr, y[trk]).predict(Xte)
        if i == 0 and van_ban == "that" and p == 1.0 and m == "K1" and seed == 42:
            dt = time.time() - t0
            tong = dt * 5 * (sum(MUC) + 2 * 2 * (0.10 + 0.02) + 2 * 0.02) + 600
            say(f"Đo thời gian: một fold mức 100% (Ridge lồng nhau + LightGBM K1T) {dt:.0f} giây → ước toàn bộ khoảng {tong / 60:.0f} phút "
                f"(xong khoảng {datetime.datetime.fromtimestamp(time.time() + tong):%H:%M})")
            if tong > 3 * 3600 and "--chi_100_2" not in sys.argv:
                say("Ước > 3 giờ: chạy lại với --chi_100_2 (đặc tả mục 5). Dừng."); LOG.close(); sys.exit(3)
    out = pr[cv]; np.save(ck(ten), out)
    say(f"  {ten}: R² {A.chi_so(y[cv], out)['R2']:.4f} ({time.time() - t0:.0f} giây)")
    return out

bcv = b[cv].reset_index(drop=True); yc = y[cv]
def oof_luu(path):
    d = read_oof(path).set_index("scope_row").loc[bcv.scope_row]
    assert np.allclose(d.y.values, yc) and d.pred.notna().all()
    return d.pred.values
def oof_thua(m, p):
    path = ROOT / f"results/w4/thua/oof/w6_thua_{m}_p{int(round(p * 100)):03d}__{COL}.parquet"
    meta = json.load(open(str(path) + ".json", encoding="utf-8"))
    for f_, h in meta["md5"].items():
        assert hashlib.md5((ROOT / f_).read_bytes()).hexdigest() == h, f"md5 {f_} khác lúc ghi {path.name} — dừng"
    d = pd.read_parquet(path).set_index("scope_row").loc[bcv.scope_row]; assert np.allclose(d.y.values, yc)
    return d.pred.values

# ---------- K1, K5 seed 42: OOF đã lưu; kiểm tái lập ở mức 2% ----------
P = {}
P[(42, 1.0, "K1")] = oof_luu(f"results/w2/oof_p1/w4_2a_K1__{COL}.parquet"); P[(42, 1.0, "K5")] = oof_luu(f"results/w2/oof_p1/v5__{COL}.parquet")
for p in MUC[1:]:
    for m in ["K1", "K5"]: P[(42, p, m)] = oof_thua(m, p)
say("K1, K5 seed 42: OOF đã lưu (mức 100%: w4_2a_K1, v5; các mức thưa: results/w4/thua/oof/, md5 đầu vào khớp)")
for m in ["K1", "K5"]:
    lech = np.abs(chay(m, 42, 0.02) - P[(42, 0.02, m)]).max()
    say(f"Kiểm tái lập {m} mức 2% seed 42 qua đường code này: lệch lớn nhất {lech:.2e}")
    assert lech == 0, "không tái lập được đường cong độ thưa — dừng"

# ---------- chạy: 100% và 2% trước ----------
class _D: pass
Dd = _D(); Dd.b, Dd.y, Dd.cv = b, y, cv
reg_ok = set()
def luu_reg(tag, pred, ghi_chu):
    if tag in reg_ok or (ROOT / f"results/w2/oof_p1/{tag}__{COL}.parquet").exists(): return
    p = np.full(len(b), np.nan); p[cv] = pred
    M.Data.save_run(Dd, tag, COL, p, ghi_chu); reg_ok.add(tag)

thu_tu = [1.0, 0.02] + ([] if "--chi_100_2" in sys.argv else [0.25, 0.10, 0.05])
for p in thu_tu:
    say(f"\nMức {p:.0%} (seed rút 42):")
    for m in ["K1", "K5"]:
        P[(42, p, m + "T")] = chay(m, 42, p, "that")
        luu_reg(f"w6abc_C_{m}T_p{int(round(p * 100)):03d}", P[(42, p, m + "T")], f"W6 đo C (điểm 414): {m} + văn bản (Ridge TF-IDF lồng trong phần học đã cắt + 15 cột điều chế), mức {p:.0%}, seed rút 42, PARAMS_V4")
    if p == 0.02:
        for m in ["K1", "K5"]:
            P[(42, p, m + "T_xao")] = chay(m, 42, p, "xao")
            luu_reg(f"w6abc_C_{m}T_xao_p002", P[(42, p, m + "T_xao")], "W6 đo C (điểm 414): phép giả xáo văn bản giữa các tin, mức 2%")
if "--chi_100_2" in sys.argv:
    say("Đã chạy mức 100% và 2% (--chi_100_2). Dừng trước các mức còn lại."); LOG.close(); sys.exit(0)
for seed in [43, 44]:
    for p in [0.10, 0.02]:
        say(f"\nSeed rút {seed}, mức {p:.0%}:")
        for m in ["K1", "K5"]:
            P[(seed, p, m)] = chay(m, seed, p); P[(seed, p, m + "T")] = chay(m, seed, p, "that")

# ---------- bootstrap (cùng bộ trọng số với bootstrap_p1: multinomial theo nhóm đơn vị, seed 42) ----------
cl, W = A.trong_so(bcv.nhom_don_vi.values)
KC = cl.max() + 1; n = np.bincount(cl, minlength=KC); sy = np.bincount(cl, yc, KC); syy = np.bincount(cl, yc * yc, KC)
N, SY, SYY = W @ n, W @ sy, W @ syy; sst = SYY - SY ** 2 / N
def R2b(pred): return 1 - (W @ np.bincount(cl, (yc - pred) ** 2, KC)) / sst
def R2(pred): return A.chi_so(yc, pred)["R2"]
RB = {k: R2b(v) for k, v in P.items() if k[0] == 42}
rows = []
for p in MUC:
    g = lambda m: P[(42, p, m)]; gb = lambda m: RB[(42, p, m)]
    d1, d5, dk = R2(g("K1T")) - R2(g("K1")), R2(g("K5T")) - R2(g("K5")), R2(g("K5")) - R2(g("K1"))
    b1, b5, bk = gb("K1T") - gb("K1"), gb("K5T") - gb("K5"), gb("K5") - gb("K1")
    r = dict(muc=p, R2_K1=R2(g("K1")), R2_K1T=R2(g("K1T")), R2_K5=R2(g("K5")), R2_K5T=R2(g("K5T")),
             d_K1T_K1=d1, d_K1T_K1_lo=np.percentile(b1, 2.5), d_K1T_K1_hi=np.percentile(b1, 97.5),
             d_K5T_K5=d5, d_K5T_K5_lo=np.percentile(b5, 2.5), d_K5T_K5_hi=np.percentile(b5, 97.5),
             d_K5_K1=dk, d_K5_K1_lo=np.percentile(bk, 2.5), d_K5_K1_hi=np.percentile(bk, 97.5),
             ti_le_bu=d1 / dk, ti_le_bu_lo=np.percentile(b1 / bk, 2.5), ti_le_bu_hi=np.percentile(b1 / bk, 97.5))
    for m in ["K1", "K1T", "K5", "K5T"]:
        cs = A.chi_so(yc, g(m)); r |= {f"MdAPE_{m}": cs["MdAPE"], f"MAE_{m}": cs["MAE"]}
    rows.append(r)
T = pd.DataFrame(rows); T.to_csv(OUT / "c_thua_van_ban.csv", index=False, encoding="utf-8-sig")
say("\n=== Phép C (seed rút 42; KTC 95% bootstrap theo cặp 1.000 lần theo nhóm đơn vị) ===")
for r in rows:
    say(f"  {r['muc']:>4.0%}: R² K1 {r['R2_K1']:.4f} K1T {r['R2_K1T']:.4f} K5 {r['R2_K5']:.4f} K5T {r['R2_K5T']:.4f} | "
        f"K1T − K1 {r['d_K1T_K1']:+.4f} [{r['d_K1T_K1_lo']:+.4f}; {r['d_K1T_K1_hi']:+.4f}] | K5T − K5 {r['d_K5T_K5']:+.4f} [{r['d_K5T_K5_lo']:+.4f}; {r['d_K5T_K5_hi']:+.4f}] | "
        f"K5 − K1 {r['d_K5_K1']:+.4f} | tỉ lệ bù {r['ti_le_bu']:.0%} [{r['ti_le_bu_lo']:.0%}; {r['ti_le_bu_hi']:.0%}]")
# độ nhạy seed rút
dn = []
for seed in [42, 43, 44]:
    for p in [0.10, 0.02]:
        g = lambda m: P[(seed, p, m)]
        dn.append(dict(seed=seed, muc=p, d_K1T_K1=R2(g("K1T")) - R2(g("K1")), d_K5T_K5=R2(g("K5T")) - R2(g("K5")), d_K5_K1=R2(g("K5")) - R2(g("K1")),
                       ti_le_bu=(R2(g("K1T")) - R2(g("K1"))) / (R2(g("K5")) - R2(g("K1")))))
DN = pd.DataFrame(dn); DN.to_csv(OUT / "c_do_nhay.csv", index=False, encoding="utf-8-sig")
say("\n=== Độ nhạy theo seed rút (điểm ước lượng) ===")
for r in dn:
    say(f"  seed {r['seed']} mức {r['muc']:.0%}: K1T − K1 {r['d_K1T_K1']:+.4f} | K5T − K5 {r['d_K5T_K5']:+.4f} | K5 − K1 {r['d_K5_K1']:+.4f} | tỉ lệ bù {r['ti_le_bu']:.0%}")
# kiểm rò rỉ
kr = []
for m in ["K1", "K5"]:
    d = R2(P[(42, 0.02, m + "T_xao")]) - R2(P[(42, 0.02, m)]); bs = RB[(42, 0.02, m + "T_xao")] - RB[(42, 0.02, m)]
    kr.append(dict(phep=f"{m}T_xáo − {m} @ 2%", dR2=d, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), dat=abs(d) <= 0.002))
KR = pd.DataFrame(kr); KR.to_csv(OUT / "c_kiem_ro_ri.csv", index=False, encoding="utf-8-sig")
say("\n=== Kiểm rò rỉ (xáo văn bản giữa các tin, mức 2%; đạt khi |ΔR²| ≤ 0,002 ở cả hai) ===")
for r in kr: say(f"  {r['phep']}: ΔR² {r['dR2']:+.4f} [{r['lo']:+.4f}; {r['hi']:+.4f}] → {'đạt' if r['dat'] else 'KHÔNG ĐẠT (nghi rò rỉ)'}")
# G* cho K5T − K5 ở 100% và 2%
pr_ = []
for p in [1.0, 0.02]:
    MG, HG = phan_ra(bcv, yc, {"K5": P[(42, p, "K5")], "K5T": P[(42, p, "K5T")]}, base="K5")
    h = HG.iloc[0]; pr_.append(dict(muc=p, **h.to_dict()))
    say(f"  G* mức {p:.0%}, K5T − K5: Δgiữa {h.d_giua:+.4f} [{h.d_giua_lo:+.4f}; {h.d_giua_hi:+.4f}] | Δtrong {h.d_trong:+.4f} [{h.d_trong_lo:+.4f}; {h.d_trong_hi:+.4f}]")
pd.DataFrame(pr_).to_csv(OUT / "c_phan_ra.csv", index=False, encoding="utf-8-sig")
# R² của riêng điểm Ridge (chẩn đoán): ghép điểm tin kiểm tra các fold
for p in MUC:
    s = np.full(len(b), np.nan)
    for f, tr, te in folds:
        kd = ("ridge", "that", 42, p, f)
        if kd in _loc: s[te] = _loc[kd][1]
    if np.isfinite(s[cv]).all(): say(f"  R² ngoài fold của riêng điểm Ridge, mức {p:.0%}: {R2(s[cv]):.4f}")

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
xs = [p * 100 for p in MUC]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5.2))
for m, mau, ls, nh in [("K1", A.MAU["xanh"], "--", "Mức giá khu vực"), ("K1T", A.MAU["xanh"], "-", "Mức giá khu vực + văn bản"),
                       ("K5", A.MAU["cam"], "--", "Mức giá + tọa độ, OSM, ảnh"), ("K5T", A.MAU["cam"], "-", "Mức giá + tọa độ, OSM, ảnh + văn bản")]:
    a1.plot(xs, T[f"R2_{m}"], ls, marker="o", color=mau, lw=2, ms=5, label=nh)
for k, mau, nh in [("d_K1T_K1", A.MAU["xanh"], "Văn bản thêm vào mức giá khu vực"), ("d_K5T_K5", A.MAU["cam"], "Văn bản thêm vào mô hình đủ vị trí")]:
    a2.plot(xs, T[k], "-o", color=mau, lw=2, ms=5, label=nh); a2.fill_between(xs, T[k + "_lo"], T[k + "_hi"], color=mau, alpha=0.15, lw=0)
a2.plot(xs, T.d_K5_K1, ":", marker="s", color=A.MAU["xam"], lw=2, ms=4, label="Tọa độ, OSM, ảnh thêm vào mức giá (đối chiếu)")
for a in (a1, a2):
    a.set_xscale("log"); a.set_xticks(xs); a.set_xticklabels([f"{x:g}%" for x in xs]); a.minorticks_off(); a.grid(alpha=0.25)
    a.set_xlabel("Phần nhóm đơn vị còn dữ liệu giá để học (thang log)")
    a.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: A.vn(v, 2)))
a2.axhline(0, color=A.MAU["xam"], lw=0.8); a2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: A.vn(v, 3)))
a1.set_ylabel("R² (đơn vị chưa thấy)"); a1.set_title("Độ chính xác khi dữ liệu giá thưa dần", fontsize=12); a1.legend(fontsize=9, frameon=False, loc="lower right")
a2.set_ylabel("Mức tăng R² (vùng mờ: KTC 95%)"); a2.set_title("Văn bản bù được bao nhiêu", fontsize=12); a2.legend(fontsize=9, frameon=False, loc="upper right")
fig.tight_layout(); fig.savefig(ROOT / "figures/fig_w6_abc_c_thua.png", dpi=220); plt.close(fig)
say(f"\nXong ({(time.time() - t_all) / 60:.1f} phút). Hình: figures/fig_w6_abc_c_thua.png")
LOG.close()

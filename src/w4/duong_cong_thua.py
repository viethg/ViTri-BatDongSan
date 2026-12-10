# Đường cong độ thưa dữ liệu giá (docs/w4/SPEC_DUONG_CONG_THUA.md bản 2; decision_log điểm 339, 344). 35 PHÉP PHÂN TÍCH, chỉ mô tả.
# Phần CV nhà đất Đà Nẵng, fold_don_vi_s42. Mức p ∈ {100, 50, 25, 10, 5, 2}%: giữ ⌈p·K⌉ nhóm đơn vị đầu của một hoán vị (default_rng(seed)),
# lồng nhau. Chỉ cắt PHẦN HỌC của từng fold (mô hình và mức giá khu vực đều học trên phần đã cắt); phần kiểm tra giữ nguyên.
# Bậc như 2a (PARAMS_V4): L0, K1 mức giá khu vực, K2 tọa độ, K3 OSM, K4 ảnh, K5 = V5 (cả năm dạng). Mức 100%: OOF đã lưu của 2a và v5.
# Chạy: python src/w4/duong_cong_thua.py → results/w4/thua/{duong_cong_thua.csv, do_nhay.csv, muc.csv, log_duong_cong_thua.txt, oof/}
#        figures/fig_w6_thua_duong_cong.png
import sys, time, math, json, hashlib
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import load_p1, read_oof, iter_folds_p1, location_features_p1, metrics, git_commit, SEED, ROOT
from features import V2, V5, XY, OSM_P1, SAT_P1, CAT_P1
import p1_model_lib as M

OUT = ROOT / "results/w4/thua"; (OUT / "oof").mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_duong_cong_thua.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

COL = "fold_don_vi_s42"
VT = ["co_gan_bien", "co_khu_do_thi"]
L0 = [c for c in V2 if c not in VT]; assert len(L0) == 22
MH = {"L0": (L0, False), "K1": (L0, True), "K2": (L0 + XY, False), "K3": (L0 + OSM_P1, False), "K4": (L0 + SAT_P1, False), "K5": (V5, True)}
TEN = {"K1": "mức giá khu vực", "K2": "tọa độ", "K3": "OSM", "K4": "ảnh", "K5": "cả năm dạng"}
MUC = [1.0, 0.5, 0.25, 0.10, 0.05, 0.02]
NHO = dict(M.PARAMS_V4, num_leaves=7, min_child_samples=50)
t_all = time.time()

b = load_p1(with_osm=True, with_sat=True)
for c in CAT_P1:
    b[c] = b[c].astype("category")
y = b.y.values; cv = (b.tap == "cv").values; assert cv.sum() == 43187
folds = list(iter_folds_p1(b, COL))
uniq = pd.unique(b.nhom_don_vi.values[cv]); K = len(uniq)       # thứ tự xuất hiện trong phần CV (thứ tự load_p1)
say(f"===== {time.strftime('%Y-%m-%d %H:%M')} | commit {git_commit()} | {K:,} nhóm đơn vị ở phần CV =====")


def giu(seed, p):
    """Mặt nạ (dài như b): tin thuộc nhóm được giữ ở mức p với hoán vị seed."""
    perm = np.random.default_rng(seed).permutation(K)
    return np.isin(b.nhom_don_vi.values, uniq[perm[:math.ceil(p * K)]])


_loc = {}
def chay(cols, use_loc, keep, key, params=M.PARAMS_V4):
    p = np.full(len(b), np.nan)
    for f, tr, te in folds:
        trk = tr[keep[tr]]
        Xtr, Xte = b.iloc[trk][cols], b.iloc[te][cols]
        if use_loc:
            if (key, f) not in _loc:
                _loc[(key, f)] = location_features_p1(b.iloc[trk], b.iloc[te], y[trk], "don_vi")
            Ltr, Lte = _loc[(key, f)]
            Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        p[te] = lgb.LGBMRegressor(**params).fit(Xtr, y[trk]).predict(Xte)
    return p[cv]


def mo_ta_muc(seed, p, keep):
    tr_n, ph_n, mo_coi = [], [], 0
    for f, tr, te in folds:
        trk = tr[keep[tr]]
        tr_n.append(len(trk)); ph = set(b.phuong.values[trk]); ph_n.append(len(ph))
        mo_coi += int((~np.isin(b.phuong.values[te], list(ph))).sum())
    return dict(seed=seed, muc=p, so_nhom=math.ceil(p * K), tin_hoc_min=min(tr_n), tin_hoc_max=max(tr_n),
                phuong_co_tin_hoc_min=min(ph_n), phuong_co_tin_hoc_max=max(ph_n), tin_kt_phuong_khong_con_tin_hoc=mo_coi)


bcv = b[cv].reset_index(drop=True); yc = y[cv]
def oof_luu(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[bcv.scope_row]
    assert np.allclose(d.y.values, yc) and d.pred.notna().all()
    return d.pred.values

# ---------- mức 100%: OOF đã lưu + kiểm lệch 0 cho L0, K1 qua đường code mới ----------
P = {}       # (seed, p, mô hình, cấu hình) → dự đoán trên phần CV
for m in ["L0", "K1", "K2", "K3", "K4"]:
    P[(42, 1.0, m, "chinh")] = oof_luu(f"w4_2a_{m}")
P[(42, 1.0, "K5", "chinh")] = oof_luu("v5")
tat_ca = np.ones(len(b), bool)
for m in ["L0", "K1"]:
    cols, loc = MH[m]
    lech = np.abs(chay(cols, loc, tat_ca, ("kiem",)) - P[(42, 1.0, m, "chinh")]).max()
    say(f"Kiểm mức 100%, {m}: lệch lớn nhất so với OOF 2a {lech:.2e}")
    assert lech == 0, "KHÔNG KHỚP OOF 2a — dừng"

# ---------- các mức thưa ----------
MUC_ROWS = [mo_ta_muc(42, 1.0, tat_ca)]
def luu_oof(m, p, pred):
    ten = f"w6_thua_{m}_p{int(round(p * 100)):03d}__{COL}.parquet"
    pd.DataFrame({"scope_row": bcv.scope_row.values, "y": yc, "pred": pred}).to_parquet(OUT / "oof" / ten)
    md5 = lambda f: hashlib.md5((ROOT / f).read_bytes()).hexdigest()
    meta = {"md5": {f: md5(f) for f in ["data/processed/df_scope_p1.parquet", "results/w2/folds_p1.parquet", "results/w2/groups_p1.parquet"]},
            "git_commit": git_commit(), "muc": p, "seed_rut": 42, "cau_hinh": "PARAMS_V4"}
    json.dump(meta, open(OUT / "oof" / (ten + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

for seed in [42, 43, 44]:
    for p in MUC[1:]:
        keep = giu(seed, p); MUC_ROWS.append(mo_ta_muc(seed, p, keep)); r = MUC_ROWS[-1]
        say(f"\nseed rút {seed}, mức {p:.0%}: {r['so_nhom']:,} nhóm; tin học mỗi fold {r['tin_hoc_min']:,}–{r['tin_hoc_max']:,}; "
            f"phường có tin học {r['phuong_co_tin_hoc_min']}–{r['phuong_co_tin_hoc_max']}/47; tin kiểm tra ở phường không còn tin học: {r['tin_kt_phuong_khong_con_tin_hoc']:,}")
        for m, (cols, loc) in MH.items():
            t0 = time.time()
            P[(seed, p, m, "chinh")] = chay(cols, loc, keep, (seed, p))
            if seed == 42:
                luu_oof(m, p, P[(seed, p, m, "chinh")])
            say(f"  {m}: R² {metrics(yc, P[(seed, p, m, 'chinh')])['R2']:.4f} ({time.time() - t0:.0f} giây)")
keep = giu(42, 0.02)
say("\nCấu hình nhỏ (num_leaves 7, min_child_samples 50), seed rút 42, mức 2%:")
for m, (cols, loc) in MH.items():
    P[(42, 0.02, m, "nho")] = chay(cols, loc, keep, (42, 0.02), NHO)
    say(f"  {m}: R² {metrics(yc, P[(42, 0.02, m, 'nho')])['R2']:.4f}")
pd.DataFrame(MUC_ROWS).to_csv(OUT / "muc.csv", index=False, encoding="utf-8-sig")

# ---------- bootstrap: cùng bộ trọng số với bootstrap_p1 (multinomial theo nhóm đơn vị, seed 42) ----------
cl = pd.factorize(bcv.nhom_don_vi.values)[0]; KC = cl.max() + 1
n = np.bincount(cl, minlength=KC); sy = np.bincount(cl, yc, KC); syy = np.bincount(cl, yc * yc, KC)
W = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)
N, SY, SYY = W @ n, W @ sy, W @ syy; sst = SYY - SY ** 2 / N
def R2b(pred): return 1 - (W @ np.bincount(cl, (yc - pred) ** 2, KC)) / sst
def R2(pred): return metrics(yc, pred)["R2"]
RB = {k: R2b(v) for k, v in P.items() if k[0] == 42 and k[3] == "chinh"}

def hieu(a, c, p, cfg="chinh", seed=42):    # ΔR²(a − c) ở mức p
    return R2(P[(seed, p, a, cfg)]) - R2(P[(seed, p, c, cfg)])

rows = []
def them(nhom, ten, diem, bs):
    lo, hi = np.percentile(bs, [2.5, 97.5])
    kl = "có đóng góp" if lo > 0 else ("làm kém" if hi < 0 else "không phân biệt được với 0")
    if nhom == "iii":
        kl = "lớn hơn khi thưa" if lo > 0 else ("nhỏ hơn khi thưa" if hi < 0 else "không phân biệt được")
    rows.append(dict(nhom=nhom, phep=ten, dR2=diem, lo=lo, hi=hi, doc=kl))

for p in MUC[1:]:
    for k in ["K1", "K2", "K3", "K4", "K5"]:
        them("i", f"{k} − L0 @ {p:.0%}", hieu(k, "L0", p), RB[(42, p, k, "chinh")] - RB[(42, p, "L0", "chinh")])
for p in MUC:
    them("ii", f"K5 − K1 @ {p:.0%}", hieu("K5", "K1", p), RB[(42, p, "K5", "chinh")] - RB[(42, p, "K1", "chinh")])
for a, c in [("K2", "L0"), ("K3", "L0"), ("K4", "L0"), ("K5", "K1")]:
    d2 = RB[(42, 0.02, a, "chinh")] - RB[(42, 0.02, c, "chinh")]; d1 = RB[(42, 1.0, a, "chinh")] - RB[(42, 1.0, c, "chinh")]
    them("iii", f"[{a} − {c}] @ 2% − @ 100%", hieu(a, c, 0.02) - hieu(a, c, 1.0), d2 - d1)
T = pd.DataFrame(rows); assert len(T) == 35

# kiểm: KTC của Kk − L0 ở 100% tính bằng bộ trọng số này phải trùng w4_2a.csv
A = pd.read_csv(ROOT / "results/w4/w4_2a.csv", encoding="utf-8-sig")
say(f"\nCột của w4_2a.csv: {list(A.columns)}")
for k in ["K1", "K2", "K3", "K4", "K5"]:
    bs = RB[(42, 1.0, k, "chinh")] - RB[(42, 1.0, "L0", "chinh")]
    say(f"Kiểm KTC 100% {k} − L0: [{np.percentile(bs, 2.5):+.4f}; {np.percentile(bs, 97.5):+.4f}] (so với AC4 của results_summary)")

# mô tả kèm: R², MdAPE, MAE từng bậc từng mức (seed 42, cấu hình chính)
mt = []
for p in MUC:
    for m in MH:
        q = P[(42, p, m, "chinh")]; me = metrics(yc, q)
        mt.append(dict(muc=p, bac=m, R2=me["R2"], MdAPE_pct=me["MdAPE_pct"], MAE=np.mean(np.abs(np.exp(q) - np.exp(yc)))))
MT = pd.DataFrame(mt)
T.to_csv(OUT / "duong_cong_thua.csv", index=False, encoding="utf-8-sig")
MT.to_csv(OUT / "chi_so_tung_bac.csv", index=False, encoding="utf-8-sig")

say("\n=== 35 phép phân tích (seed rút 42, PARAMS_V4) ===")
for r in rows:
    say(f"  ({r['nhom']:>3s}) {r['phep']:34s} ΔR² {r['dR2']:+.4f} [{r['lo']:+.4f}; {r['hi']:+.4f}] → {r['doc']}")

# ---------- độ nhạy (điểm ước lượng, không KTC) ----------
dn = []
for seed in [42, 43, 44]:
    for p in MUC[1:]:
        for k in ["K1", "K2", "K3", "K4", "K5"]:
            dn.append(dict(loai=f"seed {seed}", phep=f"{k} − L0 @ {p:.0%}", dR2=hieu(k, "L0", p, seed=seed)))
        dn.append(dict(loai=f"seed {seed}", phep=f"K5 − K1 @ {p:.0%}", dR2=hieu("K5", "K1", p, seed=seed)))
for k in ["K1", "K2", "K3", "K4", "K5"]:
    dn.append(dict(loai="cấu hình nhỏ", phep=f"{k} − L0 @ 2%", dR2=hieu(k, "L0", 0.02, "nho")))
dn.append(dict(loai="cấu hình nhỏ", phep="K5 − K1 @ 2%", dR2=hieu("K5", "K1", 0.02, "nho")))
DN = pd.DataFrame(dn); DN.to_csv(OUT / "do_nhay.csv", index=False, encoding="utf-8-sig")
say("\n=== Độ nhạy (điểm ước lượng) ===")
bang = DN.pivot_table(index="phep", columns="loai", values="dR2", sort=False)
say(bang.to_string(float_format=lambda v: f"{v:+.4f}"))
doi = [ph for ph in bang.index if "2%" in ph and pd.notna(bang.loc[ph, "cấu hình nhỏ"])
       and np.sign(bang.loc[ph, "cấu hình nhỏ"]) != np.sign(bang.loc[ph, "seed 42"])]
say(f"Phép ở 2% đổi dấu giữa cấu hình chính và cấu hình nhỏ: {doi if doi else 'không có'}")

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "DejaVu Sans"
mau = {"K1": "#2a6fdb", "K2": "#e07b00", "K3": "#1a9e5c", "K4": "#c43c8a", "K5": "#5b5b5b", "K5K1": "#000000"}
nhan = {"K1": "Mức giá khu vực", "K2": "Tọa độ", "K3": "OSM", "K4": "Ảnh vệ tinh", "K5": "Cả năm dạng vị trí"}
fig, ax = plt.subplots(figsize=(8.5, 5.2))
xs = [p * 100 for p in MUC]
for k in ["K1", "K2", "K3", "K4", "K5"]:
    d = [hieu(k, "L0", p) for p in MUC]
    lo = [np.percentile(RB[(42, p, k, "chinh")] - RB[(42, p, "L0", "chinh")], 2.5) for p in MUC]
    hi = [np.percentile(RB[(42, p, k, "chinh")] - RB[(42, p, "L0", "chinh")], 97.5) for p in MUC]
    ax.plot(xs, d, "-o", color=mau[k], lw=2, ms=5, label=nhan[k]); ax.fill_between(xs, lo, hi, color=mau[k], alpha=0.12, lw=0)
d = [hieu("K5", "K1", p) for p in MUC]
lo = [np.percentile(RB[(42, p, "K5", "chinh")] - RB[(42, p, "K1", "chinh")], 2.5) for p in MUC]
hi = [np.percentile(RB[(42, p, "K5", "chinh")] - RB[(42, p, "K1", "chinh")], 97.5) for p in MUC]
ax.plot(xs, d, "--s", color=mau["K5K1"], lw=2, ms=5, label="Tọa độ, OSM, ảnh, cờ thêm vào mức giá khu vực")
ax.fill_between(xs, lo, hi, color=mau["K5K1"], alpha=0.10, lw=0)
ax.set_xscale("log"); ax.set_xticks(xs)
tb = {r["muc"]: r for r in MUC_ROWS if r["seed"] == 42}
ax.set_xticklabels([(f"{x:g}%\n{tb[p]['tin_hoc_min'] / 1000:.1f}–{tb[p]['tin_hoc_max'] / 1000:.1f}").replace(".", ",") for x, p in zip(xs, MUC)], fontsize=8)
from matplotlib.ticker import FuncFormatter
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",")))
ax.axhline(0, color="#999", lw=0.8)
ax.set_xlabel("Phần nhóm đơn vị còn dữ liệu giá để học (thang log); dòng dưới: số tin học mỗi fold, nghìn tin")
ax.set_ylabel("Mức tăng R² so với mô hình chỉ có đặc trưng nội tại")
ax.set_title("Đóng góp của thông tin vị trí khi dữ liệu giá thưa dần (Đà Nẵng, đơn vị chưa thấy)", fontsize=10)
ax.grid(alpha=0.25); ax.legend(fontsize=8, loc="center right", bbox_to_anchor=(1.0, 0.30), frameon=True, framealpha=0.9, edgecolor="none")
fig.tight_layout(); fig.savefig(ROOT / "figures/fig_w6_thua_duong_cong.png", dpi=220); plt.close(fig)
say(f"\nXong ({(time.time() - t_all) / 60:.1f} phút). Hình: figures/fig_w6_thua_duong_cong.png")
LOG.close()

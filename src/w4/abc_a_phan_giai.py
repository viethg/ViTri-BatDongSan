# Phép A (docs/w4/SPEC_DO_ABC.md mục 1; decision_log điểm 412): giá trị của độ phân giải vị trí (phường → đơn vị). PHÉP PHÂN TÍCH.
# A_P = v4 (V4, PARAMS_V4, mức giá khu vực trong fold) nhưng tọa độ + 52 cột OSM của MỌI tin lấy ở cấp phường; dac_trung_muc_phuong = 1 cho mọi tin.
# v4, v2: OOF đã lưu (md5 khớp registry). Chỉ phần CV nhà đất Đà Nẵng. Kịch bản fold_don_vi_s42 (chính) và fold_phuong.
# Chạy: python src/w4/abc_a_phan_giai.py → results/w4/do_abc/{a_do_phan_giai.csv, a_chi_so.csv, a_phan_ra.csv, log_a.txt},
#        figures/fig_w6_abc_a_phan_giai.png; OOF results/w2/oof_p1/w6abc_A_P__*.parquet
import sys, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, geopandas as gpd
from eval_lib import read_oof, md5_inputs, git_commit, ROOT
from features import V2, V4, XY, OSM_P1
import p1_model_lib as M
import abc_lib as A
from w6_phan_ra import phan_ra

OUT = ROOT / "results/w4/do_abc"; OUT.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_a.txt", "a" if "--hinh" in sys.argv else "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
t_all = time.time()
say(f"===== {time.strftime('%Y-%m-%d %H:%M')} | phép A (điểm 412) | commit {git_commit()} =====")

# ---------- hình (vẽ từ CSV; vẽ lại riêng: python src/w4/abc_a_phan_giai.py --hinh) ----------
def ve_hinh():
    T = pd.read_csv(OUT / "a_do_phan_giai.csv", encoding="utf-8-sig"); h = pd.read_csv(OUT / "a_phan_ra.csv", encoding="utf-8-sig").iloc[0]
    TEN_KB = {"fold_don_vi_s42": "Đơn vị chưa thấy", "fold_phuong": "Phường chưa thấy"}
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    NH = {"v4 − A_P": "Đơn vị so với phường\n(cùng tọa độ + OSM, đổi cấp)", "A_P − v2": "Cấp phường so với\nkhông có tọa độ + OSM", "v4 − v2": "Cấp đơn vị so với\nkhông có tọa độ + OSM"}
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw=dict(width_ratios=[2.2, 1]))
    xs = np.arange(3); wd = 0.36
    for i, (col, mau) in enumerate([("fold_don_vi_s42", A.MAU["xanh"]), ("fold_phuong", A.MAU["cam"])]):
        t = T[(T.kich_ban == col) & (T.tap == "toàn phần CV")].set_index("phep").loc[list(NH)]
        xx = xs + (i - 0.5) * wd
        ax.bar(xx, t.dR2, wd * 0.92, color=mau, label=TEN_KB[col], zorder=2)
        ax.errorbar(xx, t.dR2, yerr=[t.dR2 - t.dR2_lo, t.dR2_hi - t.dR2], fmt="none", ecolor=A.MAU["chu"], elinewidth=1.2, capsize=3, zorder=3)
        for x_, v, hi in zip(xx, t.dR2, t.dR2_hi):
            ax.text(x_, max(hi, 0) + 0.006, A.vn(v, 3, True), ha="center", va="bottom", fontsize=9.5, color=A.MAU["chu"])
    ax.axhline(0, color=A.MAU["xam"], lw=0.8); ax.set_xticks(xs); ax.set_xticklabels(list(NH.values()), fontsize=10)
    ax.set_ylabel("Mức tăng R² (vạch: KTC 95%)"); ax.grid(axis="y", alpha=0.25, zorder=0)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: A.vn(v, 2)))
    ax.legend(frameon=False, fontsize=10, loc="upper left"); ax.set_title("Giá trị của tọa độ + OSM theo cấp độ phân giải", fontsize=12)
    ax.set_ylim(top=max(T[T.tap == "toàn phần CV"].dR2_hi.max() + 0.04, 0.05))
    v = [-h.d_giua, -h.d_trong]; lo = [-h.d_giua_hi, -h.d_trong_hi]; hi = [-h.d_giua_lo, -h.d_trong_lo]
    ax2.bar([0, 1], v, 0.55, color=A.MAU["xanh"], zorder=2)
    ax2.errorbar([0, 1], v, yerr=[np.array(v) - lo, np.array(hi) - v], fmt="none", ecolor=A.MAU["chu"], elinewidth=1.2, capsize=3, zorder=3)
    for x_, vv, hh in zip([0, 1], v, hi):
        ax2.text(x_, max(hh, 0) + 0.002, A.vn(vv, 3), ha="center", va="bottom", fontsize=9.5, color=A.MAU["chu"])
    ax2.axhline(0, color=A.MAU["xam"], lw=0.8); ax2.set_xticks([0, 1]); ax2.set_xticklabels(["Giữa các đơn vị", "Trong đơn vị"])
    ax2.set_ylim(0, max(hi) * 1.2); ax2.set_ylabel("Mức giảm sai số (phần phương sai giá)"); ax2.grid(axis="y", alpha=0.25, zorder=0)
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v_, _: A.vn(v_, 3)))
    ax2.set_title("Đơn vị so với phường: giảm ở đâu\n(đơn vị chưa thấy)", fontsize=12)
    fig.tight_layout(); fig.savefig(ROOT / "figures/fig_w6_abc_a_phan_giai.png", dpi=220); plt.close(fig)


if "--hinh" in sys.argv:
    ve_hinh(); sys.exit(0)

D = M.Data(); b0 = D.b.copy(); cv = D.cv; y = D.y
OSM52 = [c for c in OSM_P1 if c != "dac_trung_muc_phuong"]; assert len(OSM52) == 52

# ---------- tâm phường: đúng mã src/w2/p1_unit_xy.py ----------
pts = gpd.read_file(ROOT / "data/interim/unit_points_p1.gpkg").to_crs(32649)
xy = pd.DataFrame({"unit_id": pts.unit_id, "x": pts.geometry.x, "y_utm": pts.geometry.y}).groupby("unit_id").mean()
meta = gpd.read_file(ROOT / "data/interim/units_geom_p1.gpkg").set_index("unit_id")[["ward", "n_tin"]]
t = xy.join(meta)
wm = t.groupby("ward").apply(lambda g: pd.Series({"x": np.average(g.x, weights=g.n_tin), "y_utm": np.average(g.y_utm, weights=g.n_tin)}), include_groups=False)
mp = (b0.xy_muc_phuong == 1).values
lech_xy = max(np.abs(b0.x.values[mp] - b0.phuong[mp].map(wm.x).values).max(), np.abs(b0.y_utm.values[mp] - b0.phuong[mp].map(wm.y_utm).values).max())
say(f"Kiểm tâm phường: {mp.sum():,} tin mức phường (toàn df_scope_p1), lệch lớn nhất so với tâm tính lại {lech_xy:.2e} m")
assert lech_xy <= 1e-6, "tâm phường không khớp — dừng"
W = pd.read_parquet(ROOT / "data/interim/osm_features_ward_p1.parquet")
mo = (b0.dac_trung_muc_phuong == 1).values
X1, X2 = W.reindex(b0.phuong[mo].values)[OSM52].values, b0.loc[mo, OSM52].values
lech_osm = np.nanmax(np.abs(X1 - X2)); nan_khac = int((np.isnan(X1) != np.isnan(X2)).sum())
say(f"Kiểm OSM phường: {mo.sum():,} tin mức phường, lệch lớn nhất {lech_osm:.2e}, ô trống khác nhau {nan_khac}")
assert lech_osm == 0 and nan_khac == 0, "OSM phường không khớp — dừng"

bP = b0.copy()
bP["x"] = b0.phuong.map(wm.x).values; bP["y_utm"] = b0.phuong.map(wm.y_utm).values
Wp = W.reindex(b0.phuong.values)[OSM52]
for c in OSM52:
    bP[c] = Wp[c].values
bP["dac_trung_muc_phuong"] = 1
assert bP.loc[cv, XY].notna().all().all() and b0.phuong[cv].isin(W.index).all()
n_doi = int((np.abs(bP.loc[cv, "x"].values - b0.loc[cv, "x"].values) > 0).sum())
say(f"A_P: tin phần CV đổi tọa độ {n_doi:,}/{cv.sum():,}; {len(OSM52)} cột OSM + tọa độ lấy ở cấp phường; dac_trung_muc_phuong = 1 mọi tin")

# ---------- OOF đã lưu của v4, v2 (md5 7 file khớp registry) ----------
reg = pd.read_csv(ROOT / "results/w2/registry.csv", encoding="utf-8-sig"); hien = md5_inputs()
cot = {"md5_df_scope_p1": "df_scope_p1", "md5_groups_p1": "groups_p1", "md5_folds_p1": "folds_p1", "md5_tab_features_p1": "tab_features_p1",
       "md5_osm_p1": "osm_p1", "md5_sat_p1": "sat_p1", "md5_unit_xy_p1": "unit_xy_p1"}
bcv = b0[cv].reset_index(drop=True); yc = y[cv]
def luu(tag, col):
    r = reg[(reg.bac == tag) & (reg.lan_chia == col)].iloc[-1]
    assert all(r[c] == hien[k] for c, k in cot.items()), f"md5 {tag} {col} không khớp registry — dừng"
    d = read_oof(f"results/w2/oof_p1/{tag}__{col}.parquet").set_index("scope_row").loc[bcv.scope_row]
    assert np.allclose(d.y.values, yc) and d.pred.notna().all()
    return d.pred.values

CANH = {"fold_don_vi_s42": "don_vi", "fold_phuong": "phuong"}
TEN_KB = {"fold_don_vi_s42": "Đơn vị chưa thấy", "fold_phuong": "Phường chưa thấy"}
P = {}
for col in CANH:
    P[(col, "v4")], P[(col, "v2")] = luu("v4", col), luu("v2", col)
    say(f"{col}: v4, v2 dùng OOF đã lưu (md5 7 file khớp registry); R² v4 {A.chi_so(yc, P[(col, 'v4')])['R2']:.4f}, v2 {A.chi_so(yc, P[(col, 'v2')])['R2']:.4f}")

t0 = time.time(); pk = D.run_gbm(V4, "fold_don_vi_s42", M.PARAMS_V4)
lech = np.abs(pk[cv] - P[("fold_don_vi_s42", "v4")]).max()
say(f"Kiểm: chạy lại v4 ở fold_don_vi_s42 qua đường code này, lệch lớn nhất so với OOF đã lưu {lech:.2e} ({time.time() - t0:.0f} giây)")
assert lech == 0, "v4 chạy lại không khớp OOF đã lưu — dừng"

# ---------- A_P (chỉ đổi bảng đặc trưng; mức giá khu vực trong fold không dùng tọa độ/OSM nên dùng chung bộ đệm) ----------
D.b = bP
for col in CANH:
    t0 = time.time(); p = D.run_gbm(V4, col, M.PARAMS_V4)
    r = D.save_run("w6abc_A_P", col, p, "W6 đo A (điểm 412): v4 với tọa độ + 52 cột OSM cấp phường cho mọi tin, dac_trung_muc_phuong = 1; PARAMS_V4")
    P[(col, "A_P")] = p[cv]; say(f"{col}: A_P R² {r['R2']:.4f} ({time.time() - t0:.0f} giây)")
D.b = b0

# ---------- phép so ----------
PHEP = [("v4", "A_P"), ("A_P", "v2"), ("v4", "v2")]
sub = (bcv.dac_trung_muc_phuong == 0).values; say(f"Tập con định vị tới đơn vị: {sub.sum():,} tin")
rows, cs = [], []
for col, kb in CANH.items():
    for tap, m in [("toàn phần CV", np.ones(len(yc), bool)), ("37.002 tin định vị tới đơn vị", sub)]:
        pr = {k: P[(col, k)][m] for k in ["v4", "A_P", "v2"]}
        cl = (bcv.phuong if kb == "phuong" else bcv.nhom_don_vi).values[m]
        diem, bs = A.bang_bootstrap(yc[m], pr, cl)
        for k in pr: cs.append(dict(kich_ban=col, tap=tap, n=int(m.sum()), mo_hinh=k, **diem[k]))
        for a, c in PHEP:
            rows.append(dict(kich_ban=col, tap=tap, n=int(m.sum()), **A.so_sanh(diem, bs, a, c)))
T = pd.DataFrame(rows); T.to_csv(OUT / "a_do_phan_giai.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(cs).to_csv(OUT / "a_chi_so.csv", index=False, encoding="utf-8-sig")
# đối chiếu KTC ΔR² với bootstrap_p1 của thư viện (phải trùng vì cùng bộ trọng số)
from eval_lib import bootstrap_p1
for col, kb in CANH.items():
    bb = bootstrap_p1(yc, {k: P[(col, k)] for k in ["v4", "A_P", "v2"]}, bcv, kb, base="A_P").set_index("mô_hình")
    t = T[(T.kich_ban == col) & (T.tap == "toàn phần CV") & (T.phep == "v4 − A_P")].iloc[0]
    say(f"Đối chiếu bootstrap_p1 ({col}, v4 − A_P): [{bb.loc['v4', 'dR2_lo']:+.4f}; {bb.loc['v4', 'dR2_hi']:+.4f}] so với [{t.dR2_lo:+.4f}; {t.dR2_hi:+.4f}]")
    assert abs(bb.loc["v4", "dR2_lo"] - t.dR2_lo) < 1e-9 and abs(bb.loc["v4", "dR2_hi"] - t.dR2_hi) < 1e-9

say("\n=== Chỉ số từng mô hình ===")
for r in cs:
    say(f"  {r['kich_ban']:16s} {r['tap']:30s} {r['mo_hinh']:4s} R² {r['R2']:.4f} | MdAPE {r['MdAPE']:.2f}% | MAE {r['MAE']:.2f} tr/m² | PPE10 {r['PPE10']:.1f}% | PPE20 {r['PPE20']:.1f}%")
say("\n=== Phép so (KTC 95%, bootstrap theo cặp 1.000 lần; theo nhóm đơn vị, theo phường ở fold_phuong) ===")
for r in rows:
    say(f"  {r['kich_ban']:16s} {r['tap']:30s} {r['phep']:9s} ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] | "
        f"ΔMdAPE {r['dMdAPE']:+.2f} [{r['dMdAPE_lo']:+.2f}; {r['dMdAPE_hi']:+.2f}] | ΔMAE {r['dMAE']:+.2f} [{r['dMAE_lo']:+.2f}; {r['dMAE_hi']:+.2f}] | "
        f"ΔPPE10 {r['dPPE10']:+.1f} [{r['dPPE10_lo']:+.1f}; {r['dPPE10_hi']:+.1f}] | ΔPPE20 {r['dPPE20']:+.1f} [{r['dPPE20_lo']:+.1f}; {r['dPPE20_hi']:+.1f}] → {r['doc']}")
for col in CANH:
    t = T[(T.kich_ban == col) & (T.tap == "toàn phần CV")].set_index("phep")
    say(f"{col}: (v4 − A_P) / (v4 − v2) = {t.loc['v4 − A_P', 'dR2'] / t.loc['v4 − v2', 'dR2']:.0%}")

# ---------- G* cho v4 − A_P, kịch bản chính ----------
col = "fold_don_vi_s42"
MG, HG = phan_ra(bcv, yc, {"A_P": P[(col, "A_P")], "v4": P[(col, "v4")]}, base="A_P")
HG.to_csv(OUT / "a_phan_ra.csv", index=False, encoding="utf-8-sig"); MG.to_csv(OUT / "a_phan_ra_mo_hinh.csv", index=False, encoding="utf-8-sig")
h = HG.iloc[0]; tong = h.d_giua + h.d_trong
say("\n=== G*: v4 − A_P, fold_don_vi_s42 (đơn vị: phần phương sai của y) ===")
for x in MG.itertuples():
    say(f"  {x.mo_hinh}: giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] + trong {x.trong:.4f} [{x.trong_lo:.4f}; {x.trong_hi:.4f}]; phần giữa {x.phan_giua_pct:.1f}%")
say(f"  {h.so_sanh}: Δgiữa {h.d_giua:+.4f} [{h.d_giua_lo:+.4f}; {h.d_giua_hi:+.4f}] | Δtrong {h.d_trong:+.4f} [{h.d_trong_lo:+.4f}; {h.d_trong_hi:+.4f}] | "
    f"tổng {tong:+.4f}; phần giảm nằm ở phần giữa: {h.d_giua / tong:.0%}" + ("" if tong < 0 else " (tổng không giảm: không đọc)"))

ve_hinh()
say(f"\nXong ({(time.time() - t_all) / 60:.1f} phút). Hình: figures/fig_w6_abc_a_phan_giai.png")
LOG.close()

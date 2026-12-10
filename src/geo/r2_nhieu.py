# geo_r R2: tọa độ lệch bao nhiêu thì còn dùng được (18 vùng, phần phát triển). Như geo_c: dịch mỗi tin một vector đều trong đĩa bán kính R
# (c_lib.dich, seed 42), tính lại đặc trưng E+ (28 OSM + x, y + 4 vi mô; q_osm_diem) và cột E++ (nhóm G, E, C; hàm của q2_dac_trung)
# tại điểm đã dịch. Đơn vị, mức U, fold seed 42 giữ như geo_q. Gọi lại hàm geo_q, không sửa. C3 (không thuộc E++) không tính.
# Thứ tự R: 0, 50, 200, 25, 100 (để nếu quá nặng vẫn có {0, 50, 200}). Ra results/geo/r2_dt/, r2_oof/, r2_nhieu.csv, figures/fig_geo_r_nhieu.png
import sys, os, json, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import r_lib
import numpy as np, pandas as pd, shapely
import q_lib
q_lib.Log = lambda f: r_lib.Log("results/geo/r2_dt_log.txt")      # log của hàm geo_q được gọi lại → file r_*
import q_mo_hinh as M
from c_lib import dich

log = r_lib.Log("results/geo/r_log.txt")
t0 = time.time()
log(f"\n===== R2 nhiễu tọa độ {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
DT, OO = "results/geo/r2_dt/", "results/geo/r2_oof/"
os.makedirs(DT, exist_ok=True); os.makedirs(OO, exist_ok=True)
b = r_lib.nap_dev()
X0, y = M.khung(b)
FOLDS, TE = M.chia(b, y, 42)
U = M.nap_dt(b, "q1_osm_U.parquet"); E0 = M.nap_dt(b, "q1_osm_E.parquet")
OSMC = [c for c in E0.columns if c != "listing_id"]
CU = ["vung"] + M.gan(X0, U, "U", OSMC)
q1 = pd.read_parquet("data/interim/geo_q/q1_oof.parquet")
assert (q1.listing_id.values == b.listing_id.values).all()
pU = q1["(B,U)"].values
EPP = json.load(open("results/geo/q_epp.json", encoding="utf-8"))
COT_EPP = EPP["cot"]
assert not any(c.startswith("F") for c in COT_EPP)
log(f"Phần phát triển {len(b):,} tin; (B,U) seed 42 lấy từ q1_oof: MdAPE {M.chi_so(y, pU)['MdAPE']:.3f}; E++ thêm {len(COT_EPP)} cột ({EPP['nhom_dat']})")

_osm = {}


def dac_trung(XY):
    if not _osm:
        import q_osm_diem
        goc_csv = pd.DataFrame.to_csv
        def to_csv(self, path, *a, **k):
            if str(path).startswith("results/geo/q1_tam"):
                path = "results/geo/r2_tam.csv"
            return goc_csv(self, path, *a, **k)
        pd.DataFrame.to_csv = to_csv
        med = {v: (g.X.median(), g.Y.median()) for v, g in b.groupby("vung")}
        _osm["osm_tai"], _osm["vi_mo"], TAM = q_osm_diem.chuan_bi(sorted(b.vung.unique()), med, log=lambda *a: None)
        pd.DataFrame.to_csv = goc_csv
        # Tâm vùng như geo_q: geo_q chọn nút tỉnh lỵ gần trung vị tọa độ của cả vùng (gồm tin kiểm tra) → ở đây suy ngược tâm từ cột
        # kc_trung_tam_m của q1_osm_E trên tin phát triển (bình phương tối thiểu), rồi thay vào TAM (osm_tai đọc TAM lúc gọi).
        from scipy.optimize import least_squares
        for v in sorted(b.vung.unique()):
            m = (b.vung == v).values
            P_, d_ = b[["X", "Y"]].values[m], E0["kc_trung_tam_m"].values[m]
            r = least_squares(lambda c: np.hypot(P_[:, 0] - c[0], P_[:, 1] - c[1]) - d_, np.array(TAM[v]))
            dich_m = float(np.hypot(*(r.x - np.array(TAM[v]))))
            TAM[v] = (float(r.x[0]), float(r.x[1]))
            if dich_m > 1:
                log(f"  tâm {v}: đổi theo geo_q, cách nút chọn lại {dich_m:.0f} m; sai dư lớn nhất {np.abs(r.fun).max():.3g} m")
        argv = sys.argv; sys.argv = [argv[0]]
        import q2_dac_trung as Q2              # không nhóm nào trong argv → chỉ nạp hàm; q_scope đọc qua bộ lọc khóa
        sys.argv = argv
        assert len(Q2.d) == len(b) and (Q2.d.listing_id.values == b.listing_id.values).all()
        Q2.betweenness = lambda g, nn, ts, **k: np.full(len(nn), np.nan)   # C3 không thuộc E++
        _osm["Q2"] = Q2
    Q2 = _osm["Q2"]
    key = pd.DataFrame({"x": XY[:, 0], "y": XY[:, 1], "v": b.vung.values})
    u = key.drop_duplicates().reset_index(drop=True)
    inv = key.merge(u.reset_index(), on=["x", "y", "v"], how="left")["index"].values
    F = _osm["osm_tai"](u[["x", "y"]].values, u.v.values).iloc[inv].reset_index(drop=True)
    F.insert(0, "y_utm", XY[:, 1]); F.insert(0, "x", XY[:, 0])
    V = _osm["vi_mo"](XY)
    Q2.XY = XY; Q2.P = shapely.points(XY)
    st = {}
    G = pd.concat([Q2.nhom_G(st), Q2.nhom_E(st), Q2.nhom_C(st)], axis=1)
    if st.get("qua_nang"):
        log(f"  quá nặng: {st['qua_nang']}")
    out = pd.concat([F, V, G[COT_EPP]], axis=1)
    out.insert(0, "listing_id", b.listing_id.values)
    return out


rows = {}
for R in [0, 50, 200, 25, 100]:
    f_dt, f_oo = f"{DT}R{R}.parquet", f"{OO}R{R}.parquet"
    if os.path.exists(f_oo):
        rows[R] = pd.read_parquet(f_oo); log(f"R = {R}: OOF đã có, đọc lại"); continue
    ts = time.time()
    if os.path.exists(f_dt):
        F = pd.read_parquet(f_dt)
    else:
        q_lib.ram_cho(log)
        XY = dich(b[["X", "Y"]].values, R, 42)
        dd = np.hypot(*(XY - b[["X", "Y"]].values).T)
        F = dac_trung(XY)
        F.to_parquet(f_dt + ".tmp.parquet"); os.replace(f_dt + ".tmp.parquet", f_dt)
        log(f"R = {R}: đặc trưng xong, độ dịch trung vị {np.median(dd):.1f} m, max {dd.max():.1f} m ({time.time() - ts:.0f} s)")
    assert (F.listing_id.values == b.listing_id.values).all()
    if R == 0:   # kiểm tương đương với geo_q
        lech = max(np.nanmax(np.abs(F[c].values - E0[c].values)) for c in OSMC)
        Vq = M.nap_dt(b, "q1_vimo_E.parquet"); lv = max(np.nanmax(np.abs(F[c].values - Vq[c].values)) for c in M.VIMO)
        le = 0.0
        for nh in sorted({c[0] for c in COT_EPP}):
            Gq = M.nap_dt(b, f"q2_{nh}.parquet")
            for c in [c for c in COT_EPP if c[0] == nh]:
                le = max(le, float(np.nanmax(np.abs(F[c].values.astype(float) - Gq[c].values.astype(float)))))
        log(f"  KIỂM R = 0: lệch lớn nhất so với q1_osm_E {lech:.3g}, vi mô {lv:.3g}, cột E++ {le:.3g}")
    X = X0.copy()
    cEp = ["vung"] + M.gan(X, F, "E", OSMC) + M.gan(X, F, "E", M.VIMO)
    for c in COT_EPP:
        X[c] = F[c].values
    pEp = M.oof(X, y, M.BASE["B"] + cEp, FOLDS, TE)
    pEpp = M.oof(X, y, M.BASE["B"] + cEp + COT_EPP, FOLDS, TE)
    P = pd.DataFrame({"listing_id": b.listing_id, "(B,E+)": pEp, "(B,E++)": pEpp})
    P.to_parquet(f_oo); rows[R] = P
    log(f"R = {R}: MdAPE E+ {M.chi_so(y, pEp)['MdAPE']:.3f}, E++ {M.chi_so(y, pEpp)['MdAPE']:.3f} ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")

# ---------- phần mức giảm còn lại ----------
Rs = sorted(rows)
pv = [("Gộp", np.ones(len(b), bool)), ("TP. HCM cũ", b.hcm_cu.values), ("Ngoài TP. HCM cũ", ~b.hcm_cu.values)]
out = []
for ten, m in pv:
    yy = y[m]; bt = M.Boot(b.unit.values[m], yy)
    BU = bt.met(pU[m])[:, 1]; mU = M.chi_so(yy, pU[m])["MdAPE"]
    for lev in ["(B,E+)", "(B,E++)"]:
        B0 = bt.met(rows[0][lev].values[m])[:, 1]; m0 = M.chi_so(yy, rows[0][lev].values[m])["MdAPE"]
        for R in Rs:
            BR = bt.met(rows[R][lev].values[m])[:, 1]; mR = M.chi_so(yy, rows[R][lev].values[m])["MdAPE"]
            cl = (BU - BR) / (BU - B0) * 100
            out.append(dict(pham_vi=ten, n=int(m.sum()), muc=lev, R_m=R, MdAPE_U=mU, MdAPE=mR, giam=mU - mR,
                            con_lai_pct=(mU - mR) / (mU - m0) * 100, con_lai_lo=np.percentile(cl, 2.5), con_lai_hi=np.percentile(cl, 97.5),
                            giam_lo=np.percentile(BU - BR, 2.5), giam_hi=np.percentile(BU - BR, 97.5)))
T = pd.DataFrame(out)
T.to_csv("results/geo/r2_nhieu.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
log("Phần mức giảm MdAPE còn lại so với R = 0 (%):\n" +
    T[["pham_vi", "muc", "R_m", "MdAPE", "giam", "giam_lo", "giam_hi", "con_lai_pct", "con_lai_lo", "con_lai_hi"]].round(2).to_string(index=False))
for lev in ["(B,E+)", "(B,E++)"]:
    g = T[(T.pham_vi == "Gộp") & (T.muc == lev) & (T.con_lai_pct >= 80)]
    log(f"Luật 476 ({lev}, gộp): R lớn nhất có phần còn lại ≥ 80%: {g.R_m.max()} m")

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 15})
fig, axes = plt.subplots(1, 2, figsize=(15, 6.5), sharey=True)
for ax, lev, ten_lev in [(axes[0], "(B,E+)", "Tọa độ căn + OSM + vi mô hẻm (E+)"), (axes[1], "(B,E++)", "E+ + nhóm khai phá đạt luật (E++)")]:
    for ten, mau, ls in [("Gộp", "#1f4e79", "-"), ("TP. HCM cũ", "#e6550d", "--"), ("Ngoài TP. HCM cũ", "#31a354", "--")]:
        g = T[(T.pham_vi == ten) & (T.muc == lev)].sort_values("R_m")
        ax.plot(g.R_m, g.con_lai_pct, ls, marker="o", color=mau, lw=2.2, ms=8, label=ten)
        if ten == "Gộp":
            ax.fill_between(g.R_m, g.con_lai_lo, g.con_lai_hi, color=mau, alpha=.15)
    ax.axhline(80, color="#888", lw=1, ls=":"); ax.text(Rs[-1], 81, "80%", ha="right", color="#666", fontsize=12)
    ax.axhline(0, color="k", lw=.8)
    ax.set_xticks(Rs); ax.set_xlabel("Tọa độ lệch ngẫu nhiên tối đa (m)"); ax.set_title(ten_lev, fontsize=15); ax.grid(alpha=.3)
axes[0].set_ylabel("Phần mức giảm MdAPE so với chỉ vị trí\ncấp đơn vị còn giữ được (%)")
axes[0].legend(fontsize=13)
fig.suptitle("Tọa độ căn lệch bao nhiêu thì còn giữ được mức giảm sai số (18 vùng, kiểm định chéo)", fontsize=16)
fig.tight_layout(); fig.savefig("figures/fig_geo_r_nhieu.png", dpi=200); plt.close(fig)
log(f"R2 xong ({time.time() - t0:.0f} s)")

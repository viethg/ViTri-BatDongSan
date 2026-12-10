# Hình cho báo cáo tuần 3. KHÔNG học lại mô hình nào: chỉ đọc file kết quả, OOF, vector đã lưu và nhật ký đã có.
# Chỉ PHẦN CV (43.187 tin), lần chia s42. Không đưa ô nào của bộ ảnh 0,6 m vào hình (hình 5c chỉ dùng vector đã lưu).
# Mỗi hình ghi số đã vẽ vào results/w3/hinh_w3_<số>.csv; cuối cùng ghi results/w3/hinh_tuan3.md (nguồn, cách tính, bảng số).
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/hinh_tuan3.py [số hình ...]   (bỏ trống = cả 9)
import sys, json, hashlib, time
sys.path.insert(0, "src/lib")
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, FixedLocator, NullLocator
from shapely.geometry import LineString, box
from eval_lib import load_p1, read_oof, cluster_p1, git_commit, SEED, ROOT

OUT, FIG = ROOT / "results/w3", ROOT / "figures"
COL = "fold_don_vi_s42"
CHON = [int(a) for a in sys.argv[1:]] or list(range(1, 10))
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
DAM, NHAT, XAM = "#1f4e79", "#9dc3e6", "#8c8c8c"          # đậm / nhạt (+ gạch chéo) / xám: phân biệt được khi in đen trắng
MD = {}


def vn(x, k=4):
    """Số kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn."""
    return f"{x:,.{k}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def fmt(k):
    return FuncFormatter(lambda v, _: vn(v, k).replace("-", "−"))


def luu(fig, ten):
    fig.savefig(FIG / ten, dpi=220, bbox_inches="tight"); plt.close(fig)
    print(f"Đã lưu figures/{ten}", flush=True)


def bang(df, so=None):
    """Bảng markdown; so = {cột: số chữ số thập phân}."""
    so = so or {}
    h = "| " + " | ".join(df.columns) + " |\n|" + "|".join("---" for _ in df.columns) + "|\n"
    o = lambda c, v: (vn(v, so[c]).replace("-", "−") if c in so and pd.notna(v) else
                      vn(int(v), 0) if isinstance(v, (int, np.integer)) else str(v))
    return h + "\n".join("| " + " | ".join(o(c, v) for c, v in r.items()) + " |" for _, r in df.iterrows())


# ---------- dữ liệu chung: phần CV ----------
b_all = load_p1(with_osm=True)
cvm = (b_all.tap == "cv").values
B = b_all[cvm].reset_index(drop=True)
assert len(B) == 43187
khoa = set(pd.read_csv(ROOT / "W2/eval/lockbox_ids.csv").scope_row)
grp = pd.read_parquet(ROOT / "results/w2/groups_p1.parquet")[["scope_row", "unit_cv"]]
ncv = grp[~grp.scope_row.isin(khoa)].groupby("unit_cv").size()


def oof(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[B.scope_row]
    assert np.allclose(d.y.values, B.y.values) and d.pred.notna().all(), tag
    return d.pred.values


# ====================== Hình 1: hai thẻ chấm tay T4 ======================
if 1 in CHON:
    UTM = 32649
    K = pd.read_csv(ROOT / "data/labels/w3/t4_khoa.csv", encoding="utf-8-sig")
    L = pd.read_csv(ROOT / "data/labels/w3/t4_nhan.csv", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    D = K.merge(L[["ma_the", "nhan", "ghi_chu"]], on="ma_the").sort_values("ma_the").reset_index(drop=True)
    A = D[(D.tang == "A") & (D.nhan == "dung")].reset_index(drop=True)
    ia = int(np.random.default_rng(SEED).choice(len(A)))
    the = [A.iloc[ia], D[D.ma_the == "the_49"].iloc[0]]
    geom = gpd.read_file(ROOT / "data/interim/units_geom_p1.gpkg").set_index("unit_id").to_crs(UTM)
    wards = gpd.read_file(ROOT / "data/interim/wards_danang_47.gpkg").to_crs(UTM)
    js = json.load(open(ROOT / "data/external/osm/osm_named_highways_danang.json", encoding="utf-8"))
    roads = gpd.GeoSeries([LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in js["elements"]
                           if e["type"] == "way" and len(e.get("geometry", [])) >= 2], crs=4326).to_crs(UTM)

    def phang(g):        # chép từ src/w3/t4_dinh_vi.py
        if g is None or g.is_empty:
            return []
        if hasattr(g, "geoms"):
            return [x for h in g.geoms for x in phang(h)]
        if g.geom_type == "Polygon":
            return [g.exterior]
        return [g] if g.geom_type in ("LineString", "LinearRing") else []

    def diem_tren(g, f):  # chép từ src/w3/t4_dinh_vi.py: điểm ở tỉ lệ f của tổng chiều dài mọi mảnh
        parts = phang(g); dich = f * sum(p.length for p in parts)
        for p in parts:
            if dich <= p.length:
                return p.interpolate(dich)
            dich -= p.length
        return parts[-1].interpolate(parts[-1].length)

    NHAN = {"dung": "Đúng", "mot_phan": "Một phần", "sai": "Sai", "khong_cham_duoc": "Không chấm được"}
    fig, axs = plt.subplots(1, 2, figsize=(11, 6.0))
    rows = []
    for ax, r, chu in zip(axs, the, "ab"):
        g = geom.loc[r.unit_id]
        minx, miny, maxx, maxy = g.geometry.bounds
        cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
        half = max(maxx - minx, maxy - miny) / 2 * 1.25 + 250            # cùng khung với thẻ chấm
        bx = box(cx - half, cy - half, cx + half, cy + half)
        for ln in phang(roads[roads.intersects(bx)].intersection(bx).union_all()):
            ax.plot(*np.asarray(ln.coords)[:, :2].T, color="#a6a6a6", lw=0.5, zorder=1)
        wd = wards[wards.intersects(bx)]
        vien_nay = wd[wd.ten_moi_2025 == g.ward].geometry.boundary.union_all()
        vien_khac = wd[wd.ten_moi_2025 != g.ward].geometry.boundary.union_all() if (wd.ten_moi_2025 != g.ward).any() else None
        if vien_khac is not None:                                       # bỏ đoạn trùng viền phường ghi trong tin, để không vẽ chồng hai kiểu nét
            for ln in phang(vien_khac.difference(vien_nay.buffer(5)).intersection(bx)):
                ax.plot(*np.asarray(ln.coords)[:, :2].T, color="#666666", lw=0.8, ls=(0, (2, 2)), zorder=2)
        for ln in phang(vien_nay.intersection(bx)):
            ax.plot(*np.asarray(ln.coords)[:, :2].T, color="black", lw=1.3, ls=(0, (6, 3)), zorder=2)
        for ln in phang(g.geometry):
            ax.plot(*np.asarray(ln.coords)[:, :2].T, color="black", lw=3.2, solid_capstyle="round", zorder=3)
        pts = [diem_tren(g.geometry, f) for f in (0.05, 0.5, 0.95)]
        for k, p in enumerate(pts, 1):
            ax.plot(p.x, p.y, "o", ms=15, mfc="white", mec="black", mew=1.2, zorder=4)
            ax.text(p.x, p.y, str(k), ha="center", va="center", fontsize=9, fontweight="bold", zorder=5)
        cand = [50, 100, 200, 500, 1000, 2000, 5000]
        Lm = max([c for c in cand if c <= 2 * half * 0.3] or [50])
        x0, y0 = cx - half * 0.93, cy - half * 0.92
        ax.plot([x0, x0 + Lm], [y0, y0], color="black", lw=2.5, solid_capstyle="butt", zorder=5)
        ax.text(x0 + Lm / 2, y0 + half * 0.025, f"{vn(Lm, 0)} m" if Lm < 1000 else f"{vn(Lm / 1000, 0)} km", ha="center", va="bottom", fontsize=8)
        ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(True); s.set_color("#999999"); s.set_linewidth(0.6)
        ax.set_xlabel(f"({chu}) {g.street_name}, {g.ward}: chấm “{NHAN[r.nhan]}”", fontsize=10)
        rows.append({"Hình": f"({chu})", "Mã thẻ": r.ma_the, "Đơn vị": f"{g.street_name}, {g.ward}", "Tầng": r.tang, "Nhãn": NHAN[r.nhan],
                     "Ghi chú người chấm": r.ghi_chu or "", "Số tin CV": int(r.n_tin_cv), "Số cụm (cách > 500 m)": int(r.n_cum_xa),
                     "Dài đoạn gán (m)": round(sum(p.length for p in phang(g.geometry)))})
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], color="black", lw=3.2, label="Đoạn đường được gán cho đơn vị"),
                        Line2D([], [], color="#a6a6a6", lw=0.8, label="Đường OSM có tên xung quanh"),
                        Line2D([], [], color="black", lw=1.3, ls=(0, (6, 3)), label="Ranh giới phường ghi trong tin"),
                        Line2D([], [], color="#666666", lw=0.8, ls=(0, (2, 2)), label="Ranh giới phường khác"),
                        Line2D([], [], marker="o", ms=10, mfc="white", mec="black", ls="", label="Điểm 1–2–3 hỏi người chấm (5%, 50%, 95% chiều dài)")],
               loc="lower center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout(rect=[0, 0.06, 1, 1])
    luu(fig, "fig_w3_t4_vi_du_the.png")
    T = pd.DataFrame(rows); T.to_csv(OUT / "hinh_w3_1.csv", index=False, encoding="utf-8-sig")
    MD[1] = ("figures/fig_w3_t4_vi_du_the.png", "data/labels/w3/t4_khoa.csv, data/labels/w3/t4_nhan.csv, data/interim/units_geom_p1.gpkg, data/interim/wards_danang_47.gpkg, "
             "data/external/osm/osm_named_highways_danang.json",
             f"(a) rút 1 đơn vị bằng seed 42 trong {len(A)} đơn vị tầng A nhãn “Đúng” (xếp theo mã thẻ); (b) the_49. Khung, đoạn gán và 3 điểm "
             "(5%, 50%, 95% tổng chiều dài các mảnh) dựng như thẻ chấm trong src/w3/t4_dinh_vi.py. Không dùng ô nền bản đồ hay ảnh chụp.", bang(T))

# ====================== Hình 2: tọa độ và OSM theo 4 kịch bản ======================
if 2 in CHON:
    d = pd.read_csv(ROOT / "results/w2/p1_ladder_delta.csv", encoding="utf-8-sig")
    d = d[d.lan_chia.isin(["fold_don_vi_s42", "fold_ngau_nhien", "fold_phuong", "fold_thoi_gian"]) & d.cap.isin(["v3−v2", "v4−v3"])]
    KB = {"don_vi": "Đơn vị chưa thấy", "ngau_nhien": "Ngẫu nhiên", "thoi_gian": "Tin tương lai", "phuong": "Phường chưa thấy"}
    CAP = {"v3−v2": ("Tọa độ (v3 − v2)", DAM, ""), "v4−v3": ("OSM (v4 − v3)", NHAT, "///")}
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), gridspec_kw={"width_ratios": [3, 1.15]})
    for ax, kbs in zip(axs, [["don_vi", "ngau_nhien", "thoi_gian"], ["phuong"]]):
        for j, (c, (ten, mau, hat)) in enumerate(CAP.items()):
            s = d[d.cap == c].set_index("kich_ban").loc[kbs]
            x = np.arange(len(kbs)) + (j - 0.5) * 0.36
            ax.bar(x, s.dR2, 0.34, color=mau, hatch=hat, edgecolor="black", lw=0.5, label=ten)
            ax.errorbar(x, s.dR2, yerr=[s.dR2 - s.lo, s.hi - s.dR2], fmt="none", ecolor="black", capsize=3, lw=0.9)
        ax.axhline(0, color="black", lw=0.8)
        ax.set_xticks(range(len(kbs)))
        ax.set_xticklabels([KB[k] + (f"\n({vn(int(d[d.kich_ban == k].n.iloc[0]), 0)} tin)" if k == "thoi_gian" else "") for k in kbs])
        ax.yaxis.set_major_formatter(fmt(3)); ax.grid(axis="y", color="#e0e0e0", lw=0.6); ax.set_axisbelow(True)
    axs[0].set_ylabel("Mức tăng R² của ln(giá/m²)\n(vạch: khoảng tin cậy 95%)")
    axs[0].set_title("(a)", loc="left", fontsize=10); axs[1].set_title("(b)", loc="left", fontsize=10)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.06))
    fig.tight_layout()
    luu(fig, "fig_w3_vi_tri_kich_ban.png")
    T = d.assign(kb=d.kich_ban.map(KB), phep=d.cap.map(lambda c: CAP[c][0]))[["kb", "lan_chia", "phep", "dR2", "lo", "hi", "n"]]
    T.columns = ["Kịch bản", "Lần chia", "Phép", "ΔR²", "KTC 2,5%", "KTC 97,5%", "n tin"]
    T.to_csv(OUT / "hinh_w3_2.csv", index=False, encoding="utf-8-sig")
    MD[2] = ("figures/fig_w3_vi_tri_kich_ban.png", "results/w2/p1_ladder_delta.csv (thang tuần 2)",
             "Đọc nguyên ΔR² và KTC 95% (bootstrap theo nhóm đơn vị, 1.000 lần) của hai bước thang v3 − v2 và v4 − v3; kịch bản đơn vị chưa thấy lấy lần chia s42. "
             "Kịch bản tin tương lai chỉ có 11.545 tin kiểm tra.", bang(T, {"ΔR²": 4, "KTC 2,5%": 4, "KTC 97,5%": 4}))

# ====================== Hình 3: sai số giữa / trong đơn vị ======================
if 3 in CHON:
    # 20/11 (T11b, decision_log điểm 195–200): đổi sang định nghĩa G, G*; cùng bộ lấy mẫu lại với src/w2/g2_do_re.py (nhóm đơn vị, rng.integers seed 42).
    #   G = Σ n_j r̄_j² (không trừ r̄ chung); T = Σ (r_i − r̄_j)²; s² = T/(N − J); G* = G − J s².
    #   Phần giữa = G*/N; phần trong = (T + J s²)/N; tỉ lệ giữa = G*/Σr². Đối chiếu results/w3/t11b_phan_ra.csv bằng assert.
    g_code, g_uni = pd.factorize(B.nhom_don_vi); NG = len(g_uni)
    rng = np.random.default_rng(SEED)
    W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(1000)]).astype(float)
    ref_b = pd.read_csv(ROOT / "results/w3/t11b_phan_ra.csv", encoding="utf-8-sig").set_index("mo_hinh")
    rows = []
    for t in ["v3", "v4", "v6"]:
        r = B.y.values - oof(t)
        dd = pd.DataFrame({"u": B.unit_cv.values, "g": g_code, "r": r})
        s = dd.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), tong_bp=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
        n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.tong_bp.values, s.g.values

        def tinh(c):
            n, J = (c * n_j).sum(), c.sum()
            G = (c * t_j ** 2 / n_j).sum(); Tw = (c * (q_j - t_j ** 2 / n_j)).sum(); S = (c * q_j).sum()
            s2 = Tw / (n - J); Gs = G - J * s2
            return Gs / S, S / n, Gs / n, (Tw + J * s2) / n                 # tỉ lệ giữa, MSE, phần giữa, phần trong (thang MSE)
        hc, mse, giua, trong = tinh(np.ones(len(s)))
        assert np.isclose(giua + trong, mse, rtol=1e-12), t
        bs = np.array([tinh(w[g_j]) for w in W])
        lo_hc, hi_hc = np.percentile(bs[:, 0], [2.5, 97.5])
        lo_g, hi_g = np.percentile(bs[:, 2], [2.5, 97.5])
        rb = ref_b.loc[t]
        assert np.isclose(hc * 100, rb.Gs_S_pct) and np.isclose(lo_hc * 100, rb.Gs_S_lo) and np.isclose(hi_hc * 100, rb.Gs_S_hi), t
        rows.append(dict(mo_hinh=t, mse=mse, giua=giua, giua_lo=lo_g, giua_hi=hi_g, trong=trong, ti_le=hc, ti_le_lo=lo_hc, ti_le_hi=hi_hc))
    T = pd.DataFrame(rows)
    # vẽ lại 19/11 (T11, decision_log điểm 193): trục trái 1 − R² = MSE / phương sai; trục phải MSE (cùng thang). Số liệu không đổi.
    VAR = B.y.values.var()                                         # chia N, mẫu số của R² (eval_lib.metrics)
    for t, p in zip(T.mo_hinh, [oof(t) for t in T.mo_hinh]):
        r2 = 1 - ((B.y.values - p) ** 2).sum() / ((B.y.values - B.y.values.mean()) ** 2).sum()
        assert np.isclose(T.loc[T.mo_hinh == t, "mse"].iloc[0] / VAR, 1 - r2, rtol=1e-12)
    T["phuong_sai_y"] = VAR
    for c in ["mse", "giua", "giua_lo", "giua_hi", "trong"]:
        T[c + "_tren_ps"] = T[c] / VAR                             # phần của phương sai ln(giá/m²)
    for t in T.mo_hinh:                                            # khớp G*/(N·V) và KTC của T11b
        rb, rt = ref_b.loc[t], T.set_index("mo_hinh").loc[t]
        assert np.isclose(rt.giua_tren_ps, rb.Gs_NV) and np.isclose(rt.giua_lo_tren_ps, rb.Gs_NV_lo) and np.isclose(rt.giua_hi_tren_ps, rb.Gs_NV_hi), t
    fig, ax = plt.subplots(figsize=(6.6, 4.8))
    x = np.arange(3)
    ax.bar(x, T.giua_tren_ps, 0.55, color=DAM, edgecolor="black", lw=0.5, label="Giữa các đơn vị (đường × phường)")
    ax.bar(x, T.trong_tren_ps, 0.55, bottom=T.giua_tren_ps, color=NHAT, hatch="///", edgecolor="black", lw=0.5, label="Trong đơn vị")
    e = [T.giua_tren_ps - T.giua_lo_tren_ps, T.giua_hi_tren_ps - T.giua_tren_ps]
    ax.errorbar(x, T.giua_tren_ps, yerr=e, fmt="none", ecolor="white", capsize=4, lw=2.4)
    ax.errorbar(x, T.giua_tren_ps, yerr=e, fmt="none", ecolor="black", capsize=3, lw=1.0)
    for xi, r in zip(x, T.itertuples()):                           # nhãn %: tỉ lệ phần giữa trong cột (đã hiệu chỉnh)
        ax.text(xi, r.giua_lo_tren_ps / 2, f"{vn(r.ti_le * 100, 1)}%", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(["v3", "v4", "v6"])
    ax.set_ylabel("Phần phương sai của ln(giá/m²) chưa giải thích (1 − R²)")
    ax.yaxis.set_major_formatter(fmt(2)); ax.grid(axis="y", color="#e0e0e0", lw=0.6); ax.set_axisbelow(True)
    ax.set_ylim(0, T.mse_tren_ps.max() * 1.3)
    sec = ax.secondary_yaxis("right", functions=(lambda v: v * VAR, lambda v: v / VAR))
    sec.spines["right"].set_visible(True)
    sec.set_ylabel("MSE tương ứng (thang log)"); sec.yaxis.set_major_formatter(fmt(3))
    ax.legend(loc="upper center", frameon=False, ncol=2, bbox_to_anchor=(0.5, 1.0))
    luu(fig, "fig_w3_tran_don_vi.png")
    T.to_csv(OUT / "hinh_w3_3.csv", index=False, encoding="utf-8-sig")
    T2 = T[["mo_hinh", "mse_tren_ps", "giua_tren_ps", "giua_lo_tren_ps", "giua_hi_tren_ps", "mse", "giua", "trong", "ti_le", "ti_le_lo", "ti_le_hi"]].rename(
        columns={"mo_hinh": "Mô hình", "mse_tren_ps": "1 − R²", "giua_tren_ps": "Phần giữa (1 − R²)", "giua_lo_tren_ps": "KTC 2,5%", "giua_hi_tren_ps": "KTC 97,5%",
                 "mse": "MSE", "giua": "Phần giữa (MSE)", "trong": "Phần trong (MSE)", "ti_le": "Tỉ lệ giữa", "ti_le_lo": "Tỉ lệ KTC 2,5%", "ti_le_hi": "Tỉ lệ KTC 97,5%"})
    MD[3] = ("figures/fig_w3_tran_don_vi.png (vẽ lại 20/11, T11b: định nghĩa G, G*)", "OOF s42 của v3, v4, v6 (results/w2/oof_p1/); định nghĩa ở decision_log điểm 195–200; đối chiếu results/w3/t11b_phan_ra.csv",
             "Sai số r = ln giá rao − ln giá đoán, mọi tin phần CV; r̄_j = trung bình r trong đơn vị j. G = Σ n_j·r̄_j² (không trừ r̄ chung); "
             "T = Σ (r_i − r̄_j)²; s² = T/(N − J); G* = G − J·s². Phần giữa = G*/N; phần trong = (T + J·s²)/N; tỉ lệ giữa = G*/Σr². "
             f"Trục trái = MSE / phương sai của ln(giá/m²) (chia N, {vn(VAR, 4)}) = 1 − R² (kiểm bằng assert); trục phải = MSE, cùng một thang. Nhãn % = tỉ lệ giữa. "
             "KTC: bootstrap 1.000 lần theo nhóm đơn vị, cùng bộ lấy mẫu lại với g2_do_re.py; khớp t11b_phan_ra.csv (assert); "
             "KTC trên trục trái = KTC của phần giữa (MSE) chia cho phương sai toàn mẫu.",
             bang(T2, {c: 4 for c in T2.columns if c != "Mô hình"}))

# ====================== Hình 4: các biến thể ảnh theo ba nhóm ======================
if 4 in CHON:
    t1 = pd.read_csv(OUT / "t1_anh.csv", encoding="utf-8-sig").set_index("phep")
    t2 = pd.read_csv(OUT / "t2_dinov3.csv", encoding="utf-8-sig").set_index("phep")
    t9 = pd.read_csv(OUT / "t9_anh06.csv", encoding="utf-8-sig").set_index("phep")
    NHOM = [("Học sâu, nền v4", DAM, "", [("M1", t1, "M1", "ResNet50, Sentinel-2"), ("D1", t2, "D1", "DINOv3, Sentinel-2"),
                                          ("E1", t9, "E1", "DINOv3, ảnh 0,6 m"), ("D2", t2, "D2", "D1 so với M1"), ("E2", t9, "E2", "E1 so với D1")]),
            ("Công thức, nền v4", XAM, "...", [("M2", t1, "M2", "19 chỉ số phổ"), ("M3", t1, "M3", "4 cột địa hình")]),
            ("Cả 55 cột, theo nền", NHAT, "///", [("v5 − v4", t1, "v5 − v4 (tuần 2)", "trên v4, tuần 2"), ("M4", t1, "M4", "trên v3"),
                                                   ("M6", t1, "M6", "trên v2")])]
    # hai ô, trục dọc riêng: (a) 7 phép trên nền v4 (Học sâu | Công thức); (b) cả 55 cột theo nền
    fig, axs = plt.subplots(1, 2, figsize=(17, 5.4), gridspec_kw={"width_ratios": [7, 3], "wspace": 0.16})
    rows = []
    for ax, nhoms, chu in [(axs[0], NHOM[:2], "(a)"), (axs[1], NHOM[2:], "(b)")]:
        x, ranh, nhan = 0, [], []
        for ten, mau, hat, ds in nhoms:
            x0 = x
            for ma, t, k, mo in ds:
                d, lo, hi = t.loc[k, "dR2"], t.loc[k, "lo"], t.loc[k, "hi"]
                ax.bar(x, d, 0.6, color=mau, hatch=hat, edgecolor="black", lw=0.5)
                ax.errorbar(x, d, yerr=[[d - lo], [hi - d]], fmt="none", ecolor="black", capsize=4, lw=1)
                rows.append({"Ô": chu, "Nhóm": ten, "Mã": ma, "Mô tả": mo,
                             "Nguồn": {id(t1): "t1_anh.csv", id(t2): "t2_dinov3.csv", id(t9): "t9_anh06.csv"}[id(t)],
                             "ΔR²": d, "KTC 2,5%": lo, "KTC 97,5%": hi})
                nhan.append(f"{ma}\n{mo}")
                x += 1
            ax.text((x0 + x - 1) / 2, 1.02, ten, transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=9.5, fontweight="bold")
            ranh.append(x - 0.5)
        for r in ranh[:-1]:
            ax.axvline(r, color="#555555", lw=0.8, ls=(0, (4, 3)))
        ax.axhline(0, color="black", lw=0.8)
        ax.set_xticks(range(x)); ax.set_xticklabels(nhan, fontsize=8)
        ax.set_xlim(-0.6, x - 0.4)
        ax.yaxis.set_major_formatter(fmt(3)); ax.grid(axis="y", color="#e0e0e0", lw=0.6); ax.set_axisbelow(True)
        ax.text(0, 1.02, chu, transform=ax.transAxes, ha="left", va="bottom", fontsize=10)
    axs[0].set_ylabel("Mức thay đổi R² của ln(giá/m²)\n(vạch: khoảng tin cậy 95%)")
    luu(fig, "fig_w3_anh_tong_v2.png")
    T = pd.DataFrame(rows); T.to_csv(OUT / "hinh_w3_4.csv", index=False, encoding="utf-8-sig")
    MD[4] = ("figures/fig_w3_anh_tong_v2.png", "results/w3/t1_anh.csv, t2_dinov3.csv, t9_anh06.csv",
             "Đọc nguyên ΔR² và KTC 95% (bootstrap theo nhóm đơn vị, 1.000 lần, một bộ lấy mẫu lại chung T1/T2/T9). Cùng số với fig_w3_anh_tong.png, chỉ sắp lại theo nhóm, "
             "hai ô có trục dọc riêng: (a) 7 phép trên nền v4; (b) cả 55 cột theo nền.",
             bang(T, {"ΔR²": 4, "KTC 2,5%": 4, "KTC 97,5%": 4}))

# ====================== Hình 5 và 6: vector ảnh (chỉ Sentinel-2 hiện ảnh; ảnh 0,6 m chỉ dùng vector) ======================
if 5 in CHON or 6 in CHON:
    from sklearn.decomposition import PCA
    from features import SAT_IDX
    pts = gpd.read_file(ROOT / "data/interim/unit_points_p1.gpkg").to_crs(32649)
    assert len(pts) == 6357
    units = gpd.read_file(ROOT / "data/interim/units_geom_p1.gpkg"); um = units.set_index("unit_id")
    xy = pd.DataFrame({"unit_id": pts.unit_id, "x": pts.geometry.x, "y": pts.geometry.y}).groupby("unit_id").mean()
    cvu = xy.index[xy.index.isin(ncv.index)]
    TIF = "data/external/sentinel2/s2_median_2025.tif"
    md5f = lambda f: hashlib.md5((ROOT / f).read_bytes()).hexdigest()
    base = md5f(TIF) + "|ssl4eo|224|"
    z = np.load(ROOT / "cache/w2/emb_ssl4eo_224_p1.npz", allow_pickle=False); cache = dict(zip(z["keys"], z["emb"]))
    EMB = {"resnet": np.stack([cache[hashlib.md5((base + f"{q.x:.6f},{q.y:.6f}").encode()).hexdigest()] for q in pts.geometry]),
           "dv3": np.load(ROOT / "cache/w3/emb_dinov3_224.npy"), "a06": np.load(ROOT / "cache/w3/t9_emb_diem.npy")}
    for E in EMB.values():
        assert E.shape[0] == 6357 and np.isfinite(E).all()

if 5 in CHON:
    PHO = SAT_IDX[:19]
    I = pd.read_parquet(ROOT / "data/interim/sat/point_indices_p1.parquet").groupby("unit_id")[PHO].mean().loc[cvu]
    TEN = {"ndvi": "NDVI", "ndbi": "NDBI", "mndwi": "MNDWI", "do_sang": "Độ sáng", "ti_le_xay_dung": "Tỉ lệ xây dựng", "ti_le_nuoc": "Tỉ lệ nước"}
    CO = {"150m": "300 m", "500m": "1 km", "1500m": "3 km"}
    ngan = lambda c: "Độ lệch NDVI 1 km" if c == "s2_ndvi_dolech_500m" else f"{TEN[c[3:].rsplit('_', 1)[0]]} {CO[c[3:].rsplit('_', 1)[1]]}"
    PAN = [("resnet", "(a) ResNet50, Sentinel-2"), ("dv3", "(b) DINOv3, Sentinel-2"), ("a06", "(c) DINOv3, ảnh 0,6 m")]
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.4), sharey=True)
    rows = []
    for ax, (k, ten) in zip(axs, PAN):
        pca = PCA(32, random_state=SEED, whiten=True).fit(EMB[k])          # như src/w2/p1_sat_features.py, src/w3/t2_dinov3.py, src/w3/t9_anh06.py
        Z = pd.DataFrame(pca.transform(EMB[k])[:, :8], columns=[f"tp{i + 1}" for i in range(8)]).groupby(pts.unit_id.values).mean().loc[cvu]
        R = pd.concat([Z, I], axis=1).rank().corr().loc[Z.columns, PHO]
        im = ax.imshow(R.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
        ax.set_xticks(range(19)); ax.set_xticklabels([ngan(c) for c in PHO], rotation=70, ha="right", fontsize=7.5)
        ax.set_yticks(range(8)); ax.set_yticklabels([f"Thành phần {i + 1}" for i in range(8)], fontsize=8)
        ax.set_title(ten, loc="left", fontsize=10)
        for s in ax.spines.values():
            s.set_visible(False)
        for i in range(8):
            for j, c in enumerate(PHO):
                rows.append(dict(bo_ma_hoa=k, thanh_phan=i + 1, chi_so=c, ten_chi_so=ngan(c), spearman=R.values[i, j]))
    cb = fig.colorbar(im, ax=axs, shrink=0.75, pad=0.015)
    cb.set_label("Hệ số tương quan hạng Spearman"); cb.ax.yaxis.set_major_formatter(fmt(1))
    luu(fig, "fig_w3_anh_tuong_quan.png")
    T = pd.DataFrame(rows); T.to_csv(OUT / "hinh_w3_5.csv", index=False, encoding="utf-8-sig")
    t1r = T[T.thanh_phan == 1].pivot(index="ten_chi_so", columns="bo_ma_hoa", values="spearman").loc[[ngan(c) for c in PHO], ["resnet", "dv3", "a06"]].reset_index()
    t1r.columns = ["Chỉ số phổ", "(a) ResNet50 S-2", "(b) DINOv3 S-2", "(c) DINOv3 0,6 m"]
    MD[5] = ("figures/fig_w3_anh_tuong_quan.png", "cache/w2/emb_ssl4eo_224_p1.npz, cache/w3/emb_dinov3_224.npy, cache/w3/t9_emb_diem.npy (vector, không phải ô ảnh); "
             "data/interim/sat/point_indices_p1.parquet",
             f"PCA 32 chiều (whiten, seed 42) khớp trên 6.357 điểm lấy mẫu như khi dựng đặc trưng; điểm số PCA và chỉ số phổ lấy trung bình theo đơn vị; "
             f"tương quan hạng Spearman trên {vn(len(cvu), 0)} đơn vị phần CV có điểm lấy mẫu. Dấu của thành phần PCA là tùy ý. "
             "Bảng dưới chỉ ghi thành phần 1; đủ 3 × 8 × 19 hệ số ở results/w3/hinh_w3_5.csv.",
             bang(t1r, {c: 2 for c in t1r.columns[1:]}))

if 6 in CHON:
    import rasterio
    with rasterio.open(ROOT / TIF) as src:
        tf = src.transform; S = src.read([3, 2, 1]).astype(np.float32)
    rr, cc = rasterio.transform.rowcol(tf, pts.geometry.x.values, pts.geometry.y.values); rr, cc = np.array(rr), np.array(cc)
    vr = S[:, S[0] > 0]
    LO = np.percentile(vr, 1, axis=1)[:, None, None]; HI = np.percentile(vr, 99, axis=1)[:, None, None]; del vr
    h = 112; PAD = np.pad(S, ((0, 0), (h, h), (h, h)))
    chip = lambda i: PAD[:, rr[i]:rr[i] + 2 * h, cc[i]:cc[i] + 2 * h]
    wards = gpd.read_file(ROOT / "data/interim/wards_danang_47.gpkg").set_index("ten_moi_2025")
    du = pd.DataFrame({"n_cv": ncv.reindex(cvu).values, "quan": um.loc[cvu, "ward"].map(wards.quan).values}, index=cvu)
    du = du[du.n_cv >= 10].sort_index()
    rng = np.random.default_rng(SEED)                                    # cùng cách chọn với src/w3/t2_dinov3.py
    chon_q = sorted(rng.choice(sorted(du.quan.unique()), 6, replace=False))
    goc = [du[du.quan == q].index[rng.integers((du.quan == q).sum())] for q in chon_q]
    XYc = xy.loc[cvu].values
    ten = lambda u: f"{um.loc[u, 'street_name']}, {um.loc[u, 'ward']}"
    diem_dau = pd.Series(np.arange(len(pts))).groupby(pts.unit_id.values).first()
    rows = []
    # tách 19/11 (T11, decision_log điểm 193): mỗi bộ mã hóa một file, 6 hàng × 6 ô; cách chọn đơn vị và láng giềng không đổi
    for nhan, k, ten_file in [("DINOv3", "dv3", "fig_w3_t2_lang_gieng_dinov3.png"), ("ResNet50 (SSL4EO)", "resnet", "fig_w3_t2_lang_gieng_resnet.png")]:
        fig, axs = plt.subplots(6, 6, figsize=(12, 12.6))
        v = pd.DataFrame(EMB[k]).groupby(pts.unit_id.values).mean().loc[cvu].values
        V = v / np.linalg.norm(v, axis=1, keepdims=True)
        for r, u in enumerate(goc):
            i = list(cvu).index(u); cos = V @ V[i]
            nb = np.argsort(-np.where(np.hypot(*(XYc - XYc[i]).T) > 2240, cos, -np.inf))[:5]
            for j, (uu, tt) in enumerate([(u, f"Gốc:\n{ten(u)}")] + [(cvu[q], f"{ten(cvu[q])}\ncosin {vn(cos[q], 3)}") for q in nb]):
                a = axs[r, j]
                a.imshow(np.clip((chip(diem_dau[uu]) - LO) / (HI - LO), 0, 1).transpose(1, 2, 0))
                a.set_xticks([]); a.set_yticks([]); a.set_title(tt, fontsize=6.5, fontweight="bold" if j == 0 else "normal")
                rows.append(dict(bo_ma_hoa=nhan, goc=ten(u), hang=j, don_vi=ten(uu), cosin=1.0 if j == 0 else cos[list(cvu).index(uu)]))
        fig.tight_layout()
        luu(fig, ten_file)
    T = pd.DataFrame(rows); T.to_csv(OUT / "hinh_w3_6.csv", index=False, encoding="utf-8-sig")
    tg = T[T.hang == 0][["bo_ma_hoa", "goc"]].drop_duplicates("goc")[["goc"]].assign(quan=[str(q) for q in chon_q])
    tg.columns = ["Đơn vị gốc", "Quận"]
    MD[6] = ("figures/fig_w3_t2_lang_gieng_dinov3.png, figures/fig_w3_t2_lang_gieng_resnet.png (tách 19/11 từ fig_w3_t2_lang_gieng.png)",
             "data/external/sentinel2/s2_median_2025.tif; vector cache/w3/emb_dinov3_224.npy, cache/w2/emb_ssl4eo_224_p1.npz",
             "Không tiêu đề trong ảnh; cách chọn 6 đơn vị gốc (seed 42, mỗi quận một đơn vị ≥ 10 tin phần CV) và 5 láng giềng "
             "(cosin lớn nhất, cách xa hơn 2,24 km) giữ nguyên như src/w3/t2_dinov3.py. Mỗi bộ mã hóa một file (6 hàng × 6 ô); ô đầu mỗi hàng ghi “Gốc”. "
             "Chỉ có ảnh Sentinel-2. Đủ danh sách láng giềng và cosin ở results/w3/hinh_w3_6.csv.", bang(tg))

# ====================== Hình 7: 40 cặp cấu hình LightGBM / XGBoost ======================
if 7 in CHON:
    t = pd.read_csv(OUT / "t3_tim.csv", encoding="utf-8-sig")
    assert len(t) == 40
    fig, ax = plt.subplots(figsize=(5.6, 5.6))
    lo_, hi_ = min(t.R2.min(), t.R2_lightgbm.min()), max(t.R2.max(), t.R2_lightgbm.max())
    pad = (hi_ - lo_) * 0.06; lo_, hi_ = lo_ - pad, hi_ + pad
    ax.plot([lo_, hi_], [lo_, hi_], color="black", lw=0.8, ls=(0, (5, 3)), label="y = x")
    m = t.cau_hinh == "w3_t3_thu_24"
    ax.scatter(t.R2_lightgbm[~m], t.R2[~m], s=26, facecolor="white", edgecolor="#333333", lw=0.9, label="Cặp cấu hình (39)")
    ax.scatter(t.R2_lightgbm[m], t.R2[m], s=70, color="black", zorder=3, label="v6_thu_24 / w3_t3_thu_24")
    ax.set_xlim(lo_, hi_); ax.set_ylim(lo_, hi_); ax.set_aspect("equal")
    ax.set_xlabel("R² LightGBM (cấu hình v6_thu_xx), lần chia s42"); ax.set_ylabel("R² XGBoost (cấu hình w3_t3_thu_xx), lần chia s42")
    from matplotlib.ticker import MultipleLocator
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(MultipleLocator(0.005)); axis.set_major_formatter(fmt(3))
    ax.grid(color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    luu(fig, "fig_w3_t3_cap.png")
    T = t[["cau_hinh", "song_sinh", "R2_lightgbm", "R2", "hieu_R2"]].sort_values("cau_hinh")
    T.to_csv(OUT / "hinh_w3_7.csv", index=False, encoding="utf-8-sig")
    tom = pd.DataFrame([{"Số cặp": len(t), "XGBoost hơn": int((t.hieu_R2 > 0).sum()), "Trung vị hiệu (XGB − LGBM)": t.hieu_R2.median(),
                         "Cặp tô đậm: R² LGBM": t.R2_lightgbm[m].iloc[0], "Cặp tô đậm: R² XGB": t.R2[m].iloc[0]}])
    MD[7] = ("figures/fig_w3_t3_cap.png", "results/w3/t3_tim.csv (cột R2 = XGBoost, R2_lightgbm = cấu hình song sinh của results/w2/p1_v6_tim.csv)",
             "Mỗi điểm là một cặp cấu hình cùng tham số; R² trên phần CV, lần chia s42. Đủ 40 cặp ở results/w3/hinh_w3_7.csv.",
             bang(tom, {"Trung vị hiệu (XGB − LGBM)": 4, "Cặp tô đậm: R² LGBM": 4, "Cặp tô đậm: R² XGB": 4}))

# ====================== Hình 8, 9: v6 trên thang giá gốc ======================
if 8 in CHON or 9 in CHON:
    gia = np.exp(B.y.values)                      # giá/m² rao, triệu đồng/m²
    du = np.exp(oof("v6"))                        # không hiệu chỉnh độ lệch (như T10)
    TICK = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]

if 8 in CHON:
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    hb = ax.hexbin(gia, du, xscale="log", yscale="log", gridsize=70, bins="log", mincnt=1, cmap="viridis", lw=0.1)
    a, c = min(gia.min(), du.min()), max(gia.max(), du.max())
    ax.plot([a, c], [a, c], color="black", lw=0.9, ls=(0, (5, 3)), label="y = x")
    ax.set_xlim(a / 1.1, c * 1.1); ax.set_ylim(a / 1.1, c * 1.1); ax.set_aspect("equal")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(FixedLocator([v for v in TICK if a / 1.1 <= v <= c * 1.1])); axis.set_minor_locator(NullLocator())
        axis.set_major_formatter(fmt(0))
    ax.set_xlabel("Giá/m² rao (triệu đồng/m², thang log)"); ax.set_ylabel("Giá/m² dự đoán của v6 (triệu đồng/m², thang log)")
    cb = fig.colorbar(hb, ax=ax, shrink=0.85); cb.set_label("Số tin trong ô (thang log)")
    cb.ax.yaxis.set_major_formatter(fmt(0))
    ax.legend(loc="upper left", frameon=False)
    luu(fig, "fig_w3_v6_du_doan.png")
    T = pd.DataFrame([{"n tin": len(gia), "Giá rao nhỏ nhất": gia.min(), "Giá rao lớn nhất": gia.max(), "Dự đoán nhỏ nhất": du.min(),
                       "Dự đoán lớn nhất": du.max(), "Tỉ lệ dự đoán > rao (%)": (du > gia).mean() * 100}])
    T.to_csv(OUT / "hinh_w3_8.csv", index=False, encoding="utf-8-sig")
    MD[8] = ("figures/fig_w3_v6_du_doan.png", "OOF v6 s42 (results/w2/oof_p1/v6__fold_don_vi_s42.parquet); giá rao = exp(y) của load_p1",
             "Giá/m² dự đoán = exp(OOF), không hiệu chỉnh độ lệch (như T10). Hexbin 70 ô trên hai trục log; màu = số tin mỗi ô (thang log).",
             bang(T, {"Giá rao nhỏ nhất": 2, "Giá rao lớn nhất": 1, "Dự đoán nhỏ nhất": 2, "Dự đoán lớn nhất": 1, "Tỉ lệ dự đoán > rao (%)": 1}))

if 9 in CHON:
    def wmedian(v, w):        # chép từ src/w3/t10_thang_goc.py
        o = np.argsort(v); v = v[o]; w = w[:, o]
        c = np.cumsum(w, axis=1); half = c[:, -1:] / 2
        return v[np.argmax(c >= half, axis=1)]
    cl_all = pd.factorize(cluster_p1(B, "don_vi"))[0]; Kc = cl_all.max() + 1
    Wm = np.random.default_rng(SEED).multinomial(Kc, np.ones(Kc) / Kc, size=1000).astype(float)   # cùng bộ lấy mẫu lại với T10
    ape = np.abs(du / gia - 1) * 100; lech = (du / gia - 1) * 100

    def theo_nhom(moc):
        nhom = pd.qcut(moc, 10, labels=False); rows = []
        for g in range(10):
            mk = nhom == g; w = Wm[:, cl_all[mk]]
            bs_a = np.concatenate([wmedian(ape[mk], w[s:s + 100]) for s in range(0, 1000, 100)])
            bs_l = np.concatenate([wmedian(lech[mk], w[s:s + 100]) for s in range(0, 1000, 100)])
            rows.append(dict(nhom=g + 1, n=int(mk.sum()), gia_min=moc[mk].min(), gia_max=moc[mk].max(),
                             MdAPE=np.median(ape[mk]), MdAPE_lo=np.percentile(bs_a, 2.5), MdAPE_hi=np.percentile(bs_a, 97.5),
                             lech_tv=np.median(lech[mk]), lech_lo=np.percentile(bs_l, 2.5), lech_hi=np.percentile(bs_l, 97.5)))
        return pd.DataFrame(rows)
    T, Td = theo_nhom(gia), theo_nhom(du)                         # (a) theo giá rao (như cũ); (b) theo giá dự đoán (T11, results_summary AB10)
    t11 = pd.read_csv(OUT / "t11_theo_gia_du_doan.csv", encoding="utf-8-sig").query("theo == 'du_doan'").reset_index(drop=True)
    CS = ["MdAPE", "MdAPE_lo", "MdAPE_hi", "lech_tv", "lech_lo", "lech_hi"]
    assert np.allclose(Td[CS].values, t11[CS].values), "nhóm giá dự đoán không khớp T11"
    nh = lambda v: vn(v, 1) if v < 100 else vn(v, 0)
    # vẽ lại 19/11: hai ô cạnh nhau, cùng trục dọc; cột = MdAPE, điểm = MdPE, vạch = KTC 95%
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.9), sharey=True)
    x = np.arange(10)
    for a, D, ten, nhan_x in [(axs[0], T, "(a) Theo giá/m² rao", "Khoảng giá/m² rao của nhóm (triệu đồng/m²)"),
                              (axs[1], Td, "(b) Theo giá/m² dự đoán", "Khoảng giá/m² dự đoán của nhóm (triệu đồng/m²)")]:
        a.axhline(0, color="black", lw=0.8)
        a.bar(x - 0.12, D.MdAPE, 0.45, color=NHAT, edgecolor="black", lw=0.5, label="MdAPE")
        a.errorbar(x - 0.12, D.MdAPE, yerr=[D.MdAPE - D.MdAPE_lo, D.MdAPE_hi - D.MdAPE], fmt="none", ecolor="black", capsize=2.5, lw=0.9)
        a.errorbar(x + 0.24, D.lech_tv, yerr=[D.lech_tv - D.lech_lo, D.lech_hi - D.lech_tv], fmt="o", color="black", mfc="black", ms=5,
                   capsize=2.5, lw=0.9, label="MdPE (sai số % có dấu trung vị)")
        a.set_xticks(x); a.set_xticklabels([f"{nh(r.gia_min)}–{nh(r.gia_max)}" for r in D.itertuples()], rotation=40, ha="right", fontsize=8)
        a.set_xlabel(nhan_x); a.set_title(ten, loc="left", fontsize=10)
        a.grid(axis="y", color="#e0e0e0", lw=0.6); a.set_axisbelow(True); a.yaxis.set_major_formatter(fmt(0))
    axs[0].set_ylabel("Phần trăm (%)\n(vạch: KTC 95%)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.04))
    fig.tight_layout()
    luu(fig, "fig_w3_v6_sai_so_theo_gia.png")
    T.to_csv(OUT / "hinh_w3_9.csv", index=False, encoding="utf-8-sig")
    Td.to_csv(OUT / "hinh_w3_9_du_doan.csv", index=False, encoding="utf-8-sig")
    DOI = {"nhom": "Nhóm", "n": "n tin", "gia_min": "Giá thấp nhất", "gia_max": "Giá cao nhất", "MdAPE": "MdAPE (%)", "MdAPE_lo": "KTC 2,5%",
           "MdAPE_hi": "KTC 97,5%", "lech_tv": "MdPE (%)", "lech_lo": "MdPE KTC 2,5%", "lech_hi": "MdPE KTC 97,5%"}
    SO = {"Giá thấp nhất": 1, "Giá cao nhất": 1, "MdAPE (%)": 1, "KTC 2,5%": 1, "KTC 97,5%": 1, "MdPE (%)": 1, "MdPE KTC 2,5%": 1, "MdPE KTC 97,5%": 1}
    MD[9] = ("figures/fig_w3_v6_sai_so_theo_gia.png (vẽ lại 19/11: hai ô)", "OOF v6 s42; giá rao = exp(y); giá dự đoán = exp(OOF)",
             "Hai ô cùng trục dọc: (a) 10 nhóm theo thập phân vị giá/m² rao; (b) 10 nhóm theo thập phân vị giá/m² dự đoán (khớp results/w3/t11_theo_gia_du_doan.csv, đã kiểm bằng assert). "
             "Cột = MdAPE = trung vị |dự đoán/rao − 1| × 100; điểm = MdPE = trung vị (dự đoán − rao)/rao × 100; dự đoán không hiệu chỉnh độ lệch. "
             "KTC: bootstrap 1.000 lần theo nhóm đơn vị, cùng bộ lấy mẫu lại với T10 (trung vị có trọng số). Số của (b) ở results/w3/hinh_w3_9_du_doan.csv.",
             "(a) Theo giá rao\n\n" + bang(T.rename(columns=DOI), SO) + "\n\n(b) Theo giá dự đoán\n\n" + bang(Td.rename(columns=DOI), SO))

# ====================== results/w3/hinh_tuan3.md ======================
if set(CHON) == set(range(1, 10)):
    TEN = {1: "Hai thẻ chấm tay T4", 2: "Tọa độ và OSM theo bốn kịch bản", 3: "Sai số còn lại: giữa và trong đơn vị", 4: "Các biến thể ảnh theo ba nhóm",
           5: "Tương quan thành phần PCA với chỉ số phổ", 6: "Láng giềng theo vector ảnh (vẽ lại)", 7: "40 cặp cấu hình LightGBM / XGBoost",
           8: "v6: giá dự đoán theo giá rao", 9: "v6: sai số theo nhóm giá"}
    s = (f"# Hình báo cáo tuần 3\n\nTạo bởi `src/w3/hinh_tuan3.py` (commit gốc {git_commit()}), {time.strftime('%d/%m/%Y')}. Không học lại mô hình nào; chỉ phần CV "
         "(43.187 tin), lần chia s42. Không hình nào chứa ô của bộ ảnh 0,6 m. Số đã vẽ của từng hình: `results/w3/hinh_w3_<số>.csv`.\n")
    for k in range(1, 10):
        f, nguon, cach, tb = MD[k]
        s += f"\n## Hình {k}. {TEN[k]}\n\n- File: `{f}`\n- Nguồn: {nguon}\n- Cách tính: {cach}\n\n{tb}\n"
    (ROOT / "results/w3/hinh_tuan3.md").write_text(s, encoding="utf-8")
    print("Đã lưu results/w3/hinh_tuan3.md")

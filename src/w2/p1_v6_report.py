# Giai đoạn 4/4: báo cáo tinh chỉnh v6 (B), phân tích lỗi của bậc cuối (C1–C5). Không chạy mô hình: chỉ đọc OOF (read_oof, kiểm md5),
# results/w2/p1_v6_chon.json, results/w2/p1_importance.csv. Chỉ phần CV (OOF không có tin nào của tập kiểm tra cuối).
# Chạy: python src/w2/p1_v6_report.py → results/w2/p1_v6_*.csv, results/w2/p1_loi_*.csv, results/w2/audit/p1_loi_lon_doc.txt,
#        figures/fig_p1_{tune,error_map,importance}.png, results/w2/log_p1_v6_report.txt
# Bảng phân loại nguyên nhân (C2) là nhãn LLM đọc tay, ghi ở results/w2/p1_loi_lon_phan_loai.csv; script chỉ tổng hợp nếu file đã có.
import sys, json, textwrap
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.spatial import cKDTree
from eval_lib import load_p1, read_oof, metrics, bootstrap_p1, SEED, ROOT
from features import QUALITY_FLAGS

LOG = open(ROOT / "results/w2/log_p1_v6_report.txt", "w", encoding="utf-8")


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)


INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e6e5e0"
BLUE, ORANGE = "#2a78d6", "#eb6834"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK, "text.color": INK, "axes.titlecolor": INK})
DPI = 220


def vn(x, k=0, sign=False):
    s = f"{x:+,.{k}f}" if sign else f"{x:,.{k}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".").replace("-", "−")


b = load_p1()
d = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet")
assert (d.index.values == b.scope_row.values).all()
y = b.y.values
MAIN = [f"fold_don_vi_s{s}" for s in range(42, 47)]
AUX = {"fold_ngau_nhien": "ngau_nhien", "fold_phuong": "phuong", "fold_thoi_gian": "thoi_gian"}
SCHEME = {**{c: "don_vi" for c in MAIN}, **AUX}
SC_VI = {"don_vi": "Đơn vị chưa thấy", "ngau_nhien": "Ngẫu nhiên", "phuong": "Phường chưa thấy", "thoi_gian": "Tin tương lai"}
col0 = "fold_don_vi_s42"


def P(tag, col=col0):
    t = read_oof(f"results/w2/oof_p1/{tag}__{col}.parquet")
    p = np.full(len(b), np.nan); p[t.scope_row.values] = t.pred.values
    assert np.allclose(y[t.scope_row.values], t.y.values)
    return p


def boot(col, preds, base):
    m = ~np.isnan(preds[base])
    bs = bootstrap_p1(y[m], {k: v[m] for k, v in preds.items()}, b[m], SCHEME[col], base=base).set_index("mô_hình")
    out = {}
    for k, p in preds.items():
        r = metrics(y[m], p[m])
        out[k] = dict(n=int(m.sum()), R2=r["R2"], R2_lo=bs.loc[k, "R2_lo"], R2_hi=bs.loc[k, "R2_hi"], MdAPE_pct=r["MdAPE_pct"],
                      dR2=r["R2"] - metrics(y[m], preds[base][m])["R2"], lo=bs.loc[k, "dR2_lo"], hi=bs.loc[k, "dR2_hi"])
    return out


# ======================= B. tinh chỉnh =======================
ch = json.load(open(ROOT / "results/w2/p1_v6_chon.json", encoding="utf-8"))
FINAL = ch["bac_cuoi"]
T = pd.read_csv(ROOT / "results/w2/p1_v6_tim.csv")
r4 = metrics(y[~np.isnan(P("v4"))], P("v4")[~np.isnan(P("v4"))])["R2"]
say(f"=== B. Tìm 40 cấu hình (s42) ===\nv4 (tham số cũ) R² s42 = {r4:.4f}")
say(T.round(4).to_string(index=False))
say(f"Số cấu hình vượt v4: {int((T.R2 > r4).sum())}/40 | có cờ tòa căn hộ: R² TB {T[T.co_toa_can_ho == 'co'].R2.mean():.4f} (n {int((T.co_toa_can_ho == 'co').sum())}); "
    f"không cờ: {T[T.co_toa_can_ho == 'khong'].R2.mean():.4f} (n {int((T.co_toa_can_ho == 'khong').sum())})")
say(f"Chọn: {ch['cau_hinh']} {ch['tham_so']} cờ {ch['co_toa_can_ho']}")
say(f"Luật 2.2 cho v6 − v4: s42 {ch['dR2_s42']:+.4f} [{ch['lo']:+.4f}; {ch['hi']:+.4f}] (a)={ch['luat_a']} | 5 lần chia {ch['dR2_5_lan']} (b)={ch['luat_b']} "
    f"| TB s43–s46 {ch['dR2_tb_s43_s46']:+.4f} → BẬC CUỐI: {FINAL}")
V6 = []
for col in MAIN + list(AUX):
    o = boot(col, {"v4": P("v4", col), "v6": P("v6", col)}, "v4")
    for k in ["v4", "v6"]:
        V6.append(dict(lan_chia=col, kich_ban=SCHEME[col], bac=k, **o[k]))
V6 = pd.DataFrame(V6)
V6.to_csv(ROOT / "results/w2/p1_v6_ket_qua.csv", index=False, encoding="utf-8-sig")
say("\n=== v4 và v6 theo lần chia/kịch bản (ΔR² = v6 − v4) ===")
for r in V6[V6.bac == "v6"].itertuples():
    r4_ = V6[(V6.bac == "v4") & (V6.lan_chia == r.lan_chia)].iloc[0]
    say(f"{r.lan_chia:18s} v4 {r4_.R2:.4f} [{r4_.R2_lo:.4f}; {r4_.R2_hi:.4f}] MdAPE {r4_.MdAPE_pct:.2f}% | v6 {r.R2:.4f} [{r.R2_lo:.4f}; {r.R2_hi:.4f}] "
        f"MdAPE {r.MdAPE_pct:.2f}% | Δ {r.dR2:+.4f} [{r.lo:+.4f}; {r.hi:+.4f}]")
SEEDS = []
for k in ["v4", "v6"]:
    for s in [42, 43, 44]:
        p = P(k if s == 42 else f"{k}_seed{s}")
        m = ~np.isnan(p)
        SEEDS.append(dict(bac=k, seed=s, R2=metrics(y[m], p[m])["R2"], MdAPE_pct=metrics(y[m], p[m])["MdAPE_pct"]))
SEEDS = pd.DataFrame(SEEDS)
SEEDS.to_csv(ROOT / "results/w2/p1_v6_seed.csv", index=False, encoding="utf-8-sig")
say("\n=== Dao động do seed mô hình (s42) ===\n" + SEEDS.round(4).to_string(index=False))
for k, g in SEEDS.groupby("bac"):
    say(f"{k}: R² {g.R2.min():.4f}–{g.R2.max():.4f} (khoảng {g.R2.max() - g.R2.min():.4f})")

# Hình tinh chỉnh
T2 = T.sort_values("R2").reset_index(drop=True)
T2.to_csv(ROOT / "results/w2/fig_p1_tune.csv", index=False, encoding="utf-8-sig")
fig, ax = plt.subplots(figsize=(10, 5))
for flag, colr, lab in [("co", BLUE, "Có cờ tòa căn hộ"), ("khong", ORANGE, "Không có cờ tòa căn hộ")]:
    g = T2[T2.co_toa_can_ho == flag]
    ax.scatter(g.index, g.R2, s=40, color=colr, label=lab, zorder=3, edgecolor="white", lw=0.8)
ax.axhline(r4, color=MUTED, lw=1, ls="--")
ax.text(0, r4, f"v4, tham số cũ: {vn(r4, 4)}", va="bottom", fontsize=9, color=MUTED)
best = T2.iloc[-1]
ax.annotate(f"chọn: {best.cau_hinh.replace('v6_thu_', 'cấu hình ')}, {vn(best.R2, 4)}", (len(T2) - 1, best.R2), xytext=(-10, 10),
            textcoords="offset points", ha="right", fontsize=9)
ax.set_xlabel("40 cấu hình, xếp theo R² tăng dần"); ax.set_ylabel("R² (đơn vị chưa thấy, lần chia s42)")
ax.yaxis.set_major_formatter(lambda x, _: vn(x, 3)); ax.set_xticks([])
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.legend(frameon=False, fontsize=9, loc="lower right")
ax.set_title("Tìm ngẫu nhiên 40 cấu hình tham số LightGBM cho v6", loc="left", fontsize=12)
fig.tight_layout(); fig.savefig(ROOT / "figures/fig_p1_tune.png", dpi=DPI); plt.close(fig)

# ======================= C1. sai số theo nhóm (bậc cuối, s42) =======================
p = P(FINAL)
m = ~np.isnan(p)
e = p - y                                   # > 0: đoán cao hơn giá thật; < 0: đoán thấp
dup = pd.read_parquet(ROOT / "results/w2/dup_groups_p1.parquet")
n_nhom = b.id.map(dup[dup.giu].set_index("id").n_nhom)
assert n_nhom.notna().all()
loai3 = pd.Series(np.select([b.loai.isin(["Nhà", "Biệt thự/Nhà liền kề"]), b.loai == "Đất"], ["Nhà (gồm biệt thự)", "Đất"], "Shophouse"), index=b.index)
thang = b.thang_idx.map(lambda i: f"{(i + 5) % 12 + 1:02d}/{2025 + (i + 5) // 12}")
KEYS = {"Loại hình": loai3, "Loại hình chi tiết": b.loai.astype(str), "Quận": b.quan,
        "Mức vị trí": b.muc_vi_tri.map({"duong_phuong": "Đường × phường", "phuong": "Chỉ phường"}),
        "Số lần đăng (cỡ nhóm trùng)": pd.cut(n_nhom, [0, 1, 2, 5, 10, 1e9], labels=["1", "2", "3–5", "6–10", "≥ 11"]).astype(str),
        "Tháng đăng": thang}
for fl in QUALITY_FLAGS:
    KEYS[f"Cờ {fl}"] = b[fl].fillna(0).astype(int).map({0: "không", 1: "có"})
E = []
for kname, key in KEYS.items():
    for g in sorted(key[m].unique()):
        mm = m & (key == g).values
        r = metrics(y[mm], p[mm])
        E.append(dict(chieu=kname, nhom=g, n=int(mm.sum()), R2=r["R2"], MdAPE_pct=r["MdAPE_pct"], sai_so_tb_ln=e[mm].mean(),
                      sai_so_tuyet_doi_tb_ln=np.abs(e[mm]).mean()))
E = pd.DataFrame(E)
E.to_csv(ROOT / "results/w2/p1_loi_theo_nhom.csv", index=False, encoding="utf-8-sig")
say(f"\n=== C1. Sai số của {FINAL} theo nhóm (đơn vị chưa thấy s42; sai số = dự đoán − thật, thang ln; R² dùng trung bình riêng của nhóm) ===")
say(E.round(4).to_string(index=False))

# ======================= C2. tin sai nhiều nhất (để đọc) =======================
cand = pd.DataFrame({"scope_row": b.scope_row, "id": b.id, "e": e, "abs_e": np.abs(e), "loai": b.loai.astype(str)})[m]
top = cand.nlargest(30, "abs_e")
shop = cand[cand.loai == "Shophouse"].nlargest(10, "abs_e")
out = [f"C2: 30 tin có |sai số ln| lớn nhất và 10 tin Shophouse sai nhiều nhất. Bậc {FINAL}, đơn vị chưa thấy, lần chia s42, chỉ phần CV.\n"
       "sai số = ln(dự đoán) − ln(thật); > 0 là mô hình đoán CAO hơn giá rao.\n"]
for title, tab in [("30 TIN SAI NHIỀU NHẤT", top), ("10 TIN SHOPHOUSE SAI NHIỀU NHẤT", shop)]:
    out.append(f"\n################ {title} ################")
    for i, r in enumerate(tab.itertuples(), 1):
        row, bb = d.loc[r.scope_row], b.iloc[r.scope_row]
        flags = ",".join(f for f in QUALITY_FLAGS if bb[f] == 1) or "-"
        out.append(f"\n=== {i}. {r.id} | {r.loai} | {bb.quan} | {bb.phuong} | đường {row.street_name} | mức vị trí {bb.muc_vi_tri} | lần đăng {int(n_nhom.iloc[r.scope_row])}\n"
                   f"giá {row.price_vnd / 1e9:.3f} tỷ | DT {row.area} m² | giá/m² thật {np.exp(y[r.scope_row]):.1f} tr, dự đoán {np.exp(p[r.scope_row]):.1f} tr "
                   f"(sai số ln {r.e:+.2f}, gấp {np.exp(r.e):.2f} lần) | mặt tiền {bb.frontage_width} | đường rộng {bb.road_width} | tầng {bb.floor_count} | cờ chất lượng {flags}\n"
                   f"TIÊU ĐỀ: {row['name']}\nMÔ TẢ: " + textwrap.shorten(str(row.description), 700))
open(ROOT / "results/w2/audit/p1_loi_lon_doc.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
pd.concat([top.assign(mau="top30"), shop.assign(mau="shophouse10")]).to_csv(ROOT / "results/w2/p1_loi_lon_danh_sach.csv", index=False, encoding="utf-8-sig")
say(f"\nC2: đã ghi results/w2/audit/p1_loi_lon_doc.txt (30 + 10 tin; trùng giữa hai mẫu: {len(set(top.id) & set(shop.id))})")
pl = ROOT / "results/w2/p1_loi_lon_phan_loai.csv"
if pl.exists():
    L = pd.read_csv(pl)
    assert set(L.id) == set(top.id) | set(shop.id), "bảng phân loại phải phủ đúng các tin đã đọc"
    S = []
    for mau, ids in [("30 tin sai nhiều nhất", set(top.id)), ("10 tin Shophouse sai nhiều nhất", set(shop.id))]:
        g = L[L.id.isin(ids)]
        for k, v in g.nguyen_nhan.value_counts().items():
            S.append(dict(mau=mau, nguyen_nhan=k, so_tin=int(v), doan_cao=int(((g.nguyen_nhan == k) & g.id.map(cand.set_index("id").e).gt(0)).sum())))
    S = pd.DataFrame(S)
    S.to_csv(ROOT / "results/w2/p1_loi_lon_tong_hop.csv", index=False, encoding="utf-8-sig")
    say("C2 tổng hợp nguyên nhân (nhãn LLM đọc tay):\n" + S.to_string(index=False))

# ======================= C3. bản đồ sai số theo đơn vị =======================
u = pd.DataFrame({"unit": b.unit_cv, "x": b.x, "yy": b.y_utm, "e": e, "muc": b.muc_vi_tri, "phuong": b.phuong})[m & (b.muc_vi_tri == "duong_phuong").values]
U = u.groupby("unit").agg(x=("x", "first"), yy=("yy", "first"), e=("e", "mean"), n=("e", "size"), phuong=("phuong", "first"))
U5 = U[U.n >= 5].copy()
# Moran's I với 8 láng giềng gần nhất (trọng số chuẩn hóa theo hàng), kiểm định hoán vị 999 lần
xy = U5[["x", "yy"]].values
_, nb = cKDTree(xy).query(xy, k=9)
nb = nb[:, 1:]
z = U5.e.values - U5.e.values.mean()
moran = lambda zz: float((zz * zz[nb].mean(axis=1)).sum() / (zz ** 2).sum())
I = moran(z)
rng = np.random.default_rng(SEED)
perm = np.array([moran(rng.permutation(z)) for _ in range(999)])
p_moran = (1 + (perm >= I).sum()) / 1000
U5["e_lang_gieng"] = U5.e.values[nb].mean(axis=1)
U5.to_csv(ROOT / "results/w2/fig_p1_error_map.csv", encoding="utf-8-sig")
W = pd.DataFrame({"phuong": b.phuong, "quan": b.quan, "e": e})[m].groupby(["quan", "phuong"]).e.agg(["mean", "size"]).rename(columns={"mean": "sai_so_tb_ln", "size": "n"})
W.sort_values("sai_so_tb_ln").to_csv(ROOT / "results/w2/p1_loi_theo_phuong.csv", encoding="utf-8-sig")
say(f"\n=== C3. Bản đồ sai số: {len(U):,} đơn vị mức đường × phường có tin; vẽ {len(U5):,} đơn vị có ≥ 5 tin ({int(U5.n.sum()):,} tin) ===")
say(f"Moran's I (8 láng giềng) = {I:.3f}, p hoán vị = {p_moran:.3f} (999 lần); I kỳ vọng khi ngẫu nhiên ≈ {-1 / (len(U5) - 1):.4f}")
say(f"Sai số TB theo đơn vị: phân vị 5% {np.percentile(U5.e, 5):+.3f}, 95% {np.percentile(U5.e, 95):+.3f}; |TB| > 0,2: {int((U5.e.abs() > 0.2).sum())} đơn vị")
say("Phường đoán thấp nhiều nhất (TB ln, n):\n" + W.sort_values("sai_so_tb_ln").head(6).round(3).to_string())
say("Phường đoán cao nhiều nhất:\n" + W.sort_values("sai_so_tb_ln").tail(6).round(3).to_string())
wards = gpd.read_file(ROOT / "data/interim/wards_danang_47.gpkg").to_crs(32649)
cmap = LinearSegmentedColormap.from_list("lech", [BLUE, "#e8e7e2", ORANGE])
fig, axes = plt.subplots(1, 2, figsize=(14, 7.6), gridspec_kw={"width_ratios": [1.25, 1]})
for ax, zoom in zip(axes, [False, True]):
    wards.plot(ax=ax, color="#f4f3ef", edgecolor="#b5b4ad", linewidth=0.5)
    sc = ax.scatter(U5.x, U5.yy, c=U5.e.clip(-0.4, 0.4), cmap=cmap, vmin=-0.4, vmax=0.4, s=6 + 2.2 * np.sqrt(U5.n), edgecolor="#6b6a64", lw=0.25, zorder=3)
    ax.set_axis_off()
    if zoom:
        q = U5[["x", "yy"]].quantile([0.05, 0.95])
        cx, cy = U5.x.median(), U5.yy.median()
        ax.set_xlim(cx - 7000, cx + 7000); ax.set_ylim(cy - 8500, cy + 8500)
        ax.set_title("Phóng to khu trung tâm (14 × 17 km)", loc="left", fontsize=10)
    else:
        ax.set_title(f"Toàn thành phố: {vn(len(U5))} đơn vị có ≥ 5 tin (cỡ điểm theo số tin)", loc="left", fontsize=10)
cb = fig.colorbar(sc, ax=axes, orientation="horizontal", fraction=0.04, pad=0.02, aspect=50)
cb.set_label("Sai số trung bình của đơn vị = ln(dự đoán) − ln(thật); xanh: đoán thấp hơn giá rao, cam: đoán cao hơn (cắt ở ±0,4)")
cb.ax.xaxis.set_major_formatter(lambda x, _: vn(x, 1, True) if x else "0")
fig.suptitle(f"Bản đồ sai số theo đơn vị đường × phường, bậc {FINAL}, đơn vị chưa thấy (s42). Moran's I = {vn(I, 3)} (p = {vn(p_moran, 3)})",
             x=0.01, ha="left", fontsize=12)
fig.savefig(ROOT / "figures/fig_p1_error_map.png", dpi=DPI, bbox_inches="tight"); plt.close(fig)

# ======================= C4. độ quan trọng =======================
NAMES = {"ln_area": "ln diện tích", "la_dat": "Là đất", "mt_tren_can_dt": "Mặt tiền / √diện tích", "ln_road": "ln độ rộng đường",
         "floor_count": "Số tầng", "bedroom_count": "Số phòng ngủ", "bathroom_count": "Số phòng tắm", "loai": "Loại hình", "huong": "Hướng nhà",
         "thang_idx": "Tháng đăng", "x": "Tọa độ đơn vị (đông – tây)", "y_utm": "Tọa độ đơn vị (bắc – nam)",
         "te_quan": "Mức giá quận (tính trong fold)", "te_phuong": "Mức giá phường (tính trong fold)", "te_unit": "Mức giá đơn vị (tính trong fold)",
         "n_unit_train": "Số tin của đơn vị trong tập học", "co_kiet": "Cờ: kiệt, hẻm", "co_mat_tien": "Cờ: nhà mặt tiền", "co_lo_goc": "Cờ: lô góc",
         "co_2_mat_tien": "Cờ: hai mặt tiền", "co_cap4": "Cờ: nhà cấp 4", "co_so": "Cờ: có sổ", "co_oto": "Cờ: ô tô vào được", "co_kinh_doanh": "Cờ: kinh doanh được",
         "co_gan_bien": "Cờ: gần biển", "co_noi_that": "Cờ: có nội thất", "co_dang_thue": "Cờ: đang cho thuê", "co_khu_do_thi": "Cờ: khu đô thị",
         "co_can_gap": "Cờ: cần bán gấp", "co_toa_can_ho": "Cờ: tòa căn hộ", "cap_duong": "Cấp đường (OSM)", "chieu_dai_don_vi_m": "Chiều dài đoạn đường (OSM)",
         "so_diem": "Số điểm lấy mẫu của đơn vị", "dt_phuong_km2": "Diện tích phường", "mat_do_dan_so": "Mật độ dân số phường",
         "dac_trung_muc_phuong": "Tin chỉ có vị trí mức phường", "dt_cong_trinh_tv_500m": "Diện tích công trình trung vị trong 500 m"}
PLACE = {"truong": "trường học", "benh_vien": "bệnh viện", "cho": "chợ", "bien": "biển", "song": "sông", "mat_nuoc": "mặt nước", "bai_tam": "bãi tắm",
         "san_bay": "sân bay", "trung_tam": "trung tâm", "giao_duc": "giáo dục", "y_te": "y tế", "cho_sieu_thi": "chợ, siêu thị", "an_uong": "ăn uống",
         "tai_chinh": "tài chính", "du_lich": "du lịch", "giai_tri": "giải trí", "ton_giao": "tôn giáo", "cua_hang": "cửa hàng", "poi": "điểm quan tâm",
         "dan_cu": "dân cư", "thuong_mai": "thương mại", "cong_nghiep": "công nghiệp", "xanh": "cây xanh"}


def label(c):
    if c in NAMES:
        return NAMES[c]
    import re
    if mm_ := re.fullmatch(r"kc_(.+)_m(_min)?", c):
        return f"Khoảng cách tới {PLACE[mm_.group(1)]}" + (" (điểm gần nhất của đơn vị)" if mm_.group(2) else "")
    if mm_ := re.fullmatch(r"n_(.+)_(\d+)m(_dolech)?", c):
        if mm_.group(1).startswith("cong_trinh"):
            return f"Số công trình trong {mm_.group(2)} m"
        return f"Số điểm {PLACE[mm_.group(1)]} trong {mm_.group(2)} m" + (" (độ lệch trong đơn vị)" if mm_.group(3) else "")
    if mm_ := re.fullmatch(r"ti_le_phu_cong_trinh_(\d+)m(_dolech)?", c):
        return f"Tỉ lệ phủ công trình trong {mm_.group(1)} m" + (" (độ lệch trong đơn vị)" if mm_.group(2) else "")
    if mm_ := re.fullmatch(r"ti_le_dat_(.+)_500m", c):
        return f"Tỉ lệ đất {PLACE[mm_.group(1)]} trong 500 m"
    if mm_ := re.fullmatch(r"dai_duong_(\d+)m_km", c):
        return f"Tổng chiều dài đường trong {mm_.group(1)} m"
    return c


imp = pd.read_csv(ROOT / "results/w2/p1_importance.csv", index_col=0)
imp["nhan"] = [label(c) for c in imp.index]
imp["shap_pct"] = imp.shap_tb_tuyet_doi / imp.shap_tb_tuyet_doi.sum() * 100
top20 = imp.sort_values("gain_pct", ascending=False).head(20)
top20.to_csv(ROOT / "results/w2/fig_p1_importance.csv", encoding="utf-8-sig")
say(f"\n=== C4. Độ quan trọng, {FINAL}, top 20 theo gain ===\n" + top20[["nhan", "gain_pct", "shap_tb_tuyet_doi", "shap_pct"]].round(4).to_string())
say(f"Thứ hạng SHAP top 10: " + "; ".join(imp.sort_values("shap_tb_tuyet_doi", ascending=False).head(10).nhan))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 7.4), sharey=True)
ys = np.arange(len(top20))[::-1]
a1.barh(ys, top20.gain_pct, color=BLUE, height=0.62)
a2.barh(ys, top20.shap_tb_tuyet_doi, color=BLUE, height=0.62)
for yv, r in zip(ys, top20.itertuples()):
    a1.text(r.gain_pct, yv, " " + vn(r.gain_pct, 1) + "%", va="center", fontsize=8.5)
    a2.text(r.shap_tb_tuyet_doi, yv, " " + vn(r.shap_tb_tuyet_doi, 3), va="center", fontsize=8.5)
a1.set_yticks(ys); a1.set_yticklabels(top20.nhan, fontsize=9)
a1.set_xlabel("Gain (% tổng, trung bình 5 mô hình fold)"); a2.set_xlabel("SHAP: trung bình |đóng góp| vào ln(giá/m²) trên tin kiểm tra")
for ax in (a1, a2):
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
a1.xaxis.set_major_formatter(lambda x, _: vn(x, 0)); a2.xaxis.set_major_formatter(lambda x, _: vn(x, 2))
a1.set_xlim(0, top20.gain_pct.max() * 1.18); a2.set_xlim(0, top20.shap_tb_tuyet_doi.max() * 1.22)
fig.suptitle(f"20 đặc trưng quan trọng nhất của bậc {FINAL} (xếp theo gain), đơn vị chưa thấy, lần chia s42", x=0.01, ha="left", fontsize=12)
fig.tight_layout(); fig.savefig(ROOT / "figures/fig_p1_importance.png", dpi=DPI); plt.close(fig)

# ======================= C5. phép thử mô tả =======================
from p1_model_lib import osm_groups
C5 = []
pr = {FINAL: P(FINAL), **{fl: P(f"{FINAL}_bo_hoc_{fl}") for fl in QUALITY_FLAGS}}
for k, r in boot(col0, pr, FINAL).items():
    if k != FINAL:
        C5.append(dict(phep_thu=f"{FINAL}: bỏ khỏi tập học tin có cờ", nhom=k, so_tin_bo_phan_cv=int((b[k].fillna(0) == 1)[b.tap == "cv"].sum()), **r))
pr = {"v4": P("v4"), **{g: P(f"v4_bo_{g}") for g in osm_groups()}}
for k, r in boot(col0, pr, "v4").items():
    if k != "v4":
        C5.append(dict(phep_thu="v4: bỏ một nhóm OSM", nhom=k, so_tin_bo_phan_cv=np.nan, **r))
C5 = pd.DataFrame(C5)
C5.to_csv(ROOT / "results/w2/p1_loi_phep_thu.csv", index=False, encoding="utf-8-sig")
say("\n=== C5. Phép thử mô tả (s42; ΔR² so với bậc gốc, KTC 95%) ===")
for r in C5.itertuples():
    say(f"{r.phep_thu:34s} {r.nhom:24s} R² {r.R2:.4f} ΔR² {r.dR2:+.4f} [{r.lo:+.4f}; {r.hi:+.4f}]")
say("Xong")

# Giai đoạn 3/4: so sánh theo cặp, luật giữ/bỏ (PROTOCOL 2.2), dòng phụ, phép thử mô tả, hình và bảng. Không chạy mô hình:
# chỉ đọc OOF của src/w2/p1_ladder.py bằng read_oof (dừng nếu md5 df_scope_p1 / folds_p1 / groups_p1 lệch). Chỉ dòng phần CV.
# Chạy: python src/w2/p1_ladder_report.py → results/w2/p1_ladder_*.csv, figures/fig_p1_{ladder,delta,groups}.png, results/w2/fig_p1_*.csv,
#        results/w2/p1_doi_chieu_M.csv, results/w2/log_p1_ladder_report.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from eval_lib import load_p1, read_oof, metrics, bootstrap_p1, cluster_p1, SEED, ROOT

LOG = open(ROOT / "results/w2/log_p1_ladder_report.txt", "w", encoding="utf-8")


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)


INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e6e5e0"
SC_COL = {"don_vi": "#2a78d6", "ngau_nhien": "#eb6834", "phuong": "#1baf7a", "thoi_gian": "#eda100"}   # thứ tự cố định của bảng màu phân loại
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK, "text.color": INK, "axes.titlecolor": INK})
DPI = 220


def vn(x, k=0, sign=False):
    """Số kiểu Việt Nam: dấu chấm phân nghìn, dấu phẩy thập phân."""
    s = f"{x:+,.{k}f}" if sign else f"{x:,.{k}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".").replace("-", "−")


b = load_p1()
CV = (b.tap == "cv").values
MAIN = [f"fold_don_vi_s{s}" for s in range(42, 47)]
AUX = {"fold_ngau_nhien": "ngau_nhien", "fold_phuong": "phuong", "fold_thoi_gian": "thoi_gian"}
SCHEME = {**{c: "don_vi" for c in MAIN}, **AUX}
SC_VI = {"don_vi": "Đơn vị chưa thấy", "ngau_nhien": "Ngẫu nhiên", "phuong": "Phường chưa thấy", "thoi_gian": "Tin tương lai"}
SHOW = ["fold_don_vi_s42"] + list(AUX)                     # kịch bản chính lần chia s42 + 3 phụ
LV = ["v0", "v1", "v2", "v3", "v4", "v5"]
LV_VI = {"v0": "v0 tuyến tính: diện tích × loại hình", "v1": "v1 cột gốc + mức giá khu vực", "v2": "v2 + regex, cờ mô tả, hướng",
         "v3": "v3 + tọa độ đơn vị", "v4": "v4 + OSM", "v5": "v5 + ảnh Sentinel-2"}


def P(tag, col):
    """Dự đoán ngoài fold (mảng dài như b, NaN ngoài các dòng có dự đoán)."""
    t = read_oof(f"results/w2/oof_p1/{tag}__{col}.parquet")
    p = np.full(len(b), np.nan)
    p[t.scope_row.values] = t.pred.values
    assert np.allclose(b.y.values[t.scope_row.values], t.y.values)
    return p


def boot(col, preds: dict, base=None):
    """R² + KTC 95% (bootstrap 1.000 lần theo nhóm đơn vị; phường chưa thấy theo phường) trên các dòng có dự đoán."""
    m = ~np.isnan(next(iter(preds.values())))
    assert all((~np.isnan(p) == m).all() for p in preds.values()) and CV[m].all()
    bs = bootstrap_p1(b.y.values[m], {k: v[m] for k, v in preds.items()}, b[m], SCHEME[col], base=base).set_index("mô_hình")
    out = {}
    for k, p in preds.items():
        r = metrics(b.y.values[m], p[m])
        row = dict(R2=r["R2"], R2_lo=bs.loc[k, "R2_lo"], R2_hi=bs.loc[k, "R2_hi"], MdAPE_pct=r["MdAPE_pct"], n=int(m.sum()))
        if base is not None:
            row |= dict(dR2=r["R2"] - metrics(b.y.values[m], preds[base][m])["R2"], dR2_lo=bs.loc[k, "dR2_lo"], dR2_hi=bs.loc[k, "dR2_hi"])
        out[k] = row
    return out


# ================= Bước 2–3: thang, ΔR² theo cặp =================
PR = {col: {v: P(v, col) for v in LV} for col in MAIN + list(AUX)}
R, D = [], []
for col, pr in PR.items():
    for v, r in boot(col, pr).items():
        R.append(dict(bac=v, lan_chia=col, kich_ban=SCHEME[col], **r))
    for a, c in zip(LV[:-1], LV[1:]):
        r = boot(col, {a: pr[a], c: pr[c]}, base=a)[c]
        D.append(dict(cap=f"{c}−{a}", lan_chia=col, kich_ban=SCHEME[col], dR2=r["dR2"], lo=r["dR2_lo"], hi=r["dR2_hi"], n=r["n"]))
R, D = pd.DataFrame(R), pd.DataFrame(D)
R.to_csv(ROOT / "results/w2/p1_ladder_r2.csv", index=False, encoding="utf-8-sig")
D.to_csv(ROOT / "results/w2/p1_ladder_delta.csv", index=False, encoding="utf-8-sig")
say("=== R² (KTC 95%) theo bậc và lần chia ===")
for col in MAIN + list(AUX):
    say(f"{col:18s} " + " | ".join(f"{r.bac} {r.R2:.4f} [{r.R2_lo:.4f}; {r.R2_hi:.4f}]" for r in R[R.lan_chia == col].itertuples()))
say("\n=== ΔR² theo cặp (KTC 95%) ===")
for r in D.itertuples():
    say(f"{r.lan_chia:18s} {r.cap}: {r.dR2:+.4f} [{r.lo:+.4f}; {r.hi:+.4f}]")

# Luật PROTOCOL 2.2: (a) KTC s42 không chứa 0 (cận dưới > 0); (b) ΔR² > 0 ở ≥ 4/5 lần chia; (c) chỉ v5: ΔR² trung bình 5 lần chia ≥ 0,005
RULE = []
for a, c in zip(LV[:-1], LV[1:]):
    d = D[(D.cap == f"{c}−{a}")].set_index("lan_chia")
    s42 = d.loc["fold_don_vi_s42"]
    main = d.loc[MAIN, "dR2"]
    ra, rb = s42.lo > 0, int((main > 0).sum()) >= 4
    rc = (main.mean() >= 0.005) if c == "v5" else None
    keep = ra and rb and (rc is not False)
    row = dict(bac=c, so_voi=a, dR2_s42=s42.dR2, lo_s42=s42.lo, hi_s42=s42.hi, so_lan_chia_duong=int((main > 0).sum()),
               dR2_5_lan=";".join(f"{x:+.4f}" for x in main), dR2_tb_5_lan=main.mean(), luat_a=ra, luat_b=rb, luat_c=rc,
               ket_luan="GIỮ" if keep else "BỎ")
    for col, sc in AUX.items():
        x = d.loc[col]
        row |= {f"dR2_{sc}": x.dR2, f"lo_{sc}": x.lo, f"hi_{sc}": x.hi, f"duoi0_{sc}": x.hi < 0}
    RULE.append(row)
RULE = pd.DataFrame(RULE)
RULE.to_csv(ROOT / "results/w2/p1_ladder_luat.csv", index=False, encoding="utf-8-sig")
say("\n=== Luật giữ/bỏ (PROTOCOL 2.2) ===")
for r in RULE.itertuples():
    say(f"{r.bac} so với {r.so_voi}: s42 {r.dR2_s42:+.4f} [{r.lo_s42:+.4f}; {r.hi_s42:+.4f}] (a)={r.luat_a} | 5 lần chia {r.dR2_5_lan} "
        f"→ dương {r.so_lan_chia_duong}/5 (b)={r.luat_b} | TB {r.dR2_tb_5_lan:+.4f} (c)={r.luat_c} → {r.ket_luan} | "
        + " | ".join(f"{sc} {getattr(r, 'dR2_' + sc):+.4f} [{getattr(r, 'lo_' + sc):+.4f}; {getattr(r, 'hi_' + sc):+.4f}]"
                     + (" KTC DƯỚI 0" if getattr(r, 'duoi0_' + sc) else "") for sc in AUX.values()))

# ================= MdAPE theo bậc và kịch bản; theo loại hình (PROTOCOL 1.10) =================
MD = R[R.lan_chia.isin(SHOW)].pivot(index="bac", columns="lan_chia", values="MdAPE_pct")[SHOW]
MD["don_vi_tb_5_lan"] = R[R.lan_chia.isin(MAIN)].groupby("bac").MdAPE_pct.mean()
MD.to_csv(ROOT / "results/w2/p1_ladder_mdape.csv", encoding="utf-8-sig")
say("\n=== MdAPE (%) ===\n" + MD.round(2).to_string())
nhom = np.select([b.loai.isin(["Nhà", "Biệt thự/Nhà liền kề"]), b.loai == "Đất", b.loai == "Shophouse"], ["Nhà (gồm biệt thự)", "Đất", "Shophouse"], "khác")
T = []
for col in SHOW:
    for v in LV:
        p = PR[col][v]
        for g in ["Nhà (gồm biệt thự)", "Đất", "Shophouse"]:
            m = ~np.isnan(p) & (nhom == g)
            r = metrics(b.y.values[m], p[m])
            T.append(dict(lan_chia=col, bac=v, nhom=g, n=int(m.sum()), R2=r["R2"], MdAPE_pct=r["MdAPE_pct"]))
T = pd.DataFrame(T)
T.to_csv(ROOT / "results/w2/p1_ladder_theo_loai.csv", index=False, encoding="utf-8-sig")
say("\n=== Theo loại hình (R² tính với trung bình riêng của nhóm) ===\n" + T.pivot_table(index=["lan_chia", "bac"], columns="nhom", values=["R2", "MdAPE_pct", "n"]).round(4).to_string())

# ================= Bước 4: dòng phụ =================
SIDE = []
for col in SHOW:
    pr = {"v3": PR[col]["v3"], "v4": PR[col]["v4"], "phu_osm_hai_buoc": P("phu_osm_hai_buoc", col), "phu_bang_toa_do": P("phu_bang_toa_do", col)}
    r3 = boot(col, pr, base="v3")
    r4 = boot(col, {"v4": pr["v4"], "phu_osm_hai_buoc": pr["phu_osm_hai_buoc"]}, base="v4")
    for k in ["phu_osm_hai_buoc", "phu_bang_toa_do"]:
        SIDE.append(dict(dong=k, lan_chia=col, kich_ban=SCHEME[col], **{c: r3[k][c] for c in ["n", "R2", "R2_lo", "R2_hi", "MdAPE_pct"]},
                         so_v3=r3[k]["dR2"], so_v3_lo=r3[k]["dR2_lo"], so_v3_hi=r3[k]["dR2_hi"],
                         so_v4=r4[k]["dR2"] if k in r4 else np.nan, so_v4_lo=r4[k]["dR2_lo"] if k in r4 else np.nan, so_v4_hi=r4[k]["dR2_hi"] if k in r4 else np.nan))
SIDE = pd.DataFrame(SIDE)
SIDE.to_csv(ROOT / "results/w2/p1_ladder_phu.csv", index=False, encoding="utf-8-sig")
say("\n=== Dòng phụ ===")
for r in SIDE.itertuples():
    say(f"{r.lan_chia:18s} {r.dong:18s} R² {r.R2:.4f} [{r.R2_lo:.4f}; {r.R2_hi:.4f}] MdAPE {r.MdAPE_pct:.2f}% | so v3 {r.so_v3:+.4f} [{r.so_v3_lo:+.4f}; {r.so_v3_hi:+.4f}]"
        + (f" | so v4 {r.so_v4:+.4f} [{r.so_v4_lo:+.4f}; {r.so_v4_hi:+.4f}]" if not np.isnan(r.so_v4) else ""))

# ================= Bước 5: phép thử mô tả (s42) =================
DROP_VI = {"co_tu_mo_ta": "Cờ từ mô tả (13 cờ)", "do_rong_duong": "Độ rộng đường", "thang_dang": "Tháng đăng", "so_tang": "Số tầng",
           "mat_tien": "Mặt tiền", "phong_ngu_tam": "Phòng ngủ + phòng tắm", "huong_nha": "Hướng nhà", "co_toa_can_ho": "Cờ tòa căn hộ"}
ADD_VI = {"khoang_cach": "Khoảng cách (biển, sông, trung tâm…)", "tien_ich": "Tiện ích (điểm quan tâm)", "cong_trinh": "Công trình",
          "su_dung_dat": "Sử dụng đất", "duong": "Đường (cấp, mật độ, chiều dài)", "phuong": "Phường (diện tích, mật độ dân số)"}
col = "fold_don_vi_s42"
G = []
for base, pref, names in [("v2", "v2_bo_", DROP_VI), ("v3", "v3_them_", ADD_VI)]:
    pr = {base: PR[col][base], **{k: P(pref + k, col) for k in names}}
    for k, r in boot(col, pr, base=base).items():
        if k != base:
            G.append(dict(phep_thu="Bỏ khỏi v2" if base == "v2" else "Thêm vào v3", nhom=names[k], ma=pref + k, R2=r["R2"], dR2=r["dR2"], lo=r["dR2_lo"], hi=r["dR2_hi"], n=r["n"]))
G = pd.DataFrame(G)
G.to_csv(ROOT / "results/w2/fig_p1_groups.csv", index=False, encoding="utf-8-sig")
say("\n=== Phép thử mô tả (đơn vị chưa thấy, s42) ===")
for r in G.itertuples():
    say(f"{r.phep_thu:12s} {r.nhom:38s} ΔR² {r.dR2:+.4f} [{r.lo:+.4f}; {r.hi:+.4f}]")

# ================= Hình 1: thang R² theo bậc, bốn kịch bản =================
L = R[R.lan_chia.isin(SHOW)].copy()
L["kich_ban_vi"] = L.kich_ban.map(SC_VI)
L.to_csv(ROOT / "results/w2/fig_p1_ladder.csv", index=False, encoding="utf-8-sig")
fig, ax = plt.subplots(figsize=(11, 5.6))
off = dict(zip(["don_vi", "ngau_nhien", "phuong", "thoi_gian"], [-0.21, -0.07, 0.07, 0.21]))
for sc, g in L.groupby("kich_ban", sort=False):
    xs = np.arange(len(LV)) + off[sc]
    g = g.set_index("bac").loc[LV]
    lab = SC_VI[sc] + (" (chính, lần chia s42)" if sc == "don_vi" else "")
    ax.errorbar(xs, g.R2, yerr=[g.R2 - g.R2_lo, g.R2_hi - g.R2], fmt="o-", ms=6, lw=1.6, capsize=3, color=SC_COL[sc], label=lab)
s42 = L[L.kich_ban == "don_vi"].set_index("bac")
for i, v in enumerate(LV):
    ax.annotate(vn(s42.loc[v, "R2"], 3), (i + off["don_vi"], s42.loc[v, "R2"]), xytext=(-8, 8), textcoords="offset points", ha="right", fontsize=8.5, color=INK)
ax.set_xticks(range(len(LV))); ax.set_xticklabels([LV_VI[v].replace(": ", ":\n").replace(" + ", "\n+ ", 1) for v in LV], fontsize=8.5)
ax.set_ylabel("R² của ln(giá/m²), dự đoán ngoài fold"); ax.set_ylim(-0.25, 1.0)
ax.yaxis.set_major_formatter(lambda x, _: vn(x, 1))
ax.axhline(0, color=MUTED, lw=0.8)
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=9, loc="lower right")
ax.set_title("R² theo bậc của thang v0–v5, bốn kịch bản (vạch: khoảng tin cậy 95%, bootstrap theo nhóm đơn vị / theo phường)", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(ROOT / "figures/fig_p1_ladder.png", dpi=DPI); plt.close(fig)

# ================= Hình 2: ΔR² từng bậc, kịch bản chính, 5 lần chia + KTC s42 =================
DD = D[D.kich_ban == "don_vi"].copy()
DD.to_csv(ROOT / "results/w2/fig_p1_delta.csv", index=False, encoding="utf-8-sig")
pairs = [f"{c}−{a}" for a, c in zip(LV[:-1], LV[1:])]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5), gridspec_kw={"width_ratios": [1, 4]})
for ax, ps in [(a1, pairs[:1]), (a2, pairs[1:])]:
    for i, pname in enumerate(ps):
        g = DD[DD.cap == pname].set_index("lan_chia")
        s = g.loc["fold_don_vi_s42"]
        ax.errorbar([i - 0.12], [s.dR2], yerr=[[s.dR2 - s.lo], [s.hi - s.dR2]], fmt="s", ms=7, capsize=4, color=SC_COL["don_vi"], lw=1.8,
                    label="Lần chia s42 + KTC 95%" if i == 0 else None)
        ax.scatter(np.full(5, i + 0.12), g.loc[MAIN, "dR2"], s=34, facecolor="white", edgecolor=SC_COL["don_vi"], lw=1.4, zorder=3,
                   label="5 lần chia (s42–s46)" if i == 0 else None)
        ax.annotate(vn(s.dR2, 4, True), (i - 0.12, s.hi), xytext=(0, 5), textcoords="offset points", ha="center", fontsize=8.5)
    ax.set_xticks(range(len(ps))); ax.set_xticklabels(ps); ax.set_xlim(-0.6, len(ps) - 0.4)
    ax.axhline(0, color=MUTED, lw=0.9)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(lambda x, _: vn(x, 3))
a2.axhline(0.005, color=MUTED, lw=0.9, ls="--")
a2.text(-0.5, 0.005, "ngưỡng 0,005 (luật c, chỉ cho v5)", fontsize=8, color=MUTED, va="bottom", ha="left")
a1.set_ylabel("ΔR² so với bậc trước (đơn vị chưa thấy)")
a2.legend(frameon=False, fontsize=9, loc="upper right")
a1.set_title("Bậc đầu (thang đo riêng)", loc="left", fontsize=10)
a2.set_title("Các bậc sau", loc="left", fontsize=10)
fig.suptitle("Mức tăng R² của từng bậc, kịch bản chính", x=0.01, ha="left", fontsize=12)
fig.tight_layout(); fig.savefig(ROOT / "figures/fig_p1_delta.png", dpi=DPI); plt.close(fig)

# ================= Hình 3: phép thử mô tả =================
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.2), sharex=False)
for ax, ph, title in [(a1, "Bỏ khỏi v2", "Bỏ một nhóm khỏi v2 (âm: nhóm có ích)"), (a2, "Thêm vào v3", "Thêm một nhóm OSM vào v3 (dương: nhóm có ích)")]:
    g = G[G.phep_thu == ph].sort_values("dR2", ascending=(ph == "Thêm vào v3"))
    ys = np.arange(len(g))
    ax.errorbar(g.dR2, ys, xerr=[g.dR2 - g.lo, g.hi - g.dR2], fmt="o", ms=6, capsize=3, color=SC_COL["don_vi"], lw=1.6)
    for y_, r in zip(ys, g.itertuples()):
        ax.annotate(vn(r.dR2, 4, True), (r.hi, y_), xytext=(5, 0), textcoords="offset points", va="center", fontsize=8.5)
    ax.set_yticks(ys); ax.set_yticklabels(g.nhom, fontsize=9)
    ax.axvline(0, color=MUTED, lw=0.9)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(lambda x, _: vn(x, 3))
    ax.set_xlabel("ΔR² (KTC 95%)"); ax.set_title(title, loc="left", fontsize=10)
    lo, hi = g.lo.min(), g.hi.max()
    ax.set_xlim(min(lo, 0) - 0.15 * (hi - lo), max(hi, 0) + 0.3 * (hi - lo))
fig.suptitle("Phép thử mô tả theo nhóm đặc trưng, đơn vị chưa thấy, lần chia s42 (không dùng để quyết định)", x=0.01, ha="left", fontsize=12)
fig.tight_layout(); fig.savefig(ROOT / "figures/fig_p1_groups.png", dpi=DPI); plt.close(fig)

# ================= Bước 7: đối chiếu kết quả cũ (M0–M9, đường chưa thấy, df_scope cũ) =================
old = pd.read_csv(ROOT / "results/w2/results.csv")
old = old[old["kịch_bản"] == "Đường chưa thấy"].set_index(old[old["kịch_bản"] == "Đường chưa thấy"]["mô_hình"].str.split().str[0])
st = pd.read_csv(ROOT / "results/w2/summary_table.csv")
st = st[st["kịch_bản"] == "Đường chưa thấy"].set_index("mô_hình")
sat = pd.read_csv(ROOT / "results/w2/sat_compare.csv")
sat = sat[sat["kịch_bản"] == "Đường chưa thấy"].set_index("mô_hình")
new = R[R.lan_chia == "fold_don_vi_s42"].set_index("bac")
sd = SIDE[SIDE.lan_chia == "fold_don_vi_s42"].set_index("dong")
CMPR = []


def add(old_name, o, new_name, nrow, note):
    CMPR.append(dict(cu=old_name, R2_cu=o["R2"] if o is not None else np.nan, lo_cu=o["R2_lo"] if o is not None else np.nan,
                     hi_cu=o["R2_hi"] if o is not None else np.nan, MdAPE_cu=o["MdAPE_pct"] if o is not None else np.nan,
                     moi=new_name, R2_moi=nrow["R2"] if nrow is not None else np.nan, lo_moi=nrow["R2_lo"] if nrow is not None else np.nan,
                     hi_moi=nrow["R2_hi"] if nrow is not None else np.nan, MdAPE_moi=nrow["MdAPE_pct"] if nrow is not None else np.nan, ghi_chu=note))


add("M0 Diện tích + loại hình", old.loc["M0"], "v0", new.loc["v0"], "cùng mô hình")
for k in ["M1", "M2", "M3"]:
    add(old.loc[k, "mô_hình"], old.loc[k], "—", None, "tuyến tính + mức giá khu vực; không còn trong thang")
add(old.loc["M4", "mô_hình"], old.loc["M4"], "—", None, "bảng, không vị trí; không còn trong thang")
add(old.loc["M5", "mô_hình"], old.loc["M5"], "v1", new.loc["v1"], "v1: mặt tiền gốc làm chiều sâu < 3 m coi là trống")
add(old.loc["M6", "mô_hình"], old.loc["M6"], "v2", new.loc["v2"], "v2 thêm co_toa_can_ho; regex mới (PROTOCOL 3.3)")
add("Mốc + tọa độ (M6 + tọa độ)", st.loc["Mốc + tọa độ"], "v3", new.loc["v3"], "")
add(old.loc["M7", "mô_hình"], old.loc["M7"], "—", None, "M7 không có tọa độ; v4 tương ứng dòng dưới")
add("Mốc + OSM + tọa độ", st.loc["Mốc + OSM + tọa độ"], "v4", new.loc["v4"], "")
add("O ssl4eo_224 (M7 + ảnh, không tọa độ)", sat.loc["O ssl4eo_224 (M7 + ảnh)"], "v5", new.loc["v5"],
    "cũ: không tọa độ, ảnh 71 cột (cả pcXX_dl, pcXX_min); mới: có tọa độ, ảnh 55 cột")
add(old.loc["M8", "mô_hình"], old.loc["M8"], "phụ: v3 rồi OSM theo phần dư", sd.loc["phu_osm_hai_buoc"], "cũ: bước 1 là M6 (không tọa độ); mới: bước 1 là v3")
add(old.loc["M9", "mô_hình"], old.loc["M9"], "—", None, "bảng + OSM, không mức giá; không chạy lại")
add("Bảng + tọa độ (không mức giá)", st.loc["Bảng + tọa độ"], "phụ: bảng + tọa độ, không mức giá", sd.loc["phu_bang_toa_do"], "")
CMPR = pd.DataFrame(CMPR)
CMPR.to_csv(ROOT / "results/w2/p1_doi_chieu_M.csv", index=False, encoding="utf-8-sig")
say("\n=== Đối chiếu cũ (đường chưa thấy, df_scope cũ, 50.537 tin) / mới (đơn vị chưa thấy s42, phần CV 43.187 tin) ===")
for r in CMPR.itertuples():
    say(f"{r.cu:40s} {r.R2_cu:.4f} [{r.lo_cu:.4f}; {r.hi_cu:.4f}] MdAPE {r.MdAPE_cu:.2f} || {r.moi:34s} "
        + (f"{r.R2_moi:.4f} [{r.lo_moi:.4f}; {r.hi_moi:.4f}] MdAPE {r.MdAPE_moi:.2f}" if not np.isnan(r.R2_moi) else "—") + f" | {r.ghi_chu}")
say("Xong")

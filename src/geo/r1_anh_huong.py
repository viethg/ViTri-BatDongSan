# geo_r R1: chênh giá/m² theo từng yếu tố vị trí cấp căn, SO TRONG CÙNG ĐƠN VỊ (hồi quy tuyến tính ln giá/m², hiệu ứng cố định đơn vị,
# khử trung bình theo đơn vị; SE gom cụm theo đơn vị). Biến kiểm soát họ B. Không phải ước lượng nhân quả.
# Thiếu ở biến kiểm soát số: điền trung vị phần phát triển + cột chỉ báo thiếu; chặn ở phân vị 1–99% (có giá trị hỏng). Hướng: biến giả (gồm "thiếu").
# Bản (a): từng biến vị trí riêng + kiểm soát; bản (b): mọi biến cùng lúc. Phạm vi: gộp, TP. HCM cũ, ngoài.
# Bootstrap 1.000 lần theo đơn vị (seed 42) cho bản (b). Chạy: python src/geo/r1_anh_huong.py → results/geo/r1_*.csv, figures/fig_geo_r_anh_huong.png
import sys, time
sys.path.insert(0, "src/geo")
import r_lib
import numpy as np, pandas as pd, statsmodels.api as sm
import q_mo_hinh as M

log = r_lib.Log("results/geo/r_log.txt")
t0 = time.time()
log(f"\n===== R1 ảnh hưởng từng yếu tố (so trong cùng đơn vị) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
b = r_lib.nap_dev()
y = np.log(b.Price / b.Area).values
A = M.nap_dt(b, "q2_A.parquet"); E = M.nap_dt(b, "q2_E.parquet"); C = M.nap_dt(b, "q2_C.parquet"); V = M.nap_dt(b, "q1_vimo_E.parquet")
BIEN = {  # mã: (giá trị đã đổi thang, nhãn)
    "A1": (A["A1__di_khong_hem_m"].values / 100, "Xa đường không phải hẻm thêm 100 m (đi theo mạng)"),
    "gan_hem": (V["gan_hem"].values.astype(float), "Sát hẻm (đường có tên gần nhất là hẻm)"),
    "kc_duong_lon": (V["kc_duong_lon_m"].values / 100, "Xa đường lớn thêm 100 m"),
    "E5": (E["E5__kenh_rach_trong_100m"].values.astype(float), "Kênh rạch trong 100 m"),
    "E2": (E["E2__cong_nghiep_trong_300m"].values.astype(float), "Khu công nghiệp trong 300 m"),
    "E3": (E["E3__nghia_trang_trong_300m"].values.astype(float), "Nghĩa trang trong 300 m"),
    "E4": (E["E4__cao_toc_trunk_trong_100m"].values.astype(float), "Cao tốc / quốc lộ lớn trong 100 m"),
    "E6": (E["E6__song_ho_trong_200m"].values.astype(float), "Sông, hồ trong 200 m"),
    "E7": (E["E7__cong_vien_xanh_trong_300m"].values.astype(float), "Công viên, mảng xanh trong 300 m"),
    "E8": (E["E8__chua_nha_tho_trong_100m"].values.astype(float), "Chùa, nhà thờ trong 100 m"),
    "C1": (C["C1__closeness_500m"].values, "Closeness mạng đường 500 m (+1 độ lệch chuẩn)"),
    "C4": (C["C4__mat_do_giao_lo_300m"].values.astype(float), "Mật độ giao lộ 300 m (+1 độ lệch chuẩn)"),
}
for k in ["C1", "C4"]:
    v, t = BIEN[k]; BIEN[k] = ((v - np.nanmean(v)) / np.nanstd(v), t)
HUU = np.all([np.isfinite(v) for v, t in BIEN.values()], axis=0)
log("Tin thiếu/vô hạn ở biến vị trí (bị loại khỏi R1): " + str({k: int((~np.isfinite(v)).sum()) for k, (v, t) in BIEN.items()}) + f"; tổng loại {int((~HUU).sum())}")
log("Độ lệch chuẩn dùng chuẩn hóa: C1 " + f"{np.nanstd(C['C1__closeness_500m'].values):.3f}, C4 {np.nanstd(C['C4__mat_do_giao_lo_300m'].values):.2f} giao lộ")

# ---------- biến kiểm soát họ B ----------
K = pd.DataFrame({"ln_area": np.log(b.Area.values), "la_dat": (b["Property Type"] == "Đất").astype(float).values})
for c in ["Width", "Length", "Bedrooms", "Floors"]:
    v = b[c].astype(float).values
    lo, hi = np.nanpercentile(v, [1, 99])     # chặn 1–99% (có giá trị hỏng, vd. Floors ~ 8,8·10⁸)
    K[f"{c}_thieu"] = np.isnan(v).astype(float); K[c] = np.clip(np.where(np.isnan(v), np.nanmedian(v), v), lo, hi)
    log(f"  {c}: chặn [{lo:.1f}; {hi:.1f}], thiếu {np.isnan(v).mean():.1%}")
K = pd.concat([K, pd.get_dummies(b.Direction.fillna("thiếu"), prefix="huong", drop_first=True, dtype=float)], axis=1)
log(f"Biến kiểm soát: {K.shape[1]} cột")
unit = b.unit.values


def khu_tb(D, u):
    return D - D.groupby(u).transform("mean")


def uoc(m, bien, boot=False):
    """OLS trên dữ liệu đã khử trung bình theo đơn vị, chỉ đơn vị ≥ 2 tin trong phạm vi m. Trả DataFrame hệ số."""
    u = unit[m]; cnt = pd.Series(u).map(pd.Series(u).value_counts()).values
    k2 = cnt >= 2; u = u[k2]
    D = pd.concat([pd.DataFrame({k: BIEN[k][0][m][k2] for k in bien}), K[m].reset_index(drop=True)[k2].reset_index(drop=True)], axis=1)
    D["y"] = y[m][k2]
    Z = khu_tb(D, u)
    co_bien = {}
    for k in bien:
        dv = pd.Series(D[k].values).groupby(u).nunique()
        co_bien[k] = (int((dv > 1).sum()), int(pd.Series(u).isin(dv.index[dv > 1]).sum()))
    Xc = [c for c in Z.columns if c != "y" and Z[c].abs().max() > 1e-12]   # cột không đổi trong mọi đơn vị → bỏ
    res = sm.OLS(Z.y.values, Z[Xc].values).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(u)[0]})
    out = []
    for k in bien:
        if k not in Xc:
            out.append(dict(bien=k, beta=np.nan, se=np.nan, don_vi_co_bien=co_bien[k][0], tin_trong_dv_co_bien=co_bien[k][1], ghi_chu="không đổi trong đơn vị"))
            continue
        i = Xc.index(k)
        out.append(dict(bien=k, beta=res.params[i], se=res.bse[i], don_vi_co_bien=co_bien[k][0], tin_trong_dv_co_bien=co_bien[k][1], ghi_chu=""))
    O = pd.DataFrame(out)
    O["n_tin"] = len(u); O["n_don_vi"] = len(np.unique(u))
    O["pct"] = (np.exp(O.beta) - 1) * 100
    O["pct_lo"] = (np.exp(O.beta - 1.96 * O.se) - 1) * 100; O["pct_hi"] = (np.exp(O.beta + 1.96 * O.se) - 1) * 100
    if boot:
        cl, uni = pd.factorize(u); G = len(uni)
        W = np.random.default_rng(42).multinomial(G, np.ones(G) / G, size=1000).astype(float)[:, cl]
        Xm = Z[Xc].values; yv = Z.y.values; B = []
        for w in W:   # khử trung bình trong đơn vị không đổi khi nhân trọng số cả đơn vị → WLS trên Z (giải bằng QR, không qua phương trình chuẩn)
            sw = np.sqrt(w)
            B.append(np.linalg.lstsq(Xm * sw[:, None], yv * sw, rcond=None)[0])
        B = np.array(B)
        for j, k in enumerate(bien):
            if k in Xc:
                bb = B[:, Xc.index(k)]
                O.loc[O.bien == k, "pct_lo_boot"] = (np.exp(np.percentile(bb, 2.5)) - 1) * 100
                O.loc[O.bien == k, "pct_hi_boot"] = (np.exp(np.percentile(bb, 97.5)) - 1) * 100
                O.loc[O.bien == k, "pct_tv_boot"] = (np.exp(np.median(bb)) - 1) * 100
                O.loc[O.bien == k, "se_boot"] = bb.std()
    return O


PV = [("Gộp", HUU.copy()), ("TP. HCM cũ", b.hcm_cu.values & HUU), ("Ngoài TP. HCM cũ", ~b.hcm_cu.values & HUU)]
rows = []
for ten, m in PV:
    for k in BIEN:
        O = uoc(m, [k]); O["ban"] = "a"; O["pham_vi"] = ten; rows.append(O)
    O = uoc(m, list(BIEN), boot=True); O["ban"] = "b"; O["pham_vi"] = ten; rows.append(O)
    log(f"  {ten}: xong ({time.time() - t0:.0f} s)")
R = pd.concat(rows, ignore_index=True)
R["nhan"] = R.bien.map({k: t for k, (v, t) in BIEN.items()})
# luật lên slide (điểm 476): KTC bản (b) gộp không chứa 0 và cùng dấu ở TP. HCM cũ và ngoài
bb = R[R.ban == "b"].set_index(["pham_vi", "bien"])
slide, slide_chat = {}, {}
for k in BIEN:
    g = bb.loc[("Gộp", k)]; h = bb.loc[("TP. HCM cũ", k)]; n = bb.loc[("Ngoài TP. HCM cũ", k)]
    ktc = (g.pct_lo > 0) or (g.pct_hi < 0)
    cung = np.sign(h.pct) == np.sign(n.pct) == np.sign(g.pct) if np.isfinite(h.pct) and np.isfinite(n.pct) else False
    slide[k] = bool(ktc and cung)
    ktc_b = (g.pct_lo_boot > 0) or (g.pct_hi_boot < 0)
    slide_chat[k] = bool(ktc and ktc_b and cung)
R["len_slide"] = R.bien.map(slide) & (R.ban == "b") & (R.pham_vi == "Gộp")
R["len_slide_ca_boot"] = R.bien.map(slide_chat) & (R.ban == "b") & (R.pham_vi == "Gộp")
R.to_csv("results/geo/r1_anh_huong.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
c = ["bien", "pct", "pct_lo", "pct_hi", "pct_tv_boot", "pct_lo_boot", "pct_hi_boot", "se", "se_boot", "don_vi_co_bien", "tin_trong_dv_co_bien"]
for ten, _ in PV:
    log(f"Bản (b), {ten} (n tin trong đơn vị ≥ 2 tin: {int(R[(R.ban == 'b') & (R.pham_vi == ten)].n_tin.iloc[0]):,}):\n" +
        R[(R.ban == "b") & (R.pham_vi == ten)][c].round(2).to_string(index=False))
log("Bản (a), gộp:\n" + R[(R.ban == "a") & (R.pham_vi == "Gộp")][c[:4] + c[6:]].round(2).to_string(index=False))
log(f"Thêm KTC bootstrap cũng không chứa 0: {[k for k, v in slide_chat.items() if v]}")
log(f"Yếu tố qua luật lên slide (bản b gộp KTC không chứa 0, cùng dấu hai nhóm): {[k for k, v in slide.items() if v]}; "
    f"số yếu tố KTC (b) gộp không chứa 0: {int(((bb.loc['Gộp'].pct_lo > 0) | (bb.loc['Gộp'].pct_hi < 0)).sum())}")

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 15})
G = R[(R.ban == "b")].copy()
thu_tu = G[G.pham_vi == "Gộp"].sort_values("pct").bien.tolist()
fig, ax = plt.subplots(figsize=(14, 0.85 * len(thu_tu) + 2.5))
ys = {k: i for i, k in enumerate(thu_tu)}
for (ten, mau, dy, s) in [("Gộp", "#1f4e79", 0, 110), ("TP. HCM cũ", "#e6550d", .25, 55), ("Ngoài TP. HCM cũ", "#31a354", -.25, 55)]:
    g = G[(G.pham_vi == ten) & G.pct.notna()]
    yy = np.array([ys[k] for k in g.bien]) + dy
    ax.errorbar(g.pct, yy, xerr=[g.pct - g.pct_lo, g.pct_hi - g.pct], fmt="none", ecolor=mau, capsize=3, lw=1.6 if ten == "Gộp" else 1, alpha=.9)
    ax.scatter(g.pct, yy, color=mau, s=s, zorder=3, label=ten)
ax.axvline(0, color="k", lw=1)
ax.set_yticks(list(ys.values()), [("★ " if slide[k] else "") + BIEN[k][1] for k in ys])
ax.set_xlabel("% thay đổi giá/m² (so trong cùng đơn vị, KTC 95%)")
ax.set_title("Giá/m² chênh bao nhiêu theo yếu tố vị trí của từng căn\n(so với căn khác trong cùng đơn vị)", fontsize=16)
fig.text(0.01, 0.005, "Đã kiểm soát diện tích, loại, mặt tiền, chiều dài, số tầng, phòng ngủ, hướng. Hồi quy cùng lúc mọi yếu tố. "
         "★ = KTC gộp không chứa 0 và cùng dấu ở hai nhóm. Không phải ảnh hưởng nhân quả.", fontsize=11)
ax.legend(loc="lower right", fontsize=13); ax.grid(axis="x", alpha=.3)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:+.0f}%".replace("+0%", "0%")))
fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig("figures/fig_geo_r_anh_huong.png", dpi=200); plt.close(fig)
log(f"R1 xong, đã vẽ figures/fig_geo_r_anh_huong.png ({time.time() - t0:.0f} s)")

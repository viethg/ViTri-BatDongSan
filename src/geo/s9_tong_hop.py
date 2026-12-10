# geo_s tổng hợp: (a) CV phần phát triển seed 42/43 (KTC bootstrap 1.000 lần theo đơn vị, Holm trên 3 kỹ thuật ở seed 42),
# (b) bỏ-một-tỉnh 18 vùng, luật giữ ghi trước (điểm 477). KHÔNG chấm tập kiểm tra (T9 do tab geo_t làm).
# S1: cấu hình (K = 20 hay 40) chọn theo MdAPE seed 42 (ghi là chọn), giữ nguyên ở seed 43 và bỏ-một-tỉnh.
# Ra: results/geo/s_bang.csv (cột ket_luan), s_bo_mot_tinh.csv, s_kiem_tra.csv, figures/fig_geo_s_ky_thuat.png (+ fig_geo_s_attention.png nếu S1 đạt).
import sys, os, json, time
sys.path.insert(0, "src/geo")
import s_lib as S
from s_lib import M
import numpy as np, pandas as pd

log = S.Log(S.RES + "s_log.txt")
log(f"\n===== s9 tổng hợp {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
b = M.nap(); assert len(b) == 38480 and not b.listing_id.isin(S.khoa_ids()).any()
y = np.log(b.Price / b.Area).values; unit = b.unit.values; n = len(b)
VS = b.vung_ma.value_counts().index.tolist()
TEN_VUNG = dict(zip(b.vung_ma, b.vung))
KTS = ["S3", "S1", "S2"]
NHIEU = 0.01             # điểm %


def ghep(kt, cd, cot):
    """Ghép dự đoán ngoài fold của 5 fold (cd = s42/s43). Trả (p, đủ?)."""
    p = np.full(n, np.nan)
    for k in range(5):
        f = S.f_du(kt, f"{cd}_f{k}")
        if not os.path.exists(f):
            return p, False
        z = np.load(f); p[z["te"]] = z[cot]
    return p, not np.isnan(p).any()


def kt_json(kt, ten):
    f = S.f_du(kt, ten)
    return json.loads(str(np.load(f)["kt"])) if os.path.exists(f) else None


# ---------- chọn cấu hình S1 ở seed 42 ----------
COT = {"S3": "p", "S2": "p", "S1": None}
p20, ok20 = ghep("S1", "s42", "p_K20"); p40, ok40 = ghep("S1", "s42", "p_K40")
if ok20 and ok40:
    m20, m40 = M.chi_so(y, p20)["MdAPE"], M.chi_so(y, p40)["MdAPE"]
    KCHON = 20 if m20 <= m40 else 40
    log(f"S1 chọn K = {KCHON} theo MdAPE seed 42 (K=20 {m20:.3f}%, K=40 {m40:.3f}%)")
else:
    KCHON = 20; log("S1 seed 42 chưa đủ 5 fold → không chọn được; S1 loại (chưa kịp)")
COT["S1"] = f"p_K{KCHON}"

# ---------- (a) CV ----------
rows, DD = [], {}
for cd in ["s42", "s43"]:
    pn, okn = ghep("nen", cd, "p")
    bt = M.Boot(unit, y)
    for kt in KTS:
        p, ok = ghep(kt, cd, COT[kt])
        if not (ok and okn):
            rows.append(dict(ky_thuat=kt, seed=cd, trang_thai="chua_kip")); continue
        h = M.hieu(y, p, pn, bt, f"E++ + {kt} − E++"); DD[(kt, cd)] = h.pop("_dd")
        rows.append(dict(ky_thuat=kt, seed=cd, trang_thai="xong", cau_hinh=(f"K={KCHON} (chọn ở seed 42)" if kt == "S1" else ""),
                         MdAPE_nen=M.chi_so(y, pn)["MdAPE"], MdAPE_kt=M.chi_so(y, p)["MdAPE"], R2_nen=M.chi_so(y, pn)["R2"],
                         PPE10_nen=M.chi_so(y, pn)["PPE10"], PPE10_kt=M.chi_so(y, p)["PPE10"], **h))
    # S1: attention so với bản đơn giản (1/khoảng cách) và với cấu hình còn lại — mô tả
    pa, oka = ghep("S1", cd, f"p_K{KCHON}"); pi, oki = ghep("S1", cd, f"idw_K{KCHON}")
    if oka and oki and okn:
        h = M.hieu(y, pi, pn, bt, "E++ + S1 bản đơn giản − E++"); h.pop("_dd")
        rows.append(dict(ky_thuat="S1_don_gian", seed=cd, trang_thai="xong", cau_hinh=f"K={KCHON}", MdAPE_nen=M.chi_so(y, pn)["MdAPE"],
                         MdAPE_kt=M.chi_so(y, pi)["MdAPE"], **h))
        h = M.hieu(y, pa, pi, bt, "S1 attention − S1 bản đơn giản"); h.pop("_dd")
        rows.append(dict(ky_thuat="S1_att_vs_don_gian", seed=cd, trang_thai="xong", cau_hinh=f"K={KCHON}", **h))
    pk, okk = ghep("S1", cd, f"p_K{60 - KCHON}")
    if okk and okn:
        h = M.hieu(y, pk, pn, bt, f"E++ + S1 K={60 - KCHON} − E++ (không chọn)"); h.pop("_dd")
        rows.append(dict(ky_thuat=f"S1_K{60 - KCHON}", seed=cd, trang_thai="xong", cau_hinh=f"K={60 - KCHON}", MdAPE_nen=M.chi_so(y, pn)["MdAPE"],
                         MdAPE_kt=M.chi_so(y, pk)["MdAPE"], **h))
T = pd.DataFrame(rows)

# Holm trên 3 kỹ thuật, seed 42 (p = max(p_MdAPE, p_R2): cả hai KTC phải không chứa 0)
T["p_ky_thuat"] = np.nan; T["muc_holm"] = np.nan; T["dat_a_s42"] = False
c42 = T[(T.seed == "s42") & T.ky_thuat.isin(KTS) & (T.trang_thai == "xong")].copy()
c42["p_ky_thuat"] = c42[["p_MdAPE", "p_R2"]].max(axis=1)
dung = False
for i, ix in enumerate(c42.sort_values("p_ky_thuat").index):
    a = 0.05 / (3 - i); T.loc[ix, "muc_holm"] = a; T.loc[ix, "p_ky_thuat"] = c42.loc[ix, "p_ky_thuat"]
    dd = DD[(T.loc[ix, "ky_thuat"], "s42")]
    T.loc[ix, "dMdAPE_lo_holm"], T.loc[ix, "dMdAPE_hi_holm"] = np.percentile(dd[:, 1], [100 * a / 2, 100 * (1 - a / 2)])
    T.loc[ix, "dR2_lo_holm"], T.loc[ix, "dR2_hi_holm"] = np.percentile(dd[:, 0], [100 * a / 2, 100 * (1 - a / 2)])
    ok = (not dung) and c42.loc[ix, "p_ky_thuat"] <= a and T.loc[ix, "dMdAPE"] < 0 and T.loc[ix, "dR2"] > 0 \
        and T.loc[ix, "dMdAPE_hi_holm"] < 0 and T.loc[ix, "dR2_lo_holm"] > 0
    T.loc[ix, "dat_a_s42"] = ok
    dung = dung or not ok

# ---------- (b) bỏ-một-tỉnh ----------
rb = []
for kt in KTS:
    for v in VS:
        f = S.f_du(kt, f"loro_{v}"); fn = S.f_du("nen", f"loro_{v}")
        if not (os.path.exists(f) and os.path.exists(fn)):
            rb.append(dict(ky_thuat=kt, vung=TEN_VUNG[v], trang_thai="chua_kip")); continue
        z = np.load(f); te = z["te"]; pn = np.load(fn)["p"]; p = z[COT[kt]]
        cn, ck = M.chi_so(y[te], pn), M.chi_so(y[te], p)
        jk = json.loads(str(z["kt"]))
        rb.append(dict(ky_thuat=kt, vung=TEN_VUNG[v], trang_thai="xong", n=len(te), n_don_vi=int(len(np.unique(unit[te]))),
                       ti_le_co_tin_so_sanh=jk.get(f"K{KCHON}_ti_le_cham_co_tin_so_sanh", np.nan),
                       MdAPE_nen=cn["MdAPE"], MdAPE_kt=ck["MdAPE"], dMdAPE=ck["MdAPE"] - cn["MdAPE"], dR2=ck["R2"] - cn["R2"],
                       dPPE10=ck["PPE10"] - cn["PPE10"]))
B = pd.DataFrame(rb)
B.to_csv(S.RES + "s_bo_mot_tinh.csv", index=False, encoding="utf-8-sig")

# ---------- kết luận ----------
T["so_vung_cai_thien"] = np.nan; T["so_vung_xong"] = np.nan; T["ket_luan"] = ""
for kt in KTS:
    bk = B[(B.ky_thuat == kt) & (B.trang_thai == "xong")]
    # Δ trong ±0,01 điểm % = nhiễu làm tròn float32 (S1 không có tin so sánh → đầu ra = E++), không tính là cải thiện
    nv, nc = len(bk), int((bk.dMdAPE < -NHIEU).sum()) if len(bk) else 0
    m = T.ky_thuat == kt
    T.loc[m, "so_vung_xong"] = nv; T.loc[m, "so_vung_cai_thien"] = nc
    T.loc[m, "so_vung_khong_hai"] = int((bk.dMdAPE <= NHIEU).sum()) if len(bk) else 0
    r42 = T[m & (T.seed == "s42")]; r43 = T[m & (T.seed == "s43")]
    xong_a = (r42.trang_thai == "xong").all() and (r43.trang_thai == "xong").all() and len(r42) and len(r43)
    if not xong_a or nv < len(VS):
        kl = "loại (chưa kịp hạn 08:30: " + ("(a) " if not xong_a else "") + (f"(b) {nv}/{len(VS)} vùng" if nv < len(VS) else "") + ")"
    else:
        a42 = bool(r42.dat_a_s42.iloc[0])
        cung_dau = bool((r43.dMdAPE.iloc[0] < 0) and (r43.dR2.iloc[0] > 0))
        dat_b = nc >= 0.6 * len(VS)
        kl = "đạt → gộp vào E+++" if (a42 and cung_dau and dat_b) else \
            "không đạt (" + ", ".join(x for x, ok in [("KTC sau Holm seed 42", a42), ("cùng dấu seed 43", cung_dau),
                                                       (f"≥ 60% vùng ({nc}/{len(VS)})", dat_b)] if not ok) + ")"
    T.loc[m, "ket_luan"] = kl
    log(f"{kt}: {kl}")
T.to_csv(S.RES + "s_bang.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
c = ["ky_thuat", "seed", "trang_thai", "MdAPE_nen", "MdAPE_kt", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "dR2_lo", "dR2_hi", "dPPE10",
     "muc_holm", "dMdAPE_lo_holm", "dMdAPE_hi_holm", "so_vung_cai_thien", "ket_luan"]
log("Bảng geo_s:\n" + T[[x for x in c if x in T]].round(4).to_string(index=False))
if len(B) and (B.trang_thai == "xong").any():
    log("Bỏ-một-tỉnh:\n" + B[B.trang_thai == "xong"].pivot_table(index="vung", columns="ky_thuat", values="dMdAPE").round(2).to_string())

# ---------- kiểm tra (rò rỉ, phép giả) ----------
rk = []
for kt in KTS:
    for cd in ["s42", "s43"] + ["loro"]:
        tens = [f"{cd}_f{k}" for k in range(5)] if cd != "loro" else [f"loro_{v}" for v in VS]
        for ten in tens:
            j = kt_json(kt, ten)
            if j:
                rk.append({k: v for k, v in j.items() if not isinstance(v, (list, dict))})
K = pd.DataFrame(rk)
gia = []
for kt, cot in [("S3", "p_gia"), ("S1", f"gia_K{KCHON}")]:
    p, ok = ghep(kt, "s42", cot); pn, okn = ghep("nen", "s42", "p")
    if ok and okn:
        h = M.hieu(y, p, pn, M.Boot(unit, y), f"phép giả {kt} (giá xáo) − E++"); h.pop("_dd"); gia.append(h)
        log(f"Phép giả {kt} (giá phần học xáo giữa các tin): Δ MdAPE {h['dMdAPE']:+.3f} [{h['dMdAPE_lo']:+.3f}; {h['dMdAPE_hi']:+.3f}], ΔR² {h['dR2']:+.4f}")
K = pd.concat([K, pd.DataFrame(gia).assign(ky_thuat="phep_gia")], ignore_index=True)

# Tin gần trùng: cùng bất động sản đăng lại dưới đơn vị khác có thể thành tin so sánh / cùng ô 50 m. Cờ cho tin chấm: có tin phần học
# khác đơn vị trong 10 m, lệch ln diện tích ≤ 0,02, cùng loại. Δ MdAPE tách theo cờ (seed 42, 5 fold dựng lại đúng như lúc chạy).
XY = b[["X", "Y"]].values.astype(float); UC = pd.factorize(b.unit)[0]; LA = np.log(b.Area.values); DAT = (b["Property Type"] == "Đất").values
co = np.zeros(n, bool)
FOLDS, _ = M.chia(b, y, 42)
from scipy.spatial import cKDTree
for tr, te in FOLDS:
    L = cKDTree(XY[tr]).query_ball_point(XY[te], 10.0)
    for ii, js in enumerate(L):
        if js:
            j = tr[np.asarray(js)]; i = te[ii]
            co[i] = bool(((UC[j] != UC[i]) & (np.abs(LA[j] - LA[i]) <= 0.02) & (DAT[j] == DAT[i])).any())
log(f"Tin gần trùng (seed 42): {co.mean() * 100:.2f}% tin chấm có tin phần học khác đơn vị trong 10 m, cùng diện tích ±2%, cùng loại")
pn, okn = ghep("nen", "s42", "p")
for kt, cot in [("S1", f"p_K{KCHON}"), ("S1", f"idw_K{KCHON}"), ("S3", "p")]:
    p, ok = ghep(kt, "s42", cot)
    if ok and okn:
        for ten_c, mk in [("co_gan_trung", co), ("khong_gan_trung", ~co)]:
            if mk.sum() < 50:
                continue
            h = M.hieu(y[mk], p[mk], pn[mk], M.Boot(unit[mk], y[mk]), f"{kt} {cot} − E++ ({ten_c})"); h.pop("_dd")
            K = pd.concat([K, pd.DataFrame([dict(ky_thuat="gan_trung", n=int(mk.sum()), **h)])], ignore_index=True)
            log(f"  {kt} {cot}, {ten_c} (n = {int(mk.sum()):,}): Δ MdAPE {h['dMdAPE']:+.3f} [{h['dMdAPE_lo']:+.3f}; {h['dMdAPE_hi']:+.3f}], ΔR² {h['dR2']:+.4f}")
K.to_csv(S.RES + "s_kiem_tra.csv", index=False, encoding="utf-8-sig")
la = [c for c in K.columns if ("cung_don_vi" in c or "ngoai_phan_hoc" in c or "vung_bi_bo" in c or c == "don_vi_chung_hoc_cham")]
log("Kiểm rò rỉ (tổng mọi việc, phải = 0): " + ", ".join(f"{c} {int(K[c].fillna(0).sum())}" for c in la))

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
TEN = {"S1": "So sánh bằng attention", "S1_don_gian": "So sánh, trung bình\ntheo khoảng cách", "S3": "Bề mặt giá\nnhiều thang", "S2": "Biểu diễn mạng\nđường học được"}
ds = [k for k in ["S1", "S1_don_gian", "S3", "S2"] if ((T.ky_thuat == k) & (T.trang_thai == "xong")).any()]
fig, ax = plt.subplots(1, 2, figsize=(11, 0.9 * len(ds) + 2.2), gridspec_kw=dict(width_ratios=[3, 1.3]), sharey=True)
for i, k in enumerate(ds):
    for dy, cd, mau in [(-0.15, "s42", "#1f4e79"), (0.15, "s43", "#6baed6")]:
        r = T[(T.ky_thuat == k) & (T.seed == cd) & (T.trang_thai == "xong")]
        if len(r):
            r = r.iloc[0]
            ax[0].errorbar(r.dMdAPE, i + dy, xerr=[[r.dMdAPE - r.dMdAPE_lo], [r.dMdAPE_hi - r.dMdAPE]], fmt="o", color=mau, capsize=4,
                           label={"s42": "Chia fold seed 42", "s43": "Chia fold seed 43"}[cd] if i == 0 else None)
    kb = k if k in KTS else None
    if kb:
        nv = T[T.ky_thuat == kb].so_vung_xong.iloc[0]; nc = T[T.ky_thuat == kb].so_vung_cai_thien.iloc[0]
        ax[1].barh(i, nc, color="#2b8cbe"); ax[1].barh(i, nv - nc, left=nc, color="#d9d9d9")
        ax[1].text(nv + 0.3, i, f"{int(nc)}/{int(nv)}", va="center", fontsize=9)
ax[0].axvline(0, color="grey", lw=1); ax[1].axvline(0.6 * len(VS), color="#c0392b", ls="--", lw=1, label="Ngưỡng 60%")
ax[0].set_yticks(range(len(ds))); ax[0].set_yticklabels([TEN[k] for k in ds]); ax[0].invert_yaxis()
ax[0].set_xlabel("Thay đổi MdAPE so với E++ (điểm %, KTC 95%)\n← tốt hơn")
ax[1].set_xlabel("Số vùng MdAPE giảm\nkhi bỏ hẳn vùng đó"); ax[1].set_xlim(0, len(VS) + 3)
ax[0].legend(fontsize=8, loc="lower right"); ax[1].legend(fontsize=8, loc="lower right")
fig.suptitle("Ba kỹ thuật vị trí cấp căn thêm vào E++ (phần phát triển, 38.480 tin, 18 vùng)", fontsize=11)
fig.tight_layout(); fig.savefig("figures/fig_geo_s_ky_thuat.png", dpi=200); plt.close(fig)
log("Hình: figures/fig_geo_s_ky_thuat.png")

if T[T.ky_thuat == "S1"].ket_luan.iloc[0].startswith("đạt"):
    z = np.load(S.f_du("S1", "s42_f0"))
    if f"mau_dxy_K{KCHON}" in z:
        dxy, w = z[f"mau_dxy_K{KCHON}"], z[f"mau_w_K{KCHON}"]
        fig, ax = plt.subplots(1, 2, figsize=(10, 4.6))
        for i in range(2):
            ww = w[i, 1:]
            sc = ax[i].scatter(dxy[i, :, 0], dxy[i, :, 1], s=30 + 900 * ww, c=ww, cmap="Blues", edgecolor="k", lw=.5, vmin=0)
            ax[i].scatter([0], [0], marker="*", s=250, color="#c0392b", label="Căn cần định giá")
            ax[i].set_title(f"Căn mẫu {i + 1}: trọng số ô \"không so sánh\" {w[i, 0]:.2f}", fontsize=10)
            ax[i].set_xlabel("Đông – tây so với căn (m)"); ax[i].set_ylabel("Bắc – nam so với căn (m)"); ax[i].set_aspect("equal", "datalim")
            plt.colorbar(sc, ax=ax[i], label="Trọng số attention"); ax[i].legend(fontsize=8, loc="upper right")
        fig.suptitle(f"Trọng số attention trên {KCHON} tin so sánh (vị trí tương đối, không ghi tọa độ thật, không ghi giá)", fontsize=10)
        fig.tight_layout(); fig.savefig("figures/fig_geo_s_attention.png", dpi=200); plt.close(fig)
        log("Hình: figures/fig_geo_s_attention.png")
log("s9 xong")

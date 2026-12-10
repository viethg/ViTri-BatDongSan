# geo_m bước 2: tổng hợp results/geo/m_o/*.npz → m_bang.csv (thành phố × n × cách), m_hieu.csv (hiệu theo cặp, KTC, p, Holm 6 phép chính),
#   m_diem_cat.csv (n* mô tả), hình figures/fig_geo_m_duong_cong.png.
# Điểm = trung bình các lần rút; KTC 95%: mỗi lần lặp bootstrap b (cùng trọng số nhóm đơn vị cho mọi lần rút và mọi cách) lấy trung bình
#   các lần rút rồi lấy phân vị 2,5/97,5 (như geo_k). Hiệu theo cặp trên cùng tin chấm cùng lần rút.
# "Tốt nhất(A, B)" chọn theo MdAPE trung bình các lần rút (tập chính) TRƯỚC khi tính KTC → ghi là chọn sau.
# Thiếu ô (đang chạy) → bỏ qua ô đó, ghi rõ số lần rút có được.
import sys, os, glob, re
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import k_lib as K
import m_lib as M

OD = M.OUT + "m_o/"
TEN = {"dn": "Đà Nẵng", "hcm": "TP. HCM", "hn": "Hà Nội"}
CS = ["R2", "MdAPE", "PPE10"]
log = K.Log(M.OUT + "m_log.txt")


def nap_o(tp, N):
    fs = sorted(glob.glob(OD + f"{tp}_n{N}_r*.npz"), key=lambda f: int(re.search(r"_r(\d+)\.npz$", f).group(1)))
    if not fs:
        return None
    Z = [np.load(f) for f in fs]
    o = dict(lap=len(Z), n_bo=np.array([z["n_bo"] for z in Z]), n_cham={m: np.array([z[f"n_cham_{m}"] for z in Z]) for m in M.MAT})
    for c in M.CACH:
        o[c] = {m: np.stack([z[f"met_{c}_{m}"] for z in Z]) for m in M.MAT}
        o[c]["boot"] = np.stack([z[f"boot_{c}"] for z in Z]).astype(np.float64)       # (LAP, 3, B)
    for t in ["vong_B", "vong_C", "k"]:
        o[t] = np.array([float(z[f"ts_{t}"]) for z in Z])
    return o


def hieu(o, a, b):
    d = o[a]["chinh"] - o[b]["chinh"]; bd = (o[a]["boot"] - o[b]["boot"]).mean(0)
    r = {}
    for j, c in enumerate(CS):
        lo, hi = np.percentile(bd[j], [2.5, 97.5])
        r |= {f"d{c}": d[:, j].mean(), f"d{c}_lo": lo, f"d{c}_hi": hi, f"p_{c}": K.p_boot(bd[j]),
              f"d{c}_min": d[:, j].min(), f"d{c}_max": d[:, j].max()}
    for m in ("du", "dv_moi"):
        r[f"dMdAPE_{m}"] = (o[a][m][:, 1] - o[b][m][:, 1]).mean()
    r["so_lan_am_MdAPE"] = int((d[:, 1] < 0).sum())
    return r


bang, hieu_rows, O = [], [], {}
for tp in TEN:
    for N in M.N_LIST:
        o = nap_o(tp, N)
        if o is None:
            continue
        O[(tp, N)] = o
        for c in M.CACH:
            met = o[c]["chinh"]; bm = o[c]["boot"].mean(0)
            row = dict(dich=tp, thanh_pho=TEN[tp], n=N, cach=c, ten_cach=M.TEN_CACH[c], so_lan_rut=o["lap"],
                       n_cham_chinh_tb=o["n_cham"]["chinh"].mean(), n_bo_dang_lai_tb=o["n_bo"].mean(),
                       n_cham_dv_moi_tb=o["n_cham"]["dv_moi"].mean())
            for j, s in enumerate(CS):
                row |= {s: met[:, j].mean(), f"{s}_lo": np.percentile(bm[j], 2.5), f"{s}_hi": np.percentile(bm[j], 97.5),
                        f"{s}_min": met[:, j].min(), f"{s}_max": met[:, j].max()}
            for m in ("du", "dv_moi"):
                for j, s in enumerate(CS):
                    row[f"{s}_{m}"] = o[c][m][:, j].mean()
            row["so_vong_tv"] = np.median(o[f"vong_{c}"]) if c in "BC" else np.nan
            row["k_H1_tv"] = np.median(o["k"]) if c == "A" else np.nan
            bang.append(row)
        md = {c: o[c]["chinh"][:, 1].mean() for c in "AB"}
        tot = "A" if md["A"] <= md["B"] else "B"
        for a, b, ten in [("B", "A", "B − A"), ("C", "A", "C − A"), ("C", "B", "C − B"), ("C", tot, "C − tốt nhất(A, B)")]:
            r = dict(dich=tp, thanh_pho=TEN[tp], n=N, so_sanh=ten, so_lan_rut=o["lap"],
                     tot_nhat=(f"{tot} (chọn sau, theo MdAPE TB)" if ten.startswith("C − tốt") else ""))
            hieu_rows.append(r | hieu(o, a, b))

BG = pd.DataFrame(bang); H = pd.DataFrame(hieu_rows)
H["phep_chinh"] = H.so_sanh.str.startswith("C − tốt") & H.n.isin([200, 1000])
H["p_holm_MdAPE"] = np.nan
pc = H[H.phep_chinh]
if len(pc):
    H.loc[pc.index, "p_holm_MdAPE"] = K.holm(pc.p_MdAPE.values)
    log(f"Holm: {len(pc)}/6 phép chính có đủ dữ liệu")
K.ghi_csv(BG, M.OUT + "m_bang.csv"); K.ghi_csv(H, M.OUT + "m_hieu.csv")

# điểm cắt n* (mô tả): n nhỏ nhất mà B − A < 0 và KTC không chứa 0
dc = []
for tp in TEN:
    h = H[(H.dich == tp) & (H.so_sanh == "B − A")].sort_values("n")
    if h.empty:
        continue
    ok = h[(h.dMdAPE < 0) & (h.dMdAPE_hi < 0)]
    ns = int(ok.n.min()) if len(ok) else None
    sau = h[h.n >= ns] if ns else h.iloc[:0]
    dc.append(dict(dich=tp, thanh_pho=TEN[tp], n_sao=ns if ns else "chưa đạt trong lưới",
                   n_da_co=",".join(str(int(x)) for x in h.n), moi_n_lon_hon_deu_dat=bool(ns and (sau.dMdAPE_hi < 0).all()),
                   dMdAPE_tai_n_sao=float(ok.dMdAPE.iloc[0]) if ns else np.nan))
K.ghi_csv(pd.DataFrame(dc), M.OUT + "m_diem_cat.csv")

# ---------- hình ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
ref = pd.read_csv(M.OUT + "i_tham_chieu.csv")
MAU = {"A": "#2a78d6", "B": "#eb6834", "C": "#1baf7a"}; MK = {"A": "o", "B": "s", "C": "^"}
fig, axs = plt.subplots(1, 3, figsize=(14, 4.8), sharey=True)
for ax, tp in zip(axs, TEN):
    for c in M.CACH:
        t = BG[(BG.dich == tp) & (BG.cach == c)].sort_values("n")
        if t.empty:
            continue
        ax.fill_between(t.n, t.MdAPE_lo, t.MdAPE_hi, color=MAU[c], alpha=0.15, lw=0)
        ax.plot(t.n, t.MdAPE, color=MAU[c], marker=MK[c], ms=7, lw=2, label=M.TEN_CACH[c])
    rr = ref[(ref.dich == tp) & ref.mo_hinh.str.startswith("đầy đủ")]
    if len(rr):
        v = float(rr.MdAPE.iloc[0])
        ax.axhline(v, color="#555555", ls="--", lw=1.2, label="Mô hình học đủ dữ liệu tại chỗ (phường chưa thấy)")
        ax.text(205, v - 0.25, f"{v:.1f}%", color="#555555", va="top", fontsize=9)
    ax.set_xscale("log"); ax.set_xticks(M.N_LIST); ax.set_xticklabels(["200", "500", "1.000", "2.000", "5.000", "20.000"])
    ax.minorticks_off(); ax.grid(axis="y", color="#e5e5e5", lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title(TEN[tp], fontsize=12); ax.set_xlabel("Số giao dịch tại chỗ n (thang log)")
axs[0].set_ylabel("MdAPE (%) — thấp hơn là tốt hơn")
h_, l_ = axs[0].get_legend_handles_labels()
fig.legend(h_, l_, loc="lower center", ncol=4, frameon=False, fontsize=10, bbox_to_anchor=(0.5, -0.02))
fig.suptitle("Thành phố mới: sai số định giá theo số giao dịch tại chỗ (dải mờ = KTC 95%, bootstrap theo nhóm đơn vị)", fontsize=12)
fig.tight_layout(rect=(0, 0.07, 1, 0.95))
os.makedirs("figures", exist_ok=True)
fig.savefig("figures/fig_geo_m_duong_cong.png", dpi=200, bbox_inches="tight")
log(f"m2_tong_hop xong: {len(O)} ô (thành phố × n); bảng {len(BG)} dòng, hiệu {len(H)} dòng")

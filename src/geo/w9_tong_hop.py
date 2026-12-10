# geo_w tổng hợp: gộp các phần đã chạy (results/geo/w_B.csv, w_A.csv, w_A2.csv, w_E.csv, w_C.csv) → results/geo/w_bang.csv;
# áp luật đọc của điểm 491 cho từng số chính → results/geo/w_luat.csv; vẽ figures/fig_geo_w_rung.png. Chạy lại được sau mỗi phần.
# Luật "có phát hiện": (1) KTC 95% bootstrap theo đơn vị không chứa 0; (2) p phép giả < 0,05; (3) cùng dấu ở TP. HCM cũ và ngoài TP. HCM cũ.
#   Hướng nhà: B1 và B2 phải cùng dấu; tỉ lệ trùng cung < 40% thì chỉ đọc B1.
# Chạy: python src/geo/w9_tong_hop.py
import sys, os, json, time
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd

RES = "results/geo/"


def log(*a):
    m = " ".join(str(x) for x in a); print(m, flush=True)
    with open(RES + "w_log.txt", "a", encoding="utf-8") as f:
        f.write(m + "\n")


log(f"\n===== geo_w tổng hợp {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
fs = [f for f in ["w_B.csv", "w_A.csv", "w_A2.csv", "w_A3.csv", "w_E.csv", "w_C.csv"] if os.path.exists(RES + f)]
if not fs:
    log("Chưa có phần nào xong"); sys.exit(0)
R = pd.concat([pd.read_csv(RES + f) for f in fs], ignore_index=True)
R["ghi_chu"] = R.ghi_chu.fillna("")
n_hq = R.ma_hoi_quy.dropna().nunique()
cot = ["phan", "ma", "thuoc_tinh", "so_sanh", "vai", "pham_vi", "n_tin", "n_don_vi", "n_dv_thay_doi", "n_dv_co_ca_hai_muc", "pct", "pct_lo", "pct_hi",
       "p_gia", "beta", "se_cum", "p_cum", "ghi_chu"]
R[cot].to_csv(RES + "w_bang.csv", index=False, encoding="utf-8-sig")
log(f"Đã ghi {RES}w_bang.csv: {len(R)} dòng từ {fs}; tổng số hồi quy thật đã chạy: {n_hq} (mỗi hồi quy kèm 1.000 lần bootstrap và 500 lần xáo)")

CHINH = [("B1_4cung", "tay_dong", "Nhà hướng Tây so với hướng Đông\n(hướng do người đăng tự khai)"),
         ("B2_4cung", "tay_dong", "Nhà hướng Tây so với hướng Đông\n(hướng tính tự động từ bản đồ)"),
         ("A_co500", "thap_500", "Vị trí thấp hơn xung quanh từ 1 m trở lên\n(độ cao bề mặt so với trung vị trong 500 m)"),
         ("E_dien50", "dien_50", "Có đường dây điện cao thế trong 50 m"),
         ("C_metro500", "metro_500", "Trong 500 m quanh ga metro tuyến 1 TP. HCM")]
trung = json.load(open(RES + "w_b_tom_tat.json", encoding="utf-8"))["ti_le_trung"] if os.path.exists(RES + "w_b_tom_tat.json") else np.nan
I = R.set_index(["ma", "ma_so", "pham_vi"])
dau = lambda v: 0 if not np.isfinite(v) else int(np.sign(v))
L = []
for ma, so, nhan in CHINH:
    if (ma, so, "Gộp") not in I.index:
        continue
    g, h, n = I.loc[(ma, so, "Gộp")], I.loc[(ma, so, "TP. HCM cũ")], I.loc[(ma, so, "Ngoài TP. HCM cũ")]
    uoc = bool(np.isfinite(g.pct))
    d1 = uoc and bool(g.pct_lo > 0 or g.pct_hi < 0)
    d2 = uoc and bool(g.p_gia < 0.05)
    d3 = uoc and dau(h.pct) != 0 and dau(h.pct) == dau(n.pct)
    L.append(dict(ma=ma, ma_so=so, nhan=nhan.replace("\n", " "), da_uoc=uoc, n_tin=int(g.n_tin), n_dv_thay_doi=int(g.n_dv_thay_doi),
                  n_dv_co_ca_hai_muc=int(g.n_dv_co_ca_hai_muc), pct=g.pct, pct_lo=g.pct_lo, pct_hi=g.pct_hi, p_gia=g.p_gia,
                  pct_hcm=h.pct, pct_ngoai=n.pct, dk1_ktc_khong_chua_0=d1, dk2_p_gia_duoi_005=d2, dk3_cung_dau_hai_nhom=d3))
L = pd.DataFrame(L)
b1 = L[L.ma == "B1_4cung"]; b2 = L[L.ma == "B2_4cung"]
doc_b2 = bool(np.isfinite(trung) and trung >= 0.40)
cung_dau_huong = bool(len(b1) and len(b2) and dau(b1.pct.iloc[0]) != 0 and dau(b1.pct.iloc[0]) == dau(b2.pct.iloc[0]))
kq, slide = [], []
for r in L.itertuples():
    if not r.da_uoc:
        kq.append("không ước (dưới 50 đơn vị thay đổi bên trong), chỉ báo số đếm"); slide.append("một dòng ở phụ lục 7d"); continue
    dat = r.dk1_ktc_khong_chua_0 and r.dk2_p_gia_duoi_005 and r.dk3_cung_dau_hai_nhom
    if r.ma == "B2_4cung" and not doc_b2:
        kq.append("không đọc (tỉ lệ trùng cung với hướng tự khai < 40%)"); slide.append("một dòng ở phụ lục 7d"); continue
    if r.ma in ("B1_4cung", "B2_4cung") and doc_b2:
        dat = dat and cung_dau_huong
    kq.append("có phát hiện" if dat else "chưa phát hiện")
    slide.append("trang chính (nếu còn thời gian tập nói)" if dat and r.p_gia < 0.01 else "phụ lục" if dat else "một dòng ở phụ lục 7d")
L["ket_luan"] = kq; L["len_slide"] = slide
L["b1_b2_cung_dau"] = np.where(L.ma.isin(["B1_4cung", "B2_4cung"]), cung_dau_huong, np.nan)
L.to_csv(RES + "w_luat.csv", index=False, encoding="utf-8-sig")
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log(f"Tỉ lệ trùng cung B1–B2: {trung:.1%}; B1 và B2 cùng dấu: {cung_dau_huong}")
    log("Luật đọc điểm 491 cho từng số chính:\n" + L[["ma", "n_tin", "n_dv_thay_doi", "pct", "pct_lo", "pct_hi", "p_gia", "pct_hcm", "pct_ngoai",
                                                    "dk1_ktc_khong_chua_0", "dk2_p_gia_duoi_005", "dk3_cung_dau_hai_nhom", "ket_luan"]].round(3).to_string(index=False))

# ---------- hình dạng rừng: mỗi dòng một số chính đã ước ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 17})
vn = lambda v, k=1: f"{v:+.{k}f}".replace(".", ",").replace("-", "−")
V = L[L.da_uoc].reset_index(drop=True)
if len(V):
    nhan = dict((m, t) for m, s, t in CHINH)
    fig, ax = plt.subplots(figsize=(15, 1.75 * len(V) + 3.2))
    ys = np.arange(len(V))[::-1].astype(float)
    for ten, mau, dy, s, lw in [("Gộp", "#1f4e79", 0, 190, 2.6), ("TP. HCM cũ", "#e6550d", .25, 70, 1.2), ("Ngoài TP. HCM cũ", "#31a354", -.25, 70, 1.2)]:
        xs, lo, hi, yy = [], [], [], []
        for i, r in enumerate(V.itertuples()):
            q = I.loc[(r.ma, r.ma_so, ten)]
            if np.isfinite(q.pct):
                xs.append(q.pct); lo.append(q.pct - q.pct_lo); hi.append(q.pct_hi - q.pct); yy.append(ys[i] + dy)
        ax.errorbar(xs, yy, xerr=[lo, hi], fmt="none", ecolor=mau, capsize=4, lw=lw, alpha=.9)
        ax.scatter(xs, yy, color=mau, s=s, zorder=3, label=ten)
    ax.axvline(0, color="k", lw=1.2)
    xmax = max(abs(ax.get_xlim()[0]), abs(ax.get_xlim()[1]))
    ax.set_xlim(-xmax, xmax * 2.5)
    for i, r in enumerate(V.itertuples()):
        ax.text(xmax * 1.05, ys[i], f"{vn(r.pct)}%  [{vn(r.pct_lo)}; {vn(r.pct_hi)}]\n" + f"{r.n_dv_thay_doi:,}".replace(",", ".") + " đơn vị có thay đổi bên trong",
                va="center", ha="left", fontsize=14.5, color="#1f4e79")
    ax.set_yticks(ys, [("★ " if r.ket_luan == "có phát hiện" else "") + nhan[r.ma] for r in V.itertuples()])
    ax.set_ylim(-0.7, len(V) + 0.25)
    ax.set_xticks([t for t in ax.get_xticks() if -xmax <= t <= xmax])
    ax.set_xlabel("% thay đổi giá/m² (so trong cùng đơn vị), chấm và khoảng tin cậy 95%")
    ax.set_title("Giá rao/m² thay đổi bao nhiêu theo từng thuộc tính vị trí\n(so với bất động sản khác trong cùng đơn vị)", fontsize=19)
    ax.legend(loc="upper right", fontsize=13.5, ncol=3)
    ax.grid(axis="x", alpha=.3)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: (f"{v:+.0f}%".replace("-", "−") if abs(v) > 1e-9 else "0%")))
    co_sao = (V.ket_luan == "có phát hiện").any()
    fig.text(0.01, 0.008, "Giá rao, một nguồn tin; đã tính đến diện tích, loại, mặt tiền, chiều dài, số tầng, phòng ngủ, sát hẻm, quãng đi ra đường không phải hẻm.\n"
             + ("★ = có phát hiện theo luật đã ghi trước khi chạy. " if co_sao else "Không dòng nào đạt luật \"có phát hiện\" đã ghi trước khi chạy. ")
             + "Khoảng tin cậy tính lại mẫu 1.000 lần theo đơn vị. Không phải quan hệ nhân quả.", fontsize=12.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig("figures/fig_geo_w_rung.png", dpi=220); plt.close(fig)
    log(f"Đã vẽ figures/fig_geo_w_rung.png ({len(V)} số chính đã ước)")

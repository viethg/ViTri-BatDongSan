"""geo_e E2 — tỉ lệ giá rao / giá đất nhà nước (mô tả, không phải phép thử).
Chạy từ thư mục gốc:  python src/geo/e2_ti_le.py
Trên tin CV khớp ĐÚNG (nn_kieu == chinh_xac): d = ln(giá rao/m²) − ln_gia_nn (giá NN = VT1 mặt tiền đất ở, QĐ 59).
Phân bố theo quận cũ, loại hình, khoảng cách tới biển (kc_bien_m) và tới trung tâm (kc_trung_tam_m) — cột OSM sẵn có.
Lưu ý đọc: giá rao gồm cả nhà trên đất (với loại "Nhà") và tin trong kiệt (giá NN dùng VT1 = mặt tiền) → tỉ lệ không phải
"giá thị trường của đất mặt tiền / giá NN" thuần.
Ra: results/geo/e2_ti_le.csv, figures/fig_geo_e2_ti_le.png
"""
import sys, os
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, ROOT
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

def main():
    b = load_p1(with_osm=True)
    e = pd.read_parquet(ROOT / "results/geo/e_dac_trung.parquet"); assert (e.scope_row.values == b.scope_row.values).all()
    m = (b.tap == "cv").values & (e.nn_kieu.values == "chinh_xac")
    d = pd.DataFrame({"quan": b.quan.values[m], "loai": b.loai.values[m], "kc_bien": b.kc_bien_m.values[m] / 1000,
                      "kc_tt": b.kc_trung_tam_m.values[m] / 1000, "dl": b.y.values[m] - e.ln_gia_nn.values[m]})
    d["ti_le"] = np.exp(d.dl)
    d["kc_bien_nhom"] = pd.cut(d.kc_bien, [0, 0.5, 1, 2, 4, 100], labels=["<0,5", "0,5–1", "1–2", "2–4", "≥4"], include_lowest=True)
    d["kc_tt_nhom"] = pd.cut(d.kc_tt, [0, 2, 4, 7, 12, 100], labels=["<2", "2–4", "4–7", "7–12", "≥12"], include_lowest=True)
    rows = []
    for theo, cot in [("quận cũ", "quan"), ("loại hình", "loai"), ("khoảng cách tới biển (km)", "kc_bien_nhom"), ("khoảng cách tới trung tâm (km)", "kc_tt_nhom")]:
        for k, g in d.groupby(cot, observed=True):
            q = g.ti_le.quantile([.25, .5, .75])
            rows.append(dict(theo=theo, nhom=str(k), n_tin=len(g), ti_le_trung_vi=q[.5], ti_le_p25=q[.25], ti_le_p75=q[.75]))
    rows.append(dict(theo="toàn bộ", nhom="tin khớp đúng", n_tin=len(d), ti_le_trung_vi=d.ti_le.median(), ti_le_p25=d.ti_le.quantile(.25), ti_le_p75=d.ti_le.quantile(.75)))
    T = pd.DataFrame(rows); T.to_csv(ROOT / "results/geo/e2_ti_le.csv", index=False, encoding="utf-8-sig")
    print(T.round(2).to_string(index=False))

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axs = plt.subplots(2, 2, figsize=(11, 7.5))
    vn = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
    for ax, (theo, cot) in zip(axs.ravel(), [("Quận/huyện cũ", "quan"), ("Loại hình", "loai"),
                                               ("Khoảng cách tới biển (km)", "kc_bien_nhom"), ("Khoảng cách tới trung tâm (km)", "kc_tt_nhom")]):
        nhom = [k for k, _ in d.groupby(cot, observed=True)]
        if cot == "quan":
            nhom = list(d.groupby("quan").ti_le.median().sort_values().index)
        data = [d.ti_le[d[cot] == k].values for k in nhom]
        ax.boxplot(data, vert=False, showfliers=False, whis=(5, 95), widths=0.6, medianprops=dict(color="#c0392b", lw=2))
        ax.set_yticks(range(1, len(nhom) + 1)); ax.set_yticklabels([f"{k} (n={len(v):,})".replace("n=" + f"{len(v):,}", "n=" + f"{len(v):,}".replace(",", ".")) for k, v in zip(nhom, data)], fontsize=8)
        ax.set_xscale("log"); ax.xaxis.set_major_formatter(vn); ax.xaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
        ax.set_xticks([0.5, 1, 2, 3, 5, 8]); ax.set_xlim(0.25, 12); ax.axvline(1, color="#777", lw=0.8, ls="--")
        ax.set_title(theo, fontsize=10); ax.grid(alpha=0.25, axis="x")
        ax.set_xlabel("Giá rao / giá đất nhà nước (lần, thang log); hộp 25–75%, râu 5–95%", fontsize=8)
    n_ = f"{len(d):,}".replace(",", ".")
    fig.suptitle(f"Tỉ lệ giá rao (triệu đồng/m²) trên giá đất ở nhà nước vị trí 1 (QĐ 59/2024), Đà Nẵng, {n_} tin khớp đúng tên đường", fontsize=10)
    fig.tight_layout(); fig.savefig(ROOT / "figures/fig_geo_e2_ti_le.png", dpi=220); plt.close(fig)
    print("hinh: figures/fig_geo_e2_ti_le.png")

if __name__ == "__main__":
    main()

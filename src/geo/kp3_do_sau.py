# geo_kp Bước 3: mô tả giá/m² theo nhóm độ sâu tương đối trong khối phố (trên mép, nông, sâu) trong cùng đơn vị (FE đơn vị).
# Dùng lại khung hồi quy w_lib.Khung (biến kiểm soát họ B + gan_hem + A1 + hướng tự khai, bootstrap 1.000 lần theo đơn vị, phép giả 500 lần).
import os, sys, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import r_lib
import numpy as np, pandas as pd
import w_lib

OUT_DIR = "data/interim/geo_kp/"
RES = "results/geo/"
FIG = "figures/"
log = r_lib.Log(RES + "kp_log.txt")


def ve_hinh_do_sau(df_ds):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    sub = df_ds[df_ds["pham_vi"] == "Gộp"].copy()
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    y_pos = np.arange(len(sub))
    pct = sub["pct"].values
    err_lo = pct - sub["pct_lo"].values
    err_hi = sub["pct_hi"].values - pct
    ax.axvline(0, color="#555", ls="--", lw=1)
    ax.errorbar(pct, y_pos, xerr=[err_lo, err_hi], fmt="o", color="#1f4e79", ecolor="#1f4e79", elinewidth=2, capsize=5, ms=7)
    for i, r in sub.reset_index(drop=True).iterrows():
        ax.text(r["pct"], i + 0.19, f"{r['pct']:+.1f}% [{r['pct_lo']:+.1f}; {r['pct_hi']:+.1f}] (p giả {r['p_gia']:.3f})".replace(".", ","),
                ha="center", va="bottom", fontsize=9.5)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(sub["so_sanh"].tolist())
    ax.set_ylim(len(sub) - 0.35, -0.65)
    ax.set_xlim(-22.5, 2.0)
    ax.set_xlabel("Chênh lệch giá/m² so với nhóm trên mép khối ≤ 15 m (%, cùng đơn vị)")
    ax.set_title("Giá/m² theo độ sâu tương đối trong khối phố\n(bộ thứ hai, hiệu ứng cố định đơn vị)")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG + "fig_geo_kp_do_sau.png", dpi=200); plt.close(fig)
    log(f"Đã vẽ {FIG}fig_geo_kp_do_sau.png")


if __name__ == "__main__":
    t0 = time.time()
    log(f"\n===== kp3_do_sau {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
    kh = w_lib.Khung(log)
    kp = pd.read_parquet(OUT_DIR + "kp_chinh.parquet").set_index("listing_id").loc[kh.b.listing_id.values].reset_index()

    in_blk = kp.kp_ngoai_khoi.values == 0
    mep = in_blk & (kp.kp_kc_mep_m.values <= 15.0)
    ben_trong = in_blk & (kp.kp_kc_mep_m.values > 15.0)
    med_sau = float(np.nanmedian(kp.kp_do_sau_td.values[ben_trong]))
    log(f"Tin trong khối: {int(in_blk.sum()):,}; trên mép (≤ 15 m): {int(mep.sum()):,}; bên trong (> 15 m): {int(ben_trong.sum()):,}; "
        f"trung vị độ sâu tương đối bên trong = {med_sau:.4f}")

    nhom = np.full(len(kp), None, dtype=object)
    nhom[mep] = "tren_mep"
    nhom[ben_trong & (kp.kp_do_sau_td.values <= med_sau)] = "nong"
    nhom[ben_trong & (kp.kp_do_sau_td.values > med_sau)] = "sau"
    nhom[~in_blk] = "ngoai_khoi"

    tuong_phan = [
        {"ma_so": "KP1", "so_sanh": "Nông vs. Trên mép (≤ 15 m)", "vai": "mo_ta", "w": {"nong": 1.0}},
        {"ma_so": "KP2", "so_sanh": "Sâu vs. Trên mép (≤ 15 m)", "vai": "mo_ta", "w": {"sau": 1.0}},
        {"ma_so": "KP3", "so_sanh": "Sâu vs. Nông (trong khối)", "vai": "mo_ta", "w": {"sau": 1.0, "nong": -1.0}},
        {"ma_so": "KP4", "so_sanh": "Ngoài khối vs. Trên mép", "vai": "tham_khao", "w": {"ngoai_khoi": 1.0}},
    ]
    # Xóa cache tạm cũ nếu có để luôn chạy mới
    tam = RES + "w_tam_kp_do_sau.csv"
    if os.path.exists(tam):
        os.remove(tam)
    R = kh.chay("KP", "kp_do_sau", "Độ sâu tương đối trong khối phố", nhom, tuong_phan, moc="tren_mep")
    R.to_csv(RES + "kp_do_sau.csv", index=False, encoding="utf-8-sig")
    if os.path.exists(tam):
        os.remove(tam)
    ve_hinh_do_sau(R)
    log(f"kp3 xong ({time.time() - t0:.1f} s) → {RES}kp_do_sau.csv")

# geo_n bổ sung: bảng tình huống "đường đã có giao dịch" (chia ngẫu nhiên) từ OOF của n5; bootstrap 1.000 lần theo nhóm đơn vị, seed 42.
# Nối phần f vào results/geo/n_bang_slide.csv (xóa phần f cũ trước); ghi results/geo/n6_ngau_nhien.csv. Chạy sau n5_ngau_nhien.py.
import sys
sys.path.insert(0, "src/geo")
from n_lib import *

log = Log(KQ / "n_log.txt")
log(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | n6_bang_ngau_nhien =====")
T = pd.read_csv(KQ / "n_bang_slide.csv"); T = T[T.phan != "f"]
CAU = {"dn": ("L1", "L3", "geo_a (V6_PARAMS): L1 = L0 + mức giá khu vực; L3 = L1 + tọa độ + OSM"),
       "hcm": ("K1", "K5", "geo_g (PARAMS_V4): K1 = L0 + mức giá khu vực; K5 = K1 + tọa độ đơn vị + OSM + co_gan_bien"),
       "hn": ("K1", "K5", "geo_g (PARAMS_V4): K1 = L0 + mức giá khu vực; K5 = K1 + tọa độ đơn vị + OSM + co_gan_bien")}
LUA = {"dn": "fold_ngau_nhien của results/w2/folds_p1.parquet (5 fold, greedy theo nhóm tài sản, seed 42)",
       "hcm": "greedy_folds(nhóm tài sản, 5, seed 42) trên phần CV (dựng như Đà Nẵng)", "hn": "greedy_folds(nhóm tài sản, 5, seed 42) trên phần CV (dựng như Đà Nẵng)"}
ROWS = []
for ma, (a, c, mo) in CAU.items():
    f = {k: KQ / f"n_oof/n5_{ma}_{k}__ngau_nhien.parquet" for k in (a, c)}
    if not all(p.exists() for p in f.values()):
        log(f"  {ma}: thiếu OOF → bỏ qua"); continue
    b = NAP[ma](); t0 = time.time()
    P = {k: b.doc(str(p.relative_to(ROOT))) for k, p in f.items()}
    M, H = boot(b.df.y.values, b.df.dien_tich.values, b.cum("S1"), P, [(c, a)])
    h = H[(c, a)]
    for k in (a, c):
        ROWS.append(dict(phan="f", bo=ma, tinh_huong="S0", ten_tinh_huong="đường đã có giao dịch (chia ngẫu nhiên)", muc_pct=100.0, chi_tieu=k,
                         mo_ta=mo, trang_thai="đo", **M[k], nguon=str(f[k].relative_to(ROOT)).replace("\\", "/"), ghi_chu=f"lần chia: {LUA[ma]}; KTC theo nhóm đơn vị"))
    ROWS.append(dict(phan="f", bo=ma, tinh_huong="S0", ten_tinh_huong="đường đã có giao dịch (chia ngẫu nhiên)", muc_pct=100.0, chi_tieu=f"{c} − {a}",
                     mo_ta="thêm tọa độ + OSM", trang_thai="đo", **h, doc_MdAPE=doc_ktc(h["dMdAPE_lo"], h["dMdAPE_hi"]),
                     nguon=f"{f[c].relative_to(ROOT)} ; {f[a].relative_to(ROOT)}".replace("\\", "/"), ghi_chu="hiệu tiền = hiệu hai trung vị"))
    log(f"  {ma}: {a} MdAPE {M[a]['MdAPE']:.2f}% [{M[a]['MdAPE_lo']:.2f}; {M[a]['MdAPE_hi']:.2f}] PPE10 {M[a]['PPE10']:.1f} tiền {M[a]['tien']:.0f}; "
        f"{c} MdAPE {M[c]['MdAPE']:.2f}% PPE10 {M[c]['PPE10']:.1f} tiền {M[c]['tien']:.0f}; Δ MdAPE {h['dMdAPE']:+.2f} [{h['dMdAPE_lo']:+.2f}; {h['dMdAPE_hi']:+.2f}], "
        f"Δ PPE10 {h['dPPE10']:+.2f} [{h['dPPE10_lo']:+.2f}; {h['dPPE10_hi']:+.2f}], Δ tiền {h['dtien']:+.0f} [{h['dtien_lo']:+.0f}; {h['dtien_hi']:+.0f}] ({time.time() - t0:.0f} giây)")
# mốc: OOF chia ngẫu nhiên đã có (tuần 2, PARAMS_V4; cột V2/V4 có thêm co_gan_bien, co_khu_do_thi) — chỉ để đặt cạnh, không dùng trong bảng
b = NAP["dn"]()
for tag in ["v2", "v4", "v6", "w6_7e"]:
    d = diem(b.df.y.values, b.doc(f"results/w2/oof_p1/{tag}__fold_ngau_nhien.parquet"), b.df.dien_tich.values)
    log(f"  mốc tuần 2–4 ({tag}, fold_ngau_nhien): MdAPE {d['MdAPE']:.2f}%, PPE10 {d['PPE10']:.1f}%, tiền {d['tien_md']:.0f} triệu")
R = pd.DataFrame(ROWS); ghi_csv(R, KQ / "n6_ngau_nhien.csv")
OUT = pd.concat([T, R], ignore_index=True); ghi_csv(OUT, KQ / "n_bang_slide.csv")
log(f"  Ghi n_bang_slide.csv: {len(OUT)} dòng (phần f: {len(R)}). Xong n6.")

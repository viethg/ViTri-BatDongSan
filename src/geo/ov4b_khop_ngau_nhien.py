# geo_ov D1, kiểm thêm (ngoài giao việc, chỉ để đọc đúng số khớp): kiểm tay cho thấy nhiều cặp khớp trong 50 m là hai cơ sở khác nhau.
# Phép giả: dịch toàn bộ điểm OSM 300 m theo 8 hướng (giữ mật độ khu vực), ghép lại cùng nhóm, một–một, 50 m → số khớp ngẫu nhiên kỳ vọng.
# Độ đầy đủ sau trừ khớp ngẫu nhiên = (khớp thật − khớp giả trung bình) / số Overture. Không thay số chính của D1; ghi cạnh để đọc.
# Chạy: python src/geo/ov4b_khop_ngau_nhien.py → results/geo/ov_d1_khop_gia.csv, log ov4_log.txt
import sys
sys.path.insert(0, "src/geo")
from ov_lib import *
import geopandas as gpd, shapely

log = Log(KQ / "ov4_log.txt")
log(f"\n===== ov4b khớp ngẫu nhiên {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
SRC = open(ROOT / "src/geo/ov4_day_du.py", encoding="utf-8").read()
exec(SRC[SRC.index("def vung("):SRC.index("def thong_ke(")])          # dùng lại đúng các hàm vung, gan_vung, osm_tp, overture_tp, ghep

BL = pd.read_csv(KQ / "ov_bang_loai.csv")
NGUON_OSM = "OpenStreetMap"
HUONG = [(np.cos(a), np.sin(a)) for a in np.arange(8) * np.pi / 4]
rows = []
for tp, ten in [("dn", "Đà Nẵng"), ("hcm", "TP. HCM cũ")]:
    w, crs = vung(tp)
    O = gan_vung(osm_tp(tp), w, crs)
    V = overture_tp(BL, w, crs, log, ten)
    Vd = V[V.nhom.notna() & ~V.tu_osm].reset_index(drop=True)
    for g in list(NHOM7) + ["tat_ca"]:
        nh = list(NHOM7) if g == "tat_ca" else [g]
        that, gia = 0, np.zeros(len(HUONG))
        for gg in nh:
            a = Vd[Vd.nhom == gg][["x", "y"]].values; b = O[O.nhom == gg][["x", "y"]].values
            that += int((ghep(a, b, 50) >= 0).sum())
            for h, (dx, dy) in enumerate(HUONG):
                gia[h] += int((ghep(a, b + np.array([dx, dy]) * 300, 50) >= 0).sum())
        n_ov = int(Vd.nhom.isin(nh).sum())
        rows.append(dict(tp=ten, nhom=g, ten_nhom=TEN_NHOM7.get(g, "Cả 7 nhóm"), n_overture=n_ov, n_osm=int(O.nhom.isin(nh).sum()), khop_that=that,
                         khop_gia_tb=gia.mean(), khop_gia_min=gia.min(), khop_gia_max=gia.max(),
                         day_du=that / n_ov, day_du_tru_gia=(that - gia.mean()) / n_ov))
        r = rows[-1]
        log(f"  {ten:11s} {r['ten_nhom']:28s} khớp thật {that:5,} | khớp khi dịch 300 m: TB {gia.mean():7,.0f} [{gia.min():,.0f}–{gia.max():,.0f}] | "
            f"đầy đủ {r['day_du']:.1%} → trừ ngẫu nhiên {r['day_du_tru_gia']:.1%}")
ghi_csv(pd.DataFrame(rows), KQ / "ov_d1_khop_gia.csv")
log("đã ghi results/geo/ov_d1_khop_gia.csv")

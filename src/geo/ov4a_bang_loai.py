# geo_ov D1: bảng chuyển loại Overture (taxonomy.primary, bản 2026-11-18.0) ↔ thẻ OSM cho 7 nhóm. Ghi TRƯỚC khi ghép (không sửa sau khi thấy số).
# Luật theo cây phân loại (taxonomy.hierarchy); liệt kê mọi loại có mặt ở khung Đà Nẵng ∪ TP. HCM cũ. Chỉ dùng loại chính (không dùng loai_phu).
# Chạy: python src/geo/ov4a_bang_loai.py → results/geo/ov_bang_loai.csv
import sys
sys.path.insert(0, "src/geo")
from ov_lib import *
import duckdb


def luat(cay, lc):
    """(nhóm, thẻ OSM, lý do) hoặc None. cay: danh sách nút từ gốc đến lá."""
    s = ">".join(cay)
    has = lambda *n: all(x in cay for x in n)
    # 1. chợ
    if cay[:2] == ["shopping", "market"]:
        return "cho", "amenity=marketplace", "shopping>market và nhánh con (chợ, chợ đêm, chợ nông sản)"
    # 2. trường (không gồm trường chuyên ngành: ngoại ngữ, lái xe, nghệ thuật… — OSM gắn thẻ khác, không thuộc nhóm giao_duc)
    if has("place_of_learning", "school"):
        return "truong", ("amenity=kindergarten" if lc == "preschool" else "amenity=school"), "education>place_of_learning>school và nhánh con"
    if lc == "college_university" or (has("place_of_learning", "college_university")):
        return "truong", "amenity=university", "college_university"
    if lc == "day_care_preschool":
        return "truong", "amenity=kindergarten", "nhà trẻ, mầm non (OSM Việt Nam gắn amenity=kindergarten)"
    # 3. bệnh viện, phòng khám
    if cay[:2] == ["health_care", "hospital"]:
        return "benh_vien_phong_kham", "amenity=hospital", "health_care>hospital và nhánh con"
    if cay[:2] in (["health_care", "outpatient_care_facility"], ["health_care", "specialized_medical_facility"]):
        if has("dental_clinic"):
            return "benh_vien_phong_kham", "amenity=dentist", "phòng khám nha khoa"
        if lc == "doctors_office":
            return "benh_vien_phong_kham", "amenity=doctors", "phòng mạch bác sĩ"
        return "benh_vien_phong_kham", "amenity=clinic", "cơ sở khám ngoại trú / chuyên khoa"
    # 4. siêu thị, cửa hàng tiện lợi (bản này không có loại supermarket riêng; siêu thị nằm trong grocery_store)
    if lc == "convenience_store" or cay[:2] == ["shopping", "convenience_store"]:
        return "sieu_thi_chtl", "shop=convenience", "cửa hàng tiện lợi"
    if has("food_and_beverage_store", "grocery_store"):
        return "sieu_thi_chtl", "shop=convenience", "grocery_store gồm tạp hóa và siêu thị (OSM Việt Nam gắn tạp hóa là shop=convenience)"
    if lc == "shopping_mall":
        return "sieu_thi_chtl", "shop=mall", "trung tâm thương mại"
    if lc == "department_store":
        return "sieu_thi_chtl", "shop=department_store", "cửa hàng bách hóa"
    # 5. ngân hàng, ATM
    if has("financial_service", "bank_or_credit_union"):
        return "ngan_hang_atm", "amenity=bank", "bank_or_credit_union và nhánh con"
    if lc == "atm":
        return "ngan_hang_atm", "amenity=atm", "ATM"
    # 6. quán ăn, cà phê (gồm quán bar, pub vì cùng cột an_uong của OSM)
    if cay[:2] == ["food_and_drink", "restaurant"]:
        return "an_uong", ("amenity=fast_food" if lc == "fast_food_restaurant" else "amenity=restaurant"), "food_and_drink>restaurant và nhánh con"
    if lc in ("diner",):
        return "an_uong", "amenity=restaurant", "quán ăn bình dân"
    if lc == "fast_food_restaurant":
        return "an_uong", "amenity=fast_food", "đồ ăn nhanh"
    if lc == "food_court":
        return "an_uong", "amenity=food_court", "khu ẩm thực"
    if lc in ("cafe", "coffee_shop", "tea_room", "bubble_tea_shop"):
        return "an_uong", "amenity=cafe", "quán cà phê, trà, trà sữa"
    if cay[:3] == ["food_and_drink", "alcoholic_beverage_venue", "bar"]:
        return "an_uong", ("amenity=pub" if lc == "pub" else "amenity=bar"), "quán bar, pub"
    # 7. công viên (không gồm sân chơi, công viên nước, vườn quốc gia: OSM gắn thẻ khác)
    if lc == "park":
        return "cong_vien", "leisure=park", "công viên"
    return None


if __name__ == "__main__":
    out = KQ / "ov_bang_loai.csv"
    assert not out.exists(), "bảng đã ghi; không ghi đè (sửa thì ghi lý do và đổi tên file)"
    c = duckdb.connect(); c.sql("SET memory_limit='1.5GB'; SET threads=2;")
    F = OV_FILE.as_posix()
    d = c.sql(f"""SELECT loai_chinh, any_value(loai_cay) cay,
                  count(*) FILTER (WHERE lon BETWEEN 107.8 AND 108.35 AND lat BETWEEN 15.9 AND 16.2) n_dn_khung,
                  count(*) FILTER (WHERE lon BETWEEN 106.33 AND 107.05 AND lat BETWEEN 10.12 AND 11.18) n_hcm_khung
                  FROM read_parquet('{F}') WHERE loai_chinh IS NOT NULL AND
                  ((lon BETWEEN 107.8 AND 108.35 AND lat BETWEEN 15.9 AND 16.2) OR (lon BETWEEN 106.33 AND 107.05 AND lat BETWEEN 10.12 AND 11.18))
                  GROUP BY loai_chinh""").df()
    rows = []
    for _, r in d.iterrows():
        k = luat(list(r.cay), r.loai_chinh)
        if k:
            rows.append(dict(nhom=k[0], ten_nhom=TEN_NHOM7[k[0]], loai_overture=r.loai_chinh, cay=">".join(r.cay), the_osm=k[1], ly_do=k[2],
                             n_dn_khung=int(r.n_dn_khung), n_hcm_khung=int(r.n_hcm_khung)))
    T = pd.DataFrame(rows).sort_values(["nhom", "n_hcm_khung"], ascending=[True, False])
    ghi_csv(T, out)
    print(f"{len(T)} loại Overture → 7 nhóm; số điểm khung (DN, HCM) theo nhóm:")
    print(T.groupby("ten_nhom")[["n_dn_khung", "n_hcm_khung"]].sum().to_string())

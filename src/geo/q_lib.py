# geo_q: hằng số và hàm chung (giao việc docs/giao_viec/20261206_geo_q.md; decision_log điểm 471–474).
# Bộ Kaggle: KHÔNG đọc Description và 4 cột người đăng. Không in dữ liệu từng tin.
import os, json, time, unicodedata
import numpy as np, pandas as pd

GOC_DL = "data/interim/geo_q/"
RES = "results/geo/"
PBF = "data/external/osm_vin/vietnam-261128.osm.pbf"
PBF_MD5 = "71d560aa2fc71e87908af6272b571be6"
UTM = 32648
SEED = 42
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()

# Tỉnh (nhãn Province) có ≥ 1.500 tin có tọa độ (đếm 06/12, điểm 471): 12 nhãn.
# Lãnh thổ hợp lệ của mỗi nhãn = tỉnh mới sau sáp nhập 01/07/2025 (gộp các tỉnh cũ, đa giác Kontur 2023).
LANH_THO = {
    "tp-ho-chi-minh": ["Thành phố Hồ Chí Minh", "Tỉnh Bình Dương", "Tỉnh Bà Rịa - Vũng Tàu"],
    "binh-duong": ["Thành phố Hồ Chí Minh", "Tỉnh Bình Dương", "Tỉnh Bà Rịa - Vũng Tàu"],
    "ba-ria-vung-tau": ["Thành phố Hồ Chí Minh", "Tỉnh Bình Dương", "Tỉnh Bà Rịa - Vũng Tàu"],
    "dong-nai": ["Tỉnh Đồng Nai", "Tỉnh Bình Phước"],
    "binh-phuoc": ["Tỉnh Đồng Nai", "Tỉnh Bình Phước"],
    "dak-lak": ["Tỉnh Đăk Lăk", "Tỉnh Phú Yên"],
    "ha-noi": ["Thành phố Hà Nội"],
    "lam-dong": ["Tỉnh Lâm Đồng", "Tỉnh Đăk Nông", "Tỉnh Bình Thuận"],
    "khanh-hoa": ["Tỉnh Khánh Hòa", "Tỉnh Ninh Thuận"],
    "tay-ninh": ["Tỉnh Tây Ninh", "Tỉnh Long An"],
    "hai-phong": ["Thành phố Hải Phòng", "Tỉnh Hải Dương"],
    "quang-ninh": ["Tỉnh Quảng Ninh"],
}
HCM_CU = "Thành phố Hồ Chí Minh"
# Trung tâm tỉnh (B4, kc_trung_tam): tỉnh lỵ trước 07/2025, tìm nút OSM place=city/town theo tên (chốt trước khi chạy).
# TP. HCM cũ giữ Chợ Bến Thành như kg5/geo_c.
TINH_LY = {
    "Thành phố Hồ Chí Minh": "chợ bến thành", "Tỉnh Bình Dương": "thủ dầu một", "Tỉnh Bà Rịa - Vũng Tàu": "bà rịa",
    "Tỉnh Đồng Nai": "biên hòa", "Tỉnh Bình Phước": "đồng xoài", "Tỉnh Đăk Lăk": "buôn ma thuột", "Tỉnh Phú Yên": "tuy hòa",
    "Thành phố Hà Nội": "hà nội", "Tỉnh Lâm Đồng": "đà lạt", "Tỉnh Đăk Nông": "gia nghĩa", "Tỉnh Bình Thuận": "phan thiết",
    "Tỉnh Khánh Hòa": "nha trang", "Tỉnh Ninh Thuận": "phan rang - tháp chàm", "Tỉnh Tây Ninh": "tây ninh", "Tỉnh Long An": "tân an",
    "Thành phố Hải Phòng": "hải phòng", "Tỉnh Hải Dương": "hải dương", "Tỉnh Quảng Ninh": "hạ long",
}
BO_HIGHWAY = {"proposed", "construction", "platform", "raceway", "abandoned", "razed", "bus_stop", "elevator", "corridor"}
LON = {"trunk", "primary", "secondary", "tertiary"}
RANK = {"motorway": 6, "trunk": 6, "motorway_link": 6, "trunk_link": 6, "primary": 5, "primary_link": 5, "secondary": 4, "secondary_link": 4,
        "tertiary": 3, "tertiary_link": 3, "residential": 2, "unclassified": 2, "living_street": 1, "service": 1, "track": 1, "path": 1,
        "footway": 1, "pedestrian": 1, "steps": 1, "cycleway": 1, "road": 2}
HEM = r"(?i)^(hẻm|kiệt|ngõ|ngách|hxh)\b"


def ma_vung(ten_kontur):
    """Mã ngắn không dấu cho tỉnh cũ (dùng trong tên file)."""
    s = unicodedata.normalize("NFD", ten_kontur.replace("Thành phố ", "").replace("Tỉnh ", ""))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d").replace("Đ", "D")
    return "".join(ch for ch in s.lower() if ch.isalnum())


def ghi_pq(df, f):
    df.to_parquet(f + ".tmp.parquet"); os.replace(f + ".tmp.parquet", f)


def ram_cho(log=print, nguong_gb=1.5):
    import psutil
    while psutil.virtual_memory().available / 2**30 < nguong_gb:
        log(f"RAM trống {psutil.virtual_memory().available / 2**30:.2f} GB < {nguong_gb} GB → chờ 5 phút ({time.strftime('%H:%M')})")
        time.sleep(300)


class Log:
    def __init__(s, f):
        s.f = open(f, "a", encoding="utf-8")
    def __call__(s, *a):
        m = " ".join(str(x) for x in a)
        print(m, flush=True); s.f.write(m + "\n"); s.f.flush()

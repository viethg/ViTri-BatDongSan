"""Danh sách đặc trưng dùng chung cho mọi script mô hình (một chỗ duy nhất; trước 11/11/2026 chép lặp ở 6 script).
Tên cột là cột của eval_lib.load_base(). Đổi danh sách ở đây là đổi cho mọi script, nên ghi lại vào decision_log.md.
"""

# 13 cờ bóc bằng regex từ tiêu đề/mô tả (src/lib/regex_extract.py)
FLAGS = ["co_kiet", "co_mat_tien", "co_lo_goc", "co_2_mat_tien", "co_cap4", "co_so", "co_oto", "co_kinh_doanh",
         "co_gan_bien", "co_noi_that", "co_dang_thue", "co_khu_do_thi", "co_can_gap"]

# Số phòng (gốc trước, regex bổ sung)
PHONG = ["bedroom_count", "bathroom_count"]

# Đặc trưng số cốt lõi (gốc + regex): ln diện tích, đất/nhà, mặt tiền/√diện tích (không log), ln độ rộng đường, số tầng, số phòng
CORE = ["ln_area", "la_dat", "mt_tren_can_dt", "ln_road", "floor_count"] + PHONG

# Biến phân loại (LightGBM dùng kiểu category)
CAT = ["loai", "huong"]

# Bộ đặc trưng bảng của mô hình mốc M6 (cũng là phần bảng của M7–M9, ảnh, tọa độ, độ vững OSM, độ nhạy diện tích sàn)
TAB = CORE + FLAGS + CAT + ["thang_idx"]

# Chỉ cột gốc (hậu tố _g/_goc = không có regex), dùng cho M5
GOC = ["ln_area", "la_dat", "mt_tren_can_dt_g", "ln_road_g", "floor_count_goc", "bedroom_count_goc", "bathroom_count_goc"]
M5 = GOC + ["loai", "thang_idx"]


# =====================================================================================================
# PROTOCOL bản 1, mục 2.1 (thêm 12/11/2026, giai đoạn 2). Tên cột là cột của eval_lib.load_p1().
# Mỗi bậc thêm đúng một thứ so với bậc trước. LOC = True: thêm mức giá khu vực (quận, phường, đơn vị) tính trong fold.
# =====================================================================================================
FLAGS_P1 = FLAGS + ["co_toa_can_ho"]          # cờ đặc trưng (đầu vào); co_toa_can_ho: tiêu đề, nhóm nhà (regex_extract.toa_can_ho); giữ: đọc 10 tin, 10/10 đúng (results/w2/audit/p1_toa_can_ho_doc.txt)
XY = ["x", "y_utm"]                            # tọa độ đơn vị, data/interim/unit_xy_p1.parquet
# Cột OSM: mọi cột của data/interim/listing_osm_features_p1.parquet trừ scope_row, id (53 cột)
OSM_P1 = [
    'n_giao_duc_500m', 'n_giao_duc_1000m', 'n_y_te_500m', 'n_y_te_1000m', 'n_cho_sieu_thi_500m', 'n_cho_sieu_thi_1000m',
    'n_an_uong_500m', 'n_an_uong_1000m', 'n_tai_chinh_500m', 'n_tai_chinh_1000m', 'n_du_lich_500m', 'n_du_lich_1000m',
    'n_giai_tri_500m', 'n_giai_tri_1000m', 'n_ton_giao_500m', 'n_ton_giao_1000m', 'n_cua_hang_500m', 'n_cua_hang_1000m',
    'n_poi_500m', 'kc_truong_m', 'kc_benh_vien_m', 'kc_cho_m', 'kc_bien_m', 'kc_song_m',
    'kc_mat_nuoc_m', 'kc_bai_tam_m', 'kc_san_bay_m', 'kc_trung_tam_m', 'dai_duong_250m_km', 'dai_duong_500m_km',
    'n_cong_trinh_250m', 'ti_le_phu_cong_trinh_250m', 'n_cong_trinh_500m', 'ti_le_phu_cong_trinh_500m', 'dt_cong_trinh_tv_500m', 'ti_le_dat_dan_cu_500m',
    'ti_le_dat_thuong_mai_500m', 'ti_le_dat_cong_nghiep_500m', 'ti_le_dat_xanh_500m', 'kc_bien_m_min', 'kc_song_m_min', 'kc_trung_tam_m_min',
    'kc_bai_tam_m_min', 'kc_truong_m_min', 'kc_cho_m_min', 'ti_le_phu_cong_trinh_250m_dolech', 'n_poi_500m_dolech', 'cap_duong',
    'chieu_dai_don_vi_m', 'so_diem', 'dt_phuong_km2', 'mat_do_dan_so', 'dac_trung_muc_phuong',
]
# Cột ảnh v5 (giai đoạn 3, bước 0b, 12/11/2026; results/w2/log_p1_sat_cols.txt): chỉ biến thể đã khai báo ở PROTOCOL 2.1.
# Bảng data/interim/sat/listing_sat_p1.parquet có 71 cột ảnh (không tính scope_row, id, dac_trung_muc_phuong trùng với OSM_P1).
SAT_IDX = [   # 23 chỉ số: 19 chỉ số phổ Sentinel-2 + 4 địa hình
    's2_ndvi_150m', 's2_ndvi_500m', 's2_ndvi_1500m', 's2_ndbi_150m', 's2_ndbi_500m', 's2_ndbi_1500m',
    's2_mndwi_150m', 's2_mndwi_500m', 's2_mndwi_1500m', 's2_do_sang_150m', 's2_do_sang_500m', 's2_do_sang_1500m',
    's2_ti_le_xay_dung_150m', 's2_ti_le_xay_dung_500m', 's2_ti_le_xay_dung_1500m', 's2_ti_le_nuoc_150m', 's2_ti_le_nuoc_500m', 's2_ti_le_nuoc_1500m',
    's2_ndvi_dolech_500m', 'do_cao_m', 'do_cao_tb_500m', 'do_cao_so_voi_1500m', 'do_doc_tb_500m',
]
SAT_PCA = [f"pc{i:02d}_tb" for i in range(32)]   # 32 thành phần PCA của SSL4EO-S12, cửa sổ 2,24 km, trung bình các điểm của đơn vị
SAT_P1 = SAT_IDX + SAT_PCA                       # 55 cột
# Bỏ khỏi v5 (ngoài biến thể khai báo): độ lệch chuẩn và giá trị nhỏ nhất của 8 thành phần PCA đầu giữa các điểm của đơn vị
SAT_BO = [f"pc{i:02d}_dl" for i in range(8)] + [f"pc{i:02d}_min" for i in range(8)]

V0 = ["ln_area", "loai"]                       # hồi quy tuyến tính: ln diện tích × loại hình
V1 = GOC + ["loai", "thang_idx"]               # cột gốc đã làm sạch (mặt tiền gốc làm chiều sâu < 3 m coi là trống) + tháng đăng; + mức giá khu vực
V2 = CORE + FLAGS_P1 + ["loai", "huong", "thang_idx"]   # v1 + hợp nhất gốc → regex (PROTOCOL 3.1) + cờ từ mô tả + hướng nhà
V3 = V2 + XY
V4 = V3 + OSM_P1                               # OSM đưa thẳng vào mô hình
V5 = V4 + SAT_P1
LADDER = {
    "v0": dict(cols=V0, model="tuyen_tinh", loc=False),
    "v1": dict(cols=V1, model="lightgbm", loc=True),
    "v2": dict(cols=V2, model="lightgbm", loc=True),
    "v3": dict(cols=V3, model="lightgbm", loc=True),
    "v4": dict(cols=V4, model="lightgbm", loc=True),
    "v5": dict(cols=V5, model="lightgbm", loc=True),
}
CAT_P1 = ["loai", "huong"]                     # kiểu category cho LightGBM

# Cờ chất lượng (PROTOCOL 1.7): KHÔNG LÀ ĐẦU VÀO MÔ HÌNH. Chỉ dùng để thử "bỏ tin có cờ khi học", báo sai số theo nhóm, chọn tin gán nhãn.
# nghi_can_ho bỏ khỏi danh sách (quyết định người dùng 12/11/2026, giai đoạn 3: đọc 10 tin, 0/10 là căn hộ; cột vẫn còn trong tab_features_p1).
QUALITY_FLAGS = ["gia_m2_bien", "nhieu_so_m2",                    # results/w2/flags_p1.parquet
                 "nghi_duong_rong", "mat_tien_goc_sau_lt3"]       # data/interim/tab_features_p1.parquet
for _v in LADDER.values():
    assert not set(_v["cols"]) & set(QUALITY_FLAGS), "cờ chất lượng không được là đầu vào"
    assert len(_v["cols"]) == len(set(_v["cols"])), "trùng tên cột trong một bậc"
    assert "nghi_can_ho" not in _v["cols"]

# ---------- v6 (giai đoạn 4, 12/11/2026): bậc cuối = v4 + tham số tinh chỉnh (cấu hình v6_thu_24, results/w2/p1_v6_chon.json) ----------
# Đặt ngoài LADDER để src/w2/p1_ladder.py (giai đoạn 3) chạy lại vẫn ra đúng v0–v5. Đây là cấu hình sẽ chấm trên tập kiểm tra cuối (PROTOCOL 1.8).
V6 = V4                                        # có co_toa_can_ho (cấu hình được chọn giữ cờ)
V6_PARAMS = dict(n_estimators=2000, learning_rate=0.01, num_leaves=63, min_child_samples=30, subsample=0.7, subsample_freq=1,
                 colsample_bytree=0.8, reg_lambda=1.0, random_state=42, n_jobs=8, verbose=-1)

# Gói bằng chứng tuần 2 (PROTOCOL bản 1, giai đoạn 1–4; 12/11/2026)

**Mục đích.** Mỗi hình và bảng đưa vào báo cáo tuần 2 trỏ về một file nguồn, hoặc một dòng của sổ kết quả `results/w2/registry.csv` (run_id). Đây là yêu cầu của PROTOCOL mục 0.

**Phạm vi.**
- Mọi số mô hình chỉ tính trên **phần CV** của `df_scope_p1` (43.187 tin).
- Tập kiểm tra cuối (8.324 tin, `W2/eval/lockbox_ids.csv`) **chưa được dự đoán hay chấm**.
- Số liệu dữ liệu (phễu, phân bố, tương quan) tính trên toàn bộ `df_scope_p1` (51.511 tin).

**Cách đọc.**
- "Kịch bản chính" = đơn vị chưa thấy (đường × phường), lần chia s42.
- KTC = khoảng tin cậy 95%, bootstrap 1.000 lần theo nhóm đơn vị; riêng phường chưa thấy lấy mẫu lại theo phường.
- Hình: PNG 220 dpi trong `figures/`. Số vẽ hình nằm trong file `results/w2/fig_p1_*.csv` cùng tên.
- **Tra run_id:** lọc `registry.csv` theo cột `bac` (bậc) và `lan_chia` (lần chia). Mỗi dòng trỏ tới file OOF (`results/w2/oof_p1/*.parquet`) kèm md5 đầu vào (file `.json` cùng tên).
- md5 của mọi file dữ liệu: `results/w2/manifest_p1.csv`.
- Chi tiết từng mục: `results_summary.md` mục U (giai đoạn 1), V (giai đoạn 2), W (giai đoạn 3), X (giai đoạn 4).

---

## 1. Dữ liệu và phễu (giai đoạn 1–2; không có mô hình nên không có run_id)

### 1.1 `figures/fig_p1_nguong_gia.png`: chọn ngưỡng giá/m²
- **Nội dung:** histogram ln(giá/m²) trên 100.934 tin sau bước 4, có vạch đánh dấu ba cách lọc: p1/p99 theo loại hình, hàng rào IQR, và ngưỡng chọn [0,5; 1.500] triệu/m².
- **Nguồn:** `src/w2/p1_build_scope.py`; `results/w2/p1_so_sanh_nguong.csv`; mẫu đọc `results/w2/audit/p1_iqr_doc.txt`; `results_summary.md` U2.
- **Kết luận:**
  - p1–p99 và hàng rào IQR đặt vạch ở giữa phần thân của phân bố, nên cắt hàng nghìn tin giá thật (p1–p99 cắt 2.014 tin; đọc 40 tin thì 37 là giá thật). Riêng IQR cắt 1.312 tin ở Hòa Vang.
  - Ngưỡng chọn nằm ngoài cả hai đuôi, chỉ cắt 68 tin; 17/20 tin bị cắt trong mẫu đọc là lỗi nhập.

### 1.2 `figures/fig_p1_funnel.png`: phễu dữ liệu
- **Nội dung:** số tin còn lại sau mỗi bước: 185.973 → 185.968 → 155.239 → 144.876 → 100.934 → 100.866 → 100.664 → 51.511.
- **Nguồn:** `results/w2/funnel_p1.csv`, `results/w2/fig_p1_funnel.csv` (`src/w2/p1_build_scope.py`, `src/w2/p1_figures.py`); `results_summary.md` U1, V6.
- **Kết luận:**
  - Hai bước làm mất nhiều tin nhất là bước 4, thiếu tên đường/phường (−43.942 tin, 30,3%), và bước 7, khử trùng lặp (−49.153 tin, 48,8%). Bước 7 cho thấy một tài sản thường được đăng nhiều lần.
  - Hai bước lọc chất lượng mới (giá/m², diện tích sàn) chỉ bỏ 270 tin (0,27%).

### 1.3 `figures/fig_p1_price_dist.png`: phân bố giá/m²
- **Nội dung:** histogram giá/m² ở thang gốc và thang log, đơn vị triệu đồng/m².
- **Nguồn:** `results/w2/fig_p1_price_dist.csv`; `results_summary.md` V6.
- **Kết luận:**
  - Giá/m² lệch phải mạnh ở thang gốc (độ lệch 2,61); lấy log giảm còn −0,71. Trung vị 85,7 triệu/m².
  - Đuôi trái của thang log là đất vườn, đất nông nghiệp Hòa Vang, mà ngưỡng tuyệt đối giữ lại. Vì vậy độ lệch thang log âm hơn tập tuần 1 (−0,33).

### 1.4 `figures/fig_p1_monthly.png`: số tin theo tháng đăng
- **Nội dung:** số tin mỗi tháng, 06/2025–03/2026.
- **Nguồn:** `results/w2/fig_p1_monthly.csv`; `results_summary.md` V6.
- **Kết luận:**
  - Số tin dao động 3.000–7.300 mỗi tháng: thấp vào tháng 1–2/2026 (quanh Tết), cao nhất tháng 3/2026.
  - Phân bố theo tháng giống tập tuần 1, nên kịch bản tin tương lai không đổi tính chất.

### 1.5 `figures/fig_p1_fillrate.png`: tỉ lệ có giá trị theo nguồn
- **Nội dung:** tỉ lệ có giá trị theo ba nguồn (cột gốc đã làm sạch / regex / hợp nhất) cho mặt tiền, độ rộng đường, số tầng, phòng ngủ, phòng tắm, tách nhà/đất.
- **Nguồn:** `results/w2/p1_fillrate.csv`, `results/w2/fig_p1_fillrate.csv` (`src/w2/p1_tab_features.py`); `results_summary.md` V3.
- **Kết luận:**
  - Regex là nguồn chính cho số tầng (nhà: 32% → 86%) và độ rộng đường (nhà: 18% → 56%; đất: 38% → 75%).
  - Mặt tiền và số phòng chủ yếu có sẵn ở cột gốc.
  - Với đất, số tầng và số phòng gần như không có, đúng bản chất.

### 1.6 `figures/fig_p1_variance.png`: phân rã phương sai theo vị trí
- **Nội dung:**
  - phần phương sai của ln(giá/m²) theo quận / phường / đơn vị / còn lại, sau khi kiểm soát diện tích và loại hình;
  - R² điều chỉnh khi thêm lần lượt từng cấp.
- **Nguồn:** `results/w2/fig_p1_variance.csv`, `results/w2/fig_p1_variance_r2.csv`; `results_summary.md` V6.
- **Kết luận:**
  - Ba cấp vị trí giải thích khoảng 76% phương sai (quận 42,2%, phường 19,6%, đơn vị 14,2%).
  - Riêng đơn vị đường × phường thêm 14 điểm % sau khi đã biết phường, nên được chọn làm đơn vị phân tích.
  - R² điều chỉnh tới cấp đường × phường là 0,7750.

### 1.7 `figures/fig_p1_corr_house.png`, `figures/fig_p1_corr_land.png`: tương quan đặc trưng
- **Nội dung:** Spearman (trên đường chéo) và Pearson (dưới), ghi n từng ô, riêng nhà và đất.
- **Nguồn:** `results/w2/fig_p1_corr.csv`; `results_summary.md` V6.
- **Kết luận:**
  - Diện tích và mặt tiền trùng thông tin mạnh ở đất (Pearson 0,85), vừa phải ở nhà (0,70).
  - Mặt tiền/√diện tích gần như độc lập với diện tích ở nhà (Spearman −0,08), nên giữ dạng tỉ lệ này.
  - Số tầng là biến liên hệ với giá/m² mạnh nhất ở nhà.

### 1.8 `figures/fig_p1_corr_gap.png`: chênh Pearson – Spearman
- **Nội dung:** các cặp có Pearson và Spearman chênh nhau nhiều; hệ số góc ln(mặt tiền) theo ln(diện tích).
- **Nguồn:** `results/w2/fig_p1_corr.csv`, `results/w2/fig_p1_corr_slope.csv`; `results_summary.md` V6.
- **Kết luận:**
  - Pearson của số phòng bị kéo lên bởi số ít tin có rất nhiều phòng (phòng ngủ – phòng tắm: Pearson 0,93, Spearman 0,79).
  - Hệ số góc mặt tiền theo diện tích: nhà 0,529 (mặt tiền tỉ lệ với √diện tích), đất 0,681 (lô lớn rộng ngang hơn tương đối).

### 1.9 `figures/fig_p1_units_map.png`: đơn vị có hình học
- **Nội dung:** 2.467 đơn vị đường × phường có hình học OSM, tô màu theo cách khớp (khớp tên, giáp ranh, khớp theo số hiệu đường).
- **Nguồn:** `results/w2/fig_p1_units_map.csv` (`src/w2/p1_location.py`, `data/interim/units_geom_p1.gpkg`); `results_summary.md` V5–V6.
- **Kết luận:**
  - Đơn vị có hình học phủ dày khu trung tâm; Hòa Vang chủ yếu chỉ có quốc lộ, tỉnh lộ.
  - 15,1% số tin chỉ có vị trí mức phường (tọa độ trung bình phường), nên đặc trưng OSM và ảnh của nhóm này thô hơn.

### 1.10 `figures/fig_p1_anhai_check.png`: kiểm tra cụm An Hải
- **Nội dung:** vị trí trên OSM của các đường trong tin ghi phường An Hải Bắc (đơn vị khớp đúng tên):
  - đường nằm trong phường: 2.449 tin;
  - cách dưới 300 m: 292 tin;
  - cách từ 300 m trở lên: 464 tin.

  Kèm ranh giới phường cũ trước 2025.
- **Nguồn:** `src/w2/p1_location.py` (bản _p1 của hình kiểm tra tuần 2; gắn vị trí trùng bản cũ trên 3.959 đơn vị chung, `results/w2/log_p1_check_location.txt`); `results_summary.md` mục về cụm An Hải (tuần 2).
- **Kết luận:**
  - Phần lớn tin ghi An Hải Bắc có đường nằm trong phường.
  - Khoảng 14% nằm trên các đường phía nam ranh giới (Lê Hữu Trác, Nguyễn Văn Thoại, Phạm Quang Ảnh…), trải ở An Hải Đông và Tây cũ. Kiểu lệch này giống ghi phường theo tên quen gọi hơn là lỗi ranh giới.

---

## 2. Thang v0–v5 (giai đoạn 3)

### 2.1 `figures/fig_p1_ladder.png`: R² theo bậc, bốn kịch bản
- **Nội dung:** R² và KTC cho v0–v5 ở kịch bản chính (s42), ngẫu nhiên, phường chưa thấy, tin tương lai.
- **Nguồn:** `results/w2/fig_p1_ladder.csv`, `results/w2/p1_ladder_r2.csv` (`src/w2/p1_ladder.py`, `src/w2/p1_ladder_report.py`).
  - Registry: `bac` ∈ {v0…v5} × 8 lần chia (48 dòng).
  - run_id ở s42: v0 `20261112_155443_26c524`, v1 `20261112_155452_1ed4b6`, v2 `20261112_155457_e9135c`, v3 `20261112_155503_cc8c37`, v4 `20261112_155513_19221c`, v5 `20261112_155539_d9c62b`.
- **Kết luận:**
  - Ở kịch bản chính, R² tăng 0,052 → 0,726 → 0,791 → 0,823 → 0,836, rồi dừng ở 0,835 khi thêm ảnh.
  - Ở kịch bản ngẫu nhiên và tin tương lai, R² đạt khoảng 0,87 từ v2, vì mô hình đã thấy giá của đoạn đường.
  - Phường chưa thấy là nơi tọa độ và OSM có ích nhất (0,36 → 0,73 → 0,81), nhưng KTC rộng vì chỉ có 47 phường.

### 2.2 `figures/fig_p1_delta.png`: ΔR² từng bậc, kịch bản chính
- **Nội dung:** ΔR² so với bậc trước: KTC của s42 và 5 điểm cho 5 lần chia (s42–s46). Kèm ngưỡng 0,005 của luật (c).
- **Nguồn:** `results/w2/fig_p1_delta.csv`, `results/w2/p1_ladder_delta.csv`, `results/w2/p1_ladder_luat.csv`. Cùng 48 dòng registry ở mục 2.1.
- **Kết luận:**
  - v1–v4 đều qua luật giữ/bỏ (PROTOCOL 2.2): KTC s42 nằm trên 0, và dương ở 5/5 lần chia. Mức tăng giảm dần: 0,065 → 0,032 → 0,012.
  - Ảnh Sentinel-2 (v5) cho −0,0011 [−0,0046; +0,0014], trung bình +0,0004 < 0,005, nên **bỏ**.

### 2.3 `figures/fig_p1_groups.png`: phép thử mô tả theo nhóm đặc trưng (không dùng để quyết định)
- **Nội dung:** ΔR² khi bỏ từng nhóm khỏi v2, và khi thêm từng nhóm OSM vào v3 (s42).
- **Nguồn:** `results/w2/fig_p1_groups.csv`. Registry: `bac` bắt đầu bằng `v2_bo_` (8 dòng) và `v3_them_` (6 dòng); ví dụ `v2_bo_co_tu_mo_ta` `20261112_160506_339960`, `v3_them_duong` `20261112_160648_775062`.
- **Kết luận:**
  - Trong v2, cờ từ mô tả và độ rộng đường đóng góp nhiều nhất (bỏ đi mất 0,026 và 0,025). Số phòng và hướng nhà gần như không thêm gì.
  - Bỏ cờ tòa căn hộ làm R² tăng 0,0017, dù đọc tay 10/10 tin có cờ là đúng.
  - Thêm riêng từng nhóm OSM vào v3 không nhóm nào chắc chắn có ích, dù cả 53 cột OSM cùng lúc thêm 0,012.

### 2.4 Bảng của giai đoạn 3
| File | Nội dung | Nguồn |
|---|---|---|
| `results/w2/p1_ladder_luat.csv` | Luật giữ/bỏ cho từng bậc: GIỮ v1–v4, BỎ v5 | registry, 48 dòng thang |
| `results/w2/p1_ladder_mdape.csv` | MdAPE theo bậc và kịch bản | như trên |
| `results/w2/p1_ladder_theo_loai.csv` | R², MdAPE, n theo nhà / đất / shophouse | như trên |
| `results/w2/p1_ladder_phu.csv` | Dòng phụ: OSM hai bước (như paper); bảng + tọa độ, không mức giá khu vực | registry `phu_osm_hai_buoc` (s42: `20261112_160241_23d799`), `phu_bang_toa_do` (s42: `20261112_160246_f3e9ad`) |
| `results/w2/p1_doi_chieu_M.csv` | Đối chiếu kết quả cũ M0–M9 (đường chưa thấy, df_scope cũ) với v0–v5 (đơn vị chưa thấy, s42). Khác dữ liệu và khác fold, chỉ so được chiều | `results/w2/results.csv`, `summary_table.csv`, `sat_compare.csv` (cũ) + registry |

- **Kết luận dòng phụ:** cách hai bước theo phần dư (như paper) kém cách đưa OSM thẳng vào mô hình ở cả 4 kịch bản; ở kịch bản chính kém 0,0071 [−0,0113; −0,0030].
- **Kết luận đối chiếu:** chiều thay đổi giống bản cũ ở mọi bước (tọa độ khoảng +0,03, OSM khoảng +0,012, ảnh khoảng 0). Mức R² không so được.

---

## 3. v6 và phân tích lỗi (giai đoạn 4)

### 3.1 `figures/fig_p1_tune.png`: tìm ngẫu nhiên 40 cấu hình
- **Nội dung:** R² ở s42 của 40 cấu hình LightGBM (không gian và danh sách khai báo trước khi chạy, commit 37db43c), tô màu theo có/không cờ tòa căn hộ. Có vạch R² của v4.
- **Nguồn:** `results/w2/fig_p1_tune.csv`, `results/w2/p1_v6_tim.csv`, `results/w2/p1_v6_cauhinh.csv`. Registry: `bac` = `v6_thu_01`…`v6_thu_40` (`20261112_162224_b14cf4` … `20261112_165519_e14156`).
- **Kết luận:**
  - 24/40 cấu hình vượt v4 (0,8357). Cấu hình tốt nhất (`v6_thu_24`, 0,8410) chỉ hơn khoảng 0,005, nên tham số cũ đã gần tối ưu.
  - Yếu tố rõ nhất là số lá: cả 6 cấu hình 15 lá đều kém v4; 10 cấu hình đứng đầu đều có 63–127 lá.

### 3.2 Bảng v6 (luật 2.2, seed)
| File | Nội dung | Nguồn |
|---|---|---|
| `results/w2/p1_v6_chon.json` | Cấu hình được chọn, ΔR² v6 − v4, luật (a)(b), bậc cuối = **v6** | registry `v6` (8 dòng, `20261112_165638_06385b` … `20261112_170503_14f3f8`) và `v4` |
| `results/w2/p1_v6_ket_qua.csv` | R², KTC, MdAPE của v4 và v6 ở 5 lần chia + 3 kịch bản phụ | như trên |
| `results/w2/p1_v6_seed.csv` | R² của v4 và v6 với seed mô hình 42/43/44 ở s42 | registry `v4_seed43`, `v4_seed44`, `v6_seed43`, `v6_seed44` (ví dụ `20261112_170514_d67c14`) |

- **Kết luận:**
  - v6 − v4 ở s42: +0,0053 [+0,0034; +0,0074], dương ở 5/5 lần chia; trung bình s43–s46 +0,0058, không dùng để chọn. Mức tăng lớn hơn dao động do seed (v4: 0,0022; v6: 0,0006).
  - R² v6 ở kịch bản chính là 0,8381–0,8417 (MdAPE 13,3–13,5%). Đây vẫn là số trên phần CV; số trung thực là điểm trên tập kiểm tra cuối (chưa chấm).

### 3.3 `figures/fig_p1_error_map.png`: bản đồ sai số theo đơn vị
- **Nội dung:** sai số trung bình (ln dự đoán − ln thật) của v6 ở 1.199 đơn vị có ≥ 5 tin phần CV: toàn thành phố và phóng to khu trung tâm; kèm Moran's I.
- **Nguồn:** `results/w2/fig_p1_error_map.csv`, `results/w2/p1_loi_theo_phuong.csv` (`src/w2/p1_v6_report.py`). OOF: registry `v6`, s42 `20261112_165638_06385b`.
- **Kết luận:**
  - Sai số của các đơn vị không tạo thành cụm không gian: Moran's I = 0,010 (p = 0,27); đơn vị đoán cao và đoán thấp xen kẽ.
  - Lệch có hệ thống chỉ thấy ở mức phường và nhỏ: Mân Thái, Thọ Quang bị đoán thấp khoảng 6%; vài xã Hòa Vang ít tin lệch 11–25%.

### 3.4 `figures/fig_p1_importance.png`: độ quan trọng đặc trưng của v6
- **Nội dung:** 20 đặc trưng đứng đầu theo gain (trung bình 5 mô hình fold, s42), đặt cạnh trung bình |SHAP|. SHAP lấy bằng TreeSHAP có sẵn của LightGBM; không cài gói `shap`.
- **Nguồn:** `results/w2/fig_p1_importance.csv`, `results/w2/p1_importance.csv` (`src/w2/p1_v6.py thu`, học lại khớp OOF registry `v6` s42).
- **Kết luận:**
  - Vị trí chiếm phần lớn đóng góp: mức giá phường (gain 32,4%, SHAP 0,145) và khoảng cách tới trung tâm (13,1%, 0,139).
  - Trong đặc trưng của căn nhà, độ rộng đường, số tầng, diện tích và cờ kiệt quan trọng nhất.
  - Mức giá đơn vị có SHAP nhỏ (0,025), vì đơn vị kiểm tra chưa có tin trong tập học.

### 3.5 Bảng phân tích lỗi
| File | Nội dung | Nguồn |
|---|---|---|
| `results/w2/p1_loi_theo_nhom.csv` | R², MdAPE, sai số TB, n theo loại hình, quận, mức vị trí, cờ chất lượng, số lần đăng, tháng | OOF `v6` s42 |
| `results/w2/audit/p1_loi_lon_doc.txt` | Văn bản 30 tin có \|sai số\| lớn nhất và 10 tin Shophouse sai nhiều nhất (phần CV) | OOF `v6` s42 |
| `results/w2/p1_loi_lon_phan_loai.csv`, `results/w2/p1_loi_lon_tong_hop.csv` | Nguyên nhân từng tin (nhãn LLM đọc tay, mức chắc/nghi) và bảng tổng hợp | đọc tay |
| `results/w2/p1_loi_phep_thu.csv` | Phép thử mô tả: bỏ tin có cờ chất lượng khi học; bỏ từng nhóm OSM khỏi v4 | registry `v6_bo_hoc_*` (4 dòng, ví dụ `20261112_172028_264f3c`), `v4_bo_*` (6 dòng, ví dụ `20261112_172618_5d447e`) |

- **Kết luận, sai số theo nhóm:**
  - Shophouse có MdAPE gần gấp đôi nhà và đất (23,1% so với 13,2–13,3%).
  - Hòa Vang (20,5%) và tin chỉ có vị trí mức phường (17,7%) cũng sai nhiều hơn mức chung (13,4%).
  - Tin đăng lại nhiều lần dễ đoán hơn (14,0% → 10,3%).
- **Kết luận, 40 tin sai nhiều nhất:**
  - 18/30 tin sai nhiều nhất là lỗi nhập giá/diện tích (11 chắc, 7 nghi), lệch 10–200 lần. Có 6 tin ghi đơn giá triệu/m² vào ô tổng giá.
  - 9/10 tin Shophouse sai nhiều nhất là tin dự án (giá đặt cọc, vốn ban đầu, giá quảng cáo).
- **Kết luận, phép thử mô tả:**
  - Bỏ tin có cờ chất lượng khi học không đổi R² (mọi KTC chứa 0).
  - Bỏ nhóm tiện ích (−0,0060), đường (−0,0049) hoặc khoảng cách (−0,0026) khỏi v4 làm giảm R² chắc chắn.

---

## 4. Sổ và file kiểm soát
| File | Nội dung |
|---|---|
| `results/w2/registry.csv` | Sổ kết quả, chỉ ghi thêm: 132 dòng. Mỗi dòng: run_id, thời điểm, git commit, md5 của 7 file đầu vào, bậc, kịch bản, lần chia, seed, n, R², MdAPE, file OOF. 59 dòng giai đoạn 3 có hậu tố `+sua_chua_commit` do file .py chưa theo dõi (code không đổi, `decision_log.md` giai đoạn 3 mục 14) |
| `results/w2/manifest_p1.csv` | md5 mọi file dữ liệu và kết quả _p1 |
| `W2/eval/lockbox_ids.csv` | 8.324 id của tập kiểm tra cuối: chưa dự đoán, chưa chấm |
| `decision_log.md` | Mọi quyết định của giai đoạn 1–4, kể cả khai báo v6 trước khi chạy |
| `PROTOCOL.md` | Quy ước đánh giá bản 1 |

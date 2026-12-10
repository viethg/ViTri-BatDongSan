# Đặc tả B1: khoảng dự đoán, và phép đo "hiệu chuẩn thông thường phủ thiếu ở đường chưa thấy"

Ngày 15/11/2026. Đọc `docs/w2/specs/00_quy_uoc_chung.md` trước. Thiết kế gốc: `docs/w2/design_gen2.md` mục 3.2. Khai báo trước: `decision_log.md` mục 14/11 và 15/11/2026.

Phạm vi của B1: biến thể T0, U0, U1, U2. Không làm trong B1: U3 (OSM), U4 (ảnh), tách "tin đáng ngờ" với "tài sản khó", bản đồ độ khó, đọc tay. Các phần đó thuộc đặc tả B2, viết sau khi có kết quả B1.

---

## 1. Câu hỏi và kết luận nhắm tới

1. **(Chính)** Một hệ thống định giá hiệu chuẩn khoảng dự đoán theo cách thông thường (chia ngẫu nhiên) thì ở đường chưa có dữ liệu giá, khoảng "90%" thực phủ bao nhiêu? Kết luận nhắm tới: "khoảng 90% hiệu chuẩn kiểu thông thường chỉ phủ [p]% ở đường chưa thấy; hiệu chuẩn theo nhóm đường phủ đúng, đổi lại khoảng rộng hơn [w]%".
2. (Phụ) Độ rộng khoảng có nên khác nhau giữa các tin không: mô hình "độ khó" có xếp hạng được sai số không, và mô hình tự định giá được bao nhiêu % số tin ở sai số thấp?

Vì sao câu 1 đáng đo: sai số của các tin trên cùng một đường tương quan với nhau (22,6% sai số của v6 nằm giữa các đơn vị; `results_summary.md` mục Y1). Khi chia ngẫu nhiên, mô hình đã thấy giá của tin khác trên cùng đường, nên sai số nhỏ hơn thật. Ước thô từ R² 0,889 (ngẫu nhiên) và 0,841 (đơn vị chưa thấy), giả định phân phối chuẩn: khoảng "90%" chỉ phủ khoảng 83%. Đây là ước, B1 đo trực tiếp và không giả định phân phối.

## 2. Thuật ngữ và ký hiệu

- Sai số có dấu: r = y − ŷ (thang ln). r > 0 nghĩa là mô hình đoán thấp.
- Mức cam kết 1 − α: 90% (α = 0,10) và 80% (α = 0,20).
- Fold ngoài k ∈ {0,…,4}: các fold của `fold_don_vi_s42`. Tập học T_k = tin phần CV có fold ≠ k. Tập kiểm tra K_k = tin có fold = k.
- *Sai số trong, theo nhóm đường* (r_nhom): sai số của tin học, lấy từ mô hình không thấy đường của tin đó.
- *Sai số trong, kiểu thông thường* (r_thuong): sai số của tin học, lấy từ mô hình học trên cách chia ngẫu nhiên, tức có thể đã thấy tin khác cùng đường.
- Độ khó s: dự đoán của một mô hình nhỏ về |r| của tin. s = 1 nghĩa là mọi tin như nhau.
- Điểm Winkler của khoảng [L; U] với giá thật y: (U − L) + (2/α)·max(L − y, 0) + (2/α)·max(y − U, 0). Thấp hơn là tốt hơn.

## 3. Bốn biến thể

| Tên trong code | Tên trên hình | Sai số dùng để hiệu chuẩn | Độ khó s |
|---|---|---|---|
| T0 | "Hiệu chuẩn thông thường" | r_thuong | 1 |
| U0 | "Hiệu chuẩn theo nhóm đường, độ rộng cố định" | r_nhom | 1 |
| U1 | "… độ rộng theo đặc điểm tin" | r_nhom | mô hình độ khó, đầu vào Z1 |
| U2 | "… thêm mật độ dữ liệu giá xung quanh" | r_nhom | mô hình độ khó, đầu vào Z1 + Z2 |

T0 và U0 chỉ khác nhau ở nguồn sai số hiệu chuẩn. Đó là phép so chính.

## 4. Các bước

### Bước 0. Xem nhanh từ dự đoán đã lưu (không học mô hình; vài giây)

Script `src/w2/g2_b1_xem_nhanh.py`.
- Đọc OOF của v6 ở hai kịch bản: `v6__fold_ngau_nhien` và `v6__fold_don_vi_s42`. Tính r_ngau và r_dv cho 43.187 tin.
- Với mỗi mức: lấy hai phân vị α/2 và 1 − α/2 của r_ngau; tính tỉ lệ r_dv nằm trong hai phân vị đó. Làm ngược lại (phân vị của r_dv áp lên r_ngau).
- In độ phủ chung, tỉ lệ nằm dưới và nằm trên, kèm khoảng tin cậy bootstrap.
- Đây là con số sơ bộ, ghi rõ "xem nhanh". Con số chính thức là của bước 1–4, vì ở đây mô hình của kịch bản ngẫu nhiên đã học cả những tin đang dùng để kiểm.

### Bước 1. Sai số trong của tập học (31 lần học v6)

Script `src/w2/g2_b1_sai_so_trong.py`. Viết một hàm `hoc_va_doan(tr, te, scheme)`: tính mức giá khu vực bằng `location_features_p1(b.iloc[tr], b.iloc[te], y[tr], scheme)`, ghép với `features.V6`, học `LGBMRegressor(**V6_PARAMS)`, trả dự đoán cho `te`. Thân hàm giống `Data.run_gbm`.

1. **Kiểm tái lập (1 lần học).** `hoc_va_doan(T_0, K_0, "don_vi")` phải khớp OOF đã lưu của v6 cho fold 0: sai lệch tuyệt đối lớn nhất dưới 1e-6. Nếu không khớp vì đa luồng, báo mức lệch; trên 1e-3 thì dừng.
2. **r_nhom (10 lần học).** Với mỗi cặp fold {k, j}, k < j: học trên các tin có fold ∉ {k, j} (3 fold), `scheme="don_vi"`; dự đoán fold j (dùng cho fold ngoài k) và fold k (dùng cho fold ngoài j). Một lần học phục vụ hai fold ngoài vì tập học giống nhau. Kết quả: với mỗi fold ngoài k, mỗi tin của T_k có đúng một r_nhom.
3. **r_thuong (20 lần học).** Với mỗi fold ngoài k: chia T_k thành 4 fold bằng `GroupKFold(4, shuffle=True, random_state=42)` theo `nhom_tai_san`; lần lượt học trên 3 fold, dự đoán fold còn lại, `scheme="ngau_nhien"`. Cỡ tập học bằng với bước 2 (3/4 của T_k), nên hai loại sai số chỉ khác nhau ở cách chia.
4. Dự đoán cho tập kiểm tra K_k lấy từ OOF đã lưu của v6 (`v6__fold_don_vi_s42`); không học lại.

`assert`:
- mọi chỉ số học và kiểm tra đều thuộc phần CV;
- ở bước 2, không `nhom_don_vi` nào có mặt ở cả tập học và tập dự đoán;
- ở bước 3, không `nhom_tai_san` nào có mặt ở cả hai;
- mỗi (fold ngoài, tin học) có đúng một r_nhom và một r_thuong, không thiếu.

In để kiểm: độ lệch chuẩn của r_nhom, r_thuong và của sai số OOF ngoài, theo từng fold ngoài. Kỳ vọng: r_thuong hẹp hơn r_nhom; r_nhom hơi rộng hơn sai số ngoài (vì học trên ít dữ liệu hơn).

Lưu `results/w2/oof_g2/b1_sai_so_trong.parquet`: `fold_ngoai`, `scope_row`, `fold_trong_nhom`, `fold_trong_thuong`, `yhat_nhom`, `r_nhom`, `yhat_thuong`, `r_thuong` (số thực 32 bit).

### Bước 2. Đầu vào của mô hình độ khó

Quy tắc cứng: **không đầu vào nào được tính từ giá hoặc giá/m² của chính tin đó.** Code có `assert` rằng danh sách cột không chứa `gia_m2_bien`, `n_nhom`, `y`, `price_vnd`, `ppm`.

**Z1 (đặc điểm tin):**

| Cột | Cách tính |
|---|---|
| `loai` (phân loại), `la_dat`, `ln_area` | Có sẵn từ `load_p1` |
| Giá đoán | Tin học: `yhat_nhom`. Tin kiểm tra: OOF đã lưu của v6 |
| Số ô trống | Số ô thiếu trong `frontage_width`, `road_width`, `floor_count`, `bedroom_count`, `bathroom_count`, cộng 1 nếu `huong == "thieu"` (0–6) |
| `nhieu_so_m2`, `nghi_duong_rong`, `mat_tien_goc_sau_lt3` | Có sẵn |
| Số lần đăng theo mô tả | Xem dưới |

Số lần đăng theo mô tả: với mỗi tin được giữ ở phần CV, lấy các tin gốc cùng nhóm trùng (`dup_groups_p1.parquet`, cột `nhom`); chuẩn hóa mô tả bằng `p1_lib.norm_text`; đếm số tin gốc có mô tả chuẩn hóa giống hệt tin được giữ (tính cả chính nó, nên ≥ 1). Mô tả của tin được giữ ngắn hơn 50 ký tự sau chuẩn hóa thì gán 1. Không dùng `n_nhom` (khóa gộp của nó chứa giá).

**Z2 (mật độ dữ liệu giá xung quanh)**, tính so với một *tập tham chiếu* R:
- Tin học thuộc fold trong j của fold ngoài k: R = T_k trừ fold j (đúng các tin mà mô hình đoán nó đã học). Vì fold chia theo nhóm đường, R không chứa đường của chính tin đó.
- Tin kiểm tra của fold ngoài k: R = T_k.

| Cột | Cách tính |
|---|---|
| Số tin trong 300 m; trong 1 km | Số tin của R có `xy_muc_phuong == 0` nằm trong bán kính quanh tọa độ đơn vị của tin |
| Khoảng cách tới dữ liệu giá gần nhất (m) | Tới tin gần nhất của R có `xy_muc_phuong == 0` |
| Độ phân tán giá trong 1 km | Độ lệch chuẩn của y các tin của R trong 1 km; trống nếu dưới 5 tin |
| Số tin cùng phường | Số tin của R cùng `phuong` |
| Chỉ biết phường | `xy_muc_phuong` |
| Độ dài đơn vị | `chieu_dai_don_vi_m` |

- Tin có `xy_muc_phuong == 1`: bốn cột đầu để trống (tọa độ là tâm phường, đếm theo bán kính vô nghĩa).
- Ba cột đếm nhân với |T_k| / |R| để tin học và tin kiểm tra cùng thang (R của tin học nhỏ hơn khoảng 1/4).
- Độ phân tán giá dùng giá của tin khác trong R, không dùng giá của chính tin.

### Bước 3. Mô hình độ khó và hiệu chuẩn

Script `src/w2/g2_b1_khoang.py`; hàm thuần trong `src/w2/g2_b1_lib.py`. Làm riêng cho từng fold ngoài k.

1. Mục tiêu của mô hình độ khó: a = min(|r_nhom|, c), với c là phân vị 99% của |r_nhom| trong T_k. Việc chặn chỉ áp cho mục tiêu này; điểm hiệu chuẩn ở mục 4 dùng r không chặn.
2. Mô hình: `LGBMRegressor(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=50, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=42, n_jobs=8, verbose=-1)`.
3. Độ khó tính chéo cho tin học: với mỗi fold trong j (theo `fold_trong_nhom`), học trên T_k trừ fold j, dự đoán fold j, được s_cheo. Sau đó học trên cả T_k, dự đoán K_k, được s của tin kiểm tra.
4. Chặn dưới: s ← max(s, phân vị 1% của s_cheo trong T_k). Áp cho cả s_cheo và s.
5. Điểm hiệu chuẩn: e = r_nhom / s_cheo (T0 dùng r_thuong và s = 1; U0 dùng r_nhom và s = 1).
6. Hai phân vị, có hiệu chỉnh mẫu hữu hạn. Xếp e tăng dần, n = số tin học:
   - q_trên = phần tử thứ min(n, ⌈(n + 1)(1 − α/2)⌉);
   - q_dưới = phần tử thứ max(1, ⌊(n + 1)(α/2)⌋).
7. Khoảng của tin kiểm tra: [ŷ + q_dưới·s; ŷ + q_trên·s] trên thang ln.

Số lần học mô hình độ khó: 5 fold ngoài × 2 biến thể × 5 = 50.

### Bước 4. Chỉ số

Tính trên toàn bộ 43.187 tin kiểm tra gộp 5 fold ngoài, cho từng biến thể và từng mức.

| Chỉ số | Định nghĩa |
|---|---|
| Độ phủ | Tỉ lệ tin có L ≤ y ≤ U |
| Hụt dưới, hụt trên | Tỉ lệ y < L; tỉ lệ y > U. Kỳ vọng mỗi phía α/2 |
| Độ rộng trung vị | Trung vị của (exp(q_trên·s) − exp(q_dưới·s)) × 100, tức độ rộng tính bằng % giá đoán |
| Điểm Winkler trung bình | Trên thang ln |
| Tương quan hạng độ khó – sai số | Spearman giữa s và \|r\| của tin kiểm tra (U1, U2) |
| Đường tự định giá | Xếp tin kiểm tra theo s tăng dần; MdAPE của 25%, 50%, 75%, 100% số tin dễ nhất (U1, U2) |

- Khoảng tin cậy: bootstrap theo `nhom_don_vi` của tin kiểm tra; hai phân vị hiệu chuẩn giữ cố định trong bootstrap.
- Phép so theo cặp (hiệu điểm Winkler, hiệu độ phủ): cùng các lần lấy mẫu lại.
- Độ phủ theo nhóm (chỉ báo cáo): Nhà (gồm Biệt thự/Nhà liền kề), Đất, Shophouse; từng quận; tin chỉ biết phường so với tin biết đường. In 5 nhóm lệch nhiều nhất so với cam kết.
- **Kiểm ở đường đã có dữ liệu giá (mô tả):** áp hai phân vị của U0 (theo fold ngoài của từng tin) lên sai số của kịch bản ngẫu nhiên (`v6__fold_ngau_nhien`). Báo độ phủ. Kỳ vọng: phủ thừa. Con số này cho thấy một bộ khoảng duy nhất không đúng cho cả hai tình huống.
- MdAPE của 100% số tin phải ra 13,4% (`assert` lệch dưới 0,05 điểm so với sổ kết quả).

## 5. Luật đặt trước

| # | Luật | Ngưỡng |
|---|---|---|
| L1 | **Kết luận chính "phủ thiếu"** | Độ phủ của T0 ở mức 90% từ 87,0% trở xuống **và** cận trên khoảng tin cậy dưới 90,0%. Không đạt thì ghi "hiệu chuẩn thông thường phủ thiếu [x] điểm, chưa đủ lớn để là kết luận chính" |
| L2 | Khoảng theo nhóm đường "đạt" | Độ phủ của U0 lệch không quá 3 điểm % so với cam kết ở cả hai mức |
| L3 | U1 "có ích" so với U0; U2 "có ích" so với U1 | Hiệu điểm Winkler ở mức 90% có khoảng tin cậy không chứa 0 và theo chiều giảm |
| L4 | "Tự định giá" đủ mạnh để lên hình chủ lực | Với biến thể được chọn, MdAPE của 50% số tin dễ nhất từ 10,0% trở xuống |
| L5 | Biến thể được chọn | Đi U0 → U1 → U2, dừng ở bước đầu tiên không "có ích"; lấy biến thể ngay trước |

Mức 80% chỉ báo cáo, trừ ở L2.

## 6. Tiêu chí dừng sớm

- Kiểm tái lập ở bước 1 lệch trên 1e-3: dừng.
- Độ phủ của U0 ở mức 90% nằm ngoài [85%; 95%]: phương pháp hoặc code có lỗi; dừng, không chạy U1, U2.
- Tương quan hạng của U2 dưới 0,15: sai số gần như không đoán được. Vẫn hoàn tất bảng số, ghi "dùng độ rộng cố định", và báo.
- Hai con số của T0 (xem nhanh và chính thức) lệch nhau trên 3 điểm %: không dừng, nhưng báo.

## 7. Phép thử trên dữ liệu giả (`python src/w2/g2_b1_lib.py --kiem`)

Dữ liệu giả: 400 đơn vị × 20 tin; y = u + ε, với u ~ N(0; 0,2²) riêng cho từng đơn vị và ε lệch phải (ví dụ 0,25 × (X − 1) với X ~ mũ(1)). "Mô hình" giả: đoán bằng trung bình y của đơn vị trong tập học; đơn vị không có trong tập học thì đoán trung bình chung.

| Phép thử | Phải ra |
|---|---|
| Hàm phân vị với e = 1,…,99 và α = 0,10 | q_dưới = 5, q_trên = 95 |
| Hàm điểm Winkler, 3 trường hợp tính tay (y trong khoảng; dưới L; trên U) | Khớp tới 1e-12 |
| Hiệu chuẩn theo nhóm (để nguyên đơn vị ra ngoài), mức 90%, kiểm trên đơn vị mới | Độ phủ trong [88%; 92%] |
| Hiệu chuẩn thông thường (chia ngẫu nhiên từng tin), kiểm trên đơn vị mới | Độ phủ dưới 86% |
| Hụt dưới và hụt trên của hiệu chuẩn theo nhóm | Mỗi phía trong [3,5%; 6,5%] |
| Khoảng đối xứng ± phân vị của \|e\| trên cùng dữ liệu | Hai phía hụt lệch nhau rõ (để chắc rằng phép thử phía trên có sức phát hiện) |

## 8. Đầu ra

| File | Nội dung |
|---|---|
| `results/w2/oof_g2/b1_sai_so_trong.parquet` | Bước 1 |
| `results/w2/oof_g2/b1_khoang.parquet` | Mỗi tin kiểm tra: `scope_row`, `fold_ngoai`, `y`, `yhat`, `s_U1`, `s_U2`, và L, U của từng biến thể × mức |
| `results/w2/g2_b1_phan_vi.csv` | q_dưới, q_trên theo fold ngoài × biến thể × mức |
| `results/w2/g2_b1_do_phu.csv` | Độ phủ, hụt dưới, hụt trên, độ rộng, điểm Winkler, kèm khoảng tin cậy |
| `results/w2/g2_b1_so_cap.csv` | Hiệu theo cặp: T0 − U0, U1 − U0, U2 − U1 |
| `results/w2/g2_b1_do_phu_nhom.csv` | Độ phủ theo nhóm |
| `results/w2/g2_b1_tu_dinh_gia.csv` | Đường tự định giá |
| `results/w2/g2_b1_luat.csv` | L1–L5: con số, ngưỡng, đạt hay không |
| `figures/fig_g2_b_do_phu.png` | Hình chủ lực H2, hai khung (dưới) |
| `results/w2/log_g2_b1_*.txt` | Nhật ký từng script |

Hình H2:
- Khung trái: độ phủ thực tế ở đường chưa thấy của "Hiệu chuẩn thông thường" và "Hiệu chuẩn theo nhóm đường", ở hai mức cam kết 80% và 90%; vạch ngang ở mức cam kết; thanh sai số là khoảng tin cậy 95%. Ghi độ rộng trung vị của từng loại dưới cột.
- Khung phải: đường tự định giá. Trục ngang: tỉ lệ tin được tự định giá (%). Trục đứng: sai số trung vị (%). Một đường cho mỗi biến thể có độ khó; vạch ngang 13,4% của cả tập.

## 9. Chi phí

- 31 lần học v6, mỗi lần ước 15–25 giây: khoảng 10–13 phút. 50 lần học mô hình độ khó: vài phút. Tổng dưới 30 phút máy.
- Ổ cứng: dưới 15 MB.

## 10. Rò rỉ: các đường đã chặn

- Sai số của tin học không bao giờ lấy từ mô hình đã học chính tin đó (bước 1).
- r_nhom không lấy từ mô hình đã thấy đường của tin đó (`assert`).
- Đầu vào của mô hình độ khó không chứa gì tính từ giá của chính tin (`assert` danh sách cột).
- Mật độ dữ liệu giá của tin học chỉ đếm tin trong tập tham chiếu của nó.
- Tập kiểm tra K_k không tham gia bất kỳ phép khớp nào của fold ngoài k.

Giới hạn phải ghi khi báo cáo: mô hình fold trong học trên 3/5 dữ liệu, nên r_nhom hơi rộng hơn sai số thật của v6 và khoảng hơi thận trọng; giá đoán của tin học và tin kiểm tra đến từ mô hình có cỡ tập học khác nhau.

## 11. Thứ tự làm và điểm dừng báo cáo

1. Viết `g2_b1_lib.py`, chạy `--kiem`. Báo nếu có phép thử không đạt.
2. Commit `g2_b1_truoc_chay`.
3. Chạy bước 0 (xem nhanh) và phép kiểm tái lập của bước 1 (một lần học). **Điểm dừng bắt buộc 1:** báo kết quả `--kiem`, con số xem nhanh, mức lệch của phép kiểm tái lập; chờ trả lời rồi mới làm tiếp.
4. Chạy phần còn lại của bước 1, rồi bước 2–4, vẽ hình, commit `g2_b1`.
5. **Điểm dừng bắt buộc 2:** báo cáo theo mục 12 của đặc tả 00, kèm bảng L1–L5. Không làm gì ngoài B1.

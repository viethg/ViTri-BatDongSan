# Tóm tắt kết quả R2 — Phễu dữ liệu Đà Nẵng

> **Đường dẫn (22/11/2026):** đã đổi sang cấu trúc mới (`CAU_TRUC.md`). Log và bảng kết quả được trích có thể vẫn ghi đường dẫn cũ (W2/, W3/, data_ext/…); tra `PATH_MAP.csv`. Tra kết quả theo mã phép thử: `results/CHI_MUC_PHEP_THU.md`.

Nguồn: `src/w1/R2_phieu_du_lieu.ipynb`. Seed = 42. Giá/m² tính bằng **triệu đồng/m²** (dữ liệu gốc: giá bằng đồng).
Phạm vi `df_scope`: tin bán, Đất/Nhà/Biệt thự-Nhà liền kề/Shophouse, giá và diện tích > 0, đủ tên đường và phường, giá/m² trong [p1, p99] theo loại hình, đã khử trùng lặp (chặt + điều kiện đường số).

## Bảng phễu

| Bước | Còn lại | Bị loại | % mất so với bước trước |
|---|---:|---:|---:|
| 0. Toàn bộ Đà Nẵng | 185.973 | – | – |
| 1. Loại tin cho thuê | 185.968 | 5 | 0,00 |
| 2. Bỏ căn hộ chung cư | 155.239 | 30.729 | 16,52 |
| 3. Giá > 0 và diện tích > 0 | 144.876 | 10.363 | 6,68 |
| 4. Đủ tên đường và phường | 100.934 | 43.942 | 30,33 |
| 5. Giá/m² trong [p1, p99] theo loại | 98.920 | 2.014 | 2,00 |
| 6. Khử trùng lặp (chặt + đường số) | 50.537 | 48.383 | 48,91 |

Giữ lại 27,17% so với ban đầu. Đã lưu `df_scope.parquet` (50.537) và `data/processed/df_scope_nodedup.parquet` (98.920).

## Khử trùng lặp: trước và sau điều kiện "đường kiểu số"
- Điều kiện: nếu tên đường chỉ gồm số ("10", "Số 5"), tin chỉ được gộp khi mô tả chuẩn hóa giống nhau.
- Tin có tên đường kiểu số: 1.041 (1,05% của 98.920).
- Còn lại trước điều kiện: **50.267**; sau điều kiện: **50.537** (+270 tin = 0,27% số tin trước khử trùng lặp, 0,54% số tin còn lại của bản cũ). Dưới 5% nên dùng bản mới.
- Bản lỏng (tái dựng theo giả thuyết xóa chữ số) cho 39.312; đọc 10 nhóm mẫu thấy gộp nhầm tin khác diện tích, loại hình hoặc giá nên không dùng.

## Trung vị giá/m² theo loại hình (triệu đồng/m²)
| Loại hình | Trung vị | Phạm vi |
|---|---:|---|
| Nhà (Nhà + Biệt thự + Shophouse gộp) | 100,0 | `df_scope` |
| Đất | 72,3 | `df_scope` |
| Chung cư | 68,5 | tin có giá và diện tích > 0 trước lọc phạm vi (không nằm trong `df_scope`) |

Chi tiết trong `df_scope`: Nhà 100,0; Biệt thự/Nhà liền kề 100,0; Shophouse 97,3; Đất 72,3.

## Skewness (độ lệch) của giá/m² trong `df_scope`
- Thang gốc: **1,428**
- Thang log: **−0,325**

## Kết luận cho hình

**fig1_funnel.png.** Từ 185.973 tin chỉ còn 50.537 tin (27,2%) dùng được. Trong các bước lọc, bước 4 (thiếu tên đường hoặc phường) hao hụt lớn nhất: bỏ 43.942 tin (30,3%), nghĩa là cấp đơn vị (đường × phường) chỉ dùng được cho khoảng 2/3 số tin đã có giá. Riêng bước khử trùng lặp bỏ thêm 48.383 tin (48,9%), cho thấy gần một nửa tin còn lại là đăng lại cùng tài sản; điều này cần nhớ khi chia fold theo đơn vị để tránh rò rỉ dữ liệu.

**fig3_price_dist.png.** Giá/m² (triệu đồng/m²) trong `df_scope` có trung vị khoảng 86 và trải từ 7 đến 425, lệch phải rõ ở thang gốc (skewness 1,43). Sau khi lấy log, phân bố gần đối xứng (skewness −0,33; |skewness| giảm khoảng 4 lần), nên dự đoán log(giá/m²) là hợp lý. Đơn vị đúng cỡ vài chục đến vài trăm triệu/m², không còn lỗi 1e11 của hình cũ.

(`fig_monthly.png`: số tin theo tháng từ 06/2025 đến 03/2026, dao động 2.889–6.977 tin/tháng; 196 tin không có ngày đăng.)

## Điểm đáng ngờ còn lại
- Bước 1: bộ dữ liệu không có cột bán/thuê; quy tắc dựa vào tên bắt đầu bằng "cho thuê", chỉ loại 5 tin. Có thể còn vài tin cho thuê khó nhận diện (đã thấy 1 tin "Chính chủ cho Thuê Nhà…" không bị bắt vì chữ "cho Thuê" không đứng đầu tên).
- Bước 3: 42,4% tin thiếu giá (4.390/10.363) có chữ "tỷ/triệu" trong tên hoặc mô tả; đây là **cận trên**, vì có thể là giá thuê, doanh thu hay giá tham khảo.
- Bước 4: tỷ lệ suy tên đường từ mô tả chưa đo được (regex nhầm với độ rộng đường).
- Khử trùng lặp: điều kiện đường số chỉ xử lý tên đường chỉ gồm số; các khu đồng loạt (lô cùng diện tích, cùng giá) vẫn có thể gộp nhầm theo (đường, phường, giá, diện tích).
- Tin thiếu ngày đăng: 196 tin trong `df_scope`.

---

# R1 — Tỷ lệ có giá trị của các cột gốc (50.537 tin sau lọc)

Không có cột nào trong dữ liệu phân biệt bán/thuê (cột ít giá trị duy nhất liên quan là loại hình bất động sản). Loại hình trong tập sau lọc: Đất 28.024; Nhà 20.302; Biệt thự/Nhà liền kề 1.339; Shophouse 872. Nhóm "Nhà" = Nhà + Biệt thự/Nhà liền kề + Shophouse (n = 22.513); nhóm "Đất" n = 28.024. Không có giá trị 0 hay âm trong các cột số, nên "có giá trị" = không rỗng.

| Thông tin | Nhà | Đất |
|---|---:|---:|
| Diện tích | 100,0% | 100,0% |
| Mặt tiền | 71,9% | 79,6% |
| Độ rộng đường | 18,6% | 38,0% |
| Số tầng | 32,1% | 0,2% |
| Số phòng ngủ | 66,4% | 0,1% |
| Số phòng tắm | 62,7% | 0,1% |
| Chiều sâu nhà | 0,6% | 0,8% |
| Hướng nhà | 51,0% | 63,6% |
| Tên dự án | 5,9% | 3,0% |
| Tên phường, tên đường | 100% | 100% |

(Diện tích, phường, đường đạt 100% vì là điều kiện lọc.)

**Kết luận fig2_fillrate.png.** Cột gốc chỉ đủ dùng cho diện tích và mặt tiền (khoảng 72–80%); độ rộng đường thiếu tới 81% ở nhà và 62% ở đất, số tầng thiếu 68% ở nhà, nên đây là các đặc trưng phải bổ sung từ mô tả bằng LLM. Với đất, số tầng, phòng ngủ, phòng tắm gần như bằng 0 vì không áp dụng (không phải thiếu dữ liệu), nên chỉ đưa vào mô hình cho nhóm nhà. Chiều sâu nhà (dưới 1%) và tên dự án (3–6%) quá thưa, nên bỏ hoặc chỉ dùng sau khi bóc từ mô tả.

# R3 — Phân rã phương sai của ln(giá/m², triệu đồng)

Kiểm soát: ln(diện tích) và loại hình; hai biến này giải thích 6,0% (trước khử trùng lặp) và 7,8% (sau) tổng phương sai. Phường lồng trong quận (47 phường, không phường nào ở hai quận). Không cần cài `statsmodels`: hồi quy và ANOVA lồng tự tính bằng numpy; hạng (số tham số hiệu dụng) đã kiểm tra khớp lý thuyết (3.993 và 3.971).

## Quy mô đơn vị đường × phường
| | Trước khử trùng lặp | Sau khử trùng lặp |
|---|---:|---:|
| Số tin | 98.920 | 50.537 |
| Số quận / phường / đường | 7 / 47 / 1.941 | 7 / 47 / 1.938 |
| Số đơn vị đường×phường | 3.989 | 3.967 |
| Tin/đơn vị (trung bình; trung vị) | 24,8; 6 | 12,7; 4 |
| Đơn vị ≥ 10 tin | 1.619 | 1.168 |
| Đơn vị chỉ có 1 tin | 704 | 1.103 |

## (a) R² và R² điều chỉnh khi thêm lần lượt
| Mô hình | Số tham số | R² (trước) | R² đ.chỉnh (trước) | Số tham số | R² (sau) | R² đ.chỉnh (sau) |
|---|---:|---:|---:|---:|---:|---:|
| Chỉ biến kiểm soát | 5 | 0,0604 | 0,0603 | 5 | 0,0781 | 0,0781 |
| + Quận | 11 | 0,4135 | 0,4134 | 11 | 0,4310 | 0,4309 |
| + Phường | 51 | 0,6326 | 0,6324 | 51 | 0,6255 | 0,6251 |
| + Đường | 1.991 | 0,7873 | 0,7829 | 1.988 | 0,7678 | 0,7583 |
| + Đường×phường | 3.993 | 0,8063 | 0,7981 | 3.971 | 0,7906 | 0,7727 |

R² điều chỉnh có phạt số tham số: khi thêm đường×phường (gần 2.000 tham số), R² tăng 0,0190 (trước) và 0,0228 (sau) nhưng R² điều chỉnh chỉ tăng 0,0152 và 0,0144; khoảng chênh R² − R² điều chỉnh tăng từ 0,0044 lên 0,0082 (trước) và từ 0,0095 lên 0,0179 (sau). Mức tăng vẫn dương nên đơn vị đường×phường mang thêm thông tin thật, nhưng đây là chỉ số trong mẫu; 28% đơn vị (sau khử trùng lặp) chỉ có 1 tin, nên mức độ tổng quát hóa phải kiểm bằng spatial CV (GroupKFold theo đơn vị) ở bước sau.

## (b) Phân rã phương sai lồng (phần phương sai còn lại sau khi kiểm soát)
Tổng bình phương tuần tự (quận → phường → đường×phường); cột "hiệu chỉnh" đã trừ phần chênh lệch ngẫu nhiên (số tham số × phương sai dư) vì nhiều nhóm nhỏ làm phình tỷ lệ giữa-nhóm. Hình dùng cột hiệu chỉnh.

| Thành phần | Trước (thô) | Trước (hiệu chỉnh) | Sau (thô) | Sau (hiệu chỉnh) |
|---|---:|---:|---:|---:|
| Quận | 37,6% | 37,6% | 38,3% | 38,3% |
| Phường (trong quận) | 23,3% | 23,3% | 21,1% | 21,1% |
| Đường×phường (trong phường) | 18,5% | 17,6% | 17,9% | 16,0% |
| Phần còn lại | 20,6% | 21,5% | 22,7% | 24,7% |

**Kết luận fig4_variance.png.** Vị trí là yếu tố chính: quận, phường và đường×phường cùng giải thích khoảng 75% phương sai giá/m² còn lại sau khi kiểm soát diện tích và loại hình (sau khử trùng lặp); riêng quận chiếm 38%, nên giá khác nhau chủ yếu theo khu vực lớn. Đường×phường vẫn thêm khoảng 16% ngoài cấp phường, đủ lớn để biện minh chọn đơn vị này làm cấp đặc trưng ảnh vệ tinh/OSM; còn khoảng 25% là khác biệt riêng của từng tin (hướng, mặt tiền, tình trạng nhà, giá chào…), cần đặc trưng cấp tin. Khử trùng lặp hầu như không đổi cấu trúc (phần đường×phường giảm 1,6 điểm %, phần còn lại tăng 3,2 điểm %), nên kết luận không phụ thuộc vào việc khử trùng lặp, nhưng tin trùng làm phần giữa-nhóm trông chắc hơn thực tế.

## Điểm đáng ngờ bổ sung
- Phân rã dựa trên tên đường chưa chuẩn hóa (ví dụ "29/3", "2/9", "14B" có thể bị viết nhiều kiểu), nên số đơn vị 3.967–3.989 có thể hơi dư và phần đường×phường bị đánh giá thấp.
- R² điều chỉnh là chỉ số trong mẫu, chưa phải kiểm định ngoài mẫu.
- Ba hình R2 đã được vẽ lại để bỏ tên biến nội bộ khỏi nhãn (R2 phải chạy lại từ `data/raw/danang_raw.parquet` có sẵn trong máy, không tải gì mới).

---

# R5 — Tương quan giữa các đặc trưng (toàn bộ tập sau lọc)

Spearman, bỏ cặp thiếu theo từng cặp; n của từng ô ghi trên hình. Spearman dựa trên thứ hạng nên lấy ln không làm đổi hệ số. Nhà n = 22.513; Đất n = 28.024 (số tầng, phòng ngủ, phòng tắm của đất chỉ có 0,1–0,2% nên bỏ khỏi hình đất).

**Tương quan với ln(giá/m²):**
| Đặc trưng | Nhà (rho; n) | Đất (rho; n) |
|---|---|---|
| ln(Diện tích) | 0,049; 22.513 | 0,177; 28.024 |
| ln(Mặt tiền) | 0,094; 16.191 | 0,258; 22.317 |
| ln(Độ rộng đường) | 0,380; 4.196 | 0,312; 10.649 |
| Số tầng | 0,498; 7.234 | – |
| Số phòng ngủ | 0,266; 14.959 | – |
| Số phòng tắm | 0,330; 14.125 | – |

**Cặp đặc trưng trùng thông tin mạnh nhất:** Nhà: phòng ngủ–phòng tắm 0,785 (n=13.892); tầng–phòng tắm 0,711 (n=5.769); tầng–phòng ngủ 0,635 (n=6.099); diện tích–mặt tiền 0,597 (n=16.191); diện tích–độ rộng đường 0,560 (n=4.196). Đất: diện tích–mặt tiền 0,800 (n=22.317); diện tích–độ rộng đường 0,349 (n=10.649).

## VIF
VIF tính trên các tin có đủ ba giá trị (diện tích, mặt tiền, độ rộng đường). Bộ A = {ln diện tích, ln mặt tiền, ln độ rộng đường}; bộ B = {ln diện tích, mặt tiền/√diện tích, ln độ rộng đường}.

| | Nhà (n = 3.752) | Đất (n = 9.856) |
|---|---|---|
| VIF bộ A (diện tích; mặt tiền; độ rộng đường) | 2,29; 2,10; 1,21 | 4,05; 3,84; 1,16 |
| VIF bộ B (diện tích; mặt tiền/√diện tích; độ rộng đường) | 1,21; 1,01; 1,22 | 1,31; 1,14; 1,16 |
| Spearman(mặt tiền, diện tích) → Spearman(mặt tiền/√diện tích, diện tích) | 0,629 → −0,076 | 0,807 → 0,388 |
| Pearson(ln mặt tiền, ln diện tích) → Pearson(mặt tiền/√diện tích, ln diện tích) | 0,723 → 0,008 | 0,860 → 0,352 |

**Kết luận fig5_spearman_house.png.** Số phòng ngủ, số phòng tắm và số tầng trùng thông tin nhau nhiều (rho 0,64–0,79), nên khi đưa vào mô hình tuyến tính nên giữ số tầng (liên quan giá mạnh nhất, rho 0,50) và gộp hoặc chỉ giữ một trong hai số phòng; mô hình cây ít bị ảnh hưởng. Diện tích gần như không liên quan đến giá/m² (0,05) nhưng liên quan mặt tiền và độ rộng đường (0,56–0,60), còn độ rộng đường có liên quan giá khá hơn (0,38) nhưng chỉ có ở 4.196 tin nhà. Trên n nhỏ này cần thận trọng vì dữ liệu thiếu không ngẫu nhiên.

**Kết luận fig6_spearman_land.png.** Ở đất, mặt tiền và diện tích trùng thông tin rõ (rho 0,80; VIF bộ A khoảng 4), vì lô đất lớn thường rộng hơn. Đổi sang mặt tiền/√diện tích đưa VIF xuống 1,1–1,3 và tương quan với diện tích từ 0,81 xuống 0,39 (Pearson trên ln từ 0,86 xuống 0,35), nên nên dùng biến đã biến đổi này thay cho ln mặt tiền ở cả nhà và đất. Với giá/m², độ rộng đường (0,31) và mặt tiền (0,26) mạnh hơn diện tích (0,18).

# R4 — Độ phủ đặc trưng bóc bằng LLM trên đúng cột gốc

## Mức trùng giữa checkpoint và tập sau lọc (đã đo trước)
- `sample_index` của checkpoint là chỉ số dòng của bộ dữ liệu toàn quốc, còn tập sau lọc không giữ chỉ số gốc. Cách join: đọc cột tỉnh của 10 shard đã có trong máy (không tải gì mới) để dựng chỉ số toàn quốc của 185.973 tin Đà Nẵng, rồi ghép với `data/raw/danang_raw.parquet` theo thứ tự, rồi khớp tập sau lọc theo khóa (tên, mô tả, giá, diện tích).
- Kiểm tra chéo: diện tích LLM khớp diện tích gốc (lệch ≤ 0,5 m²) ở 94% số tin LLM có diện tích (820 tin).
- Checkpoint có 1.000 tin, **cả 1.000 đều thuộc Đà Nẵng**; **426 tin nằm trong tập sau lọc** (Nhà 205, Đất 221). Từ 300 trở lên nên làm đủ R4; không gọi lại LLM.

## Tỷ lệ có giá trị theo ba nguồn (n = 205 nhà; 221 đất)
"Gốc" = cột gốc đúng tên; "LLM" = bóc từ mô tả; "chỉ gốc"/"chỉ LLM" = chỉ nguồn đó có; hợp nhất = gốc trước, LLM bổ sung.

| Nhóm | Thông tin | Có ở gốc | Chỉ gốc | Có ở LLM | Chỉ LLM | Hợp nhất |
|---|---|---:|---:|---:|---:|---:|
| Nhà | Mặt tiền | 74,6% | 18,5% | 64,9% | 8,8% | 83,4% |
| Nhà | Độ rộng đường | 22,9% | 10,2% | 50,2% | 37,6% | 60,5% |
| Nhà | Số tầng | 35,6% | 4,4% | 78,5% | 47,3% | 82,9% |
| Nhà | Số phòng ngủ | 70,7% | 21,0% | 59,5% | 9,8% | 80,5% |
| Nhà | Số phòng tắm | 64,9% | 36,1% | 34,1% | 5,4% | 70,2% |
| Đất | Mặt tiền | 79,6% | 16,7% | 73,8% | 10,9% | 90,5% |
| Đất | Độ rộng đường | 38,0% | 13,1% | 61,5% | 36,7% | 74,7% |
| Đất | Số tầng / phòng ngủ / phòng tắm | 0% | 0% | 3,2% / 0,5% / 0% | 3,2% / 0,5% / 0% | 3,2% / 0,5% / 0% |

## Độ khớp trên các tin có cả hai nguồn
Mét: lệch ≤ 0,25; số tầng, phòng ngủ, phòng tắm: khớp đúng.

| Nhóm | Thông tin | n có cả hai | Khớp |
|---|---|---:|---:|
| Nhà | Mặt tiền | 115 | 93,9% |
| Nhà | Độ rộng đường | 26 | 92,3% |
| Nhà | Số tầng | 64 | 85,9% |
| Nhà | Số phòng ngủ | 102 | 97,1% |
| Nhà | Số phòng tắm | 59 | 83,1% |
| Đất | Mặt tiền | 139 | 92,8% |
| Đất | Độ rộng đường | 55 | 96,4% |

(Đất không có cặp số tầng/phòng ngủ/phòng tắm để so vì cột gốc trống.) Có 43 cặp lệch quá ngưỡng. 10 ví dụ lệch lớn nhất (gốc / LLM): độ rộng đường nhà 75 / 7,5; mặt tiền đất 8 / 30,9; mặt tiền nhà 20 / 40,7; mặt tiền đất 10 / 5; mặt tiền đất 10 / 5; số phòng tắm nhà 2 / 4; mặt tiền nhà 5 / 10; số phòng ngủ nhà 5 / 9; số tầng nhà 1 / 1,5; độ rộng đường nhà 2 / 3. Ví dụ đầu (75 m) cho thấy lỗi nằm ở cột gốc, không phải LLM; một số cặp khác chưa biết bên nào đúng vì chưa gán nhãn tay.

Cờ do LLM bóc (n = 426): `is_corner` = 1 ở 19,0% tin; `is_level4` = 1 ở 5,9% tin.

**Kết luận fig_llm_coverage.png.** Bóc từ mô tả bổ sung rõ nhất ở những cột gốc thưa: độ rộng đường tăng từ 22,9% lên 60,5% ở nhà và từ 38,0% lên 74,7% ở đất, số tầng của nhà tăng từ 35,6% lên 82,9%; mặt tiền, phòng ngủ, phòng tắm tăng thêm 5–11 điểm %. Độ khớp với cột gốc cao (83–97%), nên có thể dùng LLM làm nguồn bổ sung, nhưng số tầng (85,9%) và phòng tắm (83,1%) kém hơn và nên gán nhãn tay để biết bên nào sai. Với đất, LLM gần như không bóc được số tầng, phòng ngủ, phòng tắm (≤ 3,2%), nên bỏ các đặc trưng này khỏi mô hình đất.

## Điểm đáng ngờ bổ sung
- n của R4 nhỏ (205 nhà, 221 đất; chỉ 26 cặp độ rộng đường của nhà), nên các tỷ lệ khớp có sai số lớn (khoảng ±10 điểm % ở n=26). Mẫu 426 tin là phần giao với tập sau lọc của mẫu 1.000 tin; chưa biết mẫu gốc được chọn thế nào, nên chưa chắc đại diện.
- Đặc trưng phân tích trong R5 thiếu không ngẫu nhiên (độ rộng đường thiếu 81% ở nhà), nên tương quan và VIF của các tin có đủ ba giá trị (3.752 nhà, 9.856 đất) có thể lệch so với toàn bộ.
- Cách join R4 dựa trên khóa nội dung và thứ tự shard; đã kiểm chéo bằng diện tích (94% khớp) nhưng không có mã tin gốc để xác nhận tuyệt đối.

---

# Tuần 2

## A. Ranh giới 47 phường/xã (script `src/w2/build_wards.py`, hình `figures/fig_wards47_map.png`)
- **Tên phường trong dữ liệu theo NQ 1251 (hiệu lực 01/01/2025):** 47 phường trong tập sau lọc, không có tên cũ nào (Hòa Khê, Tam Thuận, Hải Châu I/II, An Hải Đông/Tây…); toàn bộ dữ liệu Đà Nẵng (169.183 tin có phường) cũng không có. 12 tên khớp cột tên mới của bảng quy đổi, 35 tên không có trong bảng (phường giữ nguyên). Tập sau lọc có 7 quận/huyện (Hoàng Sa chỉ 3 tin, đã bị loại).
- **Nguồn:** file HDX 2020 (`vnm_adm_gov_20201027.zip`) không còn; bộ HDX COD-AB hiện tại (25/09/2025) chỉ tới cấp tỉnh. Dùng **Kontur Boundaries Vietnam 28/06/2023** (dựng từ OSM, ODbL, 28,5 MB nén, tải từ HDX). Trong Đà Nẵng: 7 quận/huyện (cấp 7) và **56 phường/xã cũ** (cấp 10).
- **Gộp đa giác theo bảng quy đổi → 47 đơn vị.** Kiểm tra: 56 phường cũ đều gán được quận; mọi tên cũ trong bảng có trong Kontur; quận theo bảng = quận theo vị trí; tổng diện tích 56 phường = 7 quận/huyện = 985,4 km² (tỉ lệ 1,0000), chồng lấn 0, hình học hợp lệ, không đơn vị nào nhiều mảnh rời.
- **Khớp với dữ liệu:** 47/47 tên khớp, không lệch quận; **50.537/50.537 tin** gắn được vào một đa giác phường.
- **Đầu ra:** `data/interim/wards_danang_56_old.gpkg` (56 phường cũ, kèm tên 2025 và quận), `data/interim/wards_danang_47.gpkg` (47 đơn vị, kèm tên cũ đã gộp, dân số Kontur, số tin).
- **Kết luận cho hình:** Ranh giới 47 phường/xã theo NQ 1251 được dựng lại bằng cách gộp 56 phường/xã cũ từ OSM, khớp đủ tên với dữ liệu và phủ kín diện tích thành phố. Nhờ đó có thể cắt đường OSM theo phường để dựng đơn vị đường × phường cho bước lấy OSM và ảnh vệ tinh.
- **Điểm còn nghi ngờ:** (1) hai điều chỉnh một phần (Hòa Minh → Thanh Khê Tây; Thuận Phước → Thanh Bình) không tái tạo được; Hòa Minh có 3.743 tin (đông thứ 4) nên phần biên Hòa Minh/Thanh Khê Tây có thể lệch; (2) ranh giới OSM không phải ranh giới chính thức của nhà nước, độ chính xác hình học chưa đối chiếu; (3) bảng quy đổi lấy từ bài báo, mới kiểm tra nhất quán số học (56 − 9 = 47), chưa đối chiếu văn bản NQ 1251.
- Nguồn cần ghi trong báo cáo: Kontur Boundaries for Vietnam (2023), © OpenStreetMap contributors, ODbL.

## B. Chuẩn hóa tên đường (script `src/w2/step_a_e.py`, bảng `data/interim/street_keys.csv`)
- Sửa lỗi `src/lib/street_norm.py`: tiền tố "đường/phố/phường" trước đây bị cắt SAU khi bỏ dấu nên cắt nhầm họ "Dương" (22 tên, 854 tin) và "Phó Đức Chính" (182 tin); nay cắt khi còn dấu, 30/30 test đạt.
- Số tên đường: 1.938 (gốc) → 1.937 (NFC) → 1.924 (khóa chuẩn hóa). Đơn vị đường × phường: 3.967 → 3.962; đơn vị ≥10 tin: 1.168 → 1.166. Chỉ 5 đơn vị bị gộp trong cùng phường ("Số 5"/"5" ở 3 phường; Nguyễn Nghiễm/Nghiêm; hai dạng Unicode của Phan Văn Trường).
- Bỏ dấu thanh làm 13 khóa gộp tên khác dấu (Hà Bổng/Bồng, Lê Văn Thứ/Thủ, Nguyễn Bính/Bình, Hòa/Hóa/Hỏa Sơn…); trong dữ liệu chúng ở phường khác nhau nên không gộp đơn vị, nhưng gây khớp nhầm với OSM (vd "Hòa Sơn 6" ở xã Hòa Sơn khớp đường OSM "Hóa Sơn 6" ở Hòa Cường Nam; bước kiểm tra phường bắt được).

## C. Khớp đơn vị với đường OSM (script `archive/w2_archive/step_c_d.py`)
- OSM (Overpass, ảnh chụp 08/11/2026, ODbL): 8.660 way có tên trong khung bao → 8.479 way cắt 47 phường; 4.192 tên, 4.070 khóa. Lưu `data/external/osm/osm_named_highways_danang.{json,gpkg}`.
- Khớp tên (3.962 đơn vị, 50.537 tin): exact 3.582 đơn vị / 46.988 tin (93,0%); fuzzy 93 / 745 (1,5%); none 287 / 2.804 (5,5%).
- **Fuzzy không đáng tin:** 48/93 đơn vị fuzzy (364 tin) lệch phần chữ số ("Bàu Mạc 20"→"Bàu Mạc 2", "Hòa Minh 23"→"Hòa Minh 3"); nhiều cặp không lệch số cũng sai ("Nguyễn Thành"→"Nguyễn Hanh", "Thanh Huy"→"Thanh Thủy", "Tân Hòa 9"→"An Hòa 9"). Cặp đúng: Phan Chu Trinh→Phan Châu Trinh, Kha Vạn Cân (OSM ghi "Vạng"), Hằng Phương Nữ Sỹ/Sĩ, Cầu Đỏ Túy Loan.
- Phân loại (đường OSM cùng khóa nằm trong phường đã nới 30 m, dài ≥30 m):

| Loại | Đơn vị | Tin |
|---|---|---|
| 1. Khớp tên và cắt phường | 2.043 (51,6%) | 41.186 (81,5%) |
| — trong đó chỉ exact | 1.999 | 40.664 (80,5%) |
| 2. Khớp tên, không cắt phường | 1.632 (41,2%) | 6.547 (13,0%) |
| 3. Không khớp tên | 287 (7,2%) | 2.804 (5,5%) |

- Độ nhạy theo ngưỡng (số đơn vị loại 1): không nới 2.003; nới 30 m 2.043; nới 100 m 2.203.
- Loại 2, khoảng cách từ đường OSM đến phường ghi trong tin: <300 m 459 đơn vị/2.142 tin; 300 m–1 km 481/1.680; 1–3 km 479/1.881; >3 km 213/844. Nhiều nhất ở Hòa Hiệp Nam (873 tin, chủ yếu "Số 5"), An Hải Bắc (765; đường OSM nằm ở An Hải Nam), Phước Mỹ (539), Hòa Quý (460).
- Loại 3 chủ yếu là tên khu dân cư/khu vực chứ không phải tên đường (An Thượng 281 tin, Mỹ Khê, Bình An, Bàu Mạc, Khái Tây, Đông Hải, Mỹ An), đường tỉnh ĐT 602/605 (OSM có thể chỉ ghi `ref`, không ghi `name`), 19 đơn vị tên dạng số.

## D. Hình học đơn vị (`data/interim/units_geom.gpkg`)
- 2.043 đơn vị loại 1 (41.186 tin), mỗi dòng: mã đơn vị, tên, phường, tên OSM, kiểu khớp, cờ `fuzzy_lech_so`, số tin, chiều dài trong phường. Chiều dài: trung vị 329 m, p10 117 m, p90 1.299 m, lớn nhất 20,9 km (Quốc lộ 14G ở Hòa Phú; Yết Kiêu và Hoàng Sa ở Thọ Quang ~18 km).
- Bảng đầy đủ mọi đơn vị và phân loại: `data/interim/units_match.csv`.

## E. Mẫu gán nhãn (`data/labels/label_sample.csv`)
- 150 tin (seed 42): 75 nhà (68 Nhà, 4 Biệt thự/Nhà liền kề, 3 Shophouse), 75 đất; mô tả trung vị 406 ký tự. `id` = `r<số dòng>` trong `data/raw/danang_raw.parquet` (đã kiểm tra nối ngược); bảng nối toàn bộ `data/interim/scope_ids.csv`. 8 tin nối được tới >1 dòng gốc (nội dung y hệt) bị loại khỏi diện chọn mẫu.

## Điểm đáng ngờ còn lại (Tuần 2)
1. **Ngày đăng:** 1.189 tin gốc (196 tin trong `df_scope`) có ngày dạng không phần lẻ giây bị đọc thành rỗng ở notebook R2; ảnh hưởng hình theo tháng và việc chọn tin mới nhất khi khử trùng lặp. Sửa bằng `format="ISO8601"` (chưa làm, cần tạo lại `df_scope`).
2. **Phường ghi trong tin có thể sai:** 2.142 tin loại 2 có đường cách phường <300 m (giáp ranh, nới ngưỡng có thể cứu), nhưng 2.725 tin có đường cách >1 km: hoặc tin ghi sai phường, hoặc có hai đường cùng tên mà OSM thiếu một, hoặc ranh giới/bảng quy đổi sai (cụm An Hải Bắc → An Hải Nam đáng kiểm tra).
3. **Fuzzy:** nên bỏ khớp fuzzy khi lệch chữ số và duyệt tay ~45 cặp còn lại trước khi dùng.
4. **Đơn vị rất dài** (quốc lộ, đường ven biển >10 km): đặc trưng ảnh/OSM lấy trung bình dọc cả đoạn có thể không đại diện cho vị trí tin.

## F. Gắn vị trí cho từng tin theo quyết định 08/11/2026 (script `src/w2/step_location.py`, xem `decision_log.md`)
- `match_names` chỉ còn exact (fuzzy tắt; nếu bật phải cùng chữ số), 35 test đạt.
- Khớp theo `ref` OSM (đã tải thêm 10 way chỉ có ref, 17 KB): 25 đơn vị không khớp tên có ref; 19 đơn vị (318 tin) qua kiểm tra phường (ĐT 601/602/605, Quốc lộ 1A→QL.1).
- **Mỗi tin một dòng (`data/interim/listing_location.parquet`, 50.537 tin):**

| Lý do | Đơn vị | Tin | Mức vị trí |
|---|---|---|---|
| exact (đường cắt phường) | 1.999 | 40.664 (80,5%) | đường × phường |
| giap_ranh (cách < 300 m) | 446 | 2.089 (4,1%) | đường × phường, cờ giáp ranh |
| ref | 19 | 318 (0,6%) | đường × phường |
| lech_xa (cách ≥ 300 m) | 1.143 | 4.241 (8,4%) | phường |
| khong_khop | 355 | 3.225 (6,4%) | phường |

  Tổng: **43.071 tin (85,2%) ở mức đường × phường**, 7.466 (14,8%) ở mức phường. `lech_xa` gồm 472 đơn vị/1.648 tin cách 300 m–1 km (khoảng chưa có quyết định; xếp tạm vào mức phường) và 671 đơn vị/2.593 tin cách > 1 km.
- **Chẩn đoán lệch > 1 km (`data/interim/ward_mismatch.csv`):** 240 cặp (phường trong tin → phường OSM chính). Cặp lớn nhất Hòa Hiệp Nam → Hòa Liên (648 tin) gần như toàn bộ là "Số 5" (đường đánh số trùng tên ở nhiều nơi). 32 đơn vị/820 tin là đường tên dạng số. Bỏ đường số: 639 đơn vị/1.773 tin, 217 cặp, 5 cặp đầu chỉ 30,5% số tin, cặp phường giáp nhau 30,2%, trung vị 1 tin/đơn vị (384 đơn vị chỉ 1 tin). Tỉ lệ lệch cao nhất ở các xã Hòa Vang (Hòa Khương 50%, Hòa Sơn 42%, Hòa Phong 41%) và Hòa Hiệp Nam/Bắc (~37%).
- **Cụm An Hải (`figures/fig_anhai_check.png`):** tin ghi An Hải Nam (exact, 1.126 tin) có đường nằm chủ yếu ở An Hải Đông cũ (664) và An Hải Tây cũ (323), chỉ 86 ở An Hải Bắc cũ → khớp bảng quy đổi (An Hải Nam = Đông + Tây). Tin ghi An Hải Bắc (exact, 3.175 tin): 2.196 ở An Hải Bắc cũ, 478 ở Đông cũ, 264 ở Tây cũ, 237 ngoài ba phường; các đường lệch là dải đường ngay phía nam An Hải Bắc (Lê Hữu Trác, Nguyễn Văn Thoại, Phạm Quang Ảnh…).
- **Kết luận hình An Hải:** Tin ghi An Hải Nam rơi đúng vào hai phường cũ được gộp, nên bảng quy đổi và ranh giới của An Hải Nam đáng tin. Khoảng 23% tin ghi An Hải Bắc thực ra nằm trên các đường phía nam ranh giới, trải ở cả An Hải Đông và Tây cũ, nên giống tin ghi phường theo tên quen gọi hơn là một lỗi ranh giới đơn lẻ.
- **Nhận định chung:** lệch > 1 km **rải rác** (nhiều cặp, phần lớn đơn vị 1 tin), nghiêng về tin ghi sai phường hoặc trùng tên đường (đường số, đường cùng tên ở nơi khác mà OSM thiếu); **không** thấy dấu hiệu một ranh giới sai tập trung. Ngoại lệ có cấu trúc: đường đánh số (Số 5, 10, 14B…) cần quy tắc riêng.
- **Hình học và điểm:** `data/interim/units_geom.gpkg` 2.464 đơn vị (exact 1.999, giáp ranh 446, ref 19), 43.071 tin; chiều dài trung vị 299 m, p90 1.209 m, lớn nhất 32.980 m (Quốc lộ 1A ở Hòa Hiệp Bắc). `data/interim/unit_points.gpkg`: **6.960 điểm**; trung vị 2 điểm/đơn vị; 1.030 đơn vị chỉ 1 điểm; 40 đơn vị chạm trần 20 điểm; mọi điểm nằm trên đường (lệch tối đa 0,00 m).
- **Điểm đáng ngờ mới:** (1) đường hai chiều tách làm hai way trong OSM (quốc lộ, đường lớn) làm chiều dài bị tính gấp đôi và điểm lấy mẫu dày gấp đôi (QL 1A ở Hòa Hiệp Bắc 33 km là ví dụ); (2) đường đánh số trùng tên ở nhiều phường: kể cả đơn vị "exact" có thể khớp sai nếu phường có nhiều đường số trùng nhau; (3) khoảng 300 m–1 km (1.648 tin) chưa có quyết định.

## G. Hoàn thiện gắn vị trí (quyết định 08/11/2026 lần 2, `decision_log.md`)
- Gộp đường hai chiều: bỏ 1.167/6.328 đoạn way ở 203 đơn vị; tổng chiều dài các đơn vị mức đường × phường 1.637 km → 1.421 km.
- Đường tên dạng số còn ở mức đường × phường: 8 đơn vị/40 tin; chuyển về mức phường 1 đơn vị/4 tin ("Số 5" ở An Hải Bắc, 2 cụm cách > 500 m). Phần lớn đường số lệch đã ở mức phường từ trước (lech_xa).
- **Mức vị trí (50.537 tin): đường × phường 43.067 (85,2%); phường 7.470 (14,8%).** Lý do: exact 40.660 (80,5%), lech_xa 4.241 (8,4%), khong_khop 3.225 (6,4%), giap_ranh 2.089 (4,1%), ref 318 (0,6%), so_trung_ten 4.
- `data/interim/units_geom.gpkg`: 2.463 đơn vị; chiều dài trung vị 298 m, p90 1.115 m, lớn nhất 27.604 m (ĐT 601 ở Hòa Bắc). `data/interim/unit_points.gpkg`: **6.349 điểm** (trước: 6.960); trung vị 2 điểm/đơn vị; 1.046 đơn vị 1 điểm; 13 đơn vị 20 điểm.

> **Lưu ý đọc file:** các mục R1–R5 ở đầu file giữ số tính trước khi sửa lỗi ngày đăng; số đã chạy lại nằm ở mục H bên dưới và trong `results/w1/r1_r3_results.json`, `results/w1/r5_results.json` (bản cũ ở `archive/backup_truoc_sua_ngay/`). Hình `figures/fig1..fig6` đã được vẽ lại từ số mới.

## H. Sửa lỗi ngày đăng, tạo lại `df_scope`
- Dùng `format="ISO8601"`: tin không có ngày 196 → 0. Tin bị đọc lỗi tập trung ở 01–03/2026 (1.053/1.189 tin gốc), tức tin MỚI bị coi là cũ nhất khi khử trùng lặp.
- Phễu không đổi (50.537 tin). 89 tin được thay bằng bản mới hơn trong nhóm trùng. Nhà/đất 22.514/28.023 (trước 22.513/28.024).
- Số tuần 1 đổi rất ít: R² điều chỉnh 0,6251 → 0,6252 (đến phường), 0,7727 → 0,7728 (đường × phường); n của VIF 3.752 → 3.738 (nhà), 9.856 → 9.835 (đất); tin LLM trong phạm vi 426 → 428 (khớp theo nội dung). Phân rã phương sai đổi < 0,01 điểm %. Báo cáo tuần 1 không cần sửa kết luận.
- Vị trí không đổi: 85,2% / 14,8%, 6.349 điểm. Bản cũ ở `archive/backup_truoc_sua_ngay/`. Mẫu 150 tin giữ nguyên (cả 150 id còn trong phạm vi).

## I. Bóc đặc trưng bằng regex, miễn phí (`src/lib/regex_extract.py`, `src/w2/step_tab_features.py`, bảng `data/interim/tab_features.parquet`)
Độ phủ toàn bộ 50.537 tin (cột gốc → gốc + regex), giá trị ngoài khoảng hợp lý trong cột gốc đã bỏ (vd mặt tiền 9.080.000 m):

| Đặc trưng | Nhà | Đất |
|---|---|---|
| Độ rộng đường | 18,5% → 56,9% | 37,9% → 74,8% |
| Số tầng | 32,0% → 86,3% | không xét |
| Mặt tiền | 71,9% → 82,1% | 79,6% → 89,0% |
| Phòng ngủ | 66,4% → 74,5% | không xét |
| Phòng vệ sinh | 62,7% → 67,5% | không xét |

Ba cách đối chiếu, chưa cách nào là nhãn người:
1. **Với cột gốc** (tin có cả hai, n = 2.169–18.002): khớp 88,7–93,3%.
2. **Với LLM cũ** (389 tin thuộc đúng dòng trong `df_scope`; không dùng để sửa regex): regex khớp LLM 88,1–100%. Độ phủ gốc + regex so với gốc + LLM: độ rộng đường nhà 58,2% / 58,8%, đất 75,9% / 75,4%; số tầng 82,5% / 82,5%; phòng ngủ 75,3% / 79,4%. Lô góc: LLM 73 tin, regex 50, chung 44, nên hai bên định nghĩa khác nhau.
3. **Với nhãn LLM đọc, 40 tin mới** (`src/w2/step_regex_holdout.py`; regex đã đóng băng, nhãn gán trước khi chạy regex): tìm đúng mặt tiền 31/31, độ rộng đường 28/29, số tầng 22/24, phòng ngủ 18/19, phòng vệ sinh 12/13. Mẫu nhỏ.

Trên 150 tin mẫu (`results/w2/prelabel_check.csv`) regex khớp cao hơn, nhưng số đó lạc quan vì regex đã được sửa theo chính các ca sai của mẫu này.

**Kết luận:** regex đạt độ phủ gần bằng LLM mà không tốn tiền, nên chưa cần chạy LLM trả phí. Còn thiếu độ chính xác đo bằng nhãn người.

## J. Kiểm tra dữ liệu còn nợ từ tuần 1 (`src/w2/step_data_checks.py`, cờ ở `results/w2/data_flags.parquet`; chỉ gắn cờ, không xóa tin)
- **Diện tích của nhà là diện tích đất:** 3.623 tin nhà ghi rõ diện tích đất; cột diện tích khớp (±5%) 97,4%, lớn hơn trên 1,3 lần 1,5% (54 tin).
- **Tin thuê sót:** 231 tin có chữ thuê trong tiêu đề mà không có từ bán; 8 tin mẫu đều là tin bán đang cho thuê. 0 tin vừa có giá theo tháng vừa tổng giá < 1 tỷ. Chưa thấy tin thuê thật, nhưng mới đọc 8 tin.
- **Giá trong mô tả so với cột giá:** đọc được 38.764 tin (76,7%); lệch > 20%: 487 tin (1,26%); lệch gấp đôi trở lên: 255 tin. Một số là lỗi nhập ("1,36 tỷ" trong khi tiêu đề ghi 13,6 tỷ), một số là tin dự án ("chỉ từ 1,2 tỷ" là tiền trả trước).
- **Nhiều lô/nhiều căn:** 4.235 tin (8,38%), chủ yếu "cặp đất"; **tin dự án:** 1.425 tin (2,82%). Hai nhóm này mô hình sai nhiều hơn (sai số ln 0,254 và 0,262 so với 0,212–0,214).
- Bỏ 484 tin nghi ngờ nhất chỉ làm R² đổi 0,7971 → 0,7989, nên kết luận không phụ thuộc các tin này. Các tin mô hình sai nặng nhất phần lớn là lỗi nhập giá hoặc diện tích gấp 10 lần.

## K. Khung đánh giá và kết quả mô hình (`src/lib/eval_lib.py`, `results/w2/folds.parquet`, `results/w2/summary_table.csv`, hình `figures/fig_model_compare.png`)
Fold cố định, 4 kịch bản: chia ngẫu nhiên; đường chưa thấy (GroupKFold theo đơn vị, 3.962 đơn vị); phường chưa thấy (GroupKFold theo phường, 47 phường); tin tương lai (học đến 12/2025: 37.040 tin, kiểm tra từ 01/2026: 13.497 tin). Mô hình LightGBM cùng một cấu hình, chưa tinh chỉnh, một seed. Mức giá khu vực tính lại trong từng fold, không dùng tin kiểm tra.

| R² [KTC 95%] | Ngẫu nhiên | Đường chưa thấy | Phường chưa thấy | Tin tương lai |
|---|---|---|---|---|
| Diện tích + loại hình | 0,081 | 0,072 | 0,037 | 0,037 |
| Thêm mức giá khu vực | 0,735 | 0,586 | 0,231 | 0,702 |
| Đặc trưng bảng, không vị trí | 0,532 | 0,500 | 0,443 | 0,511 |
| Cột gốc + mức giá khu vực | 0,836 | 0,719 | 0,086 | 0,823 |
| **Mốc:** gốc + regex + mức giá khu vực | 0,878 | 0,797 [0,778; 0,813] | 0,259 [−0,221; 0,645] | 0,869 |
| Bảng + tọa độ, không mức giá khu vực | 0,865 | 0,831 [0,816; 0,844] | 0,783 [0,716; 0,814] | 0,859 |
| Mốc + tọa độ | 0,884 | 0,830 | 0,707 | 0,874 |
| Mốc + ảnh Sentinel-2 | 0,888 | 0,832 [0,815; 0,846] | 0,734 [0,647; 0,793] | 0,878 |
| Mốc + OSM | 0,889 | 0,842 [0,827; 0,855] | 0,778 [0,649; 0,839] | 0,878 |
| Mốc + OSM + ảnh Sentinel-2 | 0,890 | 0,841 | 0,771 | 0,878 |

Sai số % trung vị của giá/m² (mốc → mốc + OSM): ngẫu nhiên 11,6% → 10,7%; đường chưa thấy 16,2% → 13,1%; phường chưa thấy 31,5% → 16,4%; tin tương lai 12,2% → 11,7%.

- **Regex có giá trị thật:** thêm vào cột gốc làm R² tăng 0,042 (ngẫu nhiên), 0,078 (đường chưa thấy), 0,046 (tin tương lai).
- **Đối chứng tọa độ (quan trọng):** phần lớn mức tăng của OSM là do biết vị trí. Ở phường chưa thấy, chỉ thêm tọa độ đã đạt 0,783, bằng mốc + OSM. Phần OSM thêm được ngoài tọa độ: đường chưa thấy +0,012 [+0,008; +0,017]; ngẫu nhiên +0,005; tin tương lai +0,004; phường chưa thấy +0,068 [−0,045; +0,170], chưa phân biệt được với 0.
- **Ảnh Sentinel-2 10 m:** có tín hiệu khi đứng riêng, nhưng thêm vào OSM gần như bằng 0: đường chưa thấy −0,0003 [−0,003; +0,002], phường chưa thấy −0,006 [−0,022; +0,006]. So với mốc + tọa độ: đường chưa thấy +0,002 [−0,003; +0,007]. Bốn bộ encoder và bộ chỉ số dễ giải thích (cây xanh, xây dựng, nước, độ cao) cho kết quả gần nhau (`results/w2/sat_compare.csv`).
- **Hai bước theo phần dư (như paper) kém hơn đưa trực tiếp vào mô hình:** OSM ở đường chưa thấy 0,821 so với 0,842; phường chưa thấy 0,437 so với 0,778. Ảnh theo phần dư sau M7: đường chưa thấy +0,001 [−0,001; +0,003].
- **Mức giá khu vực gây hại ở phường chưa thấy** (0,259, thấp hơn bảng không vị trí 0,443): Ngũ Hành Sơn có hai phường lớn giá rất khác nhau (Mỹ An ln 5,06, Hòa Hải ln 4,09), bỏ một phường thì mức giá quận sai nhiều. Kịch bản này chỉ có 47 phường nên khoảng tin cậy rộng.
- **Theo nhóm, mốc + OSM:** đường chưa thấy: nhà 0,773, đất 0,859; phường chưa thấy: nhà 0,728, đất 0,778. Theo quận (đường chưa thấy): Ngũ Hành Sơn 0,828 đến Hải Châu 0,629.
- **Kết luận hình `fig_model_compare.png`:** Vị trí và đặc trưng bóc từ mô tả giải thích phần lớn chênh lệch giá, trong khi OSM chỉ thêm khoảng 0,01 ngoài tọa độ ở đường chưa thấy. Ảnh Sentinel-2 10 m không thêm được gì rõ rệt khi đã có OSM hoặc tọa độ. Vì vậy mốc so sánh đúng cho mọi nguồn dữ liệu vị trí phải gồm cả tọa độ, không chỉ mức giá khu vực.

**Đóng góp từng nhóm** (đường chưa thấy; `results/w2/feature_groups.csv`, `results/w2/osm_groups.csv`; hình `figures/fig_feature_groups.png`). R² giảm khi bỏ: cờ từ mô tả 0,031; độ rộng đường 0,027; tháng đăng 0,018; số tầng 0,014; mặt tiền 0,007; phòng ngủ + vệ sinh 0,002; hướng nhà 0,001 (khoảng tin cậy chạm 0). R² tăng khi thêm riêng một nhóm OSM: khoảng cách 0,038; tiện ích 0,033; công trình 0,018; sử dụng đất 0,013; đường 0,005 (khoảng tin cậy chứa 0); phường 0,005.
- **Kết luận hình `fig_feature_groups.png`:** Độ rộng đường, các cờ như kiệt/mặt tiền/lô góc, tháng đăng và số tầng đóng góp rõ, nên đáng giữ; số phòng ngủ, phòng vệ sinh và hướng nhà gần như không thêm gì, có thể bỏ để mô hình gọn hơn. Mỗi nhóm OSM đo riêng nên có phần trùng nhau và trùng với vị trí; không cộng các con số này lại.

## L. OSM và ảnh vệ tinh: dữ liệu đã có
- **OSM** (`src/w2/step_osm_download.py`, `src/w2/step_osm_features.py`): 6.872 tiện ích, 54.894 công trình, 1.656 vùng sử dụng đất, sông và bờ biển (31 MB; lớp nước là bản chụp 24/07/2026 từ máy chủ dự phòng, còn lại 08/11/2026). 52 đặc trưng cho 2.463 đơn vị; 7.470 tin mức phường nhận trung bình phường. Bảng: `data/interim/listing_osm_features.parquet`.
- **Lớp công trình OSM thiếu nhiều:** tỉ lệ phủ quanh đường trung tâm rất thấp (Lê Duẩn 0,02; Bạch Đằng 0,04) và Hòa Vang có nhiều công trình hơn Thanh Khê; không nên diễn giải là mật độ xây dựng thật.
- **Không dùng Esri** vì điều khoản (`decision_log.md`). **Sentinel-2** (`src/w2/step_s2_composite.py`): trung vị điểm ảnh không mây của 20 cảnh, 03–09/2025, 10 m, 50,8 × 32 km, 115 MB; tại 6.349 điểm, số quan sát sạch trung vị 8, tối thiểu 2. Độ cao Copernicus DEM 44 MB. Hình `figures/fig_s2_composite.png`.
- **Đặc trưng ảnh** (`src/w2/step_s2_features.py`, `data/interim/sat/`): 23 chỉ số; ResNet50 ImageNet và ResNet50 SSL4EO-S12 (huấn luyện trên Sentinel-2, CC-BY-4.0), cửa sổ 1,12 km và 2,24 km, PCA 32 chiều. Biến thiên giữa đơn vị lớn hơn trong đơn vị (0,88–0,92 so với 0,07–0,21).
- **Kết luận hình `fig_s2_composite.png`:** Ảnh tổng hợp phủ kín khung, không còn điểm lấy mẫu nào thiếu quan sát, và các điểm nằm đúng trên vùng đô thị dọc đường. Độ phân giải 10 m thấy được khu xây dựng, cây xanh, sông, biển nhưng không thấy từng căn nhà.

## M. Mẫu gán nhãn có gợi ý
`data/labels/label_sample_prefill.csv`: 150 tin cùng `data/labels/label_sample.csv`, có sẵn nhãn gợi ý do LLM đọc; `src/w2/label_tool.html` tự điền vào form. Có nguy cơ người soát bị ảnh hưởng bởi gợi ý (thiên lệch neo); muốn đo độc lập thì gán mù bằng `label_sample.csv`. Khuyến nghị: gán mù 50 tin đầu rồi so với gợi ý để đo mức đồng ý (`decision_log.md` mục 9).

## N. Đo TP.HCM và Hà Nội bằng đúng 6 bước lọc (chỉ đo, không đổi phạm vi dự án)
Script `src/w2/do_hcm_hn.py`, số gốc ở `results/w2/do_hcm_hn/` (`log.txt`, `ket_qua_*.json`, `phuong_*.csv`). Đọc từ cache bộ HF, không tải thêm nguồn nào; không dựng ranh giới, không lấy OSM, không lưu `df_scope` cho hai thành phố. Chạy Đà Nẵng qua cùng code: **khớp `results/w1/funnel.csv` ở cả 7 dòng** và khớp số đơn vị trong R3 (3.967; 1.168).

**Số tin sau từng bước** (trong ngoặc: % mất so với bước trước)
| Bước | Đà Nẵng | TP.HCM | Hà Nội |
|---|---:|---:|---:|
| 0. Toàn bộ | 185.973 | 1.357.526 | 1.140.542 |
| 1. Loại tin cho thuê | 185.968 (0,00%) | 1.357.391 (0,01%) | 1.140.471 (0,01%) |
| 2. Giữ Đất/Nhà/Biệt thự/Shophouse | 155.239 (16,52%) | 1.077.497 (20,62%) | 836.895 (26,62%) |
| 3. Giá và diện tích > 0 | 144.876 (6,68%) | 1.013.963 (5,90%) | 778.152 (7,02%) |
| 4. Đủ tên đường và phường | 100.934 (30,33%) | 633.543 (37,52%) | 515.162 (33,80%) |
| 5. Giá/m² trong [p1, p99] theo loại | 98.920 (2,00%) | 620.942 (1,99%) | 504.919 (1,99%) |
| 6. Khử trùng lặp | 50.537 (48,91%) | 298.703 (51,90%) | 262.410 (48,03%) |
| Còn lại so với ban đầu | 27,17% | 22,00% | 23,01% |

**Đơn vị đường × phường sau khử trùng lặp** (đơn vị tính như R3: quận + phường + đường)
| | Đà Nẵng | TP.HCM | Hà Nội |
|---|---:|---:|---:|
| Số quận/huyện | 7 | 22 | 30 |
| Số phường (quận + phường) | 47 | 272 | 488 |
| Số tên phường khác nhau | 47 | 174 | 464 |
| Số tên đường khác nhau | 1.938 | 2.751 | 1.571 |
| Số đơn vị | 3.967 | 10.747 | 7.980 |
| Đơn vị ≥ 10 tin | 1.168 | 2.983 | 2.394 |
| Đơn vị chỉ 1 tin | 1.103 | 3.695 | 2.553 |
| Tin/đơn vị (trung bình; trung vị) | 12,7; 4 | 27,8; 3 | 32,9; 3 |
| Tỷ lệ tin nằm trong đơn vị ≥ 10 tin | 83,6% | 93,4% | 94,4% |
| Số đơn vị nếu không tính quận (≥ 10 tin) | 3.967 (1.168) | 10.247 (2.954) | 7.976 (2.393) |

**Phân bố loại hình**
| Loại hình | Đà Nẵng: gốc → cuối | TP.HCM: gốc → cuối | Hà Nội: gốc → cuối |
|---|---|---|---|
| Đất | 51,5% → 55,5% | 11,9% → 10,0% | 15,9% → 15,8% |
| Nhà | 26,4% → 40,2% | 62,1% → 86,5% | 48,2% → 75,4% |
| Biệt thự/Nhà liền kề | 3,8% → 2,6% | 4,6% → 2,9% | 8,1% → 7,9% |
| Shophouse | 1,8% → 1,7% | 0,7% → 0,6% | 1,1% → 0,9% |
| Căn hộ chung cư | 16,5% → bị bỏ | 20,6% → bị bỏ | 26,6% → bị bỏ |
| Số tin | 185.973 → 50.537 | 1.357.526 → 298.703 | 1.140.542 → 262.410 |

Trung vị giá/m² cuối cùng (triệu đồng/m²):
| Loại hình | Đà Nẵng | TP.HCM | Hà Nội |
|---|---:|---:|---:|
| Nhà | 100,0 | 135,0 | 255,8 |
| Đất | 72,3 | 61,8 | 119,1 |

**20 tên phường ví dụ** (lấy ngẫu nhiên trong các phường còn tin sau lọc, seed 42; cột `ward_name` không có tiền tố "Phường/Xã")
- **TP.HCM** (quận: phường): 11: 8; Bình Chánh: Vĩnh Lộc B; 6: 7; Bình Thạnh: 25; Nhà Bè: Nhà Bè; Bình Tân: Bình Hưng Hòa B; Phú Nhuận: 7; 3: 14; Củ Chi: Phước Thạnh; Tân Bình: 10; Hóc Môn: Hóc Môn; Tân Phú: Tân Thành; Thủ Đức: Linh Đông; 7: Bình Thuận; Củ Chi: Tân An Hội; Nhà Bè: Hiệp Phước; Thủ Đức: Linh Xuân; Cần Giờ: Long Hòa; Bình Chánh: Bình Hưng; 4: 8.
- **Hà Nội** (quận: phường): Cầu Giấy: Nghĩa Đô; Phú Xuyên: Phượng Dực; Đông Anh: Kim Chung; Gia Lâm: Dương Xá; Thạch Thất: Thạch Xá; Ứng Hòa: Quảng Phú Cầu; Mê Linh: Tiền Phong; Chương Mỹ: Tốt Động; Gia Lâm: Phù Đổng; Sóc Sơn: Đức Hòa; Ba Vì: Tây Đằng; Cầu Giấy: Dịch Vọng; Đông Anh: Võng La; Thường Tín: Lê Lợi; Quốc Oai: Ngọc Liệp; Thanh Xuân: Thượng Đình; Đông Anh: Cổ Loa; Bắc Từ Liêm: Liên Mạc; Hoàng Mai: Tân Mai; Đông Anh: Nguyên Khê.

**Nhận định: cả hai thành phố dùng tên SAU đợt sắp xếp 01/01/2025 và TRƯỚC đợt hai cấp 01/07/2025, giống Đà Nẵng.** 20 tên ví dụ chỉ đủ để loại hệ sau 07/2025 (vẫn có quận/huyện, có phường đánh số); phần lớn các tên này không đổi qua đợt 01/2025 nên không tự phân biệt được hai mốc đầu. Phân biệt dựa vào phép dò tên trên toàn bộ tin gốc:

| Kiểm tra | TP.HCM (NQ 1278) | Hà Nội (NQ 1286) |
|---|---|---|
| Tên đã bị xóa từ 01/2025 | 31 tên ở 9 quận: 0 tin | 12 tên ở 4 quận: 0 tin |
| Tên mới từ 01/2025 | Rạch Ông 194, Hưng Phú 88, Xóm Củi 19 tin | Thịnh Quang 5.015, Thanh Nhàn 3.675, Phương Liên - Trung Tự 1.486, Văn Miếu - Quốc Tử Giám 29 tin |
| Phường nhận sáp nhập, phải còn (đối chứng) | 10/10 tên có tin (666–5.526) | 7/7 tên có tin (761–4.128) |
| Tên dự kiến sau 07/2025 | 28 tên: 0 tin | 8 tên: 0 tin |
| Số cặp quận + phường trong tin gốc | 274, gồm 1 cặp nhiễu (quận 12: Vĩnh Lộc A, 1 tin), tức 273, bằng số chính thức sau 01/2025 | 520 có quận, ít hơn 526 chính thức 6 đơn vị (chưa kiểm tra đơn vị nào) |

Ngoài ra, cột tỉnh vẫn tách Bình Dương (150.377 tin) và Bà Rịa - Vũng Tàu (45.885 tin), và các tên mới có tin từ 06/2025 đến 03/2026. Tức nền tảng giữ nguyên danh mục địa chỉ cũ cả sau 07/2025. Danh sách tên mốc lấy từ báo tóm tắt nghị quyết ([NQ 1278](https://tuoitre.vn/plo/chinh-thuc-co-nghi-quyet-ve-sap-nhap-cac-phuong-cua-tphcm-tu-nam-2025-post821094.html), [NQ 1286](https://nhandan.vn/ocop/ha-noi-sap-xep-109-don-vi-hanh-chinh-cap-xa-de-hinh-thanh-56-don-vi-hanh-chinh-cap-xa-moi-tai-20-quan-huyen-thi-xa-post846247.html), [tên dự kiến TP.HCM sau 07/2025](https://www.sggp.org.vn/chi-tiet-102-phuong-xa-moi-cua-tphcm-post791275.html)), chưa đối chiếu văn bản gốc; tên dự kiến của TP.HCM là phương án 102 đơn vị trước khi chốt. 8 tên dự kiến của Hà Nội (Hoàn Kiếm, Ba Đình, Đống Đa, Hai Bà Trưng, Cầu Giấy, Tây Hồ, Hoàng Mai, Từ Liêm) chủ yếu lấy theo trí nhớ của LLM, chỉ "Hoàn Kiếm" thấy trong kết quả tìm kiếm, chưa đọc danh sách 126 đơn vị; đã bỏ "Long Biên" vì đây cũng là tên phường cũ. Vì vậy dòng này của Hà Nội chỉ là bằng chứng phụ.

**Lưu ý khi đọc số**
1. **Khóa trùng lặp không có quận.** TP.HCM có nhiều phường đánh số trùng tên giữa các quận (20 tên ở hơn một quận), nên quy tắc cũ có thể gộp nhầm tin khác quận. Nếu thêm quận vào khóa, TP.HCM còn 298.957 tin (thêm 254), Hà Nội và Đà Nẵng không đổi. Bảng trên vẫn giữ đúng quy tắc của `df_scope`.
2. **Quy tắc loại tin thuê được chỉnh trên dữ liệu Đà Nẵng.** Ở TP.HCM có ví dụ loại nhầm tin bán ("Thuê 15tr/th, hẻm xe hơi, ... 7.3 tỷ"), nhưng toàn bước chỉ loại 135 tin. Sau bước 1 còn 152 (TP.HCM) và 334 (Hà Nội) tin giá dưới 50 triệu chưa kiểm tra.
3. **Có nhiễu sai thành phố:** một ví dụ trong tin Hà Nội ghi "Phường 1 Quận Gò Vấp". Chưa đo tỷ lệ.
4. **Danh mục phường Hà Nội dao động theo tháng** (452–496 phường, chỉ 411 phường có tin đủ 10 tháng; TP.HCM 270–273) vì có nhiều xã ngoại thành rất ít tin (48 phường dưới 20 tin gốc).
5. **Chưa đọc mẫu nhóm trùng của hai thành phố**, nên chưa biết tỷ lệ gộp nhầm có giống Đà Nẵng không. Số đơn vị chỉ là số lượng, chưa cho biết có khớp được đường OSM hay không.

**Kết luận:** Hai thành phố có số tin gấp khoảng 5–6 lần và số đơn vị ≥ 10 tin gấp khoảng 2–2,6 lần Đà Nẵng, với tỷ lệ hao hụt từng bước tương tự, và cùng hệ tên phường với Đà Nẵng. Khác biệt lớn nhất là loại hình: Nhà chiếm 86,5% (TP.HCM) và 75,4% (Hà Nội) trong khi Đà Nẵng có 55,5% là Đất, nên mô hình và kết luận từ Đà Nẵng không tự động áp dụng được.

## O. Độ vững của phần OSM đóng góp (10/11/2026; `archive/w2_archive/step_osm_robust.py`, `results/w2/osm_robust.csv`, `results/w2/osm_robust_delta.csv`, `results/w2/log_osm_robust.txt`)
5 lần chia fold (lần 0 = fold gốc + seed 42, tái tạo đúng số cũ 0,8297 → 0,8425; lần 1–4 chia lại fold, fold phường gán cân bằng số tin, tin tương lai giữ mốc 01/2026), cấu hình LightGBM thường (400 cây); thêm cấu hình lớn (1.500 cây, 63 lá) cho 3 lần. Mỗi lần: cùng fold, cùng seed, chỉ khác có/không OSM; khoảng tin cậy 95% bootstrap theo đơn vị (theo phường ở kịch bản phường chưa thấy).

| ΔR² khi thêm OSM, trung bình [nhỏ nhất; lớn nhất] (số lần KTC > 0) | Ngẫu nhiên | Đường chưa thấy | Phường chưa thấy | Tin tương lai |
|---|---|---|---|---|
| Mốc + tọa độ → + OSM, thường (R² gốc ≈ 0,883 / 0,830 / 0,689 / 0,875) | +0,006 [0,005; 0,006] (5/5) | **+0,012** [0,011; 0,013] (5/5) | +0,109 [0,050; 0,162] (4/5) | +0,003 [0,003; 0,004] (5/5) |
| Như trên, cấu hình lớn | +0,006 (3/3) | **+0,012** [0,011; 0,013] (3/3) | +0,116 [0,051; 0,175] (1/3) | +0,004 (3/3) |
| Bảng + tọa độ → + OSM (không mức giá khu vực) | +0,016 (5/5) | +0,012 [0,009; 0,014] (4/5) | +0,012 [−0,011; 0,030] (1/5) | +0,014 (5/5) |
| Bảng → + OSM (không tọa độ, không mức giá khu vực) | +0,346 (5/5) | +0,342 (5/5) | +0,361 (5/5) | +0,363 (5/5) |

Sai số % trung vị giá/m² (Mốc + tọa độ → + OSM, thường): đường chưa thấy giảm 0,78 điểm %; phường chưa thấy 4,2; ngẫu nhiên 0,45; tin tương lai 0,22. Ở đường chưa thấy, phần tăng của đất (+0,015) lớn hơn nhà (+0,009–0,010).

- **Kết luận:** Phần OSM thêm được ngoài tọa độ là **khoảng +0,012 R² ở đường chưa thấy, ổn định qua 5 lần chia và cả khi mô hình lớn hơn**; tức giảm khoảng 7% phần phương sai mô hình chưa giải thích (0,170 → 0,158). Mức +0,11 ở phường chưa thấy phần lớn là do OSM bù cho mức giá khu vực bị sai khi bỏ cả phường; so với "bảng + tọa độ" (không mức giá khu vực) thì chỉ +0,012 và không phân biệt được với 0. Khi không có tọa độ, OSM một mình đưa R² từ ≈0,50 lên ≈0,84 ở đường chưa thấy, ngang mô hình có tọa độ + mức giá khu vực (0,830): OSM thay được gần hết thông tin vị trí.
- **Lưu ý cách hiểu:** "tọa độ" ở đây cũng lấy từ OSM (tâm các điểm dọc đoạn đường OSM đã khớp với đơn vị), vì dữ liệu tin không có tọa độ. Do đó giá trị lớn nhất của OSM là gắn vị trí cho tin, còn đặc trưng tiện ích chỉ thêm phần nhỏ.

## P. Thay VIF bằng tương quan: diện tích và mặt tiền (10/11/2026)
Chỉ đọc `df_scope.parquet` (50.537 tin), không chạy lại pipeline, không vẽ hình. Lấy MỌI tin có mặt tiền > 0 (không yêu cầu độ rộng đường như VIF ở R5). Nhà = Nhà + Biệt thự/Nhà liền kề + Shophouse.

| Nhóm | Biến so với ln(diện tích) | n | Pearson | Spearman |
|---|---|---:|---:|---:|
| Nhà | trước: ln(mặt tiền) | 16.194 | 0,637 | 0,597 |
| Nhà | sau: ln(mặt tiền/√diện tích) | 16.194 | 0,029 | −0,089 |
| Đất | trước: ln(mặt tiền) | 22.317 | 0,849 | 0,800 |
| Đất | sau: ln(mặt tiền/√diện tích) | 22.317 | 0,402 | 0,382 |

- **Kết luận:** Trên toàn bộ tin có mặt tiền, đổi ln(mặt tiền) sang ln(mặt tiền/√diện tích) làm tương quan với diện tích gần như biến mất ở nhà (Pearson 0,637 → 0,029) và giảm khoảng một nửa ở đất (0,849 → 0,402). Kết luận của R5 vẫn đúng khi bỏ điều kiện có độ rộng đường; với đất, mức sau biến đổi (0,402) cao hơn một chút so với tập con ở R5 (0,35), nên đất vẫn còn trùng thông tin vừa phải giữa hình dạng lô và diện tích.

## Q. Bốn điểm mentor yêu cầu làm rõ (10/11/2026; `src/w2/step_mentor_checks.py`, số gốc `results/w2/mentor_*.csv`, `results/w2/log_mentor_C.txt`, `log_mentor_BA.txt`)
Chỉ đo, không đổi `df_scope` hay mô hình. Nhà = Nhà + Biệt thự/Nhà liền kề + Shophouse (22.514 tin); Đất 28.023 tin.

### C. Diện tích là đất hay sàn (nhóm nhà)
**Kết luận: tin nhà nghi ghi diện tích sàn khoảng 0,6–0,7%, dưới ngưỡng 10% nên không dừng; riêng Shophouse 7,6%.**

C1. Chiều sâu suy ra = diện tích / mặt tiền (mặt tiền hợp nhất gốc + regex):
| Loại | n có mặt tiền | Trung vị (m) | p90 | p99 | > 30 m | > 40 m | > 60 m |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tất cả nhà | 18.484 | 18,0 | 25,0 | 42,7 | 712 (3,8%) | 233 (1,3%) | 32 (0,2%) |
| Nhà | 16.796 | 18,0 | 25,0 | 40,0 | 552 (3,3%) | 169 (1,0%) | 21 (0,1%) |
| Biệt thự/Nhà liền kề | 1.065 | 20,0 | 32,1 | 57,7 | 118 (11,1%) | 52 (4,9%) | 9 (0,8%) |
| Shophouse | 623 | 20,0 | 28,5 | 46,4 | 42 (6,7%) | 12 (1,9%) | 2 (0,3%) |

C2. Từ khóa trong mô tả (số tin, % trong nhóm):
| Từ khóa | Tất cả nhà | Nhà | Biệt thự | Shophouse |
|---|---|---|---|---|
| DTSD | 759 (3,4%) | 724 (3,6%) | 17 (1,3%) | 18 (2,1%) |
| diện tích sử dụng | 620 (2,8%) | 536 (2,6%) | 35 (2,6%) | 49 (5,6%) |
| tổng diện tích sàn | 145 (0,6%) | 98 (0,5%) | 18 (1,3%) | 29 (3,3%) |
| DT sàn / diện tích sàn | 950 (4,2%) | 793 (3,9%) | 76 (5,7%) | 81 (9,3%) |
| "sàn" (mọi nghĩa, gồm "sàn gỗ"…) | 1.467 (6,5%) | 1.246 (6,1%) | 105 (7,9%) | 116 (13,3%) |
| DT đất / diện tích đất | 3.965 (17,6%) | 3.506 (17,3%) | 320 (24,0%) | 139 (15,9%) |
| ≥ 2 số m² khác nhau (lệch > 2%, ≥ 10 m²) | 3.073 (13,6%) | 2.490 (12,3%) | 280 (21,0%) | 303 (34,7%) |
| … trong đó cột diện tích = số lớn nhất | 14,9% | 13,7% | 23,2% | 17,2% |
| … cột diện tích = số nhỏ nhất | 72,8% | 78,1% | 52,1% | 48,8% |

Theo nhãn rõ: 2.356 tin có con số ngay sau nhãn sàn (DTSD, diện tích sử dụng, DT sàn…), chỉ 90 tin có cột diện tích bằng số sàn; 3.849 tin có con số sau nhãn đất (DT đất, công nhận, sổ, thổ cư), 3.684 tin (95,7%) có cột diện tích bằng số đất.

C3. Diện tích ≈ số tầng × một số m² khác trong mô tả (±5%, số tầng ≥ 2): 77 / 22.514 tin (0,34%): Nhà 25 (0,12%), Biệt thự 9 (0,67%), Shophouse 43 (4,93%).

C5. Tổng hợp "nghi mạnh" = (C3 hoặc cột diện tích = số sau nhãn sàn) và cột diện tích ≠ số sau nhãn đất: **136 tin (0,60%)**: Nhà 64 (0,32%), Biệt thự 6 (0,45%), **Shophouse 66 (7,57%)**. Thêm 26 tin chỉ dựa vào chiều sâu > 60 m; hợp lại 162 (0,72%).
- Ảnh hưởng: so với tin không nghi cùng đơn vị (đơn vị có ≥ 3 tin không nghi), ln giá/m² của nhóm nghi mạnh thấp hơn trung vị 0,149 (giá/m² ×0,86; n = 124; khoảng 25–75%: −0,52 đến +0,03); giá/m² trung vị 100,4 so với 128,8 triệu/m². Nhóm chỉ dựa chiều sâu > 60 m: ×0,76 (n = 26). Đúng chiều kỳ vọng: chia giá cho diện tích sàn (lớn hơn) làm giá/m² thấp hơn.
- C4 (20 ví dụ in trong `log_mentor_C.txt`): phần lớn rõ ràng, ví dụ r156880 "Diện tích: 100m² đất… Diện tích sử dụng 300m2… 3 tầng", cột ghi 300; nhóm shophouse dự án Sun Group ghi "Tổng DTSD 191,11 m²" (hai tầng 95,5 m²). Có báo nhầm: r51540 (307,5 m² là 3 lô × 102,5 m², không phải sàn); r3697 (200 m² so với "diện tích 65,5m2", có thể là lỗi khác). Phát hiện thêm lỗi regex mặt tiền: r147549 có mặt tiền 71 m từ "Mặt tiền dài 7,1 m".
- **Đề xuất xử lý (chưa làm):**
  1. *Gắn cờ `nghi_dt_san` làm đặc trưng, giữ nguyên tin.* Ưu: không mất dữ liệu, dễ làm. Nhược: chỉ bắt được tin có mô tả rõ; mô hình vẫn học trên y sai.
  2. *Sửa diện tích về số sau nhãn đất khi có nhãn rõ cả hai (đất và sàn), các trường hợp khác chỉ gắn cờ.* Ưu: sửa đúng biến mục tiêu. Nhược: phải soát tay (có báo nhầm kiểu nhiều lô), số tin sửa được ít.
  3. *Phân tích độ nhạy: bỏ 136 tin nghi mạnh, so R²; báo riêng Shophouse dự án.* Ưu: biết vấn đề có quan trọng không trước khi sửa. Nhược: bỏ tin làm lệch nhóm Shophouse (7,6%).
  Khuyến nghị: làm 3 trước (rẻ); nếu R² đổi không đáng kể thì chỉ cần 1.

### B. VIF
1. **VIF ở R5 tính bằng hồi quy OLS trên giá trị (ln diện tích, ln mặt tiền, ln độ rộng đường; bộ B dùng mặt tiền/√diện tích không lấy log), không phải trên thứ hạng, chỉ trên tin có đủ ba giá trị ở cột gốc.**
2. Cặp hai biến, mọi tin có mặt tiền > 0 (không yêu cầu độ rộng đường):

| Mặt tiền lấy từ | Nhóm | Cặp | n | Pearson r | 1/(1−r²) |
|---|---|---|---:|---:|---:|
| cột gốc | Nhà | ln diện tích – ln mặt tiền | 16.194 | 0,637 | 1,683 |
| cột gốc | Nhà | ln diện tích – mặt tiền/√diện tích | 16.194 | 0,003 | 1,000 |
| cột gốc | Đất | ln diện tích – ln mặt tiền | 22.317 | 0,849 | 3,575 |
| cột gốc | Đất | ln diện tích – mặt tiền/√diện tích | 22.317 | 0,178 | 1,033 |
| gốc + regex | Nhà | ln diện tích – ln mặt tiền | 18.484 | 0,669 | 1,808 |
| gốc + regex | Nhà | ln diện tích – mặt tiền/√diện tích | 18.484 | 0,012 | 1,000 |
| gốc + regex | Đất | ln diện tích – ln mặt tiền | 24.949 | 0,847 | 3,541 |
| gốc + regex | Đất | ln diện tích – mặt tiền/√diện tích | 24.949 | 0,309 | 1,106 |

(Mục P dùng ln(mặt tiền/√diện tích), cho đất r = 0,402; ở đây dùng tỉ lệ không lấy log như R5 và mô hình nền.)

3. VIF bộ đặc trưng số của mô hình nền (giá trị hợp nhất: cột gốc trước, regex bổ sung; chỉ tin đủ mọi cột):
| Nhóm | n (trên tổng) | ln diện tích | mặt tiền/√diện tích | ln độ rộng đường | số tầng | phòng ngủ | phòng tắm |
|---|---|---:|---:|---:|---:|---:|---:|
| Nhà | 7.990 / 22.514 | 1,31 | 1,00 | 1,21 | 1,71 | **6,20** | **6,97** |
| Đất, đủ 6 cột | 74 / 28.023 | 1,69 | 1,19 | 1,47 | 1,16 | 3,92 | 3,75 |
| Đất, 3 cột (bỏ tầng, phòng) | 19.556 / 28.023 | 1,25 | 1,11 | 1,14 | | | |

Nguồn giá trị (nhà): mặt tiền gốc 16.186, regex 2.298, thiếu 4.030; độ rộng đường gốc 4.161, regex 8.657, thiếu 9.696; số tầng gốc 7.207, regex 12.229, thiếu 3.078; phòng ngủ gốc 14.945, regex 1.828; phòng tắm gốc 14.109, regex 1.087. Chỉ phòng ngủ và phòng tắm trùng thông tin (Pearson 0,94); mọi biến khác dưới 2. Với LightGBM, VIF không ảnh hưởng độ chính xác, chỉ ảnh hưởng cách đọc độ quan trọng. Ở đất, bộ 6 cột chỉ có 74 tin nên không có ý nghĩa.

4. Độ rộng đường theo nhóm (đề xuất, chưa đưa vào mô hình; giá trị hợp nhất; giá/m² trung vị, triệu đồng/m²):
| Nhóm đường | Nhà: n (%) | Nhà: giá/m² | Đất: n (%) | Đất: giá/m² |
|---|---|---:|---|---:|
| < 3 m | 573 (2,5%) | 68,3 | 134 (0,5%) | 44,9 |
| 3 – < 5 m | 1.804 (8,0%) | 74,8 | 852 (3,0%) | 45,7 |
| 5 – < 7,5 m | 4.808 (21,4%) | 92,4 | 6.857 (24,5%) | 60,2 |
| 7,5 – < 10,5 m | 3.041 (13,5%) | 102,0 | 7.430 (26,5%) | 66,5 |
| ≥ 10,5 m | 2.592 (11,5%) | 124,5 | 5.696 (20,3%) | 89,8 |
| Thiếu (cờ) | 9.696 (43,1%) | 111,7 | 7.054 (25,2%) | 82,0 |

Giá/m² tăng đều theo nhóm. Nhóm "thiếu" có giá cao gần nhóm rộng nhất, tức thiếu không ngẫu nhiên (có thể là tin mặt tiền đường lớn không ghi lộ giới), nên cờ thiếu có giá trị riêng.

### A. Pearson và Spearman (cột gốc như hình Spearman cũ; cặp đủ giá trị; không có giá trị ≤ 0 nên log xác định hết)
| Nhóm | Cặp | n | Pearson | Spearman | Chênh (S − P) | Pearson bỏ 1% hai đầu |
|---|---|---:|---:|---:|---:|---:|
| Nhà | ln diện tích – ln mặt tiền | 16.194 | 0,637 | 0,597 | −0,040 | 0,658 |
| Nhà | ln diện tích – ln độ rộng đường | 4.180 | 0,427 | 0,561 | **+0,133** | 0,476 |
| Nhà | ln diện tích – số tầng | 7.212 | 0,106 | 0,141 | +0,035 | 0,109 |
| Nhà | ln diện tích – phòng ngủ | 14.956 | 0,246 | 0,277 | +0,031 | 0,221 |
| Nhà | ln diện tích – phòng tắm | 14.122 | 0,257 | 0,250 | −0,007 | 0,230 |
| Nhà | ln diện tích – ln giá/m² | 22.514 | 0,040 | 0,050 | +0,010 | 0,045 |
| Nhà | ln mặt tiền – ln độ rộng đường | 3.738 | 0,315 | 0,360 | +0,045 | 0,317 |
| Nhà | ln mặt tiền – số tầng | 5.649 | 0,113 | 0,098 | −0,016 | 0,067 |
| Nhà | ln mặt tiền – phòng ngủ | 11.961 | 0,172 | 0,172 | 0,000 | 0,174 |
| Nhà | ln mặt tiền – phòng tắm | 11.469 | 0,186 | 0,177 | −0,009 | 0,190 |
| Nhà | ln mặt tiền – ln giá/m² | 16.194 | 0,119 | 0,094 | −0,025 | 0,097 |
| Nhà | ln độ rộng đường – số tầng | 3.674 | 0,237 | 0,281 | +0,044 | 0,238 |
| Nhà | ln độ rộng đường – phòng ngủ | 3.727 | 0,134 | 0,294 | **+0,160** | 0,177 |
| Nhà | ln độ rộng đường – phòng tắm | 3.588 | 0,162 | 0,329 | **+0,167** | 0,204 |
| Nhà | ln độ rộng đường – ln giá/m² | 4.180 | 0,311 | 0,380 | +0,069 | 0,312 |
| Nhà | số tầng – phòng ngủ | 6.081 | 0,557 | 0,635 | +0,079 | 0,577 |
| Nhà | số tầng – phòng tắm | 5.753 | 0,590 | 0,711 | **+0,120** | 0,629 |
| Nhà | số tầng – ln giá/m² | 7.212 | 0,471 | 0,500 | +0,029 | 0,503 |
| Nhà | phòng ngủ – phòng tắm | 13.889 | 0,940 | 0,785 | **−0,155** | 0,872 |
| Nhà | phòng ngủ – ln giá/m² | 14.956 | 0,182 | 0,266 | +0,084 | 0,245 |
| Nhà | phòng tắm – ln giá/m² | 14.122 | 0,227 | 0,330 | **+0,103** | 0,299 |
| Đất | ln diện tích – ln mặt tiền | 22.317 | 0,849 | 0,800 | −0,048 | 0,833 |
| Đất | ln diện tích – ln độ rộng đường | 10.628 | 0,369 | 0,349 | −0,019 | 0,331 |
| Đất | ln diện tích – ln giá/m² | 28.023 | 0,131 | 0,177 | +0,046 | 0,191 |
| Đất | ln mặt tiền – ln độ rộng đường | 9.835 | 0,302 | 0,261 | −0,041 | 0,265 |
| Đất | ln mặt tiền – ln giá/m² | 22.317 | 0,222 | 0,257 | +0,036 | 0,255 |
| Đất | ln độ rộng đường – ln giá/m² | 10.628 | 0,271 | 0,311 | +0,040 | 0,277 |

6 cặp chênh > 0,10, đều ở nhà; hình `figures/fig_pearson_spearman_gap.png` (điểm tối đa 6.000 tin, đường cam = trung vị theo 20 nhóm phân vị):
- **ln diện tích – ln độ rộng đường:** quan hệ cong, tăng rồi phẳng từ khoảng ln diện tích 5 (≈ 150 m²), cộng nhiều giá trị trùng do độ rộng đường chỉ có vài mức (3, 5,5, 7,5 m…).
- **ln độ rộng đường – phòng ngủ** và **– phòng tắm:** chủ yếu do đuôi dài: một số tin có 10–35 phòng (nhà cho thuê căn hộ, nhà nghỉ) nằm ở đường trung bình, kéo Pearson xuống; trung vị chỉ tăng một bậc (3 → 4).
- **số tầng – phòng tắm:** quan hệ cong lồi (phòng tắm tăng nhanh từ 5 tầng), cộng đuôi dài.
- **phòng ngủ – phòng tắm:** ngược chiều (Pearson > Spearman): đuôi dài các tin nhiều phòng nằm gần đường chéo làm Pearson phóng đại; trong vùng 1–6 phòng nhiều giá trị trùng nên Spearman thấp hơn.
- **phòng tắm – ln giá/m²:** quan hệ tăng rồi phẳng/giảm sau khoảng 5 phòng tắm, đuôi dài các tin nhiều phòng không có giá/m² cao.
- **Kết luận hình `fig_pearson_spearman_gap.png`:** Chênh lệch giữa Pearson và Spearman chỉ xuất hiện ở các biến đếm và độ rộng đường của nhà, do đuôi dài (tin nhiều phòng) và quan hệ bão hòa, không phải ở cặp diện tích – mặt tiền. Spearman phù hợp hơn để mô tả các cặp này; với mô hình cây, không cần biến đổi thêm.

### D. Kiến trúc đặc trưng (chưa refactor)
- **Bảng chung:** một phần. `data/interim/tab_features.parquet` chứa cột gốc đã làm sạch, regex, hợp nhất, cờ thiếu và cờ từ mô tả. Các biến dẫn xuất (ln diện tích, mặt tiền/√diện tích, ln độ rộng đường, tháng, hướng nhà, loại hình) được tạo trong `src/lib/eval_lib.py::load_base` từ `df_scope`. OSM ở bảng riêng `data/interim/listing_osm_features.parquet`; tọa độ đơn vị được tính lại trong `step_summary.py` và `step_osm_robust.py` (chép lặp).
- **Cấu hình danh sách cột:** không có. Danh sách `FLAGS`/`TAB` viết cứng và chép lặp trong 5 script: `step_baseline.py`, `step_osm_eval.py`, `step_sat_eval.py`, `step_summary.py`, `step_osm_robust.py`.
- **Hướng nhà và phòng ngủ đang ở trong mô hình** (`TAB` có `huong`, `bedroom_count`, `bathroom_count`); chỉ bị đánh giá là đóng góp nhỏ ở mục K, chưa bỏ.
- **Thêm một đặc trưng mới:** (1) tính ở `src/w2/step_tab_features.py` (hoặc `src/lib/regex_extract.py` nếu bóc từ văn bản) → `tab_features.parquet`; `load_base` tự chép mọi cột của bảng này; nếu là biến dẫn xuất từ `df_scope` thì sửa `load_base`; (2) thêm tên cột vào `TAB` ở cả 5 script trên; (3) chạy lại các script đánh giá. Gợi ý khi refactor: một file `src/lib/features.py` khai báo các bộ cột dùng chung.

## R. Theo dõi sau mục Q (10/11/2026)
1. **Mặt tiền/√diện tích trong mô hình KHÔNG lấy log:** `eval_lib.load_base` tính `mt_tren_can_dt = frontage_width / exp(ln_area/2)` (tỉ lệ thô).
2. **Lỗi "71 m" không phải lỗi regex.** Tin r147549 có 71 ở CỘT GỐC `frontage_width` của bộ HF (mất dấu phẩy thập phân); regex đọc "7,1 m" đúng là 7,1 nhưng không bắt được cụm "mặt tiền dài". Đã sửa (sao lưu bảng cũ ở `archive/backup_truoc_sua_ngay/tab_features_truoc_sua_dau_phay.parquet`):
   - `src/lib/regex_extract.py`: nhận "mặt tiền dài …"; sửa lỗi `_DIM` đọc chữ số của "m2" thành cạnh ("400m2 20x20" trước ra 2 m, nay 20 m). 47 test đạt.
   - `src/w2/step_tab_features.py`: cột gốc ≈ 10 × regex (±2%) **và** có bằng chứng (số regex có phần lẻ, hoặc mặt tiền gốc làm chiều sâu lô < 6 m) → dùng regex. Bản đầu không có điều kiện bằng chứng đã sửa nhầm 3 tin ("20x20" đọc thành 2 m; "(10x1)" gõ nhầm; "kiệt sau nhà 3m" so với đường chính 30 m), nên đã siết lại.
   - Số tin bị ảnh hưởng: mất dấu phẩy ở cột gốc mặt tiền 5 tin (55→5,5; 50→5; 63→6,3; 58→5,8; 71→7,1), độ rộng đường 1 tin (35→3,5). Giá trị regex mặt tiền đổi ở 106 tin (phần lớn 2 m sai → 5–10 m); **mặt tiền hợp nhất mô hình dùng đổi 20 tin** (15 do lỗi "m2", 5 do mất dấu phẩy), độ rộng đường hợp nhất đổi 1 tin. Các bảng kết quả mục K, O chưa chạy lại (ảnh hưởng 21/50.537 tin, R² mô hình nền đường chưa thấy hiện 0,797–0,798, như trước).
3. **Phương án 3 cho diện tích sàn** (`archive/w2_archive/step_floorarea_sensitivity.py`, `results/w2/floorarea_sensitivity.csv`): mô hình nền M6, fold "đường chưa thấy", 3 seed. "Giữ" = học trên mọi tin; "Bỏ" = học không có 136 tin nghi; so trên cùng tập kiểm tra là các tin không nghi.

| Nhóm (trung bình 3 seed) | n kiểm tra | R² giữ (mọi tin) | R² giữ (tin không nghi) | R² bỏ | ΔR² [KTC 95%, seed 42] | Sai số % trung vị: giữ → bỏ |
|---|---:|---:|---:|---:|---|---|
| Tất cả | 50.401 | 0,797 | 0,798 | 0,801 | +0,0024 [−0,0002; +0,0050] | 16,22% → 16,13% |
| Nhà (gồm biệt thự, shophouse) | 22.378 | 0,732 | 0,735 | 0,737 | +0,0025 [−0,0009; +0,0057] | 15,20% → 15,18% |
| Shophouse | 806 | 0,312 | 0,343 | 0,373 | +0,028 [−0,023; +0,061] | 23,19% → 22,39% |

   - **Kết luận:** Bỏ 136 tin nghi chỉ làm R² toàn bộ tăng khoảng 0,002 (khoảng tin cậy chạm 0, ổn định qua 3 seed), nên lỗi diện tích sàn không ảnh hưởng đáng kể đến mô hình chung; đủ để chỉ gắn cờ (phương án 1). Riêng Shophouse tăng khoảng 0,03 nhưng khoảng tin cậy rộng (n = 806) và R² nhóm này vốn thấp (0,31), nên Shophouse là phân khúc mô hình yếu nhất, cần báo riêng.

## S. Hình tương quan cho báo cáo (10/11/2026; `src/w2/fig_corr_report.py`)
Dữ liệu: cột gốc đã làm sạch (khoảng hợp lý, `step_tab_features.py`) và đã sửa mất dấu phẩy (5 tin mặt tiền, 1 tin độ rộng đường). Hình cũ fig5/fig6 dùng cột gốc chưa làm sạch, nên n lệch nhẹ (ví dụ đất ln diện tích – ln mặt tiền: 22.317 → 22.308; nhà 16.194 → 16.186). Hình cũ giữ nguyên.

- **`figures/fig5b_corr_house.png`, `figures/fig6b_corr_land.png`:** trên đường chéo Spearman, dưới đường chéo Pearson, mỗi ô ghi hệ số và n.
  - **Kết luận:** Hai hệ số cho cùng một bức tranh: ở đất, diện tích và mặt tiền trùng thông tin mạnh (Pearson 0,85; Spearman 0,80), ở nhà vừa phải (0,67; 0,60); số tầng là biến liên hệ với giá/m² mạnh nhất ở nhà (0,54; 0,50). Chênh lệch lớn chỉ ở các biến đếm phòng và độ rộng đường của nhà (xem hình ví dụ); không cặp nào đổi chiều giữa hai hệ số.
- **`figures/fig_corr_gap_examples.png`** (mật độ hexbin, nhà): (a) số phòng ngủ – số phòng tắm: Pearson 0,93, Spearman 0,78, n = 13.876; (b) ln diện tích – ln độ rộng đường: Pearson 0,46, Spearman 0,57, n = 4.161.
  - **Kết luận:** Ở (a), một số ít tin có 10–30 phòng nằm sát đường chéo kéo Pearson lên cao, trong khi vùng đông tin (1–6 phòng) có nhiều giá trị trùng nên Spearman thấp hơn. Ở (b), độ rộng đường chỉ có vài mức cố định (các dải ngang) và tăng chậm dần theo diện tích, nên quan hệ đơn điệu nhưng không tuyến tính và Spearman cao hơn.
- **Hệ số góc OLS ln(mặt tiền) theo ln(diện tích)** (KTC 95% theo sai số chuẩn OLS thông thường; các tin cùng đơn vị không độc lập nên khoảng thực có thể rộng hơn):
  - Nhà: **0,517** [0,508; 0,526], n = 16.186.
  - Đất: **0,689** [0,684; 0,695], n = 22.308.
  - Nếu lô giữ nguyên hình dạng khi to ra thì hệ số góc = 0,5 (mặt tiền tỉ lệ với √diện tích). Nhà gần đúng 0,5, nên mặt tiền/√diện tích gần như độc lập với diện tích; đất 0,69 > 0,5, tức lô đất lớn rộng ngang hơn tương đối, nên tỉ lệ này vẫn còn tăng theo diện tích.
- **Tương quan với ln(diện tích)** (cùng tập tin có mặt tiền):

| Nhóm | Biến | n | Pearson | Spearman |
|---|---|---:|---:|---:|
| Nhà | ln(mặt tiền) | 16.186 | 0,67 | 0,60 |
| Nhà | mặt tiền/√diện tích (không log) | 16.186 | 0,02 | −0,09 |
| Đất | ln(mặt tiền) | 22.308 | 0,85 | 0,80 |
| Đất | mặt tiền/√diện tích (không log) | 22.308 | 0,36 | 0,38 |
| Nhà | ln(mặt tiền/√diện tích) | 16.186 | 0,03 | −0,09 |
| Đất | ln(mặt tiền/√diện tích) | 22.308 | 0,41 | 0,38 |

  - Hai dòng ln(mặt tiền/√diện tích) là mục #27 của `docs/STATE.md` (tính 11/11/2026 bằng script tạm, khớp Bảng 1 báo cáo v2). Đã tính lại cùng ngày trên cùng dữ liệu (mặt tiền đã sửa 5 tin, bản cũ đọc từ `archive/w2_archive/`): nhà Pearson 0,0298, Spearman −0,0896; đất 0,4078 và 0,3821.

  - Lưu ý: Pearson của đất với mặt tiền/√diện tích là 0,18 trên cột gốc chưa làm sạch (mục Q, B2) và 0,36 ở đây; chênh do 9 tin mặt tiền ngoài khoảng 1–100 m. Tỉ lệ không log nhạy với giá trị ngoại lai, nên báo cáo nên dùng số ở mục này hoặc Spearman (0,38, gần như không đổi).
- **Kiểm tra thêm (nhà, cùng dữ liệu):**
  - Phòng ngủ – phòng tắm: toàn bộ n = 13.876, Pearson 0,928, Spearman 0,784; chỉ tin có phòng ngủ ≤ 8: n = 13.568, Pearson 0,802, Spearman 0,768. Tin có > 8 phòng ngủ: 362 / 14.945 tin có số phòng ngủ (2,42%); trong cặp đủ hai giá trị 308 / 13.876 (2,22%).
  - Độ rộng đường theo 10 nhóm bằng nhau của ln(diện tích) (n = 4.161 tin nhà có độ rộng đường; 416–417 tin mỗi nhóm):

| Nhóm | Diện tích (m²) | Phân vị 25 (m) | Trung vị (m) | Phân vị 75 (m) |
|---:|---|---:|---:|---:|
| 1 | 14–52 | 2,5 | 3,0 | 5,0 |
| 2 | 52–61 | 3,0 | 3,8 | 5,0 |
| 3 | 61–72,5 | 3,0 | 4,0 | 5,5 |
| 4 | 72,5–82 | 3,7 | 5,5 | 5,5 |
| 5 | 82–93 | 4,0 | 5,5 | 6,0 |
| 6 | 93–100 | 5,0 | 5,5 | 7,5 |
| 7 | 100–116,4 | 5,0 | 6,0 | 7,5 |
| 8 | 116,8–147,5 | 5,4 | 6,0 | 8,1 |
| 9 | 148–220 | 5,5 | 7,5 | 10,5 |
| 10 | 220–1.580 | 6,0 | 7,5 | 10,6 |

  - **Kết luận:** Khoảng 2% tin có trên 8 phòng ngủ (khả năng nhà cho thuê từng phòng) đủ kéo Pearson phòng ngủ – phòng tắm từ 0,80 lên 0,93; bỏ nhóm này thì hai hệ số gần nhau (0,80 và 0,77). Độ rộng đường tăng theo bậc rồi chậm dần chứ không tăng đều: trung vị lên nhanh từ 3 đến 5,5 m ở các nhà dưới khoảng 80 m², đi ngang 5,5–6 m đến khoảng 150 m², rồi dừng ở 7,5 m, trong khi phân vị 75 vẫn tăng đến 10,6 m.

## T. Kiểm chứng rà soát 11/11 (`src/w2/audit/audit_1111.py`, chỉ đọc; log `results/w2/audit/log_audit_1111.txt`)
Báo cáo rà soát: bản sao ở `results/w2/audit/bao_cao_ra_soat_1111.txt`. Phần đối chiếu số của báo cáo và mục 2, 3 ở `src/w2/audit/audit_1111_b.py` → `results/w2/audit/log_audit_1111_b.txt` (12/11/2026, cũng chỉ đọc).

**1. Khử trùng lặp** (trên `df_scope_nodedup`, 98.920 tin; code lấy nguyên văn từ `src/w1/R2_phieu_du_lieu.ipynb`)
- **a. Tin giữ lại:** `dedup()` sắp theo `published_at` (kind="stable") rồi `drop_duplicates("_grp", keep="last")`, tức giữ tin mới nhất, nguyên một dòng. Tái tạo bản hiện tại (chặt + điều kiện đường kiểu số) ra 50.537 tin, **trùng từng ô** với `df_scope.parquet` (`DataFrame.equals` = True). 50.537/50.537 dòng có dòng giống hệt trong nodedup. **Không có bước ghép cột từ nhiều dòng.** Không nhóm nào có 2 tin cùng ngày đăng mới nhất.
- **b. Cỡ nhóm (quy tắc hiện tại):**

| Cỡ nhóm | 1 | 2 | 3 | 4–5 | 6–10 | 11–20 | 21–50 | 51–100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Số nhóm | 26.734 | 15.638 | 3.283 | 2.915 | 1.471 | 418 | 76 | 2 |
| Số tin | 26.734 | 31.276 | 9.849 | 12.538 | 10.680 | 5.653 | 2.078 | 112 |

  - 23.803 nhóm có ≥ 2 tin (72.186 tin); nhóm lớn nhất 58 tin.
  - Nhóm có > 1 loại hình: **1.277 nhóm** (6.615 tin).
  - Nhóm bắc cầu (≥ 2 cặp (giá, diện tích) khác nhau): **662 nhóm** (3.616 tin); 63 nhóm vừa bắc cầu vừa trộn loại. Nhóm bắc cầu lớn nhất: 54 tin / 2 cặp.
- **c.** 20 nhóm trộn loại (ngẫu nhiên, seed 42): `results/w2/audit/nhom_tron_loai_20.txt`; 10 nhóm bắc cầu lớn nhất: `results/w2/audit/nhom_bac_cau_10.txt`. In mọi tin của nhóm, đánh dấu tin được giữ. **Chưa kết luận gộp nhầm; chờ người dùng đọc.**
- **d. Ba quy tắc** (`results/w2/audit/dedup_rules.csv`; cả ba dùng cùng điều kiện đường kiểu số):

| Quy tắc | Còn lại | Bỏ | Nhóm trộn loại | Nhóm bắc cầu |
|---|---:|---:|---:|---:|
| A hiện tại | 50.537 | 48.383 | 1.277 | 662 |
| B khóa thuộc tính thêm loại hình | 51.768 | 47.152 | 81 | 663 |
| C không bắc cầu (mô tả VÀ (giá, diện tích), hoặc (đường, phường, giá, diện tích)) | 51.240 | 47.680 | 1.274 | 0 |

  - Ghi chú: B chỉ thêm loại hình vào khóa thuộc tính; 81 nhóm còn trộn loại là do khóa mô tả.

**4. `eval_lib.record()`:** code hiện tại **chỉ ghi thêm** (sửa sáng 11/11/2026). Trước đó, cùng (mô_hình, kịch_bản) thì **ghi đè** dòng cũ. `results.csv` (mtime 08/11 19:01) có 40 dòng = 40 cặp, **không có cặp trùng**, chưa có cột thời điểm chạy.

**5. Cụm bootstrap** (nguyên văn trong log):

| Script | Kịch bản | Cụm |
|---|---|---|
| `step_baseline.py` dòng 68 (M0–M6, cả 4 kịch bản) | mọi kịch bản, **kể cả phường chưa thấy** | `unit_cv` |
| `step_baseline.py` dòng 90 (bỏ nhóm đặc trưng) | ngẫu nhiên, đường chưa thấy | `unit_cv` |
| `step_osm_eval.py` dòng 69, 102; `step_sat_eval.py` 76, 97; `step_summary.py` 64; `step_osm_robust.py` 98 | phường chưa thấy | `phuong` |
| như trên | các kịch bản khác | `unit_cv` |
| `step_floorarea_sensitivity.py` dòng 47 | chỉ đường chưa thấy | `unit_cv` |

  - Tức là khoảng tin cậy M0–M6 ở "phường chưa thấy" trong `results.csv` lấy lại mẫu theo đơn vị, không theo phường như các script sau.

**6. Tin thuê:**
- Giá nhỏ nhất trong `df_scope`: **0,500 tỷ** (1 tin, Đất). 75 tin có giá < 1 tỷ, đều là Đất (giá nhỏ nhất của Nhà 1,18 tỷ; Shophouse 1,70; Biệt thự/Nhà liền kề 3,20). Giá/m² nhỏ nhất 7,14 triệu/m².
- Cờ `thue_gia_thap` trong `step_data_checks.py` (dòng 28) cần **cả hai điều kiện**: chuỗi "/tháng", "/th" hoặc "tr/tháng" trong tiêu đề + mô tả, **và** giá < 1 tỷ. Có 5.294 tin khớp điều kiện chuỗi, 0 tin khớp cả hai.
- Câu "0 tin vừa có giá theo tháng vừa tổng giá < 1 tỷ" ở mục J vì vậy chỉ xét được 75 tin có giá < 1 tỷ. Câu "chưa thấy tin thuê thật" dựa trên 8 tin đọc từ cờ `thue_tieu_de` (231 tin).

**Đối chiếu số của báo cáo, mục 1:**

| Báo cáo nói | Đo lại | Nhận xét |
|---|---|---|
| 1.298 nhóm trộn loại, 6.418 tin | 1.298 / 6.418 nếu nhóm **chỉ theo khóa (đường, phường, giá, diện tích)**, không nối bắc cầu; theo quy tắc thật (có nối bắc cầu) là 1.277 / 6.615 | Số đúng, nhưng tính trên cách nhóm khác quy tắc thật |
| Bước 6 bỏ 48.383 tin (48,91%) | 48.383 / 98.920 = 48,91% | Khớp |
| Nguyễn Tất Thành / Xuân Hà, 15,5 tỷ, 125 m²: 39 tin | 39 tin mang đúng khóa; nhóm thật (có bắc cầu) 48 tin (41 Đất, 7 Nhà, 3 cặp (giá, diện tích)); tin giữ là Đất, đúng khóa | Khớp |
| Diên Hồng / Hòa Xuân, 7 tỷ, 100 m²: 35 tin → 0 tin giữ mang khóa đó | 35 tin; nhóm 54 tin; tin giữ là 7,5 tỷ, 100 m² | Khớp |
| 5.885 / 5.720 / 2.965 nhóm trộn mặt tiền / số tầng / phòng ngủ | 5.782 / 5.806 / 2.966 nếu coi "thiếu" là một giá trị; 1.978 / 232 / 788 nếu bỏ qua giá trị thiếu | Phần lớn là một tin có giá trị, tin kia để trống |
| "đặc trưng của tin giữ lại có thể đến từ tin loại khác" | Sai: tin giữ là nguyên một dòng (mục 1a) | Đặc trưng không bị trộn. Vấn đề thật là mất tin, và loại hình của tin giữ do ngày đăng quyết định |

**2. Gần trùng** (trên `df_scope`, fold hiện tại `results/w2/folds.parquet`):
- Định nghĩa tái hiện được số của báo cáo: tiêu đề chuẩn hóa (NFC, chữ thường, gộp khoảng trắng), đường = `street_key`.

| Loại liên kết | Báo cáo | Đo lại | Nằm ở ≥ 2 fold |
|---|---|---|---|
| (i) cùng (tiêu đề, giá, diện tích, phường), khác đường | 320 nhóm / 642 tin; 256 vượt fold đường | **320 / 642** | đường chưa thấy: **256 nhóm / 514 tin** |
| (ii) cùng (tiêu đề, giá, diện tích), khác phường | 354 / 710 | **34 / 68** | phường chưa thấy: 32 nhóm / 64 tin |
| (iii) cùng (tiêu đề, diện tích, đơn vị), khác giá | 1.141 / 2.321; 284 nhóm / 593 tin vượt mốc thời gian; 938 vượt fold ngẫu nhiên | 1.129 / 2.297 | tin tương lai: 283 / 591; ngẫu nhiên: 929 / 1.896 |

  - (i) khớp đúng; (iii) lệch nhẹ (chuẩn hóa tiêu đề có thể khác); **(ii) không tái hiện được** (34 so với 354). Với tiêu đề nguyên văn, số nhỏ hơn: (i) 247–251 nhóm, (ii) 24, (iii) 933.
- **Gộp `unit_cv` theo liên kết (i) + (ii) thành nhóm chia fold** (chỉ đo, chưa tạo fold mới):
  - 3.962 đơn vị → 3.825 nhóm.
  - 259 đơn vị bị gộp vào 122 nhóm có ≥ 2 đơn vị, chứa 9.815 tin.
  - Nhóm lớn nhất 915 tin (6 đơn vị, 2 phường), so với đơn vị lớn nhất trước khi gộp là 647 tin.
  - Top 5 nhóm: 915 / 548 / 462 / 400 / 384 tin.

**3. Regex "m2"** (`src/lib/regex_extract.py` dòng 11):
- **Cơ chế đúng như báo cáo.** Nhóm `(\d{1,2})` sau "m" lấy chữ số "2" của "m2", còn lookahead `(?![²2\w])` chỉ chặn sau nhóm đó. Hệ quả: "ngang 5m2" → 5,2; "ngang 4,5m2" → 4,7 (cộng 0,2 vào số đã có phần lẻ).
- **Bản so sánh** (chỉ trong audit, không sửa file): không cho "2" đứng một mình làm phần lẻ. Regex hiện tại khớp đúng `re_frontage` / `re_road_width` trong `tab_features.parquet`.
- **Số tin có giá trị khác giữa hai bản:** mặt tiền 181, độ rộng đường 61 (báo cáo: 188 + 22). 230/242 ca có phần lẻ "2".
- **Đã vào mô hình** (cột gốc trống, mô hình dùng giá trị regex): **mặt tiền 32, độ rộng đường 39, tổng 71** (báo cáo: 49). Danh sách: `results/w2/audit/m2_vao_mo_hinh.csv`; toàn bộ 242 ca: `results/w2/audit/m2_tat_ca.csv`.
- Quy tắc ×10 (mất dấu phẩy): 5 + 1 tin, **không tin nào** thuộc nhóm "m2" (khớp báo cáo).
- **Phân loại 20 ca mặt tiền ngẫu nhiên** (seed 42, `results/w2/audit/m2_20_ca.txt`). LLM đọc, lấy cột gốc làm tham chiếu khi có; chưa phải nhãn người:

| Loại | Số ca | Ca |
|---|---:|---|
| "x m2" = x,2 m (cột gốc cũng ghi x,2) | 6 | r35401, r76812, r12618, r22640, r108448, r144111 |
| "m2" là gõ nhầm đơn vị m (cột gốc ghi đúng số đứng trước) | 9 | số đã có phần lẻ, regex cộng sai 0,2: r148144 (13,8→14,0), r112857, r90128, r162670, r44490; số nguyên: r155953, r12965, r93276, r47088 |
| Diện tích m² bị đọc thành mặt tiền | 1 | r57581 ("mặt tiền 74m2" → 74,2 m; gốc 3,4) |
| Không xác định | 3 | r18989, r38043 (gốc trống); r118874 (gốc 6,8) |
| Khác cơ chế (bản so sánh tạo khớp mới) | 1 | r56536 |

  - Như vậy cả hai cách sửa một chiều đều sai một phần: coi "m2" luôn là phần lẻ thì sai 9 ca gõ nhầm đơn vị; không bao giờ coi là phần lẻ thì sai 6 ca x,2 m.
- **71 giá trị đã vào mô hình** (đọc toàn bộ):

| Đặc trưng | Diện tích bị đọc thành độ rộng / mặt tiền | Số có phần lẻ + "m2" (cộng sai 0,2) | Số nguyên + "m2" (x hay x,2: không rõ) | Khác |
|---|---:|---:|---:|---:|
| Mặt tiền (32) | 1 (r125552: 55,3 m) | 3 (r24052, r48923, r90764) | 27 | 1 (r126711) |
| Độ rộng đường (39) | **22** | 5 (r24474, r77333, r80646, r102887, r168658) | 12 | 0 |

  - Mẫu hay gặp nhất của nhóm diện tích là "kiệt <tên đường> 40m2" (diện tích nhà) bị đọc thành độ rộng đường 40,2 m. Đây là sai số lớn nhất: ở 22 tin này (20 nhà, 2 đất, phần lớn trong kiệt), mô hình đang thấy đường rộng 30,2–59,2 m.

**6'. Tin thuê, đối chiếu báo cáo:**
- Dựng lại bước 1–5 từ `danang_raw`: 100.934 tin sau bước 4 và 98.920 sau bước 5, khớp `results/w1/funnel.csv`.
- Tên có chữ "thuê" mà không có chữ "bán" (quy tắc v1 của notebook): 1.824 tin trong toàn bộ dữ liệu (báo cáo: 1.072, không tái hiện được). Đi qua các bước:
  - bước 1 loại 5;
  - còn 684 tin sau bước 4;
  - bước 5 loại 7 tin vì dưới p1 và 16 tin vì trên p99;
  - còn 661 tin sau bước 5, và **377 tin trong `df_scope`** (khớp báo cáo).
- Trong 7 tin bị loại vì dưới p1, chỉ 2 tin có giá ≤ 100 triệu (giống giá thuê/tháng). Trung vị của 7 tin là 3,39 tỷ.
- 377 tin còn lại có giá nhỏ nhất 2,82 tỷ, không tin nào dưới 1 tỷ.
- Kết luận đúng theo những gì đo được: không còn tin nào ghi giá kiểu tiền thuê. "0 tin thuê thật" thì chưa kiểm chứng được nếu không đọc tay, vì tin thuê ghi giá bán sẽ không bị lọc theo giá.

### T2. Kiểm chứng tiếp (12/11/2026; `src/w2/audit/audit_1111_c.py` → `results/w2/audit/log_audit_1111_c.txt`; chỉ đọc)

**A1. Ba quy tắc khử trùng lặp**
- **Số đo được:**

| Quy tắc | Còn lại | Thêm so với A | Đơn vị | Đơn vị ≥ 10 tin | Nhà / Đất | 150 tin mẫu còn trong tập |
|---|---:|---:|---:|---:|---|---:|
| A hiện tại | 50.537 | — | 3.962 | 1.166 | 22.514 / 28.023 | 150 |
| B khóa thuộc tính thêm loại hình | 51.768 | +1.231 | 3.962 | 1.184 | 23.375 / 28.393 | 150 |
| C không bắc cầu | 51.240 | +703 | 3.963 | 1.175 | 22.778 / 28.462 | 150 |

  - Mọi tin của A đều còn trong B và C, vì B, C chỉ tách nhỏ nhóm của A và tin mới nhất của nhóm A vẫn là tin mới nhất trong nhóm con.
  - Mẫu 150 tin không đổi: `src/w2/step_a_e.py` (dòng 84–89) giữ nguyên `label_sample.csv` nếu file đã có.
- **Cách đo:** chạy lại `dedup_labels` (nguyên văn notebook R2) trên `df_scope_nodedup`; mỗi nhóm giữ tin mới nhất; đơn vị = `norm_key(tên đường)|phường` như `eval_lib`.
- **Chưa chắc:** số đơn vị gần như không đổi, vì tin thêm vào nằm trong các đơn vị đã có. Muốn biết B hay C đúng hơn thì cần đọc nhóm (A3), con số không trả lời được.

**A2. Giá trị khác nhau trong cùng một nhóm (quy tắc A, cột gốc chưa làm sạch, chỉ giá trị > 0)**
- **Số đo được:**
  - Mặt tiền: 1.978 nhóm có ≥ 2 giá trị khác nhau.
    - Tỉ số lớn nhất/nhỏ nhất ở phân vị 25/50/75/90/99: 1,04 / 1,11 / 1,41 / 2,00 / 6,60; lớn nhất 25,2.
    - **Lệch > 20%: 700 nhóm**; tỉ số ≥ 9 (nghi mất dấu phẩy): 17 nhóm.
  - Số tầng: 232 nhóm có giá trị khác nhau; **lệch ≥ 2 tầng: 33 nhóm** (lệch 1 tầng: 199).
  - Giá trong 662 nhóm bắc cầu:
    - **lệch > 10%: 97 nhóm**;
    - giá giống hệt, chỉ khác diện tích: 121 nhóm;
    - diện tích lệch > 10%: 39 nhóm;
    - tỉ số giá ở phân vị 50 / 90: 1,014 / 1,140.
- **Cách đo:** min, max theo từng nhóm A có ≥ 2 tin.
- **Chưa chắc:** lệch có thể do người đăng ghi khác nhau cho cùng một tài sản, hoặc do gộp nhầm hai tài sản. Riêng con số không phân biệt được hai trường hợp này.

**A3. Đọc 20 nhóm trộn loại (T01–T20, seed 42) và 10 nhóm bắc cầu lớn nhất (B01–B10)**
- **Số đo được** (bằng chứng từng nhóm: `results/w2/audit/dedup_mau_phan_loai.csv`; tin in ra: `results/w2/audit/dedup_mau.txt`):

| Mẫu | Cùng tài sản | Khác tài sản | Không rõ |
|---|---:|---:|---:|
| 20 nhóm trộn loại | 15 | 0 | 5 (T05, T08, T10, T11, T20) |
| 10 nhóm bắc cầu lớn nhất | 4 (B04, B05, B06, B09) | 3 (B01, B02, B07) | 3 (B03, B08, B10) |

  - Nhóm trộn loại thường là **cùng một tài sản đăng dưới hai loại hình** ("đất tặng nhà cấp 4" ghi Đất ở tin này, Nhà ở tin kia; T06 cùng một văn bản gắn 3 loại hình).
  - Nhóm bắc cầu lớn sai ở các **khu quy hoạch nhiều lô giống nhau** (B01 Diên Hồng: có cả nhà 2 tầng, nhà cấp 4 và đất trống) và **dự án** (B07: shophouse khối đế 80 và 108 m²).
- **Cách đo:** LLM đọc loại hình, giá, diện tích, ngày và 100 ký tự mô tả. Mỗi nhóm in tối đa 6 tin, gồm tin được giữ và một tin cho mỗi tổ hợp (loại, giá, diện tích, đường).
- **Chưa chắc:** đây chưa phải nhãn người, và chỉ có 100 ký tự mô tả. Nhóm bắc cầu lớn có 33–54 tin mà chỉ in 2–6 tin, nên "cùng tài sản" ở B04–B09 chỉ đúng với các tin đã in. Kết quả này **không ủng hộ** quy tắc B (thêm loại hình vào khóa sẽ tách các cặp "cùng tài sản, khác loại hình").

**B1. Nhóm chia fold** (chưa tạo fold mới; GroupKFold(5), shuffle, seed 42 như `step_folds.py`)
- **Số đo được:**

| Tập và liên kết | Tin | Nhóm | Nhóm lớn nhất | Nhóm ≥ 2 đơn vị | Cỡ 5 fold | Lớn/nhỏ |
|---|---:|---:|---:|---:|---|---:|
| A, chỉ đơn vị (hiện tại) | 50.537 | 3.962 | 647 | 0 | 9.532 / 10.776 / 10.553 / 10.378 / 9.298 | 1,16 |
| A + (i) + (iii) | 50.537 | 3.858 | 909 | 93 | 11.320 / 9.206 / 9.413 / 9.672 / 10.926 | 1,23 |
| C, chỉ đơn vị | 51.240 | 3.963 | 654 | 0 | 9.883 / 11.714 / 10.998 / 9.850 / 8.795 | 1,33 |
| C + (i) + (iii) + liên kết bắc cầu của A | 51.240 | 3.807 | 921 | 127 | 10.307 / 9.938 / 9.926 / 11.607 / 9.462 | 1,23 |

- **Cách đo:** gộp đơn vị bằng union-find (thuật toán gộp nhóm theo liên kết). Hai đơn vị chung nhóm khi có tin cùng nhóm gần trùng (i), hoặc (với tập C) có tin cùng nhóm A.
- **Chưa chắc:**
  - (iii) nối các tin cùng đơn vị, nên không gộp thêm đơn vị nào.
  - Cỡ fold phụ thuộc thứ tự xáo trộn (một lần chia); lệch lớn/nhỏ 1,16–1,33 tương đương fold hiện tại.

**B2. Phường chưa thấy**
- **Số đo được:**
  - (ii) cùng (tiêu đề, giá, diện tích) khác phường: 68 tin (ở cả tập A và C).
  - Trong tập C, 60 tin thuộc nhóm A trải ≥ 2 phường.
  - Nhóm fold B1 (C + liên kết) trải ≥ 2 phường: **24 nhóm, 5.212 tin**. Nếu dùng các nhóm này để chia fold theo phường thì phải gộp phường.
- **Chưa chắc:** 5.212 tin vì một số nhóm lớn bị nối qua 1–2 tin ở phường khác. Chưa xem các liên kết đó có đúng không.

**B3. Định nghĩa gần trùng (ii) và vì sao 34 ≠ 354**
- **Số đo được:**
  - Khóa (tiêu đề chuẩn hóa, giá, diện tích), **khác phường: 34 nhóm / 68 tin**.
  - Cùng khóa, **khác đơn vị (khác đường HOẶC khác phường): 354 nhóm / 710 tin**, đúng bằng số của báo cáo.
  - 354 = 320 (i) + 34 (ii); 710 = 642 + 68.
- **Cách đo:** tiêu đề chuẩn hóa = NFC, chữ thường, gộp mọi khoảng trắng thành một, bỏ khoảng trắng đầu/cuối; phường = `ward_name` (NFC).
- **Chưa chắc:** báo cáo không ghi định nghĩa. Việc trùng khớp đúng cả hai con số cho thấy báo cáo đã đếm "khác đơn vị" nhưng ghi nhãn là "khác phường".

**C. Regex "m2": phân loại toàn bộ 181 + 61 ca** (`results/w2/audit/m2_phan_loai.csv`)
- **Số đo được:**
  - Thứ tự xét: (a) số ≥ 10 + "m2" (kể cả 12 ca có phần lẻ như 13,8m2); (b) số < 10 có phần lẻ + "m2"; (c) số nguyên một chữ số + "m2"; (d) còn lại.
  - Khớp cột gốc: x = số đứng trước "m2", x + 0,2 = giá trị regex hiện tại, lệch ≤ 0,05 m.

| Đặc trưng | Loại | Số ca | Đã vào mô hình | Có cột gốc | Gốc khớp x | Gốc khớp x + 0,2 |
|---|---|---:|---:|---:|---:|---:|
| Mặt tiền | (a) | 38 | 8 | 30 | 21 (70%) | 2 (7%) |
| Mặt tiền | (b) | 21 | 3 | 18 | 16 (89%) | 0 |
| Mặt tiền | (c) | 110 | 20 | 90 | 19 (21%) | **63 (70%)** |
| Mặt tiền | (d) | 12 | 1 | 10 | 0 | 0 |
| Độ rộng đường | (a) | 43 | 28 | 15 | 5 (33%) | 0 |
| Độ rộng đường | (b) | 4 | 3 | 1 | 1 | 0 |
| Độ rộng đường | (c) | 14 | 8 | 6 | 1 (17%) | 4 (67%) |

  - **Ở mặt tiền, giả định "(a) là diện tích" sai phần lớn:** cột gốc khớp x ở 70% ca, tức "ngang 10m2" thường là 10 m. Ở độ rộng đường thì (a) phần lớn là diện tích, khớp đọc tay ở mục T (22/28 ca vào mô hình).
  - **(c) "5m2" phần lớn là 5,2 m:** 70% ca có cột gốc ghi đúng x + 0,2.
  - Áp quy tắc "(a) bỏ, (b) lấy x, (c) để trống trừ khi có cột gốc, (d) giữ": **70 giá trị mô hình đổi**, gồm 64 thành trống và 6 thành x. Theo loại: mặt tiền (a) 8, (b) 3, (c) 20; độ rộng đường (a) 28, (b) 3, (c) 8.
- **Chưa chắc:**
  - Cột gốc là cột người đăng điền, không phải nhãn đúng.
  - 12 ca (d) do bản so sánh tạo ra khớp mới, không phải do "m2".
  - Với mặt tiền, quy tắc "(a) bỏ" có thể bỏ cả giá trị đúng: ở các ca có cột gốc, 70% có x đúng. Trong mô hình, quy tắc này chỉ chạm 8 giá trị (cột gốc trống, nên không đối chiếu được).

**D. Tính hợp lý trên mọi giá trị hợp nhất** (`tab_features.parquet`, 50.537 tin; 5 ví dụ mỗi loại: `results/w2/audit/hop_ly_vi_du.txt`)
- **Số đo được:**

| Kiểm tra | Số tin | Nguồn giá trị | Thuộc ca "m2" đã vào mô hình |
|---|---:|---|---:|
| Độ rộng đường ≥ 20 m và mô tả có kiệt/hẻm/ngõ | 304 | regex 187, gốc 117 | 20 |
| Chiều sâu = diện tích/mặt tiền < 3 m | 45 | gốc 29, regex 16 | 1 |
| Chiều sâu > 60 m | 170 | gốc 155, regex 15 | 0 |
| Mặt tiền > 30 m ở nhóm nhà | 66 | gốc 57, regex 9 | 0 |

  - Các ví dụ cho thấy thêm hai loại lỗi ngoài "m2":
    - Regex đọc khoảng cách thành kích thước: r112239 "cách mặt tiền đường chính 50m" ra đường 50 m; r78003 "cách mt 30m" ra mặt tiền 30 m.
    - Cột gốc mặt tiền nhiều khả năng là diện tích hoặc mất dấu phẩy: r181486 mặt tiền 74 = diện tích 74 m²; r23828 75 m cho lô 104 m²; r136389 60 m cho nhà 46 m².
  - Chiều sâu > 60 m phần lớn là lô đất lớn (1.300–7.500 m²), có thể hợp lý.
- **Cách đo:** đếm trên giá trị hợp nhất mà mô hình dùng. "Kiệt/hẻm/ngõ" = từ nguyên vẹn trong tiêu đề + mô tả (đã chuẩn hóa như regex).
- **Chưa chắc:** mô tả có "kiệt" không có nghĩa nhà nằm trong kiệt (ví dụ "sau có kiệt", "cách kiệt"). Có những tin đường rộng thật (r78402 Vương Thừa Vũ 20 m). Các ngưỡng 20 / 3 / 60 / 30 m là theo đề bài, chưa hiệu chỉnh.

**E.** Đã làm ở mục T (4 và 5; nguyên văn trong `results/w2/audit/log_audit_1111.txt`):
- `record()` hiện chỉ ghi thêm (sửa 11/11).
- `results.csv` có 40 dòng, không trùng cặp (mô hình, kịch bản).
- `step_baseline.py` lấy mẫu lại theo `unit_cv` ở cả kịch bản phường chưa thấy; các script sau lấy theo `phuong`.

### T3. Vòng kiểm cuối trước protocol (12/11/2026; `src/w2/audit/audit_1111_d.py` → `results/w2/audit/log_audit_1111_d.txt`; chỉ đọc; quy tắc khử trùng lặp A, 50.537 tin)
Đọc tay (LLM, chưa phải nhãn người): `results/w2/audit/doc_tay_1111_d.csv`.

**1. Nhóm chia fold** (chưa lưu; GroupKFold(5), shuffle, seed 42)
- **Số đo:**

| Cách nhóm | Nhóm | Nhóm lớn nhất | Cỡ 5 fold | Lớn/nhỏ |
|---|---:|---:|---|---:|
| a. Nhóm tài sản: tin nối qua (i), (ii), (iii) | 49.004 (1.480 nhóm ≥ 2 tin, 3.013 tin) | 4 tin | 10.114 / 10.105 / 10.127 / 10.094 / 10.097 | 1,003 |
| b. Nhóm đơn vị: `unit_cv` nối qua (i) | 3.858 (93 nhóm ≥ 2 đơn vị, 0 nhóm trải ≥ 2 phường) | 909 tin | 11.320 / 9.206 / 9.413 / 9.672 / 10.926 | 1,230 |
| Đối chiếu: fold đường chưa thấy hiện tại | 3.962 | 647 tin | 9.532 / 10.776 / 10.553 / 10.378 / 9.298 | 1,16 |

  - c. Phường chưa thấy (giữ 47 phường): 68 tin (0,13%) có bản gần trùng (tiêu đề, giá, diện tích) ở phường khác, 64 trong số đó nằm ở ≥ 2 fold phường hiện tại. Nới khóa bỏ giá: 109 tin (0,22%).
- **Cách đo:** union-find trên khóa gần trùng; tiêu đề chuẩn hóa như T2/B3.
- **Chưa chắc:**
  - Khóa (ii) chứa khóa (i), nên ở (a) liên kết (i) không thêm gì.
  - Nhóm tài sản chỉ bắt tin có tiêu đề gần như y hệt; tin đăng lại với tiêu đề viết lại không bị nối.
  - Một lần chia; độ lệch cỡ fold (b) 1,23 cao hơn hiện tại 1,16.

**2. Mô phỏng tập khóa** (seed 42, không lưu)
- **Số đo:**
  - Chọn 573/3.858 nhóm đơn vị (14,9%), phân tầng theo phường; 169 nhóm chứa tin của mẫu 150 + holdout 40 bị loại khỏi diện chọn (190/190 tin tìm thấy trong `df_scope`).
  - **Tập khóa 6.560 tin (13,0%)**, phần CV (kiểm định chéo) 43.977 tin.
  - Tỉ lệ nhà: tập khóa 43,3%, toàn bộ 44,5%, phần CV 44,7%.
  - Phân bố theo tháng lệch so với toàn bộ tối đa 0,57 điểm % (12/2025: 8,77% so với 9,33%); các tháng khác lệch ≤ 0,32 điểm.
  - Phần CV giữ đủ 47 phường. Ít tin nhất: Hòa Bắc 12 tin (khóa 1), Hòa Phú 28 (khóa 1), **Hòa Phát 45 (khóa 67)**, Hòa Nhơn 53 (khóa 3), Hòa Phong 55 (khóa 3).
- **Cách đo:** mỗi phường chọn ngẫu nhiên round(15% × số nhóm của phường) nhóm trong các nhóm không chứa tin được bảo vệ.
- **Chưa chắc:**
  - Phân tầng theo **số nhóm**, không theo số tin, nên phường có một nhóm lớn bị lệch: Hòa Phát mất 60% số tin vào tập khóa.
  - Tập khóa chỉ 13,0% số tin vì bỏ các nhóm chứa tin được bảo vệ và vì cỡ nhóm khác nhau.
  - Chưa thử phân tầng theo số tin hoặc giới hạn cỡ nhóm.

**3. Regex "m2" theo quy tắc sửa** (mặt tiền: a → x, b → x, c giữ x + 0,2, d trống; độ rộng đường: a trống, b → x, c giữ)
- **Số đo:** chỉ các ca đã vào mô hình:

| Đặc trưng | Loại | Ca vào mô hình | Giá trị đổi |
|---|---|---:|---:|
| Mặt tiền | (a) → x | 8 | 8 |
| Mặt tiền | (b) → x | 3 | 3 |
| Mặt tiền | (c) giữ | 20 | 0 |
| Mặt tiền | (d) trống | 1 | 1 |
| Độ rộng đường | (a) trống | 28 | 28 |
| Độ rộng đường | (b) → x | 3 | 3 |
| Độ rộng đường | (c) giữ | 8 | 0 |

  - Tổng **43 giá trị trên 43 tin**.
- **Cách đo:** dùng phân loại ở T2/C (`results/w2/audit/m2_phan_loai.csv`). Ca có cột gốc không đổi, vì mô hình dùng cột gốc trước.
- **Chưa chắc:** trong 28 ca độ rộng đường (a), 6 ca không phải diện tích, nhiều khả năng là độ rộng đường thật ghi kèm "m2". Đó là "đường 10m2", "đường 26m2" (dự án Elysia), "đường 48m2 hai làn", "đường 25m2", "đường rộng 10,5m2", "đường 10.5m2" (xem T/3). Quy tắc "trống" sẽ bỏ cả các ca này.

**4. Số khoảng cách** ("cách|ra|tới|đến" trong 15 ký tự ngay trước số regex đọc)
- **Số đo:**
  - Mặt tiền 39, độ rộng đường 11 giá trị; đã vào mô hình 14 và 7 (21 tin).
  - Từ khớp: "cách" 28, "ra" 13, "tới" 8, "đến" 1.
  - Đọc 10 ví dụ (`results/w2/audit/khoang_cach_vi_du.txt`): **8 là khoảng cách thật** (chủ yếu "cách mặt tiền 30–50m" bị đọc thành mặt tiền), 1 không phải (r44228 "hướng ra biển. đường 7m5"), 1 không rõ.
  - Ước tính khoảng 80% của 50 giá trị, tức khoảng 40, là khoảng cách; trong 21 giá trị đã vào mô hình, khoảng 17.
- **Cách đo:** dựng lại vị trí số mà `frontage()` và `road_width()` trả về (gồm cả nhánh "a x b"), xét cửa sổ 15 ký tự trước số. Toàn bộ: `results/w2/audit/khoang_cach_tat_ca.csv`.
- **Chưa chắc:**
  - Mẫu 10 nhỏ.
  - Cửa sổ 15 ký tự bỏ sót mẫu "cách mặt tiền đường chính 50m" (r112239, T2/D), vì từ "cách" nằm xa hơn 15 ký tự; con số 50 là cận dưới của loại lỗi này.
  - "ra" bắt nhầm câu "hướng ra biển".

**5. Giá trị không thể có**
- **Chiều sâu < 3 m: 45 tin** (mặt tiền từ cột gốc 29, từ regex 16).
  - Đọc 10 ca nguồn cột gốc (`results/w2/audit/sau_duoi_3m_goc.txt`): **9 sai rõ, 1 không rõ** (r20732: 9,8 m cho 26 m²).
  - Hai kiểu sai: cột gốc mặt tiền ghi bằng số diện tích (r114961, r181486, r143910), hoặc số lớn gấp khoảng 10 lần (75 m cho lô 104 m²).
- **Độ rộng đường ≥ 20 m kèm kiệt/hẻm/ngõ: 304 tin** (regex 187, gốc 117). Đọc 20 ca nguồn regex (`results/w2/audit/duong20_kiet_regex_20.txt`):

| Kết quả | Số ca | Ghi chú |
|---|---:|---|
| Sai do regex | 3 | 2 ca "m2" diện tích; 1 ca "kiệt ngắn 20m" đọc chiều dài thành độ rộng |
| Sai do văn bản | 12 | Văn bản kiểu mẫu "ngõ vào rộng 33m", "chiều rộng ngõ trước: 32m" cho nhà/đất 70–200 m²: regex đọc đúng chữ nhưng con số vô lý, có thể mất dấu phẩy (3,3 → 33) |
| Đúng | 4 | Đường lớn thật; "kiệt" chỉ là "kẹp kiệt sau/bên hông" |
| Không rõ | 1 | |

  - Ước tính khoảng 75% của 187, tức khoảng 140 giá trị, là sai. **Đã đính chính ở T5:** 8 trong 12 ca "sai do văn bản" nằm trên đường chính lớn, nên tỉ lệ sai còn khoảng 30%.
- **Chưa chắc:**
  - Mẫu 10 và 20 ca nhỏ.
  - Chưa đọc 117 ca nguồn cột gốc.
  - Nhóm "văn bản kiểu mẫu" cho thấy một số mô tả có thể do máy sinh từ cột số; chưa kiểm tra quy mô của hiện tượng này.

**6. Tổng hợp**
- **Số đo:** áp đồng thời 3, 4, 5 thì **266 tin (0,53%) đổi ít nhất một đặc trưng mô hình dùng**: mặt tiền đổi 61 tin, độ rộng đường đổi 205 tin.
  - Theo hành động, áp tuần tự 3 → 4 → 5:
    - "m2": 43;
    - khoảng cách (bỏ mọi giá trị bị gắn cờ, cận trên): 21;
    - chiều sâu < 3 m (bỏ mặt tiền): 36;
    - đường ≥ 20 m + kiệt, nguồn regex (bỏ): 167.
  - Tổng 267 > 266 vì 1 tin đổi ở hai hành động (hai đặc trưng khác nhau).
  - Trong 266 tin: 49 thuộc tập khóa mô phỏng; 1 thuộc mẫu 150 + holdout 40.
- **Cách đo:** so giá trị `frontage_width`, `road_width` trong `tab_features.parquet` trước và sau khi áp các hành động trên một bản sao trong bộ nhớ (không ghi file).
- **Chưa chắc:**
  - Hành động ở mục 4 và 5b là cận trên: bỏ cả các ca đúng, khoảng 20–25% theo mẫu đọc tay.
  - Hành động 5a bỏ mặt tiền khi chiều sâu < 3 m, không thay bằng giá trị regex (có thể đúng, ví dụ r114961 "ngang 11m").
  - Chưa tính các đặc trưng khác (số tầng, phòng).

### T4. Kiểm các bước lọc 2, 4, 5 của phễu (12/11/2026; `src/w2/audit/audit_1111_e.py` → `results/w2/audit/log_audit_1111_e.txt`; chỉ đọc)
- Dựng lại bước 1–5 từ `data/raw/danang_raw.parquet` theo code notebook R2. Ra đúng 144.876 / 100.934 / 98.920 / 50.537 tin và đúng tập `raw_row` của `data/interim/scope_ids.csv`, nên mọi số dưới đây đo trên cùng một phễu.
- Đọc tay (LLM, chưa phải nhãn người): `results/w2/audit/doc_tay_1111_e.csv`.

**5. Bước 4: thiếu tên đường/phường** (43.942 tin, trên tin sau bước 3)
- **a. Số đo:**
  - Thiếu đường, có phường: **32.371** (Đất 23.023, Nhà 6.997, Biệt thự 1.549, Shophouse 802).
  - Có đường, thiếu phường: 5.271.
  - Thiếu cả hai: 6.300.
- **b. Tìm tên đường trong tiêu đề/mô tả** (32.371 tin có phường, thiếu đường):
  - Khớp đúng 1 `street_key` của phường: 11.326 (35,0%); khớp ≥ 2 khóa: 8.580 (26,5%); không khớp: 12.465 (38,5%).
  - **Đọc 20 ca khớp đúng 1 khóa** (`results/w2/audit/buoc4_khop_20.txt`): **5 đúng, 12 sai, 3 không rõ**.
  - Kiểu sai:
    - tên quận hoặc địa danh trùng tên đường ("q. Ngũ Hành Sơn" ×3, "biển Mỹ Khê", "phố Tây An Thượng");
    - hướng nhà trùng tên đường ("hướng cửa chính: tây bắc");
    - đường được nhắc là "gần / thông ra / giao thương" chứ không phải đường của tin.
  - **Cách đo:** chuẩn hóa nhẹ (giữ dấu, như `step_a_e.py`). Danh sách tên = mọi `street_name` của tin sau bước 4 trong cùng phường, bỏ tên một chữ và tên chỉ gồm số. Khớp trọn từ, quy về `norm_key`.
  - **Chưa chắc:** mẫu 20 nhỏ, nhưng tỉ lệ đúng khoảng 25% (tối đa 40% nếu tính cả "không rõ") cho thấy cách khớp đơn giản này không dùng được để khôi phục đường.
- **c. Số tin sau khử trùng lặp nếu đưa nhóm này vào** (quy tắc A; khóa đường để trống; ngưỡng p1–p99 hiện tại, không tính lại):

| Đưa vào | Tin | Qua p1–p99 | Sau khử trùng lặp | So với `df_scope` | Tin mới được giữ | Tin cũ bị thay |
|---|---:|---:|---:|---:|---:|---:|
| Mọi tin có phường, thiếu đường | 32.371 | 30.859 | 63.933 | **+13.396** | 14.216 | 820 |
| Chỉ tin khớp đúng 1 tên đường | 11.326 | 10.780 | 56.268 | **+5.731** | 6.002 | 271 |

  - **Chưa chắc:**
    - Tin thiếu đường không có đơn vị đường × phường nên chỉ dùng được ở mức phường.
    - Khóa đường để trống làm các tin cùng (phường, giá, diện tích) bị gộp với nhau, có thể gộp quá tay.
- **d. Trung vị ln(giá/m²)** (nhóm thiếu đường đã qua p1–p99, chưa khử trùng lặp, so với `df_scope`):
  - **Theo loại hình:** Nhà, Đất, Biệt thự đều **rẻ hơn khoảng 16%** (chênh −0,17 đến −0,18). Shophouse **đắt hơn 39%** (+0,33; n = 770 so với 872).
  - **Theo quận:**
    - Hòa Vang −30%, Ngũ Hành Sơn −26%, Thanh Khê −9%;
    - Cẩm Lệ −1%, Sơn Trà +5%, Liên Chiểu +5%;
    - Hải Châu +16%.
  - **Chưa chắc:** khác biệt có thể do thành phần (ví dụ tỉ lệ lô đất vùng ven trong mỗi quận), chưa tách theo phường. Dù vậy, thiếu tên đường **không xảy ra ngẫu nhiên**: bỏ nhóm này làm `df_scope` lệch về phía tin đắt hơn ở Hòa Vang và Ngũ Hành Sơn.

**6. Bước 5: p1–p99**
- **a. Ngưỡng (triệu đ/m²):**

| Loại hình | p1 | p99 |
|---|---:|---:|
| Biệt thự/Nhà liền kề | 25,85 | 314,69 |
| Nhà | 25,20 | 425,00 |
| Shophouse | 42,25 | 357,14 |
| Đất | 7,13 | 348,82 |

  - Bị cắt 2.014 tin: dưới p1 1.009, trên p99 1.005. Theo loại hình (dưới / trên): Đất 607 / 607, Nhà 358 / 359, Biệt thự 28 / 24, Shophouse 16 / 15.
  - **Theo quận, tỉ lệ bị cắt rất lệch:** Hòa Vang **23,92%** (672 dưới p1 trong 2.814 tin), Ngũ Hành Sơn 2,06% (500 trên p99), Sơn Trà 1,65% (388 trên p99), Liên Chiểu 1,27%, Hải Châu 0,93%, Cẩm Lệ 0,31%, Thanh Khê 0,13%.
  - Giá/m² của tin bị cắt, phân vị 5/25/50/75/95:
    - dưới p1: 0,65 / 5,21 / 6,44 / 18,95 / 24,70;
    - trên p99: 350 / 377 / 417 / 469 / 867 triệu/m².
- **b. Đọc 20 tin dưới p1 và 20 tin trên p99** (`results/w2/audit/buoc5_doc_40.txt`):
  - **Dưới p1:** 17 giá thật (đất vườn, đất ở vùng ven Hòa Vang, nhà cấp 4 trong kiệt, dãy trọ, nhà loại "đất tặng nhà"); **2 lỗi nhập giá** (r176059 "2ty950" thành 2,95 triệu; r32285 "12 ty790" thành 12,79 triệu); 1 không rõ (shophouse The Lumia 350 m², có thể là diện tích sàn).
  - **Trên p99: 20/20 giá thật** (khách sạn 7–15 tầng, tòa căn hộ, đất mặt tiền Lê Duẩn, 2/9, Nguyễn Văn Thoại, Đỗ Bá, Hồ Nghinh; villa mặt biển).
  - **Chưa chắc:** "giá thật" nghĩa là giá khớp mô tả, chưa so với giá thị trường. Phần lớn tin trên p99 có công trình lớn (khách sạn), nên giá/m² đất bị đội lên vì giá trị công trình.
- **c. Ngưỡng tuyệt đối** (áp chung mọi loại hình, thay cho p1–p99):

| Ngưỡng (triệu/m²) | Còn sau bước 5 | Bị cắt (dưới / trên) | Sau khử trùng lặp | So với `df_scope` |
|---|---:|---|---:|---:|
| 3 – 1.500 | 100.769 | 165 (137 / 28) | 51.573 | +1.036 |
| 5 – 1.000 | 100.653 | 281 (236 / 45) | 51.489 | +952 |
| 5 – 800 | 100.636 | 298 (236 / 62) | 51.475 | +938 |

  - Phần bị cắt chủ yếu là Đất (130–234 tin).
  - **Chưa chắc:**
    - Ngưỡng tuyệt đối có thể vẫn giữ lỗi nhập giá nếu giá/m² sai rơi vào trong khoảng.
    - Chưa đo ảnh hưởng tới R² mô hình.
    - Chưa đo phân bố theo quận của phần tin thêm vào. Theo mục 6a thì phần lớn sẽ ở Hòa Vang (dưới p1) và Ngũ Hành Sơn, Sơn Trà (trên p99), nhưng đây là suy ra, chưa đếm.

**7. Bước 2: tin Nhà / Biệt thự / Shophouse trong `df_scope` có "căn hộ", "chung cư", "CC" trong tiêu đề**
- **Số đo:** trong 22.514 tin nhóm nhà:
  - "căn hộ" 2.432, "chung cư" 75, "cc" (từ đứng riêng) 60;
  - ít nhất một: **2.557 tin** (Nhà 2.466, Shophouse 58, Biệt thự 33).
- **Đọc 10 ca** (`results/w2/audit/buoc2_canho_10.txt`): **0/10 là căn hộ chung cư.**
  - 8 ca là "tòa căn hộ" / "căn hộ dịch vụ": cả tòa nhà 3–7 tầng cho thuê theo phòng, có dòng tiền.
  - 2 ca "CC" nghĩa là "chính chủ".
- **Chưa chắc:**
  - Mẫu 10 nhỏ; 75 tin "chung cư" chưa đọc riêng.
  - "Tòa căn hộ" là một phân khúc riêng (giá theo dòng tiền), hiện **không có cờ** nào trong `FLAGS`.

### T5. Vòng kiểm tầng 1 cuối (12/11/2026; `src/w2/audit/audit_1111_f.py 0.5 1500` → `results/w2/audit/log_audit_1111_f.txt`; chỉ đọc)
- Đọc tay (LLM, chưa phải nhãn người): `results/w2/audit/doc_tay_1111_f.csv`.
- **Mục 5 (chạy thử fold mới) chưa làm:** không tìm thấy file PROTOCOL (mục 1.4, 1.5) trong dự án, trên Desktop, Downloads hay Documents. `W2/dryrun/` chưa tạo.

**1. Ngưỡng tuyệt đối thay cho p1–p99** (tin sau bước 4, 100.934 tin, trước khử trùng lặp)
- **a–b. Số đo và đọc tay** (tối đa 10 tin mỗi khoảng, seed 42; `results/w2/audit/nguong_doc.txt`):

| Giá/m² (triệu) | Số tin | Đất / Nhà / Biệt thự / Shophouse | Đọc | Lỗi nhập | Giá thật | Không rõ |
|---|---:|---|---:|---:|---:|---:|
| < 0,5 | 40 | 25 / 13 / 1 / 1 | 10 | **8** | 2 | 0 |
| 0,5–1 | 23 | 23 / 0 / 0 / 0 | 10 | 2 | 8 | 0 |
| 1–2 | 54 | 51 / 2 / 1 / 0 | 10 | 0 | 10 | 0 |
| 2–3 | 20 | 20 / 0 / 0 / 0 | 10 | 0 | 10 | 0 |
| 3–5 | 99 | 98 / 1 / 0 / 0 | 10 | 0 | 9 | 1 |
| 600–800 | 22 | 1 / 21 / 0 / 0 | 10 | 2 | 8 | 0 |
| 800–1.000 | 17 | 1 / 15 / 1 / 0 | 10 | 1 | 9 | 0 |
| 1.000–1.500 | 18 | 5 / 12 / 0 / 1 | 10 | 6 | 2 | 2 |
| > 1.500 | 28 | 11 / 16 / 1 / 0 | 10 | **9** | 1 | 0 |

  - **Áp luật** (ngưỡng = mức mà phía ngoài nó ≥ 80% số tin đọc tay là lỗi nhập; tỉ lệ lỗi của nhiều khoảng gộp lại tính theo số tin của từng khoảng):
    - Dưới 0,5: 80%, đạt. Dưới 1: (40 × 0,8 + 23 × 0,2) / 63 = 58%, không đạt.
    - Trên 1.500: 90%, đạt. Trên 1.000: (18 × 0,6 + 28 × 0,9) / 46 = 78%, không đạt (sát ngưỡng).
    - **Đề xuất [0,5; 1.500] triệu/m²**, cắt 68 tin (p1–p99 cắt 2.014).
  - **Kiểu lỗi nhập:**
    - Giá/m² nhập vào ô tổng giá ("giá 64tr/m" ra 64 triệu);
    - Giá thiếu hoặc thừa ba số 0 ("11 tỷ 990" ra 11.990 tỷ; "12 ty790" ra 12,79 triệu);
    - Diện tích mất chữ số (63 m² thành 6,3 m²; 170 m² thành 9 m²).
  - **Giá thật ở hai đuôi:** đất vườn, đất nông nghiệp Hòa Vang 0,5–5 triệu/m²; khách sạn ở phố Tây An Thượng, Phạm Văn Đồng, Dương Đình Nghệ 600–1.600 triệu/m².
  - **Chưa chắc:**
    - Mỗi khoảng chỉ đọc 10 tin.
    - Bên trong [0,5; 1.500] vẫn còn lỗi: khoảng 0,5–1 có 20%, khoảng 1.000–1.500 có 60% lỗi theo mẫu. Riêng khoảng 1.000–1.500: 6/10 lỗi, gộp với > 1.500 được 78%, sát ngưỡng 80%.
    - Lỗi kiểu "giá/m² nhập vào ô tổng giá" ở đường đắt cho giá/m² 1–2 triệu, nằm trong khoảng giữ lại (xem mục c). Ngưỡng tuyệt đối không bắt được loại này; cần so với mức giá của đường hoặc phường.
- **c. Tin thuê lọt** (ngưỡng [0,5; 1.500], giá < 1 tỷ, có "/tháng", "/th", "tr/tháng" hoặc "cho thuê"):
  - 15 tin (trong 443 tin giá < 1 tỷ), đọc cả 15 (`results/w2/audit/thue_lot_doc.txt`): **0 tin thuê thật**.
    - 11 tin là đất nền Hòa Vang 0,7–1 tỷ, "cho thuê dài hạn" chỉ là câu quảng cáo.
    - 3 tin lỗi nhập giá (r58784 Hồ Nghinh 180 triệu cho "2x tỷ"; r4463 Hà Bổng 190 triệu; r12923 tòa homestay 156 triệu).
    - 1 tin **căn hộ chung cư lọt** (r70114 Sun Spana Tower, ghi loại Biệt thự).
  - **Chưa chắc:** chỉ xét tin dưới 1 tỷ; tin thuê ghi giá bán vẫn không bắt được.
- **d. Sau khử trùng lặp (quy tắc A):** 51.638 tin, **+1.101** so với `df_scope`; tin mới 1.113, tin cũ không còn 12.
  - Theo quận: **Hòa Vang +410 (+30,2%)**, Ngũ Hành Sơn +276 (+2,1%), Sơn Trà +223 (+1,8%), Liên Chiểu +121 (+1,5%), Hải Châu +54, Cẩm Lệ +21, Thanh Khê +8.
  - Theo loại: Đất 631, Nhà 429, Biệt thự 30, Shophouse 23. Trong đó 612 tin trước đây dưới p1, 501 tin trước đây trên p99.
  - **Chưa chắc:** chưa đo ảnh hưởng tới R². Hòa Vang tăng 30% số tin, nên mức giá phường ở đây sẽ đổi.

**2. Mô tả dùng chung cho nhiều lô** (`df_scope_nodedup`)
- **Số đo:**
  - 10.121 mô tả chuẩn hóa (≥ 50 ký tự) xuất hiện ở ≥ 2 tin.
  - Trong đó **359 mô tả (823 tin)** có diện tích lệch > 10% (41 mô tả) hoặc khác đường (324 mô tả).
  - Bỏ liên kết qua các mô tả này thì quy tắc A giữ thêm **363 tin**. Đó là số tin `df_scope` mất vì các nhóm này.
- **Đọc 10 nhóm** (`results/w2/audit/mota_chung_doc.txt`): **9 cùng tài sản, 0 khác, 1 không rõ**.
  - "Khác đường" chủ yếu do người đăng gõ sai tên đường: Phước Trường / Phước Tường, Nguyễn Nhàn / Nguyễn Hành, Phạm Khiêm Ích / Kiêm Ích, Nguyễn Thức Đường / Thức Tự.
  - Hoặc do lô góc hai mặt tiền ghi theo hai đường.
- **Cách đo:** khóa mô tả của notebook R2 (chuẩn hóa giữ chữ số, ≥ 50 ký tự); chạy lại quy tắc A với khóa mô tả của 359 mô tả này để trống.
- **Chưa chắc:**
  - Liên kết qua mô tả phần lớn đúng; 363 là cận trên của số tin mất oan.
  - Lỗi gõ tên đường làm cùng một đường tách thành hai `unit_cv`. Chưa đo quy mô.

**3. Gộp nhầm lô tiêu chuẩn** (nhóm khóa (đường, phường, giá, diện tích) ≥ 3 tin)
- **Số đo:**
  - 8.074 nhóm, 39.800 tin.
  - "Nghi nhiều lô": **758 nhóm, 5.123 tin**. Theo tiêu chí: mặt tiền lệch > 20%: 560; số tầng khác: 202; vừa "đất trống" vừa "nhà … tầng": 30.
  - Tin bị bỏ thuộc các nhóm nghi: **4.388 = 9,07%** của 48.383.
  - Nếu không nối qua khóa thuộc tính ở các nhóm nghi (giữ liên kết mô tả): còn 54.180 tin (+3.643).
- **Đọc 10 nhóm** (`results/w2/audit/nhieu_lo_doc.txt`): **7 cùng tài sản, 1 khác (L06), 2 không rõ**.
  - Tiêu chí "mặt tiền lệch > 20%" chủ yếu bắt nhầm **lô góc hai mặt tiền**, vì mỗi tin ghi mặt tiền theo một cạnh.
- **Chưa chắc:** theo mẫu, phần lớn 4.388 tin là gộp đúng; tỉ lệ gộp nhầm thật có lẽ nhỏ hơn nhiều so với 9%. Mẫu 10 nhóm nhỏ, và khu quy hoạch nhiều lô giống nhau (L09) vẫn không phân biệt được.

**4. Độ rộng đường ≥ 20 m nguồn cột gốc, mô tả có kiệt/hẻm/ngõ** (117 tin; trung vị 33 m)
- **Đọc 20 ca** (`results/w2/audit/duong20_goc_doc.txt`): **9 đúng, 5 sai, 6 không rõ**.
  - 5 sai: 2 ca "cách đường chính 50m"; Diên Hồng 33 m; Phó Đức Chính 20 m; biệt thự Vinhomes ghi 60 m theo Quốc lộ 1.
  - **Theo luật định trước (≥ 14 sai thì không hợp lệ): 5 < 14, cột gốc chỉ gắn cờ.**
- **Hai điều mới:**
  - Từ khóa bắt nhầm: "kiệt" trong "kiệt tác", "ngõ" trong "cửa ngõ".
  - Văn bản mẫu "ngõ vào rộng XXm", "chiều rộng ngõ trước: XXm" có ở cả tin có cột gốc, và **giá trị trùng cột gốc**. Phần lớn đi với đường chính lớn (Nguyễn Tất Thành 33 m, Nguyễn Huy Chương 30 m, Nam Kỳ Khởi Nghĩa 34 m). Vậy đó nhiều khả năng là mô tả do máy sinh từ cột số, và con số là độ rộng **đường chính** chứ không phải ngõ.
- **Chưa chắc:** không có số liệu độ rộng đường thật để đối chiếu; "đúng / sai" dựa vào văn bản và tên đường.

**Đính chính T3/5 (độ rộng đường ≥ 20 m nguồn regex):**
- T3 xếp 12/20 ca vào "sai do văn bản (ngõ vào rộng 33m vô lý)". Tra tên đường của 12 ca:
  - **8 ca nằm trên đường chính lớn:** Điện Biên Phủ 33, Nguyễn Lương Bằng 33, Phạm Văn Đồng 56, Ngô Quyền 48, Minh Mạng 32 và 42, Lê Văn Duyệt 21, Nguyễn Huy Chương 21,5. Con số có thể đúng, nên xếp lại thành **không rõ**.
  - 1 ca Mê Linh 45: không rõ.
  - **3 ca sai rõ:** Diên Hồng 33, Hòa Minh 19 là 40, Thái Thị Bôi "kiệt rộng 57m".
- Phân loại 20 ca ở T3 sau đính chính: **sai 6** (3 do regex, 3 do văn bản), **đúng 4, không rõ 10**. Tỉ lệ sai khoảng 30% (tối đa 80% nếu mọi ca "không rõ" đều sai), thay cho 75%.
- Hệ quả: hành động "bỏ đường ≥ 20 m + kiệt nguồn regex" ở T3/6 (167 tin) bỏ nhiều giá trị có thể đúng; nên **chỉ gắn cờ** như cột gốc. Bảng đọc tay `results/w2/audit/doc_tay_1111_d.csv` giữ nguyên bản cũ; phân loại dùng là phân loại ở đây.

## U. Giai đoạn 1/4 của PROTOCOL bản 1: dựng tầng 1 (12/11/2026; chưa chạy mô hình; chờ duyệt)
**Script:**
- `src/lib/p1_lib.py`: quy tắc chép nguyên văn từ notebook R2 và `step_mentor_checks.py`.
- `src/w2/p1_build_scope.py` → nhật ký `results/w2/log_p1_build_scope.txt`.
- `src/w2/p1_groups_folds.py` → nhật ký `results/w2/log_p1_groups_folds.txt`.
- `src/w2/p1_manifest.py` → `results/w2/manifest_p1.csv` (md5 mọi file tầng 1).

**Git:** commit `truoc_protocol_p1` (trạng thái trước khi dựng) và `p1_tang1`.

**Kiểm hồi quy** (để chắc logic chép không lệch):
- Chạy phễu cũ (p1–p99, không có bước 6) bằng `p1_lib` ra đúng 50.537 tin và đúng tập `raw_row` của `df_scope.parquet`.
- Bước 6 chạy trên `df_scope` cũ ra đúng 136 tin nghi mạnh, trùng từng tin với `results/w2/mentor_C_flags.parquet`.
- Số tầng hợp nhất trùng `tab_features.parquet`.
- Chạy lại `p1_build_scope.py` ra `data/processed/df_scope_p1.parquet` có md5 y hệt lần trước.

### U1. Phễu 7 bước (`results/w2/funnel_p1.csv`)
| Bước | Quy tắc | Tiêu chí | Trước | Sau | Bị loại | % loại |
|---:|---|---|---:|---:|---:|---:|
| 1 | Tên bắt đầu bằng "cho thuê" | chất lượng | 185.973 | 185.968 | 5 | 0,00 |
| 2 | Giữ Đất, Nhà, Biệt thự, Shophouse (bỏ 30.729 tin căn hộ) | phạm vi | 185.968 | 155.239 | 30.729 | 16,52 |
| 3 | Giá > 0 và diện tích > 0 | chất lượng | 155.239 | 144.876 | 10.363 | 6,68 |
| 4 | Đủ tên đường và tên phường | phạm vi | 144.876 | 100.934 | 43.942 | 30,33 |
| 5 | Giá/m² trong [0,5; 1.500] triệu/m² | chất lượng | 100.934 | 100.866 | 68 | 0,07 |
| 6 | Tin nhà nghi mạnh ghi diện tích sàn | chất lượng | 100.866 | 100.664 | 202 | 0,20 |
| 7 | Khử trùng lặp quy tắc A, giữ tin mới nhất | chất lượng | 100.664 | **51.511** | 49.153 | 48,83 |

- **`data/processed/df_scope_p1.parquet`: 51.511 tin** (nhà 22.860, đất 28.651), có thêm cột `raw_row` và `id`.
- **So với `df_scope` cũ (50.537 tin):** chung 50.389 tin, thêm 1.122, mất 148.
  - Tin thêm phần lớn là tin trước đây bị p1–p99 cắt: Hòa Vang +409, Ngũ Hành Sơn +277, Sơn Trà +231, Liên Chiểu +121. Theo loại: Đất 631, Nhà 426.
  - Tin mất chủ yếu do bước 6 mới (Nhà 73, Shophouse 66).
- **Bước 5:** dưới 0,5 có 40 tin, trên 1.500 có 28 tin.
- **Bước 6** (bị loại / số tin trước bước 6): Nhà 93/36.025 (0,26%), Biệt thự 17/2.729 (0,62%), **Shophouse 92/1.515 (6,07%)**.
  - Shophouse mất nhiều vì tin dự án ghi "tổng DTSD" (ví dụ shophouse khối đế Sun Symphony, Panoma).
  - Theo mẫu đọc ở Q/C, khoảng 10% số tin bị loại là báo nhầm (2/20).
  - Danh sách: `results/w2/p1_buoc6_loai.csv`.
- **Bước 7:**
  - 24.222 nhóm ≥ 2 tin; nhóm lớn nhất 58 tin. Bảng thành viên: `results/w2/dup_groups_p1.parquet`.
  - Hàm chuẩn hóa mô tả in nguyên văn trong nhật ký: NFC, chữ thường, ký tự không phải chữ/số thành khoảng trắng, giữ chữ số; chỉ so khi dài ≥ 50 ký tự.
  - Nếu **chỉ khớp mô tả** thì còn **89.120 tin** (quy tắc A: 51.511), tức còn rất nhiều bản đăng lại của cùng tài sản.

### U2. Bằng chứng ngưỡng giá/m² (`figures/fig_p1_nguong_gia.png`, `results/w2/p1_so_sanh_nguong.csv`; trên 100.934 tin sau bước 4)
| Cách | Bị cắt | Dưới / trên | Đất | Nhà | Biệt thự | Shophouse | Hòa Vang | Mẫu đọc: giá thật |
|---|---:|---|---:|---:|---:|---:|---:|---|
| p1–p99 theo loại hình | 2.014 | 1.009 / 1.005 | 1.214 | 717 | 52 | 31 | 673 | 37/40 (T4/6b) |
| Hàng rào IQR thang log, theo loại hình | 1.811 | 1.594 / 217 | 1.315 | 437 | 44 | 15 | **1.312** | 10/10 trong số tin IQR cắt mà ngưỡng chọn giữ |
| **Ngưỡng chọn [0,5; 1.500]** | **68** | 40 / 28 | 36 | 29 | 2 | 1 | 12 | 3/20 (T5/1) |

- Ngưỡng IQR theo loại hình (triệu/m²): Đất [12,09; 549]; Nhà [22,95; 484]; Biệt thự [26,75; 418]; Shophouse [29,47; 408].
- Đọc 10 tin bị IQR cắt mà ngưỡng chọn giữ (`results/w2/audit/p1_iqr_doc.txt`, seed 42 trong 1.743 tin): **10/10 giá thật**. Gồm 8 lô đất nền và nhà vườn Hòa Vang, Hòa Tiến, Hòa Khương 3–14 triệu/m²; 1 nhà giấy tờ vi bằng 13,8 triệu/m²; 2 khách sạn và tòa căn hộ ở An Thượng 489–597 triệu/m².
- **Kết luận cho hình:** p1–p99 và hàng rào IQR đặt vạch ở giữa phần thân của phân bố (đất: 7–12 triệu/m² ở đầu dưới), nên cắt hàng nghìn tin giá thật. Riêng IQR cắt 1.312 tin ở Hòa Vang, gần một nửa số tin của huyện. Ngưỡng chọn nằm ngoài cả hai đuôi, chỉ cắt 68 tin; mẫu đọc cho thấy 17/20 tin bị cắt là lỗi nhập.

### U3. Cờ chất lượng (`results/w2/flags_p1.parquet`)
- `gia_m2_bien`: 32 tin (18 tin trong [0,5; 1), 14 tin trong (1.000; 1.500]).
- `nhieu_so_m2` (mô tả có ≥ 2 số m² ≥ 10 lệch nhau > 2%): nhà 3.094/22.860 (13,5%); đất 1.322/28.651 (4,6%). Trên tập cũ tính lại được 13,6%, khớp PROTOCOL.
- `nghi_duong_rong`, `co_toa_can_ho`: để giai đoạn 2.

### U4. Mẫu được bảo vệ
- Mẫu 150 tin còn **149/150**: thiếu **r98166**, bị loại ở bước 6 (nghi ghi diện tích sàn).
- Holdout 40 tin còn **39/40**: thiếu **r112659**, bị bước 7 gộp vào nhóm trùng; nhóm giữ r147300.
- **Chưa thay**, chờ người dùng quyết định.

### U5. Đơn vị và nhóm (`data/interim/street_keys_p1.csv`, `results/w2/groups_p1.parquet`)
- **Đơn vị:** 1.945 tên đường gốc gom thành 1.931 khóa; **3.986 đơn vị** (đường × phường). **1.180 đơn vị ≥ 10 tin**, chứa 43.192 tin (83,9%). Đủ 47 phường.
- **Nhóm tài sản** (i, ii, iii): **49.955 nhóm**; 1.503 nhóm ≥ 2 tin (3.059 tin); nhóm lớn nhất 4 tin.
- **Nhóm đơn vị** (i, iv): **3.882 nhóm**; 93 nhóm gộp ≥ 2 đơn vị; nhóm lớn nhất 921 tin (5 đơn vị); **trải ≥ 2 phường: 0** (đúng kỳ vọng).
- **Liên kết (iv) không gộp thêm đơn vị nào** (riêng (iv): 3.986 nhóm = số đơn vị). Lý do: các cặp tên đường gõ sai có cùng mô tả đã bị quy tắc A gộp ở bước 7, nên trong `df_scope_p1` không còn cặp nào. Các đơn vị tách đôi vì gõ sai tên mà mô tả khác nhau vẫn còn, chưa đo.

### U6. Tập kiểm tra cuối (`W2/eval/lockbox_ids.csv`, `results/w2/protected_ids.csv`)
- **Tin được bảo vệ:** 1.016 id từ 30 nguồn: mẫu 150, holdout 40, và 28 file trong `results/w2/audit/` (mọi file `.txt`, các file `doc_tay_*.csv`, `m2_vao_mo_hinh.csv`; không tính 4 file danh sách toàn bộ). 475 id có trong `df_scope_p1`, thuộc 330 nhóm đơn vị không được chọn.
- **Tập khóa: 8.324 tin (16,2%)**, 909 nhóm đơn vị. Phần CV: **43.187 tin**.
- **Tỉ lệ nhà:** tập khóa 42,7%; toàn bộ 44,4%; phần CV 44,7%.
- **Theo tháng:** lệch so với toàn bộ tối đa 0,59 điểm % (09/2025: 9,85% so với 10,44%).
- **Theo phường:** tỉ lệ tập khóa nhỏ nhất 8,3%, trung vị 15,8%, lớn nhất **19,8%** (Thạch Thang, ≤ 20% đạt). Không phường nào có tỉ lệ 0.
- **Phường ít tin nhất ở phần CV:** Hòa Bắc 42 (khóa 6/48), Hòa Nhơn 66 (12/78), Hòa Phú 74 (7/81), Hòa Phong 90 (17/107), Hòa Phước 94 (20/114).
- **Vì sao 16,2% chứ không phải 15%:** làm đúng câu chữ PROTOCOL 1.8: thêm nhóm khi tổng của phường còn dưới 15%, chỉ bỏ qua nhóm làm vượt 20%. Nhóm cuối cùng của mỗi phường thường đẩy tổng lên 15–20%.
- **Rò rỉ còn lại:** 11 nhóm tài sản (23 tin) có tin ở cả tập khóa và phần CV, nối qua liên kết (ii) khác phường. PROTOCOL chọn tập khóa theo nhóm đơn vị nên không chặn.

### U7. Fold (`results/w2/folds_p1.parquet`; chỉ phần CV, tập khóa = −1)
| Kịch bản | Cột | Cỡ 5 fold | Lớn/nhỏ |
|---|---|---|---:|
| Đơn vị chưa thấy, seed 42 (chính) | `fold_don_vi_s42` | 8.620 / 8.626 / 8.696 / 8.622 / 8.623 | 1,009 |
| Đơn vị chưa thấy, seed 43 | `fold_don_vi_s43` | 8.625 / 8.663 / 8.645 / 8.624 / 8.630 | 1,005 |
| Đơn vị chưa thấy, seed 44 | `fold_don_vi_s44` | 8.597 / 8.598 / 8.755 / 8.595 / 8.642 | 1,019 |
| Đơn vị chưa thấy, seed 45 | `fold_don_vi_s45` | 8.666 / 8.683 / 8.617 / 8.600 / 8.621 | 1,010 |
| Đơn vị chưa thấy, seed 46 | `fold_don_vi_s46` | 8.666 / 8.634 / 8.627 / 8.631 / 8.629 | 1,005 |
| Ngẫu nhiên (theo nhóm tài sản) | `fold_ngau_nhien` | 8.638 / 8.638 / 8.637 / 8.637 / 8.637 | 1,000 |
| Phường chưa thấy (không xáo trộn) | `fold_phuong` | 8.655 / 8.625 / 8.616 / 8.616 / 8.675 | 1,007 |
| Tin tương lai | `fold_thoi_gian` | học 31.642 (đến 31/12/2025) / kiểm tra 11.545 (từ 01/01/2026) | — |

- **Assert đạt:**
  - mỗi nhóm đơn vị (cả 5 lần chia), nhóm tài sản, phường nằm gọn trong một fold;
  - tập khóa không giao phần CV;
  - không id bảo vệ nào nằm trong tập khóa.
- **Còn lại:** 19 nhóm tài sản (38 tin) trải ≥ 2 fold của kịch bản chính, cũng qua liên kết (ii).
- **Fold phường "không xáo trộn":** xếp phường lớn trước, đưa vào fold ít tin nhất (cùng cách với `GroupKFold` của sklearn).

### U8. Việc chưa làm, chờ duyệt
- PROTOCOL 1.1 yêu cầu chuyển `df_scope.parquet` cũ vào `archive/w2_archive/`; PROTOCOL 4.6 yêu cầu chuyển các script đọc `folds.parquet` cũ. **Chưa làm**, vì lệnh giai đoạn 1 là không sửa hay xóa file cũ, và `eval_lib.load_base()` cùng các script cũ vẫn đọc `df_scope.parquet`.
- Chưa tạo `tab_features` cho `df_scope_p1`, nên chưa có cờ `nghi_duong_rong`, `co_toa_can_ho` (giai đoạn 2).
- Ghi chú: tiêu đề "Điểm đáng ngờ còn lại (Tuần 2, cập nhật)" bên dưới bị xóa nhầm khi ghi mục T4 (12/11); đã khôi phục.

## V. Giai đoạn 2/4 của PROTOCOL bản 1: đặc trưng và dữ liệu vị trí cho df_scope_p1 (12/11/2026; chưa chạy mô hình; chờ duyệt)
- Không in, đọc hay phân tích riêng tin nào của tập kiểm tra cuối. Mọi mẫu đọc tay ở giai đoạn này lấy từ phần CV. Đặc trưng và hình tính trên toàn bộ `df_scope_p1`.
- Quyết định của người dùng về 5 điểm ở mục U: `decision_log.md` (12/11/2026, giai đoạn 2).

### V1. Hạ tầng (A)
- **`src/lib/features.py`:**
  - Danh sách cột của từng bậc: v0 (2 cột), v1 (9), v2 (24), v3 (26), v4 (79), v5 (150), kèm cờ dùng mức giá khu vực (`LADDER`).
  - `OSM_P1` (53 cột) và `SAT_P1` (71 cột) là danh sách cố định, sinh từ file dữ liệu _p1. Bỏ cột `dac_trung_muc_phuong` của bảng ảnh vì trùng tên và trùng nghĩa với cột cùng tên của OSM.
  - `QUALITY_FLAGS` (5 cờ) ghi rõ không là đầu vào, có assert chặn.
- **`src/lib/eval_lib.py`:**
  - `load_p1()` ghép `df_scope_p1`, `groups_p1`, `folds_p1`, `tab_features_p1`, `listing_location_p1`, `unit_xy_p1`, tùy chọn OSM và ảnh. Mỗi lần ghép có assert khớp id. Kết quả: 51.511 tin × 201 cột, đủ cột cho mọi bậc.
  - `cluster_p1` / `bootstrap_p1`: lấy mẫu lại theo nhóm đơn vị; riêng phường chưa thấy theo phường (PROTOCOL 1.10). Phần CV có 2.973 nhóm đơn vị và 47 phường.
  - `iter_folds_p1`: chỉ phần CV. `location_features_p1`: fold trong theo đúng nhóm của từng kịch bản.
  - `record_registry`: chỉ ghi thêm vào `results/w2/registry.csv`; mỗi dòng mang md5 của 7 file đầu vào và git commit.
  - `save_oof` / `read_oof`: ghi md5 cạnh file OOF; khi đọc, dừng nếu md5 của `df_scope_p1`, `folds_p1` hoặc `groups_p1` lệch.
  - Đã thử bằng file tạm: hai lần ghi registry ra 2 dòng; `read_oof` dừng đúng khi md5 lệch. Chưa có dòng registry thật nào.
- **Tọa độ đơn vị** tính một lần: `src/w2/p1_unit_xy.py` → `data/interim/unit_xy_p1.parquet`, cùng cách `step_summary.py`. Mức đơn vị 43.716 tin, mức phường 7.795 tin, không tin nào thiếu.
- **Chuyển vào `archive/w2_archive/`** (chỉ chuyển, không xóa):
  - `df_scope.parquet`, `results/w2/folds.parquet`;
  - `step_folds.py`, `step_baseline.py`, `step_osm_eval.py`, `step_sat_eval.py`, `step_summary.py`, `step_osm_robust.py`, `step_floorarea_sensitivity.py`, `fig_summary.py`.
  - `load_base()` và `load_folds()` cũ tự tìm file trong `archive/w2_archive/`. Chạy lại `p1_build_scope.py` sau khi chuyển: 4 file tầng 1 có md5 y hệt manifest.

### V2. Regex (B1; `src/lib/regex_extract.py`)
- **Quy tắc "m2"** theo bảng PROTOCOL 3.3.
- **Bỏ số khoảng cách:** số đứng sau "cách", "tới", "đến" trong cùng mệnh đề. Ranh giới mệnh đề là dấu câu, trừ dấu chấm/phẩy nằm giữa hai chữ số.
  - Thêm một ngoại lệ ngoài câu chữ PROTOCOL: "lên tới / lên đến" nghĩa là "tới mức", không phải khoảng cách.
- **Cờ `co_toa_can_ho`:** chỉ xét tiêu đề, bỏ cụm chỉ ý định ("xây / thích hợp / phù hợp …"), chỉ bật cho nhóm nhà. Lý do: quét cả mô tả thì bắt 3.852 tin Đất, và đọc 8 tin Đất thì 0/8 là tòa căn hộ (chữ ký môi giới, gợi ý công năng, "gần tòa căn hộ Masteri"). Kết quả: 1.924/22.860 tin nhà (8,42%).
- **Hai công tắc `RULE_M2`, `RULE_DIST`:** tắt cả hai thì ra đúng kết quả bản trước (có test).
- **Test: 79 đạt** = 47 test cũ + 2 test phụ cũ + 30 test mới. Trong 30 test mới, 24 lấy từ ca thật trong `results/w2/audit/` (có ghi id), 5 là câu dựng để kiểm ranh giới quy tắc, 1 kiểm công tắc.

### V3. Đặc trưng bảng (B2–B3; `src/w2/p1_tab_features.py` → `data/interim/tab_features_p1.parquet`)
- **Hợp nhất "nguồn đầu tiên hợp lệ":**
  - Cột gốc mặt tiền bị loại vì chiều sâu < 3 m: 35 tin; 11 tin chuyển sang regex hợp lệ, 24 tin thành trống.
  - Giá trị regex bị loại vì chiều sâu < 3 m: 0.
  - Quy tắc ×10: mặt tiền 4 tin, độ rộng đường 1 tin.
- **Cờ chất lượng:**
  - `nghi_duong_rong`: 283 tin (nguồn regex 163, cột gốc 120).
  - `nghi_can_ho`: 402 tin (Đất 325, Nhà 56, Shophouse 20, Biệt thự 1).
  - Đọc 10 tin `nghi_can_ho` ở phần CV (`results/w2/audit/p1_nghi_can_ho_doc.txt`): **0/10 là căn hộ chung cư.** 9 tin là đất hoặc nhà "gần chung cư Ori Garden / Ecohome" (chung cư chỉ là mốc vị trí); 1 tin là shophouse khối đế chung cư. Cờ này gần như toàn báo nhầm.
- **Tỉ lệ có giá trị** (%, cột gốc đã làm sạch → regex → hợp nhất; `results/w2/p1_fillrate.csv`):

| Đặc trưng | Nhà: gốc / regex / hợp nhất | Đất: gốc / regex / hợp nhất |
|---|---|---|
| Mặt tiền | 71,9 / 61,6 / 81,9 | 79,7 / 73,2 / 89,0 |
| Độ rộng đường | 18,4 / 47,6 / 56,4 | 38,0 / 62,8 / 74,6 |
| Số tầng | 31,7 / 81,3 / 86,1 | 0,2 / 6,7 / 6,8 |
| Phòng ngủ | 66,0 / 51,6 / 74,1 | 0,1 / 0,6 / 0,7 |
| Phòng tắm | 62,3 / 34,1 / 67,1 | 0,1 / 0,4 / 0,5 |

- **Thay đổi so với `tab_features.parquet` cũ** trên 50.389 tin chung (`results/w2/p1_tab_doi.csv`; từng giá trị: `results/w2/p1_tab_doi_tung_tin.csv`):

| Đặc trưng | Giá trị đổi | Do m2 | Do khoảng cách | Do chiều sâu < 3 m | Khác | Thành trống |
|---|---:|---:|---:|---:|---:|---:|
| Mặt tiền | 84 | 11 | 38 | 35 | 0 | 60 |
| Độ rộng đường | 93 | 30 | 63 | 0 | 0 | 76 |
| Số tầng, phòng ngủ, phòng tắm | 0 | | | | | |

  - "Khác" = 0 nghĩa là tắt các quy tắc mới thì tái hiện đúng bảng cũ, nên mọi thay đổi đều quy được về một quy tắc.

### V4. Regex trên mẫu kiểm (B4; `src/w2/p1_regex_check.py`; dung sai 0,1 m)
**Nhãn là nhãn LLM đọc văn bản, không phải nhãn người.** Mẫu 150 tin đã dùng để sửa regex nên số trên mẫu này lạc quan.

| Mẫu | Đặc trưng | Regex mới: tìm đúng / nhãn có | Khớp khi cả hai có |
|---|---|---|---|
| Holdout 40 | Mặt tiền | 31/31 (100%) | 100% |
| Holdout 40 | Độ rộng đường | 28/29 (96,6%) | 100% |
| Holdout 40 | Số tầng (nhà) | 22/24 (91,7%) | 95,7% |
| Holdout 40 | Phòng ngủ / phòng tắm (nhà) | 18/19 / 12/13 | 94,7% / 92,3% |
| Mẫu 150 | Mặt tiền | 97/103 (94,2%) | 100% |
| Mẫu 150 | Độ rộng đường | 82/83 (98,8%) | 100% |
| Mẫu 150 | Số tầng (nhà) | 55/57 (96,5%) | 96,5% |

- Bảng đủ (cả cột "hợp nhất p1"): `results/w2/holdout_check_p1.csv`, `results/w2/prelabel_check_p1.csv`. Các ca sai liệt kê trong `results/w2/log_p1_regex_check.txt`.
- Không ghi lại `data/labels/label_sample_prefill.csv`, vì nội dung không phụ thuộc regex.

### V5. Vị trí, OSM, ảnh (C)
- **C1 Gắn vị trí** (`src/w2/p1_location.py`, sinh từ `step_location.py`, chỉ đổi đầu vào/đầu ra):
  - Mức đường × phường **43.716 tin (84,9%)**, mức phường **7.795 (15,1%)**.
  - Theo lý do: exact 41.213, lệch xa 4.414, không khớp 3.377, giáp ranh 2.090, ref 413, đường số trùng tên 4.
  - 2.467 đơn vị có hình học, 6.357 điểm lấy mẫu.
  - **Đối chiếu với bản cũ** (`src/w2/p1_check_location.py`): 3.959 đơn vị chung **giống hệt** ở 15 cột khớp, hình học và tập điểm lấy mẫu. 50.389 tin chung có `unit_id`, mức vị trí, lý do giống hệt.
  - Bản mới thêm 4 đơn vị có hình học (8 điểm): Bạch Đằng | Phước Ninh, Bằng Lăng 4 | An Hải Nam, Phước Trường 4 | An Hải Bắc, Thanh Vinh 11 | Hòa Khánh Bắc.
- **C2 OSM** (`src/w2/p1_osm_features.py` → `data/interim/listing_osm_features_p1.parquet`):
  - Bộ nhớ đệm theo đơn vị, khóa md5 của (điểm + hình học + thuộc tính khớp + các file OSM, ranh giới phường), gieo từ kết quả cũ.
  - Lần đầu chỉ tính 4 đơn vị mới. Tính lại 20 đơn vị trúng bộ nhớ đệm để kiểm: khớp tuyệt đối (sai lệch 0).
  - Ở mức tin, đặc trưng của tin mức đơn vị giống hệt bản cũ. 7.100 tin mức phường có giá trị khác bản cũ, vì trung bình phường lấy trọng số theo số tin của `df_scope_p1`.
- **C3 Ảnh** (`src/w2/p1_sat_features.py` → `data/interim/sat/listing_sat_p1.parquet`; chỉ SSL4EO-S12, cửa sổ 2,24 km, cộng bộ chỉ số):
  - 23 chỉ số tại 6.349 điểm trùng bản cũ: giá trị trùng bản cũ.
  - Embedding: trúng bộ nhớ đệm 6.349 điểm, **chạy encoder cho 8 điểm mới**. 8 điểm cũ chạy lại khớp tuyệt đối.
  - **PCA 32 chiều khớp trên toàn bộ 6.357 điểm lấy mẫu của `df_scope_p1`**, kể cả điểm của đơn vị thuộc tập kiểm tra cuối. Cách này giống bản cũ; PCA không dùng y. Giữ 92,1% phương sai; 8 chiều đầu giữ 76,6%.

### V6. Hình và bảng dữ liệu (E; `src/w2/p1_figures.py`; số trong `results/w2/fig_p1_*.csv`)
- **`figures/fig_p1_funnel.png`:** 185.973 → 185.968 → 155.239 → 144.876 → 100.934 → 100.866 → 100.664 → 51.511.
  - **Kết luận:** hai bước làm mất nhiều nhất là bước 4, thiếu tên đường/phường (−43.942, 30,3%), và bước 7, khử trùng lặp (−49.153, 48,8%). Bước 7 cho thấy một tài sản thường được đăng nhiều lần. Hai bước lọc chất lượng mới (giá/m², diện tích sàn) chỉ bỏ 270 tin (0,27%), nên phễu giữ lại gần như mọi tin có giá thật.
- **`figures/fig_p1_price_dist.png`:** độ lệch thang gốc **2,61**, thang log **−0,71**; trung vị 85,7 triệu/m².
  - **Kết luận:** giá/m² lệch phải mạnh ở thang gốc; lấy log giảm độ lệch từ 2,61 còn −0,71. Đuôi trái của thang log là đất vườn, đất nông nghiệp Hòa Vang, mà ngưỡng tuyệt đối giữ lại (bộ lọc p1–p99 cũ cắt đi). Vì vậy độ lệch thang log âm hơn tập cũ (−0,33).
- **`figures/fig_p1_monthly.png`:** 4.734 tin (06/2025) đến 7.243 tin (03/2026); thấp nhất 3.034 tin (02/2026).
  - **Kết luận:** số tin dao động 3.000–7.300 mỗi tháng; thấp vào tháng 1–2/2026 (quanh Tết) và cao nhất tháng 3/2026. Phân bố theo tháng giống tập cũ (mỗi tháng tăng 1–2,5%), nên kịch bản tin tương lai không đổi tính chất.
- **`figures/fig_p1_fillrate.png`:** xem bảng V3.
  - **Kết luận:** regex là nguồn chính cho số tầng (nhà: 32% → 86%) và độ rộng đường (nhà: 18% → 56%; đất: 38% → 75%). Mặt tiền và số phòng chủ yếu có sẵn ở cột gốc. Với đất, số tầng và số phòng gần như không có, đúng bản chất.
- **`figures/fig_p1_variance.png`** (cùng cách R3, có trừ phần do ngẫu nhiên):
  - Quận **42,2%**, phường **19,6%**, đơn vị **14,2%**, còn lại **24,0%** (tập cũ: 38,3 / 21,1 / 16,0 / 24,7).
  - R² điều chỉnh khi thêm lần lượt: kiểm soát 0,0629 → quận 0,4581 → phường 0,6420 → đường 0,7623 → đường × phường **0,7750** (tập cũ 0,7728).
  - **Kết luận:** sau khi kiểm soát diện tích và loại hình, ba cấp vị trí giải thích khoảng 76% phương sai của ln(giá/m²); riêng đơn vị đường × phường thêm 14 điểm % sau khi đã biết phường. Đó là lý do chọn đơn vị đường × phường làm đơn vị phân tích. Phần quận tăng so với tập cũ (38,3% → 42,2%), nhiều khả năng vì tập mới thêm 409 tin Hòa Vang giá thấp (chưa tách riêng để kiểm).
- **`figures/fig_p1_corr_house.png`, `figures/fig_p1_corr_land.png`** (Spearman trên đường chéo, Pearson dưới, n từng ô; cột gốc đã làm sạch, mặt tiền làm chiều sâu < 3 m coi là trống):
  - Nhà, ln diện tích – ln mặt tiền: Pearson 0,70 / Spearman 0,61 (n = 16.418).
  - Đất, cùng cặp: 0,85 / 0,81 (n = 22.831).
  - Nhà, số tầng – ln giá/m²: 0,57 / 0,52.
  - **Kết luận:** diện tích và mặt tiền trùng thông tin mạnh ở đất, vừa phải ở nhà. Mặt tiền/√diện tích gần như độc lập với diện tích ở nhà (Spearman −0,08), nên giữ dạng tỉ lệ này. Số tầng là biến liên hệ với giá/m² mạnh nhất ở nhà.
- **`figures/fig_p1_corr_gap.png`:**
  - Phòng ngủ – phòng tắm (nhà): Pearson 0,93, Spearman 0,79 (n = 14.010).
  - ln diện tích – ln độ rộng đường (nhà): 0,44 và 0,55 (n = 4.211).
  - **Hệ số góc ln(mặt tiền) theo ln(diện tích)** (`fig_p1_corr_slope.csv`): nhà **0,529** [0,521; 0,538], n = 16.418; đất **0,681** [0,676; 0,687], n = 22.831.
  - **Kết luận:** như mục S, Pearson của số phòng bị kéo lên bởi số ít tin có rất nhiều phòng. Độ rộng đường tăng theo bậc nên quan hệ đơn điệu mà không tuyến tính. Nhà có hệ số góc gần 0,5 (mặt tiền tỉ lệ với √diện tích); đất 0,68 (lô lớn rộng ngang hơn tương đối).
- **`figures/fig_p1_units_map.png`:** 2.467 đơn vị có hình học (khớp tên 2.001 đơn vị / 41.213 tin; giáp ranh 447 / 2.090; ref 19 / 413).
  - **Kết luận:** đơn vị có hình học phủ dày khu trung tâm (Hải Châu, Thanh Khê, Sơn Trà, Ngũ Hành Sơn); Hòa Vang chủ yếu chỉ có quốc lộ, tỉnh lộ (khớp theo ref). Tin mức phường (15,1%) có tọa độ là trung bình phường, nên đặc trưng OSM và ảnh của nhóm này thô hơn.

### V7. Đối chiếu số tuần 1 (df_scope cũ) với số mới (nguồn cho mục "Đính chính" báo cáo tuần 2)
- **Cách làm:** mọi số "tuần 1" được tính lại bằng chính code tính số mới, chạy trên `archive/w2_archive/df_scope.parquet`. Code phân rã phương sai và VIF tái hiện đúng `results/w1/r1_r3_results.json` và `results/w1/r5_results.json`.
- Bảng đủ 110 dòng: `results/w2/p1_doi_chieu_tuan1.csv`.

| Nhóm | Chỉ số | Tuần 1 (df_scope cũ) | Mới (df_scope_p1) |
|---|---|---:|---:|
| Phễu | Bước 5 (giá/m²) | p1–p99 theo loại: còn 98.920 | [0,5; 1.500]: còn 100.866 |
| Phễu | Bước 6 mới (diện tích sàn) | — | còn 100.664 (−202) |
| Phễu | Số tin cuối | 50.537 | 51.511 |
| Số tin | Nhà / Đất | 22.514 / 28.023 | 22.860 / 28.651 |
| Giá/m² | Độ lệch thang gốc / log | 1,428 / −0,325 | 2,608 / −0,705 |
| Giá/m² | Trung vị (triệu/m²) | 85,87 | 85,71 |
| Đơn vị (cách R3) | Số đơn vị / đơn vị ≥ 10 tin | 3.967 / 1.168 | 3.991 / 1.182 |
| R² điều chỉnh | Kiểm soát / + quận / + phường / + đường / + đường × phường | 0,0781 / 0,4309 / 0,6252 / 0,7583 / 0,7728 | 0,0629 / 0,4581 / 0,6420 / 0,7623 / 0,7750 |
| Phân rã phương sai (%) | Quận / phường / đơn vị / còn lại | 38,3 / 21,1 / 16,0 / 24,7 | 42,2 / 19,6 / 14,2 / 24,0 |
| Có giá trị, cột gốc thô (cách R5, %) | Nhà: mặt tiền / đường / tầng / ngủ / tắm | 71,9 / 18,6 / 32,0 / 66,4 / 62,7 | 72,0 / 18,5 / 31,8 / 66,1 / 62,4 |
| Có giá trị, cột gốc thô (cách R5, %) | Đất: mặt tiền / đường | 79,6 / 37,9 | 79,8 / 38,0 |
| Có giá trị, hợp nhất (%) | Nhà: mặt tiền / đường / tầng | 82,1 / 56,9 / 86,3 | 81,9 / 56,4 / 86,1 |
| Có giá trị, hợp nhất (%) | Đất: mặt tiền / đường | 89,0 / 74,8 | 89,0 / 74,6 |
| Tương quan (mục S) | Nhà ln diện tích – ln mặt tiền (P / S) | 0,673 / 0,598 | 0,703 / 0,611 |
| Tương quan (mục S) | Nhà ln diện tích – ln(mặt tiền/√diện tích) | 0,030 / −0,089 | 0,055 / −0,075 |
| Tương quan (mục S) | Đất ln diện tích – ln mặt tiền | 0,852 / 0,801 | 0,854 / 0,805 |
| Tương quan (mục S) | Đất ln diện tích – ln(mặt tiền/√diện tích) | 0,408 / 0,382 | 0,401 / 0,386 |
| Tương quan (mục S) | Nhà phòng ngủ – phòng tắm | 0,928 / 0,784 | 0,928 / 0,786 |
| Tương quan (mục S) | Hệ số góc ln mặt tiền ~ ln diện tích (nhà / đất) | 0,517 / 0,689 | 0,529 / 0,681 |
| VIF (cách R5, cột gốc thô) | Nhà bộ A (ln dt, ln mt, ln đường), n | 2,29 / 2,10 / 1,21; n 3.738 | 2,24 / 2,07 / 1,20; n 3.780 |
| VIF (cách R5) | Nhà bộ B (ln dt, mt/√dt, ln đường) | 1,21 / 1,01 / 1,22 | 1,20 / 1,01 / 1,20 |
| VIF (cách R5) | Đất bộ A, n | 4,05 / 3,85 / 1,16; n 9.835 | 4,01 / 3,85 / 1,14; n 10.091 |
| VIF (cách R5) | Đất bộ B | 1,31 / 1,14 / 1,16 | 1,29 / 1,15 / 1,14 |
| Gắn vị trí | Mức đường × phường / mức phường (%) | 85,2 / 14,8 | 84,9 / 15,1 |
| Gắn vị trí | Đơn vị có hình học / điểm lấy mẫu | 2.463 / 6.349 | 2.467 / 6.357 |

- **Kết luận cho mục "Đính chính":** các kết luận định tính của tuần 1 giữ nguyên, gồm:
  - vị trí giải thích phần lớn phương sai;
  - đơn vị đường × phường thêm khoảng 14–16 điểm % sau khi đã biết phường;
  - mặt tiền/√diện tích gần như hết trùng với diện tích ở nhà;
  - VIF thấp khi dùng tỉ lệ này.

  Số thay đổi nhiều nhất là tỉ trọng quận (38,3% → 42,2%) và độ lệch thang log (−0,33 → −0,71). Nhiều khả năng do phễu mới giữ lại đất giá thấp ở Hòa Vang; chưa tách riêng để kiểm.

### V8. Còn để giai đoạn sau
- Cờ `nghi_can_ho` theo định nghĩa hiện tại báo nhầm 10/10 trong mẫu đọc. Cần định nghĩa lại hoặc bỏ (chỉ là cờ chất lượng, không vào mô hình).
- `results/w2/registry.csv` chưa có dòng nào, vì chưa chạy mô hình.

## W. Giai đoạn 3/4 của PROTOCOL bản 1: thang v0–v5 (12/11/2026; chỉ phần CV; chờ duyệt)
- Mọi mô hình học và dự đoán chỉ trên phần CV (43.187 tin). Không dự đoán, không xem sai số, không đọc tin nào của tập kiểm tra cuối. Script có assert chặn.
- **Script:**
  - chạy mô hình: `src/w2/p1_ladder.py`, commit `p1_tang3_truoc_chay` (d807fc6);
  - so sánh, luật, hình: `src/w2/p1_ladder_report.py`, đọc OOF bằng `read_oof` có kiểm md5.
- **Log:** `results/w2/log_p1_ladder.txt`, `results/w2/log_p1_ladder_report.txt`.
- **Sổ kết quả `results/w2/registry.csv`: 70 dòng.** Gồm 48 dòng thang (6 bậc × 8 lần chia), 8 dòng phụ, 14 phép thử mô tả. OOF ở `results/w2/oof_p1/`, mỗi file kèm md5.

### W0. Kiểm trước khi chạy (bước 0; commit `p1_truoc_tang3`)
- **`co_toa_can_ho`:** đọc 10 tin nhà có cờ = 1 ở phần CV (seed 42, pool 1.629 tin; `results/w2/audit/p1_toa_can_ho_doc.txt`).
  - **10/10 đúng là tòa nhà cho thuê theo phòng / căn hộ dịch vụ.** Luật đặt trước là ≥ 7/10 thì giữ, nên **giữ cờ trong v2**.
- **Cột ảnh** (`results/w2/log_p1_sat_cols.txt`): 71 cột chia 5 nhóm:
  - 19 chỉ số phổ Sentinel-2;
  - 4 địa hình;
  - 32 thành phần PCA (trung bình các điểm của đơn vị, `pcXX_tb`);
  - 8 độ lệch chuẩn (`pc00_dl`…`pc07_dl`);
  - 8 giá trị nhỏ nhất (`pc00_min`…`pc07_min`) của 8 thành phần PCA đầu.
  - **Giữ 55 cột** (23 chỉ số + 32 PCA). **Bỏ 16 cột** `_dl`, `_min` vì nằm ngoài biến thể đã khai báo. v5 còn 134 cột.
- `nghi_can_ho` đã bỏ khỏi `QUALITY_FLAGS` (quyết định người dùng).

### W1. Cấu hình (giữ như `archive/w2_archive/step_baseline.py`, in ở đầu log)
- **v0:** hồi quy tuyến tính ln diện tích × loại hình. Không có mức giá khu vực.
- **v1–v5:** LightGBM, `n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=42`.
- **Mức giá khu vực:** 4 cột (`te_quan`, `te_phuong`, `te_unit`, `n_unit_train`), do `LocationEncoder` cũ tính chỉ trên tập học của fold.
  - Giá trị cho tin học lấy từ fold trong, chia theo nhóm của kịch bản: nhóm đơn vị, phường, hoặc nhóm tài sản.
- **Dòng phụ OSM hai bước:** bước 2 dùng tham số của M8 cũ (`n_estimators=250, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.7, colsample_bytree=0.5, reg_lambda=5`).

### W2. R² theo bậc và kịch bản (KTC 95%, bootstrap 1.000 lần; `results/w2/p1_ladder_r2.csv`)
| Bậc | Đơn vị chưa thấy, s42 (n 43.187) | Ngẫu nhiên (n 43.187) | Phường chưa thấy (n 43.187) | Tin tương lai (n 11.545) |
|---|---|---|---|---|
| v0 tuyến tính | 0,0523 [0,0359; 0,0636] | 0,0603 [0,0425; 0,0721] | 0,0234 [−0,0987; 0,0537] | 0,0206 [−0,0306; 0,0563] |
| v1 cột gốc + mức giá khu vực | 0,7260 [0,6949; 0,7512] | 0,8330 [0,8138; 0,8491] | 0,2220 [−0,0903; 0,5480] | 0,8292 [0,8028; 0,8506] |
| v2 + regex, cờ, hướng | 0,7908 [0,7664; 0,8100] | 0,8691 [0,8545; 0,8822] | 0,3615 [0,0867; 0,6543] | 0,8697 [0,8494; 0,8861] |
| v3 + tọa độ | 0,8232 [0,8034; 0,8404] | 0,8736 [0,8597; 0,8863] | 0,7334 [0,6475; 0,7952] | 0,8714 [0,8515; 0,8876] |
| v4 + OSM | **0,8357** [0,8167; 0,8517] | 0,8784 [0,8649; 0,8904] | 0,8080 [0,7463; 0,8427] | 0,8738 [0,8547; 0,8900] |
| v5 + ảnh | 0,8345 [0,8152; 0,8509] | 0,8795 [0,8661; 0,8915] | 0,8013 [0,7266; 0,8421] | 0,8749 [0,8560; 0,8910] |

- **R² của 5 lần chia kịch bản chính (s42–s46):**
  - v1: 0,7195–0,7265
  - v2: 0,7876–0,7938
  - v3: 0,8199–0,8232
  - v4: 0,8324–0,8357
  - v5: 0,8335–0,8356

### W3. Luật giữ/bỏ (PROTOCOL 2.2; `results/w2/p1_ladder_luat.csv`, `results/w2/p1_ladder_delta.csv`)
- **Luật:**
  - (a) KTC 95% của ΔR² ở s42 nằm trên 0;
  - (b) ΔR² > 0 ở ≥ 4/5 lần chia;
  - (c) chỉ v5: ΔR² trung bình 5 lần chia ≥ 0,005.

| Bậc | ΔR² s42 [KTC 95%] | (a) | ΔR² 5 lần chia (s42…s46) | (b) | (c) | **Kết luận** |
|---|---|---|---|---|---|---|
| v1 − v0 | +0,6737 [+0,6447; +0,7022] | đạt | +0,6737; +0,6844; +0,6718; +0,6722; +0,6727 | 5/5 | — | **GIỮ** |
| v2 − v1 | +0,0649 [+0,0571; +0,0747] | đạt | +0,0649; +0,0673; +0,0681; +0,0689; +0,0659 | 5/5 | — | **GIỮ** |
| v3 − v2 | +0,0324 [+0,0257; +0,0404] | đạt | +0,0324; +0,0278; +0,0323; +0,0310; +0,0307 | 5/5 | — | **GIỮ** |
| v4 − v3 | +0,0124 [+0,0076; +0,0173] | đạt | +0,0124; +0,0110; +0,0125; +0,0110; +0,0143 | 5/5 | — | **GIỮ** |
| v5 − v4 | −0,0011 [−0,0046; +0,0014] | không | −0,0011; +0,0015; +0,0015; +0,00004; +0,0003 | 4/5 | TB +0,0004 < 0,005: không | **BỎ** |

- **v5 qua luật (b) chỉ nhờ s45 = +0,00004.** v5 không qua (a) và (c), nên kết luận không đổi. Theo khai báo, v5 vẫn chạy chồng lên v4.
- **Kịch bản phụ** (ΔR² [KTC 95%]; phường chưa thấy lấy mẫu lại theo phường):

| Bậc | Ngẫu nhiên | Phường chưa thấy | Tin tương lai |
|---|---|---|---|
| v1 − v0 | +0,7727 [+0,7513; +0,7944] | +0,1986 [−0,0351; +0,5349] | +0,8086 [+0,7673; +0,8590] |
| v2 − v1 | +0,0360 [+0,0314; +0,0420] | +0,1395 [+0,0919; +0,1900] | +0,0405 [+0,0337; +0,0482] |
| v3 − v2 | +0,0045 [+0,0036; +0,0055] | +0,3718 [+0,1111; +0,6006] | +0,0017 [−0,0005; +0,0041] |
| v4 − v3 | +0,0048 [+0,0040; +0,0059] | +0,0747 [+0,0227; +0,1462] | +0,0024 [+0,0008; +0,0040] |
| v5 − v4 | +0,0011 [+0,0006; +0,0016] | −0,0068 [−0,0314; +0,0075] | +0,0011 [−0,0000; +0,0023] |

  - Không kịch bản phụ nào có KTC nằm hẳn dưới 0.
  - Ảnh có ΔR² dương chắc chắn ở kịch bản ngẫu nhiên (+0,0011), nhưng quá nhỏ.
- **Hệ quả theo PROTOCOL 2.1:** bậc cuối được giữ là **v4**. v6 (tinh chỉnh) sẽ dựng trên v4.

### W4. MdAPE và kết quả theo loại hình (`results/w2/p1_ladder_mdape.csv`, `results/w2/p1_ladder_theo_loai.csv`)
| Bậc | Đơn vị chưa thấy s42 | TB 5 lần chia | Ngẫu nhiên | Phường chưa thấy | Tin tương lai |
|---|---:|---:|---:|---:|---:|
| v0 | 41,40% | 41,38% | 41,15% | 42,09% | 39,38% |
| v1 | 20,59% | 20,74% | 13,87% | 36,35% | 14,81% |
| v2 | 17,16% | 17,26% | 12,06% | 31,26% | 12,70% |
| v3 | 14,90% | 14,99% | 11,66% | 20,00% | 12,55% |
| v4 | 13,99% | 14,02% | 11,20% | 16,07% | 12,29% |
| v5 | 13,90% | 13,94% | 11,06% | 15,92% | 12,21% |

- **Theo loại hình, đơn vị chưa thấy s42.** R² tính với trung bình riêng của từng nhóm nên thấp hơn R² chung.

| Nhóm (n) | R² v1 → v2 → v3 → v4 → v5 | MdAPE v1 → v5 |
|---|---|---|
| Nhà, gồm biệt thự (18.476) | 0,605 → 0,735 → 0,762 → 0,775 → 0,773 | 20,5 → 15,8 → 14,5 → 13,8 → 13,8% |
| Đất (23.881) | 0,764 → 0,805 → 0,841 → 0,854 → 0,854 | 20,5 → 18,0 → 15,1 → 13,9 → 13,8% |
| Shophouse (830) | 0,226 → 0,258 → 0,434 → 0,457 → 0,404 | 26,3 → 26,1 → 21,8 → 24,1 → 24,9% |

- **Shophouse dự đoán kém hơn hẳn.** R² dưới 0,46, và MdAPE tăng lại ở v4, v5. n nhỏ (830), nên mô hình chung cho cả ba loại không học riêng được.

### W5. Dòng phụ (không phải bậc; `results/w2/p1_ladder_phu.csv`)
| Dòng | Kịch bản | R² [KTC 95%] | MdAPE | So với v3 | So với v4 |
|---|---|---|---:|---|---|
| (a) v3 rồi OSM theo phần dư (hai bước, như paper) | Đơn vị chưa thấy s42 | 0,8286 [0,8094; 0,8452] | 14,59% | +0,0053 [+0,0019; +0,0090] | −0,0071 [−0,0113; −0,0030] |
| | Ngẫu nhiên | 0,8749 [0,8610; 0,8875] | 11,50% | +0,0013 [+0,0010; +0,0016] | −0,0036 [−0,0044; −0,0028] |
| | Phường chưa thấy | 0,7355 [0,6565; 0,7828] | 20,08% | +0,0021 [−0,0511; +0,0621] | −0,0725 [−0,1019; −0,0452] |
| | Tin tương lai | 0,8713 [0,8516; 0,8876] | 12,48% | −0,0001 [−0,0008; +0,0006] | −0,0025 [−0,0041; −0,0011] |
| (b) Bảng + tọa độ, không mức giá khu vực | Đơn vị chưa thấy s42 | 0,8228 [0,8034; 0,8395] | 14,78% | −0,0004 [−0,0045; +0,0031] | |
| | Ngẫu nhiên | 0,8590 [0,8436; 0,8722] | 12,78% | −0,0145 [−0,0176; −0,0119] | |
| | Phường chưa thấy | 0,7357 [0,6245; 0,7963] | 18,55% | +0,0023 [−0,1107; +0,0963] | |
| | Tin tương lai | 0,8588 [0,8383; 0,8751] | 13,40% | −0,0125 [−0,0172; −0,0085] | |

- **(a) Cách hai bước kém cách đưa OSM thẳng vào mô hình (v4) ở cả bốn kịch bản**, KTC nằm hẳn dưới 0. Đúng như lý do chọn ở PROTOCOL 2.1.
- **(b) Khi đơn vị chưa thấy, mức giá khu vực không thêm gì so với tọa độ** (−0,0004). Mức giá khu vực chỉ giúp khi mô hình đã thấy giá của đoạn đường (ngẫu nhiên, tin tương lai: +0,013 đến +0,015).

### W6. Phép thử mô tả (tầng 3, không dùng để quyết định; đơn vị chưa thấy, s42; `results/w2/fig_p1_groups.csv`)
| Bỏ khỏi v2 | ΔR² [KTC 95%] | | Thêm một nhóm OSM vào v3 (số cột) | ΔR² [KTC 95%] |
|---|---|---|---|---|
| Cờ từ mô tả (13 cờ, không tính cờ tòa căn hộ) | −0,0264 [−0,0314; −0,0220] | | Đường: cấp, mật độ, chiều dài (5) | +0,0038 [−0,0005; +0,0084] |
| Độ rộng đường | −0,0251 [−0,0301; −0,0203] | | Tiện ích (20) | +0,0028 [−0,0009; +0,0070] |
| Tháng đăng | −0,0145 [−0,0174; −0,0121] | | Sử dụng đất (4) | −0,0000 [−0,0029; +0,0025] |
| Số tầng | −0,0098 [−0,0135; −0,0069] | | Khoảng cách (15) | −0,0001 [−0,0047; +0,0039] |
| Mặt tiền | −0,0064 [−0,0088; −0,0041] | | Phường: diện tích, mật độ dân số (3) | −0,0002 [−0,0027; +0,0018] |
| Phòng ngủ + phòng tắm | −0,0003 [−0,0014; +0,0008] | | Công trình (6) | −0,0030 [−0,0070; +0,0010] |
| Hướng nhà | +0,0009 [−0,0003; +0,0022] | | | |
| **Cờ tòa căn hộ** | **+0,0017 [+0,0007; +0,0028]** | | | |

- **Bỏ cờ tòa căn hộ thì R² tăng**, KTC nằm trên 0, dù đọc tay 10/10 tin có cờ là đúng.
  - Cờ đúng nghĩa nhưng có thể làm mô hình chia nhánh kém khi dự đoán ở đơn vị chưa thấy. Chưa kiểm nguyên nhân.
  - Đây là phép thử mô tả, nên không tự bỏ cờ. Cần người dùng quyết.
- **Từng nhóm OSM riêng lẻ không có KTC loại trừ 0**, nhưng cả 53 cột cùng lúc thêm +0,0124 (v4 − v3).
  - Có thể thông tin OSM nằm rải trên nhiều nhóm và các nhóm thay thế nhau một phần. Chưa kiểm.
  - Khác bản cũ: bản cũ thêm từng nhóm vào M6 *không có tọa độ*, nên từng nhóm thêm +0,005 đến +0,038.

### W7. Hình (PNG 220 dpi; số trong `results/w2/fig_p1_*.csv`)
- **`figures/fig_p1_ladder.png`** (`fig_p1_ladder.csv`): R² và KTC 95% theo bậc, bốn kịch bản.
  - **Kết luận:**
    - Ở kịch bản chính, R² tăng từ 0,052 (v0) lên 0,726 (v1), 0,791 (v2), 0,823 (v3), 0,836 (v4), rồi dừng ở 0,835 (v5).
    - Ở kịch bản ngẫu nhiên và tin tương lai, R² đã đạt khoảng 0,87 từ v2, vì mô hình đã thấy giá của chính đoạn đường; tọa độ, OSM và ảnh thêm dưới 0,005 mỗi bậc.
    - Phường chưa thấy là nơi tọa độ và OSM có ích nhất (0,36 → 0,73 → 0,81), nhưng khoảng tin cậy rộng vì chỉ có 47 phường.
- **`figures/fig_p1_delta.png`** (`fig_p1_delta.csv`): ΔR² từng bậc ở kịch bản chính, 5 lần chia và KTC của s42.
  - **Kết luận:**
    - Bốn bậc v1–v4 đều qua luật: KTC của s42 nằm trên 0, và ΔR² dương ở 5/5 lần chia. Mức tăng giảm dần: 0,065 → 0,032 → 0,012.
    - Ảnh Sentinel-2 (v5) cho −0,0011 [−0,0046; +0,0014] ở s42 và trung bình +0,0004, dưới ngưỡng 0,005, nên bỏ.
    - Độ dao động giữa 5 lần chia nhỏ hơn nhiều so với bề rộng khoảng tin cậy của s42, nên kết luận không phụ thuộc cách chia. Riêng v5, hai lần chia (s43, s44) vượt nhẹ cận trên.
- **`figures/fig_p1_groups.png`** (`fig_p1_groups.csv`): phép thử mô tả.
  - **Kết luận:**
    - Trong v2, cờ từ mô tả và độ rộng đường đóng góp nhiều nhất (bỏ đi mất 0,026 và 0,025). Tiếp theo là tháng đăng, số tầng, mặt tiền. Số phòng và hướng nhà gần như không thêm gì.
    - Bỏ cờ tòa căn hộ làm R² tăng 0,0017.
    - Thêm riêng từng nhóm OSM vào v3, không nhóm nào chắc chắn có ích, dù cả nhóm OSM cùng lúc thêm 0,012.

### W8. Đối chiếu kết quả cũ và mới (`results/w2/p1_doi_chieu_M.csv`)
**Hai bên khác dữ liệu và khác fold, nên chỉ so được chiều và độ lớn tương đối, không so được mức R².**
- **Cũ:** `df_scope` cũ, 50.537 tin, "đường chưa thấy" (GroupKFold theo `unit_cv`).
- **Mới:** phần CV của `df_scope_p1`, 43.187 tin, "đơn vị chưa thấy" theo nhóm đơn vị (có nối liên kết), lần chia s42.

| Cũ (đường chưa thấy) | R² [KTC] | MdAPE | Mới (đơn vị chưa thấy s42) | R² [KTC] | MdAPE |
|---|---|---:|---|---|---:|
| M0 diện tích + loại hình | 0,0717 [0,0550; 0,0851] | 40,38% | v0 | 0,0523 [0,0359; 0,0636] | 41,40% |
| M1 + mức giá quận (tuyến tính) | 0,4191 [0,3772; 0,4544] | 31,94% | không còn trong thang | | |
| M2 + mức giá phường (tuyến tính) | 0,5862 [0,5491; 0,6179] | 25,78% | không còn trong thang | | |
| M3 + mức giá đơn vị (tuyến tính) | 0,5862 [0,5491; 0,6179] | 25,78% | không còn trong thang | | |
| M4 bảng, không vị trí | 0,4999 [0,4804; 0,5172] | 26,09% | không còn trong thang | | |
| M5 cột gốc + vị trí | 0,7193 [0,6940; 0,7405] | 19,77% | v1 | 0,7260 [0,6949; 0,7512] | 20,59% |
| M6 gốc + regex + vị trí | 0,7971 [0,7781; 0,8125] | 16,19% | v2 (thêm cờ tòa căn hộ, regex mới) | 0,7908 [0,7664; 0,8100] | 17,16% |
| M6 + tọa độ | 0,8297 [0,8141; 0,8432] | 14,00% | v3 | 0,8232 [0,8034; 0,8404] | 14,90% |
| M7 = M6 + OSM (không tọa độ) | 0,8418 [0,8269; 0,8546] | 13,14% | không có bậc tương ứng | | |
| M6 + OSM + tọa độ | 0,8419 [0,8269; 0,8548] | 13,27% | v4 | 0,8357 [0,8167; 0,8517] | 13,99% |
| M7 + ảnh SSL4EO 2,24 km (71 cột, không tọa độ) | 0,8415 [0,8256; 0,8549] | 13,19% | v5 (55 cột ảnh, có tọa độ) | 0,8345 [0,8152; 0,8509] | 13,90% |
| M8 M6 rồi OSM theo phần dư | 0,8214 [0,8044; 0,8358] | 14,66% | phụ (a): v3 rồi OSM theo phần dư | 0,8286 [0,8094; 0,8452] | 14,59% |
| M9 bảng + OSM, không mức giá | 0,8395 [0,8232; 0,8532] | 13,30% | không chạy lại | | |
| Bảng + tọa độ, không mức giá | 0,8310 [0,8162; 0,8442] | 13,81% | phụ (b) | 0,8228 [0,8034; 0,8395] | 14,78% |

- **Chiều giống nhau ở mọi bước:**
  - regex và cờ thêm khoảng 0,065–0,078 (cũ +0,0778, mới +0,0649);
  - tọa độ thêm khoảng 0,03 (cũ +0,033, mới +0,032);
  - OSM trên nền tọa độ thêm khoảng 0,012 (cũ +0,0122 [+0,0074; +0,0173], mới +0,0124 [+0,0076; +0,0173]);
  - ảnh không thêm gì;
  - cách hai bước kém cách đưa thẳng.
- **Mức R² mới thấp hơn cũ 0,006–0,008 ở v2–v5, và cao hơn 0,007 ở v1.** Chưa tách được phần do dữ liệu, phần do fold (nhóm đơn vị nối liên kết làm fold khó hơn) và phần do tập học nhỏ hơn 15%.

### W9. Cần người dùng quyết trước giai đoạn 4
1. **Cờ `co_toa_can_ho`:** bỏ khỏi v2 thì R² tăng +0,0017 [+0,0007; +0,0028] (phép thử mô tả, một lần chia). Theo PROTOCOL, phép thử tầng 3 không dùng để quyết định. Giữ cờ như khai báo, hay đổi ở tầng 3 (khi đó phải chạy lại v2–v5)?
2. **v6 dựng trên v4.** Cần chốt trước ngân sách tinh chỉnh (số cấu hình, vùng tham số; PROTOCOL 2.3).
3. **Shophouse (n 830) dự đoán kém** (R² 0,40–0,46 ở v4–v5). Báo riêng như giới hạn, hay xử lý ở tầng 3?
4. **Sổ kết quả:** 59/70 dòng có `git_commit` mang hậu tố `+sua_chua_commit`.
   - Nguyên nhân: trong lúc chạy, file `src/w2/p1_ladder_report.py` mới được tạo mà chưa commit. Hàm `git_commit()` coi cả file .py chưa theo dõi là "có sửa".
   - Code đã chạy (`p1_ladder.py`, `eval_lib.py`, `features.py`) không khác commit d807fc6 (`git diff` rỗng).
   - Sổ chỉ ghi thêm nên không sửa. Có thể đổi `git_commit()` để bỏ qua file chưa theo dõi.

## X. Giai đoạn 4/4 của PROTOCOL bản 1: v6, phân tích lỗi, gói bằng chứng (12/11/2026; chỉ phần CV; chờ duyệt)
- Mọi mô hình học và dự đoán chỉ trên phần CV. Không dự đoán, không xem sai số, không đọc tin nào của tập kiểm tra cuối.
- **Script:**
  - `src/lib/p1_model_lib.py` (hàm dùng chung);
  - `src/w2/p1_v6.py` (chế độ khai báo / tìm / chọn / thử);
  - `src/w2/p1_v6_report.py` (bảng, hình, không chạy mô hình).
- **Log:** `results/w2/log_p1_v6.txt`, `results/w2/log_p1_v6_report.txt`.
- **Sổ kết quả `results/w2/registry.csv`: 132 dòng** (giai đoạn 4 thêm 62). 62 dòng mới không dòng nào mang hậu tố `+sua_chua_commit`.
- **Commit:**
  - `p1_tang4_A` (d5a0987): sửa `git_commit()`;
  - `p1_tang4_khai_bao_v6` (37db43c): khai báo không gian và 40 cấu hình, **trước khi chạy**.

### X0. Sửa `git_commit()` (bước A)
- Thêm `--untracked-files=no`: file .py chưa theo dõi không còn làm thêm hậu tố.
- Test trong kho git tạm (`src/w2/p1_test_git_commit.py`): 4/4 đạt.
- 59 dòng cũ giữ nguyên.

### X1. Tinh chỉnh v6 (bước B; PROTOCOL 2.3)
- **Tìm ngẫu nhiên 40 cấu hình** trong 2.592 tổ hợp, seed 42; 16 cấu hình có cờ tòa căn hộ, 24 không. Chọn theo R² ở đơn vị chưa thấy, lần chia s42 (`results/w2/p1_v6_tim.csv`).
  - **24/40 cấu hình vượt v4** (R² 0,8357).
  - Cấu hình kém nhất là 15 lá với `min_child_samples` 300 (0,8248). 10 cấu hình đứng đầu đều có 63–127 lá; cả 6 cấu hình 15 lá đều kém v4.
  - R² trung bình: có cờ 0,8368, không cờ 0,8347 (chỉ là mô tả).
- **Cấu hình được chọn: `v6_thu_24`.**
  - learning_rate 0,01, 2.000 cây, 63 lá, min_child_samples 30, subsample 0,7, colsample_bytree 0,8, reg_lambda 1, **có cờ tòa căn hộ**.
  - R² s42 0,8410. Cấu hình thứ hai `v6_thu_06` (127 lá, không cờ) đạt 0,8409, gần như bằng.
  - Chạy lại cấu hình được chọn ra đúng OOF lúc tìm (assert).
- **Luật 2.2 cho v6 − v4** (`results/w2/p1_v6_chon.json`, `results/w2/p1_v6_ket_qua.csv`):

| Lần chia / kịch bản | v4 R² [KTC 95%] | v6 R² [KTC 95%] | ΔR² [KTC 95%] | MdAPE v4 → v6 |
|---|---|---|---|---|
| Đơn vị chưa thấy s42 (dùng để chọn) | 0,8357 [0,8167; 0,8517] | **0,8410** [0,8217; 0,8574] | **+0,0053 [+0,0034; +0,0074]** | 13,99% → 13,38% |
| s43 | 0,8326 | 0,8384 | +0,0058 [+0,0036; +0,0085] | 14,21% → 13,49% |
| s44 | 0,8324 | 0,8381 | +0,0057 [+0,0038; +0,0075] | 14,12% → 13,53% |
| s45 | 0,8334 | 0,8387 | +0,0053 [+0,0035; +0,0072] | 13,85% → 13,30% |
| s46 | 0,8353 | 0,8417 | +0,0065 [+0,0047; +0,0084] | 13,92% → 13,34% |
| Ngẫu nhiên | 0,8784 | 0,8890 [0,8764; 0,9004] | +0,0106 [+0,0094; +0,0120] | 11,20% → 10,10% |
| Phường chưa thấy | 0,8080 | 0,8106 [0,7478; 0,8448] | +0,0026 [−0,0020; +0,0066] | 16,07% → 15,70% |
| Tin tương lai | 0,8738 | 0,8836 [0,8648; 0,8987] | +0,0098 [+0,0082; +0,0117] | 12,29% → 11,30% |

  - **(a) đạt:** KTC của s42 nằm trên 0. **(b) đạt:** ΔR² dương ở 5/5 lần chia. Luật (c) không áp.
  - **Con số ít lạc quan hơn**, ΔR² trung bình trên s43–s46 (không dùng để chọn): **+0,0058**, không thấp hơn s42. Chọn cấu hình trên s42 không làm phồng mức tăng đáng kể.
- **Dao động do seed mô hình** (s42, seed 42/43/44; `results/w2/p1_v6_seed.csv`):
  - v4: 0,8357 / 0,8336 / 0,8335, khoảng 0,0022;
  - v6: 0,8410 / 0,8414 / 0,8416, khoảng 0,0006.

  Mức tăng của v6 (khoảng 0,005) lớn hơn dao động do seed của cả hai bậc.
- **BẬC CUỐI = v6** (v4 + tham số `v6_thu_24`, giữ cờ tòa căn hộ). Theo PROTOCOL 1.8, tập kiểm tra cuối sẽ chấm v1, v3 và v6.
- **`figures/fig_p1_tune.png`** (`results/w2/fig_p1_tune.csv`):
  - **Kết luận:** 24/40 cấu hình vượt v4. Mức chênh giữa cấu hình tốt nhất và v4 chỉ khoảng 0,005, nên tham số cũ đã gần tối ưu. Yếu tố rõ nhất là số lá: 15 lá luôn kém, 63–127 lá luôn ở nhóm đầu. Có hay không cờ tòa căn hộ không tách thành hai nhóm rõ ràng.

### X2. Sai số của v6 theo nhóm (C1; đơn vị chưa thấy s42; `results/w2/p1_loi_theo_nhom.csv`)
- Sai số = ln(dự đoán) − ln(thật): dương là đoán cao hơn giá rao. R² tính với trung bình riêng của nhóm.

| Chiều | Nhóm (n) | R² | MdAPE | Sai số TB (ln) |
|---|---|---:|---:|---:|
| Loại hình | Nhà, gồm biệt thự (18.476) | 0,784 | 13,2% | −0,011 |
| | Đất (23.881) | 0,858 | 13,3% | −0,011 |
| | **Shophouse (830)** | **0,485** | **23,1%** | +0,029 |
| | trong đó Biệt thự/Nhà liền kề (1.185) | 0,569 | 17,6% | −0,022 |
| Mức vị trí | Đường × phường (37.002) | 0,834 | 12,9% | −0,009 |
| | Chỉ phường (6.185) | 0,842 | **17,7%** | −0,017 |
| Quận | Cẩm Lệ (4.188) / Liên Chiểu (6.875) | 0,694 / 0,673 | 10,1% / 12,0% | −0,011 / −0,002 |
| | Hải Châu (5.142) / Thanh Khê (3.504) | 0,618 / 0,684 | 13,2% / 13,4% | −0,005 / −0,008 |
| | Ngũ Hành Sơn (11.532) / Sơn Trà (10.447) | 0,818 / 0,623 | 14,1% / 14,7% | −0,009 / −0,021 |
| | **Hòa Vang (1.499)** | 0,674 | **20,5%** | +0,010 |
| Số lần đăng (cỡ nhóm trùng) | 1 (22.888) / 2 (13.318) / 3–5 (5.292) | 0,827 / 0,855 / 0,865 | 14,0% / 13,3% / 12,0% | |
| | 6–10 (1.256) / ≥ 11 (433) | 0,877 / 0,898 | 11,5% / 10,3% | |
| Tháng đăng | 06/2025 (3.932) | 0,788 | 13,7% | |
| | các tháng khác (2.581–6.034 mỗi tháng) | 0,828–0,861 | 12,6–13,8% | |
| Cờ chất lượng = 1 | `gia_m2_bien` (31) | 0,528 | 198% | +0,420 |
| | `nhieu_so_m2` (3.836) | 0,860 | 15,2% | +0,007 |
| | `nghi_duong_rong` (261) | 0,565 | 20,5% | −0,071 |
| | `mat_tien_goc_sau_lt3` (34) | 0,240 | 20,1% | **−0,344** |

- **Shophouse có MdAPE gần gấp đôi nhà và đất** (23,1% so với 13,2–13,3%). Hòa Vang (20,5%) và tin chỉ có vị trí mức phường (17,7%) cũng sai nhiều hơn mức chung (13,4%).
- **Tin đăng lại nhiều lần dễ đoán hơn**: MdAPE giảm đều từ 14,0% xuống 10,3%. Có thể vì tài sản đăng lại thường là loại phổ biến; chưa kiểm.
- **Tháng 06/2025 (tháng đầu) có R² thấp nhất.**
- **Hai cờ chất lượng gắn với sai số lớn:**
  - `gia_m2_bien`: vùng giáp ngưỡng giá, gần như toàn lỗi nhập;
  - `mat_tien_goc_sau_lt3`: bị đoán thấp có hệ thống.

### X3. Đọc 40 tin sai nhiều nhất (C2; `results/w2/audit/p1_loi_lon_doc.txt`, nhãn `results/w2/p1_loi_lon_phan_loai.csv`, tổng hợp `results/w2/p1_loi_lon_tong_hop.csv`)
**Nhãn là nhãn LLM đọc văn bản, không phải nhãn người.** Các tin này đều thuộc phần CV.

| Nguyên nhân | 30 tin có \|sai số\| lớn nhất | trong đó đoán cao | 10 tin Shophouse sai nhiều nhất | trong đó đoán cao |
|---|---:|---:|---:|---:|
| Lỗi nhập giá/diện tích | **18** (11 chắc, 7 nghi) | 13 | 0 | |
| Thiếu đặc trưng (đất nông nghiệp/cây lâu năm, khách sạn lớn) | 5 | 4 | 0 | |
| Không rõ | 3 | 3 | 0 | |
| Nhiều lô trong một tin | 2 | 1 | 0 | |
| Dự án (giá đặt cọc, vốn ban đầu, giá quảng cáo) | 1 | 1 | **9** | 6 |
| Vị trí sai | 1 | 1 | 1 | 0 |
| Tòa căn hộ | 0 | | 0 | |

- **30 tin sai nhiều nhất phần lớn là lỗi dữ liệu, không phải lỗi mô hình.** 18 tin lỗi nhập, sai số ln từ 2,3 đến 5,3, tức 10–200 lần.
  - 6 tin (r1358, r165214, r38528, r4463, r17670 chắc; r12923 nghi) **ghi đơn giá triệu/m² vào ô tổng giá**: ví dụ mô tả "230 tr/m²", cột giá 230 triệu.
  - Các tin khác lệch một chữ số, hoặc lệch so với giá trong mô tả.
  - Các lỗi này nằm trong ngưỡng [0,5; 1.500] triệu/m², nên bước 5 không bắt được (giới hạn đã ghi ở PROTOCOL 5).
- **Shophouse: 9/10 tin sai nhiều nhất là tin dự án** (Sun Symphony, Sun Ponte, Peninsula, Nam Ô Heritage, Sun Cosmo, nhà ở xã hội Hòa Khánh).
  - Giá rao là giá đặt cọc, vốn ban đầu (vay 70%) hoặc giá quảng cáo "chỉ từ"; diện tích có thể là khoảng diện tích của cả dự án.
  - Tin còn lại (r92601) trùng thông số với căn The Sonata S5-21 nhưng gắn đường Minh Mạng, Hòa Quý (vị trí sai).
  - Vì vậy sai số của Shophouse chủ yếu do bản chất tin rao dự án, không phải do thiếu tin để học.
- **Thiếu đặc trưng:** mô hình không có biến loại đất (thổ cư / nông nghiệp / cây lâu năm) và không có biến "khách sạn lớn, giá gồm công trình".

### X4. Bản đồ sai số theo đơn vị (C3; `figures/fig_p1_error_map.png`, `results/w2/fig_p1_error_map.csv`, `results/w2/p1_loi_theo_phuong.csv`)
- **Phạm vi:** 1.199 đơn vị mức đường × phường có ≥ 5 tin phần CV (35.484 tin). Sai số trung bình của đơn vị: phân vị 5% là −0,191, phân vị 95% là +0,196. 110 đơn vị có |TB| > 0,2.
- **Moran's I (8 láng giềng gần nhất) = 0,010, p hoán vị = 0,268** (999 lần). Không có tự tương quan không gian đáng kể của sai số giữa các đơn vị.
- **Theo phường** (mọi tin phần CV):
  - đoán thấp nhiều nhất: Hòa Nhơn −0,120 (n 66), Mân Thái −0,059 (n 1.167), Thọ Quang −0,057 (n 1.232);
  - đoán cao nhiều nhất: Hòa Phú +0,224 (n 74), Hòa Bắc +0,109 (n 42), Hòa Hiệp Bắc +0,092 (n 185).
- **Kết luận:**
  - Sai số trung bình của các đơn vị không tạo thành cụm không gian. Moran's I gần 0 (p = 0,27), đơn vị đoán cao và đoán thấp xen kẽ nhau.
  - Lệch có hệ thống chỉ thấy ở mức phường và nhỏ. Hai phường biển Sơn Trà (Mân Thái, Thọ Quang) bị đoán thấp khoảng 6%; vài xã Hòa Vang ít tin lệch tới 11–25%.
  - Tọa độ, mức giá phường và OSM có vẻ đã hấp thụ phần lớn khác biệt theo không gian.

### X5. Độ quan trọng đặc trưng của v6 (C4; `figures/fig_p1_importance.png`, `results/w2/p1_importance.csv`)
- **Cách đo:**
  - **gain:** trung bình trên 5 mô hình fold của s42;
  - **SHAP:** TreeSHAP có sẵn trong LightGBM (`pred_contrib=True`); trung bình |đóng góp| vào ln(giá/m²) trên tin kiểm tra của từng fold.
  - Gói `shap` chưa cài, nên không cài thêm.
  - Học lại 5 mô hình ra đúng OOF đã lưu (assert).
- **Top 5 theo gain:**
  - mức giá phường: 32,4%;
  - khoảng cách nhỏ nhất từ đơn vị tới trung tâm: 13,1%;
  - mức giá đơn vị: 5,1%;
  - số điểm du lịch trong 500 m: 4,7%;
  - ln độ rộng đường: 4,3%.
- **Top 5 theo SHAP:**
  - mức giá phường: 0,145;
  - khoảng cách tới trung tâm: 0,139;
  - tháng đăng: 0,080;
  - ln độ rộng đường: 0,074;
  - số điểm du lịch trong 500 m: 0,071.
- **Kết luận:**
  - Vị trí chiếm phần lớn đóng góp: mức giá phường và khoảng cách tới trung tâm có SHAP gần gấp đôi đặc trưng đứng sau (0,145 và 0,139 so với 0,080).
  - Mức giá đơn vị có gain 5,1% nhưng SHAP chỉ 0,025: ở kịch bản đơn vị chưa thấy, đơn vị kiểm tra không có tin trong tập học, nên cột này thường rơi về mức phường.
  - Trong đặc trưng của căn nhà, độ rộng đường, số tầng, diện tích và cờ kiệt quan trọng nhất. Tháng đăng có SHAP cao bất ngờ (0,080); có thể phản ánh giá tăng theo thời gian, chưa kiểm.

### X6. Phép thử mô tả (C5; tầng 3, không dùng để quyết định; s42; `results/w2/p1_loi_phep_thu.csv`)
| Phép thử | Nhóm | Số tin bỏ (phần CV) | ΔR² [KTC 95%] |
|---|---|---:|---|
| v6, bỏ khỏi tập học tin có cờ (tập kiểm tra giữ đủ) | `gia_m2_bien` | 31 | +0,0000 [−0,0011; +0,0013] |
| | `nhieu_so_m2` | 3.836 | −0,0008 [−0,0022; +0,0007] |
| | `nghi_duong_rong` | 261 | +0,0005 [−0,0003; +0,0015] |
| | `mat_tien_goc_sau_lt3` | 34 | +0,0006 [−0,0004; +0,0017] |
| v4, bỏ một nhóm OSM | Tiện ích (20 cột) | | **−0,0060 [−0,0104; −0,0023]** |
| | Đường (5) | | **−0,0049 [−0,0074; −0,0026]** |
| | Khoảng cách (15) | | **−0,0026 [−0,0055; −0,0001]** |
| | Phường (3) | | −0,0017 [−0,0041; −0,0000] |
| | Sử dụng đất (4) | | −0,0009 [−0,0023; +0,0004] |
| | Công trình (6) | | −0,0006 [−0,0029; +0,0011] |

- **Bỏ tin có cờ chất lượng khi học không đổi R²** (mọi KTC chứa 0). Không có lý do loại các tin này khỏi tập học.
- **Bỏ từng nhóm OSM khỏi v4:** tiện ích, đường và khoảng cách có đóng góp riêng chắc chắn khác 0 khi đã có các nhóm khác.
  - Ngược với giai đoạn 3: thêm riêng từng nhóm vào v3 thì không nhóm nào chắc chắn có ích.
  - Có thể các nhóm cần kết hợp với nhau mới phát huy (đường kết hợp tiện ích); chưa kiểm.
  - Sử dụng đất và công trình gần như không thêm gì.

### X7. Gói bằng chứng (bước D)
`results/w2/bang_chung_tuan2.md`: mọi hình `fig_p1_*` (17 hình, kể cả hình kiểm tra cụm An Hải do `p1_location.py` vẽ ở giai đoạn 2 mà mục V chưa nhắc) và bảng chính. Mỗi mục có file, nội dung, run_id hoặc file nguồn, và kết luận 2–3 câu.

### X8. Cần người dùng quyết
1. **Lỗi nhập giá trong ngưỡng là nguồn sai số lớn nhất** (18/30 tin sai nhiều nhất). Có thể bắt bằng quy tắc "giá trong tiêu đề/mô tả lệch cột giá", ví dụ đơn giá triệu/m² ghi vào ô tổng giá.
   - Quy tắc này làm đổi số dòng nên thuộc tầng 1, phải nâng lên PROTOCOL bản 2.
   - Cách khác: chỉ gắn cờ chất lượng ở tầng 3, không đổi số dòng.
   - PROTOCOL 1.7 đã liệt kê sẵn cờ "giá trong mô tả lệch cột giá" nhưng chưa dựng.
2. **Shophouse dự án:** ghi giới hạn (đã làm), hoặc thêm cờ đặc trưng "tin dự án" ở tầng 3 (PROTOCOL 1.7 cũng đã liệt kê cờ này).
3. **Chấm tập kiểm tra cuối** (v1, v3, v6) theo PROTOCOL 1.8: cấu hình v6 đã ghi ở `decision_log.md` và `results/w2/p1_v6_chon.json`. Chờ lệnh, chưa chấm.

## Y. Thế hệ 2, phép đo rẻ (14/11/2026; chỉ phần CV; không học mô hình; chờ duyệt)

Thiết kế: `docs/w2/design_gen2.md` mục 4. Định nghĩa ghi trước khi chạy: `decision_log.md` 14/11/2026 mục G (commit cad8b90). Script: `src/w2/g2_do_re.py`. Nhật ký: `results/w2/log_g2_do_re.txt`. Chỉ đọc dự đoán ngoài fold đã lưu của v3, v4, v6 ở lần chia s42; khoảng tin cậy 95% từ bootstrap 1.000 lần theo 2.973 nhóm đơn vị, seed 42.

### Y1. Sai số nằm giữa các đơn vị hay trong đơn vị (`results/w2/g2_do_re_phan_ra.csv`)

Sai số = ln giá thật − ln giá đoán. Tỉ lệ giữa các đơn vị (đường × phường) đã hiệu chỉnh cho đơn vị ít tin. 3.060 đơn vị, trung vị 4 tin mỗi đơn vị, 815 đơn vị chỉ có 1 tin.

| Mô hình | Tập tin | n | MSE | Giữa các đơn vị, thô | Giữa các đơn vị, đã hiệu chỉnh |
|---|---|---:|---:|---:|---:|
| **v6** | **mọi tin (số áp bảng luật)** | 43.187 | 0,0832 | 28,0% | **22,6% [19,1; 26,1]** |
| v6 | bỏ 87 tin lệch quá 5 lần | 43.100 | 0,0701 | 32,3% | 27,1% [23,1; 31,0] |
| v4 | mọi tin | 43.187 | 0,0860 | 28,1% | 22,7% [19,5; 25,9] |
| v3 | mọi tin | 43.187 | 0,0925 | 31,3% | 26,1% [23,1; 29,4] |

Kết luận: khoảng 23% sai số bình phương của v6 nằm giữa các đơn vị; phần còn lại, khoảng 77%, nằm giữa các tin trên cùng đoạn đường. Ước thô trước khi đo là khoảng 30%, tức đã ước cao. Trần của mọi đặc trưng cấp đơn vị (OSM, ảnh, đường viền công trình) vì vậy vào khoảng 0,036 R² (22,6% của phần chưa giải thích 0,159), không phải 0,048. Bỏ 0,2% số tin lệch quá 5 lần thì tỉ lệ lên 27,1%, vẫn dưới 30%.

### Y2. Mức giảm sai số của OSM theo mật độ dữ liệu giá (`results/w2/g2_do_re_lat_cat.csv`)

Mức giảm = MSE của v3 trừ MSE của v4. Toàn phần CV: 0,0065 (7,0% MSE của v3). Mật độ = số tin học trong 500 m quanh tọa độ đơn vị; chỉ tính trên 37.002 tin có tọa độ mức đường × phường.

| Nhóm | Số tin học trong 500 m | n | MSE v3 | Mức giảm của OSM | % MSE v3 |
|---|---|---:|---:|---:|---:|
| Thưa nhất | ≤ 166 | 12.412 | 0,1013 | 0,0083 [0,0029; 0,0143] | 8,2% |
| Vừa | 167–432 | 12.295 | 0,0837 | 0,0099 [0,0064; 0,0138] | 11,8% |
| Dày nhất | > 432 | 12.295 | 0,0762 | 0,0065 [0,0043; 0,0089] | 8,5% |
| Chỉ biết phường | — | 6.185 | 0,1248 | −0,0037 [−0,0124; +0,0037] | −3,0% |

Hiệu (thưa nhất − dày nhất): +0,0018 [−0,0039; +0,0082]; tỉ số 1,28 lần; chỉ 10,9% số lần bootstrap cho tỉ số từ 2 trở lên.

Kết luận: trong dải mật độ hiện có, OSM giúp gần như nhau ở nơi thưa và nơi dày; luật "từ 2 lần trở lên" không đạt. Lưu ý về tầm với của phép đo: nhóm "thưa nhất" vẫn có tới 166 tin học trong 500 m, nên phép đo này chưa chạm tới chế độ thật sự thưa mà hướng A sẽ tạo ra. Ngoài luật đặt trước: ở 6.185 tin chỉ biết phường, OSM không giúp (ước lượng điểm âm, khoảng tin cậy chứa 0); toàn bộ đóng góp của OSM đến từ tin có vị trí mức đường.

### Y3. Mức giảm sai số của OSM theo độ dài đơn vị

| Nhóm | Độ dài đơn vị | n | MSE v3 | Mức giảm của OSM | % MSE v3 |
|---|---|---:|---:|---:|---:|
| Ngắn nhất | ≤ 460 m | 12.379 | 0,0640 | 0,0067 [0,0047; 0,0091] | 10,5% |
| Vừa | 460–1.179 m | 12.321 | 0,0870 | 0,0084 [0,0044; 0,0138] | 9,7% |
| Dài nhất | > 1.179 m | 12.302 | 0,1105 | 0,0095 [0,0045; 0,0146] | 8,6% |

Hiệu (ngắn nhất − dài nhất): −0,0027 [−0,0081; +0,0028]. Tương quan hạng giữa mật độ và độ dài đơn vị là −0,352 (đường dài thường ở nơi thưa tin); bảng chéo ở `results/w2/g2_do_re_bang_cheo.csv`.

Kết luận: không có bằng chứng OSM giúp nhiều hơn ở đơn vị ngắn. Giả thuyết 1.2(c) của thiết kế ("đóng góp của OSM là cận dưới vì vị trí thô") không được phép đo này ủng hộ theo luật đặt trước. Điều thấy được là sai số của mô hình lớn dần theo độ dài đơn vị (MSE của v3 từ 0,0640 lên 0,1105).

### Y4. Tài sản có đổi giá (cổng của B2; `results/w2/g2_do_re_doi_gia.csv`)

| Bước đếm | Số tài sản |
|---|---:|
| Tài sản phần CV (từ 84.548 tin gốc trước khử trùng lặp) | 41.863 |
| Có từ 2 tin gốc | 20.968 |
| Có từ 2 mức giá, bất kể ngày | 1.426 |
| Giá tin đầu khác giá tin cuối | 963 |
| **… và hai tin cách nhau ít nhất 14 ngày (số áp cổng)** | **773** |
| … sau khi bỏ thay đổi quá 50% | 762 |

Trong 773 tài sản: 198 nối qua một nhóm trùng, 575 nối qua liên kết nhóm tài sản. Ở 762 tài sản dùng được: khoảng cách giữa hai tin trung vị 68 ngày; mức đổi giá trung vị 5,7%; 69,7% tăng giá, 30,3% hạ giá.

Kết luận: 773 thấp hơn cổng 1.000 (và cao hơn mức bỏ hẳn 500), nên B2 không qua cổng. Thêm một điều bất lợi cho B2: phần lớn là tăng giá chứ không phải hạ giá, nên câu hỏi "tin rao cao có phải hạ giá không" sẽ bị xu hướng tăng chung của thị trường che lấp.

### Y5. Quyết định theo bảng luật đặt trước (mục 4 của `docs/w2/design_gen2.md`)

| Dòng luật | Kết quả đo | Quyết định |
|---|---|---|
| Phần giữa các đơn vị 15–30% | 22,6% [19,1; 26,1] | A2 chỉ làm nếu A cho thấy đường cong không phẳng |
| Không khác nhau giữa ba nhóm mật độ | Tỉ số 1,28; hiệu +0,0018 [−0,0039; +0,0082] | Vẫn chạy A (rẻ) nhưng hạ kỳ vọng; **B thành kết quả chính** |
| OSM giúp nhiều hơn ở đơn vị ngắn | Hiệu −0,0027 [−0,0081; +0,0028] | Không đạt; không có bằng chứng cho 1.2(c) |
| Cổng B2: từ 1.000 tài sản | 773 | Không qua cổng |

Chưa chạy A/B. Chờ duyệt.

## Z. Thế hệ 2, B1: khoảng dự đoán (15/11/2026; chỉ phần CV, lần chia s42)

Đặc tả: `docs/w2/specs/B1_khoang_du_doan.md`. Nhật ký: `results/w2/log_g2_b1_*.txt`. Bảng số: `results/w2/g2_b1_*.csv`. Hình: `figures/fig_g2_b_do_phu.png`. Commit `9c6d5e6`. 43.187 tin kiểm tra gộp 5 fold; khoảng tin cậy 95% từ bootstrap theo 2.973 nhóm đơn vị.

### Z1. Độ phủ ở đường chưa thấy

| Biến thể | Mức 90%: phủ | Hụt dưới; hụt trên | Độ rộng trung vị | Điểm Winkler | Mức 80%: phủ |
|---|---:|---:|---:|---:|---:|
| Hiệu chuẩn thông thường (T0) | 83,7% [82,3; 85,0] | 7,6%; 8,7% | 67,7% giá | 1,3697 | 70,7% [69,1; 72,3] |
| Theo nhóm đường, độ rộng cố định (U0) | 90,7% [89,6; 91,6] | 4,7%; 4,6% | 93,0% | 1,3174 | 81,0% [79,6; 82,3] |
| … độ rộng theo đặc điểm tin (U1) | 90,7% [89,7; 91,7] | 4,7%; 4,5% | 82,6% | 1,2182 | 81,2% [79,9; 82,4] |
| … thêm mật độ dữ liệu giá (U2) | 90,5% [89,6; 91,3] | 4,9%; 4,6% | 79,7% | 1,1786 | 80,7% [79,5; 81,9] |

- T0 thấp hơn U0 7,0 điểm [6,5; 7,5] ở mức 90% và 10,3 điểm [9,9; 10,7] ở mức 80%. Khoảng của T0 hẹp hơn 27%.
- Ngược lại, áp khoảng của U0 lên đường đã có dữ liệu giá thì phủ thừa: 94,6% ở mức 90%, 88,1% ở mức 80%.
- Số xem nhanh từ dự đoán đã lưu (không học mô hình): 83,4% và 70,5%, khớp số chính thức.

Kết luận: khoảng dự đoán hiệu chuẩn bằng cách chia ngẫu nhiên phủ thiếu rõ ở đường chưa có dữ liệu giá (83,7% thay vì 90%). Hiệu chuẩn theo nhóm đường phủ đúng, đổi lại khoảng rộng hơn khoảng một phần ba. Một bộ khoảng duy nhất không đúng cho cả hai tình huống.

### Z2. Độ khó và "tự định giá"

- Điểm Winkler 90%: U1 − U0 = −0,0993 [−0,1201; −0,0816]; U2 − U1 = −0,0396 [−0,0606; −0,0200].
- Tương quan hạng giữa độ khó và sai số: U1 0,279; U2 0,330.
- MdAPE theo tỉ lệ tin dễ nhất (U2): 25% tin: 8,59%; 50%: 10,18% [9,74; 10,64]; 75%: 11,66%; cả tập: 13,38%.

Kết luận: độ khó đoán được một phần, nhưng nửa số tin dễ nhất chỉ giảm sai số trung vị từ 13,4% xuống 10,2%, không qua ngưỡng 10,0% đặt trước. "Tự định giá" vì vậy là kết luận phụ.

### Z3. Độ phủ theo nhóm, mức 90% (chỉ báo cáo)

| Nhóm | n | U0 | U2 |
|---|---:|---:|---:|
| Shophouse | 830 | 76,6% | 88,4% |
| Hòa Vang | 1.499 | 78,7% | 87,1% |
| Tin chỉ biết phường | 6.185 | 84,2% | 90,4% |
| Cẩm Lệ | 4.188 | 94,9% | 93,1% |

Kết luận: khoảng có độ rộng cố định phủ thiếu ở các nhóm khó; độ khó của U2 kéo mọi nhóm về trong khoảng ±3,1 điểm quanh cam kết.

### Z4. Luật đặt trước

| Luật | Con số | Kết quả |
|---|---|---|
| L1: T0 mức 90% ≤ 87,0% và cận trên < 90% | 83,7% [82,3; 85,0] | Đạt |
| L2: U0 lệch ≤ 3 điểm ở cả hai mức | +0,7; +1,0 | Đạt |
| L3: U1 so với U0; U2 so với U1 | Cả hai khoảng tin cậy nằm dưới 0 | Đạt |
| L4: 50% tin dễ nhất có MdAPE ≤ 10,0% | 10,18% | **Không đạt** |
| L5: biến thể được chọn | U2 | — |

Giới hạn: sai số trong của tập học rộng hơn sai số ngoài (0,2953 so với 0,2883), nên khoảng hơi thận trọng. Đầu vào "khoảng cách tới dữ liệu giá gần nhất" của tin học và tin kiểm tra lệch thang (`decision_log.md` 15/11 tối, điểm 56); không làm sai các số trên vì chúng đo ngoài mẫu.

## AA. Thế hệ 2, C đợt 1: bộ phân loại vị trí vi mô và sàn nhiễu (15/11/2026; chỉ phần CV)

Đặc tả: `docs/w2/specs/C_trong_don_vi.md`. Nhật ký: `results/w2/log_g2_c_vi_tri.txt`, `log_g2_c_san_nhieu.txt`. Commit `57c0324`, `ac39f27`. **Bộ phân loại chưa được kiểm bằng nhãn đọc tay**; mọi số dùng lớp vị trí là tạm.

### AA1. Độ phủ của bộ phân loại (chưa kiểm độ đúng)

| Lớp | Nhà | Đất | Tổng |
|---|---:|---:|---:|
| Mặt tiền | 9.470 | 13.401 | 22.871 (53,0%) |
| Trong kiệt/hẻm | 4.327 | 2.148 | 6.475 (15,0%) |
| Không rõ | 5.509 | 8.332 | 13.841 (32,0%) |

- Trong lớp kiệt/hẻm: 65,5% có độ rộng hẻm (trung vị 4,5 m); 6,3% có độ sâu (405 tin).
- Theo mốc bảng giá đất: dưới 1,7 m: 12 tin; 1,7 đến dưới 3 m: 490; 3 đến dưới 4,5 m: 1.563; từ 4,5 m: 2.177; thiếu độ rộng: 2.233.
- 395/3.060 đơn vị có từ 2 tin mặt tiền và từ 2 tin hẻm; chúng chứa 88,6% số tin hẻm. Năm quận có từ 51 đơn vị; Cẩm Lệ 28, Hòa Vang 21.
- 4.474 tin lớp mặt tiền (19,6%) có "mặt tiền" viết liền một con số, có thể chỉ bề ngang lô.

### AA2. Xu hướng tháng (hiệu ứng cố định đơn vị)

Hệ số tháng 03/2026 so với 06/2025: 0,3113 (sai số chuẩn 0,0088) trên thang ln, tức +36,5%; nhà 0,2771 (+31,9%); đất 0,3250 (+38,4%). Chưa kiểm ảnh hưởng của việc đổi thành phần tin theo thời gian.

### AA3. Sàn nhiễu của giá rao

| Đại lượng | Giá trị | Mẫu |
|---|---:|---|
| W, phương sai sai số trong đơn vị của v6 | 0,0644 [0,0582; 0,0707] | 43.187 tin |
| L, cận dưới (tin đăng lại, đã khử xu hướng) | 0,0044 [0,0034; 0,0058] | 8.021 tài sản |
| L không khử xu hướng | 0,0016 | 8.021 tài sản |
| U_r mức 1, cận trên | 0,0326 [0,0268; 0,0391] | 9.831 cặp |
| U_r mức 3, cận trên | 0,0172 [0,0090; 0,0288] | 2.691 cặp, 922 đơn vị |
| U_r mức 3, bỏ 9 cặp lệch quá 5 lần | 0,0053 | 2.682 cặp |
| W riêng trên các tin thuộc cặp mức 3 | 0,0277 [0,0208; 0,0367] | 5.382 tin |

- Luật: N1 không thỏa (L/W = 0,068); N2 không thỏa (0,199); N3 áp dụng: khoảng [0,0044; 0,0172].
- 7.246/8.021 tài sản được rao lại không đổi giá; phần lớn L đến từ hiệu xu hướng, không phải từ giá khác nhau.
- U_r mức 3 bằng 62% của W **trên cùng các tin**. Con số 73% trong nhật ký so hai mẫu khác nhau và không dùng.

Kết luận: giá rao không kẹp được sàn nhiễu đủ chặt. Cận dưới gần như không mang thông tin, vì người rao chép lại giá cũ. Ở các đường có lô tương tự nhau, nhiễu giá rao nhiều nhất bằng khoảng 62% sai số trong đường của mô hình, và con số này phụ thuộc vào 9 cặp lệch rất lớn. Muốn biết chính xác phải có giá giao dịch.

## AB. Tuần 3 (từ 17/11/2026; sổ việc `docs/w3/SO_VIEC_TUAN3.md`; chỉ phần CV, 43.187 tin)

### AB1. T0: kiểm mốc v6 (`results/w3/t0_kiem_moc.csv`, `results/w3/log_t0_kiem_moc.txt`)
- md5 `data/processed/df_scope_p1.parquet`, `results/w2/folds_p1.parquet` và 8 file đầu vào khác khớp số đã ghi.
- Chạy lại v6 s42: R² 0,8409741560 (= `registry.csv` run `20261112_165638_06385b`), MdAPE 13,3818%; OOF lệch tuyệt đối lớn nhất 0.

### AB2. T1: tách đóng góp của ảnh (phép mô tả; khai báo decision_log điểm 109–115; `results/w3/t1_anh.csv`, `results/w3/log_t1_anh.txt`, `figures/fig_w3_t1_anh.png`)
Kịch bản chính, lần chia s42, tham số bậc thang (400 cây, 31 lá). KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị, seed 42, một bộ lấy mẫu lại chung cho mọi phép.
- Bước 0: v4 và v5 chạy lại khớp OOF tuần 2 (R² 0,8356528419 và 0,8345464835; lệch tuyệt đối lớn nhất 0).

| Phép | So sánh | R² mô hình | R² mốc | ΔR² [KTC 95%] | % của 0,036 | Đọc theo luật (điểm 112) |
|---|---|---:|---:|---|---:|---|
| M1 | (v4 + PCA ResNet, 32 cột) − v4 | 0,8347 | 0,8357 | −0,0010 [−0,0034; +0,0010] | −2,7 | không phân biệt được với 0 |
| M2 | (v4 + chỉ số phổ, 19 cột) − v4 | 0,8343 | 0,8357 | −0,0013 [−0,0037; +0,0006] | −3,7 | không phân biệt được với 0 |
| M3 | (v4 + địa hình, 4 cột) − v4 | 0,8347 | 0,8357 | −0,0010 [−0,0027; +0,0006] | −2,8 | không phân biệt được với 0 |
| — | v5 − v4 (OOF tuần 2) | 0,8345 | 0,8357 | −0,0011 [−0,0046; +0,0014] | −3,1 | chỉ báo số |
| M4 | (v3 + ảnh đủ, 55 cột) − v3 | 0,8267 | 0,8232 | +0,0035 [−0,0011; +0,0080] | +9,7 | xem dòng hiệu |
| M4 − (v5 − v4) | hiệu hai mức tăng của ảnh | — | — | +0,0046 [+0,0002; +0,0091] | +12,8 | "phần ảnh thêm được trên nền tọa độ đã nằm trong OSM" |
| M5 | S4 − S1 = (v2 + ảnh đủ) − v3 | 0,8267 | 0,8232 | +0,0035 [−0,0014; +0,0082] | +9,7 | chưa xác định |
| M6 | (v2 + ảnh đủ) − v2 | 0,8267 | 0,7908 | +0,0359 [+0,0264; +0,0460] | +99,7 | có đóng góp riêng |

- MdAPE (%): M1 13,88; M2 13,95; M3 13,95; v3 + ảnh 14,54; v2 + ảnh 14,67 (mốc v4 tuần 2: 13,99).
- M4 và M5 cùng +0,0035 không phải lỗi chọn cột: R² 0,826726 và 0,826742; dự đoán của hai mô hình lệch nhau trung bình 0,034 trên thang ln.
- Ghi chú khi đọc (điểm 112): trần 0,036 tính từ sai số của v6; T1 chạy trên nền v4 với tham số bậc thang, nên trần chỉ là khung tham chiếu.
- **Ghi chú cách viết (người dùng, 17/11; không đổi luật):** khi viết câu của M4 phải kèm đủ ba số: M4 +0,0035 [−0,0011; +0,0080] (KTC chứa 0); v5 − v4 −0,0011 [−0,0046; +0,0014]; hiệu +0,0046 [+0,0002; +0,0091]. Quan sát R²(v3 + ảnh) ≈ R²(v2 + ảnh) (0,826726 và 0,826742) chỉ ghi như phép trừ trên các lượt đã chạy, không phải một phép thử.
- Số phép thử tuần 3 đã chạy: 6 (phép mô tả).

### AB3. T4: ranh giới phường và định vị đơn vị, phần 1–2 (phép đo; khai báo decision_log điểm 100–108, sửa 116–121; `results/w3/t4_dem.csv`, `figures/fig_w3_t4_dinh_vi.png`)
**Bảng 1. Nhánh của quy tắc định vị (phần CV).** Ghi chú: 85,7% dưới đây tính trên phần CV (43.187 tin); con số 84,9% của báo cáo tuần 2 (Bảng 7) tính trên toàn bộ 51.511 tin của `df_scope_p1`.

| Nhánh | Đơn vị | Tin | % tin | Mức vị trí |
|---|---:|---:|---:|---|
| Khớp đúng tên, trong phường | 1.570 | 35.076 | 81,2 | đường × phường |
| Khớp đúng tên, giáp ranh (< 300 m) | 340 | 1.545 | 3,6 | đường × phường |
| Khớp số hiệu, trong phường | 15 | 381 | 0,9 | đường × phường |
| Khớp số hiệu, giáp ranh | 0 | 0 | 0,0 | đường × phường |
| Lệch xa, 300 m – 1 km | 359 | 1.352 | 3,1 | phường |
| Lệch xa, > 1 km | 507 | 2.332 | 5,4 | phường |
| Không tìm thấy trên OSM | 268 | 2.497 | 5,8 | phường |
| Đường số trùng tên | 1 | 4 | 0,0 | phường |
| Tổng mức đường × phường | 1.925 | 37.002 | 85,7 | |
| Tổng mức phường | 1.135 | 6.185 | 14,3 | |

**Bảng 2. Phụ thuộc chặt vào ranh giới (phần CV).**

| Mục | Đơn vị | Tin | % tin |
|---|---:|---:|---:|
| (a) Cách phường trong [200; 400) m (giáp ranh 106 đv / 411 tin; lệch xa 60 đv / 244 tin) | 166 | 655 | 1,5 |
| (b) Khớp đúng tên, đoạn trong phường < 100 m | 105 | 620 | 1,4 |
| (c) Tin ghi 4 phường có điều chỉnh một phần chưa thể hiện (Hòa Minh 3.184; Thanh Khê Tây 611; Thanh Bình 332; Thuận Phước 294) | 307 | 4.421 | 10,2 |

- Mục (c) là **cận trên**: bảng quy đổi có đúng 4 dòng `dieu_chinh_mot_phan`, tức hai điều chỉnh (Hòa Minh → Thanh Khê Tây; Thuận Phước → Thanh Bình), mỗi điều chỉnh gồm phường chuyển và phường nhận; chỉ tin ở gần phần điều chỉnh mới có thể bị ảnh hưởng.
**Phần 3. Chấm tay** (người dùng chấm 80 đơn vị, `data/labels/w3/t4_nhan.csv`, commit `b81dbe1`; chỉ số `results/w3/t4_cham.csv`, danh sách `results/w3/t4_cham_sai_mot_phan.csv`). Mẫu: A 48, B 7, C 15, D 10; khung A 1.563 đv / 34.728 tin, B 7 / 348, C 340 / 1.545, D 15 / 381 (A = khớp đúng tên trong phường, một cụm; B = khớp đúng tên, có mảnh cách nhau > 500 m; C = giáp ranh; D = khớp số hiệu).

| Tầng | Đúng | Một phần | Sai | Không chấm được | Tỉ lệ đơn vị "Đúng" [Wilson 95%] |
|---|---:|---:|---:|---:|---|
| A | 47 | 1 | 0 | 0 | 97,9% [89,1; 99,6] |
| B | 5 | 2 | 0 | 0 | 71,4% [35,9; 91,8] |
| C | 14 | 1 | 0 | 0 | 93,3% [70,2; 98,8] |
| D | 9 | 0 | 1 | 0 | 90,0% [59,6; 98,2] |
| Tổng | 75 | 4 | 1 | 0 | |

- **Chỉ số chính** (tỉ lệ tin đúng, chỉ "Đúng", trọng số theo tầng và số tin; KTC bootstrap 1.000 lần trong tầng, seed 42): **99,0% [96,9; 100,0]**; tỉ lệ sai 1,0% [0,0; 3,1].
- Chỉ số phụ ("Đúng" hoặc "Một phần"): 100,0% [100,0; 100,0].
- Không chấm được: 0/80; không chạm ngưỡng 15%.
- **Đọc theo luật (điểm 107):** tỉ lệ sai 1,0% < 10% và cận trên 3,1% < 15% → không "đáng kể".
- **Câu chính (người dùng chấp nhận 17/11, viết đúng phạm vi):** "đoạn đường gán đúng là con đường mang tên đó, trong phường đó, ở khoảng 99,0% [96,9; 100,0] số tin đã định vị (85,7% tin phần CV)".
- **Giới hạn:** một người chấm; không đo mức đồng ý giữa hai người chấm.
- Thẻ "Sai" và "Một phần" (chỉ để xem; không sửa bước định vị):

| Thẻ | Nhãn | Tầng | Đường | Phường | Nhánh | Tin phần CV | Ghi chú của người chấm |
|---|---|---|---|---|---|---:|---|
| the_23 | Sai | D | Quốc lộ 1A | Hòa Hiệp Bắc | khớp số hiệu, trong phường | 1 | tên đúng là "Đèo Hải Vân" |
| the_38 | Một phần | A | Ông Ích Khiêm | Phước Ninh | khớp đúng tên | 10 | điểm 2 là Nguyễn Văn Linh |
| the_49 | Một phần | B | Đà Sơn | Hòa Khánh Nam | khớp đúng tên | 58 | điểm 2 không thấy ghi tên, đường gần nhất ghi Nam Cao |
| the_59 | Một phần | B | Trường Chinh | Hòa Thọ Đông | khớp đúng tên | 4 | điểm 3 sai |
| the_51 | Một phần | C | Cách Mạng Tháng Tám | Hòa Xuân | giáp ranh | 1 | điểm 1 và 2 không thuộc Cách Mạng Tháng Tám, chỉ điểm 3 đúng |

### AB4. T6: đặc trưng OSM ở nhiều bán kính (so theo cặp, luật 7.2(a); khai báo decision_log điểm 123–131, đính chính 140; `results/w3/t6_osm.csv`, `results/w3/log_t6_osm.txt`)
Kịch bản chính, lần chia s42, phần CV 43.187 tin. Tham số v6_thu_24, không tinh chỉnh lại.
- Bước 0: tính lại 29 cột OSM cũ có bán kính khớp W2 ở mức đơn vị (2.467 đơn vị) và mức tin, sai lệch tuyệt đối lớn nhất 0. 39 cột mới ở bán kính {250; 500; 1.000; 2.000} m (`data/interim/osm_ban_kinh_p1.parquet`, md5 `3bcf554e1cc427add703a9a0d249e40c`).

| Phép | Số cột | R² | MdAPE | ΔR² so với v6 [KTC 95%] | Đọc theo luật (điểm 126) |
|---|---:|---:|---:|---|---|
| v6 (OOF đã lưu) | 79 | 0,8410 | 13,38% | — | — |
| v6 + 39 cột OSM bán kính mới | 118 | 0,8409 | 13,30% | −0,0001 [−0,0021; +0,0018] | không phân biệt được với 0 |

- Điểm 128: phép chính không qua luật → **không chạy** hai phép mô tả (250 m; 1.000 m và 2.000 m).
- Số phép thử T6 đã chạy: 1 (so theo cặp). Tuần 3 tổng: 7.
- Giới hạn: tham số v6_thu_24 không tinh chỉnh lại cho 118 cột; lớp công trình OSM thiếu nhiều.
- Giới hạn (decision_log điểm 141): bảng tóm tắt 39 cột mới trong log bước 0 tính trên cả 8.324 tin của tập kiểm tra cuối (chỉ giá trị đặc trưng OSM, không có giá hay y); chấp nhận, không làm lại. Cùng loại với tiền lệ PCA ảnh khớp trên mọi điểm lấy mẫu (12/11).

### AB5. T3: XGBoost so với LightGBM (so theo cặp với v6, luật 7.2(a); khai báo decision_log điểm 132–139, 146; `results/w3/t3_xgboost.csv`, `results/w3/t3_tim.csv`, `results/w3/log_t3_xgboost.txt`)
Kịch bản chính, lần chia s42, phần CV 43.187 tin. `xgboost` 3.4.1. 40 cấu hình trùng 40 cấu hình của v6 (vùng tìm kiếm dịch từ LightGBM).
- Bước 0: `loai`, `huong` trong v6 là category của pandas → XGBoost nhận category (`enable_categorical=True`, `max_cat_to_onehot=4`); v6 tái lập qua lớp con, OOF lệch 0.
- Cấu hình được chọn (R² s42 cao nhất): `w3_t3_thu_24`, song sinh của `v6_thu_24` (lr 0,01; 2.000 cây; 63 lá; min_child_weight 30; subsample 0,7; colsample 0,8; λ 1; có cờ tòa căn hộ). Chạy lại khớp OOF lúc tìm (lệch 0).

| Phép | R² | MdAPE | ΔR² so với v6 [KTC 95%] | Đọc theo luật (điểm 136) |
|---|---:|---:|---|---|
| v6 (LightGBM, v6_thu_24) | 0,8410 | 13,38% | — | — |
| w3_t3 (XGBoost, w3_t3_thu_24) | 0,8396 | 13,46% | −0,0014 [−0,0028; −0,0002] | kém v6 |

- Mô tả (điểm 137, không phải phép thử): trong 40 cặp song sinh, XGBoost có R² s42 cao hơn LightGBM ở **2/40** cặp; trung vị hiệu R² (XGBoost − LightGBM) **−0,0015** (nhỏ nhất −0,0038, lớn nhất +0,0006).
- Giới hạn (điểm 138): vùng tìm kiếm thiết kế cho LightGBM rồi dịch sang XGBoost; kết luận chỉ cho vùng này. R² 0,8396 của cấu hình `w3_t3_thu_24` đã lộ ở lượt đo thời gian trước lượt chính (điểm 146); không dùng cho quyết định.
- Số phép thử T3: 1. Tuần 3 tổng: 8 (6 mô tả, 2 so theo cặp).
- **T3 và T6 đều không qua luật 7.2(a)** → không có ứng viên đổi bậc cuối; không phát sinh phép so mô hình ghép (điểm 144). Quyết định bậc cuối thuộc người dùng (điểm 143).

### AB6. T7: độ chính xác của regex trên 50 tin gán mù (phép đo, không tính phép thử; khai báo decision_log điểm 149–155; `results/w3/t7_regex.csv`, `results/w3/t7_regex_sai.csv`, `results/w3/t7_regex_lung.csv`, `results/w3/log_t7_regex.txt`)
Mẫu 50 tin phần CV (25 nhà, 25 đất), ngoài vùng phát triển regex, ngoài mọi tin đã đọc tay; người dùng gán mù (`data/labels/w3/t7_nhan.csv`, commit nguyên trạng `36ea59c`; kiểm đủ 50 tin, khớp khóa, giá trị hợp lệ). Khớp: mét lệch ≤ 0,1 m; số tầng, số phòng khớp đúng. Ô "?" loại khỏi mẫu số. Wilson 95%.

| Trường | Tin chấm (ô ?) | Đọc đúng | Bỏ sót | Đọc thừa | Đọc theo luật (điểm 154) |
|---|---|---|---|---|---|
| Mặt tiền | 49 (1) | 30/31 = 96,8% [83,8; 99,4] | 2/33 = 6,1% [1,7; 19,6] | 0/16 = 0,0% [0,0; 19,4] | đạt |
| Độ rộng đường | 47 (3) | 27/29 = 93,1% [78,0; 98,1] | 3/32 = 9,4% [3,2; 24,2] | 1/15 = 6,7% [1,2; 29,8] | đạt |
| Số tầng (tin không có lửng) | 22 (1; có lửng 2) | 17/17 = 100,0% [81,6; 100,0] | 2/19 = 10,5% [2,9; 31,4] | 2/3 = 66,7% [20,8; 93,9] | đạt |
| Phòng ngủ | 23 (2) | 12/12 = 100,0% [75,8; 100,0] | 0/12 = 0,0% [0,0; 24,2] | 1/11 = 9,1% [1,6; 37,7] | đạt |
| Phòng vệ sinh | 24 (1) | 9/9 = 100,0% [70,1; 100,0] | 0/9 = 0,0% [0,0; 29,9] | 1/15 = 6,7% [1,2; 29,8] | đạt |

- Giá trị hợp nhất (cột gốc → regex; chỉ mô tả), đọc đúng / bỏ sót / đọc thừa: mặt tiền 30/33 = 90,9% / 0/33 / 12/16 = 75,0%; độ rộng đường 29/31 = 93,5% / 1/32 / 3/15 = 20,0%; số tầng 16/18 = 88,9% / 1/19 / 3/3; phòng ngủ 11/12 = 91,7% / 0/12 / 9/11 = 81,8%; phòng vệ sinh 7/9 = 77,8% / 0/9 / 10/15 = 66,7%.
- Số tầng có lửng (2 tin, chỉ mô tả): tin_27 nhãn 1 + lửng, regex 1,5 (khớp quy ước lửng = 0,5, không khớp lửng = 1); tin_30 nhãn 1 + lửng, regex 1,0 (không khớp cả hai quy ước).
- 15 dòng regex khác nhãn (đọc sai 3, bỏ sót 7, đọc thừa 5) liệt kê ở `results/w3/t7_regex_sai.csv` kèm đoạn mô tả; không sửa regex.
- Kết quả không tự kích hoạt LLM; người dùng quyết (điểm 154). Giới hạn: một người gán; mẫu nhỏ nên khoảng Wilson rộng.

### AB7. T2: DINOv3 so với ResNet50 (phép mô tả; khai báo decision_log điểm 156–166; `results/w3/t2_dinov3.csv`, `results/w3/log_t2_dinov3.txt`, `results/w3/log_t2_trich.txt`, `results/w3/log_t2_mota.txt`)
Mô hình `facebook/dinov3-vitl16-pretrain-sat493m` (phiên bản `f692fa42`), token lớp 1.024 chiều, ảnh Sentinel-2 RGB 10 m, cửa sổ 2,24 km; PCA 32 chiều (whiten, seed 42) khớp trên 6.357 điểm; gộp như ResNet50 của tuần 2.
- Bước 0: tái lập PCA + gộp SSL4EO lệch 0; 0,71 giây mỗi ảnh. Trích đủ 6.357 vector (md5 `155fd4c6…`); 492 vector trùng = đúng 492 điểm cùng ô ảnh 10 m với điểm khác.
- Tỉ lệ phương sai PCA 32 chiều giữ lại, trên 5.087 điểm phần CV: **DINOv3 80,5%** (8 chiều đầu 57,4%); **ResNet50 SSL4EO 92,0%** (8 chiều đầu 76,5%).
- Kịch bản chính, s42, nền v4, tham số bậc thang; một bộ lấy mẫu lại chung với T1 (M1 tính lại khớp `t1_anh.csv`).

| Phép | So sánh | R² | MdAPE | ΔR² [KTC 95%] | % của 0,036 | Đọc theo luật (điểm 162) |
|---|---|---:|---:|---|---:|---|
| M1 (T1, đặt cạnh) | (v4 + 32 PCA ResNet50) − v4 | 0,8347 | 13,88% | −0,0010 [−0,0034; +0,0010] | −2,7 | không phân biệt được với 0 |
| D1 | (v4 + 32 PCA DINOv3) − v4 | 0,8334 | 13,90% | −0,0022 [−0,0060; +0,0004] | −6,2 | không phân biệt được với 0 |
| D2 | (v4 + 32 PCA DINOv3) − (v4 + 32 PCA ResNet50) | 0,8334 | 13,90% | −0,0013 [−0,0035; +0,0008] | −3,5 | không phân biệt được |

- Điểm 163: KTC của D1 không nằm trên 0 → **không chạy** phép so (v6 + DINOv3) − v6.
- Số phép thử T2: 2 (mô tả). Tuần 3 tổng: 10 (8 mô tả, 2 so theo cặp).
- Giới hạn (điểm 165): mô hình học trên ảnh 0,6 m, ảnh đưa vào là 10 m; kết quả chỉ nói về ảnh 10 m. PCA khớp trên mọi điểm lấy mẫu kể cả tập kiểm tra cuối (tiền lệ). Báo cáo ghi nhận dùng DINOv3 theo giấy phép.

### AB8. T9: ảnh 0,6 m (được cung cấp, dùng cục bộ) (phép mô tả; khai báo decision_log điểm 167–181; `results/w3/t9_anh06.csv`, `results/w3/log_t9_anh06.txt`, `results/w3/log_t9_trich.txt`, `results/w3/log_t9_mota.txt`, `results/w3/log_t9_kiem_ke.txt`)
Bộ ảnh: 82.064 ô JPEG 256 × 256, z18, 0,574 m/điểm ảnh, không có ngày chụp; phủ 100% tin phần CV. DINOv3 bản vệ tinh (`f692fa42`); mỗi ô nhúng một lần (256 → 224); vector điểm = trung bình 3×3 ô quanh điểm (khoảng 440 m); PCA 32 chiều (whiten, seed 42) khớp trên 6.357 điểm; gộp như T2.
- Bước 0: tái lập gộp trên vector DINOv3 Sentinel-2 lệch 0; 5/5 điểm đúng ô và đủ 9 file; 0,70 giây mỗi ảnh, ước 1,53 giờ. Trích 7.869 ô (20:48–22:46; tiến trình bị ngắt sau khối 9/31 bởi tín hiệu Ctrl+C, khởi động lại và tiếp từ khối 10). Kiểm tự động (điểm 176) đạt: đủ 7.869 ô, không trùng, hữu hạn; vector điểm đủ 6.357. Không điểm phần CV nào có ô trắng hoặc ô gần như một màu trong 3×3 ô.
- Tỉ lệ phương sai PCA 32 chiều giữ lại (điểm phần CV): **ảnh 0,6 m 91,5%** (8 chiều đầu 78,9%); DINOv3 Sentinel-2 80,5% (57,4%); ResNet50 SSL4EO 92,0% (76,5%).
- Kịch bản chính, s42, nền v4, tham số bậc thang; một bộ lấy mẫu lại chung với T1, T2 (M1 tính lại khớp `t1_anh.csv`).

| Phép | So sánh | R² | MdAPE | ΔR² [KTC 95%] | % của 0,036 | Đọc theo luật (điểm 177) |
|---|---|---:|---:|---|---:|---|
| M1 (T1, đặt cạnh) | (v4 + 32 PCA ResNet50, Sentinel-2) − v4 | 0,8347 | 13,88% | −0,0010 [−0,0034; +0,0010] | −2,7 | không phân biệt được với 0 |
| D1 (T2, đặt cạnh) | (v4 + 32 PCA DINOv3, Sentinel-2) − v4 | 0,8334 | 13,90% | −0,0022 [−0,0060; +0,0004] | −6,2 | không phân biệt được với 0 |
| E1 | (v4 + 32 PCA DINOv3, ảnh 0,6 m) − v4 | 0,8331 | 14,02% | −0,0026 [−0,0060; +0,0003] | −7,1 | không phân biệt được với 0 |
| E2 | (v4 + DINOv3 ảnh 0,6 m) − (v4 + DINOv3 Sentinel-2) | 0,8331 | 14,02% | −0,0003 [−0,0023; +0,0017] | −0,9 | không phân biệt được |

- Điểm 178: KTC của E1 không nằm trên 0 → **không chạy** phép so (v6 + ảnh 0,6 m) − v6.
- Số phép thử T9: 2 (mô tả). Tuần 3 tổng: 12 (10 mô tả, 2 so theo cặp).
- Giới hạn (điểm 180): ảnh không có ngày chụp; JPEG nén; đặc trưng chỉ ở cấp đơn vị nên chịu trần khoảng 0,036; PCA khớp trên mọi điểm kể cả tập kiểm tra cuối. **E2 khác Sentinel-2 ở cả độ phân giải (0,6 m so với 10 m) lẫn cỡ vùng (khoảng 440 m so với 2,24 km), nên không tách riêng được tác động của độ phân giải.**
- Ràng buộc dữ liệu (điểm 167–168): ảnh và ô ảnh không vào git hay dịch vụ ngoài; hình láng giềng chứa ảnh chỉ lưu cục bộ `cache/w3/t9_lang_gieng.png`; hình tương quan không chứa ảnh: `figures/fig_w3_t9_tuong_quan.png`.

### AB9. T10: chỉ số trên giá/m² không log (chỉ số phụ, không tính phép thử; khai báo decision_log điểm 182–186; `results/w3/t10_thang_goc.csv`, `results/w3/log_t10_thang_goc.txt`)
Tính từ OOF đã lưu (không học lại mô hình), phần CV, lần chia s42. Giá/m² dự đoán = exp(OOF), không hiệu chỉnh độ lệch; đơn vị triệu đồng/m². KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị, seed 42, một bộ lấy mẫu lại cho mọi mô hình và mọi nhóm. Kiểm: MdAPE thang gốc của v4 (13,99%) và v6 (13,38%) trùng MdAPE đã ghi ở `registry.csv`. Không thiếu file OOF nào. Phép so có điều kiện của T2, T6, T9 không chạy nên không có mô hình tương ứng.

**Chung** (n = 43.187 tin phần CV)

| Mô hình | MAE | MdAE | RMSE | R² thang gốc | MdAPE (%) |
|---|---|---|---|---|---|
| v0 | 52,05 [47,48; 56,88] | 33,81 [31,87; 35,76] | 81,00 [72,87; 89,24] | −0,0340 [−0,0755; 0,0000] | 41,40 [38,88; 44,00] |
| v1 | 30,64 [28,05; 33,53] | 16,56 [15,40; 17,84] | 55,12 [49,57; 60,67] | 0,5212 [0,4827; 0,5579] | 20,59 [19,81; 21,39] |
| v2 | 26,18 [23,94; 28,49] | 13,49 [12,58; 14,46] | 49,26 [44,32; 54,07] | 0,6175 [0,5771; 0,6548] | 17,16 [16,54; 17,84] |
| v3 | 23,22 [21,22; 25,32] | 12,08 [11,23; 12,95] | 45,68 [40,76; 50,08] | 0,6711 [0,6299; 0,7085] | 14,90 [14,39; 15,42] |
| v4 | 22,12 [20,16; 24,15] | 11,26 [10,54; 12,13] | 44,21 [39,30; 48,57] | 0,6919 [0,6541; 0,7300] | 13,99 [13,49; 14,50] |
| v5 | 22,16 [20,11; 24,26] | 11,23 [10,43; 12,14] | 44,50 [39,59; 48,91] | 0,6879 [0,6471; 0,7277] | 13,90 [13,36; 14,43] |
| v6 | 21,50 [19,48; 23,59] | 10,80 [10,05; 11,62] | 43,68 [38,68; 47,99] | 0,6993 [0,6601; 0,7377] | 13,38 [12,89; 13,90] |
| T1: v4 + PCA ResNet50 | 22,03 [20,05; 24,08] | 11,20 [10,42; 12,09] | 44,31 [39,47; 48,70] | 0,6905 [0,6496; 0,7298] | 13,88 [13,41; 14,36] |
| T1: v4 + chỉ số phổ | 22,15 [20,17; 24,23] | 11,22 [10,50; 12,13] | 44,38 [39,49; 48,73] | 0,6896 [0,6494; 0,7296] | 13,95 [13,42; 14,48] |
| T1: v4 + địa hình | 22,10 [20,11; 24,14] | 11,23 [10,47; 12,11] | 44,26 [39,37; 48,63] | 0,6913 [0,6501; 0,7314] | 13,95 [13,45; 14,49] |
| T1: v3 + ảnh đủ | 22,91 [20,89; 25,06] | 11,74 [10,93; 12,65] | 45,46 [40,46; 49,91] | 0,6744 [0,6341; 0,7138] | 14,54 [13,99; 15,08] |
| T1: v2 + ảnh đủ | 22,86 [20,86; 24,98] | 11,70 [10,92; 12,59] | 45,24 [40,35; 49,52] | 0,6775 [0,6376; 0,7170] | 14,67 [14,12; 15,22] |
| T2: v4 + DINOv3 Sentinel-2 | 22,21 [20,14; 24,29] | 11,26 [10,44; 12,12] | 44,56 [39,56; 48,93] | 0,6870 [0,6465; 0,7268] | 13,90 [13,41; 14,40] |
| T3: XGBoost | 21,55 [19,55; 23,61] | 10,85 [10,10; 11,67] | 43,75 [38,78; 47,97] | 0,6984 [0,6592; 0,7362] | 13,46 [12,90; 13,92] |
| T6: v6 + 39 cột OSM | 21,41 [19,44; 23,45] | 10,83 [10,03; 11,63] | 43,64 [38,70; 48,05] | 0,6999 [0,6573; 0,7398] | 13,30 [12,84; 13,76] |
| T9: v4 + DINOv3 ảnh 0,6 m | 22,27 [20,24; 24,38] | 11,34 [10,58; 12,22] | 44,46 [39,53; 48,69] | 0,6885 [0,6462; 0,7277] | 14,02 [13,50; 14,48] |

**Nhà (Nhà + Biệt thự/Nhà liền kề)** (n = 18.476 tin phần CV)

| Mô hình | MAE | MdAE | RMSE | R² thang gốc | MdAPE (%) |
|---|---|---|---|---|---|
| v0 | 55,35 [50,56; 60,15] | 37,03 [35,05; 39,35] | 87,45 [77,87; 96,62] | −0,0466 [−0,0774; −0,0226] | 36,96 [35,11; 38,86] |
| v1 | 35,26 [32,45; 38,22] | 20,25 [19,01; 21,50] | 63,15 [56,38; 70,16] | 0,4543 [0,4107; 0,4977] | 20,47 [19,73; 21,22] |
| v2 | 28,31 [25,95; 30,64] | 15,37 [14,31; 16,45] | 54,43 [48,16; 60,72] | 0,5945 [0,5465; 0,6392] | 15,81 [15,24; 16,36] |
| v3 | 26,13 [23,92; 28,34] | 14,22 [13,32; 15,23] | 51,77 [45,43; 57,76] | 0,6332 [0,5806; 0,6857] | 14,51 [13,91; 15,02] |
| v4 | 25,20 [22,96; 27,56] | 13,50 [12,62; 14,40] | 50,72 [44,22; 56,58] | 0,6480 [0,5980; 0,7018] | 13,78 [13,27; 14,34] |
| v5 | 25,26 [22,91; 27,68] | 13,47 [12,58; 14,40] | 51,12 [44,48; 57,05] | 0,6424 [0,5924; 0,6935] | 13,75 [13,18; 14,33] |
| v6 | 24,46 [22,23; 26,80] | 12,80 [11,97; 13,72] | 50,09 [43,53; 56,04] | 0,6567 [0,6073; 0,7102] | 13,18 [12,67; 13,71] |
| T1: v4 + PCA ResNet50 | 25,17 [22,99; 27,45] | 13,45 [12,59; 14,48] | 50,88 [44,30; 56,78] | 0,6457 [0,5948; 0,6998] | 13,77 [13,25; 14,34] |
| T1: v4 + chỉ số phổ | 25,21 [22,97; 27,58] | 13,45 [12,60; 14,43] | 50,95 [44,36; 56,98] | 0,6448 [0,5954; 0,6976] | 13,74 [13,18; 14,27] |
| T1: v4 + địa hình | 25,17 [22,94; 27,51] | 13,40 [12,53; 14,36] | 50,80 [44,33; 56,63] | 0,6469 [0,5959; 0,6998] | 13,75 [13,23; 14,38] |
| T1: v3 + ảnh đủ | 26,07 [23,69; 28,56] | 14,17 [13,22; 15,30] | 51,96 [45,20; 57,99] | 0,6305 [0,5798; 0,6836] | 14,47 [13,93; 15,13] |
| T1: v2 + ảnh đủ | 25,98 [23,63; 28,39] | 14,07 [13,15; 15,12] | 51,70 [44,98; 57,68] | 0,6343 [0,5830; 0,6861] | 14,54 [14,00; 15,10] |
| T2: v4 + DINOv3 Sentinel-2 | 25,32 [23,06; 27,67] | 13,50 [12,61; 14,46] | 51,01 [44,43; 57,00] | 0,6439 [0,5950; 0,6957] | 13,76 [13,23; 14,34] |
| T3: XGBoost | 24,50 [22,28; 26,86] | 12,77 [11,97; 13,78] | 50,17 [43,65; 56,05] | 0,6556 [0,6064; 0,7080] | 13,22 [12,73; 13,79] |
| T6: v6 + 39 cột OSM | 24,38 [22,17; 26,65] | 12,67 [11,96; 13,59] | 50,08 [43,39; 56,07] | 0,6567 [0,6059; 0,7104] | 13,15 [12,67; 13,62] |
| T9: v4 + DINOv3 ảnh 0,6 m | 25,34 [23,04; 27,75] | 13,52 [12,63; 14,56] | 51,04 [44,50; 56,94] | 0,6435 [0,5927; 0,6961] | 13,90 [13,34; 14,40] |

**Đất** (n = 23.881 tin phần CV)

| Mô hình | MAE | MdAE | RMSE | R² thang gốc | MdAPE (%) |
|---|---|---|---|---|---|
| v0 | 49,40 [44,58; 54,71] | 31,39 [29,10; 33,63] | 75,63 [67,23; 83,90] | −0,0844 [−0,1339; −0,0459] | 44,49 [41,56; 47,61] |
| v1 | 26,66 [23,98; 29,68] | 13,99 [12,76; 15,45] | 47,32 [42,32; 52,36] | 0,5755 [0,5294; 0,6163] | 20,54 [19,59; 21,61] |
| v2 | 23,99 [21,64; 26,47] | 12,05 [10,97; 13,17] | 43,99 [39,28; 48,74] | 0,6331 [0,5833; 0,6766] | 18,04 [17,16; 18,81] |
| v3 | 20,52 [18,48; 22,83] | 10,36 [9,47; 11,29] | 39,51 [35,05; 43,69] | 0,7040 [0,6603; 0,7427] | 15,06 [14,41; 15,77] |
| v4 | 19,21 [17,35; 21,26] | 9,65 [8,86; 10,50] | 37,64 [33,23; 41,78] | 0,7314 [0,6856; 0,7723] | 13,89 [13,27; 14,60] |
| v5 | 19,17 [17,23; 21,18] | 9,45 [8,67; 10,38] | 37,74 [33,16; 41,80] | 0,7300 [0,6804; 0,7718] | 13,79 [13,13; 14,40] |
| v6 | 18,71 [16,82; 20,75] | 9,22 [8,44; 10,03] | 37,23 [32,59; 41,43] | 0,7372 [0,6917; 0,7802] | 13,29 [12,74; 13,93] |
| T1: v4 + PCA ResNet50 | 19,10 [17,24; 21,13] | 9,47 [8,67; 10,35] | 37,69 [33,24; 41,88] | 0,7306 [0,6833; 0,7719] | 13,77 [13,17; 14,30] |
| T1: v4 + chỉ số phổ | 19,18 [17,32; 21,23] | 9,61 [8,80; 10,44] | 37,64 [33,28; 41,70] | 0,7314 [0,6837; 0,7745] | 13,85 [13,25; 14,54] |
| T1: v4 + địa hình | 19,16 [17,29; 21,16] | 9,62 [8,81; 10,48] | 37,60 [33,13; 41,66] | 0,7320 [0,6830; 0,7756] | 13,87 [13,25; 14,54] |
| T1: v3 + ảnh đủ | 20,00 [18,03; 22,14] | 9,92 [9,09; 10,88] | 38,98 [34,42; 43,04] | 0,7119 [0,6635; 0,7527] | 14,35 [13,71; 15,03] |
| T1: v2 + ảnh đủ | 19,98 [18,05; 22,07] | 10,03 [9,21; 10,90] | 38,80 [34,34; 42,78] | 0,7145 [0,6656; 0,7556] | 14,57 [13,82; 15,22] |
| T2: v4 + DINOv3 Sentinel-2 | 19,27 [17,36; 21,37] | 9,53 [8,74; 10,38] | 38,02 [33,41; 42,23] | 0,7259 [0,6751; 0,7705] | 13,78 [13,17; 14,37] |
| T3: XGBoost | 18,76 [16,81; 20,78] | 9,22 [8,41; 10,07] | 37,30 [32,88; 41,48] | 0,7362 [0,6899; 0,7781] | 13,40 [12,73; 13,98] |
| T6: v6 + 39 cột OSM | 18,64 [16,72; 20,64] | 9,18 [8,41; 10,06] | 37,18 [32,54; 41,39] | 0,7379 [0,6874; 0,7826] | 13,16 [12,62; 13,80] |
| T9: v4 + DINOv3 ảnh 0,6 m | 19,30 [17,35; 21,34] | 9,64 [8,81; 10,53] | 37,73 [33,27; 41,79] | 0,7301 [0,6802; 0,7727] | 13,87 [13,28; 14,51] |

**Shophouse** (n = 830 tin phần CV)

| Mô hình | MAE | MdAE | RMSE | R² thang gốc | MdAPE (%) |
|---|---|---|---|---|---|
| v0 | 54,89 [35,50; 72,06] | 41,18 [24,67; 58,98] | 80,98 [50,31; 108,35] | −0,2471 [−0,6876; −0,1104] | 41,43 [24,43; 75,63] |
| v1 | 42,15 [24,75; 63,19] | 24,55 [13,97; 44,42] | 69,88 [40,10; 99,13] | 0,0712 [−0,3015; 0,4008] | 26,29 [17,13; 40,19] |
| v2 | 41,70 [24,28; 61,56] | 25,67 [13,92; 49,20] | 68,05 [38,61; 95,40] | 0,1193 [−0,2596; 0,4585] | 26,10 [19,20; 42,12] |
| v3 | 36,18 [20,10; 55,79] | 18,96 [11,78; 36,90] | 63,30 [32,90; 91,38] | 0,2379 [−0,0900; 0,5452] | 21,76 [16,19; 29,33] |
| v4 | 37,12 [22,80; 52,43] | 24,37 [12,62; 39,84] | 60,71 [35,39; 83,63] | 0,2991 [−0,0110; 0,4940] | 24,14 [17,84; 36,02] |
| v5 | 39,07 [23,88; 54,37] | 27,02 [11,78; 43,20] | 62,47 [37,09; 84,28] | 0,2578 [−0,2115; 0,4698] | 24,92 [16,97; 38,66] |
| v6 | 36,14 [21,97; 51,54] | 23,96 [12,17; 39,73] | 59,45 [33,97; 82,32] | 0,3278 [0,0228; 0,5274] | 23,10 [16,76; 35,31] |
| T1: v4 + PCA ResNet50 | 36,39 [21,86; 52,18] | 24,21 [12,77; 36,76] | 60,58 [34,51; 84,55] | 0,3019 [0,0319; 0,5093] | 23,84 [17,46; 33,62] |
| T1: v4 + chỉ số phổ | 39,42 [23,82; 55,26] | 26,40 [12,31; 49,22] | 62,64 [37,96; 84,98] | 0,2538 [−0,2273; 0,4674] | 24,91 [18,06; 41,06] |
| T1: v4 + địa hình | 38,30 [23,31; 53,66] | 25,84 [12,67; 44,26] | 61,77 [36,30; 84,15] | 0,2744 [−0,1162; 0,4773] | 24,63 [17,37; 37,84] |
| T1: v3 + ảnh đủ | 36,20 [21,83; 52,52] | 21,98 [12,50; 36,32] | 60,73 [35,17; 85,00] | 0,2985 [0,0321; 0,4988] | 24,23 [17,36; 31,09] |
| T1: v2 + ảnh đủ | 36,36 [22,42; 52,26] | 23,65 [12,30; 36,62] | 60,54 [35,56; 84,61] | 0,3030 [0,0323; 0,4872] | 24,94 [17,05; 33,58] |
| T2: v4 + DINOv3 Sentinel-2 | 37,41 [22,23; 53,75] | 24,83 [12,54; 39,74] | 61,71 [34,99; 85,87] | 0,2758 [−0,0097; 0,5001] | 24,16 [16,76; 34,57] |
| T3: XGBoost | 36,12 [22,01; 51,37] | 23,93 [12,18; 38,89] | 59,37 [34,08; 82,44] | 0,3296 [0,0482; 0,5338] | 22,75 [16,40; 36,23] |
| T6: v6 + 39 cột OSM | 34,78 [20,96; 51,22] | 21,27 [13,83; 35,90] | 58,83 [32,68; 83,17] | 0,3418 [0,0937; 0,5407] | 23,01 [18,65; 30,82] |
| T9: v4 + DINOv3 ảnh 0,6 m | 39,21 [24,10; 54,47] | 26,44 [13,77; 44,02] | 62,42 [37,18; 84,53] | 0,2589 [−0,1319; 0,4644] | 26,12 [19,57; 38,81] |

**ΔMAE theo cặp** (nhóm chung, n = 43.187; cùng một bộ lấy mẫu lại; âm = sai số nhỏ hơn)

| Phép | ΔMAE (triệu đồng/m²) [KTC 95%] |
|---|---|
| v1 − v0: v1 − v0 | −21,413 [−24,072; −18,746] |
| v2 − v1: v2 − v1 | −4,461 [−5,062; −3,913] |
| v3 − v2: v3 − v2 | −2,952 [−3,681; −2,301] |
| v4 − v3: v4 − v3 | −1,106 [−1,457; −0,718] |
| v5 − v4: v5 − v4 | 0,037 [−0,126; 0,226] |
| v6 − v4: v6 − v4 | −0,616 [−0,767; −0,449] |
| T1 M1: T1: v4 + PCA ResNet50 − v4 | −0,086 [−0,252; 0,078] |
| T1 M2: T1: v4 + chỉ số phổ − v4 | 0,028 [−0,132; 0,193] |
| T1 M3: T1: v4 + địa hình − v4 | −0,021 [−0,159; 0,124] |
| T1 M4: T1: v3 + ảnh đủ − v3 | −0,318 [−0,683; 0,088] |
| T1 M5: T1: v2 + ảnh đủ − v3 | −0,362 [−0,739; 0,056] |
| T1 M6: T1: v2 + ảnh đủ − v2 | −3,314 [−4,213; −2,441] |
| T2 D1: T2: v4 + DINOv3 Sentinel-2 − v4 | 0,091 [−0,076; 0,272] |
| T2 D2: T2: v4 + DINOv3 Sentinel-2 − T1: v4 + PCA ResNet50 | 0,177 [0,040; 0,316] |
| T3: T3: XGBoost − v6 | 0,049 [−0,050; 0,150] |
| T6: T6: v6 + 39 cột OSM − v6 | −0,094 [−0,242; 0,039] |
| T9 E1: T9: v4 + DINOv3 ảnh 0,6 m − v4 | 0,149 [−0,052; 0,362] |
| T9 E2: T9: v4 + DINOv3 ảnh 0,6 m − T2: v4 + DINOv3 Sentinel-2 | 0,058 [−0,123; 0,236] |

- Giới hạn (điểm 183): exp(dự đoán log) gần với trung vị, nên RMSE thang gốc hơi bất lợi. Chỉ số phụ để báo cáo; không thay R² thang log, không dùng để giữ/bỏ.

### AB10. T11: phép đo cho báo cáo tuần 3 (phép đo, không tính phép thử; khai báo decision_log điểm 187–194; `src/w3/t11_do_bao_cao.py`, `results/w3/log_t11.txt`, `results/w3/t11_*.csv`, `docs/w3/phu_luc_A_doi_chieu.md`)

Phần CV, 43.187 tin, lần chia s42; không học mô hình nào.

| Nhóm | n | Giá/m² trung bình | Giá/m² trung vị | Phương sai ln(giá/m²) |
|---|---:|---:|---:|---:|
| Chung | 43.187 | 108,23 | 86,00 | 0,5235 |
| Nhà (Nhà + Biệt thự/Nhà liền kề) | 18.476 | 124,27 | 100,00 | 0,3537 |
| Đất | 23.881 | 95,51 | 72,86 | 0,6096 |
| Shophouse | 830 | 117,40 | 95,14 | 0,2621 |

- Đơn vị giá: triệu đồng/m². Phương sai chia N; nếu chia N − 1 thì là 0,523471.
- MSE = (1 − R²) × 0,523459, kiểm đúng đến 1e-12:
  - v3: 1 − R² 0,1768, MSE 0,0925.
  - v4: 1 − R² 0,1643, MSE 0,0860.
  - v6: 1 − R² 0,1590, MSE 0,0832.
- v0–v6 có lần lượt 2 / 9 / 24 / 26 / 79 / 134 / 79 cột, chưa tính 4 cột mức giá khu vực (v1–v6 đều có 4 cột này).
- v6 dùng **đúng 79 cột của v4**; co_toa_can_ho đã có từ v2. v6 chỉ khác v4 ở tham số.
- Mức giá khu vực ở kịch bản chính, kiểm trên fold đầu của s42: te_unit = te_phuong và n_unit_train = 0 ở 100% tin, cả tập học lẫn tập kiểm tra.
- Có 87 tin có |r| > ln 5:
  - 35 tin giá rao > 5 lần dự đoán; 52 tin giá rao < 1/5 dự đoán.
  - Theo loại hình: 58 Đất, 26 Nhà, 2 Biệt thự, 1 Shophouse; thuộc 79 đơn vị.
  - Danh sách chỉ lưu cục bộ ở `cache/w3/t11_lech_lon_ln5.csv`.
- Nhóm đơn vị (đơn vị lấy mẫu lại của bootstrap) ở phần CV: 2.973, gồm 3.060 đơn vị.

Sai số v6 theo 10 nhóm giá/m² **dự đoán**; KTC bootstrap 1.000 lần theo nhóm đơn vị, cùng bộ lấy mẫu lại với T10. Theo giá rao xem `results/w3/hinh_w3_9.csv`.

| Nhóm | Khoảng giá dự đoán (triệu đồng/m²) | MdAPE % [KTC] | Độ lệch trung vị % [KTC] |
|---:|---|---|---|
| 1 | 1,7–41,2 | 14,5 [12,9; 16,8] | +1,4 [−0,7; +3,9] |
| 2 | 41,2–52,8 | 11,5 [10,6; 12,5] | +0,4 [−1,1; +1,8] |
| 3 | 52,8–63,3 | 11,2 [10,4; 12,0] | +0,4 [−1,1; +1,9] |
| 4 | 63,3–75,1 | 12,2 [11,1; 13,4] | +0,4 [−1,0; +1,6] |
| 5 | 75,1–87,8 | 12,2 [11,4; 12,9] | +0,2 [−0,9; +1,4] |
| 6 | 87,8–102,6 | 13,4 [12,5; 14,1] | +0,3 [−0,9; +1,9] |
| 7 | 102,6–120,3 | 15,1 [14,1; 16,1] | −1,0 [−2,6; +0,9] |
| 8 | 120,3–143,8 | 14,8 [13,8; 15,9] | −1,4 [−3,0; +0,5] |
| 9 | 143,8–181,1 | 15,6 [14,2; 16,9] | −3,6 [−5,5; −1,7] |
| 10 | 181,1–538,0 | 14,9 [13,6; 16,4] | −5,1 [−7,2; −2,1] |

- Hình: `fig_w3_tran_don_vi.png` được vẽ lại với trục 1 − R² và trục MSE; số không đổi. `fig_w3_t2_lang_gieng.png` được tách thành `_dinov3.png` và `_resnet.png`; láng giềng và cosin không đổi.
## Điểm đáng ngờ còn lại (cập nhật theo trạng thái PROTOCOL bản 1, giai đoạn 4; 12/11/2026)
1. **Chưa có nhãn người.** Mọi số về độ chính xác regex, và phân loại nguyên nhân sai số (X3), đều dựa trên nguồn khác: cột gốc, LLM, hoặc nhãn LLM đọc văn bản.
2. **Lỗi nhập giá nằm trong ngưỡng [0,5; 1.500] triệu/m² còn sót lại**, và là nguồn sai số lớn nhất: 18/30 tin sai nhiều nhất (X3), trong đó có kiểu ghi đơn giá triệu/m² vào ô tổng giá. Các tin này nằm cả trong tập học lẫn tập kiểm tra, nên R² bị kéo xuống. Chưa ước được tỉ lệ trên toàn tập.
3. **Ảnh Sentinel-2 10 m không đại diện cho ảnh độ phân giải cao của paper (khoảng 0,3 m).** v5 bị bỏ theo luật 2.2. Kết luận chỉ áp dụng cho Sentinel-2, encoder SSL4EO-S12 đóng băng, PCA 32 chiều gộp theo đơn vị. PCA khớp trên mọi điểm, kể cả điểm của đơn vị thuộc tập kiểm tra cuối (không dùng y; người dùng chấp nhận).
4. **Tọa độ đơn vị có sai số.** Tin mức phường (15,1%) chỉ có tọa độ trung bình phường, và có MdAPE 17,7% so với 12,9% của tin mức đường × phường (X2). Một số tin bị gắn sai vị trí (X3: 2/40 tin đọc).
5. **Rò rỉ nhỏ còn lại:**
   - liên kết (ii) khác phường: 23 tin giữa tập kiểm tra cuối và phần CV; 38 tin trải hai fold của kịch bản chính;
   - phường chưa thấy: khoảng 68 tin có bản gần trùng ở phường khác.

   Số chính là đơn vị chưa thấy, lần chia s42.
6. **v6 được chọn trên chính lần chia s42, nên R² 0,8410 hơi lạc quan.** Con số ít lạc quan hơn: ΔR² trung bình trên s43–s46 là +0,0058, R² v6 ở s43–s46 là 0,8381–0,8417. Con số trung thực là điểm trên tập kiểm tra cuối (chưa chấm).
7. **Shophouse (830 tin phần CV) dự đoán kém:** R² 0,485, MdAPE 23,1% (v6). 9/10 tin sai nhiều nhất là tin dự án (giá đặt cọc, vốn ban đầu, giá quảng cáo). Bước 6 của phễu đã loại 6,07% Shophouse.
8. **Mô hình thiếu biến loại đất (thổ cư / nông nghiệp / cây lâu năm)** và không phân biệt được khách sạn lớn (giá gồm công trình). 5/30 tin sai nhiều nhất thuộc nhóm này.
9. **Phường chưa thấy chỉ có 47 nhóm**, nên khoảng tin cậy rất rộng. Kịch bản tin tương lai chỉ có một lần chia (11.545 tin kiểm tra). Hai kịch bản này chỉ để báo cáo.
10. **59/132 dòng sổ kết quả (giai đoạn 3) có `git_commit` mang hậu tố `+sua_chua_commit`**, do file .py chưa theo dõi. Code đã chạy không khác commit d807fc6. `git_commit()` đã sửa ở giai đoạn 4.
11. **Giá là giá rao, không phải giá giao dịch.** Kết quả chỉ áp dụng cho tin có ghi tên đường (giới hạn bước 4, PROTOCOL 5).
12. **Bản đăng lại có tiêu đề viết lại** (thêm 25/11/2026 theo rà soát độc lập, decision_log điểm 336): luật khử trùng lặp không bắt được bản đăng lại khi tiêu đề bị viết lại. Phiên rà soát ước khoảng 220–440 tin như vậy; bỏ các tin này thì v7 − v6 không đổi.
13. **Một số bước không giám sát có dùng tin tập khóa** (không dùng y; thêm 25/11/2026, điểm 336):
    - PCA ảnh khớp trên mọi điểm lấy mẫu (điểm 180);
    - trọng số số tin khi gộp đặc trưng OSM lên phường (Phụ lục A, điểm 10);
    - bảng tóm tắt cột OSM của T6 (điểm 141);
    - tọa độ dự án chung cư tự động (điểm 265–266, đếm trên văn bản);
    - danh mục giá trị của biến phân loại nhà đất.
    Không bước nào dùng giá của tin tập khóa.

## AC. Tuần 4 (từ 22/11/2026; spec `docs/w4/SPEC_TUAN4.md`, decision_log điểm 205–227; chỉ phần CV, s42)

### AC1. Việc 1: mức sẵn sàng dữ liệu (phép đo; `src/w4/do_san_sang.py`, `results/w4/do_san_sang.json`)
- **Chung cư Đà Nẵng:**
  - Sau khử trùng lặp còn 7.468 tin; nới bước 4 thành "đường hoặc tên dự án" thì còn 10.116.
  - 84,0% tin có tên dự án, 73 dự án; 44 dự án có ≥ 10 tin chứa 98,5% số tin có tên dự án.
  - Khớp tên với OSM: đúng tên 16,2% số tin có tên dự án; khớp lỏng có vẻ đúng thêm 11,6% (mới đọc tên, chưa kiểm bản đồ).
- **Sau khử trùng lặp:** Hà Nội nhà đất 268.868 tin, chung cư 75.099; TP. HCM nhà đất 306.313, chung cư 45.576.
- **Bản đăng trùng trải 2 fold:** kịch bản chính 19 nhóm (38 tin); tin tương lai 259 nhóm (xem AC2).

### AC2. Đính chính kịch bản tin tương lai (phép đo; `src/w4/w4_dc_tin_tuong_lai.py`, `results/w4/w4_dc_tin_tuong_lai.csv`)
- Bỏ khỏi phần kiểm tra 272/11.545 tin (2,36%, 259 nhóm tài sản) có bản sao ở phần học. Không học lại mô hình.

| | T (cũ, n 11.545) | T_sạch (n 11.273) | Hiệu |
|---|---|---|---|
| R² v2 | 0,8697 | 0,8680 | −0,0017 |
| R² v3 | 0,8714 | 0,8697 | −0,0017 |
| R² v4 | 0,8738 | 0,8721 | −0,0017 |
| R² v6 | 0,8836 | 0,8818 | −0,0018 |
| ΔR² tọa độ (v3 − v2) | +0,0017 [−0,0005; +0,0041] | +0,0017 [−0,0006; +0,0040] | 0,0000 |
| ΔR² OSM (v4 − v3) | +0,0024 [+0,0008; +0,0040] | +0,0024 [+0,0007; +0,0040] | 0,0000 |

- **Kết luận:** rò rỉ làm R² của kịch bản tin tương lai cao hơn **ít nhất** 0,002 (chỉ bỏ bản sao đã biết; bản gần trùng chưa bắt được có thể làm phần rò rỉ lớn hơn; đính chính theo rà soát độc lập, decision_log điểm 336). Không đổi kết luận về tọa độ và OSM.

### AC3. 2c: tin rao lệch giá (phép đo; `src/w4/w4_2c_rao_lech.py`, `results/w4/w4_2c_chi_so.csv`, `w4_2c_do_nhay.csv`). **Bản sửa lỗi 22/11/2026 (decision_log điểm 219–220)**
- 768 nhóm đổi giá (249 giảm, 519 tăng), 453 nhóm đơn vị.
- Kiểm tay 30 nhóm: 28 cùng tài sản, 1 khác tài sản, 1 không rõ (ngưỡng dừng là 6).
- **Sửa lỗi:**
  - Bản đầu khử thời gian bằng chênh dự đoán của v6, tức Δ = r6_l − r6_f, nên phép so nghiêng sẵn về phía v6.
  - Bản sửa dùng Δ_mới = Δ_thô − τ, với τ = μ(tháng lần cuối) − μ(tháng lần đầu) lấy từ bảng trung bình tháng của B0. Cách khử này như nhau cho cả ba mô hình.
  - τ: trung vị +0,041; p5 −0,009; p95 +0,160; 26,3% số nhóm có τ = 0.
  - Bản cũ chỉ còn trong log (và commit e7e9bfd).

| Chỉ số | Δ | v6 | v1 | B0 (trung bình theo tháng) |
|---|---|---|---|---|
| P1 Spearman(r_f, Δ) | Δ_mới | −0,177 [−0,247; −0,104] | −0,087 [−0,159; −0,014] | −0,069 [−0,153; +0,007] |
| E2 = P2 − E0 | Δ_mới | +0,068 [+0,033; +0,102] | +0,018 [−0,020; +0,057] | +0,025 [−0,009; +0,061] |
| P1 | Δ thô | −0,111 [−0,183; −0,040] | −0,010 [−0,079; +0,061] | −0,012 [−0,091; +0,062] |
| E2 | Δ thô | +0,047 [+0,015; +0,079] | +0,007 [−0,026; +0,042] | +0,041 [+0,008; +0,074] |

| Hiệu | Δ_mới | Δ thô |
|---|---|---|
| dP1 = P1(v6) − P1(B0) | −0,108 [−0,188; −0,021] | −0,099 [−0,175; −0,022] |
| dE2 = E2(v6) − E2(B0) | +0,042 [−0,002; +0,083] | +0,006 [−0,031; +0,042] |
| P3 = P1(v6) − P1(v1) | −0,090 [−0,148; −0,034] | −0,101 [−0,157; −0,043] |

- **Theo quy tắc ghi trước (điểm 208, áp cho Δ_mới):** "chưa thấy v6 khác mô hình không biết gì".
  - KTC của dP1 nằm dưới 0, nhưng KTC của dE2 chứa 0.
  - P3 nằm dưới 0, nhưng quy tắc chỉ xét P3 khi hai điều kiện đầu đạt.
- **Độ nhạy (Δ_mới):**
  - ĐN1, bỏ |Δ thô| > ln 2 (764 nhóm): dP1 −0,098 [−0,182; −0,010]; dE2 +0,039 [−0,006; +0,081].
  - ĐN3, cách ≥ 14 ngày (580 nhóm): dP1 −0,088 [−0,193; +0,027]; dE2 +0,035 [−0,019; +0,084].
  - **ĐN2, r trừ trung bình đơn vị (756 nhóm): dấu đảo.** dP1 +0,056 [−0,009; +0,118]; dE2 −0,022 [−0,059; +0,015]; P1 của B0 là −0,267, mạnh hơn v6 (−0,212).
  - Cách đọc (sửa theo rà soát độc lập, điểm 336): ĐN2 đo **lệch so với trung bình đơn vị**, tức sai số của tin trừ trung bình sai số của các tin cùng đơn vị. Với đại lượng này, mốc không biết gì làm tốt ngang (hoặc hơn) v6. Không suy ra được người bán tự sửa giá theo mức nào.
- P4 (trung vị |r_f| ở C trừ ở K): v6 −0,023 [−0,046; +0,003]; B0 +0,059 [−0,044; +0,146].
- **Chốt (người dùng, 22/11/2026): kết luận âm tính theo quy tắc ghi trước; không làm thêm.**
  - Độ nhạy 2 (ĐN2, lệch so với trung bình đơn vị) cho thấy: khi trừ trung bình đơn vị, mô hình không biết gì cũng bắt được phần thay đổi giá, ngang hoặc hơn v6.
  - Sai số của v6 không chứa tín hiệu "rao lệch giá" nào rõ hơn mốc. Không dùng 2c làm bằng chứng rằng sai số còn lại của v6 là do người bán rao lệch.

### AC4. 2a: bậc thang vị trí (12 phép phân tích; `src/w4/w4_2a_thang_vi_tri.py`, `results/w4/w4_2a.csv`)
- L0 (22 cột, không có hai cờ vị trí đọc từ mô tả, không mức giá khu vực): R² 0,4452 ở kịch bản chính, 0,3875 ở kịch bản phường chưa thấy.

| Dạng (so với L0) | Đơn vị chưa thấy s42 | Phường chưa thấy |
|---|---|---|
| K1 mức giá khu vực | +0,3434 [+0,3220; +0,3652] | −0,0526 [−0,2945; +0,2577] (không phân biệt được) |
| K2 tọa độ | +0,3766 [+0,3570; +0,3980] | +0,3450 [+0,2563; +0,4283] |
| K3 OSM | +0,3834 [+0,3602; +0,4071] | +0,3978 [+0,3190; +0,4723] |
| K4 ảnh (55 cột) | +0,3727 [+0,3527; +0,3944] | +0,3282 [+0,1836; +0,4268] |
| K6 vị trí đọc từ mô tả | +0,0576 [+0,0475; +0,0671] | +0,0641 [+0,0340; +0,0896] |
| K5 cả năm dạng (= v5) | +0,3894 [+0,3684; +0,4118] | +0,4137 [+0,3577; +0,4821] |

- **Đứng riêng**, mỗi dạng vị trí (trừ K6) lấy được 79–98% tổng mức tăng của K5. Mức trùng (mô tả): 1,144 ở kịch bản chính, 0,669 ở kịch bản phường chưa thấy.
- **Ở kịch bản phường chưa thấy**, mức giá khu vực (chỉ còn cấp quận) không thêm gì; OSM đứng riêng lấy được 96% của K5.

### AC5. 2b: vector mô tả, chưa chạy phép thử (dừng ở cổng (d))
- **Che nhãn** (`src/w4/w4_2b_che.py`):
  - Cổng (a) 0, (b) 0.
  - Cổng (c) lần đầu tìm ra một chỗ lộ thật ("sáu mươi ba mét"); đã mở rộng luật, còn 0 chuỗi số viết bằng chữ dạng giá hoặc diện tích.
  - LLM đọc 50 tin: 0 lộ. 10 tin để người dùng đọc lại: `cache/w4/2b_cong_d_10_tin.txt`.
- **Chạy thử 500 tin:** 6,6% bị cắt ở 256 token, nên giữ `vietnamese-embedding`. 5,0 tin/giây, ước 144 phút cho toàn phần CV.

### AC6. 2b: phép thử (decision_log điểm 221–225; `src/w4/w4_2b_phep_thu.py`, `results/w4/w4_2b.csv`, `w4_2b_phan_ra.csv`, `w4_2b_do_che.csv`)
- **Cổng (d) đạt:** người dùng đọc lại 10 tin, xác nhận sạch.
- **Nhúng toàn phần CV:** 43.187 văn bản đã che; 6,5% bị cắt ở 256 token; mất 1.016 phút trên CPU (ước 144 phút; các lô văn bản dài chậm hơn nhiều).
- **PCA:** 32 thành phần, khớp trong từng fold, giữ 64,1–64,2% phương sai.
- md5 7 file đầu vào khớp registry, nên dùng lại dự đoán ngoài fold của v6 và v2.

| Phép | Loại | R² nền → mới | ΔR² [KTC 95%] | MdAPE nền → mới | ΔMAE (triệu/m²) | Kết luận theo quy tắc |
|---|---|---|---|---|---|---|
| D-txt = v6 + 32 PCA văn bản | QĐ | 0,8410 → 0,8469 | +0,0059 [+0,0036; +0,0089] | 13,38% → 13,45% | −0,27 | **GIỮ: là v7** |
| A-txt = v2 + 32 PCA văn bản | PT | 0,7908 → 0,8041 | +0,0133 [+0,0100; +0,0170] | 17,16% → 16,90% | −0,78 | có đóng góp |

- **D-txt qua quy tắc giữ** (KTC > 0 và ΔR² ≥ 0,005); theo điểm 218, đây là v7 = v6 + 32 cột PCA văn bản đã che, `V6_PARAMS`.
  - **v7 là mô hình cuối nhà đất** (người dùng chấp nhận kết luận của phép đo che/chưa che, 24/11/2026; decision_log điểm 281).
  - ΔR² vượt ngưỡng 0,005 không nhiều: điểm ước lượng 0,0059, đầu dưới KTC 0,0036.
  - MdAPE nhích lên 0,07 điểm % trong khi MAE giảm, tức phần cải thiện nằm ở các tin sai số lớn.
- **Phân rã sai số giữa/trong đơn vị** (G*, như T11b):
  - v6: 1 − R² 0,1590 = giữa 0,0360 [0,0292; 0,0440] + trong 0,1230; phần giữa 22,7% [19,1; 26,3].
  - D-txt: 1 − R² 0,1531 = giữa 0,0328 [0,0272; 0,0392] + trong 0,1203; phần giữa 21,4% [18,3; 24,9].
  - Văn bản giảm sai số ở cả hai tầng: phần giữa đơn vị giảm 0,0032, phần trong đơn vị giảm 0,0027.
- **Phép đo che/chưa che** (điểm 225; 5.000 tin, ridge, 5 fold s42; R² ngoài fold):

| Mục tiêu | Vector chưa che | Vector đã che | Chênh |
|---|---|---|---|
| ln(diện tích) | 0,4459 | 0,3495 | 0,0964 |
| ln(giá) | 0,5611 | 0,4951 | 0,0660 |
| y = ln(giá/m²) | 0,5184 | 0,5111 | 0,0073 |

  - Che làm giảm rõ thông tin về diện tích và tổng giá, nhưng gần như không đổi thông tin về giá/m².
  - Cách đọc: thông tin về giá/m² trong vector văn bản chủ yếu đến từ phần chữ (vị trí, loại hình, mô tả), không đến từ con số. Vector đã che vẫn đoán được ln(diện tích) với R² 0,35, vì mô tả loại căn và quy mô (số phòng viết bằng chữ, "biệt thự", "lô góc"…) gắn với diện tích. Diện tích vốn đã là đầu vào của v6.
  - Phép đo này không chứng minh 0 rò rỉ, chỉ cho thấy phần con số không phải nguồn chính của tín hiệu.

### AC7. 2b: hiệu phân rã v7 − v6 và trần cấp đơn vị (phép đo; decision_log điểm 256; `results/w4/w4_2b_phan_ra_hieu.csv`)

| Thành phần (thang 1 − R²) | v6 | v7 (D-txt) | v7 − v6 (KTC theo cặp) |
|---|---|---|---|
| Giữa đơn vị G*/(NV) = trần cấp đơn vị | 0,0360 [0,0292; 0,0440] | 0,0328 [0,0272; 0,0392] | −0,0032 [−0,0060; −0,0012] |
| Trong đơn vị (T + J s²)/(NV) | 0,1230 [0,1112; 0,1351] | 0,1203 [0,1089; 0,1320] | −0,0027 [−0,0038; −0,0016] |
| Tỉ lệ phần giữa G*/Σr² | 22,7% [19,1; 26,3] | 21,4% [18,3; 24,9] | −1,2 điểm % [−2,3; −0,3] |
| 1 − R² | 0,1590 | 0,1531 | −0,0059 [−0,0092; −0,0035] |

- Phần giảm 0,0059 chia gần đều: 54% ở phần giữa đơn vị, 46% ở phần trong đơn vị. KTC của cả hai đều không chứa 0.
- Trần cấp đơn vị của v7 còn 0,033 (v6: 0,036). Văn bản đã lấy được một phần nhỏ của trần đó, và giảm cả phần sai số trong đơn vị, là phần mà đặc trưng cấp đơn vị không với tới được.

### AC8. Chung cư Đà Nẵng: dữ liệu, tập khóa, regex, c0–c2 (decision_log điểm 226–264; `docs/w4/SPEC_CHUNG_CU.md`)
- **Phễu:** 185.973 → … → 19.690 (bước 4 nới: phường và (đường hoặc dự án)) → khử trùng lặp luật C → **9.449 tin**. Cờ quảng cáo mở bán: 30,7%.
- **Gán dự án luật bản 2:** đúng 27/28 trên mẫu kiểm 5; người dùng đã đọc chéo. 85 dự án, 93,7% số tin có dự án.
- **Tập khóa** (md5 0f6f647e…): 1.585 tin (16,8%), 102 nhóm dự án, 28 dự án có tên. Lớn nhất: The Filmore 210, Sun Ponte Residence 187, The Sang Residence 162. Phần CV 7.848 tin.
- **Regex:**
  - bản 1 đạt 8/16 đặc trưng;
  - bản 2 (50 tin mới) chỉ thêm nội thất đầy đủ (precision 0,88);
  - bộ cuối 9 đặc trưng.
- **c0–c2** (dự án chưa thấy, KTC theo nhóm dự án):

| Bậc | R² [KTC 95%] | MdAPE | Phép so |
|---|---|---|---|
| c0 cột gốc | −0,109 [−0,358; +0,027] | 26,5% | — |
| c1 + regex | −0,049 [−0,283; +0,077] | 24,6% | +0,059 [−0,006; +0,132], không giữ |
| c2 + mức giá khu vực | +0,091 [−0,126; +0,201] | 20,0% | +0,140 [−0,056; +0,350], không giữ |

- **Phép đo mô tả** (ghi sau khi chạy):
  - mốc trung bình phần học có R² −0,019;
  - 5 dự án có mức giá cực đoan (Times Square, The Legend, Ori Garden, …) chiếm 41–49% tổng bình phương sai số.
- **Cách đọc:** với dự án chưa thấy, mức giá riêng của dự án chi phối; các cột của căn hộ không đoán được mức đó. Phần vị trí (c3 trở đi, d1–d3) chờ tọa độ dự án.


### AC9. Chung cư Đà Nẵng: tọa độ tự động, c3–c6, d1–d3 (decision_log điểm 265–291; `src/w4/cc_toa_do_tu_dong.py`, `cc_dac_trung_vi_tri.py`, `cc_mo_hinh_vi_tri.py`; `results/w4/cc_c3_c6.csv`, `cc_d1_d3.csv`, `cc_phan_ra.csv`, `log_cc_c3_d3.txt`)
- **Tọa độ dự án tự động** (thay cho định vị tay):
  - bậc 1, tên dự án có trong OSM: 18 dự án, 29,7% số tin;
  - bậc 2, giao lộ nhắc trong tin: 28 dự án, 46,6%;
  - bậc 3, giữ vị trí cấp đường/phường: 23,7%.
  - Giới hạn: tọa độ gần đúng. Bậc 2 lệch tòa thật khoảng vài chục đến vài trăm mét.
- **Thang** (dự án chưa thấy, phần CV 7.848 tin, KTC theo nhóm dự án; nguồn (b) = tọa độ dự án):

| Bậc | R² [KTC 95%] | MdAPE | Phép so | Kết luận |
|---|---|---|---|---|
| c0 cột gốc | −0,109 [−0,358; +0,027] | 26,5% | — | — |
| c3 + tọa độ | +0,198 [−0,165; +0,397] | 18,6% | c3 − c0 = +0,307 [+0,075; +0,506] | **GIỮ** |
| c4 + OSM (53 cột) | +0,068 [−0,322; +0,294] | 25,7% | c4 − c3 = −0,130 [−0,384; +0,107] | không giữ |
| c5 + ảnh (55 cột), PT | −0,059 [−0,461; +0,172] | 27,8% | c5 − c4 = −0,127 [−0,318; +0,035] | không phân biệt được với 0 |
| c6 = c4, tham số v6 | +0,071 [−0,303; +0,299] | 25,6% | c6 − c4 = +0,002 [−0,074; +0,095] | không giữ |

- **Bậc cuối chung cư: c3** (cột gốc + tọa độ dự án).
- **d1–d3: tọa độ dự án (b) so với vị trí cấp đường/phường (a)**, trên E = 6.408 tin của 36 dự án bậc 1, 2:

| Tập so | d1 (tọa độ) | d2 (+ OSM), QĐ chính | d3 (+ ảnh), PT |
|---|---|---|---|
| E (phép thử) | +0,005 [−0,172; +0,150] | −0,147 [−0,531; +0,180] | −0,212 [−0,624; +0,101] |
| Chỉ bậc 1 (độ nhạy; 2.713 tin) | −0,005 [−0,193; +0,149] | −0,222 [−0,693; −0,042] | −0,317 [−1,133; +0,003] |
| Bỏ 5 dự án ghi nhầm đường/phường (phép đo; 5.035 tin) | −0,036 [−0,222; +0,106] | −0,134 [−0,635; +0,184] | −0,223 [−0,778; +0,097] |
| Toàn phần CV (mô tả) | −0,020 [−0,178; +0,095] | −0,078 [−0,376; +0,168] | −0,144 [−0,452; +0,107] |

- **Kết luận (theo d2):** tọa độ dự án tự động **không phân biệt được** với vị trí cấp đường/phường. Ở bậc 1, thêm OSM tại điểm dự án làm kém.
- **Dự án ghi nhầm đường/phường** (≥ 10% số tin có vị trí ghi trong tin lệch xa điểm dự án): Sun Costa Residence, Capital Square, Masteri Rivera, Novotel Premier Han River, Dream Home. Bỏ các dự án này thì không có mức tăng nào. Trước khi bỏ cũng không có mức tăng.
- **Cách đọc (sau khi chạy, chưa kiểm):** mỗi dự án chỉ có một vector OSM/ảnh, nên cây có thể học thuộc mức giá từng dự án qua vector đó, rồi đoán sai cho dự án chưa thấy. Nguồn (a) lấy trung bình nhiều điểm dọc đường, nên ít bị như vậy hơn.
- **Phân rã sai số giữa/trong đơn vị** (đơn vị = dự án hoặc đường × phường; 140 đơn vị):
  - c0: phần giữa đơn vị 56,2% [42,3; 68,1];
  - c3: phần giữa đơn vị 55,6% [41,4; 68,0].
  - Khác nhà đất Đà Nẵng (v6: 22,7%): ở chung cư, hơn một nửa sai số là mức giá chung của dự án chưa đoán được.
- **Số phép thử: 35.**

### AC10. TP. HCM nhà đất (spec `docs/w4/SPEC_HCM.md` bản 2; decision_log điểm 282–301; `src/w4/hcm_*.py`, `results/w4/hcm_*`)
- **Phễu:** 1.357.526 tin → 633.543 (đủ đường, phường, quận) → 632.922 (giá/m² trong [0,5; 1.500] triệu) → khử trùng lặp → **306.567 tin**. Chạm trần giá/m²: 0,086%. Bước 6 chỉ gắn cờ (0,72% tin nhà), khác Đà Nẵng (loại).
- **Kiểm tay** (LLM đọc): 30 nhóm trùng lặp có 0 nhóm khác tài sản; 30/30 cặp tên đường → khóa đúng. Không phải dừng.
- **Tập khóa** (md5 457318288feb…): 50.213 tin (16,4%). Phần CV 256.354 tin.
- **Regex** (50 tin, nhãn mù): 5 số đo đạt (số tầng 0,90; còn lại 1,00).
  - `co_mat_tien` (0,67) và `co_khu_do_thi` (0/5) không đạt. Sửa một lần, chấm trên 50 tin mới: 0,68 và 0,33, vẫn không đạt, nên **bỏ khỏi h2**.
  - Lý do: ở TP. HCM, "mặt tiền 4m" thường chỉ bề ngang; "khu dân cư" là lời quảng cáo chung.
- **Thang** (đơn vị chưa thấy s42, KTC theo nhóm đơn vị; phương sai y 0,569; Đà Nẵng đặt cạnh, phương sai y khác):

| Bậc | R² [KTC 95%] | MdAPE | Phép so | Đà Nẵng (s42) |
|---|---|---|---|---|
| h0 tuyến tính | 0,203 [0,175; 0,229] | 36,2% | — | v0 0,052 |
| h1 cột gốc + mức giá khu vực | 0,710 [0,689; 0,729] | 19,5% | mô tả | v1 0,726 |
| h2 + regex, cờ | 0,777 [0,761; 0,792] | 17,3% | +0,067 [+0,061; +0,072], **giữ** | v2 0,791 |
| h2p tham số v6 | 0,786 [0,771; 0,800] | 16,8% | +0,009 [+0,008; +0,010], **giữ** | v6 0,841 (có tọa độ, OSM) |
| h7 + 32 PCA văn bản đã che | 0,800 | 16,5% | +0,0146 [+0,0132; +0,0161], **giữ** | v7 0,847 |

- **Bậc cuối TP. HCM: h7** (h2p là bậc cuối trước khi chạy h7).
- **Kết quả chính (i): phân rã sai số của h2p.** Phần giữa đơn vị 13,0% [11,5; 14,5], phần trong đơn vị 87,0%. Đà Nẵng v6: 22,7% / 77%. Ở cả hai thành phố, phần lớn sai số nằm giữa các tin trên cùng đoạn đường. v6 có tọa độ và OSM, h2p không có, nên chỉ so hướng, không so số.
- **Kết quả chính (ii): mức mất khi phường chưa thấy.**

| | Kịch bản chính | Phường chưa thấy | Mất |
|---|---|---|---|
| h1 | 0,710 | 0,648 | 0,062 |
| h2 | 0,777 | 0,728 | 0,049 |
| Đà Nẵng v1 | 0,726 | 0,222 | 0,504 |
| Đà Nẵng v2 | 0,791 | 0,362 | 0,429 |

  - Ở TP. HCM, mức giá khu vực gần như không hỏng khi bỏ một phường: mỗi quận có khoảng 12 phường, nên mức giá cấp quận vẫn sát. Ở Đà Nẵng, mức giá khu vực hỏng nặng (47 phường, giá trong quận chênh nhiều).
  - h2 − h1 ở phường chưa thấy (PT): +0,080 [+0,071; +0,092].
- **(iii) h7** (decision_log điểm 302–306): h7 − h2p = +0,0146 [+0,0132; +0,0161], MdAPE 16,80% → 16,54%, **giữ**. Phân rã h7: giữa đơn vị 0,0249 + trong đơn vị 0,1747; phần giữa 12,5% [11,0; 14,0]. Phần giảm nằm chủ yếu trong đơn vị (khoảng 81%); Đà Nẵng v7 − v6 chia gần đều. So điểm, không có KTC cho hiệu phân rã.
- **Số phép thử: 39.**

### AC11. Chung cư: chẩn đoán vì sao c0 kém mốc trung bình (phép đo, không là phép thử; decision_log điểm 307–309; `src/w4/cc_chan_doan.py`, `results/w4/cc_chan_doan_*.csv`, `log_cc_chan_doan.txt`; hình `figures/fig_w4_cc_chan_doan_gia_du_an.png`)
- **Kiểm đường ống:** nhãn, fold, đường chạy đều khớp (lệch 0; 0/140 nhóm dự án nằm ở hai fold).

| Phép đo | Mốc trung bình | c0 | c3 | Ghi chú |
|---|---|---|---|---|
| Fold dự án s42 (kịch bản chính) | −0,019 [−0,131; −0,001] | −0,109 [−0,358; +0,027] | +0,198 [−0,165; +0,397] | |
| Chia ngẫu nhiên theo nhóm tài sản | −0,000 | +0,286 [+0,122; +0,380] | +0,683 [+0,522; +0,783] | dự án đã thấy |
| R² trong dự án, fold dự án | | −0,472 [−0,771; −0,293] | −0,080 [−0,272; +0,009] | 32,4% phương sai y nằm trong dự án |
| R² trong dự án, chia ngẫu nhiên | | −0,300 [−0,524; −0,176] | +0,106 [+0,051; +0,166] | nhà đất, trong đơn vị: v6 +0,489, v7 +0,500 |
| Bỏ tin quảng cáo, học lại (5.284 tin) | −0,010 | −0,141 | +0,191 | |

- **Mô hình đơn giản trên cột c0 (fold dự án):**
  - tuyến tính chỉ ln diện tích −0,024; tuyến tính đủ cột −0,045; LightGBM nông −0,039.
  - Hiệu so với mốc từ −0,005 đến −0,026, KTC đều chứa 0. c0 `PARAMS_V4` kém mốc 0,090.
- **Đọc tay 20 tin** của 5 dự án có tổng bình phương sai số lớn nhất (Times Square, Legend City, Masteri Rivera, Ori Garden, FPT Plaza):
  - 16 tin là giá bán từng căn, 4 tin là giá đại diện; 0 tin sai giá hay diện tích.
  - Mức giá cực đoan (khoảng 150 và 25–30 triệu/m²) là thật.
- **Lỗi nhãn:** 22 tin (0,28%) có giá/m² ngoài [15; 400] triệu, chiếm khoảng 11% tổng bình phương sai số. Bỏ ra không đổi kết luận.
- **Kết luận:**
  - Không phải lỗi pipeline.
  - Nguyên nhân chính: chênh lệch giá giữa dự án (68% phương sai) không đoán được từ đặc trưng của căn. Thêm một phần nhỏ do mô hình sâu học thuộc "dấu vân tay" dự án.
  - Không chạy lại c0–c6; bậc cuối giữ c3 (chờ người dùng duyệt).
- **Đặt cạnh nhà đất:** phương sai y chung cư 0,172, nhà đất 0,524.

| Chung cư (fold dự án) | R² | MdAPE | RMSE log | Nhà đất (fold đơn vị s42) | R² | MdAPE | RMSE log |
|---|---|---|---|---|---|---|---|
| mốc trung bình | −0,019 | 20,7% | 0,419 | mốc trung bình | −0,001 | 42,1% | 0,724 |
| c0 | −0,109 | 26,5% | 0,437 | v0 | 0,052 | 41,4% | 0,704 |
| c1 | −0,049 | 24,6% | 0,425 | v1 | 0,726 | 20,6% | 0,379 |
| c2 | 0,091 | 20,0% | 0,396 | v2 | 0,791 | 17,2% | 0,331 |
| **c3 (bậc cuối)** | 0,198 | 18,6% | 0,371 | v3 | 0,823 | 14,9% | 0,304 |
| c4 | 0,068 | 25,7% | 0,400 | v4 | 0,836 | 14,0% | 0,293 |
| c5 | −0,059 | 27,8% | 0,427 | v5 | 0,835 | 13,9% | 0,294 |
| c6 | 0,071 | 25,6% | 0,400 | v6 | 0,841 | 13,4% | 0,289 |
| c3, nguồn (a) | 0,218 | 19,0% | 0,367 | **v7 (cuối)** | 0,847 | 13,4% | 0,283 |

- **Kết luận cho báo cáo:**
  - Sai số % của chung cư c3 (18,6%) nằm giữa nhà đất v1 và v2.
  - R² thấp vì hai lẽ: phương sai giá chung cư chỉ bằng khoảng 1/3 nhà đất, và phần lớn phương sai đó là mức giá riêng của từng dự án.
  - Khi dự án đã có trong dữ liệu học, c3 đạt R² 0,68 và MdAPE 8,7%.
- **Hình `fig_w4_cc_chan_doan_gia_du_an.png`, kết luận:** Trung vị giá/m² của 32 dự án lớn trải từ khoảng 34 triệu (Ori Garden) đến khoảng 204 triệu (M Landmark Residence), tức gấp khoảng 6 lần; khoảng giữa p25–p75 trong từng dự án hẹp hơn nhiều so với khoảng chênh giữa các dự án. Vì vậy, khi dự án chưa thấy, sai số chủ yếu là mức giá chung của dự án, và đặc trưng của từng căn không bù được phần này.
- **Người dùng chấp nhận chẩn đoán (25/11/2026; decision_log điểm 310):** giữ c3, không chạy lại c0–c6. Báo chung cư bằng MdAPE và RMSE thang log cạnh R². Phát hiện chính: khi dự án đã có trong dữ liệu học, c3 đạt MdAPE 8,7%; cái khó là dự án mới (68% phương sai nằm giữa các dự án).

### AC12. 7a–7c: điều chỉnh đặc trưng, lọc đặc trưng, ghép mô hình (nhà đất Đà Nẵng, nền v7; decision_log điểm 310–324; spec `docs/w4/SPEC_NHA_DAT_7ABC.md`)

| Phép (QĐ) | Nội dung | R² | ΔR² [KTC 95%] so với nền | MdAPE | Kết luận |
|---|---|---|---|---|---|
| nền v7 | | 0,8469 | | 13,45% | |
| 7a | OSM theo Phụ lục A (tách chợ/siêu thị khỏi cửa hàng tiện lợi; khử trùng lặp; tổng tiện ích chỉ 10 nhóm) + gộp cách viết hướng nhà (13 → 9) | 0,8462 | −0,0007 [−0,0016; +0,0001] | 13,52% | không giữ |
| 7b | Lọc đặc trưng trong fold học (gần như hằng; \|Spearman\| ≥ 0,95; gain < 0,1%): 115 → 90–95 cột | 0,8439 | −0,0029 [−0,0061; −0,0010] | 13,57% | làm kém |
| 7c | Ghép LightGBM + XGBoost + Ridge, trọng số trong fold học (khoảng 0,5 / 0,5 / 0) | 0,8470 | +0,0001 [−0,0007; +0,0007] | 13,42% | không giữ (luật (a) và (c)) |

- **Không có v8; v7 vẫn là mô hình cuối nhà đất.** Số phép thử: 42.
- **7a, kiểm:**
  - Cột cũ tính lại khớp bản đã lưu, lệch 0.
  - Kiểm bằng mắt 6 đơn vị (`figures/fig_w4_7a_kiem_osm.png`): ở An Thượng, nhóm "chợ/siêu thị" cũ đếm 56–57 đối tượng, gần như toàn là cửa hàng tiện lợi; nhóm mới cho 0 chợ và 2–3 siêu thị.
  - Lần chạy đầu có lỗi code (bỏ nhầm 2 cột khoảng cách tới chợ). Đã sửa và chạy lại đúng spec; hai lần cùng kết luận.
- **Hạn chế:** khoảng cách tới viền vùng và vùng multipolygon không làm, vì cần tải dữ liệu OSM.
- **Kết luận cho báo cáo:**
  - Ba cách tinh chỉnh trên cùng dữ liệu đều đổi R² không quá 0,003; v7 đã gần trần của hướng này.
  - Sửa định nghĩa OSM cho đúng nghĩa không thêm thông tin dự báo, vì tọa độ, mức giá khu vực và văn bản đã mang phần lớn thông tin vị trí.
  - Ghép XGBoost chỉ giảm MSE trong fold khoảng 0,5%, không thấy được ở phần kiểm tra.

### AC13. Chỉ số sai số ngoài R² (phép đo, không tính phép thử; decision_log điểm 325–327; `src/w4/do_sai_so_thang_goc.py`, `results/w4/sai_so_thang_goc.csv`, `sai_so_theo_nhom_gia.csv`)
Dự đoán ngoài fold đã lưu (s42; chung cư fold dự án). Thang gốc P = exp(y), không hiệu chỉnh độ lệch. KTC: bootstrap 1.000 lần theo nhóm, theo cặp.

| | MAE | MdAE | RMSE (triệu/m²) | MdAPE | MdPE | < 10% | < 20% |
|---|---|---|---|---|---|---|---|
| nhà đất v6 | 21,50 | 10,80 | 43,68 | 13,38% | −0,63% | 39,4% | 66,0% |
| nhà đất v7 | 21,24 | 10,83 | 42,91 | 13,45% | −0,37% | 39,1% | 66,2% |
| **v7 − v6** | **−0,27 [−0,48; −0,10]** | +0,03 [−0,12; +0,19] | **−0,76 [−1,20; −0,40]** | +0,07 [−0,08; +0,23] | +0,27 [+0,04; +0,49] | −0,33 [−0,79; +0,12] | +0,26 [−0,17; +0,67] |
| TP. HCM h2p | 38,73 | 19,91 | 74,81 | 16,80% | −1,36% | 32,0% | 57,0% |
| TP. HCM h7 | 37,60 | 19,62 | 72,58 | 16,54% | −1,21% | 32,4% | 57,8% |
| **h7 − h2p** | **−1,13 [−1,31; −0,95]** | **−0,30 [−0,40; −0,19]** | **−2,23 [−2,71; −1,81]** | **−0,26 [−0,35; −0,17]** | +0,16 [−0,01; +0,34] | **+0,36 [+0,17; +0,54]** | **+0,79 [+0,60; +0,98]** |
| chung cư c3 | 20,77 | 12,25 | 36,47 | 18,59% | −1,67% | 29,4% | 53,0% |

- **MdPE theo 10 nhóm giá dự đoán** (nhóm 1 → 10):
  - v6: +1,4 → −5,1%; v7: +1,3 → −4,3%;
  - h2p: −2,8 → −1,3%; h7: −3,0 → −0,9%;
  - c3: +0,9 → **+20,7, +34,5%** ở hai nhóm cao nhất.
- **Kết luận cho báo cáo:**
  - Mức tăng R² của v7 (+0,006) đến từ việc giảm sai số lớn (MAE −0,27, RMSE −0,76 triệu/m²). Tin điển hình không tốt hơn: MdAE, MdAPE và tỉ lệ sai số < 10% / < 20% không đổi.
  - Ở TP. HCM, văn bản cải thiện cả tin điển hình: MdAPE −0,26 điểm, thêm 0,8 điểm % tin sai số < 20%.
  - Chung cư bị đoán quá cao mạnh ở nhóm giá dự đoán cao nhất, phù hợp với việc khó đoán mức giá của dự án mới.
- **Danh sách chấm tuần 6** thêm các chỉ số này cho mọi mục (điểm 327).

### AC14. 7d giá láng giềng; tin chỉ biết phường (decision_log điểm 328–333; spec `docs/w4/SPEC_7D_VI_TRI.md`)
- **7d (QĐ):** v7 + trung bình ln(giá/m²) của tin học ở 10 đơn vị gần nhất (loại cùng nhóm đơn vị), kèm khoảng cách trung bình.
  - R² 0,8469 → 0,8476; **ΔR² +0,0008 [−0,0016; +0,0035] → không giữ.**
  - MdAPE 13,45% → 13,49%; MAE −0,03, RMSE −0,32 triệu/m², KTC đều chứa 0.
  - Phần giữa đơn vị gần như không đổi (0,0328 → 0,0325).
  - **Không có v8; v7 là mô hình cuối nhà đất.**
  - **Số phép thử: 43 (từ tuần 3)**; tuần 3: 12, tuần 4: 31. Người dùng quyết không đếm tuần 2 và thế hệ 2 (decision_log điểm 338).
- **Tin chỉ biết phường (phép đo):** 6.185 tin phần CV (14,3%).
  - Đường cùng tên trong OSM nằm xa phường: 300 m – 1 km 1.352 tin; 1 – 3 km 1.598; > 3 km 734.
  - Tên gần khớp: 1.986 tin, trong đó 1.454 lệch chữ số (khớp nhầm).
  - OSM không có đường: 479 tin.
  - Ước cứu được khoảng 1.884 tin (4,4% phần CV), tất cả cần kiểm tay; không có phần cứu chắc.
  - v7 sai nhiều hơn ở tin chỉ biết phường: MdAPE 17,2% so với 12,9% (hiệu +4,3 điểm [+2,3; +6,3]).
- **Kết luận cho báo cáo:**
  - Giá láng giềng theo khoảng cách không thêm thông tin cho v7, vì mức giá khu vực và tọa độ đã mang phần này.
  - Định vị tốt hơn có thể giúp 14% tin chỉ biết phường. Nhưng phần cứu được nhỏ (khoảng 4% phần CV), phải kiểm tay, và lợi ích trên toàn bộ ước tối đa khoảng 0,2 điểm MdAPE. Ghi vào hạn chế và hướng phát triển.

### AC15. Rà soát độc lập trước khi mở tập khóa (25/11/2026; decision_log điểm 336–337)
- **Kết quả rà soát:** không có lỗi loại [A]/[B]; 8 điểm loại [C], đã xử lý.
- **Độ bền của v7 − v6 qua các lần chia (phép đo):** ΔR² s42 +0,0059; s43 +0,0057; s44 +0,0063; s45 +0,0064; s46 +0,0051. Trung bình s43–s46 +0,0059. KTC > 0 ở 4/4 lần chia; ΔR² ≥ 0,005 ở 4/4. Mức tăng của văn bản không phụ thuộc lần chia s42.
- **Tin gần trùng giữa phần học và phần kiểm tra** (cos vector văn bản đã che ≥ 0,97 và diện tích ±1%; chạy thử trên phần CV):
  - nhà đất: 0,67% số tin; bỏ ra, v7 0,8469 → 0,8466 và v7 − v6 không đổi;
  - TP. HCM: 0,75% số tin; h7 không đổi.
  - Ở tuần 6 sẽ báo cùng phép đếm này trên tập khóa.
- **Sửa câu chữ:**
  - AC2: tin tương lai, rò rỉ "ít nhất" 0,002;
  - AC3: ĐN2 = lệch so với trung bình đơn vị;
  - thêm giới hạn 12–13;
  - AC14: số phép thử 43, đếm từ tuần 3.

## AD. Tuần 6 (từ 25/11/2026; chỉ phần CV, s42; tập khóa chưa mở)

### AD1. Chẩn đoán phần dư trong đơn vị của v7 (phép đo, không tính phép thử; decision_log điểm 342–343; `src/w4/chan_doan_phan_du_v7.py`, `results/w4/chan_doan_v7.csv`)
- **Phần dư:** r = y − ŷ(v7), OOF s42; trừ trung bình theo đơn vị.
- **Mẫu:** 42.372 tin ở 2.245 đơn vị có ≥ 2 tin; bỏ 815 tin ở đơn vị một tin.
- **KTC:** bootstrap 1.000 lần theo nhóm đơn vị.
- **Đọc dấu:** ρ > 0 nghĩa là v7 đoán thấp hơn giá rao so với tin cùng đơn vị.

| Ứng viên | n (tin có cờ) | Spearman ρ [KTC 95%] | Phần dư trong đơn vị TB ở tin có cờ |
|---|---|---|---|
| Độ sâu lô (diện tích/mặt tiền) | 36.323 | −0,0165 [−0,0385; +0,0036] | — |
| Diện tích sàn (diện tích × số tầng) | 17.810 | −0,0447 [−0,0710; −0,0208] | — |
| Hẻm/kiệt xe hơi | 4.546 | −0,0203 [−0,0366; −0,0034] | −1,61% |
| Nở hậu | 2.835 | −0,0184 [−0,0319; −0,0041] | −1,49% |
| Tóp hậu | 4 | −0,0026 [−0,0066; +0,0021] | −3,72% |
| Lô góc / hai mặt tiền | 10.051 | +0,0174 [+0,0015; +0,0347] | +0,68% |
| Sổ hồng/đỏ riêng | 743 | −0,0004 [−0,0132; +0,0124] | +0,12% |
| Chính chủ | 13.997 | −0,0126 [−0,0236; −0,0011] | −0,38% |
| Bán gấp / cắt lỗ | 2.507 | −0,0078 [−0,0224; +0,0072] | −1,51% |
| Nhà nát / đất trống | 619 | −0,0038 [−0,0150; +0,0080] | −0,31% |
| Kinh doanh | 14.143 | −0,0128 [−0,0261; −0,0003] | −0,10% |
| View sông/biển/hồ/công viên | 1.868 | −0,0019 [−0,0200; +0,0160] | −0,71% |
| Pháp lý chưa hoàn chỉnh | 29 | −0,0248 [−0,0356; −0,0131] | −30,51% |
| Thang máy | 1.205 | +0,0212 [+0,0066; +0,0389] | +2,19% |
| Đang cho thuê / dòng tiền | 7.434 | +0,0038 [−0,0117; +0,0190] | +0,02% |

- **Mọi |ρ| ≤ 0,045.** Không ứng viên nào giải thích được phần đáng kể của sai số trong đơn vị: ρ² lớn nhất là 0,2%.
- **Bảy ứng viên có KTC không chứa 0:**
  - v7 đoán thấp hơn giá rao: thang máy, lô góc.
  - v7 đoán cao hơn giá rao: diện tích sàn lớn, hẻm xe hơi, nở hậu, chính chủ, kinh doanh.
- **Nở hậu** (lô rộng dần về phía sau): v7 đoán cao hơn giá rao khoảng 1,5%. Đây có thể là chiều ngược với kỳ vọng thông thường; chưa kiểm vì sao.
- **Pháp lý chưa hoàn chỉnh:** chỉ 29 tin, giá rao thấp hơn dự đoán khoảng 30%. n quá nhỏ để dùng.
- **Tóp hậu:** regex chỉ bắt 4 tin; ứng viên này gần như không có thông tin.
- **Giới hạn:** chỉ để giải thích. Không dùng để chọn đặc trưng; 7e dùng toàn bộ 15 ứng viên (điểm 342). Spearman trên cờ nhị phân có nhiều giá trị bằng nhau, nên ρ nhỏ về độ lớn.


### AD2. Đường cong độ thưa dữ liệu giá (35 phép phân tích, chỉ mô tả; spec `docs/w4/SPEC_DUONG_CONG_THUA.md` bản 2; decision_log điểm 339, 344–345; `src/w4/duong_cong_thua.py`, `results/w4/thua/`, hình `figures/fig_w6_thua_duong_cong.png`)
- **Kiểm:**
  - L0 và K1 ở mức 100% chạy qua đường code mới khớp OOF của 2a, lệch 0.
  - KTC của Kk − L0 ở mức 100% trùng AC4.
- **Cách cắt:** chỉ cắt phần học, rút theo nhóm đơn vị, lồng nhau. Phần kiểm tra giữ đủ 43.187 tin ở mọi mức.

**Mỗi mức (seed rút 42):**

| Mức | Tin học mỗi fold | Tin kiểm tra ở phường không còn tin học | R² L0 | R² K1 | R² K5 |
|---|---|---|---|---|---|
| 100% | 34,5–34,6 nghìn | 0 | 0,4452 | 0,7886 | 0,8345 |
| 50% | 15,7–17,0 nghìn | 14 | 0,4167 | 0,7694 | 0,8141 |
| 25% | 7,8–9,0 nghìn | 154 | 0,3530 | 0,7496 | 0,7935 |
| 10% | 3,2–4,4 nghìn | 1.367 | 0,2945 | 0,6874 | 0,7572 |
| 5% | 1,9–3,0 nghìn | 2.075 | 0,2395 | 0,6168 | 0,6931 |
| 2% | 0,9–1,9 nghìn | 8.012 | 0,1197 | 0,4182 | 0,6196 |

**(i) Đóng góp đứng riêng so với L0, ΔR² [KTC 95%]:** cả 25 phép đều "có đóng góp".

| Mức | K1 mức giá khu vực | K2 tọa độ | K3 OSM | K4 ảnh | K5 cả năm dạng |
|---|---|---|---|---|---|
| 100% (2a) | +0,343 | +0,377 | +0,383 | +0,373 | +0,389 |
| 50% | +0,353 [0,332; 0,378] | +0,390 [0,368; 0,415] | +0,394 [0,368; 0,421] | +0,372 [0,331; 0,405] | +0,397 [0,373; 0,424] |
| 25% | +0,397 [0,372; 0,425] | +0,435 [0,408; 0,467] | +0,437 [0,409; 0,468] | +0,417 [0,374; 0,457] | +0,441 [0,414; 0,470] |
| 10% | +0,393 [0,362; 0,427] | +0,438 [0,407; 0,473] | +0,456 [0,422; 0,491] | +0,411 [0,369; 0,453] | +0,463 [0,432; 0,497] |
| 5% | +0,377 [0,348; 0,411] | +0,458 [0,424; 0,498] | +0,445 [0,405; 0,485] | +0,394 [0,350; 0,438] | +0,454 [0,421; 0,489] |
| 2% | +0,299 [0,238; 0,363] | +0,529 [0,478; 0,591] | +0,469 [0,415; 0,527] | +0,415 [0,298; 0,500] | +0,500 [0,450; 0,556] |

**(ii) Tọa độ, OSM, ảnh, cờ thêm vào mức giá khu vực (K5 − K1):**

| Mức | 100% | 50% | 25% | 10% | 5% | 2% |
|---|---|---|---|---|---|---|
| ΔR² | +0,046 [0,036; 0,057] | +0,045 [0,032; 0,059] | +0,044 [0,033; 0,056] | +0,070 [0,052; 0,091] | +0,076 [0,055; 0,100] | +0,201 [0,152; 0,248] |
| Seed rút 43 / 44 | — | +0,046 / +0,053 | +0,047 / +0,044 | +0,028 / +0,035 | +0,102 / +0,079 | +0,180 / +0,188 |

**(iii) Độ dốc (mức 2% trừ mức 100%):**

| Phép | ΔR² [KTC 95%] | Đọc |
|---|---|---|
| Tọa độ (K2 − L0) | +0,153 [+0,100; +0,212] | lớn hơn khi thưa |
| OSM (K3 − L0) | +0,085 [+0,024; +0,143] | lớn hơn khi thưa |
| Ảnh (K4 − L0) | +0,042 [−0,064; +0,121] | không phân biệt được |
| K5 − K1 | +0,155 [+0,105; +0,204] | lớn hơn khi thưa |

**Cách đọc:**
- **Điều kiện của mục 2.5 đạt:** (iii) của K5 − K1 có KTC > 0, và (ii) có KTC > 0 ở mọi mức.
  - Nhưng câu viết phải cụ thể hơn câu mẫu: **phần tăng khi thưa đến từ tọa độ và OSM; ảnh không phân biệt được.**
- **Đường cong phẳng từ 100% xuống 25%:** phần thêm vào mức giá khu vực đứng ở 0,044–0,046.
  - **Ở 10%:** tăng lên 0,070 với seed rút 42, nhưng không bền: seed 43 và 44 cho 0,028 và 0,035, thấp hơn mức đầy đủ.
  - **Ở 5%:** tăng rõ và bền qua 3 seed (0,076–0,102).
  - **Ở 2%:** khoảng 0,18–0,24 qua 3 seed và cấu hình nhỏ.
- **Cơ chế ở mức 2%:**
  - 8.012 tin kiểm tra (19%) nằm ở phường không còn tin học nào, nên mức giá khu vực chỉ còn cấp quận. K1 − L0 tụt từ 0,34–0,40 xuống 0,30.
  - Tọa độ và OSM vẫn có cho mọi tin, nên thay được phần đó.
- **Câu được viết:** "Khi còn từ 25% số đoạn đường có dữ liệu giá trở lên (khoảng 8 nghìn tin học), tọa độ, OSM, ảnh và hai cờ vị trí đọc từ mô tả chỉ thêm khoảng 0,045 R² vào mức giá khu vực. Khi dữ liệu giá thưa tới 5% (khoảng 2–3 nghìn tin học), phần này tăng lên khoảng 0,08–0,10; ở 2% (dưới 2 nghìn tin, một phần năm số tin kiểm tra ở phường không còn tin học nào) là khoảng 0,20. Phần tăng đến từ tọa độ và OSM; ảnh vệ tinh không phân biệt được."
- **Độ nhạy:**
  - Cấu hình nhỏ ở 2%: không phép nào đổi dấu (K5 − K1 = +0,237).
  - (i) ở 2% dao động khá mạnh giữa các seed rút: ví dụ K3 − L0 là 0,469 / 0,615 / 0,468, vì chỉ còn 60 nhóm.
  - Seed 43 ở 2% chỉ còn 388–576 tin học mỗi fold; R² của L0 là −0,013.
- **Giới hạn:**
  - Chỉ đo kiểu thưa "thiếu hẳn một số đoạn đường", không đo kiểu "mỗi đoạn đường đều có ít tin".
  - Tham số `PARAMS_V4` được chỉnh ở mật độ đầy đủ.
  - Tọa độ ở đây là tọa độ đoạn đường đã định vị (cùng có cho tin chưa có giá). Đây là giả định của kịch bản: bản đồ có ở mọi nơi.

### AD3. 7e: TF-IDF + Ridge văn bản đã che và 15 cột điều chế (1 QĐ + 2 PT; spec `docs/w4/SPEC_7E.md` bản 2; decision_log điểm 346–347; `src/w4/w6_7e_phep_thu.py`, `results/w4/7e*.csv`, `log_7e.txt`)
- **Kiểm:**
  - Thẻ trong văn bản đã che: chỉ `<số>`, `<đv>`.
  - v7 chạy lại lệch 0 so với OOF đã lưu.
  - Regex của 15 cột điều chế trùng phép đo phần dư.
- **Điểm Ridge đứng riêng** (R² ngoài fold): alpha 1: 0,736; alpha 3: 0,735; alpha 10: 0,707. Gói chỉ dùng alpha 3.

| Phép | R² | ΔR² so với v7 [KTC 95%] | ΔMdAPE (điểm %) | ΔMAE (triệu/m²) | ΔPPE10 (điểm %) | ΔPPE20 (điểm %) | Kết luận |
|---|---|---|---|---|---|---|---|
| v7 | 0,8469 | — | (13,45%) | — | — | — | — |
| **7e (QĐ)** | **0,8648** | **+0,0179 [+0,0134; +0,0233]** | −0,61 [−0,82; −0,42] | −1,41 [−1,82; −1,03] | +1,60 [+1,05; +2,13] | +2,24 [+1,65; +2,78] | **GIỮ → v8 (ỨNG VIÊN)**; vượt 0,01 |
| 7e-txt (PT) | 0,8642 | +0,0173 [+0,0130; +0,0225] | −0,60 [−0,80; −0,40] | −1,32 [−1,71; −0,96] | +1,42 [+0,86; +1,98] | +1,99 [+1,44; +2,54] | có đóng góp |
| 7e-dc (PT) | 0,8474 | +0,0005 [−0,0004; +0,0014] | −0,08 [−0,20; +0,03] | −0,08 [−0,15; +0,01] | +0,19 [−0,10; +0,48] | +0,29 [+0,02; +0,57] | không phân biệt được với 0 |

- **Nguồn đóng góp:** gần như toàn bộ từ điểm Ridge văn bản. Phần trùng (mô tả): (7e-txt + 7e-dc) − 7e = −0,0001.
- **Phân rã G*:**
  - v7: 1 − R² 0,1531 = giữa 0,0328 [0,0272; 0,0392] + trong 0,1203; phần giữa 21,4%.
  - 7e: 1 − R² 0,1352 = giữa 0,0209 [0,0179; 0,0244] + trong 0,1142; phần giữa 15,5% [13,3; 17,8].
  - Phần sai số **giữa** đơn vị giảm 0,0119 (36%); phần **trong** đơn vị chỉ giảm 0,0061.
- **Cụm từ** (Ridge khớp trên toàn phần CV; `7e_cum_tu.csv`):
  - Không cụm nào chứa chữ số.
  - Không thấy đơn vị giá hay diện tích. Các cụm có `<số>` chỉ là số đã che đứng cạnh chữ ("<số> tầng", "<số> đất ở").
  - **Phần lớn là tên địa danh:**
    - phía dương: biển, Hoàng Sa, An Thượng, Hồ Nghinh, Nguyễn Văn Linh, Trần Bạch Đằng, Phạm Văn Đồng, Hải Châu, Sơn Trà;
    - phía âm: Hòa Vang, Hòa Tiến, Hòa Bắc, Đại Hiệp, Quang Châu, thôn, xã, quốc lộ, KCN.
  - Còn lại là đặc điểm tài sản: tầng, mặt tiền/"mt", góc, khách sạn, nhà hàng, kinh doanh (dương); vườn, nhà vườn, đất vườn, kiệt, trọ, đất ở (âm).
- **Cách đọc:**
  - Ở kịch bản đơn vị chưa thấy, điểm Ridge chủ yếu mang **thông tin vị trí đọc từ chữ** (tên đường, khu, gần biển) mà mức giá khu vực và 32 PCA chưa bắt được. Điều này khớp với việc phần giữa đơn vị giảm mạnh hơn.
  - Đây không phải rò rỉ giá: mô tả có trước giá, và địa danh là thông tin hợp lệ của tin.
  - Nhưng mức tăng lớn hơn hẳn ước đoán ghi trước (+0,002 đến +0,006), và đầu trên của KTC (+0,0233) vượt ngưỡng nghi rò rỉ 0,02, dù điểm ước lượng (+0,0179) thì không.
- **Việc còn lại theo spec:** độ bền s43–s46 chạy sáng 26/11, sau phiên khai phá.
- **Ba phép đo "học thuộc"** (phép đo, không tính phép thử; decision_log điểm 348–349; `src/w4/do_7e_hoc_thuoc.py`, `results/w4/7e_hoc_thuoc.csv`, `7e_hoc_thuoc_phan_ra.csv`):
  - Chỉ chấm lại OOF đã lưu ở s42. KTC: bootstrap theo cặp 1.000 lần theo nhóm đơn vị.
  - "Phần giảm SSE" = phần của nhóm trong tổng mức giảm bình phương sai số của 7e so với v7.

| Nhóm tin kiểm tra | n | ΔR² 7e − v7 [KTC 95%] | ΔMdAPE (điểm %) [KTC] | Phần giảm SSE |
|---|---|---|---|---|
| Toàn bộ | 43.187 | +0,0179 [+0,0134; +0,0233] | −0,61 [−0,82; −0,42] | 100% |
| 1. Có bản gần trùng ở tin học | 289 | +0,0403 [+0,0270; +0,0584] | −1,00 [−2,58; +0,17] | 1,3% |
| 1. Không có | 42.898 | **+0,0178 [+0,0133; +0,0235]** | −0,61 [−0,85; −0,40] | 98,7% |
| 2. Văn bản trùng nguyên văn tin học đơn vị khác (tin mẫu) | 6 | +0,0549 [−0,0076; +1,3831] | +4,32 [−3,04; +8,92] | 0,1% |
| 2. Không phải tin mẫu | 43.181 | **+0,0179 [+0,0134; +0,0235]** | −0,61 [−0,83; −0,42] | 99,9% |
| 3. Tên đường có trong tin học (ở phường khác) | 32.112 | +0,0210 [+0,0156; +0,0282] | −0,76 [−1,04; −0,52] | 91,7% |
| 3. Tên đường không có trong tin học | 11.075 | +0,0076 [+0,0041; +0,0119] | −0,38 [−0,68; −0,04] | 8,3% |

  - **Đọc theo luật ghi trước:** ở nhóm không gần trùng và nhóm không phải tin mẫu, ΔR² vẫn ≥ 0,01 (+0,0178; +0,0179), nên **loại khả năng học thuộc**. Nhóm CÓ chỉ chiếm 1,3% và 0,1% phần giảm SSE, nên phần tăng không dồn ở đó. Chỉ có 6 tin mẫu.
  - **Tên đường xuyên phường:** 92% phần giảm SSE nằm ở tin có tên đường đã xuất hiện ở phường khác trong tin học (74% số tin).
    - Ở nhóm này, phần sai số giữa đơn vị giảm 0,0330 → 0,0200; ở nhóm còn lại 0,0386 → 0,0293.
    - **Cách đọc:** phần lớn mức tăng của điểm Ridge là mức giá **theo tên đường, xuyên qua ranh phường** (đường dài như Nguyễn Văn Linh, Phạm Văn Đồng). Mức giá khu vực hiện tại không có cấp này: nó chỉ có quận → phường → đơn vị (đường × phường), nên đơn vị chưa thấy không mượn được giá của cùng con đường ở phường bên cạnh.
    - Điều này hợp lệ trong kịch bản đơn vị chưa thấy, không phải rò rỉ.
    - **Gợi ý cho phiên khai phá (chưa làm):** thêm cấp "tên đường, mọi phường" vào mức giá khu vực có thể lấy được phần này rẻ hơn, không cần văn bản.
  - Nhóm tên đường chưa xuất hiện vẫn có ΔR² +0,0076 [+0,0041; +0,0119]: văn bản còn đóng góp ngoài tên đường.
- **Kiểm trung thực 7e** (phép đo, không tính phép thử; decision_log điểm 350–351; `src/w4/kiem_7e_trung_thuc.py`, `results/w4/7e_kiem_*.csv`, `log_7e_kiem.txt`):
  1. **Quét giá lọt qua chữ** (toàn từ vựng 49.598 cụm):
     - Không cụm nào chứa tỷ, tỉ, triệu, tr, nghìn, ngàn. "củ" có 1 cụm (hệ số 0,057).
     - "giá" có 1.479 cụm. Các cụm nặng nhất là lời quảng cáo không kèm độ lớn ("giá chỉ" −0,62; "giá siêu" −0,39; "giá cực tốt" −0,25), vì số đã che.
     - "thương lượng" có 66 cụm.
     - Số viết bằng chữ chủ yếu là trùng chữ: "tư" trong "đầu tư", "tư vấn"; "năm" trong "lâu năm".
     - 2.339 cụm bị đánh dấu, chiếm 4,1% tổng |hệ số|.
     - Thẻ `<đv>` gộp đơn vị giá (tỷ, triệu, nghìn, vnđ; ty, tr, đồng, đ sau số) và đơn vị diện tích (m², mét vuông; ha, sào, công, mét sau số).
  2. **Bỏ mọi cụm ở mục 1 rồi chạy lại 7e-txt:** ΔR² so với v7 **+0,0172 [+0,0128; +0,0226]** (7e-txt +0,0173); ΔMdAPE −0,52 điểm. Ngưỡng ghi trước là 0,0143, nên **không thấy rò rỉ giá**.
  3. **Phép giả** (xáo văn bản giữa các tin, cùng pipeline 7e-txt): ΔR² **+0,0004 [−0,0001; +0,0010]**; ΔMdAPE +0,02 điểm. Đạt (|ΔR²| ≤ 0,002): mức tăng của 7e không đến từ cách dựng pipeline.
- **Hiệu phần giữa / phần trong của 7e − v7, có KTC** (decision_log điểm 352–353; `results/w4/7e_phan_ra_hieu.csv`; bộ rút mẫu T11b; assert G + T = Σr² và mỗi `unit_cv` một nhóm đều qua):
  - Δgiữa **−0,0119 [−0,0161; −0,0084]**; Δtrong **−0,0060 [−0,0081; −0,0040]**.
  - Cả hai phần đều giảm. Phần giữa giảm gấp khoảng 2 lần phần trong.
- **PT "mức giá theo tên đường"** (2 PT; số phép thử 81 → 83; `results/w4/7e_te_duong*.csv`):
  - Cột `te_duong` = mức phường + hiệu ứng tên đường (bỏ phường), co bằng `_shrink`, lồng 5 fold trong theo nhóm đơn vị. Tin chỉ định vị tới phường để NaN.

| Phép | R² | ΔR² [KTC 95%] | ΔMdAPE | Δgiữa [KTC] | Δtrong [KTC] | Kết luận |
|---|---|---|---|---|---|---|
| (a) v7 + te_duong − v7 | 0,8469 → 0,8481 | +0,0012 [−0,0002; +0,0027] | −0,02 | −0,0017 [−0,0032; −0,0004] | +0,0005 [−0,0000; +0,0009] | không phân biệt được với 0 |
| (b) v8 + te_duong − v8 | 0,8648 → 0,8654 | +0,0005 [−0,0001; +0,0012] | +0,02 | −0,0008 [−0,0013; −0,0002] | +0,0002 [−0,0002; +0,0006] | không phân biệt được với 0 |

  - **Đọc (a):** mức giá theo tên đường chỉ lấy lại khoảng **7%** mức tăng của 7e-txt (+0,0012 so với +0,0173).
  - **Đọc (b):** thêm `te_duong` vào v8 gần như không thêm gì, nên văn bản đã chứa phần nhỏ này.
  - **Đính chính cách đọc ở phép đo nhóm 3** (điểm 349): câu "phần lớn mức tăng của điểm Ridge là mức giá theo tên đường, xuyên qua ranh phường" **không đứng được**.
    - Việc 92% phần giảm SSE nằm ở tin có tên đường xuất hiện ở phường khác chỉ là tương quan. Nhóm này chiếm 74% số tin, phần lớn ở khu trung tâm và ven biển.
    - Mức giá theo tên đường dựng trực tiếp chỉ thêm +0,0012.
    - Văn bản mang thông tin khác: tên khu, gần biển, mô tả tài sản. Gợi ý "thêm cấp tên đường cho phiên khai phá" vì vậy có kỳ vọng thấp.
- **Độ bền 7e − v7** (spec 7e mục 5; `results/w4/7e_ben.csv`; v7 chạy lại ở từng lần chia):

| Lần chia | R² v7 → 7e | ΔR² [KTC 95%] | ΔMdAPE (điểm %) |
|---|---|---|---|
| s42 (phép chính) | 0,8469 → 0,8648 | +0,0179 [+0,0134; +0,0233] | −0,61 |
| s43 | 0,8441 → 0,8627 | +0,0186 [+0,0146; +0,0231] | −0,68 |
| s44 | 0,8444 → 0,8647 | +0,0203 [+0,0158; +0,0258] | −0,78 |
| s45 | 0,8451 → 0,8617 | +0,0166 [+0,0130; +0,0207] | −0,66 |
| s46 | 0,8468 → 0,8627 | +0,0159 [+0,0126; +0,0195] | −0,69 |

  - **Kết quả:** trung bình s43–s46 **+0,0179** (nhỏ nhất +0,0159). KTC > 0 ở 4/4 lần chia; ΔR² ≥ 0,005 ở 4/4. Mức tăng không phụ thuộc lần chia s42.
  - **Điểm Ridge s42–s46 đã lưu:** `cache/w4/7e_diem_ridge__fold_don_vi_s4{2..6}.parquet`, kèm `.json` md5 (không vào git).
    - Với s42, điểm tính lại cho 7e lệch 0 so với OOF đã lưu.

### AD4. Gộp khai phá vào v8: v9 = v8 + T06 + T07 + T08 (1 QĐ + 3 PT; decision_log điểm 354–355; `src/w4/w6_gop_phep_thu.py`, `w6_gop_lib.py`; `results/w4/gop*.csv`, `log_gop.txt`)

- **Nguồn:** phiên khai phá rộng đêm 25/11 (`experiments/khai_pha/BAO_CAO_KHAI_PHA.md`; nền v7): 41 ý sàng lọc, 10 đủ chuẩn, 3 đề xuất giữ. Đây là khám phá, không tính vào số phép thử.
- **Chuyển code:** T06–T08 lấy nguyên văn bằng `ast` từ mã khai phá. v7 + từng ý qua code mới lệch 0 so với OOF của khai phá; v8 lệch 0 so với OOF 7e.
- **Phép so với v8** (s42, V6_PARAMS, bootstrap theo cặp 1.000 lần theo nhóm đơn vị; MAE theo triệu đồng/m²; MdAPE, PPE theo điểm %):

| Phép | Loại | R² | ΔR² [KTC 95%] | ΔMdAPE [KTC] | ΔMAE [KTC] | ΔPPE10 [KTC] | ΔPPE20 [KTC] | Kết luận |
|---|---|---|---|---|---|---|---|---|
| v9 = v8 + T06 + T07 + T08 | QĐ | 0,8648 → 0,8677 | **+0,0028 [+0,0014; +0,0043]** | −0,08 [−0,19; +0,05] | −0,28 [−0,44; −0,13] | +0,13 [−0,25; +0,49] | +0,20 [−0,18; +0,59] | **KHÔNG GIỮ** (< 0,005) |
| v8 + T06 (TF-IDF → SVD 64) | PT | 0,8665 | +0,0017 [+0,0008; +0,0026] | −0,04 [−0,14; +0,08] | −0,12 [−0,21; −0,03] | +0,02 [−0,33; +0,35] | +0,05 [−0,24; +0,35] | có đóng góp |
| v8 + T07 (Ridge, mục tiêu phần dư trong đơn vị) | PT | 0,8653 | +0,0005 [−0,0005; +0,0015] | −0,03 [−0,13; +0,08] | −0,02 [−0,13; +0,11] | +0,05 [−0,28; +0,38] | −0,01 [−0,30; +0,28] | không phân biệt được với 0 |
| v8 + T08 (Ridge tiêu đề) | PT | 0,8656 | +0,0008 [−0,0001; +0,0018] | +0,01 [−0,08; +0,12] | −0,09 [−0,18; −0,00] | +0,07 [−0,23; +0,37] | −0,08 [−0,35; +0,18] | không phân biệt được với 0 |

- **Phân rã giữa/trong đơn vị (G*, hiệu so với v8, KTC):**

| Phép | Δgiữa | Δtrong |
|---|---|---|
| v9 | −0,0003 [−0,0012; +0,0006] | −0,0026 [−0,0036; −0,0016] |
| v8 + T06 | −0,0007 [−0,0013; −0,0002] | −0,0010 [−0,0016; −0,0003] |
| v8 + T07 | +0,0010 [+0,0004; +0,0017] | −0,0015 [−0,0023; −0,0008] |
| v8 + T08 | −0,0003 [−0,0009; +0,0003] | −0,0005 [−0,0011; +0,0001] |

- **Kết luận:**
  - Ba ý khai phá trên nền v7 cho +0,0077 / +0,0076 / +0,0116. Trên nền v8 chỉ còn +0,0017 / +0,0005 / +0,0008, gộp lại +0,0028. Điểm Ridge của 7e đã chứa phần lớn thông tin từ vựng mà ba ý này khai thác.
  - v9 không qua luật giữ (cần ≥ 0,005). **v8 là mô hình cuối nhà đất.** Số phép thử: **87**.
  - Phần cải thiện còn lại của v9 nằm ở trong đơn vị. T07 đúng cơ chế ở phần trong (−0,0015), nhưng làm phần giữa kém đi (+0,0010).
  - Ước đoán ghi trước "+0,002 đến +0,005" đúng. "Chủ yếu từ T07" sai: T06 đóng góp nhiều nhất.
  - Các phép kiểm chỉ chạy khi giữ (quét giá tiêu đề, phép giả, độ bền) không chạy.

### AD5. TP. HCM h8 = h7 + cấu hình 7e (1 QĐ; decision_log điểm 357–358; `src/w4/w6_h8_phep_thu.py`; `results/w4/h8*.csv`, `log_h8.txt`)

- Phần CV TP. HCM, 256.354 tin, 6.504 nhóm đơn vị; `fold_don_vi_s42`. Mốc h7 chạy lại lệch 0.

| Phép | R² | ΔR² [KTC 95%] | ΔMdAPE | ΔMAE (triệu/m²) | ΔPPE10 | ΔPPE20 | Δgiữa | Δtrong |
|---|---|---|---|---|---|---|---|---|
| h8 − h7 | 0,8004 → 0,8415 | **+0,0411 [+0,0373; +0,0450]** | −1,49 [−1,64; −1,35] | −3,82 [−4,16; −3,51] | +3,00 [+2,70; +3,32] | +4,18 [+3,85; +4,52] | −0,0085 [−0,0101; −0,0069] | −0,0326 [−0,0351; −0,0304] |

- Riêng điểm Ridge: R² 0,7474.
- **Trạng thái: qua luật giữ nhưng CHƯA thành bậc cuối.** ΔR² vượt 0,02 (gấp đôi cận trên ước đoán). Theo điều khoản của 7e, phải kiểm rò rỉ trước. Điều khoản này bị sót ở khai báo điểm 357.
- Khác Đà Nẵng: ở TP. HCM, 79% mức giảm sai số nằm ở phần trong đơn vị. Ở Đà Nẵng (7e − v7), phần giữa giảm nhiều hơn phần trong.
- **Kiểm rò rỉ (điểm 359–360):** cổng che số: chữ số 0, đơn vị rõ 0; lóng ngay sau `<số>` 17.699 văn bản (6,9%), phần lớn là "vuông vức" (hình dạng lô).
- **Giới hạn (điểm 361):** **906 tin (0,35%) có lóng giá** ngay sau `<số>` (tỏi 636, củ 183, k 78, lít 11) mà lớp che không che. Ứng viên thay thế h8s loại các cụm này khỏi từ vựng TF-IDF; vector văn bản của h7 vẫn nhúng từ văn bản còn các từ này.

#### AD5b. h8s: h8 bỏ cụm lóng giá khỏi từ vựng (1 QĐ; decision_log điểm 361–363; `src/w4/w6_h8s.py`; `results/w4/h8s*.csv`, `log_h8s.txt`)

- **Kiểm A (phép đo):**
  - Quét từ vựng h8s: 0 cụm số liền đơn vị giá; cụm có đơn vị giá 0,35% tổng |hệ số|.
  - Gần trùng 1.920 tin: nhóm KHÔNG +0,0410, nhóm CÓ chiếm 0,8% phần giảm SSE.
  - Tin mẫu 69 tin: nhóm KHÔNG +0,0411.
  - 906 tin lóng giá chiếm 0,01% phần giảm SSE.
  - → Loại khả năng học thuộc và rò rỉ qua lóng giá.

| Phép | R² | ΔR² [KTC 95%] | ΔMdAPE | ΔMAE (triệu/m²) | ΔPPE10 | ΔPPE20 | Δgiữa | Δtrong | Kết luận |
|---|---|---|---|---|---|---|---|---|---|
| h8s − h7 (QĐ) | 0,8004 → 0,8414 | **+0,0410 [+0,0373; +0,0450]** | −1,50 [−1,65; −1,35] | −3,82 [−4,15; −3,51] | +3,05 [+2,74; +3,36] | +4,16 [+3,82; +4,49] | −0,0084 [−0,0100; −0,0068] | −0,0326 [−0,0351; −0,0304] | **GIỮ** (phép giả đạt) |
| h8s − h8 (mô tả) | 0,8415 → 0,8414 | −0,0000 [−0,0002; +0,0001] | −0,00 | −0,00 | +0,05 | −0,02 | | | |
| h8s-giả − h7 (phép giả) | 0,8004 → 0,8002 | −0,0002 [−0,0005; +0,0000] | | | | | | | đạt |

- **Bậc cuối TP. HCM = h8s.** Số phép thử 89.
- **Kết luận:** ở TP. HCM, điểm Ridge từ vựng thêm +0,041. Mức này gấp hơn 2 lần ở Đà Nẵng (+0,018). 79% phần giảm nằm trong đơn vị.
  - Một cách giải thích: h7 không có tọa độ, OSM hay ảnh, nên văn bản còn nhiều thông tin chưa dùng.
  - Văn bản đã xáo không thêm gì, và bỏ 42 cụm lóng giá không đổi kết quả.
- **Tốc độ (điểm 362):** điểm Ridge tính bằng TF-IDF nhanh, khớp tuyệt đối với cách cũ (lệch 0). Mỗi fold mất khoảng 2 phút, so với 10–12 phút trước.

### AD6. SHAP v8 (phép đo; decision_log điểm 364; `src/w4/w6_shap_v8.py`; `results/w4/shap_v8_*.csv`; hình `figures/_nhap_w4/fig_w6_shap_v8_tam_quan_trong.png`, `fig_w6_shap_v8_phu_thuoc.png`)

- 5 mô hình fold v8 học lại từ điểm Ridge đã lưu: dự đoán khớp OOF 7e lệch 0. TreeSHAP của LightGBM; tổng SHAP + hằng số khớp dự đoán (lệch ≤ 7e-14).
- **|SHAP| trung bình (thang log giá/m²), 8 đầu:** điểm văn bản 0,273; tháng đăng tin 0,071; mức giá phường 0,059; độ rộng đường 0,056; khoảng cách tới trung tâm (gần nhất trong đơn vị) 0,056; diện tích 0,038; số điểm du lịch trong 500 m 0,034; số tầng 0,030. 32 thành phần PCA văn bản cộng lại 0,086.
- **Đọc:** điểm Ridge gánh phần lớn thông tin vị trí và tài sản, nên mức giá phường còn đứng thứ ba. Tháng đăng tin có ảnh hưởng lớn và tăng đều theo tháng (SHAP từ khoảng −0,2 ở 6/2025 lên +0,1 ở 3/2026). Đây là xu hướng giá rao trong mẫu, cần lưu ý khi đọc tập khóa (cùng khoảng thời gian).
- **13 cờ điều chế (SHAP trung bình khi cờ = 1, quy ra %):** thang máy +1,71% (1.235 tin); lô góc / hai mặt tiền +1,03% (10.209); kinh doanh +0,29%; hẻm xe hơi −2,01% (4.621); cần bán gấp −0,45%; nhà nát / đất trống −0,43%; các cờ khác |%| < 0,35%. Hầu hết tác động nhỏ vì điểm Ridge đã chứa cùng thông tin.

### AD7. PT 7e − v7 ở kịch bản chia ngẫu nhiên (1 PT; decision_log điểm 365, 372; `src/w4/w6_7e_ngau_nhien.py`)

| Kịch bản | R² v7 → 7e | ΔR² [KTC 95%] | ΔMdAPE | Δgiữa | Δtrong |
|---|---|---|---|---|---|
| Đơn vị chưa thấy (chính, s42) | 0,8469 → 0,8648 | +0,0179 [+0,0134; +0,0233] | −0,61 | −0,0119 | −0,0060 |
| Chia ngẫu nhiên (fold_ngau_nhien) | 0,8875 → 0,8972 | +0,0097 [+0,0080; +0,0116] | −0,26 [−0,39; −0,12] | −0,0014 [−0,0019; −0,0009] | −0,0083 [−0,0102; −0,0066] |

- Giả thuyết ghi trước (ΔR² ≤ +0,009) **bị bác, sát ngưỡng**. Mức tăng còn 54% so với kịch bản chính.
- **Cơ chế rõ:** khi đơn vị đã có trong tập học, phần giữa đơn vị của văn bản gần như mất (−0,0014 so với −0,0119); phần trong đơn vị lớn hơn. Ở kịch bản chính, văn bản chủ yếu thay cho thông tin vị trí của đơn vị chưa thấy. Số phép thử 90.

### AD8. Hà Nội bản 2 (1 QĐ; decision_log điểm 366–375; `src/w4/hn_*.py`; `results/w4/hn/`)

- **Phễu:** 1.140.542 → 268.739 tin (nhà 226.528, đất 42.211). Không chạm điểm dừng: sai thành phố 289 tin (0,056%), chạm trần giá/m² 457 tin (0,089%). Mẫu (c) 30 tin: 24 khớp, 4 không rõ, 2 khác phường cùng quận, 0 khác thành phố.
- **Tập khóa:** 41.458 tin (15,4%), 3.233 nhóm đơn vị, md5 2956f1d5a9511aff6ead8332c059e5a0; phần CV 227.281 tin.

| Bậc | R² | MdAPE | Phần giữa đơn vị (G*) |
|---|---|---|---|
| hn_nen (H2 + mức giá khu vực, V6_PARAMS) | 0,7508 | 17,72% | 18,3% |
| **hn_7e (bậc cuối)** | 0,8142 | 14,82% | 12,9% |

- **hn_7e − hn_nen: +0,0634 [+0,0532; +0,0764]**; ΔMdAPE −2,90 [−3,19; −2,63]; ΔMAE −11,09 [−12,80; −9,74] triệu/m²; ΔPPE10 +5,38; ΔPPE20 +7,77. Δgiữa −0,0217; Δtrong −0,0417.
- **Kiểm rò rỉ đạt:** quét từ vựng sạch (0 cụm số liền đơn vị giá); gần trùng 261 tin và tin mẫu 53 tin chiếm 0% phần giảm SSE; phép giả +0,0000 [−0,0006; +0,0009].
- **Đặt cạnh:** mức tăng từ văn bản lớn dần khi nền nghèo vị trí: Đà Nẵng +0,018 (nền có tọa độ, OSM, PCA văn bản), TP. HCM +0,041 (nền có PCA văn bản, không tọa độ), Hà Nội +0,063 (nền không văn bản, không tọa độ). Không so thẳng R² giữa thành phố (phương sai y: Hà Nội 0,477).
- **Giới hạn:** độ chính xác regex chưa đo trên Hà Nội (R-a); 306 tin lóng giá (0,13%), cụm lóng giá đã loại khỏi từ vựng; không có phép gần trùng theo vector.
- **Giới hạn (điểm 378):** mẫu (c) kiểm khóa vị trí chỉ có một lượt đọc, do LLM làm từ hiểu biết sẵn có, không tra bản đồ và không có người đọc chéo. Với 30 tin, phép kiểm chỉ bắt được lỗi khóa vị trí khá phổ biến (vài phần trăm trở lên).

### Giới hạn bổ sung sau đóng băng (decision_log điểm 377)
- Chưa xem lại vì sao giá trị hợp nhất (cột gốc trước, LLM bổ sung) khớp nhãn kém hơn regex đứng riêng. Không làm vì phiên khai phá 41 ý cho thấy phần đặc trưng bảng đã bão hòa; kỳ vọng thấp. **Cập nhật (điểm 394):** đã phân tích sau (chỉ đếm, `docs/w4/HOP_NHAT_VS_REGEX.md`): 29/37 ca lệch là cột gốc có giá trị mà mô tả không nhắc (lỗi đo của nhãn chỉ đọc mô tả); mâu thuẫn thật 5/37 ca ở 3/50 tin; cận trên tin CV có ít nhất một đặc trưng cột gốc lệch regex 9,73%.
- Không sửa và kiểm riêng từng cột ảnh. Giá trị của ảnh đã được đo ở 2a và trên đường cong độ thưa; ảnh trùng phần lớn thông tin với tọa độ.

### AD9. Chung cư: c3_7e − c3 (1 QĐ; decision_log điểm 382, 384, 385; `src/w4/cc_che.py`, `src/w4/cc_7e.py`; `results/w4/cc/`)

| | R² | MdAPE |
|---|---|---|
| c3 (bậc cuối) | 0,1982 | 18,59% |
| c3_7e (chỉ mô tả) | 0,2719 | 17,81% |

- **ΔR² +0,0737 [+0,0125; +0,1701]**; ΔMdAPE −0,77 [−2,44; +0,56]; ΔMAE −0,65 [−1,93; +0,48] triệu/m². Vượt cận trên ước đoán (+0,05).
- Kiểm rò rỉ:
  - quét từ vựng đạt (0 cụm giá; cụm mạnh nhất là tên dự án, mỗi tên chỉ nằm trong một fold);
  - gần trùng và tin mẫu: 0 tin;
  - **phép giả −0,0033 [−0,0354; +0,0258], không đạt luật |ΔR²| ≤ 0,002** → không giữ.
- **Bậc cuối chung cư: c3.** c3_7e chấm trên tập khóa chỉ để mô tả. Đã cam kết trước: kết quả đó không dùng để đổi bậc cuối.
- **Giới hạn:** với 58 dự án, phép giả không đủ nhạy (KTC khoảng ±0,03). Số phép thử 92.

### AD10. Khoảng dự đoán T0, U0 cho v8 (phép đo; decision_log điểm 381, 387; phần nhà đất của `src/w4/cham_tap_khoa.py`; `results/w4/thu/cham_nd_khoang_T0_U0.csv`)

Phần CV, 5 fold s42 (43.187 tin), KTC theo nhóm đơn vị; cùng cách với v6 (phương án A).

| Mô hình | Biến thể | Mức | Độ phủ [KTC] | Hụt dưới / trên | Độ rộng trung vị (% giá) | Winkler |
|---|---|---|---|---|---|---|
| v6 | T0 | 90% | 83,7% [82,3; 85,0] | 7,6% / 8,7% | 67,7% | 1,370 |
| v6 | U0 | 90% | 90,9% [89,9; 91,8] | 4,5% / 4,6% | 92,8% | 1,317 |
| v8 | T0 | 90% | 85,5% [84,4; 86,6] | 6,8% / 7,7% | 65,8% | 1,210 |
| v8 | U0 | 90% | 90,7% [89,8; 91,6] | 4,7% / 4,6% | 82,7% | 1,184 |
| v6 | T0 | 80% | 70,7% [69,1; 72,3] | 13,9% / 15,5% | 45,9% | 1,038 |
| v6 | U0 | 80% | 81,2% [79,9; 82,6] | 9,5% / 9,3% | 63,2% | 1,009 |
| v8 | T0 | 80% | 73,0% [71,7; 74,3] | 13,0% / 14,0% | 45,6% | 0,928 |
| v8 | U0 | 80% | 81,4% [80,2; 82,6] | 9,3% / 9,2% | 57,9% | 0,914 |

- **U0 vẫn phủ đúng mức danh nghĩa với v8, và hẹp hơn v6:** ở 90%, độ rộng trung vị 82,7% so với 92,8% giá đoán. T0 vẫn phủ thiếu (85,5% ở mức 90%), nhưng thiếu ít hơn v6.
- Điểm Ridge của mô hình trong tính bằng đường nhanh; ở cả 5 fold, điểm Ridge v8 theo đường nhanh trùng `w6_7e_lib`, lệch 0. Các mục cũ của phần nhà đất giữ nguyên số (lệch 0).

### AD11. A1: v6, v7, v8 ở kịch bản tin tương lai (1 PT; decision_log điểm 389, 391; `src/w4/w6_tuong_lai_v8.py`; `results/w4/tuong_lai/`)

Học đến 12/2025, kiểm tra từ 01/2026. Bản đính chính bỏ 272 tin có bản sao ở phần học, còn 11.273 tin. v6 tính lại khớp OOF gốc, lệch 0.

| Mô hình | R² | MdAPE | PPE10 | PPE20 |
|---|---|---|---|---|
| v6 | 0,8818 | 11,41% | 45,4% | 73,1% |
| v7 | 0,8807 | 11,93% | 43,1% | 71,9% |
| v8 | 0,8895 | 11,55% | 44,7% | 73,2% |

- **v8 − v7 +0,0087 [+0,0060; +0,0121]** (trong ước đoán +0,005 đến +0,012); v8 − v6 +0,0077 [+0,0040; +0,0124]; v7 − v6 −0,0010 [−0,0031; +0,0013].
- **MdPE theo tháng:** cả ba mô hình đoán thấp, tăng dần theo tháng (v8: −2,8% tháng 1, −3,4% tháng 2, −5,2% tháng 3/2026). Mô hình học đến 12/2025 không theo kịp giá rao tăng; văn bản không sửa được.

### AD12. A2: Shapley của 4 dạng vị trí trên nền L0 (mô tả, cấu hình rẻ; decision_log điểm 390, 392; `src/w4/w6_shapley_vi_tri.py`; `results/w4/shapley/`)

Cấu hình rẻ (V6_PARAMS, 400 cây, learning_rate 0,05) cho cả 16 tổ hợp. Kiểm: L0 và K5 bản rẻ cùng chiều với 2a.

| Dạng | Chính: Shapley [KTC] | Tỉ lệ | Phường chưa thấy: Shapley [KTC] | Tỉ lệ |
|---|---|---|---|---|
| K1 mức giá khu vực | +0,088 [+0,083; +0,095] | 22,9% | −0,004 [−0,085; +0,098] | −0,8% |
| K2 tọa độ | +0,097 [+0,092; +0,103] | 25,2% | +0,127 [+0,087; +0,167] | 30,8% |
| K3 OSM (53 cột) | +0,105 [+0,096; +0,113] | 27,2% | +0,176 [+0,111; +0,239] | 42,8% |
| K4 ảnh (55 cột) | +0,095 [+0,089; +0,102] | 24,7% | +0,112 [+0,049; +0,156] | 27,3% |
| Tổng vị trí v(K1234) | +0,385 | | +0,411 | |
| Phần trùng (Σ đứng riêng − tổng) | +1,084 [+1,025; +1,148] | | +0,611 [+0,425; +0,912] | |

- **Kịch bản chính:** mỗi dạng đứng riêng đã gần đủ (+0,34 đến +0,38), nên phần trùng rất lớn và bốn dạng chia gần đều.
- **Phường chưa thấy:** mức giá khu vực mất hết giá trị; OSM đóng góp lớn nhất. KTC rộng (47 phường).
- Shapley chỉ là cách chia mô tả, không phải đóng góp nhân quả.
- **So cấu hình (điểm 393):** trên 6 mô hình có cả hai bản (L0, K1–K5, hai kịch bản), R² bản rẻ lệch cấu hình của 2a (`PARAMS_V4`) tối đa 0,0059, dưới ngưỡng 0,01, nên giữ bản rẻ.

### AD13. KẾT QUẢ TẬP KHÓA (26/11/2026; decision_log điểm 395–397; `src/w4/cham_tap_khoa.py` chế độ mo, `src/w4/tong_hop_tap_khoa.py`; `results/w4/mo/`, `results/w4/tap_khoa/`)

Bậc cuối: Đà Nẵng nhà đất v8; chung cư c3 (c3_7e chỉ mô tả, cam kết không đổi bậc cuối); TP. HCM h8s; Hà Nội hn_7e. Không sửa lỗi cơ học nào.

Tạo bởi `src/w4/tong_hop_tap_khoa.py`. CV: chạy thử 5 fold (fold s42; chung cư: fold dự án). KTC 95% bootstrap 1.000 lần, seed 42, theo nhóm đơn vị (chung cư: nhóm dự án). Bậc cuối in đậm.

| Khu vực | Mục | n CV / khóa | R² CV | R² tập khóa | MdAPE CV (%) | MdAPE tập khóa (%) |
|---|---|---|---|---|---|---|
| nhà đất | v1 | 43.187 / 8.324 | 0,7260 [0,6949; 0,7512] | 0,7563 [0,7224; 0,7849] | 20,59 [19,81; 21,39] | 19,65 [18,36; 20,77] |
| nhà đất | v3 | 43.187 / 8.324 | 0,8232 [0,8034; 0,8404] | 0,8564 [0,8322; 0,8755] | 14,90 [14,39; 15,42] | 13,24 [12,40; 14,12] |
| nhà đất | v6 | 43.187 / 8.324 | 0,8410 [0,8217; 0,8574] | 0,8725 [0,8534; 0,8878] | 13,38 [12,89; 13,90] | 11,89 [11,15; 12,61] |
| nhà đất | v7 | 43.187 / 8.324 | 0,8469 [0,8296; 0,8623] | 0,8799 [0,8631; 0,8938] | 13,45 [12,98; 13,96] | 11,67 [10,95; 12,50] |
| nhà đất | **v8** | 43.187 / 8.324 | 0,8648 [0,8496; 0,8785] | 0,8984 [0,8846; 0,9094] | 12,84 [12,44; 13,23] | 11,17 [10,63; 11,76] |
| nhà đất | v3 − v1 | 43.187 / 8.324 | 0,0973 [0,0852; 0,1120] | 0,1001 [0,0785; 0,1252] | −5,69 [−6,28; −5,15] | −6,41 [−7,37; −5,34] |
| nhà đất | v6 − v3 | 43.187 / 8.324 | 0,0177 [0,0119; 0,0234] | 0,0162 [0,0089; 0,0253] | −1,52 [−1,82; −1,23] | −1,35 [−1,83; −0,79] |
| nhà đất | v7 − v6 | 43.187 / 8.324 | 0,0059 [0,0036; 0,0089] | 0,0074 [0,0038; 0,0112] | 0,07 [−0,08; 0,23] | −0,22 [−0,49; 0,06] |
| nhà đất | v8 − v7 | 43.187 / 8.324 | 0,0179 [0,0134; 0,0233] | 0,0185 [0,0134; 0,0241] | −0,61 [−0,82; −0,42] | −0,51 [−0,96; −0,07] |
| chung cư | mốc trung bình | 7.848 / 1.585 | −0,0190 [−0,1305; −0,0014] | −0,0027 [−0,3330; −0,0001] | 20,66 [15,76; 31,88] | 28,85 [20,63; 40,24] |
| chung cư | **c3** | 7.848 / 1.585 | 0,1982 [−0,1646; 0,3965] | 0,5056 [−0,0422; 0,6681] | 18,59 [14,82; 25,53] | 19,14 [14,95; 27,95] |
| chung cư | c3_7e | 7.848 / 1.585 | 0,2719 [−0,0295; 0,4522] | 0,5936 [0,2045; 0,7067] | 17,81 [13,81; 23,97] | 16,92 [13,26; 23,90] |
| chung cư | c3_7e − c3 | 7.848 / 1.585 | 0,0737 [0,0125; 0,1701] | 0,0880 [0,0298; 0,2441] | −0,78 [−2,44; 0,56] | −2,23 [−4,66; −0,65] |
| TP. HCM | h7 | 256.354 / 50.213 | 0,8004 [0,7861; 0,8138] | 0,8056 [0,7903; 0,8205] | 16,54 [16,12; 16,96] | 16,62 [16,01; 17,25] |
| TP. HCM | **h8s** | 256.354 / 50.213 | 0,8414 [0,8303; 0,8517] | 0,8486 [0,8372; 0,8590] | 15,04 [14,72; 15,39] | 14,88 [14,42; 15,33] |
| TP. HCM | h8s − h7 | 256.354 / 50.213 | 0,0410 [0,0373; 0,0450] | 0,0429 [0,0378; 0,0485] | −1,50 [−1,65; −1,35] | −1,74 [−2,03; −1,47] |
| Hà Nội | hn_nen | 227.281 / 41.458 | 0,7508 [0,7143; 0,7805] | 0,7661 [0,7389; 0,7900] | 17,72 [17,22; 18,32] | 17,55 [17,12; 18,07] |
| Hà Nội | **hn_7e** | 227.281 / 41.458 | 0,8142 [0,7906; 0,8353] | 0,8283 [0,8083; 0,8459] | 14,82 [14,52; 15,19] | 14,52 [14,21; 14,85] |
| Hà Nội | hn_7e − hn_nen | 227.281 / 41.458 | 0,0634 [0,0532; 0,0764] | 0,0622 [0,0536; 0,0721] | −2,90 [−3,19; −2,63] | −3,03 [−3,37; −2,72] |

##### Khoảng dự đoán T0/U0 (nhà đất)

| Mô hình | Biến thể | Mức | Độ phủ CV | Độ phủ tập khóa | Độ rộng trung vị CV / khóa (% giá) |
|---|---|---|---|---|---|
| v6 | T0 | 90% | 83,7% | 87,0% [84,5; 88,9] | 67,7 / 67,6 |
| v6 | T0 | 80% | 70,7% | 75,3% [72,7; 77,5] | 45,9 / 46,1 |
| v6 | U0 | 90% | 90,9% | 92,3% [90,5; 93,7] | 92,8 / 90,0 |
| v6 | U0 | 80% | 81,2% | 84,0% [81,3; 86,1] | 63,2 / 61,3 |
| v8 | T0 | 90% | 85,5% | 89,0% [87,3; 90,3] | 65,8 / 65,3 |
| v8 | T0 | 80% | 73,0% | 78,3% [76,2; 80,1] | 45,6 / 45,6 |
| v8 | U0 | 90% | 90,7% | 93,2% [91,8; 94,2] | 82,7 / 80,7 |
| v8 | U0 | 80% | 81,4% | 84,7% [82,8; 86,2] | 57,9 / 56,3 |

##### Phân rã sai số: phần giữa đơn vị (G*)

| Khu vực | Mô hình | CV | Tập khóa [KTC] |
|---|---|---|---|
| nhà đất | v6 | 22,7% | 35,3% [29,9; 41,7] |
| nhà đất | v7 | 21,4% | 32,7% [27,7; 38,3] |
| nhà đất | v8 | 15,5% | 24,1% [19,8; 29,1] |
| chung cư | c3 | 56,7% | 60,0% [39,1; 76,6] |
| TP. HCM | h7 | 12,5% | 16,0% [14,2; 17,9] |
| TP. HCM | h8s | 10,4% | 13,5% [11,7; 15,3] |
| Hà Nội | hn_nen | 18,3% | 18,6% [16,1; 21,2] |
| Hà Nội | hn_7e | 12,9% | 12,6% [10,3; 15,0] |

- **Đọc:** mọi bậc cuối trên tập khóa bằng hoặc tốt hơn số CV, và mọi cặp liền kề cùng chiều, cùng cỡ với CV (v8 − v7 +0,0185; h8s − h7 +0,0429; hn_7e − hn_nen +0,0622).
- **Số xấu:** Đà Nẵng nhà đất có phần giữa đơn vị cao hơn CV (v8 24% so với 16%) và MdPE dương (đoán cao) ở tập khóa; T0 90% vẫn phủ thiếu (89,0%), U0 90% phủ dư (93,2%). Chung cư: KTC R² của c3 rất rộng [−0,04; 0,67].
- Bảng đủ: `results/w4/tap_khoa/` (chi_so_ktc, cv_canh_khoa, phan_ra, khoang_T0_U0, theo_phuong, v8_loai_hinh).

### PoC kiểm khớp: đường tính một tin của v8 (Đo; decision_log điểm 400; `poc/kiem_khop.py`, `poc/chay_dem.py`; `results/w4/poc/`, `poc/BAO_CAO_DEM.md`)

Chạy 26/11 22:35–22:59 bằng runner độc lập. Không học lại mô hình. Đáp án là ma trận đặc trưng và dự đoán tập khóa đã lưu lúc chấm.

| Phép | Nội dung | n | Lệch lớn nhất | Ngưỡng | Kết quả |
|---|---|---|---|---|---|
| K1 | Mô hình nạp từ file × ma trận đã lưu | 8.324 | 0 | ≤ 1e-6 | Đạt |
| K2 | 46 mục: đặc trưng bảng, nguồn hợp nhất, cờ, định vị, tọa độ, OSM (51.511 tin); mức giá khu vực, văn bản đã che, txt_ridge, 15 cột điều chế, PCA, ma trận 131 cột, dự đoán (8.324 tin tập khóa) | 51.511 / 8.324 | 0 | bằng nhau / ≤ 1e-9 / ≤ 1e-6 | Đạt 46/46 |
| K4 | Bộ mã hóa mức giá khu vực học lại × bản đã lưu (tin CV có đơn vị đã thấy) | 2.000 | 0 | 0 | Đạt |
| K0a | Đầu-cuối một tin, vector câu đã lưu | 50 | 0 | ≤ 1e-6 mọi tin | Đạt 50/50 |
| K0b | Đầu-cuối một tin, nhúng lại từng tin | 50 | 0 (vector câu lệch tối đa 1,2e-5) | ≤ 0,001 ở ≥ 99% và ≤ 0,01 mọi tin | Đạt 50/50 |

- 50 tin của K0a/K0b chọn theo seed 42, phân tầng: 18 nhà, 18 đất, 9 biệt thự/liền kề, 5 shophouse; 19 tin chỉ biết phường, 13 tin thiếu mặt tiền.
- PCA dựng lại dùng bộ giải `covariance_eigh` (tất định). Nhúng từng tin làm vector câu lệch tới 1,2e-5 và cột PCA lệch tới 2,0e-5, nhưng không đổi dự đoán ở 50/50 tin.
- Không lần nào phải nghỉ vì thiếu RAM hay thử lại vì lỗi. Cổng làm giao diện trên dữ liệu thật đã qua.

### PoC hàng chờ 2: toàn bộ tập khóa qua đường một tin, ba thành phố (Đo; decision_log điểm 401; `poc/chay_dem.py`, `poc/kiem_tp.py`, `poc/kiem_ben.py`; `poc/BAO_CAO_DEM.md`, `poc/GHI_CHU_DEM.md`, `results/w4/poc/kiem_khop.csv`)

Chạy đêm 26–27/11, xong lần cuối 05:49. Mô hình đã chấm, không học lại. Bộ mã hóa khu vực và PCA dựng lại chỉ từ phần CV. Số dưới đây là của bản cuối (`lib_poc.pca_van_ban` tính PCA trên lô 64 dòng).

| Thành phố (mô hình) | K1 | K2 | K4 | K0a 50 tin | Toàn bộ tập khóa (≤ 1e-6) | K0b (nhúng lại) |
|---|---|---|---|---|---|---|
| Đà Nẵng (v8) | đạt (điểm 400) | 46/46 (điểm 400) | đạt | 50/50, lệch 0 | **8.324/8.324, lệch 0** | 1.000 tin: 999 tin \|Δ\| ≤ 0,001 (99,9%), lớn nhất 1,49e-3 ≤ 0,01: đạt |
| TP. HCM (h8s) | 50.213, lệch 0 | 20/21 mục (1 ô hướng nhà, xem dưới) | đạt | 50/50, lệch 0 | **50.213/50.213, lệch 0** | 300 tin: 300/300 lệch 0: đạt |
| Hà Nội (hn_7e) | 41.458, lệch 0 | 20/20 | đạt | 50/50, lệch 0 | **41.458/41.458, lệch 0** | không có (mô hình không dùng vector câu) |

- **Độ bền:** mỗi thành phố 300 tin giả ở giá trị biên, qua đúng hàm app gọi (`giao_tiep.du_doan`). Cả ba: 213 có giá, 87 từ chối có lý do, 0 lỗi.
- **App:** AppTest headless, 8/8 mục đạt (Định giá và Độ tin cậy theo phường × 3 thành phố, Tra tin tập kiểm tra cuối, Giới hạn).
- **K0b, vector câu nhúng lại:** lệch tối đa 2,5e-4 (Đà Nẵng), 1,2e-4 (TP. HCM); các cột văn bản lệch tối đa 3,9e-4 và 1,8e-4.
- **Sửa lỗi cơ học trong đêm**, không đổi mô hình hay ngưỡng; kết quả cũ giữ trong báo cáo:
  - Đà Nẵng lần 1 (PCA một dòng): 8.323/8.324, một tin lệch 5,5e-3.
  - TP. HCM lần 1 (PCA lô 2 dòng): 50.202/50.213, 11 tin lệch 6,6e-5 đến 3,5e-3.
  - Nguyên nhân: với lô dưới 48 dòng, BLAS tính theo nhánh khác lúc chấm, nên PCA lệch 1–6e-6 và làm điểm chia cây đổi phía. Đo trên toàn bộ tập khóa, lô 64 dòng cho lệch PCA bằng 0 ở 8.324 + 50.213 tin.
- **Còn ghi KHÔNG ĐẠT, không sửa:** TP. HCM K2 mục "loai, huong", 1 ô. Hướng "Đông Nam, Tây Bắc" không có trong danh mục của mô hình, nên khi ráp vào mô hình thì cả hai bên đều thành trống. Dự đoán vẫn lệch 0.
- **Nghỉ và khởi động lại:** 5 lần nghỉ vì RAM (tổng 5 phút), 0 lần thử lại vì lỗi. Runner khởi động 8 lần (giám sát khởi động 3 lần; còn lại là tôi khởi động có chủ đích để nạp bản sửa hoặc chạy lại). Tiến trình nhúng Hà Nội không bị đụng.
- **Chưa có:** khoảng dự đoán cho TP. HCM và Hà Nội. Kết quả khớp tuyệt đối chỉ bảo đảm trên máy này; nhánh BLAS phụ thuộc thư viện và CPU.

### Hà Nội: hn_pca, hn_pca_7e (2 PT mô tả; decision_log điểm 403, 405; `src/w4/hn_pca.py`; `results/w4/hn/hn_pca*.csv`)

Phần CV Hà Nội 227.281 tin, fold s42, V6_PARAMS. KTC 95% bootstrap 1.000 lần theo nhóm đơn vị, seed 42. Bậc cuối vẫn hn_7e.

| Mô hình | R² | MdAPE (%) | Phần sai số giữa đơn vị |
|---|---|---|---|
| hn_nen | 0,7508 | 17,72 | 18,3% |
| hn_pca | 0,7754 | 16,67 | 16,2% |
| hn_7e (bậc cuối) | 0,8142 | 14,82 | 12,9% |
| hn_pca_7e | 0,8191 | 14,57 | 12,0% |

| So sánh | ΔR² [KTC] | ΔMdAPE [KTC] | Ước đoán ghi trước |
|---|---|---|---|
| hn_pca − hn_nen | +0,0247 [+0,0198; +0,0321] | −1,05 [−1,26; −0,88] | +0,010 đến +0,030 |
| hn_pca_7e − hn_pca | +0,0437 [+0,0362; +0,0525] | −2,10 [−2,37; −1,87] | +0,035 đến +0,055 |
| hn_pca_7e − hn_7e | +0,0050 [+0,0038; +0,0066] | −0,25 [−0,35; −0,18] | 0 đến +0,005 |

- **Phép giả KHÔNG ĐẠT** theo luật (|ΔR²| ≤ 0,002): xáo vector câu cho ΔR² −0,0029 [−0,0040; −0,0018] so với hn_nen. Lệch về phía âm (cột nhiễu làm kém đi), không phải dấu hiệu rò rỉ.
- Kết luận: vector câu thêm khoảng +0,025 R² cho Hà Nội; phần lớn trùng với TF-IDF + Ridge, nên khi đã có 7e chỉ thêm +0,005.

### Khoảng 90%/80% cho TP. HCM (h8s) và Hà Nội (hn_7e) (Đo; decision_log điểm 404, 406; `src/w4/khoang_tp.py`; `results/w4/tap_khoa/khoang_tp.csv`)

Phân vị phần dư ngoài fold s42 trên phần CV (một cặp hằng số cho cả thành phố). Khác Đà Nẵng: U0 dùng GroupKFold(4) riêng trong tập học. Độ phủ kèm KTC bootstrap theo nhóm đơn vị.

| Mô hình | Mức | q dưới / trên (ln) | Độ rộng trung vị (% giá) | Độ phủ CV chéo fold | Độ phủ tập khóa |
|---|---|---|---|---|---|
| h8s | 90% | −0,4585 / +0,4531 | 94,1 | 90,0% [89,4; 90,5] | 90,0% [89,2; 90,7] |
| h8s | 80% | −0,3185 / +0,3253 | 65,7 | 80,0% [79,2; 80,7] | 80,1% [79,0; 81,1] |
| hn_7e | 90% | −0,4165 / +0,4241 | 86,9 | 90,0% [89,0; 90,7] | 90,4% [89,7; 91,1] |
| hn_7e | 80% | −0,3034 / +0,3072 | 62,1 | 80,0% [78,8; 80,9] | 80,7% [79,7; 81,5] |

- Đối chiếu Đà Nẵng v8 U0 90%: độ phủ CV 90,7%, tập khóa 93,2%, độ rộng khoảng 81–83% giá.
- PoC hiện khoảng cho cả 3 thành phố; `poc/kiem_khoang.py` 16/16 đạt.

### PoC kiểm hồi quy trước báo cáo (Kiểm; decision_log điểm 407–409; `poc/chay_hoi_quy.py`; `results/w4/poc/hoi_quy_2711.csv`, `poc/BAO_CAO_DEM.md` mục 27/11)

- 80/80 mục đạt, lệch 0 ở mọi phép so dự đoán. Đà Nẵng: K1, K2 46/46, K4, K0a 50/50, K0b 50 tin (rút gọn), toàn bộ 8.324/8.324 (commit f1df08c). TP. HCM, Hà Nội: K1, K4, K0a 50/50, mẫu 5.000/5.000 tin tập khóa seed 42 (commit a633573; thay toàn bộ vì đường dự đoán không đổi từ lần chạy điểm 401). Độ bền 300 × 3: 0 lỗi. kiem_khoang 16/16.
- Khởi động: máy chủ trả lời sau 5,9 giây; định giá lần đầu (AppTest) Đà Nẵng 25,7 giây, TP. HCM 18,2 giây, Hà Nội 0,9 giây; lần sau ≤ 0,5 giây.
- 20 câu thông báo đề xuất sửa, chờ duyệt. Checklist kiểm tay `poc/KIEM_THU_NGUOI_DUNG.md` (15 bước).

### PoC câu chữ giao diện (Kiểm; decision_log điểm 410–411; `poc/kiem_chu.py`; `results/w4/poc/kiem_chu.csv`)

- Sửa 20 câu thông báo theo nguyên tắc người dùng duyệt (không tên nội bộ, số kiểu Việt Nam, câu khoảng 90% chung, bắt lỗi). `lib_poc.py` không đổi.
- kiem_chu 23/23 (K0a 50 × 3 lệch 0; tin mẫu 70,1 / 168,3 / 32,0 triệu/m² khớp; quét chữ 17 màn sạch); kiem_khoang 16/16.

### Đo A: độ phân giải vị trí phường → đơn vị (PT; decision_log điểm 412; `src/w4/abc_a_phan_giai.py`; `results/w4/do_abc/a_*.csv`, bậc `w6abc_A_P`)

- A_P = v4 với tọa độ + 52 cột OSM cấp phường cho mọi tin. Kiểm trước: tâm phường, OSM phường, v4 chạy lại đều lệch 0.
- Đơn vị chưa thấy: R² v4 0,8357, A_P 0,7989, v2 0,7908. v4 − A_P +0,0367 [+0,0275; +0,0458] (82% của v4 − v2); A_P − v2 +0,0081 [+0,0049; +0,0119]; v4 − v2 +0,0448 [+0,0350; +0,0546]. Trên 37.002 tin định vị tới đơn vị: v4 − A_P +0,0519 [+0,0425; +0,0632], A_P − v2 +0,0099.
- G* (v4 − A_P): Δgiữa −0,0291 [−0,0373; −0,0216], Δtrong −0,0076 [−0,0093; −0,0058]; 79% phần giảm ở phần giữa đơn vị.
- Phường chưa thấy: R² v4 0,8080, A_P 0,6804, v2 0,3615. v4 − A_P +0,128 [+0,058; +0,266]; A_P − v2 +0,319 [−0,016; +0,615].
- Ước đoán: kịch bản chính đúng cả ba; phường chưa thấy sai cả hai (số đo cao hơn khoảng ước).

### Đo B: vị trí vi mô trong đơn vị (PT; decision_log điểm 413; `src/w4/abc_b1_cham_nhan.py`, `abc_b2_hedonic.py`; `results/w4/do_abc/b_*.csv`, `kiem_tay_30.csv`) — bộ phân loại chưa đạt, số mô tả; nhãn đã được người dùng kiểm (29/30 đồng ý, điểm 420)

- Nguồn 195 nhãn: phiên LLM đọc mù 16/11 09:45–09:48, không mở file kết quả bộ phân loại. Người dùng kiểm 30 tin (`kiem_tay_30.csv`): đồng ý 29/30 (97%), đạt ngưỡng 90%; tin r137746 sửa KHONG_RO → MT (bộ phân loại cũng gán KHONG_RO, nên độ đúng MT, KIET không đổi).
- Chấm: độ đúng MT 43/50 = 86% [74; 93], KIET 36/50 = 72% [58; 83] → không đạt ngưỡng 90%; độ rộng 16/16; p_A 25/50 = 50% → bản chính `vi_tri_r8`. Không chạy B3, B4.
- Hồi quy hiệu ứng cố định đơn vị (mô tả): trong kiệt so với mặt tiền cùng đoạn đường Đất −36,9% [−40,1; −33,6], Nhà −37,3% [−39,5; −35,0]; kiệt hẹp nhất so với kiệt từ 4,5 m −22,4% [−25,8; −18,9]; độ sâu ≥ 50 m so với dưới 50 m −1,3% [−9,6; +7,6]. G2, V1, V2, V3, V5, V6 đạt; V4 không đạt. R7 (hiệu chỉnh phân loại nhầm) khoảng −55%.

### Đo C: văn bản khi dữ liệu giá thưa (PT; decision_log điểm 414; `src/w4/abc_c_thua_van_ban.py`; `results/w4/do_abc/c_*.csv`, bậc `w6abc_C_*`)

- K1, K5 dùng lại OOF đường cong độ thưa (md5 khớp; tái lập mức 2% lệch 0). Văn bản = Ridge TF-IDF đã che (học lồng trong phần học đã cắt) + 15 cột điều chế, không vector câu. 14,7 phút máy.
- K1T − K1: 100% +0,047 [+0,039; +0,055]; 25% +0,036; 10% +0,048; 5% +0,048; 2% +0,043 [+0,031; +0,056]. K5T − K5: 100% +0,024 [+0,018; +0,032]; 2% +0,019 [+0,011; +0,029]. Tỉ lệ bù: 101% (100%) → 21% [16; 28] (2%); seed 43, 44 ở 2%: 19%, 44%.
- R² riêng điểm Ridge: 0,735 (100%) → 0,348 (2%). G* K5T − K5: mức 100% Δgiữa −0,0165, Δtrong −0,0074; mức 2% Δgiữa −0,0168, Δtrong −0,0021.
- Kiểm rò rỉ (xáo văn bản, 2%): K1T −0,0003 đạt; K5T +0,0033 [−0,0014; +0,0081] KHÔNG ĐẠT (ngưỡng 0,002) → "nghi rò rỉ", KTC chứa 0. Không chạy thêm phép xáo; K5T − K5 ở mức 2% không dùng làm kết luận (điểm 420).
- Ước đoán: 100% đúng (sát cận trên); 2% sai cả ba về phía thấp.
- Báo cáo ba phép: `results/w4/do_abc/BAO_CAO_ABC.md`.


### Luồng geo: đặc trưng không gian dùng được khi nào (PT, phân tích sau; decision_log điểm 444–452; báo cáo `docs/giao_viec/geo_*_ket_qua.md`)

- A0 (Đà Nẵng, MdAPE L0 → v8): S1 28,2 → 12,8%; S2 30,4 → 14,9%; S3 10% 31,8 → 18,2%; S3 2% 34,3 → 23,9%. ΔR² tọa độ + OSM so mức giá khu vực: S1 +0,045, S3 10% +0,070, S3 2% +0,200, S2 +0,468 (thứ tự giữ ở 3 lần chia; geo_h).
- G1 dạng sửa (giá trị đặc trưng không gian lớn khi cấp gần nhất mất lịch sử giá): K5 − K1 từ 100% → 2%: Đà Nẵng +0,046 → +0,201; HCM Kaggle +0,056 → +0,152; HCM HF +0,006 → +0,045; HN HF +0,016 → +0,177; hiệu dương, KTC không chứa 0 ở 4/4 bộ. Dạng k/(n+k) theo số tin cùng phường: không thấy.
- G2 (Kaggle): nhiễu tọa độ 50 m còn 93–96% mức tăng R²; tâm phường mất phần lớn.
- Bảng giá nhà nước: Đà Nẵng L0 + giá S2 −7,65 điểm % (K1 ở S2 không tác dụng); K5 + giá ≈ 0; v8 + giá không lặp → không giữ. K1 + giá − K1 ở S2: Đà Nẵng −4,30, HCM −0,40, HN −0,59 điểm % (ΔR² đạt Holm 3/3).
- Văn bản (v8 so L3): ΔR² +0,019 đến +0,028 ở 4 kịch bản; 67–76% giữa đơn vị; nhóm vi mô 25% (chọn cụm lồng). SatCLIP/GeoCLIP không thêm trên OSM.
- S4 thành phố mới (geo_i, một seed): cần hiệu chỉnh mức bằng ~200 tin đích; sau đó OSM −12,9 / −5,5 / −5,4 điểm % (Đà Nẵng / HCM / HN, đạt 3/3); giá nhà nước sau OSM 1/3; vẫn kém mô hình trong thành phố 8,7–10,2 điểm %.
- Giá lân cận qua ranh hành chính (geo_j, Đà Nẵng, trên L3): 0/8 phép đạt; tốt nhất S2 J2 (phần dư L0 của 10 đơn vị gần nhất) −0,53 điểm % [−1,18; −0,06], ΔR² +0,0026 [−0,0029; +0,0113], Holm 0,49; S1, S3 ≈ 0. Không chạy kiểm chứng (luật điểm 456). Điểm 459.
- Hiệu chỉnh mức cục bộ ở thành phố mới (geo_k, S4, mô hình đặc điểm + OSM học ở hai thành phố khác, 200 tin có giá của thành phố đích, 20 lần rút): theo quận (H1) so một mức chung (H0) Δ MdAPE Đà Nẵng −2,17 điểm % [−3,09; −1,29] (25,82 → 23,65%), TP. HCM −4,31 [−5,16; −3,59] (26,89 → 22,57%), Hà Nội +0,03 [−0,30; +0,38] (ΔR² +0,047) → đạt 2/3. Theo khoảng cách (H2, phụ) −3,02 / −3,65 / −0,33. Với 1.000 tin vẫn kém mô hình học trong thành phố 3,4–8,3 điểm %; rút phân tầng theo quận không tốt hơn rút ngẫu nhiên. Điểm 460.
- Mượn hay tự học ở thành phố mới (geo_m, n = 200–20.000 tin tại chỗ rút ngẫu nhiên): mượn + hiệu chỉnh theo quận gần phẳng theo n (Đà Nẵng ~23,5%, TP. HCM ~21,5%, Hà Nội ~27%); tự học thắng từ n ≤ 200 ở Đà Nẵng (22,2% → 12,8% ở 20.000), Hà Nội (25,9% → 16,7%), từ 1.000 ở TP. HCM (20,9% → 16,9%). Mượn rồi học thêm tốt nhất ở n = 200 tại 2/3 thành phố (Đà Nẵng −0,89, Hà Nội −2,47 điểm %; đạt luật), hết lợi từ 1.000 tin. Điều phối tự học lại B bằng code riêng: n = 200 Đà Nẵng 20,4%, Hà Nội 20,8%. Lạc quan vì mẫu rải đều. Điểm 464.
- Số theo tiền và sàng lọc (geo_n, geo_o; phép đo): Đà Nẵng, căn trung vị 9,64 tỷ. Tọa độ + OSM thêm vào mức giá khu vực: đơn vị đã có giao dịch 11,29 → 10,11% (−110 triệu/căn); đơn vị mới, phường đã có 16,9 → 13,4% (−300 triệu); phường mới 31,0 → 15,9% (−1,52 tỷ; lặp 3 cách chia phường, KTC rộng). TP. HCM, Hà Nội: đơn vị đã có −0,2 điểm %; phường mới −1,4 / −1,5 (mức quận đã tốt). Ảnh vệ tinh 10 m / 0,6 m, SatCLIP, GeoCLIP: không phân biệt được với 0 khi đã có tọa độ + OSM. Phường mới Đà Nẵng: khoảng 80% 5,5–26,2 → 7,1–13,8 tỷ; xếp hạng đơn vị Spearman 0,61 → 0,93. Điểm 465–469.
- **Vị trí cấp từng căn (geo_q, bộ Kaggle 18 vùng, 44.407 tin; tập kiểm tra cuối mới 5.927 tin, khóa trước mọi mô hình):** chỉ vị trí cấp đơn vị (U) 31,6% → + tọa độ căn, OSM tại căn, vi mô hẻm (E+) 27,0% (−4,62 [−6,19; −3,14] điểm %, ~166 triệu/căn) → + OSM nhiều bán kính, môi trường quanh căn, độ trung tâm mạng đường (E++) 25,8% (−1,23 [−2,29; −0,31]). CV gộp E+ − U −4,18; 6/6 vùng lớn âm. Nhóm giá lân cận chưa đạt. Điểm 471–475.
- **Đêm 07/12 (geo_r, geo_s, geo_t):** trong cùng đơn vị (hiệu ứng cố định đơn vị, phần phát triển), căn sát hẻm rẻ hơn 9,8% [−15,6; −3,6], mật độ giao lộ +1 độ lệch chuẩn +5,0%, xa đường không phải hẻm −0,4%/100 m. Tọa độ lệch 25 m giữ ~96%, 50 m ~85% mức giảm. Kỹ thuật tinh vi (so sánh bằng attention, biểu diễn mạng đường, bề mặt giá nhiều thang) không đạt luật; hình thái công trình Open Buildings đạt ở CV (−0,71) nhưng không lặp trên tập kiểm tra (−0,01). Lưu ý: E+ − U chỉ đơn vị cấp đường ~−3,4 (phân tích sau); Hà Nội tập kiểm tra −1,3 (KTC chứa 0). Điểm 480.
- Giúp nhiều nhất ở đâu (geo_u, mô tả, E+ − U ở CV): Đất −5,15, Nhà riêng −1,77; đơn vị = cả phường −6,96, cấp đường −3,44; quy ra tiền 18/21 nhóm −110 đến −210 triệu/căn; các cách chia chồng lấn, chỉ cách "số tin của đơn vị" có chênh rõ trên tập kiểm tra. Điểm 482.
- **Ảnh vệ tinh 0,6 m ở phường chưa có tin rao (geo_v, 07/12, phân tích sau, CV):** L3 15,89% → L3 + 32 cột ảnh 0,6 m 15,66%; Δ MdAPE −0,23 điểm % [−0,76; +0,44] (seed 43: −0,14 [−0,67; +0,58]; seed 44: +0,03 [−0,32; +0,51]); Δ tiền −24 triệu/căn [−69; +55]. Không khác 0 ở cả 3 cách chia. Điều phối tự tính lại MdAPE từ OOF: khớp.
- **Thuộc tính vị trí cụ thể, so trong cùng đơn vị (geo_w, 08/12, mô tả, phần phát triển bộ thứ hai):** hướng Tây so với Đông: tự khai +2,3% [−2,2; +7,1], tính từ OSM −0,4% [−2,1; +1,4] → chưa phát hiện; vị trí thấp hơn xung quanh 500 m từ 1 m trở lên −2,6% [−4,6; −0,6] (p phép giả < 0,002; p gom cụm 0,016; TP. HCM cũ −0,1%, đơn vị vùng thấp −1,1% [−3,5; +1,4]); đường dây điện trong 50 m −2,0% [−9,3; +4,9]; ga metro không ước (4 đơn vị). 38 hồi quy.
- **OSM sai thì sao (geo_sim, 09/12, phân tích sau, CV phần phát triển):** bộ thứ hai, tiện ích OSM thêm sau tọa độ −0,23 điểm % [−0,58; +0,14] (seed 43: −0,39); xóa 40% điểm tiện ích: thay đổi −0,00 [−0,22; +0,20] (ngẫu nhiên), +0,07 [−0,21; +0,30] (lệch) → không nhạy; E+ − U giữ 98–102%. Đà Nẵng, mức trần OSM bỏ sót theo mô tả: chợ 33,9% (xáo 43,5%), trường 12,1% (14,2%), biển/sông 1 km 3,4% (11,0%). Nhóm D (Open Buildings) chia ô 2 km: −0,55 [−0,88; −0,25], giữ 77% của −0,71. Điểm 498.
- **Nguồn mới (geo_ng, 09/12, khảo sát):** 17 trang tin rao: chỉ guland, nhadat.cafeland có tọa độ từng tin, chưa trang nào đạt chắc ngưỡng (guland TP. HCM cách đường ≤ 50 m 12/24, Đà Nẵng 44%, Hà Nội 19%); đa giác thửa chỉ có qua API nội bộ cổng TP. HCM (từng điểm); không có bộ địa chính mở. Điểm 501.
- **OSM so với Overture (geo_ov, 09/12, phân tích sau, CV):** OSM chứa 12,4% [9,9; 14,7] số tiện ích Overture ở Đà Nẵng, 7,2% [6,3; 8,4] ở TP. HCM cũ (trừ khớp tình cờ: 5,9%, 3,5%). Gộp OSM ∪ Overture (≈ 3,6 lần số điểm) ở 3 mốc Đà Nẵng: Δ −0,09 [−0,25; +0,05] (OSM đứng riêng S1), +0,18 [−0,25; +0,57] (S2), +0,34 [−0,06; +0,79] (thêm sau tọa độ S2) → không đổi. Điểm 502.
- **Tiện ích đầy đủ hơn ở cấp từng BĐS (geo_ov3, 09/12, phân tích sau, CV bộ thứ hai):** OSM ∪ Overture so với OSM −0,34 điểm % [−0,70; +0,06] (seed 43: −0,40 [−0,77; −0,07]); TP. HCM cũ −0,68 [−1,21; −0,21]; so với bỏ hẳn cột tiện ích −0,56 [−0,93; −0,15]. Ở TP. HCM cũ, cột OSM thưa so với bỏ cột +0,42 [−0,01; +0,74]. Điểm 507.
- **Ghép thửa đất qua API cổng quy hoạch TP. HCM (geo_thua, 09/12, 50 tin bộ thứ hai, phần phát triển):** có thửa trả về 33/50; diện tích thửa lệch ≤ 20% so với tin 9/50 (18%; 27,3% trên tin có thửa); trung vị diện tích thửa ÷ diện tích tin 4,6; 21/33 thửa lớn gấp ≥ 2 lần → chưa dùng được. Điểm 509.
- **Ảnh hưởng mới của vị trí (geo_hb, 09/12, phân tích sau, phần phát triển):** đường bay: Đà Nẵng −3,7% [−13,6; +4,6], TP. HCM cũ −4,7% [−10,0; +1,5] → chưa phát hiện. Gần đường sắp có ≤ 500 m (cùng phường): Đà Nẵng −15,8% [−20,0; −11,7], p phép giả 0,000, chủ yếu gần tuyến đường sắt cao tốc quy hoạch, chưa tách được nguyên nhân; TP. HCM cũ +4,3% [−1,2; +9,8]. guland (geo_gl): không đạt ngưỡng tọa độ. Điểm 514, 515.

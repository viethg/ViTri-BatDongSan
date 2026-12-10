# Tóm tắt kết quả R2 — Phễu dữ liệu Đà Nẵng

Nguồn: `R2_phieu_du_lieu.ipynb`. Seed = 42. Giá/m² tính bằng **triệu đồng/m²** (dữ liệu gốc: giá bằng đồng).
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

Giữ lại 27,17% so với ban đầu. Đã lưu `df_scope.parquet` (50.537) và `df_scope_nodedup.parquet` (98.920).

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
- Ba hình R2 đã được vẽ lại để bỏ tên biến nội bộ khỏi nhãn (R2 phải chạy lại từ `danang_raw.parquet` có sẵn trong máy, không tải gì mới).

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
- `sample_index` của checkpoint là chỉ số dòng của bộ dữ liệu toàn quốc, còn tập sau lọc không giữ chỉ số gốc. Cách join: đọc cột tỉnh của 10 shard đã có trong máy (không tải gì mới) để dựng chỉ số toàn quốc của 185.973 tin Đà Nẵng, rồi ghép với `danang_raw.parquet` theo thứ tự, rồi khớp tập sau lọc theo khóa (tên, mô tả, giá, diện tích).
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

## A. Ranh giới 47 phường/xã (script `W2/build_wards.py`, hình `figures/fig_wards47_map.png`)
- **Tên phường trong dữ liệu theo NQ 1251 (hiệu lực 01/01/2025):** 47 phường trong tập sau lọc, không có tên cũ nào (Hòa Khê, Tam Thuận, Hải Châu I/II, An Hải Đông/Tây…); toàn bộ dữ liệu Đà Nẵng (169.183 tin có phường) cũng không có. 12 tên khớp cột tên mới của bảng quy đổi, 35 tên không có trong bảng (phường giữ nguyên). Tập sau lọc có 7 quận/huyện (Hoàng Sa chỉ 3 tin, đã bị loại).
- **Nguồn:** file HDX 2020 (`vnm_adm_gov_20201027.zip`) không còn; bộ HDX COD-AB hiện tại (25/09/2025) chỉ tới cấp tỉnh. Dùng **Kontur Boundaries Vietnam 28/06/2023** (dựng từ OSM, ODbL, 28,5 MB nén, tải từ HDX). Trong Đà Nẵng: 7 quận/huyện (cấp 7) và **56 phường/xã cũ** (cấp 10).
- **Gộp đa giác theo bảng quy đổi → 47 đơn vị.** Kiểm tra: 56 phường cũ đều gán được quận; mọi tên cũ trong bảng có trong Kontur; quận theo bảng = quận theo vị trí; tổng diện tích 56 phường = 7 quận/huyện = 985,4 km² (tỉ lệ 1,0000), chồng lấn 0, hình học hợp lệ, không đơn vị nào nhiều mảnh rời.
- **Khớp với dữ liệu:** 47/47 tên khớp, không lệch quận; **50.537/50.537 tin** gắn được vào một đa giác phường.
- **Đầu ra:** `W2/wards_danang_56_old.gpkg` (56 phường cũ, kèm tên 2025 và quận), `W2/wards_danang_47.gpkg` (47 đơn vị, kèm tên cũ đã gộp, dân số Kontur, số tin).
- **Kết luận cho hình:** Ranh giới 47 phường/xã theo NQ 1251 được dựng lại bằng cách gộp 56 phường/xã cũ từ OSM, khớp đủ tên với dữ liệu và phủ kín diện tích thành phố. Nhờ đó có thể cắt đường OSM theo phường để dựng đơn vị đường × phường cho bước lấy OSM và ảnh vệ tinh.
- **Điểm còn nghi ngờ:** (1) hai điều chỉnh một phần (Hòa Minh → Thanh Khê Tây; Thuận Phước → Thanh Bình) không tái tạo được; Hòa Minh có 3.743 tin (đông thứ 4) nên phần biên Hòa Minh/Thanh Khê Tây có thể lệch; (2) ranh giới OSM không phải ranh giới chính thức của nhà nước, độ chính xác hình học chưa đối chiếu; (3) bảng quy đổi lấy từ bài báo, mới kiểm tra nhất quán số học (56 − 9 = 47), chưa đối chiếu văn bản NQ 1251.
- Nguồn cần ghi trong báo cáo: Kontur Boundaries for Vietnam (2023), © OpenStreetMap contributors, ODbL.

## B. Chuẩn hóa tên đường (script `W2/step_a_e.py`, bảng `W2/street_keys.csv`)
- Sửa lỗi `W2/street_norm.py`: tiền tố "đường/phố/phường" trước đây bị cắt SAU khi bỏ dấu nên cắt nhầm họ "Dương" (22 tên, 854 tin) và "Phó Đức Chính" (182 tin); nay cắt khi còn dấu, 30/30 test đạt.
- Số tên đường: 1.938 (gốc) → 1.937 (NFC) → 1.924 (khóa chuẩn hóa). Đơn vị đường × phường: 3.967 → 3.962; đơn vị ≥10 tin: 1.168 → 1.166. Chỉ 5 đơn vị bị gộp trong cùng phường ("Số 5"/"5" ở 3 phường; Nguyễn Nghiễm/Nghiêm; hai dạng Unicode của Phan Văn Trường).
- Bỏ dấu thanh làm 13 khóa gộp tên khác dấu (Hà Bổng/Bồng, Lê Văn Thứ/Thủ, Nguyễn Bính/Bình, Hòa/Hóa/Hỏa Sơn…); trong dữ liệu chúng ở phường khác nhau nên không gộp đơn vị, nhưng gây khớp nhầm với OSM (vd "Hòa Sơn 6" ở xã Hòa Sơn khớp đường OSM "Hóa Sơn 6" ở Hòa Cường Nam; bước kiểm tra phường bắt được).

## C. Khớp đơn vị với đường OSM (script `W2/step_c_d.py`)
- OSM (Overpass, ảnh chụp 08/11/2026, ODbL): 8.660 way có tên trong khung bao → 8.479 way cắt 47 phường; 4.192 tên, 4.070 khóa. Lưu `data_ext/osm/osm_named_highways_danang.{json,gpkg}`.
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

## D. Hình học đơn vị (`W2/units_geom.gpkg`)
- 2.043 đơn vị loại 1 (41.186 tin), mỗi dòng: mã đơn vị, tên, phường, tên OSM, kiểu khớp, cờ `fuzzy_lech_so`, số tin, chiều dài trong phường. Chiều dài: trung vị 329 m, p10 117 m, p90 1.299 m, lớn nhất 20,9 km (Quốc lộ 14G ở Hòa Phú; Yết Kiêu và Hoàng Sa ở Thọ Quang ~18 km).
- Bảng đầy đủ mọi đơn vị và phân loại: `W2/units_match.csv`.

## E. Mẫu gán nhãn (`W2/label_sample.csv`)
- 150 tin (seed 42): 75 nhà (68 Nhà, 4 Biệt thự/Nhà liền kề, 3 Shophouse), 75 đất; mô tả trung vị 406 ký tự. `id` = `r<số dòng>` trong `danang_raw.parquet` (đã kiểm tra nối ngược); bảng nối toàn bộ `W2/scope_ids.csv`. 8 tin nối được tới >1 dòng gốc (nội dung y hệt) bị loại khỏi diện chọn mẫu.

## Điểm đáng ngờ còn lại (Tuần 2)
1. **Ngày đăng:** 1.189 tin gốc (196 tin trong `df_scope`) có ngày dạng không phần lẻ giây bị đọc thành rỗng ở notebook R2; ảnh hưởng hình theo tháng và việc chọn tin mới nhất khi khử trùng lặp. Sửa bằng `format="ISO8601"` (chưa làm, cần tạo lại `df_scope`).
2. **Phường ghi trong tin có thể sai:** 2.142 tin loại 2 có đường cách phường <300 m (giáp ranh, nới ngưỡng có thể cứu), nhưng 2.725 tin có đường cách >1 km: hoặc tin ghi sai phường, hoặc có hai đường cùng tên mà OSM thiếu một, hoặc ranh giới/bảng quy đổi sai (cụm An Hải Bắc → An Hải Nam đáng kiểm tra).
3. **Fuzzy:** nên bỏ khớp fuzzy khi lệch chữ số và duyệt tay ~45 cặp còn lại trước khi dùng.
4. **Đơn vị rất dài** (quốc lộ, đường ven biển >10 km): đặc trưng ảnh/OSM lấy trung bình dọc cả đoạn có thể không đại diện cho vị trí tin.

## F. Gắn vị trí cho từng tin theo quyết định 08/11/2026 (script `W2/step_location.py`, xem `decision_log.md`)
- `match_names` chỉ còn exact (fuzzy tắt; nếu bật phải cùng chữ số), 35 test đạt.
- Khớp theo `ref` OSM (đã tải thêm 10 way chỉ có ref, 17 KB): 25 đơn vị không khớp tên có ref; 19 đơn vị (318 tin) qua kiểm tra phường (ĐT 601/602/605, Quốc lộ 1A→QL.1).
- **Mỗi tin một dòng (`W2/listing_location.parquet`, 50.537 tin):**

| Lý do | Đơn vị | Tin | Mức vị trí |
|---|---|---|---|
| exact (đường cắt phường) | 1.999 | 40.664 (80,5%) | đường × phường |
| giap_ranh (cách < 300 m) | 446 | 2.089 (4,1%) | đường × phường, cờ giáp ranh |
| ref | 19 | 318 (0,6%) | đường × phường |
| lech_xa (cách ≥ 300 m) | 1.143 | 4.241 (8,4%) | phường |
| khong_khop | 355 | 3.225 (6,4%) | phường |

  Tổng: **43.071 tin (85,2%) ở mức đường × phường**, 7.466 (14,8%) ở mức phường. `lech_xa` gồm 472 đơn vị/1.648 tin cách 300 m–1 km (khoảng chưa có quyết định; xếp tạm vào mức phường) và 671 đơn vị/2.593 tin cách > 1 km.
- **Chẩn đoán lệch > 1 km (`W2/ward_mismatch.csv`):** 240 cặp (phường trong tin → phường OSM chính). Cặp lớn nhất Hòa Hiệp Nam → Hòa Liên (648 tin) gần như toàn bộ là "Số 5" (đường đánh số trùng tên ở nhiều nơi). 32 đơn vị/820 tin là đường tên dạng số. Bỏ đường số: 639 đơn vị/1.773 tin, 217 cặp, 5 cặp đầu chỉ 30,5% số tin, cặp phường giáp nhau 30,2%, trung vị 1 tin/đơn vị (384 đơn vị chỉ 1 tin). Tỉ lệ lệch cao nhất ở các xã Hòa Vang (Hòa Khương 50%, Hòa Sơn 42%, Hòa Phong 41%) và Hòa Hiệp Nam/Bắc (~37%).
- **Cụm An Hải (`figures/fig_anhai_check.png`):** tin ghi An Hải Nam (exact, 1.126 tin) có đường nằm chủ yếu ở An Hải Đông cũ (664) và An Hải Tây cũ (323), chỉ 86 ở An Hải Bắc cũ → khớp bảng quy đổi (An Hải Nam = Đông + Tây). Tin ghi An Hải Bắc (exact, 3.175 tin): 2.196 ở An Hải Bắc cũ, 478 ở Đông cũ, 264 ở Tây cũ, 237 ngoài ba phường; các đường lệch là dải đường ngay phía nam An Hải Bắc (Lê Hữu Trác, Nguyễn Văn Thoại, Phạm Quang Ảnh…).
- **Kết luận hình An Hải:** Tin ghi An Hải Nam rơi đúng vào hai phường cũ được gộp, nên bảng quy đổi và ranh giới của An Hải Nam đáng tin. Khoảng 23% tin ghi An Hải Bắc thực ra nằm trên các đường phía nam ranh giới, trải ở cả An Hải Đông và Tây cũ, nên giống tin ghi phường theo tên quen gọi hơn là một lỗi ranh giới đơn lẻ.
- **Nhận định chung:** lệch > 1 km **rải rác** (nhiều cặp, phần lớn đơn vị 1 tin), nghiêng về tin ghi sai phường hoặc trùng tên đường (đường số, đường cùng tên ở nơi khác mà OSM thiếu); **không** thấy dấu hiệu một ranh giới sai tập trung. Ngoại lệ có cấu trúc: đường đánh số (Số 5, 10, 14B…) cần quy tắc riêng.
- **Hình học và điểm:** `W2/units_geom.gpkg` 2.464 đơn vị (exact 1.999, giáp ranh 446, ref 19), 43.071 tin; chiều dài trung vị 299 m, p90 1.209 m, lớn nhất 32.980 m (Quốc lộ 1A ở Hòa Hiệp Bắc). `W2/unit_points.gpkg`: **6.960 điểm**; trung vị 2 điểm/đơn vị; 1.030 đơn vị chỉ 1 điểm; 40 đơn vị chạm trần 20 điểm; mọi điểm nằm trên đường (lệch tối đa 0,00 m).
- **Điểm đáng ngờ mới:** (1) đường hai chiều tách làm hai way trong OSM (quốc lộ, đường lớn) làm chiều dài bị tính gấp đôi và điểm lấy mẫu dày gấp đôi (QL 1A ở Hòa Hiệp Bắc 33 km là ví dụ); (2) đường đánh số trùng tên ở nhiều phường: kể cả đơn vị "exact" có thể khớp sai nếu phường có nhiều đường số trùng nhau; (3) khoảng 300 m–1 km (1.648 tin) chưa có quyết định.

## G. Hoàn thiện gắn vị trí (quyết định 08/11/2026 lần 2, `decision_log.md`)
- Gộp đường hai chiều: bỏ 1.167/6.328 đoạn way ở 203 đơn vị; tổng chiều dài các đơn vị mức đường × phường 1.637 km → 1.421 km.
- Đường tên dạng số còn ở mức đường × phường: 8 đơn vị/40 tin; chuyển về mức phường 1 đơn vị/4 tin ("Số 5" ở An Hải Bắc, 2 cụm cách > 500 m). Phần lớn đường số lệch đã ở mức phường từ trước (lech_xa).
- **Mức vị trí (50.537 tin): đường × phường 43.067 (85,2%); phường 7.470 (14,8%).** Lý do: exact 40.660 (80,5%), lech_xa 4.241 (8,4%), khong_khop 3.225 (6,4%), giap_ranh 2.089 (4,1%), ref 318 (0,6%), so_trung_ten 4.
- `W2/units_geom.gpkg`: 2.463 đơn vị; chiều dài trung vị 298 m, p90 1.115 m, lớn nhất 27.604 m (ĐT 601 ở Hòa Bắc). `W2/unit_points.gpkg`: **6.349 điểm** (trước: 6.960); trung vị 2 điểm/đơn vị; 1.046 đơn vị 1 điểm; 13 đơn vị 20 điểm.

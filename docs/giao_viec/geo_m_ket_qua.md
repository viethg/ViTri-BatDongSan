# Kết quả geo_m — thành phố mới: n giao dịch tại chỗ thì mượn, tự học hay mượn rồi học thêm (06/12/2026, tab code)

Giao việc: [20261206_geo_m.md](20261206_geo_m.md). Ước đoán: `decision_log.md` điểm 462 (không sửa). **Phân tích sau, chỉ phần CV**, không đổi mô hình cuối.
Nhật ký, quyết định ở ca biên: [NHAT_KY_geo_m.md](../geo/NHAT_KY_geo_m.md). Code: [m_lib.py](../../src/geo/m_lib.py), [m1_tinh.py](../../src/geo/m1_tinh.py), [m0_chay.py](../../src/geo/m0_chay.py), [m2_tong_hop.py](../../src/geo/m2_tong_hop.py).
Kết quả: [m_bang.csv](../../results/geo/m_bang.csv), [m_hieu.csv](../../results/geo/m_hieu.csv), [m_diem_cat.csv](../../results/geo/m_diem_cat.csv), [m_kiem_dn.csv](../../results/geo/m_kiem_dn.csv) (và `_hcm`, `_hn`), [m_log.txt](../../results/geo/m_log.txt); hình [fig_geo_m_duong_cong.png](../../figures/fig_geo_m_duong_cong.png).

"Giao dịch tại chỗ" ở đây là **tin rao** (giá chào) của thành phố đích, không phải giao dịch thật.

## 0. Trạng thái chạy
- Runner nền 13:53–14:50 (pid 25856), `m_trang_thai.json`: `tong = xong`, không bước lỗi. 144/144 (thành phố × n × lần rút) có file: Đà Nẵng 754 s, TP. HCM 1.378 s, Hà Nội 1.258 s.
- **Kiểm tương đương A với geo_k:** cả ba thành phố 12/12 khớp. A trên tập chấm đủ trùng từng lần rút với `k_o/{tp}_T1_nn_n200.npz` (lệch 0,0). Trung bình 10 lần rút trên tập chính so với [k_duong_cong_n.csv](../../results/geo/k_duong_cong_n.csv) (H1, n = 200): Đà Nẵng 23,70 vs 23,65 (+0,05); TP. HCM 22,52 vs 22,57 (−0,05); Hà Nội 27,59 vs 27,62 (−0,03), đều trong ±0,3.
- Lần chạy thử đầu (2 lần rút) lệch +0,45 và đã dừng đúng luật. Nguyên nhân: chính geo_k ở 2 lần rút đầu cũng là 24,01 và 24,16, tức lệch do lần rút, không do cách làm. Sau đó đã sửa phép kiểm chế độ thử (xem nhật ký).
- Tập chấm chính bỏ tin có thể là đăng lại, trung bình mỗi lần rút: Đà Nẵng 652 (n = 200) → 8.941 (n = 20.000); TP. HCM 238 → 17.104; Hà Nội 537 → 25.273.

## 1. Bảng gọn — MdAPE (%) trên tập chính, trung bình các lần rút
In đậm = tốt nhất ở dòng. KTC 95% và min–max xem [m_bang.csv](../../results/geo/m_bang.csv).

| n | Đà Nẵng A | B | C | TP. HCM A | B | C | Hà Nội A | B | C |
|---|---|---|---|---|---|---|---|---|---|
| 200 | 23,70 | 22,18 | **21,29** | **22,52** | 26,66 | 22,92 | 27,59 | 25,90 | **23,44** |
| 500 | 23,48 | 19,37 | **19,25** | 21,92 | 22,86 | **21,48** | 27,25 | 21,87 | **21,70** |
| 1.000 | 23,25 | **16,84** | 17,17 | 21,43 | 20,86 | **20,52** | 27,09 | **20,08** | 20,34 |
| 2.000 | 23,33 | **15,41** | 15,82 | 21,39 | **19,55** | 19,77 | 26,87 | **19,15** | 19,52 |
| 5.000 | 23,46 | **13,95** | 14,47 | 21,27 | **18,31** | 18,70 | 26,83 | **17,87** | 18,33 |
| 20.000 | 23,79 | **12,80** | 12,94 | 21,37 | **16,92** | 17,19 | 26,79 | **16,69** | 17,09 |

A = mượn mô hình + hiệu chỉnh theo quận; B = tự học tại chỗ; C = mượn rồi học thêm. Lần rút: 10 (n ≤ 2.000), 5 (n = 5.000), 3 (n = 20.000).

## 2. Phép chính (Holm 6 phép): C − tốt nhất(A, B), MdAPE, điểm %
"Tốt nhất" chọn theo MdAPE trung bình **trước** khi tính KTC, nên là **chọn sau**. KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị cho trung bình các lần rút. p là p bootstrap hai phía; "< 0,002" nghĩa là 0/1.000 lần lặp bootstrap rơi phía bên kia.

| Thành phố | n | Tốt nhất(A, B) | C − tốt nhất | KTC 95% | min–max lần rút | p Holm | ΔR² |
|---|---|---|---|---|---|---|---|
| Đà Nẵng | 200 | B | **−0,89** | [−1,27; −0,49] | −1,86; +0,22 | < 0,002 | +0,038 |
| Đà Nẵng | 1.000 | B | **+0,33** | [+0,13; +0,56] | −0,13; +0,68 | < 0,002 | +0,008 |
| TP. HCM | 200 | A | **+0,39** | [+0,08; +0,69] | −0,85; +1,10 | 0,02 | +0,011 |
| TP. HCM | 1.000 | B | **−0,35** | [−0,50; −0,19] | −0,60; +0,16 | < 0,002 | +0,011 |
| Hà Nội | 200 | B | **−2,47** | [−2,86; −2,10] | −3,84; −1,15 | < 0,002 | +0,099 |
| Hà Nội | 1.000 | B | **+0,26** | [+0,12; +0,39] | −0,42; +0,77 | < 0,002 | +0,003 |

Cả 6 KTC không chứa 0, nhưng **chiều không thống nhất**: C tốt hơn ở 3 ô (Đà Nẵng 200, Hà Nội 200, TP. HCM 1.000) và kém hơn ở 3 ô (Đà Nẵng 1.000, Hà Nội 1.000, TP. HCM 200, ô sau kém hơn A). Các ô "kém hơn" đều nhỏ (+0,26 đến +0,39 điểm %). Khi C kém về MdAPE, R² của C vẫn nhỉnh hơn hoặc ngang (C − B ở n = 1.000: Đà Nẵng +0,008 [−0,001; +0,016], Hà Nội +0,003 [−0,002; +0,008]); còn PPE10 thì kém (Đà Nẵng −0,86 điểm %, Hà Nội −0,31 điểm %). Nghĩa là C bớt được vài sai số lớn nhưng đoán kém sát ở phần giữa phân phối.

## 3. Điểm cắt n* (mô tả): n nhỏ nhất mà B − A < 0 và KTC không chứa 0
| Thành phố | n* | B − A tại n* | B − A ở n = 20.000 | Mọi n lớn hơn đều đạt |
|---|---|---|---|---|
| Đà Nẵng | **≤ 200** (mức nhỏ nhất của lưới) | −1,52 [−2,32; −0,72] | −10,98 | có |
| TP. HCM | **1.000** (500: B kém hơn +0,94 [+0,53; +1,28]) | −0,57 [−0,99; −0,23]; 9/10 lần rút âm | −4,45 | có |
| Hà Nội | **≤ 200** | −1,68 [−2,22; −1,12]; 9/10 lần rút âm | −10,10 | có |

Lưới n thưa (200, 500, 1.000…), nên n* chỉ cho biết khoảng: ở TP. HCM điểm cắt nằm trong (500; 1.000]; ở Đà Nẵng và Hà Nội chưa biết dưới 200 thì thế nào.

## 4. Ba nhận xét
1. **Mượn mô hình chỉ đáng dùng khi có rất ít tin, và chỉ ở TP. HCM.** A gần như phẳng theo n (Đà Nẵng 23,3–23,8; TP. HCM 21,3–22,5; Hà Nội 26,8–27,6), vì hiệu chỉnh theo quận chỉ dịch mức giá chứ không học lại cấu trúc. Tự học vượt A từ n ≤ 200 ở Đà Nẵng và Hà Nội, từ n = 1.000 ở TP. HCM. Ở n = 20.000, B tốt hơn A 4,5–11,0 điểm %. Giả thuyết, **chưa kiểm**: TP. HCM rộng (272 phường, 6.504 nhóm đơn vị so với 47 phường, 2.973 nhóm ở Đà Nẵng), nên 200 tin phủ quá mỏng cho tự học; còn ở Hà Nội A kém sẵn nên B thắng sớm.
2. **"Mượn rồi học thêm" chỉ có lợi ở vùng n nhỏ, đúng chỗ chuyển giao.** Theo MdAPE trung bình, C tốt nhất ở n = 200–500 (Đà Nẵng, Hà Nội) và n = 500–1.000 (TP. HCM); lợi lớn nhất ở Hà Nội n = 200 (−2,47 điểm % so với B). Từ n ≈ 1.000–2.000 trở lên, C kém B đều đặn 0,2–0,5 điểm % (KTC không chứa 0 ở mọi ô n ≥ 2.000) và PPE10 kém 0,5–1,4 điểm %. Điểm xuất phát mượn từ thành phố khác thành gánh nặng khi đã đủ dữ liệu tại chỗ. Quy tắc gợi ý: dưới ~1.000 tin thì dùng C (ở TP. HCM dưới ~500 tin thì A ≈ C); từ ~1.000–2.000 tin thì tự học B.
3. **Không được so thẳng với vạch "mô hình học đủ dữ liệu tại chỗ".** Ở n = 20.000, B (Đà Nẵng 12,80; TP. HCM 16,92; Hà Nội 16,69) đã thấp hơn vạch S2 (15,89; 17,53; 17,91). Lý do không phải 20.000 tin tốt hơn toàn bộ dữ liệu, mà là hai kịch bản khác nhau: S2 chấm **phường chưa thấy**, còn ở đây mẫu rút ngẫu nhiên khắp thành phố nên phần lớn tin chấm nằm trong phường, thậm chí đơn vị, đã có tin trong mẫu. Trên phần "đơn vị chưa có trong mẫu", B ở n = 20.000 là 15,72 / 20,10 / 21,28, gần hoặc cao hơn vạch. Cũng vì lý do này, mọi con số ở đây **lạc quan** so với tình huống thật: ở một thành phố mới, dữ liệu đầu tiên thường dồn vào vài quận chứ không rải ngẫu nhiên. Phép này chưa đo trường hợp đó.

## 5. So với ước đoán điểm 462 (không sửa ước đoán)
| Mục | Ước đoán | Thực tế | Đánh giá |
|---|---|---|---|
| A | Đà Nẵng ~23–24; TP. HCM ~21,5–22,5; Hà Nội ~27; gần phẳng | 23,3–23,8; 21,3–22,5; 26,8–27,6; phẳng | đúng |
| B, n = 200 | Đà Nẵng 26–34; TP. HCM 24–30; Hà Nội 24–30 | 22,18; 26,66; 25,90 | Đà Nẵng **tốt hơn ước đoán ~4 điểm %**; hai thành phố kia trong khoảng |
| B, n = 1.000 | 20–25 cả ba | 16,84; 20,86; 20,08 | Đà Nẵng ngoài khoảng (tốt hơn); hai thành phố kia trong khoảng, sát cận dưới |
| B, n = 20.000 | 13–18 | 12,80; 16,92; 16,69 | Đà Nẵng hơi ngoài (tốt hơn); còn lại trong khoảng |
| n* | Đà Nẵng, TP. HCM trong (1.000; 5.000]; Hà Nội ≤ 1.000 | Đà Nẵng ≤ 200; TP. HCM 1.000; Hà Nội ≤ 200 | Đà Nẵng **sai** (sớm hơn nhiều); TP. HCM sai sát biên (1.000 không thuộc (1.000; 5.000]); Hà Nội đúng |
| C − tốt nhất, n ≤ 1.000 | −1 đến −4 | 9 ô: −2,47 đến +0,39; chỉ Hà Nội 200 rơi vào khoảng | **sai** phần lớn: lợi nhỏ hơn và đổi chiều từ n = 1.000 (Đà Nẵng, Hà Nội) |
| C − tốt nhất, n = 20.000 | −0,5 đến +0,3 | +0,13; +0,28; +0,40 | Đà Nẵng, TP. HCM đúng; Hà Nội ngoài một chút |

Hướng lệch chung: **tự học mạnh hơn ước đoán** (nhất là Đà Nẵng, nơi đặc trưng OSM và mức giá khu vực của thành phố nhỏ đủ tốt chỉ với vài trăm tin); **lợi ích của mượn rồi học thêm nhỏ hơn và hẹp hơn ước đoán.**

## 6. Ghi chú cho điều phối
- Không ghi `decision_log.md`, `results/CHI_MUC_PHEP_THU.md`, `results_summary.md`. Điều phối cần thêm: 1 phép thử (geo_m) với 6 phép chính Holm; n* và các hiệu khác chỉ là mô tả.
- Quyết định ở ca biên (nhóm fold trong = khóa đăng lại; CV chọn số vòng lồng đủ, trần 2.000 vòng, dừng sớm 50; bootstrap chỉ trên tập chính): [NHAT_KY_geo_m.md](../geo/NHAT_KY_geo_m.md). Tham số LightGBM ngoài số vòng giữ nguyên `PARAMS_V4`, `n_jobs` 3.
- Số vòng do CV chọn (trung vị theo ô): B 166–403 ở n ≤ 5.000, 516–940 ở n = 20.000; số vòng học cuối lớn nhất 1.286. Trần 2.000 bị chạm ở **1/1.440 fold CV** (Đà Nẵng, n = 500, B; số vòng cuối là trung bình 5 fold nên vẫn dưới trần). Ảnh hưởng không đáng kể, không chạy lại.
- Không commit.

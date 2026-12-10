# Kết quả geo_o: khoảng giá 80% và xếp hạng khu (06/12/2026, tab code)

Giao việc: [20261206_geo_o.md](20261206_geo_o.md); ước đoán: `decision_log.md` điểm 467. Nhật ký, ca biên: [NHAT_KY_geo_o.md](../geo/NHAT_KY_geo_o.md).
**Phép đo, không học mô hình mới.** Chỉ đọc dự đoán ngoài fold đã có (geo_a, bổ sung geo_n chia ngẫu nhiên, geo_g); chỉ phần CV; không dùng ca "rao lệch giá"; không ghi `decision_log.md`, không commit.

- Script: [o1_do.py](../../src/geo/o1_do.py) (đo), [o2_hinh.py](../../src/geo/o2_hinh.py) (hình). Log: [o_log.txt](../../results/geo/o_log.txt).
- Bảng: [o_bang.csv](../../results/geo/o_bang.csv) (93 dòng; cột `phan` = `khoang_80` / `xep_hang_don_vi` / `xep_hang_phuong`), bản phụ [o_khoang_tercile.csv](../../results/geo/o_khoang_tercile.csv), đối chiếu [o_kiem_mdape.csv](../../results/geo/o_kiem_mdape.csv).
- Hình: [fig_geo_o_khoang.png](../../figures/fig_geo_o_khoang.png), [fig_geo_o_xep_hang.png](../../figures/fig_geo_o_xep_hang.png).

## 0. Đối chiếu đầu vào
MdAPE tính lại từ 20 file dự đoán khớp [n_bang_slide.csv](../../results/geo/n_bang_slide.csv) (K5 ở S2 của TP. HCM, Hà Nội đối chiếu với [g2_bang.csv](../../results/geo/g2_bang.csv), vì n_bang_slide chỉ có K1, K3 ở S2). **Lệch lớn nhất 0,00000 điểm %** (ngưỡng 0,05) → không dừng.

## 1. Cách đo (tóm tắt)
- **Khoảng 80%:** phần dư e = y − dự đoán (thang ln giá/m²). Tin ở fold f nhận khoảng [dự đoán + q10; dự đoán + q90], q10/q90 = phân vị của e trên **các fold khác** (cùng tình huống, cùng mô hình). **Độ rộng** = exp(q90 − q10) − 1, tức cận trên chia cận dưới, trừ 1; trung vị theo tin. **Tỷ đồng** = giá cả căn trung vị của bộ (Đà Nẵng 9,64 tỷ; TP. HCM 8,60; Hà Nội 13,40) × (e^q90 − e^q10).
- **Xếp hạng:** đơn vị có ≥ 3 tin (Đà Nẵng 1.847 đơn vị; TP. HCM 3.748; Hà Nội 2.949), phường có ≥ 10 tin (47; 268; 376). Trung vị giá thật và trung vị giá dự đoán theo khu → Spearman, và độ đúng nhóm 20% đắt nhất (trong các khu mô hình xếp vào top 20%, tỉ lệ khu thật sự nằm trong top 20%).
- **KTC 95%:** bootstrap 1.000 lần theo nhóm của tình huống (S2: phường; còn lại: nhóm đơn vị; xếp hạng phường: phường), seed 42, cùng trọng số cho mọi mô hình → hiệu theo cặp. Trong mỗi lần lặp, q10/q90 tính lại có trọng số.
- Mô hình: Đà Nẵng **L1** (đặc điểm BĐS + mức giá khu vực) và **L3** (L1 + tọa độ + OSM). TP. HCM, Hà Nội: **K1** (như L1), **K5** (K1 + tọa độ + OSM, tương ứng L3), **K3** (đặc điểm BĐS + OSM, không có mức giá khu vực; là cặp K3 − K1 đang dùng trên slide ở S2).

## 2. Bảng gọn
**Đà Nẵng** (độ rộng khoảng 80% tính theo % giá dự đoán; tỷ đồng cho căn 9,64 tỷ; Spearman cấp đơn vị):

| Tình huống | Mô hình | Độ phủ | Độ rộng | Độ rộng (tỷ) | Spearman đơn vị | Top 20% đúng | Spearman phường |
|---|---|---|---|---|---|---|---|
| Đường đã có giao dịch | L1 | 80,0% | 63,8% [61,2; 66,3] | 4,81 | 0,977 [0,974; 0,980] | 88,1% | 0,997 |
| | L3 | 80,0% | 57,5% [55,0; 59,8] | 4,43 | 0,983 [0,980; 0,985] | 89,5% | 0,998 |
| Đường chưa có tin, phường đủ lịch sử giá | L1 | 79,9% | 105,0% [98,8; 111,5] | 7,20 | 0,924 [0,915; 0,932] | 76,8% | 0,994 |
| | L3 | 80,0% | 80,7% [75,8; 85,9] | 5,89 | 0,953 [0,946; 0,959] | 82,7% | 0,997 |
| Còn 10% lịch sử giá | L1 | 79,8% | 150,2% [137,9; 162,9] | 9,94 | 0,880 [0,867; 0,892] | 67,0% | 0,969 |
| | L3 | 79,9% | 119,8% [112,0; 127,7] | 8,16 | 0,916 [0,906; 0,925] | 76,2% | 0,984 |
| Còn 2% lịch sử giá | L1 | 79,4% | 236,2% [211,8; 254,7] | 13,67 | 0,716 [0,689; 0,741] | 52,7% | 0,895 |
| | L3 | 79,9% | 175,9% [160,3; 196,2] | 10,92 | 0,832 [0,815; 0,848] | 68,1% | 0,966 |
| **Khu mới (phường chưa có tin)** | L1 | **74,2%** [59,8; 79,0] | 301,8% [159,2; 412,5] | 19,68 | 0,614 [0,364; 0,827] | 42,2% | 0,849 [0,685; 0,935] |
| | L3 | 79,7% [78,3; 80,4] | 95,3% [88,2; 105,7] | 6,84 | **0,933 [0,893; 0,946]** | 78,6% | 0,980 [0,942; 0,991] |

**Hiệu L3 − L1, Đà Nẵng** (KTC bootstrap theo cặp):

| Tình huống | Độ rộng (điểm %) | Độ rộng (tỷ) | Spearman đơn vị | Top 20% (điểm %) | Spearman phường |
|---|---|---|---|---|---|
| Đường đã có giao dịch | −6,2 [−7,1; −5,5] | −0,38 [−0,44; −0,34] | +0,006 [+0,004; +0,007] | +1,4 [−0,5; +4,3] | +0,002 [−0,001; +0,008] |
| Đường chưa có tin | −24,4 [−28,9; −19,1] | −1,31 [−1,63; −0,96] | +0,029 [+0,023; +0,035] | +5,9 [+3,3; +9,8] | +0,004 [−0,002; +0,017] |
| Còn 10% | −30,3 [−39,5; −20,2] | −1,77 [−2,42; −1,21] | +0,037 [+0,028; +0,045] | +9,2 [+4,8; +13,0] | +0,015 [−0,004; +0,049] |
| Còn 2% | −60,4 [−79,9; −33,8] | −2,75 [−3,81; −1,93] | +0,116 [+0,089; +0,144] | +15,4 [+11,1; +20,5] | +0,071 [+0,016; +0,147] |
| Khu mới | −206,5 [−315,4; −61,7] | −12,83 [−17,86; −2,76] | +0,319 [+0,103; +0,559] | +36,5 [+11,2; +56,5] | +0,131 [+0,037; +0,289] |

**TP. HCM, Hà Nội (bộ HF)** (độ phủ mọi ô 79,9–80,0%):

| Bộ | Tình huống | Mô hình | Độ rộng | Độ rộng (tỷ) | Spearman đơn vị | Spearman phường |
|---|---|---|---|---|---|---|
| TP. HCM (căn 8,60 tỷ) | đã có giao dịch | K1 / K5 | 103,0% / 101,5% | 6,20 / 6,13 | 0,962 / 0,964 | 0,995 / 0,996 |
| | | K5 − K1 | −1,5 [−2,0; −1,1] | −0,07 | +0,002 [+0,001; +0,003] | +0,001 |
| | khu mới | K1 / K3 / K5 | 132,8% / 120,1% / 115,5% | 7,57 / 7,06 / 6,79 | 0,901 / 0,935 / 0,939 | 0,958 / 0,986 / 0,987 |
| | | K5 − K1 | −17,3 [−25,0; −11,3] | −0,79 | +0,039 [+0,018; +0,063] | +0,029 [+0,016; +0,048] |
| | | K3 − K1 | −12,7 [−20,8; −6,5] | −0,51 | +0,034 [+0,013; +0,058] | +0,028 [+0,014; +0,047] |
| Hà Nội (căn 13,40 tỷ) | đã có giao dịch | K1 / K5 | 91,4% / 90,0% | 8,92 / 8,81 | 0,973 / 0,975 | 0,996 / 0,997 |
| | | K5 − K1 | −1,5 [−1,8; −1,1] | −0,11 | +0,002 [+0,001; +0,003] | +0,000 |
| | khu mới | K1 / K3 / K5 | 120,4% / 110,5% / 107,9% | 11,15 / 10,48 / 10,27 | 0,937 / 0,939 / 0,943 | 0,970 / 0,975 / 0,980 |
| | | K5 − K1 | −12,6 [−19,3; −7,3] | −0,87 | +0,006 [−0,010; +0,016] | +0,010 [+0,004; +0,015] |
| | | K3 − K1 | −9,9 [−16,5; −4,6] | −0,66 | +0,001 [−0,017; +0,013] | +0,005 [−0,003; +0,013] |

TP. HCM, Hà Nội ở S1, S3: ngoài phạm vi giao việc, không đo.

**Bản phụ theo tercile số tin cùng phường trong phần học** ([o_khoang_tercile.csv](../../results/geo/o_khoang_tercile.csv), chỉ điểm): khoảng chung (một q10/q90 cho cả fold) **phủ thiếu ở tercile thưa** — Đà Nẵng đường đã có giao dịch L3 76,0% (tercile 2, 3: 82,5%, 81,6%), đường chưa có tin L3 76,8%, TP. HCM đã có giao dịch 75,5%. Tính phân vị riêng theo tercile đưa độ phủ về 79–80%, đổi lại khoảng ở tercile thưa rộng hơn (Đà Nẵng đã có giao dịch L3: 66,6% so với 52,5–54,4%). Không làm được ở khu mới (mọi tin có 0 tin cùng phường trong phần học). Ở "còn 2%", nhiều tin có 0 tin cùng phường nên tercile 1 lớn hơn (16.843 tin).

## 3. Ba nhận xét
1. **Khoảng giá cho từng căn còn rộng, kể cả khi có đủ lịch sử giá.** Căn dự đoán 9,6 tỷ ở đường đã có giao dịch có khoảng 80% từ 7,7 đến 12,1 tỷ (L3); ở khu mới từ 7,1 đến 13,8 tỷ. Như vậy khoảng này đủ cho thẩm định sơ bộ (biết căn thuộc mức giá nào) nhưng không thay được định giá từng căn. Độ phủ gần đúng 80% ở mọi ô trừ khu mới với L1 (74,2%): khi chỉ có mức giá khu vực, phần dư ở các phường khác nhau quá nhiều nên khoảng tính chéo vừa rộng (5,5–26,2 tỷ) vừa phủ thiếu.
2. **Thứ tự đắt/rẻ giữa các khu tốt hơn nhiều so với giá từng căn, và thông tin vị trí từ bản đồ giúp nhiều nhất đúng ở chỗ thiếu lịch sử giá.** Ở khu mới Đà Nẵng, Spearman cấp đơn vị tăng từ 0,61 lên 0,93 (+0,32 [+0,10; +0,56]); nhóm 20% đắt nhất đoán đúng từ 42% lên 79%; khoảng 80% hẹp lại 12,8 tỷ cho căn 9,64 tỷ. **Spearman khu mới L3 = 0,933 [0,893; 0,946] ≥ 0,8 (ngưỡng chốt trước) → được dùng câu "đủ để sàng lọc"** cho xếp hạng đơn vị ở Đà Nẵng; cận dưới KTC cũng trên 0,8. Ở đường đã có giao dịch, phần thêm chỉ còn +0,006.
3. **Ở TP. HCM, Hà Nội, tọa độ + OSM thêm ít vì mức giá khu vực lùi về quận vẫn tốt** (khớp điểm 467). Ở khu mới, mức giá khu vực một mình đã cho Spearman đơn vị 0,90 (TP. HCM), 0,94 (Hà Nội); thêm tọa độ + OSM làm khoảng hẹp 12–17 điểm % (0,8–0,9 tỷ/căn) và Spearman tăng +0,04 (TP. HCM; Hà Nội +0,006, KTC chứa 0). Ở đường đã có giao dịch, thay đổi khoảng 1,5 điểm %. Câu "thêm nhiều khi lịch sử giá thô, thêm ít khi đã có" đúng cả với khoảng giá và xếp hạng.

## 4. So với ước đoán điểm 467
| Ước đoán | Thực tế | Đánh giá |
|---|---|---|
| Độ phủ 77–83% mọi ô | 79,4–80,0% mọi ô; riêng khu mới L1 74,2% | trong khoảng, trừ khu mới L1 (thấp hơn). Lưu ý: ngoài khu mới, độ phủ gần 80% do cách dựng (phân phối phần dư giữa các fold gần như nhau) |
| Độ rộng đã có giao dịch L3 30–45% | 57,5% | vượt trên |
| Đường chưa có tin (S1) L3 35–55% | 80,7% | vượt trên |
| Khu mới L1 80–140% | 301,8% | vượt xa |
| Khu mới L3 40–70% | 95,3% | vượt trên |
| Spearman đã có giao dịch L3 0,90–0,96 | 0,983 | vượt trên |
| Spearman khu mới L1 0,40–0,70 | 0,614 | trong khoảng |
| Spearman khu mới L3 0,75–0,90 | 0,933 | vượt trên |
| TP. HCM, Hà Nội khu mới: L3 − L1 thu hẹp ≤ 10 điểm % | K3 − K1: −12,7 / −9,9; K5 − K1: −17,3 / −12,6 | biên: Hà Nội K3 trong, còn lại thu hẹp nhiều hơn ước đoán (KTC của ba ô chứa hoặc gần 10) |

Cả bốn ước đoán độ rộng đều thấp hơn thực tế, cùng một chiều (thực tế gấp 1,3–2,2 lần cận trên của ước đoán). Một nguyên nhân có thể: độ rộng ở đây là tỉ lệ cận trên/cận dưới trừ 1, nên q10, q90 cỡ ±0,23 trên thang ln đã cho 57%; dễ hình dung nhầm thành "± một nửa". Xếp hạng thì tốt hơn ước đoán. Phần ghi vào lịch sử ước đoán do điều phối quyết định.

## 5. Ghi lại, không tự sửa
- Hình [fig_geo_o_xep_hang.png](../../figures/fig_geo_o_xep_hang.png), bảng bên phải dùng K5 (cùng định nghĩa với L3: mức giá khu vực + tọa độ + OSM, thêm `co_gan_bien`). Slide hiện ghi K3 − K1 ở khu mới TP. HCM, Hà Nội; số K3 có ở bảng trên và trong [o_bang.csv](../../results/geo/o_bang.csv). Nếu slide giữ K3 thì cần thống nhất chú giải.
- Độ đúng nhóm 20% cấp phường ở Đà Nẵng: 47 phường → k = 10, bước 10%, KTC rất rộng (vd. 80% [54,5; 100]); không nên đưa lên slide.
- geo_o là **một phép đo**. Chưa thêm dòng vào `results/CHI_MUC_PHEP_THU.md`, `results_summary.md` (giao việc chỉ cho ghi file `o_*`); điều phối ghi và đánh số.

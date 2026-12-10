# Kết quả geo_j — giá lân cận qua ranh hành chính khi thưa (06/12/2026, tác tử phụ, runner nền)

Giao việc: [20261206_geo_j.md](20261206_geo_j.md). Ước đoán, luật chọn biến thể, luật đọc: [decision_log.md](../../decision_log.md) điểm 456. Nhật ký: [NHAT_KY_geo_j.md](../geo/NHAT_KY_geo_j.md).
Đây là **phân tích sau**, chỉ dùng phần CV. Tập kiểm tra cuối chỉ được đọc cột `tap` để loại ra.

## 0. Tóm tắt
- **Kết quả âm.** Ở Đà Nẵng, không biến thể nào **đạt** ở kịch bản nào (đạt = Δ MdAPE < 0 và ΔR² > 0, cả hai KTC 95% không chứa 0, Δ MdAPE qua Holm 8 phép). Vì vậy, theo luật điểm 456, **phần 2 (kiểm chứng Hà Nội, TP. HCM) không chạy**.
- Dấu hiệu duy nhất là S2 (phường chưa thấy) với J2 (giá lân cận tính trên phần dư L0): Δ MdAPE **−0,53 điểm %** [−1,18; −0,06]. Tuy vậy ΔR² +0,0026 có KTC chứa 0 [−0,0029; +0,0113], và p = 0,062 → p Holm = 0,49. Kết luận: không đạt.
- Ở S3 2% và S3 10% (độ thưa), thay đổi chỉ từ −0,06 đến +0,08 điểm %, mọi KTC chứa 0. Ở S1 thay đổi là +0,06 và +0,10, KTC chứa 0. Kết quả S1 khớp với phép 7d trước đây.
- Theo luật chọn biến thể, **J2** được chọn: ở S2, J2 có −0,53 so với −0,21 của J1, cách nhau 0,31 ≥ 0,1 điểm %. Biến thể được chọn nhưng không được dùng, vì phần 2 không chạy.
- Tổng số phép thử: **8** (khai phá Đà Nẵng). Không có phép kiểm chứng nào.

## 1. Thiết kế đã chạy
- Nền: L3 = đặc điểm (22 cột) + mức giá khu vực (lồng trong fold) + tọa độ + OSM. OOF lấy từ `results/geo/a_oof/a0_L3__*.parquet`. LightGBM `V6_PARAMS`, `n_jobs` 2.
- **Kiểm tương đương: đạt.** Chạy lại L3 ở S2 fold 0 (8.655 hàng kiểm tra, 81 cột) bằng code mới, lệch dự báo lớn nhất so với OOF cũ là 4,44e-16 ≤ 1e-6. Vì vậy dùng OOF cũ làm nền.
- Đặc trưng được tính trong từng fold và chỉ từ hàng học:
  - **J1** (`lag_y`): trung bình ln(giá/m²) của 10 đơn vị gần nhất theo tâm đơn vị, trọng số là số tin học.
  - **J2** (`lag_du`): như J1 nhưng tính trên phần dư y − ŷ_L0. ŷ_L0 của hàng học là OOF lồng (GroupKFold 5 trong tập học, nhóm = nhóm loại trừ).
  - Cả hai biến thể có thêm `lag_kc` (khoảng cách trung bình, km).
  - Với **mọi hàng**, láng giềng chỉ lấy trong các đơn vị học không thuộc nhóm loại trừ của chính hàng đó: nhóm đơn vị ở S1 và S3, phường ở S2.
- **Kiểm rò rỉ** (ở mọi fold, 3.260 cặp (đơn vị, nhóm) của hàng học, tính lại bằng vét cạn):
  - 0 láng giềng cùng nhóm loại trừ.
  - 0 đơn vị của hàng kiểm tra nằm trong kho láng giềng.
  - Khoảng cách trung bình khớp KDTree (lệch ≤ 1,8e-15 km).
  - Giá trị `lag` khác vét cạn chỉ ở những mẫu có khoảng cách bằng nhau tại láng giềng thứ 10. Lý do: đơn vị chỉ có tọa độ tâm phường nằm trùng điểm nhau; ở các mẫu không có khoảng cách bằng nhau thì khác biệt là 0.
- Mô tả đặc trưng: 100% hàng có giá trị (Đà Nẵng không có đơn vị thiếu tọa độ). Trung vị `lag_kc` (hàng kiểm tra / hàng học), số đơn vị trong kho mỗi fold:

| Kịch bản | Trung vị `lag_kc` kiểm tra | Trung vị `lag_kc` học | Kho (đơn vị/fold) |
|---|---|---|---|
| S2 phường chưa thấy | 0,59 km | 0,68 km | ~2.453 |
| S3 thưa 2% | 2,19 km | 4,67 km | ~51 |
| S3 thưa 10% | 0,78 km | 0,92 km | ~250 |
| S1 đơn vị chưa thấy | 0,22 km | 0,22 km | ~2.461 |

## 2. Kết quả Đà Nẵng (43.187 tin phần CV)

| Kịch bản | L3: MdAPE / R² / PPE10 | J1 | J2 |
|---|---|---|---|
| S2 phường chưa thấy | 15,89% / 0,8102 / 33,5% | 15,67% / 0,8124 / 33,7% | 15,36% / 0,8127 / 34,8% |
| S3 thưa 2% | 24,05% / 0,6185 / 22,3% | 24,07% / 0,6202 / 22,2% | 23,99% / 0,6197 / 22,3% |
| S3 thưa 10% | 18,56% / 0,7538 / 29,1% | 18,65% / 0,7536 / 29,0% | 18,62% / 0,7523 / 29,0% |
| S1 đơn vị chưa thấy | 13,39% / 0,8401 / 39,4% | 13,44% / 0,8402 / 39,3% | 13,49% / 0,8398 / 39,3% |

Hiệu theo cặp so với L3 (bootstrap 1.000 lần theo nhóm của kịch bản, seed 42; Holm trên 8 p của Δ MdAPE):

| Kịch bản | So sánh | Δ MdAPE (điểm %) [KTC 95%] | p / p Holm | ΔR² [KTC 95%] | ΔPPE10 (điểm %) [KTC 95%] | Đạt |
|---|---|---|---|---|---|---|
| S2 | J1 − L3 | −0,21 [−0,65; +0,14] | 0,28 / 1 | +0,0023 [−0,0038; +0,0121] | +0,26 [−0,57; +1,12] | không |
| S2 | J2 − L3 | **−0,53 [−1,18; −0,06]** | 0,062 / 0,49 | +0,0026 [−0,0029; +0,0113] | +1,29 [−0,03; +3,24] | không |
| S3 2% | J1 − L3 | +0,02 [−0,17; +0,22] | 0,81 / 1 | +0,0017 [−0,0015; +0,0045] | −0,10 [−0,39; +0,18] | không |
| S3 2% | J2 − L3 | −0,06 [−0,25; +0,12] | 0,55 / 1 | +0,0012 [−0,0016; +0,0040] | −0,00 [−0,27; +0,28] | không |
| S3 10% | J1 − L3 | +0,08 [−0,24; +0,42] | 0,60 / 1 | −0,0002 [−0,0052; +0,0050] | −0,09 [−0,66; +0,45] | không |
| S3 10% | J2 − L3 | +0,05 [−0,15; +0,23] | 0,60 / 1 | −0,0015 [−0,0038; +0,0007] | −0,10 [−0,47; +0,27] | không |
| S1 | J1 − L3 | +0,06 [−0,13; +0,26] | 0,58 / 1 | +0,0002 [−0,0031; +0,0041] | −0,13 [−0,70; +0,43] | không |
| S1 | J2 − L3 | +0,10 [−0,10; +0,29] | 0,29 / 1 | −0,0003 [−0,0035; +0,0039] | −0,04 [−0,61; +0,57] | không |

![Δ MdAPE theo kịch bản](../../figures/fig_geo_j_hieu.png)

Hình: [fig_geo_j_hieu.png](../../figures/fig_geo_j_hieu.png). Chỉ có Đà Nẵng, vì Hà Nội và TP. HCM không chạy theo luật.

## 3. Nhận xét
1. **S2 J2: KTC phân vị không chứa 0, nhưng p xấp xỉ chuẩn là 0,062.** Hai cách cho kết luận khác nhau vì phân phối bootstrap lệch: S2 chỉ có 47 phường để rút lại. Luật điểm 456 dùng p Holm, và ΔR² cũng phải có KTC không chứa 0, nên kết quả là **không đạt**. Mức −0,53 điểm % chỉ là khám phá, chưa đủ để nói "có giá trị".
2. **Khi thưa (S3), giá lân cận không thêm gì.** Ở S3 2%, kho láng giềng chỉ có ~51 đơn vị mỗi fold. Láng giềng của hàng học ở xa hơn hẳn láng giềng của hàng kiểm tra (trung vị 4,67 so với 2,19 km), nên giá "hàng xóm" là giá ở khá xa. Nhiều khả năng mức giá quận trong L3 đã mang phần thông tin này. Tôi chưa kiểm nguyên nhân chênh khoảng cách giữa hàng học và hàng kiểm tra; một khả năng là việc loại cả nhóm đơn vị của chính hàng học trong kho thưa.
3. **S1 ≈ 0**, khớp với 7d. Khi đã có mức giá đơn vị, phường và tọa độ (láng giềng chỉ cách khoảng 0,22 km), giá lân cận không thêm gì. J2 tốt hơn J1 ở S2 và S3 2%, nhưng khác biệt giữa hai biến thể nhỏ hơn độ bất định.

## 4. So ước đoán điểm 456 (không sửa ước đoán)

| Ý | Ước đoán | Thực tế | Đúng/sai |
|---|---|---|---|
| S1 Đà Nẵng, Δ MdAPE biến thể tốt hơn | 0 đến −0,4 (KTC chứa 0 khả năng cao) | +0,06 (J1), KTC chứa 0 | **sai** về khoảng (điểm > 0); đúng phần "KTC chứa 0" |
| S3 10% | −0,2 đến −1,0 | +0,05 (J2) | **sai** |
| S3 2% | −0,2 đến −2,0 | −0,06 (J2) | **sai** |
| S2, Δ MdAPE | −0,3 đến −1,5 | −0,53 (J2) | **đúng** |
| S2, ΔR² | +0,003 đến +0,03 | +0,0026 (J2) | **sai** (thấp hơn cận dưới một chút) |
| J2 ≥ J1 ở S2, S3 2% (tự tin thấp) | J2 tốt bằng hoặc hơn | S2: −0,53 so với −0,21; S3 2%: −0,06 so với +0,02 | **đúng** (cả hai) |
| Kiểm chứng S2, S3 2% ở HCM, HN | −0,1 đến −2,0 | không chạy (theo luật) | không kiểm được |

Ước đoán ở các kịch bản thưa lệch về phía lạc quan: dự đoán có giảm, thực tế không giảm. Căn cứ "khoảng S2 − S1 của L3 = 2,5 điểm % là trần thô" không thành hiện thực ở S3.

## 5. Đọc theo luật điểm 456
- S2 và S3 2%: Đà Nẵng **không đạt** (với cả hai biến thể) → không nói chung được và không chạy kiểm chứng. Theo luật, phải báo **kết quả âm**: "giá lân cận qua ranh hành chính" chưa cho thấy giá trị kiểm định được khi thưa, trên nền L3 Đà Nẵng.
- S1: chỉ mô tả, ≈ 0.

## 6. Tệp
- Bảng: [j1_bang.csv](../../results/geo/j1_bang.csv), [j1_hieu.csv](../../results/geo/j1_hieu.csv), [j1_chon.json](../../results/geo/j1_chon.json), [j1_mo_ta.csv](../../results/geo/j1_mo_ta.csv), [j1_kiem_tuong_duong.json](../../results/geo/j1_kiem_tuong_duong.json). Không có `j2_bang.csv`, `j2_hieu.csv`, vì phần 2 không chạy.
- Tóm tắt tự sinh: [j9_tom_tat.md](../../results/geo/j9_tom_tat.md). Nhật ký mô hình: [j_log.txt](../../results/geo/j_log.txt). Runner: [j_chay_log.txt](../../results/geo/j_chay_log.txt), [j_trang_thai.json](../../results/geo/j_trang_thai.json) (`tong` = `xong`, không bước lỗi).
- OOF: [j_oof/](../../results/geo/j_oof/). Chạy thử: [j_thu/](../../results/geo/j_thu/).
- Code: [j_lib.py](../../src/geo/j_lib.py), [j1_da_nang.py](../../src/geo/j1_da_nang.py), [j2_kiem_chung.py](../../src/geo/j2_kiem_chung.py) (đã chạy thử được, chưa chạy thật), [j9_tong_hop.py](../../src/geo/j9_tong_hop.py), [j0_chay.py](../../src/geo/j0_chay.py).
- Chưa làm (để điều phối ghi): `decision_log.md`, `results/CHI_MUC_PHEP_THU.md`, `results_summary.md`. Không commit.

# Kết quả geo_kp: khối phố (đa giác do mạng đường khép lại), bộ thứ hai

> Thực hiện ngày 09/12/2026 theo giao việc [20261209_geo_kp.md](20261209_geo_kp.md), khai báo và luật đọc `decision_log.md` điểm 513.
> **Phân tích sau, chỉ phần phát triển 38.480 tin** (`r_lib.nap_dev`, loại id tập kiểm tra cuối `geo_q`). Không đổi mô hình cuối, không ghi sổ chung, không commit. Nhật ký: [NHAT_KY_geo_kp.md](../geo/NHAT_KY_geo_kp.md).

## Tóm tắt
- **Điểm dừng 1 đạt:** `E++` seed 42 đạt MdAPE **25,643%** (lệch **0,0000** so với `t2_oof/nen_s42`).
- **Hiệu quả trên mô hình định giá (theo luật điểm 513): KHÔNG ĐẠT.**
  - Số chính (`E++ + khối phố − E++`, fold seed 42): ΔMdAPE = **+0,022 [−0,259; +0,315]** điểm %, ΔR² = **+0,0007 [+0,0000; +0,0013]**.
  - Seed 43 nhắc lại: ΔMdAPE = **−0,232 [−0,482; +0,036]** điểm %, ΔR² = **−0,0001 [−0,0013; +0,0010]**.
  - Thêm sau nhóm A mạng hẻm (`E++ + nhóm A + khối phố − (E++ + nhóm A)`): seed 42 **−0,089 [−0,339; +0,147]**, seed 43 **−0,143 [−0,370; +0,130]** (đều chứa 0).
  - Độ nhạy có `service` (seed 42): **−0,065 [−0,320; +0,214]** (chứa 0).
- **Mô tả trong cùng đơn vị (hồi quy FE đơn vị):** độ sâu trong khối phố phân biệt giá/m² rất rõ — so với tin trên mép khối (≤ 15 m), tin **nông** rẻ hơn **4,1% [−6,4; −1,9]**, tin **sâu** rẻ hơn **13,4% [−15,2; −11,4]**, tin **ngoài khối** rẻ hơn **17,2% [−19,6; −14,5]** (p phép giả đều = 0,000). Tuy nhiên `E++` đã có tọa độ, khoảng cách đường lớn, vi mô hẻm và mật độ giao lộ/ngõ cụt nên thêm 8 cột khối phố không giảm thêm sai số.

## 1. Lệnh và file
- `src/geo/kp1_dac_trung.py` (~176 s) → `data/interim/geo_kp/kp_{chinh,service}.parquet`, [kp_khoi_vung.csv](../../results/geo/kp_khoi_vung.csv), [fig_geo_kp_ban_do.png](../../figures/fig_geo_kp_ban_do.png).
- `src/geo/kp2_mo_hinh.py` (136 s) → [kp_bang.csv](../../results/geo/kp_bang.csv), OOF ở `data/interim/geo_kp/oof/`.
- `src/geo/kp3_do_sau.py` (28 s) → [kp_do_sau.csv](../../results/geo/kp_do_sau.csv), [fig_geo_kp_do_sau.png](../../figures/fig_geo_kp_do_sau.png).

## 2. Dựng khối phố theo vùng ([kp_khoi_vung.csv](../../results/geo/kp_khoi_vung.csv))
- **Bản chính** (đường ≥ `residential`, gồm `living_street`, `unclassified` và `_link`; bỏ `service`, `footway`, `path`, `track`, `steps`, `cycleway`, `construction`, `proposed`): khép được **384.889** khối giữ lại ≤ 1 km² (bỏ **9.126** khối > 1 km²) trên 18 vùng; **26.728 / 38.480 tin (69,5%)** nằm trong khối. Ở đô thị lớn tỉ lệ phủ cao (Hà Nội 91,4%, TP. HCM cũ 80,6%, BR-VT 75,2%, Bình Dương 71,0%), các tỉnh thưa hơn thấp hơn (Đăk Nông 20,0%, Bình Phước 22,0%).
- **Bản độ nhạy (thêm `service`):** giữ **516.215** khối ≤ 1 km² (bỏ **9.139** khối > 1 km²); **28.347 / 38.480 tin (73,7%)** nằm trong khối (Hải Phòng tăng từ 57,0% lên 87,4%, TP. HCM từ 80,6% lên 85,8%).

![Bản đồ khối phố mẫu](../../figures/fig_geo_kp_ban_do.png)

## 3. So sánh mô hình ([kp_bang.csv](../../results/geo/kp_bang.csv))
Khung `E++` (66 cột, LightGBM `PARAMS_V4`, `n_jobs=3`, GroupKFold 5 theo đơn vị, bootstrap 1.000 lần theo đơn vị).

| Phép so | Seed | MdAPE nền | MdAPE mới | ΔMdAPE [KTC 95%] | ΔR² [KTC 95%] | Luật 513 |
|---|---|---|---|---|---|---|
| **E++ + khối phố − E++ (chính)** | **42** | **25,643%** | **25,665%** | **+0,022 [−0,259; +0,315]** | **+0,0007 [+0,0000; +0,0013]** | **Không đạt** |
| E++ + khối phố − E++ (nhắc lại) | 43 | 25,483% | 25,251% | −0,232 [−0,482; +0,036] | −0,0001 [−0,0013; +0,0010] | Không đạt |
| E++ + nhóm A + khối phố − (E++ + nhóm A) | 42 | 25,356% | 25,267% | −0,089 [−0,339; +0,147] | +0,0002 [−0,0004; +0,0008] | Không đạt |
| E++ + nhóm A + khối phố − (E++ + nhóm A) | 43 | 25,159% | 25,016% | −0,143 [−0,370; +0,130] | +0,0009 [+0,0001; +0,0019] | Không đạt |
| E++ + khối phố (có `service`) − E++ | 42 | 25,643% | 25,578% | −0,065 [−0,320; +0,214] | +0,0000 [−0,0007; +0,0007] | Không đạt |
| E++ + nhóm A − E++ (tham khảo) | 42 | 25,643% | 25,356% | −0,287 [−0,569; −0,019] | +0,0011 [+0,0003; +0,0017] | Đạt (s42) |
| E++ + nhóm A − E++ (tham khảo) | 43 | 25,483% | 25,159% | −0,324 [−0,582; −0,048] | +0,0002 [−0,0011; +0,0013] | Không đạt |

## 4. Giá/m² theo độ sâu trong khối phố, cùng đơn vị ([kp_do_sau.csv](../../results/geo/kp_do_sau.csv))
Hồi quy `ln(giá/m²)` với hiệu ứng cố định đơn vị, kiểm soát họ B + `gan_hem` + quãng đi ra đường không phải hẻm (`A1`) + hướng tự khai (34.597 tin, 4.437 đơn vị có ≥ 2 tin; 3.123 đơn vị thay đổi bên trong). Trong 26.728 tin nằm trong khối, 11.066 tin trên mép (≤ 15 m), 15.662 tin bên trong (trung vị độ sâu tương đối = 0,1382).

| So sánh (cùng đơn vị) | Gộp (34.597 tin) | TP. HCM cũ (9.405 tin) | Ngoài TP. HCM cũ (25.192 tin) | p phép giả (Gộp) |
|---|---|---|---|---|
| Nông vs. Trên mép (≤ 15 m) | **−4,09% [−6,41; −1,91]** | −0,08% [−3,55; +3,42] | **−5,51% [−7,99; −2,62]** | 0,000 |
| Sâu vs. Trên mép (≤ 15 m) | **−13,36% [−15,16; −11,44]** | **−11,07% [−14,24; −7,36]** | **−13,68% [−15,92; −11,30]** | 0,000 |
| Sâu vs. Nông (trong khối) | **−9,66% [−11,74; −7,35]** | **−11,01% [−14,49; −6,84]** | **−8,65% [−11,51; −6,10]** | 0,000 |
| Ngoài khối vs. Trên mép (tham khảo) | −17,18% [−19,55; −14,54] | −15,95% [−22,19; −8,90] | −17,36% [−20,25; −14,52] | 0,000 |

![Giá/m² theo độ sâu trong khối phố](../../figures/fig_geo_kp_do_sau.png)

## 5. So với ước đoán (điểm 513) & Nhận xét
- **So với ước đoán:** Ước đoán ΔMdAPE [−0,1; −0,5]; thực tế +0,022 (seed 42) và −0,232 (seed 43), đều có KTC chứa 0 → **trượt về phía không cải thiện**.
- **Nhận xét 1 (khác biệt giữa mô tả và mô hình):** Trong cùng đơn vị, độ sâu trong khối phố phản ánh rõ bậc thang giá (vào sâu rẻ hơn ~13% ngay cả khi đã kiểm soát `gan_hem` và `A1`). Nhưng trên mô hình cây `E++`, các cột sẵn có (`kc_duong_lon_m`, `kc_khong_hem_m`, `C4__mat_do_giao_lo_300m`, `C5__mat_do_ngo_cut_300m` và tọa độ) đã nắm gần như hết tín hiệu này.
- **Nhận xét 2 (hình học khối phố vs. đa giác công trình `geo_t`):** Khối phố đại diện cho quy mô ô đất đường bao (hàng chục nghìn m²), không cho biết kết cấu mái/mật độ xây dựng vi mô 30–120 m như nhóm D Open Buildings (−0,55 điểm % khi chia ô 2 km), đồng thời có ~30% tin ở vùng ven hoặc nơi mạng đường chưa khép kín bị rơi ra ngoài khối.

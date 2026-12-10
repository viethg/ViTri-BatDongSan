# Kết quả geo_v: ảnh vệ tinh 0,6 m ở phường chưa có tin rao (07/12/2026, tab code)

Giao việc `docs/giao_viec/20261207_geo_v.md`; khai báo trước `decision_log.md` điểm 484. Phân tích sau, chỉ phần xác thực chéo (không đọc tập kiểm tra cuối).

**Phép so:** L3a (L3 + 32 cột PCA DINOv3 ảnh 0,6 m, `a06_pc00_tb` … `a06_pc31_tb`, đúng 32 cột của phép E1 tuần 3) so với L3. Nhà đất Đà Nẵng, kịch bản S2: **43.187 tin, 47 phường, 2.973 nhóm đơn vị**; L3 có 81 cột, L3a 113 cột (77 + 32 cột ảnh + 4 cột mức giá khu vực tính trong fold). 32 cột ảnh thiếu 0% tin, 0% nhóm đơn vị. Bootstrap 1.000 lần theo phường, so theo cặp. Nền là OOF có sẵn, khớp từng dòng ở cả 3 cách chia; L3 chạy lại trong cùng script lệch 0 so với OOF nền (đường code tái lập đúng).

| Cách chia phường | MdAPE L3 | MdAPE L3a | Δ MdAPE (điểm %) [KTC 95%] | Δ PPE10 (điểm %) [KTC 95%] | ΔR² [KTC 95%] | Δ tiền, triệu/căn [KTC 95%] |
|---|---|---|---|---|---|---|
| gốc (seed 42) | 15,89% | 15,66% | **−0,23 [−0,76; +0,44]** | +0,38 [−0,86; +1,47] | −0,0051 [−0,0238; +0,0055] | −24 [−69; +55] |
| seed 43 | 17,36% | 17,22% | −0,14 [−0,67; +0,58] | −0,21 [−1,15; +0,77] | −0,0078 [−0,0360; +0,0073] | +3 [−40; +51] |
| seed 44 | 16,09% | 16,12% | +0,03 [−0,32; +0,51] | −0,12 [−1,05; +0,71] | −0,0040 [−0,0152; +0,0027] | +20 [−19; +62] |

Δ tiền = hiệu hai trung vị sai số tuyệt đối của giá cả căn (căn trung vị 9,64 tỷ). Quy đổi gần đúng Δ MdAPE × 9,64 tỷ ở cách chia gốc: −22 [−73; +42] triệu/căn.

**Nhãn theo luật "to"** (`src/geo/n4_luat.py`, không có điều kiện Holm vì ô này không thuộc họ Holm nào): **"không khác 0 hoặc không lặp lại"**. Lý do: KTC ở cách chia gốc chứa 0; KTC ở seed 43 và seed 44 cũng chứa 0; seed 44 còn đổi dấu. Nhãn không đổi nếu đọc luật theo cách lỏng hơn (seed 43, 44 chỉ cần cùng dấu). Tiêu đề trang 5 không phải đổi theo điều kiện ở điểm 484.

**So với ước đoán điểm 484:** ước đoán Δ MdAPE trong −0,6 … +0,4, ước điểm −0,1, KTC chứa 0 → đo được −0,23, **trong khoảng**, KTC chứa 0 (đúng). Lệch: nửa bề rộng KTC đo được 0,60 điểm %, hẹp hơn mức "cỡ ±1 điểm" đã ước.

**Ghi thêm (không thuộc luật):** ΔR² âm ở cả 3 cách chia (−0,004 đến −0,008), KTC đều chứa 0; không có dấu hiệu ảnh 0,6 m giúp ở thước đo nào.

**File:** `src/geo/v_anh06_s2.py`; `results/geo/v_bang.csv` (3 dòng, dòng đầu là cách chia gốc; cột `nhan_luat`, `dMdAPE` cho `ve_hinh_v9.py`); `results/geo/v_oof/` (6 OOF: `v_L3a__*`, `v_L3_kiem__*`); `results/geo/log_v.txt`. Thời gian chạy 767 giây. Lần chạy thử mẫu nhỏ để lại `results/geo/v_thu/` (không dùng cho kết quả, không xóa).

**Chưa làm (ngoài phạm vi, để điều phối):** thêm dòng vào `results/CHI_MUC_PHEP_THU.md`, `results_summary.md`; cập nhật `n_bang_slide.csv`; chạy lại `ve_hinh_v9.py`. Không sửa slide, không ghi `decision_log.md`, không commit.

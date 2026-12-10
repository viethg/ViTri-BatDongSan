# Spec: đường cong độ thưa dữ liệu giá (nhà đất Đà Nẵng), bản 2 (25/11/2026), ĐÃ DUYỆT (decision_log điểm 339), CHƯA CHẠY

- Bản nháp 1 (commit 6379b9c): bốn mức 100/50/25/10%.
- **Bản 2:** người dùng duyệt kèm sửa:
  - thêm hai mức 5% và 2%, cùng cách rút lồng nhau;
  - phép (iii) và cấu hình nhỏ ở mục 2.6 tính ở mức thưa nhất (2%) thay cho 10%;
  - cập nhật số phép thử.
- **Chạy khi nào:** sau khi script chấm đã chạy thử và commit. Trước hay sau lần mở đều được, miễn không tranh máy.

**Nguồn:** việc đã hứa ở báo cáo tuần 3, mục 5 ("OSM và ảnh khi dữ liệu giá thưa dần, nơi mục 2.3 cho thấy chúng có ích nhất").

**Loại việc:**
- Phép phân tích, chỉ để mô tả. Không đổi mô hình cuối (v7). Không thêm bậc nào vào danh sách chấm tập khóa.
- Chỉ dùng phần CV (43.187 tin). Không dùng tập khóa: không đọc giá, đặc trưng hay tin của tập khóa.

**Không phải mở lại thế hệ 2.** Hướng A của thế hệ 2 (`docs/w2/design_gen2.md` mục 3.1) cũng là một đường cong, nhưng spec này không dùng gì của nó:
- không có tỉ giá quy đổi;
- không có đường ảnh thứ hai (DINOv3, SSL4EO);
- không dùng lưới 11 mức;
- không có cổng A2.

Spec chỉ lặp lại đúng các bậc của 2a (tuần 4), với cột và tham số đã có, ở bốn mức dữ liệu giá.

**Ràng buộc:**
- Không tải, không cài.
- Bộ ảnh 0,6 m chỉ dùng cục bộ. Spec này chỉ dùng 55 cột ảnh đã gộp (`SAT_P1`), không dùng ô ảnh.
- Không chạm tập khóa. Không ghi tên công ty hay dự án nội bộ. Không push.
- **Không chạy khi máy đang nhúng tập khóa TP. HCM.**

## 1. Câu hỏi

Khi có ít tin có giá để học, và mức giá khu vực vì thế được tính từ ít tin hơn:
1. Đóng góp của tọa độ, OSM và ảnh vào mô hình chỉ có đặc trưng nội tại đổi thế nào?
2. Phần mà vị trí ngoài giá (tọa độ, OSM, ảnh, cờ vị trí) thêm vào mức giá khu vực có lớn lên không?

Ở mật độ đầy đủ (2a), câu 2 chỉ thêm K5 − K1 = 0,8345 − 0,7886 = **+0,046** R². Đó mới là một điểm trên đường cong.

## 2. Thiết kế

### 2.1 Kịch bản và phần kiểm tra
- Chỉ kịch bản chính `fold_don_vi_s42` (đơn vị chưa thấy, 5 fold).
- **Phần kiểm tra giữ nguyên ở mọi mức:** mỗi fold vẫn chấm đủ mọi tin của fold đó. Nhờ vậy R² ở các mức so được với nhau, và mọi hiệu số đều tính theo cặp trên cùng tin kiểm tra.
- Chỉ phần học bị cắt bớt.

### 2.2 Rút dữ liệu giá (lồng nhau, theo nhóm)
- **Đơn vị rút:** nhóm đơn vị (`nhom_don_vi` của `results/w2/groups_p1.parquet`), là đơn vị gom fold. Các bản đăng trùng nhau vì vậy luôn ở cùng một bên.
- **Cách rút:**
  1. Xáo một lần toàn bộ nhóm đơn vị của phần CV, `np.random.default_rng(42).permutation`.
  2. Mức p giữ ⌈p·K⌉ nhóm đứng đầu danh sách, với K là số nhóm.
  3. Vì vậy tập 2% nằm trong tập 5%, tập 5% nằm trong tập 10%, và cứ thế tới 100%.
- **Sáu mức:** p ∈ {100%, 50%, 25%, 10%, 5%, 2%}.
- **Trong mỗi fold:** tập học = các tin học của fold thuộc nhóm được giữ. Mọi thứ học từ giá chỉ dùng tập học đã cắt:
  - mô hình LightGBM;
  - mức giá khu vực (`location_features_p1`: quận, phường, đơn vị).
- **Đặc trưng không học từ giá giữ nguyên cho mọi tin:** tọa độ, OSM, ảnh, cờ, cột bảng. Đây là tình huống thật khi thiếu dữ liệu giá: bản đồ và ảnh vẫn có ở mọi nơi.
- **In ra ở mỗi mức:** số nhóm, số tin học từng fold, số phường còn ít nhất một tin học, số tin kiểm tra mà phường của chúng không còn tin học nào.

### 2.3 Các bậc (đúng 2a; `PARAMS_V4`)

| Mã | Cột | Mức giá khu vực |
|---|---|---|
| L0 | V2 − {co_gan_bien, co_khu_do_thi} (22 cột) | không |
| K1 | L0 | có |
| K2 | L0 + XY | không |
| K3 | L0 + OSM_P1 (53) | không |
| K4 | L0 + SAT_P1 (55) | không |
| K5 | V5 (= v5: L0 + mọi dạng vị trí + hai cờ) | có |

- **K6 (hai cờ vị trí đọc từ mô tả) không chạy.** Cờ không học từ giá và không phải câu hỏi của spec này.
- **Mức 100%:**
  - Không học lại để lấy số. Dùng dự đoán ngoài fold đã lưu: `results/w2/oof_p1/w4_2a_{L0,K1..K4}__fold_don_vi_s42.parquet` và `v5__fold_don_vi_s42.parquet`.
  - **Phép kiểm:** chạy lại L0 và K1 qua chính đường code mới với p = 100%. Assert lệch 0 so với file đã lưu. Không khớp thì dừng và báo.

### 2.4 Phép so và số phép thử
Bootstrap theo cặp, 1.000 lần, rút theo nhóm đơn vị (`bootstrap_p1`, seed 42). Một bộ trọng số chung cho mọi mức và mọi bậc, nên hiệu giữa các mức cũng là hiệu theo cặp.

| Nhóm phép so | Phép | Số |
|---|---|---|
| (i) Đóng góp đứng riêng ở mỗi mức mới | ΔR²(Kk − L0), k ∈ {1, 2, 3, 4, 5}, ở 50%, 25%, 10%, 5%, 2% | 25 |
| (ii) Vị trí ngoài giá thêm vào mức giá khu vực | K5 − K1 ở cả sáu mức | 6 |
| (iii) Độ dốc của đường cong | [ΔX ở 2%] − [ΔX ở 100%], với X ∈ {K2 − L0, K3 − L0, K4 − L0, K5 − K1} | 4 |
| **Tổng** | | **35 phép phân tích** |

- Mức 100% của nhóm (i) là số 2a, đã đếm ở tuần 4, nên không đếm lại.
- **Số phép thử của dự án: 43 → 78** (cộng 3 của Hà Nội: 81).
- Báo kèm (không đếm): R² từng bậc ở từng mức; ΔMAE thang gốc; MdAPE.

### 2.5 Quy tắc đọc (ghi trước)
- **(i) và (ii), như 2a:**
  - KTC nằm hẳn trên 0 → "có đóng góp";
  - KTC chứa 0 → "không phân biệt được với 0";
  - KTC nằm hẳn dưới 0 → "làm kém".
- **(iii):**
  - KTC nằm hẳn trên 0 → "đóng góp của X lớn hơn khi dữ liệu giá thưa";
  - KTC nằm hẳn dưới 0 → "nhỏ hơn khi thưa";
  - KTC chứa 0 → "không phân biệt được".
- **Câu "OSM/ảnh có ích nhất khi dữ liệu giá thưa"** chỉ được viết khi cả hai điều sau đúng:
  - (iii) của K5 − K1 có KTC > 0;
  - (ii) có KTC > 0 ở ít nhất hai mức liền nhau.

  Nếu không, viết "trong dải 10–100% không thấy".
- **Không kết luận vượt dải đo.** Ở 2% còn khoảng 700 tin học mỗi fold (ước; script in số thật). Dưới mức đó không đo.
- **Mức nào có tập học quá nhỏ** để `PARAMS_V4` dựng đủ cây (ít hơn khoảng 300 tin học trong một fold): vẫn chạy và báo, kèm ghi chú.

### 2.6 Độ nhạy (mô tả, không đếm phép thử, không đổi cách đọc ở 2.5)
- **Seed rút:** lặp các mức 50%, 25%, 10%, 5%, 2% với hai cách xáo khác (seed 43 và 44). Chỉ báo điểm ước lượng của 35 phép, không tính KTC.
- **Cấu hình nhỏ ở 2%:** `num_leaves` 7, `min_child_samples` 50, các tham số khác như `PARAMS_V4`, cho đủ 6 bậc.
  - Lý do: tập học nhỏ có thể làm cây 31 lá học quá khớp. Khi đó mức tăng của một nguồn trộn với việc mô hình thiếu dữ liệu.
  - Nếu dấu của một phép ở 2% đổi giữa hai cấu hình, phép đó ghi "phụ thuộc cấu hình" và không dùng làm bằng chứng.

### 2.7 Ước đoán ghi trước (để đối chiếu, không phải quy tắc)
- K1 − L0 giảm rõ nhất khi thưa, vì tin kiểm tra chỉ còn mức giá phường/quận tính từ ít tin.
- K2–K4 − L0 giảm ít hơn.
- K5 − K1 tăng từ +0,046 lên khoảng +0,08–0,15 ở 10%, và lớn hơn nữa ở 2%.
- (iii) của K5 − K1 (2% so với 100%) có khả năng cao là KTC > 0.
- Ở 2%, ước đoán kém chắc hơn: mô hình có thể không học nổi quan hệ OSM/ảnh với giá, nên K3, K4 − L0 có thể giảm.

## 3. Chi phí máy (ước)
- Mỗi lượt ở mức 100%, theo log 2a: 4–11 giây. Ở mức thấp hơn thì nhanh hơn.

| Phần | Số lượt LightGBM (× 5 fold) |
|---|---|
| Kiểm khớp ở 100% (L0, K1) | 2 |
| Chính: 6 bậc × 5 mức | 30 |
| Seed rút 43, 44 | 60 |
| Cấu hình nhỏ ở 2% | 6 |
| **Tổng** | **98** |

- **Ước tổng: 20–40 phút máy,** gồm nạp OSM/ảnh và bootstrap 1.000 lần cho 35 phép.
- **Chạy khi nào:** sau khi script chấm đã chạy thử và commit. Trước hay sau lần mở đều được, miễn không tranh máy (không chạy cùng lúc với lần chấm hay với việc Hà Nội).

## 4. Đầu ra
- **Script:** `src/w6/duong_cong_thua.py`.
- **Kết quả:**
  - `results/w6/thua/duong_cong_thua.csv`: mọi R² và phép so;
  - `results/w6/thua/do_nhay.csv`;
  - `results/w6/thua/log_duong_cong_thua.txt`.
- **Dự đoán ngoài fold:** chỉ seed rút 42, ở `results/w6/thua/oof/`, kèm file md5 đầu vào `.json` như `eval_lib.save_oof`. **Không ghi `registry.csv`**, vì các lượt này học trên tập học đã cắt, không phải bậc của thang.
- **Hình:** `figures/fig_w6_thua_duong_cong.png`.
  - Trục ngang: phần trăm nhóm đơn vị giữ lại (2–100%), thang log, có ghi kèm số tin học.
  - Trục dọc: ΔR² so với L0, nhãn tiếng Việt.
  - Một đường cho mỗi nguồn (mức giá khu vực, tọa độ, OSM, ảnh, cả năm dạng), cùng một đường K5 − K1.
  - Dải là KTC 95%.
- **Ghi lại:** decision_log (khai báo trước khi chạy), `results/CHI_MUC_PHEP_THU.md`, `results_summary.md`.

## 5. Giới hạn (ghi sẵn)
- **Rút theo nhóm đơn vị** mô phỏng việc thiếu hẳn dữ liệu ở một số đoạn đường. Nó không mô phỏng việc mỗi đoạn đều có ít tin. Hai kiểu thưa này có thể cho đường cong khác nhau; spec chỉ đo kiểu thứ nhất.
- **Tham số `PARAMS_V4` chỉnh ở mật độ đầy đủ.** Phần 2.6 chỉ kiểm thô điều này.
- **OSM và ảnh** là bản đã dùng ở 2a (`OSM_P1`, `SAT_P1`), không phải bản điều chế 7a (không giữ).

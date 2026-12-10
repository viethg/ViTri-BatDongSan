# Bối cảnh dự án (bàn giao giữa các phiên)

Cập nhật 11/11/2026. Nguồn: báo cáo tuần 1 v2, `docs/STATE.md`, `results_summary.md`.
Người dùng nắm chắc nội dung đến hết báo cáo tuần 1. Phần tuần 2 dưới đây do LLM làm; người dùng đang đọc lại để nắm.
**Mọi thay đổi phương pháp phải giải thích và hỏi trước khi làm.**

## 1. Đề tài

Dự đoán **log(giá/m²)** của tin đăng bán nhà/đất tại Đà Nẵng từ: đặc trưng nhà đất (cột gốc + bóc từ mô tả), vị trí, OpenStreetMap (OSM), ảnh vệ tinh. Kế thừa Law, Paige & Russell (2019) "Take a look around" (London: thuộc tính nhà + Street View + ảnh vệ tinh, hai bước theo phần dư; ảnh chỉ thêm vài điểm R²). Bỏ Street View, thêm OSM. Dự án 6 tuần, có mentor.

## 2. Dữ liệu và đơn vị vị trí

- Bộ `tinix/vietnam-real-estates` (Hugging Face), 06/2025–03/2026, **không có tọa độ**. Giá là giá rao, không phải giá giao dịch.
- 185.973 tin Đà Nẵng → 6 bước lọc → **50.537 tin** (`df_scope.parquet`; nhà 22.514, đất 28.023). Hao hụt lớn: khử trùng lặp −48.383, thiếu đường/phường −43.942, bỏ chung cư −30.729.
- Đơn vị vị trí = **đường × phường**: 3.962 đơn vị sau chuẩn hóa tên đường.
- Phân rã phương sai (sau khi trừ diện tích + loại hình, 7,8%): quận 38,3%, phường 21,1%, đường × phường 16,0%, còn lại 24,7%. Giá/m² chủ yếu do vị trí.
- Tên phường trong dữ liệu theo **NQ 1251 (47 phường, hiệu lực 01/01/2025)**, không phải tên cũ (báo cáo tuần 1 viết sai chỗ này).

## 3. Tuần 2 đã làm gì (tóm tắt)

| Việc | Kết quả chính |
|---|---|
| Ranh giới phường (gỡ vướng tuần 1) | Kontur 2023 (56 phường cũ, dựng từ OSM) gộp thành 47 theo bảng quy đổi. 50.537/50.537 tin gắn được phường. Chưa đối chiếu văn bản NQ 1251; GADM chưa thử |
| Gắn vị trí | Bỏ khớp fuzzy. **85,2% tin ở mức đường × phường**, 14,8% chỉ ở mức phường. 2.463 đơn vị có hình học, 6.349 điểm cách 250 m |
| Tọa độ đơn vị (khái niệm mới) | Trung bình các điểm dọc đoạn đường OSM đã khớp; tin mức phường lấy tâm phường. Tức tọa độ cũng là thông tin từ OSM |
| Bóc đặc trưng từ mô tả | **Regex thay LLM** (miễn phí; độ phủ gần bằng LLM). Độ rộng đường nhà 18,5% → 56,9%, số tầng 32% → 86%. Chưa có nhãn người |
| Khung đánh giá | 4 kịch bản fold cố định (`results/w2/folds.parquet`); mức giá khu vực tính lại trong từng fold; KTC 95% bootstrap theo đơn vị |
| Mô hình | LightGBM 400 cây, 1 seed, chưa tinh chỉnh. Xem mục 4 |
| OSM | 52 đặc trưng (khoảng cách, tiện ích, công trình, sử dụng đất, đường). Lớp công trình OSM thiếu nhiều |
| Ảnh vệ tinh | Không dùng Esri (điều khoản cấm). Dùng **Sentinel-2 10 m** + độ cao; 2 encoder (ImageNet, SSL4EO) × 2 cửa sổ. **Kết quả âm** |
| Kiểm tra dữ liệu | Chỉ gắn cờ, không xóa: diện tích sàn 136 tin (0,6%; shophouse 7,6%), tin thuê nghi, giá lệch, nhiều lô, tin dự án |
| Sửa lỗi | Ngày đăng (196 tin); mất dấu phẩy ở cột gốc + lỗi regex "m2" (ngày 10/11, đổi 20 tin mặt tiền, 1 tin độ rộng đường) |
| Đo thêm | TP.HCM 298.703 tin, Hà Nội 262.410 sau cùng 6 bước lọc (chỉ đo, không đổi phạm vi) |

## 4. Kết quả chính (kịch bản đường chưa thấy, trước khi sửa mặt tiền, cần chạy lại)

| Mô hình | R² [KTC 95%] | Sai số % trung vị |
|---|---|---|
| M0 diện tích + loại hình | 0,072 | 40,4 |
| M5 cột gốc + mức giá khu vực + tháng | 0,719 | 19,8 |
| **M6 mốc = M5 + regex** | **0,797** [0,778; 0,813] | 16,2 |
| Mốc + tọa độ | 0,830 [0,814; 0,843] | 14,0 |
| Bảng + tọa độ, **không** mức giá khu vực | 0,831 | 13,8 |
| M7 mốc + OSM | **0,842** [0,827; 0,855] | 13,1 |
| Mốc + OSM + Sentinel-2 | 0,841 | 13,2 |
| M8 hai bước theo phần dư (như paper) | 0,821 | 14,7 |

Đọc kết quả:
- Regex đóng góp lớn: +0,078 R².
- Phần lớn mức tăng của OSM là do **biết vị trí**. OSM thêm ngoài tọa độ: **+0,012**, ổn định qua 5 lần chia fold và khi mô hình lớn hơn.
- Sentinel-2 thêm ≈ 0 khi đã có OSM hoặc tọa độ (mọi KTC chứa 0). Chỉ kết luận cho ảnh 10 m, không cho ảnh độ phân giải cao như paper.
- Hai bước theo phần dư kém hơn đưa thẳng vào mô hình, nhất là ở phường chưa thấy (0,437 so với 0,778).
- Khi đã có tọa độ, mức giá khu vực gần như thừa (0,831 so với 0,830); ở phường chưa thấy nó còn gây hại.
- Đóng góp nhóm đặc trưng bảng (bỏ đi thì mất): cờ từ mô tả 0,031; độ rộng đường 0,027; tháng 0,018; số tầng 0,014; mặt tiền 0,007; phòng ngủ/tắm, hướng nhà ≈ 0.
- Shophouse là phân khúc yếu nhất (R² ≈ 0,31).
- Sau khi sửa mặt tiền mới chạy lại M6: 0,7971 → 0,7976.
- Đường chưa thấy = cách chia kiểm tra theo nhóm tên đường | phường: mọi tin của một đơn vị nằm chung một fold, nên khi đoán, mô hình chưa thấy giá căn nào trên đoạn đường đó. Đo khả năng đoán ở nơi chưa có lịch sử giá.

## 5. Đang làm: bản end-to-end theo yêu cầu mentor

Gom các script rải rác thành `run_version.py <v>`, chạy lại trên dữ liệu đã sửa. Mỗi phiên bản thêm đúng một thứ:

v0 mốc sàn (≈M0) → v1 baseline: cột gốc + mức giá khu vực + tháng (≈M5) → v2 + regex (≈M6) → v3 + tọa độ → v4 + OSM → v5 + Sentinel-2 → v6 tinh chỉnh (tùy chọn). Kèm so sánh phụ: hai bước so với trực tiếp, hồi quy tuyến tính kiểu hedonic, độ nhạy dữ liệu.

Mỗi lần chạy lưu cấu hình, danh sách đặc trưng, seed, mã băm dữ liệu, số đo vào bảng cộng dồn; mỗi phiên bản có phân tích lỗi (phần dư theo quận/loại/mức giá, 20 tin sai nặng nhất, riêng shophouse); báo cả kết quả âm.

## 6. Quyết định đang chờ (người dùng/mentor)

1. Kịch bản đánh giá chính: đề xuất **đường chưa thấy**.
2. Tách tập khóa ~15% đơn vị (theo đơn vị, seed 42), chỉ chạy một lần ở cuối: đề xuất **có**. Ghi vào giới hạn rằng các quyết định trước đó đã nhìn toàn bộ dữ liệu.
3. Luật giữ/bỏ: ΔR² so theo cặp (cùng fold, cùng seed) có KTC 95% nằm hẳn trên 0 ở kịch bản chính. Chưa có quy định khi so nhiều thành phần cùng lúc, chưa có ngưỡng ΔR² tối thiểu về thực tế.
4. Mốc so sánh cho OSM/ảnh có gồm tọa độ không (đề xuất: có).
5. OSM đưa thẳng vào mô hình hay hai bước như paper (đề xuất: trực tiếp, vẫn báo cả hai).
6. Diện tích sàn: chỉ gắn cờ (độ nhạy cho thấy ảnh hưởng ≈ +0,002, KTC chạm 0); cờ chưa vào mô hình.

## 7. Chỗ báo cáo tuần 1 v2 lệch với code hiện tại

- "Tên phường cũ" → thực ra hệ NQ 1251. "Đang bị chặn ở ranh giới phường" → đã gỡ. 89,93% khớp đường → thay bằng 85,2% (cách đo chặt hơn). 3.967 đơn vị → 3.962. 426 tin LLM → 428.
- Mặt tiền: báo cáo ghi log(mặt tiền/√diện tích), code dùng tỉ lệ **không log**.
- Độ rộng đường: báo cáo ghi chia nhóm + nhóm "thiếu", code dùng ln liên tục, để trống khi thiếu; cột cờ thiếu có trong bảng nhưng không nằm trong mô hình.
- Phòng ngủ/tắm: báo cáo ghi giữ tối đa một, code giữ cả hai. Lô góc, nhà cấp 4, hướng nhà, sổ: code đã dùng.
- "Giữ tin diện tích sàn kèm cờ": báo cáo viết như đã quyết, thực tế còn chờ.

## 8. Rủi ro và nợ kỹ thuật

- **Chưa có nhãn người** (mẫu 150 tin ở `data/labels/label_sample.csv` chờ gán; nên gán mù 50 tin đầu).
- Rò rỉ có thể có: lọc p1–p99 giá/m² trên toàn bộ dữ liệu; tin đăng lại gần giống nhau ở hai fold (nhất là kịch bản ngẫu nhiên, nên R² 0,89 của kịch bản này không phải số chính).
- Tọa độ thô: đường dài chỉ có một tâm; 14,8% tin chỉ có tâm phường.
- Một seed, chưa tinh chỉnh: hiệu < 0,005 không nên diễn giải. Phường chưa thấy chỉ 47 cụm, KTC rất rộng. Tin tương lai chỉ một lần chia.
- **Không có git**; `eval_lib.record()` ghi đè dòng cũ trong `results.csv`. `step_c_d.py` lỗi thời nhưng chạy sẽ ghi đè file. Chạy lại `step_folds.py` sẽ tạo fold mới, làm số cũ không so được. Danh sách đặc trưng chép lặp ở 5 script.
- Python dự án: `C:\Users\ADMIN\miniconda3\python.exe` (Python 3.11 hệ thống thiếu pyarrow).
- `results_summary.md`: mục R1–R5 là số trước khi sửa ngày (số mới ở mục H); mục C, D là của script lỗi thời.

## 9. Kế hoạch còn treo từ tuần 1

Gán nhãn tay; chỉnh regex/pháp lý; LLM chỉ xét lại nếu nhãn người cho thấy regex kém (tốn tiền, phải hỏi trước); cứu 43.942 tin thiếu đường/phường (chưa đo); báo cáo riêng shophouse.
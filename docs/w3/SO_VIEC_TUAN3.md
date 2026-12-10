# Sổ việc tuần 3

**Vị trí trong kho:** `docs/w3/SO_VIEC_TUAN3.md`.

**Vai trò của file:** đây là nơi duy nhất ghi tuần 3 đang làm gì.
- LLM (kiến trúc sư) cập nhật file sau mỗi lượt.
- Người dùng chỉ cần đọc bảng tổng ở mục 2 là biết tiến độ.

**Ranh giới với phần đóng băng (`dong_bang_gen2_20261116`):**
- Không chạy tiếp các nhánh A, B, C.
- Không sửa file `src/w2/g2_*`.
- Chỉ được trích kết quả đã có, kèm đường dẫn.

**Thư mục của tuần 3:**
- Script mới đặt trong `W3/`; nhật ký và bảng số đặt trong `results/w3/`.
- Dự đoán ngoài fold (OOF) ghi qua `p1_model_lib.Data.save_run` như cũ, vào `results/w2/oof_p1/`, kèm một dòng `registry.csv`; tên bậc có tiền tố `w3_` (decision_log điểm 85). Không sửa thư viện W2.
- Dùng lại thư viện của tuần 2 bằng `import`, không chép code: `src/lib/features.py`, `src/lib/eval_lib.py`, `src/lib/p1_lib.py`, `src/lib/p1_model_lib.py`.
- Dữ liệu và fold vẫn đọc từ chỗ cũ: `data/processed/df_scope_p1.parquet`, `results/w2/folds_p1.parquet`. Không chép, không tạo lại.
- Sổ kết quả vẫn là một file duy nhất, `results/w2/registry.csv`, chỉ ghi thêm (PROTOCOL 4.3).
- Không di chuyển hay đổi tên file nào của W2.

---

## 1. Prompt dùng nhanh (người dùng dán vào LLM)

Thay phần trong ngoặc vuông. Ý thô cũng được: kiến trúc sư có trách nhiệm hỏi lại chỗ nào chưa rõ.

**P0. Khởi động tuần 3** (dùng một lần, kèm file này)
```
Bạn là kiến trúc sư của dự án. Đọc quy ước dự án, PROTOCOL.md (nhất là mục 7), decision_log.md (từ mục 14/11 đến hết) và file docs/w3/SO_VIEC_TUAN3.md tôi gửi kèm. docs/w2/gen2/README_gen2.md chỉ đọc để tra cứu: phần đó đang đóng băng, không chạy tiếp.
1. Chép SO_VIEC_TUAN3.md vào W3/, commit.
2. Làm T0 (kiểm mốc). Dừng và báo kết quả, kể cả khi mọi thứ khớp.
Chưa làm việc nào khác.
```

**P1. Thêm việc mới** (mỗi khi nhớ ra một góp ý)
```
Thêm việc mới vào docs/w3/SO_VIEC_TUAN3.md: [mô tả thô]. Nguồn: [mentor buổi 12/11 / tôi / phát sinh].
Viết thành một mục theo khuôn ở mục 3 của sổ, rồi thêm một dòng vào bảng tổng.
Nếu việc cần chạy mô hình: đề xuất thiết kế và nội dung khai báo trước cho decision_log.md (mốc so sánh, ngưỡng, cách đọc), nhưng CHƯA ghi vào decision_log, CHƯA commit khai báo, CHƯA chạy. Dừng để tôi duyệt.
Nếu việc trùng với việc đã có, mâu thuẫn với PROTOCOL hoặc với quyết định đóng băng, nói rõ trước.
```

**P2. Làm một việc đã duyệt**
```
Tôi duyệt khai báo của [Tn] [kèm sửa đổi nếu có]. Ghi khai báo vào decision_log.md và commit TRƯỚC khi chạy.
Sau đó giao code theo đặc tả, dừng ở các điểm dừng. Xong thì:
- cập nhật mục Tn: trạng thái, kết quả chép từ file kèm đường dẫn;
- cập nhật bảng tổng;
- ghi số vào results_summary.md.
Báo cho tôi theo luật đã khai, không diễn giải thêm.
```

**P3. Hỏi tiến độ**
```
Đọc docs/w3/SO_VIEC_TUAN3.md và trả lời ngắn: việc nào xong, việc nào đang chờ tôi duyệt và chờ gì, việc kế tiếp nên là gì. Không chạy gì.
```

---

## 2. Bảng tổng

| # | Việc | Nguồn | Loại | Ưu tiên | Trạng thái |
|---|---|---|---|---|---|
| T0 | Kiểm mốc v6 | Quy trình | Kiểm | Trước tiên | **Xong** (17/11): v6 s42 tái lập đúng, OOF lệch 0 |
| T1 | Tách đóng góp của ảnh: vector ResNet, chỉ số phổ, địa hình | Mentor | Phép mô tả (điểm 90) | Trước mắt | **Xong** (17/11): M1–M3, M5 không khác 0 / chưa xác định; M6 +0,0359; hiệu M4 − (v5 − v4) > 0 |
| T2 | DINOv3 so với ResNet50 làm bộ mã hóa ảnh | Mentor | Phép mô tả (2) + 1 có điều kiện | Trước mắt | **Xong** (17/11): D1 −0,0022 [−0,0060; +0,0004], D2 −0,0013 [−0,0035; +0,0008], không phân biệt được |
| T3 | XGBoost so với LightGBM | Người dùng | So theo cặp | Trước mắt | **Xong** (17/11): XGBoost − v6 = −0,0014 [−0,0028; −0,0002], kém v6 |
| T4 | Ranh giới phường và định vị đơn vị: giải thích, mức ảnh hưởng, chấm tay một mẫu đơn vị | Mentor | Giải thích + đếm mô tả + chấm tay | Trước mắt | **Xong** (17/11): đoạn đường gán đúng tên, đúng phường ở 99,0% [96,9; 100,0] số tin đã định vị (85,7% tin phần CV); một người chấm |
| T5 | Trần của đặc trưng cấp đơn vị | Kế hoạch tuần 2 | Đã có số | — | **Xong** (trích từ phần đóng băng; người dùng duyệt dùng, điểm 97) |
| T6 | Đặc trưng OSM ở nhiều bán kính | Mentor | So theo cặp | Sau | **Xong** (17/11): (v6 + 39 cột) − v6 = −0,0001 [−0,0021; +0,0018], không phân biệt được với 0 |
| T7 | Gán nhãn tay 50 tin để đo độ chính xác regex | Kế hoạch tuần 2 | Đo (không tính phép thử) | Sau | **Xong** (17/11): cả 5 trường "đạt" (đọc đúng 93,1–100%) |
| T8 | Khảo sát Google Open Buildings, Mapillary | Kế hoạch tuần 2 | Khảo sát | Sau | **Xong** (17/11): Open Buildings để tuần 4; Mapillary không làm |
| T9 | Bộ ảnh vệ tinh độ phân giải cao hơn | Người dùng | So theo cặp | Sau cùng (sau T1–T8) | **Xong** (17/11): E1 −0,0026 [−0,0060; +0,0003], E2 −0,0003 [−0,0023; +0,0017], không phân biệt được |
| T10 | Chỉ số trên giá/m² không log (MAE, MdAE, RMSE, R² thang gốc) | Mentor (buổi báo cáo tuần 2) | Chỉ số phụ (không tính phép thử) | Sau T9 | **Xong** (17/11): v6 MAE 21,50 [19,48; 23,59] triệu đồng/m², R² thang gốc 0,6993 |
| T11 | Phép đo cho báo cáo tuần 3: thống kê nền, số cột v0–v6, xác nhận từ code, 87 tin lệch lớn, đối chiếu Phụ lục A, sai số theo giá dự đoán, vẽ lại Hình 4 và tách Hình 7 | Người dùng (trước khi gửi mentor) | Đo (không tính phép thử) | Trước khi gửi báo cáo | **Xong** (19/11): xem mục T11 và results_summary AB10 |

**Số phép thử của tuần 3** (PROTOCOL 2.4; decision_log điểm 87): ghi thành danh sách riêng trong decision_log. Báo cáo cuối ghi riêng từng phần (tuần 2; thế hệ 2 đã chạy; tuần 3) và tổng. Chỉ đếm phép đã chạy; phép so theo cặp và phép mô tả đều tính, ghi rõ loại; T0 và chấm tay T4 là phép đo, không tính. Không cập nhật con số 22 của phần đóng băng. Hiện tại (đã chạy): **12** (T1: 6 phép mô tả; T6: 1 phép so theo cặp; T3: 1 phép so theo cặp; T2: 2 phép mô tả; T9: 2 phép mô tả).

**Quy tắc đổi bậc cuối** (decision_log điểm 143–144): chỉ quyết sau khi cả T3 và T6 xong; nếu cả hai cùng qua luật 7.2(a) thì mô hình ghép phải có phép so riêng với v6, khai báo trước. **Tình trạng 17/11:** T3 và T6 đều xong và đều không qua luật 7.2(a), nên không có ứng viên đổi bậc cuối; chờ người dùng xác nhận bậc cuối giữ v6.

---

## 3. Khuôn của một mục

```
### Tn. <tên việc>
- Nguồn: <mentor buổi 12/11 / người dùng / phát sinh khi làm Tm>
- Câu hỏi cần trả lời: <một câu>
- Loại: <so theo cặp theo luật 7.2 / phép mô tả / giải thích phương pháp (không chạy) / khảo sát>
- Mốc so sánh: <v4 / v6 / ...>
- Khai báo trước: decision_log điểm <..>, commit <..>
- Trạng thái: <chưa / chờ duyệt khai báo / đang chạy / xong>
- Kết quả: <chép từ file, kèm đường dẫn>
- Vào báo cáo tuần 3 ở: <mục>
```

---

## 4. Các mục

### T0. Kiểm mốc v6
- Câu hỏi: pipeline tuần 2 có còn ra đúng số đã báo cáo không.
- Cách kiểm:
  - `git status` sạch; `git describe --tags` để biết đã có commit nào sau tag đóng băng.
  - md5 của `data/processed/df_scope_p1.parquet` và `results/w2/folds_p1.parquet` phải khớp `docs/w2/gen2/BAN_DO_FILE.md` mục 4.
  - Chạy lại v6 (cấu hình `v6_thu_24`, s42): R² phải ra 0,8410 và OOF khớp file đã lưu.
  - Lệch thì dừng và báo.
- Trạng thái: **xong** (17/11/2026). Script `src/w3/t0_kiem_moc.py` (commit `fc1c567`, trước khi chạy); không ghi `registry.csv`, không ghi đè OOF của W2.
- Kết quả (`results/w3/t0_kiem_moc.csv`, `results/w3/log_t0_kiem_moc.txt`): 21 phép kiểm, 20 khớp, 1 lệch.
  - md5 `data/processed/df_scope_p1.parquet` = `0028bac9…`, `results/w2/folds_p1.parquet` = `c81f8c0c…`: khớp `docs/w2/gen2/BAN_DO_FILE.md` mục 4.
  - Thêm ngoài sổ: md5 của 6 file đầu vào còn lại (groups, tab_features, listing_location, unit_xy, OSM, ảnh) khớp md5 ghi kèm OOF v6 s42; `flags_p1.parquet` và file OOF v6 s42 khớp `results/w2/manifest_p1.csv`.
  - `V6_PARAMS` trong `src/lib/features.py` khớp `results/w2/p1_v6_chon.json` (`v6_thu_24`, có cờ tòa căn hộ, 79 cột).
  - Chạy lại v6 s42 (72 giây): R² 0,8409741560 (= `registry.csv` run `20261112_165638_06385b`), MdAPE 13,3818%; 43.187 tin; OOF lệch tuyệt đối lớn nhất 0.
  - Lệch duy nhất: `git status` thấy `?? results/w3/`, là thư mục đầu ra do chính script tạo trước khi kiểm git status. Ngay trước lượt chạy, cây làm việc sạch (chỉ docx và `reports/`). `git describe --tags`: `dong_bang_gen2_20261116-2-gfc1c567` (2 commit của tuần 3 sau tag: sổ việc và script T0).

### T1. Tách đóng góp của ảnh
- Nguồn: mentor.
- Câu hỏi: trong 55 cột ảnh của v5, phần nào đóng góp bao nhiêu (danh sách theo `src/lib/features.py`):
  - 32 cột PCA của vector ResNet50 (`SAT_PCA`);
  - 19 cột phổ Sentinel-2: 6 chỉ số (NDVI, NDBI, MNDWI, độ sáng, tỉ lệ xây dựng, tỉ lệ nước) × 3 cỡ ô, cộng 1 cột độ lệch NDVI ô 1 km. Hậu tố `_150m/_500m/_1500m` là nửa cạnh ô, tức ô cạnh 300 m, 1 km, 3 km (decision_log điểm 92);
  - 4 cột địa hình từ Copernicus DEM 30 m (không lấy từ ảnh Sentinel-2).
- Loại: **phép mô tả** (decision_log điểm 90). Mốc: v4 với tham số bậc thang, như lúc đo v5. Không dùng để đổi mô hình cuối; muốn đưa một nhóm vào mô hình cuối thì làm phép so riêng với v6, luật 7.2 (a) và (c). Cần trả lời được hai ý:
  - đóng góp riêng của từng nhóm khi mô hình đã có OSM;
  - ảnh có trùng thông tin với OSM và tọa độ không. Bản chạy thử tuần 2 từng thấy ảnh chỉ giúp khi chưa có tọa độ. Phần "trùng với tọa độ" dùng đúng định nghĩa và biên ±0,005 của decision_log điểm 8 (S4 − S1), chỉ ở p = 100% (điểm 91).
- Bối cảnh để đọc kết quả (T5): mọi đặc trưng cấp đơn vị cộng lại thêm được tối đa khoảng 0,036 R².
- Ràng buộc:
  - Bộ mã hóa là ResNet50 MoCo của SSL4EO-S12, **3 kênh RGB**.
  - Danh sách cột lấy từ `src/lib/features.py` và `results/w2/log_p1_sat_cols.txt`.
- Khai báo trước: decision_log điểm 109–115, commit `ac52505`; script `src/w3/t1_anh.py` (commit `f1bbb05`).
- Trạng thái: **xong** (17/11/2026). Bước 0 đạt: v4 chạy lại R² 0,8356528419, v5 0,8345464835, lệch 0 so với OOF tuần 2.
- Kết quả (`results/w3/t1_anh.csv`, `results/w3/log_t1_anh.txt`, `figures/fig_w3_t1_anh.png`; bảng đủ ở `results_summary.md` mục AB2). ΔR² [KTC 95%], đọc theo điểm 112:
  - M1 (v4 + PCA ResNet) −0,0010 [−0,0034; +0,0010]; M2 (v4 + phổ) −0,0013 [−0,0037; +0,0006]; M3 (v4 + địa hình) −0,0010 [−0,0027; +0,0006]: cả ba "không phân biệt được với 0".
  - M4 (v3 + ảnh) +0,0035 [−0,0011; +0,0080]; v5 − v4 (tuần 2) −0,0011 [−0,0046; +0,0014]; hiệu M4 − (v5 − v4) +0,0046 [+0,0002; +0,0091], nằm trên 0 → "phần ảnh thêm được trên nền tọa độ đã nằm trong OSM".
  - M5 (S4 − S1) +0,0035 [−0,0014; +0,0082] → "chưa xác định".
  - M6 (v2 + ảnh) − v2 +0,0359 [+0,0264; +0,0460] → "có đóng góp riêng".
- OOF: `results/w2/oof_p1/w3_t1_*__fold_don_vi_s42.parquet`; 5 dòng mới trong `registry.csv`.
- Người dùng chấp nhận kết quả (17/11). **Ghi chú cách viết (không đổi luật):** câu của M4 phải kèm đủ ba số: M4 +0,0035 [−0,0011; +0,0080] (KTC chứa 0); v5 − v4 −0,0011 [−0,0046; +0,0014]; hiệu +0,0046 [+0,0002; +0,0091]. Quan sát R²(v3 + ảnh) ≈ R²(v2 + ảnh) chỉ ghi như phép trừ trên các lượt đã chạy, không phải phép thử.
- Vào báo cáo tuần 3 ở: phần kết quả ảnh vệ tinh.

### T2. DINOv3 so với ResNet50
- Nguồn: mentor. Đây là phép so thực nghiệm; ResNet vẫn giữ để so.
- Câu hỏi: thay vector ResNet50 bằng vector DINOv3 ở đúng vị trí đó trong mô hình thì R² đổi bao nhiêu.
- Đã có sẵn, dùng lại: giấy phép đã kiểm và cấu hình một lượt đã khai ngày 14/11 (decision_log điểm 24–29).
  - Mô hình: `facebook/dinov3-vitl16-pretrain-sat493m`.
  - Cấu hình: RGB, cửa sổ 2,24 km, token CLS, PCA 32 chiều.
- Đã chốt (decision_log điểm 88): T2 là "đúng một lượt DINOv3" theo cấu hình điểm 27; bỏ điều kiện "hoãn đến khi B xong"; hai phép đọc DINOv3 của hướng A đóng băng cùng A.
- Phải chốt lại trong khai báo tuần 3: so với mốc nào (đặt cạnh các biến thể của T1).
- Trước khi tải:
  - người dùng tự chấp nhận điều khoản trên Hugging Face;
  - tải khoảng 1,2 GB; phải hỏi người dùng trước.
- Giới hạn ghi trước: mô hình học trên ảnh 0,6 m, còn ảnh đưa vào là 10 m.
- Báo cáo phải có dòng ghi nhận DINOv3 theo giấy phép.
- Trạng thái: chờ duyệt khai báo. Người dùng đã được cấp quyền trên Hugging Face (17/11). Đã tải trọng số `facebook/dinov3-vitl16-pretrain-sat493m`, phiên bản `f692fa42da72c6797b67cd73494a168d1120d3ee`, 1,213 GB (vào bộ nhớ đệm Hugging Face của máy, không vào git). Nạp bằng transformers 5.8.1: `DINOv3ViTModel`, 303 triệu tham số, 201 token (1 token lớp, 4 token đệm, 196 ô ảnh); `pooler_output` = token lớp.
- Khai báo trước: decision_log điểm 156–166 (commit `b9ece30`); script `src/w3/t2_dinov3.py` (commit `b965b88`). Số phép thử: 2 mô tả (D1, D2) + tối đa 1 so theo cặp có điều kiện.
- **Bước 0 đạt** (`results/w3/log_t2_dinov3.txt`, `results/w3/t2_buoc0.json`): (a) tái lập PCA + gộp SSL4EO, 32 cột × 51.511 tin, lệch 0; (b) DINOv3 0,71 giây mỗi ảnh (64 điểm), ước tổng 1,3 giờ. Đạt điều kiện điểm 159 → trích toàn bộ đã khởi động lúc 17:37 ngày 17/11, tiến trình độc lập (nhật ký `results/w3/log_t2_trich.txt`).
- **Trích xong** (17/11, 17:37 → 19:37; máy ngủ 18:28–19:00, tiến trình tạm dừng rồi chạy tiếp; nhật ký `results/w3/log_t2_trich.txt`): 25 khối, đủ 6.357 điểm × 1.024 chiều, hữu hạn; `cache/w3/emb_dinov3_224.npy` md5 `155fd4c63dd8e62a4101926871da2f2d` (không vào git). 492 hàng vector trùng nhau = đúng 492 điểm nằm cùng ô ảnh 10 m với một điểm khác (479 ô, mỗi ô thuộc các đơn vị khác nhau, ví dụ cùng con đường ở hai phường giáp nhau).
- PCA DINOv3 32 chiều khớp trên 6.357 điểm; trên điểm phần CV giữ 80,5% phương sai (8 chiều đầu 57,4%). Mức tin: `data/interim/sat_dinov3_p1.parquet` (51.511 × 32 cột `dv3_pcXX_tb`).
- Hai hình kiểm vector: `figures/fig_w3_t2_lang_gieng.png` (6 quận Cẩm Lệ, Hải Châu, Liên Chiểu, Ngũ Hành Sơn, Sơn Trà, Thanh Khê; DINOv3 và SSL4EO), `figures/fig_w3_t2_tuong_quan.png` (1.925 đơn vị phần CV).
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t2_dinov3.csv`, `results/w3/log_t2_mota.txt`; `results_summary.md` mục AB7), kịch bản chính, s42, nền v4, tham số bậc thang, bộ lấy mẫu lại chung với T1:
  - Tỉ lệ phương sai PCA 32 chiều giữ lại (điểm phần CV): DINOv3 80,5%; ResNet50 SSL4EO 92,0%.
  - M1 (T1, đặt cạnh): −0,0010 [−0,0034; +0,0010].
  - D1 = (v4 + 32 PCA DINOv3) − v4: −0,0022 [−0,0060; +0,0004] → "không phân biệt được với 0".
  - D2 = (v4 + DINOv3) − (v4 + ResNet50): −0,0013 [−0,0035; +0,0008] → "không phân biệt được".
  - Điểm 163: D1 không nằm trên 0 → không chạy phép so với v6.
  - Số phép thử T2: 2 (mô tả).
- Vào báo cáo tuần 3 ở: phần ảnh vệ tinh, cạnh T1. Báo cáo phải có dòng ghi nhận dùng DINOv3 theo giấy phép.

### T3. XGBoost
- Nguồn: người dùng.
- Câu hỏi: với cùng thông tin, XGBoost có tốt hơn LightGBM không.
- Ràng buộc để so công bằng:
  - cùng bộ đặc trưng của v6, cùng cách chia s42;
  - cùng ngân sách tinh chỉnh với v6: một vùng tìm kiếm và 40 cấu hình rút ngẫu nhiên, ghi trước khi chạy;
  - ô trống để mô hình tự xử lý.
- Đọc theo luật 7.2(a). Đây là thay mô hình, không phải thêm thành phần, nên không áp (c).
- Nếu XGBoost qua luật so với v6, người dùng quyết có đổi bậc cuối không. Quyết định đó phải ghi trước khi mở tập kiểm tra cuối. "v6" trong danh sách chấm = bậc cuối lúc mở; số mục chấm không tăng (decision_log điểm 89).
- `xgboost` 3.4.1 đã cài bằng pip (17/11).
- Khai báo trước: decision_log điểm 132–139 (commit `7a9f93e`); quy tắc bậc cuối 143–144. Script `src/w3/t3_xgboost.py` (commit `b3d3932`).
- Trạng thái: đang chạy. **Bước 0 đạt** (`results/w3/log_t3_xgboost.txt`):
  - (a) v6 đưa `loai` (4 giá trị) và `huong` (13 giá trị, gồm "thieu") vào LightGBM dưới dạng category của pandas → XGBoost nhận category (`enable_categorical=True`, `max_cat_to_onehot=4`).
  - (b) 40 cấu hình rút trùng đúng 40 cấu hình của v6, cùng thứ tự (`results/w3/t3_cauhinh.csv`).
  - (c) v6 chạy lại qua lớp con: R² 0,8409741560, OOF lệch 0.
  - (d) Một cấu hình XGBoost (song sinh `v6_thu_24`): 306 giây; ước 40 cấu hình khoảng 99 phút (thô). R² của lượt này lộ ra trước lượt chính; không dùng cho quyết định (decision_log điểm 146).
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t3_xgboost.csv`, `results/w3/t3_tim.csv`; `results_summary.md` mục AB5):
  - Cấu hình được chọn: `w3_t3_thu_24` (song sinh `v6_thu_24`), chạy lại khớp OOF lúc tìm (lệch 0).
  - w3_t3: R² 0,8396, MdAPE 13,46%; v6: R² 0,8410, MdAPE 13,38%.
  - ΔR² (w3_t3 − v6) −0,0014 [−0,0028; −0,0002] → theo điểm 136: "kém v6".
  - Mô tả (điểm 137): XGBoost hơn LightGBM ở 2/40 cặp song sinh; trung vị hiệu R² −0,0015.
  - Giới hạn: vùng tìm kiếm thiết kế cho LightGBM rồi dịch sang XGBoost; kết luận chỉ cho vùng này.
  - Số phép thử T3: 1.
- Vào báo cáo tuần 3 ở: phần mô hình.

### T4. Ranh giới phường và định vị đơn vị: giải thích, mức ảnh hưởng, chấm tay một mẫu
- Nguồn: mentor hỏi về độ chính xác. Người dùng hiểu rằng mentor chưa rõ phương pháp. Báo cáo tuần 2 (mục 6) đã ghi góp ý là "kiểm định độ chính xác của bước định vị đơn vị, bằng cách chấm tay một mẫu đơn vị trên bản đồ".
- Loại: **giải thích phương pháp + một phép đếm mô tả + chấm tay một mẫu đơn vị** (phần 3 bên dưới).
  - Ranh giới không do mô hình dự đoán. Nó được dựng bằng quy tắc tường minh: lấy đa giác Kontur 2023 (đóng gói từ OSM), rồi gộp 56 → 47 phường theo bảng quy đổi. Vì vậy không có lỗi kiểu "bịa" như LLM.
  - Nhưng đầu vào có thể lệch:
    - đa giác do cộng đồng OSM vẽ, chưa đối chiếu nguồn chính thức;
    - bảng quy đổi lấy từ báo chí;
    - hai điều chỉnh một phần (Hòa Minh, Thuận Phước) không thể hiện được.
- Câu hỏi:
  - ranh giới được dùng ở bước nào của việc định vị đơn vị;
  - nếu ranh giới lệch thì kết quả nào đổi;
  - bao nhiêu tin và đơn vị thực sự phụ thuộc vào ranh giới.
- Nguồn đọc (bản `_p1`, decision_log điểm 94):
  - decision_log mục 08/11 (điểm 1–6) và 09/11 (điểm 1–5);
  - `results_summary.md` mục F (số của bản cũ, chỉ để hiểu quy tắc);
  - code quy tắc: `src/w2/p1_location.py`;
  - `data/interim/units_match_p1.csv`, `data/interim/ward_mismatch_p1.csv`;
  - cột `co_giap_ranh`, `muc_vi_tri`, `ly_do` trong `data/interim/listing_location_p1.parquet`.
- Phép đếm: số tin và số đơn vị theo đủ các nhánh thật của quy tắc (`src/w2/p1_location.py`):
  - `exact`: khớp đúng tên, đoạn đường nằm trong phường nới 30 m, dài ≥ 30 m;
  - `giap_ranh`: khớp đúng tên, cách phường dưới 300 m;
  - `ref`: khớp theo số hiệu (ĐT, QL), trong phường hoặc giáp ranh;
  - `lech_xa`: cách phường từ 300 m, chuyển về mức phường; tách 300 m – 1 km và trên 1 km;
  - `khong_khop`: không có đường cùng tên hay số hiệu trên OSM, mức phường;
  - `so_trung_ten`: đường đánh số trùng tên ở nhiều nơi trong phường, mức phường.
- **Chấm tay một mẫu đơn vị** (bổ sung 17/11, người dùng quyết):
  - Câu hỏi: trong các đơn vị đã định vị ở mức đường × phường, bao nhiêu phần trăm được gán đúng đoạn đường trên bản đồ.
  - Lý do cần chấm: ranh giới phường là quy tắc tường minh, nhưng bước khớp tên đường trong tin với đường OSM (khớp tên, khớp số hiệu đường, đường tên dạng số) có thể chọn sai.
  - Ràng buộc:
    - phải nhanh, và thiết kế sao cho người dùng chấm tiện nhất có thể; người dùng là người chấm;
    - chỉ rút từ phần CV, không lấy đơn vị thuộc tập kiểm tra cuối;
    - tiêu chí đúng/sai, cỡ mẫu, cách rút và cách đọc kết quả ghi vào decision_log và commit **trước khi chấm**;
    - đây là phép đo, không phải phép thử mô hình: không sửa bước định vị trong tuần 3 theo kết quả chấm. Nếu tỉ lệ sai đáng kể thì ghi vào giới hạn và để người dùng quyết hướng sửa.
  - Kiến trúc sư đề xuất thiết kế (cỡ mẫu, cách rút, cách hiển thị, tiêu chí) để người dùng duyệt.
- Kết quả cần ra: một sơ đồ các bước, kèm bảng đếm, kèm tỉ lệ đúng của mẫu chấm tay (có khoảng tin cậy). Phần giải thích và phép đếm chỉ đọc file, không học mô hình.
- Khai báo trước: decision_log điểm 100–108, commit `ac52505`; script `src/w3/t4_dinh_vi.py` (commit `e4f503e`, nhãn hình sửa ở `a04d023`).
- Trạng thái: đang chạy.
  - Phần 1–2 xong: `figures/fig_w3_t4_dinh_vi.png`, `results/w3/t4_dem.csv`, `results/w3/log_t4_dinh_vi.txt`.
  - Bảng đếm chính (`results_summary.md` mục AB3): mức đường × phường 1.925 đơn vị / 37.002 tin (85,7% phần CV; 84,9% của báo cáo tuần 2 tính trên 51.511 tin). Phụ thuộc chặt vào ranh giới: (a) 655 tin (1,5%), (b) 620 tin (1,4%), (c) 4.421 tin (10,2%, cận trên).
  - Tầng mẫu sửa theo decision_log điểm 116–121 (commit `a37bbf3`): tầng B = đơn vị exact có mảnh cách nhau > 500 m. Mẫu 80 đơn vị: A 48, B 7, C 15, D 10 (`data/labels/w3/t4_khoa.csv`).
  - File chấm `src/w3/t4_cham_tay.html`. Người dùng chấm xong 80 thẻ; nhãn `data/labels/w3/t4_nhan.csv` (commit nguyên trạng `b81dbe1`, kiểm đủ 80 thẻ, mỗi thẻ một nhãn, khớp khóa).
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t4_cham.csv`, `results/w3/t4_cham_sai_mot_phan.csv`; bảng đủ ở `results_summary.md` mục AB3):
  - Nhãn: Đúng 75, Một phần 4, Sai 1, Không chấm được 0 (không chạm ngưỡng 15%).
  - Chỉ số chính (tỉ lệ tin đúng, chỉ "Đúng"): **99,0% [96,9; 100,0]**; chỉ số phụ ("Đúng" hoặc "Một phần"): 100,0% [100,0; 100,0].
  - Theo tầng, tỉ lệ đơn vị "Đúng" [Wilson 95%]: A 47/48 = 97,9% [89,1; 99,6]; B 5/7 = 71,4% [35,9; 91,8]; C 14/15 = 93,3% [70,2; 98,8]; D 9/10 = 90,0% [59,6; 98,2].
  - Đọc theo luật (điểm 107): tỉ lệ sai 1,0% (< 10%), cận trên 3,1% (< 15%) → không "đáng kể". Người dùng chấp nhận kết quả (17/11).
  - **Câu chính:** "đoạn đường gán đúng là con đường mang tên đó, trong phường đó, ở khoảng 99,0% [96,9; 100,0] số tin đã định vị (85,7% tin phần CV)".
  - **Giới hạn:** một người chấm; không đo mức đồng ý giữa hai người chấm.
  - Thẻ "Sai": the_23 (D, Quốc lộ 1A, Hòa Hiệp Bắc, 1 tin). Thẻ "Một phần": the_38 (A, Ông Ích Khiêm, Phước Ninh, 10 tin); the_49 (B, Đà Sơn, Hòa Khánh Nam, 58 tin); the_59 (B, Trường Chinh, Hòa Thọ Đông, 4 tin); the_51 (C, Cách Mạng Tháng Tám, Hòa Xuân, 1 tin). Không sửa bước định vị.
- Vào báo cáo tuần 3 ở: phần vị trí (trả lời câu hỏi của mentor về độ chính xác định vị).
  - Sửa trước khi có kết quả: khóa đơn vị đổi sang `unit_cv` của `groups_p1` (`unit_id` của `listing_location_p1` trống ở tin mức phường).

### T5. Trần của đặc trưng cấp đơn vị (đã có)
- Kết quả, trích nguyên từ phần đóng băng:
  - 22,6% [19,1; 26,1] sai số bình phương của v6 nằm giữa các đơn vị;
  - suy ra trần khoảng 0,036 R² (= 22,6% × (1 − 0,841));
  - bản bỏ 87 tin lệch quá 5 lần: 27,1% [23,1; 31,0].
- Nguồn:
  - `results/w2/log_g2_do_re.txt`;
  - `results_summary.md` mục Y;
  - decision_log điểm 34 (cách tính) và 40 (kết quả).
- Người dùng duyệt dùng làm khung đọc cho T1, T2 (decision_log điểm 97).
- Vào báo cáo tuần 3 ở: phần kết quả, làm khung đọc cho T1 và T2.

### T6. Đặc trưng OSM ở nhiều bán kính
- Nguồn: mentor (người dùng làm rõ ngày 17/11).
- Câu hỏi: tính đặc trưng OSM (ví dụ số tiện ích trong bán kính x km) ở nhiều bán kính, lớn hơn và nhỏ hơn hiện nay, thì R² đổi bao nhiêu.
- Ý của mentor: hiện mới dùng một cỡ vùng; thử vài mốc x khác nhau để tạo thành đặc trưng mới.
- Hiện trạng: cửa sổ ảnh là 2,24 km (224 điểm ảnh × 10 m, khớp đầu vào 224 × 224 của ResNet); chỉ số phổ ở ô cạnh 300 m, 1 km, 3 km; OSM có bán kính riêng (tên cột trong `src/lib/features.py` có 250 m, 500 m, 1.000 m). Kiến trúc sư đối chiếu các bán kính OSM đang có trong code trước khi thiết kế.
- Cỡ cửa sổ ảnh (góp ý mentor ở báo cáo tuần 2 mục 6) không thuộc T6; không làm trong tuần 3, xét lại ở T9 (decision_log điểm 98).
- Loại: so theo cặp, luật 7.2(a), không áp (c). Mốc: v6 (tham số v6_thu_24, không tinh chỉnh lại).
- Khai báo trước: decision_log điểm 123–131, đính chính 140 (commit `7a9f93e`, `17507ef`). 39 cột mới ở bán kính {250; 500; 1.000; 2.000} m; 1 phép so (v6 + 39 cột) − v6; 2 phép mô tả chỉ chạy nếu phép so qua luật. Không tải dữ liệu mới.
- Trạng thái: đang chạy. **Bước 0 đạt** (`results/w3/log_t6_osm.txt`): tính lại 29 cột cũ khớp W2 ở mức đơn vị (2.467 đơn vị) và mức tin (51.511 tin), sai lệch tuyệt đối lớn nhất 0, NaN lệch 0. 39 cột mới lưu ở `data/interim/osm_ban_kinh_p1.parquet` (md5 `3bcf554e1cc427add703a9a0d249e40c`, không nằm trong git), tỉ lệ thiếu 0.
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t6_osm.csv`; `results_summary.md` mục AB4):
  - v6 + 39 cột (118 cột): R² 0,8409, MdAPE 13,30%; v6: R² 0,8410, MdAPE 13,38%.
  - ΔR² −0,0001 [−0,0021; +0,0018] → theo điểm 126: "không phân biệt được với 0".
  - Điểm 128: không qua luật → không chạy hai phép mô tả.
  - Số phép thử T6: 1.
- **Giới hạn:**
  - Tham số v6_thu_24 dùng nguyên, không tinh chỉnh lại cho 118 cột.
  - Bảng tóm tắt 39 cột mới trong log bước 0 tính trên cả 8.324 tin của tập kiểm tra cuối (chỉ giá trị đặc trưng OSM, không có giá hay y). Chấp nhận, không làm lại (decision_log điểm 141). Cùng loại với tiền lệ PCA ảnh khớp trên mọi điểm lấy mẫu, kể cả tập kiểm tra cuối (decision_log 12/11, giai đoạn 2 điểm 9, giai đoạn 3 điểm 3). Từ nay mọi thống kê in ra chỉ tính trên phần CV (điểm 142).
- Vào báo cáo tuần 3 ở: phần OSM.

### T7. Nhãn tay 50 tin cho regex
- Nguồn: kế hoạch tuần 2.
- Gán mù 50 tin, không xem gợi ý, theo tiêu chí PROTOCOL 3.4.
- Mẫu mới 50 tin (decision_log điểm 95): ngoài vùng phát triển regex, ngoài mẫu 150 tin, ngoài tập kiểm tra cuối. Không dùng 50 tin đầu của mẫu 150 tin vì mẫu đó đã dùng để sửa regex.
- Khai báo trước: decision_log điểm 149–155 (commit `593b6e8`). Phép đo, không tính vào số phép thử. Quy ước lửng: nhập số tầng không kể lửng + ô "có lửng"; chỉ số chính số tầng chỉ trên tin không có lửng. Ngưỡng: "đạt" ≥ 90%; "kém rõ rệt" khi < 85% và cận trên Wilson < 90%; còn lại "chưa rõ". Không tự kích hoạt LLM.
- Trạng thái: đang chạy. Mẫu 50 tin (25 nhà, 25 đất) rút từ khung 33.795 tin phần CV (`results/w3/log_t7_regex.txt`). File gán `src/w3/t7_gan_nhan.html`; khóa `data/labels/w3/t7_khoa.csv` (người gán không mở). Người dùng gán xong 50 tin; nhãn `data/labels/w3/t7_nhan.csv` (commit nguyên trạng `36ea59c`; kiểm đủ 50 tin, khớp khóa, giá trị hợp lệ).
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t7_regex.csv`; bảng đủ ở `results_summary.md` mục AB6). Độ đọc đúng của regex [Wilson 95%], đọc theo điểm 154:
  - Mặt tiền 30/31 = 96,8% [83,8; 99,4] → đạt; độ rộng đường 27/29 = 93,1% [78,0; 98,1] → đạt; số tầng (tin không có lửng) 17/17 = 100% [81,6; 100] → đạt; phòng ngủ 12/12 = 100% [75,8; 100] → đạt; phòng vệ sinh 9/9 = 100% [70,1; 100] → đạt.
  - Bỏ sót và đọc thừa báo kèm ở results_summary; ô "?": mặt tiền 1, độ rộng đường 3, số tầng 1, phòng ngủ 2, phòng vệ sinh 1.
  - Số tầng có lửng (2 tin, mô tả): 1 tin khớp quy ước lửng = 0,5; 1 tin không khớp quy ước nào.
  - 15 dòng regex khác nhãn liệt kê ở `results/w3/t7_regex_sai.csv`; không sửa regex. Kết quả không tự kích hoạt LLM; người dùng quyết.
- Giới hạn: một người gán; mẫu nhỏ.

### T8. Khảo sát nguồn ảnh khác
- Nguồn: kế hoạch tuần 2.
- Nguồn cần khảo sát:
  - Google Open Buildings (đường viền công trình);
  - Mapillary (ảnh mặt đường).
- Với mỗi nguồn: kiểm độ phủ ở Đà Nẵng và **đọc điều khoản gốc** trước khi tải bất cứ gì. Không cào dữ liệu.
- **Trạng thái: xong** (17/11/2026). Khảo sát do LLM làm ngày 17/11, người dùng chuyển kết quả vào đây; không tải gì.
- **Google Open Buildings v3:**
  - Có Việt Nam.
  - Giấy phép kép CC BY 4.0 hoặc ODbL v1.0, người dùng chọn; đề nghị trích arXiv:2107.12283.
  - Suy luận tháng 5/2023 trên ảnh 50 cm; ảnh có nơi cũ vài năm; khó ở khu nhà san sát và nhà cao tầng.
  - Bản 2.5D Temporal: 2016–2023, cùng giấy phép, độ phân giải hiệu dụng khoảng 4 m.
  - Chưa đo dung lượng ô chứa Đà Nẵng.
- **Mapillary:**
  - Ảnh CC BY-SA 4.0.
  - Terms of Use (hiệu lực 15/02/2024): §5 cấm data mining/robot nếu không được phép; §11 phải đăng ký client_id; §3(c) mục không được phép cụ thể cần phép bằng văn bản.
  - Độ phủ Đà Nẵng chưa kiểm.
- **Đề xuất:** Open Buildings vào mục "Để tuần 4" (so theo cặp với v6, luật (a) và (c); là đặc trưng cấp đơn vị nên chịu trần 0,036). Mapillary không làm.

### T9. Bộ ảnh vệ tinh độ phân giải cao hơn
- Nguồn: người dùng (17/11).
- Câu hỏi: thay ảnh Sentinel-2 10 m bằng một bộ ảnh độ phân giải tốt hơn mà người dùng đã thu thập thì R² đổi bao nhiêu.
- Thứ tự: chỉ làm sau khi T1–T8 xong. Người dùng lưu ý rằng độ phân giải có thể không phải điểm nghẽn chính. Khung đọc là trần ở T5.
- Chưa thiết kế, chưa khai báo. Khi tới lượt:
  - kiểm nguồn và điều khoản sử dụng của bộ ảnh trước khi dùng (như T8);
  - đây là thành phần ảnh, nên phải qua cả (a) và (c) của luật 7.2.
- **Nguồn và ràng buộc (người dùng, 17/11):** bộ ảnh khoảng 0,6 m do mentor cung cấp, nằm ở `D:\Download\anh-ve-tinh-da-nang`; điều khoản do bên cung cấp quy định. Chỉ dùng trên máy này; không đưa lên nền tảng ngoài; không commit ảnh vào git; không ghi tên tổ chức cung cấp trong code, commit hay tài liệu.
- **Kiểm kê lần 1 (17/11, chiều):** thư mục lúc đó là bản giải nén dở (12.233/82.064 file), phủ 8/6.357 điểm. Người dùng đã thay bằng bản đủ ở cùng đường dẫn.
- **Kiểm kê lần 2 (17/11, tối; `src/w3/t9_kiem_ke.py`, `results/w3/log_t9_kiem_ke.txt`, `results/w3/t9_o_loi.csv`):**
  - 82.064 file JPEG, đúng 82.064 dòng manifest; không file ngoài manifest, không dòng thiếu file, không tên trùng.
  - Mở được cả 82.064 file; đều 256 × 256 điểm ảnh, RGB. Ô trắng toàn phần 5, ô đen toàn phần 0, ô gần như một màu 6 (danh sách tên file ở `t9_o_loi.csv`).
  - Tọa độ: tâm và khung ô trong manifest khớp tâm và khung tính từ chỉ số ô (z18, Web Mercator), sai lệch lớn nhất 0,000 m.
  - Độ phân giải: 0,574 m/điểm ảnh ở vĩ độ 16,04°; mỗi ô khoảng 147 m.
  - Dung lượng 0,86 GB (0,7–34,2 KB mỗi file, trung vị 10,3 KB). Không có ngày chụp (EXIF trống; manifest không có cột ngày).
  - Độ phủ (chỉ thống kê phần CV): ô chứa điểm có ảnh ở 5.087/5.087 điểm phần CV; 1.925/1.925 đơn vị phần CV; 43.187/43.187 tin phần CV (100%) có đặc trưng ảnh. Với 3×3 và 5×5 ô quanh điểm: vẫn 100%; với 7×7 ô: 5.086/5.087 điểm.
  - Số ảnh phải trích (đếm từ tọa độ): 5.936 vị trí điểm ảnh 0,6 m khác nhau; 7.869 ô z18 khác nhau trong 3×3 ô quanh các điểm; 11.155 trong 5×5.
- Khai báo trước: decision_log điểm 167–181 (ràng buộc dữ liệu 167–168). DINOv3 bản vệ tinh; cỡ vùng B (trung bình 3×3 ô quanh điểm, khoảng 440 m; 7.869 ô); E1, E2 đặt cạnh M1, D1; phép so với v6 chỉ khi KTC của E1 nằm trên 0. Giới hạn: E2 khác Sentinel-2 ở cả độ phân giải lẫn cỡ vùng.
- Bước 0 đạt (`results/w3/log_t9_anh06.txt`): tái lập gộp lệch 0; 5/5 điểm đúng ô, đủ 9 file; 0,70 giây mỗi ảnh, ước 1,53 giờ.
- Trích 7.869 ô (`results/w3/log_t9_trich.txt`, 20:48–22:46): tiến trình bị ngắt sau khối 9/31 bởi tín hiệu Ctrl+C (dòng `^C` trong `log_t9_trich_stdout.txt`); khởi động lại với nhóm tiến trình riêng, tiếp từ khối 10, không mất khối nào. Kiểm tự động (điểm 176) đạt. 0/5.087 điểm phần CV có ô trắng hoặc một màu trong 3×3 ô.
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t9_anh06.csv`; `results_summary.md` mục AB8):
  - Tỉ lệ phương sai PCA 32 chiều giữ lại (điểm phần CV): ảnh 0,6 m 91,5%; DINOv3 Sentinel-2 80,5%.
  - Đặt cạnh: M1 −0,0010 [−0,0034; +0,0010]; D1 −0,0022 [−0,0060; +0,0004].
  - E1 = (v4 + 32 PCA ảnh 0,6 m) − v4: −0,0026 [−0,0060; +0,0003] → "không phân biệt được với 0".
  - E2 = (v4 + ảnh 0,6 m) − (v4 + DINOv3 Sentinel-2): −0,0003 [−0,0023; +0,0017] → "không phân biệt được". E2 khác Sentinel-2 ở cả độ phân giải lẫn cỡ vùng.
  - Điểm 178: E1 không nằm trên 0 → không chạy phép so với v6.
  - Số phép thử T9: 2 (mô tả).
- Vào báo cáo tuần 3 ở: phần ảnh vệ tinh, cạnh T1, T2.

### T10. Chỉ số trên giá/m² không log
- Nguồn: mentor, buổi báo cáo tuần 2.
- Câu hỏi: trên thang giá/m² gốc (triệu đồng/m²), các mô hình sai bao nhiêu (MAE, MdAE, RMSE, R² thang gốc, MdAPE).
- Loại: chỉ số phụ để báo cáo (như PROTOCOL 7.4); không thay R² thang log, không dùng để giữ/bỏ, không tính phép thử.
- Khai báo trước: decision_log điểm 182–186. Tính từ OOF đã lưu, giá/m² dự đoán = exp(OOF), không hiệu chỉnh độ lệch; KTC bootstrap 1.000 lần theo nhóm đơn vị, seed 42; chung và riêng nhà / đất / Shophouse. Phạm vi: v0–v6 (s42) và mọi mô hình của T1, T2, T3, T6, T9; ΔMAE theo cặp.
- Thứ tự: sau T9.
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t10_thang_goc.csv`; bảng đủ, chung và theo nhà / đất / Shophouse, ở `results_summary.md` mục AB9). Đơn vị triệu đồng/m², nhóm chung, n = 43.187:
  - v1: MAE 30,64 [28,05; 33,53]; R² thang gốc 0,5212. v4: MAE 22,12 [20,16; 24,15]; R² thang gốc 0,6919. v6: MAE 21,50 [19,48; 23,59]; MdAE 10,80; RMSE 43,68; R² thang gốc 0,6993 [0,6601; 0,7377]; MdAPE 13,38%.
  - ΔMAE theo cặp: v1 − v0 −21,413; v2 − v1 −4,461; v3 − v2 −2,952; v4 − v3 −1,106; v5 − v4 +0,037 [−0,126; +0,226]; v6 − v4 −0,616 [−0,767; −0,449]. Các phép so tuần 3: xem results_summary.
  - Kiểm: MdAPE thang gốc của v4, v6 trùng registry. Không thiếu file OOF.
  - Giới hạn: exp(dự đoán log) gần trung vị nên RMSE thang gốc hơi bất lợi.
- Vào báo cáo tuần 3 ở: phần kết quả mô hình (bảng thang gốc).

### T11. Phép đo cho báo cáo tuần 3
- Nguồn: người dùng, 19/11/2026, trước khi gửi báo cáo tuần 3 cho mentor.
- Câu hỏi: lấy các số còn thiếu trong báo cáo, và đối chiếu mô tả trong báo cáo cùng Phụ lục A với code.
- Loại: phép đo. Không học mô hình nào, không tính phép thử; số phép thử tuần 3 vẫn là 12.
- Khai báo trước: decision_log điểm 187–194.
- **Trạng thái: xong** (19/11/2026). Kết quả ở `results_summary.md` mục AB10, `results/w3/log_t11.txt`, `docs/w3/phu_luc_A_doi_chieu.md`, `results/w3/hinh_tuan3.md`.
- Danh sách 87 tin chỉ lưu cục bộ: `cache/w3/t11_lech_lon_ln5.csv`.
- Vào báo cáo tuần 3 ở: mục 3.1 (thang đo), Bảng 5, mục 3.4 (Hình 4), mục 3.5 (Hình 7), mục 3.9 (theo giá dự đoán), Phụ lục A.

---

## 5. Để tuần 4 (ghi lại, không làm trong tuần 3)

- **Gộp các cách viết khác nhau của cùng một hướng trong `huong`** (ví dụ "Tây - Bắc" / "Tây Bắc", "Đông - Nam" / "Đông Nam"; 13 giá trị ở phần CV gồm "thieu"). v6 và T3 dùng nguyên như nhau, nên không sửa trong tuần 3 (decision_log điểm 147). Nguồn: phát hiện khi làm bước 0 của T3, 17/11.
- **Google Open Buildings v3 làm đặc trưng cấp đơn vị** (từ T8, 17/11): so theo cặp với v6, luật 7.2 (a) và (c) (dữ liệu mới). Là đặc trưng cấp đơn vị nên chịu trần khoảng 0,036 R² (T5). Trước khi tải: đo dung lượng ô chứa Đà Nẵng, chọn giấy phép (CC BY 4.0 hoặc ODbL v1.0), hỏi người dùng.

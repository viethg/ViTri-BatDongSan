# Đặc tả 00: quy ước chung cho mọi phần việc của thế hệ 2

Ngày 15/11/2026. Người viết: kiến trúc sư (không code). Người đọc: mô hình viết code theo đặc tả, và người duyệt.

Mọi đặc tả khác (`B1_…`, `C_…`) đều giả định bạn đã đọc file này. Chỗ nào đặc tả riêng nói khác thì theo đặc tả riêng.

---

## 1. Vai trò của bạn

- Bạn viết và chạy code đúng theo đặc tả. Bạn không đổi phương pháp, không đổi ngưỡng, không thêm phép thử.
- Mọi ngưỡng và luật đọc kết quả đã ghi trước trong `decision_log.md` (mục 14/11 và 15/11/2026). Bạn chỉ áp chúng, không diễn giải thêm.
- Khi đặc tả không rõ hoặc mâu thuẫn với code hiện có: dừng và hỏi, không đoán.
- Bạn không sửa các file sau: `PROTOCOL.md`, `decision_log.md`, `docs/w2/design_gen2.md`, `docs/w2/specs/*`, `src/lib/features.py`, `src/lib/eval_lib.py`, `src/lib/p1_model_lib.py`, `results/w2/folds_p1.parquet`, `W2/eval/lockbox_ids.csv`, các dòng đã có của `results/w2/registry.csv`. Nếu thấy cần sửa, báo lại.

## 2. Bối cảnh tối thiểu

- Bài toán: dự đoán y = ln(giá/m², triệu đồng) của từng tin rao bán nhà đất ở Đà Nẵng.
- Đơn vị vị trí: đường × phường (`unit_cv`). Bộ dữ liệu không có tọa độ từng tin; tọa độ là của đơn vị.
- Mô hình cuối hiện tại: v6 (LightGBM; cột `features.V6`, tham số `features.V6_PARAMS`). R² 0,8410 và MdAPE 13,4% ở kịch bản "đơn vị chưa thấy", lần chia s42.
- Thuật ngữ:
  - *Phần CV:* 43.187 tin được phép dùng. *Tập kiểm tra cuối:* 8.324 tin, cấm dùng (mục 4).
  - *OOF:* dự đoán ngoài fold, tức dự đoán cho một tin từ mô hình không học tin đó.
  - *Nhóm đơn vị* (`nhom_don_vi`): các đơn vị được nối với nhau; mọi fold của kịch bản chính giữ nguyên nhóm. Đây cũng là đơn vị lấy mẫu lại của bootstrap.
  - *Nhóm tài sản* (`nhom_tai_san`): các tin được coi là cùng một tài sản.
  - *MdAPE:* trung vị của |giá đoán − giá thật| / giá thật, tính bằng %.

Tài liệu nền, đọc khi cần: `PROTOCOL.md` (nhất là mục 1.8–1.10, 2.4, 7), `docs/w2/design_gen2.md`, `results_summary.md` mục X và Y.

## 3. Môi trường

- Windows 11, một máy cá nhân, CPU 8 luồng, không có GPU (`torch` bản CPU).
- Python: `C:\Users\ADMIN\miniconda3\python.exe`. Chạy từ thư mục gốc dự án. Đặt `PYTHONIOENCODING=utf-8` khi chạy (bảng mã mặc định của console làm hỏng tiếng Việt).
- Thư viện đã có (đã kiểm 15/11/2026): pandas, numpy, lightgbm 4.7, scipy 1.17, scikit-learn 1.8, statsmodels 0.15, matplotlib 3.10, geopandas 1.2. **Không cài thêm, không tải gì.** Cần thứ khác thì dừng và báo tên, nguồn, dung lượng.
- **Ổ C còn khoảng 1,5 GB.** Tổng đầu ra của mỗi đặc tả không quá 50 MB. Lưu số thực kiểu 32 bit cho bảng lớn. Nếu ổ còn dưới 500 MB thì dừng.

## 4. Tập kiểm tra cuối: cấm tuyệt đối

- Không học, không dự đoán, không tính thống kê, không in, không đọc nội dung tin nào có `tap == "khoa"`.
- Mọi script bắt đầu bằng: nạp dữ liệu, lọc `tap == "cv"`, rồi `assert len(cv) == 43187`. Mọi bước sau chỉ dùng bảng đã lọc.
- Khi đọc bảng gốc có cả hai phần (`data/processed/df_scope_p1.parquet`, `data/raw/danang_raw.parquet`, `dup_groups_p1.parquet`): lọc về phần CV ngay ở dòng kế tiếp, trước mọi phép tính. Với tin gốc trước khử trùng lặp, chỉ giữ tin thuộc nhóm trùng mà tin được giữ nằm ở phần CV (mẫu: `src/w2/g2_do_re.py`, phép 4).
- PCA hay phép biến đổi không dùng giá thì được khớp trên mọi đơn vị (như ảnh vệ tinh tuần 2). Mọi thứ dùng giá thì chỉ phần CV.
- Mẫu in ra để đọc tay chỉ rút từ phần CV.

## 5. Dữ liệu và hàm có sẵn (dùng lại, không viết lại)

| Thứ cần | Lấy ở đâu |
|---|---|
| Một dòng mỗi tin: y, fold, nhóm, đặc trưng bảng, tọa độ, OSM | `eval_lib.load_p1(with_osm=True)`; cột `tap`, `fold_don_vi_s42`, `fold_ngau_nhien`, `unit_cv`, `nhom_don_vi`, `nhom_tai_san`, `quan`, `phuong`, `loai`, `la_dat`, `ln_area`, `thang_idx`, `x`, `y_utm`, `xy_muc_phuong` |
| Danh sách cột của từng bậc, tham số v6 | `features.V2`, `V3`, `V4`, `V6`, `V6_PARAMS`, `OSM_P1`, `CAT_P1`, `QUALITY_FLAGS` |
| Học LightGBM kèm mức giá khu vực trong fold | `p1_model_lib.Data.run_gbm`; với vòng lặp tự viết thì dùng `eval_lib.location_features_p1(tr, te, y_tr, scheme)` đúng như trong `run_gbm` |
| Dự đoán OOF đã lưu | `eval_lib.read_oof("results/w2/oof_p1/<bậc>__<cột fold>.parquet")` (tự kiểm md5 đầu vào) |
| R², MdAPE | `eval_lib.metrics` |
| Chuẩn hóa văn bản, tiêu đề | `p1_lib.norm_text`, `p1_lib.norm_title` |
| Regex đã có (mặt tiền, độ rộng đường, cờ) | `src/lib/regex_extract.py`; kết quả ở `data/interim/tab_features_p1.parquet` |
| Nhóm trùng (mỗi tin gốc thuộc nhóm nào, tin nào được giữ) | `results/w2/dup_groups_p1.parquet` |
| Tin gốc (giá, diện tích, ngày đăng, mô tả) | `data/raw/danang_raw.parquet`; `raw_row` là chỉ số dòng; ngày đọc bằng `pd.to_datetime(..., format="ISO8601", errors="coerce")` |

Mức giá khu vực (4 cột của `LocationEncoder`) luôn tính lại trên đúng tập học của từng lần học. Không dùng lại giá trị tính trên tập khác.

## 6. Luật đánh giá (PROTOCOL mục 7, áp dụng từ 14/11/2026)

- Chỉ lần chia `fold_don_vi_s42`. Không chạy s43–s46.
- Khoảng tin cậy 95%: bootstrap 1.000 lần, lấy mẫu lại theo `nhom_don_vi`, `numpy.random.default_rng(42)`, lấy phân vị 2,5% và 97,5%. Mẫu cài đặt nhanh bằng ma trận trọng số: `src/w2/g2_do_re.py`.
- So hai phương án luôn theo cặp: cùng tin, cùng fold, cùng các lần lấy mẫu lại.
- Seed 42 cho mọi thứ ngẫu nhiên, trừ khi đặc tả ghi khác.
- Lượt học mô hình giá trên đủ 5 fold (để so với v6) thì ghi một dòng `registry.csv` bằng `Data.save_run`. Các lần học phụ (fold trong, mô hình độ khó) không ghi sổ; thay vào đó lưu bảng kết quả bằng `eval_lib.save_oof` để có file `.json` chứa md5 đầu vào và mã commit.

## 7. Đặt tên và đầu ra

| Loại | Quy ước |
|---|---|
| Script | `src/w2/g2_<phần>_<bước>.py`, ví dụ `src/w2/g2_b1_hieu_chuan.py` |
| Nhật ký | `results/w2/log_g2_<phần>_<bước>.txt` |
| Bảng số | `results/w2/g2_<phần>_<nội dung>.csv` (UTF-8 có BOM) |
| Dự đoán, khoảng, sai số theo tin | `results/w2/oof_g2/<tên>.parquet` |
| Hình | `figures/fig_g2_<tên>.png`, kèm `results/w2/fig_g2_<tên>.csv` chứa đúng số đã vẽ |
| Mẫu đọc tay | `results/w2/audit/g2_<tên>.txt` và `.csv` |

- Mỗi script có chú thích đầu file: mục đích, đầu vào, đầu ra, cách chạy, đặc tả tương ứng.
- Nhật ký in ra màn hình và ghi file cùng lúc (hàm `say` như `src/w2/g2_do_re.py`).
- Số in kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn.
- Mỗi bước lọc in: số tin trước, sau, số bị loại, lý do, 5 ví dụ bị loại.
- Mỗi con số thống kê in kèm n (số tin) và số đơn vị khi có ý nghĩa.
- In thời gian chạy của từng bước lớn.

## 8. Hình

- PNG, 220 dpi. Nhãn tiếng Việt dễ hiểu; **không dùng tên biến nội bộ** (`co_kiet`, `U2`, `s`…) trên hình.
- Trục có đơn vị. Khoảng tin cậy vẽ rõ và ghi trong chú thích là 95%.
- Không viết kết luận lên hình. Kết luận 2–3 câu do kiến trúc sư viết sau khi đọc số.

## 9. Chất lượng code

- Dễ đọc lại: hàm ngắn, chú thích ngắn bằng tiếng Việt ở chỗ không hiển nhiên.
- Hàm tính toán cốt lõi (phân vị hiệu chuẩn, điểm Winkler, hồi quy hiệu ứng cố định, phân loại vị trí) viết thành hàm thuần, có phép thử. Chạy `python <script> --kiem` thì chỉ chạy phép thử, in đạt/không đạt, không đụng dữ liệu thật.
- Các `assert` mà đặc tả liệt kê là bắt buộc. Một `assert` hỏng thì dừng, không vòng qua.
- Chạy lại phải ra đúng cùng số (tất định). Nếu LightGBM nhiều luồng làm lệch, báo mức lệch.

## 10. Git

- Commit trước mỗi lượt chạy chính thức: `g2_<phần>_truoc_chay: <một dòng>`. Commit sau khi chạy xong: `g2_<phần>: <một dòng>`.
- Chỉ `git add` đúng file của mình. Không commit file lớn hơn 5 MB; không đụng file chưa theo dõi của người dùng (`reports/`, file `.docx`).
- Không sửa lịch sử, không `push`.

## 11. Khi nào phải dừng và báo

- Một `assert` của đặc tả hỏng.
- md5 đầu vào lệch (hàm `read_oof` báo).
- Thời gian chạy vượt 3 lần ước lượng của đặc tả.
- Gặp một "tiêu chí dừng sớm" của đặc tả.
- Kết quả trông quá tốt so với kỳ vọng ghi trong đặc tả (ví dụ R² tăng trên 0,02): coi là nghi rò rỉ, dừng và báo trước khi làm tiếp.
- Cần quyết định mà đặc tả không nêu.

## 12. Báo cáo lại sau mỗi phần

Một tin nhắn ngắn, theo thứ tự:
1. Đã chạy gì, mã commit trước và sau, thời gian máy.
2. Bảng số chính, chép từ nhật ký (không gõ lại từ trí nhớ).
3. Từng luật đặt trước: đạt hay không, kèm con số.
4. Các `assert` và phép thử: đạt hay không.
5. Chỗ làm khác đặc tả và lý do.
6. Điều bất thường thấy được nhưng chưa xử lý.

Không viết diễn giải ngoài các luật đặt trước. Không cập nhật `results_summary.md`; kiến trúc sư làm việc đó sau khi kiểm số.

# Bản đồ file của thế hệ 2 (mọi file tạo hoặc sửa từ 13/11 đến 16/11/2026)

Lập ngày 16/11/2026 từ `git diff --name-status 260adf1 HEAD` và danh sách file bị git bỏ qua. Không file nào bị di chuyển hay đổi tên. Đường dẫn tính từ thư mục gốc dự án.

Trạng thái: **xong** (không cần sửa nữa), **đóng băng** (không được sửa cho tới khi có điều kiện ghi kèm), **dang dở**, **chưa dùng** (đã viết, chưa chạy).

## 1. Tài liệu

| File | Vai trò | Nhánh | Trạng thái |
|---|---|---|---|
| `docs/w2/gen2/README_gen2.md` | Tài liệu bàn giao chính | Chung | Xong |
| `docs/w2/gen2/BAN_DO_FILE.md` | File này | Chung | Xong |
| `docs/w2/gen2/KHOI_DONG_LAI.md` | Hướng dẫn cho phiên làm việc kế tiếp | Chung | Xong |
| `docs/STATE.md` | Thêm mục 0 trỏ tới thư mục này | Chung | Sửa 16/11 |
| `PROTOCOL.md` | Quy ước đánh giá; thêm mục 2.4 (12/11) và **mục 7** (14/11) | Chung | Sửa; không sửa tiếp nếu chưa lập luận |
| `decision_log.md` | Sổ quyết định; thêm các mục 14/11 và 15/11 (điểm 1–79) | Chung | Chỉ ghi thêm |
| `results_summary.md` | Sổ số liệu; thêm mục Y (phép đo rẻ), Z (B1), AA (C đợt 1). **Chưa có mục cho B2 phần 1** | Chung | Thiếu B2 phần 1 |
| `docs/w2/design_gen2.md` | Bản thiết kế: chẩn đoán, 11 hướng, thiết kế A và B, phép đo rẻ, dàn ý báo cáo | Chung | Xong; chỗ nào khác đặc tả thì theo đặc tả |
| `docs/w2/specs/00_quy_uoc_chung.md` | Quy ước bắt buộc cho người viết code | Chung | Xong |
| `docs/w2/specs/B1_khoang_du_doan.md` | Đặc tả B1 | B1 | Xong, đã chạy |
| `docs/w2/specs/B2_do_kho.md` | Đặc tả B2 | B2 | Đang dùng |
| `docs/w2/specs/C_trong_don_vi.md` | Đặc tả C: sàn nhiễu, bộ phân loại, kiểm nhãn, hồi quy H3, lượt thử dự đoán | C | Đang dùng; phần C2.2 bước 4–6, C2.3, C2.4 chưa chạy |
| `docs/w2/specs/prompt_B1.md` | Prompt giao việc B1 | B1 | Đã dùng |
| `docs/w2/specs/prompt_B2.md` | Prompt giao việc B2 | B2 | Đang dùng (dừng ở điểm dừng 1) |
| `docs/w2/specs/prompt_C_dot1.md` | Prompt C đợt 1 | C | Đã dùng |
| `docs/w2/specs/prompt_C_mau_nhom_A.md` | Prompt rút thêm 45 tin nhóm A | C | Đã dùng |
| `docs/w2/specs/prompt_doc_mu_vi_tri.md` | Prompt cho phiên đọc mù 195 tin | C | Chưa chắc đã dùng (xem README mục 7) |

Chưa viết: prompt C đợt 2; đặc tả A; đặc tả DINOv3; đặc tả C3; prompt đọc mù 60 tin; đặc tả chấm tập kiểm tra cuối.

## 2. Code

| File | Vai trò | Nhánh | Trạng thái |
|---|---|---|---|
| `src/w2/g2_do_re.py` | Phép đo rẻ: phân rã sai số giữa/trong đoạn đường, hai lát cắt, đếm tài sản đổi giá | Phép đo rẻ | Xong |
| `src/w2/g2_b1_lib.py` | Hàm dùng chung của B: phân vị hiệu chuẩn, điểm Winkler, bootstrap, mật độ dữ liệu giá; có phép thử `--kiem` | B1, B2 | **Đóng băng** (B2 phụ thuộc) |
| `src/w2/g2_b1_xem_nhanh.py` | B1 bước 0: xem nhanh từ dự đoán đã lưu | B1 | Xong |
| `src/w2/g2_b1_sai_so_trong.py` | B1 bước 1: 31 lần học v6 để lấy sai số của tin học | B1 | Xong |
| `src/w2/g2_b1_khoang.py` | B1 bước 2–4: mô hình độ khó, hiệu chuẩn T0/U0/U1/U2, chỉ số, luật | B1 | **Đóng băng** |
| `src/w2/g2_b1_hinh.py` | Vẽ hình H2 | B1 | Xong |
| `src/w2/g2_b2_khoang.py` | B2 bước 0 và phần 1 (U3, U4) | B2 | Dang dở: phần 2–5 chưa viết |
| `src/w2/g2_c_vi_tri.py` | Bộ phân loại vị trí vi mô (6 luật, 5 ngoại lệ tên riêng); có `--kiem` | C | **Đóng băng cho tới khi chấm xong nhãn** |
| `src/w2/g2_c_vi_tri_mau.py` | Rút mẫu 150 tin đọc tay | C | Xong |
| `src/w2/g2_c_vi_tri_mau_A.py` | Rút thêm 45 tin nhóm A; ghi lại ba file đọc tay với 195 tin | C | Xong |
| `src/w2/g2_c_san_nhieu.py` | Sàn nhiễu: khử xu hướng tháng, W, L, U, luật N1–N3 | C | Xong; chạy lại nếu bộ phân loại bị sửa |

Chưa viết: `g2_c_vi_tri_kiem.py` (chấm nhãn), `g2_c_hedonic.py` (hồi quy H3), `g2_c_du_doan.py` (lượt thử dự đoán), `g2_b2_mau_doc.py`, `g2_b2_doc_cham.py`.

## 3. Kết quả nằm trong git

| File | Nội dung | Nhánh |
|---|---|---|
| `results/w2/log_g2_do_re.txt`; `g2_do_re_phan_ra.csv`, `g2_do_re_lat_cat.csv`, `g2_do_re_bang_cheo.csv`, `g2_do_re_doi_gia.csv` | Phép đo rẻ | Phép đo rẻ |
| `results/w2/log_g2_b1_xem_nhanh.txt`, `log_g2_b1_tai_lap.txt`, `log_g2_b1_sai_so_trong.txt`, `log_g2_b1_khoang.txt` | Nhật ký B1 | B1 |
| `results/w2/g2_b1_xem_nhanh.csv`, `g2_b1_phan_vi.csv`, `g2_b1_do_phu.csv`, `g2_b1_so_cap.csv`, `g2_b1_do_phu_nhom.csv`, `g2_b1_tu_dinh_gia.csv`, `g2_b1_luat.csv` | Bảng số B1 | B1 |
| `figures/fig_g2_b_do_phu.png`, `results/w2/fig_g2_b_do_phu.csv` | Hình H2 và số đã vẽ | B1 |
| `results/w2/log_g2_b2_khoang.txt`; `g2_b2_do_phu.csv`, `g2_b2_do_phu_nhom.csv`, `g2_b2_phan_vi.csv`, `g2_b2_so_cap.csv`, `g2_b2_tu_dinh_gia.csv`, `g2_b2_quan_trong.csv`, `g2_b2_luat.csv` | B2 phần 1 | B2 |
| `results/w2/log_g2_c_vi_tri.txt`; `g2_c_vi_tri_cheo_nha_dat.csv`, `g2_c_vi_tri_cheo_co_cu.csv`, `g2_c_vi_tri_kiet_nhom.csv`, `g2_c_vi_tri_don_vi_nhan_dang.csv`, `g2_c_vi_tri_luat.csv` | Độ phủ của bộ phân loại | C |
| `results/w2/log_g2_c_vi_tri_mau.txt`, `log_g2_c_vi_tri_mau_A.txt` | Nhật ký rút mẫu đọc tay | C |
| `results/w2/log_g2_c_san_nhieu.txt`; `g2_c_san_nhieu_tau.csv`, `g2_c_san_nhieu_W.csv`, `g2_c_san_nhieu_L.csv`, `g2_c_san_nhieu_U.csv`, `g2_c_san_nhieu_thanh_phan_cap.csv`, `g2_c_san_nhieu_ket_luan.csv` | Sàn nhiễu. **Con số 73% trong các file này không dùng** | C |
| `results/w2/audit/g2_vi_tri_doc.txt` | 195 tin để đọc (id, tiêu đề, mô tả) | C |
| `results/w2/audit/g2_vi_tri_nhan.csv` | **195 nhãn đã điền; chưa chấm; nguồn gốc chưa chắc** | C |
| `results/w2/audit/g2_vi_tri_khoa.csv` | Kết quả của bộ phân loại cho 195 tin. **Người gán nhãn không được mở** | C |
| `results/w2/oof_g2/*.parquet.json` | md5 đầu vào và mã commit lúc ghi của bốn file parquet dưới đây | B1, B2, C |

## 4. Kết quả KHÔNG nằm trong git (bị `.gitignore` bỏ qua vì là parquet)

Mất các file này thì phải chạy lại script tương ứng. md5 tính ngày 16/11/2026.

| File | Dung lượng | md5 | Tạo bởi | Chạy lại mất |
|---|---:|---|---|---|
| `results/w2/oof_g2/b1_sai_so_trong.parquet` | 4,8 MB | `77872ca0e28153f9071a9888aefb6a01` | `src/w2/g2_b1_sai_so_trong.py` | khoảng 7 phút |
| `results/w2/oof_g2/b1_khoang.parquet` | 5,2 MB | `bbf21d73edb4eb1b1253ac38d1ccc1ca` | `src/w2/g2_b1_khoang.py` | khoảng 1 phút |
| `results/w2/oof_g2/b2_khoang.parquet` | 4,4 MB | `494398a94689fbe4b0449dd169b8f900` | `src/w2/g2_b2_khoang.py` | khoảng 2 phút |
| `results/w2/oof_g2/c_san_nhieu_cap.parquet` | 0,3 MB | `bd537cf0af0f62c60c55ffbd9cc0a141` | `src/w2/g2_c_san_nhieu.py` | dưới 1 phút |
| `data/interim/vi_tri_vi_mo_p1.parquet` | 0,7 MB | `08daab70af95c004ab40c5be898fec06` | `src/w2/g2_c_vi_tri.py` | dưới 1 phút |

Hai file đầu vào mà mọi kết quả trên phụ thuộc (có từ tuần 2, không đổi):

| File | md5 |
|---|---|
| `data/processed/df_scope_p1.parquet` | `0028bac9c33c79cef81b40871f2d728a` |
| `results/w2/folds_p1.parquet` | `c81f8c0cf0d4055866bb14169f6cf4e3` |

Các file dữ liệu và dự đoán khác của tuần 2 (`results/w2/oof_p1/*.parquet`, `data/interim/*.parquet`, `data/external/`…) cũng không nằm trong git; md5 của chúng ở `results/w2/manifest_p1.csv`, lập từ tuần 2.

## 5. File của người dùng chưa nằm trong git, không ai đụng tới

- `archive/bao_cao_ban_cu/VSF_12-11-2026-Week02_LeVietHoang_5.docx` (thư mục gốc)
- `reports/w1/VSF_08-11-2026-Week01_LeVietHoang_v2.docx`, `reports/VSF_12-11-2026-Week02_LeVietHoang_5.docx`

# Kế hoạch dọn dẹp và tái cấu trúc kho (02/12/2026)

**Trạng thái: chờ duyệt. Chưa chuyển, chưa xóa file nào.**

## Nguyên tắc
1. **Chỉ chuyển, không xóa.** File thừa chuyển vào `archive/`. Riêng file sinh lại được, như `__pycache__`, thì mới bỏ.
2. **Có điểm quay lại:** commit toàn bộ trạng thái hiện tại trước khi đụng vào bất cứ thứ gì.
3. **Ghi lại mọi lần chuyển:** mỗi file chuyển chỗ có một dòng trong `PATH_MAP.csv`, giống lần sắp xếp ngày 22/11.
4. **Không đụng vào:**
   - `W2/eval/lockbox_ids.csv` và `data/lockbox/`;
   - `results/w2/registry.csv` (chỉ được ghi thêm);
   - tên các file OOF;
   - nội dung `decision_log.md` và các báo cáo đã nộp.
5. **Kiểm sau từng bước:** chạy lại phép kiểm app, biên dịch các script, và kiểm không còn đường dẫn cũ.

## Hiện trạng (khảo sát 02/12)
- **Thư mục theo tuần không khớp tuần báo cáo:**
  - `src/w4` (22–26/11) và `src/w6` (25–28/11) đều là việc của báo cáo tuần 4. Tên "w6" là theo kế hoạch 6 giai đoạn cũ ("tập kiểm tra chấm ở tuần 6").
  - `vin`, `kaggle` (29–30/11) và `experiments/khai_pha` cũng thuộc tuần 4, nhưng đặt tên theo chủ đề.
- **w6 nằm ở 4 cây thư mục:** `src/w6` (66 file), `results/w6` (250 file), `docs/w6` (9 file), `cache/w6` (479 file). Có 69 file code nhắc đường dẫn `w6/`, trong đó có app (`poc/`): app đọc `cache/w6/tap_khoa`, `results/w6/tap_khoa`, `results/w6/poc`. Ngoài ra `results/w2/oof_p1` có 44 file OOF tên bắt đầu bằng `w6_`, đã ghi trong registry.
- **File rời ở thư mục gốc:**
  - `New Text Document (2).txt`: một đoạn trả lời của phiên AI dán ra.
  - `VN-real-estate-Apr-Sept-2025.csv` (220 MB, 30/11): md5 khác bản đang dùng `data/external/kaggle_vn/` (29/11, ít hơn 262 byte).
- **File rời ở `cache/`:** 15 file log chạy (`w6_*.txt`) và 2 file `thua_lan1*.csv`.
- **File theo dõi đã cũ:** `PROGRESS.md`, `docs/STATE.md`, `docs/CONTEXT.md` dừng ở 22/11; `CAU_TRUC.md` dừng ở 27/11.
- **Bản nháp trộn lẫn bản dùng thật:**
  - `reports/final/slide/`: kịch bản nháp 2, 3, 4; slide cũ `SLIDE_BAO_CAO_CUOI.*`; các file làm việc.
  - `reports/final/`: Word nháp 2 và nháp 5.
- **Chưa commit:** khoảng 60 file (slide, hình báo cáo tuần 4, `docs/w4/BAO_CAO_TUAN4*.md`, 2 file json OOF, `src/tools/theo_doi_bao_cao.py`, `docs/vin/PROMPT_KIEM_OSM_DT.md`). Có 2 file đang sửa dở: `docs/w6/GIAO_THUC_OSM_ANH.md` và bản .docx đi kèm.

## Quyết định cần duyệt

### Q1. Xử lý w6

| Phương án | Làm gì | Ưu | Nhược |
|---|---|---|---|
| **A. Gộp w6 vào w4 (khuyên dùng)** | Chuyển cả 4 cây `w6` vào `w4`. Sửa `w6/` thành `w4/` trong 69 file code. | "w4 = mọi việc của báo cáo tuần 4", khớp với báo cáo; để trống `w5` cho tuần 5 thật. Không trùng tên file, trừ `cache/w4/hcm` và `cache/w6/hcm` (tên file bên trong không trùng, gộp được). | Phải sửa đường dẫn và chạy lại phép kiểm app. |
| B. Đổi tên w6 thành `final` | Như A, nhưng đặt tên `final`. | Đúng ý "giai đoạn cuối". | Trùng nghĩa với `reports/final`. w6 có cả văn bản 7e, Hà Nội, chung cư, không chỉ phần chấm cuối. Làm thêm việc sau đó thì tên "final" sai. |
| C. Đổi tên w6 thành `w5` | | | Sai tuần (việc 25–28/11 thuộc báo cáo tuần 4), và chiếm chỗ của tuần 5 thật. |
| D. Giữ nguyên | Chỉ thêm bảng chỉ mục (mục 3). | Không có rủi ro. | Vẫn khó hiểu vì sao có w6 mà không có w5. |

Với A, B hoặc C, mấy thứ sau **không đổi**:
- tên 44 file OOF `w6_*` và các dòng registry: đây là mã định danh, không phải đường dẫn;
- `decision_log.md` và các báo cáo đã nộp: là lịch sử, tra ngược bằng `PATH_MAP.csv`.

Sẽ cập nhật đường dẫn trong các file dùng để tra cứu: `results/CHI_MUC_PHEP_THU.md` (30 chỗ), `results_summary.md` (34 chỗ), `CAU_TRUC.md`, và `SLIDE_TONG_KET.tex` nếu có đường dẫn liên quan.

### Q2. File Kaggle ở thư mục gốc
Bản ở gốc mới hơn và khác md5 với bản trong `data/external/kaggle_vn/`. Mọi kết quả đã chạy trên bản trong `data/external/`.
- **Khuyên:** chuyển bản ở gốc vào `data/external/kaggle_vn/` với tên `VN-real-estate-Apr-Sept-2025_ban_30-11.csv`, ghi chú "chưa dùng".
- Nếu anh biết bản này là gì (tải lại? bản cập nhật?) thì cho tôi biết để ghi đúng.

### Q3. Ai thực hiện
- **Khuyên:** phiên LLM trên máy anh làm theo file này. Git trên máy anh không bị khóa như trên máy ảo, và chạy được phép kiểm app.
- Tôi kiểm lại sau khi làm xong.

## Các bước (sau khi duyệt)

**B0. Mốc an toàn**
- Commit các file chưa commit ở mục Hiện trạng (trừ dữ liệu và .docx đã bị `.gitignore`). Riêng 2 file `docs/w6/GIAO_THUC_OSM_ANH*` đang sửa: hỏi anh trước khi commit.
- Ghi lại hash commit làm mốc quay lại.

**B1. Thư mục gốc**
- `New Text Document (2).txt` → `archive/tam/`.
- File Kaggle ở gốc → theo Q2.
- Gốc chỉ còn: quy ước dự án, `PROTOCOL.md`, `decision_log.md`, `results_summary.md`, `CAU_TRUC.md`, `PATH_MAP.csv`, `LUONG_VIEC.md` (mới), `.gitignore`.
- `PROGRESS.md` (cũ từ 22/11) → `archive/old/`. Thay bằng `LUONG_VIEC.md` và `docs/STATE.md` đã cập nhật.

**B2. w6 (nếu chọn A)**
- Dùng `git mv` cho file có trong git, `mv` thường cho `cache/` (không nằm trong git).
- `cache/w6/hcm/*` → `cache/w4/hcm/` (không trùng tên file).
- Sửa đường dẫn trong `src/`, `poc/`, `experiments/`, `figures/*.py`, `reports/final/slide/*.tex|*.py` bằng script có in danh sách thay đổi. Script lưu ở `src/tools/sap_xep_0212.py`, giống `sap_xep_2211.py`.
- Thêm vào `PATH_MAP.csv` mọi đường dẫn cũ → mới.

**B3. `cache/`**
- 15 file log `w6_*.txt` ở gốc `cache/` → `cache/w4/nhat_ky_chay/`.
- `thua_lan1*.csv` → `cache/w4/thua/`.

**B4. `reports/`**
- `reports/final/slide/`:
  - **Giữ:** `SLIDE_TONG_KET.tex|pdf`, `SLIDE_TONG_KET_ghichu.tex|pdf`, `preamble.tex`, `hinh/`, `ve_hinh_slide.py`, `loi_thoai.py`, `KICH_BAN_SLIDE_nhap5.md` (bản hiện hành; `loi_thoai.py` đọc file này nên giữ tên).
  - → `reports/final/slide/lam_viec/`: `KICH_BAN_SLIDE.md` (nháp 2), `_nhap3`, `_nhap4`, `DANH_SACH_SUA_nhap3.md`, `KHO_NOI_DUNG.md`, `PROMPT_SLIDE_TONG_KET.md`.
  - → `archive/bao_cao_ban_cu/`: `SLIDE_BAO_CAO_CUOI.tex|pdf` (slide cũ 27/11).
- `reports/final/`: `BaoCao_Cuoi_LeVietHoang_nhap2.docx` → `archive/bao_cao_ban_cu/`. Giữ `nhap5` và `BAO_CAO_CUOI.md`.
- `reports/w1–w4`: giữ nguyên (đã gọn).

**B5. `figures/`**
- Giữ nguyên chỗ, vì slide và các script vẽ đang trỏ tới `figures/bao_cao_w4/...`.
- `figures/bao_cao_w4/H1–H7` (còn thuật ngữ cũ): giữ làm lịch sử, thêm một dòng ghi chú trong `figures/bao_cao_w4/doc_hinh_w4.md`.
- Hình mới từ tuần 5 trở đi đặt trong `figures/<mã luồng>/`.

**B6. File theo dõi**
- Cập nhật `CAU_TRUC.md` theo cấu trúc mới.
- Tạo `LUONG_VIEC.md` (mục 3).
- Cập nhật `docs/STATE.md`: trạng thái 02/12.

**B7. Kiểm**
1. `grep` không còn `w6/` trong code; còn thì phải có lý do: tên OOF, chuỗi lịch sử.
2. `python -m py_compile` toàn bộ `src/`, `poc/`, `experiments/`.
3. App: chạy `poc/kiem_chu.py` (34/34), `poc/kiem_khoang.py` (16/16), `poc/kiem_khop.py`, `poc/kiem_muc_nen.py` (3/3).
4. Chạy lại một script đọc dữ liệu (`src/w4/kiem_khoa_cao_hon_cv.py`, sau khi chuyển). So log mới với log cũ: các số phải trùng.
5. Biên dịch lại `SLIDE_TONG_KET.tex`; vẫn 75 trang.
6. `git status` sạch; commit "sắp xếp 02/12" kèm `PATH_MAP.csv`.

**Quay lại nếu hỏng:** `git reset --hard <mốc B0>` cho phần có trong git. Phần trong `cache/` chuyển ngược lại theo `PATH_MAP.csv`.

## Mục 3. Thiết kế để làm thêm việc sau này

**Luồng việc (stream).** Mỗi phần việc có một mã ngắn, và dùng **cùng mã** ở mọi cây thư mục:

```
src/<mã>/      results/<mã>/      docs/<mã>/      cache/<mã>/      figures/<mã>/
```

- **Luồng chính theo tuần báo cáo:** `w1`, `w2`, `w3`, `w4`; tuần sau là `w5`, `w6`…
- **Luồng theo chủ đề** (kéo dài nhiều tuần hoặc tách riêng): `vin`, `kaggle`, `poc`, `khai_pha`. Tuần 5 nếu có chủ đề riêng (ví dụ dữ liệu giá giao dịch) thì mở mã mới, ví dụ `gd`.
- Thư viện dùng chung vẫn để ở `src/lib/`.

**`LUONG_VIEC.md` ở thư mục gốc:** một bảng duy nhất để theo dõi.

| Mã | Nội dung | Thời gian | Báo cáo | Trạng thái | Đầu mối (spec, log chính, báo cáo) |
|---|---|---|---|---|---|
| w1 | phạm vi, phễu, đơn vị | 29/10–06/11 | tuần 1 | đóng | … |
| … | | | | | |
| w4 | vị trí, văn bản, 3 thành phố, chấm tập kiểm tra cuối | 22–29/11 | tuần 4 | đóng | … |
| vin | căn hộ chủ đầu tư V | 29–30/11 | tuần 4 | đóng | … |
| w5 | (chưa định) | | tuần 5 | mở | |

**Mở một luồng mới: 5 bước**
1. Thêm một dòng vào `LUONG_VIEC.md` (trạng thái "mở").
2. Tạo các thư mục `<mã>` cần dùng.
3. Viết spec ở `docs/<mã>/`, khai báo phép thử trong `decision_log.md` trước khi chạy.
4. Thêm một dòng vào `results/CHI_MUC_PHEP_THU.md` cho mỗi phép thử.
5. Khi đóng luồng: ghi số vào `results_summary.md`, cập nhật `docs/STATE.md`, đổi trạng thái sang "đóng".

**Quy ước không đổi:** chạy script từ thư mục gốc; `cache/` và dữ liệu lớn không vào git; báo cáo đã nộp không sửa.

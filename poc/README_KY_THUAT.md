# PoC định giá: ghi chú kỹ thuật

Đặc tả: `docs/app/SPEC_POC.md`. Khai báo và kết quả: `decision_log.md` điểm 400–401, `results_summary.md`, `poc/BAO_CAO_DEM.md`.

## Kiến trúc

```
poc/app.py         giao diện Streamlit, 4 màn
poc/giao_tiep.py   lớp giao tiếp: du_doan(nhap, tp) là hàm DUY NHẤT gọi lõi; cảnh báo; đọc bảng đã xuất
                   NGUON = "that" (lõi thật) | "gia" (dữ liệu giả poc/data_gia/, chỉ để thử giao diện)
poc/lib_poc.py     lõi: đường tính đặc trưng cho MỘT tin → dự đoán, SHAP theo nhóm, cụm từ
poc/xuat_du_lieu.py, poc/xuat_tp.py   dựng dữ liệu cần cho lõi (chỉ từ phần CV) → poc/data/, poc/data_hcm/, poc/data_hn/ (ngoài git)
poc/kiem_khop.py, poc/kiem_tp.py, poc/kiem_ben.py   phép kiểm khớp, độ bền, app headless
poc/kiem_khoang.py, poc/kiem_chu.py   khoảng 90% (điểm 404); câu chữ giao diện, K0a × 3, quét chữ cấm (điểm 410)
poc/chay_hoi_quy.py                   kiểm hồi quy một lượt, có điểm lưu (điểm 407–408; chế độ rut_gon)
poc/chay_dem.py    runner: hàng chờ, điểm lưu (poc/trang_thai/*.xong), nhường RAM, thử lại 3 lần
poc/giam_sat.py    giám sát: 5 phút một vòng; khởi động lại runner hoặc nhúng Hà Nội nếu chết khi chưa xong; giữ máy không ngủ
```

**Mô hình.** Dùng nguyên bản đã chấm tập khóa (`cache/w4/tap_khoa/`), md5 được kiểm khi nạp. Không học lại.

| Thành phố | Mô hình | Số cột vào |
|---|---|---|
| Đà Nẵng | v8 | 131 |
| TP. HCM | h8s | 74 |
| Hà Nội | hn_7e | 42 |

**Dựng lại tất định từ phần CV** (thứ chưa lưu lúc chấm):
- **Bộ mã hóa mức giá khu vực:** `LocationEncoder` học trên toàn phần CV, lưu dạng JSON.
- **PCA vector câu** (Đà Nẵng, TP. HCM): `PCA(32, random_state=42)`, bộ giải `covariance_eigh`, lưu bằng pickle.
  - Khi dự đoán một tin, vector được lặp thành lô 64 dòng rồi mới tính PCA.
  - Lý do: lô dưới 48 dòng làm BLAS đi nhánh khác lúc chấm, PCA lệch khoảng 1e-6 và có tin bị đổi nhánh cây (`poc/GHI_CHU_DEM.md` mục 1 và 6).
- **Bảng tra đoạn đường:**
  - Đà Nẵng: gộp từ bảng mỗi tin đã dùng lúc chấm (tọa độ, 53 cột OSM).
  - TP. HCM, Hà Nội: mọi cặp (quận, phường, đường) của `df_scope`.

## Đường tính một tin (`lib_poc.du_doan_mot_tin(r, vec, nhung, tp)`)

Đầu vào `r` có cùng lược đồ với một dòng thô của `df_scope`, không có giá.

1. **Định vị.**
   - Đà Nẵng: `norm_key(tên đường)` và phường → `units_match_p1` → tọa độ và OSM của đơn vị, hoặc của phường nếu chỉ định vị được tới phường.
   - TP. HCM, Hà Nội: chuẩn hóa quận/phường bằng đoạn mã nguyên văn của `hcm_pham_vi.py`/`hn_pham_vi.py`, rồi dựng đơn vị `khóa đường|quận|phường`.
   - Đoạn đường không có trong dữ liệu thì từ chối.
2. **Đặc trưng bảng.** `regex_extract` cộng đoạn `RANGE`/`x10`/`merge` lấy nguyên văn từ `p1_tab_features.py` (bằng `exec`, có chốt md5). Thứ tự hợp nhất: cột gốc trước, regex sau.
3. **Mức giá khu vực.** Gọi `LocationEncoder.transform` của `eval_lib` với trạng thái đã lưu.
4. **Ba dạng văn bản.**
   - `rex.norm_text`: dùng cho regex.
   - `che(tiêu đề + " . " + mô tả)`: dùng cho nhúng câu.
   - Bản đã che, chuẩn NFC, chữ thường: dùng cho TF-IDF + Ridge và cho 15 cột điều chế (`w6_7e_lib.dieu_che`).
5. **Điểm Ridge.** Đếm cụm từ theo từ vựng đã lưu (như `w6_tfidf_nhanh.dem`), rồi `TfidfTransformer` với `idf` đã lưu.
   - Đà Nẵng: chuẩn hóa l2 trong bước TF-IDF.
   - TP. HCM, Hà Nội: tính TF-IDF không chuẩn hóa, rồi mới chuẩn hóa l2 (như `kc(giu_cot=…)`).
   - Cuối cùng nhân với hệ số Ridge.
6. **Ráp cột.** Ráp đúng thứ tự `booster.feature_name()` và kiểu số của ma trận đã lưu. Biến phân loại lấy danh mục từ `booster.pandas_categorical`.
7. **Dự đoán.** Gọi LightGBM `predict`; SHAP lấy bằng `predict(pred_contrib=True)` rồi gộp theo nhóm. Khoảng 90% = dự đoán + hằng số trên thang ln, đọc từ `khoang.json` theo khóa `TP_CFG[tp]["khoang"]`: Đà Nẵng U0 (−0,3748 / +0,4019, điểm 381); TP. HCM h8s −0,4585 / +0,4531, Hà Nội hn_7e −0,4165 / +0,4241 (phân vị phần dư OOF s42, điểm 404).
7b. **So với khu vực** (điểm 423; không thuộc đường dự đoán, `lib_poc.py` không đổi): `poc/xuat_muc_nen.py` xuất `muc_nen_khu_vuc.parquet` (theo cấp `phuong_loai`, `phuong_nhom`, `quan_nhom`: p10/p50/p90 giá rao phần CV; trung bình ln giá đoán `f_tb` và SHAP theo nhóm `phi_tb|<nhóm>` trên tin tập khóa, từ dự đoán và ma trận đã lưu lúc chấm) và `muc_nen_thang.parquet` (trung vị theo tháng, phần CV). `giao_tiep.so_voi_khu_vuc` chọn cấp đầu tiên có ≥ 30 tin ở cả hai nguồn; phép tách y − f̄ = Σ(φ − φ̄) được assert ≤ 1e-6. Ô giá rao chỉ dùng ở hàm này.
8. **Giao diện** (điểm 410): chữ trên màn không dùng tên nội bộ (`giao_tiep.TEN_MO_HINH`), số qua `giao_tiep.so` (kiểu Việt Nam); lý do từ chối của lõi dịch ở `giao_tiep.tu_choi_hien`; ngoại lệ bắt ở cuối `app.py` → `giao_tiep.cau_loi` (câu bắt đầu bằng `LOI_APP`; traceback in ra cửa sổ lệnh). Phép kiểm app (`kiem_ben.chay_app`, `kiem_khoang.py`, `kiem_chu.py`) coi câu `LOI_APP` là KHÔNG ĐẠT.

## Kiểm khớp

Đáp án là ma trận đặc trưng và dự đoán tập khóa đã lưu lúc chấm. Không đọc y của tập khóa.

| Phép | Nội dung |
|---|---|
| K1 | Mô hình nạp từ file dự đoán lại đúng ma trận đã lưu |
| K2 | Từng khối cột tính từ dữ liệu thô so với ma trận đã lưu và các bảng trung gian |
| K4 | Bộ mã hóa học lại khớp bản đã lưu |
| K0a | Đầu-cuối một tin, dùng vector câu đã lưu, lệch ≤ 1e-6 |
| Toàn bộ | Mọi tin tập khóa qua đường một tin, lệch ≤ 1e-6 |
| K0b | Nhúng lại từng tin: lệch ≤ 0,001 ở ≥ 99% số tin và ≤ 0,01 ở mọi tin |
| Độ bền | 300 tin giả ở giá trị biên cho mỗi thành phố |
| App | AppTest headless mọi màn |

Kết quả: `poc/BAO_CAO_DEM.md`.

## Tái lập

Chạy từ thư mục gốc bằng `C:\Users\ADMIN\miniconda3\python.exe` (Python 3.13, sklearn 1.8.0, lightgbm 4.7.0; phiên bản được kiểm khi nạp).

1. Dựng dữ liệu:
   - `python poc/xuat_du_lieu.py`
   - `python poc/xuat_tp.py hcm`
   - `python poc/xuat_tp.py hn`
   - `python poc/xuat_muc_nen.py` (bảng so với khu vực, cả 3 thành phố; TP. HCM và Hà Nội tính SHAP tập khóa, khoảng 20–30 phút mỗi thành phố)
2. Chạy kiểm: `python poc/chay_dem.py`. Muốn chạy lại một bước thì xóa `poc/trang_thai/<bước>*.xong` và `runner.hoan_tat` của bước đó.
3. Chạy giám sát tách khỏi phiên: xem `poc/CHAY_DEM.md`.

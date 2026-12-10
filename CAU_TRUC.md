# Cấu trúc thư mục dự án

**Cập nhật 02/12/2026:** thư mục `w6` (cả src, results, docs, cache) đã gộp vào `w4`; các luồng việc theo mã ở `LUONG_VIEC.md`; nháp của slide ở `reports/final/slide/lam_viec/`. Đường dẫn cũ → mới: `PATH_MAP.csv`. Tên file OOF `w6_*` và registry giữ nguyên.

Sắp xếp lại ngày 22/11/2026. Mọi file đã chuyển được ghi trong `PATH_MAP.csv` (đường dẫn cũ → mới, lý do, có trong git hay không).
- Báo cáo đã nộp, log cũ và các dòng cũ của sổ kết quả vẫn ghi đường dẫn cũ. Muốn tra ngược thì dùng `PATH_MAP.csv`.
- Mọi script **chạy từ thư mục gốc**, ví dụ `python src/w3/t11b_phan_ra.py`.
- Chạy bằng `C:\Users\ADMIN\miniconda3\python.exe` (Python 3.13); `python` mặc định của máy là 3.11, không chạy được code w4. Đặt `PYTHONIOENCODING=utf-8` để in tiếng Việt.

```
.
├── quy ước dự án, PROTOCOL.md, PROGRESS.md      quy ước làm việc, giao thức đánh giá, tiến độ
├── decision_log.md                          nhật ký quyết định (khai báo TRƯỚC khi chạy mọi phép thử)
├── results_summary.md                       số liệu chính theo mục
├── CAU_TRUC.md, PATH_MAP.csv                file này; bảng đường dẫn cũ → mới
├── data/                                    dữ liệu theo giai đoạn (file lớn không vào git)
│   ├── raw/                                 thô: danang_raw.parquet
│   ├── external/                            tải từ ngoài: osm/, sentinel2/, dem/, kontur/, hdx/, weights/  (không vào git)
│   ├── reference/                           bảng tra lập tay (quy đổi phường)
│   ├── labels/                              nhãn và mẫu gán tay; labels/w3/: T4, T7
│   ├── interim/                             bảng trung gian: vị trí, OSM, đặc trưng bảng, hình học đơn vị, sat/ (ảnh)
│   └── processed/                           dùng cho mô hình: df_scope_p1.parquet (tầng 1), df_scope_nodedup.parquet (tuần 1)
├── src/                                     code
│   ├── lib/                                 thư viện chung: eval_lib, features, p1_lib, p1_model_lib, regex_extract, street_norm
│   ├── w1/ w2/ w3/ w4/                      script theo tuần (w2/audit/: script rà soát tay)
│   └── tools/                               công cụ quản trị kho (sap_xep_2211.py: lần sắp xếp này)
├── results/                                 kết quả theo tuần
│   ├── CHI_MUC_PHEP_THU.md                  TRA THEO MÃ PHÉP THỬ (v0–v6, M1–M6, D1–D2, T0–T11b, 2a…)
│   ├── w1/                                  phễu và số tuần 1
│   ├── w2/                                  log_*.txt, bảng *.csv, registry.csv, manifest_p1.csv, oof_p1/, oof_g2/, audit/, do_hcm_hn/
│   ├── w3/                                  log_t*.txt, t*.csv, hinh_w3_*.csv, hinh_tuan3.md
│   └── w4/
├── figures/                                 mọi hình PNG (fig_<tuần hoặc giai đoạn>_<tên>.png)
├── docs/                                    tài liệu: STATE.md, CONTEXT.md; w2/ (gen2/, specs/ đóng băng), w3/ (sổ việc, phụ lục A), w4/ (spec)
├── poc/                                     PoC định giá chạy cục bộ (spec docs/app/SPEC_POC.md); poc/data/ ngoài git
├── reports/                                 báo cáo đã nộp theo tuần, w1/ w2/ w3/ (không vào git, KHÔNG sửa)
├── cache/                                   bộ nhớ đệm và file chỉ dùng cục bộ, gồm dẫn xuất từ ảnh 0,6 m (không vào git)
├── archive/                                 file cũ, tạm, trùng; không dùng cho kết quả mới, không xóa
└── W2/eval/lockbox_ids.csv                  TẬP KIỂM TRA CUỐI: giữ nguyên chỗ cũ (xem dưới)
```

## Ghi chú về md5

`results/w2/manifest_p1.csv` vẫn ghi md5 cũ của các script. Md5 của script `src/**/*.py` đổi do commit `5ba4647` (sắp xếp thư mục), commit này chỉ sửa đường dẫn. Md5 của file dữ liệu không đổi.

## Tập kiểm tra cuối

- `W2/eval/lockbox_ids.csv` **giữ nguyên đường dẫn**. Không mở, không đọc nội dung, không chuyển. Thư mục `W2/` chỉ còn file này.
- Code đọc danh sách mã tin này chỉ để loại các tin đó khỏi phần CV, như trước khi sắp xếp.
- Tập này chỉ được chấm ở tuần 6.

## Dữ liệu không nằm trong kho

- Bộ dữ liệu gốc toàn quốc: bộ nhớ đệm Hugging Face của máy (`~/.cache/huggingface/hub/datasets--tinixai--vietnam-real-estates`). Không chuyển, không sửa.
- Bộ ảnh 0,6 m được cung cấp: chỉ dùng cục bộ, đường dẫn ghi trong `src/w3/t9_*.py`.
  - Không bao giờ đưa ảnh, ô ảnh hay hình chứa ảnh vào git hay ra ngoài.
  - Dẫn xuất từ bộ ảnh này nằm trong `cache/w3/`.

## Quy ước đặt file mới

| Loại | Đặt ở | Tên |
|---|---|---|
| Script của phép thử hoặc phép đo tuần N | `src/wN/` | `<mã>_<tên>.py`, ví dụ `t11b_phan_ra.py`, `w4_2a_thang_vi_tri.py` |
| Hàm dùng ở nhiều tuần | `src/lib/` | Import bằng `sys.path.insert(0, "src/lib")` |
| Log, bảng số | `results/wN/` | `log_<mã>.txt`, `<mã>_*.csv` |
| Dự đoán ngoài fold | `results/w2/oof_p1/` | Do `save_run` ghi; một dòng trong `results/w2/registry.csv` (**chỉ ghi thêm**) |
| Hình | `figures/` | `fig_wN_<mã>_<tên>.png` |
| Spec, sổ việc, tư liệu | `docs/wN/` | |
| Dữ liệu trung gian | `data/interim/` | Hậu tố `_p1` nếu dựng trên `df_scope_p1` |
| Nhãn tay | `data/labels/wN/` | |
| Bộ nhớ đệm, file chỉ dùng cục bộ | `cache/wN/` | |
| File tạm | thư mục tạm ngoài kho; nếu cần giữ: `archive/tam/` | |
| Báo cáo đã nộp | `reports/wN/` | |

Mỗi phép thử mới:
1. Khai báo trong `decision_log.md` **trước khi chạy**.
2. Thêm một dòng vào `results/CHI_MUC_PHEP_THU.md`.
3. Sau khi chạy, ghi số vào `results_summary.md`.

Không đặt file mới ở thư mục gốc hay trong `W2/`.

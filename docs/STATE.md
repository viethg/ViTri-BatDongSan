# Trạng thái dự án (07/12/2026)

Đọc `HANDOFF.md` (việc đang dở, 04/12) và file này trước, rồi `docs/BAN_GIAO_KIEN_TRUC.md` (vai trò điều phối, phong cách báo cáo, việc mở, câu hỏi phản biện đã trả lời). Bản cũ (bàn giao sau tuần 1, viết 11/11) đã chuyển sang `archive/old/STATE_1111.md`.

## Đề tài và vị trí hiện tại
- **Đề tài:** Phân tích ảnh hưởng của vị trí đến giá bất động sản và xây dựng mô hình học máy định giá.
- **Dữ liệu:** tin rao, mục tiêu là ln(giá/m²).
  - Chính: nhà đất Đà Nẵng, 51.511 tin.
  - Mở rộng: nhà đất TP. HCM, nhà đất Hà Nội, chung cư Đà Nẵng, căn hộ chủ đầu tư V, và bộ tin rao TP. HCM có tọa độ từng tin (Kaggle).
- **Đã xong:** báo cáo tuần 1–4. Tập kiểm tra cuối đã mở một lần: 26/11 với nhà đất, 29/11 với căn hộ V và bộ Kaggle. **Sau khi mở không đổi mô hình nào nữa.** Mọi phân tích làm sau mốc này đều ghi rõ là phân tích sau.
- **Slide tổng kết (đã xong):** bản hiện hành `reports/final/slide/SLIDE_TONG_KET_ngan_v6.pdf` (nguồn `SLIDE_TONG_KET_ngan_v6.tex`, sửa tay); bản dài `SLIDE_TONG_KET.tex` và bản lời thoại `_ghichu` chưa theo quy ước trình bày mới.
- **Slide trình bày cuối 08/12 (bản mới nhất):** `reports/final/slide/SLIDE_v16.pdf` (nguồn `SLIDE_v16.tex`; bản có ghi chú `SLIDE_v16_ghichu.pdf`; ghi chú người nói `docs/geo/loi_noi_v16.md`; câu hỏi phản biện `docs/geo/CAU_HOI_PHAN_BIEN_v15.md`). Bốn kết luận: vị trí càng chi tiết sai số càng giảm (Đà Nẵng 41% → 18%; mô hình cuối 11–15% trên tập test); tọa độ và tiện ích OSM giúp nhiều nhất ở phường chưa có tin rao (Đà Nẵng 31% → 16%), thêm ảnh vệ tinh không giảm thêm; 84–90% sai số của mô hình cuối là giữa các BĐS cùng đơn vị; tọa độ từng BĐS giảm sai số 31,6% → 25,8% trên bộ thứ hai, lệch tới 50 m vẫn giữ 85%. Cách sửa tiếp: `docs/geo/BAN_GIAO_SUA_SLIDE.md`. (Dòng cũ 07/12: Đang làm (07/12): slide chốt `reports/final/slide/SLIDE_v7_2.pdf` cho buổi trình bày cuối 08/12; kết quả chính: pipeline vị trí cấp căn, tập kiểm tra cuối mới 17 tỉnh, MdAPE 31,6 → 25,8% (decision_log điểm 471–482). Trước đó — Đang làm (06/12): luồng `geo` (ưu tiên 1, điểm 444–452) xong geo_a–h, số chính ở `results_summary.md` mục "Luồng geo"; tiếp theo slide cho thứ 3 (08/12). vin2 dừng 05/12 (điểm 444).)
- **Đang làm (05/12):** tuần 5 (`w5`), phân tích nghiệp vụ có kiểm định trên chung cư Hà Nội + TP. HCM. Đợt 1 + đợt 2 xong (commit `c60ced51`, `decision_log.md` điểm 431–440); bảng hiệu ứng nháp `docs/w5/KET_QUA_NGHIEP_VU_W5.md`. Còn: báo cáo tuần 5 + slide; tùy chọn D2 (căn hộ V riêng), C1 (chỉ số giá theo tháng). Để tuần sau: Đà Nẵng, Bước 6.

## Mô hình cuối và con số chính (tập kiểm tra cuối)

| Thị trường | Mô hình | R² | MdAPE | Ghi chú |
|---|---|---|---|---|
| Nhà đất Đà Nẵng | v8 | 0,898 | 11,2% | Phần CV: 0,865 / 12,8% |
| Nhà đất TP. HCM | h8s | 0,849 | 14,9% | |
| Nhà đất Hà Nội | hn_7e | 0,828 | 14,5% | |
| Chung cư Đà Nẵng | c3 | 0,506 | | Khó nhất khi dự án mới |
| Căn hộ chủ đầu tư V | c3 (OSM phân khu) | | 13,3% | Đại đô thị đã có tin: 11,2%; chưa có: 17,2% |

- **v8:** đặc trưng căn nhà, mức giá khu vực (target encoding trong fold), tọa độ, OSM, vector câu (PCA 32), điểm Ridge trên TF-IDF của mô tả đã che số, và 15 cột từ cụm từ ghi trước (13 cờ, 2 số đo). Mô hình chính là LightGBM.
- **Kết luận chính:**
  - Vị trí giải thích phần lớn giá: R² từ 0,445 lên 0,835 khi thêm vị trí.
  - Các nguồn vị trí thay được cho nhau; ảnh vệ tinh không thêm gì khi đã có tọa độ và OSM.
  - Sau v8, 84% sai số còn lại nằm trong đơn vị.
  - Văn bản là bước tăng vững nhất.
  - Theo thời gian, mô hình đoán thấp dần: MdPE −2,8% → −5,2% từ tháng 1 đến tháng 3/2026.
- **Số đầy đủ:** `results_summary.md`. Tra theo mã phép thử: `results/CHI_MUC_PHEP_THU.md`. Báo cáo: `reports/w4/` (tóm tắt bản 30-11h là bản cuối).
- **Đính chính đã biết** (chưa ghi vào báo cáo đã nộp): tóm tắt tuần 4 ghi độ rộng khoảng 90% của v8 là "67–80%", đúng là 65–81%; và gọi 15 cột là "cờ", đúng là 13 cờ và 2 số đo. Cả hai đã ghi ở slide F6.

## Ở đâu
- **Luồng việc và đầu mối:** `LUONG_VIEC.md`.
- **Cấu trúc thư mục, quy ước đặt file:** `CAU_TRUC.md`.
- **Đường dẫn cũ → mới:** `PATH_MAP.csv`. Lần sắp xếp 02/12 gộp `w6` vào `w4`; tên file OOF `w6_*` và registry giữ nguyên.
- **Quyết định và khai báo trước:** `decision_log.md`. Chỉ phiên chính được ghi; phiên phụ ghi vào nhật ký riêng của luồng (ví dụ `docs/vin/NHAT_KY_VIN.md`).
- **App thử nghiệm:** `poc/`. Hướng dẫn ở `poc/HUONG_DAN.md`; phép kiểm `poc/kiem_*.py`. Chạy cục bộ: `python -m streamlit run poc/app.py`.

## Môi trường
- Chạy mọi script **từ thư mục gốc**, bằng `C:\Users\ADMIN\miniconda3\python.exe` (Python 3.13). Lệnh `python` mặc định của máy là bản 3.11, không chạy được code `w4`.
- Đặt `PYTHONIOENCODING=utf-8` để in tiếng Việt ra cửa sổ lệnh Windows.
- LaTeX: XeLaTeX của MiKTeX (không có trong PATH).

## Ràng buộc (luôn giữ)
- Không mở `W2/eval/lockbox_ids.csv` hay `data/lockbox/`.
- Không đổi mô hình sau khi đã mở tập kiểm tra cuối. Phân tích làm sau thì ghi rõ là phân tích sau.
- Bộ ảnh 0,6 m và `cache/w3/` chỉ dùng cục bộ: không đưa lên git, mạng hay dịch vụ ngoài.
- Không in dữ liệu từng tin hay tên môi giới. Với bộ Kaggle, không đọc các cột cá nhân (Agent Name, Avatar, Agent Role, Agent Listing Count).
- Không cào dữ liệu, không dán token.
- **Báo cáo:**
  - không ghi tên công ty hay dự án thật (dùng "chủ đầu tư V", mã ĐT và PK);
  - không ghi tên trợ lý AI là tác giả;
  - không đưa phép thử "rao lệch giá" vào.
- **Thuật ngữ trong báo cáo:**
  - **đơn vị** = một tên đường trong một phường; không gọi là "con đường" hay "đoạn đường";
  - "bất động sản" (không dùng "tài sản");
  - "tập kiểm tra cuối" (không dùng "tập khóa").

## Việc mở
- Báo cáo tổng kết: có thể còn sửa slide nhỏ. Bản Word báo cáo cuối hiện là `reports/final/BaoCao_Cuoi_LeVietHoang_nhap5.docx` (29/11); bản này chưa cập nhật theo các đính chính của tuần 4.
- Tuần 5: mở luồng mới theo 5 bước ở `LUONG_VIEC.md`.

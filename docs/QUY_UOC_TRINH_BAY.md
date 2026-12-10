# Quy ước trình bày slide và báo cáo (thống nhất qua các vòng sửa slide tổng kết, 01–04/12/2026)

Áp dụng cho mọi slide, báo cáo, hình. Đọc trước khi sửa `reports/final/slide/` hay viết báo cáo mới.

## 1. Cách làm việc với người dùng
- **Đề xuất trước, sửa sau.** Liệt kê chỗ định sửa và cách sửa; chỉ sửa khi người dùng nói "do it" / "sửa đi".
- **Chỉ sửa đúng chỗ được yêu cầu.** Không tự rà toàn bộ rồi cắt chữ (bản v6 đầu tiên bị loại vì việc này).
- Góp ý của người dùng là nguyên tắc chung, không chỉ cho ví dụ được nêu: áp dụng cho mọi chỗ cùng kiểu, nhưng không bám từng chữ của ví dụ.
- Sau khi biên dịch, xem PDF (ảnh từng trang), không chỉ đọc `.tex`.

## 2. Người nghe và mục tiêu
- Người nghe là dân khoa học dữ liệu **chưa biết gì về dự án** ("tờ giấy trắng"). Chỉ đọc slide phải nắm được khoảng 70%.
- Mọi thuật ngữ, tên cột, tên phiên bản xuất hiện lần đầu phải giải thích được bằng hình, ví dụ hoặc một câu.

## 3. Chữ
- **Chữ nào đọc lại được từ hình, bảng hay ví dụ thì bỏ.** Chữ minh họa (ví dụ, chú thích cần để hiểu hình) thì giữ.
- **Gọn nếu thật sự gọn được, không viết cụt.** Câu phải đủ chủ ngữ, vị ngữ, quan hệ "nếu… thì…".
- Không lặp ý giữa tiêu đề, thân slide và chú thích.
- Không văn phong AI, không từ "kêu" (vd. bỏ "Hiểu nhanh", "mảnh", "sửa được").
- Không dùng chữ diễn giải đặt bên trong hình (để ở chú thích hoặc thân slide).
- **Tiêu đề slide** là một câu nói kết quả của slide, theo cách người dùng đã sửa, vd. "Mô hình đoán kém trên nhà đất các tháng sau và trên chung cư thuộc dự án mới". Nhãn phần (I–V) để trên thanh tiêu đề.

## 4. Thuật ngữ (ngoài danh sách ở quy ước dự án mục 7)
| Dùng | Không dùng |
|---|---|
| R² (chỉ gọi là R²) | "giải thích được x% …" |
| (diễn đạt cụ thể: giá/m², sai số …) | "chênh lệch giá" |
| tập huấn luyện | dữ liệu học |
| Đặc điểm BĐS (diện tích, loại hình, số tầng …) | "căn nhà", "cột gốc" khi chưa giải thích |
| sai số giữa các đơn vị / sai số trong đơn vị | "mảnh", "phần" |
| Trực giác / Cách tính (tiêu đề hai lớp ở phụ lục) | Hiểu nhanh |
| đơn vị chưa có tin trong tập huấn luyện | đơn vị chưa thấy (trên slide) |
- Thuật ngữ trong hình phải khớp chữ trên slide (chú giải, tên trục).

## 5. Chỉ số
- **MdAPE là chỉ số chính**, R² là phụ. Có MdAE (triệu đồng/m²) thì kèm giá trung vị làm mốc.
- Thay đổi MdAPE ghi bằng **điểm %** (vd. giảm 1,7 điểm %); thay đổi R² ghi số thập phân (vd. +0,018).
- Hai con số đặt cạnh nhau phải cùng mô hình, cùng tập đo; nếu khác thì ghi rõ. Ví dụ: 13,9% là v5 trên xác thực chéo (GroupKFold theo đơn vị), 11,2% là v8 trên tập kiểm tra cuối.
- Mỗi con số trên slide phải có trong bảng/hình/phụ lục hoặc dòng nguồn (`\chan{…}`) ở chân slide.

## 6. Cấu trúc slide tổng kết (bản rút gọn)
- 2 câu hỏi: (1) vị trí ảnh hưởng đến giá thế nào; (2) mô hình định giá tốt đến đâu. **Vị trí trước, mô hình sau.**
- I Bài toán và dữ liệu (sơ đồ bài toán; bảng dữ liệu + tin mẫu r5544) → II Phương pháp (vòng lặp thêm đặc trưng) → III Ảnh hưởng của vị trí → IV Mô hình định giá (v0→v8, trước/sau khi thêm mô tả) → V Hạn chế (trần, tháng sau, căn hộ) → Kết luận → Cảm ơn → Phụ lục A–E.
- **Mọi cách tính, công thức để ở phụ lục**; slide chính chỉ giữ kết quả. Mỗi phụ lục có hai lớp "Trực giác" và "Cách tính" (phụ lục D không cần "Trực giác"); có nút `\sangpl` (slide → phụ lục) và `\vechinh` (phụ lục → slide), nhãn S4/S5/S6/S8/S9. Cố để mỗi phụ lục vừa một trang; phụ lục E đang ở 5,8 pt, nếu phải cắt thêm thì tách 2 trang thay vì cắt ý.
- Không để ô trống trong sơ đồ.

## 7. Ngoại lệ đã được duyệt
- Slide 4 in tin rao mẫu **r5544** (từ `kiem_tay_30.csv`) làm ví dụ, đã che bằng "…" phần liên hệ và tên người. Đây là ngoại lệ của quy tắc "không in dữ liệu từng tin"; không mở rộng sang tin khác khi chưa hỏi.

## 8. Nguồn và cách dựng bản rút gọn
- **Nguồn chuẩn: `reports/final/slide/SLIDE_TONG_KET_ngan_v6.tex`** (đã sửa tay). **Không chạy lại `lam_viec/tao_ban_ngan_v*.py`**: sẽ ghi đè các sửa tay.
- Hình riêng của bản này: `hinh/n_*.png`, vẽ bằng `lam_viec/ve_hinh_ngan.py` (n_vi_tri, n_do_thua, n_ket_qua, n_tran, n_can_ho, n_thang_sau; n_thay_doi, n_ba_tp không còn dùng).
- File `.tex` dùng xuống dòng CRLF: khi sửa bằng script, đọc `newline=""` và ghi lại CRLF.
- Biên dịch XeLaTeX 2 lần. Nếu PDF đang mở trong trình xem (bị khóa) thì ghi ra tên `_moi` rồi báo người dùng.
- Bản sao lưu: `lam_viec/SLIDE_TONG_KET_ngan_v6_truoc_phu_luc.tex`, `lam_viec/SLIDE_TONG_KET_ngan_v6_truoc_sua_pl2.tex`; `lam_viec/*_v6_bo.*` là bản cắt chữ quá tay, đã bị loại.
- Bản chính 17 trang (`SLIDE_TONG_KET_chinh*`) và bản có ghi chú (`_ghichu`) **chưa** theo các quy ước trên.

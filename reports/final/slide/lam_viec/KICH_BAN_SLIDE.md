# Kịch bản slide báo cáo tổng kết (nháp 2, 02/12)

Đề tài: Phân tích ảnh hưởng của vị trí đến giá bất động sản và xây dựng mô hình học máy định giá.
Mẫu: `reports/final/slide/preamble.tex` (Beamer Madrid, 16:9).
Nguồn: báo cáo chi tiết tuần 2, 3, 4; tóm tắt tuần 4 bản 30-11h; bản nháp báo cáo cuối `nhap5`. Ghi chép khi đọc: `KHO_NOI_DUNG.md`.

## Cấu trúc

- **Phần chính:** 16 slide, khoảng 15 phút, chỉ kết quả và insight chính. Hết phần chính là slide **End**.
- **Phụ lục:** sau slide End, chia 6 nhóm A–F, mỗi mục một mã (A1, C4…). Làm kỹ, không cắt, để phục vụ hỏi đáp và phản biện sâu.
- **Tham chiếu:** góc dưới mỗi slide chính có các nút nhỏ "→ C4", "→ C5", bấm vào là nhảy tới đúng slide phụ lục. Mỗi slide phụ lục có nút "↩" quay lại slide chính đã gọi nó. Slide đầu phụ lục là mục lục bấm được.
- **Đánh số:** phụ lục đánh số riêng (gói `appendixnumberbeamer`), để tổng số trang ở phần chính không tính phụ lục.
- **Quy ước chữ:** "đơn vị" hoặc "con đường trong một phường" (không dùng "đoạn đường"); "bất động sản"; "tập kiểm tra cuối"; "chủ đầu tư V" (mã ĐT, PK). Phép "rao lệch giá" không đưa vào.

Mạch phần chính đi theo hai nửa tên đề tài:
- **Phần 1** trả lời: vị trí ảnh hưởng giá đến đâu, và ở mức chi tiết nào.
- **Phần 2** trả lời: mô hình đoán chính xác đến đâu, và nhờ gì.

Thông điệp xuyên suốt: vị trí quyết định phần lớn giá. Ở mức con đường, mô hình đã khai thác gần hết; phần còn lại nằm ở vị trí và đặc điểm của từng căn, mà tin rao chỉ mang một phần, chủ yếu qua văn bản mô tả.

---

# PHẦN CHÍNH (khoảng 15 phút)

## Mở đầu (khoảng 3,5 phút)

### M1. Tiêu đề (0,3 phút)
Tên đề tài, họ tên, ngày trình bày.

### M2. Bài toán: hai câu hỏi (1 phút) → C6
**Thông điệp:** từ một tin rao không có tọa độ, đo xem vị trí quyết định giá đến đâu và đoán giá/m² chính xác đến đâu.
**Hình:** sơ đồ TikZ: một tin rao (tên đường, phường, thông số, mô tả) → bốn nguồn thông tin (căn nhà; vị trí: mức giá khu vực, tọa độ, OSM, ảnh vệ tinh; văn bản) → ln(giá/m²). Dòng nhỏ: kế thừa Law và cộng sự (2019), bỏ ảnh mặt đường, thêm OSM và văn bản.
**Lời thoại:** Nghiên cứu gốc dùng ảnh để đoán giá nhà ở London. Đề tài làm cho Đà Nẵng với tin rao: không có tọa độ, chỉ có tên đường và phường.

### M3. Dữ liệu (1 phút) → A1–A7
**Thông điệp:** tin rao nhiều nhưng bẩn; sau lọc, Đà Nẵng còn 51.511 tin, định vị được đến con đường trong một phường.
**Hình:**
- Trái: phễu thu gọn 185.973 → 100.934 (đủ tên đường, phường) → 51.511 (khử tin đăng lại: gần một nửa).
- Phải: bảng 6 phần dữ liệu (số tin CV, tập kiểm tra cuối, giá/m² trung vị).
**Lời thoại:** Nguồn là bộ tin rao công khai 6/2025–3/2026. 85% tin định vị được lên bản đồ, đúng 99% khi chấm tay.

### M4. Đánh giá sao cho khó tự lừa mình (1,2 phút, slide nhiều chữ) → B1–B5
**Thông điệp:** mô hình phải đoán cho con đường nó chưa thấy giá nào; mọi phép thử ghi trước; tập kiểm tra cuối chỉ mở một lần.
**Hình:** sơ đồ chia 5 fold theo nhóm đơn vị, kèm mốc "khóa 12/11 → mở 26/11".
**Chữ (4 dòng):**
- kịch bản đơn vị chưa thấy;
- KTC 95% bootstrap theo đơn vị;
- quy tắc giữ ghi trước;
- 96 phép thử được đếm và công khai.

## Phần 1. Vị trí ảnh hưởng giá đến đâu (khoảng 5,5 phút)

### M5. Vị trí là phần lớn của giá (1 phút) → C1, C3
**Thông điệp:** sau khi trừ diện tích và loại hình, quận, phường và con đường giải thích khoảng 3/4 chênh lệch giá/m². Trong mô hình, thêm vị trí đưa R² từ 0,445 lên 0,835.
**Hình:** thanh ngang phân rã (quận 42%, phường 20%, con đường 14%, còn lại 24%) + con số lớn "0,445 → 0,835".

### M6. Các nguồn vị trí thay được cho nhau; ảnh vệ tinh không thêm gì mới (1,2 phút) → C3, C5, C6
**Thông điệp:** mỗi dạng vị trí đứng riêng đã lấy 88–98% giá trị cả nhóm; ảnh vệ tinh chỉ lặp lại thông tin của tọa độ và OSM.
**Hình:** thanh Shapley bốn dạng ở hai kịch bản. Ô nhỏ cho ảnh: +0,036 khi chưa có tọa độ, ≈ 0 khi đã có; 8 cách thử (DINOv3, ảnh 0,6 m…).
**Lời thoại:** Khác nghiên cứu gốc vì ở đây ảnh được đo khi mô hình đã có tọa độ và OSM.

### M7. Bản đồ đáng giá nhất ở nơi ít dữ liệu giá (1,1 phút) → C2, C4, C11
**Thông điệp:** khi chỉ còn 2% con đường có giá, tọa độ và OSM thêm +0,20 R²; văn bản chỉ bù khoảng 1/5.
**Hình:** đường cong độ thưa: R² của L0, K1, K5 và K1 + văn bản, theo mức 100% → 2%.

### M8. Ở mức con đường, vị trí đã gần cạn (1 phút) → C7, C8
**Thông điệp:** sau mô hình cuối, 84% sai số còn lại nằm giữa các căn trên cùng một con đường.
**Hình:** cột chồng phần giữa / phần trong, A_P → v8 (có sẵn: `H8_sai_so_giua_trong.png`).

### M9. Vị trí trong con đường mới là phần còn lại (1,2 phút) → C9, C10
**Thông điệp:** cùng một con đường, căn trong kiệt rẻ hơn mặt tiền khoảng 37%; biết tọa độ từng căn giảm đúng phần sai số trong con đường.
**Hình:**
- Trái: hai số lớn "−37%" và "1/3 tin không cho biết".
- Phải: bảng 3 dòng của bộ tin rao thứ hai (tọa độ xáo / tọa độ thật / + đặc trưng bản đồ: R² 0,847 / 0,865 / 0,879 trên tập kiểm tra riêng).

## Phần 2. Mô hình định giá (khoảng 4,8 phút)

### M10. Bậc thang mô hình (1 phút) → D1, D2, E1
**Thông điệp:** mỗi bậc thêm một nhóm thông tin. R² từ 0,726 lên 0,865 trên CV (0,898 trên tập kiểm tra cuối); MdAPE từ 20,6% xuống 12,8% trên CV (11,2% trên tập kiểm tra cuối).
**Hình:** cột CV và tập kiểm tra cuối, v1 → v8 (có sẵn: `H1b_bac_thang_cot.png`).

### M11. Văn bản mô tả: bước tăng lớn nhất, đã kiểm không rò rỉ giá (1,2 phút) → D3–D6
**Thông điệp:** một cột "giá ước từ mô tả" (Ridge trên TF-IDF) thêm +0,018 R². Nó mang cả thông tin vị trí lẫn đặc điểm căn.
**Hình:**
- Trái: sơ đồ v8.
- Phải: 3 ô kiểm rò rỉ: bỏ cụm có thể chứa giá vẫn còn +0,017; xáo văn bản về +0,0004; bỏ tin gần trùng vẫn còn +0,018.

### M12. Thuật toán không phải nút thắt (0,6 phút) → D7, D8
**Thông điệp:** đổi, ghép, lọc mô hình và khai phá 50 ý đều không qua quy tắc giữ; chỉ các ý đọc văn bản qua.
**Hình:** 9 phép quyết định (có sẵn: `H2b_tong_hop_phep_quyet_dinh.png`).

### M13. Đứng vững ở thành phố khác và trên dữ liệu chưa thấy, nhưng trôi theo thời gian (1,2 phút) → E1–E6
**Thông điệp:** mức tăng nhờ văn bản lặp lại ở TP. HCM, Hà Nội và trên tập kiểm tra cuối; theo thời gian, mô hình đoán thấp dần.
**Hình:**
- Trái: bảng 3 thành phố, gồm R² và MdAPE trên tập kiểm tra cuối; sai số trung vị theo triệu/m² (8,9 / 17,5 / 33,4); mức tăng văn bản CV / tập kiểm tra cuối.
- Phải: sai số theo tháng, −2,8% → −5,2% (có sẵn: `H5b_tin_tuong_lai.png`).

### M14. Căn hộ: giá do dự án quyết định (0,8 phút) → E7, E8
**Thông điệp:** 68% phương sai chung cư Đà Nẵng nằm giữa các dự án; 71% phương sai căn hộ chủ đầu tư V nằm giữa các đại đô thị.
**Hình:** thanh chồng hai bộ + bảng nhỏ V. Phân khu mới trong đại đô thị đã có giao dịch: MdAPE 11,2%; đại đô thị mới: 17,2%.

## Kết (khoảng 1,5 phút)

### M15. Dùng được đến đâu, cần gì (1 phút, slide nhiều chữ) → F1, F2, F3
**Thông điệp:** đủ để tham khảo nhanh mặt bằng giá/m²; chưa đủ để định giá từng căn; thứ còn thiếu là dữ liệu.
**Hình:**
- Bảng "Dùng được / Chưa dùng được".
- 3 dòng "Cần gì": giá giao dịch; địa chỉ hoặc tọa độ từng căn; cập nhật theo thời gian.
- Nút "→ F1 App thử nghiệm".

### M16. Kết luận (0,5 phút)
1. Vị trí quyết định phần lớn giá/m², và các nguồn thông tin vị trí thay được cho nhau; bản đồ đáng giá nhất ở nơi ít dữ liệu giá.
2. Ở mức con đường, vị trí đã được khai thác gần hết; phần còn lại là vị trí và đặc điểm của từng căn.
3. Mô hình cuối đạt MdAPE 11–15% trên dữ liệu chưa thấy ở ba thành phố; văn bản mô tả là bước tăng vững nhất.

### END. Cảm ơn
Dòng nhỏ: "Phụ lục A–F: chi tiết, bảng số và kiểm tra" + nút sang mục lục phụ lục.

---

# PHỤ LỤC (làm kỹ, không giới hạn thời gian)

Mỗi mục ghi nguồn để dựng và kiểm số. Viết tắt nguồn:
- **T2:** báo cáo chi tiết tuần 2;
- **T3:** báo cáo chi tiết tuần 3;
- **T4:** báo cáo chi tiết tuần 4;
- **TT4:** tóm tắt tuần 4 bản 30-11h;
- **N5:** bản nháp báo cáo cuối `nhap5`.

**PL0. Mục lục phụ lục** (bấm được).

## A. Dữ liệu và định vị
- **A1. Phễu 7 bước:** bảng đủ 7 bước, nguyên tắc lọc (chất lượng / phạm vi), độ lệch mẫu của tin thiếu tên đường (trung vị thấp hơn khoảng 16%; Hòa Vang −30%). Nguồn: T2 Bảng 3, mục 3.2.2.
- **A2. Ngưỡng giá/m² thay cho p1–p99:** so sánh ba cách cắt (2.014 / 1.811 / 68 tin), quy tắc đọc 8/10 đặt trước, bảng đọc tay hai đuôi. Nguồn: T2 Bảng 4–5.
- **A3. Khử tin đăng lại và diện tích sàn:** quy tắc (a) hoặc (b) và nối nhóm; kết quả đọc tay; ước 1–2,5% gộp nhầm; 202 tin ghi diện tích sàn. Nguồn: T2 3.2.4–3.2.5, Bảng 6.
- **A4. Ranh giới phường và định vị:**
  - Nghị quyết 1251, Kontur 2023 gộp 56 → 47 phường;
  - bảng kết quả tìm đường (84,9%);
  - chấm tay 80 đơn vị theo 4 tầng: đúng 99,0% [96,9; 100];
  - số tin bị ảnh hưởng nếu ranh giới lệch.

  Nguồn: T2 Bảng 7; T3 Bảng 3–4.
- **A5. Regex:** độ phủ trước và sau (độ rộng đường của nhà 18% → 56%; số tầng 32% → 86%); chấm mù 50 tin (93–100%); giá trị hợp nhất khớp 78–94%. Nguồn: T2 Bảng 8; T3 Bảng 10.
- **A6. Danh sách đặc trưng:** đặc trưng bảng, mức giá khu vực (co về cấp trên, tính trong fold), 53 cột OSM, 55 cột ảnh, văn bản v7 và v8. Nguồn: T2 Bảng 9; N5 Bảng 2.
- **A7. Sáu phần dữ liệu:** bảng đủ, gồm số tin, giá/m² trung vị và trung bình của CV và tập kiểm tra cuối, thông tin vị trí dùng được. Nguồn: TT4 Bảng 1; N5 Bảng 1.

## B. Thiết kế đánh giá
- **B1. Bốn kịch bản:** vì sao kịch bản chính là đơn vị chưa thấy; vì sao không chia theo phường (47 nhóm, KTC quá rộng). Nguồn: T2 Bảng 10.
- **B2. Chỉ số và KTC:**
  - thang log và thang gốc; MSE = (1 − R²) × 0,5235;
  - bootstrap theo nhóm đơn vị (2.973 nhóm), không học lại mô hình;
  - KTC của hiệu hẹp hơn KTC của từng R²;
  - "không phân biệt được với 0" không có nghĩa là bằng 0.

  Nguồn: T3 3.1.
- **B3. Quy tắc giữ và ghi trước:** phép quyết định và phép phân tích (bảng so sánh); ngưỡng 0,005 cho thành phần tốn kém; 96 phép tính từ tuần 3; kiểm rò rỉ khi văn bản tăng > 0,02. Nguồn: T3 Bảng 2; T4 3.2.
- **B4. Tập kiểm tra cuối:** 16,2%, chọn theo đơn vị, rải đều theo phường; khóa 12/11; rà soát bởi một phiên AI riêng; đóng băng bằng commit; 4 cam kết; mở một lần 26/11 (căn hộ V: 29/11). Nguồn: T2 3.6; T4 7.1–7.2.
- **B5. Độ ổn định:** 5 cách chia (v6 0,838–0,842); 3 seed (dao động 0,0006); kiểm lại mốc bằng md5 (R² ra đúng 0,8409741560). Nguồn: T2 3.7.2; T3 3.1.

## C. Vị trí
- **C1. Phân rã phương sai:** quận 42,2%, phường 19,6%, đơn vị 14,2%, còn lại 24,0%; R² điều chỉnh qua từng cấp (diện tích và loại hình 0,063 → quận 0,458 → phường 0,642 → tên đường 0,762 → đơn vị 0,775). Nguồn: T2 3.3.2.
- **C2. Tọa độ và OSM theo kịch bản:**
  - ngẫu nhiên / tin tương lai: mỗi thứ thêm < 0,005;
  - phường chưa thấy: +0,372 và +0,075 (R² 0,36 → 0,81);
  - bỏ mức giá khu vực ở kịch bản chính không mất gì;
  - vì sao tọa độ thêm được khi đã có tên đường.

  Nguồn: T2 3.7.2, 3.7.4; T3 3.3.
- **C3. L0 và giá trị Shapley:** cách dựng L0; ví dụ hai dạng (0,171 / 0,204); bảng bốn dạng ở hai kịch bản. Nguồn: TT4 2.2.1, Bảng 3.
- **C4. Đường cong độ thưa:** cách làm 4 bước; Bảng 4 đủ (R² của L0, K1, K5; K5 − K1; văn bản); hai seed rút khác; tự đánh giá phương pháp. Nguồn: TT4 2.2.2.
- **C5. Ảnh vệ tinh:**
  - Sentinel-2 và lý do loại Esri;
  - 7 phép trên nền v4 (ResNet, DINOv3, ảnh 0,6 m, phổ, địa hình), đều chứa 0;
  - theo nền: v2 +0,036, v3 +0,004, v4 −0,001;
  - vector ảnh tương quan với nước, cây xanh, xây dựng;
  - vì sao không huấn luyện lại bộ mã hóa (khoảng 1.900 đơn vị).

  Nguồn: T2 3.5.2; T3 Bảng 7–8, 3.5.2.
- **C6. So với nghiên cứu gốc:** London (130.557 giao dịch, 40.470 con đường; R² 80,7% → 83,1–84,7%); ba điểm khác; cách học chung và cách hai bước (hai bước kém ở cả 4 kịch bản). Nguồn: T2 3.5.3, Bảng 12.
- **C7. Cách tách sai số giữa / trong đơn vị:** công thức G, T, G\*; ví dụ 2 đơn vị × 2 tin; bảng các bậc A_P → v8. Nguồn: T3 3.4; TT4 2.3.
- **C8. Phường → con đường:** +0,037 [+0,028; +0,046]; MdAPE −2,8 điểm; 79% phần giảm nằm giữa các con đường. Nguồn: N5 7.8; T4 4.5.
- **C9. Kiệt và mặt tiền:**
  - bảng đủ, gồm các nhóm độ rộng kiệt;
  - cách tính bằng lời: so các tin trên cùng con đường, mỗi con đường một mức giá nền;
  - 206 / 238 đơn vị có đủ hai loại tin;
  - theo quận từ −32% đến −44%;
  - giới hạn: bộ đọc vị trí chưa đạt ngưỡng.

  Nguồn: TT4 Bảng 8; BAO_CAO_ABC.
- **C10. Bộ tin rao thứ hai có tọa độ:** thiết kế "xáo tọa độ trong con đường"; Bảng 7 đủ; đặc trưng vi mô; giới hạn (đổi thiết kế 3 lần, chỉ một tháng dữ liệu). Nguồn: TT4 2.4.2; N5 Bảng 7.
- **C11. TP. HCM khi phường chưa thấy:** chỉ mất 0,05–0,06 R², Đà Nẵng mất 0,43–0,50; lý do: mỗi quận có khoảng 12 phường. Nguồn: T4 Bảng 19.

## D. Mô hình
- **D1. Bậc thang v0–v8 đầy đủ:** R² [KTC], ΔR², MdAPE, MAE, kết luận giữ / bỏ. Nguồn: T3 Bảng 5; TT4 Bảng 6.
- **D2. Đóng góp nhóm đặc trưng và SHAP:**
  - bỏ cờ −0,026; bỏ độ rộng đường −0,025;
  - các nhóm OSM;
  - SHAP: mức giá phường và khoảng cách tới trung tâm đứng đầu.

  Nguồn: T2 3.7.4.
- **D3. v7:** che số qua 4 cổng (1 chỗ lộ thật đã sửa); PhoBERT → PCA 32; lần đầu giảm được phần sai số trong đơn vị; phép che / chưa che. Nguồn: T4 5.2, Bảng 9–10.
- **D4. v8:** TF-IDF (n-gram 1–3, khoảng 50.000 cụm) → Ridge → 1 cột; chia lồng 5 fold; 13 cờ + 2 số đo. Nguồn: TT4 2.4.1.
- **D5. Kiểm rò rỉ đầy đủ:**
  - quét từ vựng (2.339 cụm, 4,1%);
  - tin gần trùng (289 tin, 1,3%);
  - văn mẫu;
  - phép thử giả (+0,0004);
  - 5 cách chia;
  - kiểm toán mã;
  - tiếng lóng giá ở TP. HCM (906 tin).

  Nguồn: TT4 2.4.1; T4 5.4.2, 6.2.
- **D6. Văn bản giúp ở đâu:** cụm nặng nhất; mức giá theo tên đường chỉ lấy lại 7%; tên đường chưa thấy vẫn +0,0076; khi đơn vị đã thấy, 86% phần giảm nằm trong đơn vị. Nguồn: TT4 2.4.1.
- **D7. Các phép tinh chỉnh:** 7a–7d (Bảng 11 T4), XGBoost (40 cấu hình, thắng 2/40), OSM nhiều bán kính (−0,0001); sửa định nghĩa "chợ" đúng mà không thêm gì. Nguồn: T3 3.6–3.7; T4 5.3.
- **D8. Khai phá 50 ý:** 4 nhóm; 3 bước 50 → 41 → 10 → 3; hiệu chuẩn trên v6 → v7; Holm–Bonferroni; v9 +0,0028. Nguồn: TT4 2.4.3; T4 Phụ lục D.
- **D9. Phân tích lỗi:**
  - theo nhóm: shophouse 23,1%, tin chỉ biết phường 17,7%, Hòa Vang 20,5%;
  - 30 tin sai nhất: 18 tin lỗi nhập;
  - theo mức giá (đọc theo giá dự đoán, không theo giá rao);
  - Moran's I 0,010: sai số không thành cụm theo không gian.

  Nguồn: T2 3.7.5; T3 3.9; T4 7.3.

## E. Đứng vững
- **E1. CV và tập kiểm tra cuối, đủ các bậc:** Đà Nẵng v1–v8, chung cư, TP. HCM, Hà Nội. Nguồn: T4 Bảng 25.
- **E2. Vì sao Đà Nẵng trên tập kiểm tra cuối cao hơn CV; các số xấu:** không đơn vị nào trùng với phần CV; phương sai y thấp hơn (0,456 so với 0,524); phần sai số giữa các đơn vị tăng (v8: 24,1% so với 15,5%). Nguồn: T4 7.2, Bảng 26.
- **E3. Sai số trên thang giá gốc:** MAE, MdAE, RMSE, tỉ lệ tin sai < 10% và < 20%, ba thành phố; lệch theo mức giá. Nguồn: T4 Bảng 27, Hình 14.
- **E4. Khoảng dự đoán:** hai cách lập T0, U0; độ phủ và độ rộng trên CV và tập kiểm tra cuối; ví dụ một tin 50 triệu/m² thì khoảng 90% trải từ 33 đến 76 triệu. Nguồn: T4 Bảng 28–29.
- **E5. Tin tương lai:** Bảng 30 + sai số theo tháng; giới hạn (chỉ 3 tháng). Nguồn: T4 7.4.
- **E6. TP. HCM và Hà Nội chi tiết:** thang h0 → h8s; hn_nen → hn_7e; bậc vector câu của Hà Nội; hai bậc văn bản +0,024 / +0,056 / +0,068. Nguồn: T4 Bảng 18, 20, 21.
- **E7. Chung cư Đà Nẵng:** thang c0 → c6; tọa độ dự án không hơn vị trí cấp đường/phường; giá trung vị giữa các dự án chênh khoảng 6 lần; c3_7e không được giữ. Nguồn: T4 Bảng 22–23, Hình 9.
- **E8. Căn hộ chủ đầu tư V:**
  - dữ liệu (762.800 tin quét → 18.243 tin; 23 đại đô thị, 48 phân khu);
  - phân rã phương sai 71 / 1–2 / 28%;
  - thang c0 → c5;
  - bảng tình huống định giá;
  - tập kiểm tra cuối tách theo đại đô thị;
  - 37,8% tin chỉ ghi tên đại đô thị.

  Nguồn: T4 6.6, Bảng 24; N5 7.9; TT4 Bảng 11–13.

## F. Ứng dụng và tổng kết
- **F1. App thử nghiệm:**
  - chức năng: giá/m², khoảng 90%, giải thích SHAP, sai số theo phường, cảnh báo;
  - 2–3 ảnh chụp màn hình;
  - kiểm khớp với dự đoán đã chấm: lệch ≤ 1e-6;
  - 2 tin thử ngoài dữ liệu;
  - lệnh chạy: `python -m streamlit run poc/app.py`.

  Nguồn: N5 mục 12; `docs/app/SPEC_POC.md`.
- **F2. Dùng được đến đâu theo mục đích:** bảng đủ. Nguồn: N5 Bảng 10.
- **F3. Dữ liệu còn thiếu và bằng chứng:** bảng đủ. Nguồn: N5 Bảng 11.
- **F4. Giới hạn.** Nguồn: N5 mục 10; T4 mục 9.
- **F5. Hướng tiếp theo:** bao gồm giao thức kiểm 7 bước cho dữ liệu có tọa độ. Nguồn: N5 mục 11.
- **F6. Quy trình và bài học; các đính chính qua từng tuần.** Nguồn: N5 mục 13; mục đính chính của T2, T3, T4.
- **F7. Tài liệu tham khảo.** Nguồn: N5.

---

## Việc cần quyết trước khi dựng
1. **App demo:** hiện chỉ chạy cục bộ, nên chưa có link công khai. Chọn một trong ba cách: (a) ghi lệnh chạy và ảnh chụp; (b) chạy app trên máy lúc thuyết trình rồi bấm nút mở trình duyệt; (c) đưa lên Streamlit Cloud. Cách (c) cần cân nhắc quy định không đưa dữ liệu ra ngoài.
2. **Thứ tự phụ lục:** theo nhóm chủ đề A–F như trên, hay theo thứ tự slide chính.
3. **Hình phải vẽ mới cho phần chính:** M2 (sơ đồ), M5 (phân rã), M6 (Shapley), M7 (đường cong độ thưa), M14 (căn hộ). Phụ lục chủ yếu dùng bảng, cùng các hình đã có trong báo cáo tuần.

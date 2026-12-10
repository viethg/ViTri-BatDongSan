# Kịch bản slide báo cáo tổng kết (nháp 4, 02/12)

Nháp 4 = nháp 3 + quyết định của người dùng sau kiểm tra độc lập (02/12): L1 độ rộng khoảng 90% của v8 là 65–81% (T4 Bảng 29); L2 ghi "13 cờ cụm từ và 2 số đo"; L3 bỏ hai tin thử, F1 dùng hai ảnh kịch bản nhập tay; đưa lại "phân khu sai tới 60%"; C9 thêm nguồn `BAO_CAO_ABC.md`; M11 đổi tiêu đề; M7 bỏ câu "phần tăng đến từ tọa độ và OSM" (chuyển xuống C4); phụ lục theo nhóm A–F; app demo: ảnh + lệnh chạy + nút localhost. Danh sách chỗ sửa từ nháp 2: `DANH_SACH_SUA_nhap3.md`.

Đề tài: Phân tích ảnh hưởng của vị trí đến giá bất động sản và xây dựng mô hình học máy định giá.
Mẫu: `reports/final/slide/preamble.tex` (Beamer Madrid, 16:9).

Viết tắt nguồn: **T2, T3, T4** = báo cáo chi tiết tuần 2, 3, 4; **TT4** = tóm tắt tuần 4 bản 30-11h; **log_cham** = `results/w6/mo/log_cham.txt`. N5 (`nhap5`) chỉ dùng để tìm ý, không làm nguồn số.

## Cấu trúc

- **Phần chính:** 16 slide, khoảng 15 phút, chỉ kết quả và insight chính. Hết phần chính là slide **End**.
- **Phụ lục:** sau slide End, 6 nhóm A–F, mỗi mục một mã (A1, C4…), ghi nguồn. Không cắt.
- **Tham chiếu:** góc dưới mỗi slide chính có nút nhỏ "→ C4" nhảy tới phụ lục (`\hyperlink` + nhãn frame). Mỗi slide phụ lục có nút "↩" quay lại. Slide đầu phụ lục là mục lục bấm được.
- **Đánh số:** phụ lục đánh số riêng (`appendixnumberbeamer`).
- **Quy ước chữ:** **đơn vị** = một tên đường nằm trong một phường; không gọi đơn vị là "con đường", "đoạn đường", "tuyến đường". "Bất động sản", "tập kiểm tra cuối", "phần CV", "phương sai của ln(giá/m²)", "phép thử giả (placebo)", "chủ đầu tư V" (mã ĐT, PK). Không đưa phép "rao lệch giá".

Mạch phần chính theo hai nửa tên đề tài:
- **Phần 1:** vị trí ảnh hưởng giá đến đâu, ở mức chi tiết nào.
- **Phần 2:** mô hình đoán chính xác đến đâu, nhờ gì.

Thông điệp xuyên suốt: vị trí quyết định phần lớn giá. Ở mức đơn vị, mô hình đã khai thác gần hết; phần còn lại nằm ở vị trí và đặc điểm của từng căn, mà tin rao chỉ mang một phần, chủ yếu qua văn bản mô tả.

---

# PHẦN CHÍNH (khoảng 15 phút)

## Mở đầu (khoảng 3,5 phút)

### M1. Tiêu đề (0,3 phút)
Tên đề tài, họ tên, ngày trình bày.

### M2. Bài toán: hai câu hỏi (1 phút) → C6
**Thông điệp:** từ một tin rao không có tọa độ, đo xem vị trí quyết định giá đến đâu và đoán giá/m² chính xác đến đâu.
**Hình:** sơ đồ TikZ: một tin rao (tên đường, phường, thông số, mô tả) → bốn nguồn thông tin (căn nhà; vị trí: mức giá khu vực, tọa độ, OSM, ảnh vệ tinh; văn bản) → ln(giá/m²). Dòng nhỏ: kế thừa Law và cộng sự (2019), bỏ ảnh mặt đường, thêm OSM và văn bản.
**Lời thoại:** Nghiên cứu gốc dùng ảnh để đoán giá nhà ở London. Đề tài làm cho Đà Nẵng với tin rao: không có tọa độ, chỉ có tên đường và phường, nên đơn vị vị trí là một tên đường trong một phường.
**Nguồn:** T2 3.5.3.

### M3. Dữ liệu (1 phút) → A1–A7
**Thông điệp:** tin rao nhiều nhưng bẩn; sau lọc, Đà Nẵng còn 51.511 tin, định vị được đến đơn vị (tên đường trong phường).
**Hình:**
- Trái: phễu thu gọn 185.973 → 100.934 (đủ tên đường, phường) → 51.511 (khử tin đăng lại: −49.153, 48,8%).
- Phải: bảng 6 phần dữ liệu (số tin phần CV, tập kiểm tra cuối, giá/m² trung vị).
**Lời thoại:** Nguồn là bộ tin rao công khai 6/2025–3/2026. 84,9% số tin định vị được lên bản đồ; chấm tay 80 đơn vị cho thấy 99,0% số tin đã định vị được gán đúng.
**Nguồn:** T2 Bảng 3, 3.3.1; T3 3.2 (Bảng 4); TT4 Bảng 1.

### M4. Đánh giá sao cho khó tự lừa mình (1,2 phút, slide nhiều chữ) → B1–B5
**Thông điệp:** mô hình phải đoán cho đơn vị chưa có giá nào trong dữ liệu học; mọi phép thử ghi trước; tập kiểm tra cuối chỉ mở một lần.
**Hình:** sơ đồ chia 5 fold theo nhóm đơn vị, kèm mốc "khóa 12/11 → mở 26/11".
**Chữ (4 dòng):**
- kịch bản đơn vị chưa thấy;
- KTC 95% bootstrap theo nhóm đơn vị;
- quy tắc giữ ghi trước (KTC của ΔR² nằm hẳn trên 0; thành phần tốn kém cần thêm ΔR² ≥ 0,005);
- 96 phép thử (tính từ tuần 3) được đếm và công khai.

**Nguồn:** TT4 2.1.3; T4 3.2.

## Phần 1. Vị trí ảnh hưởng giá đến đâu (khoảng 5,5 phút)

### M5. Vị trí là phần lớn của giá (1 phút) → C1, C3
**Thông điệp:** sau khi trừ diện tích và loại hình, quận, phường và đơn vị giải thích khoảng 3/4 phương sai của ln(giá/m²) (76%). Trong mô hình, thêm vị trí đưa R² từ 0,445 lên 0,835.
**Hình:** thanh ngang phân rã (quận 42,2%, phường 19,6%, đơn vị 14,2%, còn lại 24,0%) + con số lớn "0,445 → 0,835".
**Nguồn:** T2 3.3.2; T4 4.1; TT4 1.

### M6. Các nguồn vị trí thay được cho nhau; ảnh vệ tinh không thêm gì mới (1,2 phút) → C3, C5, C6
**Thông điệp:** mỗi dạng vị trí đứng riêng đã lấy 88–98% giá trị cả nhóm; ảnh vệ tinh chỉ lặp lại thông tin của tọa độ và OSM.
**Hình:** thanh Shapley bốn dạng ở hai kịch bản (đơn vị chưa thấy: mức giá khu vực 23%, tọa độ 25%, OSM 27%, ảnh 25%; phường chưa thấy: −1%, 31%, 43%, 27%). Ô nhỏ cho ảnh: +0,036 khi mô hình chưa có tọa độ (nền v2), ≈ 0 khi đã có tọa độ và OSM (nền v4: −0,001); 8 phép trên nền đã có tọa độ và OSM (ResNet50, DINOv3, ảnh 0,6 m, chỉ số phổ, địa hình), không phép nào khác 0.
**Lời thoại:** Khác nghiên cứu gốc vì ở đây ảnh được đo khi mô hình đã có tọa độ và OSM.
**Nguồn:** TT4 Bảng 3; T3 Bảng 7–8; T2 Bảng 11.

### M7. Bản đồ đáng giá nhất ở nơi ít dữ liệu giá (1,1 phút) → C2, C4, C11
**Thông điệp:** khi chỉ còn 2% nhóm đơn vị có tin rao trong dữ liệu học, tọa độ, OSM, ảnh và hai cờ vị trí thêm +0,20 R² vào mô hình chỉ có mức giá khu vực (khi đủ dữ liệu: +0,046). Văn bản chỉ bù khoảng 1/5 (21% ở lần rút chính; 19–44% qua các lần rút khác).
**Hình:** đường cong độ thưa: R² của L0, K1, K5 và K1 + văn bản, theo mức 100% → 2% (K1 + văn bản = R² K1 cộng ΔR² văn bản ở Bảng 4).
**Nguồn:** TT4 2.2.2, Bảng 4; T4 Bảng 17.

### M8. Ở mức đơn vị, vị trí đã gần cạn (1 phút) → C7, C8
**Thông điệp:** sau mô hình cuối v8, 84% sai số còn lại nằm giữa các căn trong cùng một đơn vị (11,4 trên 13,5 điểm %).
**Hình:** cột chồng phần giữa / phần trong, A_P → v8 (có sẵn: `H8_sai_so_giua_trong.png`, cần mở xem chữ trên hình).
**Nguồn:** TT4 Bảng 5.

### M9. Phần còn lại: vị trí của từng căn trong đơn vị (1,2 phút) → C9, C10
**Thông điệp:** trong cùng một đơn vị, căn trong kiệt rẻ hơn mặt tiền khoảng 37%; biết tọa độ từng căn giảm đúng phần sai số trong đơn vị.
**Hình:**
- Trái: hai số lớn "−37%" và "1/3 tin không cho biết" (32,9%).
- Phải: bảng 3 dòng của bộ tin rao thứ hai (TP. HCM, có tọa độ từng tin): tọa độ xáo trong đơn vị / tọa độ thật / + đặc trưng vi mô từ bản đồ: R² 0,847 / 0,865 / 0,879 trên tập kiểm tra riêng.

**Nguồn:** TT4 Bảng 7, Bảng 8, 2.4.2.

## Phần 2. Mô hình định giá (khoảng 4,8 phút)

### M10. Bậc thang mô hình (1 phút) → D1, D2, E1
**Thông điệp:** mỗi bậc thêm một nhóm thông tin (riêng v6 là tinh chỉnh tham số). R² từ 0,726 lên 0,865 trên phần CV (0,756 → 0,898 trên tập kiểm tra cuối); MdAPE từ 20,6% xuống 12,8% trên phần CV (11,2% trên tập kiểm tra cuối).
**Hình:** cột phần CV và tập kiểm tra cuối, v1 → v8 (có sẵn: `H1b_bac_thang_cot.png`).
**Nguồn:** T2 Bảng 11; T4 Bảng 25; TT4 Bảng 10.

### M11. Văn bản mô tả: nguồn duy nhất còn thêm được đáng kể khi đã có vị trí; đã kiểm không rò rỉ giá (1,2 phút) → D3–D6
**Thông điệp:** một cột "giá ước từ mô tả" (Ridge trên TF-IDF của mô tả đã che số) cùng 15 cột từ cụm từ ghi trước thêm +0,018 R² (v7 → v8). Nó mang cả thông tin vị trí lẫn đặc điểm căn.
**Hình:**
- Trái: sơ đồ v8.
- Phải: 3 ô kiểm rò rỉ: bỏ 2.339 cụm có thể liên quan giá vẫn còn +0,017; phép thử giả (placebo, xáo văn bản giữa các tin) về +0,0004; bỏ tin gần trùng vẫn còn +0,018.

**Nguồn:** TT4 Bảng 6, 2.4.1; T4 Bảng 12, 14.

### M12. Thuật toán không phải nút thắt (0,6 phút) → D7, D8
**Thông điệp:** đổi, ghép, lọc mô hình và khai phá 50 ý (41 ý chạy được) đều không qua quy tắc giữ; chỉ các ý đọc văn bản qua, và gộp chúng vào v8 chỉ thêm +0,0028 (dưới ngưỡng 0,005).
**Hình:** 9 phép quyết định (có sẵn: `H2b_tong_hop_phep_quyet_dinh.png`).
**Nguồn:** TT4 2.4.3, Hình 2.

### M13. Đứng vững ở thành phố khác và trên dữ liệu chưa thấy, nhưng trôi theo thời gian (1,2 phút) → E1–E6
**Thông điệp:** mức tăng nhờ văn bản lặp lại ở TP. HCM, Hà Nội và trên tập kiểm tra cuối; theo thời gian, mô hình đoán thấp dần.
**Hình:**
- Trái: bảng 3 thành phố, trên tập kiểm tra cuối: R² (0,898 / 0,849 / 0,828); MdAPE (11,2% / 14,9% / 14,5%); sai số trung vị theo triệu đồng/m² (8,9 / 17,5 / 33,4, với giá/m² trung vị 84,0 / 129,6 / 250,0); mức tăng văn bản phần CV / tập kiểm tra cuối (+0,018 / +0,019; +0,041 / +0,043; +0,063 / +0,062).
- Phải: sai số có dấu trung vị theo tháng, −2,8% → −3,4% → −5,2% (có sẵn: `H5b_tin_tuong_lai.png`).

**Nguồn:** TT4 Bảng 1, Bảng 10, 2.5.3; log_cham (MdAE).

### M14. Căn hộ: giá do dự án quyết định (0,8 phút) → E7, E8
**Thông điệp:** 67,6% phương sai của ln(giá/m²) chung cư Đà Nẵng nằm giữa các dự án; 71% của căn hộ chủ đầu tư V nằm giữa các đại đô thị (1–2% giữa phân khu cùng đại đô thị, 28% trong phân khu).
**Hình:** thanh chồng hai bộ + bảng nhỏ V trên tập kiểm tra cuối: phân khu mới trong đại đô thị đã có tin rao: MdAPE 11,2% (4 phân khu); thuộc đại đô thị chưa thấy: 17,2% (8 phân khu). Chung cư Đà Nẵng: dự án đã có tin 8,7%, dự án mới 18,6% (phần CV).
**Nguồn:** TT4 2.6, Bảng 11, Bảng 13.

## Kết (khoảng 1,5 phút)

### M15. Dùng được đến đâu, cần gì (1 phút, slide nhiều chữ) → F1, F2, F3
**Thông điệp:** đủ để tham khảo nhanh mặt bằng giá/m²; chưa đủ để định giá từng căn; thứ còn thiếu là dữ liệu.
**Hình:**
- Bảng "Dùng được / Chưa dùng được".
- 3 dòng "Cần gì": giá giao dịch; địa chỉ hoặc tọa độ từng căn; cập nhật theo thời gian.
- Nút "→ F1 App thử nghiệm".

**Nguồn:** TT4 2.5.2 (ý nghĩa), mục 4; T4 7.5.

### M16. Kết luận (0,5 phút)
1. Vị trí quyết định phần lớn giá/m², và các nguồn thông tin vị trí thay được cho nhau; bản đồ đáng giá nhất ở nơi ít dữ liệu giá.
2. Ở mức đơn vị, vị trí đã được khai thác gần hết; phần còn lại là vị trí và đặc điểm của từng căn.
3. Mô hình cuối đạt MdAPE 11–15% trên dữ liệu chưa thấy ở ba thành phố; văn bản mô tả là bước tăng vững nhất.

### END. Cảm ơn
Dòng nhỏ: "Phụ lục A–F: chi tiết, bảng số và kiểm tra" + nút sang mục lục phụ lục.

---

# PHỤ LỤC (làm kỹ, không giới hạn thời gian)

**PL0. Mục lục phụ lục** (bấm được).

## A. Dữ liệu và định vị
- **A1. Phễu 7 bước:** bảng đủ 7 bước; nguyên tắc lọc (chất lượng / phạm vi); độ lệch mẫu của tin thiếu tên đường (trung vị thấp hơn khoảng 16% với nhà, đất, biệt thự; cao hơn 39% với shophouse; Hòa Vang −30%, Ngũ Hành Sơn −26%). Nguồn: T2 Bảng 3, 3.2.2.
- **A2. Ngưỡng giá/m² thay cho p1–p99:** ba cách cắt (2.014 / 1.811 / 68 tin; đọc tay 37/40 giá thật, 10/10 giá thật, 17/20 lỗi nhập), quy tắc 8/10 đặt trước, bảng đọc tay hai đuôi. Nguồn: T2 Bảng 4–5.
- **A3. Khử tin đăng lại và diện tích sàn:** quy tắc (a) mô tả giống hệt hoặc (b) trùng đường, phường, giá, diện tích, rồi nối nhóm; chỉ (a) thì còn 89.120 tin; đọc tay (Bảng 6); ước 1–2,5% gộp nhầm; 202 tin ghi diện tích sàn. Nguồn: T2 3.2.4–3.2.5, Bảng 6.
- **A4. Ranh giới phường và định vị:**
  - Nghị quyết 1251; Kontur 2023 gộp 56 → 47 phường;
  - bảng kết quả tìm đơn vị (84,9% trên 51.511 tin; 85,7% trên phần CV);
  - chấm tay 80 đơn vị theo 4 tầng: đúng 99,0% [96,9; 100];
  - số tin có thể đổi nếu ranh giới lệch (1,5% / 1,4% / tối đa 10,2%).

  Nguồn: T2 Bảng 7; T3 Bảng 3–4, mục 4.
- **A5. Regex:** độ phủ trước và sau (độ rộng đường của nhà 18,4% → 56,4%; số tầng 31,7% → 86,1%); chấm mù 50 tin (93,1–100%); giá trị hợp nhất khớp nhãn 77,8–93,5%. Nguồn: T2 Bảng 8; T3 Bảng 10, 3.8.
- **A6. Danh sách đặc trưng:** đặc trưng bảng; mức giá khu vực (co về cấp trên, tính trong fold); 53 cột OSM; 55 cột ảnh; văn bản v7 (32 cột vector câu) và v8 (điểm Ridge + 13 cờ cụm từ và 2 số đo: độ sâu lô, diện tích sàn). Nguồn: T2 Bảng 9; T3 Phụ lục A; TT4 Bảng 2.
- **A7. Sáu phần dữ liệu:** bảng đủ (số tin, giá/m² trung vị / trung bình của phần CV và tập kiểm tra cuối, thông tin vị trí dùng được). Nguồn: TT4 Bảng 1.

## B. Thiết kế đánh giá
- **B1. Bốn kịch bản:** vì sao kịch bản chính là đơn vị chưa thấy; vì sao không chia theo phường (47 nhóm, KTC mô hình mốc [−0,22; 0,64]). Nguồn: T2 Bảng 10, 3.6.
- **B2. Chỉ số và KTC:**
  - thang log và thang gốc; MSE = (1 − R²) × 0,5235;
  - bootstrap theo nhóm đơn vị (2.973 nhóm từ 3.060 đơn vị), không học lại mô hình;
  - KTC của hiệu hẹp hơn KTC của từng R²;
  - "không phân biệt được với 0" không có nghĩa là bằng 0.

  Nguồn: T3 3.1.
- **B3. Quy tắc giữ và ghi trước:** phép quyết định và phép phân tích (bảng so sánh); ngưỡng 0,005 cho thành phần tốn kém; 96 phép tính từ tuần 3 (12 ở tuần 3, 84 ở tuần 4); bộ kiểm rò rỉ khi phép văn bản tăng > 0,02. Nguồn: T3 Bảng 2; T4 3.2.
- **B4. Tập kiểm tra cuối:** 8.324 tin (16,2%), chọn theo đơn vị, rải theo phường; khóa 12/11; rà soát lại bằng một phiên AI riêng trước khi mở (không phải người thứ hai); đóng băng bằng commit; 4 cam kết; mở một lần 26/11 (căn hộ V: 29/11). Nguồn: T2 3.6; T4 7.1–7.2.
- **B5. Độ ổn định:** 5 cách chia (v6 0,838–0,842); 3 seed (dao động 0,0006 với v6); kiểm lại mốc bằng md5 (R² ra đúng 0,8409741560). Nguồn: T2 3.7.2; T3 3.1.

## C. Vị trí
- **C1. Phân rã phương sai:** quận 42,2%, phường 19,6%, đơn vị 14,2%, còn lại 24,0%; R² điều chỉnh qua từng cấp (diện tích và loại hình 0,0629 → quận 0,4581 → phường 0,6420 → tên đường 0,7623 → đơn vị 0,7750). Nguồn: T2 3.3.2.
- **C2. Tọa độ và OSM theo kịch bản:**
  - ngẫu nhiên / tin tương lai: mỗi thứ thêm < 0,005;
  - phường chưa thấy: +0,372 và +0,075 (R² 0,36 → 0,73 → 0,81);
  - bỏ mức giá khu vực khỏi v3 ở kịch bản chính gần như không mất gì (−0,0004);
  - vì sao tọa độ thêm được khi đã có tên đường.

  Nguồn: T2 3.7.2, 3.7.4; T3 3.3.
- **C3. L0 và giá trị Shapley:** cách dựng L0 (22 cột, R² 0,445); ví dụ hai dạng (0,171 / 0,204); bảng bốn dạng ở hai kịch bản. Nguồn: TT4 2.2.1, Bảng 3; T4 4.1–4.2.
- **C4. Đường cong độ thưa:** cách làm 4 bước; Bảng 4 đủ (R² của L0, K1, K5; K5 − K1; văn bản); hai seed rút khác; tự đánh giá phương pháp. Ghi chú: "phần tăng khi thưa chủ yếu từ tọa độ và OSM" chỉ dựa trên đo riêng từng dạng so với L0 (độ dốc 2% − 100%: tọa độ +0,153, OSM +0,085, ảnh +0,042 có KTC chứa 0), không phải tách K5 − K1 theo dạng. Văn bản bù 21% [16; 28] ở lần rút chính, 19–44% qua ba lần rút. Nguồn: TT4 2.2.2; T4 Bảng 5–6, 17; `results/w6/do_abc/BAO_CAO_ABC.md` mục C.
- **C5. Ảnh vệ tinh:**
  - Sentinel-2 và lý do loại Esri (điều khoản);
  - 7 phép trên nền v4 (ResNet50, DINOv3, ảnh 0,6 m, phổ, địa hình), đều chứa 0;
  - theo nền: v2 +0,036, v3 +0,004, v4 −0,001;
  - vector ảnh tương quan với nước, cây xanh, xây dựng;
  - vì sao không huấn luyện lại bộ mã hóa (khoảng 1.900 đơn vị định vị được ở phần CV).

  Nguồn: T2 3.5.2; T3 Bảng 7–8, 3.5.1–3.5.2.
- **C6. So với nghiên cứu gốc:** London (130.557 giao dịch, 40.470 con đường; R² 80,7% → 83,1–84,7%); ba điểm khác; cách học chung và cách hai bước (hai bước kém ở cả 4 kịch bản). Nguồn: T2 3.5.3, 3.7.3, Bảng 12.
- **C7. Cách tách sai số giữa / trong đơn vị:** công thức G, T, G\*; ví dụ 2 đơn vị × 2 tin; bảng các bậc A_P → v8. Nguồn: T3 3.4; TT4 2.3.
- **C8. Phường → đơn vị:** đưa tọa độ và OSM từ cấp phường lên cấp đơn vị +0,037 [+0,028; +0,046]; MdAPE −2,8 điểm; 79% phần giảm nằm giữa các đơn vị. Nguồn: T4 4.5; TT4 Bảng 9.
- **C9. Kiệt và mặt tiền:**
  - bảng đủ, gồm các nhóm độ rộng kiệt;
  - cách tính bằng lời: so các tin trong cùng đơn vị, mỗi đơn vị một mức giá nền (fixed effects);
  - 206 / 238 đơn vị có đủ hai loại tin (đất / nhà);
  - theo quận từ −32% (Liên Chiểu) đến −44% (Hải Châu);
  - khối vị trí giải thích 17–22% phương sai trong đơn vị;
  - giới hạn: bộ đọc vị trí chưa đạt ngưỡng (86% / 72%), sai phân loại kéo mức chênh về 0.

  Nguồn: TT4 Bảng 8, 2.4.2; T4 5.7; số liệu: `results/w6/do_abc/BAO_CAO_ABC.md` mục B.
- **C10. Bộ tin rao thứ hai có tọa độ:** thiết kế "xáo tọa độ giữa các tin trong cùng đơn vị"; Bảng 7 đủ; đặc trưng vi mô; giới hạn (đổi thiết kế 3 lần sau khi thấy số, chỉ khoảng một tháng dữ liệu). Nguồn: TT4 2.4.2, Bảng 7; T4 4.5.
- **C11. TP. HCM khi phường chưa thấy:** chỉ mất 0,05–0,06 R², Đà Nẵng mất 0,43–0,50; lý do: mỗi quận TP. HCM có khoảng 12 phường. Nguồn: T4 Bảng 19, 6.2.

## D. Mô hình
- **D1. Bậc thang v0–v8 đầy đủ:** R² [KTC], ΔR², MdAPE, MAE, kết luận giữ / bỏ. Nguồn: T3 Bảng 5; TT4 Bảng 6; T4 Bảng 25.
- **D2. Đóng góp nhóm đặc trưng và SHAP:**
  - bỏ cờ −0,026; bỏ độ rộng đường −0,025;
  - các nhóm OSM (tiện ích −0,0060, đường −0,0049, khoảng cách −0,0026);
  - SHAP v6: mức giá phường (0,145) và khoảng cách tới trung tâm (0,139) đứng đầu; SHAP v8: điểm Ridge (0,273), tháng đăng thứ hai.

  Nguồn: T2 3.7.4; T4 5.4.3.
- **D3. v7:** che số qua 4 cổng (1 chỗ lộ thật đã sửa); PhoBERT → PCA 32; lần đầu giảm được phần sai số trong đơn vị; phép che / chưa che. Nguồn: T4 5.2, Bảng 9–10.
- **D4. v8:** TF-IDF (cụm 1–3 âm tiết, tối đa khoảng 50.000 cụm) → Ridge → 1 cột; chia lồng 5 fold; 15 cột ghi trước = 13 cờ cụm từ và 2 số đo (độ sâu lô, diện tích sàn); giữ 32 cột vector câu. Nguồn: TT4 2.4.1; T4 5.4.1, Bảng 2.
- **D5. Kiểm rò rỉ đầy đủ:**
  - quét từ vựng (2.339 cụm, 4,1% tổng độ lớn hệ số; bỏ hết còn +0,0172);
  - tin gần trùng (289 tin, 1,3% phần giảm);
  - tin mẫu (6 tin, 0,1%);
  - phép thử giả (placebo): +0,0004;
  - 5 cách chia (+0,0159 đến +0,0203);
  - kiểm toán mã;
  - tiếng lóng chỉ giá ở TP. HCM (906 tin) và Hà Nội (306 tin).

  Nguồn: TT4 2.4.1; T4 Bảng 14, 6.2.
- **D6. Văn bản giúp ở đâu:** cụm nặng nhất; mức giá theo tên đường chỉ lấy lại khoảng 7%; tên đường chưa thấy vẫn +0,0076; khi đơn vị đã thấy (chia ngẫu nhiên), mức tăng +0,0097 và 86% phần giảm nằm trong đơn vị. Nguồn: TT4 2.4.1; T4 Bảng 15–16.
- **D7. Các phép tinh chỉnh:** 7a–7d (T4 Bảng 11); XGBoost (40 cấu hình, thắng 2/40, ΔR² −0,0014); OSM nhiều bán kính (−0,0001); sửa định nghĩa "chợ" đúng nghĩa mà không thêm gì. Nguồn: T3 3.6–3.7; T4 5.3.
- **D8. Khai phá 50 ý:** 4 nhóm; 50 → 41 → 10 → 3; hiệu chuẩn trên v6 → v7; Holm–Bonferroni; v9 +0,0028. Nguồn: TT4 2.4.3; T4 5.5, Phụ lục D.
- **D9. Phân tích lỗi:**
  - theo nhóm: shophouse 23,1%, tin chỉ biết phường 17,7%, Hòa Vang 20,5%;
  - 30 tin sai nhất: 18 tin lỗi nhập;
  - theo mức giá (đọc theo giá dự đoán, không theo giá rao);
  - Moran's I 0,010 (p = 0,27): sai số không thành cụm theo không gian.

  Nguồn: T2 3.7.5; T3 3.9; T4 7.3.

## E. Đứng vững
- **E1. Phần CV và tập kiểm tra cuối, đủ các bậc:** Đà Nẵng v1, v3, v6, v7, v8; chung cư; TP. HCM; Hà Nội. Nguồn: T4 Bảng 25.
- **E2. Vì sao Đà Nẵng trên tập kiểm tra cuối cao hơn phần CV; các số xấu:** không đơn vị nào trùng với phần CV; phương sai y thấp hơn (0,456 so với 0,524); khoảng 1/5 chênh do cách chọn (ít nhóm đơn vị lớn); phần sai số giữa các đơn vị tăng (v8: 24,1% so với 15,5%); MdPE v8 dương (+0,6%). Nguồn: T4 7.2, Bảng 26.
- **E3. Sai số trên thang giá gốc:** phần CV (MAE, MdAE, RMSE, tỉ lệ tin sai < 10% và < 20%, ba thành phố); tập kiểm tra cuối (MdAE 8,9 / 17,5 / 33,4 triệu/m²); lệch theo mức giá (v8 +0,2% đến −3,1%). Nguồn: T4 Bảng 27, Hình 14; log_cham.
- **E4. Khoảng dự đoán:** hai cách lập T0, U0; độ phủ và độ rộng trên phần CV và tập kiểm tra cuối (v8 mức 90%, tập kiểm tra cuối: phủ 89,0–93,2%, rộng 65–81% giá đoán: T0 65,3%, U0 80,7%; TP. HCM 94%, Hà Nội 87%); ví dụ một tin đoán 50 triệu/m² thì khoảng 90% trải từ khoảng 33 đến 76 triệu. Nguồn: T4 Bảng 28–29, 7.3; TT4 2.5.2.
- **E5. Tin tương lai:** 11.273 tin (đã bỏ 272 tin có bản sao ở phần học); v8 R² 0,890, MdAPE 11,6%; sai số theo tháng; giới hạn (chỉ 3 tháng). Nguồn: T4 Bảng 30, 7.4, mục 8.
- **E6. TP. HCM và Hà Nội chi tiết:** thang h0 → h8s; hn_nen → hn_7e; bậc vector câu của Hà Nội; hai bậc văn bản +0,024 / +0,056 / +0,068. Nguồn: T4 Bảng 18, 20, 21, 6.3.
- **E7. Chung cư Đà Nẵng:** thang c0 → c6; tọa độ dự án không hơn vị trí cấp đường/phường; giá/m² trung vị giữa các dự án chênh khoảng 6 lần; c3_7e không được giữ (phép thử giả không đạt). Nguồn: T4 Bảng 22–23, Hình 9; TT4 2.6.1.
- **E8. Căn hộ chủ đầu tư V:**
  - dữ liệu (762.800 tin quét → 18.243 tin; 23 đại đô thị; 48 nhóm phân khu, trong đó 38 phân khu ghi rõ dùng ở kịch bản chính);
  - phân rã phương sai 71 / 1–2 / 28%;
  - thang c0 → c5;
  - bảng tình huống định giá;
  - tập kiểm tra cuối tách theo đại đô thị;
  - kiểm "vì sao OSM giúp" (kết luận theo luật ghi trước: chưa rõ);
  - có phân khu sai trung vị tới 60% (PK24 MdAPE 60,0%, đoán thấp; PK45 58,6%, đoán cao; cả hai thuộc đại đô thị chưa thấy; nguồn `results/vin/log_vin_tap_khoa_mo_ta.txt`);
  - 37,8% tin chỉ ghi tên đại đô thị.

  Nguồn: T4 6.6, Bảng 24; TT4 Bảng 11–13.

## F. Ứng dụng và tổng kết
- **F1. App thử nghiệm:**
  - chức năng: giá rao ước tính/m² (chữ của app: "giá rao ước tính", vì mô hình chỉ học giá rao), khoảng 90%, khối "So với khu vực" (khoảng giá rao phổ biến p10–p90 của phường × loại hình từ phần CV, vị trí của tin trên thanh, phép tách SHAP vì sao giá rao ước tính khác mức điển hình của khu vực, lịch sử giá rao theo tháng), lý do chính theo SHAP, cụm từ ảnh hưởng, sai số theo phường, cảnh báo;
  - hai ảnh kịch bản nhập tay để minh họa (Đà Nẵng: nhà trong kiệt; Hà Nội: biệt thự trong đại đô thị), không phải phép thử; ảnh Hà Nội che tên dự án thật, đặt lại tên file;
  - kiểm khớp với dự đoán đã chấm: lệch ≤ 1e-6 trên thang log;
  - 900 đầu vào biên (300 mỗi thành phố), không lỗi;
  - lệnh chạy: `python -m streamlit run poc/app.py`; nút `\href{http://localhost:8501}` mở app đang chạy lúc thuyết trình.

  Nguồn: T4 7.6; `poc/BAO_CAO_DEM.md`; `docs/app/SPEC_POC.md`; decision_log điểm 423–425.
- **F2. Dùng được đến đâu theo mục đích:**

  | Mục đích | Đánh giá | Số dẫn chứng (nguồn) |
  |---|---|---|
  | Tham khảo nhanh mặt bằng giá/m² | Dùng được, kèm khoảng giá | MdAPE 11–15% trên tập kiểm tra cuối; khoảng 90% phủ 89–93% (TT4 Bảng 10, 2.5.2) |
  | Căn hộ ở dự án đã có tin | Dùng được để tham khảo | MdAPE 8,7% (TT4 Bảng 13) |
  | Gợi ý giá cho người đăng, hỗ trợ môi giới | Chưa | Khoảng còn rộng; mục tiêu là giá rao (T4 7.3) |
  | Mở rộng sang khu vực ít dữ liệu | Chưa, có hướng | K5 R² 0,620 ở mức 2% so với 0,835; văn bản bù 21% (TT4 Bảng 4) |
  | Định giá từng căn thay thẩm định | Không | Khoảng rộng, giá rao, trôi theo thời gian (T4 7.5) |
  | Căn hộ ở dự án mới | Không | MdAPE 18,6% phần CV, 19,1% tập kiểm tra cuối (TT4 Bảng 10) |
  | V: phân khu mới trong đại đô thị đã có tin | Dùng được để tham khảo | MdAPE 9,6% phần CV, 11,2% tập kiểm tra cuối (4 phân khu), KTC rộng (TT4 Bảng 11–12) |
  | V: đại đô thị mới | Không | MdAPE 16,2% phần CV (12 phân khu), 17,2% tập kiểm tra cuối (8 phân khu); 24,9% ở kịch bản đại đô thị chưa thấy; có phân khu sai trung vị tới 60% (TT4 Bảng 11–12; `results/vin/log_vin_tap_khoa_mo_ta.txt`) |

- **F3. Dữ liệu còn thiếu và bằng chứng:** giá giao dịch (giá rao tăng theo tháng, tháng đăng là đặc trưng thứ hai của v8: T4 5.4.3); địa chỉ từng căn (77% sai số v6 trong đơn vị: T3 3.4; tin chỉ biết phường sai thêm 4,3 điểm MdAPE: T4 5.3; kiệt −37%, 1/3 không cho biết: TT4 Bảng 8; tọa độ từng tin + vi mô +0,032 trên tập kiểm tra riêng: TT4 Bảng 7); dữ liệu cấp dự án / cấp căn (67,6%: results/w4/log_vin_do_nhanh.txt; TT4 2.6.1 ghi 68%); tên phân khu ghi đúng (37,8%; R² c1 0,65 so với 0,18: T4 6.6); cập nhật liên tục (−2,8% → −5,2%: TT4 2.5.3).
- **F4. Giới hạn.** Nguồn: TT4 mục 4; T4 mục 9; T2, T3 mục 5.
- **F5. Hướng tiếp theo:** dữ liệu trước thuật toán; giao thức kiểm 7 bước cho dữ liệu có tọa độ từng căn. Nguồn: TT4 2.4.2; T4 4.5 (ý từ N5 mục 11).
- **F6. Quy trình và bài học; các đính chính qua từng tuần.** Nguồn: T2 mục 4; T3 mục 4; T4 mục 8; TT4 mục 3. Thêm hai đính chính phát hiện khi làm slide (02/12):
  - tóm tắt tuần 4 (30-11h, mục 2.5.2) ghi độ rộng khoảng 90% của v8 là "67–80% giá đoán"; đúng là 65–81% (tập kiểm tra cuối: T0 65,3%, U0 80,7%; T4 Bảng 29);
  - tóm tắt tuần 4 (mục 2.4.1) gọi cả 15 cột thêm cùng điểm Ridge là "cờ cụm từ"; đúng là 13 cờ cụm từ và 2 số đo (độ sâu lô, diện tích sàn; T4 Bảng 2).
- **F7. Tài liệu tham khảo.** Nguồn: TT4 mục 6; T4 mục 11; T2, T3 mục 7.

---

## Đã quyết (02/12)
1. L1, L2, L3: như đầu file.
2. App demo: phụ lục F1 gồm ảnh chụp đã che tên dự án thật, lệnh chạy, và nút mở `http://localhost:8501`.
3. Phụ lục xếp theo nhóm A–F, có mục lục bấm được.
4. Hình: dùng bốn hình trong `figures/bao_cao_w4/tom_tat_30-11h/`; vẽ mới M5, M6, M7, M14 bằng `reports/final/slide/ve_hinh_slide.py`; M2 vẽ bằng TikZ. Không dùng H1–H7 cũ.

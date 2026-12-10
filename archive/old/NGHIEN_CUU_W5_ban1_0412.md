# Bản ghi nghiên cứu tuần 5 (Bước B) — bản 1, 02/12/2026

**Trạng thái: đề xuất, chờ duyệt. Chưa chạy thí nghiệm nào.** Tư liệu nền, số liệu kiểm dữ liệu và nguồn ngoài ở `docs/w5/BUOC_A_TU_LIEU.md` (gọi tắt **[A]**). Báo cáo tóm tắt tuần 4 gọi tắt **[TT4]**; `results_summary.md` gọi tắt **[RS]**.

Bản này cố ý đề xuất **rộng**: khoảng 30 hướng. Mục 9 thu hẹp lại thành thứ tự ưu tiên và các việc cần anh quyết.

## Quy ước ghi ước đoán (rút từ lịch sử lệch, [A] mục 3)
- Mỗi hướng có ΔR² ước trên **phần CV nhà đất Đà Nẵng, kịch bản đơn vị chưa thấy, so với v8**, trừ khi ghi khác. Kèm mức tự tin (thấp / vừa).
- **Hướng gom nhiều tín hiệu yếu ở n lớn** (văn bản, đặc trưng vi mô): khoảng trực giác đã nới gấp đôi về phía tăng, vì lịch sử đoán thấp có hệ thống.
- **Bài toán có dưới 50 nhóm** (phân khu V, dự án chung cư Đà Nẵng): chỉ ghi chiều và cỡ thô, **không ước điểm**.
- Hướng có giá trị chính không nằm ở R² (giải thích, use case) thì ghi giá trị đó, không ép ra ΔR².

---

## 0. Việc phải làm trước: cách đánh giá mới

**Hiện trạng.** Tập kiểm tra cuối của mọi thị trường đã mở (26/11 nhà đất, 29/11 căn hộ V và Kaggle). Chấm v9+ trên đó thì không còn là đánh giá độc lập. Dữ liệu Hugging Face dừng ở 31/03/2026 ([A] 1.1), nên không có "dữ liệu đến sau" từ cùng nguồn.

| Mã | Cách | Được gì | Cái giá |
|---|---|---|---|
| **E1** | **Tập kiểm tra tuần 5 cắt từ phần CV**: chọn khoảng 15% nhóm đơn vị (phân tầng theo phường, seed mới, ví dụ 2026), đóng băng và commit md5 trước mọi thí nghiệm w5; chỉ chấm một lần ở cuối w5. Mô hình nền v8 chạy lại trên 85% còn lại. | Cùng phân bố; rẻ; dùng được ngay | Các đơn vị này đã góp vào việc chọn v1–v8, nên lệch lạc quan cho **v8**; còn so sánh **v8 với ứng viên mới** thì vẫn công bằng. Mất 15% dữ liệu học. Số mới không so thẳng với số cũ: phải chạy lại mốc v8. |
| **E2** | **Tập ngoài theo không gian: Quảng Nam cũ**, nay thuộc thành phố Đà Nẵng, cùng bộ Hugging Face, chưa từng đụng tới | Kiểm đúng use case "khu vực mới, ít tin" và "Đà Nẵng mới" | Thị trường khác (ven đô, Hội An, Tam Kỳ), phải dựng lại vị trí và OSM; số tin chưa đếm (máy ảo không đọc được bộ toàn quốc; cần LLM đếm). Đo chuyển giao, không đo cùng phân bố. |
| **E3** | **Theo thời gian**: học đến 12/2025, kiểm 1–3/2026 (như AD11) | Đúng câu hỏi trôi giá | Tin 1–3/2026 đã nằm trong phần CV của mọi mô hình cũ; dùng được để **so các ứng viên với nhau**, không phải tập độc lập. |
| **E4** | **Luật chặt hơn trên phần CV**: ngân sách phép quyết định cho cả w5 (ví dụ ≤ 12), Holm cho cả ngân sách, dương ở 5/5 lần chia s42–s46, khai báo trước | Không tốn dữ liệu | Vẫn còn lệch do chọn trên cùng dữ liệu |
| E5 | Căn hộ: **đại đô thị của chủ đầu tư khác** (cùng bộ, Hà Nội và TP. HCM) làm tập ngoài cho bài toán "đại đô thị mới" | Đúng kịch bản khó nhất của V | Khác thương hiệu; phải gán tên dự án lại |
| E6 | Dữ liệu sau 03/2026 từ nguồn khác (giấy phép phải cho phép) | Kiểm thời gian thật | Chưa có nguồn; không cào |

**Đề xuất:** E1 + E4 cho mọi phép quyết định nhà đất Đà Nẵng; E3 cho các hướng về thời gian; E2 làm phép chuyển giao một lần ở cuối (sau khi đếm đủ tin); căn hộ dùng E5 và báo kèm "không ước điểm".
**Cần anh quyết:** chọn tổ hợp này hay khác; mức ngân sách phép quyết định.

---

## 1. Câu 1: khách hàng muốn biết giá chủ đầu tư rao cho dự án mới có hợp lý không

**Hiện trạng.**
- Dự án mới được đoán kém. Chung cư Đà Nẵng: MdAPE 18,6% khi dự án mới, 8,7% khi dự án đã có tin. Căn hộ V: phân khu mới 10,8% (CV), 13,3% (tập kiểm tra cuối); đại đô thị mới 24,9% ([TT4] Bảng 11, 13).
- Dữ liệu trộn giá sơ cấp (chủ đầu tư, đại lý mở bán) với giá thứ cấp. Cờ quảng cáo mở bán: chung cư Đà Nẵng 30,7%; V ở Hà Nội 9,8%, TP. HCM 22,1% ([RS] AC8; BAO_CAO_VIN).
- Mô hình học **giá rao**, không có giá giao dịch.

**Nhận định.** Với người mua, câu hỏi "đắt không" cần hai mốc mà hiện chưa có: (a) **giá thứ cấp của các dự án tương đồng**, và (b) **mức phần bù sơ cấp thường gặp**. Phần bù này là phần giá dự án mới cao hơn thứ cấp vì mới, có chính sách thanh toán, chiết khấu, hỗ trợ lãi suất. Tài liệu presale ở Singapore và Israel cho thấy phần bù này tồn tại và đổi theo thời điểm mở bán ([A] mục 5). Sai số 18–25% với dự án mới thì **quá rộng để phán một mức chênh 10%**. Sản phẩm trung thực là: "giá này nằm ở đâu so với dự án tương đồng và so với mức phần bù thường gặp", kèm danh sách dự án so sánh. Không phải một nhãn "đắt/rẻ".

**User story.** Là người mua căn hộ ở dự án mới mở bán, tôi muốn biết giá chủ đầu tư rao cao hơn giá thứ cấp của 5–10 dự án tương đồng gần đó bao nhiêu %, và mức đó có vượt phần bù sơ cấp thường gặp không. Từ đó tôi quyết định thương lượng, chờ, hay mua thứ cấp.

| Mã | Hướng | Giá trị ước | Chi phí | Rủi ro | Cách kiểm |
|---|---|---|---|---|---|
| 1a | **Đo phần bù sơ cấp trong cùng dự án**: hồi quy hiệu ứng cố định theo dự án (như phép kiệt/mặt tiền), so tin quảng cáo mở bán với tin thứ cấp, kiểm soát diện tích, phòng, tháng. Chạy trên chung cư Đà Nẵng, V, và chung cư toàn quốc (762.800 tin gốc). | Ước phần bù: +3% đến +15% (tự tin thấp; có thể âm nếu tin mở bán là giá "từ"). Có hàng nghìn tin trong các dự án nên KTC sẽ hẹp. | Thấp (dữ liệu có sẵn) | Cờ quảng cáo đọc bằng regex, chưa đo độ đúng; giá "chỉ từ" kéo lệch | Đọc tay 50 tin để đo cờ; phép giả: xáo cờ trong dự án |
| 1b | **Bộ so sánh dự án tương đồng**: kNN trên bảng cấp dự án (vị trí, OSM, chiều cao, năm, phân khúc, chủ đầu tư; xem câu 3) → giá thứ cấp trung vị của các dự án gần nhất | MdAPE dự án mới không chắc tốt hơn c3 (15–22%); giá trị chính là **minh bạch** (cho thấy so với ai) | Vừa | Ít dự án ở Đà Nẵng | Bỏ từng dự án một (leave-one-project-out) |
| 1c | **Khoảng dự đoán theo cụm dự án** (conformal Mondrian hoặc theo cụm): báo giá mở bán nằm trong hay ngoài khoảng 80% → cờ "cần xem lại" | Độ phủ đúng theo nhóm; hiện khoảng 90% của V chỉ phủ 84% ở phân khu mới | Thấp | Ít dự án nên khoảng rất rộng | Độ phủ theo dự án trên E5 |
| 1d | **Giá hiệu dụng** của chính sách bán: bóc chiết khấu %, ân hạn gốc lãi, tiến độ thanh toán từ mô tả (LLM, câu 4 T-c) rồi quy về giá hiện tại | Phân tách "giá danh nghĩa" với "giá thật phải trả" | Vừa | Nhiều tin không ghi đủ | Đọc tay |
| 1e | Dữ liệu nội bộ chủ đầu tư V (giá bán sơ cấp thật, giá giao dịch thứ cấp) | Lớn nhất; thay giá rao bằng giá thật | Phụ thuộc công ty | Bảo mật, quyền dùng | — |

**Ưu tiên:** 1a (rẻ, mới, trả lời thẳng) → 1c → 1b (sau câu 3) → 1d. 1e: hỏi công ty.

---

## 2. Câu 2: phương pháp, mô hình và app giúp ai, giải quyết gì

**Hiện trạng.** Độ chính xác: nhà đất MdAPE 11–15%, khoảng 90% rộng khoảng 65–81% giá đoán ở Đà Nẵng; căn hộ dự án mới 13–25% ([TT4] 2.5.2, 2.6). Theo thời gian đoán thấp dần tới −5,2% sau 3 tháng. App PoC đã có: định giá một tin, so với khu vực, lý do chính, lịch sử giá theo tháng (`poc/HUONG_DAN.md`). Dữ liệu là giá rao, **giấy phép phi thương mại** ([A] 1.1).

**Nhận định.** Với sai số hiện tại, mô hình **đủ cho mức tổng hợp** (mặt bằng khu vực, xu hướng, sàng lọc), **chưa đủ để định giá từng căn** cho quyết định tiền thật. Câu chuyện nên chuyển từ "xây mô hình dự đoán" sang "**hệ thống tham chiếu giá minh bạch từ tin rao**": mặt bằng theo đơn vị và tháng, giải thích vì sao, cảnh báo tin lệch, và mức bất định đi kèm.

| Người dùng | Nhu cầu (user story rút gọn) | Mô hình hiện đáp ứng? | Thiếu gì | Hướng cải tiến |
|---|---|---|---|---|
| **Người mua / bán cá nhân** | "Giá rao này cao hay thấp so với khu vực, vì sao" | Có, ở mức tham khảo (PoC) | Khoảng rộng; giải thích văn bản là hộp đen | 6.4 (tách điểm văn bản), 1c |
| **Môi giới** | Định giá nhanh khi nhận tin; so sánh khách quan khi thuyết phục chủ nhà | Có | Danh sách so sánh | 1b, 6.6 |
| **Chủ đầu tư V: kinh doanh** | Đặt giá mở bán phân khu mới; theo dõi giá thứ cấp từng đại đô thị; so với đối thủ cùng khu | Một phần: phân khu trong đại đô thị đã có tin 11%; đại đô thị mới 17–25% | Chỉ số theo tháng; phần bù sơ cấp; dữ liệu đối thủ | 5b-i, 1a, E5 |
| **Chủ đầu tư V: chiến lược / đầu tư quỹ đất** | Ước giá tại vị trí chưa có dự án | Có tín hiệu (OSM giúp ở đại đô thị chưa thấy) | Bảng cấp dự án; tuổi, phân khúc | câu 3 |
| **Ngân hàng: giám sát danh mục tài sản bảo đảm** | Định giá lại hàng loạt, phát hiện khu giảm giá | Đủ ở mức tổng hợp | Giá giao dịch; chỉ số thời gian; khoảng theo vùng | 2-idx, 1c |
| **Ngân hàng: thẩm định từng khoản vay** | Giá trị một căn cho LTV | **Chưa đủ** (sai số 11–15%, giá rao) | Giá giao dịch, kiểm định độc lập | Chỉ dùng làm kiểm tra chéo cho thẩm định viên |
| **Cơ quan nhà nước** | Luật Đất đai 2024 yêu cầu bảng giá đất theo nguyên tắc thị trường, ban hành hằng năm | Chưa dùng | So giá rao với bảng giá đất theo tuyến đường | **7.1** |
| **Nội bộ dự án nghiên cứu** | Biết dữ liệu nào đáng mua / thu | Có (đường cong độ thưa, Shapley vị trí) | — | — |

**Hướng (không ước ΔR²; giá trị là use case):**
- **2-idx. Chỉ số giá rao theo tháng** (rolling time dummy hoặc hedonic imputation, chuẩn Eurostat RPPI) theo quận, đại đô thị. Đây là sản phẩm cho ngân hàng và chủ đầu tư, đồng thời sửa trôi giá: dự báo = mô hình × chỉ số. Ước: MdPE theo tháng từ −2,8/−3,4/−5,2% về khoảng ±2% (tự tin vừa; AA2 cho thấy trong cùng đơn vị giá tăng +36,5% từ 6/2025 đến 3/2026). Kiểm bằng E3.
- **2-gp. Giấy phép**: dùng trong công ty phải xin phép TiniX AI, hoặc chuyển sang dữ liệu nội bộ. Cần ghi vào phần "giới hạn" của câu chuyện.
- **2-story.** Viết lại mục "ý nghĩa" của báo cáo cuối theo bảng trên: mỗi người dùng → độ chính xác đủ hay không → cần gì nữa.

**Ưu tiên:** 2-idx (cao: vừa là sản phẩm vừa sửa lỗi đã biết) → 2-story → 2-gp (hỏi công ty).

---

## 3. Câu 3: vì sao một số dự án có giá nền khác hẳn

**Hiện trạng.** Chung cư Đà Nẵng: 68% phương sai ln(giá/m²) nằm giữa các dự án; 5 dự án cực đoan chiếm 41–49% tổng bình phương sai số ([RS] AC8). V: 71% giữa đại đô thị, 1–2% giữa phân khu cùng đại đô thị. OSM giúp ở V nhưng không giúp ở chung cư Đà Nẵng. Chưa có biến cấp dự án nào ngoài vị trí.

**Giả thuyết về giá nền dự án** (mỗi giả thuyết kèm biến đo được):
- H3.1 Vị trí vĩ mô: khoảng cách tới trung tâm, biển, sông; giá đất nhà nước của tuyến đường mặt tiền dự án (bảng giá đất).
- H3.2 Thương hiệu chủ đầu tư và phân khúc (hạng sang, trung cấp, nhà ở xã hội). Đo bằng bảng tra tay từ tên dự án (thông tin công khai), cộng mức giá/m² của dự án khác cùng chủ đầu tư.
- H3.3 Tuổi và trạng thái: đang xây / mới bàn giao / cũ. Đo bằng năm xuất hiện công trình trong Open Buildings 2.5D (2016–2023), `start_date` của OSM, cụm "bàn giao", "sổ hồng".
- H3.4 Chiều cao và quy mô: chiều cao tòa (Open Buildings), số tòa, diện tích khu.
- H3.5 Tiện ích nội khu: mật độ POI trong ranh dự án (OSM), cụm "hồ bơi", "trường liên cấp".
- H3.6 Pháp lý: sở hữu lâu dài, 50 năm, condotel/officetel (regex hoặc LLM gộp theo dự án).
- H3.7 Cơ cấu căn: diện tích trung vị, tỉ lệ studio/duplex (căn nhỏ có giá/m² cao hơn).
- H3.8 Kênh bán: tỉ lệ tin sơ cấp (câu 1a).

**Hướng:**
| Mã | Hướng | Ước | Chi phí | Rủi ro | Cách kiểm |
|---|---|---|---|---|---|
| 3a | **Bảng cấp dự án toàn quốc** từ 762.800 tin chung cư (Hà Nội và TP. HCM có hàng trăm dự án, so với 85 ở Đà Nẵng) | Đủ số nhóm để ước KTC; nền cho 1b, 5 | Vừa–cao (gán tên dự án, tọa độ dự án) | Tên dự án viết nhiều kiểu | Mẫu đọc tay, như luật gán dự án Đà Nẵng (đúng 27/28) |
| 3b | **Mô hình hai tầng**: tầng căn ước hiệu ứng dự án (đã kiểm soát diện tích, phòng, tầng, tháng); tầng dự án hồi quy hiệu ứng đó lên H3.1–H3.8 (tuyến tính + EBM) | Phần phương sai giữa dự án giải thích được: vị trí 40–60%, chủ đầu tư/phân khúc +10–20%, tuổi +5–10% (tự tin thấp; Đà Nẵng không ước điểm) | Vừa | Thương hiệu và vị trí tương quan mạnh | Shapley R² theo nhóm biến; bỏ từng dự án một |
| 3c | **MGWR ở tầng dự án**: hệ số (vd. thương hiệu, khoảng cách trung tâm) đổi theo không gian | Bản đồ "yếu tố X đáng giá bao nhiêu ở đâu" | Vừa | Cần ≥ vài trăm dự án | So AICc với mô hình toàn cục |
| 3d | Áp ngược cho nhà đất: "giá nền đơn vị" = hiệu ứng đơn vị ước từ mô hình hỗn hợp, hồi quy lên bảng giá đất, OSM, văn bản tổng hợp | Trả lời "vì sao đường A đắt hơn đường B" | Vừa | — | — |

**Ưu tiên:** 3a + 3b (cao: phục vụ cả câu 1, 5, 6, 7) → 3d → 3c.

---

## 4. Câu 4: cải tiến cách dùng văn bản

### 4.0 Kiểm v8 so với trần tuần 3 (chi tiết ở [A] mục 2)
- **Không vi phạm.** Trần 0,877 = v6 (0,841) + phần giữa đơn vị của v6 (0,036), và chỉ ràng buộc *thông tin cấp đơn vị*. Từ v6 đến v8: phần giữa giảm 0,036 → 0,021, phần trong 0,123 → 0,114. R² 0,865 < 0,877. Văn bản là thông tin riêng từng tin, nên phần giảm trong đơn vị nằm ngoài phạm vi trần đó.
- **Trần cấp đơn vị còn lại cho v8: khoảng 0,886.** **Trần do nhiễu giá rao: khoảng 0,97–0,99, rất lỏng.** Khoảng trống có thể còn lớn, nhưng phần lớn nằm **trong đơn vị** (0,114).
- **Vì sao ước đoán v8 lệch:** đo sai thành phần (chỉ nhìn phần trong đơn vị, trong khi 2/3 mức tăng ở phần giữa), đánh giá thấp việc gom 50.000 tín hiệu yếu, và coi vector câu là "đã dùng văn bản".
- **Hệ quả cho đề xuất:** hướng văn bản nên nhắm **phần trong đơn vị** (còn 0,114), và ước theo quy ước nới gấp đôi.

### 4.1 Các hướng
| Mã | Hướng | ΔR² ước so với v8 (tự tin) | Chi phí | Rủi ro | Cách kiểm |
|---|---|---|---|---|---|
| T-a | Biến thể Ridge rẻ: TF-IDF ký tự 2–5 (T09 chưa chạy), alpha và min_df chọn lồng trong fold | +0,000 đến +0,004 (vừa) | Thấp (CPU, vài giờ) | Chọn tham số trên CV | E1 + E4 |
| T-b | **Tinh chỉnh bộ mã hóa tiếng Việt có giám sát** (PhoBERT hoặc bge-m3 bản tiếng Việt, đầu hồi quy trên y), điểm ngoài fold xếp chồng như Ridge | +0,000 đến +0,020 (thấp). Tài liệu: BoW + GBDT gần ngang BERT tinh chỉnh | **Cao: cần GPU** (nhúng không tinh chỉnh trên CPU đã mất 1.016 phút); Kaggle hoặc Colab miễn phí | Học thuộc tin đăng lại; lệch giữa fold trong và ngoài | Phép giả xáo văn bản; nhóm gần trùng |
| T-c | **LLM bóc đặc trưng có cấu trúc kèm độ tin cậy**: mặt tiền/kiệt, độ rộng và độ sâu kiệt, ô tô vào, số tầng, pháp lý, hiện trạng, kinh doanh. Thay regex (hiện đúng 72–86%) | +0,002 đến +0,015 (thấp–vừa). Vị trí mặt tiền/kiệt giải thích 17–22% phương sai trong đơn vị sau kiểm soát ([TT4] 2.4.2), nhưng điểm Ridge đã lấy một phần | Thấp–vừa: API rẻ (Jev khoảng 0,042 USD/triệu token đầu vào → vài USD cho 50 nghìn tin) hoặc LLM mở chạy GPU | Văn bản rời máy (tin rao công khai, nhưng phải che số điện thoại); LLM tự tin quá mức | Đo trên 150 tin gán tay mù; ngưỡng precision ≥ 0,9 như cũ |
| T-d | **Phát hiện đặc trưng từ phần dư (kiểu GenZ)**: LLM đọc cặp tin cùng đơn vị có phần dư chênh nhiều nhất, đề xuất đặc trưng ngữ nghĩa, rồi bóc bằng T-c | +0,000 đến +0,012 (thấp); điểm mới cao | Vừa | **Nhiều phép thử ngầm**: phải khóa danh sách đặc trưng trước khi chấm | Đề xuất trên một nửa phần học, chấm trên E1 |
| T-e | **Láng giềng văn bản**: giá/m² trung vị của k tin học giống nhất (cosine TF-IDF), bỏ tin cùng nhóm bất động sản | +0,001 đến +0,010 (vừa) | Thấp | Đăng lại cùng bất động sản (đã chia fold theo nhóm) | Phép giả; nhóm gần trùng |
| T-f | **Ridge học chung ba thành phố** (từ vựng chung, thêm biến thành phố): ABC cho thấy Ridge yếu khi ít dữ liệu | Đà Nẵng +0,001 đến +0,008 (thấp) | Thấp | Từ ngữ khác vùng (kiệt / hẻm / ngõ) | So từng thành phố |
| T-g | Văn bản cho căn hộ: điểm Ridge **gom theo dự án** (mô tả của các tin khác trong cùng dự án) | Căn hộ: không ước điểm | Thấp | Rò rỉ giá của chính dự án ở kịch bản dự án mới | Chỉ dùng tin học |

**Ưu tiên:** T-c (rẻ, phục vụ cả câu 5, 6) → T-e → T-a → T-d (sau T-c) → T-f → T-b (đắt nhất, ước thấp nhất so với chi phí).

---

## 5. Câu 5: căn hộ chung cư

### 5a. Đặc trưng: có, đã dùng, có thể dựng
Đã đo ở Bước A ([A] 1.2) và đo thêm 02/12 bằng `src/tools/pq_thuan_python.py` (chỉ phần CV, chỉ số tổng hợp):
- **Tầng của căn:** không có cột; regex đọc được khoảng 50% tin ở Đà Nẵng nhưng không đạt precision (0,44–0,64), nên chưa dùng. V đang dùng (đạt trên mẫu rất nhỏ).
- **Năm xây / bàn giao:** không có trong dữ liệu. Dựng được từ nguồn ngoài.
- **Thời gian rao / độ "hot":** chỉ có `published_at`. Số lần đăng lại (`n_ban_sao`, số bản bị gộp khi khử trùng lặp): **47,6%** tin chung cư Đà Nẵng và **41,9%** tin V có từ 2 bản trở lên; 17,8% và 16,1% có từ 3 bản. Tin quảng cáo mở bán đăng lại nhiều hơn một chút (49,1% so với 46,9%; V 44,7% so với 41,4%). Khoảng ngày giữa lần đăng đầu và cuối, và việc đổi giá giữa các lần, **cần dựng lại từ dữ liệu trước khử trùng lặp** (chưa có cho căn hộ).

| Nhóm | Đặc trưng đề xuất | Cách dựng | Dùng cho |
|---|---|---|---|
| Căn | tầng; **tầng tương đối** = tầng / số tầng tòa; căn góc; số phòng ngủ trên diện tích; loại căn (studio, duplex, penthouse, khối đế); hướng ban công (có, 50,4%); view biển/sông/hồ | LLM (T-c); số tầng tòa từ Open Buildings (chiều cao / khoảng 3 m) hoặc OSM `building:levels`; view kiểm chéo bằng khoảng cách tới mặt nước + chiều cao | dự đoán, giải thích |
| Tòa / dự án | **tuổi tòa** (năm xuất hiện trong Open Buildings), trạng thái (đang xây / đã bàn giao), chiều cao, quy mô, tiện ích nội khu, chủ đầu tư, phân khúc | nguồn ngoài + bảng tra tay | câu 3, câu 1 |
| Pháp lý | sổ hồng / HĐMB / 50 năm / condotel | LLM | dự đoán |
| Giao dịch | sơ cấp hay thứ cấp; chiết khấu %; tiến độ thanh toán; hỗ trợ lãi suất → giá hiệu dụng | LLM (1d) | câu 1 |
| **Thanh khoản** | số lần đăng lại; số ngày từ lần đăng đầu; giảm giá giữa các lần đăng; **số tin cạnh tranh cùng dự án trong tháng** (áp lực cung) | dữ liệu trước khử trùng lặp | giải thích; chỉ báo thị trường (chủ yếu để mô tả, cẩn thận khi đưa vào dự đoán vì là hậu quả của giá) |
| Chi phí sở hữu | phí quản lý, chỗ đậu ô tô | LLM | giải thích |

### 5b. Việc sâu hơn, nhất là với chủ đầu tư V
| Mã | Việc | Giá trị ước | Chi phí |
|---|---|---|---|
| 5b-i | **Chỉ số giá theo đại đô thị theo tháng** (2-idx áp cho V) | Sản phẩm trực tiếp cho công ty | Thấp |
| 5b-ii | **Mức đại đô thị làm điểm xuất phát + hiệu chỉnh căn**: phép đã gợi ý trong BAO_CAO_VIN, chưa chạy | MdAPE phân khu mới trong đại đô thị đã có tin: kỳ vọng ngang hoặc tốt hơn 9,7% (không ước điểm, 14 phân khu) | Rất thấp |
| 5b-iii | Phần bù sơ cấp của V so với thứ cấp cùng đại đô thị (1a) | Chính sách giá | Thấp |
| 5b-iv | **So V với đối thủ** cùng khu (bảng cấp dự án 3a; E5) | Định vị thương hiệu: phần bù thương hiệu sau khi kiểm soát vị trí | Vừa |
| 5b-v | Mô hình cho ít nhóm: **GPBoost** (hiệu ứng ngẫu nhiên đại đô thị/phân khu + quá trình Gauss theo tọa độ), **TabPFN-3** (bảng nhỏ) | Không ước điểm; kỳ vọng ổn định hơn cây ở 26 nhóm | Vừa (cài thư viện; TabPFN cần đọc giấy phép) |
| 5b-vi | Tồn kho và thanh khoản thứ cấp theo phân khu (5a, nhóm thanh khoản) | Chỉ báo cho bộ phận kinh doanh | Thấp |
| 5b-vii | **Dữ liệu nội bộ V** (giá bán thật, tầng, căn, ngày bàn giao) | Lớn nhất | Phụ thuộc công ty |

### 5c. Có nên tự thu thập / tự sinh dữ liệu
- **Nguồn hợp lệ, xếp theo giá trị** ([A] mục 6):
  1. Dữ liệu nội bộ công ty (nếu được phép);
  2. bảng giá đất nhà nước (văn bản công khai);
  3. Google Open Buildings 2.5D (CC BY 4.0 / ODbL: chiều cao, năm xuất hiện công trình);
  4. OSM (đã có);
  5. Meta Relative Wealth Index (CC BY 4.0);
  6. ghi tay thuộc tính của khoảng 100–300 dự án từ trang công khai (năm bàn giao, số tầng, chủ đầu tư). Đây là nhập liệu nhỏ, không phải cào, nhưng phải đọc điều khoản của trang nguồn.
- **Dữ liệu tổng hợp (synthetic):** không tạo thêm thông tin về giá thật, nên **không nâng độ chính xác**. Chỉ hữu ích để: kiểm pipeline và app; chia sẻ bản giả của dữ liệu nội bộ khi không được đưa bản thật ra ngoài; mô phỏng kịch bản (vd. thị trường thưa).
- **Databricks:** là nền tảng tính toán, không phải dữ liệu. Bản miễn phí chỉ có serverless và không dùng cho mục đích thương mại. Ở cỡ 50 nghìn – 300 nghìn tin, máy cá nhân đủ. Chỉ đáng cân nhắc nếu công ty đã có Databricks và muốn đưa pipeline vào vận hành.
- **Rủi ro chung:** giấy phép phi thương mại của bộ Hugging Face; bảo mật dữ liệu nội bộ; không cào.

**Ưu tiên câu 5:** 5b-ii (gần như miễn phí) → 5a qua T-c → 5b-i → 3a/5b-iv → 5b-v.

---

## 6. Câu 6: mở rộng khả năng giải thích

**Hiện trạng.** TreeSHAP cho v8: điểm văn bản đứng đầu (0,273), sau đó là tháng đăng, mức giá phường, độ rộng đường ([RS] AD6). Hồi quy hiệu ứng cố định cho kiệt/mặt tiền cho mức chênh dạng e^β. PoC có "lý do chính" và "so với khu vực".

**Khoảng trống:**
1. Đặc trưng nặng nhất (điểm văn bản) là hộp đen.
2. SHAP chia công tùy ý giữa các nguồn vị trí thay được cho nhau (đã thấy ở Shapley vị trí).
3. Không có hệ số thay đổi theo không gian.
4. Giải thích không kèm độ bất định.
5. SHAP không phải tác động nhân quả.

| Mã | Hướng | Được gì | Chi phí | Ghi chú |
|---|---|---|---|---|
| 6.1 | **Tách điểm văn bản theo chủ đề**: Ridge tuyến tính nên điểm = Σ hệ số × trọng số cụm, tách chính xác. Gom cụm thành nhóm (vị trí, đặc điểm nhà, pháp lý, quảng cáo) → "mô tả kéo giá lên +x% vì nhắc gần biển, xuống −y% vì kiệt" | Mở hộp đen lớn nhất, tách chính xác | **Rất thấp** | Chỉ cần gán nhóm cho khoảng 2.000 cụm nặng nhất |
| 6.2 | **EBM / GA2M** song hành: mô hình cộng tính + cặp tương tác, đường cong từng biến | Hộp kính; đo mất bao nhiêu R² so với v8 (ước −0,01 đến −0,04) | Thấp (cài `interpret`) | Nếu chỉ mất ít thì có thể làm mô hình giải thích chính |
| 6.3 | **GeoShapley**: tách hiệu ứng vị trí nội tại + tương tác vị trí × đặc trưng | Bản đồ "mặt tiền/diện tích đáng giá bao nhiêu ở từng khu" | Vừa (tính nặng) | Gộp tọa độ + OSM thành một "người chơi" vị trí |
| 6.4 | **MGWR** trên mô hình hedonic tuyến tính | Hệ số theo không gian, mỗi biến một thang | Vừa | Câu 3c |
| 6.5 | **Giải thích bằng ví dụ**: 5 tin so sánh gần nhất (T-e, 1b) | Người dùng tin hơn | Thấp | |
| 6.6 | **Mô hình hỗn hợp nhiều cấp** (quận → phường → đơn vị, có co về cấp trên) → "giá nền đơn vị" kèm KTC | Giá nền có độ bất định | Thấp–vừa | Nền cho 3d |
| 6.7 | Tác động có kiểm soát (double ML / hiệu ứng cố định) cho vài biến quan trọng (kiệt, lô góc, sổ) | Số dạng "kiệt rẻ hơn 37%" có cơ sở hơn SHAP | Vừa | Mở rộng phép ABC |
| 6.8 | Khoảng dự đoán theo vùng/loại (conformal Mondrian) | Độ bất định cho từng lời giải thích | Thấp | 1c |

**Ưu tiên:** 6.1 (gần như miễn phí, tác động lớn nhất) → 6.2 → 6.6 → 6.3.

---

## 7. Câu 7 và 7b: điểm mới và công cụ "niche"

### 7.0 Đánh giá thẳng
Hiện điểm mới gồm: tách sai số giữa/trong đơn vị để định hướng thông tin cần tìm; Shapley vị trí; đường cong độ thưa; văn bản có kiểm rò rỉ kỹ, lặp lại ở 3 thành phố và trên tập kiểm tra cuối. Phương pháp chặt chẽ nhưng từng mảnh đều là kỹ thuật đã biết. **Điểm mới đáng giá nhất nằm ở chỗ đặt bài toán**, không ở thuật toán. Ba hướng dưới đây có khả năng tạo khác biệt thật.

### 7.1 Giá thị trường so với bảng giá đất nhà nước theo tuyến đường (đề xuất mạnh nhất)
- **Bối cảnh:** Luật Đất đai 2024 yêu cầu bảng giá đất theo nguyên tắc thị trường, ban hành hằng năm từ 01/01/2026. Đà Nẵng hiện vẫn dùng bảng cũ. Đề tài có giá rao + văn bản + vị trí cấp đơn vị, nên đo được **tỉ số giá rao / giá nhà nước theo tuyến đường và vị trí (mặt tiền, kiệt)**.
- **Đóng góp:** bản đồ chênh lệch, đường nào bảng giá lệch xa thị trường nhất. Đây là use case chính sách rõ (câu 2), cũng là biến giải thích giá nền (câu 3) và một đặc trưng mới.
- **ΔR² ước** khi thêm giá nhà nước vào v8:
  - Đà Nẵng +0,002 đến +0,015 (thấp–vừa), chủ yếu ở phần giữa đơn vị (còn 0,021);
  - TP. HCM và Hà Nội +0,005 đến +0,030 (thấp), vì hai mô hình này không có tọa độ hay OSM.
- **Chi phí:** vừa (bóc bảng từ văn bản, khớp tên đường bằng `street_norm` đã có).
- **Rủi ro:** bảng ghi theo đoạn "từ … đến …" nên khớp đoạn khó; nhiều bảng sửa đổi chồng nhau.
- **Kiểm:** E1 + E4; tỉ lệ khớp đọc tay.

### 7.2 LLM tìm và đọc đặc trưng từ phần dư (T-c + T-d)
Nhắm thẳng phần sai số trong đơn vị (84% còn lại). Có cơ sở tài liệu (GenZ) và có công cụ rẻ, hiệu chỉnh xác suất (Jev). Mới với tiếng Việt và bất động sản Việt Nam. Ước ở mục 4.

### 7.3 Phần bù sơ cấp và định giá dự án mới (1a + 3a/3b)
Trả lời câu hỏi thực tế của người mua và chủ đầu tư; dùng dữ liệu toàn quốc. Ở Việt Nam chưa thấy nghiên cứu công khai đo việc này từ tin rao (chưa tìm kỹ; cần tra thêm trước khi tuyên bố "mới").

### 7b. Công cụ và kỹ thuật: kỳ vọng thẳng
| Công cụ | Là gì | Áp vào đâu | Kỳ vọng (Đà Nẵng nhà đất, so với v8) | Chi phí / rủi ro |
|---|---|---|---|---|
| **GPBoost** | Cây tăng cường + quá trình Gauss không gian + hiệu ứng ngẫu nhiên theo nhóm | nhà đất (đơn vị, phường), căn hộ (dự án, đại đô thị) | +0,000 đến +0,012 (thấp); căn hộ: không ước điểm nhưng là ứng viên hợp cấu trúc nhất | cài thư viện; ở đơn vị chưa thấy, hiệu ứng ngẫu nhiên của đơn vị bằng 0, chỉ phần không gian giúp |
| **TabPFN-3** | Mô hình nền dạng bảng, học trong ngữ cảnh | căn hộ V, bảng cấp dự án; nhà đất làm mốc mạnh | nhà đất −0,010 đến +0,010 (thấp); bảng nhỏ: có thể tốt rõ | GPU hoặc API (dữ liệu rời máy); giấy phép riêng |
| **TabM + PLR** | MLP ensemble ngầm + nhúng số | nhà đất | −0,010 đến +0,008; giá trị chính là **ghép** với LightGBM (+0,002 đến +0,008) | cài PyTorch; tinh chỉnh |
| TabR | Mạng có khối truy hồi láng giềng | nhà đất | tương tự T-e; T-e rẻ hơn nhiều | |
| CARTE | Bảng dạng đồ thị, nhúng chuỗi | bảng nhỏ nhiều cột chuỗi | thấp: tri thức học sẵn khó biết dự án Việt Nam | |
| CatBoost | Mã hóa mục tiêu có thứ tự cho biến nhiều mức | tên đường, dự án | +0,000 đến +0,005 | M07 bị loại chỉ vì chưa cài |
| EBM, GeoShapley, MGWR | giải thích | câu 6 | không nhắm R² | |
| Conformal Mondrian / theo cụm | khoảng theo nhóm | câu 1, 6 | độ phủ đúng theo nhóm | rẻ |
| Kriging phần dư / hàm mất mát không gian | phần dư tự tương quan | Kaggle (tọa độ từng tin) | Kaggle +0,000 đến +0,010; Đà Nẵng không áp được (một tọa độ mỗi đơn vị) | |
| **Jev / LLM bóc đặc trưng** | phân loại có kiểu + xác suất | T-c | ở mục 4 | văn bản rời máy |
| **GenZ** | LLM đề xuất đặc trưng từ phần dư | T-d | ở mục 4 | phép thử ngầm |
| **Open Buildings 2.5D** | chiều cao, năm xuất hiện công trình | căn hộ, nhà đất (mật độ, tầng cao quanh đơn vị) | nhà đất +0,000 đến +0,005 (ảnh đã không thêm khi có OSM); căn hộ: biến tuổi/chiều cao mới | tải từ Earth Engine / GCS |
| **Bảng giá đất** | giá nhà nước theo tuyến đường | 7.1 | ở 7.1 | bóc văn bản |
| Chỉ số rolling time dummy | xu hướng giá | 2-idx | sửa trôi giá | rẻ |
| Ghép nhiều seed / mô hình | | | đã thử (M05, 7c): gần 0 | bỏ |

---

## 8. Hiệu chỉnh ước đoán: cách đối chiếu sau khi chạy
- Mỗi phép quyết định ghi trước khoảng ΔR² theo quy ước đầu bản này.
- Sau mỗi đợt, thêm dòng vào bảng lịch sử ([A] mục 3) và tính tỉ lệ "rơi trong khoảng". Mục tiêu: khoảng 60–80% rơi trong khoảng. Thấp hơn thì nới khoảng, cao hơn thì thu hẹp.
- Ghi riêng tỉ lệ đoán thấp / đoán cao theo nhóm (văn bản, vị trí, ít nhóm).

---

## 9. Thu hẹp: thứ tự ưu tiên đề xuất

| Hạng | Gói | Câu trả lời | Vì sao trước | Phép quyết định (ước) |
|---|---|---|---|---|
| 0 | **E1 + E4** (tập kiểm tra tuần 5 cắt từ CV, ngân sách phép thử); chạy lại v8 làm mốc | mọi câu | điều kiện tiên quyết | 0 |
| 1 | **Gói rẻ, không cần nguồn ngoài**: 6.1 tách điểm văn bản; 5b-ii mức đại đô thị làm điểm xuất phát; 1a phần bù sơ cấp; T-e láng giềng văn bản | 1, 4, 5, 6 | mỗi việc dưới một ngày máy; 3 trên 4 việc là mô tả | 1–2 |
| 2 | **7.1 bảng giá đất** (Đà Nẵng trước, rồi TP. HCM, Hà Nội) | 2, 3, 4, 6, 7 | điểm mới mạnh nhất; vừa là đặc trưng vừa là use case | 2–3 |
| 3 | **T-c LLM bóc đặc trưng** → T-d | 4, 5, 6, 7 | nhắm phần trong đơn vị; cần anh duyệt việc gửi văn bản ra API | 2 |
| 4 | **2-idx chỉ số giá theo tháng** (nhà đất, V) | 2, 5 | sửa lỗi đã biết; sản phẩm | 1 (E3) |
| 5 | **3a + 3b bảng cấp dự án toàn quốc** + Open Buildings | 1, 3, 5 | nền cho câu 1, 3 | mô tả + 1–2 |
| 6 | Mô hình: GPBoost, CatBoost, TabM, TabPFN-3 | 4, 5, 7b | kỳ vọng thấp–vừa; làm sau khi có đặc trưng mới | 2–3 |
| 7 | T-b tinh chỉnh bộ mã hóa (GPU) | 4 | đắt nhất | 1 |
| — | E2 Quảng Nam cũ (chuyển giao), chấm một lần ở cuối | 2, 7 | cần đếm tin trước | — |

**Tổng phép quyết định ước:** khoảng 10–14, khớp ngân sách E4.

## 10. Cần anh quyết
1. **Cách đánh giá:** E1 + E4 (+ E3 cho thời gian, E2 ở cuối) có được không? Ngân sách phép quyết định bao nhiêu?
2. **Gửi văn bản tin rao ra API** (LLM hoặc Jev) cho T-c, T-d: có được không? Nếu không, dùng LLM mở chạy cục bộ (cần GPU, chậm hơn).
3. **GPU:** có dùng Kaggle hoặc Colab miễn phí được không (cho T-b, TabPFN, TabM)? Dữ liệu là công khai, giấy phép phi thương mại.
4. **Dữ liệu nội bộ chủ đầu tư V:** có khả năng xin được không, và loại nào (giá bán sơ cấp, giao dịch, thuộc tính căn)?
5. Duyệt **hạng 0–2** để tôi viết spec và khai báo trong `decision_log.md` (Bước C), rồi giao LLM chạy.

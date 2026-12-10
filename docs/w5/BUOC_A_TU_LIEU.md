# Tuần 5, Bước A: tư liệu và kiểm dữ liệu (02/12/2026)

Không chạy mô hình nào. Không mở tập kiểm tra cuối. Không in dữ liệu từng tin. Mọi số dưới đây dẫn về file nguồn trong kho, hoặc về trang web ghi ở mục 5.
Bản ghi nghiên cứu đầy đủ (Bước B) sẽ ở `docs/w5/NGHIEN_CUU_W5.md`.

## 1. Kiểm dữ liệu gốc (câu 5a)

### 1.1 Bộ Hugging Face (nguồn chính)
- Đọc schema từ footer của `data/raw/danang_raw.parquet`, `data/processed/df_scope_cc.parquet`, `df_scope_vin.parquet` (không đọc dòng) và đối chiếu thẻ dữ liệu trên Hugging Face.
- **19 cột**: `name, description, property_type_name, province_name, district_name, ward_name, street_name, project_name, price, area, floor_count, frontage_width, house_depth, road_width, bedroom_count, bathroom_count, house_direction, balcony_direction, published_at`.
- **Không có**: tầng của căn, năm xây / năm bàn giao, ngày cập nhật, mã tin, URL, tọa độ, ảnh.
- `floor_count` là số tầng của cả nhà/tòa, không phải tầng của căn. Ở chung cư Đà Nẵng chỉ 0,3% có (`docs/w4/SPEC_CHUNG_CU.md` 5.1); căn hộ V 0–3% (`docs/vin/SPEC_VIN.md`).
- **Giấy phép: CC BY-NC 4.0** (phi thương mại; dùng thương mại cần xin phép TiniX AI). Ảnh hưởng trực tiếp tới câu 2 (dùng trong công ty).

### 1.2 Đặc trưng căn hộ đã có / đã dùng
| Đặc trưng | Nguồn hiện có | Chung cư Đà Nẵng | Căn hộ V |
|---|---|---|---|
| Tầng của căn | regex mô tả: số 26,6%, chữ 23,7% tin | regex không đạt (precision 0,44–0,64; `results/w4/cc_regex_v2_do_chinh_xac.csv`) → **không dùng** | regex đạt trên 50 tin (`results/vin/vin_regex_do_chinh_xac.csv`; tầng số chỉ 2 nhãn) → **đang dùng ở c0** |
| Năm xây / bàn giao | không có cột; chỉ có thể suy từ mô tả hoặc nguồn ngoài | chưa dùng | chưa dùng |
| Thời gian rao / thanh khoản | chỉ `published_at`; khử trùng lặp đã gom các lần đăng lại thành nhóm bất động sản (`n_ban_sao`, `nhom_tai_san`) | chưa dùng | chưa dùng |
| View, pháp lý, nội thất, căn góc, studio, duplex | regex | 1 đặc trưng đạt (nội thất) | 8 đặc trưng đạt |
| Hướng ban công | cột gốc 50,4% | có | có |
| Cờ quảng cáo mở bán (bán từ chủ đầu tư) | regex | 30,7% tin; chưa dùng làm biến giải thích | Hà Nội 9,8%, TP. HCM 22,1% |

**Chưa đo được ở Bước A** (máy ảo không có thư viện đọc parquet, và Python của máy không chạy được từ đây): tỉ lệ nhóm bất động sản có ≥ 2 lần đăng ở căn hộ, khoảng ngày giữa lần đăng đầu và cuối, số tin chung cư ở các tỉnh chưa dùng (ví dụ Quảng Nam cũ). Cần một trong hai: cài `pyarrow` vào máy ảo, hoặc người dùng chạy một script đọc số đếm bằng miniconda.

### 1.3 Bộ Kaggle (`data/external/kaggle_vn/`, chỉ đọc cột không cá nhân)
- 236.226 dòng; Căn hộ chung cư 28.387 (Hà Nội 10.749, TP. HCM 9.030, Đà Nẵng 1.166).
- Căn hộ có tọa độ: **195 / 28.387** → bộ này không giúp được căn hộ về vị trí.
- Căn hộ: `Floors` có 2,1%, `Bedrooms` 79,1%, `Direction` 25,6%, `Last Updated Date` 100%. Không có tầng của căn hay năm xây.
- Có cột `Last Updated Date` và `Scraped At` (thời điểm cập nhật), nhưng chỉ ~1 tháng dữ liệu nhà đất TP. HCM đã dùng.

## 2. Câu 4: v8 có vượt trần tuần 3 không

Nguồn: báo cáo tóm tắt tuần 4 (Bảng 5, mục 2.3.1), `results_summary.md` AC7, AD3, AA3.

| | v6 | v8 | Thay đổi |
|---|---|---|---|
| R² (phần CV) | 0,841 | 0,865 | +0,024 |
| Phần giữa đơn vị (thang 1 − R²) | 0,036 | 0,021 | −0,015 |
| Phần trong đơn vị | 0,123 | 0,114 | −0,009 |

- **Không vi phạm.** Trần 0,877 = 0,841 + 0,036 chỉ ràng buộc *thông tin cấp đơn vị thêm vào v6*. v8 dùng 0,015/0,036 = 42% phần giữa và lấy thêm 0,009 ở phần trong, nơi trần đó không áp dụng. 0,865 < 0,877.
- Trần cấp đơn vị **còn lại của v8** ≈ 0,865 + 0,021 = 0,886.
- Trần 0,877 là ước lượng: ranh giới giữa/trong dựa trên giả định nhiễu trong đơn vị như nhau (bước 3 của phép tách); tổng luôn đúng.
- R² tập kiểm tra cuối 0,898 > 0,877 **không mâu thuẫn**: trần ước trên phần CV; tập kiểm tra cuối cao hơn CV khoảng 0,03 ở mọi bậc.
- **Trần thật của toàn bài toán** (sàn nhiễu giá rao, AA3): nhiễu trong khoảng [0,0044; 0,0172] (thang ln²), so với phương sai sai số trong đơn vị của v6 là 0,0644. Quy ra R²: trần lý thuyết khoảng 0,967–0,992. Khoảng này rất lỏng (cận trên phụ thuộc 9 cặp lệch lớn; ở các đường có lô giống nhau nhiễu bằng tới 62% sai số trong đường). **Kết luận: chưa có bằng chứng v8 đang sát trần thật; khoảng trống còn có thể lớn.**

### Vì sao ước đoán v8 lệch 3 lần (nguyên nhân cụ thể)
1. **Đo sai thành phần:** ước đoán dựa trên tương quan của từng cụm từ với *phần dư trong đơn vị* của v7 (mọi |ρ| ≤ 0,045). Nhưng 2/3 mức tăng của v8 nằm ở *phần giữa đơn vị* (Δgiữa −0,0119, Δtrong −0,0060): Ridge đọc được thông tin vị trí từ chữ.
2. **Đơn biến đánh giá thấp tổng hợp:** 50.000 tín hiệu yếu cộng lại trong Ridge có giám sát mạnh hơn nhiều so với cụm mạnh nhất đứng riêng.
3. **Giả định "đã có vector câu" là sai:** vector câu học cho độ giống nghĩa, nén còn 32 chiều; Ridge trên đủ 768 chiều cũng chỉ thêm +0,0047 (T04). Có vector câu không có nghĩa là đã dùng hết văn bản.

## 3. Lịch sử ước đoán (để hiệu chỉnh câu 4 và mục 5 của prompt)

| Nhóm | Phép | Ước đoán | Đo được | Chiều lệch |
|---|---|---|---|---|
| Văn bản, n lớn | v8 (7e − v7) | +0,002 đến +0,006 | +0,0179 | thấp ×3 |
| | h8 TP. HCM | cận trên khoảng 0,02 | +0,041 | thấp ×2 |
| | 7e ở chia ngẫu nhiên | ≤ +0,009 | +0,0097 | thấp, sát |
| | K5T − K5 mức 100% (ABC) | +0,012 đến +0,025 | +0,024 | đúng, sát cận trên |
| | v9 (gộp khai phá) | +0,002 đến +0,005 | +0,0028 | đúng |
| Vị trí chi tiết | Kaggle K5 | 0 đến +0,015 | +0,0251 | thấp |
| | Kaggle K4 (tỉ lệ) | 30–80% | 164% | thấp |
| | Kaggle K1, K3 | | | đúng |
| | ABC-A (phường → đơn vị) | 3 ước | | đúng cả 3 |
| Cấu trúc / ít nhóm | Tỉ lệ giữa đơn vị (Y1) | ~30% | 22,6% | cao |
| | Căn hộ V: giữa đại đô thị | 35–55% | 71% | thấp |
| | Căn hộ V: giữa phân khu | 10–25% | 1–2% | cao rất xa |
| | Căn hộ V: c1 (mức giá khu vực) | +0,15 đến +0,35 | −0,17 | ngược dấu |
| | Căn hộ V: c3 (OSM) | 0 đến +0,02 | +0,25 | thấp rất xa |
| | Căn hộ V: c5 (văn bản) | +0,02 đến +0,06 | −0,008 | cao |
| | ABC mức 2%: văn bản bù | 30–80% | 21% | cao |
| | Kaggle AUC phần 1 | 0,65–0,85 | 0,436 | cao (lỗi thiết kế) |
| Chung cư HN + HCM, đợt 1 (kiểm chứng 04/12) | L0 giữa dự án | 55–75% | HN 62,7%, HCM 80,7% | đúng HN; thấp HCM |
| | B1 xa trung tâm | −2 đến −4%/km | −6,8%/km | thấp (yếu hơn thật ×2) |
| | B2 metro 800 m | +3 đến +8% | +22% (HCM 16 dự án) | thấp ×3, ít nhóm |
| | B10 nơi khó chịu | −3 đến −10% | −9,1% (KTC chứa 0) | trong khoảng |
| | B8, B9 | +3–8%, +2–6% | +4,4%, +6,5% (KTC chứa 0) | trong khoảng |
| | A1 tầng | +3 đến +10%/10 tầng | +1,3% (KTC chứa 0) | cao |
| | A3 hướng Tây | −1 đến −3% | +1,9% | ngược dấu (cơ chế trực giác) |
| | A5 căn góc | +2 đến +5% | +1,2% | cao |
| | A4 view (phụ) | +3 đến +8% | +4,6% | đúng |
| Chung cư HN + HCM, đợt 2 (kiểm chứng 05/12) | A6 diện tích gấp đôi | −5 đến −15% | −3,2% | cao |
| | A8 nội thất | +3 đến +10% | −0,2% (gần 0) | cao rất xa |
| | A9 sổ hồng | +3 đến +8% | −1,6% (KTC chứa 0) | cao |
| | A10 chủ đầu tư so với bán lại | ±15% | +1,3% (KTC chứa 0) | đúng (gần 0) |
| | B3 chủ đầu tư lớn | +5 đến +15% | +22% (KTC rộng) | thấp |
| | B5 đại đô thị | +5 đến +15% | +11% (KTC chứa 0) | trong khoảng |
| | D1 V | +5 đến +20% | +43% (14 dự án) | thấp ×2 |
| | P1 nhà ở xã hội | −25 đến −45% | −27% | đúng |

**Mẫu lệch (đọc từ bảng, chưa kiểm thống kê):**
- Với n lớn, các học viên linh hoạt gom **nhiều tín hiệu yếu** (văn bản có giám sát, vị trí chi tiết) bị **đoán thấp**, có hệ thống.
- Với **ít nhóm** (26 phân khu, 85 dự án), lệch **cả hai chiều và rất xa**: ước đoán không có giá trị; KTC cũng rộng. Ở đây phải dùng khoảng ước đoán rộng hơn nhiều, hoặc không ước điểm.
- Những ước đoán dựa trên **cơ chế trực giác** (mức giá khu vực phải giúp; phân khu phải khác nhau; văn bản phải bù vị trí) thường **đoán cao**.
- Quy tắc đề xuất cho tuần 5: khoảng ước đoán = khoảng trực giác nhân rộng ×2 về phía tăng với hướng "gom nhiều tín hiệu yếu" ở n lớn; với n nhóm < 50 ghi "không ước điểm", chỉ ghi chiều.

## 4. Những gì kho chưa từng thử (ràng buộc của vòng khai phá)

Vòng khai phá 50 ý (`experiments/khai_pha/KHO_Y_TUONG.md` mục 3) **loại trước** các ý: cần tải dữ liệu, cần cài thư viện, sàng lọc > 10 phút. Vì vậy **chưa ai thử**:
- F18 **bảng giá đất nhà nước theo tuyến đường** (loại vì "cần tải"; kỳ vọng khi đó +0,002 đến +0,008).
- M07 CatBoost (cần cài); T09 TF-IDF ký tự (sàng lọc > 10 phút); T10 nhúng lại tiêu đề.
- Mọi mô hình học sâu, tinh chỉnh mô hình ngôn ngữ có giám sát, LLM bóc đặc trưng, mô hình nền dạng bảng, mô hình hiệu ứng ngẫu nhiên / quá trình Gauss.
- Truncation không phải lý do vector câu yếu: chỉ 6,5% văn bản bị cắt ở 256 token (`results_summary.md` AC5–AC6).

Kết luận của tuần 4 "nút thắt là thông tin mới, không phải cách xử lý" đúng **trong phạm vi các ý rẻ, không tải, không cài**. Nó chưa được kiểm ngoài phạm vi đó.

## 5. Tài liệu ngoài (đã đọc tóm tắt hoặc trang chính)

| Chủ đề | Nguồn | Điều liên quan tới dự án |
|---|---|---|
| CARTE | Kim, Grinsztajn, Varoquaux, ICML 2024 — https://proceedings.mlr.press/v235/kim24d.html | Biểu diễn bảng dạng đồ thị, nhúng cả tên cột và giá trị chuỗi; học sẵn trên cơ sở tri thức lớn; hợp với bảng nhiều cột chuỗi (tên dự án, tên đường) và bảng nhỏ (căn hộ). |
| Mô hình nền dạng bảng (bản kế) | Kim et al. 2025, arXiv 2505.14415 | Hướng "đưa tri thức thế giới vào bảng qua chuỗi". |
| PLR (nhúng số) | Gorishniy et al., NeurIPS 2022 — arXiv 2203.05556 | Nhúng từng đặc trưng số (tuyến tính từng khúc, tuần hoàn) giúp MLP ngang GBDT; chỉ có ý nghĩa nếu đi kèm mô hình học sâu. |
| TabM | Gorishniy et al., ICLR 2025 — arXiv 2410.24210 | Ensemble ngầm của MLP; tác giả báo vượt các mô hình học sâu dạng bảng trước đó. |
| TabR (truy hồi láng giềng) | Gorishniy et al., ICLR 2024 — arXiv 2307.14338 | Mô hình lấy láng giềng (đặc trưng + nhãn) từ tập học; ý gần với "tin tương tự đã có giá". |
| TabPFN | v2 Nature 2025; TabPFN-2.5 (11/2025, ~50k hàng); TabPFN-3 (12/05/2026, theo Wikipedia: tới 1 triệu hàng × 200 cột) | Mạnh nhất ở bảng nhỏ (căn hộ V, dự án); giấy phép riêng của Prior Labs, phải đọc trước khi dùng trong công ty; cần GPU hoặc API (dữ liệu ra ngoài). |
| Tinh chỉnh mô hình ngôn ngữ cho hồi quy | Zhang 2023, Natural Language Engineering ("Describe the house and I will tell you the price"); luận văn UiO (NB-BERT) | Văn bản đứng riêng đạt R² ~0,79 trên dữ liệu của họ; BoW + GBDT gần ngang BERT tinh chỉnh → kỳ vọng mức tăng thêm so với TF-IDF + Ridge là nhỏ. |
| LLM bóc đặc trưng có cấu trúc | Geerts et al., ECML-PKDD 2025 (arXiv 2506.11812); arXiv 2611.01615 | LLM tốt cho bóc đặc trưng dễ hiểu hơn là làm mô hình định giá chính; hay quá tự tin. |
| GenZ | arXiv 2512.24834 | LLM so các nhóm tin bị đoán sai nhiều với nhóm đoán đúng để **tự đề xuất đặc trưng ngữ nghĩa**, gắn vào mô hình thống kê bằng EM; báo sai số tương đối trung vị 12% trên giá nhà. Hợp trực tiếp với "84% sai số nằm trong đơn vị". |
| Jev (TypeSafe AI, 09/2026) | Giới thiệu trên LinkedIn của người dùng sản phẩm; arXiv 2610.33775, 2610.21244 | Mô hình "System 1" trả lời có kiểu + xác suất hiệu chỉnh, rẻ. Ứng dụng khả dĩ: phân loại mặt tiền / kiệt / tầng / pháp lý từ mô tả có độ tin cậy, thay regex (hiện đúng 72–86%). Là API thương mại: văn bản rời máy. |
| GPBoost | Sigrist, JMLR 2022; gói Python/R Apache 2.0; ETH 2026 "Explainable spatial machine learning for hedonic real estate modeling" | Tăng cường cây + quá trình Gauss không gian + hiệu ứng ngẫu nhiên theo nhóm (đơn vị, dự án). Đúng cấu trúc dữ liệu của dự án (nhóm nhiều cấp, nhiều mức). |
| GAM / EBM | InterpretML; các so sánh báo EBM ngang GBDT ở nhiều bộ | Mô hình "hộp kính": đường cong từng đặc trưng + cặp tương tác. Dùng cho câu 6. |
| GWR / MGWR | Fotheringham et al. 2017; gói `mgwr` (Oshan et al. 2019) | Hệ số thay đổi theo không gian, mỗi biến một thang; trả lời "yếu tố X đáng giá bao nhiêu ở đâu". |
| GeoShapley | Li, arXiv 2312.03675; gói `geoshapley` | Tách hiệu ứng vị trí nội tại + tương tác vị trí × đặc trưng từ mô hình học máy bất kỳ. |
| Kriging phần dư | Cellmer & Kobylińska 2025, REMV 33(1); Geerts et al. (hàm mất mát không gian cho GBT) | Đưa phân bố không gian của phần dư vào mô hình; báo cải thiện trên giá căn hộ Warsaw. Ở dự án: chỉ áp được cho nơi có tọa độ từng tin (Kaggle) hoặc theo đơn vị. |
| Chỉ số giá hedonic | Eurostat RPPI Handbook; Hill & Rambaldi 2021; Hill et al. 2020 (rolling time dummy) | Rolling-time-dummy là chuẩn của nhiều cơ quan thống kê; trả lời trôi theo tháng (−2,8% → −5,2%). |
| Khoảng dự đoán theo vùng | Hjort et al. (conformal có trọng số không gian; Mondrian theo vùng) | Khoảng 90% hiện có độ rộng cố định; có thể làm khoảng theo vùng / loại / nhóm giá. |
| Giá mở bán / sơ cấp | Tài liệu presale Singapore, Israel (AEA 2023; Kotsenko 2026) | Chủ đầu tư thường định giá thấp ở dự án đầu, giá tăng dần sau mở bán; tồn tại "phần bù sơ cấp". Nền lý thuyết cho câu 1. |

## 6. Dữ liệu mở hợp lệ có thể bổ sung (câu 5c, câu 3)

| Nguồn | Nội dung | Điều khoản | Dùng cho |
|---|---|---|---|
| **Bảng giá đất nhà nước Đà Nẵng** (QĐ 59/2024/QĐ-UBND cho Đà Nẵng cũ, sửa bởi QĐ 45/2025; NQ 32/2025/NQ-HĐND giữ áp dụng từ 01/01/2026) | Giá theo từng tuyến đường (và khúc "từ … đến …") và vị trí 1–4 (mặt tiền, kiệt theo độ rộng) | Văn bản pháp luật công khai | Đặc trưng theo tuyến đường cho nhà đất; giải thích "giá nền"; cũng có cho Hà Nội, TP. HCM |
| Google Open Buildings 2.5D Temporal | Có mặt công trình, số công trình, **chiều cao công trình**, theo năm 2016–2023, phân giải hiệu dụng 4 m, có Đông Nam Á | CC BY 4.0 hoặc ODbL | Chiều cao tòa, **năm xuất hiện công trình ≈ năm xây** của dự án căn hộ; mật độ xây dựng |
| Meta Relative Wealth Index | Chỉ số giàu tương đối, ô 2,4 km | CC BY 4.0 | Đặc trưng "mức sống khu vực" cho giải thích |
| OSM (đã có) | thẻ `building:levels`, `start_date` (độ phủ chưa đo) | ODbL | tầng tòa, năm xây |
| Dữ liệu nội bộ chủ đầu tư V | giao dịch thật, tầng, căn, view, ngày bàn giao, tiến độ bán | cần phép của công ty | giá trị lớn nhất cho câu 1, 5 |
| Databricks Free Edition | nền tảng tính toán (không phải dữ liệu); chỉ serverless; **không dùng cho mục đích thương mại** | điều khoản Databricks | không cần ở cỡ dữ liệu hiện tại |

## 7. Việc cần người dùng quyết trước Bước B / C
1. Cho phép đo số đếm còn thiếu ở 1.2 bằng cách nào: cài `pyarrow` vào máy ảo, hay chạy một script ngắn bằng miniconda trên máy.
2. Bước B có được dùng nguồn ngoài ở mục 6 trong đề xuất (bảng giá đất, Open Buildings) không; nếu có thì Bước C sẽ cần tải (nêu dung lượng trước).

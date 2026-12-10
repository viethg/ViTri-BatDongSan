# Vị trí ảnh hưởng thế nào đến giá bất động sản

Đề tài thực tập: **phân tích ảnh hưởng của vị trí đến giá bất động sản (BĐS) và xây dựng mô hình học máy định giá**, làm trên tin rao nhà đất ở Đà Nẵng, TP. HCM, Hà Nội và 18 tỉnh, thành khác.

Câu hỏi chính: **thông tin vị trí giúp mô hình định giá chính xác hơn bao nhiêu, và cần biết vị trí chi tiết tới mức nào?**

Bản trình bày cuối cùng: [SLIDE_v20.pdf](reports/final/slide/SLIDE_v20.pdf).

---

## Kết quả chính

1. **Biết vị trí càng chi tiết, sai số càng giảm.** Ở Đà Nẵng, sai số của mô hình giảm từ 41% khi không biết vị trí xuống 18% khi biết BĐS nằm ở đơn vị nào (một tên đường trong một phường). Mô hình cuối đạt sai số 11–15% ở ba thành phố.
2. **Tọa độ và tiện ích quanh BĐS (lấy từ bản đồ mở OpenStreetMap) giúp nhiều nhất ở nơi chưa có tin rao.** Khi cả phường chưa có tin rao nào, sai số ở Đà Nẵng giảm từ 31% xuống 16%. Khi đã có hai nguồn này, thêm ảnh vệ tinh không giảm thêm sai số.
3. **Phần lớn sai số còn lại nằm giữa các BĐS trong cùng một đơn vị** (84–90%), chứ không nằm giữa các khu vực. Ví dụ, trong cùng một đơn vị, nhà trong hẻm rẻ hơn nhà mặt tiền khoảng 37%. Muốn giảm tiếp thì cần thông tin riêng của từng BĐS.
4. **Tọa độ của từng BĐS giảm sai số từ 31,6% xuống 25,8%** (bộ dữ liệu thứ hai, có tọa độ riêng cho từng tin). Tọa độ thay được thông tin người đăng tự khai (mặt tiền hay hẻm, độ rộng hẻm), và lệch tới 50 m vẫn giữ được 85% mức giảm.

Sai số ở đây là **MdAPE**: một nửa số tin rao có giá ước tính lệch khỏi giá rao ít hơn mức này.

![Vị trí càng chi tiết, sai số càng giảm](reports/final/slide/hinh/v13_s3_bac_thang.png)

---

## Câu chuyện của đề tài

### 1. Dữ liệu: hai bộ tin rao, khác nhau ở mức chi tiết của vị trí

| Bộ dữ liệu | Phạm vi | Số tin rao | Biết vị trí tới cấp |
|---|---|---|---|
| Bộ thứ nhất (Hugging Face) | Đà Nẵng, TP. HCM, Hà Nội | 526 nghìn | đơn vị (một tên đường trong một phường) |
| Bộ thứ hai (Kaggle) | 18 tỉnh, thành | 44 nghìn | từng BĐS (người đăng ghim tọa độ trên bản đồ) |

Bộ thứ nhất lớn nhưng tin rao không có tọa độ, nên mọi BĐS cùng đơn vị dùng chung một vị trí. Bộ thứ hai nhỏ hơn nhưng mỗi tin có tọa độ riêng. Vì vậy bài chia hai phần: vị trí cấp đơn vị (bộ thứ nhất) và vị trí của từng BĐS (bộ thứ hai).

### 2. Cách đo: ba kịch bản

Mô hình được đánh giá trong ba kịch bản, từ dễ đến khó:

1. đơn vị của BĐS cần định giá **đã có** tin rao trong tập huấn luyện;
2. đơn vị đó **chưa có** tin rao, nhưng các đơn vị khác trong phường thì có;
3. **cả phường** chưa có tin rao.

Kịch bản 2 và 3 gần với việc định giá ở một khu mới. Tập test được tách riêng từ đầu và chỉ chấm một lần.

### 3. Thông tin vị trí cấp đơn vị giúp được bao nhiêu

- Ở Đà Nẵng, thêm tọa độ và tiện ích OSM giảm sai số khoảng 1 điểm % ở kịch bản 1, 3,5 điểm % ở kịch bản 2, và giảm một nửa (31% xuống 16%) ở kịch bản 3.
- Ở TP. HCM và Hà Nội cùng chiều nhưng nhỏ hơn nhiều (tối đa khoảng 1,5 điểm %), vì sai số khi chưa có tọa độ ở hai thành phố này vốn đã thấp hơn.
- So các nguồn với nhau: tọa độ, tiện ích OSM và ảnh vệ tinh đều mang thông tin gần như trùng nhau. Khi đã có tọa độ và OSM thì ảnh vệ tinh (10 m hay 0,6 m), hai mô hình biến tọa độ thành véc-tơ (SatCLIP, GeoCLIP) và bảng giá đất nhà nước đều không giảm thêm sai số.

### 4. Sai số còn lại đến từ đâu

![Sai số của mô hình cuối đến từ đâu](reports/final/slide/hinh/v14_s6_tach.png)

Thông tin cấp đơn vị chỉ có thể giảm phần sai số chung của cả đơn vị (10–16%). Phần còn lại (84–90%) là khác biệt giữa các BĐS cùng đơn vị: mặt tiền hay trong hẻm, hẻm rộng hay hẹp, lô nằm ở đâu. Đây là lý do phần tiếp theo đi tìm vị trí của từng BĐS.

### 5. Vị trí của từng BĐS giảm thêm sai số

![Vị trí chi tiết tới từng BĐS](reports/final/slide/hinh/v14_s7_cot.png)

Trên bộ thứ hai, tính cùng các thông tin vị trí nhưng tại tọa độ của chính BĐS thay cho tâm đơn vị: sai số giảm từ 31,6% xuống 27,0%. Thêm ba nhóm đặc trưng quanh BĐS (tiện ích trong bán kính 50–300 m; gần kênh rạch, khu công nghiệp, công viên; mật độ giao lộ) còn 25,8%. Mọi đặc trưng được tính tự động từ bản đồ OSM, người đăng chỉ cần ghim tọa độ.

Hai câu hỏi khi thu thập tọa độ:

- **Tọa độ cần đúng tới đâu?** Lệch 25 m giữ 96% mức giảm; 50 m giữ 85%; 200 m còn khoảng một nửa.
- **Thông tin tự khai có thay được tọa độ không?** Không. Thông tin tự khai giảm khoảng 1 điểm %, tọa độ giảm 4,6 điểm %, có cả hai chỉ giảm thêm 0,3 điểm %.

### 6. Dùng được vào việc gì

| Người dùng | Việc | Mức dùng được |
|---|---|---|
| Nghiên cứu thị trường | Ước mặt bằng giá ở khu chưa có tin rao | Dùng được (Đà Nẵng: sai số 16% thay vì 31%) |
| Tư vấn khách hàng | Giá tham khảo kèm khoảng giá | Chỉ để tham khảo (sai số 11–15%) |
| Ngân hàng | Định giá tài sản đảm bảo | Chưa dùng được (mới đo trên giá rao) |

Đề xuất: (1) lưu tọa độ khi nhập BĐS nhà thấp tầng, các thông tin vị trí khác tính tự động từ OSM; (2) thử lại quy trình trên giá giao dịch thật của một khu nhà thấp tầng, đặt trước mức giảm tối thiểu.

---

## Phân tích thêm sau buổi trình bày

Các phép thử dưới đây làm sau khi tập test đã chấm, nên chỉ đo bằng xác thực chéo (cross-validation) trên phần dữ liệu huấn luyện. Chi tiết ở [results_summary.md](results_summary.md) và [docs/giao_viec/](docs/giao_viec/).

- **Mức giảm sai số nhờ OSM không phải do nhiễu của bản đồ.** So với Overture Places, OSM chỉ có khoảng 12% số tiện ích ở Đà Nẵng và 7% ở TP. HCM. Nhưng làm OSM tệ đi (xóa ngẫu nhiên 40% số điểm) hay làm OSM đầy đủ hơn (gộp thêm Overture, gấp 3,6 lần số điểm) thì mức giảm sai số đều gần như không đổi. Lý do khả dĩ: OSM thưa nhưng vẫn xếp đúng khu nào nhiều tiện ích, khu nào ít.
- **Đa giác (khối nhà, thửa đất).** Kết cấu khối nhà trong bán kính 30–120 m quanh BĐS giảm sai số một chút (−0,55 điểm %, vẫn đứng khi chia dữ liệu theo ô 2 km). Khối nhà ngay tại BĐS thì không giúp. Ghép thửa đất thật qua cổng quy hoạch TP. HCM chỉ khớp diện tích 18% số tin, vì thửa trả về thường lớn gấp nhiều lần BĐS trong tin.
- **Không có nguồn công khai** cho tọa độ từng tin rao hay ranh thửa đất ở mức dùng được: đã kiểm 17 trang tin rao và 3 cổng quy hoạch. Điều này củng cố đề xuất lưu tọa độ ngay khi nhập BĐS.
- **Hai giả thuyết vị trí mới.** BĐS dưới đường bay: rẻ hơn khoảng 4–5% nhưng chưa phân biệt được với 0. BĐS gần tuyến hạ tầng quy hoạch ở Đà Nẵng: rẻ hơn khoảng 16%, nhưng chủ yếu là gần tuyến đường sắt cao tốc quy hoạch, có thể vì tuyến được vạch qua vùng vốn rẻ; chưa phải quan hệ nhân quả.

---

## Giới hạn

- Giá dùng để đo là **giá rao**, có thể khác giá giao dịch thật.
- Chưa áp dụng được cho chung cư, vì các căn hộ cùng tòa có cùng tọa độ (chung cư có mô hình riêng, sai số 13,3% trên tập test).
- Bộ thứ hai nhỏ và thưa (khoảng 5 tin mỗi đơn vị), nên con số của hai bộ không so trực tiếp với nhau.

---

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| [reports/final/slide/](reports/final/slide/) | Slide tổng kết; bản cuối là `SLIDE_v20.pdf` |
| [reports/](reports/) | Báo cáo từng tuần |
| [src/](src/) | Mã nguồn: `src/lib/` là thư viện chung, `src/wN/` và `src/<luồng>/` là script theo tuần và theo hướng phân tích |
| [results/](results/) | Bảng kết quả, nhật ký chạy; tra theo mã phép thử ở [CHI_MUC_PHEP_THU.md](results/CHI_MUC_PHEP_THU.md) |
| [figures/](figures/) | Hình kết quả |
| [docs/](docs/) | Đặc tả, giao việc, nhật ký từng tuần và từng hướng |
| [poc/](poc/) | App demo định giá (Streamlit), xem [HUONG_DAN.md](poc/HUONG_DAN.md) |
| [data/](data/) | Dữ liệu đã xử lý (phần nhỏ), nhãn gán tay, danh sách id của các tập test |
| [decision_log.md](decision_log.md) | Sổ quyết định: mọi phép thử được ghi ước đoán và luật đọc **trước khi chạy** |
| [results_summary.md](results_summary.md) | Tóm tắt số của mọi phép thử |

Các mã commit được nhắc trong tài liệu (ví dụ commit khóa tập test) thuộc lịch sử làm việc trên máy cá nhân, không có trên GitHub; repo này bắt đầu từ bản chụp ngày 10/12/2026. Các phiên bản slide cũ đã bỏ, chỉ giữ bản cuối v20.

---

## Dữ liệu

| Nguồn | Dùng cho | Giấy phép |
|---|---|---|
| Hugging Face `tinixai/vietnam-real-estates` (3,5 triệu tin, 06/2025–03/2026) | Bộ thứ nhất | CC BY-NC 4.0 (phi thương mại) |
| Kaggle [`qmanhbeo/vietnamese-real-estate-listings-may-2024`](https://www.kaggle.com/datasets/qmanhbeo/vietnamese-real-estate-listings-may-2024) (file dùng: `VN-real-estate-Apr-Sept-2025.csv`) | Bộ thứ hai | xem trang Kaggle của bộ dữ liệu |
| OpenStreetMap (bản trích Việt Nam, 28/11/2026) | Tiện ích, mạng đường | ODbL |
| Overture Places (bản 2026-11-18.0) | Kiểm độ đầy đủ của OSM | CDLA Permissive 2.0 |
| Google Open Buildings v3 | Khối nhà | CC BY 4.0 |
| Kontur (ranh phường, quận) | Ranh hành chính | CC BY 4.0 |

Repo chỉ chứa dữ liệu đã xử lý dung lượng nhỏ, gồm bộ nhà đất Đà Nẵng [df_scope_p1.parquet](data/processed/df_scope_p1.parquet). Các file lớn (dữ liệu gốc, bản trích OSM, Overture, bộ TP. HCM và Hà Nội đã xử lý, giá ước tính ngoài fold) **không đưa lên** vì GitHub giới hạn 100 MB mỗi file; tải lại từ nguồn ở bảng trên rồi chạy script trong `src/` để tạo lại. Ảnh vệ tinh 0,6 m chỉ dùng cục bộ, không đưa lên.

---

## Chạy lại

- Python 3.13; chạy mọi script từ thư mục gốc, ví dụ `python src/w3/t11b_phan_ra.py`. Script import thư viện chung bằng `sys.path.insert(0, "src/lib")`.
- App demo: `python -m streamlit run poc/app.py`.
- Các quy ước kỹ thuật (seed 42, cách chia dữ liệu, luật giữ một thành phần) ở [PROTOCOL.md](PROTOCOL.md).

---

## Thuật ngữ

- **Đơn vị:** một tên đường trong một phường; là mức vị trí chi tiết nhất của bộ thứ nhất.
- **MdAPE:** trung vị của sai số phần trăm tuyệt đối giữa giá ước tính và giá rao.
- **Điểm %:** chênh lệch giữa hai tỉ lệ phần trăm, ví dụ từ 31% xuống 16% là giảm 15 điểm %.
- **Tiện ích OSM:** số trường, chợ, bệnh viện… quanh BĐS và khoảng cách tới biển, trung tâm, lấy từ bản đồ mở OpenStreetMap.
- **Tập huấn luyện / tập test:** phần dữ liệu để mô hình học / phần để riêng, chỉ dùng để chấm một lần ở cuối.
- **Xác thực chéo (cross-validation):** chia tập huấn luyện thành nhiều phần, lần lượt học trên các phần còn lại và chấm trên một phần.

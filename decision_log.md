# Nhật ký quyết định

## 08/11/2026: gắn vị trí cho tin (Tuần 2)
Bối cảnh: khớp 3.962 đơn vị (đường × phường) với đường OSM (bước C trong `results_summary.md`).

1. **Bỏ khớp fuzzy, chỉ giữ exact.** `match_names` trong `src/lib/street_norm.py` mặc định tắt fuzzy; nếu bật (`fuzzy=True`) thì hai tên phải có cùng các cụm chữ số. Lý do: 48/93 đơn vị fuzzy lệch chữ số ("Bàu Mạc 20"→"Bàu Mạc 2"), nhiều cặp còn lại cũng sai.
2. **Giáp ranh:** đơn vị có đường OSM cùng tên cách phường < 300 m được nhận (cờ `co_giap_ranh=1`), hình học = phần đường trong đa giác phường nới 300 m.
3. **Lệch xa > 1 km: không sửa.** Lập bảng chẩn đoán `data/interim/ward_mismatch.csv`, kiểm tra riêng cụm An Hải (`figures/fig_anhai_check.png`).
   - Bổ sung (LLM tự chọn, cần người dùng xác nhận): đơn vị cách 300 m–1 km không thuộc quyết định 2 hay 3; xếp vào `lech_xa` (giữ ở mức phường, không lấy hình học), có trong `ward_mismatch.csv` với `nhom_kc = "300 m–1 km"`.
4. **Không khớp tên:** thử khớp theo thẻ `ref` của OSM (ĐT 601/602/605, Quốc lộ 1A ↔ QL.1). Tên số trần 3 chữ số (601, 602, 605) chỉ nhận là ĐT nếu OSM có ĐT cùng số. Khớp ref cũng phải qua bước kiểm tra phường như exact. Còn lại để mức phường.
   - Đã tải thêm 10 way chỉ có `ref` không có `name` (17 KB) để bộ ref đủ.
5. **Bảng vị trí từng tin:** `data/interim/listing_location.parquet` (id, scope_row, phuong, unit_id, muc_vi_tri, co_giap_ranh, ly_do).
6. **Hình học đơn vị và điểm lấy mẫu:** `data/interim/units_geom.gpkg` cập nhật theo 1–4 (chỉ đơn vị mức `duong_phuong`); `data/interim/unit_points.gpkg`: điểm cách 250 m dọc đường, căn giữa; quá 20 điểm thì lấy 20 điểm chia đều; đơn vị ngắn hơn 250 m lấy 1 điểm giữa.

Hoãn: sửa lỗi đọc ngày đăng (196 tin trong `df_scope` mất ngày), vì phải tạo lại `df_scope`.

## 09/11/2026 (lần 4): hỏi lại về ranh giới phường, GADM, VNSDI
Người dùng hỏi: dữ liệu trước hay sau sáp nhập; GADM có phù hợp không, đã làm gì với GADM; điểm nghẽn ranh giới OSM đã giải quyết chưa; tham khảo https://vnsdi.mae.gov.vn/home.
1. **Dữ liệu tin đăng:** 8 quận/huyện (Hoàng Sa 3 tin), 47 phường/xã, **cùng 47 tên ở cả 10 tháng** 06/2025–03/2026, không tên chỉ xuất hiện sau 07/2025, không có đơn vị cũ của Quảng Nam. Tức là hệ địa chỉ **theo NQ 1251 (01/01/2025)**, trước đợt hai cấp 01/07/2025. Báo cáo tuần 1 mục 4 ghi "dữ liệu dùng tên phường cũ" là **chưa chính xác**; đã sửa quy ước dự án.
2. **GADM: chưa tải, chưa thử.** Chỉ có mặt trong `docs/w2/A_ranh_gioi_phuong.md` (kế hoạch từ LLM; năm "khoảng 2018, chưa xác nhận"). Nhiều khả năng cũ hơn Kontur 2023 và cũng thuộc hệ 56 phường trước NQ 1251, nên vẫn phải gộp bằng bảng quy đổi: **không hơn** Kontur. Chưa kiểm tra phiên bản, chưa chọn.
3. **Điểm nghẽn ranh giới OSM: đã vòng qua, chưa chẩn đoán.** Truy vấn Overpass trả 0 đa giác phường (tuần 1) chưa được tìm nguyên nhân hay thử lại. Thay vào đó dùng Kontur Boundaries 28/06/2023 (đóng gói từ OSM) rồi gộp 56 → 47 theo bảng quy đổi từ bài báo (chưa đối chiếu văn bản NQ 1251). Chưa so ranh giới với nguồn chính thức nào; hai điều chỉnh một phần (Hòa Minh, Thuận Phước) không thể hiện được. Dấu hiệu gián tiếp: lệch > 1 km rải rác, không tập trung theo ranh (`results_summary.md` mục F).
4. **VNSDI** (Cổng thông tin không gian địa lý Việt Nam): là ứng dụng web chạy JavaScript có reCAPTCHA; không đọc được danh mục dữ liệu bằng công cụ tự động và **không** cố vượt reCAPTCHA hay dò API. `vnsdi.monre.gov.vn` (tên miền cũ) không truy cập được. Cần người dùng mở bằng trình duyệt, tìm lớp ranh giới xã/phường **theo hệ NQ 1251 (47 phường, trước 07/2025)**, đọc điều khoản và cách tải. Lưu ý: nguồn chính thức mới nhất nhiều khả năng theo hệ **sau 07/2025**, khác hệ của tin đăng; khi đó phải tìm bảng quy đổi chính thức. `sapnhap.bando.com.vn` (tra cứu sau sáp nhập) chưa xem là nguồn tải.
5. **(10/11/2026) OSM hiện tại theo hệ SAU 07/2025.** Overpass quá tải (502), nên hỏi ngược địa chỉ 3 điểm qua Nominatim: kết quả là "Phường An Hải" (dữ liệu tin có An Hải Bắc, An Hải Nam), "Xã Bà Nà" (dữ liệu có Hòa Ninh, Hòa Bắc thuộc huyện Hòa Vang), và "Phường Hải Châu" (tên này có ở cả hai hệ). Không có cấp quận/huyện, chỉ Phường/Xã → Thành phố. Tin đăng vẫn có 8 giá trị quận/huyện, tức hệ 47 phường trước 07/2025. Hệ quả: ranh giới phường lấy từ OSM hiện tại sẽ không khớp tên phường trong tin đăng; dự án dùng Kontur 2023 (hệ cũ, gộp về 47) nên nhất quán với tin. Đường và POI của OSM không phụ thuộc hệ hành chính. Giả thuyết (chưa kiểm vì không đọc `old/`): Overpass tuần 1 trả 0 đa giác vì truy vấn tên phường hoặc quận cũ.

## 10/11/2026: sửa hợp nhất mặt tiền/độ rộng đường; độ nhạy diện tích sàn
1. **Cột gốc mất dấu phẩy thập phân** (ví dụ 7,1 m → 71): khi gốc ≈ 10 × regex (±2%) và có bằng chứng (số regex có phần lẻ, hoặc mặt tiền gốc làm chiều sâu lô < 6 m) thì dùng regex. Không có bằng chứng thì giữ gốc, vì quy tắc không điều kiện đã sửa nhầm 3/9 tin. Sửa thêm lỗi regex đọc "m2" thành cạnh. Mặt tiền hợp nhất đổi 20 tin, độ rộng đường 1 tin; chưa chạy lại mục K, O.
2. **Diện tích sàn:** bỏ 136 tin nghi chỉ làm R² tăng ≈ 0,002 (không phân biệt được với 0). Đề xuất: không bỏ, chỉ gắn cờ (chờ người dùng/mentor chọn). Shophouse báo riêng.

## 08/11/2026 (lần 3): không dùng Esri, chuyển sang ảnh mở; regex trước LLM
1. **Không tải ảnh Esri World Imagery.** Đề xuất trong `docs/w2/B_nguon_anh_ve_tinh.md` bị bác sau khi đọc [Esri Master Agreement E204 (14/08/2026)](https://www.esri.com/content/dam/esrisites/en-us/media/legal/ma-full/ma-full.pdf): mục 3.2c "Customer may not otherwise scrape, download, or store Data" (ngoại lệ chỉ cho gói offline dùng trong phần mềm ArcGIS); mục 3.3h cấm dùng Data ngoài sản phẩm của Esri để huấn luyện mô hình máy học. Tải tile rồi đưa qua encoder vi phạm cả hai.
2. **Thay bằng Sentinel-2 L2A (10 m), nguồn mở qua AWS Open Data**, cộng Copernicus DEM. Hệ quả: ảnh thô hơn nhiều so với ảnh ~0,3 m của paper gốc, nên dùng cửa sổ lớn (khoảng 1–2,5 km) và không thấy được từng căn nhà. Đây là một điểm khác paper, cần ghi vào báo cáo.
3. **Bóc đặc trưng bằng regex trước, chưa dùng LLM** (người dùng chưa muốn chọn hướng tốn tiền). `src/lib/regex_extract.py`; LLM chỉ xét lại nếu nhãn tay cho thấy regex kém rõ rệt.
4. **Sửa lỗi đọc ngày đăng** (`format="ISO8601"`), tạo lại `df_scope`. Số tin vẫn 50.537; 89 tin được thay bằng bản mới hơn trong nhóm trùng. Bản cũ ở `archive/backup_truoc_sua_ngay/`.
5. **Giữ nguyên mẫu gán nhãn 150 tin** dù tạo lại `df_scope` (cả 150 `id` còn trong phạm vi); `step_a_e.py` không ghi đè file đã có.
6. **Fold theo phường dùng `GroupKFold` không xáo trộn**, vì bản xáo trộn cho fold lệch cỡ (2.854 đến 13.542 tin).
7. **Không xóa tin nghi ngờ khỏi `df_scope`**, chỉ gắn cờ ở `results/w2/data_flags.parquet`; bỏ 484 tin nghi ngờ nhất chỉ làm R² đổi 0,7971 → 0,7989. Người dùng quyết định có lọc hay không.
8. **Đề xuất, chờ người dùng xác nhận:** (a) mốc so sánh gồm cả tọa độ đơn vị; (b) đưa OSM trực tiếp vào mô hình thay cho hai bước theo phần dư, vẫn báo cả hai để so với paper; (c) giữ ảnh Sentinel-2 như một thí nghiệm có kết quả âm, không đưa vào mô hình cuối. Số liệu: `results_summary.md` mục K.
9. **Gán nhãn tay: prefill hay gán mù.** `data/labels/label_sample_prefill.csv` có nhãn gợi ý của LLM (nhanh hơn nhưng người soát có thể bị neo theo gợi ý); `data/labels/label_sample.csv` không có gợi ý (đo độc lập hơn). Lúc đầu LLM đề xuất prefill để tiết kiệm công, chưa nêu rủi ro thiên lệch. Khuyến nghị sau khi người dùng hỏi: gán mù 50 tin đầu, so với nhãn LLM để đo mức đồng ý; nếu cao thì dùng prefill cho phần còn lại. Chờ người dùng chọn. Nhãn người chưa có, nên mọi số về độ chính xác regex vẫn là số tạm.

## 08/11/2026 (lần 2): hoàn thiện gắn vị trí
1. **Khoảng 300 m–1 km giữ ở mức phường** (xác nhận lựa chọn tạm ở mục 3 bên trên).
2. **Gộp đường hai chiều và lọc điểm:** trong mỗi đơn vị, bỏ đoạn way một chiều (`oneway`) nếu ≥ 80% chiều dài nằm trong 40 m quanh các đoạn đã giữ (duyệt từ dài đến ngắn); chiều dài đơn vị tính lại sau khi gộp. Điểm lấy mẫu cách một điểm khác của cùng đơn vị < 50 m thì bỏ.
3. **Đường tên dạng số** (Số 5, 10, 14B…; chỉ đơn vị khớp exact): nếu các cụm đoạn OSM cùng tên trong phường (gộp các đoạn cách nhau ≤ 30 m thành một cụm) cách nhau > 500 m thì chuyển về mức phường, `ly_do = so_trung_ten` (giá trị mới).

## 12/11/2026: giai đoạn 1/4 của PROTOCOL bản 1, dựng tầng 1 (chờ duyệt)
Căn cứ: `PROTOCOL.md` mục 1.1–1.9, 4. Số liệu: `results_summary.md` mục U.
1. **Phễu mới `data/processed/df_scope_p1.parquet` (51.511 tin)**, theo đúng 7 bước của PROTOCOL 1.1. Logic bước 1, 2, 4, 7 chép nguyên văn từ notebook R2; logic bước 6 chép từ `step_mentor_checks.py` (mục Q/C), đặt ở `src/lib/p1_lib.py`. Kiểm hồi quy: dùng các hàm này dựng lại phễu cũ ra đúng 50.537 tin; bước 6 trên tập cũ ra đúng 136 tin như `mentor_C_flags.parquet`.
2. **Bước 6 dùng số tầng hợp nhất** (cột gốc trong [1; 15], regex bổ sung), như mục Q/C. Kết quả: loại 202 tin (Nhà 93, Biệt thự 17, Shophouse 92 = 6,07% số shophouse).
3. **Hai tin được bảo vệ bị mất khỏi phạm vi, chưa thay** (PROTOCOL không nói cách thay): r98166 (mẫu 150 tin, bị loại ở bước 6); r112659 (holdout 40, bị gộp vào nhóm trùng giữ r147300). **Chờ người dùng quyết định.**
4. **Cách hiểu PROTOCOL 1.8 (tập khóa):** trong mỗi phường, xáo các nhóm đơn vị (seed 42, phường xét theo thứ tự tên); thêm nhóm khi tổng còn dưới 15% số tin của phường; bỏ qua nhóm làm tổng vượt 20%. Kết quả 16,2% tổng số tin (lớn nhất 19,8% ở một phường). Nếu muốn tổng gần 15% hơn thì phải đổi thành "chỉ thêm khi tổng sau khi thêm ≤ 15%". **Chờ duyệt.**
5. **Tin được bảo vệ** = mẫu 150 + holdout 40 + mọi id dạng `r<số>` xuất hiện trong `results/w2/audit/*.txt`, `results/w2/audit/doc_tay_*.csv`, `results/w2/audit/m2_vao_mo_hinh.csv`, gồm cả nhật ký và bản sao báo cáo rà soát. Không tính 4 file chỉ là danh sách toàn bộ, không đọc từng tin: `m2_tat_ca.csv`, `m2_phan_loai.csv`, `khoang_cach_tat_ca.csv`, `dedup_rules.csv`. Tổng 1.016 id (475 trong phạm vi). Nguồn từng id: `results/w2/protected_ids.csv`.
6. **Gán fold:** hàm `greedy_folds` (`src/lib/p1_lib.py`): xáo nhóm theo seed rồi đưa vào fold ít tin nhất. Fold phường "không xáo trộn" = xếp phường lớn trước rồi gán tương tự (như `GroupKFold` của sklearn). Tin tương lai: năm đăng > 2025 là tập kiểm tra.
7. **Nhóm tài sản không nối qua tiêu đề trống** (hiện có 0 tin). Liên kết (iv) của nhóm đơn vị giữ trong code dù sau bước 7 không còn cặp nào để nối (mục U5).
8. **Chưa chuyển `df_scope.parquet` cũ và các script đọc `folds.parquet` cũ vào `archive/w2_archive/`** (PROTOCOL 1.1, 4.6), vì lệnh giai đoạn 1 là không sửa hay xóa file cũ, và `eval_lib.load_base()` vẫn đọc `df_scope.parquet`. Sẽ làm ở giai đoạn 2 khi được duyệt.
9. **Git:** `git init`; `core.autocrlf=false` (để git không đổi ký tự xuống dòng của file đang có). `.gitignore` loại `*.parquet`, `*.gpkg`, `*.tif`, `data/external/`, cache HF, và thêm `*.npy` (4 file embedding ảnh 52 MB trong `data/interim/sat/`). md5 của file dữ liệu tầng 1 ở `results/w2/manifest_p1.csv`. `step_c_d.py` chuyển từ `old/` sang `archive/w2_archive/`.

## 12/11/2026: giai đoạn 2/4 của PROTOCOL bản 1, đặc trưng và dữ liệu vị trí (chờ duyệt)
Căn cứ: `PROTOCOL.md` mục 1.7, 1.10, 2.1, 3, 4. Số liệu: `results_summary.md` mục V.

**Quyết định của người dùng về 5 điểm ở mục U** (12/11/2026):
1. Không thay r98166 (mẫu 150 tin, bị loại ở bước 6) và r112659 (holdout, bị gộp vào nhóm giữ r147300). Mẫu còn 149 và 39 tin.
2. Giữ tập kiểm tra cuối 8.324 tin (16,2%), theo đúng cách hiểu câu chữ PROTOCOL 1.8 ở mục U.
3. Giữ liên kết (iv) của nhóm đơn vị, dù sau bước 7 không còn cặp nào để nối.
4. Chấp nhận rò rỉ nhỏ qua liên kết (ii) khác phường (23 tin giữa tập khóa và phần CV; 38 tin trải hai fold kịch bản chính), ghi vào giới hạn (PROTOCOL 5).
5. Chuyển file cũ vào `archive/w2_archive/` ở bước A3 của giai đoạn 2 (đã làm, mục V1).

**Quyết định khi làm giai đoạn 2:**
6. **Ngoại lệ của quy tắc khoảng cách:** "lên tới / lên đến" không tính là khoảng cách (nghĩa "tới mức"), vì PROTOCOL 3.3 nhằm bỏ số khoảng cách, còn "ngang lên đến 11m" (r72946) là kích thước. Có test.
7. **Cờ `co_toa_can_ho` chỉ xét tiêu đề, bỏ cụm chỉ ý định, chỉ bật cho nhóm nhà.** Quét cả mô tả thì bật ở 3.852 tin Đất; đọc 8 tin Đất có cụm này trong mô tả: 0/8 là tòa căn hộ. Căn cứ dùng tiêu đề: T4/7, 8/10 tin nhóm nhà có "căn hộ" trong tiêu đề là tòa căn hộ. Kết quả: 1.924 tin nhà (8,42%).
8. **Bậc v1 dùng cột gốc mặt tiền sau kiểm tra hợp lệ**: cột gốc làm chiều sâu < 3 m coi là trống (PROTOCOL 3.2 "không thể có"), vì PROTOCOL 2.1 ghi v1 dùng "cột gốc đã làm sạch".
9. **PCA của ảnh khớp trên toàn bộ 6.357 điểm lấy mẫu của `df_scope_p1`**, kể cả điểm của đơn vị thuộc tập kiểm tra cuối, như cách cũ. PCA không dùng y. Nếu muốn chặt hơn thì khớp chỉ trên điểm của phần CV; khi đó phải chạy lại `p1_sat_features.py`.
10. **Bộ nhớ đệm OSM và ảnh** (PROTOCOL 4.5) gieo từ kết quả cũ, với điều kiện file đầu vào (OSM, ảnh) có thời điểm sửa sớm hơn kết quả cũ (có assert). Mỗi lần chạy tính lại 20 đơn vị OSM và 8 điểm ảnh trúng bộ nhớ đệm để kiểm. Lần này khớp tuyệt đối.
11. **Cột `dac_trung_muc_phuong` của bảng ảnh bỏ khỏi `SAT_P1`**, vì trùng tên và trùng nghĩa với cột cùng tên trong `OSM_P1`.
12. **Cờ `nghi_can_ho` (tiêu đề có "chung cư") giữ như PROTOCOL yêu cầu, nhưng đọc 10 tin phần CV: 0/10 là căn hộ** (9 tin chỉ lấy chung cư làm mốc vị trí). Đề xuất định nghĩa lại hoặc bỏ ở giai đoạn sau. Cờ chất lượng không vào mô hình nên không ảnh hưởng kết quả.
13. **Kịch bản tin tương lai trong `location_features_p1`:** fold trong theo nhóm tài sản (như kịch bản ngẫu nhiên), để tin đăng lại không nằm hai phía fold trong.
14. **`cache/w2/` và `*.npz` đưa vào `.gitignore`** (embedding ảnh khoảng 50 MB); md5 ghi trong `results/w2/manifest_p1.csv`.
15. **Không ghi lại `data/labels/label_sample_prefill.csv`** khi chạy lại kiểm regex (B4), vì nội dung file không phụ thuộc regex; kết quả kiểm ghi vào file mới `holdout_check_p1.csv`, `prelabel_check_p1.csv`.

## 12/11/2026: giai đoạn 3/4 của PROTOCOL bản 1, chạy thang v0–v5 (chờ duyệt)
Căn cứ: `PROTOCOL.md` mục 1.10, 2.1, 2.2. Số liệu: `results_summary.md` mục W.

**Quyết định của người dùng về 4 điểm ở V8 / báo cáo giai đoạn 2** (12/11/2026):
1. Bỏ cờ `nghi_can_ho` khỏi `QUALITY_FLAGS` (đọc 10 tin: 0/10 là căn hộ). Cột vẫn còn trong `tab_features_p1.parquet`, không dùng.
2. Chấp nhận `co_toa_can_ho` chỉ xét tiêu đề, chỉ bật cho nhóm nhà.
3. Giữ PCA ảnh khớp trên mọi điểm lấy mẫu, kể cả điểm của đơn vị thuộc tập kiểm tra cuối; ghi vào giới hạn (PROTOCOL 5).
4. Chấp nhận ngoại lệ "lên tới / lên đến" của quy tắc khoảng cách, và ở v1 mặt tiền cột gốc làm chiều sâu < 3 m coi là trống.

**Bước 0, kiểm trước khi chạy mô hình:**
5. **Giữ `co_toa_can_ho` trong v2.** Luật đặt trước (người dùng): đọc 10 tin nhà có cờ = 1 ở phần CV (seed 42), ≥ 7/10 đúng là tòa nhà cho thuê theo phòng thì giữ. Kết quả 10/10 đúng (`results/w2/audit/p1_toa_can_ho_doc.txt`; pool 1.629 tin phần CV).
6. **Cột ảnh của v5 chỉ còn biến thể đã khai báo: 55 cột** = 23 chỉ số (19 chỉ số phổ Sentinel-2, 4 địa hình) + 32 thành phần PCA của SSL4EO-S12 cửa sổ 2,24 km (trung bình các điểm của đơn vị, `pcXX_tb`). **Bỏ 16 cột** `pc00_dl`…`pc07_dl` (độ lệch chuẩn) và `pc00_min`…`pc07_min` (giá trị nhỏ nhất) của 8 thành phần đầu giữa các điểm của đơn vị, vì ngoài biến thể khai báo. Danh sách và phân nhóm: `results/w2/log_p1_sat_cols.txt`. v5 còn 134 cột (trước 150).

**Cấu hình và cách chạy (bước 1–5):**
7. **Cấu hình giữ như cũ** (in ở đầu `results/w2/log_p1_ladder.txt`):
   - v0: hồi quy tuyến tính ln diện tích × loại hình (như M0);
   - v1–v5: LightGBM `n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=42, n_jobs=8`, như `archive/w2_archive/step_baseline.py`;
   - mức giá khu vực: `LocationEncoder` cũ (4 cột), tính chỉ trên tập học của fold; tin học nhận giá trị từ fold trong theo nhóm của kịch bản (`location_features_p1`).
8. **Thêm commit `p1_tang3_truoc_chay` (d807fc6)** chỉ chứa `src/w2/p1_ladder.py`, vì PROTOCOL 4.1 yêu cầu commit trước lần chạy chính thức.
9. **Cách đọc luật 2.2:**
   - (b) đếm ΔR² > 0 theo nghĩa chặt;
   - (c) là ΔR² trung bình của 5 lần chia kịch bản chính;
   - ΔR² điểm tính trên toàn bộ OOF, KTC lấy từ phân vị bootstrap của hiệu.
10. **Kết luận thang (W3):** giữ v1, v2, v3, v4. **Bỏ v5 (ảnh)**: (a) không đạt, s42 −0,0011 [−0,0046; +0,0014]; (c) không đạt, trung bình +0,0004 < 0,005; (b) đạt 4/5. **Bậc cuối được giữ là v4**, nên v6 dựng trên v4.
11. **Dòng phụ OSM hai bước:**
    - bước 1 dùng chính OOF của v3 trên fold ngoài (cùng mô hình, cùng dữ liệu, nên không học lại);
    - phần dư của tập học lấy từ fold trong, với v3 và mức giá khu vực tính lại trong fold trong;
    - bước 2 dùng tham số M8 cũ.
12. **Phép thử mô tả:**
    - "cờ từ mô tả" là 13 cờ cũ (`FLAGS`), còn `co_toa_can_ho` thử riêng;
    - 6 nhóm OSM chia như `step_osm_eval.py` cũ; cột `dac_trung_muc_phuong` (không có ở bản cũ) xếp vào nhóm phường để 6 nhóm phủ đủ 53 cột.
13. **Báo theo loại hình (PROTOCOL 1.10):** Nhà gồm cả Biệt thự/Nhà liền kề; Đất; Shophouse. R² trong nhóm tính với trung bình riêng của nhóm.
14. **59/70 dòng `registry.csv` có `git_commit` = `d807fc6…+sua_chua_commit`.**
    - Nguyên nhân: `src/w2/p1_ladder_report.py` được tạo (chưa theo dõi) lúc 15:56 khi đang chạy, và `git_commit()` tính cả file .py chưa theo dõi.
    - Code đã chạy không khác d807fc6 (`git diff d807fc6 -- src/w2/p1_ladder.py src/lib/eval_lib.py src/lib/features.py` rỗng).
    - Không sửa sổ, vì sổ chỉ ghi thêm.
15. **Chưa tự đổi theo phép thử mô tả** (tầng 3 không dùng để quyết định), dù bỏ `co_toa_can_ho` làm R² tăng +0,0017 [+0,0007; +0,0028]. Chờ người dùng quyết (W9).

## 12/11/2026: giai đoạn 4/4 của PROTOCOL bản 1, v6 (tinh chỉnh), phân tích lỗi, gói bằng chứng (chờ duyệt)
Căn cứ: `PROTOCOL.md` mục 1.7, 1.10, 2.2, 2.3. Số liệu: `results_summary.md` mục X.

**Quyết định của người dùng về W9** (12/11/2026):
1. Giữ `co_toa_can_ho` trong v2 như khai báo. Đưa có/không cờ này vào không gian tìm kiếm của v6.
2. Ngân sách v6 như mục B của chỉ thị giai đoạn 4 (ghi ở dưới, trước khi chạy).
3. Shophouse: ghi vào giới hạn, và phân tích lỗi riêng ở bước C.
4. Sửa `git_commit()` để bỏ qua file chưa theo dõi. Giữ nguyên các dòng cũ của `registry.csv`.

**Bước A:**
5. `eval_lib.git_commit()` thêm `--untracked-files=no`: chỉ file .py đã theo dõi mà bị sửa chưa commit mới làm thêm hậu tố `+sua_chua_commit`.
   - Test `src/w2/p1_test_git_commit.py` chạy trong kho git tạm: 4/4 đạt (kho sạch; thêm .py chưa theo dõi; sửa file không phải .py; sửa .py đã theo dõi).
   - 59 dòng cũ mang hậu tố (W9/4) giữ nguyên.

**Bước B, KHAI BÁO v6 (ghi và commit TRƯỚC KHI CHẠY; PROTOCOL 2.3):**
6. **v6 = v4 + tinh chỉnh.** Chỉ phần CV, kịch bản chính, lần chia s42. Tìm ngẫu nhiên **40 cấu hình** (seed 42) và chọn theo R² cao nhất.
7. **Không gian (2.592 tổ hợp):**
   - (learning_rate, n_estimators) ∈ {(0,04; 400), (0,02; 1.000), (0,01; 2.000)};
   - num_leaves ∈ {15, 31, 63, 127};
   - min_child_samples ∈ {10, 30, 100, 300};
   - subsample ∈ {0,7; 0,8; 1,0} (subsample_freq = 1);
   - colsample_bytree ∈ {0,5; 0,8; 1,0};
   - reg_lambda ∈ {0, 1, 10};
   - co_toa_can_ho ∈ {có, không}.

   Các tham số khác giữ như v4. Mức giá khu vực như v4.
8. **Danh sách 40 cấu hình** rút bằng `numpy.random.default_rng(42).choice(2592, 40, replace=False)` trên tích Descartes theo thứ tự trên. Danh sách lưu ở `results/w2/p1_v6_cauhinh.csv` (`src/w2/p1_v6.py khai_bao`), có trước khi chạy: 16 cấu hình có cờ, 24 không (đính chính sau khi chạy: bản commit 37db43c ghi nhầm 15/25; danh sách trong file CSV không đổi).
9. **Sau khi chọn cấu hình:**
   - chạy trên 5 lần chia và 3 kịch bản phụ;
   - áp luật 2.2 cho v6 − v4: (a) và (b); (c) không áp vì tinh chỉnh không tốn tiền hay công dữ liệu;
   - báo riêng ΔR² trung bình trên s43–s46 (không dùng để chọn), làm con số ít lạc quan hơn.
10. **Dao động do seed:** chạy v4 và v6 với seed mô hình 42, 43, 44 trên s42.
11. **Bậc cuối** = v6 nếu qua luật (a) và (b); nếu không thì giữ v4.
12. **Mỗi cấu hình thử ghi một dòng `registry.csv`** (bậc `v6_thu_XX`) kèm OOF. Lượt chạy chính thức của cấu hình được chọn ghi bậc `v6`.

**Kết quả và quyết định khi chạy (bước B–D):**
13. **Cấu hình được chọn: `v6_thu_24`.** learning_rate 0,01, 2.000 cây, 63 lá, min_child_samples 30, subsample 0,7, colsample_bytree 0,8, reg_lambda 1, **có cờ tòa căn hộ**. R² s42 0,8410 (v4: 0,8357).
14. **Luật 2.2 cho v6 − v4: qua.**
    - (a) s42: +0,0053 [+0,0034; +0,0074];
    - (b) dương 5/5 lần chia (+0,0053; +0,0058; +0,0057; +0,0053; +0,0065);
    - ΔR² trung bình s43–s46 là +0,0058.

    **Bậc cuối = v6.** Cấu hình ghi ở `src/lib/features.py` (`V6`, `V6_PARAMS`, đặt ngoài `LADDER`) và ở `results/w2/p1_v6_chon.json`, có assert khớp. Tập kiểm tra cuối sẽ chấm v1, v3, v6 (PROTOCOL 1.8). **Chưa chấm.**
15. **Dao động do seed mô hình (s42):** v4 0,8335–0,8357; v6 0,8410–0,8416.
16. **Bước 2 của lượt chọn:** lượt s42 của v6 là chạy lại cấu hình `v6_thu_24`. Có assert khớp OOF lúc tìm, và lưu thêm dưới tên `v6` để đặt tên thống nhất.
17. **C4:** gói `shap` không có sẵn và không cài (theo chỉ thị). SHAP lấy bằng TreeSHAP có sẵn của LightGBM (`pred_contrib=True`), cho đúng giá trị SHAP của mô hình cây.
18. **C5:**
    - "bỏ tin có cờ khi học" bỏ tin khỏi cả bước tính mức giá khu vực của fold đó, không chỉ khỏi mô hình;
    - "bỏ nhóm OSM khỏi v4" dùng tham số v4 (để so với phép thử thêm nhóm vào v3 ở giai đoạn 3).
19. **C2:** phân loại nguyên nhân là nhãn LLM đọc tay (40 tin, phần CV). Mức "chắc" / "nghi" ghi ở `results/w2/p1_loi_lon_phan_loai.csv`.
20. **C3:** sai số theo đơn vị chỉ tính cho tin mức đường × phường, đơn vị có ≥ 5 tin. Moran's I dùng 8 láng giềng gần nhất (trọng số chuẩn hóa theo hàng), kiểm định hoán vị 999 lần, seed 42.
21. **Không tự đổi gì theo phân tích lỗi.** Hai đề xuất (cờ "giá trong mô tả lệch cột giá"; cờ "tin dự án") chờ người dùng quyết (X8).

## 14/11/2026: bổ sung PROTOCOL (mục 7) và khai báo thế hệ 2 (hướng A, B), ghi TRƯỚC KHI CHẠY
Căn cứ: `docs/w2/design_gen2.md` (bản đã sửa 14/11/2026); `PROTOCOL.md` mục 7. Người quyết: người dùng, 14/11/2026.

**A. Bổ sung PROTOCOL (chỉ áp dụng từ 14/11/2026; kết quả tuần 2 giữ nguyên):**
1. **Bỏ lặp 5 lần chia s42–s46; mọi phép so mới chỉ dùng s42** (`PROTOCOL.md` 7.1).
   - Số kiểm lại từ file đã có: R² của v6 qua 5 lần chia là 0,8410; 0,8384; 0,8381; 0,8387; 0,8417 (`p1_v6_ket_qua.csv`). ΔR² của OSM (v4 − v3) là 0,0124; 0,0110; 0,0125; 0,0110; 0,0143 (`p1_ladder_delta.csv`).
   - Khoảng tin cậy bootstrap ở s42 của v4 − v3 là [+0,0076; +0,0173], rộng 0,0097; dao động giữa 5 lần chia chỉ 0,0034.
2. **Luật giữ/bỏ mới** (7.2): (a) khoảng tin cậy 95% ở s42 không chứa 0; (c) thành phần tốn kém cần ΔR² ở s42 ≥ 0,005; bỏ (b).
3. **Kịch bản mô tả** thưa dần, khối không gian, quận chưa thấy (7.3); fold lưu ở `results/w2/folds_p1_khoi.parquet`; không sửa `folds_p1.parquet`.
4. **Chỉ số phụ cho khoảng dự đoán** (7.4).
5. **Chấm thêm A/B trên tập kiểm tra cuối** (7.5), theo danh sách ở mục C dưới đây.
6. **Cờ chất lượng làm đầu vào mô hình sai số**, trừ cờ tính từ giá (7.6); danh sách ở mục D.
7. **Nhánh ảnh không dừng hẳn:** đúng một lượt DINOv3 bản vệ tinh (mục E).

**B. Sửa thiết kế** (chi tiết ở `docs/w2/design_gen2.md`):
8. A, "ảnh thay được tọa độ": biên tương đương đặt trước ±0,005 R². Khoảng tin cậy của S4 − S1 nằm trọn trong biên thì ghi "tương đương"; nằm trọn ngoài thì ghi "kém" hoặc "hơn"; còn lại ghi "chưa xác định".
9. A, kiểm độ nhạy ở chế độ thưa: cấu hình nhỏ `num_leaves=7, min_child_samples=50` (tham số khác như cấu hình thang) cho S0, S1, S2, S3, S3d ở p ≤ 10%; bên cạnh kiểm độ nhạy bằng tham số v6 cho S1, S2.
10. A trục 1: seed rút mẫu 42, 43, 44 ở p ≤ 5%; một seed (42) ở p ≥ 10%; không lặp trên s43–s46. Chỉ số tính riêng từng seed rồi lấy trung bình.
11. A trục 2: một gốc lưới (seed 42).
12. A và B: bỏ mọi điều kiện "cùng dấu ở 4/5 seed hoặc lần chia"; giữ luật "hai mức liền nhau" ở A. B: kiểm độ phủ trên s42.
13. B, khoảng không đối xứng: hiệu chuẩn riêng phân vị dưới (α/2) và trên (1 − α/2) của sai số có dấu chia độ khó. Cách cắm giá giao dịch khi lệch hệ thống: ước độ lệch trung vị δ rồi hiệu chuẩn hai phân vị trên phần còn lại; δ theo nhóm khi nhóm có từ 100 giao dịch.
14. B, phép so chính thức dùng điểm Winkler ở mức 90%; mức 80% chỉ báo cáo. Biến thể được chọn: đi U0 → U4, dừng ở bước đầu tiên không "có ích", lấy biến thể ngay trước.
15. Tên bộ dữ liệu công khai ghi bình thường trong tài liệu; chỉ không nhắc tên tổ chức nơi thực tập hay dự án nội bộ.

**C. Danh sách mục chấm trên tập kiểm tra cuối (một lần, tuần 6). Không thêm mục nào sau khi A/B đã chạy.**
16. Theo PROTOCOL 1.8: **v1, v3, v6**, học trên toàn bộ phần CV, cấu hình như `src/lib/features.py`.
17. **Hướng A, 5 mô hình:** bộ S1 (= V3) và S2 (= V4), tham số thang (400 cây, 31 lá), học trên phần CV giữ p% nhóm tài sản với p ∈ {100, 10, 1}, seed rút 42, cách rút lồng nhau như trục 1. S1 ở 100% chính là v3 của điểm 16, nên số mô hình mới là 5. Báo: R², MdAPE của từng mô hình; ΔR² (S2 − S1) ở ba mức, khoảng tin cậy bootstrap 1.000 lần theo nhóm đơn vị của tập kiểm tra cuối.
18. **Hướng B, 2 bộ khoảng:** U0 (mốc) và biến thể được chọn theo điểm 14, ở mức 80% và 90%. Cách dựng cho tập kiểm tra cuối: giá đoán từ v6 học trên toàn bộ phần CV; sai số của phần CV lấy từ dự đoán ngoài fold của v6 ở s42; mô hình độ khó học trên các sai số đó; hai phân vị hiệu chuẩn lấy từ độ khó tính chéo theo 5 fold của s42. Báo: độ phủ chung và từng phía, độ rộng trung vị, điểm Winkler, hiệu điểm Winkler (biến thể được chọn − U0) kèm khoảng tin cậy.
19. Tên biến thể được chọn và mã commit của code B phải ghi vào file này **trước** khi mở tập kiểm tra cuối. Đường ảnh DINOv3, A2 và B2 không chấm trên tập kiểm tra cuối.

**D. Đầu vào của mô hình độ lớn sai số (hướng B): từng mục và nguồn tính.** Quy tắc: không dùng gì tính từ giá hoặc giá/m² của chính tin.
20. **Dùng:**
    - loại hình, ln diện tích (cột gốc);
    - giá đoán của v6 (với tin học: dự đoán từ fold trong);
    - số ô trống trong mặt tiền, độ rộng đường, số tầng, phòng ngủ, phòng tắm, hướng;
    - `nhieu_so_m2`: mô tả có từ 2 con số m² (≥ 10) lệch nhau trên 2% (`src/w2/p1_build_scope.py` dòng 114–115);
    - `nghi_duong_rong`: độ rộng đường hợp nhất ≥ 20 m và mô tả có kiệt/hẻm/ngõ (`src/w2/p1_tab_features.py` dòng 88);
    - `mat_tien_goc_sau_lt3`: cột gốc mặt tiền làm chiều sâu = diện tích / mặt tiền < 3 m (`src/w2/p1_tab_features.py` dòng 83); dùng diện tích, không dùng giá;
    - số lần đăng theo mô tả: số tin gốc trong nhóm trùng có cùng mô tả chuẩn hóa với tin được giữ (vế thứ nhất của quy tắc A; khóa không chứa giá).
21. **Loại vì phụ thuộc giá:**
    - `gia_m2_bien` (tính từ giá/m²; `src/w2/p1_build_scope.py` dòng 113);
    - số lần đăng theo quy tắc A đầy đủ (`n_nhom` của `dup_groups_p1.parquet`): vế thứ hai của quy tắc dùng khóa (đường, phường, giá, diện tích);
    - cờ "giá trong mô tả lệch cột giá" (chưa dựng; không dựng cho B).
22. Không dùng vì chưa có và không dựng thêm: "nhiều lô", "tin dự án". `nghi_can_ho` đã bỏ khỏi danh sách cờ từ giai đoạn 3.
23. Đặc trưng hình học của dữ liệu giá (U2) dùng giá của tin khác trong phần học, không dùng giá của chính tin; tin học không đếm đơn vị của chính nó.

**E. DINOv3 bản vệ tinh: giấy phép và khai báo.**
24. Mô hình `facebook/dinov3-vitl16-pretrain-sat493m` (Hugging Face): ViT-L, ô 16, khoảng 0,3 tỉ tham số, vector 1.024 chiều; học trước trên ảnh vệ tinh RGB 0,6 m.
25. **Giấy phép đã đọc ngày 14/11/2026** tại trang mô hình và trang giấy phép của bên phát hành (`ai.meta.com/resources/models-and-libraries/dinov3-license/`): "DINOv3 License", bản 14/08/2025, giấy phép riêng.
    - Cho phép dùng, sao chép, phân phối, sửa; không thu phí.
    - Phải ghi nhận việc dùng trong công bố nghiên cứu; nếu phân phối lại thì kèm bản giấy phép và dòng "Built with DINOv3".
    - Cấm dùng cho quân sự, hạt nhân, gián điệp, vũ khí; phải tuân thủ kiểm soát thương mại.
    - Kho có cổng: phải đăng nhập và đồng ý chia sẻ thông tin tài khoản Hugging Face với bên phát hành. Người dùng tự làm bước này.
    - Kết luận: dùng được cho dự án (chỉ tính vector trên máy, không phân phối lại trọng số); báo cáo phải có dòng ghi nhận.
26. **Chưa tải.** Trọng số ước 1,2 GB; ổ C còn khoảng 1,5 GB. Phải dọn chỗ và hỏi người dùng trước khi tải (quy tắc 5 của quy ước dự án).
27. Cấu hình một lượt duy nhất: ảnh `s2_median_2025.tif`, ba kênh đỏ, lục, lam; cửa sổ 224 điểm ảnh (2,24 km); kéo giãn phân vị 1–99% về [0; 1], rồi chuẩn hóa theo cấu hình tiền xử lý đi kèm mô hình; token lớp (CLS); PCA 32 chiều, whiten, seed 42, khớp trên toàn bộ điểm lấy mẫu; gộp theo đơn vị bằng trung bình. Bộ S3d = V4 + 23 chỉ số + 32 thành phần; S4d = V2 + 23 chỉ số + 32 thành phần.
28. Hai hình kiểm tra vector: láng giềng gần nhất (6 đơn vị phần CV có từ 10 tin, mỗi đơn vị một quận, rút seed 42; 5 láng giềng theo cosin, chỉ lấy đơn vị cách xa hơn 2,24 km; làm cả cho SSL4EO); tương quan hạng của 8 thành phần đầu với chỉ số phổ.
29. Giới hạn ghi trước: mô hình học trên ảnh 0,6 m, ảnh đưa vào là 10 m. Kết quả âm chỉ nói về ảnh 10 m.

**F. Số lượt chạy dự kiến và số phép thử phải khai (PROTOCOL 2.4):**
30. **A: 201 lượt 5 fold** (bản đề xuất: khoảng 360). Trục 1 cấu hình chính 7 bộ × 13 = 91; trục 2 cấu hình chính 7 bộ × 5 + 3 = 38; độ nhạy tham số v6 2 bộ × 11 = 22; độ nhạy cấu hình nhỏ 5 bộ × 10 = 50.
31. **B:** 20 lần học v6 (fold trong, s42) và 125 lần học mô hình độ lớn sai số.
32. **DINOv3:** 1 lượt trích đặc trưng.
33. **Phép thử phải khai: 11**, cộng tối đa 1 của phần mở rộng.
    - A, 5 phép đọc: OSM phụ thuộc lượng dữ liệu giá; ảnh SSL4EO có giá trị ở chế độ thưa; ảnh DINOv3 có giá trị ở chế độ thưa; ảnh SSL4EO tương đương tọa độ; ảnh DINOv3 tương đương tọa độ.
    - A, 1 phép mô tả: S3d − S2 ở p = 100%.
    - B, 4 phép so điểm Winkler (U1 − U0, U2 − U1, U3 − U2, U4 − U3) và 1 phép kiểm độ phủ.
    - A2 hoặc B2: tối đa 1.

**G. Phép đo rẻ (mục 4 của thiết kế), định nghĩa ghi trước khi chạy.** Script `src/w2/g2_do_re.py`; không học mô hình; không đọc tập kiểm tra cuối.
34. Phép 1: sai số r của v6 (OOF s42). Tỉ lệ giữa các đơn vị (`unit_cv`) = (SS giữa − (J − 1) × MS trong) / SS toàn phần, như cách hiệu chỉnh của phân rã phương sai tuần 1. **Con số áp bảng luật là bản mọi tin**; bản bỏ tin có |r| > ln 5 là kiểm độ nhạy. Khoảng tin cậy bootstrap 1.000 lần theo nhóm đơn vị. Tính kèm cho v3, v4.
35. Phép 2: chỉ tin có tọa độ mức đường × phường. Mật độ = số tin phần học của fold (cũng mức đường × phường) trong 500 m quanh tọa độ đơn vị. Ba nhóm theo phân vị 1/3 và 2/3. Mức giảm = MSE(v3) − MSE(v4), OOF s42 cấu hình thang. Luật "từ 2 lần" tính trên mức giảm tuyệt đối; khoảng tin cậy của hiệu (thưa nhất − dày nhất). Tin chỉ biết phường báo riêng.
36. Phép 3: như phép 2, chia theo `chieu_dai_don_vi_m`. "Giúp nhiều hơn ở đơn vị ngắn" khi khoảng tin cậy của hiệu (ngắn nhất − dài nhất) nằm trên 0. In bảng chéo mật độ × độ dài.
37. Phép 4: tài sản = nhóm tài sản có mọi tin được giữ thuộc phần CV; thành viên = mọi tin gốc trong nhóm trùng của các tin đó; P1, P2 là giá tin đăng đầu và cuối; đếm khi |ln(P2/P1)| > 0,005 và cách nhau ≥ 14 ngày. Báo thêm số còn lại sau khi bỏ thay đổi quá 50%.
38. Bảng luật quyết định: như mục 4 của `docs/w2/design_gen2.md`, không đổi.

**H. Kết quả phép đo rẻ và quyết định theo bảng luật (chạy sau commit cad8b90; số liệu: `results_summary.md` mục Y; chờ duyệt):**
39. **Sửa script sau commit khai báo:** phép 4 dừng vì đọc ngày đăng sai định dạng. Sửa một dòng cho giống `src/w2/p1_build_scope.py` dòng 33 (`format="ISO8601"`), thêm dòng in số tin thiếu ngày (0/84.548). Phép 1–3 không đổi code và cho đúng cùng số ở hai lần chạy.
40. **Phần sai số giữa các đơn vị của v6: 22,6% [19,1; 26,1]** (mọi tin). Rơi vào dòng 15–30%: A2 chỉ làm nếu A cho thấy đường cong không phẳng. Kiểm độ nhạy (bỏ 87 tin lệch quá 5 lần): 27,1% [23,1; 31,0]. Ước thô trước khi đo (khoảng 30%) là cao.
41. **Mật độ dữ liệu giá:** mức giảm MSE của OSM ở nhóm thưa nhất 0,0083, dày nhất 0,0065; tỉ số 1,28; hiệu +0,0018 [−0,0039; +0,0082]. Không đạt luật "từ 2 lần". Theo bảng luật: vẫn chạy A nhưng hạ kỳ vọng; **B thành kết quả chính**.
42. **Độ dài đơn vị:** hiệu (ngắn nhất − dài nhất) −0,0027 [−0,0081; +0,0028]. Không có bằng chứng cho giả thuyết 1.2(c).
43. **Cổng B2:** 773 tài sản (cần 1.000; dưới 500 mới bỏ hẳn). Không qua cổng. 69,7% trong 762 tài sản dùng được là tăng giá.
44. Quan sát ngoài luật đặt trước, chỉ ghi lại: ở 6.185 tin chỉ biết phường, mức giảm của OSM là −0,0037 [−0,0124; +0,0037].
45. Không tự đổi thiết kế theo các kết quả này. Chưa chạy A/B.

## 15/11/2026: thế hệ 2, quyết định sau hai vòng phản biện và khai báo trước cho B1 và C (ghi TRƯỚC KHI CHẠY)
Căn cứ: `docs/w2/specs/00_quy_uoc_chung.md`, `docs/w2/specs/B1_khoang_du_doan.md`, `docs/w2/specs/C_trong_don_vi.md`. Người quyết: người dùng, 15/11/2026.

**A. Quyết định của người dùng:**
1. Phân vai: kiến trúc sư ra quyết định và viết đặc tả, không code; code giao cho mô hình khác theo đặc tả.
2. Duyệt chạy A và B; **B chạy trước**.
3. **Bỏ B2** (tin đăng lại đổi giá): 773 tài sản, dưới cổng 1.000; 69,7% là tăng giá.
4. **DINOv3 hoãn** đến khi B xong. Giữ `bge-m3` trong cache.
5. **Duyệt hướng C** (phần sai số trong đơn vị), kèm khai báo trước ở mục C và D dưới đây.
6. **Vị trí vi mô thành trụ cột của C** và là hình chủ lực H3 của báo cáo, thay cho đường cong quy đổi của A. A vẫn chạy, thành phần hỗ trợ.
7. **Kết luận chính của H2** là "hiệu chuẩn thông thường phủ thiếu ở đường chưa thấy", đo trực tiếp, không giả định phân phối. U3, U4 là phần phụ.
8. **Nhúng văn bản che số (C3):** đúng một lượt đo, làm sau vị trí vi mô. Che mọi con số giá, diện tích, mặt tiền, số tầng (đã là đặc trưng); báo riêng tin có và không nhắc giá trong mô tả. Đặc tả viết sau khi có kết quả C1 và C2; luật N1 ở mục C có thể hủy lượt này.
9. Chỉ viết ngay ba đặc tả 00, B1, C. Các đặc tả còn lại (B2 về U3/U4 và tách nhiễu, A, C3, DINOv3, chấm tập kiểm tra cuối, báo cáo) viết sau khi có kết quả đầu tiên.

**B. B1, luật đặt trước** (chi tiết: `docs/w2/specs/B1_khoang_du_doan.md` mục 5):
10. Biến thể mới T0 = hiệu chuẩn thông thường: sai số trong lấy từ cách chia ngẫu nhiên theo nhóm tài sản (4 fold trong tập học, seed 42), độ rộng cố định. U0 = cùng cách, nhưng sai số trong theo nhóm đường. Hai biến thể chỉ khác nguồn sai số.
11. L1 (kết luận chính): độ phủ của T0 ở mức 90% từ 87,0% trở xuống và cận trên khoảng tin cậy dưới 90,0%.
12. L2: U0 "đạt" khi lệch không quá 3 điểm % ở cả hai mức. L3: U1 so với U0, U2 so với U1 "có ích" khi hiệu điểm Winkler 90% có khoảng tin cậy không chứa 0. L4: MdAPE của 50% số tin dễ nhất từ 10,0% trở xuống thì "tự định giá" mới lên hình chủ lực. L5: cách chọn biến thể như điểm 14 của mục 14/11.
13. Dừng sớm: độ phủ của U0 ở mức 90% ngoài [85%; 95%]; kiểm tái lập OOF của v6 lệch trên 1e-3.
14. Ước ghi trước (đoán của kiến trúc sư, giả định phân phối chuẩn, từ R² 0,889 và 0,841): T0 phủ khoảng 83% ở mức 90%.

**C. C1 (sàn nhiễu), định nghĩa và luật đặt trước** (chi tiết: `docs/w2/specs/C_trong_don_vi.md` phần C1):
15. Đại lượng: σ²_tin = phương sai ln(giá rao/m²) của cùng tài sản, cùng thời điểm, giữa các lần rao độc lập. Mốc W = phương sai sai số trong đơn vị của v6 (OOF s42).
16. L = ½ × trung bình bình phương hiệu ln(giá/m²) giữa tin đầu và tin cuối của cùng tài sản (cách nhau ≥ 14 ngày, kể cả tài sản không đổi giá), đã khử xu hướng tháng: **cận dưới** của σ²_tin. Bản chỉ gồm tài sản đổi giá không là cận nào.
17. U_r (mức 3) = ½ × trung bình bình phương hiệu sai số v6 giữa hai tin "sinh đôi" khác tài sản trên cùng đơn vị: **cận trên** của σ²_tin. Ba mức ghép đặt trước (lỏng, vừa, chặt).
18. Khử xu hướng tháng: hệ số biến giả tháng từ hồi quy có hiệu ứng cố định đơn vị trên phần CV; kiểm độ nhạy bằng xu hướng riêng nhà và đất.
19. Luật: N1: L/W ≥ 0,5 thì bỏ C3 và C2 chỉ còn là kết quả mô tả. N2: (U_r mức 3 − L)/W > 0,6 thì ghi "không xác định được sàn nhiễu từ giá rao". N3: các trường hợp khác báo khoảng [L; U_r].

**D. C2 (vị trí vi mô), luật đặt trước** (chi tiết: phần C2.1–C2.4 của đặc tả):
20. Bộ phân loại `vi_tri` ∈ {MT, KIET, KHONG_RO}, độ sâu hẻm, độ rộng hẻm; 6 luật theo thứ tự ưu tiên; 17 phép thử bắt buộc.
21. Kiểm độ chính xác: 150 tin phần CV (50 mỗi lớp), đọc mù; ngưỡng: độ đúng của MT và của KIET mỗi lớp ≥ 90%; độ rộng lệch ≤ 0,5 m ở ≥ 80%; độ sâu lệch ≤ max(5 m; 20%) ở ≥ 80%. Tối đa hai vòng sửa, mỗi vòng mẫu mới.
22. Hedonic với hiệu ứng cố định `unit_cv`, sai số chuẩn theo cụm `nhom_don_vi`. M1 (hẻm so với mặt tiền; Đất và Nhà riêng); M2 (6 nhóm độ rộng, mốc 2,5; 3,5; 5 m); M3 (độ sâu, mốc 30; 70 m; chỉ khi ≥ 300 tin); M4 (theo quận; chỉ quận có ≥ 30 đơn vị nhận dạng và ≥ 300 tin hẻm). Bản chính không có `co_kinh_doanh`, `co_oto`.
23. Cổng G2: ≥ 200 đơn vị nhận dạng và ≥ 2.000 tin hẻm trong đó.
24. Luật cho H3: V1 (hệ số hẻm âm, khoảng tin cậy không chứa 0 ở cả Đất và Nhà); V2 (hẻm < 2,5 m khác hẻm ≥ 5 m); V3 (Wald theo quận p < 0,05); V4 (độ sâu); V5 (R1, R4, R6 cùng dấu, lệch không quá một nửa). 7 phép kiểm độ vững R1–R7, báo hết.
25. C2.4: một lượt v6 + ba cột vị trí vi mô, so theo cặp với v6, luật 7.2(a). Kỳ vọng ghi trước: ΔR² +0,001 đến +0,004; trên +0,02 coi là nghi rò rỉ.
26. Số đếm tham chiếu ngày 15/11 (cờ cũ `co_kiet`, `co_mat_tien`; phần CV; script đếm một lần, không lưu trong kho; C2.1 sẽ in lại số chính thức): chỉ mặt tiền 20.320; chỉ kiệt 4.889; cả hai 4.294; không nhắc 13.684. 337/3.060 đơn vị có ≥ 2 tin chỉ-kiệt và ≥ 2 tin chỉ-mặt-tiền, chứa 4.280 tin chỉ-kiệt và 7.766 tin chỉ-mặt-tiền. Độ rộng đường có ở 63,5% tin chỉ-kiệt (trung vị 4,0 m). Regex thô "cách mặt tiền X m" khớp 874 tin.

**E. Bổ sung danh sách chấm tập kiểm tra cuối (ghi trước khi chạy A/B; nối vào mục C của 14/11):**
27. Thêm bộ khoảng **T0** (hiệu chuẩn thông thường) ở mức 80% và 90%, bên cạnh U0 và biến thể được chọn. Cách dựng: phân vị lấy từ sai số OOF của v6 ở kịch bản ngẫu nhiên trên phần CV; giá đoán từ v6 học trên toàn bộ phần CV. Báo độ phủ của T0 và hiệu độ phủ T0 − U0.
28. Nếu C2.4 qua luật 7.2(a): chấm thêm **"v6 + vị trí vi mô"** cùng với v6; bậc cuối do người dùng quyết sau khi xem kết quả phần CV, trước khi mở tập kiểm tra cuối. Không qua thì không thêm gì.
29. Sau hai bổ sung này, danh sách đóng. A, DINOv3 và C3 không thêm mục nào.

**F. Số phép thử phải khai (cập nhật mục F của 14/11):**
30. A: 6 (không đổi; hai phép về DINOv3 chờ lượt DINOv3).
31. B: 6 = T0 so với U0 (mới) + 4 phép Winkler + 1 phép độ phủ. U3, U4 chờ đặc tả B2.
32. C: 6 = V1–V5 của hedonic + 1 phép C2.4. C1 có 3 luật đọc, không phải phép thử về mô hình. C3 (nếu chạy): thêm 1.
33. Tổng hiện tại: 18, cộng 1 nếu chạy C3.

**G. Dàn ý báo cáo tuần 6 và xác suất thành công (đoán của kiến trúc sư, ghi trước khi có số, để đối chiếu về sau):**
34. H1, ngân sách sai số: "77% sai số còn lại nằm giữa các tin trên cùng một đoạn đường; mọi dữ liệu không gian cấp đường chỉ còn tranh nhau 0,036 R²; nhiễu giá rao chiếm từ [L]% đến [U]% phần trong đường." Phần đầu đã có số. Xác suất hai cận đủ gần để nói được điều gì (N2 không xảy ra): 50%.
35. H2, khoảng dự đoán: "khoảng 90% hiệu chuẩn kiểu thông thường chỉ phủ [p]% ở đường chưa có dữ liệu giá; hiệu chuẩn theo nhóm đường phủ đúng [q]%, đổi lại khoảng rộng hơn [w]%." Xác suất L1 đạt: 65%. Xác suất L4 đạt (khung phụ "tự định giá"): 60%.
36. H3, vị trí vi mô: "trên cùng một đoạn đường, hẻm rộng [w] m rẻ hơn mặt tiền [x]% (đất) và [y]% (nhà)[; vào sâu [d] m rẻ thêm [z]%][; khác nhau theo quận]." Xác suất: V1 80%; V2 60%; V3 40%; V4 25%; bộ phân loại đạt ngưỡng trong hai vòng 75%.
37. Phần hỗ trợ: đường cong của A (xác suất không phẳng trên trục khoảng cách 50%); ảnh vệ tinh là kết quả âm có cơ chế; C2.4 (xác suất qua luật 7.2(a) 50%, với mức tăng nhỏ).

**H. Phản biện vòng 3 (15/11/2026): quyết định và sửa khai báo, ghi TRƯỚC KHI CHẠY B1 và C:**
38. **Đọc 150 tin để kiểm bộ phân loại vị trí:** một phiên độc lập đọc mù (không thấy kết quả regex); người dùng kiểm lại 30 tin. Người viết code không gán nhãn và không dùng mẫu này để chỉnh regex.
39. **Danh sách chấm tập kiểm tra cuối ĐÓNG** (quyết định của người dùng). Gồm: v1, v3, v6; 5 mô hình của A (điểm 17 mục 14/11); khoảng của T0, U0 và biến thể B được chọn (điểm 18 mục 14/11 và điểm 27 mục 15/11); "v6 + vị trí vi mô" nếu C2.4 qua luật 7.2(a) (điểm 28). Không thêm mục nào nữa.
40. **Mốc chia nhóm hẻm lấy từ bảng giá đất nhà nước, thay cho mốc tự đặt** (sửa điểm 22):
    - Độ rộng: dưới 1,7 m; 1,7 đến dưới 3 m; 3 đến dưới 4,5 m; từ 4,5 m (vị trí 5, 4, 3, 2).
    - Độ sâu: dưới 50 m; 50 đến dưới 100 m; 100 đến dưới 150 m; 150 đến dưới 200 m; từ 200 m (hệ số 1,00; 0,95; 0,90; 0,85; 0,80).
    - Luật gộp đặt trước: nhóm có dưới 100 tin hẻm trong đơn vị nhận dạng thì gộp với nhóm liền kề (phía rộng hơn, hoặc phía gần hơn). V2 và V4 đọc trên nhóm sau khi gộp.
41. **Nguồn của các mốc:** Quy định kèm Quyết định 09/2020/QĐ-UBND ngày 07/4/2020 của UBND thành phố Đà Nẵng, Điều 3 khoản 1 điểm a (vị trí theo độ rộng kiệt) và khoản 2 điểm a (hệ số theo khoảng cách). Đọc ngày 15/11/2026 trên bản sao ở `hethongphapluat.com`; **chưa đối chiếu Công báo**.
    - Còn áp dụng đến 31/12/2025 cho địa bàn Đà Nẵng cũ: Quyết định 59/2024/QĐ-UBND (hiệu lực từ 01/01/2025 "đến khi ban hành Bảng giá đất mới có hiệu lực thi hành", chỉ điều chỉnh giá); Quyết định 45/2025/QĐ-UBND (điều chỉnh giá từ 07/7/2025); Công văn 973/UBND-KT ngày 11/8/2025 (theo bài báo cùng ngày). Quyết định 12/2022/QĐ-UBND chỉ sửa khoản 3 và khoản 5 của Điều 3.
    - Từ 01/01/2026: Nghị quyết 32/2025/NQ-HĐND ngày 11/12/2025. **Không đọc được toàn văn**; cách phân vị trí của ba tháng 01–03/2026 chưa kiểm. Chưa đọc Quyết định 07/2021 và 30/2022 (theo tên văn bản là sửa giá).
42. **Câu so sánh "thị trường [x]% so với hệ số nhà nước [y]%":**
    - Theo độ sâu: giữ, có điều kiện (chỉ khi M3 chạy và V4 đạt); hệ số nhà nước là năm số ở điểm 40.
    - Theo độ rộng: **bỏ**. Văn bản không có hệ số chung của vị trí 2–5 so với vị trí 1; giá từng vị trí ghi theo từng tuyến đường trong phụ lục, và không lấy được phụ lục từ nguồn mở không cần đăng nhập trong hạn 1 giờ. Làm lại được nếu người dùng có file phụ lục chính thức.
43. **Tính đại diện của đơn vị nhận dạng** (thêm vào C2.3): bảng so sánh ba nhóm đơn vị (nhận dạng; có tin hẻm nhưng không nhận dạng; mọi đơn vị) theo quận, trung vị giá/m², độ dài, số tin, tỉ lệ đất; độ phủ; hai ước lượng tính lại trọng số về tổng thể "mọi tin hẻm của phần CV" (theo quận; theo ba nhóm mức giá của đơn vị); tầng không đủ điều kiện ước thì ghi "ngoài phạm vi kết luận".
44. **Luật V6 (mới):** hai ước lượng tính lại trọng số cùng dấu với hệ số hẻm của M1 gộp và lệch không quá một nửa độ lớn. Không đạt thì kết luận chỉ phát biểu cho các đơn vị nhận dạng, không nói "ở Đà Nẵng".
45. **Số phép thử phải khai:** C tăng lên 7 (V1–V6 và C2.4). Tổng 19, cộng 1 nếu chạy C3.
46. **Điểm dừng bắt buộc khi giao code:** B1 dừng sau bước 0 và phép kiểm tái lập, và sau khi xong; C đợt 1 dừng sau bộ phân loại cùng mẫu đọc tay, và sau sàn nhiễu. Prompt giao việc: `docs/w2/specs/prompt_B1.md`, `docs/w2/specs/prompt_C_dot1.md`.

## 15/11/2026 (chiều tối): C đợt 1, quyết định của người dùng sau điểm dừng 1; ghi TRƯỚC KHI ĐỌC TAY và TRƯỚC KHI CHẠY C1
Căn cứ: báo cáo điểm dừng 1 của C đợt 1 (commit `bd997cf` bộ phân loại, `57c0324` kết quả và mẫu 150 tin). Người quyết: người dùng, 15/11/2026.

**I. Bộ phân loại vị trí và mẫu đọc tay:**
47. **Giữ 5 ngoại lệ tên riêng của bộ phân loại (công tắc `NGOAI_LE_TEN` bật).** Gồm: luật 2 không nhận "K/H + số" đứng ngay sau "đường/phố" khi không có "/số" (đường K20); luật 4 không nhận "Võ Văn Kiệt", "Phạm Kiệt" (tên đường), "cửa ngõ", "ngõ vào", "ngõ trước". Tác động trên phần CV (43.187 tin): 1.726 tin đổi lớp (4,0%): KIET → MT 1.498, KIET → KHONG_RO 228; số tin KIET 8.201 (tắt) → 6.475 (bật). Các ngoại lệ do người viết code thêm sau khi đọc tin ở vùng phát triển; **độ đúng của bản đã bật chưa có số đo** (chờ đọc tay).
48. **Mục "khác đặc tả" của C2.1 và C2.2 bước 1–2** (người dùng duyệt giữ nguyên):
    - (a) 5 ngoại lệ ở điểm 47.
    - (b) Luật 4: danh sách lối phụ (sau, hông, bên hông, thoát hiểm, hậu) áp cho cả bốn từ kiệt/hẻm/ngõ/ngách; đặc tả liệt kê chủ yếu cho "kiệt", riêng "hẻm hậu" cho hẻm.
    - (c) Luật 5: "cách mặt tiền" cũng không tính là `MT` (phép thử 17 đòi điều này; đặc tả không liệt kê "cách" trong danh sách trừ).
    - (d) Mẫu 150 tin rút ngoài "vùng phát triển regex" (`scope_row` chia hết cho 5; 8.652 tin phần CV) và ngoài 491 tin có trong các file đọc tay cũ của `results/w2/audit/`; tổng loại 9.023/43.187. Khung rút nhỏ hơn đặc tả nhưng mẫu vẫn độc lập với regex.
    - (e) Lớp và độ sâu lấy từ cùng một đoạn văn đã quyết định (tiêu đề trước, rồi mô tả). Có 391/6.070 tin KIET không do luật 1 mà mô tả có "cách mặt tiền/đường chính X m" hợp lệ; độ sâu của chúng để trống.
    - (f) Script rút mẫu là `src/w2/g2_c_vi_tri_mau.py`.
    - Mẫu 150 tin được rút với bộ phân loại ở commit `bd997cf`. Sau đó chỉ thêm hàm `mt_kem_so` và hai cột `mt_kem_so`, `vi_tri_r8` vào `data/interim/vi_tri_vi_mo_p1.parquet`; kiểm: mọi cột cũ giống hệt, nhật ký thống kê không đổi.
    - **Bộ phân loại đóng băng từ commit chứa mục này cho đến khi có nhãn.** Sửa regex sau thời điểm này làm mẫu 150 tin mất tính độc lập; theo C2.2 bước 5, rút mẫu mới (seed 43).
49. **(a) Độ đúng lớp MT báo riêng cho hai nhóm.**
    - *Nhóm A ("mặt tiền + số")* = tin có `vi_tri == "MT"` và `mt_kem_so == True`. `mt_kem_so` (hàm thuần trong `src/w2/g2_c_vi_tri.py`, có phép thử): văn bản (tiêu đề + " . " + mô tả, NFC, chữ thường) có "mặt tiền / mặt phố / MT" viết liền một con số (có thể kèm "rộng", "ngang", ":"), **và** không có chỗ nào "mặt tiền / mặt phố / MT" đứng liền trước "đường / phố / duong / pho". Cờ xét trên cả hai đoạn văn, độc lập với đoạn đã quyết định lớp.
    - *Nhóm B* = các tin `MT` còn lại.
    - Ngưỡng ≥ 90% (45/50) của C2.2 giữ nguyên, áp cho cả lớp MT. Độ đúng của riêng nhóm A và nhóm B **chỉ báo cáo**, kèm khoảng tin cậy Wilson 95%; không là ngưỡng mới.
    - Cỡ nhóm, phần CV: MT 22.871 = nhóm A 4.474 (19,6%; Nhà 1.900/9.470, Đất 2.574/13.401) + nhóm B 18.397. **Trong mẫu 150 tin: 50 tin MT = nhóm A 5 + nhóm B 45.** Với 5 tin, độ đúng của nhóm A chỉ là mô tả, khoảng tin cậy sẽ rất rộng; muốn kết luận riêng cho nhóm A phải rút thêm mẫu. Chưa rút.
50. **(b) Phép kiểm độ vững R8 cho hồi quy C (C2.3), đặt thêm vào bảng R1–R7:**
    - Chạy lại M1 (Đất và Nhà) và M2 với `vi_tri_r8` (cột đã có trong `data/interim/vi_tri_vi_mo_p1.parquet`): tin nhóm A xếp vào `KHONG_RO`, gốc so sánh vẫn là `MT`. Đơn vị nhận dạng tính lại theo lớp mới (phần CV: 395 đơn vị theo bản chính, 375 theo R8; số đếm toàn phần CV, chưa tách mẫu con).
    - Báo hệ số `KIET` và `KHONG_RO` bên cạnh bản chính, "báo hết, kể cả khi bất lợi".
    - R8 **không là điều kiện của V1–V6.** V5 hiện chỉ gồm R1, R4, R6; muốn đưa R8 vào V5 thì sửa V5 trước khi chạy C2.3. Việc R8 có tính vào số phép thử phải khai hay không: kiến trúc sư quyết.
51. **Hoãn phiên đọc mù (người dùng, 15/11/2026).** Mẫu 150 tin đã ghi (`results/w2/audit/g2_vi_tri_doc.txt`, `g2_vi_tri_nhan.csv`, `g2_vi_tri_khoa.csv`), **chưa có nhãn nào**. Thứ tự làm: C1 chạy trước (đúng thứ tự "trong lúc chờ nhãn" của đặc tả C); C2.2 bước 4–6, C2.3, C2.4 chờ nhãn.

**II. C1 (sàn nhiễu) dùng lớp vị trí chưa kiểm:**
52. **Kiểm trước khi chạy: C1 có dùng `vi_tri` chưa kiểm.** Chỗ dùng: phép đo U, điều kiện "cùng `vi_tri`" của **mức 2 và mức 3**. Hệ quả: U_y và U_r ở mức 2 và 3; W tính riêng trên các tin có mặt trong cặp mức 3; N2 và N3 (đều dùng U_r mức 3) phụ thuộc vào lớp chưa kiểm. **Không dùng `vi_tri`:** W, L (ba bản và nhóm đổi giá), khử xu hướng, U mức 1, N1. Đặc tả C1 giữ nguyên; báo cáo gắn nhãn "dùng lớp vị trí chưa kiểm" cho các số trên. Thêm (mô tả, không đổi kết quả nào): bảng thành phần cặp mức 2 và 3 theo lớp (MT–MT, KIET–KIET, KHONG_RO–KHONG_RO) và số cặp có ít nhất một tin thuộc nhóm A.
53. **Các chỗ đặc tả C1 chưa nói rõ; chọn trước khi chạy:**
    - "Cách nhau không quá 1 tháng" = chênh ngày đăng của hai tin được giữ ≤ 30 ngày (ngày đăng của chính tin gốc được giữ); tin thiếu ngày không ghép.
    - Tầng ghép = (`unit_cv`, `loai`) ở mức 1; thêm `vi_tri` và số tầng (chỉ nhà) ở mức 2; thêm `co_lo_goc` ở mức 3. Tin thiếu giá trị mà mức đó đòi (số tầng của nhà ở mức 2–3; mặt tiền và độ rộng đường ở mức 3) bị loại trước khi duyệt. Các điều kiện còn lại (khác `nhom_tai_san`, |hiệu ln diện tích| ≤ 0,05, ≤ 30 ngày, mặt tiền và độ rộng đường lệch ≤ 0,5 m) kiểm trên hai tin liền nhau khi duyệt. "Nhà" = mọi loại hình không phải Đất (`la_dat == 0`).
    - "Bản bỏ cặp lệch quá 5 lần": bỏ cặp có |hiệu y*| > ln 5; cùng tập cặp bị bỏ áp cho U_r.
    - Nhóm "tài sản đổi giá" (báo riêng, không phải cận): |ln(giá tin cuối / giá tin đầu)| > 0,005 theo cột giá (như phép 4 của `src/w2/g2_do_re.py`); Δ vẫn tính trên giá/m².
    - L: tin đầu và tin cuối xếp theo (ngày đăng, `raw_row`); giá/m² = `price`/`area` của tin gốc.
    - W: r = y − OOF v6 s42; đơn vị = `unit_cv`; J = số `unit_cv` có mặt trong tập tính.
    - Thêm so với đặc tả (để đọc N1–N3, không đổi luật): khoảng tin cậy bootstrap 1.000 lần theo `nhom_don_vi`, seed 42, cho L, W và L/W.
    - Khử xu hướng: τ chung cho y* và Δ; τ riêng nhà/đất chỉ báo bảng và độ nhạy của L, U_y. Sai số chuẩn: `statsmodels` OLS trên dữ liệu đã trừ trung bình theo `unit_cv`, vững theo cụm `nhom_don_vi`.

## 15/11/2026 (tối): đọc kết quả B1 và C đợt 1; quyết định và khai báo trước cho B2, mẫu nhóm A, các phép kiểm thêm của C
Căn cứ: nhật ký `results/w2/log_g2_b1_*.txt`, `log_g2_c_vi_tri.txt`, `log_g2_c_san_nhieu.txt` (commit `9c6d5e6`, `57c0324`, `ac39f27`). Kiến trúc sư đọc nhật ký và bảng số trong kho; văn bản báo cáo của người viết code (danh sách "bất thường" có đánh số) không nằm trong kho.

**J. B1: đọc theo luật đặt trước và quyết định:**
54. **Kết quả theo luật:** L1 đạt (T0 mức 90% phủ 83,7% [82,3; 85,0]); L2 đạt (U0 90,7% và 81,0%); L3 đạt cho U1 − U0 (−0,0993 [−0,1201; −0,0816]) và U2 − U1 (−0,0396 [−0,0606; −0,0200]); **L4 không đạt** (MdAPE của 50% tin dễ nhất 10,18% [9,74; 10,64], ngưỡng 10,0%); L5: biến thể được chọn U2. Ước ghi trước cho T0 (khoảng 83%) khớp.
55. **L4: ngưỡng không dời.** "Tự định giá" là kết luận phụ của H2, báo đúng con số 10,18% và 8,59% (25% tin dễ nhất).
56. **Z2 lệch thang giữa tin học và tin kiểm tra: không sửa, không chạy lại U2.**
    - Nguyên nhân thuộc đặc tả: tập tham chiếu của tin học nhỏ hơn của tin kiểm tra; ba cột đếm được quy đổi, cột "khoảng cách tới dữ liệu giá gần nhất" thì không (fold 0: trung vị 121,75 m ở tin học, 89,22 m ở tin kiểm tra). Một phần chênh lệch còn do thành phần fold (độ dài đơn vị, không phụ thuộc tập tham chiếu, cũng lệch: 842,61 so với 688,49 m).
    - Không làm sai hiệu Winkler hay độ phủ: cả hai đo trên tin kiểm tra, ngoài mẫu, với chính quy trình đã dựng; đầu vào không chứa giá của tin, nên lệch thang không thể tạo lợi thế giả, chỉ có thể làm U2 kém đi. Độ phủ của U2 vẫn đúng cam kết (90,5% và 80,7%).
    - Chạy lại U2 sau khi đã thấy kết quả sẽ là một phép thử mới theo PROTOCOL 2.4. Không làm. Ghi vào giới hạn. U3, U4 dùng đúng Z2 này.
57. **Phủ thiếu theo nhóm: chỉ báo cáo, không thêm hiệu chuẩn riêng theo nhóm.** Với độ rộng cố định (U0, mức 90%): Shophouse 76,6%; Hòa Vang 78,7%; tin chỉ biết phường 84,2%. Với U2: Shophouse 88,4%; Hòa Vang 87,1%; tin chỉ biết phường 90,4%; nhóm lệch nhiều nhất là Cẩm Lệ +3,1 điểm. Độ khó đã kéo các nhóm về gần cam kết; hiệu chuẩn riêng trên 830 tin Shophouse (51 đơn vị) sẽ nhiễu hơn lợi ích.
58. **Cách ghi các quan sát khác thấy trong nhật ký B1:**
    - Sai số trong theo nhóm đường rộng hơn sai số ngoài (0,2953 so với 0,2883): khoảng hơi thận trọng, đúng như dự kiến; ghi ở giới hạn.
    - Hai phân vị không đối xứng (mức 90%: khoảng −0,41 và +0,46): lý do của việc hiệu chuẩn riêng từng phía; ghi ở phương pháp.
    - Độ rộng trung vị của T0, U0 có khoảng tin cậy suy biến (phân vị giữ cố định trong bootstrap): báo độ rộng không kèm khoảng tin cậy.
    - 32 và 55 tin kiểm tra chạm chặn dưới của độ khó: không đáng kể, ghi một dòng.
    - Số xem nhanh và số chính thức của T0 lệch 0,2 và 0,1 điểm: ghi một dòng.

**K. B2, khai báo trước** (chi tiết: `docs/w2/specs/B2_do_kho.md`):
59. U3 = U2 + 53 cột OSM; U4 = U3 + 55 cột ảnh. Bước 0: tái lập U2 khớp file B1 tới 1e-9.
60. K1: "có ích" như L3. **K2: nội dung không gian "báo trước chỗ mô hình sai" chỉ khi K1 đạt cho U3 và điểm Winkler 90% của U3 thấp hơn U2 ít nhất 3%** (U2 = 1,1786; giảm ≥ 0,0354). K3: chuỗi chọn kéo dài tới U4. K4: giảm trên 15% coi là nghi rò rỉ. Đoán ghi trước: U3 dưới 3%, U4 xấp xỉ 0; xác suất K2 đạt 25–30%.
61. Hai điểm độ khó: UT (5 cột về tin rao) và UA (4 cột về tài sản cộng 7 cột Z2); hợp lại đúng bằng U2. P1: G_T/G_2 ≥ 2/3 và G_A/G_2 < 1/3; P2: ngược lại; P3: còn lại.
62. Tập sạch: tin có tài sản được rao lại sau ≥ 14 ngày với giá không đổi và bốn cờ chất lượng bằng 0. S1: tương quan hạng giữa điểm tài sản và sai số trên tập sạch có cận dưới trên 0 và từ một nửa giá trị toàn phần CV. Tập sạch dưới 2.000 tin thì không áp S1.
63. Đọc tay 60 tin: 30 tin thuộc 10% khó nhất theo `s_U2`, 30 tin ở phân vị 45–55%; đọc mù bởi phiên độc lập, người dùng kiểm 15 tin. D1: từ 15/30 tin khó nhất là "tin đáng ngờ".
64. Bảng ba hạng tin cậy: mốc 50% và 85% theo độ khó của biến thể được chọn.
65. **Số phép thử phải khai:** B tăng từ 6 lên 9 (thêm P, S, D). Tổng: A 6, B 9, C 7 = 22, cộng 1 nếu chạy C3.

**L. C đợt 1: đọc và quyết định:**
66. **Rút thêm 45 tin nhóm A ("mặt tiền + số")**, seed 44, để nhóm A có 50 tin trong mẫu đọc tay (tổng 195 tin). Bộ phân loại vẫn đóng băng. Prompt: `docs/w2/specs/prompt_C_mau_nhom_A.md`.
67. **Luật cho nhóm A, đặt trước khi đọc** (p_A = độ đúng của lớp MT trên 50 tin nhóm A):
    - p_A ≥ 90% (≥ 45/50): bản chính giữ nguyên (nhóm A là MT).
    - p_A < 80% (≤ 39/50): bản R8 (nhóm A xếp vào KHONG_RO) thành bản chính của C2.3; bản cũ thành phép kiểm độ vững; V1–V6 đọc trên bản chính mới.
    - 80% ≤ p_A < 90%: bản chính giữ nguyên.
    - Ngưỡng ≥ 45/50 của lớp MT vẫn tính trên 50 tin MT của mẫu gốc. Báo thêm ước lượng có trọng số 0,196 × p_A + 0,804 × p_B (p_B từ 45 tin nhóm B).
68. **R8 đưa vào V5** (cùng R1, R4, R6), trong mọi trường hợp. R8 là phép kiểm độ vững, không tính là phép thử riêng.
69. **Sàn nhiễu, đọc theo luật:** N1 không thỏa (L/W = 0,068); N2 không thỏa ((U_r mức 3 − L)/W = 0,199); **N3 áp dụng**: khoảng [L; U_r mức 3] = [0,0044; 0,0172].
70. **Câu "ít nhất 73% sai số trong đơn vị không phải nhiễu giá rao" KHÔNG dùng.** Ba lý do:
    - Mẫu số sai. W = 0,0644 tính trên mọi tin, còn U tính trên 5.382 tin có cặp sinh đôi, nơi W chỉ là 0,0277 [0,0208; 0,0367]. Trên cùng các tin đó, U_r mức 3 bằng 62% của W, tức phần không phải nhiễu ít nhất khoảng 38%, không phải 73%. Lỗi nằm ở cách viết luật N3 của đặc tả (kiến trúc sư), không phải ở code.
    - U_r mức 3 do 9 cặp quyết định: 0,0172 khi đủ 2.691 cặp, 0,0053 khi bỏ 9 cặp lệch quá 5 lần. Khoảng tin cậy [0,0090; 0,0288].
    - Cặp sinh đôi chỉ có ở 922 đơn vị, chủ yếu khu phân lô đều; không đại diện cho mọi đường.
71. **L chính chủ yếu là hiệu xu hướng, không phải nhiễu:** 7.246/8.021 tài sản không đổi giá; riêng chúng đã cho L = 0,0033 sau khi khử xu hướng. Bản không khử xu hướng là 0,0016. Cận dưới vì vậy gần như không mang thông tin, đúng như lý do đã ghi trước (cùng người rao chép lại giá cũ).
72. **Câu được phép viết về sàn nhiễu:** "Dữ liệu giá rao không kẹp được sàn nhiễu đủ chặt. Ở các đường có lô tương tự nhau, nhiễu giá rao nhiều nhất bằng khoảng 62% sai số trong đường của mô hình; con số chính xác cần giá giao dịch." Vế thứ ba của H1 ("nhiễu chiếm từ [L]% đến [U]%") hạ xuống thành câu này.
73. **Chạy lại sau khi có nhãn:** chỉ khi bộ phân loại bị sửa (C2.2 không đạt). Khi đó chạy lại toàn bộ `src/w2/g2_c_san_nhieu.py`; các số đổi là U mức 2, mức 3, W riêng cho cặp mức 3, N2, N3. W, L, τ và U mức 1 không dùng lớp vị trí. Nếu bộ phân loại đạt mà không sửa thì các số giữ nguyên, chỉ gỡ nhãn "chưa kiểm".
74. **Phép tính thêm cho sàn nhiễu (mô tả, khai báo trước, làm ở C đợt 2; không đổi N1–N3):** (i) tỉ số U_r/W trên cùng tập tin, cho từng mức ghép, kèm khoảng tin cậy bootstrap theo cặp; (ii) cùng tỉ số sau khi bỏ các tin thuộc cặp lệch quá 5 lần; (iii) bản vững: ½ × (1,4826 × độ lệch tuyệt đối trung vị của hiệu sai số)².

**M. Xu hướng giá theo tháng:**
75. Hệ số tháng 03/2026 so với 06/2025 sau khi khử hiệu ứng đơn vị: 0,3113 trên thang ln, tức **+36,5%** (không phải 31%); nhà 0,2771 (+31,9%), đất 0,3250 (+38,4%).
76. **Đưa vào báo cáo như một quan sát hỗ trợ, sau khi kiểm**, không làm kết luận chủ lực. Các phép kiểm khai báo trước (làm ở C đợt 2):
    - T1: ước lại theo ngày và giá của **tin đầu tiên** của mỗi tài sản. Bước khử trùng lặp giữ tin mới nhất, nên giá cũ bị gán vào tháng cuối.
    - T2: thêm biến kiểm soát (lớp vị trí vi mô, số tầng, mặt tiền, cờ đặc trưng).
    - T3: chỉ các đơn vị có tin ở ít nhất 8/10 tháng.
    - T4: theo quận.
    - T5: bảng thành phần tin theo tháng (loại hình, lớp vị trí, diện tích trung vị).
    - Câu được viết sẽ dùng giá trị **nhỏ nhất** trong T1–T3: "giá rao trên cùng đoạn đường tăng ít nhất [x]% trong 9 tháng".
77. Điều đã thấy và phải ghi kèm: trong các tài sản được rao lại sau ≥ 14 ngày, 7.246/8.021 giữ nguyên giá; mức tăng chủ yếu đến từ tin mới vào thị trường với giá cao hơn, không phải từ người rao cũ nâng giá.

**N. Khác:**
78. Ổ C còn 23 GB: DINOv3 không còn vướng dung lượng. Vẫn hoãn đến khi B2 xong; người dùng tự chấp nhận điều khoản của kho mô hình.
79. Prompt mới: `docs/w2/specs/prompt_B2.md`, `docs/w2/specs/prompt_C_mau_nhom_A.md`, `docs/w2/specs/prompt_doc_mu_vi_tri.md`.

## 16/11/2026: đóng băng thế hệ 2
80. **Đóng băng mọi việc làm từ sau báo cáo tuần 2** (quyết định của người dùng, 16/11/2026). Tag git `dong_bang_gen2_20261116`. Tài liệu bàn giao: `docs/w2/gen2/README_gen2.md`, `BAN_DO_FILE.md`, `KHOI_DONG_LAI.md`.
81. **B2 phần 1 đã chạy** (commit `96b2ae7`; `results/w2/log_g2_b2_khoang.txt`): bước 0 khớp (lệch 0); K1 đạt cho U3 so với U2 (hiệu điểm Winkler 90% −0,0262 [−0,0457; −0,0128], giảm 2,22%); **K2 không đạt** (dưới 3%); K1 không đạt cho U4 so với U3 (−0,0007 [−0,0051; +0,0033]); K3: biến thể được chọn U3; K4 không xảy ra. B2 dừng ở điểm dừng 1; phần 2–5 chưa chạy.
82. **File nhãn `results/w2/audit/g2_vi_tri_nhan.csv` có đủ 195 nhãn** (MT 100, KIET 41, KHONG_RO 54) tại thời điểm đóng băng và được commit nguyên trạng. **Chưa chấm.** Kiến trúc sư không có báo cáo của phiên gán nhãn và chưa biết người dùng đã kiểm 30 tin chưa; phải xác nhận trước khi chấm.
83. Đề xuất chờ người dùng chốt (chưa phải quyết định): ưu tiên đường tới H3 (xác nhận nhãn → chấm → hồi quy); hoãn B2 phần 2–5, A, DINOv3, kiểm xu hướng tháng.

## 17/11/2026: quyết định đầu tuần 3
Căn cứ: sổ việc `docs/w3/SO_VIEC_TUAN3.md`; kết quả T0 (`results/w3/t0_kiem_moc.csv`, commit `cbf4a26`); danh sách 13 điểm mâu thuẫn/chưa rõ do kiến trúc sư nêu sau T0. Người quyết: người dùng, 17/11/2026. Ghi và commit **trước mọi khai báo T1–T9**. Phần đóng băng (mục 14/11–16/11) giữ nguyên, trừ chỗ ghi rõ dưới đây.

84. **T0 được chấp nhận.** v6 s42 tái lập đúng (R² 0,8409741560, OOF lệch 0); md5 hai file tầng 1 khớp.
85. **(1) Nơi ghi OOF tuần 3:** qua `p1_model_lib.Data.save_run` như cũ, vào `results/w2/oof_p1/`, kèm một dòng `results/w2/registry.csv`. Tên bậc có tiền tố `w3_`. Không sửa thư viện W2.
86. **(2) T0 không ghi `registry.csv`.** Thêm vào `results/w3/log_t0_kiem_moc.txt` một dòng giải thích dòng 1 (thư mục `results/w3/` do chính script tạo trước khi kiểm git status). Không chạy lại T0.
87. **(3) Đếm số phép thử (PROTOCOL 2.4):**
    - Báo cáo cuối ghi riêng từng phần (tuần 2; thế hệ 2 đã chạy; tuần 3) và tổng.
    - Chỉ đếm phép đã chạy. Phép so theo cặp và phép mô tả đều tính, ghi rõ loại.
    - T0 và phần chấm tay của T4 là phép đo, không tính.
    - Không cập nhật con số 22 của thế hệ 2 (điểm 65); con số đó là số phép đã khai, không phải số đã chạy.
88. **(4) T2 = "đúng một lượt DINOv3"** theo cấu hình điểm 27. **Bỏ điều kiện "hoãn đến khi B xong"** (sửa điểm 4 và 78). Hai phép đọc DINOv3 của hướng A (điểm 33) đóng băng cùng A; lượt T2 không phải lượt của A.
89. **(5) "v6" trong danh sách chấm tập kiểm tra cuối** (điểm 16, 39) = **bậc cuối tại thời điểm mở**. Bậc cuối chỉ đổi khi một thử nghiệm tuần 3 qua luật 7.2 khi so theo cặp với v6 **và** người dùng quyết đổi. Số mục chấm không tăng.
90. **(6) T1 là phép mô tả** (PROTOCOL 2.2 câu cuối, 2.4 dòng cuối). Mốc: v4 với tham số bậc thang (400 cây, 31 lá), như lúc đo v5. Muốn đưa một nhóm cột ảnh vào mô hình cuối thì làm một phép so riêng với v6, đọc theo luật 7.2 (a) và (c).
91. **(7) Ý "ảnh trùng thông tin với tọa độ" của T1** dùng đúng định nghĩa và biên ±0,005 R² của điểm 8 (S4 − S1, bảng bốn ô của `docs/w2/design_gen2.md` mục 3.1), **chỉ ở p = 100%**, kịch bản chính, s42.
92. **(8) Mô tả 23 cột chỉ số trong sổ sửa theo code.** Hậu tố `_150m`, `_500m`, `_1500m` là **nửa cạnh** ô vuông (ô cạnh 300 m, 1 km, 3 km); kiến trúc sư đã kiểm: `src/w2/step_s2_features.py` dòng 39 ("ô vuông cạnh 2r") và dòng 51 (r ∈ {150, 500, 1500}).
93. **(9) Cỡ cửa sổ ảnh** (góp ý mentor ghi ở báo cáo tuần 2 mục 6, hiện 2,24 km): **chưa quyết**; không thuộc T6 (T6 chỉ làm bán kính OSM).
94. **(10) T4 dùng file `_p1`** (`data/interim/listing_location_p1.parquet`, `data/interim/units_match_p1.csv`, `data/interim/ward_mismatch_p1.csv`) và đếm theo đủ các nhánh thật của quy tắc định vị trong `src/w2/p1_location.py` (`exact`, `giap_ranh`, `ref`, `lech_xa`, `khong_khop`, `so_trung_ten`).
95. **(11) T7 rút mẫu mới 50 tin:** ngoài vùng phát triển regex, ngoài mẫu 150 tin, ngoài tập kiểm tra cuối. Không dùng 50 tin đầu của mẫu 150 tin (mẫu đó đã dùng để sửa regex).
96. **(12) Cài `xgboost`: chưa quyết** (bản ghi của người dùng còn để trống lựa chọn). Chưa cài. Trước khi cài phải nêu nguồn và dung lượng và hỏi lại.
97. **(13) Duyệt dùng kết quả phép đo rẻ** (điểm 40: 22,6% [19,1; 26,1] sai số bình phương của v6 nằm giữa các đơn vị; trần khoảng 0,036 R²) **làm khung đọc cho T1, T2.** Gỡ trạng thái "chờ duyệt" của mục H (14/11) cho riêng điểm 40.

## 17/11/2026 (2): khai báo trước T4 và T1 (ghi TRƯỚC KHI CHẠY)
Căn cứ: đề xuất của kiến trúc sư ngày 17/11 và sửa đổi của người dùng; sổ `docs/w3/SO_VIEC_TUAN3.md` mục T1, T4. Người quyết: người dùng, 17/11/2026.

**Hai điểm treo của mục trước:**
98. **(9) Cỡ cửa sổ ảnh: không làm trong tuần 3**; xét lại ở T9 (thay điểm 93).
99. **(12) Cài `xgboost`: vẫn chưa quyết** (bản ghi của người dùng còn để trống lựa chọn). Chưa cài.

**T4. Ranh giới phường và định vị đơn vị** (giải thích + đếm mô tả + chấm tay; là phép đo, không tính vào số phép thử, điểm 87). Chỉ đọc file `_p1`; chỉ phần CV (43.187 tin); không đếm, không in gì của tập kiểm tra cuối. Không học mô hình.
100. **Phần 1, giải thích:** sơ đồ các bước của `src/w2/p1_location.py`, ghi rõ chỗ dùng đa giác phường (lọc OSM trong 47 phường; cắt đoạn theo phường nới 30 m, dài ≥ 30 m; phân nhánh theo khoảng cách 300 m; điểm lấy mẫu và tọa độ trên đoạn đã cắt; đặc trưng OSM mức phường) và chỗ không dùng (mức giá khu vực, fold, tâm phường của tin mức phường: theo tên phường trong tin). Hình `figures/fig_w3_t4_dinh_vi.png`, có số tin phần CV ở từng nhánh.
101. **Phần 2, bảng đếm** (`results/w3/t4_dem.csv`), phần CV:
    - Bảng 1: số đơn vị, số tin, % tin theo nhánh `exact`; `giap_ranh`; `ref` (tách `co_giap_ranh` 0/1); `lech_xa` (tách 300 m – 1 km và > 1 km theo `dist_m`); `khong_khop`; `so_trung_ten`.
    - Bảng 2, phụ thuộc chặt vào ranh giới: (a) đơn vị `giap_ranh`, `ref` hoặc `lech_xa` có `dist_m` trong [200; 400) m; (b) đơn vị `exact` có `chieu_dai_m` < 100 m; (c) số tin ghi phường Hòa Minh, Thanh Khê Tây, Thuận Phước, Thanh Bình (bốn phường `dieu_chinh_mot_phan` trong `data/reference/ward_crosswalk_2020_to_2025.csv`).
102. **Phần 3, chấm tay. Câu hỏi:** trong các đơn vị đã định vị ở mức đường × phường, bao nhiêu phần trăm tin thuộc đơn vị mà đoạn đường được gán đúng là con đường mang tên đó, trong phường đó. Không khẳng định tin nằm trên đoạn đó (tin không có số nhà). Người chấm: người dùng.
103. **Khung và mẫu:** đơn vị có `muc_vi_tri == "duong_phuong"` (nhánh `exact`, `giap_ranh`, `ref`) và có tin phần CV. Bốn tầng, tổng 80: A `exact` và `so_cum` = 1: 40; B `exact` và `so_cum` ≥ 2: 15; C `giap_ranh`: 15; D `ref`: 10. Tầng có ít hơn số cần thì lấy hết. Trong tầng rút ngẫu nhiên đơn giản, `numpy.random.default_rng(42)`, khung xếp theo `unit_id` trước khi rút. Không thêm tầng `lech_xa`.
104. **File chấm** `src/w3/t4_cham_tay.html`, một file, mở offline:
    - Nền bản đồ vẽ từ dữ liệu trên máy: đường có tên của OSM (`data/external/osm/osm_named_highways_danang.json`) và mặt nước (`data/external/osm/features/water.json`), **không hiện tên**, không tải ô bản đồ hay thư viện từ mạng.
    - Mỗi thẻ: tên đường và phường như trong tin; đoạn đường được gán tô đậm; viền phường ghi trong tin (hệ NQ 1251, bản dựng từ Kontur) và viền các phường lân cận; tiêu đề tối đa 3 tin phần CV của đơn vị; ba điểm đánh số 1–2–3 trên đoạn (đầu, giữa, cuối theo chiều dài), mỗi điểm một liên kết mở Google Maps tại đó (thu phóng 18), cộng một liên kết tìm "tên đường, Đà Nẵng".
    - Ẩn nhánh, tầng, số tin. Thứ tự thẻ xáo bằng seed 42. Phím 1–4; tự lưu trong trình duyệt; nút tải `t4_nhan.csv`, người dùng chép vào `data/labels/w3/`. Bảng tầng ở `data/labels/w3/t4_khoa.csv`.
105. **Tiêu chí** (Google Maps chỉ dùng để xác nhận tên đường; "trong hoặc sát phường" chấm trên viền phường vẽ trong thẻ, vì Google hiển thị địa giới sau 07/2025, khác hệ NQ 1251 của tin):
    - **Đúng:** theo Google Maps, đoạn tô (khoảng 80% chiều dài trở lên) là đường mang tên đó; **và** theo viền trong thẻ, đoạn tô nằm trong phường hoặc sát viền (phần ngoài viền không xa hơn khoảng 300 m).
    - **Một phần:** đoạn tô có đường mang tên đó nhưng lẫn từ khoảng 20% chiều dài trở lên của đường mang tên khác; hoặc từ khoảng 20% chiều dài nằm ngoài viền và xa hơn khoảng 300 m.
    - **Sai:** theo Google Maps, đoạn tô không phải đường mang tên đó (mang tên khác, hoặc đường mang tên đó nằm ở chỗ khác).
    - **Không chấm được:** Google Maps không hiện tên đường ở các điểm 1–3.
106. **Chỉ số:**
    - Chính: tỉ lệ tin đúng, chỉ tính "Đúng"; mỗi đơn vị trong mẫu mang trọng số = số tin phần CV × (số đơn vị của tầng trong khung / số đơn vị đã chấm được của tầng). Khoảng tin cậy 95%: bootstrap 1.000 lần, lấy mẫu lại đơn vị trong từng tầng, seed 42.
    - Phụ: như trên nhưng coi "Một phần" là đúng; tỉ lệ đơn vị "Đúng" theo từng tầng, khoảng tin cậy Wilson 95%.
    - "Không chấm được" loại khỏi mẫu số, báo số lượng; nếu quá 15% mẫu (> 12 đơn vị) thì ghi kết quả là "không đủ tin cậy".
107. **Cách đọc:** tỉ lệ sai (1 − chỉ số chính) ≥ 10%, hoặc cận trên khoảng tin cậy của tỉ lệ sai ≥ 15% → "đáng kể": ghi vào giới hạn và đề xuất hướng sửa để người dùng quyết; tuần 3 không sửa bước định vị. Thấp hơn → ghi "đoạn đường gán đúng ở khoảng x% [lo; hi] số tin đã định vị".
108. **Điểm dừng:** (1) sau khi dựng xong file chấm và bảng đếm (phần 1–2), dừng để người dùng chấm; (2) sau khi người dùng chấm xong mới tính chỉ số.

**T1. Tách đóng góp của ảnh** (phép mô tả, điểm 90; không dùng để đổi mô hình cuối). Kịch bản chính, lần chia s42, seed mô hình 42, chỉ phần CV, tham số bậc thang `PARAMS_V4` (400 cây, lr 0,04, 31 lá, min_child_samples 30, subsample 0,8, colsample 0,8). OOF qua `save_run`, bậc tiền tố `w3_t1_` (điểm 85). Khoảng tin cậy: `bootstrap_p1` theo nhóm đơn vị, 1.000 lần, seed 42. Script ở `W3/`; lớp con của `p1_model_lib.Data` chỉ đổi việc nạp thêm cột ảnh; không sửa file W2.
109. **Bước 0, tái lập:** chạy lại v4 (`V4`) và v5 (`V5`) với `PARAMS_V4`, so với `results/w2/oof_p1/v4__fold_don_vi_s42.parquet` và `v5__fold_don_vi_s42.parquet`; lệch tuyệt đối lớn nhất > 1e-9 thì dừng. Hai lượt này không ghi registry. **Điểm dừng 1.**
110. **Ba nhóm cột ảnh** (`src/lib/features.py`): PCA = `SAT_PCA` (32); phổ = 19 cột đầu của `SAT_IDX` (6 chỉ số × 3 cỡ ô cạnh 300 m, 1 km, 3 km, cộng `s2_ndvi_dolech_500m`); địa hình = 4 cột cuối của `SAT_IDX` (DEM). Ảnh đủ = `SAT_P1` (55).
111. **Sáu phép mô tả** (lượt mới: `w3_t1_v4_pca`, `w3_t1_v4_pho`, `w3_t1_v4_dh`, `w3_t1_v3_anh`, `w3_t1_v2_anh`; v2, v3, v4, v5 dùng OOF đã lưu của tuần 2):
    - M1 = (v4 + PCA) − v4; M2 = (v4 + phổ) − v4; M3 = (v4 + địa hình) − v4.
    - M4 = (v3 + ảnh đủ) − v3, đặt cạnh v5 − v4 của tuần 2; kèm hiệu M4 − (v5 − v4), cùng một bộ lấy mẫu lại.
    - M5 = S4 − S1 = (v2 + ảnh đủ) − v3.
    - M6 = (v2 + ảnh đủ) − v2, dùng lại lượt chạy của M5.
112. **Cách đọc:**
    - M1–M3, M6: khoảng tin cậy nằm trên 0 → "có đóng góp riêng"; chứa 0 → "không phân biệt được với 0"; nằm dưới 0 → "làm kém". Báo kèm ΔR² theo tỉ lệ của 0,036.
    - M4: **chỉ viết** "phần ảnh thêm được trên nền tọa độ đã nằm trong OSM" khi khoảng tin cậy của hiệu M4 − (v5 − v4) nằm trên 0. Các trường hợp khác chỉ báo số, không kết luận.
    - M5: bảng bốn ô của điểm 8 (biên ±0,005): trọn trong biên → "tương đương"; trọn dưới −0,005 → "ảnh kém tọa độ"; trọn trên +0,005 → "ảnh hơn tọa độ"; còn lại → "chưa xác định". Khoảng chứa 0 mà rộng hơn biên không đọc là tương đương.
    - Ghi chú khi đọc: trần 0,036 tính từ sai số của v6 (điểm 40); T1 chạy trên nền v4, nên trần chỉ là khung tham chiếu, không phải giới hạn chính xác của T1.
113. **Số phép thử T1: 6** (phép mô tả). Tuần 3 sau T1: 6.
114. **Đầu ra:** `results/w3/log_t1_anh.txt`, `results/w3/t1_anh.csv`, hình `figures/fig_w3_t1_anh.png` (ΔR² và khoảng tin cậy của M1–M6, vạch ±0,005, nhãn tiếng Việt). **Điểm dừng 2:** sau khi xong.
115. **Ước đoán ghi trước** (kiến trúc sư, để đối chiếu): M1–M3 mỗi phép trong ±0,003, khoảng tin cậy chứa 0; M4 khoảng +0,002, có thể chứa 0; M5 nhiều khả năng "chưa xác định"; M6 dương rõ (khoảng +0,03, theo số cũ "ảnh so với v2 tăng 0,035" ở PROTOCOL 2.1).

## 17/11/2026 (3): sửa điểm 103 (tầng của mẫu chấm tay T4), ghi TRƯỚC KHI RÚT MẪU
Căn cứ: T4 dừng ở bước rút mẫu (`results/w3/log_t4_dinh_vi.txt`, commit `4061997`); người dùng chọn "cách 1" (định nghĩa lại cột tầng) kèm điều kiện, 17/11/2026. Chưa rút mẫu, chưa dựng file chấm, chưa có nhãn nào.
116. **Vì sao sửa:** cột `so_cum` của `data/interim/units_match_p1.csv` chỉ được tính cho đường tên dạng số khớp exact (`src/w2/p1_location.py` dòng 150–153); mọi đơn vị khác mặc định 0. Tầng A/B của điểm 103 vì vậy không dùng được.
117. **Ngưỡng thật trong code W2** (`src/w2/p1_location.py`, hàm `far_clusters` dòng 146–149, hằng `NUM_GAP` dòng 115): mỗi mảnh được đệm 15 m, tức hai mảnh cách nhau ≤ 30 m nối thành một cụm; đơn vị bị chuyển về mức phường khi khoảng cách lớn nhất giữa hai cụm > 500 m. Khớp decision_log 08/11 (lần 2) điểm 3 ("gộp các đoạn cách nhau ≤ 30 m", "cách nhau > 500 m"). Chỉ áp cho đường tên dạng số.
118. **Định nghĩa mới cho tầng B ("nhiều cụm xa"):** `n_cum_xa` = số thành phần liên thông sau khi nối mọi mảnh hình học của đơn vị (`data/interim/units_geom_p1.gpkg`, UTM 49N) cách nhau ≤ 500 m (đệm 250 m mỗi bên). Đơn vị có `n_cum_xa` ≥ 2 có ít nhất một nhóm mảnh cách mọi mảnh còn lại hơn 500 m, tức có thể dính một đường trùng tên ở chỗ khác; các khoảng hở nhỏ ở ngã tư (dưới 500 m) không tính. Lý do chọn 500 m: đúng ngưỡng tách của W2. Không dùng mức nối ≤ 30 m: theo mức này có 162 đơn vị exact "nhiều cụm" (9.080 tin phần CV), phần lớn là khoảng hở nhỏ, không đúng mục đích của tầng B.
119. **Tầng mới và cỡ khung** (phần CV, đếm ngày 17/11 trước khi rút): A = exact, `n_cum_xa` = 1: 1.563 đơn vị / 34.728 tin; B = exact, `n_cum_xa` ≥ 2: 7 / 348; C = `giap_ranh`: 340 / 1.545; D = `ref`: 15 / 381. Tổng 1.925 đơn vị / 37.002 tin.
120. **Phân bổ 80 đơn vị:** B lấy hết 7; 8 suất còn lại của B chuyển sang A. **A 48, B 7, C 15, D 10.** Cách rút (`numpy.random.default_rng(42)`, khung xếp theo `unit_id`, lần lượt A, B, C, D), xáo thẻ, trọng số và mọi phần khác của điểm 103–108 giữ nguyên.
121. **Bảng 2 mục (c):** `data/reference/ward_crosswalk_2020_to_2025.csv` có đúng 4 dòng `dieu_chinh_mot_phan` = hai điều chỉnh một phần, mỗi điều chỉnh có một phường chuyển đi và một phường nhận (Hòa Minh → Thanh Khê Tây; Thuận Phước → Thanh Bình). Số tin ở mục (c) (4.421 tin phần CV) là **cận trên**: chỉ tin ở gần phần ranh giới được điều chỉnh mới có thể bị ảnh hưởng.

## 17/11/2026 (4): T4 chấp nhận; khai báo trước T6 và T3 (ghi TRƯỚC KHI CHẠY)
Căn cứ: kết quả T4 (`results/w3/t4_cham.csv`, commit `4d3688b`); đề xuất khai báo T3, T6 của kiến trúc sư ngày 17/11 và sửa đổi của người dùng. Người quyết: người dùng, 17/11/2026. **Thứ tự: T6 chạy trước, T3 sau, lần lượt.**

**T4:**
122. Người dùng chấp nhận kết quả T4. Câu chính viết đúng phạm vi: "đoạn đường gán đúng là con đường mang tên đó, trong phường đó, ở khoảng 99,0% [96,9; 100,0] số tin đã định vị (85,7% tin phần CV)". Giới hạn: một người chấm; không đo mức đồng ý giữa hai người chấm.

**T6. Đặc trưng OSM ở nhiều bán kính** (so theo cặp, luật 7.2(a); không áp (c)). Chỉ phần CV, kịch bản chính, lần chia s42.
123. **Bán kính hiện có** (`src/w2/p1_osm_features.py`): POI 9 nhóm 500 m, 1.000 m; tổng POI 500 m; chiều dài đường 250 m, 500 m; công trình (số, tỉ lệ phủ) 250 m, 500 m; sử dụng đất 4 loại 500 m. Khoảng cách, cấp đường, độ dài đơn vị, số điểm, đặc trưng phường không có bán kính.
124. **Bộ bán kính {250; 500; 1.000; 2.000} m**, chỉ thêm ô còn thiếu, **39 cột mới**: POI 9 nhóm ở 250 m và 2.000 m (18); tổng POI ở 250 m, 1.000 m, 2.000 m (3); chiều dài đường ở 1.000 m, 2.000 m (2); công trình (số, tỉ lệ phủ) ở 1.000 m, 2.000 m (4); sử dụng đất 4 loại ở 250 m, 1.000 m, 2.000 m (12). Định nghĩa nhóm, cách đếm, gộp điểm → đơn vị (trung bình), mức phường (trung bình có trọng số số tin, ô thiếu điền bằng trung bình của phường) và tin chỉ biết phường: **như `src/w2/p1_osm_features.py`**. Không tải dữ liệu mới: mọi lớp nằm trong khung đã tải; 1/6.357 điểm lấy mẫu cách mép khung dưới 2 km.
125. **Bước 0 (điểm dừng 1):** script `src/w3/t6_osm_ban_kinh.py` tính lại 33 cột hiện có ở bán kính cũ bằng code chép từ `src/w2/p1_osm_features.py` và kiểm khớp (sai lệch tuyệt đối ≤ 1e-9) với `data/interim/osm_features_unit_p1.parquet` (mức đơn vị) và `data/interim/listing_osm_features_p1.parquet` (mức tin). Lệch thì dừng. Đầu ra 39 cột mới mức tin: `data/interim/osm_ban_kinh_p1.parquet`.
126. **Phép so (phép thử, 1):** (v6 + 39 cột) − v6. Tham số v6_thu_24 (`src/lib/features.py` `V6_PARAMS`), **không tinh chỉnh lại**; v6 dùng OOF đã lưu (đã tái lập ở T0). Bậc `w3_t6_v6_39`. KTC bootstrap 1.000 lần theo nhóm đơn vị, seed 42. Đọc: KTC nằm trên 0 → "qua luật 7.2(a)", người dùng quyết có đưa vào bậc cuối (điểm 89); nằm dưới 0 → "kém v6"; chứa 0 → "không phân biệt được với 0".
127. **Không áp (c):** không có dữ liệu mới, không tốn tiền, máy dưới khoảng 5 phút; 7.2(c) dành cho LLM, ảnh, dữ liệu mới.
128. **Hai phép mô tả có điều kiện, CHỈ chạy khi điểm 126 qua luật 7.2(a):** (i) v6 + các cột mới ở 250 m (14 cột: POI 9 nhóm, tổng POI, sử dụng đất 4 loại) − v6; (ii) v6 + các cột mới ở 1.000 m và 2.000 m (25 cột) − v6. Bậc `w3_t6_v6_250`, `w3_t6_v6_1000_2000`. Không qua thì không chạy.
129. **Số phép thử T6:** 1 (so theo cặp), cộng tối đa 2 (mô tả) nếu điểm 128 được chạy.
130. **Giới hạn ghi trước:** bản v6 + 39 cột dùng nguyên tham số v6_thu_24, không tinh chỉnh lại; lớp công trình OSM thiếu nhiều (đã biết từ tuần 2).
131. **Điểm dừng:** (1) sau bước 0; (2) sau khi xong.

**T3. XGBoost so với LightGBM** (so theo cặp với v6, luật 7.2(a); không áp (c) vì là thay mô hình). Chỉ phần CV, kịch bản chính, lần chia s42. `xgboost` 3.4.1 (pip, 17/11).
132. **Vùng tìm kiếm** (2.592 tổ hợp, ánh xạ từ vùng của v6, điểm 7 mục 12/11): (learning_rate, n_estimators) ∈ {(0,04; 400), (0,02; 1.000), (0,01; 2.000)}; `max_leaves` ∈ {15, 31, 63, 127} với `grow_policy="lossguide"`, `max_depth=0`; `min_child_weight` ∈ {10, 30, 100, 300} (sai số bình phương: mỗi tin góp 1 vào tổng trọng số, nên tương đương `min_child_samples`); `subsample` ∈ {0,7; 0,8; 1,0} (mỗi cây); `colsample_bytree` ∈ {0,5; 0,8; 1,0}; `reg_lambda` ∈ {0, 1, 10}; cờ tòa căn hộ ∈ {có, không}. Cố định: `tree_method="hist"`, `max_bin=255`, `gamma=0`, `reg_alpha=0`, `max_cat_to_onehot=4`, `random_state=42`, `n_jobs=8`.
133. **40 cấu hình:** `numpy.random.default_rng(42).choice(2592, 40, replace=False)` trên tích Descartes theo đúng thứ tự của v6, nên ra đúng 40 chỉ số của `results/w2/p1_v6_cauhinh.csv`; mỗi cấu hình XGBoost có một cấu hình LightGBM "song sinh". Chọn cấu hình có R² s42 cao nhất. Mỗi cấu hình một dòng registry (`w3_t3_thu_XX`); cấu hình được chọn chạy lại, kiểm khớp OOF, lưu bậc `w3_t3`.
134. **Thông tin vào mô hình như v6:** cùng cột (79, hoặc 78 nếu không có cờ), cùng tin, cùng fold, mức giá khu vực tính trong fold bằng cùng hàm; ô trống để mô hình tự xử lý. `loai`, `huong`: **dùng đúng dạng mà v6 đưa vào LightGBM** (bước 0 xác nhận). Nếu v6 dùng kiểu category của pandas thì XGBoost nhận category (`enable_categorical=True`); nếu v6 dùng mã số nguyên thì XGBoost dùng y như vậy.
135. **Bước 0 (điểm dừng 1):** (a) in kiểu dữ liệu của `loai`, `huong` trong lượt v6 và báo cách đưa vào XGBoost **trước khi chạy 40 cấu hình**; (b) lớp con chạy mô hình bất kỳ; chạy lại v6 qua lớp con, OOF lệch ≤ 1e-9 so với `results/w2/oof_p1/v6__fold_don_vi_s42.parquet`; (c) chạy một cấu hình XGBoost (song sinh của `v6_thu_24`) để đo thời gian, không ghi registry.
136. **Phép so (phép thử, 1):** w3_t3 − v6, KTC bootstrap 1.000 lần theo nhóm đơn vị, seed 42. Đọc: KTC nằm trên 0 → "qua luật 7.2(a)", người dùng quyết đổi bậc cuối (điểm 89); nằm dưới 0 → "kém v6"; chứa 0 → "không phân biệt được với 0". Báo kèm MdAPE.
137. **Mô tả thêm (không phải phép thử):** trong 40 cặp song sinh, số cặp XGBoost có R² s42 cao hơn LightGBM, và trung vị của hiệu R² (XGBoost − LightGBM).
138. **Giới hạn ghi trước:** vùng tìm kiếm thiết kế cho LightGBM rồi dịch sang XGBoost; kết luận chỉ cho vùng này. Cấu hình chọn trên s42 nên R² của cả hai đều hơi lạc quan như nhau.
139. **Số phép thử T3:** 1. **Điểm dừng:** (1) sau bước 0; (2) sau khi xong.
140. **Đính chính điểm 125 (17/11, trước khi có số nào của bước 0):** số cột cũ có bán kính được tính lại để kiểm là **29**, không phải 33 (POI 9 nhóm × 2 = 18; tổng POI 500 m 1; chiều dài đường 2; công trình số và tỉ lệ phủ 4; sử dụng đất 4). `dt_cong_trinh_tv_500m` và hai cột độ lệch giữa các điểm (`n_poi_500m_dolech`, `ti_le_phu_cong_trinh_250m_dolech`) không nằm trong phép kiểm vì không thuộc bộ bán kính mở rộng. Lượt chạy đầu dừng ở phép assert đếm cột, trước khi tính bất kỳ đặc trưng nào. Ngưỡng và cách kiểm không đổi.

## 17/11/2026 (5): sau bước 0 của T6; quy tắc đổi bậc cuối (ghi TRƯỚC KHI CHẠY phép so của T6)
Người quyết: người dùng, 17/11/2026.
141. **Lỗi in thống kê có tập kiểm tra cuối** (bảng tóm tắt 39 cột OSM mới trong `results/w3/log_t6_osm.txt`, tính trên 51.511 tin gồm 8.324 tin của tập kiểm tra cuối; chỉ giá trị đặc trưng OSM, không có giá hay y): chấp nhận, không làm lại. Ghi vào giới hạn, cạnh tiền lệ PCA ảnh khớp trên mọi điểm lấy mẫu kể cả tập kiểm tra cuối (mục 12/11, giai đoạn 2 điểm 9 và giai đoạn 3 điểm 3).
142. **Từ nay mọi thống kê in ra chỉ tính trên phần CV.**
143. **Đổi bậc cuối chỉ quyết sau khi cả T3 và T6 xong** (bổ sung điểm 89).
144. **Nếu cả T3 và T6 cùng qua luật 7.2(a):** mô hình ghép (XGBoost + 39 cột OSM) phải có **một phép so theo cặp riêng với v6, khai báo trước**. Không ghép hai kết quả riêng lẻ để suy ra kết quả của mô hình ghép.

## 17/11/2026 (6): sau bước 0 của T3 (ghi TRƯỚC KHI CHẠY 40 cấu hình)
Người quyết: người dùng, 17/11/2026.
145. Người dùng chấp nhận kết quả T6: (v6 + 39 cột) − v6 = −0,0001 [−0,0021; +0,0018], không phân biệt được với 0.
146. **Lượt đo thời gian ở bước 0 của T3 đã in R² 0,8396** của cấu hình XGBoost tương ứng `v6_thu_24` (`results/w3/log_t3_xgboost.txt`). Con số này không dùng cho quyết định nào; cách chọn cấu hình giữ nguyên như điểm 133 (R² s42 cao nhất trong 40 cấu hình, mọi cấu hình chạy lại trong lượt chính thức).
147. `huong` có nhiều cách viết cho cùng một hướng (ví dụ "Tây - Bắc" và "Tây Bắc"). Không sửa trong tuần 3 (v6 và T3 dùng nguyên như nhau); ghi vào sổ, mục "để tuần 4".

## 17/11/2026 (7): bậc cuối sau T3, T6; khai báo trước T7 (ghi TRƯỚC KHI RÚT MẪU)
Người quyết: người dùng, 17/11/2026.

**Bậc cuối:**
148. T3 (XGBoost − v6 = −0,0014 [−0,0028; −0,0002], "kém v6") và T6 ((v6 + 39 cột OSM) − v6 = −0,0001 [−0,0021; +0,0018], "không phân biệt được với 0") đều không qua luật 7.2(a). **Người dùng xác nhận giữ v6 làm bậc cuối** (cấu hình `v6_thu_24`, `src/lib/features.py` `V6`, `V6_PARAMS`). Không phát sinh phép so mô hình ghép (điểm 144). "v6" trong danh sách chấm tập kiểm tra cuối vẫn là cấu hình này (điểm 89).

**T7. Nhãn tay 50 tin để đo độ chính xác của regex** (phép đo; **không tính vào số phép thử**). Người gán: người dùng, gán mù.
149. **Khung rút** (điểm 95): phần CV; ngoài vùng phát triển regex (`scope_row % 5 == 0`, như decision_log điểm 48d); ngoài 1.016 id của `results/w2/protected_ids.csv` (gồm mẫu 150 tin, 40 tin kiểm regex, mọi tin đã đọc tay trong `results/w2/audit/`); ngoài 195 tin đọc tay vị trí của thế hệ 2 (id lấy từ `results/w2/audit/g2_vi_tri_doc.txt`); ngoài các tin có tiêu đề đã hiện trong thẻ chấm T4 (3 tin phần CV đầu tiên theo `scope_row` của mỗi đơn vị trong `data/labels/w3/t4_khoa.csv`).
150. **Mẫu:** 25 tin nhóm nhà (Nhà, Biệt thự/Nhà liền kề, Shophouse) và 25 tin Đất; khung xếp theo `scope_row`, rút ngẫu nhiên đơn giản bằng một `numpy.random.default_rng(42)`, nhóm nhà trước, đất sau. Thứ tự thẻ xáo bằng `default_rng(42).permutation`.
151. **File gán** `src/w3/t7_gan_nhan.html` (offline). Hiện: loại hình, tiêu đề, mô tả đầy đủ. **Không hiện** giá trị regex, cột gốc, giá, diện tích. Ô nhập: nhà có mặt tiền (m), độ rộng đường (m), **số tầng không kể lửng (số nguyên) + ô đánh dấu "có lửng"**, phòng ngủ, phòng vệ sinh; đất chỉ có mặt tiền và độ rộng đường. Để trống = tin không ghi. Mỗi ô có nút "?" (tin ghi mâu thuẫn hoặc không rõ). Tô nền mọi con số trong mô tả (bật tắt được), không tô từ khóa. Khóa đáp án ở `data/labels/w3/t7_khoa.csv` (người gán không mở). Nhãn tải về `t7_nhan.csv`, người dùng chép vào `data/labels/w3/`.
152. **Quy ước trên trang:** mặt tiền = bề ngang lô (lô nở hậu lấy bề ngang phía trước; dạng "5x20" lấy số đầu); độ rộng đường = đường hoặc kiệt ngay trước lô, không lấy đường lớn ở xa; số tầng = số tầng hiện có, không kể lửng, không lấy số tầng "được phép xây" ("1 trệt 2 lầu" = 3; nhà cấp 4 = 1; "1 trệt 1 lửng 2 lầu" = 3 và đánh dấu "có lửng"); phòng vệ sinh gồm WC, toilet, phòng tắm.
153. **Chỉ số, cho từng trường, kèm n và Wilson 95%:**
    - **Đọc đúng** = số tin regex khớp nhãn / số tin cả nhãn và regex có giá trị. Khớp: mét lệch ≤ 0,1 m; số tầng và số phòng khớp đúng (PROTOCOL 3.4).
    - **Bỏ sót** = số tin nhãn có giá trị mà regex trống / số tin nhãn có giá trị.
    - **Đọc thừa** = số tin nhãn trống mà regex có giá trị / số tin nhãn trống.
    - Ô đánh dấu "?" loại khỏi mọi mẫu số, báo số lượng.
    - **Số tầng:** chỉ số chính chỉ tính trên tin **không có lửng**. Tin có lửng báo riêng, chấm theo hai quy ước (giá trị đúng = số tầng không kể lửng + 0,5; và + 1), chỉ mô tả.
    - Phụ, chỉ mô tả: cùng ba tỉ lệ cho giá trị hợp nhất (cột gốc → regex, giá trị mô hình dùng).
154. **Cách đọc** (cho độ đọc đúng của từng trường): **"đạt"** khi ≥ 90%; **"kém rõ rệt"** chỉ khi < 85% **và** cận trên Wilson < 90%; còn lại **"chưa rõ"**. Kết quả không tự kích hoạt LLM; người dùng quyết. Tuần 3 không sửa regex theo kết quả này.
155. **Điểm dừng:** (1) sau khi dựng file gán, dừng để người dùng gán; (2) sau khi có nhãn mới tính chỉ số.

## 17/11/2026 (8): khai báo trước T2 (DINOv3), ghi TRƯỚC KHI CHẠY
Căn cứ: đề xuất của kiến trúc sư ngày 17/11, người dùng duyệt như đề xuất (giữ D1 và D2) kèm bổ sung về trích vector và điểm dừng. Người quyết: người dùng, 17/11/2026. T2 là "đúng một lượt DINOv3" (điểm 88).
156. **Mô hình:** `facebook/dinov3-vitl16-pretrain-sat493m`, phiên bản `f692fa42da72c6797b67cd73494a168d1120d3ee` (đã tải 17/11, 1,213 GB, bộ nhớ đệm Hugging Face của máy; không vào git; không phân phối lại). transformers 5.8.1, `DINOv3ViTModel`; vector = token lớp (`pooler_output`), 1.024 chiều.
157. **Tiền xử lý (điểm 27):** ảnh `data/external/sentinel2/s2_median_2025.tif`, kênh đỏ, lục, lam; cửa sổ 224 × 224 điểm ảnh (2,24 km) quanh mỗi điểm của `data/interim/unit_points_p1.gpkg`, cắt như `chips` của W2 (đệm 0 ngoài biên); kéo giãn phân vị 1–99% của từng kênh (tính trên điểm ảnh hợp lệ `red > 0` của toàn ảnh, như `src/w2/step_s2_features.py` dòng 89–90) về [0; 1]; chuẩn hóa theo `preprocessor_config.json` (trung bình 0,430; 0,411; 0,296; độ lệch chuẩn 0,213; 0,156; 0,143); không đổi cỡ.
158. **PCA và gộp:** PCA 32 chiều, whiten, seed 42, khớp trên toàn bộ 6.357 điểm (điểm 27; cùng cách PCA của ResNet, tiền lệ 12/11); gộp theo đơn vị bằng trung bình; mức phường và mức tin như `src/w2/p1_sat_features.py` dòng 126–147. Chỉ số in ra (tỉ lệ phương sai giữ lại…) tính trên điểm của đơn vị phần CV (điểm 142). Đầu ra mức tin: `data/interim/sat_dinov3_p1.parquet` (cột `dv3_pcXX_tb`).
159. **Bước 0 (điểm dừng 1, có điều kiện):** (a) từ vector SSL4EO đã lưu (`cache/w2/emb_ssl4eo_224_p1.npz`) chạy lại PCA và gộp; 32 cột `pcXX_tb` phải khớp `data/interim/sat/listing_sat_p1.parquet`, lệch ≤ 1e-9. (b) Trích vector DINOv3 cho 64 điểm (rút `default_rng(42)`), báo thời gian mỗi ảnh và ước tổng cho 6.357 điểm. **Nếu (a) khớp VÀ ước tổng ≤ 6 giờ: chạy tiếp phần trích toàn bộ, không chờ người dùng. Nếu lệch, hoặc ước trên 6 giờ: dừng báo người dùng.**
160. **Trích toàn bộ, chống gián đoạn:** thứ tự điểm cố định = thứ tự dòng của `data/interim/unit_points_p1.gpkg`; ghi ra đĩa sau mỗi khối 256 điểm (`cache/w3/dinov3_parts/`); chạy lại thì bỏ qua khối đã có, tiếp từ chỗ dừng; cuối cùng kiểm đủ 6.357 điểm, không trùng, không thiếu, không có giá trị không hữu hạn. Chạy thành tiến trình độc lập với phiên LLM; nhật ký tiến độ ở `results/w3/log_t2_trich.txt`.
161. **Hai hình kiểm vector (điểm 28), sau khi trích xong:** (i) láng giềng gần nhất: 6 đơn vị phần CV có từ 10 tin phần CV, mỗi đơn vị một quận (chọn 6 quận rồi 1 đơn vị mỗi quận bằng `default_rng(42)`); 5 láng giềng theo cosin trên vector trung bình của đơn vị, chỉ trong các đơn vị phần CV cách xa hơn 2,24 km; làm cho DINOv3 và SSL4EO; (ii) tương quan hạng (Spearman) của 8 thành phần đầu với 19 chỉ số phổ, trên đơn vị phần CV, cho DINOv3 và SSL4EO. Hình `figures/fig_w3_t2_lang_gieng.png`, `figures/fig_w3_t2_tuong_quan.png`. **Điểm dừng 2:** trích xong và có hai hình; chưa chạy D1, D2.
162. **Hai phép mô tả, đặt cạnh T1** (cùng nền v4, `PARAMS_V4`, s42, seed 42, một bộ lấy mẫu lại chung với T1): D1 = (v4 + 32 PCA DINOv3) − v4, đặt cạnh M1 = −0,0010 [−0,0034; +0,0010]; D2 = (v4 + 32 PCA DINOv3) − (v4 + 32 PCA ResNet) (lượt `w3_t1_v4_pca` của T1). Đọc: D1 như M1–M3 ("có đóng góp riêng" / "không phân biệt được với 0" / "làm kém"); D2: KTC trên 0 → "DINOv3 hơn ResNet", dưới 0 → "kém ResNet", chứa 0 → "không phân biệt được". Báo kèm ΔR² theo tỉ lệ của 0,036. Bậc `w3_t2_v4_dv3`. Không dùng để đổi mô hình cuối.
163. **Vào mô hình cuối, khai trước, có điều kiện:** CHỈ khi KTC của D1 nằm trên 0, chạy (v6 + 32 PCA DINOv3) − v6, tham số v6_thu_24, đọc theo luật 7.2 (a) và (c) (ΔR² ≥ 0,005). Không qua điều kiện thì không chạy.
164. **Số phép thử T2:** 2 (mô tả), cộng tối đa 1 (so theo cặp, điểm 163). Tuần 3: từ 8 lên 10, nhiều nhất 11.
165. **Giới hạn ghi trước:** mô hình học trên ảnh 0,6 m, ảnh đưa vào là 10 m; kết quả âm chỉ nói về ảnh 10 m. PCA khớp trên mọi điểm lấy mẫu, kể cả điểm của tập kiểm tra cuối (tiền lệ). Báo cáo có dòng ghi nhận dùng DINOv3 theo giấy phép.
166. **Điểm dừng:** (1) bước 0, theo điều kiện ở điểm 159; (2) sau khi trích xong và có hai hình; (3) sau khi xong D1, D2 (và phép ở điểm 163 nếu chạy).

## 17/11/2026 (9): khai báo trước T9 (ảnh 0,6 m) và T10 (chỉ số thang gốc), ghi TRƯỚC KHI CHẠY
Người quyết: người dùng, 17/11/2026. Thứ tự: T9 trước, T10 sau, không song song.

**Ràng buộc dữ liệu của bộ ảnh 0,6 m** (`D:\Download\anh-ve-tinh-da-nang`; được cung cấp, dùng cục bộ):
167. Không đưa ảnh, ô ảnh cắt ra hay bất kỳ phần nào của bộ ảnh lên mạng, lên git hay dịch vụ ngoài. `cache/w3/` thêm vào `.gitignore`. Chỉ vector và đặc trưng đã gộp được lưu trong kho (dạng npy/parquet, không vào git). Không ghi ô ảnh đã cắt hay đã ghép ra đĩa. Hình có chứa ô ảnh chỉ lưu cục bộ trong `cache/w3/`.
168. Không ghi tên bên cung cấp ở bất kỳ đâu (code, commit, tài liệu); chỉ ghi "được cung cấp, dùng cục bộ".

**T9. Ảnh 0,6 m** (kiểm kê: `results/w3/log_t9_kiem_ke.txt`, commit `ae0da0b`; 82.064 ô JPEG 256 × 256, z18, 0,574 m/điểm ảnh; phủ 100% tin phần CV).
169. **Câu hỏi:** ảnh 0,6 m có thêm thông tin ngoài v6 không, và có hơn ảnh Sentinel-2 10 m ở cùng vị trí trong mô hình không.
170. **Bộ mã hóa:** chỉ DINOv3 bản vệ tinh, cùng phiên bản `f692fa42` như T2 (học trên ảnh khoảng 0,6 m). Không thêm bộ mã hóa khác.
171. **Tiền xử lý:** JPEG RGB, chia 255, đổi cỡ 256 → 224 (song tuyến), chuẩn hóa theo `preprocessor_config.json` (trung bình 0,430; 0,411; 0,296; độ lệch chuẩn 0,213; 0,156; 0,143). Vector = token lớp, 1.024 chiều.
172. **Cỡ vùng B:** nhúng từng ô z18 một lần; vector điểm = trung bình vector của 3×3 ô quanh ô chứa điểm (khoảng 440 m). Số ô phải nhúng: 7.869 (mọi ô trong 3×3 ô quanh 6.357 điểm). Không chạy cỡ vùng khác.
173. **PCA và gộp:** PCA 32 chiều, whiten, seed 42, khớp trên vector của 6.357 điểm; gộp đơn vị → phường → tin bằng đúng hàm của T2 (`gop` trong `src/w3/t2_dinov3.py`). Đầu ra mức tin `data/interim/sat_anh06_p1.parquet` (cột `a06_pcXX_tb`). Chỉ số in ra tính trên phần CV.
174. **Bước 0 (điểm dừng 1, có điều kiện):** (a) chạy lại PCA + gộp trên vector DINOv3 Sentinel-2 đã lưu, khớp `data/interim/sat_dinov3_p1.parquet` (lệch ≤ 1e-9); (b) với 5 điểm rút seed 42: tâm ô chứa điểm cách điểm ≤ nửa đường chéo ô (khoảng 104 m) và đủ 9 file quanh điểm; (c) nhúng 64 ô, báo thời gian mỗi ảnh, ước tổng cho 7.869 ô. **Đi tiếp không chờ người dùng nếu (a), (b) khớp và ước tổng ≤ 3 giờ;** ngược lại dừng báo.
175. **Trích chống gián đoạn:** thứ tự ô cố định = 7.869 ô xếp theo (x, y); ghi khối 256 ô vào `cache/w3/t9_parts/`; chạy lại bỏ qua khối đã có; tiến trình độc lập; nhật ký `results/w3/log_t9_trich.txt`.
176. **Điểm dừng 2 (tự động):** đi tiếp sang E1, E2 không chờ người dùng nếu các kiểm tự động đạt: đủ 7.869 ô, không trùng, không thiếu, mọi giá trị hữu hạn; vector điểm đủ 6.357; bước gộp chạy được. Vẫn vẽ hai hình kiểm vector: tương quan hạng 8 thành phần đầu với 19 chỉ số phổ (`figures/fig_w3_t9_tuong_quan.png`, không chứa ảnh); láng giềng gần nhất (chứa ô ảnh, **chỉ lưu cục bộ** `cache/w3/t9_lang_gieng.png`). Có gì bất thường thì dừng báo.
177. **Hai phép mô tả,** cùng nền v4, `PARAMS_V4`, s42, seed 42, một bộ lấy mẫu lại chung với T1 và T2 (kiểm M1 tính lại khớp T1): E1 = (v4 + 32 PCA ảnh 0,6 m) − v4; E2 = (v4 + 32 PCA ảnh 0,6 m) − (v4 + 32 PCA DINOv3 Sentinel-2) (lượt `w3_t2_v4_dv3`). Đọc: E1 như D1 ("có đóng góp riêng" / "không phân biệt được với 0" / "làm kém"); E2: KTC trên 0 → "ảnh 0,6 m hơn Sentinel-2", dưới 0 → "kém", chứa 0 → "không phân biệt được". Báo kèm ΔR² theo tỉ lệ của 0,036 và tỉ lệ phương sai PCA giữ lại (cạnh 80,5% của DINOv3 Sentinel-2). Bậc `w3_t9_v4_a06`.
178. **Vào mô hình cuối, có điều kiện như T2:** CHỈ khi KTC của E1 nằm trên 0, chạy (v6 + 32 PCA ảnh 0,6 m) − v6, tham số v6_thu_24, luật 7.2 (a) và (c) (ΔR² ≥ 0,005). Bậc `w3_t9_v6_a06`.
179. **Số phép thử T9:** 2 (mô tả), cộng tối đa 1 (so theo cặp). Tuần 3: từ 10 lên 12, nhiều nhất 13.
180. **Giới hạn ghi trước:** ảnh không có ngày chụp; ảnh JPEG nén; mọi đặc trưng chỉ gắn ở cấp đơn vị nên chịu trần khoảng 0,036 R²; 11 ô trắng hoặc gần như một màu giữ nguyên, báo số điểm bị ảnh hưởng; PCA khớp trên mọi điểm kể cả tập kiểm tra cuối (tiền lệ). **E2 khác Sentinel-2 ở cả độ phân giải (0,6 m so với 10 m) lẫn cỡ vùng (khoảng 440 m so với 2,24 km), nên E2 không tách riêng được tác động của độ phân giải; câu báo cáo phải nêu cả hai khác biệt.**
181. **Điểm dừng 3:** sau E1, E2 (và phép ở điểm 178 nếu chạy); cập nhật sổ, bảng tổng, results_summary.

**T10. Chỉ số trên giá/m² không log** (góp ý mentor buổi báo cáo tuần 2). Làm sau khi T9 xong.
182. Chỉ số phụ để báo cáo, như PROTOCOL 7.4: không thay R² thang log, không dùng để giữ/bỏ thành phần nào, **không tính vào số phép thử**.
183. **Không học lại mô hình:** tính từ OOF đã lưu; giá/m² dự đoán = exp(OOF), so với giá/m² thật (triệu đồng/m²). Không hiệu chỉnh độ lệch khi lấy mũ. Giới hạn: exp(dự đoán log) gần với trung vị, nên RMSE thang gốc hơi bất lợi.
184. **Chỉ số:** MAE, MdAE (sai số tuyệt đối trung vị), RMSE, R² thang gốc, MdAPE. KTC 95% bootstrap 1.000 lần theo nhóm đơn vị, seed 42. Báo chung và riêng nhà (Nhà + Biệt thự/Nhà liền kề) / đất / Shophouse, kèm n.
185. **Phạm vi:** v0–v6 (s42) và mọi mô hình của các phép so tuần 3 (T1, T2, T3, T6, T9). Kèm ΔMAE theo cặp cho từng bước v0 → v6 và từng phép so tuần 3, cùng một bộ lấy mẫu lại. Chỉ phần CV, cách chia s42. Thiếu file OOF nào thì dừng báo, không chạy lại mô hình để bù.
186. **Đầu ra:** `results/w3/t10_thang_goc.csv`, ghi bảng vào `results_summary.md`.

## 19/11/2026: T11, phép đo cho báo cáo tuần 3 (ghi TRƯỚC KHI CHẠY)
Người yêu cầu: người dùng, 19/11/2026, trước khi gửi báo cáo tuần 3 cho mentor. **Đây là phép đo, không phải phép thử: số phép thử tuần 3 giữ 12.** Không học mô hình nào; không dùng tập kiểm tra cuối; mọi thống kê chỉ trên phần CV (43.187 tin), lần chia s42; không sửa file nào trong `W2/`; không tải, không cài gì; không đưa ảnh 0,6 m hay ô ảnh ra khỏi máy.
187. **Thống kê nền:** trung bình, trung vị giá/m² (triệu đồng/m², = exp(y)), chung và theo nhóm của T10 (Nhà + Biệt thự/Nhà liền kề; Đất; Shophouse); phương sai của ln(giá/m²) (chia N, đúng mẫu số của R² trong `eval_lib.metrics`). Kiểm MSE = (1 − R²) × phương sai cho v3, v4, v6 từ OOF s42.
188. **Số cột v0–v6:** in từ `src/lib/features.py` (V0–V6) và ghi chú registry; liệt kê cột thêm/bớt ở mỗi bước; kiểm câu "v6 = v4 + cờ tòa căn hộ (79 cột)".
189. **Ba xác nhận đọc từ code:** đặc trưng nào lấy log; mức giá khu vực tính thế nào (`eval_lib.LocationEncoder`, `location_features_p1`), kèm kiểm trên một fold s42 giá trị te_unit, n_unit_train ở kịch bản chính; bootstrap có học lại mô hình không.
190. **Danh sách tin |r| > ln 5** (r = y − OOF v6 s42): mã tin, đơn vị, loại hình, diện tích, giá/m² rao, giá/m² dự đoán, tỉ số, tiêu đề. Kỳ vọng 87 tin (số đã ghi trong báo cáo); lệch thì báo. **Chỉ lưu cục bộ** ở `cache/w3/` (không vào git).
191. **Đối chiếu Phụ lục A với code:** 53 cột OSM (`src/w2/p1_osm_features.py`, `src/w2/step_osm_download.py`, `src/w2/p1_location.py`, `src/w2/build_wards.py`) và 23 cột phổ + địa hình (`src/w2/p1_sat_features.py`, `src/w2/step_s2_composite.py`). Mỗi cột: nguồn (thẻ OSM / kênh ảnh), hình học, cách đo, bán kính/cỡ ô, gộp điểm → đơn vị → phường, xử lý thiếu, file:dòng. Kèm tỉ lệ thiếu và khoảng giá trị trên phần CV (chỉ giá trị đặc trưng, không dùng giá). Đầu ra `docs/w3/phu_luc_A_doi_chieu.md`.
192. **Sai số v6 theo 10 nhóm giá/m² DỰ ĐOÁN** (thập phân vị của exp(OOF v6)): MdAPE và độ lệch có dấu trung vị, KTC 95% bootstrap 1.000 lần theo nhóm đơn vị, cùng bộ lấy mẫu lại với T10 và Hình 10 (multinomial, seed 42); đặt cạnh kết quả theo 10 nhóm giá rao (`results/w3/hinh_w3_9.csv`).
193. **Hình:** (a) vẽ lại `figures/fig_w3_tran_don_vi.png` (Hình 4 báo cáo): trục trái 1 − R², trục phải MSE tương ứng (cùng một thang, MSE = (1 − R²) × phương sai), phần giữa các đơn vị tô đậm kèm nhãn %, vạch KTC; số liệu không đổi; (b) tách `figures/fig_w3_t2_lang_gieng.png` (Hình 7) thành `fig_w3_t2_lang_gieng_dinov3.png` và `fig_w3_t2_lang_gieng_resnet.png`, chỉ ảnh Sentinel-2, cách chọn đơn vị giữ nguyên.
194. **Đầu ra số:** `src/w3/t11_do_bao_cao.py`, `results/w3/t11_*.csv`, `results/w3/log_t11.txt`; cập nhật sổ việc (T11), `results_summary.md` (mục AB10). Mọi chỗ code khác với mô tả trong báo cáo hoặc Phụ lục A được liệt kê, không tự sửa báo cáo.

## 20/11/2026: T11b, tính lại số của Hình 4 (phân rã sai số giữa/trong đơn vị) theo định nghĩa mới (ghi TRƯỚC KHI CHẠY)
Người yêu cầu: người dùng, 20/11/2026, để lời văn mục 3.4 khớp từng số với Hình 4 (`figures/fig_w3_tran_don_vi.png`). **Phép đo, không phải phép thử: số phép thử tuần 3 giữ 12.** Không học mô hình; chỉ phần CV (43.187 tin); OOF s42 đã lưu của v3, v4, v6; không dùng tập kiểm tra cuối; không sửa file nào trong `W2/`.
195. **Định nghĩa** (mỗi mô hình): r_i = y_i − ŷ_i; đơn vị j = `unit_cv`, n_j tin, r̄_j = trung bình r trong j; V = phương sai của y (chia N, mẫu số của R²). G = Σ_j n_j·r̄_j² (KHÔNG trừ r̄ chung); T = Σ_i (r_i − r̄_j)²; s² = T/(N − J); G* = G − J·s².
196. **Báo:** N, J, r̄, 1 − R², G/(N·V), G*/(N·V), (T + J·s²)/(N·V), G/Σr² (%), G*/Σr² (%).
197. **Kiểm bằng assert:** G + T = Σr²; G*/(N·V) + (T + J·s²)/(N·V) = 1 − R²; Σr²/(N·V) = 1 − R².
198. **KTC 95%** cho G*/(N·V) và G*/Σr²: bootstrap 1.000 lần theo nhóm đơn vị, cùng bộ lấy mẫu lại với `src/w2/g2_do_re.py` (factorize `nhom_don_vi` của phần CV theo thứ tự `load_p1`, `default_rng(42)`, `integers(0, NG, NG)`; trọng số mỗi đơn vị = số lần nhóm của nó được rút). Trong mỗi lần: N, J, G, T, Σr² tính lại có trọng số; V giữ phương sai toàn mẫu (như Hình 4 hiện tại).
199. **Đặt cạnh số cũ** (`results/w3/hinh_w3_3.csv`, cách tính của `g2_do_re.py` phép 1: (SS giữa − (J − 1)·MS trong)/SS toàn phần, SS quanh r̄ chung): tỉ lệ giữa (v6 22,6% [19,1; 26,1]) đặt cạnh G*/Σr²; phần giữa trên thang 1 − R² (v6 0,0358 [0,0291; 0,0435]) đặt cạnh G*/(N·V); làm cho cả v3, v4, v6; ghi hiệu (mới − cũ).
200. **Vẽ lại Hình 4 chỉ khi** có ít nhất một số mới lệch số cũ ở chữ số báo cáo: tỉ lệ (%) lệch ≥ 0,1 điểm % sau làm tròn 1 chữ số, hoặc số trên thang 1 − R² lệch ≥ 0,001 sau làm tròn 3 chữ số (so cả điểm ước lượng lẫn hai đầu KTC). Nếu vẽ lại: sửa mục Hình 3 của `src/w3/hinh_tuan3.py` sang định nghĩa mới (phần giữa = G*/(N·V), phần trong = (T + J·s²)/(N·V), nhãn % = G*/Σr²), giữ bố cục. Đầu ra: `src/w3/t11b_phan_ra.py`, `results/w3/t11b_phan_ra.csv`, `results/w3/log_t11b.txt`. Không diễn giải.

## 22/11/2026: sắp xếp lại thư mục dự án (không phải phép thử)
Người yêu cầu: người dùng. Chỉ đổi vị trí và đường dẫn; không đổi nội dung kết quả, số liệu hay logic code. Mốc trước khi sắp xếp: commit `ab0feed`.
201. **Cấu trúc mới:**
   - `data/` (raw → interim → processed; external, reference, labels);
   - `src/` (lib, w1–w4, tools);
   - `results/` (w1–w4, cùng chỉ mục `results/CHI_MUC_PHEP_THU.md`);
   - `docs/wN/`, `reports/wN/`;
   - `cache/` (chỉ dùng cục bộ, không vào git);
   - `archive/`.

   Mô tả ở `CAU_TRUC.md`; bảng đường dẫn cũ → mới ở `PATH_MAP.csv`.
202. **Tập kiểm tra cuối** `W2/eval/lockbox_ids.csv` giữ nguyên đường dẫn, không mở, không chuyển.
203. **Đường dẫn trong code và tài liệu** (`.py`, `.md`, `.ipynb`, `.html` trong `src/`, `docs/`, `results/`; các file `.md` ở gốc; `results/w2/manifest_p1.csv`) đã đổi sang đường dẫn mới, kể cả các mục cũ của nhật ký này.
   - KHÔNG đổi: log `*.txt`, bảng kết quả `*.csv`/`*.json`, các dòng cũ của `results/w2/registry.csv` (sổ chỉ ghi thêm), `results/w2/protected_ids.csv`, và mọi thứ trong `archive/`.
   - Các file đó vẫn ghi đường dẫn lúc chạy; tra `PATH_MAP.csv`.
204. Các script thế hệ 2 (đóng băng) chỉ được đổi đường dẫn, không đổi logic. Các câu ghi ràng buộc lịch sử trong nhật ký này ("không sửa file `W2/`", "script ở `W3/`") giữ nguyên chữ.

## 22/11/2026 (2): tuần 4, khai báo trước 2c, đính chính tin tương lai, 2a, 2b (ghi TRƯỚC KHI CHẠY)
Người dùng duyệt `docs/w4/SPEC_TUAN4.md` kèm sửa đổi (bản 2 của spec là bản đầy đủ; các điểm dưới đây là phần ràng buộc).
- Thứ tự chạy: 2c → đính chính tin tương lai → 2a → 2b. 2b dừng ở cổng (d).
- Chỉ phần CV, s42; không chạm tập kiểm tra cuối; không tải, không cài gì; bộ ảnh 0,6 m chỉ dùng cục bộ; không mở lại thế hệ 2.
- **Số phép thử:** 12 → 26 (2a: 12 phép phân tích; 2b: 1 phép quyết định, 1 phép phân tích). 2c và phần đính chính là phép đo.

**2c. Tin rao lệch giá (phép đo).**
205. **Nhóm:** `nhom_tai_san` phần CV, ≥ 2 tin. Lần đầu f và lần cuối l theo `published_at`, rồi `raw_row`.
   - C = nhóm có |Δ_thô| > 0,005 (768); K = nhóm không đổi (497).
   - Δ_thô = y_l − y_f, với y = ln(giá/m²).
   - **Δ (chính) = Δ_thô − (ŷ6_l − ŷ6_f)**, khử phần đổi do thời gian bằng chênh dự đoán của v6. Báo cả Δ_thô.
206. **Sai số r_f cho ba mô hình:**
   - v6 (dự đoán ngoài fold, s42);
   - v1 (mốc phụ);
   - **B0 "không biết gì"**: trung bình y theo `thang_idx` trên tin học của từng fold s42; tháng không có tin học thì dùng trung bình chung tập học.
207. **Chỉ số:**
   - P1 = Spearman(r_f, Δ) trên C.
   - P2 = tỉ lệ dấu Δ ngược dấu r_f. Mốc = xáo trộn Δ giữa các nhóm C (1.000 lần, seed 42; trong bootstrap dùng kỳ vọng E0 = P(Δ>0)P(r<0) + P(Δ<0)P(r>0)). E2 = P2 − E0.
   - dP1 = P1(v6) − P1(B0); dE2 = E2(v6) − E2(B0).
   - P3 = P1(v6) − P1(v1).
   - P4 = trung vị |r_f| ở C trừ ở K.
   - KTC: bootstrap 1.000 lần theo nhóm đơn vị của tin lần đầu, seed 42.
208. **Quy tắc:**
   - KTC(dP1) < 0 **và** KTC(dE2) > 0 → "sai số của v6 chứa phần rao lệch giá mà người bán tự sửa, rõ hơn mô hình không biết gì".
   - Thêm KTC(P3) < 0 → "rõ hơn cả v1".
   - Không đạt → "chưa thấy v6 khác mô hình không biết gì".
   - Cách đọc ghi trước: không phân biệt rao lệch thật với lỗi nhập giá.
209. **Kiểm tay trước khi tính:** LLM đọc 30 nhóm của C (seed 42), không xem sai số. Nếu > 6/30 "khác tài sản" thì dừng.
210. **Độ nhạy** (báo kèm, không đổi quy tắc):
   - (1) bỏ |Δ_thô| > ln 2;
   - (2) r_f trừ trung bình r của tin khác cùng đơn vị (không kể nhóm);
   - (3) hai lần đăng cách ≥ 14 ngày.

**Đính chính tin tương lai (phép đo).**
211. Phần kiểm tra T = tin phần CV có `fold_thoi_gian` = 1. Bỏ tin thuộc nhóm tài sản có tin ở phần học, được T_sạch.
   - R² của v0–v6 và ΔR² (v3 − v2, v4 − v3), kèm KTC theo nhóm đơn vị, trên T và T_sạch.
   - Không học lại mô hình. Ghi vào mục đính chính.

**2a. Bậc thang vị trí (12 phép phân tích).**
212. **Mô hình nền L0** = V2 − {co_gan_bien, co_khu_do_thi}, không có mức giá khu vực.
   - `co_mat_tien`, `co_kiet` ở lại L0 (đặc điểm của chính bất động sản); ghi rõ trong báo cáo.
213. **Các dạng vị trí:**
   - K1 = L0 + mức giá khu vực;
   - K2 = L0 + XY;
   - K3 = L0 + OSM_P1;
   - K4 = L0 + SAT_P1;
   - K6 = L0 + {co_gan_bien, co_khu_do_thi};
   - K5 = V5 có mức giá khu vực (= v5): dùng lại dự đoán ngoài fold của v5 nếu md5 của 7 file đầu vào khớp `registry.csv`, không khớp thì chạy lại.
   - Tham số `PARAMS_V4`. Kịch bản `fold_don_vi_s42` và `fold_phuong` (bootstrap theo phường).
214. **ΔR² = R²(Kk) − R²(L0):** 6 phép × 2 kịch bản.
   - Quy tắc: KTC > 0 → "có đóng góp khi đứng riêng"; chứa 0 → "không phân biệt được với 0"; < 0 → "làm kém".
   - Mức trùng giữa các dạng chỉ để mô tả.

**2b. Vector mô tả.**
215. Mô hình nhúng `vietnamese-embedding`. Đổi sang `bge-m3` nếu chạy thử 500 tin cho > 20% tin bị cắt ở 256 token.
216. Che nhãn theo spec. Cổng (a), (b) phải bằng 0; (c) đếm và xử lý.
   - Cổng (d): LLM đọc 50 tin đã che, 0 tin lộ; xuất 10 tin ngẫu nhiên trong 50 tin ra `cache/w4/2b_cong_d_10_tin.txt`.
   - **Dừng, chờ người dùng xác nhận (d)** trước khi nhúng toàn bộ và chạy phép thử.
217. PCA 32 chiều khớp trong từng fold, chỉ trên tin học.
218. **D-txt** = (v6 + 32 PCA văn bản) − v6, `V6_PARAMS`.
   - Giữ khi KTC > 0 và ΔR² ≥ 0,005.
   - **Nếu qua: là v7, dùng cho tập kiểm tra cuối ở tuần 6, không tinh chỉnh lại tham số.**
   - **A-txt** = (v2 + 32 PCA) − v2, `PARAMS_V4`.

## 22/11/2026 (3): sửa lỗi thiết kế 2c; cổng (d) của 2b đạt; khai báo phần chạy còn lại của 2b (ghi TRƯỚC KHI CHẠY)
Người dùng yêu cầu, 22/11/2026, sau khi đọc kết quả 2c và 10 tin của cổng (d).

**2c: sửa lỗi ở bước khử thời gian (điểm 205). Đây là sửa lỗi, không phải đổi quy tắc sau khi xem kết quả.**
219. **Lỗi:** Δ khử bằng chênh dự đoán của v6 là Δ_thô − (ŷ6_l − ŷ6_f) = r6_l − r6_f. Biến kết quả được dựng từ sai số của chính v6, nên phép so với B0 và v1 nghiêng sẵn về phía v6.
220. **Cách khử mới, không phụ thuộc mô hình, dùng như nhau cho v6, v1, B0:**
   - τ = μ(tháng của l) − μ(tháng của f), với μ là bảng trung bình y theo `thang_idx` của mốc B0, lấy ở fold s42 chứa tin lần đầu f (chỉ tin học của fold đó; tháng không có tin học thì dùng trung bình chung tập học, như điểm 206).
   - Δ_mới = Δ_thô − τ.
   - Báo song song Δ_thô và Δ_mới. Bản khử bằng v6 bỏ khỏi kết luận và khỏi file csv; chỉ in trong log để đối chiếu.
   - Quy tắc kết luận (điểm 208) giữ nguyên chữ, áp cho Δ_mới. Ba độ nhạy (điểm 210) tính lại với Δ_mới.
   - Ghi trước một điểm cần lưu ý: với B0, r0_f và Δ_mới cùng chứa μ(tháng của f) (ngược dấu), nên nếu còn nghiêng thì nghiêng về phía B0, tức bất lợi cho v6. Bảng μ thay đổi ít giữa các tháng nên phần này nhỏ.
   - Kết quả cũ vẫn còn trong commit e7e9bfd.

**2b: cổng (d) và phần chạy còn lại.**
221. **Cổng (d) đạt:** LLM đọc 50 tin (0 tin lộ); người dùng đọc 10 tin trong 50 tin đó và xác nhận "sạch" (22/11/2026). Cổng (a), (b), (c') bằng 0 (xem `results/w4/log_w4_2b_che.txt`).
222. **Nhúng toàn bộ phần CV** (43.187 văn bản đã che), `vietnamese-embedding`, tách từ `pyvi`, `max_seq_length` 256, CPU, chạy nền.
   - Vector lưu ở `cache/w4/` (không vào git). Báo tỉ lệ văn bản bị cắt trên toàn phần CV.
   - Sắp theo độ dài trước khi chia lô để chạy nhanh hơn; thứ tự không ảnh hưởng vector.
223. **D-txt, A-txt** như điểm 217–218, không đổi:
   - PCA 32 thành phần, khớp trong từng fold s42 chỉ trên tin học. Dùng vector đúng như đầu ra của mô hình (trung bình các token, mô hình không có lớp chuẩn hóa độ dài); không chuẩn hóa thêm.
   - D-txt: cột V6 + mức giá khu vực + 32 cột PCA, `V6_PARAMS`; so với dự đoán ngoài fold đã lưu của v6 (s42), bootstrap theo cặp, nhóm đơn vị. Giữ khi KTC 95% của ΔR² nằm hẳn trên 0 và ΔR² ≥ 0,005; qua thì là v7, dùng cho tập kiểm tra cuối ở tuần 6, không tinh chỉnh lại.
   - A-txt: cột V2 + mức giá khu vực + 32 cột PCA, `PARAMS_V4`; so với dự đoán ngoài fold đã lưu của v2 (s42).
   - Trước khi so, kiểm md5 của 7 file đầu vào với dòng v6 và v2 trong `registry.csv`. Không khớp thì chạy lại v6 hoặc v2 cùng lần.
   - Bậc trong sổ kết quả: `w4_2b_D_txt`, `w4_2b_A_txt`.
224. **Phân rã sai số giữa/trong đơn vị (phép đo)** trên dự đoán ngoài fold của D-txt, đặt cạnh v6: đúng định nghĩa G, G* và bộ lấy mẫu lại của T11b (điểm 195–198).
225. **Phép đo bổ sung (spec mục 2b, không là cổng): lệch so với spec ở cỡ mẫu.**
   - Spec ghi so vector đã che với vector văn bản chưa che, không nói cỡ mẫu. Nhúng toàn bộ văn bản chưa che tốn thêm khoảng 2,5 giờ CPU. Chỉ nhúng văn bản chưa che cho 5.000 tin ngẫu nhiên của phần CV (seed 42).
   - Trên 5.000 tin đó: ridge (alpha chọn trong fold bằng RidgeCV trên lưới 10^-2…10^3), 5 fold s42; R² dự đoán ln(diện tích) và ln(giá) từ vector đã che so với từ vector chưa che.
   - Không đổi kết luận của D-txt; chỉ để mô tả còn bao nhiêu thông tin giá/diện tích lọt qua bước che.
- **Số phép thử** không đổi: 24 đã chạy, 2 của 2b (D-txt, A-txt) chạy sau điểm này → 26.

## 22/11/2026 (4): chung cư Đà Nẵng, chuẩn bị (chưa học mô hình)
Người dùng yêu cầu, 22/11/2026: viết spec chung cư, xuất file dự án để định vị tay, chưa học mô hình.
226. **Phép đo chuẩn bị** `src/w4/cc_chuan_bi.py` (ghi SAU khi chạy; là phép đo để viết spec, không phải phép thử, không tính sai số hay dự đoán).
   - Nội dung: phễu bước 4 nới, chẩn đoán luật A, hai luật ứng viên B′ và C, độ phủ regex, file dự án ≥ 10 tin.
   - Nó đọc giá, diện tích của mọi tin chung cư, vì tập kiểm tra cuối chung cư chưa có.
   - Tên dự án và nội dung tin chỉ ghi ở `cache/w4/chung_cu/` (không vào git).
227. **Cam kết:** tập kiểm tra cuối của chung cư được dựng và khóa (md5 ghi vào nhật ký này, commit) TRƯỚC khi học bất kỳ mô hình chung cư nào, theo `docs/w4/SPEC_CHUNG_CU.md` sau khi được duyệt. Spec đang chờ duyệt; chưa gán nhãn mẫu đọc tay nào.

## 22/11/2026 (5): chốt 2c; duyệt spec chung cư bản 2 kèm sửa đổi (ghi TRƯỚC KHI CHẠY phần dữ liệu chung cư)
Người dùng quyết, 22/11/2026.
228. **2c chốt âm tính** theo quy tắc ghi trước (điểm 208, áp cho Δ_mới theo điểm 220). Phần giá người bán tự sửa chủ yếu là lệch so với mức chung của đơn vị (độ nhạy 2); v6 không hơn mốc. Không làm thêm.
229. **Spec chung cư bản 2** (`docs/w4/SPEC_CHUNG_CU.md`) được duyệt kèm các sửa đổi ở điểm 230–235.
230. **Tập khóa chung cư:** `data/lockbox/chung_cu_lockbox_ids.csv`. Dựng và khóa ngay sau khi chốt luật dữ liệu, trước mọi mô hình; md5 ghi vào nhật ký này.
231. **File tọa độ dự án** (người dùng điền): `data/labels/w4/cc_du_an_toa_do.csv`, đưa vào git. Tên dự án bất động sản là thông tin công khai, không thuộc ràng buộc "dự án nội bộ". Bảng kết quả chung cư từ nay được ghi tên dự án; mẫu đọc tay có nội dung tin vẫn ở `cache/`.
232. **Chỉ kịch bản chính** `fold_du_an_s42` (dự án chưa thấy): 6 phép thử (c1 − c0, c2 − c1, c3 − c2, c4 − c3, c6 − c4 là QĐ; c5 − c4 là PT). Bỏ kịch bản ngẫu nhiên, vì luật B′ giữ bản sao nên kịch bản này bị rò. Không dựng fold phường hay fold thời gian.
233. **Phép thử mới, mục 6b của spec:** vị trí chính xác hơn có giúp không.
   - Cùng mô hình, cùng cột, `PARAMS_V4`, `fold_du_an_s42`. Hai bản chỉ khác nguồn tọa độ: (a) cấp đường/phường như nhà đất; (b) dự án định vị tay. OSM và ảnh Sentinel-2 tính lại tại điểm dự án ở bản (b).
   - d1 = c3(b) − c3(a), QĐ; d2 = c4(b) − c4(a), QĐ; d3 = c5(b) − c5(a), PT.
   - So trên E = tin phần CV thuộc dự án đã định vị; bootstrap theo cặp, theo nhóm dự án, 1.000 lần.
   - Quy tắc: KTC > 0 và ΔR² ≥ 0,005 → "vị trí dự án chính xác hơn giúp dự đoán"; KTC > 0 và ΔR² < 0,005 → "có giúp nhưng dưới ngưỡng đáng công"; KTC chứa 0 → "không phân biệt được với vị trí cấp đường/phường"; KTC < 0 → "làm kém". Kết luận chung dựa trên d2.
234. **Số phép thử:** hướng chung cư 6 + 3 = 9; tổng 26 → 35 (khi chạy).
235. **Phần dữ liệu làm ngay** (mục 1–5.2 của spec, kể cả mẫu đọc tay 1–4 và nhãn tay 50 tin cho regex).
   - Điểm dừng "người dùng đọc lại 10 nhóm mỗi mẫu" không chặn nữa. Vẫn xuất file đọc lại.
   - Nếu đọc lại làm đổi luật được chọn, thì dựng lại df_scope_cc, nhóm, fold, tập khóa TRƯỚC khi học mô hình nào, và ghi vào nhật ký này.
   - Phần mô hình (c0–c6, mục 6b) chờ file tọa độ của người dùng.
236. **Quy tắc chọn luật** giữ nguyên chữ của spec (mục 2: ngưỡng 80% cho mẫu 4; mục 3: ngưỡng 3/30 cho mẫu 1 và 2, 4/20 cho mẫu 3). Nhãn do LLM gán, không xem giá dự đoán hay sai số (chưa có mô hình nào).

## 22/11/2026 (6): chung cư, kết quả mẫu đọc tay 1–4; DỪNG ở đối chiếu tên dự án (theo spec mục 2)
Nhãn do LLM gán, lưu ở `data/labels/w4/cc_nhan_mau_1_4.csv`. File đọc lại 10 mục mỗi mẫu: `cache/w4/chung_cu/cc_doc_lai_10.txt`.
237. **Mẫu 1** (30 nhóm C bị B′ tách): cùng căn 14, khác căn 3, không rõ 13. Phần lớn nhóm "không rõ" là quảng cáo mở bán của chủ đầu tư, ghi giá và diện tích đại diện.
   - Quy tắc (spec mục 3): "khác căn" ≤ 3/30 → **chọn luật C**.
   - Lưu ý: khóa C3 dùng đơn vị dự án. Mẫu rút theo cột `project_name` chưa đối chiếu; luật C cuối cùng sẽ dùng dự án sau đối chiếu.
238. **Mẫu 2** (30 nhóm B′): cùng căn 29, khác căn 1 (cùng tiêu đề nhưng mô tả ghi hai tầng khác nhau). 1 ≤ 3, nên B1 không phải siết thêm.
239. **Mẫu 3** (20 nhóm B′ có ≥ 2 tên dự án): cùng căn 20/20. Trong đó 18 nhóm là cột dự án gắn nhầm ở một tin; 2 nhóm là tên biến thể của cùng dự án. 0 ≤ 4, nên B′ không phải thêm điều kiện cùng phường.
240. **Mẫu 4** (30 tin "văn bản chỉ nhắc dự án khác"):
   - Nhãn: cột sai 19; tên biến thể của cùng dự án 4; cột đúng, văn bản nhắc dự án lân cận 5; không rõ 2.
   - Luật gán của spec chọn đúng 15/28 = 54%, **dưới ngưỡng 80%**.
   - Cách sửa duy nhất spec cho phép (đổi thứ tự tiêu đề và cột, tức ưu tiên cột) chỉ đúng 5/28, nên chắc chắn không đạt, không cần đọc thêm.
   - **Theo spec: dừng, báo người dùng.** Chưa dựng `df_scope_cc`, nhóm, fold, tập khóa; chưa gán nhãn regex.
   - Nguyên nhân: (i) tiêu đề hay ghi tên dự án không đầy đủ, tên đúng nằm ở mô tả; (ii) khóa quá chung sau chuẩn hóa ("plaza" từ "Đà Nẵng Plaza"); (iii) "downtown" là tên dự án nhưng hay được nhắc như địa điểm lân cận.
241. **Luật đề xuất (CHƯA DUYỆT, chưa dùng):**
   - Tìm tên dự án ≥ 10 tin trong cả tiêu đề và mô tả, chỉ dùng khóa ≥ 2 từ hoặc ≥ 7 ký tự, bỏ "downtown".
   - Văn bản nhắc đúng một dự án → gán dự án đó. Nếu không → giữ cột. Cột trống → đơn vị (đường × phường).
   - Trên mẫu 4: đúng 28/28. Con số này là **trong mẫu**: luật được rút ra từ chính mẫu này, nên cần một mẫu mới để kiểm.

## 22/11/2026 (7): duyệt luật gán tên dự án mới; khai báo mẫu kiểm, cờ quảng cáo, thứ tự chạy (ghi TRƯỚC KHI RÚT MẪU KIỂM)
Người dùng duyệt luật ở điểm 241, kèm điều kiện ở các điểm dưới đây.
242. **Luật gán dự án (bản 2, thay luật ở spec mục 2):**
   - Dự án đã biết K = khóa chuẩn hóa của 60 dự án ≥ 10 tin. Chuẩn hóa như `src/w4/cc_chuan_bi.py`: bỏ dấu, chữ thường, bỏ từ chung và "đà nẵng/danang". Đếm theo luật B′, như file `cc_du_an_dinh_vi.csv` bản đầu.
   - Khóa dùng để tìm: khóa trong K có ≥ 2 từ hoặc ≥ 7 ký tự, trừ "downtown".
   - Văn bản = tiêu đề + mô tả, chuẩn hóa cùng cách, so khớp theo cả từ.
   - Văn bản chứa đúng 1 khóa → gán dự án đó, kể cả khi cột ghi dự án khác.
   - Nếu không (0 hoặc ≥ 2 khóa) → giữ cột `project_name` (chuẩn hóa).
   - Cột trống → đơn vị = (đường × phường).
   - Sau khử trùng lặp, mỗi nhóm lấy dự án xuất hiện nhiều nhất trong các tin của nhóm.
243. **Mẫu kiểm (mẫu 5):**
   - Rút 30 tin mới, seed 45, cùng tổng thể với mẫu 4: tin sau B′ có cột dự án, văn bản chỉ nhắc dự án khác (phép khớp của mẫu 4). Bỏ 30 tin của mẫu 4.
   - LLM gán nhãn dự án đúng của từng tin **trước** khi xem luật chọn gì. Nhãn ghi vào file trước, rồi mới chạy luật để chấm.
   - Ngưỡng: luật chọn đúng ≥ 80% số tin có nhãn rõ → đạt.
   - Xuất 10 tin ngẫu nhiên trong 30 (kèm nhãn) để người dùng đọc chéo; **dừng chờ xác nhận**.
   - Không đạt → báo lại, **không tự sửa luật lần nữa**.
244. **Sau khi người dùng xác nhận đạt:** dựng `df_scope_cc`, nhóm, fold, tập khóa (ghi md5, commit) theo spec; tập khóa khóa trước mọi mô hình.
   - Xuất lại `cc_du_an_dinh_vi.csv` theo dự án đã gán lại, cùng định dạng, thêm cột `thay_doi` ("mới", "gộp vào DAxxx", "biến mất", trống = không đổi) so với bản đầu.
245. **Cờ quảng cáo mở bán** (giá và diện tích chỉ là đại diện): chỉ đếm tỉ lệ và gắn cờ `co_quang_cao`, không loại.
   - Regex, ghi trước: "mở bán", "booking", "giỏ hàng", "ra mắt", "nhận đặt chỗ", "giá (chỉ) từ", "quỹ căn", "suất ngoại giao".
   - Ghi vào spec như một hạn chế.
246. **Regex chung cư:** LLM gán nhãn 50 tin phần CV (seed 42, sau khi có tập khóa); xuất 10 tin để người dùng đọc chéo.
247. **Thứ tự mô hình:**
   - c0–c2 (không cần tọa độ dự án) được chạy ngay sau khi có tập khóa, regex đã đo, và khai báo cột trong nhật ký này.
   - c3 trở đi và d1–d3 chờ file tọa độ của người dùng.
248. **Kết quả mẫu 5** (`results/w4/log_cc_mau5.txt`; nhãn `data/labels/w4/cc_nhan_mau5.csv`, commit 40102d5 trước khi chấm):
   - 28/30 tin có nhãn rõ; luật bản 2 chọn đúng 27/28 = 96% (ngưỡng 80%) → **đạt**. Giữ nguyên cột chỉ đúng 6/28.
   - Tin sai duy nhất: văn bản nhắc ≥ 2 dự án (FPT Plaza 3, FPT Plaza 4, FPT City), nên luật giữ cột (FPT Plaza 1); nhãn là FPT Plaza 4.
   - Đã xuất 10 tin (seed 42) ở `cache/w4/chung_cu/cc_doc_cheo_mau5_10.txt`. **Dừng chờ người dùng xác nhận** trước khi dựng df_scope_cc và tập khóa (điểm 243–244).

## 23/11/2026: người dùng xác nhận mẫu 5; quyết định gộp tên; dựng df_scope_cc và tập khóa (ghi TRƯỚC KHI DỰNG)
249. **Cổng mẫu 5 đạt:** người dùng đọc chéo 10 tin, đồng ý hoàn toàn. Dùng luật gán dự án bản 2 (điểm 242).
250. **Gộp tên (người dùng quyết):**
   - "Mia Plaza" và "Mia Center Point" là cùng một dự án. Thêm khóa tìm "mia plaza" trỏ về `mia center point`.
   - FPT Plaza 1, 3, 4 gộp thành một dự án, khóa `fpt plaza 1 3 4`. FPT Plaza 2 **không** nằm trong quyết định này nên giữ riêng; người dùng có thể đổi qua cột `ghi_chu`.
   - Khi văn bản nhắc nhiều khóa cùng trỏ về một dự án đã gộp, tính là 1 dự án.
251. **Dựng theo spec mục 1–4** với luật C (điểm 237), đơn vị dự án sau đối chiếu.
   - Tin đã đọc tay ở mẫu 1–5 (mọi `raw_row` trong các file đọc tay ở `cache/w4/chung_cu/`) thuộc nhóm dự án được chọn vào tập khóa thì bỏ hẳn: không vào tập khóa, không vào phần CV.
   - Tập khóa: chọn theo nhóm dự án, phân tầng theo quận (quận phổ biến nhất của nhóm), mục tiêu 15%, trần 20%, seed 42.
   - Fold `fold_du_an_s42`…`s46` bằng `greedy_folds` trên phần CV.
   - Cờ `co_quang_cao` theo điểm 245.
   - Báo: số dự án, số tin và 3 dự án lớn nhất trong tập khóa.
252. **File dự án cần định vị** (`data/labels/w4/cc_du_an_can_dinh_vi.csv`, vào git):
   - Gồm **mọi** dự án ≥ 10 tin, kể cả dự án thuộc tập khóa, để chấm ở tuần 6.
   - Chỉ có tên, biến thể, số tin, phường/quận/đường; **không có giá, sai số hay dấu hiệu thuộc tập khóa**.
   - Ngưỡng 10 tin và cột `so_tin` theo B′, `so_tin_luat_C` theo C, như bản đầu. Thêm cột `thay_doi` so với bản đầu.
   - Người dùng điền xong lưu thành `data/labels/w4/cc_du_an_toa_do.csv`.
253. **Mức chắc chắn của tọa độ:** cột `ghi_chu` của file tọa độ ghi "chắc" hoặc "tương đối".
   - d1–d3 (spec mục 6b) chạy trên **toàn bộ** dự án đã định vị.
   - Thêm **một phép độ nhạy** cho d1–d3, chỉ trên tin thuộc dự án "chắc": báo kèm, không đổi quy tắc kết luận, không tính thêm phép thử.
254. **Đã dựng và KHÓA tập kiểm tra cuối chung cư** (`src/w4/cc_dung_pham_vi.py`, `results/w4/log_cc_dung_pham_vi.txt`), trước mọi mô hình chung cư:
   - `data/lockbox/chung_cu_lockbox_ids.csv`: md5 **0f6f647e7310f8fc46bc8e73fd4c3aae**. 1.585 tin (16,8%), 102 nhóm dự án, 28 dự án có tên.
   - `data/processed/df_scope_cc.parquet` (9.449 tin sau luật C; không vào git như mọi parquet): md5 d5f245fd46e16d91cb11a3516282c56b.
   - Phần CV 7.848 tin. Bỏ 16 tin đã đọc tay thuộc nhóm khóa.
   - Fold `results/w4/cc_folds.parquet`; fold_du_an_s42 cỡ 1.661 / 1.498 / 1.472 / 1.656 / 1.561.
   - Từ đây: không mở, không đọc nội dung, không chuyển file tập khóa; chỉ đọc cột `tap` của `df_scope_cc` / `cc_folds` để lọc phần CV.
   - Cờ quảng cáo lệch giữa hai phía: tập khóa 20,8%, phần CV 32,7% (toàn bộ 30,7%). Ghi nhận, không dựng lại (chọn theo nhóm dự án ngẫu nhiên, đúng thuật toán đã khai báo).

## 23/11/2026 (2): kết quả 2b; v7
255. **D-txt đạt quy tắc giữ** (điểm 218): ΔR² +0,0059 [+0,0036; +0,0089] so với v6 (s42). **v7 = cột V6 + mức giá khu vực + 32 cột PCA của vector văn bản đã che (`vietnamese-embedding`), `V6_PARAMS`.**
   - Dùng v7 cho tập kiểm tra cuối nhà đất ở tuần 6, không tinh chỉnh lại tham số.
   - Ở tuần 6: nhúng văn bản tập khóa bằng đúng luật che của `src/w4/w4_2b_che.py`; PCA khớp trên toàn phần CV rồi chiếu tập khóa (spec 2b, mục Giới hạn). v6 vẫn được chấm song song để so.
   - A-txt (PT): +0,0133 [+0,0100; +0,0170]. Phép đo che/chưa che và phân rã G*: `results_summary.md` mục AC6.
   - **Số phép thử: 26** (24 + D-txt + A-txt).
256. **Phép đo (ghi TRƯỚC KHI CHẠY), người dùng yêu cầu 23/11/2026:** hiệu phân rã sai số giữa/trong đơn vị của D-txt (v7) so với v6, kèm KTC theo cặp.
   - Dùng cùng 1.000 bộ trọng số bootstrap theo nhóm đơn vị như T11b, nên KTC tính theo cặp.
   - Báo: Δ phần giữa = G*/(NV)(v7) − G*/(NV)(v6); Δ phần trong = (T + J s²)/(NV)(v7) − (v6); Δ tỉ lệ phần giữa G*/Σr².
   - Trần cấp đơn vị của v7 = G*/(NV)(v7), như định nghĩa T5/T11b.
   - `src/w4/w4_2b_phan_ra_hieu.py` → `results/w4/w4_2b_phan_ra_hieu.csv`, `log_w4_2b_phan_ra_hieu.txt`. Không học mô hình, chỉ đọc dự đoán ngoài fold đã lưu.

## 23/11/2026 (3): regex chung cư bản 2 (ghi TRƯỚC KHI RÚT MẪU MỚI)
Người dùng chọn cách 1: sửa 8 đặc trưng một lần, chấm trên 50 tin mới.
257. **Sửa nhãn mẫu bản 1:** người dùng đọc chéo, chỉ ra `c159801` có "sở hữu lâu dài" ngay câu đầu mà LLM bỏ sót. Đã sửa `ph_lau_dai` = 1 trong `data/labels/w4/cc_nhan_regex_50.csv`. Precision của `ph_lau_dai` 0,87 → 0,91 (vẫn đạt).
   - Người dùng đọc 10 tin, chỉ thấy đúng lỗi này.
258. **Regex bản 2** (`src/w4/cc_regex_v2.py`; bản 1 giữ nguyên ở `src/w4/cc_regex.py`):
   - `ph_50nam`: "50 năm", loại khi trong ±45 ký tự có "người/khách hàng… nước ngoài".
   - `ph_hdmb`: "HĐMB/hợp đồng mua bán", loại khi ngay trước là "giá trị, vay, %, ký, thanh toán, đóng, thể hiện, trong", hoặc ngay sau là con số (lịch thanh toán).
   - `nt_day_du`: như bản 1, loại khi trong ±20–25 ký tự có "liền tường/dính tường", hoặc ngay trước là "tặng/gói".
   - `studio`, `duplex` (duplex/penthouse/thông tầng): loại khi đang liệt kê loại căn, tức ngay trước hoặc sau (≤ 18 ký tự, cách bằng dấu phẩy, "/", "-", "và", "+", "đến") có loại căn khác (studio, nPN, nBR, n phòng ngủ, penthouse, duplex, dual key, thông tầng, shophouse, villa).
   - `cho_thue`: chỉ "đang cho thuê / đang có khách (hợp đồng) thuê / sẵn hợp đồng (khách) thuê / hợp đồng thuê + số". Bỏ "dòng tiền".
   - `tang_so`:
     - "tầng/lầu (số) [:-] N(a)"; loại khi ngay sau là "tầng, hầm, nổi, block, tòa, thang, /số, -số, ,số, đến, tới", khi ngay trước là "thi công, xây dựng, bê tông, đổ, cất nóc, hoàn thiện", hoặc khi ngay trước là "từ, các, gồm, cao".
     - Không có thì lấy tầng từ mã căn dạng "c4-16-09", "b - 27 - 12".
     - Giữ N trong 1–60.
   - `tang_nhom`: từ `tang_so` (thấp ≤ 5, trung 6–14, cao ≥ 15). Không có số thì dùng "tầng trệt" (thấp), rồi "tầng cao/trung/thấp"; loại khi ngay trước là "nhiều, các, suất, quỹ, giỏ hàng, từ, những, còn".
259. **Chấm:**
   - 50 tin MỚI của phần CV (seed 44, bỏ 50 tin của mẫu bản 1). LLM gán nhãn mù 8 đặc trưng, commit nhãn TRƯỚC khi chấm.
   - Đặc trưng có precision ≥ 0,8 → giữ. < 0,8, hoặc regex không bắt tin nào trong mẫu (không đo được) → bỏ, không sửa lần hai.
   - Xuất 10 tin (seed 45) để người dùng đọc chéo.
   - **Bộ cuối** = 8 đặc trưng đạt ở bản 1 (view biển/sông/thành phố, sổ, lâu dài, nội thất cơ bản, căn góc, condotel) + đặc trưng bản 2 được giữ.
260. **Kết quả regex bản 2** (`results/w4/log_cc_regex_v2.txt`; nhãn commit d842381 trước khi chấm), 50 tin mới:
   - **Giữ:** `nt_day_du` (precision 0,88, recall 0,88).
   - **Bỏ:**
     - studio 0,43; duplex 0,50; tầng (số) 0,57; tầng (nhóm) 0,64;
     - 50 năm, HĐMB, đang cho thuê: regex không bắt tin nào trong mẫu, không đo được nên bỏ.
   - Không sửa lần hai.
   - **Bộ regex cuối (9):** view_bien, view_song, view_tp, ph_so, ph_lau_dai, nt_co_ban, can_goc, condotel (bản 1) + nt_day_du (bản 2). Lưu `data/interim/cc_regex_features.parquet`.

## 23/11/2026 (4): khai báo c0–c2 chung cư (ghi TRƯỚC KHI CHẠY)
261. **Dữ liệu và cách chạy:**
   - Chỉ phần CV của `df_scope_cc` (`tap == "cv"`, 7.848 tin), fold `fold_du_an_s42` (`results/w4/cc_folds.parquet`).
   - y = ln(giá/m², triệu đồng). LightGBM `PARAMS_V4`.
   - Không đọc gì của tập khóa ngoài cột `tap` để lọc.
262. **Cột:**
   - **c0 (cột gốc):** ln(diện tích), số phòng ngủ, số phòng tắm, hướng nhà, hướng ban công (biến phân loại), tháng đăng (`thang_idx` = số tháng kể từ 06/2025).
   - **c1:** c0 + 9 cột regex (điểm 260).
   - **c2:** c1 + mức giá khu vực trong fold:
     - Mã hóa mục tiêu cấp phường và cấp quận: trung bình y làm mượt về trung bình chung với trọng số n/(n + 20), kèm số tin.
     - Tin học nhận giá trị ngoài fold trong (5 fold trong, gom theo nhóm dự án, seed 42). Tin kiểm tra nhận giá trị tính trên toàn bộ tin học của fold.
     - Không có cấp dự án (kịch bản dự án chưa thấy).
   - Cờ `co_quang_cao` không là đầu vào.
263. **Phép so** (2 trong 6 phép của spec mục 6):
   - c1 − c0 (QĐ: regex chung cư), c2 − c1 (QĐ: mức giá khu vực).
   - ΔR² trên thang log, bootstrap theo cặp 1.000 lần, rút lại theo nhóm dự án, seed 42.
   - **Quy tắc:** KTC 95% của ΔR² nằm hẳn trên 0 → giữ thành phần. Cả hai thành phần rẻ, nên không cần ngưỡng 0,005 (PROTOCOL 7.2 (a)).
   - Báo kèm: R², MdAPE, RMSE thang log, phương sai của y, và đặt cạnh v0–v2 của nhà đất (s42).
   - Dự đoán ngoài fold lưu ở `results/w4/oof_cc/`. **Số phép thử 26 → 28** khi chạy.
264. **Kết quả c0–c2 chung cư** (`results/w4/cc_c0_c2.csv`, `log_cc_c0_c2.txt`):
   - Phần CV 7.848 tin, 140 nhóm dự án, phương sai y 0,172. KTC theo nhóm dự án.

   | Bậc | R² [KTC 95%] | MdAPE |
   |---|---|---|
   | c0 | −0,109 [−0,358; +0,027] | 26,5% |
   | c1 | −0,049 [−0,283; +0,077] | 24,6% |
   | c2 | +0,091 [−0,126; +0,201] | 20,0% |

   - c1 − c0 = +0,059 [−0,006; +0,132] → **không giữ** regex.
   - c2 − c1 = +0,140 [−0,056; +0,350] → **không giữ** mức giá khu vực.
   - Theo quy tắc điểm 263, cả hai thành phần đều không giữ. **Số phép thử 28.**
   - **Phép đo mô tả, ghi SAU khi chạy (không là phép thử):**
     - Mốc "trung bình y của phần học" có R² −0,019. c0 kém hơn mốc.
     - 5 dự án chiếm 41–49% tổng bình phương sai số nhưng chỉ 24–27% số tin: Times Square (giá/m² trung bình khoảng 153 triệu), The Legend (khoảng 130), Ori Garden (khoảng 33), Masteri Rivera, Sun Symphony.
     - Cách đọc: khi dự án chưa thấy, mức giá riêng của dự án quyết định phần lớn, và các cột của căn hộ không đoán được mức đó.
   - Nhà đất cùng kịch bản (s42): v0 0,052, v1 0,726, v2 0,791.
   - Phần vị trí (c3 trở đi, d1–d3) chờ file tọa độ dự án.
   - **Hệ quả cho các bậc sau:** spec ghi c3 = c2 + tọa độ. Vì c1 và c2 không được giữ, các bậc sau xây trên bậc cuối được giữ, tức c0. Ghi rõ điều này ở lần khai báo c3–c6, trước khi chạy.

## 24/11/2026: chung cư, tọa độ dự án TỰ ĐỘNG thay cho định vị tay (ghi TRƯỚC KHI TÍNH)
Người dùng chọn (A), 24/11/2026: định vị tay không khả thi, vì OSM trên máy chỉ có tên cho 724 trong 54.894 khối công trình, và phần lớn dự án mới chưa có.
265. **Nguồn tọa độ (b) mới thay cho "dự án định vị tay"** (điểm 231, 233). Ba bậc, áp cho mọi dự án có tên trong `df_scope_cc` (gồm dự án < 10 tin):
   - **Bậc 1, tên dự án có trong OSM trên máy:**
     - Phần tử OSM có tên (khối công trình, khu đất, điểm) khớp tên dự án theo luật ứng viên của công cụ định vị (`src/w4/cc_dinh_vi_cong_cu.py`, commit ade297a):
       - điểm giống tên = 1,0, tức chuỗi con với phần ngắn ≥ 7 ký tự và không chỉ gồm từ chung chung;
       - nằm trong 6 km quanh tâm gợi ý.
     - Tọa độ: tâm khung bao của phần tử, hoặc tọa độ điểm. Nhiều phần tử khớp và cách nhau ≤ 1 km thì lấy trung bình; cách nhau > 1 km thì lấy phần tử gần tâm gợi ý nhất.
     - Kiểm từng cặp trước khi dùng (điểm 268).
   - **Bậc 2, giao lộ nhắc trong tin:**
     - Giao lộ của hai đường cùng được nhắc trong một tin, tính như mục "mốc" của công cụ (`src/w4/cc_moc_tin.py`, commit 87aa22e): so khớp có dấu, gộp tên đường, bỏ tên hành chính và tên quá phổ biến, đường trong 3 km quanh tâm gợi ý.
     - Chọn giao lộ có **nhiều tin nhắc cả hai đường nhất**; hòa thì lấy giao lộ gần tâm gợi ý.
     - Cần ≥ 3 tin nhắc cả hai đường.
     - **Mơ hồ** (tin của cùng dự án nhắc những giao lộ khác nhau): nếu giao lộ thứ hai có số tin ≥ 50% của giao lộ đầu **và** cách giao lộ đầu > 1 km thì không dùng bậc 2, xuống bậc 3.
   - **Bậc 3, cấp đường/phường** (như nguồn (a)): dự án không qua bậc 1, bậc 2 thì mỗi tin giữ tọa độ (a) của chính nó.
   - **Tâm gợi ý của dự án:** tâm đoạn đường (đường phổ biến nhất × phường phổ biến nhất) nếu có trong `units_geom_p1`; không thì tâm phường.
266. **Văn bản dùng cho bậc 2** = tiêu đề + mô tả của **mọi tin của dự án trong `df_scope_cc`, kể cả tập khóa**, cộng tin căn hộ bị loại trước khử trùng lặp.
   - Người dùng cho phép (điều kiện 2): áp **cùng một quy tắc tự động**, không đọc tay, không dùng giá hay sai số.
   - Mã chỉ đếm số lần nhắc tên đường; không in, không lưu văn bản tin tập khóa.
   - Công cụ định vị (phần hiển thị cho người) vẫn chỉ đọc văn bản phần CV, như cũ.
267. **Nguồn (a) cho từng tin** (như nhà đất, `src/w2/p1_unit_xy.py`):
   - (khóa đường | phường) có trong `units_geom_p1` → trung bình các điểm của đơn vị (`unit_points_p1.gpkg`, UTM 49N);
   - không có → trung bình phường, trọng số số tin của đơn vị.
   - Nguồn (b): tin thuộc dự án bậc 1 hoặc 2 nhận tọa độ dự án; còn lại giữ (a).
268. **Kiểm từng cặp bậc 1** (LLM, chỉ xem tên, loại phần tử, khoảng cách; không xem giá). Cặp **nghi ngờ → hạ xuống bậc 2**:
   - phần tử chỉ là cơ sở kinh doanh mang tên dự án (quán cà phê, cửa hàng, văn phòng bán hàng…);
   - phần tử cách tâm gợi ý > 2 km;
   - tên khớp nhưng có dấu hiệu là dự án khác (khác tòa, khác giai đoạn).
   - Nhãn và lý do lưu ở `data/labels/w4/cc_kiem_bac1.csv`.
269. **Thang c3–c6 xây trên c0** (người dùng quyết; c1, c2 không được giữ ở điểm 264):
   - c3 = c0 + tọa độ (b) (x, y UTM);
   - c4 = c3 + 53 cột OSM tính tại tọa độ (b);
   - c5 = c4 + 55 cột ảnh Sentinel-2 tại tọa độ (b);
   - c6 = c4 với `V6_PARAMS`.
   - Phép so: c3 − c0, c4 − c3, c6 − c4 (QĐ); c5 − c4 (PT).
   - d1 = c3(b) − c3(a), d2 = c4(b) − c4(a) (QĐ); d3 = c5(b) − c5(a) (PT). So trên E = tin phần CV thuộc dự án bậc 1 hoặc 2.
   - Quy tắc như điểm 233.
270. **Độ nhạy thay điểm 253** (không còn mức "chắc/tương đối"): d1–d3 chỉ trên tin thuộc dự án **bậc 1**. Báo kèm, không đổi quy tắc, không tính phép thử.
271. **Điểm dừng:** trước khi tính OSM, ảnh và chạy c3–c6, d1–d3, báo người dùng số dự án và số tin mỗi bậc, và khoảng cách giữa tọa độ (b) và (a) của từng tin (trung vị, p90).
   - **Giới hạn ghi vào spec và báo cáo:** tọa độ dự án là tự động, gần đúng. Bậc 2 lệch tòa thật khoảng vài chục đến vài trăm mét. Nếu d1–d3 không cải thiện, chưa loại được khả năng tọa độ chính xác sẽ giúp.
272. **Kết quả tọa độ tự động** (`results/w4/log_cc_toa_do.txt`, `cc_toa_do_du_an.csv`; kiểm cặp bậc 1 ở `data/labels/w4/cc_kiem_bac1.csv`):
   - Kiểm cặp bậc 1: giữ 26/40 cặp. 7/25 dự án bị hạ xuống bậc 2 (cách > 2 km, quán cà phê trùng tên, tên dự án chỉ là tên phường…).
   - Bậc 1: 18 dự án, 2.803 tin (29,7%). Bậc 2: 28 dự án, 4.404 tin (46,6%). Bậc 3: 39 dự án + 599 tin không có dự án, 2.242 tin (23,7%).
   - 5 dự án bậc 2 bị loại vì mơ hồ, xuống bậc 3: Meridian, SAM Towers, Star Tower, Sun Symphony, Vista.
   - Khoảng cách (b) − (a) theo tin: bậc 1 trung vị 499 m, p90 5.171 m; bậc 2 trung vị 764 m, p90 1.317 m.
   - p90 lớn ở bậc 1 do các tin có cột dự án, đường, phường gắn nhầm. Ví dụ tin Masteri Rivera mang đường, phường của dự án khác, nên tọa độ (a) của chính tin đó sai.
   - **Dừng chờ người dùng xem số** (điểm 271) trước khi tính OSM, ảnh tại tọa độ (b) và chạy c3–c6, d1–d3.

## 24/11/2026 (2): người dùng duyệt bảng bậc tọa độ; khai báo đặc trưng tại tọa độ dự án, c3–c6, d1–d3 (ghi TRƯỚC KHI TÍNH)
273. **Người dùng đồng ý bảng ba bậc** (điểm 272) và cho chạy: tính OSM, ảnh tại tọa độ (b), chạy c3–c6 (nền c0) và d1–d3, kèm độ nhạy chỉ bậc 1, cộng một phép đo mới (điểm 278).
274. **Đặc trưng nguồn (a) cho từng tin** (không tính mới, dùng đúng bảng của nhà đất):
   - Tọa độ: `xa`, `ya` của `data/interim/cc_toa_do.parquet`.
   - OSM (53 cột `OSM_P1`): tin có (khóa đường | phường) trong `osm_features_unit_p1` → dòng của đơn vị đó, `dac_trung_muc_phuong` = 0; không có → dòng phường của `osm_features_ward_p1`, `dac_trung_muc_phuong` = 1.
   - Ảnh (55 cột `SAT_P1`): bảng cấp đơn vị lấy từ `listing_sat_p1` (mỗi đơn vị một dòng); cấp phường = trung bình các đơn vị của phường, trọng số số tin (như `src/w2/p1_sat_features.py`). Kiểm: trung bình phường tính lại khớp giá trị của tin nhà đất mức phường.
275. **Đặc trưng nguồn (b) tại điểm dự án** (tin thuộc dự án bậc 1, 2; tin bậc 3 giữ nguồn (a)):
   - 46 cột OSM mức điểm (tiện ích, khoảng cách, mật độ đường, công trình, sử dụng đất): chép đúng mã và tham số của `src/w2/p1_osm_features.py`, chỉ đổi điểm đầu vào.
     - **Kiểm chép mã:** tính lại bằng mã chép tại các điểm 250 m của 20 đơn vị nhà đất (seed 42), so với bộ nhớ đệm `cache/w2/osm_unit_cache_p1.parquet`. Lệch thì dừng.
   - Cột gộp: `*_min` = giá trị tại điểm; `*_dolech` = 0 (một điểm, như đơn vị một điểm của nhà đất).
   - `cap_duong`: cấp (bảng `RANK` của script) của đoạn đường OSM có tên gần điểm nhất.
   - `chieu_dai_don_vi_m`, `so_diem`: **giữ như nguồn (a) của tin**. Hai cột này mô tả cách lấy mẫu dọc đường, không phải vị trí; giữ nguyên để (a) và (b) chỉ khác ở vị trí.
   - `dt_phuong_km2`, `mat_do_dan_so`: của phường chứa điểm (b) (phường gần nhất nếu điểm nằm ngoài mọi phường). `dac_trung_muc_phuong` = 0.
   - Ảnh: 23 chỉ số tại điểm (cùng mã); embedding SSL4EO cửa sổ 2,24 km tại điểm (cùng encoder, cùng cách cắt); 32 PCA = chiếu bằng PCA của `p1_sat_features.py`.
     - PCA không được lưu, nên khớp lại đúng như script: cùng ma trận embedding (bộ nhớ đệm `cache/w2/emb_ssl4eo_224_p1.npz`, thứ tự điểm của `unit_points_p1.gpkg`), `PCA(32, whiten, seed 42)`.
     - **Kiểm:** trung bình PCA theo đơn vị tính lại phải khớp `listing_sat_p1` (sai lệch ≤ 1e-4). Lệch thì dừng.
     - Kiểm encoder: tính lại 8 điểm cũ, so với bộ nhớ đệm.
276. **Thang và phép so** (như điểm 269, cùng `fold_du_an_s42`, phần CV 7.848 tin, LightGBM seed 42):
   - c3 = c0 + (x, y)(b); c4 = c3 + OSM(b); c5 = c4 + ảnh(b) (`PARAMS_V4`); c6 = c4 với `V6_PARAMS`.
   - c3(a), c4(a), c5(a): cùng cột, nguồn (a).
   - ΔR² trên toàn phần CV cho c3 − c0, c4 − c3, c5 − c4, c6 − c4; bootstrap theo cặp, theo nhóm dự án, 1.000 lần, cùng bộ trọng số của `cc_mo_hinh.py` (multinomial, seed 42).
   - d1–d3 trên E = tin phần CV thuộc dự án bậc 1 hoặc 2 (6.408 tin), bootstrap theo cặp, theo nhóm dự án, chỉ trên E.
   - **Quy tắc (không đổi so với điểm 233, 269):** c3 − c0, c4 − c3, c5 − c4 và d1–d3 cần KTC 95% nằm hẳn trên 0 **và** ΔR² ≥ 0,005. Tọa độ nay là tự động, nhưng giữ ngưỡng đã khai báo. c6 − c4 chỉ cần KTC trên 0.
   - **Bậc cuối chung cư** (cho danh sách chấm tuần 6): đi theo chuỗi c0 → c3 → c4 → c6, dừng ở bước đầu tiên không được giữ. c5 là PT, không vào chuỗi. Bậc cuối dùng nguồn (b) nếu d2 kết luận "giúp"; ngược lại báo cả hai và dùng (b), vì (b) là bản đã duyệt cho thang (điểm 269).
277. **Độ nhạy (điểm 270):** d1–d3 chỉ trên tin phần CV thuộc dự án bậc 1 (2.713 tin), cùng mô hình. Báo kèm, không tính phép thử.
278. **Phép đo mới, người dùng yêu cầu: dự án có tin ghi nhầm đường/phường** (không tính phép thử, không đổi quy tắc):
   - Tin phần CV thuộc dự án bậc 1, 2 được coi là **lệch vị trí** khi:
     - (a) ở cấp đường và điểm (a) cách điểm (b) > 2 km; hoặc
     - (a) chỉ ở mức phường và điểm (b) nằm ngoài ranh phường ghi trong tin quá 500 m.
   - Dự án **có tin ghi nhầm** = ≥ 10% số tin phần CV của dự án bị lệch vị trí. Chỉ dùng tọa độ, tên đường, phường; không dùng giá hay sai số.
   - Báo d1–d3 trên E bỏ các dự án này (cùng mô hình, cùng cách bootstrap), cùng danh sách dự án, số tin bị bỏ, và Masteri Rivera có bị gắn cờ không.
279. **Báo kèm (mô tả, theo spec mục 6b):**
   - ΔR² trên toàn phần CV và ΔMdAPE của d1–d3.
   - ΔR² trên E tách hai nhóm: (a) cấp đường và (a) mức phường.
   - Phân rã sai số giữa/trong đơn vị (G*, như T11b, đơn vị = `don_vi`: dự án hoặc đường × phường; bootstrap theo nhóm dự án) cho c0 và bậc cuối.
280. **Số phép thử:** c3 − c0, c4 − c3, c6 − c4, d1, d2 (QĐ), c5 − c4, d3 (PT): 7 phép, tổng 28 → **35**.
281. **v7 là mô hình cuối nhà đất** (người dùng, 24/11/2026): chấp nhận kết luận của phép đo che/chưa che (điểm 256 và `results_summary.md` mục AB), tức không lộ nhãn qua con số. v7 = cột V6 + mức giá khu vực + 32 cột PCA của vector văn bản đã che, `V6_PARAMS` (điểm 255).

## 24/11/2026 (3): duyệt spec TP. HCM bản 2 (ghi TRƯỚC KHI CHẠY)
282. **Người dùng duyệt `docs/w4/SPEC_HCM.md`** kèm sửa đổi (a)–(d); spec đã cập nhật thành bản 2.
283. **(a) Mục đích:** không kiểm phần vị trí. Kết quả chính:
   - (i) phân rã G* của h2p (và h7 nếu có), đặt cạnh Đà Nẵng (77% trong đơn vị);
   - (ii) mức mất của mức giá khu vực ở kịch bản phường chưa thấy: R²(chính) − R²(phường chưa thấy) của h1, h2, đặt cạnh v1, v2 Đà Nẵng (phép đo);
   - (iii) h7 nếu kịp.
284. **(b) Kịch bản phường chưa thấy:** chỉ h1, h2 (`PARAMS_V4`). h2 − h1 ở kịch bản này là PT. Bỏ h2p, h7.
   - **Số phép thử TP. HCM:** h2 − h1, h2p − h2 (QĐ), h2 − h1 phường chưa thấy (PT) = 3; thêm h7 − h2p (QĐ) nếu chạy. Tổng 35 → 38 (39 nếu có h7).
285. **(c) Đọc chéo:**
   - LLM đọc mẫu (a) 30 nhóm trùng lặp và mẫu (b) 30 cặp tên đường.
   - Chỉ dừng chờ người dùng đọc chéo khi (a) có ≥ 4/30 "khác tài sản" hoặc (b) có ≥ 2/30 sai.
   - Ngưỡng dừng để sửa luật giữ như spec: > 6/30 và > 3/30.
   - Bỏ đọc chéo regex. Bỏ phần người dùng đọc lại ở cổng (d) của h7: chỉ dùng cổng tự động và 50 tin LLM đọc.
286. **(d) h7:** chỉ nhúng qua đêm, khi tập khóa đã dựng và máy rảnh. Nếu h7 thành bậc cuối, kế hoạch chấm tuần 6 ghi thời gian nhúng tập khóa (khoảng 46 nghìn tin).
287. **Thứ tự:** làm theo mục 0 của spec, không chờ người dùng, trừ hai điểm dừng:
   - các điểm dừng của đọc chéo ở (c);
   - giá/m² chạm trần 1.500 triệu ở > 0,5% số tin.
   - Trước khi học mô hình TP. HCM: khai báo cột, h0–h2p, kịch bản phường chưa thấy và phân rã vào nhật ký này, rồi commit.

## 24/11/2026 (4): kết quả c3–c6, d1–d3 chung cư (khai báo ở điểm 273–280)
288. **Đặc trưng vị trí** (`src/w4/cc_dac_trung_vi_tri.py`, `results/w4/log_cc_dac_trung_vi_tri.txt`):
   - Mọi phép kiểm chép mã khớp tuyệt đối (sai lệch 0): OSM 20 đơn vị, chỉ số ảnh 50 điểm, encoder 8 điểm, PCA khớp lại so với `listing_sat_p1`, ảnh mức phường.
   - **Đính chính điểm 275:** số cột OSM mức điểm là **39**, không phải 46. Tổng vẫn 53 cột: 39 + 6 `*_min` + 2 `*_dolech` + 6 cột còn lại.
   - 46 điểm dự án; 7.207 tin dùng điểm dự án.
   - Ghi chú: `cap_duong` theo đường gần nhất đôi khi rơi vào cầu (Cầu Sông Hàn, Cầu Trần Thị Lý), là cấp cao. Đúng quy tắc khai báo, không sửa.
   - **Điểm 278:** 594/6.408 tin lệch vị trí. 5/36 dự án có tin ghi nhầm (1.373 tin phần CV): Sun Costa Residence 65%, Capital Square 45%, Masteri Rivera 42%, Novotel Premier Han River 20%, Dream Home 11%.
289. **Thang c3–c6** (`src/w4/cc_mo_hinh_vi_tri.py`, `results/w4/cc_c3_c6.csv`, `log_cc_c3_d3.txt`; c0 chạy lại khớp dự đoán đã lưu):
   - c3 − c0 (tọa độ) = **+0,307 [+0,075; +0,506] → GIỮ**. c3: R² 0,198, MdAPE 18,6%.
   - c4 − c3 (OSM) = −0,130 [−0,384; +0,107] → không giữ.
   - c5 − c4 (ảnh, PT) = −0,127 [−0,318; +0,035] → không phân biệt được với 0.
   - c6 − c4 (tham số v6) = +0,002 [−0,074; +0,095] → không giữ.
   - **Bậc cuối chung cư = c3 (c0 + tọa độ (b))**, theo chuỗi ở điểm 276.
290. **d1–d3 trên E** (6.408 tin, 36 dự án), `results/w4/cc_d1_d3.csv`:
   - d1 = +0,005 [−0,172; +0,150]; d2 = −0,147 [−0,531; +0,180] (QĐ); d3 = −0,212 [−0,624; +0,101] (PT).
   - Cả ba "không phân biệt được với vị trí cấp đường/phường". **Kết luận chung (theo d2): tọa độ dự án tự động không phân biệt được với vị trí cấp đường/phường.**
   - Độ nhạy chỉ bậc 1 (2.713 tin, 16 dự án): d1 −0,005 [−0,193; +0,149]; d2 −0,222 [−0,693; −0,042] (làm kém); d3 −0,317 [−1,133; +0,003].
   - Bỏ 5 dự án ghi nhầm (phép đo; 5.035 tin, 31 dự án): d1 −0,036 [−0,222; +0,106]; d2 −0,134 [−0,635; +0,184]. Không có mức tăng nào trước khi bỏ, và cũng không có sau khi bỏ.
   - **Số phép thử 28 → 35.**
291. **Cách đọc (ghi SAU khi chạy, không là phép thử):**
   - Tọa độ giúp so với không có vị trí (c3 − c0), nhưng (a) cấp đường/phường cũng làm được như vậy (c3(a) R² 0,218 so với c3(b) 0,198).
   - Thêm OSM hay ảnh tại **một điểm cho mỗi dự án** làm kém, nhất là ở bậc 1. Giải thích có thể: chỉ có khoảng 36 dự án, mỗi dự án một vector OSM riêng, nên cây học thuộc mức giá từng dự án qua vector đó, rồi đoán sai cho dự án chưa thấy. Nguồn (a) lấy trung bình nhiều điểm dọc đường nên ít "mang tên dự án" hơn. Chưa kiểm giải thích này.
   - KTC rất rộng (36–140 nhóm). Giới hạn ở điểm 271 vẫn áp dụng.

## 24/11/2026 (5): TP. HCM, phễu, kiểm tay, tập kiểm tra cuối (theo spec bản 2)
292. **Phễu** (`src/w4/hcm_pham_vi.py`, `results/w4/hcm_pheu.csv`, `log_hcm_pham_vi.txt`):
   - Số tin qua từng bước: 1.357.526 (toàn bộ) → 1.357.391 (bỏ tin cho thuê) → 1.077.497 (nhà đất) → 1.013.963 (có giá, diện tích) → 633.543 (có đường, phường, quận; mất 37,5%) → 632.922 (ngưỡng giá/m²) → khử trùng lặp → **306.567 tin** (nhà 276.100, đất 30.467).
   - **Điểm dừng giá/m² không chạm:** 544 tin trên 1.500 triệu/m², bằng 0,086% (< 0,5%).
   - Bước 6 chỉ gắn cờ, đúng spec: 4.142/576.711 tin nhà (0,72%) nghi ghi diện tích sàn. **Khác Đà Nẵng:** Đà Nẵng loại 202 tin ở bước này.
   - Khử trùng lặp luật A với khóa có quận: loại 51,6%; nhóm lớn nhất 558 tin. Nếu khóa không có quận thì còn 306.313 tin.
   - Phương sai y (toàn df_scope_hcm) 0,5734.
   - Có 22 quận, 272 phường (quận|phường), 10.335 đơn vị. Đơn vị ≥ 10 tin chứa 94,0% số tin. 48,2% số tin có tên phường trùng tên ở quận khác.
293. **Kiểm tay** (LLM đọc; nhãn ở `data/labels/w4/hcm_nhan_mau_a.csv`, `hcm_nhan_mau_b.csv`; nội dung tin ở `cache/w4/hcm/`):
   - (a) 30 nhóm trùng lặp: 26 cùng tài sản, **0 khác tài sản**, 4 không rõ (khu phân lô nhà giống nhau, giỏ hàng biệt thự…).
   - (b) 30 cặp tên đường → khóa: **30/30 đúng**. `norm_key` đổi "Liên Khu 2-6" thành "lien khu 2 thang 6" (quy tắc ngày tháng); khóa này không gộp với tên nào khác.
   - Cả hai dưới ngưỡng dừng đọc chéo (điểm 285), nên đi tiếp, không chờ người dùng.
294. **Nhóm, tập khóa, fold** (`src/w4/hcm_nhom_khoa.py`, `results/w4/log_hcm_nhom_khoa.txt`):
   - Nhóm: 10.046 nhóm đơn vị (nhóm lớn nhất 2.561 tin); không nhóm nào trải hai phường.
   - Tin được bảo vệ: 130 id đã in ra để đọc, quy về 35 tin, 33 nhóm đơn vị; không vào tập khóa.
   - **Đã dựng và KHÓA tập kiểm tra cuối TP. HCM:** `data/lockbox/hcm_nha_dat_lockbox_ids.csv`, **md5 457318288feb15a3aabc756151cf30e5**.
     - 50.213 tin (16,4%), 3.542 nhóm đơn vị. Phần CV 256.354 tin.
     - Tỉ lệ nhà 90,2%, so với 90,1% của toàn bộ. Theo tháng lệch tối đa 0,48 điểm %. Theo quận 11,1% (Nhà Bè) đến 17,6%.
     - Quy tắc như tập khóa Đà Nẵng: không mở, không đọc nội dung, không chuyển.
   - 230 nhóm tài sản (468 tin) có tin ở cả hai phía, nối qua khóa (ii) khác phường, như Đà Nẵng.
   - Fold: `fold_don_vi_s42`…`s46`, `fold_phuong`. Assert đạt.
   - md5 (file không vào git): `df_scope_hcm.parquet` c18fb9113d351f5d112512bf0dfa9d46; `hcm_folds.parquet` f3e87eb6a0c77d306f5e0e181408b33f; `hcm_groups.parquet` be3bb4b186dbf43f19e2c4394b5be3a8.

## 24/11/2026 (6): TP. HCM, đo regex trên 50 tin; sửa một lần hai cờ (ghi TRƯỚC KHI RÚT MẪU MỚI)
295. **Kết quả chấm regex bản 1** (`src/w4/hcm_regex_cham.py`, `results/w4/hcm_regex_cham.csv`):
   - Nhãn mù của LLM ở `data/labels/w4/hcm_regex_nhan50.csv`, commit 24f1024 trước khi chấm.
   - Mẫu 50 tin phần CV, seed 42, ngoài tin được bảo vệ: 49 tin nhà, 1 tin đất.
   - Số đo, độ đọc đúng: mặt tiền 41/41, độ rộng đường 21/21, số tầng (không lửng) 36/40 = 0,90, phòng ngủ 25/25, phòng WC 20/20. Đều đạt.
   - Cờ: 12 cờ đạt precision ≥ 0,8. `co_toa_can_ho` không có tin regex = 1 nên không chấm được; giữ, như Đà Nẵng.
   - **Không đạt:**
     - `co_mat_tien` 16/24 = 0,67. Ở TP. HCM, "mặt tiền 4m" thường chỉ bề ngang. "Ra/cách mặt tiền" và "mặt tiền hẻm" cũng bị bắt.
     - `co_khu_do_thi` 0/5: "khu dân cư sầm uất/ổn định" là lời chung chung, và một lần nhắc khu lân cận ("gần công viên KDC Nam Long").
296. **Sửa một lần** (`src/w4/hcm_regex_v2.py`; không sửa `src/lib/regex_extract.py`, nên Đà Nẵng giữ nguyên):
   - `co_mat_tien` bỏ các lần nhắc sau:
     - theo sau là số đo ("mặt tiền 4m", "mặt tiền rộng 4,2m"), hoặc "hẻm/kiệt/ngõ/khu/nội bộ";
     - đứng sau "ra/cách/sát/gần/bước/tới/đến/vô/vào/từ".
   - `co_khu_do_thi` chỉ giữ "khu đô thị", "kđt", "kdc" và "(trong|thuộc|tại|nằm trong) khu dân cư". Bỏ lần nhắc đứng sau "gần/cạnh/sát/kế/đối diện/giáp/cách/ngay/công viên".
   - **Chấm lại** trên 50 tin phần CV mới (seed 43, ngoài 50 tin đầu và tin được bảo vệ). LLM gán nhãn mù chỉ cho hai cờ này, commit nhãn trước khi chấm.
   - Precision ≥ 0,8 thì dùng bản 2 trong h2. Không đạt thì **bỏ cờ** khỏi h2 (đối số `BO` của `src/w4/hcm_mo_hinh.py`).

297. **Chấm lại bản 2 trên 50 tin mới** (seed 43; nhãn mù commit trước khi chấm; `results/w4/hcm_regex_cham_b.csv`):
   - `co_mat_tien`: bản 2 đúng 13/19 = 0,68 (bản 1 trên cùng mẫu 0,48). Bỏ sót 0/13. Đọc thừa: "mặt tiền rộng 4,3m" ở cuối câu, "sau căn mặt tiền", "2 mặt tiền" của nhà trong hẻm…
   - `co_khu_do_thi`: bản 2 đúng 1/3 = 0,33 (bản 1 trên cùng mẫu 0,11). Đọc thừa: "KDC hiện hữu" và một lần nhắc KDC lân cận.
   - **Cả hai vẫn < 0,8 → bỏ khỏi h2** (điểm 296). Bản 1 của hai cờ cũng không dùng.
   - Ghi chú: ở Đà Nẵng hai cờ này vẫn là đầu vào của v2–v7. Đây là khác biệt giữa h2 và v2.

## 24/11/2026 (7): TP. HCM, khai báo mô hình h0–h2p, kịch bản phường chưa thấy, phân rã (ghi TRƯỚC KHI HỌC MÔ HÌNH)
298. **Dữ liệu và cách chạy:**
   - Chỉ phần CV của `df_scope_hcm` (`results/w4/hcm_folds.parquet`, `tap == "cv"`). y = ln(giá/m², triệu đồng). LightGBM seed 42.
   - Mức giá khu vực trong fold: `LocationEncoder` của `src/lib/eval_lib.py` (quận → phường → đơn vị, mức tích lũy, làm mượt như Đà Nẵng), với quận = `quan`, phường = quận|phường, đơn vị = `don_vi` (đường|quận|phường).
     - Tin học nhận giá trị ngoài fold trong: 5 fold trong theo GroupKFold, gom theo nhóm đơn vị ở kịch bản chính, theo phường ở kịch bản phường chưa thấy (như `location_features_p1`), seed 42.
   - Cột (tên như `src/lib/features.py`, đặc trưng từ `data/interim/hcm_tab_features.parquet`):
     - h0 = `V0`: hồi quy tuyến tính ln(diện tích) × loại hình (như v0).
     - h1 = `V1` (cột gốc đã làm sạch + loại hình + tháng) + mức giá khu vực, `PARAMS_V4`.
     - h2 = `V2` (cột hợp nhất gốc → regex + `FLAGS_P1` + loại hình, hướng, tháng) + mức giá khu vực, `PARAMS_V4`. Theo điểm 297, h2 **bỏ `co_mat_tien` và `co_khu_do_thi`** (chạy `python src/w4/hcm_mo_hinh.py co_mat_tien,co_khu_do_thi`).
     - h2p = cột của h2, `V6_PARAMS` (không tìm tham số).
   - Cờ chất lượng (`gia_m2_bien`, `nhieu_so_m2`, `nghi_dt_san`) không là đầu vào.
299. **Phép so và quy tắc:**
   - Kịch bản chính `fold_don_vi_s42`: h2 − h1 (QĐ), h2p − h2 (QĐ). Bootstrap theo cặp 1.000 lần, rút theo nhóm đơn vị, seed 42 (`bootstrap_r2`). Quy tắc: KTC 95% của ΔR² nằm hẳn trên 0 → giữ (cả hai thành phần rẻ, không cần ngưỡng 0,005). h1 − h0: mô tả.
   - Kịch bản phường chưa thấy `fold_phuong`: chỉ h1, h2. h2 − h1 là PT, bootstrap theo phường.
   - **Mức mất (phép đo):** R²(chính) − R²(phường chưa thấy) của h1 và h2, đặt cạnh v1 (0,726 → 0,222) và v2 (0,791 → 0,362) của Đà Nẵng.
   - **Phân rã G*** (định nghĩa T11b, đơn vị = `don_vi`, bootstrap theo nhóm đơn vị, 1.000 lần, seed 42) cho h2p ở kịch bản chính; đặt cạnh v6 Đà Nẵng (phần giữa 22,7%).
   - Báo kèm R², MdAPE, RMSE thang log, phương sai y; đặt cạnh v0, v1, v2, v6 Đà Nẵng (s42).
   - **Bậc cuối TP. HCM** (cho danh sách chấm tuần 6): theo chuỗi h1 → h2 → h2p, dừng ở bước đầu tiên không giữ; h7 khai báo riêng khi nhúng xong.
   - Dự đoán ngoài fold ở `results/w4/oof_hcm/`. **Số phép thử 35 → 38.**

## 24/11/2026 (8): kết quả TP. HCM h0–h2p (khai báo ở điểm 298–299)
300. **Kết quả** (`src/w4/hcm_mo_hinh.py`, `results/w4/hcm_thang.csv`, `hcm_phan_ra.csv`, `log_hcm_mo_hinh.txt`):
   - Phần CV 256.354 tin, 6.504 nhóm đơn vị, 272 phường; phương sai y 0,569.
   - Kịch bản chính: h0 0,203; h1 0,710; h2 0,777; h2p 0,786 (MdAPE 16,8%).
   - h2 − h1 = **+0,067 [+0,061; +0,072] → GIỮ**. h2p − h2 = **+0,009 [+0,008; +0,010] → GIỮ**. **Bậc cuối TP. HCM = h2p.**
   - Phường chưa thấy (PT): h1 0,648, h2 0,728; h2 − h1 = +0,080 [+0,071; +0,092] → có đóng góp.
   - **Mức mất (phép đo):** h1 mất 0,062, h2 mất 0,049. Đà Nẵng: v1 mất 0,504, v2 mất 0,429.
   - **Phân rã G* của h2p:** 1 − R² 0,214 = giữa đơn vị 0,028 [0,024; 0,032] + trong đơn vị 0,187. **Phần giữa 13,0% [11,5; 14,5], phần trong 87,0%** (Đà Nẵng v6: 22,7% / 77%).
   - **Số phép thử 38.**
301. **Cách đọc (ghi SAU khi chạy, không là phép thử):**
   - Ở TP. HCM, bỏ một phường khỏi phần học gần như không làm hỏng mức giá khu vực. Mỗi quận có trung bình 12 phường, nên mức giá cấp quận vẫn sát. Đà Nẵng chỉ có 47 phường, và trong cùng quận giá chênh nhau nhiều (Mỹ An và Hòa Hải).
   - **Không so thẳng được phần giữa đơn vị:** h2p không có tọa độ, OSM hay văn bản; v6 Đà Nẵng có tọa độ và OSM. Đơn vị TP. HCM nhỏ hơn (đường|quận|phường, 6.740 đơn vị phần CV). Phần trong đơn vị chiếm đa số ở cả hai thành phố.

## 24/11/2026 (9): TP. HCM h7, che nhãn, cổng, khai báo (ghi TRƯỚC KHI NHÚNG VÀ CHẠY PHÉP THỬ)
302. **Che nhãn** (`src/w4/hcm_h7_che.py`, luật chép nguyên `src/w4/w4_2b_che.py`, đã kiểm bằng diff; `results/w4/log_hcm_h7_che.txt`):
   - Áp cho 256.354 văn bản phần CV.
   - Cổng tự động: (a) 0, (b) 0, (c') 0.
   - Cổng (c) đếm 6.378 văn bản (2,5%; Đà Nẵng 1.965, 4,5%). Các ví dụ in ra đều là chữ thường bị đếm nhầm: "giá đầu tư", "tăng giá rất cao, không…", tên riêng "Bùi Tư Toàn". Như Đà Nẵng, (c) chỉ đếm; cổng chặn là (c').
   - **Cổng (d) bản 2** (điểm 285): LLM đọc 50 tin (seed 42, `cache/w4/hcm/h7_doc_50.txt`), **0 tin lộ giá hay diện tích**.
     - Ghi chú: một tin viết "t.ỷ" (có chèn dấu chấm), nên đơn vị không bị che; con số đã che, không lộ giá trị.
303. **Nhúng** (`src/w4/hcm_h7_nhung.py`, chép nguyên cách nhúng của `w4_2b_nhung.py`):
   - `vietnamese-embedding`, pyvi, 256 token, CPU; lưu từng lô 1.000 văn bản ở `cache/w4/hcm/h7_nhung/`.
   - Bắt đầu tối 24/11/2026 lúc máy rảnh (CPU 14%), chạy qua đêm (điểm 286). Tập khóa TP. HCM đã dựng (điểm 294).
304. **Phép thử h7** (chạy sau khi nhúng xong):
   - h7 = cột h2p + 32 cột PCA của vector văn bản đã che, `V6_PARAMS`.
   - PCA 32 chiều (seed 42) khớp trong từng fold, **chỉ trên tin học**, như `w4_2b_phep_thu.py`.
   - Mức giá khu vực như h2p (điểm 298). Fold `fold_don_vi_s42`.
   - **h7 − h2p (QĐ):** bootstrap theo cặp 1.000 lần, theo nhóm đơn vị. Giữ khi KTC 95% nằm hẳn trên 0 **và** ΔR² ≥ 0,005 (thành phần tốn kém).
   - Báo kèm R², MdAPE và phân rã G* của h7, đặt cạnh h2p, v6 và v7 của Đà Nẵng.
   - Nếu h7 được giữ, h7 là bậc cuối TP. HCM. Kế hoạch chấm tuần 6 phải ghi thời gian nhúng tập khóa (50.213 tin).
   - **Số phép thử 38 → 39** khi chạy.

## 25/11/2026 (1): kết quả TP. HCM h7 − h2p (khai báo ở điểm 302–304)
305. **Kết quả** (`src/w4/hcm_h7_phep_thu.py`, `results/w4/hcm_h7.csv`, `hcm_h7_phan_ra.csv`, `log_hcm_h7.txt`; dự đoán ngoài fold `results/w4/oof_hcm/h7__fold_don_vi_s42.parquet`):
   - Nhúng xong 25/11/2026 lúc 08:52, tổng 786 phút (tách từ 1.370 giây; 8,1% văn bản bị cắt ở 256 token). Vector (256.354 × 768) ở `cache/w4/hcm/h7_vec_che.npy`.
   - Kiểm: h2p chạy lại bằng đường của script khớp dự đoán đã lưu, sai lệch lớn nhất 0. PCA 32 chiều giữ 64,5–64,6% phương sai ở cả 5 fold.
   - **h7 − h2p (QĐ):** R² 0,7858 → 0,8004; **ΔR² +0,0146 [+0,0132; +0,0161]**; MdAPE 16,80% → 16,54%. KTC nằm hẳn trên 0 và ΔR² ≥ 0,005 → **GIỮ. Bậc cuối TP. HCM = h7.**
   - **Phân rã G* của h7:** 1 − R² 0,1996 = giữa đơn vị 0,0249 + trong đơn vị 0,1747; **phần giữa 12,5% [11,0; 14,0]** (h2p: 0,0277 + 0,1865, 13,0%).
   - **Số phép thử 39.**
306. **Cách đọc (ghi SAU khi chạy, không là phép thử):**
   - Phần giảm 0,0146 của 1 − R² nằm chủ yếu ở phần trong đơn vị (0,0118, khoảng 81%); phần giữa đơn vị giảm 0,0028. Ở Đà Nẵng, v7 − v6 giảm 0,0059, chia gần đều (54% giữa, 46% trong; AC7). Đây là so điểm, không có KTC theo cặp cho hiệu phân rã ở TP. HCM (không khai báo).
   - Mức tăng ở TP. HCM (+0,015) lớn hơn Đà Nẵng (+0,006), có thể vì h2p không có tọa độ và OSM, nên văn bản còn nhiều thông tin vị trí chưa được dùng. Không so thẳng hai con số.
   - Theo điểm 304, kế hoạch chấm tuần 6 phải ghi thời gian nhúng 50.213 văn bản tập khóa. Theo tốc độ đo được đêm qua (khoảng 3 phút mỗi 1.000 văn bản, cộng tách từ), mất khoảng 2,5–3 giờ; danh sách chấm nháp đã ghi mức này.

## 25/11/2026 (2): chẩn đoán chung cư c0 (người dùng yêu cầu; PHÉP ĐO, không là phép thử; ghi TRƯỚC KHI CHẠY)
Lý do: c0 (−0,109) kém mốc "trung bình y của phần học" (−0,019), nên phải kiểm pipeline trước khi kết luận. Không đổi bậc cuối chung cư (c3) cho tới khi người dùng duyệt. Số phép thử giữ 39.
307. **Phạm vi chung:** chỉ phần CV của `df_scope_cc` (7.848 tin, 140 nhóm dự án); y = ln(giá/m², triệu đồng); c0, c3 = c3b (c0 + tọa độ dự án nguồn (b)), `PARAMS_V4` như `cc_mo_hinh_vi_tri.py`. KTC 95%: bootstrap 1.000 lần theo nhóm dự án, seed 42, cùng bộ trọng số như `cc_mo_hinh.py`; hiệu tính theo cặp. Script `src/w4/cc_chan_doan.py` → `results/w4/cc_chan_doan_*.csv`, `log_cc_chan_doan.txt`.
   - **D0 (kiểm đường ống):** y = ln(price_vnd / area / 10⁶) đúng từng tin; khoảng giá/m² và diện tích; không nhóm dự án nào nằm ở hai fold; id của dự đoán ngoài fold khớp phần CV; tính lại mốc trung bình (mỗi fold dự đoán bằng trung bình y của tin học).
   - **D1 (chia ngẫu nhiên theo nhóm tài sản):** `GroupKFold(5, shuffle=True, random_state=42)` theo `nhom_tai_san` trên phần CV. Chạy mốc trung bình, c0, c3. Báo R², MdAPE, c0 − mốc, c3 − c0.
   - **D2 (R² trong dự án):** trên nhóm dự án có ≥ 2 tin, trừ trung bình theo nhóm ở cả y và dự đoán: R²_trong = 1 − Σ(ỹ − p̃)²/Σỹ². Áp cho dự đoán ngoài fold đã lưu của c0, c3 (fold dự án) và c0 của D1. Báo kèm tỉ lệ phương sai y nằm trong dự án. Đặt cạnh (mô tả): R² trong đơn vị của v1, v6 nhà đất (s42, đơn vị `unit_cv`, nhóm ≥ 2 tin).
   - **D3 (mô hình đơn giản, fold dự án s42, cột c0):** (i) hồi quy tuyến tính chỉ ln(diện tích); (ii) hồi quy tuyến tính đủ cột c0: số phòng điền trung vị của tin học kèm cờ thiếu, hướng nhà và hướng ban công mã hóa one-hot (gồm "(trống)"), tháng là biến số; (iii) LightGBM nông: num_leaves 4, max_depth 2, min_child_samples 500, 200 cây, learning_rate 0,05, subsample 0,8, colsample 0,8, seed 42. Báo R² và hiệu so với mốc trung bình.
   - **D4 (nhãn và đặc trưng):**
     - (a) Bảng theo dự án có tên, ≥ 30 tin phần CV: số tin, tỉ lệ cờ quảng cáo, trung vị và p10/p90 của giá/m², trung vị diện tích và số phòng ngủ, sai số trung bình của c0, phần trăm tổng bình phương sai số. Hình hộp giá/m² theo dự án: `figures/fig_w4_cc_chan_doan_gia_du_an.png`.
     - (b) 5 dự án có tổng bình phương sai số c0 lớn nhất; rút 4 tin mỗi dự án (seed 42), tổng 20 tin, chỉ phần CV. LLM đọc và xếp mỗi tin vào: giá bán từng căn; giá đại diện hoặc "giá từ" (quảng cáo); giá sai (cho thuê, tổng nhiều căn, sai đơn vị); diện tích sai. Văn bản ở `cache/w4/chung_cu/cc_chan_doan_doc20.txt` (không vào git); nhãn `data/labels/w4/cc_chan_doan_doc20.csv`.
     - (c) Độ nhạy: chạy lại mốc, c0, c3 trên phần CV bỏ tin `co_quang_cao` = 1, giữ nguyên fold dự án s42. Báo kèm: dự đoán đã lưu của c0, c3 chỉ chấm trên tin không quảng cáo (không học lại).
   - **D5:** kết luận chẩn đoán, một trong ba: lỗi pipeline/dữ liệu; học thuộc dự án qua đặc trưng; chênh lệch giữa dự án thật sự không đoán được từ đặc trưng căn. Đề xuất sửa và có cần chạy lại c0–c6 hay không. Ghi SAU khi chạy.
   - **D6:** phương sai y của chung cư và nhà đất; R², MdAPE, RMSE thang log của mọi bậc hai phân khúc đặt cạnh nhau (chung cư fold dự án s42; nhà đất fold đơn vị s42, registry). Chỉ đọc số đã lưu.
308. **Kết quả chẩn đoán** (`src/w4/cc_chan_doan.py`, `results/w4/log_cc_chan_doan.txt`, `cc_chan_doan_bang.csv`, `cc_chan_doan_d2.csv`, `cc_chan_doan_d4_du_an.csv`, `cc_chan_doan_d6.csv`; hình `figures/fig_w4_cc_chan_doan_gia_du_an.png`; nhãn đọc tay `data/labels/w4/cc_chan_doan_doc20.csv`). KTC theo nhóm dự án.
   - **D0:** y khớp ln(price_vnd/area/10⁶), lệch 0; 0/140 nhóm dự án nằm ở hai fold; c0 chạy lại khớp dự đoán đã lưu, lệch 0. Mốc trung bình tính lại: R² −0,019 [−0,131; −0,001]. Giá/m² phần CV: p1 26,7, trung vị 69,2, p99 212,3 triệu, nhưng nhỏ nhất 0,7 và lớn nhất 999,9 triệu.
   - **D1 (chia ngẫu nhiên theo nhóm tài sản; 70/140 nhóm dự án có tin ở cả phần học và phần kiểm tra):** mốc −0,000; **c0 +0,286 [+0,122; +0,380]**, MdAPE 17,4%; **c3 +0,683 [+0,522; +0,783]**, MdAPE 8,7%. c0 − mốc +0,286 [+0,144; +0,400]; c3 − c0 +0,397 [+0,340; +0,491].
   - **D2 (R² trong dự án, 7.782 tin ở nhóm ≥ 2 tin; phương sai y trong dự án = 32,4% tổng):**
     - c0 fold dự án −0,472 [−0,771; −0,293]; c3 fold dự án −0,080 [−0,272; +0,009];
     - c0 chia ngẫu nhiên −0,300 [−0,524; −0,176]; c3 chia ngẫu nhiên +0,106 [+0,051; +0,166].
     - Nhà đất (trong đơn vị, 42.372 tin; phương sai trong đơn vị 22,3%): v1 +0,270, v6 +0,489, v7 +0,500.
   - **D3 (cột c0, fold dự án):**
     - tuyến tính chỉ ln diện tích −0,024 (− mốc −0,005 [−0,019; +0,004]);
     - tuyến tính đủ cột −0,045 (− mốc −0,026 [−0,091; +0,018]);
     - LightGBM nông −0,039 (− mốc −0,020 [−0,144; +0,065]);
     - c0 `PARAMS_V4` −0,109 (− mốc −0,090 [−0,310; +0,051]).
   - **D4a:** 32 dự án ≥ 30 tin; trung vị giá/m² theo dự án từ 34,4 (Ori Garden) đến 203,8 triệu.
     - 5 dự án có tổng bình phương sai số c0 lớn nhất: Times Square (10,8% SSE, 3,0% tin, sai số trung bình +0,70), Legend City (9,9%, +0,60), Masteri Rivera (7,7%, +0,17), Ori Garden (6,9%, −0,60), FPT Plaza 1 3 4 (5,7%, −0,36).
     - Với các tin đọc ở D4b, c0 đoán 43–101 triệu/m² (17/20 tin trong khoảng 60–83) cho cả 5 dự án, dù trung vị thật từ 34 đến 155.
   - **D4b (LLM đọc 20 tin của 5 dự án trên):**
     - 16 tin là giá bán từng căn cụ thể (mã căn, tầng, diện tích khớp); 4 tin là giá đại diện ("ra giỏ hàng", "booking", "chỉ từ 150 triệu/m²", "sắp mở bán").
     - 0 tin sai giá, 0 tin sai diện tích.
     - Cờ quảng cáo bắt 3/4 tin đại diện; bỏ sót "chỉ từ" khi không có chữ "giá" đứng trước.
     - Mức giá cực đoan của Times Square (khoảng 150 triệu/m²) và Ori Garden (khoảng 25–30 triệu/m²) là thật.
   - **D4c (bỏ tin quảng cáo, 5.284 tin, học lại):** mốc −0,010; c0 −0,141 (− mốc −0,132 [−0,375; +0,033]); c3 +0,191.
     - Dự đoán đã lưu, chỉ chấm trên tin không quảng cáo: mốc −0,014; c0 −0,089; c3 +0,198. Không đổi kết luận.
   - **Bổ sung sau khi chạy (phép đo, không khai báo trước):**
     - 22 tin (0,28%) có giá/m² ngoài [15; 400] triệu. Các tin cực đoan nhất đều là nhãn sai (ví dụ 54 triệu cho 76 m²; diện tích 999.999 m²).
     - 22 tin này chiếm 10,9% SSE của c0 và 12,5% SSE của mốc. Bỏ ra: mốc −0,022, c0 −0,133; không đổi kết luận.
   - **D6:**
     - Phương sai y: chung cư 0,172 (độ lệch chuẩn 0,415), nhà đất 0,524 (0,724). Chung cư chỉ bằng khoảng 1/3.
     - MdAPE: mốc chung cư 20,7%, mốc nhà đất 42,1%. c3 18,6% (RMSE log 0,371), nằm giữa v1 nhà đất (20,6%; 0,379) và v2 (17,2%; 0,331). v7: 13,4% (0,283).
309. **Kết luận chẩn đoán (ghi SAU khi chạy; chờ người dùng duyệt):**
   - **Không phải lỗi pipeline.** Nhãn, fold và đường chạy đều khớp (D0). Khi dự án đã thấy, cùng pipeline cho c0 0,286 và c3 0,683 (D1).
   - **Có học thuộc dự án qua đặc trưng, nhưng chỉ là phần nhỏ.**
     - c0 sâu kém mốc 0,09, còn mô hình đơn giản chỉ kém mốc 0,02–0,03 (KTC chứa 0).
     - R² trong dự án của c0 âm, kể cả khi dự án đã thấy (−0,30). Nghĩa là dự đoán của c0 thay đổi giữa các căn cùng dự án theo cách không khớp với giá: cây dùng tổ hợp diện tích, phòng, hướng, tháng làm "dấu vân tay" để đoán mức giá dự án.
   - **Nguyên nhân chính là chênh lệch giữa dự án, không đoán được từ đặc trưng căn.** 68% phương sai y nằm giữa các dự án; ngay cả hồi quy tuyến tính cũng không hơn mốc. Đọc tay xác nhận các mức giá cực đoan là thật.
   - **Lỗi dữ liệu nhỏ:** 22 tin giá/m² ngoài [15; 400] triệu là nhãn sai; luật lọc giá/m² của chung cư lỏng hơn nhà đất. Bỏ các tin này không đổi kết luận.
   - **Đề xuất:**
     - Không chạy lại c0–c6, không đổi bậc cuối (c3).
     - Ghi hai hạn chế: lọc giá/m² chung cư lỏng; cờ quảng cáo bỏ sót "chỉ từ".
     - Báo chung cư bằng MdAPE và RMSE thang log, không chỉ R². Phương sai y nhỏ và 68% nằm giữa dự án, nên R² thấp dù sai số % gần nhà đất v1–v2.
     - Tùy người dùng: ở tuần 6, báo kèm số liệu tập khóa chung cư khi bỏ tin ngoài [15; 400] triệu/m². Luật tự động, ghi trước, không đọc tay; chỉ mô tả.
     - Không dựng lại `df_scope_cc`: làm vậy phải dựng lại tập khóa và mọi bậc, ngay sát ngày mở.

## 25/11/2026 (3): người dùng duyệt chẩn đoán chung cư, spec 7a–7c, danh sách chấm bản 2 (ghi TRƯỚC KHI CHẠY 7a)
310. **Chung cư (người dùng chấp nhận chẩn đoán điểm 309):**
   - Giữ c3 là bậc cuối; không chạy lại c0–c6.
   - Báo chung cư bằng MdAPE và RMSE thang log, đặt cạnh R².
   - Phát hiện phải ghi rõ trong báo cáo: khi dự án đã có trong dữ liệu học, c3 đạt MdAPE 8,7% (R² 0,683); cái khó là dự án mới, vì 68% phương sai nằm giữa các dự án.
311. **Spec 7a–7c đã duyệt** (`docs/w4/SPEC_NHA_DAT_7ABC.md` bản 2; chép tóm tắt ở điểm 312–316; spec là bản đầy đủ).
   - **Nền:** v7 (cột `V6` + mức giá khu vực trong fold + 32 PCA văn bản đã che, `V6_PARAMS`; R² 0,8469).
   - **Bước 0:** v7 chạy lại bằng đường code mới phải khớp `results/w2/oof_p1/w4_2b_D_txt__fold_don_vi_s42.parquet`, lệch ≤ 1e-9; không khớp thì dừng.
   - Chỉ phần CV, `fold_don_vi_s42`. Bootstrap theo cặp 1.000 lần theo nhóm đơn vị, seed 42 (`bootstrap_p1`).
   - Dự đoán ngoài fold ở `results/w2/oof_p1/w4_7x_…`; ghi thêm dòng vào registry.
312. **7a (QĐ), điều chế đặc trưng = OSM + hướng nhà, MỘT phép thử; chỉ 7a-L, không tải:**
   - "Chợ": 4 cột `n_cho_sieu_thi_500m`, `n_cho_sieu_thi_1000m`, `kc_cho_m`, `kc_cho_m_min` → 8 cột:
     - `n_cho_*`, `kc_cho_m`, `kc_cho_m_min` chỉ gồm amenity = marketplace;
     - `n_sieu_thi_*`, `kc_sieu_thi_m`, `kc_sieu_thi_m_min` gồm shop ∈ {supermarket, mall, department_store};
     - cửa hàng tiện lợi chỉ còn trong `n_cua_hang_*`.
   - Khử trùng lặp tiện ích: node và way cùng tên (NFC, chữ thường, bỏ khoảng trắng thừa), cách nhau ≤ 50 m → một đối tượng, giữ way. Không tên thì không gộp. Áp cho mọi cột đếm và khoảng cách tính từ POI.
   - `n_poi_500m` mới: số đối tượng (sau khử trùng) thuộc ít nhất một trong 10 nhóm tiện ích, mỗi đối tượng đếm một lần. `n_poi_500m_dolech` tính lại theo định nghĩa mới.
   - Các cột OSM khác, điểm lấy mẫu, cách gộp điểm → đơn vị → phường giữ nguyên. Đặc trưng tính cho mọi đơn vị và phường, kể cả đơn vị của tập khóa (không dùng y).
   - **Hướng nhà:** bỏ " - " giữa hai hướng ("Đông - Nam" → "Đông Nam"). Áp cho toàn `df_scope_p1`, không dùng y. In bảng ánh xạ cũ → mới kèm số tin trước khi học mô hình (`results/w4/w4_7a_huong_anh_xa.csv`).
   - **Kiểm trước khi học mô hình:**
     - các cột không đổi định nghĩa, tính lại bằng đường mới, phải khớp bản cũ, lệch 0;
     - kiểm bằng mắt 6 đơn vị (3 ngẫu nhiên, seed 42; 3 đơn vị có chênh đếm chợ cũ/mới lớn nhất), hình `figures/fig_w4_7a_kiem_osm.png`;
     - thấy lỗi thì sửa một lần, ghi vào nhật ký này trước khi học mô hình.
   - **v7a** = v7 với `huong` đã gộp và cột OSM mới. So với v7. **Quy tắc (a).**
   - **7a-T** (khoảng cách tới viền vùng, multipolygon) **không làm**; ghi vào mục hạn chế của báo cáo.
313. **7b (QĐ), lọc đặc trưng theo luật, tính trong từng fold, chỉ trên tin học:**
   - L1: bỏ cột có giá trị phổ biến nhất (NaN tính là một giá trị) ≥ 99% số tin học.
   - L2: với cặp cột số (trừ 32 PCA văn bản) có |Spearman| ≥ 0,95 trên tin học, bỏ cột thiếu nhiều hơn; bằng nhau thì bỏ cột đứng sau trong thứ tự cột cố định; duyệt tham lam; cột phân loại không xét.
   - L3: học bậc nền (`V6_PARAMS`) trên tin học với cột còn lại; bỏ cột có gain < 0,1% tổng gain.
   - Học lại trên cột còn giữ. Mức giá khu vực và PCA văn bản cũng chịu ba luật.
   - So với bậc được giữ sau 7a. **Quy tắc (a).**
314. **7c (QĐ), ghép mô hình:**
   - Ba thành phần cùng cột của bậc nền:
     - LightGBM (`V6_PARAMS`);
     - XGBoost song sinh `v6_thu_24` (`xgb_params` của `src/w3/t3_xgboost.py`, `enable_categorical`);
     - Ridge alpha 1: cột số điền trung vị tin học, kèm cờ thiếu, chuẩn hóa theo tin học; cột phân loại mã hóa one-hot.
   - Trọng số chọn trong fold học:
     - 5 fold trong `GroupKFold` theo `nhom_don_vi`, seed 42; mức giá khu vực và PCA văn bản tính lại lồng nhau;
     - lưới w ≥ 0, Σw = 1, bước 0,05 (231 bộ), nhỏ nhất MSE ngoài fold trong; hòa thì chọn bộ có trọng số LightGBM lớn nhất;
     - học lại ba mô hình trên toàn tin học, ghép bằng w.
   - So với bậc được giữ sau 7b. **Quy tắc (a) và (c): KTC trên 0 và ΔR² ≥ 0,005** (người dùng chọn).
   - Báo kèm: w từng fold; R² từng thành phần khi đứng một mình.
315. **Số phép thử 39 → 42** khi chạy đủ 7a, 7b, 7c.
   - Thứ tự bỏ khi trễ (người dùng đồng ý): bỏ 7c trước, rồi 7b.
   - Nếu có phép được giữ, bậc cuối nhà đất là **v8** và v8 vào danh sách chấm. **Cấu hình v8 ghi đầy đủ ngay sau 7c.**
316. **Lịch:** 7a, 7b, 7c chạy ngày 25–26/11 theo spec mục 5. Sáng 27/11 cập nhật danh sách chấm bản cuối và **dừng chờ người dùng duyệt**.
317. **Danh sách chấm tập khóa tuần 6, bản 2 (THAY điểm 39 và 89):**
   - **Nhà đất Đà Nẵng:** v1, v3, v6, v7, và v8 nếu có. Bộ khoảng T0, U0 **chỉ cho v6** (không áp cho v7, v8).
   - **Chung cư:** c3. Báo kèm số mô tả khi bỏ tin có giá/m² ngoài [15; 400] triệu (luật tự động, ghi trước, không đọc tay; chỉ mô tả).
   - **TP. HCM:** h7.
   - **Lý do bỏ từng mục cũ** (theo tình trạng lúc đóng băng 16/11 và điều kiện ghi trước; không dựa trên kết quả phần CV):
     - *5 mô hình hướng A:* chưa bắt đầu lúc đóng băng; chưa có đặc tả và code; cách rút mẫu "p% nhóm tài sản, lồng nhau" chưa được hiện thực. Chấm thì phải viết code mới cho hướng đã đóng băng.
     - *Biến thể B được chọn (U3):* B2 dừng ở phần 1; bản bàn giao ghi "U3 trừ khi các phần sau của B2 đổi"; điểm 19 đòi ghi tên biến thể và mã commit trước khi mở, việc này chưa làm. Biến thể chưa được chốt.
     - *"v6 + vị trí vi mô":* điều kiện ghi trước ở điểm 28 chưa đạt. 195 nhãn chưa được chấm, nguồn gốc chưa xác nhận (điểm 82); C2.3, C2.4 chưa chạy.
   - **Lý do thêm hoặc giữ từng mục:**
     - *v7:* thành bậc cuối nhà đất theo quy tắc giữ ghi trước (điểm 218, 255; người dùng chấp nhận điểm 281).
     - *v8 (nếu có):* thành bậc cuối theo quy tắc giữ ghi trước ở điểm 312–314.
     - *v6:* giữ vì T0, U0 được hiệu chuẩn trên sai số của v6, và báo cáo tuần 3 đã hứa chấm v6. Điểm 89 ("v6" = bậc cuối lúc mở, số mục không tăng) được thay: v6 giữ đúng nghĩa v6, bậc cuối chấm thêm thành mục riêng.
     - *v1, v3:* như điểm 39.
     - *T0, U0:* báo cáo cuối có dùng kết luận về khoảng giá. Cấu hình đã chốt và đóng băng nguyên vẹn từ 15/11; đây là lần kiểm ngoài mẫu duy nhất của kết luận đó.
     - *Chung cư c3, TP. HCM h7:* bậc cuối của hai phân khúc mới theo quy tắc ghi trước (điểm 263–280, 298–305).
318. **T0, U0 trên tập khóa:**
   - Chỉ số ở 80% và 90%: độ phủ, hụt dưới, hụt trên, độ rộng trung vị (% giá), điểm Winkler. KTC bootstrap theo nhóm đơn vị của tập khóa; hai phân vị giữ cố định trong bootstrap.
   - Dùng nguyên hàm của `src/w2/g2_b1_lib.py`: phân vị có hiệu chỉnh mẫu hữu hạn, điểm Winkler. Code thế hệ 2 không sửa.
   - **Trước khi chấm, kiểm md5** của `results/w2/oof_g2/b1_sai_so_trong.parquet` (77872ca0e28153f9071a9888aefb6a01) và `b1_khoang.parquet` (bbf21d73edb4eb1b1253ac38d1ccc1ca), theo `docs/w2/gen2/BAN_DO_FILE.md`. Khác thì dừng.
   - Chạy thử trên phần CV: script chấm phải tái tạo đúng độ phủ đã báo (T0 83,7%, U0 90,7% ở mức 90%) từ `b1_khoang.parquet`.
   - **Tập hiệu chuẩn cho tập khóa: CHƯA CHỐT.** Đặc tả B1 chỉ định nghĩa cho fold ngoài của phần CV. Đề xuất ghi ở danh sách chấm bản cuối, chờ người dùng duyệt sáng 27/11, trước khi mở.
319. **Quy trình mở:**
   - Script chấm (gồm T0, U0) chạy thử trên phần CV cho khớp số đã báo, rồi commit.
   - Nhúng tập khóa TP. HCM qua đêm 27/11; tập khóa Đà Nẵng nhúng ngay trước khi chấm. Cả hai chỉ qua cổng che số tự động.
   - **KHÔNG mở tập khóa cho tới khi người dùng nói "mở".**

## 25/11/2026 (4): kết quả 7a (khai báo ở điểm 312)
320. **Kết quả 7a** (`src/w4/w4_7a_osm_dieu_che.py`, `src/w4/w4_7_lib.py`, `src/w4/w4_7a_phep_thu.py`; `results/w4/log_w4_7a_osm.txt`, `log_w4_7a.txt`, `w4_7a.csv`, `w4_7a_huong_anh_xa.csv`; hình `figures/fig_w4_7a_kiem_osm.png`):
   - **Kiểm 1:** 28 cột POI tính lại theo định nghĩa cũ khớp `listing_osm_features_p1`, lệch 0.
   - **Khử trùng lặp:** chỉ 9 node trùng tên với way trong 50 m (5 là "Bãi xe"). Trong 10 nhóm tiện ích: du lịch 2, giải trí 1, cửa hàng 1.
   - **Nhóm mới:** chợ 54, siêu thị/TTTM 55 đối tượng. Trung vị `n_cho_sieu_thi_500m` cũ là 4,0; mới `n_cho_500m` 0,2, `n_sieu_thi_500m` 0,3. Trung vị `kc_cho_m` từ 232 m lên 645 m. `n_poi_500m` trung vị từ 30,8 xuống 27,5.
   - **Hướng nhà:** 13 → 9 giá trị; 4 giá trị có " - " được gộp (bảng ở `w4_7a_huong_anh_xa.csv`, in trong log trước khi học mô hình).
   - **Kiểm bằng mắt 6 đơn vị** (LLM xem hình): số đếm trong vòng 500 m khớp giá trị cột. "Chợ" cũ ở 2 đơn vị ngẫu nhiên toàn là cửa hàng tiện lợi. Ở An Thượng (Mỹ An), nhóm cũ đếm 56–57 đối tượng, gần như toàn cửa hàng tiện lợi; nhóm mới cho 0 chợ và 2–3 siêu thị; chợ thật cách 720–830 m. Không thấy lỗi. Ghi chú: một chợ có thể được vẽ thành nhiều đối tượng khác tên, nên luật khử trùng không gộp.
   - **Bước 0:** v7 chạy lại bằng `w4_7_lib`: R² 0,8468762483, lệch so với OOF đã lưu 0.
   - **Lần chạy 1 có lỗi code, KHÔNG phải phép đã khai báo:** hàm ghép cột bỏ nhầm `kc_cho_m` và `kc_cho_m_min` theo định nghĩa mới, vì trùng tên cột cũ (81 cột thay vì 83). Kết quả lần 1: ΔR² −0,0006 [−0,0015; +0,0003]. Giữ ở `results/w4/log_w4_7a_lan1_loi.txt`, `w4_7a_lan1_loi.csv`, và dòng registry `w4_7a_v7a` (registry chỉ ghi thêm).
   - **Lần chạy 2, đúng spec (83 cột; tag `w4_7a_v7a_sua`):** R² 0,8469 → 0,8462; **ΔR² −0,0007 [−0,0016; +0,0001]**; MdAPE 13,45% → 13,52%. KTC chứa 0 → **KHÔNG GIỮ**. Hai lần chạy cùng kết luận.
   - **Bậc nền của 7b: v7.** Số phép thử 40.
   - Cách đọc (sau khi chạy): sửa định nghĩa chợ và tổng tiện ích đúng hơn về nghĩa, nhưng không thêm thông tin dự báo. Trần cấp đơn vị của v7 chỉ còn 0,033, và tọa độ, mức giá khu vực, văn bản đã mang phần lớn thông tin vị trí.
321. **Kết quả 7b** (`src/w4/w4_7b_loc.py`; `results/w4/w4_7b.csv`, `w4_7b_cot_bo.csv`, `log_w4_7b.txt`; nền v7):
   - Mỗi fold: 115 cột (79 bảng + mức giá khu vực + 32 PCA) → giữ 90–95. Bỏ L1: 1 cột; L2: 8–9 cột; L3: 10–16 cột.
   - Cột bị bỏ ở cả 5/5 fold:
     - L1: `n_unit_train`;
     - L2: `kc_bai_tam_m_min`, `kc_bien_m_min`, `kc_trung_tam_m_min`, `n_an_uong_1000m`, `n_cua_hang_500m`, `te_unit`, `so_diem`;
     - L3: phần lớn các cờ từ mô tả (`co_can_gap`, `co_gan_bien`, `co_cap4`, `co_noi_that`, `co_khu_do_thi`, `co_so`, `co_toa_can_ho`), `dac_trung_muc_phuong`, `n_giao_duc_500m`.
   - **R² 0,8469 → 0,8439; ΔR² −0,0029 [−0,0061; −0,0010]**; MdAPE 13,45% → 13,57%. KTC nằm hẳn dưới 0 → **làm kém, KHÔNG GIỮ.**
   - **Bậc nền của 7c: v7.** Số phép thử 41.
   - Cách đọc (sau khi chạy): các cột có gain nhỏ vẫn mang thông tin nhỏ nhưng thật; LightGBM với `colsample_bytree` 0,8 tự xử lý cột thừa tốt hơn luật lọc cứng.

## 25/11/2026 (5): phép đo nhanh chung cư Vinhomes (người dùng yêu cầu; PHÉP ĐO, không học mô hình, không tính phép thử)
322. **Cách làm** (`src/w4/vin_do_nhanh.py`; `results/w4/log_vin_do_nhanh.txt`, `vin_do_nhanh.csv`, `vin_top5.csv`; chạy ở mức ưu tiên IDLE để không làm chậm 7c):
   - Hà Nội, TP. HCM: phễu bước 1–5 và khử trùng lặp luật C chép từ `cc_dung_pham_vi.py`. Khóa vị trí có thêm quận. Dự án = cột tên dự án chuẩn hóa (chưa áp luật gán bản 2).
   - Đà Nẵng: chỉ phần CV của `df_scope_cc`; không đọc gì của tập khóa. Không dựng tập khóa nào.
   - **Nhận diện Vinhomes:** cột dự án chứa "vinhome" (bỏ dấu, chữ thường); hoặc cột trống và tiêu đề chứa "vinhome". Tin chỉ nhắc trong mô tả không tính, vì thường là "gần Vinhomes".
   - **Kết quả:**
     - Đà Nẵng: 0 tin Vinhomes (9 tin chỉ nhắc trong mô tả).
     - Hà Nội: 303.589 căn hộ chung cư → 102.509 sau phễu và luật C. **Vinhomes 11.024 tin (10,8%)**: 10.911 theo cột, 113 theo tiêu đề. 34 tên dự án theo cột. 5 lớn nhất: Vinhomes Ocean Park 1.690; Zurich (Ocean Park) 965; Smart City 858; Times City 629; Sapphire 2 (Ocean Park) 594.
     - TP. HCM: 279.948 → 70.300. **Vinhomes 6.056 tin (8,6%)**, 12 tên. 5 lớn nhất: Central Park 1.271; Beverly (Grand Park) 1.017; Origami (Grand Park) 843; Golden River 747; Grand Park 739.
     - Nhiều tên trong cột là phân khu của cùng một đại đô thị (Ocean Park, Grand Park). Số đại đô thị độc lập ít hơn nhiều so với 34 và 12; chưa đếm chính xác.
   - **Hà Nội, Vinhomes so với chung cư còn lại:**

     | | Vinhomes | Chung cư còn lại | Chung cư Đà Nẵng (phần CV) |
     |---|---|---|---|
     | Số tin | 11.024 | 91.485 | 7.848 |
     | Số tên dự án / nhóm | 34 / 71 | 813 / 2.376 | |
     | Giá/m² trung vị [p5; p95], triệu | 80,2 [58,1; 138,0] | 79,7 [48,1; 136,0] | |
     | Phương sai ln(giá/m²) | 0,091 | 0,136 | 0,172 |
     | Phương sai nằm giữa nhóm | 60,7% | 54,3% | 67,6% |
     | Có phòng ngủ / phòng tắm / hướng | 91% / 88% / 71% | 94% / 90% / 56% | 91% / 85% / 59% |
     | Tầng hoặc mã căn trong văn bản (regex gần đúng) | 8% | 10% | 31% |
     | Cờ quảng cáo mở bán | 10% | 9% | 33% |
     | Cột tên dự án lệch luật gán bản 2 (mẫu 2.000) | 20,3%: lồng nhau 16,4%, sai thật 3,9% | 11,6%: lồng nhau 3,2%, sai thật 8,3% | |

   - **Cách đọc (sau khi chạy):**
     - Cỡ mẫu đủ: 11 nghìn tin ở Hà Nội, 6 nghìn ở TP. HCM. Cột phòng và hướng tốt, quảng cáo ít.
     - Nhưng số đại đô thị độc lập ít, nên phép kiểm "dự án chưa thấy" sẽ có KTC rất rộng (như chung cư Đà Nẵng, 140 nhóm). Cột tên dự án phải chuẩn hóa hai cấp (phân khu → đại đô thị) trước khi dùng.
     - Vinhomes không khác đáng kể chung cư Hà Nội về mức giá (trung vị gần bằng), chỉ hẹp hơn (phương sai 0,091 so với 0,136). Tỉ lệ phương sai giữa nhóm tương tự.
     - OSM và tọa độ trên máy chỉ có cho Đà Nẵng, nên bậc có vị trí (c3) ở Hà Nội cần tải dữ liệu, trái ràng buộc hiện hành.

## 25/11/2026 (6): kết quả 7c; không có v8
323. **Kết quả 7c** (`src/w4/w4_7c_ghep.py`, commit 7e7091e trước khi chạy; `results/w4/w4_7c.csv`, `w4_7c_trong_so.csv`, `log_w4_7c.txt`; nền v7; máy chạy 57 phút):
   - Kiểm: LightGBM thành phần ở fold ngoài khớp OOF v7 đã lưu, lệch 0.
   - **Trọng số chọn trong fold học:** LightGBM 0,45–0,50; XGBoost 0,50–0,55; Ridge 0 (riêng fold 2 được 0,05). MSE ngoài fold trong của bộ ghép nhỏ hơn thành phần tốt nhất khoảng 0,0004.
   - **Từng thành phần một mình (mô tả):** LightGBM R² 0,8469 (= v7); XGBoost 0,8462; Ridge 0,7733.
   - **Bộ ghép − v7: R² 0,8469 → 0,8470; ΔR² +0,0001 [−0,0007; +0,0007]**; MdAPE 13,45% → 13,42%. KTC chứa 0, và ΔR² < 0,005 → **KHÔNG GIỮ.**
   - **Số phép thử 42.**
324. **Kết luận 7a–7c:** cả ba phép không được giữ (7a không phân biệt được với 0; 7b làm kém; 7c không phân biệt được với 0).
   - **Không có v8. v7 vẫn là mô hình cuối nhà đất.**
   - Danh sách chấm nhà đất giữ v1, v3, v6, v7 (cùng T0, U0 cho v6). Bản cuối cập nhật sáng 27/11 theo điểm 316, 319.
   - Ghi vào hạn chế của báo cáo: 7a-T (khoảng cách tới viền vùng, multipolygon) không làm vì cần tải dữ liệu.
   - Cách đọc (sau khi chạy): v7 đã gần trần của các cách tinh chỉnh đặc trưng và mô hình trên cùng dữ liệu. Ba cách khác nhau đều cho |ΔR²| ≤ 0,003. Phần sai số còn lại chủ yếu nằm trong đơn vị (AC7), nơi đặc trưng cấp đơn vị không với tới.

## 25/11/2026 (7): chỉ số sai số ngoài R² (người dùng yêu cầu; PHÉP ĐO, không tính phép thử; ghi TRƯỚC KHI CHẠY)
325. **Phạm vi:** chỉ đọc dự đoán ngoài fold đã lưu, không học mô hình.
   - **Mô hình:** nhà đất v6, v7 (không có v8, điểm 324), `fold_don_vi_s42`; TP. HCM h2p, h7, `fold_don_vi_s42`; chung cư c3 (c3b), `fold_du_an_s42`.
   - **Thang gốc:** giá/m² rao P = exp(y), dự đoán P̂ = exp(ŷ) (triệu đồng/m²; không hiệu chỉnh độ lệch khi đổi thang, như T10/T11).
   - **Chỉ số:**
     - MAE = trung bình |P̂ − P|; MdAE = trung vị |P̂ − P|; RMSE trên thang gốc;
     - MdAPE = trung vị |P̂/P − 1|; MdPE = trung vị (P̂/P − 1), có dấu;
     - tỉ lệ tin có |P̂/P − 1| < 10% và < 20%.
   - **MdPE (kèm MdAPE) theo 10 nhóm thập phân vị giá dự đoán của chính mô hình**, như Hình 4 báo cáo tuần 3 (`src/w3/t11_do_bao_cao.py` mục 6). Kiểm: v6 phải khớp `results/w3/t11_theo_gia_du_doan.csv`.
   - **KTC 95%:** bootstrap 1.000 lần theo nhóm (nhà đất và TP. HCM: nhóm đơn vị; chung cư: nhóm dự án), seed 42, bộ trọng số multinomial như T10/T11; trung vị có trọng số dùng `wmedian` của T10.
   - **Cặp v7 − v6 và h7 − h2p:** hiệu từng chỉ số, KTC theo cặp (cùng bộ trọng số).
   - Script `src/w4/do_sai_so_thang_goc.py` → `results/w4/sai_so_thang_goc.csv`, `sai_so_theo_nhom_gia.csv`, `log_sai_so_thang_goc.txt`.
326. **Kết quả** (`src/w4/do_sai_so_thang_goc.py`; `results/w4/sai_so_thang_goc.csv`, `sai_so_theo_nhom_gia.csv`, `log_sai_so_thang_goc.txt`):
   - Kiểm: v6 theo 10 nhóm giá dự đoán khớp `results/w3/t11_theo_gia_du_doan.csv` (lệch ≤ 2e-15).
   - Lần chạy đầu dừng vì lỗi code (trọng số nhóm chưa đổi sang trọng số tin); đã sửa trước khi có số nào.

     | | MAE | MdAE | RMSE (triệu/m²) | MdAPE | MdPE | < 10% | < 20% |
     |---|---|---|---|---|---|---|---|
     | nhà đất v6 | 21,50 | 10,80 | 43,68 | 13,38% | −0,63% | 39,4% | 66,0% |
     | nhà đất v7 | 21,24 | 10,83 | 42,91 | 13,45% | −0,37% | 39,1% | 66,2% |
     | **v7 − v6** | **−0,27 [−0,48; −0,10]** | +0,03 [−0,12; +0,19] | **−0,76 [−1,20; −0,40]** | +0,07 [−0,08; +0,23] | +0,27 [+0,04; +0,49] | −0,33 [−0,79; +0,12] | +0,26 [−0,17; +0,67] |
     | TP. HCM h2p | 38,73 | 19,91 | 74,81 | 16,80% | −1,36% | 32,0% | 57,0% |
     | TP. HCM h7 | 37,60 | 19,62 | 72,58 | 16,54% | −1,21% | 32,4% | 57,8% |
     | **h7 − h2p** | **−1,13 [−1,31; −0,95]** | **−0,30 [−0,40; −0,19]** | **−2,23 [−2,71; −1,81]** | **−0,26 [−0,35; −0,17]** | +0,16 [−0,01; +0,34] | **+0,36 [+0,17; +0,54]** | **+0,79 [+0,60; +0,98]** |
     | chung cư c3 | 20,77 | 12,25 | 36,47 | 18,59% | −1,67% | 29,4% | 53,0% |

   - **MdPE (%) theo 10 nhóm giá dự đoán** (nhóm 1 = rẻ nhất):
     - v6: +1,4 … +0,3, −1,0, −1,4, −3,6, −5,1;
     - v7: +1,3 … +0,9, −0,7, −2,1, −2,7, −4,3;
     - h2p: −2,8 … −0,1, −1,3; h7: −3,0 … +0,2, −0,9;
     - c3: +0,9, −4,6, −8,6, −9,1, −4,4, −6,6, −7,2, −1,0, **+20,7, +34,5**.
     - Chi tiết kèm KTC trong `sai_so_theo_nhom_gia.csv`.
   - **Cách đọc (sau khi chạy):**
     - **v7 so với v6:** MAE và RMSE giảm có ý nghĩa, còn MdAE, MdAPE và tỉ lệ < 10% / < 20% không đổi (KTC chứa 0). Mức tăng R² của v7 đến từ việc **giảm các sai số lớn**, không phải giảm sai số ở tin điển hình. Nhóm giá cao bị đoán thấp ít hơn (nhóm 9–10: −3,6 / −5,1 → −2,7 / −4,3).
     - **h7 so với h2p:** mọi chỉ số đều tốt lên, kể cả ở tin điển hình (MdAPE −0,26 điểm; tỉ lệ < 20% +0,8 điểm). Văn bản giúp ở TP. HCM rộng hơn ở Đà Nẵng.
     - **Chung cư c3:** hai nhóm giá dự đoán cao nhất bị đoán cao 21–35% (trung vị). Khi c3 đoán giá cao, giá thật thường thấp hơn nhiều, khớp với chẩn đoán "dự án chưa thấy" (điểm 309).
327. **Thêm chỉ số vào danh sách chấm tuần 6 (người dùng yêu cầu; ghi TRƯỚC KHI MỞ):**
   - Mọi mục chấm điểm (v1, v3, v6, v7; c3; h7) báo thêm: MAE, MdAE (triệu đồng/m²), MdPE, tỉ lệ tin có sai số tuyệt đối < 10% và < 20%, MdPE (kèm MdAPE) theo 10 nhóm thập phân vị giá dự đoán.
   - Cách tính đúng như điểm 325. KTC bootstrap theo nhóm của tập khóa. Các cặp v7 − v6 báo hiệu theo cặp.
   - Đặt cạnh số phần CV ở điểm 326.
   - Chỉ là mô tả, không đổi mô hình cuối.

## 25/11/2026 (8): T0/U0 khi chấm tập khóa; khai báo 7d và phép đo tin chỉ biết phường (ghi TRƯỚC KHI CHẠY)
328. **7d (QĐ), v7 + giá láng giềng theo khoảng cách** (spec `docs/w4/SPEC_7D_VI_TRI.md` mục 1; người dùng giao 25/11/2026; chạy 26/11):
   - Trong từng fold ngoài, chỉ từ tin học: bảng đơn vị (`unit_cv`, tin `xy_muc_phuong == 0`) gồm tọa độ, tổng ln(giá/m²), số tin.
   - Với mỗi tin: **k = 10** đơn vị gần nhất theo khoảng cách đường thẳng UTM, **loại mọi đơn vị cùng `nhom_don_vi` với tin**.
   - Hai cột: `gia_lang_gieng_k10` = trung bình ln(giá/m²) của mọi tin học trong 10 đơn vị; `kc_lang_gieng_k10_m` = khoảng cách trung bình.
   - k cố định, không thử k khác.
   - 7d = v7 + 2 cột, `V6_PARAMS`. So với v7 (s42, bootstrap theo nhóm đơn vị). **Quy tắc (a).**
   - Báo kèm (mô tả): phân rã G* và hiệu 7d − v7 có KTC theo cặp; các chỉ số AC13 kèm hiệu theo cặp.
   - **Số phép thử 42 → 43.** Nếu được giữ: v8 = 7d, thêm vào danh sách chấm (người dùng duyệt lại phần v8).
329. **Phép đo (không tính phép thử, không sửa gì): 6.185 tin phần CV chỉ định vị tới phường** (spec mục 2):
   - Theo `ly_do`: `lech_xa` 3.684, `khong_khop` 2.497, `so_trung_ten` 4.
   - `lech_xa` chia theo khoảng cách: 300 m – 1 km, 1 – 3 km, > 3 km.
   - `khong_khop` chia theo luật ghi trước, xét theo thứ tự: (i) kiệt/hẻm có đường chính trong OSM; (ii) tên viết khác (`difflib` ≥ 0,90 hoặc chứa nhau, ≥ 2 từ); (iii) đường số hoặc tên dự án; (iv) không có ứng viên.
   - Ước số tin cứu được: chắc = (i); cần kiểm tay = (ii) + `lech_xa` 300 m – 1 km.
   - Kèm MdAPE của v7 ở tin chỉ biết phường so với tin biết đường (OOF đã lưu).
   - Chỉ phần CV. `src/w4/do_tin_muc_phuong.py`.
330. **T0/U0 khi chấm tập khóa** (người dùng đồng ý 25/11: hiệu chuẩn trên toàn 43.187 tin phần CV, với điều kiện khớp quy trình đóng băng của B1; nếu lệch thì báo trước khi sửa):
   - **Kiểm (chỉ đọc OOF đã lưu): có lệch nhỏ.**
     - T0 gần như trùng B1: 90%: −0,3270 / +0,3299, so với B1 −0,3335…−0,3268 / +0,3295…+0,3371.
     - U0 hẹp hơn B1 khoảng 1–4%: 90%: −0,3993 / +0,4451, so với −0,4163…−0,4023 / +0,4448…+0,4697; 80%: −0,2803 / +0,3090, so với −0,2889…−0,2845 / +0,3130…+0,3245.
   - **Nguồn lệch:** B1 lấy sai số trong từ mô hình học trên 3/4 tập học; OOF 5 fold có sẵn học trên 4/5. Cách chia (nhóm tài sản / nhóm đơn vị) và kịch bản mức giá khu vực thì khớp.
   - **Chưa sửa.** Bản cuối danh sách chấm (mục 2.1) nêu hai phương án:
     - (A, đề xuất) khớp đúng B1: `GroupKFold(4)` trên toàn phần CV, 8 lần học v6, khoảng 5 phút máy;
     - (B) giữ OOF có sẵn.
     - Người dùng chọn khi duyệt bản cuối.
331. **Người dùng chọn (A) cho T0/U0 (25/11/2026):**
   - Khớp đúng B1: r_thuong từ `GroupKFold(4, shuffle=True, random_state=42)` theo `nhom_tai_san` (kịch bản `ngau_nhien`); r_nhom từ `GroupKFold(4, …)` theo `nhom_don_vi` (kịch bản `don_vi`).
   - Trên toàn 43.187 tin phần CV, v6 `V6_PARAMS`, 8 lần học. Phân vị bằng `g2_b1_lib.phan_vi`. Gọi lại hàm đã đóng băng, không sửa code.
   - Tính trong script chấm, chạy thử trên phần CV trước khi mở.
   - Người dùng yêu cầu chạy 7d và phép đo vị trí ngay (không đợi 26/11). Sau khi có kết quả 7d: cập nhật danh sách chấm thành bản cuối rồi dừng.

## 25/11/2026 (9): kết quả 7d và phép đo tin chỉ biết phường (khai báo ở điểm 328–329)
332. **Kết quả 7d** (`src/w4/w4_7d_lang_gieng.py`, commit fd16980 trước khi chạy; `results/w4/w4_7d.csv`, `w4_7d_phan_ra.csv`, `w4_7d_sai_so.csv`, `log_w4_7d.txt`; máy khoảng 2 phút học + bootstrap):
   - Đặc trưng: giá láng giềng của tin kiểm tra có trung vị 84–93 triệu/m² theo fold; khoảng cách trung vị tới 10 đơn vị láng giềng 257–288 m. 3 tin ví dụ in trong log.
   - **R² 0,8469 → 0,8476; ΔR² +0,0008 [−0,0016; +0,0035]**; MdAPE 13,45% → 13,49%. KTC chứa 0 → **KHÔNG GIỮ.**
   - Phân rã (mô tả): phần giữa đơn vị 0,0328 → 0,0325, hiệu −0,0003 [−0,0027; +0,0018]; phần trong đơn vị −0,0004 [−0,0011; +0,0003].
   - Chỉ số sai số (mô tả): MAE −0,03 [−0,22; +0,13]; RMSE −0,32 [−0,78; +0,05]; MdAPE +0,04 [−0,13; +0,22]. Không chỉ số nào đổi có ý nghĩa.
   - **Số phép thử 43. Không có v8; v7 vẫn là mô hình cuối nhà đất.**
   - Cách đọc (sau khi chạy): mức giá khu vực (đơn vị, phường, quận) và tọa độ trong v7 đã chứa gần hết thông tin của giá láng giềng theo khoảng cách. Trần phần giữa đơn vị còn khoảng 0,033 R².
333. **Kết quả phép đo 6.185 tin chỉ biết phường** (`src/w4/do_tin_muc_phuong.py`; `results/w4/tin_muc_phuong.csv`, `log_tin_muc_phuong.txt`):
   - Lần chạy đầu ra bảng rỗng do lỗi code (`unit_id` của tin mức phường để trống). Đã dựng lại khóa `norm_key(tên) | phường`; khóa này khớp `units_match_p1` ở 100% tin và 100% lý do.

     | Nhóm | Đơn vị | Tin | % tin mức phường |
     |---|---|---|---|
     | `lech_xa` 300 m – 1 km | 359 | 1.352 | 21,9% |
     | `lech_xa` 1 – 3 km | 357 | 1.598 | 25,8% |
     | `lech_xa` > 3 km | 150 | 734 | 11,9% |
     | (i) kiệt/hẻm có đường chính | 0 | 0 | 0% |
     | (ii) tên viết khác | 202 | 1.986 | 32,1% |
     | (iii) đường số hoặc tên dự án | 2 | 32 | 0,5% |
     | (iv) không có ứng viên | 64 | 479 | 7,7% |
     | `so_trung_ten` | 1 | 4 | 0,1% |

   - **Nhóm (ii) phần lớn là khớp nhầm:**
     - 143/202 đơn vị (1.454 tin) có cụm chữ số khác ứng viên, ví dụ "An Trung 16" → "an trung 6", "Phú Xuân" → "phu xuan 1". Đây đúng là lý do khớp gần đúng bị bỏ từ 08/11.
     - Chỉ 59 đơn vị (532 tin) cùng chữ số, ví dụ "Hồng Phước" → "Hương Phước" (55 tin). Các cặp này phải kiểm tay.
   - **Ước số tin có thể cứu:**
     - chắc: 0;
     - cần kiểm tay: (ii) cùng chữ số 532 + `lech_xa` 300 m – 1 km 1.352 = **khoảng 1.884 tin** (30% số tin mức phường; 4,4% phần CV);
     - mức trên, nếu tính cả (ii) lệch chữ số: 3.338 tin;
     - không cứu được nếu không có thêm dữ liệu: 2.332 tin `lech_xa` từ 1 km trở lên và 479 tin không có ứng viên.
   - **MdAPE của v7:** tin chỉ biết phường 17,22% [15,54; 19,16]; tin biết đường 12,94% [12,41; 13,51]; hiệu +4,28 điểm [+2,34; +6,32].
     - Nếu cứu được khoảng 1.900 tin và chúng đạt mức sai số của tin biết đường, MdAPE chung giảm tối đa khoảng 0,2 điểm (ước thô, chưa kiểm).
   - Không sửa gì. Đưa vào hạn chế và hướng phát triển của báo cáo.

## 25/11/2026 (10): DANH SÁCH CHẤM TẬP KHÓA TUẦN 6, BẢN CUỐI ĐÃ DUYỆT (thay điểm 39 và 89; ghi TRƯỚC KHI MỞ)
334. **Người dùng duyệt bản cuối** `docs/w4/DANH_SACH_CHAM_TUAN6.md` (md5 lúc duyệt: 95185e0b8d2001aaa5e777416409454a), kèm 3 điều chỉnh đã ghi vào file:
   - (1) thêm hai số mô tả cho v7 nhà đất: (a) sai số theo loại hình, (b) theo mức định vị (mục 2.2);
   - (2) MdAPE ghi hai chữ số thập phân (v6 13,38%, v7 13,45%);
   - (3) lịch mới (mục 5).
   - **Nội dung chốt:**
     - **Nhà đất Đà Nẵng:** v1, v3, v6, v7 (mô hình cuối).
       - T0, U0 cho v6, mức 80% và 90%, hiệu chuẩn theo phương án (A) khớp B1 (điểm 331).
       - Báo kèm: v3 − v1, v6 − v3, v7 − v6 theo cặp; phân rã G* của v6 và v7; hai số mô tả mới.
     - **Chung cư:** c3; mốc trung bình phần CV; số mô tả khi chỉ giữ tin có giá/m² trong [15; 400] triệu (mô hình không học lại).
     - **TP. HCM:** h7; phân rã G*.
     - **Chỉ số mọi mục:** R², RMSE thang log, MAE, MdAE, MdAPE, MdPE, tỉ lệ < 10% / < 20%, MdPE và MdAPE theo 10 nhóm giá dự đoán; KTC bootstrap 1.000 lần theo nhóm của tập khóa, seed 42.
     - **Quy tắc:**
       - học trên toàn phần CV, đúng cấu hình;
       - văn bản tập khóa chỉ qua cổng tự động, không ai đọc tay;
       - không xem dự đoán từng tin;
       - phép so trên tập khóa là mô tả, không đổi mô hình cuối.
   - **Lịch:**
     - script chấm, chạy thử trên phần CV, commit;
     - đêm 25/11: che và nhúng tập khóa TP. HCM (chỉ cổng tự động);
     - **dừng, chờ người dùng nói "mở"** (dự kiến 26/11).
   - Từ đây không thêm mục nào vào danh sách.
335. **Script chấm và chạy thử trên phần CV** (`src/w6/cham_tap_khoa.py` chế độ `thu`, `src/w6/che_nhung_tap_khoa.py`; `results/w6/thu/`):
   - Mỗi fold s42 (chung cư: fold dự án s42) đóng vai tập khóa; dùng đúng đường code của chế độ `mo`.
   - **Dự đoán gộp 5 fold khớp OOF đã lưu, lệch 0:** v1, v3, v6, v7, c3, h7.
   - **Số liệu trùng số đã báo**, kể cả KTC (tin chấm sắp theo thứ tự gốc nên bộ rút mẫu trùng):
     - v1 0,7260; v3 0,8232; v6 0,8410; v7 0,8469; c3 0,1982; h7 0,8004;
     - v7 − v6 +0,0059 [+0,0036; +0,0089];
     - phân rã v6 22,7%, v7 21,4%, h7 12,5%;
     - chỉ số AC13 trùng.
   - **T0/U0 phương án (A):**
     - T0 tính lại trùng phân vị B1 đóng băng ở cả 5 fold ngoài và hai mức, vì cùng `GroupKFold(4)` theo nhóm tài sản.
     - U0 (A) khác B1 nhẹ, vì B1 dùng cặp fold s42 còn (A) dùng `GroupKFold(4)` theo nhóm đơn vị. Ví dụ fold 0, 90%: −0,4149 / +0,4673 so với −0,4033 / +0,4697.
     - Độ phủ gộp (A): T0 90% 83,7% [82,3; 85,0], 80% 70,7%; U0 90% 90,9% [89,9; 91,8], 80% 81,2%.
     - Tái tạo từ `b1_khoang.parquet`: T0 83,7 / 70,7; U0 90,7 / 81,0 (khớp số đã báo).
     - md5 hai file `oof_g2` khớp.
   - **Hai số mô tả mới của v7 (phần CV, để đặt cạnh tập khóa):**
     - **Theo loại hình:**

       | Loại hình | Số tin | R² | MdAPE | MAE |
       |---|---|---|---|---|
       | Nhà | 17.291 | 0,806 | 12,93% | 23,8 |
       | Đất | 23.881 | 0,863 | 13,44% | 18,6 |
       | Biệt thự/Nhà liền kề | 1.185 | 0,579 | 17,86% | 27,3 |
       | Shophouse | 830 | 0,474 | 25,13% | 36,6 |

     - **Theo định vị:** tới đoạn đường MdAPE 12,94%, MAE 21,1; chỉ biết phường 17,22%, 22,0.
   - **Chung cư, mô tả [15; 400] triệu:** bỏ 22 tin; c3 R² 0,215, MdAPE 18,54%.
   - Chế độ `mo` chỉ chạy khi người dùng nói "mở". Tiếp theo: che và nhúng tập khóa TP. HCM đêm 25/11.

## 25/11/2026 (11): xử lý kết quả rà soát độc lập (không có [A]/[B], 8 điểm [C]); ghi TRƯỚC KHI LÀM
336. **Kết quả rà soát độc lập** (người dùng chuyển, 25/11/2026): không có lỗi loại [A]/[B]; 8 điểm loại [C]. Xử lý theo chỉ thị của người dùng:
   - **Thứ tự đã đổi:** việc nhúng tập khóa TP. HCM được khởi động lúc 11:55 (theo điểm 334–335), trước khi người dùng gửi chỉ thị này. Theo chỉ thị (phép đo độ bền chạy TRƯỚC khi nhúng), tiến trình đã bị dừng sau 4/51 lô.
     - Các lô đã lưu được kiểm: đọc được, không hỏng. Chúng giữ nguyên để chạy tiếp.
     - Cổng tự động của lần đó đều bằng 0. Không văn bản nào được in hay đọc.
   - **#3, #4, #5, #1, #8: sửa câu chữ, không chạy gì.**
     - #3: số phép thử ghi "43 (từ tuần 3)", kèm số tuần 2 và số thế hệ 2 đã chạy theo điểm 87. Trong sổ chưa có hai con số này: con số 22 của thế hệ 2 là số đã khai, không phải số đã chạy. **Không tự điền**, chờ người dùng quyết cách đếm.
     - #4: AC2 ghi "rò rỉ làm R² tin tương lai cao hơn **ít nhất** 0,002".
     - #5: diễn giải ĐN2 của 2c gọi là "lệch so với trung bình đơn vị".
     - #1, #8: ghi vào giới hạn: bản đăng lại có tiêu đề viết lại (khoảng 220–440 tin, v7 − v6 không đổi khi bỏ); các bước không giám sát có dùng tin tập khóa (không dùng y).
   - **#6a: dự đoán từng tin tập khóa chỉ giữ trong bộ nhớ, không ghi file.**
     - Script chấm vốn không ghi dự đoán từng tin. Riêng bảng theo 10 nhóm giá dự đoán đang ghi giá đoán nhỏ nhất và lớn nhất của mỗi nhóm, tức giá trị của một tin; sửa thành ranh giới thập phân vị.
   - **#6b: phép mô tả mới, đưa vào danh sách chấm trước khi commit.**
     - Với nhà đất và TP. HCM: tin tập khóa có "bản gần trùng" ở phần CV khi tồn tại tin phần CV thỏa cả hai điều kiện: cosine của vector văn bản đã che (768 chiều, chưa qua PCA) ≥ 0,97, và diện tích lệch trong ±1%. Không dùng y.
     - Báo số tin như vậy, và báo số chấm khi bỏ các tin đó, đặt cạnh số chấm đầy đủ.
     - Ở chế độ `thu`: fold đóng vai tập khóa, tập tham chiếu là phần học của fold.
   - **#7: thêm file md5 đầu vào cho OOF chung cư và TP. HCM** (`results/w4/oof_cc/*.json`, `results/w4/oof_hcm/*.json`). File ghi sau khi tạo OOF, ghi rõ điều đó trong file.
   - **#2: phép đo độ bền (không tính phép thử, không đổi quyết định đã ghi):**
     - D-txt − v6 trên `fold_don_vi_s43`…`s46`, cùng cấu hình (cột V6 + mức giá khu vực + 32 PCA văn bản đã che, PCA trong fold, `V6_PARAMS`).
     - v6 dùng OOF đã lưu của từng lần chia.
     - Báo ΔR² từng lần chia, kèm KTC bootstrap theo nhóm đơn vị, và trung bình.
     - Script `src/w4/do_ben_d_txt.py`. Chạy TRƯỚC khi nhúng tập khóa TP. HCM.
   - **Sau đó:** chạy thử lại script chấm trên phần CV (vì script đã sửa); commit tất cả; báo đường dẫn script chấm để phiên rà soát kiểm mục L; rồi mới nhúng tiếp tập khóa TP. HCM. **Không mở tập khóa.**
337. **Kết quả xử lý rà soát độc lập** (điểm 336):
   - **#2, phép đo độ bền D-txt − v6** (`src/w4/do_ben_d_txt.py`; `results/w4/do_ben_d_txt.csv`, `log_do_ben_d_txt.txt`):

     | Lần chia | v6 | D-txt | ΔR² [KTC 95%] |
     |---|---|---|---|
     | s42 | 0,8410 | 0,8469 | +0,0059 [+0,0036; +0,0089] |
     | s43 | 0,8384 | 0,8441 | +0,0057 [+0,0039; +0,0076] |
     | s44 | 0,8381 | 0,8444 | +0,0063 [+0,0041; +0,0089] |
     | s45 | 0,8387 | 0,8451 | +0,0064 [+0,0041; +0,0092] |
     | s46 | 0,8417 | 0,8468 | +0,0051 [+0,0030; +0,0075] |

     - Trung bình s43–s46: **+0,0059** (từ +0,0051 đến +0,0064). KTC > 0 ở 4/4 lần chia; ΔR² ≥ 0,005 ở 4/4.
     - Không đổi quyết định đã ghi; số phép thử không đổi.
   - **#6a:** bảng theo nhóm giá chỉ còn ranh giới thập phân vị. Script chấm không ghi dự đoán từng tin ra file nào.
   - **#6b, chạy thử trên phần CV** (fold đóng vai tập khóa, tham chiếu là phần học của fold):
     - nhà đất: 289/43.187 tin (0,67%) có bản gần trùng. Bỏ các tin đó: v7 0,8466 (đầy đủ 0,8469); v7 − v6 +0,0059 [+0,0034; +0,0089], không đổi.
     - TP. HCM: 1.920/256.354 tin (0,75%). Bỏ các tin đó: h7 0,8004 (không đổi); MdAPE 16,56% (đầy đủ 16,54%).
   - **#7:** đã ghi `results/w4/oof_cc/*.parquet.json` và `oof_hcm/*.parquet.json` (`src/w6/ghi_md5_oof.py`). File ghi rõ là ghi sau khi tạo OOF.
   - **#1, #3, #4, #5, #8:** đã sửa câu chữ ở results_summary (AC2, AC3, mục giới hạn 12–13, AC14) và danh sách chấm.
     - #3: số tuần 2 và số thế hệ 2 đã chạy **chưa đếm**, chờ người dùng.
   - **Chạy thử lại script chấm sau khi sửa** (`results/w6/thu/`): v1, v3, v6, v7, c3, h7 vẫn khớp OOF, lệch 0. Mọi số trùng lần chạy thử trước (điểm 335).
   - Tiếp theo: commit; nhúng tiếp tập khóa TP. HCM (từ lô 5/51; 4 lô đã lưu). **Không mở tập khóa.**

## 25/11/2026 (12): rà soát mục L trên commit c3ea2c6 (4 điểm); ghi TRƯỚC KHI CHẠY THỬ LẠI
338. **Người dùng quyết (25/11/2026):**
   - **Số phép thử:** không đếm tuần 2 và thế hệ 2. Giữ cách ghi "43 (từ tuần 3)". Thay phần "chờ người dùng" của điểm 336–337.
   - **Rà soát mục L, 4 điểm, sửa trong một lượt** (`src/w6/cham_tap_khoa.py`):
     - **#1, lời văn U0.** Phương án (A) không "khớp đúng B1". T0 trùng B1 ở cả 5 fold. U0 khác B1 về cách chia: B1 lấy r_nhom từ cặp fold s42, (A) dùng `GroupKFold(4)` theo nhóm đơn vị; tỉ lệ học 3/4 như B1. **Người dùng chấp nhận U0 khác B1 về cách chia.** Câu "khớp đúng B1" ở điểm 331 và danh sách chấm được sửa theo ý này.
     - **#2, kiểm khi mở.** Assert md5 của file phạm vi, fold, nhóm của cả ba tập. Giá trị là md5 lúc chạy thử trên phần CV, khi OOF tái tạo lệch 0:
       - df_scope_p1 0028bac9…, folds_p1 c81f8c0c…, groups_p1 8913ac8b…;
       - df_scope_cc d5f245fd…, cc_folds 404387c1…;
       - df_scope_hcm c18fb911…, hcm_folds f3e87eb6…, hcm_groups be3bb4b1….
       - Ở chế độ `mo`: assert tập id có `tap == "khoa"` trùng tập id (cột `id`) trong file tập khóa của từng tập. Chỉ in số lượng, không in id.
     - **#3:** nhóm con có n < 30 chỉ báo n.
     - **#4:** thêm hiệu MdAPE và MAE (chỉ biết phường − tới đoạn đường) của v7, kèm KTC, cùng bộ rút mẫu theo nhóm đơn vị.
   - Các mục #2–#4 đã ghi vào danh sách chấm trước khi commit script.
   - **Thứ tự:** sửa code ngay; chạy thử lại trên phần CV **sau khi** nhúng tập khóa TP. HCM xong (không tranh máy); khớp số thì commit và báo người dùng để nói "mở".

## 25/11/2026 (13): duyệt spec đường cong độ thưa và spec Hà Nội; ghi TRƯỚC KHI CHẠY
339. **Đường cong độ thưa dữ liệu giá** (`docs/w6/SPEC_DUONG_CONG_THUA.md` bản 2; người dùng duyệt 25/11/2026 kèm sửa):
   - **Sáu mức:** p ∈ {100, 50, 25, 10, 5, 2}%.
     - Rút theo nhóm đơn vị, lồng nhau: xáo một lần bằng `default_rng(42).permutation`, mức p giữ ⌈p·K⌉ nhóm đầu.
     - Chỉ cắt phần học; mức giá khu vực cũng chỉ tính từ phần học đã cắt. Phần kiểm tra giữ nguyên ở mọi mức.
   - **Phạm vi:** chỉ phần CV nhà đất Đà Nẵng, kịch bản `fold_don_vi_s42`.
   - **Các bậc:** L0, K1–K5 của 2a (`PARAMS_V4`). Mức 100% dùng OOF đã lưu của 2a và v5; chạy lại L0, K1 ở 100% để kiểm lệch 0.
   - **35 phép phân tích:**
     - (i) Kk − L0, k = 1…5, ở năm mức mới: 25;
     - (ii) K5 − K1 ở sáu mức: 6;
     - (iii) [ΔX ở 2%] − [ΔX ở 100%], X ∈ {K2 − L0, K3 − L0, K4 − L0, K5 − K1}: 4.
   - **Số phép thử: 43 → 78.**
   - **Quy tắc đọc và độ nhạy:** như spec mục 2.5–2.6. Seed rút 43 và 44 chỉ báo điểm ước lượng. Cấu hình nhỏ (`num_leaves` 7, `min_child_samples` 50) ở mức 2%.
   - **Tính chất:** chỉ để mô tả. Không đổi mô hình cuối (v7), không dùng tập khóa, không mở lại thế hệ 2.
   - **Chạy khi nào:** sau khi script chấm đã chạy thử và commit; trước hoặc sau lần mở đều được, miễn không tranh máy. Ước 20–40 phút máy.
340. **Hà Nội nhà đất** (`docs/w6/SPEC_HA_NOI.md` bản 1): người dùng **duyệt nguyên văn** (25/11/2026).
   - **Thang:** h0 → h2p; kịch bản phường chưa thấy chạy h1, h2.
   - **Tập khóa riêng** `data/lockbox/hn_nha_dat_lockbox_ids.csv`, dựng và khóa trước mọi mô hình. Chỉ mở khi người dùng nói "mở Hà Nội".
   - **Số phép thử:** 3 (2 QĐ + 1 PT). Cộng điểm 339: **43 + 35 + 3 = 81**.
   - **Bắt đầu sau khi lần chấm tập khóa tuần 6 hiện tại xong.**
   - Danh sách chấm tuần 6 giữ nguyên.

## 25/11/2026 (14): nhúng tập khóa TP. HCM xong; chạy thử lại script chấm (mục L) trên phần CV
341. **Nhúng tập khóa TP. HCM xong** (16:07; tổng 164 phút cho lần chạy tiếp từ lô 5/51).
   - 50.213 văn bản, vector (50213, 768).
   - Cổng tự động (a), (b), (c') đều bằng 0. Không văn bản nào được in hay đọc.
   - md5 (file trong cache, không vào git): `vec_che.npy` 76df073065e4748270954ba6129c5d38; `van_ban_che.parquet` e400ed48ecfebf8bd99f10bf8fc2fdb2.
   - **Chạy thử lại `src/w6/cham_tap_khoa.py thu`** (cc, nd, hcm) sau khi sửa mục L (điểm 338):
     - v1, v3, v6, v7, c3, h7 vẫn khớp OOF đã lưu, lệch 0.
     - Mọi số trùng lần chạy thử trước (điểm 337). So file đầu ra, chỉ khác các dòng mới thêm.
     - **#2:** md5 của file phạm vi, fold, nhóm của cả ba tập đều khớp.
       - Phần assert tập id có `tap == "khoa"` khớp file tập khóa chỉ chạy ở chế độ `mo`, nên chưa thử được (thử thì phải mở file tập khóa).
     - **#3:** trên phần CV không nhóm con nào dưới 30 tin.
     - **#4:** v7, chỉ biết phường − tới đoạn đường (n 6.185 và 37.002):
       - hiệu MdAPE +4,28 điểm [+2,34; +6,32];
       - hiệu MAE +0,89 [−4,49; +7,52] triệu/m².
   - **Commit script chấm.** Chờ người dùng nói "mở".

## 25/11/2026 (15): lùi lần mở tập khóa; phép đo phần dư v7; spec 7e; chạy đường cong độ thưa (ghi TRƯỚC KHI CHẠY)
342. **Người dùng quyết (25/11/2026):**
   - **Lùi lần mở tập khóa.** Không mở cho tới khi người dùng nói. Script chấm đã commit (`9ac57aa`), không đổi.
   - Ba việc, theo thứ tự:
     1. Phép đo phần dư v7 (mục dưới), chạy ngay vì nhẹ máy.
     2. Viết spec 7e (phép quyết định, một gói so với v7). Dừng chờ người dùng duyệt.
     3. Trong lúc chờ duyệt: chạy đường cong độ thưa theo điểm 339.
   - Hà Nội vẫn để sau lần chấm tập khóa.
   - **Phép đo phần dư v7** (không tính phép thử; chỉ để giải thích, **không dùng để chọn đặc trưng**). Script `src/w6/chan_doan_phan_du_v7.py`.
     - **Phần dư:** r = y − ŷ, với ŷ là OOF s42 đã lưu của v7 (`w4_2b_D_txt`). Phần trong đơn vị = r − trung bình r của đơn vị (`unit_cv`). Chỉ dùng tin ở đơn vị có ≥ 2 tin phần CV, vì ở đơn vị một tin phần này luôn bằng 0.
     - **15 ứng viên ghi trước:**
       - 2 số đo:
         - độ sâu lô = diện tích/mặt tiền (chỉ tin có mặt tiền);
         - diện tích sàn = diện tích × số tầng (chỉ tin có số tầng).
       - 13 cờ regex trên văn bản đã che của 2b (chữ thường, NFC; regex nguyên văn trong script, không sửa sau khi chạy):
         - hẻm/kiệt xe hơi (ô tô); nở hậu; tóp hậu; lô góc/hai mặt tiền; sổ hồng/đỏ riêng; chính chủ; bán gấp/cắt lỗ; nhà nát/đất trống;
         - thêm 5: kinh doanh; view sông/biển/hồ/công viên; pháp lý chưa hoàn chỉnh (vi bằng, giấy tay, chưa sổ, sổ chung); thang máy; đang cho thuê/dòng tiền.
       - **Lưu ý trùng:** v7 đã có các cờ `co_lo_goc`, `co_2_mat_tien`, `co_oto`, `co_kinh_doanh`, `co_dang_thue`, `co_can_gap`, `co_so`, `co_cap4` (regex trên văn bản chưa che). Các ứng viên tương ứng đo phần còn lại sau v7, nên kỳ vọng ρ gần 0.
     - **Chỉ số:** Spearman ρ giữa phần dư trong đơn vị và ứng viên.
       - KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị (rút chỉ số nhóm, `default_rng(42)`). Phần dư cố định, không tính lại trong từng lần.
       - Báo kèm: n, tỉ lệ tin có cờ, phần dư trong đơn vị trung bình (%) ở tin có cờ.
     - **Đọc:** ρ > 0 nghĩa là tin có cờ (hoặc giá trị lớn hơn) bị v7 đoán thấp hơn giá rao so với tin cùng đơn vị. Chỉ mô tả, không có quy tắc giữ/bỏ.
343. **Kết quả phép đo phần dư v7** (`results/w6/chan_doan_v7.csv`; results_summary AD1):
   - Mọi |ρ| ≤ 0,045. Lớn nhất là diện tích sàn: −0,0447 [−0,0710; −0,0208].
   - 7/15 ứng viên có KTC không chứa 0: diện tích sàn, hẻm xe hơi, nở hậu, lô góc, chính chủ, kinh doanh, thang máy.
   - Tóp hậu chỉ 4 tin; pháp lý chưa hoàn chỉnh chỉ 29 tin.
   - Không đổi danh sách ứng viên của 7e: dùng đủ 15, không lọc theo kết quả này.
   - Số phép thử không đổi (43).
344. **Đường cong độ thưa: cách hiện thực** (theo điểm 339; `src/w6/duong_cong_thua.py`; ghi TRƯỚC KHI CHẠY):
   - **Thứ tự nhóm trước khi xáo:** thứ tự xuất hiện của `nhom_don_vi` trong phần CV theo `load_p1`. Hoán vị `default_rng(seed).permutation(K)`.
   - **Kiểm lệch 0 trước khi chạy tiếp:** L0 và K1 ở mức 100% so với OOF đã lưu của 2a. Không khớp thì dừng (assert).
   - **Bootstrap:** cùng bộ trọng số với `bootstrap_p1` (multinomial theo nhóm đơn vị, seed 42). Điểm ước lượng là hiệu R² trên toàn mẫu.
     - In KTC của Kk − L0 ở mức 100% để đối chiếu AC4.
   - **OOF:** lưu ở `results/w6/thua/oof/` kèm md5; chỉ seed rút 42, cấu hình chính. Không ghi `registry.csv`.
   - **Hình:** `figures/fig_w6_thua_duong_cong.png`, nhãn tiếng Việt, không dùng mã nội bộ.
345. **Kết quả đường cong độ thưa** (results_summary AD2; 35 phép phân tích; số phép thử 43 → 78):
   - **Kiểm:** lệch 0 so với 2a ở mức 100%; KTC trùng AC4.
   - **(ii) K5 − K1:** 100% +0,046; 50% +0,045; 25% +0,044; 10% +0,070; 5% +0,076; 2% +0,201. Mọi KTC > 0.
   - **(iii), mức 2% so với 100%:** tọa độ +0,153 [+0,100; +0,212]; OSM +0,085 [+0,024; +0,143]; ảnh +0,042 [−0,064; +0,121] (không phân biệt được); K5 − K1 +0,155 [+0,105; +0,204].
   - **Theo mục 2.5:** được viết câu "thông tin vị trí ngoài giá có ích hơn khi dữ liệu giá thưa", với hai giới hạn:
     - chỉ cho tọa độ và OSM; ảnh không phân biệt được;
     - phần tăng chỉ bền từ mức 5% trở xuống. Ở 10%, seed 43 và 44 thấp hơn mức đầy đủ.
   - **Độ nhạy:** cấu hình nhỏ ở 2% không đổi dấu phép nào.
   - Hình chạy lại một lần chỉ để sửa nhãn trục (chồng chữ, dấu thập phân). Số liệu so với lần đầu phải trùng; kiểm bằng so file CSV.

## 25/11/2026 (16): duyệt spec 7e; ghi TRƯỚC KHI CHẠY
346. **Spec 7e** (`docs/w6/SPEC_7E.md` bản 2): người dùng duyệt (25/11/2026) kèm 4 sửa. Chép phần chính:
   - **Phép:** 1 QĐ (7e − v7) + 2 PT (7e-txt − v7, 7e-dc − v7). Số phép thử 78 → **81**; cộng Hà Nội (3): 84.
   - **Phạm vi:** phần CV nhà đất Đà Nẵng, `fold_don_vi_s42`.
   - **Nền:** v7 chạy lại qua đường code của 7e; kiểm lệch ≤ 1e-9 so với OOF đã lưu (`w4_2b_D_txt`) (sửa 1).
   - **Văn bản:** văn bản đã che của 2b, chữ thường, NFC.
     - Thẻ: chỉ `<số>` và `<đv>`; giữ nguyên như token (sửa 2). Script liệt kê lại vào log và assert.
   - **TF-IDF:** n-gram 1–3 theo âm tiết; `min_df` 20, `max_df` 0,5, `max_features` 50.000; `sublinear_tf`, chuẩn hóa l2.
   - **Ridge:** `alpha = 3`, mục tiêu y.
     - Tin kiểm tra: từ vựng, IDF và Ridge khớp trên toàn bộ tin học của fold ngoài.
     - Tin học: điểm lấy từ fold trong `GroupKFold(5, shuffle, 42)` theo nhóm đơn vị.
     - Độ nhạy `alpha` ∈ {1, 3, 10}: chỉ báo R² ngoài fold của riêng điểm Ridge.
   - **Điều chế:** 15 cột của điểm 342, không lọc. Hàm đặt ở `src/w6/w6_7e_lib.py`; regex kiểm trùng với `chan_doan_phan_du_v7.py`.
   - **Gói:** 7e = v7 + điểm Ridge + 15 cột, `V6_PARAMS`.
   - **Quy tắc giữ:** KTC 95% của ΔR² > 0 và ΔR² ≥ 0,005 (bootstrap theo cặp, 1.000 lần theo nhóm đơn vị).
     - Nếu ΔR² > 0,02: dừng, kiểm rò rỉ trước khi áp quy tắc.
   - **Báo kèm:**
     - có vượt 0,01 không;
     - ΔMdAPE, ΔMAE, ΔPPE10, ΔPPE20, kèm KTC theo cặp;
     - phân rã G* so với v7;
     - hai PT;
     - 30 cụm từ có hệ số dương và 30 âm lớn nhất (khớp trên toàn phần CV, chỉ mô tả).
   - **Nếu đạt:**
     - ghi v8 ở dạng **ỨNG VIÊN** vào decision_log và danh sách chấm;
     - **chưa** viết phần chấm v8 (sửa 3);
     - độ bền s43–s46 chạy sáng mai, sau phiên khai phá (sửa 4).
   - **Hạn:** phép chính xong trước 21h. Script in ước thời gian sau fold ngoài đầu tiên; nếu ước vượt 21h thì dừng và báo.
347. **Kết quả 7e** (results_summary AD3):
   - **7e − v7 = +0,0179 [+0,0134; +0,0233].** KTC > 0 và ≥ 0,005, nên **GIỮ**. Dưới ngưỡng dừng 0,02 (điểm ước lượng).
   - **Theo sửa 3:** v8 = 7e ghi ở dạng **ỨNG VIÊN** trong danh sách chấm (mục 2.x). **Chưa** viết phần chấm v8.
   - **Theo sửa 4:** độ bền s43–s46 chạy sáng 26/11, sau phiên khai phá.
   - **Hai PT:** 7e-txt +0,0173 [+0,0130; +0,0225] (có đóng góp); 7e-dc +0,0005 [−0,0004; +0,0014] (không phân biệt được với 0).
   - **G*:** phần giữa đơn vị 0,0328 → 0,0209.
   - **Cụm từ nặng nhất phần lớn là địa danh.** Không có chữ số hay đơn vị lọt qua che trong 60 cụm.
   - **Số phép thử: 78 → 81.**
   - **Ghi nhận:** mức tăng gấp khoảng 3 lần ước đoán ghi trước, và đầu trên KTC vượt 0,02.
     - Đề xuất kiểm thêm (mô tả, chưa làm, chờ người dùng): 7e − v7 khi bỏ 289 tin có bản gần trùng ở phần học (#6b).

## 25/11/2026 (17): ba phép đo "học thuộc" cho 7e − v7; ghi TRƯỚC KHI CHẠY
348. **Người dùng yêu cầu (25/11/2026)** ba phép ĐO mô tả. Không tính phép thử; không đổi trạng thái ỨNG VIÊN của v8. Script `src/w6/do_7e_hoc_thuoc.py`.
   - **Cách đo chung:**
     - Chỉ chấm lại trên OOF đã lưu ở `fold_don_vi_s42` (v7 = `w4_2b_D_txt`, 7e = `w6_7e`); không học lại.
     - Mỗi fold: so tin kiểm tra với tin học của chính fold đó.
     - Mỗi nhóm báo: n, ΔR² [KTC], ΔMdAPE [KTC] (bootstrap theo cặp 1.000 lần theo nhóm đơn vị, seed 42), và phần giảm SSE của nhóm trên tổng phần giảm SSE của 7e.
   - **Ba cách tách:**
     1. **Gần trùng:** có tin học với cos vector văn bản đã che ≥ 0,97 **và** diện tích lệch ≤ 1%. Hàm chép nguyên văn từ `cham_tap_khoa.py`; assert ra đúng 289 tin như lần chạy thử.
     2. **Tin mẫu:** văn bản đã che (≥ 50 ký tự) trùng nguyên văn một tin học thuộc đơn vị khác.
     3. **Tên đường xuyên phường:** khóa tên đường (phần trước "|" của `unit_cv`) có xuất hiện trong tin học. Đơn vị kiểm tra luôn chưa thấy, nên tất yếu ở phường khác. Thêm phân rã G* cho từng nhóm.
   - **Đọc (ghi trước, theo người dùng):**
     - Nếu ở nhóm KHÔNG gần trùng hoặc KHÔNG tin mẫu mà ΔR² vẫn ≥ 0,01, thì loại khả năng học thuộc.
     - Nếu phần tăng dồn ở nhóm CÓ gần trùng hoặc CÓ tin mẫu, thì dừng và báo người dùng.
       - **Định nghĩa "dồn"** (LLM ghi trước khi chạy): nhóm CÓ chiếm ≥ 50% tổng phần giảm SSE của 7e so với v7.
   - **Điểm Ridge theo fold:** script 7e chỉ giữ trong bộ nhớ, **chưa lưu**. Sáng 26/11, khi chạy độ bền s43–s46, lưu luôn cho s42–s46 vào `cache/w6/7e_diem_ridge__<lần chia>.parquet` kèm md5, để phép gộp với kết quả khai phá dùng lại, không tính lần hai.
     - Mỗi file gồm: tin học (điểm lồng nhau) và tin kiểm tra (điểm từ mô hình khớp trên toàn bộ tin học), theo từng fold.
     - Với s42: điểm tính lại phải khớp OOF 7e đã lưu khi chạy lại LightGBM (kiểm lệch ≤ 1e-9).
349. **Kết quả ba phép đo học thuộc** (results_summary AD3):
   - **Gần trùng:** nhóm KHÔNG có ΔR² +0,0178 [+0,0133; +0,0235]; nhóm CÓ (289 tin) chiếm 1,3% phần giảm SSE.
   - **Tin mẫu:** chỉ 6 tin; nhóm KHÔNG có ΔR² +0,0179; nhóm CÓ chiếm 0,1%.
   - **Theo luật ghi trước:** loại khả năng học thuộc; không dồn ở nhóm CÓ; không dừng.
   - **Tên đường xuyên phường:**
     - tên đường có trong tin học (32.112 tin): ΔR² +0,0210, chiếm 91,7% phần giảm SSE;
     - không có (11.075 tin): +0,0076 [+0,0041; +0,0119].
     - Ghi nhận: phần lớn mức tăng của 7e là mức giá theo tên đường xuyên phường, một cấp mà mức giá khu vực hiện không có.
   - v8 vẫn là ỨNG VIÊN; số phép thử không đổi (81).

## 25/11/2026 (18): kiểm trung thực v8/7e; ghi TRƯỚC KHI CHẠY
350. **Người dùng yêu cầu (25/11/2026, xong trước khoảng 21h15).** Các phép ĐO, không đổi luật giữ, không tính phép thử. Script `src/w6/kiem_7e_trung_thuc.py`.
   1. **Quét giá lọt qua chữ** (`quet`):
      - Trên toàn bộ từ vựng TF-IDF của 7e (khớp trên toàn phần CV, alpha 3), liệt kê mọi n-gram có một token thuộc danh sách sau, hoặc chứa "thương lượng":
        - từ giá: tỷ, tỉ, triệu, tr, củ, giá; LLM thêm nghìn, ngàn;
        - số viết bằng chữ: một, hai, ba, bốn, năm, sáu, bảy, tám, chín, mười, trăm, rưỡi, mốt, lăm; LLM thêm biến thể tư, bẩy, mươi.
      - Báo số tin chứa mỗi n-gram và hệ số Ridge.
      - **Thẻ `<đv>`** (đọc luật `src/w4/w4_2b_che.py`):
        - đơn vị rõ, che ở mọi chỗ: tỷ, tỉ, triệu, trieu, nghìn, ngàn, vnđ, vnd, m2, m², mét vuông;
        - đơn vị mơ hồ, chỉ che khi đứng ngay sau số: ty, tr, đồng, đ, ha, sào, công, mét.
        - Đơn vị giá và đơn vị diện tích bị gộp chung vào một thẻ.
   2. **Bỏ cụm từ giá** (`bo_gia`):
      - Chạy lại 7e-txt (v7 + điểm Ridge lồng nhau) sau khi loại khỏi từ vựng mọi n-gram ở mục 1. Cách loại: bỏ cột sau khi khớp từ vựng, rồi mới chuẩn hóa l2. Báo ΔR² so với v7 [KTC].
      - **Ghi trước:** nếu ΔR² < 0,0173 − 0,003 = 0,0143 thì có rò rỉ giá; dừng và báo.
   3. **Phép giả** (`gia`):
      - Xáo văn bản giữa các tin phần CV (`default_rng(42).permutation`), chạy lại đúng pipeline 7e-txt. 32 PCA vector văn bản của v7 giữ nguyên, không xáo.
      - **Ghi trước:** |ΔR²| ≤ 0,002 là đạt.
      - Bỏ mục 3 nếu ước thời gian vượt 21h30 (mỗi lượt khoảng 13 phút; chỉ bắt đầu nếu trước 21:17).
   - PT "mức giá theo tên đường" và độ bền s43–s46 để sáng 26/11.
351. **Kết quả kiểm trung thực 7e** (results_summary AD3):
   - **Quét:** không còn đơn vị giá trong từ vựng. Cụm "giá …" nặng nhất là lời quảng cáo không kèm độ lớn.
   - **Bỏ cụm từ giá:** 7e-txt còn +0,0172 [+0,0128; +0,0226], trên ngưỡng 0,0143, nên không thấy rò rỉ giá.
   - **Phép giả:** +0,0004 [−0,0001; +0,0010], đạt.
   - v8 vẫn là ỨNG VIÊN; luật giữ không đổi; số phép thử không đổi (81).
   - PT "mức giá theo tên đường" và độ bền s43–s46 (kèm lưu điểm Ridge s42–s46) để sáng 26/11.

## 25/11/2026 (19): sửa nhỏ theo kiểm toán; PT "mức giá theo tên đường"; độ bền 7e s43–s46; ghi TRƯỚC KHI CHẠY
352. **Người dùng yêu cầu (25/11/2026).** Máy rảnh đến 22:50, dừng cứng lúc đó. Script `src/w6/w6_7e_ben.py --han 22:50`; lần chia nào xong thì lưu, phần chưa xong để sáng mai.
   1. **Sửa nhỏ (theo kiểm toán độc lập):**
      - **Hạn giờ:** `w6_7e_phep_thu.py` bỏ hạn cố định 21:00, đổi thành tham số tùy chọn `--han HH:MM`. Không chạy lại script này.
      - **KTC cho hiệu phần giữa và phần trong (7e − v7):** cùng bộ rút mẫu như T11b, hàm chung `src/w6/w6_phan_ra.py`, tính trên OOF đã lưu.
      - **Thêm assert:** G + T = Σr²; mỗi `unit_cv` chỉ thuộc một nhóm đơn vị.
   2. **PT ghi trước "mức giá theo tên đường"** (không dùng văn bản; hàm `te_duong` trong `src/w6/w6_7e_lib.py`):
      - **Khóa:** tên đường chuẩn hóa, bỏ phường = phần trước "|" của `unit_cv`.
      - **Giá trị:** mức phường của `LocationEncoder` (khớp trên tập khớp) cộng hiệu ứng đường. Hiệu ứng là trung bình phần dư sau mức phường, co bằng `_shrink`, chỉ khớp trên tin định vị tới đoạn đường.
      - Đường chưa thấy: hiệu ứng 0, tức nhận mức phường. Tin chỉ định vị tới phường: NaN.
      - **Không rò rỉ:** tin học nhận giá trị ngoài fold trong (`GroupKFold(5, shuffle, 42)` theo nhóm đơn vị, như `location_features_p1`); tin kiểm tra nhận giá trị khớp trên toàn tin học.
      - Một cấu hình cố định, không tinh chỉnh.
      - **Hai PT:** (a) v7 + te_duong so với v7; (b) v8 (= 7e) + te_duong so với v8. Mỗi phép kèm ΔR² [KTC] và phân rã giữa/trong (KTC cho hiệu).
        - Phép (b) cần điểm Ridge s42, nên tính sau bước lưu điểm s42.
      - **Đọc:**
        - (a): so với 7e-txt (+0,0173) để biết tên đường lấy lại được bao nhiêu phần mức tăng.
        - (b): ΔR² ≈ 0 (KTC chứa 0) nghĩa là văn bản đã nắm gần hết tên đường.
      - **Số phép thử: 81 → 83.**
   3. **Độ bền 7e ở s43–s46** (spec 7e mục 5): 7e − v7, cùng cấu hình; v7 chạy lại ở từng lần chia.
      - **Lưu điểm Ridge** (tin học: điểm lồng; tin kiểm tra: điểm từ mô hình khớp trên toàn tin học) cho s42–s46 vào `cache/w6/7e_diem_ridge__<lần chia>.parquet`, kèm `.json` md5.
      - **Kiểm s42:** điểm tính lại phải cho lại đúng OOF của 7e, lệch ≤ 1e-9; không khớp thì dừng.
      - **Hạn:** mỗi lần chia chỉ bắt đầu nếu ước xong trước 22:50.
353. **Kết quả điểm 352:**
   - **Hiệu G* (7e − v7):** Δgiữa −0,0119 [−0,0161; −0,0084]; Δtrong −0,0060 [−0,0081; −0,0040]. Các assert đều qua.
   - **PT mức giá theo tên đường:**
     - (a) v7 + te_duong − v7: +0,0012 [−0,0002; +0,0027];
     - (b) v8 + te_duong − v8: +0,0005 [−0,0001; +0,0012].
     - Cả hai không phân biệt được với 0. Tên đường chỉ lấy lại khoảng 7% mức tăng của 7e-txt.
     - **Đính chính cách đọc ở điểm 349:** mức tăng của 7e không phải chủ yếu là mức giá theo tên đường xuyên phường. Con số 92% chỉ là tương quan theo nhóm tin.
     - Số phép thử 81 → **83**.
   - **Độ bền 7e − v7:** s43 +0,0186; s44 +0,0203; s45 +0,0166; s46 +0,0159.
     - Trung bình +0,0179; KTC > 0 ở 4/4; ≥ 0,005 ở 4/4.
     - Điểm Ridge s42–s46 đã lưu kèm md5. s42 tính lại cho 7e lệch 0.
   - v8 vẫn là **ỨNG VIÊN** (chờ gộp với kết quả khai phá).
   - Xong lúc 22:03, trước hạn 22:50; không còn phần nào để sáng mai.
354. **Phép quyết định gộp kết quả khai phá vào v8 (26/11/2026; ghi TRƯỚC KHI CHẠY).** Nguồn: `experiments/khai_pha/BAO_CAO_KHAI_PHA.md` (41 ý sàng lọc, 10 đủ chuẩn, 3 đề xuất giữ: T06, T07, T08; nền khai phá là v7).
   0. **Chuyển code:** hàm tạo đặc trưng T06, T07, T08 (cùng `Ctx`, `fit_predict`, `lay_che`, `_nho`, `tieu_de_che`, `TOKEN`, `_tfidf`, `cot_t06`, `cot_ridge_tfidf`, `y_cot`) đưa vào `src/w6/w6_gop_lib.py`.
      - **Nguyên văn, không chép tay:** đoạn mã do `src/w6/w6_gop_tao_lib.py` sinh bằng `ast.get_source_segment` từ `experiments/khai_pha/kp_lib.py` và `kp_y_tuong.py`; `kiem_nguyen_van()` trích lại và so từng ký tự mỗi lần chạy.
      - **Cấu hình như `KHO_Y_TUONG.md`:**
        - T06: TF-IDF văn bản đã che, n-gram 1–2, min_df 20, max_df 0,5, max_features 50.000, sublinear tf → `TruncatedSVD(64, random_state=42)`, khớp trên tin học; cột `svd_00…63`.
        - T07: cùng TF-IDF; `Ridge(alpha=3)`, mục tiêu y − trung bình y của đơn vị (đơn vị ≥ 2 tin), lồng 5 fold trong theo nhóm đơn vị; cột `diem_tfidf_trong`.
        - T08: tiêu đề che bằng đúng hàm `che` của `w4_2b_che.py`; TF-IDF n-gram 1–3, min_df 10, max_features 30.000; `Ridge(alpha=3)`, mục tiêu y, lồng như T07; cột `diem_tieu_de`.
      - Khác duy nhất: tiêu đề đã che tính lại ở `cache/w6/gop/` (có assert hàm che tái tạo văn bản đã che), rồi so với cache của khai phá.
      - **Kiểm:** v7 + từng ý chạy qua code mới khớp OOF đủ chuẩn của khai phá ở s42, lệch ≤ 1e-9; v8 qua code mới khớp OOF 7e, lệch ≤ 1e-9. Không khớp thì dừng.
   1. **QĐ:** v9 = v8 + T06 + T07 + T08, so với v8.
      - V6_PARAMS; `fold_don_vi_s42`; bootstrap theo cặp 1.000 lần theo nhóm đơn vị, seed 42.
      - v8 = 7e: điểm Ridge 7e đã lưu (`cache/w6/7e_diem_ridge__fold_don_vi_s42.parquet`, kiểm md5) + 15 cột điều chế. Thứ tự cột v9: cột v8, rồi `svd_00…63`, `diem_tfidf_trong`, `diem_tieu_de`.
      - **Luật giữ:** KTC 95% của ΔR² nằm hẳn trên 0 **và** ΔR² ≥ 0,005 (thành phần tốn kém).
      - **Ước đoán ghi trước:** +0,002 đến +0,005, chủ yếu từ T07; khả năng qua luật khoảng 30%.
   2. **PT mô tả:** v8 + T06, v8 + T07, v8 + T08, mỗi phép so với v8.
      - Cả 4 phép: ΔMdAPE, ΔMAE, ΔPPE10, ΔPPE20 [KTC, cùng bộ trọng số với bootstrap_p1] và phân rã giữa/trong đơn vị (G*, KTC cho hiệu, `w6_phan_ra.py`).
   3. **Số phép thử: 83 + 1 QĐ + 3 PT = 87.** Phiên khai phá ghi một dòng riêng ở CHI_MUC: "khám phá, không phải QĐ: 41 ý sàng lọc, 10 đủ chuẩn, 3 đề xuất giữ" (không cộng vào số phép thử).
   4. **Chỉ khi v9 được giữ** (`python src/w6/w6_gop_phep_thu.py them`; script tự dừng nếu không giữ):
      - **Quét cụm từ giá** trên từ vựng tiêu đề (cấu hình T08, TF-IDF + Ridge alpha 3 khớp trên toàn phần CV), dùng nguyên văn `GIA`, `SO_CHU`, `la_gia` của `kiem_7e_trung_thuc.py`. Đọc ghi trước: các cụm chứa đơn vị giá (tỷ, tỉ, triệu, tr, củ, nghìn, ngàn) chiếm ≥ 1% tổng |hệ số| thì nghi rò rỉ, báo người dùng, v9 chưa là mô hình cuối.
      - **Phép giả:** xáo văn bản đã che và tiêu đề (cùng một hoán vị `default_rng(42)`) chỉ cho phần thêm T06–T08; phần v8 (điểm Ridge, 15 cột điều chế, PCA văn bản) giữ nguyên. v9-giả − v8 phải có **|ΔR²| ≤ 0,002**; không đạt thì báo người dùng.
      - **Độ bền s43–s46:** v9 − v8 ở từng lần chia, dùng lại điểm Ridge 7e đã lưu; v8 chạy lại ở từng lần chia. Mô tả, không đổi quyết định; ΔR² ≤ 0 ở ≥ 2/4 lần chia thì báo người dùng trước khi coi v9 là mô hình cuối.
      - Ba phép này là phép đo, số phép thử không đổi.
   5. **Không giữ thì v8 là mô hình cuối.** Chưa viết phần chấm tập khóa.
   - Script: `src/w6/w6_gop_phep_thu.py chinh|them`, `w6_gop_lib.py`, `w6_gop_tao_lib.py` → `results/w6/gop*.csv`, `log_gop.txt`; OOF `results/w2/oof_p1/w6_v9*`, `w6_v8_T0*`.
355. **Kết quả điểm 354 (26/11/2026, xong 08:08):**
   - **Kiểm chuyển code đều qua:** đoạn nguyên văn trùng mã khai phá; tiêu đề che tính lại trùng cache khai phá (43.187 tin); v7 + T06, v7 + T07, v7 + T08 qua code mới lệch 0 so với OOF đủ chuẩn của khai phá; v8 qua code mới lệch 0 so với OOF 7e.
   - **QĐ v9 − v8: +0,0028 [+0,0014; +0,0043]** (R² 0,8648 → 0,8677). KTC > 0 nhưng ΔR² < 0,005 → **KHÔNG GIỮ. v8 là mô hình cuối nhà đất.** Nằm trong khoảng ước đoán ghi trước (+0,002 đến +0,005).
   - **PT so với v8:** T06 +0,0017 [+0,0008; +0,0026] (có đóng góp); T07 +0,0005 [−0,0005; +0,0015]; T08 +0,0008 [−0,0001; +0,0018] (hai ý sau không phân biệt được với 0).
     - Ước đoán "chủ yếu từ T07" **sai**: T07 đóng góp ít nhất; T06 lớn nhất.
     - Trên nền v7, ba ý cho +0,0077 / +0,0076 / +0,0116 (khai phá). Trên nền v8 chỉ còn +0,0017 / +0,0005 / +0,0008: phần lớn thông tin đã nằm trong điểm Ridge của 7e.
     - Phân rã: v9 − v8 giảm phần trong (−0,0026 [−0,0036; −0,0016]), phần giữa không đổi (−0,0003 [−0,0012; +0,0006]). T07 làm phần giữa tăng (+0,0010 [+0,0004; +0,0017]) và phần trong giảm (−0,0015).
   - Số phép thử **87**. Bước 4 (quét giá tiêu đề, phép giả, độ bền v9) **không chạy**, theo luật ghi trước.
   - OOF `results/w2/oof_p1/w6_v9__fold_don_vi_s42`, `w6_v8_T0{6,7,8}__fold_don_vi_s42`. Chưa viết phần chấm tập khóa.
356. **Phần chấm v8 nhà đất** (26/11/2026; SPEC_7E mục 7; ghi trước khi chạy thử; tập khóa VẪN ĐÓNG, chờ người dùng nói "mở").
   - **v8 là mô hình cuối nhà đất** (điểm 355). Nhà đất chấm v1, v3, v6, v7, v8, kèm cặp **v8 − v7** (thêm vào v3 − v1, v6 − v3, v7 − v6). T0, U0 vẫn chỉ cho v6.
   - **Code** (`src/w6/cham_tap_khoa.py`, hàm của `src/w6/w6_7e_lib.py`):
     - Tin học (toàn phần CV): điểm Ridge ngoài 5 fold trong (`GroupKFold(5, shuffle=True, random_state=42)` theo nhóm đơn vị).
     - Tin tập khóa: TF-IDF (cấu hình 7e) + `Ridge(alpha=3)` khớp trên toàn phần CV, áp lên văn bản đã che của tập khóa (`cache/w6/dn/van_ban_che.parquet`, do `che_nhung_tap_khoa.py dn` tạo lúc mở, chỉ qua cổng tự động; script không in văn bản).
     - 15 cột điều chế của tập khóa: `w6_7e_lib.dieu_che` trên văn bản đã che (NFC, chữ thường), có `kiem_trung()`.
     - Tách hàm `w6_7e_lib.diem_mot(b, txt, y, tr, te)` (một cặp tin học / tin chấm); `diem_ridge` gọi lại hàm này, cùng phép tính.
   - **Giữ mọi chỉ số và assert đã có** (md5, tập id, nhóm con < 30 tin, #6a, #6b). Thêm: phân rã G* của v8; v8 cạnh v7 ở mục 2.2 (a) và (b), kèm hiệu "chỉ biết phường − tới đoạn đường" cho v8.
   - **Chạy thử chế độ CV:** mỗi fold s42 đóng vai tập khóa; dự đoán v8 gộp 5 fold phải khớp OOF 7e, lệch ≤ 1e-9 (assert).
   - **Kết quả chạy thử (26/11, 1.601 giây):** v1, v3, v6, v7, v8 đều khớp OOF đã lưu, lệch 0. v8: R² 0,8648, MdAPE 12,84%; v8 − v7 +0,0179 [+0,0134; +0,0233] (trùng 7e). #6b: 289 tin gần trùng (0,67%), bỏ đi còn v8 − v7 +0,0178. Phân rã v8: phần giữa 15,5% (v7 21,4%). Phần chấm v8 sẵn sàng; chờ "mở".
357. **QĐ TP. HCM h8 − h7** (26/11/2026; ghi TRƯỚC KHI CHẠY; tập khóa vẫn đóng).
   - **h8 = h7 + đúng cấu hình 7e:** điểm Ridge TF-IDF văn bản đã che (cấu hình `w6_7e_lib.tfidf`, alpha 3; tin học nhận điểm ngoài 5 fold trong theo nhóm đơn vị, seed 42; tin kiểm tra nhận điểm khớp trên toàn tin học) + 15 cột điều chế (`w6_7e_lib.dieu_che`, có `kiem_trung()`). `V6_PARAMS`.
     - Văn bản: `cache/w4/hcm/h7_van_ban_che.parquet` (cùng văn bản đã che của h7), NFC, chữ thường.
     - Dữ liệu, cột H2, mức giá khu vực, PCA 32 chiều: đúng như `src/w4/hcm_h7_phep_thu.py`.
     - Regex 15 cột giữ nguyên như Đà Nẵng (không chỉnh cho TP. HCM; ví dụ "kiệt" ít gặp ở TP. HCM). Đây là giới hạn ghi sẵn.
   - **Kịch bản và fold như h7:** phần CV TP. HCM (256.354 tin), `fold_don_vi_s42`, bootstrap theo cặp 1.000 lần theo nhóm đơn vị, seed 42.
   - **Kiểm:** h7 chạy lại trong script lệch ≤ 1e-9 so với `results/w4/oof_hcm/h7__fold_don_vi_s42.parquet`; không khớp thì dừng.
   - **Luật giữ (như 7e):** KTC 95% của ΔR² > 0 **và** ΔR² ≥ 0,005.
   - **Ước đoán ghi trước:** +0,005 đến +0,02.
   - **Báo kèm:** ΔMdAPE, ΔMAE, ΔPPE10, ΔPPE20 [KTC, cùng bộ trọng số với bootstrap_r2]; phân rã giữa/trong đơn vị (G*, KTC cho hiệu, `w6_phan_ra.py`).
   - **Số phép thử: 87 → 88.**
   - **Nếu giữ:**
     - Phép giả: xáo văn bản giữa các tin (`default_rng(42).permutation`), chạy h7 + điểm Ridge trên văn bản đã xáo (như phép giả của 7e: chỉ phần văn bản, không 15 cột điều chế), so với h7; phải có |ΔR²| ≤ 0,002, không đạt thì báo người dùng.
     - Thêm h8 vào danh sách chấm và phần chấm TP. HCM của `cham_tap_khoa.py` (cách làm như v8, văn bản tập khóa `cache/w6/hcm/van_ban_che.parquet`); chạy thử chế độ CV, h8 khớp OOF ≤ 1e-9; rồi commit.
   - **Không giữ:** h7 giữ nguyên là bậc cuối TP. HCM.
   - **Chi phí:** 30 lần khớp TF-IDF + Ridge trên khoảng 165–205 nghìn văn bản; ước 1–1,5 giờ. Chạy sau khi chạy thử phần chấm nhà đất xong (tránh tranh RAM).
   - Script `src/w6/w6_h8_phep_thu.py chinh|gia` → `results/w6/h8*.csv`, `log_h8.txt`; OOF `results/w4/oof_hcm/h8__fold_don_vi_s42.parquet`.
358. **Kết quả điểm 357 (26/11/2026, 09:42–10:46):**
   - **Kiểm:** h7 chạy lại lệch 0 so với OOF đã lưu. Riêng điểm Ridge (tin kiểm tra, gộp 5 fold) có R² 0,7474.
   - **h8 − h7 (QĐ):** R² 0,8004 → 0,8415; **ΔR² +0,0411 [+0,0373; +0,0450]**.
     - ΔMdAPE −1,49 [−1,64; −1,35]; ΔMAE −3,82 [−4,16; −3,51] triệu/m²; ΔPPE10 +3,00 [+2,70; +3,32]; ΔPPE20 +4,18 [+3,85; +4,52].
     - Phân rã: Δgiữa −0,0085 [−0,0101; −0,0069]; Δtrong −0,0326 [−0,0351; −0,0304]. Phần giữa 12,5% → 10,4%.
   - **Theo luật giữ ghi ở điểm 357, h8 qua** (KTC > 0 và ≥ 0,005). **Nhưng chưa coi là bậc cuối:**
     - ΔR² gấp đôi cận trên của ước đoán ghi trước (+0,02).
     - Luật của 7e (`w6_7e_phep_thu.py`, spec 7e) có điều khoản "ΔR² > 0,02 thì DỪNG, kiểm rò rỉ trước khi áp luật". Điểm 357 viết "luật giữ như 7e" nhưng **bỏ sót điều khoản này**: lỗi khai báo của LLM, ghi lại ở đây.
     - Áp điều khoản đó: dừng trước khi thêm h8 vào danh sách chấm và phần chấm; chờ người dùng quyết các phép kiểm rò rỉ.
   - Số phép thử **88**. OOF `results/w4/oof_hcm/h8__fold_don_vi_s42.parquet`; điểm Ridge từng fold ở `cache/w6/hcm_h8/` (không vào git).
359. **Kiểm rò rỉ h8 TP. HCM** (người dùng duyệt 26/11/2026; ghi TRƯỚC KHI CHẠY; **các phép Đo, không tính phép thử**, số phép thử giữ 88). Script `src/w6/w6_h8_kiem.py a|txt|bo_gia` và `w6_h8_phep_thu.py gia` → `results/w6/h8_kiem_*.csv`, `h8_gia.csv`, `log_h8_kiem.txt`.
   - **Thứ tự rẻ trước. Mục nào lộ rò rỉ thì DỪNG và báo, không chạy tiếp.** Phần CV TP. HCM, `fold_don_vi_s42`; KTC bootstrap theo cặp 1.000 lần theo nhóm đơn vị, seed 42.
   - **A1. Cổng che số** trên văn bản đã che của h7 (`cache/w4/hcm/h7_van_ban_che.parquet`, chưa chữ thường):
     - đếm văn bản (a) còn chữ số; (b) còn đơn vị rõ tỷ, tỉ, triệu, m2, m² ở mọi chỗ, hoặc "tr" ngay sau `<số>`; (c) còn lóng tỏi, củ, k, vuông, lít ngay sau `<số>` (từng từ riêng). Mô tả thêm: "tr" đứng riêng, không sau `<số>` (thường là chữ viết tắt).
     - **Dừng nếu** (a) hoặc (b) > 0 (lớp che phải bảo đảm 0), hoặc (c) ≥ 0,1% số văn bản. Dưới 0,1% thì đi tiếp; mục 4 bỏ các từ lóng này.
     - Ví dụ khớp (đoạn ±40 ký tự, phần CV) chỉ lưu ở `cache/w6/hcm_h8/cong_vi_du.txt` (không vào git).
   - **A2. Quét từ vựng:** TF-IDF cấu hình 7e + Ridge alpha 3 khớp trên toàn phần CV TP. HCM; `GIA`, `SO_CHU`, `la_gia` nguyên văn của `kiem_7e_trung_thuc.py` (gồm số viết bằng chữ).
     - **Dừng nếu** có cụm mà `<số>` hoặc một từ số bằng chữ đứng liền ngay trước một đơn vị giá (tỷ, tỉ, triệu, tr, nghìn, ngàn, củ, tỏi, lít, k); hoặc các cụm chứa đơn vị giá chiếm ≥ 1% tổng |hệ số|.
     - Báo thêm (mô tả): tỉ lệ |hệ số| của cụm `la_gia` (Đà Nẵng 4,1%), 20 cụm có |hệ số| lớn nhất.
   - **A3. Gần trùng và tin mẫu** (chấm lại OOF h7, h8 đã lưu; định nghĩa như phép đo của 7e, điểm 348): gần trùng = có tin học với cos vector văn bản đã che ≥ 0,97 và diện tích lệch ≤ 1% (`gan_trung` nguyên văn của `cham_tap_khoa.py`); tin mẫu = văn bản đã che ≥ 50 ký tự trùng nguyên văn một tin học ở đơn vị khác.
     - Mỗi nhóm CÓ / KHÔNG: n, ΔR² [KTC], phần giảm SSE của nhóm / tổng, phân rã giữa/trong (KTC cho hiệu).
     - **Ghi trước:** nhóm KHÔNG còn ΔR² ≥ 0,02 thì loại khả năng học thuộc; nhóm CÓ chiếm ≥ 50% phần giảm SSE thì dừng. **Thêm (LLM):** nhóm KHÔNG < 0,02 (không loại được) cũng dừng và báo.
   - **B (chỉ khi A sạch):**
     - **B4. Bỏ cụm từ giá:** mốc = h7 + điểm Ridge đủ từ vựng (điểm đã lưu của h8, không 15 cột điều chế; "h8-txt"). Chạy lại h7 + điểm Ridge với từ vựng bỏ mọi cụm `la_gia` của 7e **và** mọi cụm chứa từ lóng mục 1 (bỏ cột trước, rồi chuẩn hóa l2, như 7e). **Rò rỉ nếu** ΔR² (so với h7) thấp hơn mốc h8-txt quá 0,003.
     - **B5. Phép giả** (điểm 357): xáo văn bản giữa các tin (`default_rng(42)`), h7 + điểm Ridge trên văn bản đã xáo; đạt nếu |ΔR²| ≤ 0,002.
   - **Cả 5 qua** thì mới thêm h8 vào danh sách chấm và phần chấm TP. HCM, chạy thử CV (h8 khớp OOF ≤ 1e-9), rồi commit.
360. **Kết quả điểm 359, phần A, mục 1: DỪNG** (26/11/2026, 10:55; `results/w6/h8_kiem_cong.csv`, `log_h8_kiem.txt`).
   - (a) còn chữ số: **0**; (b) đơn vị rõ tỷ/tỉ/triệu/m2/m²: **0**; "tr" ngay sau `<số>`: **0**. Lớp che hoạt động đúng với những gì nó che.
   - (c) lóng ngay sau `<số>`: **17.699 văn bản (6,90%)**, vượt ngưỡng 0,1% → dừng theo luật ghi trước; mục 2, 3 và phần B chưa chạy.
     - Theo từ: vuông 16.853; tỏi 636; củ 183; k 78; lít 11.
     - Đếm mô tả thêm sau khi dừng (cùng văn bản, không đổi luật): 15.353 văn bản có "`<số>` vuông vức/đẹp…" (cụm tả hình dạng lô: "Diện tích: `<số>` x `<số>` vuông vức"), 1.669 có "`<số>` vuông" khác (có thể là lóng diện tích "<số> vuông" = m²).
     - **Lóng giá thật (tỏi, củ, k, lít): 906 văn bản (0,35%)**, vẫn trên ngưỡng 0,1%. Ví dụ phần CV: "Giá bán: `<số>` Tỏi". Lớp che `w4_2b_che.py` không có các từ này trong danh sách đơn vị.
   - "tr" đứng riêng, không sau `<số>`: 63 văn bản (mô tả).
   - Chờ người dùng quyết. h8 chưa thành bậc cuối; tập khóa vẫn đóng.
361. **h8s: ứng viên chính thức thay h8 (người dùng chọn hướng 1 có sửa, 26/11/2026; ghi TRƯỚC KHI CHẠY).**
   - **Định nghĩa:** h8s = h8 nhưng TF-IDF loại khỏi từ vựng (i) mọi n-gram chứa "tỏi" hoặc "lít"; (ii) mọi n-gram chứa cặp liền "`<số>` củ" hoặc "`<số>` k".
     - KHÔNG loại "củ", "k" đứng riêng (Củ Chi; "k" = "không"); KHÔNG loại "vuông" (vuông vức, hình dạng lô).
     - Cách loại như phép bỏ cụm giá của 7e: TF-IDF cấu hình 7e với `norm=None`, bỏ cột (sau bước chọn 50.000 cụm), rồi chuẩn hóa l2; Ridge alpha 3; lồng 5 fold trong theo nhóm đơn vị. Cộng 15 cột điều chế như h8.
     - Lớp che và vector của h7 giữ nguyên.
   - **Giới hạn ghi sẵn:** 906 tin phần CV TP. HCM (0,35%) có lóng giá ngay sau `<số>` (tỏi 636, củ 183, k 78, lít 11) mà lớp che không che. h8s loại các cụm này khỏi từ vựng; vector văn bản 768 chiều của h7 (và PCA 32) vẫn nhúng từ văn bản còn các từ này. Tập khóa TP. HCM có thể có tỉ lệ tương tự.
   - **Số phép thử: 88 → 89** (h8s − h7 là một QĐ mới; h8 − h7 vẫn tính).
   - **Thứ tự; mục nào lộ rò rỉ thì DỪNG và báo** (`src/w6/w6_h8s.py a|qd|gia`):
     - **A2. Quét từ vựng:** như điểm 359 A2, nhưng **luật dừng áp trên từ vựng h8s** (sau khi loại (i), (ii)). Dừng nếu còn cụm có `<số>` hoặc số bằng chữ liền ngay trước đơn vị giá (tỷ, tỉ, triệu, tr, nghìn, ngàn, củ, tỏi, lít, k), hoặc cụm chứa đơn vị giá chiếm ≥ 1% tổng |hệ số|. Từ vựng đầy đủ: chỉ báo số cụm bị loại.
     - **A3. Gần trùng và tin mẫu** trên OOF h8 đã lưu: như điểm 359 A3, cùng ngưỡng (nhóm KHÔNG < 0,02 hoặc nhóm CÓ ≥ 50% phần giảm SSE thì dừng).
     - **A3b. 906 tin lóng giá:** n, ΔR² [KTC], tỉ lệ phần giảm SSE của h8 − h7. **Ngưỡng ghi trước (LLM):** dừng nếu nhóm này chiếm ≥ 3,5% phần giảm SSE (gấp 10 lần tỉ lệ số tin 0,35%).
     - **B4. QĐ h8s − h7** (chỉ khi A sạch): `V6_PARAMS`, `fold_don_vi_s42`, bootstrap theo cặp 1.000 lần theo nhóm đơn vị; luật giữ như 7e: KTC > 0 và ΔR² ≥ 0,005. Báo kèm ΔMdAPE, ΔMAE, ΔPPE10/20 [KTC], phân rã giữa/trong; báo thêm h8s − h8 (mô tả).
       - **Điều khoản ΔR² > 0,02 (như 7e): dừng và kiểm.** Phần "kiểm" = các mục A (chạy trước) và phép giả B5. Luật giữ chỉ áp khi B5 đạt.
     - **B5. Phép giả cho h8s:** xáo văn bản giữa các tin (`default_rng(42)`), h7 + điểm Ridge h8s trên văn bản đã xáo; đạt nếu |ΔR²| ≤ 0,002.
   - **Cả B4, B5 qua** thì thêm h8s vào danh sách chấm và phần chấm TP. HCM (`cham_tap_khoa.py`), chạy thử CV (h8s khớp OOF ≤ 1e-9), rồi commit.
   - Mục 4 của điểm 359 (bỏ mọi cụm `la_gia` + lóng) **không chạy**; h8s thay thế.
362. **Kết quả phần A của điểm 361 và tối ưu tốc độ (26/11/2026; người dùng yêu cầu: tối ưu, KHÔNG đổi kết quả).**
   - **Phần A sạch** (`results/w6/h8s_quet.csv`, `h8s_hoc_thuoc.csv`, `log_h8s.txt`):
     - A2: từ vựng đầy đủ 50.000 cụm, h8s loại 8 (trong đó 6 cụm có số liền đơn vị giá). Từ vựng h8s: 0 cụm số liền đơn vị giá; cụm có đơn vị giá 0,35% tổng |hệ số| (< 1%); cụm `la_gia` 4,7% (Đà Nẵng 4,1%).
     - A3: gần trùng 1.920 tin, nhóm KHÔNG +0,0410, nhóm CÓ 0,8% phần giảm SSE; tin mẫu 69 tin, nhóm KHÔNG +0,0411, nhóm CÓ 0,0%. Loại khả năng học thuộc.
     - A3b: 906 tin lóng giá: h8 − h7 +0,0012 [−0,0117; +0,0147], chiếm 0,01% phần giảm SSE (ngưỡng 3,5%).
   - **Tối ưu tốc độ điểm Ridge:**
     - **Song song theo fold: không làm.** Máy 8 nhân logic (4 vật lý), RAM 15,7 GB nhưng chỉ còn 3,6–5,1 GB trống. Một tiến trình TF-IDF cần khoảng 2,5 GB đỉnh, nên giữ ≥ 2 GB trống chỉ cho 1 tiến trình.
     - **Đo một lần khớp** (156 nghìn văn bản, `src/w6/w6_h8_do_toc_do.py`, `results/w6/log_h8_toc_do.txt`): TF-IDF khớp 59 giây + áp 11 giây; Ridge 3 giây. Tách cụm chiếm khoảng 96%.
     - **Cách mới** (`src/w6/w6_tfidf_nhanh.py`): tách cụm một lần trên toàn phần CV, lọc trước cụm có < 20 văn bản (256.354 × 199.349 cụm, nnz 67,5 triệu; 173 giây; `cache/w6/hcm_h8/kho_dem_cv.npz`, không vào git). Mỗi lần khớp: chọn cột theo đúng `CountVectorizer._limit_features` (min_df 20, max_df 0,5, 50.000 cụm), IDF bằng `TfidfTransformer` của sklearn trên tin khớp.
     - **Phát hiện khi kiểm:** bản đầu lệch 5,6e-4 dù từ vựng và mọi giá trị trùng tuyệt đối. Nguyên nhân là thứ tự phần tử trong từng dòng: sklearn xếp theo lần xuất hiện đầu tiên của cụm trong tập khớp, và bộ giải Ridge (lặp, dung sai 1e-4) nhạy với thứ tự cộng. Chỉ sắp lại chỉ số của chính ma trận sklearn cũng làm Ridge lệch 5,7e-4. Nghĩa là chữ số thứ tư của điểm Ridge (cả cũ lẫn mới) là nhiễu của bộ giải.
     - **Bản cuối tái tạo đúng thứ tự đó** (bảng vị trí đầu của cụm trong từng văn bản, tính một lần) và sắp chỉ số tin chấm như sklearn.
     - **Kiểm:** điểm Ridge h8 fold ngoài 0 (6 lần khớp) lệch **0** so với cách cũ, cả tin học lẫn tin kiểm tra; đường h8s (bỏ cột rồi chuẩn hóa) một lần khớp lệch **0** so với hàm cũ của `w6_h8s.py`. Thời gian: fold 78 giây so với khoảng 420 giây; một lần khớp h8s 15 giây so với 106 giây.
     - `w6_h8s.py qd|gia` dùng cách mới. Phép giả: xáo dòng của kho đếm bằng cùng hoán vị `default_rng(42)` (tương đương đếm lại văn bản đã xáo).
   - **Chạy thử phần chấm TP. HCM (sau B4, B5): chỉ fold 0** của `fold_don_vi_s42` (người dùng yêu cầu), lệch ≤ 1e-9 so với OOF; ghi rõ là 1 fold.
   - **Hà Nội:** bản sửa spec ở `docs/w6/SPEC_HA_NOI.md` mục "BẢN 2: ĐỀ XUẤT SỬA", **chưa duyệt, chưa chạy**. Số tin thô (vừa đếm từ bộ đệm Hugging Face): 1.140.542 tin; Nhà 549.408, Căn hộ chung cư 303.589, Đất 181.534, Biệt thự/Nhà liền kề 92.936, Shophouse 13.075.
363. **Kết quả phần B của điểm 361 (26/11/2026, 11:50–12:20; TF-IDF nhanh của điểm 362):**
   - **B4. QĐ h8s − h7:** R² 0,8004 → 0,8414; **ΔR² +0,0410 [+0,0373; +0,0450]**.
     - ΔMdAPE −1,50 [−1,65; −1,35]; ΔMAE −3,82 [−4,15; −3,51] triệu/m²; ΔPPE10 +3,05 [+2,74; +3,36]; ΔPPE20 +4,16 [+3,82; +4,49].
     - Phân rã: Δgiữa −0,0084 [−0,0100; −0,0068]; Δtrong −0,0326 [−0,0351; −0,0304].
     - h8s − h8 (mô tả): −0,0000 [−0,0002; +0,0001]. Bỏ 42 cụm lóng giá không đổi kết quả.
     - ΔR² > 0,02 nên theo điều khoản của 7e chỉ giữ khi B5 đạt.
   - **B5. Phép giả:** h8s-giả − h7 **−0,0002 [−0,0005; +0,0000]** → đạt (|ΔR²| ≤ 0,002).
   - **Kết luận: GIỮ h8s. Bậc cuối TP. HCM = h8s** (thay h7). Số phép thử **89**.
   - Thêm h8s và cặp h8s − h7 vào danh sách chấm và phần chấm TP. HCM (`cham_tap_khoa.py`); chạy thử chế độ CV **chỉ fold 0** (người dùng yêu cầu, điểm 362).
   - Giới hạn (điểm 361): 906 tin lóng giá; vector văn bản của h7 vẫn nhúng từ văn bản còn các từ này.
   - **Chạy thử phần chấm TP. HCM, CHỈ FOLD 0 (1/5 fold)** (26/11, 12:20–12:35; `results/w6/thu/cham_hcm_fold0*.csv`): h7 và h8s khớp OOF đã lưu, lệch **0** (assert ≤ 1e-9 cho h8s). Trên fold 0 (51.154 tin): h8s − h7 +0,0372 [+0,0301; +0,0460]; bỏ tin gần trùng phần học (50.709 tin) +0,0371. Phần chấm h8s sẵn sàng; tập khóa vẫn đóng, chờ "mở".

## 26/11/2026 (chiều): prompt gộp của người dùng (thay mọi prompt trước), ghi TRƯỚC KHI CHẠY
**Thứ tự:** (1) SHAP v8 → (2) PT 7e − v7 chia ngẫu nhiên → (3) Hà Nội bản 2 → (4) phần chấm Hà Nội → (5) việc nhỏ → (6) đóng băng. **Tập khóa của cả 3 khu vực mở SAU CÙNG, liên tiếp, chỉ khi người dùng nhắn "mở".** Mỗi lúc chỉ một tiến trình nặng (RAM).

364. **SHAP v8 (phép Đo, không tính phép thử).** Script `src/w6/w6_shap_v8.py`.
   - `fold_don_vi_s42`; học lại 5 mô hình fold của v8 (= 7e) từ điểm Ridge đã lưu (`cache/w6/7e_diem_ridge__fold_don_vi_s42.parquet`, kiểm md5) + 15 cột điều chế, `V6_PARAMS`. **Kiểm:** dự đoán gộp 5 fold khớp OOF 7e, lệch ≤ 1e-9; không khớp thì dừng.
   - TreeSHAP: `pred_contrib=True` của LightGBM (không cài thư viện `shap`), trên toàn bộ 43.187 tin kiểm tra, mỗi tin dùng mô hình fold của nó. Kiểm: tổng SHAP + hằng số = dự đoán (lệch ≤ 1e-6).
   - **Hình** (vào `figures/_nhap_w4/`, nhãn tiếng Việt, không tên biến): (a) |SHAP| trung bình, 15 đặc trưng đứng đầu; (b) biểu đồ phụ thuộc cho 8 đặc trưng mạnh nhất (bắt buộc có điểm Ridge), tô màu theo mức giá phường trong fold (`te_phuong`).
   - **Bảng** (`results/w6/shap_v8_*.csv`): |SHAP| trung bình mọi đặc trưng; (c) 13 cờ điều chế: số tin cờ = 1, SHAP trung bình khi cờ = 1, quy ra % = exp(SHAP) − 1.
   - Đọc: mô tả, không đổi mô hình.
365. **PT ghi trước: 7e − v7 ở kịch bản CHIA NGẪU NHIÊN của Đà Nẵng** (số phép thử **89 → 90**). Script `src/w6/w6_7e_ngau_nhien.py`.
   - **Cách chia:** cột `fold_ngau_nhien` của `results/w2/folds_p1.parquet` (5 fold `GroupKFold` theo nhóm tài sản, kịch bản "ngẫu nhiên" của tuần 2–3).
   - Chạy lại cả v7 và 7e ở kịch bản này, cùng cấu hình (`V6_PARAMS`; mức giá khu vực trong fold theo kịch bản, như `location_features_p1`; PCA 32 khớp trong fold).
   - **Điểm Ridge:** lồng 5 fold trong `GroupKFold(5, shuffle=True, random_state=42)` **theo nhóm tài sản** (cùng nhóm của kịch bản, như mức giá khu vực; ở kịch bản chính là nhóm đơn vị). Tin kiểm tra nhận điểm khớp trên toàn tin học.
   - **Tách cụm một lần** như h8s (`w6_tfidf_nhanh.py`; kho đếm văn bản đã che phần CV Đà Nẵng). Kiểm trước khi dùng: điểm Ridge fold 0 của s42 tính lại bằng cách mới khớp điểm 7e đã lưu, lệch ≤ 1e-6.
   - **Kiểm mốc:** nếu có OOF v7 đã lưu ở kịch bản này thì v7 chạy lại phải khớp (≤ 1e-9); nếu không có, ghi rõ.
   - **Giả thuyết ghi trước:** văn bản giúp ít hơn khi đoạn đường đã có trong tập học; **kỳ vọng ΔR² ≤ +0,009** (≤ một nửa +0,0179 của kịch bản đơn vị chưa thấy).
   - **Báo:** ΔR² [KTC] (bootstrap theo cặp 1.000 lần, `bootstrap_p1` theo kịch bản), ΔMdAPE [KTC], phân rã giữa/trong đơn vị (KTC cho hiệu), đặt cạnh số kịch bản chính (+0,0179).
366. **Hà Nội: người dùng DUYỆT `docs/w6/SPEC_HA_NOI.md` bản 2, chọn (R-a) và (K-a).**
   - R-a: dùng regex TP. HCM (`hcm_dac_trung.py` / `hcm_regex_v2.py`); **giới hạn: độ chính xác regex chưa đo trên Hà Nội**.
   - K-a: chỉ kiểm tay (c) 30 tin đọc địa chỉ; giữ các điểm dừng tự động (chạm trần giá/m² > 0,5%; sai thành phố > 1%). File 30 tin xuất ngay sau phễu và đơn vị, trước khi chọn tập khóa; 30 tin và nhóm đơn vị của chúng không vào tập khóa.
   - Bỏ bậc PCA (không nhúng). Điểm Ridge tách cụm một lần như h8s; từ vựng bỏ cụm lóng giá như h8s.
   - Thang: hn_nen → hn_7e; QĐ hn_7e − hn_nen, luật như 7e kèm điều khoản > 0,02 (dừng, kiểm rò rỉ như h8s: quét từ vựng, gần trùng văn bản, tin mẫu, phép giả). **Số phép thử 90 → 91.**
   - Không chạm tập khóa Đà Nẵng và TP. HCM.
367. **Phần chấm Hà Nội** (bậc cuối theo QĐ): thêm phần `hn` vào `cham_tap_khoa.py`, chạy thử trên phần CV, commit. Chấm thật chỉ khi người dùng nói "mở".
368. **Việc nhỏ:**
   - **Google Open Buildings: không làm.** Lý do: cần tải dữ liệu ngoài; đặc trưng cấp đơn vị bị trần khoảng 0,033–0,036 chặn; các sửa OSM ở 7a đã không qua.
   - Chuyển `vi_du_v8.py` từ thư mục tạm của phiên trước vào `src/w6/` (đọc hết nội dung trước khi chuyển).
369. **Đóng băng trước khi mở:** bảng danh sách chấm cuối của 3 khu vực (Đà Nẵng nhà đất v1, v3, v6, v7, v8 + T0/U0 trên v6; chung cư c3; TP. HCM h7, h8s; Hà Nội hn_nen, hn_7e), kết quả chạy thử từng mục, việc hứa ở tuần 3 (xong / lý do không làm), mã commit đóng băng.
370. **Hà Nội: chi tiết cài đặt bản 2** (ghi TRƯỚC KHI CHẠY; làm rõ điểm 366).
   - **Phễu, đơn vị, mẫu (c):** `src/w6/hn_pham_vi.py` (chép `src/w4/hcm_pham_vi.py`; đổi tỉnh; khóa quận bỏ tiền tố Quận/Huyện/Thị xã/Q./H.; bước 4 loại tin nhiễu sai thành phố, > 1% thì dừng; id tiền tố "n").
     - Nhiễu sai thành phố: tên hoặc mô tả có "quận <số>" (hoặc "q.<số>") hay tên quận TP. HCM (lấy từ `df_scope_hcm`, bỏ tên trùng quận/huyện Hà Nội). Chỉ đếm, không in văn bản.
     - Mẫu (c): 30 tin ngẫu nhiên của `df_scope_hn` (seed 42) → `cache/w6/hn/hn_doc_mau_c.txt` (không vào git) và bảng nhãn `hn_doc_mau_c_nhan.csv`. LLM đọc và gán nhãn; người dùng nhận file để đọc chéo. Điểm dừng: ≥ 2/30 "khác thành phố" thì dừng chờ người dùng.
   - **Nhóm, tập khóa, fold:** `src/w6/hn_nhom_khoa.py` (chép `src/w4/hcm_nhom_khoa.py`, chỉ đổi đường dẫn và tiền tố id). Tin bảo vệ = mọi id đã in ra (log phễu, mẫu (c)). md5 tập khóa ghi vào decision_log, commit trước mọi mô hình.
   - **Đặc trưng (R-a):** `src/w6/hn_dac_trung.py` (chép `src/w4/hcm_dac_trung.py`).
   - **Che văn bản:** `src/w6/hn_che.py` (luật `w4_2b_che.py` nguyên văn; chỉ phần CV). Cổng chữ số, đơn vị, chuỗi số bằng chữ phải bằng 0; lóng sau `<số>` đếm và báo.
   - **Mô hình:** `src/w6/hn_mo_hinh.py qd|kiem`.
     - **hn_nen** = cột H2 của TP. HCM (V2 bỏ `co_mat_tien`, `co_khu_do_thi`, như điểm 297) + mức giá khu vực trong fold (fold trong theo nhóm đơn vị), `V6_PARAMS`. Đây là cấu hình h2p của TP. HCM.
     - **hn_7e** = hn_nen + điểm Ridge TF-IDF (từ vựng bỏ cụm lóng giá như h8s; tách cụm một lần) + 15 cột điều chế.
     - QĐ hn_7e − hn_nen: KTC > 0 và ΔR² ≥ 0,005; > 0,02 thì chỉ giữ khi chế độ `kiem` đạt cả ba mục:
       - quét từ vựng: không có cụm số liền đơn vị giá, cụm có đơn vị giá < 1% |hệ số|;
       - gần trùng / tin mẫu: nhóm KHÔNG ≥ 0,02, nhóm CÓ < 50% phần giảm SSE. **Gần trùng ở Hà Nội** = văn bản đã che trùng nguyên văn một tin học và diện tích lệch ≤ 1%, vì không có vector văn bản;
       - phép giả: |ΔR²| ≤ 0,002.
     - Bậc cuối Hà Nội theo QĐ. Phân rã G* của bậc cuối đặt cạnh TP. HCM (h2p 13,0%) và Đà Nẵng (v6 22,7%).
371. **Kết quả phễu Hà Nội và mẫu (c)** (26/11/2026, 13:52–14:00; `results/w6/hn/log_hn_pham_vi.txt`, `hn_pheu.csv`).
   - 1.140.542 tin Hà Nội thô → **268.739 tin** `df_scope_hn` (nhà 226.528, đất 42.211). Bước 4: 778.152 → 514.873.
   - **Điểm dừng tự động đều không chạm:** nhiễu sai thành phố 289 tin (0,056% ≤ 1%, đã loại ở bước 4); chạm trần giá/m² 457 tin (0,089% ≤ 0,5%).
   - Khử trùng lặp: 514.278 → 268.739 (bỏ 47,7%; Hà Nội đo trước đây 262.410 tin với khóa không có quận, 268.868 khi thêm quận vào khóa).
   - 30 quận/huyện, 494 phường, 8.247 đơn vị; đơn vị ≥ 10 tin chứa 94,4% số tin; 164 phường dưới 20 tin. Nội thành 229.278 tin, ngoại thành 39.461 tin.
   - **Mẫu (c), LLM đọc 30 tin** (`data/labels/w6/hn_doc_mau_c.csv`; văn bản ở `cache/w6/hn/hn_doc_mau_c.txt`, không vào git): khớp 24; không rõ 4 (mô tả không ghi phường); khác phường cùng quận 2 (phố Triều Khúc và Hoàng Đạo Thành ghi phường Thanh Xuân Trung); **khác thành phố 0** → không chạm điểm dừng (≥ 2/30). Người dùng nhận file để đọc chéo.
   - Bước tiếp: nhóm, tập khóa Hà Nội (30 tin đã đọc và mọi id in ra trong log thành tin bảo vệ), fold.
372. **Kết quả PT 7e − v7 chia ngẫu nhiên (điểm 365; 14:01–14:10; `results/w6/7e_ngau_nhien*.csv`, `log_7e_ngau_nhien.txt`).**
   - Kiểm: TF-IDF nhanh tái tạo điểm Ridge 7e fold 0 s42, lệch 0; v6 chạy lại ở kịch bản chia ngẫu nhiên khớp OOF v6 đã lưu, lệch 0; không có OOF v7 đã lưu ở kịch bản này (v7 chạy mới).
   - R² (chia ngẫu nhiên): v6 0,8890; v7 0,8875; 7e 0,8972.
   - **7e − v7: +0,0097 [+0,0080; +0,0116]** (kịch bản chính +0,0179). ΔMdAPE −0,26 [−0,39; −0,12]; ΔMAE −0,81 [−1,00; −0,64]; ΔPPE10 +0,89; ΔPPE20 +1,57.
   - **Giả thuyết ghi trước (ΔR² ≤ +0,009): BỊ BÁC, sát ngưỡng** (+0,0097 là 54% mức của kịch bản chính).
   - Phân rã: Δgiữa −0,0014 [−0,0019; −0,0009], Δtrong −0,0083 [−0,0102; −0,0066] (kịch bản chính −0,0119 và −0,0060). Khi đơn vị đã có trong tập học, phần giữa đơn vị của văn bản gần như biến mất; phần trong đơn vị lớn hơn.
   - Số phép thử **90**.
373. **Tập khóa Hà Nội** (`src/w6/hn_nhom_khoa.py`, 14:12; `results/w6/hn/log_hn_nhom_khoa.txt`):
   - `data/lockbox/hn_nha_dat_lockbox_ids.csv`: **41.458 tin (15,4%), 3.233 nhóm đơn vị; md5 2956f1d5a9511aff6ead8332c059e5a0**. Phần CV 227.281 tin.
   - Tin bảo vệ: 80 id đã in ra (log phễu, mẫu (c)) → 35 tin, 34 nhóm đơn vị, không vào tập khóa.
   - Nhóm đơn vị 7.809 (nhóm trải ≥ 2 phường: 0). Tỉ lệ nhà: tập khóa 83,7%, phần CV 84,4%. 95 phường không có tin trong tập khóa.
   - Fold s42–s46 (lớn/nhỏ ≤ 1,057), fold_phuong. Assert đạt. Commit trước mọi mô hình Hà Nội.
374. **Kết quả QĐ Hà Nội** (14:19–14:35; `results/w6/hn/hn_qd.csv`, `hn_phan_ra*.csv`, `log_hn_mo_hinh.txt`; OOF `results/w6/hn/oof/`).
   - Che văn bản phần CV (227.281 văn bản): cổng chữ số, đơn vị, chuỗi số bằng chữ đều 0; lóng giá 306 tin (0,13%). Kho đếm 225.963 cụm, loại 10 cụm lóng giá.
   - Đặc trưng bảng (R-a): độ phủ hợp nhất nhà: mặt tiền 67,8%, độ rộng đường 29,1%, số tầng 83,4%.
   - hn_nen: R² 0,7508, MdAPE 17,72%. hn_7e: R² 0,8142, MdAPE 14,82%.
   - **hn_7e − hn_nen: +0,0634 [+0,0532; +0,0764]**; ΔMdAPE −2,90 [−3,19; −2,63]; ΔMAE −11,09 [−12,80; −9,74] triệu/m²; ΔPPE10 +5,38; ΔPPE20 +7,77.
   - Phân rã: hn_nen giữa 0,0457 + trong 0,2035 (phần giữa 18,3%); hn_7e giữa 0,0240 + trong 0,1618 (12,9%). Δgiữa −0,0217 [−0,0290; −0,0158]; Δtrong −0,0417 [−0,0454; −0,0382].
   - Qua luật nhưng > 0,02 → **chỉ giữ khi kiểm rò rỉ đạt** (chế độ `kiem`, đang chạy). Số phép thử **91**.
375. **Kết quả kiểm rò rỉ Hà Nội** (14:39–15:04; `results/w6/hn/hn_kiem_*.csv`):
   - Quét từ vựng (sau khi loại 10 cụm lóng giá): 49.998 cụm; cụm số liền đơn vị giá **0**; cụm có đơn vị giá 0,02% |hệ số|; `la_gia` 4,1% (Đà Nẵng 4,1%). Cụm mạnh nhất là địa danh ("ba vì", "mỹ đức", "sóc sơn"…) và "mặt phố". → đạt.
   - Gần trùng (văn bản đã che trùng nguyên văn + diện tích ±1%) 261 tin; tin mẫu 53 tin. Nhóm KHÔNG: +0,0635 và +0,0634; nhóm CÓ: 0,0% phần giảm SSE. → đạt.
   - Phép giả: hn_7e-giả − hn_nen **+0,0000 [−0,0006; +0,0009]** → đạt.
   - **Kết luận: GIỮ hn_7e. Bậc cuối Hà Nội = hn_7e.** Số phép thử 91.
   - Phần chấm Hà Nội (`cham_tap_khoa.py hn`): chấm hn_nen và hn_7e, cặp hn_7e − hn_nen, phân rã G* cả hai, MdPE/MdAPE theo 10 nhóm giá. Không #6b (không có vector). Văn bản tập khóa: `che_nhung_tap_khoa.py hn` (chỉ che, không nhúng) lúc mở.

## 26/11/2026 (15:45): ĐÓNG BĂNG trước khi mở tập khóa (điểm 369)
376. **Đóng băng.** Từ commit chứa điểm này, không sửa code chấm, cấu hình mô hình hay danh sách chấm cho tới khi chấm xong. Tập khóa của cả 3 khu vực mở liên tiếp, **chỉ khi người dùng nhắn "mở"**.
   - **Danh sách chấm cuối và chạy thử trên phần CV:**

| Khu vực | Mục chấm | Bậc cuối | Chạy thử (phần CV) | Kết quả kiểm |
|---|---|---|---|---|
| Đà Nẵng nhà đất | v1, v3, v6, v7, v8; cặp v3 − v1, v6 − v3, v7 − v6, v8 − v7 | v8 | 5 fold s42 (26/11, điểm 356; phần nhà đất của script không đổi từ đó) | v1, v3, v6, v7, v8 khớp OOF, lệch 0 |
| Đà Nẵng nhà đất | T0, U0 trên v6 (80%, 90%) | — | cùng lần chạy thử | T0: phân vị khớp B1 ở 10/10 (5 fold × 2 mức); U0 khác B1 theo thiết kế (điểm 338). Độ phủ 90%: T0 83,7%, U0 90,9% (B1 90,7%) |
| Đà Nẵng chung cư | c3 (+ số mô tả giá/m² trong [15; 400]) | c3 | 5 fold dự án s42, chạy lại 26/11 15:22 trên script hiện tại | c3 khớp OOF, lệch 0 |
| TP. HCM nhà đất | h7, h8s; cặp h8s − h7 | h8s | **chỉ fold 0** (51.154 tin; người dùng yêu cầu, điểm 362); h7 có thêm chạy thử 5 fold ngày 25/11 | h7, h8s khớp OOF, lệch 0 |
| Hà Nội nhà đất | hn_nen, hn_7e; cặp hn_7e − hn_nen | hn_7e | 5 fold s42 (26/11, 15:05–15:22) | hn_nen lệch 0; hn_7e lệch 8,9e-16 |

   - **Văn bản tập khóa tạo lúc mở** (chỉ qua cổng tự động, không ai đọc tay): `che_nhung_tap_khoa.py dn` (che + nhúng), `hcm` (che + nhúng), `hn` (chỉ che).
   - **md5 tập khóa:** Đà Nẵng de5e1804920d74a6470f12f03afe1f5c; chung cư 0f6f647e7310f8fc46bc8e73fd4c3aae; TP. HCM 457318288feb15a3aabc756151cf30e5; Hà Nội 2956f1d5a9511aff6ead8332c059e5a0.
   - **Số phép thử: 91.**
   - **Việc hứa ở tuần 3** (báo cáo tuần 3 mục 6 và bản tóm tắt mục 5; sổ việc tuần 3 mục 5):

| # | Việc hứa | Trạng thái | Căn cứ / lý do |
|---|---|---|---|
| 1 | Sửa và kiểm từng cột OSM theo Phụ lục A, kiểm bằng mắt, lọc cột theo luật ghi trước, đo lại | Xong | 7a (OSM điều chế, kiểm bằng mắt 6 đơn vị), 7b (lọc); điểm 324: không giữ |
| 2 | Sửa và kiểm từng cột ảnh | Không làm | Không có phép nào cho ảnh ở tuần 4–6; không tìm thấy lý do ghi trong decision_log. Đường cong độ thưa (điểm 345): ảnh không phân biệt được với 0 |
| 3 | Đo trực tiếp đóng góp của vị trí (nền nội tại, thêm từng dạng), hai kịch bản | Xong | 2a, điểm 212–214 (6 phép × 2 kịch bản) |
| 4 | Vị trí ở thang nhỏ hơn đơn vị (mặt tiền, trong kiệt) | Xong một phần | Không có phép riêng; đi vào 7e/v8 qua văn bản và cờ điều chế (hẻm xe hơi, lô góc…); SHAP 13 cờ (điểm 364) |
| 5 | Tin có tên dự án: định vị dự án | Xong (chung cư) | Tọa độ dự án, c3 (điểm 257–264 và sau) |
| 6 | OSM và ảnh khi dữ liệu giá thưa | Xong | Đường cong độ thưa, điểm 344–345 |
| 7 | Mở rộng: chung cư, Hà Nội, TP. HCM | Xong | c3; h7 → h8s; hn_nen → hn_7e |
| 8 | Google Open Buildings | Không làm | Điểm 368: cần tải; trần cấp đơn vị khoảng 0,033–0,036; các sửa OSM ở 7a đã không qua |
| 9 | Mapillary | Không làm | Quyết ở tuần 3: điều khoản cấm khai thác tự động |
| 10 | Xác nhận với mentor quyền dùng bộ ảnh 0,6 m | Không có ghi nhận | Việc của người dùng; repo không ghi kết quả |
| 11 | Xem lại đặc trưng bảng: vì sao giá trị hợp nhất khớp nhãn kém hơn regex đứng riêng | Chưa làm | Không có phép nào ở tuần 4–6; không tìm thấy lý do ghi trong decision_log |
| 12 | Gộp cách viết khác nhau của hướng nhà | Xong | Trong 7a (hướng gộp); 7a không giữ (điểm 324) |
| 13 | Tập kiểm tra cuối giữ nguyên tới tuần 6 | Giữ | Chưa mở; md5 như trên |

   - Mã commit đóng băng: commit chứa điểm này (báo cho người dùng sau khi commit).

## 26/11/2026: Ghi chép sau đóng băng (chỉ tài liệu; không đổi mô hình hay phần chấm; commit tài liệu sau commit đóng băng 7d55495)
377. **Bổ sung ba việc hứa ở tuần 3 còn bỏ ngỏ trong bảng điểm 376** (người dùng quyết, 26/11):
   - **#2 Sửa và kiểm từng cột ảnh: không làm riêng.** Giá trị của ảnh đã được đo ở 2a (K4 = L0 + ảnh vệ tinh) và trên đường cong độ thưa (điểm 344–345). 7b (lọc cột) không giữ (điểm 324). Ảnh trùng phần lớn thông tin với tọa độ.
   - **#11 Giá trị hợp nhất so với regex: không làm.** Phiên khai phá 41 ý (`experiments/khai_pha/BAO_CAO_KHAI_PHA.md`, điểm 354) cho thấy phần đặc trưng bảng đã bão hòa, nên kỳ vọng thấp. Ghi vào giới hạn của báo cáo.
   - **#10 Quyền dùng bộ ảnh 0,6 m:** người dùng xác nhận đã được phép (ngày: [người dùng điền]).
   - Danh sách chấm, code chấm, cấu hình mô hình và số phép thử (91) không đổi. Tập khóa vẫn chưa mở.
378. **Bỏ phép gán mù mẫu (c) Hà Nội của người dùng** (26/11/2026; người dùng quyết; chỉ tài liệu, sau đóng băng 7d55495; không đổi mô hình hay phần chấm).
   - Lý do: người dùng cũng chỉ tra mạng hoặc hỏi trợ lý AI, nên lượt đọc thứ hai độc lập kém. Phép kiểm gần như không đổi quyết định: điểm dừng cần ≥ 2/30 tin khác thành phố, dữ liệu đã lọc theo tỉnh, bộ lọc tự động chỉ bắt 0,056% tin sai thành phố, phần Hà Nội đã đóng băng.
   - Mẫu (c) giữ kết quả một lượt đọc của LLM (điểm 371): khớp 24, không rõ 4, khác phường cùng quận 2, khác thành phố 0.
   - **Giới hạn (đưa vào AD8):** mẫu (c) chỉ một lượt đọc, do LLM làm từ hiểu biết sẵn có, không tra bản đồ, không có người đọc chéo; 30 tin chỉ bắt được lỗi khóa vị trí khá phổ biến.
   - `src/w6/tao_gan_nhan_hn.py`, `src/w6/so_nhan_hn.py` (commit e5ad6da) giữ lại nhưng không dùng; không có file nhãn người.

## 26/11/2026 (chiều): Rà soát cuối trước khi mở (người dùng; ghi TRƯỚC KHI CHẠY). Mở lại đóng băng 7d55495 cho đúng các việc dưới đây; đóng băng lại ở cuối.
379. **Chạy thử phần chấm TP. HCM đủ 5 fold** (`cham_tap_khoa.py thu hcm`; không đổi code). Kiểm: h7 và h8s khớp OOF đã lưu, lệch ≤ 1e-9 (h8s có assert). Lệch lớn hơn thì dừng, báo.
380. **Phép đo (không tính phép thử): chỉ số sai số thang gốc của v8 từ OOF s42, không học lại.**
   - Script mới `src/w6/w6_sai_so_v8.py`: hàm chỉ số của `src/w4/do_sai_so_thang_goc.py` (lấy nguyên văn qua ast); v7 tính lại phải khớp `results/w4/sai_so_thang_goc.csv` và `sai_so_theo_nhom_gia.csv` (lệch 0).
   - Báo MAE, MdAE, RMSE, MdAPE, MdPE, < 10%, < 20% của v8 và hiệu v8 − v7 [KTC 95%, bootstrap 1.000 lần theo nhóm đơn vị, seed 42]; MdAPE và MdPE theo 10 nhóm giá dự đoán của v8. Ra `results/w6/sai_so_v8*.csv`.
   - Hình 6 (`fig_w4_mdpe_nhom_gia.png`): thêm v8 vào ô (a).
381. **Phép đo (không tính phép thử): khoảng dự đoán T0 và U0 cho v8**, đúng cách của v6 (B1; điểm 331, 338):
   - Trong mỗi lần chia (tin học tr, tin chấm te): sai số trong của tin học từ GroupKFold(4, seed 42), T0 theo nhóm tài sản với mức giá khu vực kiểu chia ngẫu nhiên, U0 theo nhóm đơn vị với kiểu đơn vị (như v6). Mô hình trong là đủ đường v8: mức giá khu vực, PCA 32 văn bản khớp trên phần học trong, điểm Ridge lồng 5 fold trong theo nhóm đơn vị, 15 cột điều chế, `V6_PARAMS`.
   - Phân vị có hiệu chỉnh mẫu hữu hạn (`g2_b1_lib.phan_vi`); khoảng = dự đoán v8 + phân vị. Báo độ phủ 80% và 90% [KTC], hụt dưới/trên, độ rộng trung vị (% giá đoán), Winkler.
   - Điểm Ridge của mô hình trong tính bằng `w6_tfidf_nhanh` (kho đếm trên văn bản phần CV) để đủ nhanh. Kiểm ở từng fold ngoài: điểm Ridge của v8 tính bằng đường nhanh phải trùng `w6_7e_lib.diem_mot` (lệch ≤ 1e-9), lệch hơn thì dừng.
   - Thêm "T0/U0 trên v8" vào danh sách chấm và phần nhà đất của `cham_tap_khoa.py`; số CV lấy từ lần chạy thử 5 fold (`thu nd`), lần này cũng là phép đo. Các mục cũ của phần nhà đất phải giữ nguyên số (lệch 0).
382. **QĐ chung cư: c3_7e − c3** (1 QĐ; số phép thử 91 → 92).
   - c3_7e = cột của c3 + điểm Ridge TF-IDF cấu hình 7e (từ vựng bỏ cụm lóng giá như h8s; lồng 5 fold trong theo nhóm dự án, seed 42, alpha 3) + 15 cột điều chế; tham số `PARAMS_V4` như c3. Đầu vào cột điều chế: ln diện tích, mặt tiền/√diện tích và số tầng từ cột gốc (với căn hộ phần lớn trống; báo tỷ lệ có giá trị).
   - Văn bản: tên + " . " + mô tả, che bằng luật của `src/w4/w4_2b_che.py` (script mới `src/w6/cc_che.py`, chỉ phần CV). Cổng tự động phải bằng 0, khác 0 thì dừng.
   - Kịch bản và fold như c3: `fold_du_an_s42`, phần CV. Bootstrap 1.000 lần theo nhóm dự án, seed 42. c3 tính lại phải khớp OOF c3 đã lưu (lệch ≤ 1e-9).
   - Luật như 7e: giữ khi KTC > 0 và ΔR² ≥ 0,005. Nếu ΔR² > 0,02: chạy bộ kiểm rò rỉ như Hà Nội (quét từ vựng; gần trùng và tin mẫu theo dự án; phép giả |ΔR²| ≤ 0,002) trước khi áp luật; mục nào không đạt thì dừng, chờ người dùng.
   - **Ước đoán ghi trước: ΔR² từ −0,01 đến +0,05.** Tên dự án trong văn bản không giúp với dự án chưa thấy.
   - Nếu giữ: thêm c3_7e vào danh sách chấm và phần chấm chung cư (kèm cặp c3_7e − c3), thêm chế độ "cc" (chỉ che) cho `che_nhung_tap_khoa.py`, chạy thử 5 fold.
383. Sau 379–382: **đóng băng lại**, báo bảng như điểm 376 kèm mã commit mới. Không mở tập khóa.
384. **Kết quả QĐ chung cư c3_7e − c3** (26/11, 16:16–16:19; `results/w6/cc/`, `log_cc_7e.txt`; commit code 38fd1bf).
   - Che phần CV (`cc_che.py`): 7.848 văn bản, cổng đều 0; 2 tin có lóng giá; từ vựng không có cụm lóng giá nào phải loại.
   - c3 tính lại khớp OOF c3b, lệch 0. Cột điều chế: độ sâu lô và diện tích sàn có giá trị ở 0,6% và 0,4% tin; cờ hay bật nhất là view 44,5%, lô góc/căn góc 18,2%, dòng tiền 15,3%.
   - **c3 R² 0,1982 → c3_7e 0,2719: ΔR² +0,0737 [+0,0125; +0,1701]**; ΔMdAPE −0,77 [−2,44; +0,56]; ΔMAE −0,65 [−1,93; +0,48]; ΔPPE10 +1,04 [−0,67; +3,02]; ΔPPE20 +1,49 [−1,62; +4,61]. Vượt cận trên ước đoán ghi trước (+0,05). ΔR² > 0,02 nên chạy bộ kiểm rò rỉ.
   - Kiểm rò rỉ:
     - Quét từ vựng: 0 cụm số liền đơn vị giá, 0 cụm có đơn vị giá; `la_gia` 4,2% |hệ số| (Đà Nẵng nhà đất 4,1%). Cụm mạnh nhất là tên dự án ("landmark", "times square", "the legend", "ori garden", "mia"). Đạt.
     - Gần trùng và tin mẫu: 0 tin; đạt. Sửa so với khai báo: tin không có tên dự án (`du_an` rỗng; 205 tin, mỗi tin vốn là một nhóm dự án riêng) được coi mỗi tin là một đơn vị; lần chạy đầu dừng ở assert vì chúng có ở mọi fold.
     - **Phép giả: −0,0033 [−0,0354; +0,0258] → KHÔNG ĐẠT theo luật |ΔR²| ≤ 0,002.** Văn bản xáo làm R² giảm (không tăng); KTC rất rộng vì chỉ có 58 dự án.
     - Kiểm thêm, chỉ đọc: mỗi cụm tên dự án mạnh nhất chỉ nằm trong một fold, nên không có tên dự án viết nhiều cách nằm ở fold khác nhau. "fpt" có ở FPT Plaza (fold 0) và FPT City (fold 3).
   - **Theo luật: DỪNG, không giữ c3_7e cho tới khi người dùng quyết.** Danh sách chấm và phần chấm chung cư chưa đổi (c3). Số phép thử 92.
385. **Quyết định chung cư (người dùng, 26/11, sau điểm 384; ghi TRƯỚC khi sửa phần chấm).**
   - **Bậc cuối chung cư: c3** (đúng luật; phép giả không đạt; không sửa luật sau khi thấy kết quả).
   - c3_7e vào danh sách chấm với nhãn **"MÔ TẢ — không thay bậc cuối"**, kèm cặp c3_7e − c3.
   - **Cam kết trước: kết quả tập khóa của c3_7e không được dùng để đổi bậc cuối chung cư**, dù tốt hay xấu.
   - **Giới hạn:** với 58 dự án, phép giả không đủ nhạy (KTC khoảng ±0,03), nên không phân biệt được mức tăng giả nhỏ hơn cỡ đó.
   - Phần chấm: thêm c3_7e vào phần chung cư của `cham_tap_khoa.py` (văn bản phần CV từ `cache/w6/cc/`; điểm Ridge bằng `w6_tfidf_nhanh`, kho đếm trên phần CV; cột điều chế tách riêng để c3 không đổi). Thêm chế độ "cc" (chỉ che, không nhúng) cho `che_nhung_tap_khoa.py`, ra `cache/w6/cc_khoa/`. Chạy thử 5 fold: c3 lệch 0 như trước; c3_7e phải khớp OOF `results/w6/cc/oof/c3_7e`, lệch ≤ 1e-9.
386. **Kết quả điểm 379, chạy thử TP. HCM 5 fold** (16:06–16:28; `results/w6/thu/cham_hcm.csv`; code tại commit ccf5abb, phần HCM không đổi): h7 lệch 0; **h8s lệch 8,9e-16** (≤ 1e-9, đạt). h7 R² 0,8004; h8s 0,8414; h8s − h7 +0,0410 [+0,0373; +0,0450], khớp QĐ (điểm 363). #6b: 0,75% tin có bản gần trùng ở phần học. Phần giữa đơn vị: h7 12,5%, h8s 10,4%.
   - **Kết quả điểm 380** (`results/w6/sai_so_v8*.csv`): v7 tính lại khớp AC13, lệch 3,6e-15.
     - v8: MAE 19,83; MdAE 10,36; RMSE 40,11 triệu/m²; MdAPE 12,84%; MdPE −0,33%; < 10% 40,7%; < 20% 68,5%.
     - v8 − v7: MAE −1,41 [−1,82; −1,03]; MdAE −0,47 [−0,64; −0,29]; RMSE −2,81 [−3,97; −1,78]; MdAPE −0,61 [−0,82; −0,42]; MdPE +0,04 [−0,29; +0,38].
     - MdPE theo 10 nhóm giá dự đoán: v8 +0,2 → −3,1% (v7 +1,3 → −4,3%). Hình 6 đã thêm v8.
387. **Kết quả điểm 381: T0/U0 trên v8, chạy thử nhà đất 5 fold** (16:38–17:35; script tại commit 2e79465; `results/w6/thu/cham_nd*.csv`).
   - Điểm Ridge v8 theo đường nhanh trùng `w6_7e_lib.diem_mot` ở cả 5 fold, lệch 0.
   - v1, v3, v6, v7, v8 khớp OOF, lệch 0. Mọi số cũ của phần nhà đất (bảng chỉ số, nhóm giá, phân rã, hiệu định vị, T0/U0 trên v6) giữ nguyên, lệch 0. T0 trên v6 khớp B1 ở 10/10 dòng.
   - **Độ phủ phần CV:**
     - mức 90%: v8 T0 85,5% [84,4; 86,6], U0 90,7% [89,8; 91,6]; v6 T0 83,7%, U0 90,9%;
     - mức 80%: v8 T0 73,0%, U0 81,4%;
     - độ rộng trung vị ở mức 90%: v8 T0 65,8%, U0 82,7% giá đoán (v6: 67,7%, 92,8%).
   - Phép đo, không tính phép thử.

## 26/11/2026 (17:40): ĐÓNG BĂNG LẠI trước khi mở tập khóa (điểm 383)
388. **Đóng băng.** Thay điểm 376. Từ commit chứa điểm này, không sửa code chấm, cấu hình mô hình hay danh sách chấm cho tới khi chấm xong. Tập khóa của cả 3 khu vực mở liên tiếp, **chỉ khi người dùng nhắn "mở"**.
   - **Danh sách chấm cuối và chạy thử trên phần CV** (`src/w6/cham_tap_khoa.py`):

| Khu vực | Mục chấm | Bậc cuối | Chạy thử (phần CV) | Kết quả kiểm |
|---|---|---|---|---|
| Đà Nẵng nhà đất | v1, v3, v6, v7, v8; cặp v3 − v1, v6 − v3, v7 − v6, v8 − v7 | v8 | 5 fold s42, 26/11 16:38–17:35, script hiện tại | v1, v3, v6, v7, v8 khớp OOF, lệch 0 |
| Đà Nẵng nhà đất | T0, U0 trên v6 (80%, 90%) | — | cùng lần chạy | T0 khớp B1 10/10; U0 khác B1 theo thiết kế (điểm 338). Độ phủ 90%: T0 83,7%, U0 90,9% |
| Đà Nẵng nhà đất | **T0, U0 trên v8 (80%, 90%; phép đo, mới)** | — | cùng lần chạy | điểm Ridge đường nhanh trùng đường cũ, lệch 0 ở 5/5 fold. Độ phủ 90%: T0 85,5%, U0 90,7% |
| Đà Nẵng chung cư | c3 (+ số mô tả giá/m² trong [15; 400]) | **c3** | 5 fold dự án s42, 26/11 16:25, script hiện tại | c3 khớp OOF, lệch 0 |
| Đà Nẵng chung cư | **c3_7e: MÔ TẢ — không thay bậc cuối**; cặp c3_7e − c3 | — | cùng lần chạy | c3_7e khớp OOF, lệch 0. Cam kết trước (điểm 385): kết quả tập khóa không dùng để đổi bậc cuối |
| TP. HCM nhà đất | h7, h8s; cặp h8s − h7 | h8s | **5 fold s42**, 26/11 16:06–16:28 (phần HCM không đổi từ đó) | h7 lệch 0; h8s lệch 8,9e-16 |
| Hà Nội nhà đất | hn_nen, hn_7e; cặp hn_7e − hn_nen | hn_7e | 5 fold s42, 26/11 15:05–15:22 (phần Hà Nội không đổi từ đó) | hn_nen lệch 0; hn_7e lệch 8,9e-16 |

   - **Văn bản tập khóa tạo lúc mở** (chỉ qua cổng tự động, không ai đọc tay): `che_nhung_tap_khoa.py dn` (che + nhúng), `hcm` (che + nhúng), `hn` (chỉ che), **`cc` (chỉ che, cho c3_7e)**.
   - **md5 tập khóa** (không đổi): Đà Nẵng de5e1804920d74a6470f12f03afe1f5c; chung cư 0f6f647e7310f8fc46bc8e73fd4c3aae; TP. HCM 457318288feb15a3aabc756151cf30e5; Hà Nội 2956f1d5a9511aff6ead8332c059e5a0.
   - **Số phép thử: 92.**
   - **Việc hứa ở tuần 3:** như bảng điểm 376, với ba dòng cập nhật theo điểm 377:

| # | Việc hứa | Trạng thái | Căn cứ / lý do |
|---|---|---|---|
| 1 | Sửa và kiểm từng cột OSM | Xong | 7a, 7b; điểm 324: không giữ |
| 2 | Sửa và kiểm từng cột ảnh | Không làm riêng | Điểm 377: giá trị ảnh đã đo ở 2a (K4) và đường cong độ thưa; 7b không giữ; ảnh trùng phần lớn với tọa độ |
| 3 | Đo trực tiếp đóng góp của vị trí, hai kịch bản | Xong | 2a, điểm 212–214 |
| 4 | Vị trí ở thang nhỏ hơn đơn vị | Xong một phần | Qua văn bản và cờ điều chế của 7e/v8; SHAP 13 cờ (điểm 364) |
| 5 | Định vị dự án | Xong (chung cư) | c3, điểm 257–264 |
| 6 | OSM và ảnh khi dữ liệu giá thưa | Xong | Điểm 344–345 |
| 7 | Mở rộng: chung cư, Hà Nội, TP. HCM | Xong | c3 (+ c3_7e mô tả); h7 → h8s; hn_nen → hn_7e |
| 8 | Google Open Buildings | Không làm | Điểm 368 |
| 9 | Mapillary | Không làm | Điều khoản cấm khai thác tự động |
| 10 | Quyền dùng bộ ảnh 0,6 m | Đã xác nhận | Điểm 377: người dùng xác nhận đã được phép (ngày: người dùng điền) |
| 11 | Giá trị hợp nhất so với regex | Không làm | Điểm 377: khai phá 41 ý cho thấy đặc trưng bảng bão hòa; ghi vào giới hạn |
| 12 | Gộp cách viết hướng nhà | Xong | Trong 7a; không giữ |
| 13 | Tập kiểm tra cuối giữ nguyên tới tuần 6 | Giữ | Chưa mở; md5 như trên |

   - Mã commit đóng băng: commit chứa điểm này.

## 26/11/2026 (tối): hai phép sau đóng băng 04fd1b2 (người dùng; ghi TRƯỚC KHI CHẠY). Không đổi mô hình, danh sách chấm hay đóng băng; không mở tập khóa.
- Chạy A1 và A2 song song, mỗi tiến trình LightGBM 4 luồng (`n_jobs=4`). Giữ RAM trống ≥ 2 GB: lúc khai báo máy chỉ còn khoảng 3,3 GB trống (do ứng dụng khác), nên A2 chỉ khởi động khi A1 đã nạp xong dữ liệu mà RAM trống vẫn ≥ 2 GB cộng mức A2 cần; nếu không đủ thì chạy nối tiếp.
- Số luồng khác lần chạy gốc (8), nên dự đoán có thể lệch rất nhỏ so với OOF đã lưu; báo mức lệch.
389. **A1 (1 PT): v6, v7, v8 ở kịch bản tin tương lai của Đà Nẵng** (script mới `src/w6/w6_tuong_lai_v8.py`).
   - Cách chia `fold_thoi_gian` của phần CV: học tin đăng đến 12/2025, kiểm tra tin từ 01/2026 (T, 11.545 tin). Bản đính chính (điểm 211): T_sạch = T bỏ 272 tin có bản sao cùng nhóm tài sản ở phần học (11.273 tin). Báo cả hai; T_sạch là số chính.
   - Mức giá khu vực: `location_features_p1(…, "thoi_gian")`, fold trong theo nhóm tài sản (như v6 gốc). `V6_PARAMS` (`n_jobs=4`).
   - v7: + PCA 32 của vector văn bản đã che có sẵn (`cache/w4/2b_vec_che.npy`), khớp trên tin học.
   - v8: + điểm Ridge (cấu hình 7e, lồng 5 fold trong theo nhóm đơn vị; kho đếm tách một lần trên văn bản đã che có sẵn `cache/w4/2b_van_ban_che.parquet`, `w6_tfidf_nhanh`) + 15 cột điều chế.
   - Kiểm: v6 tính lại so với OOF `v6__fold_thoi_gian` (báo lệch; dừng nếu R² lệch > 1e-4).
   - Báo: R², MdAPE, PPE10, PPE20 từng mô hình; ΔR² v8 − v7 và v8 − v6 [KTC 95%, bootstrap 1.000 lần theo nhóm đơn vị, seed 42]; MdPE [KTC] theo từng tháng kiểm tra (01, 02, 03/2026).
   - **Ước đoán ghi trước: v8 − v7 từ +0,005 đến +0,012** (đơn vị đã thấy, gần kịch bản chia ngẫu nhiên +0,0097). Phép mô tả, không giữ/bỏ. Số phép thử 92 → 93.
390. **A2 (1 phép mô tả, tính 1 phép thử): giá trị Shapley của 4 dạng vị trí trên nền L0 của 2a** (script mới `src/w6/w6_shapley_vi_tri.py`).
   - Bốn dạng: K1 mức giá khu vực, K2 tọa độ (2 cột), K3 OSM (53 cột), K4 ảnh (55 cột). Đủ 16 tổ hợp, từ L0 tới L0 + cả bốn (gọi là K1234).
   - Hai kịch bản: chính (`fold_don_vi_s42`, bootstrap theo nhóm đơn vị) và phường chưa thấy (`fold_phuong`, bootstrap theo phường).
   - **Cấu hình RẺ cho cả 16 tổ hợp:** `V6_PARAMS` với `n_estimators=400`, `learning_rate=0.05`, `n_jobs=4`. Ghi rõ là cấu hình rẻ, phép mô tả.
   - Kiểm: chạy thêm L0 và K5 (= v5 = K1234 + hai cờ đọc từ mô tả) bản rẻ; ΔR² K5 − L0 bản rẻ phải cùng chiều với số 2a đủ chuẩn ở cả hai kịch bản. Không cùng chiều thì dừng, báo.
   - v(S) = R²(L0 + S) − R²(L0). Shapley φ_i = Σ trọng số Shapley × [v(S ∪ i) − v(S)]; tổng φ = v(K1234).
   - Báo φ_i (ΔR²) [KTC 95%, bootstrap 1.000 lần theo cụm, seed 42; mỗi lần lấy mẫu tính lại cả 16 R² rồi tính Shapley], tỉ lệ φ_i / v(K1234), và phần trùng = Σ v({i}) − v(K1234). Kèm phần trùng so với K5.
   - Số phép thử 93 → 94.
391. **Kết quả A1 (điểm 389), tin tương lai** (18:07–18:09; `results/w6/tuong_lai/`; code 6e8cea4). Tin học 31.642; T 11.545; T_sạch 11.273.
   - Kiểm v6 (4 luồng) so với OOF gốc (8 luồng): lệch dự đoán 0, lệch R² 0.
   - **T_sạch (số chính):**
     - R²: v6 0,8818; v7 0,8807; v8 0,8895.
     - MdAPE: v6 11,41%; v7 11,93%; v8 11,55%. PPE10: 45,4 / 43,1 / 44,7%. PPE20: 73,1 / 71,9 / 73,2%.
     - **v8 − v7 +0,0087 [+0,0060; +0,0121]** (nằm trong ước đoán +0,005 đến +0,012); **v8 − v6 +0,0077 [+0,0040; +0,0124]**; v7 − v6 −0,0010 [−0,0031; +0,0013].
     - T đủ cho số gần như trùng.
   - **MdPE theo tháng (T_sạch): mức đoán thấp tăng dần theo tháng**, như nhau ở cả ba mô hình:
     - v6: 01/2026 −2,5%; 02/2026 −3,4%; 03/2026 −4,7%;
     - v8: 01/2026 −2,8%; 02/2026 −3,4%; 03/2026 −5,2%.
     - Cách đọc: mô hình học đến 12/2025 không theo kịp mức giá rao tăng theo tháng (khớp SHAP của tháng đăng, điểm 364). v8 không sửa được mức lệch này.
392. **Kết quả A2 (điểm 390), Shapley 4 dạng vị trí, CẤU HÌNH RẺ, phép mô tả** (18:09–18:20; `results/w6/shapley/`; code 6e8cea4). Số phép thử 94.
   - Kiểm chiều đạt ở cả hai kịch bản:
     - kịch bản chính: L0 rẻ 0,4511 (2a 0,4452); K5 − L0 rẻ +0,3873 (2a +0,3894);
     - phường chưa thấy: L0 rẻ 0,3873 (2a 0,3875); K5 − L0 rẻ +0,4142 (2a +0,4137).
   - **Kịch bản chính** (đơn vị chưa thấy): tổng vị trí v(K1234) +0,3848.
     - Đứng riêng: K1 +0,342, K2 +0,376, K3 +0,380, K4 +0,371.
     - Shapley [KTC]: K1 mức giá khu vực +0,088 [+0,083; +0,095] (22,9%); K2 tọa độ +0,097 [+0,092; +0,103] (25,2%); K3 OSM +0,105 [+0,096; +0,113] (27,2%); K4 ảnh +0,095 [+0,089; +0,102] (24,7%).
     - **Phần trùng +1,084 [+1,025; +1,148]:** gần như mọi giá trị của từng dạng là chung với các dạng khác. Dạng nào cũng gần đủ khi đứng riêng; bốn dạng chia đều nhau.
   - **Phường chưa thấy:** tổng vị trí +0,4109.
     - Đứng riêng: K1 −0,050, K2 +0,345, K3 +0,395, K4 +0,331.
     - Shapley [KTC]: K1 −0,004 [−0,085; +0,098] (≈ 0%); K2 +0,127 [+0,087; +0,167] (30,8%); K3 OSM +0,176 [+0,111; +0,239] (42,8%); K4 ảnh +0,112 [+0,049; +0,156] (27,3%).
     - Phần trùng +0,611 [+0,425; +0,912]. Khi phường chưa thấy, mức giá khu vực không đóng góp gì; OSM đóng góp lớn nhất. KTC rộng (47 phường).
   - Giới hạn: cấu hình rẻ (400 cây); Shapley là cách chia mô tả, không phải đóng góp nhân quả.
393. **A2: so cấu hình rẻ với cấu hình của 2a trên 6 mô hình có cả hai bản** (người dùng, 26/11 tối; luật: chênh lớn nhất ≤ 0,01 thì giữ bản rẻ, > 0,01 thì chạy lại 16 tổ hợp bằng `V6_PARAMS`). Chỉ so số đã có, không học lại. Ra `results/w6/shapley/so_cau_hinh.csv`.
   - Cấu hình của 2a là `PARAMS_V4` (400 cây, learning_rate 0,04, 31 lá), không phải `V6_PARAMS`.
   - Chênh (rẻ − 2a), kịch bản chính: L0 +0,0059; K1 +0,0048; K2 +0,0053; K3 +0,0024; K4 +0,0042; K5 +0,0038.
   - Chênh, phường chưa thấy: L0 −0,0002; K1 +0,0027; K2 −0,0004; K3 −0,0028; K4 +0,0027; K5 +0,0003.
   - **Chênh lớn nhất 0,0059 ≤ 0,01 → giữ bản rẻ, không chạy lại.**
   - Ghi chú: ở kịch bản chính, bản rẻ cao hơn đều khoảng 0,002–0,006 ở cả 6 mô hình, gần như dịch chuyển cả mức nên ΔR² và Shapley ít bị ảnh hưởng (K5 − L0: rẻ +0,3873, 2a +0,3894).
394. **Phân tích hợp nhất so với regex (việc hứa tuần 3 #11)**, do phiên phụ làm ngày 26/11 (chỉ đọc, chỉ đếm; không chạy mô hình, không mở tập khóa). Tài liệu `docs/w6/HOP_NHAT_VS_REGEX.md`; ba script chuyển nguyên văn từ scratchpad phiên phụ vào `src/w6/hop_nhat_vs_regex_ca.py`, `_mau.py`, `_cv.py`. Không tính phép thử; không đổi mô hình, danh sách chấm hay đóng băng 04fd1b2.
   - Trên nhãn T7 (50 tin): 37 ca hợp nhất sai mà regex đúng.
     - Loại 2, đọc thừa: 29 ca (78%). Cột gốc có giá trị nhưng mô tả không nhắc; nhãn chỉ đọc mô tả nên tính là sai, dù không có bằng chứng giá trị đó sai.
     - Loại 1, mâu thuẫn thật: 5 ca, nằm ở 3 tin.
     - Loại 3, mô tả mơ hồ: 3 ca.
     - Ngược lại, hợp nhất đúng mà regex sai: 3 ca.
   - Trên phần CV: 9,73% tin (4.202/43.187) có ít nhất một đặc trưng mà cột gốc lệch regex. Đây là cận trên, vì gồm cả lỗi của regex và chỗ khác quy ước đếm.
   - **Kết luận: hợp nhất thua regex chủ yếu do cách đo; chưa có cơ sở đảo thứ tự ưu tiên.** Nếu muốn xử lý, có thể thêm cờ "cột gốc lệch regex" thay vì bỏ cột gốc; không làm trước khi mở tập khóa.
   - **Cập nhật bảng việc hứa tuần 3 (điểm 377, 388), dòng #11:** "Không làm" → "Xong (phân tích chỉ đếm, điểm 394)". Câu giới hạn ở `results_summary.md` đã thêm phần cập nhật.

## 26/11/2026 (tối): MỞ TẬP KHÓA (người dùng nhắn "mở"; ghi TRƯỚC KHI chạy bất cứ bước nào chạm tập khóa)
395. **Luật sau khi mở, và phạm vi lưu đã sửa** (người dùng quyết TRƯỚC khi thấy số):
   - **Không đổi mô hình hay bậc cuối nào sau khi mở.** Bậc cuối: Đà Nẵng nhà đất v8; chung cư c3; TP. HCM h8s; Hà Nội hn_7e. c3_7e chỉ để mô tả (điểm 385).
   - **Chỉ được sửa lỗi cơ học của phần chấm** (sai file, sai cột). Mỗi lần sửa ghi rõ: lỗi gì, sửa gì, chạy lại phần nào.
   - **Mọi số tập khóa đều báo, kể cả số xấu.**
   - **Sửa phạm vi lưu (thay #6a, điểm 336), chỉ để làm app demo chạy cục bộ; không dùng để chọn hay chỉnh mô hình.** Lưu vào `cache/w6/tap_khoa/` (ngoài git), mỗi file kèm md5:
     1. dự đoán từng tin của MỌI mục được chấm, kèm khoảng T0/U0 (v6, v8) nếu có, và id tin;
     2. ma trận đặc trưng tập khóa của các bậc cuối v8, c3, h8s, hn_7e (gồm điểm Ridge và cột điều chế);
     3. mô hình đã học của các bậc cuối: LightGBM (file mô hình); từ vựng TF-IDF + idf + hệ số Ridge (v8, h8s, hn_7e). Khi lưu Ridge, tính lại điểm tập khóa từ phần đã lưu và so với điểm đã dùng; báo lệch;
     4. `MANIFEST.md`: liệt kê file, cột, đơn vị (thang ln hay triệu/m²), md5.
   - **Bảng tổng hợp vào `results/w6/tap_khoa/` (vào git):**
     - (5) KTC bootstrap 1.000 lần, seed 42, cho mọi chỉ số và mọi cặp liền kề (v3 − v1, v6 − v3, v7 − v6, v8 − v7; h8s − h7; hn_7e − hn_nen; c3_7e − c3). Lấy mẫu theo nhóm đơn vị; với chung cư là nhóm dự án, như mọi phép trước của chung cư;
     - (6) bảng phần CV đặt cạnh tập khóa cho từng mục. Số CV lấy từ lần chạy thử 5 fold trong `results/w6/thu/`;
     - (7) phân rã sai số giữa/trong đơn vị (G*, như T11b) cho các bậc cuối. Mới thêm: c3, với đơn vị là dự án; tin không có dự án tính mỗi tin một đơn vị;
     - (8) độ phủ và độ rộng khoảng T0/U0 (v6, v8) ở mức 80% và 90%;
     - (9) sai số theo phường (n, MdAPE, MdPE) cho các bậc cuối; phường có n < 30 chỉ ghi n. Khóa phường: Đà Nẵng nhà đất và chung cư là tên phường; TP. HCM và Hà Nội là quận | phường;
     - (10) chỉ số v8 theo loại hình (nhà, đất, biệt thự/liền kề, shophouse; đã có trong danh sách chấm).
   - **Cách chạy:**
     1. Che văn bản tập khóa theo thứ tự `che_nhung_tap_khoa.py dn`, `hcm`, `hn`, `cc`; cổng tự động phải bằng 0, khác 0 thì dừng.
     2. Chấm `cham_tap_khoa.py mo`, chạy từng phần riêng (nd, cc, hcm, hn), mỗi phần một lần; số tổng hợp ghi ra `results/w6/mo/`.
     3. Tổng hợp (5)–(10) bằng script mới `src/w6/tong_hop_tap_khoa.py`, chỉ đọc csv và cache.
   - **Phần code thêm để lưu (1)–(3) và tính (7) chung cư, (9)** không đổi đường tính của số chấm (đã chạy thử trên CV). Mỗi khối được bọc riêng: nếu lỗi thì ghi lỗi và chấm vẫn tiếp tục; lỗi đó là lỗi cơ học, sửa sau và ghi lại. Chạy thử khối mới ở chế độ thu phần chung cư trước khi chấm thật.
396. **TP. HCM: dùng lại bản nhúng tập khóa ngày 25/11, không nhúng lại** (người dùng: dùng lại nếu trùng hoàn toàn; kiểm 26/11 19:58, trước khi chuỗi che tới TP. HCM).
   - Bản 25/11: `cache/w6/hcm/van_ban_che.parquet` (25/11 13:22) và `vec_che.npy` (25/11 16:07; 51 lô ở `nhung/`). Đã sao lưu vào `cache/w6/hcm_2511/`; md5 `vec_che.npy` 76df073065e4748270954ba6129c5d38.
   - So văn bản: che lại tập khóa TP. HCM bằng đúng luật che (đọc từ `src/w4/w4_2b_che.py`).
     - Cùng 50.213 id, cùng thứ tự; văn bản đã che trùng từng tin.
     - md5 chuỗi văn bản (nối bằng ký tự phân cách) 080b30e6298227475bb2d087614c49f1, cả hai bản như nhau.
   - So cấu hình: đoạn nhúng của `che_nhung_tap_khoa.py` giống hệt bản commit 5bfe278 (25/11): `dangvantuan/vietnamese-embedding`, pyvi, 256 token, CPU, lô 1.000, cùng thứ tự theo số token. Bản cũ 50.213 × 768, hữu hạn, không dòng 0.
   - Cách dùng lại: `che_nhung_tap_khoa.py hcm` vẫn chạy cổng che (phải bằng 0) và ghi lại văn bản; thấy đủ 51 lô đã lưu thì không gọi mô hình nhúng, chỉ ghép lô. Kiểm: md5 `vec_che.npy` sau khi ghép phải bằng 76df0730…; nếu khác thì nhúng lại như kế hoạch. Ghi chú này cũng có trong MANIFEST.
397. **KẾT QUẢ TẬP KHÓA** (26/11, 20:07–20:37; code tại commit d483b7e; `results/w6/mo/`, `results/w6/tap_khoa/`). Không sửa lỗi cơ học nào; không khối lưu nào lỗi.
   - Kiểm trước khi chấm: md5 cả 4 file tập khóa và các file phạm vi, fold, nhóm khớp. Tập id `tap == "khoa"` trùng file tập khóa ở cả 4 phần. Cổng che đều bằng 0. Nhúng TP. HCM dùng lại bản 25/11, md5 khớp (điểm 396). Điểm Ridge v8 theo đường nhanh trùng `w6_7e_lib`, lệch 0.
   - **Đà Nẵng nhà đất** (8.324 tin, 909 nhóm đơn vị). Định dạng: R² tập khóa [KTC] (CV); MdAPE tập khóa (CV).
     - v1 0,7563 (0,7260); v3 0,8564 (0,8232); v6 0,8725 (0,8410); v7 0,8799 (0,8469).
     - **v8 0,8984 [0,8846; 0,9094] (0,8648); MdAPE 11,17% (12,84%); MdPE +0,60% (−0,33%)**.
     - Cặp: v3 − v1 +0,1001; v6 − v3 +0,0162; v7 − v6 +0,0074 [+0,0038; +0,0112]; **v8 − v7 +0,0185 [+0,0134; +0,0241]** (CV +0,0179).
     - #6b: 82 tin (0,99%) có bản gần trùng ở phần học; bỏ chúng thì số gần như không đổi (v8 − v7 +0,0183).
     - Phần giữa đơn vị: v6 35,3%, v7 32,7%, v8 24,1% [19,8; 29,1] (CV 22,7 / 21,4 / 15,5%).
     - v8 theo loại hình: nhà 0,8633 (n 3.368); đất 0,9024 (n 4.770); biệt thự/liền kề 0,8544 (n 177); shophouse n 9, chỉ báo n.
     - Định vị: tới đoạn đường MdAPE 10,72%, chỉ biết phường 13,73%. Hiệu: v8 +3,02 điểm [+1,29; +4,94]; v7 +6,12.
     - **Khoảng dự đoán, độ phủ tập khóa (CV):**
       - v8 T0: 90% → 89,0% [87,3; 90,3] (85,5%); 80% → 78,3% (73,0%);
       - v8 U0: 90% → 93,2% [91,8; 94,2] (90,7%); 80% → 84,7% (81,4%);
       - v6 T0 90% → 87,0%; v6 U0 90% → 92,3%;
       - độ rộng trung vị ở 90%: v8 T0 65,3%, v8 U0 80,7% giá đoán. U0 phủ dư ở tập khóa.
   - **Chung cư** (1.585 tin, 102 nhóm dự án):
     - mốc trung bình R² −0,0027;
     - **c3 (bậc cuối) 0,5056 [−0,0422; 0,6681] (CV 0,1982); MdAPE 19,14% (18,59%)**;
     - c3_7e (MÔ TẢ) 0,5936; c3_7e − c3 +0,0880 [+0,0298; +0,2441], ΔMdAPE −2,23 [−4,66; −0,65]. Theo cam kết điểm 385, không đổi bậc cuối;
     - phần giữa đơn vị (dự án) của c3: 60,0% [39,1; 76,6] (CV 56,7%). KTC rất rộng.
   - **TP. HCM** (50.213 tin): h7 0,8056 (0,8004); **h8s 0,8486 [0,8372; 0,8590] (0,8414); MdAPE 14,88% (15,04%)**; h8s − h7 +0,0429 [+0,0378; +0,0485] (CV +0,0410). #6b 1,13%; bỏ ra thì +0,0428. Phần giữa đơn vị: h8s 13,5% (CV 10,4%).
   - **Hà Nội** (41.458 tin): hn_nen 0,7661 (0,7508); **hn_7e 0,8283 [0,8083; 0,8459] (0,8142); MdAPE 14,52% (14,82%)**; hn_7e − hn_nen +0,0622 [+0,0536; +0,0721] (CV +0,0634). Phần giữa đơn vị: hn_7e 12,6% (CV 12,9%).
   - **Đọc chung:**
     - Mọi bậc cuối trên tập khóa bằng hoặc tốt hơn số CV. Đây là dấu hiệu mô hình không khớp quá mức vào phần CV. Một phần lý do: tập khóa học trên toàn phần CV, còn CV chỉ học 4/5.
     - Mọi cặp liền kề cùng chiều và cùng cỡ với CV.
     - Số xấu, ghi rõ: ở Đà Nẵng nhà đất, phần giữa đơn vị trên tập khóa cao hơn CV (v8 24% so với 16%); MdPE tập khóa dương (đoán cao) ở v1–v8, trái dấu với CV; T0 vẫn phủ thiếu ở mức 90% (89,0%); U0 phủ dư (93,2%).
   - Đã lưu cho app demo (ngoài git): 15 file ở `cache/w6/tap_khoa/` kèm `MANIFEST.md` và md5. Ridge của v8, h8s, hn_7e tính lại từ phần đã lưu khớp điểm đã dùng, lệch 0.
398. **Nhúng văn bản đã che PHẦN CV Hà Nội, chạy nền qua đêm** (người dùng, 26/11 tối, sau khi chấm và tổng hợp xong; ghi trước khi chạy). Chuẩn bị cho 2 PT mô tả sáng 27/11: hn_pca = hn_nen + PCA văn bản; hn_pca_7e = hn_pca + 7e. Hai PT sẽ khai báo riêng trước khi chạy. Không đổi bậc cuối hn_7e.
   - Script mới `src/w6/hn_nhung_cv.py`. Đoạn nhúng chép nguyên văn từ `che_nhung_tap_khoa.py` (cấu hình TP. HCM): `dangvantuan/vietnamese-embedding`, pyvi, 256 token, CPU, sắp theo số token, lô 1.000 lưu từng phần ở `cache/w6/hn/nhung_cv/`; chạy lại thì bỏ qua lô đã có.
   - Đầu vào: `cache/w6/hn/van_ban_che.parquet` (227.281 tin; `hn_che.py`, chỉ phần CV). Script kiểm mọi id có `tap == "cv"`. **Không nhúng tập khóa Hà Nội.**
   - Ra: `cache/w6/hn/vec_che.npy` (ngoài git), log `results/w6/hn/log_hn_nhung_cv.txt`.
   - **Kết quả (27/11 08:36):** xong 228/228 lô, tổng 717 phút, thoát mã 0, chạy offline (HF_HUB_OFFLINE). `vec_che.npy` 227.281 × 768 float32, mọi giá trị hữu hạn, không dòng nào toàn 0; chuẩn L2 từ 7,18 đến 10,26 (trung vị 8,77). 1.370 dòng có vector trùng hệt dòng khác (làm tròn 5 chữ số); 985 tin có văn bản đã che trùng nguyên văn (phần còn lại chưa kiểm, có thể khác nhau chỉ ở khoảng trắng hoặc dấu câu).
399. **Kiểm mô tả: vì sao R² tập khóa Đà Nẵng nhà đất cao hơn CV khoảng 0,03** (người dùng, 26/11 tối; chỉ đọc file, không học mô hình; `src/w6/kiem_khoa_cao_hon_cv.py`, `results/w6/tap_khoa/kiem_khoa_cao_hon_cv.csv`, log cùng thư mục; hai bảng theo loại hình và cỡ nhóm chạy trực tiếp, số ghi dưới đây).
   - **Tách tập khóa đúng:** tỉ lệ tin tập khóa có đơn vị xuất hiện trong CV là 0,00% ở cả ba khu vực (Đà Nẵng 0/926 đơn vị, TP. HCM 0/3.595, Hà Nội 0/3.294). Tỉ lệ có phường xuất hiện trong CV là 100% (như thiết kế: tách theo nhóm đơn vị, không theo phường).
   - **Phương sai y:** CV 0,5235, tập khóa 0,4558. Tập khóa có phương sai thấp hơn, tức là yếu tố này kéo R² xuống, không lên.
   - **Sai số thang ln của v8:**
     - CV: MSE 0,0708; MAE 0,1787.
     - Tập khóa: MSE 0,0463 (thấp hơn 35%); MAE 0,1528.
     - Tách hai nguồn: giữ MSE như CV và lấy phương sai của tập khóa thì R² 0,845; giữ MSE của tập khóa và lấy phương sai như CV thì R² 0,912. **Chênh lệch đến hoàn toàn từ sai số thấp hơn.**
   - **R² v8 theo fold CV:** 0,8794; 0,8692; 0,8481; 0,8617; 0,8618 (khoảng 0,031). Tập khóa 0,8984 cao hơn fold tốt nhất 0,019. MSE tập khóa 0,046 thấp hơn fold thấp nhất (0,065).
   - **Gần trùng:** 82 tin (0,99%); bỏ ra thì R² 0,8978. Không giải thích được chênh lệch.
   - **Thành phần, theo loại hình:** tập khóa chỉ có 9 shophouse (0,1%), CV có 830 (1,9%). Đổi trọng số CV theo loại hình của tập khóa thì MSE 0,0708 → 0,0693, giải thích rất ít. MSE tập khóa thấp hơn ở mọi loại (nhà 0,044 so với 0,060; đất 0,048 so với 0,074).
   - **Thành phần, theo cỡ nhóm đơn vị:** luật chọn tập khóa (điểm 4: thêm nhóm tới 15% số tin của phường, bỏ nhóm làm vượt 20%) loại các nhóm lớn.
     - Tập khóa không có nhóm > 300 tin và chỉ 4,4% tin thuộc nhóm 101–300; CV có 7,8% và 20,8%.
     - Số tin trung vị của nhóm chứa một tin: tập khóa 25, CV 51.
     - Nhóm lớn có sai số lớn hơn (MSE CV 0,082–0,085). Đổi trọng số CV theo cỡ nhóm của tập khóa thì MSE 0,0708 → 0,0664, giải thích khoảng 1/5 khoảng chênh.
     - Trong cùng nhóm cỡ, tập khóa vẫn thấp hơn (nhóm 11–100: khoảng 0,041 so với 0,064).
   - **Kết luận: không có dấu hiệu tách sai.**
     - Khoảng 1/5 chênh lệch do cách chọn tập khóa: tập khóa thiếu nhóm đơn vị lớn và thiếu shophouse, vốn khó đoán.
     - Phần còn lại là sai số thấp hơn đều ở mọi loại và mọi cỡ nhóm. Phần này phù hợp với việc học trên toàn phần CV (thêm 25% dữ liệu so với mỗi fold) cộng biến động mẫu (909 nhóm; KTC R² tập khóa [0,885; 0,909]). Không tách được hai phần này nếu không học lại mô hình.
     - Hệ quả khi báo cáo: số tập khóa Đà Nẵng hơi lạc quan so với một tập tin mới bất kỳ, vì tập khóa thiếu nhóm lớn; số CV là ước lượng thận trọng hơn.
400. **PoC định giá chạy cục bộ: lõi dự đoán một tin và phép kiểm khớp** (người dùng duyệt `docs/app/SPEC_POC.md` ngày 26/11 tối, kèm mục "Quyết định khi duyệt"; ghi TRƯỚC KHI CHẠY). Phép **Đo** cơ học, không phải phép thử; không học lại, không đổi mô hình hay bậc cuối; không dùng tập khóa để chỉnh gì.
   - Mô hình: v8 nhà đất Đà Nẵng đã chấm (`cache/w6/tap_khoa/nd_v8_lightgbm.txt`, `nd_v8_ridge.parquet`).
   - Dựng lại từ PHẦN CV, tất định: PCA văn bản (32), bộ mã hóa mức giá khu vực, bảng tra đoạn đường/phường (gộp từ bảng mỗi tin đã dùng lúc chấm), phân vị cho cảnh báo. Script `poc/xuat_du_lieu.py` → `poc/data/` (ngoài git).
   - Kiểm (`poc/kiem_khop.py`, log `results/w6/poc/`; chỉ số tổng hợp):
     - K1: md5 file đã lưu; mô hình nạp từ file dự đoán lại ma trận đặc trưng tập khóa đã lưu, lệch ≤ 1e-6.
     - K2: từng khối cột tính từ dữ liệu thô so với ma trận đã lưu (8.324 tin tập khóa); định vị, tọa độ, OSM và đặc trưng bảng trên toàn 51.511 tin; văn bản đã che trùng từng chuỗi.
     - K4: bảng tra đơn vị của bộ mã hóa (2.000 tin CV, lệch 0).
     - K0a: 50 tin tập khóa (seed 42, phân tầng theo loại hình và cách định vị), dữ liệu thô + vector câu đã lưu → lệch ≤ 1e-6.
     - K0b: như K0a nhưng nhúng lại từng tin; |Δ| ≤ 0,001 ở ≥ 99% tin và ≤ 0,01 ở mọi tin. Không đạt thì báo, không nới.
   - Chạy phần nhẹ khi RAM trống ≥ 3 GB; K0b (nạp mô hình nhúng) chờ `hn_nhung_cv.py` xong. Giao diện chỉ làm sau khi báo người dùng kết quả kiểm.
   - Không đọc `W2/eval/lockbox_ids.csv`; tập khóa xác định bằng cột `tap` của `load_p1`. Văn bản thô tập khóa chỉ đọc trong bộ nhớ, không ghi ra file.
   - **Sửa ngưỡng chạy (người dùng, 26/11 khoảng 22:20, trước khi chạy):** phần nhẹ (xuất dữ liệu, K1, K2, K4, K0a) chạy khi RAM trống ≥ 1,5 GB; K0b (nạp mô hình nhúng) khi trống ≥ 2 GB, không chờ `hn_nhung_cv.py`. Trong lúc chạy, RAM trống < 0,8 GB thì dừng phép đang chạy và báo; không đụng tiến trình nhúng Hà Nội.
   - **Kết quả (26/11 22:35–22:59, runner độc lập `poc/chay_dem.py` dưới giám sát `poc/giam_sat.py`):** K1, K2 (46 mục), K4, K0a, K0b đều đạt, mọi mục lệch 0. Riêng K0b: vector câu lệch tối đa 1,2e-5 nhưng dự đoán không đổi. Số ở `results_summary.md`, `poc/BAO_CAO_DEM.md`. Giao diện `poc/app.py` mới chạy thử trên dữ liệu giả (`poc/data_gia/`); chưa đổi sang lõi thật.
401. **PoC, hàng chờ qua đêm thứ hai** (người dùng, 26/11 khoảng 23:10; ghi TRƯỚC KHI CHẠY). Phép **Đo** cơ học; không học lại, không đổi mô hình; không dùng tập khóa để chỉnh gì. Chạy bằng `poc/chay_dem.py` (điểm lưu, nhường RAM, thử lại) dưới `poc/giam_sat.py`; không đụng tiến trình nhúng Hà Nội.
   1. Đà Nẵng, lõi thật (`poc/giao_tiep.py` NGUON = "that"): TOÀN BỘ 8.324 tin tập khóa qua đường một tin (vector câu đã lưu), ≤ 1e-6. Thêm cảnh báo "giá trị nhập khác giá trị đọc từ mô tả" (mức thông tin; mét: lệch > max(0,5; 10%); số đếm: khác).
   2. TP. HCM (h8s) và Hà Nội (hn_7e): mô hình và từ vựng đã lưu lúc chấm. Dựng lại từ PHẦN CV: bộ mã hóa mức giá khu vực; PCA vector câu (TP. HCM, như cham_tap_khoa); bảng tra đơn vị = mọi (quận, phường, đường) của df_scope. Đoạn mã chuẩn hóa quận/phường lấy nguyên văn từ `hcm_pham_vi.py`, `hn_pham_vi.py`; đặc trưng bảng dùng chung hàm Đà Nẵng (`hcm_dac_trung.py`, `hn_dac_trung.py` chép đúng quy tắc). Kiểm: K1; K2 trên toàn tập khóa + 20.000 tin CV ngẫu nhiên (seed 42) (không phải toàn bộ phần CV, để tiết kiệm RAM); K4; K0a 50 tin; toàn bộ tập khóa (TP. HCM 50.213, Hà Nội 41.458) ≤ 1e-6; K0b TP. HCM 300 tin nhúng lại (ngưỡng như Đà Nẵng).
   3. K0b Đà Nẵng 1.000 tin. 4. Độ bền: 300 tin giả/thành phố ở giá trị biên, qua đúng đường app gọi; đạt khi không sập và có giá hoặc từ chối rõ. 5. App: chọn thành phố; màn độ tin cậy cho cả 3 (TP. HCM, Hà Nội: bảng xếp hạng, không có ranh phường); AppTest headless mọi màn.
   - TP. HCM, Hà Nội chưa có khoảng dự đoán (T0/U0 chỉ đo cho v6, v8): app chỉ hiện giá đoán và ghi rõ "chưa có khoảng". Màn tra tin tập khóa chỉ có Đà Nẵng.
   - **Sửa lỗi cơ học (26/11 23:44), trong lúc chạy:** Đà Nẵng toàn bộ tập khóa lần 1 đạt 8.323/8.324 tin; 1 tin lệch 5,5e-3 (thang ln). Chẩn đoán: PCA tính trên MỘT dòng (BLAS đi nhánh nhân vectơ) lệch 1,2e-6 so với PCA theo lô lúc chấm, đủ đổi một điểm chia cây; thay 32 cột PCA bằng giá trị theo lô, hoặc tính PCA trên lô 2 dòng, thì lệch 0. Sửa `lib_poc.pca_van_ban`: một vector thì tính trên lô 2 dòng (lặp lại) rồi lấy dòng đầu. Không đổi mô hình, không đổi ngưỡng. Kết quả lần 1 giữ nguyên (`poc/trang_thai/dn_TB_ban1.*`, có trong báo cáo); chạy lại Đà Nẵng toàn bộ bằng bản sửa. Các phép trước đó (K0a, K0b 50 tin) chạy bằng bản chưa sửa và đã đạt.
   - **Tăng tốc (23:20):** `lib_poc.diem_ridge` dựng bộ đếm cụm từ một lần (cùng tham số, cùng thứ tự chỉ số như `w6_tfidf_nhanh.dem`; đã so 200 văn bản: ma trận đếm giống hệt), thay vì dựng lại mỗi tin (0,3 → 0,1 giây/tin).
   - **TP. HCM K2 (00:2x 27/11):** 20/21 mục đạt (ghi 22/23 trước đây là đếm sai; đếm lại từ `results/w6/poc/kiem_khop.csv` lúc 05:5x); mục "loai, huong (tập khóa)" khác 1 ô (hướng "Đông Nam, Tây Bắc" không có trong danh mục của mô hình: ma trận lúc chấm ghi trống, đường một tin giữ chuỗi trước khi ráp, khi ráp cũng thành trống). Dự đoán ráp theo lô lệch 0; K0a 50/50 lệch 0. Ghi là KHÔNG ĐẠT kèm giải thích (`poc/GHI_CHU_DEM.md`); không sửa số. Đà Nẵng toàn bộ lần 2 (bản sửa PCA): 8.324/8.324, lệch 0.
   - **Sửa lỗi cơ học lần 2 (27/11 khoảng 03:37; ghi TRƯỚC KHI CHẠY LẠI, runner chạy lại từ 03:38):** TP. HCM toàn bộ tập khóa (PCA lô 2 dòng) đạt 50.202/50.213 tin; 11 tin lệch 6,6e-5 đến 3,5e-3. Chẩn đoán (chỉ dùng vector câu và ma trận đã lưu): ở cả 11 tin chỉ nhóm cột văn bản lệch (PCA 1,2e-6 đến 2,4e-6), mọi nhóm khác lệch 0. Tính PCA trên lô lặp lại 1–32 dòng thì còn lệch; từ 48 dòng trở lên thì lệch 0. Đo trên toàn bộ tập khóa: lô 64 dòng cho lệch PCA = 0 ở cả 8.324 tin Đà Nẵng và 50.213 tin TP. HCM (lô 33 dòng: Đà Nẵng còn lệch ở mọi tin). Sửa `lib_poc.pca_van_ban` sang lô 64 dòng. Không đổi mô hình, không đổi ngưỡng. Kết quả cũ giữ nguyên (`poc/trang_thai/dn_TB_ban2.*`, `hcm_TB_ban1.*`, có trong báo cáo). Chạy lại bằng bản sửa mọi phép đi qua PCA một tin: K0a, K0b (Đà Nẵng 50 và 1.000 tin), Đà Nẵng toàn bộ, TP. HCM K0a, toàn bộ, K0b 300; cùng độ bền Đà Nẵng, TP. HCM và app. Hà Nội không có PCA nên giữ nguyên.
   - **Kết quả cuối (27/11 05:49, bản PCA lô 64 dòng):** toàn bộ tập khóa qua đường một tin lệch 0 ở mọi tin: Đà Nẵng 8.324/8.324, TP. HCM 50.213/50.213, Hà Nội 41.458/41.458. K0a 50/50 lệch 0 ở cả 3 thành phố. K0b: Đà Nẵng 1.000 tin, 999 tin \|Δ\| ≤ 0,001, lớn nhất 1,49e-3, đạt; TP. HCM 300/300, lệch 0, đạt. Độ bền 300 tin × 3: 0 lỗi. App 8/8. Còn ghi KHÔNG ĐẠT: TP. HCM K2 "loai, huong", 1 ô (giải thích ở trên, dự đoán không đổi). Lần chạy lại đầu tiên sót 4 phép dùng lại điểm lưu lô cũ (K0b Đà Nẵng 1.000, K0b TP. HCM, độ bền Đà Nẵng và TP. HCM); đã chạy lại thật lúc 05:36–05:49, số giống hệt. Chi tiết: `poc/BAO_CAO_DEM.md`, `poc/GHI_CHU_DEM.md`, `results_summary.md`.
402. **Chấp nhận 1 ô hướng nhà TP. HCM lệch ở K2 của PoC** (người dùng, 27/11 sáng). Mục K2 "loai, huong (tập khóa)" của TP. HCM khác đúng 1 ô (điểm 401): hướng "Đông Nam, Tây Bắc" không có trong danh mục của mô hình h8s. Ma trận lúc chấm ghi trống; đường một tin giữ chuỗi trước khi ráp, khi ráp vào mô hình cũng thành trống. Dự đoán toàn bộ 50.213 tin tập khóa lệch 0. Người dùng chấp nhận: không sửa mã, không sửa số; trong kết quả vẫn ghi 20/21 mục đạt kèm giải thích này. Commit PoC: `poc/` (trừ thư mục dữ liệu trong `.gitignore`), `docs/app/`, `results/w6/poc/`.
403. **Hà Nội: 2 PT MÔ TẢ hn_pca và hn_pca_7e** (người dùng, 27/11 sáng; ghi TRƯỚC KHI CHẠY). **Bậc cuối Hà Nội vẫn là hn_7e**; hai PT chỉ để mô tả, không giữ/bỏ, không đổi gì sau khi thấy số. Kết quả tập khóa đã mở không dùng ở đây (chỉ phần CV).
   - Phần CV Hà Nội (227.281 tin), fold `fold_don_vi_s42` (như hn_nen, hn_7e), V6_PARAMS. Dữ liệu, cột H2, mức giá khu vực (fold trong theo nhóm đơn vị), kho đếm TF-IDF và hàm so sánh nạp nguyên văn từ `src/w6/hn_mo_hinh.py`. Script mới `src/w6/hn_pca.py`.
   - hn_pca = hn_nen + 32 thành phần PCA của vector câu (`cache/w6/hn/vec_che.npy`, điểm 398): PCA(32, random_state=42), khớp trong từng fold CHỈ trên tin học, biến đổi tin kiểm tra bằng PCA đó (đúng cách của v7 và h7).
   - hn_pca_7e = hn_pca + cấu hình 7e như hn_7e: điểm Ridge TF-IDF trên văn bản đã che (từ vựng bỏ cụm lóng giá như h8s/hn_7e, lồng 5 fold trong theo nhóm đơn vị) + 15 cột điều chế.
   - Kiểm trước khi so: hn_nen chạy lại theo đường của script khớp OOF đã lưu (≤ 1e-9), không khớp thì dừng.
   - Báo: R², MdAPE từng mô hình; ΔR², ΔMdAPE, ΔMAE, ΔPPE10/20 [KTC 95%, bootstrap 1.000 lần theo nhóm đơn vị, seed 42] cho hn_pca − hn_nen, hn_pca_7e − hn_pca và hn_pca_7e − hn_7e (mô tả); phân rã giữa/trong đơn vị (G*) kèm KTC của hiệu.
   - **Ước đoán ghi trước:** hn_pca − hn_nen từ +0,010 đến +0,030; hn_pca_7e − hn_pca từ +0,035 đến +0,055; hn_pca_7e − hn_7e từ 0 đến +0,005.
   - Nếu hn_pca − hn_nen > 0,02: chạy phép giả TRƯỚC KHI BÁO: xáo vector câu giữa các tin (cùng hoán vị seed 42 như phép giả của hn_7e), hn_nen + PCA (khớp trong fold như trên) của vector đã xáo; đạt khi |ΔR²| ≤ 0,002 so với hn_nen. Không đạt thì báo, không sửa.
   - OOF: `results/w6/hn/oof/hn_pca__fold_don_vi_s42.parquet`, `hn_pca_7e__…`; số: `results/w6/hn/hn_pca.csv`, `hn_pca_phan_ra*.csv`, log `log_hn_pca.txt`.
   - **Số phép thử 94 → 96.**
404. **Đo: khoảng dự đoán 90% và 80% cho h8s (TP. HCM) và hn_7e (Hà Nội), và đưa vào PoC** (người dùng, 27/11 sáng; ghi TRƯỚC KHI CHẠY). Phép **Đo**, sau khi mở tập khóa; không đổi mô hình, không đổi bậc cuối, không dùng tập khóa để chỉnh gì (hằng số chỉ lấy từ phần CV).
   - Cách tính: phần dư r = y − dự đoán ngoài fold s42 trên phần CV (`results/w4/oof_hcm/h8s__fold_don_vi_s42.parquet`, `results/w6/hn/oof/hn_7e__fold_don_vi_s42.parquet`); phân vị hiệu chỉnh mẫu hữu hạn `g2_b1_lib.phan_vi` (như T0/U0) ở α = 0,10 và 0,20; khoảng = dự đoán + [q_dưới; q_trên] (thang ln). Một cặp hằng số cho cả thành phố.
   - **Khác Đà Nẵng:** Đà Nẵng (T0/U0, điểm 331, 338, 381) lấy phần dư trong của tập học bằng GroupKFold(4) riêng ở mỗi fold (U0 theo nhóm đơn vị), tức học lại mô hình trên 3/4 tập học. Ở đây không học lại: dùng thẳng phần dư ngoài fold s42 (mô hình học trên 4/5 phần CV, đơn vị chưa thấy), nên gần U0 về kịch bản nhưng không cùng cách chia.
   - Báo: độ phủ, hụt dưới/trên, độ rộng trung vị (% giá đoán, `g2_b1_lib.do_rong_pct`), Winkler; (a) trên phần CV cùng mẫu (theo cách dựng ≈ mức danh nghĩa, chỉ để đối chiếu); (b) trên phần CV chéo fold: hằng số tính từ 4 fold, áp vào fold còn lại (thêm, để có số CV không tự khớp); (c) trên tập khóa: dự đoán đã lưu (`cache/w6/tap_khoa/hcm_du_doan.parquet`, `hn_du_doan.parquet`) + hằng số từ toàn phần CV; KTC 95% bootstrap 1.000 lần theo nhóm đơn vị, seed 42 (`g2_b1_lib.ma_tran_bs`).
   - Script mới `src/w6/khoang_tp.py` → `results/w6/tap_khoa/khoang_tp.csv`, log `log_khoang_tp.txt`. PoC: ghi hằng số 90% và 80% vào `poc/data_hcm/khoang.json`, `poc/data_hn/khoang.json` (cập nhật md5 trong `MANIFEST_POC.csv`); `lib_poc` đọc khoảng cho cả 3 thành phố; chữ trên app ghi đúng cách tính và độ phủ đo được của từng thành phố. Chạy lại kiểm app (AppTest, 3 thành phố) và độ bền; commit.
405. **Kết quả điểm 403 (hn_pca, hn_pca_7e; PT mô tả)** (27/11 09:25–09:49; code 3124347; `results/w6/hn/hn_pca*.csv`, `log_hn_pca.txt`). Bậc cuối Hà Nội vẫn hn_7e; không đổi gì.
   - Kiểm: hn_nen chạy lại khớp OOF đã lưu, lệch 0. PCA (bộ giải covariance_eigh) giữ 64,3–64,4% phương sai ở cả 5 fold. Kho đếm 225.963 cụm, loại 10 cụm lóng giá (như hn_7e).
   - R² (MdAPE): hn_nen 0,7508 (17,72%); hn_pca 0,7754 (16,67%); hn_7e 0,8142 (14,82%); hn_pca_7e 0,8191 (14,57%).
   - hn_pca − hn_nen: ΔR² +0,0247 [+0,0198; +0,0321] (ước đoán +0,010 đến +0,030: trong khoảng); ΔMdAPE −1,05 [−1,26; −0,88].
   - hn_pca_7e − hn_pca: ΔR² +0,0437 [+0,0362; +0,0525] (ước đoán +0,035 đến +0,055: trong khoảng); ΔMdAPE −2,10 [−2,37; −1,87].
   - hn_pca_7e − hn_7e (mô tả): ΔR² +0,0050 [+0,0038; +0,0066] (ước đoán 0 đến +0,005: ở đúng cận trên); ΔMdAPE −0,25 [−0,35; −0,18].
   - Phân rã (phần giữa đơn vị): hn_nen 18,3%; hn_pca 16,2%; hn_7e 12,9%; hn_pca_7e 12,0%. hn_pca − hn_nen: Δgiữa −0,0093 [−0,0148; −0,0057], Δtrong −0,0154 [−0,0170; −0,0138].
   - **Phép giả (vì hn_pca − hn_nen > 0,02): KHÔNG ĐẠT theo luật ghi trước.** Xáo vector câu: hn_pca-giả − hn_nen ΔR² −0,0029 [−0,0040; −0,0018], |ΔR²| > 0,002. Lệch về phía ÂM: 32 cột nhiễu làm mô hình kém đi một chút, không có dấu hiệu vector câu mang thông tin của tin khác. Ghi đúng là không đạt, không sửa ngưỡng hay mô hình; hai PT chỉ để mô tả nên không có quyết định nào phụ thuộc vào phép này.
   - Số phép thử 96.
406. **Kết quả điểm 404 (khoảng 90%/80% cho h8s, hn_7e; Đo)** (27/11 09:29; `results/w6/tap_khoa/khoang_tp.csv`, `log_khoang_tp.txt`). Kiểm: R² tập khóa tính lại từ dự đoán đã lưu khớp bảng chấm (0,8486; 0,8283).
   - h8s: q 90% −0,4585/+0,4531, độ rộng 94,1% giá; độ phủ CV chéo fold 90,0% [89,4; 90,5], tập khóa 90,0% [89,2; 90,7] (hụt dưới 4,9%, hụt trên 5,2%). 80%: q −0,3185/+0,3253, rộng 65,7%; CV chéo fold 80,0%, tập khóa 80,1% [79,0; 81,1].
   - hn_7e: q 90% −0,4165/+0,4241, độ rộng 86,9% giá; CV chéo fold 90,0% [89,0; 90,7], tập khóa 90,4% [89,7; 91,1] (hụt dưới 4,4%, hụt trên 5,2%). 80%: q −0,3034/+0,3072, rộng 62,1%; CV chéo fold 80,0%, tập khóa 80,7% [79,7; 81,5].
   - CV cùng mẫu đúng 90,0%/80,0% theo cách dựng (chỉ để đối chiếu). Hằng số theo từng fold lệch nhau ≤ 0,015 (thang ln).
   - PoC: `poc/data_hcm|data_hn/khoang.json` (md5 cập nhật trong MANIFEST_POC.csv); `lib_poc` đọc khoảng cho cả 3 thành phố (khóa `TP_CFG[tp]['khoang']`); câu giải thích theo thành phố (`giao_tiep.mo_ta_khoang`, số đọc từ file); `HUONG_DAN.md`; chữ thanh bên ghi đủ 3 mô hình (trước ghi "Mô hình v8" cho cả 3 thành phố). Kiểm `poc/kiem_khoang.py`: 16/16 đạt (nạp, hằng số khớp, khoảng một tin = exp(y + q) lệch 0, AppTest mọi màn × 3 thành phố, màn Định giá hiện khoảng và câu đúng thành phố). Độ bền 300 tin × 3 không chạy lại (chỉ thêm phép exp trên giá đoán).
407. **PoC: kiểm hồi quy và kiểm thử trước khi viết báo cáo** (người dùng, 27/11; ghi TRƯỚC KHI CHẠY). Phép **Kiểm** cơ học: không đổi mô hình, mã lõi hay ngưỡng; tập khóa chỉ đi qua các phép kiểm tự động như điểm 400–401 (kết quả chỉ có số).
   1. **Hồi quy** trên commit chứa khai báo này (mã PoC giống 8154ad0, chỉ thêm runner). Runner ghi hash `git rev-parse HEAD`, dừng nếu file đã theo dõi trong `poc/` hoặc `src/` bị sửa. Chạy lại một lượt, cùng ngưỡng điểm 400–401:
      - Đà Nẵng (`kiem_khop`): K1, K2 (51.511 tin), K4, K0a 50 tin. TP. HCM và Hà Nội (`kiem_tp`): K1, K2 (tập khóa + 20.000 tin CV), K4, K0a 50 tin.
      - Toàn bộ tập khóa qua đường một tin ở 3 thành phố (≤ 1e-6).
      - K0b **rút gọn**: Đà Nẵng 50 tin (bộ 50 tin của K0a, như K0b đầu tiên), TP. HCM 50 tin (seed 42); lần trước 1.000 và 300 tin.
      - `poc/kiem_khoang.py` (16 mục, gồm AppTest mọi màn × 3 thành phố). Độ bền 300 tin × 3 thành phố (lần đầu chạy lại sau điểm 404).
      - Biết trước: TP. HCM K2 "loai, huong" khác 1 ô (điểm 402, đã chấp nhận); vẫn ghi KHÔNG ĐẠT đúng số, không tính là hồi quy.
      - Runner mới `poc/chay_hoi_quy.py`, cùng cách của `chay_dem.py` (điểm lưu theo bước/lô ở `poc/trang_thai/hq_2711/`, nhường RAM, thử lại 3 lần), chạy tách khỏi phiên. Kết quả `results/w6/poc/hoi_quy_2711.csv`, log `log_hoi_quy_2711.txt`. Không ghi đè `kiem_khop.csv` (app đọc file này).
   2. **Khởi động sạch** theo đúng `poc/HUONG_DAN.md`, trong một tiến trình PowerShell mới, TRƯỚC khi chạy hồi quy (máy rảnh): đo thời gian tới khi máy chủ trả lời (`/_stcore/health`). Thời gian lần định giá đầu tiên mỗi thành phố đo bằng AppTest headless trong tiến trình Python mới (máy không có trình duyệt tự động; không cài gì), thứ tự Đà Nẵng → TP. HCM → Hà Nội, kèm lần thứ hai; ghi rõ là AppTest, không phải bấm trong trình duyệt. Ghi mọi lệch giữa HUONG_DAN và thực tế.
   3. **Rà câu thông báo:** mọi câu từ chối/cảnh báo/thông tin app có thể hiện; đề xuất câu thay cho câu khó hiểu, quá kỹ thuật hoặc lộ tên nội bộ. **Chưa sửa**, chờ người dùng duyệt.
   4. `poc/KIEM_THU_NGUOI_DUNG.md`: checklist kiểm tay 10–15 bước (làm gì, kỳ vọng, ô Đạt/Không đạt/Ghi chú), đánh dấu 3 màn nên chụp cho báo cáo và slide.
   5. Kết quả: decision_log (điểm mới), mục mới 27/11 ở cuối `poc/BAO_CAO_DEM.md` (thêm, không ghi đè), results_summary, CHI_MUC; commit. Không đạt thì báo, không nới ngưỡng, không sửa mã.
408. **PoC: đổi điểm 407 mục 1 sang kiểm hồi quy RÚT GỌN** (người dùng, 27/11 khoảng 16:05; ghi TRƯỚC KHI CHẠY). Bản đầy đủ dừng theo yêu cầu lúc 16:05 giữa TP. HCM K2 (xong 4/8 lô); điểm lưu `poc/trang_thai/hq_2711/` và log giữ nguyên. Mục 2–4 của điểm 407 giữ nguyên.
   - **Lý do:** đường tính giá đoán không đổi từ lần chạy toàn bộ tập khóa cuối cùng; kết quả toàn bộ cũ (điểm 401: TP. HCM 50.213/50.213, Hà Nội 41.458/41.458, Đà Nẵng 8.324/8.324, lệch 0) vẫn là bằng chứng chính. Bằng chứng không đổi:
      - PoC chưa có commit lúc chạy toàn bộ (Hà Nội 02:20–03:21, TP. HCM 03:58–05:32 ngày 27/11); commit đầu 90d20d2 lúc 09:21. Lần sửa cuối của `lib_poc.py` trước 90d20d2 là bản PCA lô 64 dòng lúc 03:37:46, trước khi runner khởi động lại 03:38:33 (nhật ký phiên làm việc); từ đó đến 09:21 không có lần sửa nào vào `lib_poc.py`, `giao_tiep.py`. Hà Nội không dùng PCA (`pca=False`), nên bản sửa 03:37 không chạm đường Hà Nội.
      - `git diff 90d20d2 HEAD` trên `lib_poc.py`, `giao_tiep.py`: chỉ (a) thêm khóa `khoang` vào TP_CFG; (b) TP. HCM, Hà Nội đọc `khoang.json` thay cho `{}`; (c) `kh = …get(TP_CFG[tp]['khoang'])` thay cho `get('v8_U0_90')`, dùng cho `khoang_90 = exp(y + q)`; (d) docstring; (e) hàm mới `mo_ta_khoang` (chữ hiển thị). Không dòng nào chạm phép tính y. `kiem_tp.py`, `kiem_khop.py` không đổi.
      - Dữ liệu PoC (không nằm trong git; md5 kiểm lúc nạp theo `MANIFEST_POC.csv`): mọi file sửa lần cuối 26/11 22:20–23:42, trừ `khoang.json` và `MANIFEST_POC.csv` của TP. HCM, Hà Nội (27/11 09:29, điểm 404; `khoang_tp.py` chỉ sửa dòng khoang.json của MANIFEST). `khoang.json` không dùng để tính y.
   - **Chạy** (`poc/chay_hoi_quy.py rut_gon`, điểm lưu `poc/trang_thai/hq_2711_rg/`, commit chứa khai báo này; mã PoC giống f1df08c): TP. HCM K4, K0a 50 tin; Hà Nội K1, K4, K0a 50 tin; mẫu ngẫu nhiên 5.000 tin tập khóa mỗi thành phố (seed 42, `kiem_tp.chon`) qua đường một tin, ngưỡng ≤ 1e-6 như cũ; độ bền 300 × 3 thành phố; `kiem_khoang.py` 16 mục.
   - **Giữ từ bản đầy đủ** (commit f1df08c, đã xong trước khi dừng): Đà Nẵng K1, K2 (46 mục), K4, K0a, K0b 50 tin, TOÀN BỘ 8.324 tin (17,1 phút, gồm 1,7 phút nghỉ chờ RAM; người dùng cho chạy toàn bộ Đà Nẵng nếu dưới 15 phút: đã chạy xong nên giữ, không chạy lại); TP. HCM K1. Không chạy: TP. HCM, Hà Nội K2 (lần trước đạt, trừ 1 ô điểm 402) và K0b TP. HCM.
   - Kết quả gộp `results/w6/poc/hoi_quy_2711.csv` (cột commit, bản). Không đạt thì báo, không nới ngưỡng, không sửa mã.
409. **Kết quả điểm 407–408 (kiểm hồi quy PoC rút gọn và kiểm thử trước báo cáo)** (27/11 15:10–16:24; `results/w6/poc/hoi_quy_2711.csv`, `log_hoi_quy_2711.txt`; `poc/BAO_CAO_DEM.md` mục 27/11). Không sửa mã, không đổi ngưỡng.
   - **Hồi quy: 80/80 mục đạt.** Bản đầy đủ (commit f1df08c, dừng 16:05): Đà Nẵng K1 1/1, K2 46/46, K4 1/1, K0a 50/50 tin lệch 0, K0b 50 tin (rút gọn) 3/3 (|Δ| lớn nhất 0; lệch vector câu lớn nhất 1,17e-5), **toàn bộ 8.324/8.324 tin lệch 0** (17,1 phút, gồm 2 phút nghỉ chờ RAM); TP. HCM K1 1/1. Bản rút gọn (commit a633573): TP. HCM K4 1/1, K0a 50/50, **mẫu 5.000/5.000 tin lệch 0**; Hà Nội K1 1/1, K4 1/1, K0a 50/50, **mẫu 5.000/5.000 tin lệch 0**; độ bền 300 × 3: 0 lỗi ở cả 3 thành phố (có giá 213, từ chối 87, như lần trước); `kiem_khoang` 16/16.
   - Không chạy lại: TP. HCM, Hà Nội K2 (lần trước đạt, trừ 1 ô điểm 402; bản đầy đủ dừng ở TP. HCM K2 lô 4/8, chưa tổng hợp), K0b TP. HCM, toàn bộ tập khóa TP. HCM, Hà Nội (thay bằng mẫu 5.000; bằng chứng toàn bộ vẫn là lần chạy điểm 401).
   - **Khởi động sạch** (lệnh nguyên văn HUONG_DAN, tiến trình PowerShell mới, thư mục bắt đầu là thư mục người dùng): máy chủ trả lời sau 5,9 giây; dòng "You can now view…" sau khoảng 7 giây. Lần định giá đầu (AppTest, tiến trình mới, không phải trình duyệt): Đà Nẵng 25,7 giây, TP. HCM 18,2 giây (1,0 giây nếu đã định giá Đà Nẵng trước, vì dùng chung mô hình nhúng), Hà Nội 0,9 giây; các lần sau 0,3–0,5 giây. Lần thử đầu của tôi lỗi do bọc dấu ngoặc khi gọi Start-Process (không phải do HUONG_DAN); đo lại bằng file .ps1 chép nguyên văn hai dòng lệnh.
   - Lệch HUONG_DAN/app với thực tế (chưa sửa): (1) màn Giới hạn trong app còn ghi "Chỉ nhà đất Đà Nẵng" và chỉ có số CV Đà Nẵng; tên tab "Định giá nhà đất Đà Nẵng (PoC)"; (2) HUONG_DAN không nói tháng chỉ chọn được đến 03/2026; (3) lần định giá đầu, cửa sổ PowerShell in cảnh báo của pyvi và thanh "Loading weights" (vô hại), HUONG_DAN chưa nói; (4) màn Tra tin ghi "121/124 mục kiểm khớp đạt" (tính cả 2 lần chạy cũ đã thay và 1 ô điểm 402), HUONG_DAN chưa giải thích. Thời gian lần đầu khớp HUONG_DAN ("khoảng nửa phút").
   - Rà câu thông báo: 20 câu/nhóm câu đề xuất sửa (danh sách ở `poc/BAO_CAO_DEM.md` mục 27/11), **chờ người dùng duyệt, chưa sửa**. Nặng nhất: số thập phân dấu chấm (ngưỡng diện tích "18.056–415 m²" đọc thành mười tám nghìn); câu khoảng 90% TP. HCM/Hà Nội lộ tên mô hình và thuật ngữ ("phân vị phần dư ngoài fold của h8s trên phần CV"); dòng "121/124 mục kiểm khớp đạt (poc/BAO_CAO_DEM.md)".
   - Checklist kiểm tay: `poc/KIEM_THU_NGUOI_DUNG.md` (15 bước; chụp ảnh ở bước 2, 12, 13). Số kỳ vọng của tin mẫu đo bằng AppTest: Đà Nẵng 70,1, TP. HCM 168,3, Hà Nội 32,0 triệu/m².
410. **PoC: sửa câu chữ giao diện theo 20 đề xuất (điểm 409) và nguyên tắc người dùng duyệt** (người dùng, 27/11 chiều; ghi TRƯỚC KHI SỬA). Chỉ sửa chữ hiển thị, định dạng số, bắt lỗi ở giao diện và tài liệu; **không sửa `lib_poc.py`** (đường dự đoán), không đổi mô hình hay dữ liệu.
   - Nguyên tắc: không lộ tên nội bộ trên giao diện (v8/h8s/hn_7e → "mô hình Đà Nẵng / TP. HCM / Hà Nội"; bỏ "U0", "CV", "ln(giá/m²)", "phân vị phần dư ngoài fold", "MdPE"; "OSM" → "bản đồ OpenStreetMap"); số kiểu Việt Nam (phẩy thập phân, chấm hàng nghìn); câu khoảng 90% thống nhất, cách tính để ở HUONG_DAN; dòng kiểm khớp: "Dự đoán của app khớp mô hình đã chấm trên toàn bộ tập kiểm tra cuối"; chữ chờ lần đầu; bắt ngoại lệ, hiện câu tiếng Việt kèm gợi ý, không hiện traceback (traceback in ra cửa sổ PowerShell); màn Giới hạn và tiêu đề tab đúng 3 thành phố; HUONG_DAN thêm tháng đến 03/2026, cảnh báo vô hại trong PowerShell, cách tính khoảng 90% bằng lời thường ("khoảng dự đoán từ sai số ngoài fold").
   - Câu từ chối dịch ở `giao_tiep.py` (lý do gốc của lõi giữ nguyên trong kết quả). Bắt lỗi: câu lỗi bắt đầu bằng hằng `giao_tiep.LOI_APP`; phép kiểm app (`kiem_ben.chay_app`, `kiem_khoang.py`) coi câu này là KHÔNG ĐẠT, để bắt lỗi không che mất lỗi khi kiểm.
   - `kiem_khoang.py`: thay kiểm "phân vị phần dư" trong câu khoảng bằng kiểm câu mới (vẫn 16 mục). Thêm `poc/kiem_chu.py`: K0a 50 tin × 3 thành phố (≤ 1e-6, như cũ); tin mẫu của checklist (70,1 / 168,3 / 32,0 triệu/m²) hiện đúng số kiểu Việt Nam; quét chữ mọi màn × 3 thành phố (AppTest) không còn các chữ cấm (v8, h8s, hn_7e, U0, CV, MdPE, ln(, phân vị phần dư, OSM đứng riêng). → `results/w6/poc/kiem_chu.csv`, `log_kiem_chu.txt`.
   - Sau khi sửa: AppTest mọi màn × 3 thành phố, `kiem_khoang` 16/16, `kiem_chu`; cập nhật `poc/KIEM_THU_NGUOI_DUNG.md` theo câu chữ mới; ghi kết quả, commit.
411. **Kết quả điểm 410 (sửa câu chữ giao diện PoC)** (27/11 chiều). Sửa `poc/app.py`, `poc/giao_tiep.py` (hàm mới `so`, `tu_choi_hien`, `cau_loi`, `lan_dau_cham`; hằng `TEN_MO_HINH`, `LOI_APP`; viết lại câu trong `canh_bao`, `mo_ta_khoang`, dòng kiểm khớp), `poc/kiem_ben.py`, `poc/kiem_khoang.py` (kiểm câu mới; câu `LOI_APP` tính là KHÔNG ĐẠT), `poc/HUONG_DAN.md`, `poc/README_KY_THUAT.md`, `poc/KIEM_THU_NGUOI_DUNG.md`; thêm `poc/kiem_chu.py`. **`lib_poc.py` không đổi** (git diff rỗng).
   - Đủ 20 mục đề xuất (danh sách trước/sau: `poc/BAO_CAO_DEM.md` mục 27/11) và 8 nguyên tắc. Lệch nhỏ so với đề xuất: chú thích cụm từ vẫn nêu ký hiệu `<số>`, `<đv>` vì các ký hiệu này hiện trong bảng cụm từ; bảng phường dùng chuỗi số kiểu Việt Nam nên xếp sẵn theo sai số trung vị (bấm sắp xếp cột sẽ xếp theo chữ); trục biểu đồ bỏ số (giá trị thang log không có nghĩa với người đọc), giữ nhãn %.
   - **Kiểm:** `kiem_chu.py` 23/23 (K0a 50 tin × 3 thành phố lệch 0; tin mẫu đúng 70,1 / 168,3 / 32,0 triệu/m², tổng 7,01 / 16,83 / 3,20 tỷ, khoảng 48,2–104,8 / 106,4–264,7 / 21,1–49,0; quét chữ 17 màn × trạng thái (tin mẫu, nhiều cảnh báo, khác mô tả, từ chối, phường, tra tin, giới hạn): 0 chữ cấm, 0 số thập phân dấu chấm, 0 lỗi). `kiem_khoang.py` 16/16 (gồm AppTest mọi màn × 3 thành phố). Thử đường bắt lỗi trong bộ nhớ (làm hàm đọc tập khóa báo lỗi md5, không chạm file): 0 ngoại lệ lộ ra, khung đỏ "App gặp lỗi: dữ liệu mô hình trên máy khác bản đã kiểm…", traceback in ra cửa sổ lệnh.
   - Checklist cập nhật theo câu chữ mới; số kỳ vọng không đổi về giá trị, đổi cách viết (70.1 → 70,1).

## 28/11/2026 (tối): ba phép đo A, B, C sau khi mở tập khóa (`docs/w6/SPEC_DO_ABC.md`; ghi TRƯỚC KHI CHẠY)
Căn cứ: đặc tả `docs/w6/SPEC_DO_ABC.md`, người dùng duyệt tối 28/11. Cả ba là **phép đo / phép phân tích (PT), không phải phép quyết định**: không đổi mô hình cuối (v8, h8s, hn_7e, c3), không đổi PoC, không chấm gì trên tập khóa, không đọc `W2/eval/lockbox_ids.csv` (tập khóa chỉ bị loại qua cột `tap` của `load_p1`, như mọi script). Chỉ phần CV nhà đất Đà Nẵng (43.187 tin). Script `src/w6/abc_*.py`; kết quả `results/w6/do_abc/`; hình `figures/fig_w6_abc_*.png`; OOF qua `save_run` (tiền tố `w6abc_`), registry chỉ ghi thêm. KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị (theo phường ở `fold_phuong`), seed 42, cùng bộ trọng số với `bootstrap_p1`. Tách giữa/trong đơn vị: đúng hàm `phan_ra` của `src/w6/w6_phan_ra.py`. Không nới ngưỡng, không đổi ước đoán sau khi thấy số; phép nào quá 2 giờ máy thì dừng ở điểm lưu và báo.

412. **Phép A: giá trị của độ phân giải vị trí (phường → đơn vị).** Script `src/w6/abc_a_phan_giai.py` → `results/w6/do_abc/a_do_phan_giai.csv`, `a_phan_ra.csv`, `log_a.txt`; hình `fig_w6_abc_a_phan_giai.png`.
   - **A_P** = v4 (cột `V4`, `PARAMS_V4`, mức giá khu vực trong fold như v4) nhưng cho **mọi tin**: 52 cột OSM (trừ `dac_trung_muc_phuong`) lấy dòng phường của `data/interim/osm_features_ward_p1.parquet` (đúng cách của điểm 274); `x`, `y_utm` = tâm phường có trọng số số tin, tính lại đúng mã của `src/w2/p1_unit_xy.py`.
   - **`dac_trung_muc_phuong`: đặt = 1 cho mọi tin** (cột hằng, LightGBM không tách được; tương đương bỏ cột, giữ nguyên danh sách cột của V4). Chọn trước khi chạy.
   - Kiểm trước khi chạy: tâm phường tính lại khớp tọa độ của 6.185 tin mức phường hiện có (≤ 1e-6 m); dòng OSM phường khớp giá trị OSM của tin mức phường (đã kiểm khi dò file: lệch 0). Lệch thì dừng.
   - v4 và v2: dùng lại OOF đã lưu, md5 7 file đầu vào khớp registry (như 2a; đã thấy khớp ở cả hai kịch bản). Thêm kiểm: chạy lại v4 ở `fold_don_vi_s42` qua đường code của script phải lệch 0 so với OOF đã lưu. Chỉ chạy mới A_P ở `fold_don_vi_s42` và `fold_phuong` (bậc `w6abc_A_P`).
   - Ba phép phân tích mỗi kịch bản: **v4 − A_P**, **A_P − v2**, **v4 − v2**. Độ đo: R², MdAPE, MAE (triệu đồng/m²), PPE10, PPE20; hiệu của từng độ đo kèm KTC (cùng bộ trọng số bootstrap). Báo thêm cả ba phép trên tập con **37.002 tin định vị tới đơn vị** (`dac_trung_muc_phuong` gốc = 0), cả hai kịch bản; bootstrap lấy lại trên đúng tập con.
   - G* cho v4 − A_P ở kịch bản chính (toàn phần CV): Δ phần giữa, Δ phần trong kèm KTC. "Phần của phần giảm nằm ở phần giữa đơn vị" = Δgiữa / (Δgiữa + Δtrong), chỉ đọc khi tổng là giảm.
   - **Ước đoán ghi trước (kiến trúc sư, chép nguyên đặc tả):**
     - Kịch bản chính: v4 − A_P **+0,025 đến +0,040** (phần lớn của v4 − v2 ≈ +0,044); A_P − v2 **0 đến +0,010** (mức giá phường đã có sẵn thông tin cấp phường). Ít nhất 60% phần giảm của v4 − A_P nằm ở phần giữa đơn vị.
     - Phường chưa thấy: A_P − v2 **+0,04 đến +0,15** (không còn mức giá phường, nên thông tin cấp phường có giá trị); v4 − A_P **+0,01 đến +0,06**.
   - Giới hạn phải ghi: bước đơn vị → từng căn khác về bản chất (chạm phần trong đơn vị); phép A không đo bước đó.

413. **Phép B: vị trí vi mô trong đơn vị (hoàn tất C2 của tuần 2; đặc tả gốc `docs/w2/specs/C_trong_don_vi.md`, theo đúng đặc tả gốc trừ chỗ ghi dưới đây).** Bộ phân loại `vi_tri` **đóng băng** (`data/interim/vi_tri_vi_mo_p1.parquet`, `src/w2/g2_c_vi_tri.py`; điểm 20–29, 47–51, 82); không sửa regex trong mọi trường hợp. Script `src/w6/abc_b1_cham_nhan.py` (B1), `src/w6/abc_b2_hedonic.py` (B2), `src/w6/abc_b3_du_doan.py` (B3, B4, chỉ khi được chạy).
   - **B1 bước 1, nguồn nhãn (đã tra trước khai báo, chỉ đọc):**
     - Lịch sử git: `results/w2/audit/g2_vi_tri_nhan.csv` (lúc đó ở `W2/audit/`) được tạo trống ở `57c0324` (15/11 16:54) và `e3ae8c9`/`e6752bc` (16/11 09:39–09:40, "chưa có nhãn"); bản có 195 nhãn vào git ở `9f89126` (16/11 10:08, "commit nguyên trạng 195 nhãn đọc tay (chưa chấm)"). mtime 16/11 09:48 (giờ máy, UTC+7 = 02:48 UTC).
     - Nhật ký phiên LLM trên máy (`~/.llm/projects/…/0ffd3d68-ef25-4686-aa35-e0bf8cbc258b.jsonl`): phiên chạy 16/11 09:45:11–09:48:09 (giờ máy), mô hình LLM. Lời nhắn đầu của người dùng: "làm theo …\W2\specs\prompt_doc_mu_vi_tri.md, dùng …\W2\audit\g2_vi_tri_doc.txt. Không tải g2_vi_tri_khoa.csv". 17 lệnh công cụ: đọc prompt, đọc `g2_vi_tri_doc.txt` theo 7 đoạn, đọc 8 dòng đầu `g2_vi_tri_nhan.csv`, ghi 6 file tạm trong scratchpad của phiên, hai lệnh Python ghép 6 file tạm thành `g2_vi_tri_nhan.csv`. Không lệnh nào chạm `g2_vi_tri_khoa.csv`, mã nguồn bộ phân loại hay `vi_tri_vi_mo_p1.parquet` (đã quét đầu vào của cả 17 lệnh).
     - Kết luận: nhãn do **một phiên LLM đọc mù** theo `docs/w2/specs/prompt_doc_mu_vi_tri.md`, không phải người, không phải phiên viết regex. Hai giới hạn phải ghi: (i) cùng họ mô hình với phiên viết regex, nên độc lập về thông tin chứ không độc lập về "người đọc"; (ii) 195 tin đọc trong khoảng 3 phút. Chưa thấy dấu vết người dùng kiểm 30 tin.
   - **B1 bước 2:** rút 30 tin từ 150 tin mẫu chính (bỏ 45 tin `A_them`), seed 42, phân tầng theo **nhãn**: 10 MT, 10 KIET, 10 KHONG_RO (mỗi tầng: `default_rng(42).choice` không lặp trên các tin của tầng theo thứ tự dòng của `g2_vi_tri_nhan.csv`, lần lượt MT → KIET → KHONG_RO; xáo 30 dòng bằng cùng bộ sinh). Ghi `results/w6/do_abc/kiem_tay_30.csv`: `id`, `tieu_de`, `mo_ta` (từ `df_scope_p1`), nhãn đọc mù (`vi_tri_nhan`, `do_rong_nhan`, `do_sau_nhan`, `ghi_chu_doc_mu`), cột trống `dong_y`, `ghi_chu`. **Không ghi kết quả bộ phân loại.** Xuất ngay, báo đường dẫn.
   - **B1 bước 3:** chấm theo C2.2 bước 4, không chờ người dùng; mọi số ghi **"tạm"**.
     - Độ đúng lớp MT (50 tin bộ phân loại gán MT của mẫu chính) ≥ 90%; độ đúng lớp KIET (50 tin) ≥ 90%; độ rộng lệch ≤ 0,5 m ở ≥ 80% tin KIET có cả hai giá trị; độ sâu lệch ≤ max(5 m; 20%) ở ≥ 80% (chỉ báo nếu có từ 15 tin); trong 50 tin KHONG_RO: bao nhiêu là MT, KIET (chỉ báo). Wilson 95% cho mọi tỉ lệ. Ma trận nhầm lẫn → `b_nhan_cham.csv`.
     - Nhóm A / nhóm B của lớp MT báo riêng (điểm 49); p_A tính trên 50 tin nhóm A (5 của mẫu chính + 45 `A_them`); ước có trọng số 0,196 × p_A + 0,804 × p_B (điểm 67). **Luật điểm 67 quyết bản chính của B2:** p_A < 80% thì bản `vi_tri_r8` thành bản chính, bản `vi_tri` thành R8.
     - Khi người dùng trả file 30 tin: tỉ lệ đồng ý < 90% thì dừng B và báo; đạt thì bỏ chữ "tạm".
   - **Ghi trung thực: đã thấy một phần số trước khai báo.** Khi dò cấu trúc file (trước khi viết mục này), tôi đã in bảng chéo "tầng mẫu × nhãn" của 195 tin (tầng mẫu = lớp bộ phân loại gán lúc rút mẫu, cột `tang_mau` của `g2_vi_tri_khoa.csv`), tức đã thấy sơ bộ độ đúng của MT và KIET. Không lựa chọn nào trong mục này phụ thuộc vào bảng đó: ngưỡng (điểm 21), luật nhóm A (điểm 67), nhánh "không đạt" (đặc tả mục 2) đều đã cố định từ trước; các lựa chọn kỹ thuật của B2 dưới đây không phụ thuộc độ đúng.
   - **Nhánh theo kết quả chấm (đặc tả mục 2):** nếu MT hoặc KIET dưới 90%: **không sửa regex**; chạy B2 như phép mô tả, mọi bảng và hình gắn nhãn **"bộ phân loại chưa đạt"**, và **dừng ở đó: không chạy B3, B4**. Nếu đạt: B2, B3, B4 (nhãn "tạm").
   - **B2 (C2.3), các chỗ đặc tả gốc chưa nói rõ; chọn trước khi chạy:**
     - Mốc nhóm theo điểm 40 (bảng giá đất nhà nước), thay mốc của điểm 22/24: độ rộng < 1,7; [1,7; 3); [3; 4,5); ≥ 4,5 m; thiếu độ rộng và `co_oto` = 1; thiếu độ rộng và `co_oto` = 0. Độ sâu < 50; [50; 100); [100; 150); [150; 200); ≥ 200 m; không ghi. V1–V6 của đặc tả gốc (V6 điểm 44; R8 trong V5 điểm 68). V2 = nhóm độ rộng hẹp nhất sau gộp so với nhóm có ≥ 4,5 m; V4 = nhóm sâu nhất sau gộp so với nhóm gần nhất.
     - Mẫu con Đất (`la_dat` = 1) và Nhà (còn lại). *Đơn vị nhận dạng của mẫu con* = `unit_cv` có ≥ 2 tin MT và ≥ 2 tin KIET trong mẫu con. M1 Đất, M1 Nhà, bảng tách M2 và R1–R8: mọi tin (ba lớp) thuộc đơn vị nhận dạng của mẫu con.
     - Mô hình gộp (M1 gộp, M2, M3, M4, tính lại trọng số): đơn vị nhận dạng tính trên dữ liệu gộp (≥ 2 MT và ≥ 2 KIET, đếm cả Đất lẫn Nhà; khớp cách đếm 395 đơn vị của điểm 50); biến kiểm soát nhân với nhà/đất; biến giả tháng chung. **Cổng G2** trên dữ liệu gộp: ≥ 200 đơn vị nhận dạng và ≥ 2.000 tin KIET trong đó; báo thêm số của từng mẫu con.
     - Biến kiểm soát như đặc tả gốc; giá trị thiếu: mặt tiền/√diện tích và số phòng ngủ thay 0 và thêm biến báo thiếu; số tầng theo nhóm 1, 2, 3, 4, ≥ 5, thiếu (gốc 1).
     - Luật gộp nhóm (điểm 40): nhóm độ rộng có < 100 tin KIET (trong đơn vị nhận dạng của mẫu đang ước) gộp với nhóm liền kề phía rộng hơn, lặp lại; nếu nhóm rộng nhất < 100 thì gộp với nhóm liền kề phía hẹp hơn. Độ sâu: gộp với nhóm gần hơn; nhóm gần nhất < 100 thì gộp với nhóm xa hơn. Hai nhóm thiếu độ rộng và nhóm "không ghi độ sâu" không gộp. In số tin trước và sau gộp.
     - M3 chỉ chạy nếu ≥ 300 tin KIET có độ sâu trong đơn vị nhận dạng gộp. M4: M1 gộp với KIET × quận cho mọi quận; báo và kiểm Wald (vững theo cụm; giả thuyết các hệ số KIET của các quận đủ điều kiện bằng nhau) chỉ trên quận có ≥ 30 đơn vị nhận dạng và ≥ 300 tin KIET; dưới 2 quận đủ điều kiện thì V3 "không xét được".
     - Ước lượng: trừ trung bình theo `unit_cv` cho mọi biến (hiệu ứng cố định một chiều), `statsmodels` OLS không hằng số, sai số chuẩn vững theo cụm `nhom_don_vi` (không hiệu chỉnh bậc tự do cho hiệu ứng cố định; ghi ở giới hạn). Kiểm chéo hệ số KIET của M1 (Đất, Nhà) bằng bootstrap theo cụm 1.000 lần (seed 42); "lệch nhiều" = độ rộng hai KTC khác nhau quá 25% (chỉ báo). % chênh = (exp(β) − 1) × 100, KTC = exp của KTC β.
     - R2: thêm `co_kinh_doanh`, `co_oto`. R3: bỏ tin `gia_m2_bien` = 1. R4: đơn vị có ≥ 5 MT và ≥ 5 KIET. R5: bỏ lớp KHONG_RO. R6: mỗi tin KIET (xếp theo `scope_row`) ghép với một tin MT chưa dùng cùng `unit_cv`, cùng `loai`, diện tích lệch ≤ 20% so với tin KIET, ngày đăng cách ≤ 30 ngày, chọn tin gần nhất về `ln_area` (hòa: `scope_row` nhỏ hơn); mọi đơn vị phần CV; trung bình hiệu y(KIET) − y(MT), KTC bootstrap theo `nhom_don_vi`. R7: β / (độ đúng MT + độ đúng KIET − 1) từ B1, áp cho điểm và hai đầu KTC. R8: bản lớp còn lại theo luật điểm 67. V5 xét riêng Đất và Nhà (R1 chỉ ở Đất); đạt khi mọi phép cùng dấu với bản chính và lệch ≤ ½ |bản chính|.
     - Tính đại diện, độ phủ, tính lại trọng số theo quận và theo ba nhóm mức giá (phân vị 1/3, 2/3 của trung vị giá/m² theo `unit_cv`, trên mọi đơn vị phần CV), đúng như đặc tả gốc; ước của tầng = M1 gộp chỉ trên đơn vị nhận dạng gộp của tầng; tầng < 30 đơn vị nhận dạng hoặc < 300 tin KIET: "ngoài phạm vi kết luận". Thêm phần phương sai trong đơn vị mà khối vị trí vi mô giải thích (M1, M2, M3) và bảng cân bằng. Phép thử `--kiem` trên dữ liệu giả như đặc tả gốc (có hiệu ứng cố định lệch dưới 0,01; không có thì lệch).
     - Đầu ra: `b_hedonic.csv` (mọi hệ số), `b_hedonic_luat.csv` (G2, V1–V6), `b_hedonic_dai_dien.csv`, `log_b2.txt`; hình `fig_w6_abc_b_vi_mo.png`.
   - **B3 (C2.4, chỉ khi bộ phân loại đạt):** v6 + `vi_tri` (phân loại), `do_rong_hem_m`, `do_sau_hem_m` so theo cặp với OOF v6, kịch bản chính, `V6_PARAMS`; thêm cùng phép trên nền v8. **Ước đoán đã ghi từ 15/11 (điểm 25): +0,001 đến +0,004; trên +0,02 coi là nghi rò rỉ.** **Thêm (mới): v8 + ba cột − v8, ước đoán 0 đến +0,002, vì điểm Ridge của v8 đã đọc cùng các từ "kiệt", "hẻm", "mặt tiền".** Tách G*; **ước đoán: ≥ 60% nằm ở phần trong đơn vị.** Phép phân tích, không thành bậc mới.
   - **B4 (chỉ khi bộ phân loại đạt):** độ phủ trên phần CV (tỉ lệ tin MT/KIET; trong KIET tỉ lệ có độ rộng, có độ sâu; số đơn vị có cả MT và KIET).

414. **Phép C: văn bản khi dữ liệu giá thưa.** Script mới `src/w6/abc_c_thua_van_ban.py` (không sửa `src/w6/duong_cong_thua.py`; chép đúng cách rút mức và cắt phần học của file đó) → `results/w6/do_abc/c_thua_van_ban.csv`, `c_phan_ra.csv`, `log_c.txt`, OOF `w6abc_C_*`; hình `fig_w6_abc_c_thua.png`.
   - Mức p ∈ {100, 25, 10, 5, 2}%, seed rút 42; thêm seed rút 43, 44 ở mức 10% và 2% (thời gian ước dưới 1 giờ, xem dưới). Cắt PHẦN HỌC của từng fold (`fold_don_vi_s42`); phần kiểm tra giữ nguyên.
   - Bốn mô hình, `PARAMS_V4`: **K1** = L0 + mức giá khu vực; **K5** = V5 + mức giá khu vực; **K1T** = K1 + văn bản; **K5T** = K5 + văn bản. K1, K5 seed 42: dùng lại OOF đã lưu (`results/w6/thua/oof/`, mức 100%: `w4_2a_K1`, `v5`) nếu md5 khớp; kiểm thêm chạy lại K1 ở mức 2% seed 42 phải lệch 0. K1, K5 seed 43, 44: chạy lại (đường cong cũ không lưu OOF các seed này).
   - **"Văn bản" = cấu hình 7e không có 32 thành phần vector câu**: điểm Ridge (`w6_7e_lib.diem_mot`, alpha 3, TF-IDF 1–3-gram, min_df 20, max_df 0,5, 50.000 cụm; văn bản đã che `cache/w4/2b_van_ban_che.parquet`, NFC chữ thường) + 15 cột điều chế `w6_7e_lib.dieu_che`. Ridge học **lồng trong fold, chỉ trên phần học đã cắt của mức đó** (điểm tin học từ 5 fold trong theo `nhom_don_vi` của phần học đã cắt; điểm tin kiểm tra từ Ridge khớp trên toàn phần học đã cắt). Không đổi siêu tham số của 7e (kể cả min_df 20 ở mức 2%).
   - Phép phân tích mỗi mức: K1T − K1, K5T − K5 (ΔR² kèm KTC), **tỉ lệ bù** = (K1T − K1) / (K5 − K1) (KTC = phân vị của tỉ số trên cùng 1.000 mẫu bootstrap). Tách G* cho K5T − K5 ở mức 100% và 2%. Seed 43, 44: điểm ước lượng (như độ nhạy của đường cong cũ).
   - **Kiểm rò rỉ ở mức 2% (seed 42):** phép giả = xáo văn bản giữa các tin phần CV (một hoán vị `default_rng(42)`; tin i nhận văn bản và 15 cột điều chế của tin π(i)), chạy lại đúng đường ống cho K1T và K5T. Đạt khi |K1T_xáo − K1| ≤ 0,002 **và** |K5T_xáo − K5| ≤ 0,002. Không đạt thì báo "nghi rò rỉ", vẫn báo đủ số.
   - Thời gian: đo một fold ở mức 100% rồi ghi ước tính vào log; ước sơ bộ từ log 7e (khoảng 125 giây/fold cho 3 alpha) là dưới 1 giờ cho toàn bộ. Nếu ước > 3 giờ: chạy 100% và 2% trước, báo, rồi mới chạy các mức còn lại.
   - **Ước đoán ghi trước (kiến trúc sư, chép nguyên đặc tả):**
     - Mức 100%: K5T − K5 **+0,012 đến +0,025** (tương đương v8 − v7 = +0,018, dù nền khác).
     - Mức 2%: K5T − K5 **+0,02 đến +0,06**; K1T − K1 **+0,08 đến +0,20**; tỉ lệ bù **30% đến 80%**.
     - Lý do: lớp che chỉ che con số, nên văn bản vẫn chứa tên đường, tên khu, địa danh. Khi mức giá khu vực mất thông tin, các từ này mang lại vị trí. Nhưng Ridge học trên phần đã cắt cũng thấy ít tên đường hơn, nên bù không hết.
   - Giới hạn phải ghi: đường cong chỉ mô phỏng kiểu thưa "thiếu hẳn một số đơn vị"; văn bản ở khu vực mới thật có thể khác văn phong; không có vector câu.

415. **Thứ tự (đặc tả mục 5):** khai báo này + CHI_MUC, commit → A, báo số → B1 bước 1–3 (xuất `kiem_tay_30.csv` ngay, báo đường dẫn) → B2 (và B3, B4 nếu đạt) → C → `results/w6/do_abc/BAO_CAO_ABC.md`, `results_summary.md`, commit. Số phép phân tích thêm: A 6 (+ 6 trên tập con), B theo nhánh, C 10 + kiểm rò rỉ; tất cả là PT, không tính vào số phép quyết định.

## 28/11/2026 (đêm): kết quả ba phép đo A, B, C (điểm 412–415)
416. **Kết quả A** (commit `8da4265`; `results/w6/do_abc/a_*.csv`). Kiểm trước đạt (tâm phường, OSM phường, v4 chạy lại: lệch 0). Đơn vị chưa thấy: v4 − A_P +0,0367 [+0,0275; +0,0458] (ước +0,025–0,040: đúng); A_P − v2 +0,0081 [+0,0049; +0,0119] (ước 0–0,010: đúng); 79% phần giảm ở phần giữa đơn vị (ước ≥ 60%: đúng). Phường chưa thấy: A_P − v2 +0,319 [−0,016; +0,615] (ước +0,04–0,15: sai, cao hơn; KTC chứa 0); v4 − A_P +0,128 [+0,058; +0,266] (ước +0,01–0,06: sai, cao hơn). Hình được vẽ lại từ CSV một lần (nhãn số đè tiêu đề), không chạy lại mô hình.
417. **Kết quả B (SỐ TẠM; bộ phân loại chưa đạt)** (commit `6f5a9b3`). Nguồn nhãn: phiên LLM đọc mù 16/11 09:45–09:48. Chấm: MT 43/50 = 86%, KIET 36/50 = 72% → không đạt 90%; độ rộng 16/16; p_A 25/50 = 50% → bản chính `vi_tri_r8` (luật điểm 67). Theo đặc tả: không sửa regex, B2 chạy như phép mô tả, không chạy B3, B4. B2: KIET Đất −36,9% [−40,1; −33,6], Nhà −37,3% [−39,5; −35,0]; G2, V1, V2, V3, V5, V6 đạt, V4 không đạt. Ước đoán B3 không kiểm được. Chờ người dùng trả `kiem_tay_30.csv` (đồng ý < 90% thì dừng B).
   - Hai sửa trong lúc chạy (không đổi số): B2 lần chạy đầu lỗi `KeyError: 'muc_gia'` ở phần tính lại trọng số (cột chưa gắn vào mẫu gộp), sửa và chạy lại toàn bộ; hình B vẽ lại từ CSV (xếp nhóm độ rộng, chú giải đè điểm).
418. **Kết quả C** (`results/w6/do_abc/c_*.csv`). Ước thời gian 21 phút (< 3 giờ) nên chạy đủ mức một lượt; thực tế 14,7 phút. K5T − K5 mức 100% +0,024 [+0,018; +0,032] (ước +0,012–0,025: đúng). Mức 2%: K5T − K5 +0,019 [+0,011; +0,029] (ước +0,02–0,06: sai), K1T − K1 +0,043 [+0,031; +0,056] (ước +0,08–0,20: sai), tỉ lệ bù 21% [16; 28] (ước 30–80%: sai). **Kiểm rò rỉ không đạt ở K5T** (+0,0033 [−0,0014; +0,0081] > 0,002) → ghi "nghi rò rỉ", không nới ngưỡng; K1T đạt (−0,0003). Trục hình sửa định dạng số và chạy lại phần tổng hợp từ điểm lưu (số không đổi).
419. Báo cáo: `results/w6/do_abc/BAO_CAO_ABC.md`. Không đổi mô hình cuối, PoC hay danh sách chấm; không chấm gì trên tập khóa.

## 28/11/2026 (khuya): người dùng kiểm 30 nhãn của phép B; chốt cách đọc phép C
420. **Kết quả kiểm tay 30 tin (`results/w6/do_abc/kiem_tay_30.csv`, người dùng điền bằng công cụ `src/tools/kiem_tay_30.html`):** đồng ý 29/30 (97%), đạt ngưỡng 90% của đặc tả mục 2 (B1 bước 4). Theo nhãn: MT 10/10, KIET 10/10, KHONG_RO 9/10. Tin không đồng ý: r137746, người đọc mù gán KHONG_RO ("góc ngã tư; không nói rõ đường hay kiệt"), người dùng ghi nhãn đúng là MT ("thông tứ hướng ô tô tải lớn → đường rộng"). Bộ phân loại cũng gán tin này KHONG_RO, nên độ đúng lớp MT (43/50) và lớp KIET (36/50) không đổi; chỉ số mô tả "tin bị xếp KHONG_RO mà thật ra là MT" sẽ là 25/50 thay vì 24/50 nếu dùng nhãn của người dùng. Số chính thức giữ theo nhãn đọc mù (luật đặt trước không thay nhãn).
   - **Hệ quả (quyết định của người dùng):** bỏ chữ "tạm" ở mọi số phụ thuộc nhãn của phép B. **Giữ** nhãn "bộ phân loại chưa đạt, số mô tả" (MT 86%, KIET 72% < 90%). B3, B4 **không chạy**, đúng luật đặt trước.
   - Cập nhật cơ học (không chạy lại mô hình, không đổi số): `BAO_CAO_ABC.md`; cột nhãn trong `b_hedonic.csv`, `b_hedonic_luat.csv` ("bộ phân loại chưa đạt; số mô tả"), `b_nhan_cham.csv` (cột `trang_thai`); hình `fig_w6_abc_b_vi_mo.png` vẽ lại từ CSV; `results_summary.md`, `results/CHI_MUC_PHEP_THU.md`. Script B1 chạy lại (chỉ chấm, số trùng) sau khi thêm chốt **không ghi đè `kiem_tay_30.csv` khi file đã có câu trả lời**; file không đổi (so byte với bản sao).
421. **Phép C, kiểm rò rỉ không đạt ở K5T (điểm 418): không chạy thêm phép xáo (quyết định của người dùng).** K5T − K5 ở mức 2% (+0,019) **không dùng làm kết luận**; chỉ ghi để đầy đủ và để đối chiếu với ước đoán. Kết luận về mức thưa dựa trên K1T − K1 (phép xáo đạt, −0,0003) và tỉ lệ bù. Phép xáo chỉ chạy ở mức 2%, nên quyết định này không áp cho K5T − K5 ở các mức khác (mức 100%: +0,024).
422. Commit kèm hai tài liệu của người dùng `docs/w6/GIAO_THUC_OSM_ANH.md`, `docs/w6/GiaoThuc_OSM_Anh_LeVietHoang.docx` (theo yêu cầu, nội dung không sửa). Không commit `reports/` hay file tạm.

## 01/12/2026: PoC, so với mức nền khu vực (kiểu "khoảng giá phổ biến"; chỉ sửa web demo, không đổi mô hình; ghi TRƯỚC KHI CHẠY)
423. **Yêu cầu người dùng:** trên màn "Định giá một tin", thêm khối so sánh với khu vực (như ảnh trang rao vặt: khoảng giá phổ biến, vị trí của tin trên thanh, lịch sử giá) và giải thích bằng SHAP vì sao giá của tin cao/thấp hơn mức của khu vực. Không học lại, không đổi `lib_poc.py` (đường dự đoán) hay mô hình nào. Người dùng nói "ok làm đi" mà chưa chốt ba tùy chọn, nên dùng mặc định đã đề xuất trong hội thoại:
   - **Khu vực:** phường × loại hình. Ô có ít hơn 30 tin thì lùi về phường × nhóm (Đất / nhà ở = Nhà, Biệt thự/Nhà liền kề, Shophouse), rồi về quận × nhóm. Ngưỡng 30 dùng chung cho cả hai nguồn bên dưới; mỗi lần định giá chỉ dùng **một** cấp (cấp đầu tiên đạt cả hai nguồn), và màn hình ghi rõ cấp đó.
   - **Khoảng giá phổ biến:** p10, trung vị, p90 của giá rao thật (triệu/m²), lấy từ **phần CV** (dữ liệu mô hình đã học; nhiều tin nhất). Không đọc giá tập khóa cho khoảng này.
   - **Mức điển hình của mô hình cho khu vực và đóng góp trung bình theo nhóm:** trung bình ln(giá đoán) f̄ và trung bình SHAP theo nhóm φ̄ⱼ trên các tin **tập khóa** của khu vực, tức dự đoán thật của chính mô hình demo cho tin nó chưa học (Đà Nẵng: `poc/data/tap_khoa_tra.parquet`; TP. HCM, Hà Nội: ma trận đặc trưng và dự đoán đã lưu ở `cache/w6/tap_khoa/`, md5 kiểm với `manifest_*.csv`, assert tổng SHAP = dự đoán đã lưu ≤ 1e-6). Lý do: phần CV không có ma trận đặc trưng lúc học (điểm Ridge, mức giá khu vực của tin học tính ngoài fold trong); tính lại bằng đường một tin sẽ cho dự đoán "đã học thuộc". Tập khóa đã mở và đã dùng trong demo (điểm 395); ở đây chỉ lấy trung bình mô tả, không chỉnh gì theo nó. Không đọc file id tập khóa.
   - **Phép tách (đúng tuyệt đối, không xấp xỉ):** giá đoán − f̄ = Σⱼ [φⱼ(tin) − φ̄ⱼ] (hằng số SHAP như nhau ở mọi tin nên triệt tiêu). Hiện 5 nhóm có |hiệu| lớn nhất + "các yếu tố khác" (phần còn lại), để tổng các thanh bằng mức chênh.
   - **Giá rao (ô nhập mới, không bắt buộc, tỷ đồng):** chỉ dùng ở giao diện, không vào lõi. Nếu có: ln(giá rao) − giá đoán là phần mô hình không giải thích được từ thông tin đã nhập; hiện cạnh phép tách.
   - **Lịch sử giá:** trung vị giá rao theo tháng (phần CV) ở cấp khu vực đã chọn; chỉ vẽ tháng có ≥ 20 tin; nếu dưới 6 tháng đạt thì lùi cấp (chỉ cho hình này) và ghi cấp.
   - **Mã:** `poc/xuat_muc_nen.py` (mới) → `poc/data*/muc_nen_khu_vuc.parquet`, `muc_nen_thang.parquet` (ngoài git), log `results/w6/poc/log_xuat_muc_nen.txt`; `poc/giao_tiep.py` (hàm đọc bảng và tính so sánh); `poc/app.py` (khối hiển thị, ô giá rao đặt SAU các ô cũ để chỉ số ô của phép kiểm không đổi). Dữ liệu giả (`data_gia`) không có bảng này → khối hiện "chưa có".
   - **Kiểm:** (1) tách đúng: trên 200 tin tập khóa mỗi thành phố, Σ hiệu = giá đoán − f̄ (≤ 1e-9); (2) `git diff poc/lib_poc.py` rỗng; (3) `kiem_chu.py` (K0a 50 × 3, số tin mẫu, quét chữ cấm) và AppTest của `kiem_ben.chay_app` phải đạt như trước; thêm quét chữ cho màn có nhập giá rao.
   - **Giới hạn ghi trên màn hình/HUONG_DAN:** khoảng giá là giá rao, không phải giá giao dịch; mức điển hình của mô hình lấy từ ít tin hơn (tập khóa); SHAP nói mô hình dựa vào gì, không phải nhân quả; đặc trưng tương quan chia nhau đóng góp.
424. **Kết quả điểm 423** (01/12/2026 chiều). `lib_poc.py` không đổi (git diff rỗng); không học lại gì.
   - **Xuất** (`poc/xuat_muc_nen.py`, log `results/w6/poc/log_xuat_muc_nen.txt`): tổng SHAP tập khóa khớp dự đoán đã lưu (lớn nhất 4,9e-14 / 7,3e-14; Đà Nẵng dùng `tap_khoa_tra.parquet`, md5 khớp manifest); |f̄ − hằng số − Σ φ̄| ≤ 5,0e-14. Phần CV / tập khóa: Đà Nẵng 43.187 / 8.324; TP. HCM (826 giây) và Hà Nội 227.281 / 41.458 (632 giây). Cấp dùng khi định giá, tính theo tin phần CV: Đà Nẵng phường × loại 90,4%, phường × nhóm 4,6%, quận × nhóm 5,0%; TP. HCM 91,7% / 2,9% / 5,3%, không đủ 0,1%; Hà Nội 83,4% / 6,1% / 10,0%, không đủ 0,6%.
   - **Kiểm tách** (`poc/kiem_muc_nen.py`, 200 tin tập khóa mỗi thành phố, seed 42): |Σ đóng góp trên màn − (giá đoán − mức điển hình)| ≤ 5,6e-17; 3/3 đạt (`results/w6/poc/kiem_muc_nen.csv`).
   - **Kiểm giao diện** (`poc/kiem_chu.py`, thêm mục cho khối mới): lần 1 30/32; hai mục hỏng đều là tin mẫu Hà Nội. Lựa chọn mặc định là huyện Ba Vì: không cấp nào đủ 30 tin (quận × nhóm: 10 tin phần CV, 3 tin tập khóa), nên khối hiện "chưa đủ tin". Đây là hành vi đúng, phép kiểm đặt kỳ vọng sai. **Sửa phép kiểm sau khi thấy số:** chấp nhận "khoảng giá hoặc câu chưa đủ tin"; khi chưa đủ thì thêm một lần ở khu vực đủ tin (Hà Nội: quận Cầu Giấy) và đòi có khoảng giá và câu so giá rao. Không đổi app. Lần 2: **34/34 đạt**: K0a 50 × 3 lệch 0; số tin mẫu không đổi khi nhập giá rao; quét chữ cấm 0 ở mọi màn, kể cả màn có giá rao.
   - Tài liệu: `poc/HUONG_DAN.md` (mục "Khối So với khu vực được tính thế nào"), `poc/README_KY_THUAT.md` (bước 7b, lệnh tái lập). Tiêu đề khối SHAP cũ đổi thành "Lý do chính (so với mặt bằng cả thành phố)".
   - **Kiểm bằng mắt (thêm 01/12, người dùng cho phép cài thư viện):** dùng Playwright (đã có sẵn bản 1.58.0) điều khiển Edge, chụp màn Định giá của app đang chạy. Có 4 ca: Đà Nẵng Hòa An, TP. HCM Bến Nghé, Hà Nội Cầu Giấy (đều có giá rao), Hà Nội Ba Vì (chưa đủ tin). Ảnh lưu ở `results/w6/poc/chup_man_hinh/`. Thấy và sửa ba lỗi hiển thị chỉ thuộc giao diện, số không đổi:
     - (1) thanh khoảng giá: nhãn đầu 90% đè nhãn giá rao. Sửa: nhãn giá đoán và giá rao để trên thanh, so le hai tầng; nhãn 10%, trung vị, 90% để dưới thanh; số trục kiểu Việt Nam, 8 vạch.
     - (2) lịch sử giá: trục thời gian lặp nhãn tháng. Sửa: trục thứ tự, mỗi tháng một nhãn; chú thích thêm câu "tháng ít tin thì trung vị dao động mạnh".
     - (3) biểu đồ đóng góp, cả khối mới lẫn khối "Lý do chính" cũ: nhãn % của thanh âm dài đè tên nhóm. Sửa: chừa 45% biên ở hai đầu trục.
   - Sau khi sửa, `kiem_chu.py` được chạy lại (kết quả ở dòng dưới).
   - Chạy lại `kiem_chu.py` sau khi sửa ba lỗi hiển thị: **34/34 đạt** (K0a 50 × 3 lệch 0; số tin mẫu không đổi; quét chữ cấm 0). Ảnh Đà Nẵng chụp lại với bố cục cuối. Máy chủ chạy thử (cổng 8599) đã tắt.
425. **Câu chữ PoC: "giá đoán" → "giá rao ước tính" (01/12, góp ý của người dùng).** Mô hình chỉ học giá rao (không có giá giao dịch), nên đặt "giá rao bạn nhập" cạnh "giá đoán" như thể giá đoán là giá thật thì gây hiểu nhầm. Chỉ đổi chữ ở `poc/app.py`, `poc/giao_tiep.py`; số và mô hình không đổi.
   - Nhãn: "Giá rao ước tính/m²", "Tổng giá rao ước tính"; ô "Giá rao của tin (tỷ đồng)".
   - Câu dưới các số chính: đây là mức giá rao thường gặp của tin có đặc điểm như vậy, không phải giá giao dịch hay giá trị thật. Câu khoảng 90%: "giá rao của khoảng 9/10 tin tương tự" (trước: "giá thật").
   - Khối so với khu vực: "khoảng giá rao phổ biến"; "mức giá rao ước tính điển hình". Câu so giá rao viết lại: "cao/thấp hơn mức người bán khác thường rao cho căn tương tự; không có nghĩa là đắt/rẻ so với giá trị thật". Các màn khác và câu cảnh báo đổi theo cho thống nhất.
   - Phép kiểm đổi nhãn theo: `kiem_chu.py`, `kiem_ben.py`, `kiem_khoang.py`. Tài liệu: `HUONG_DAN.md`, `KIEM_THU_NGUOI_DUNG.md`. Bản ghi cũ ở `BAO_CAO_DEM.md` giữ nguyên.
   - Kiểm lại sau khi đổi chữ: `kiem_khoang.py` 16/16. `kiem_chu.py` lần 1 33/38: phép kiểm còn tìm chuỗi cũ "Khoảng giá phổ biến", lỗi của phép kiểm, không phải của app. Sửa chuỗi, chạy lại: **34/34**. Chụp hai kịch bản bằng Edge, `results/w6/poc/chup_man_hinh/kich_ban_*.png`; số khớp khi gọi hàm trực tiếp. Ở Phúc Lợi, đường Hoa Sữa hiện nhãn "Hoa Sữa (chưa có tin học)"; gõ "Hoa Sữa" sẽ chọn nhầm "Hoa Sữa 2".
   - Ghi thêm lúc commit (02/12): thư mục `results/w6/poc/chup_man_hinh/` chỉ còn hai ảnh kịch bản `kich_ban_*.png`; bốn ảnh kiểm của điểm 424 không còn trong thư mục.
## 04/12/2026: tuần 5, chung cư Hà Nội + TP. HCM: định hướng, Bước 0a (ghi TRƯỚC KHI CHẠY)
426. **Định hướng tuần 5 và Bước 0a** (người dùng duyệt 04/12; chi tiết `docs/w5/NGHIEN_CUU_W5.md` bản 2, md5 lúc khai báo `32688f183d3b3684492f866d6756da70`; bản 1 ở `archive/old/NGHIEN_CUU_W5_ban1_0412.md`).
   - **Trục:** phân tích nghiệp vụ có kiểm định (hiệu ứng % giá kèm KTC 95%, hiệu ứng cố định theo dự án; ΔR² là chỉ số phụ). Chung cư trước, nhà đất sau. Sân chính: chung cư Hà Nội + TP. HCM, gộp V; V phân tích riêng ở cuối (luật tách ở bản 2 mục 5, nhóm D); chung cư Đà Nẵng để lặp lại.
   - **Ưu tiên vị trí:** đợt 1 = giả thuyết vị trí (L0, B1, B2, B8–B10, A1, A3, A4, A5); đợt 2 = phần còn lại. Holm riêng từng đợt.
   - **Chia:** theo dự án, seed 2026, phân tầng theo thành phố và V / không V: khám phá 45%, kiểm chứng 40%, giữ lại 15% (không đụng trong tuần 5). Đóng băng + md5 + commit trước mọi phép đo hiệu ứng (Bước 0b).
   - **Ngân hàng giả thuyết:** bản 2 mục 5 (31 mục: 20 quyết định, 7 phụ, 4 mô tả). **Chưa khóa**: người dùng còn được sửa; sẽ khóa bằng md5 ở một điểm sau, trước Bước 1 (trước mọi phép đo hiệu ứng trên nửa khám phá).
   - **Bước 0a** (phép đo chuẩn bị dữ liệu, không phải phép thử; prompt `docs/giao_viec/20261204_w5_b0a.md`): phễu `pheu()` + luật C của luồng `vin` cho chung cư hai tỉnh; giữ bản trước khử trùng lặp; bảng tên dự án thô (không có giá).
     - Ước đoán: Hà Nội đúng 102.509 tin, "vinhome" 11.024 (đã đo 25/11, `decision_log.md` dòng 1322); TP. HCM khoảng 70.300 (dòng 1323). Tự tin cao (cùng mã, cùng dữ liệu).
     - Luật đọc: lệch > 0,5% ở TP. HCM hoặc khác số Hà Nội → dừng, tìm nguyên nhân trước khi đi tiếp.
     - Không in giá theo nhóm đặc điểm nào ở Bước 0 (giữ mù cho nửa khám phá).
427. **Kết quả Bước 0a (điều phối kiểm độc lập, 04/12 chiều) và khai báo Bước 0b.**
   - **0a đạt** (`docs/giao_viec/20261204_w5_b0a_ket_qua.md`, `results/w5/log_c0a.txt`). Điều phối tính lại từ file: md5 5 file khớp; Hà Nội 102.509, TP. HCM 70.300 (đúng ước đoán điểm 426); cờ V 11.519 / 6.055; (tỉnh, `nhom_C`) duy nhất; bản trước khử trùng lặp 384.174 tin gom đúng 172.809 nhóm; phễu cộng trừ đúng; bảng tên không có cột giá. Có tên dự án: 88,7% / 94,9%.
   - **P4 (chung cư mini) hạ xuống "phụ":** trong tập chung cư sau luật C chỉ có 64 tin Hà Nội, 3 tin TP. HCM có "chung cư mini"/"ccmn" ở tiêu đề; phần lớn nằm ở loại "Nhà" (19.356 tin Hà Nội, nhiều khả năng gồm cả bán nguyên tòa). Ghi trước khi nhìn giá. Để lại cho phần nhà đất. Số giả thuyết quyết định: 19 (đợt 1: 9; đợt 2: 10).
   - **Bảng khu dự án** (`data/labels/w5/khu_du_an.csv`, md5 `6153468bcc5928c160a20a1cb72e868a`; script `src/w5/c0a_ung_vien_gop.py`, `src/w5/c0a_gom_khu.py`): `du_an` = tên chuẩn hóa (đơn vị hiệu ứng cố định), sửa 2 tên trùng (Constrexim/Contrexim Copac Square; New Saigon/New Hoàng Anh Gia Lai 3). `khu` = gộp theo 333 cặp ứng viên (chứa trọn tên hoặc giống ≥ 0,88, cùng tỉnh và quận), bỏ 1 cặp sai (Zeit River / The River Thủ Thiêm), cộng liên kết đại đô thị V (29). Kết quả 1.389 khu (Hà Nội 716, TP. HCM 673), 98 khu nhiều tên; khu lớn nhất ≈ 5% số tin của tỉnh. Không dùng giá.
   - **Bước 0b** (phép đo chuẩn bị, không phải phép thử; prompt `docs/giao_viec/20261204_w5_b0b.md`): gán dự án/khu; tọa độ dự án từ OSM (khớp tên, kiểm trong quận ≤ 1 km; dự phòng trung vị dự án cùng phường → tâm phường → tâm quận); chia 45/40/15 theo `nhom_chia` (khu; tin không dự án theo đơn vị), seed 2026, phân tầng tỉnh × V × cỡ, mục tiêu theo số tin, lệch ≤ ±3 điểm %; rút 150 tin gán tay từ phần khám phá (50 ngẫu nhiên + 100 làm giàu theo họ từ khóa; 50 cho người dùng). Commit danh sách file cố định trước mọi phép đo hiệu ứng.
     - Ước đoán: tỉ lệ dự án khớp tên OSM thấp–vừa (Đà Nẵng: tên dự án có trong OSM phủ 29,7% số tin, `results_summary.md` AC9), dự kiến 20–45% số tin ở Hà Nội / TP. HCM; tự tin thấp. Luật đọc: dưới 20% thì các giả thuyết bán kính ngắn (B2, B8–B10) có thể "không đủ dữ liệu"; báo người dùng trước Bước 1.
428. **Sửa luật chia của Bước 0b** (04/12 chiều; trước mọi phép đo hiệu ứng; không ai đã xem giá theo phần). Lần chạy đầu không đạt ±3 điểm % ở nhóm V: TP. HCM × V không thể đạt vì một khu chiếm 3.853/6.044 tin (tab code duyệt hết các cách gán, lệch nhỏ nhất 18,7 điểm %); Hà Nội × V có cách đạt nhưng cách gán tham lam không tìm ra. Quyết định: bỏ ngưỡng riêng của TP. HCM × V (chỉ báo); giữ ±3 điểm % ở từng tỉnh, không V từng tỉnh, Hà Nội × V, V gộp hai tỉnh; nhóm V chọn ngẫu nhiên đều (seed 2026) trong các cách gán khu đạt ngưỡng (duyệt hết hoặc rút tối đa 2 triệu cách). Mẫu 150 tin rút lại từ phần khám phá mới. Prompt `docs/giao_viec/20261204_w5_b0b_sua.md`.
   - Ghi nhận phần (B): tọa độ khớp OSM phủ 74,3% số tin Hà Nội và 70,0% TP. HCM, cao hơn khoảng ước đoán 20–45% (điểm 427: ước đoán lệch thấp). Chưa soát bằng mắt; điều phối soát `results/w5/c0b_soat_toa_do_top150.csv` trước khi dùng cho B2, B8–B10.
   - **Soát tọa độ top 150 (điều phối, 04/12 chiều, chỉ xem tên và tọa độ, không xem giá):** không thấy ca gán sai chỗ rõ ràng; khoảng 25 ca chỉ có tọa độ mức khu đô thị (phân khu đại đô thị, tòa của Linh Đàm, Nam Trung Yên) hoặc tọa độ dự án cùng phường. **Luật bổ sung:** giả thuyết bán kính ngắn (B2, B8–B10) chỉ dùng dự án khớp OSM với tòa nhà, điểm hoặc vùng ≤ 0,5 km²; còn lại chỉ dùng cho B1, L0 (`docs/w5/NGHIEN_CUU_W5.md` mục 2b).
   - **Sửa lần 2 luật chia (04/12 chiều):** luật ở điểm 428 cũng không khả thi (tab code duyệt hết: không cách gán khu V nào giữ ±3 điểm % ở cả Hà Nội × V và V gộp hai tỉnh; lệch nhỏ nhất 3,91). Lỗi của điều phối: không kiểm tính khả thi trước khi giao. Quyết định: bỏ ngưỡng cho V gộp hai tỉnh (chỉ báo); giữ ±3 ở từng tỉnh, không V từng tỉnh, Hà Nội × V. Không tách khu V lớn (sẽ đưa phân khu cùng đại đô thị vào hai phần). Hệ quả ghi trước: phép kiểm chứng riêng cho V ở TP. HCM (D1, D2) yếu; các giả thuyết so trong dự án không bị ảnh hưởng.
429. **Bước 0b đạt; khóa ngân hàng giả thuyết; khai báo Bước 1a** (04/12 tối).
   - **0b đạt** (commit `e0314ef`; điều phối kiểm độc lập): 172.809 tin, id duy nhất; không nhóm/khu nào ở hai phần; parquet khớp `results/w5/c0b_chia.csv` (md5 `e1caed169544b94f022d698685a23791`). Tỉ lệ khám phá/kiểm chứng/giữ lại: Hà Nội 44,9/39,9/15,3; TP. HCM 47,5/38,6/13,9; không V hai tỉnh ≈ 44,7/40,1/15,2; Hà Nội × V (theo tin) 46,3/37,3/16,4; TP. HCM × V 77,0/23,0/0 (chỉ báo). Luật chọn cuối: lọc thêm điều kiện từng tỉnh ±3 (giả định phần không V đúng 45/40/15), 5.458/2.000.000 cách đạt, chọn đều seed 2026 (người dùng duyệt). Mẫu 150 tin đều thuộc phần khám phá; file có văn bản nằm ngoài git.
   - **Khóa ngân hàng giả thuyết:** `docs/w5/NGHIEN_CUU_W5.md` bản trong commit `e0314ef`, md5 `9574f997578b2624dc777197e034de31` (mục 5: 31 mục, 19 quyết định; P4 phụ). Mọi giả thuyết thêm sau mốc này ghi "sinh ra sau khóa".
   - **Bước 1a** (prompt `docs/giao_viec/20261204_w5_b1a.md`): đặc trưng vị trí dự án (OSM), regex đặc điểm cho mọi tin, thử kết nối LLM (≤ 10 lượt), và **khám phá đợt 1 phần không cần LLM** (L0, A3, B1, B2, B8, B9, B10) **chỉ trên phần khám phá**. Mô hình, biến kiểm soát, luật dùng tọa độ ghi trong prompt. Kết quả khám phá chỉ dùng để chốt cách đo, không là kết luận.
430. **Kết quả Bước 1a (khám phá đợt 1, phần không cần LLM; điều phối kiểm độc lập 04/12 tối) và các sửa cách đo trong khám phá.**
   - Kiểm: md5 các file khớp `docs/giao_viec/20261204_w5_b1a_ket_qua.md`; có `assert` chỉ dùng `kham_pha` (72.101 tin có dự án; kiểm chứng 0, giữ lại 0); số A3/B1/B10 trong CSV khớp báo cáo; log không chứa khóa.
   - **Kết quả khám phá (chưa là kết luận):** L0 giữa dự án Hà Nội 51,7%, TP. HCM 78,0% (ước 55–75%: lệch cả hai phía). A3 Tây+Tây Nam so với Đông Nam+Nam **+1,6% [+0,7; +2,6]** — ngược chiều dự kiến; mọi hướng khác đều đắt hơn Đông Nam. B1 −6,1%/km [−7,9; −5,1] (dốc hơn ước 2–4%). B2 +4,1% [−5,0; +13,1]. B8 +3,4% [−3,0; +9,0]. B10 −7,5% [−12,3; −3,2]. B9 không đo được (trường học trong 1 km quanh 456/458 dự án Hà Nội).
   - **Quyết định (sửa cách đo trong khám phá, ghi rõ):**
     - **B9 đổi định nghĩa thành "trung tâm thương mại trong 1 km" (mall_1km)**; bỏ trường học vì gần như hằng số. Lý do: đo không được, không phải vì thấy số. (Khám phá mall_1km: +4,9% [−2,1; +11,5].)
     - **A3 giữ nguyên giả thuyết và chiều dự kiến** (Tây/Tây Nam rẻ hơn). Không đổi chiều sau khi nhìn số khám phá. Thêm phép kiểm cơ chế ở đợt 1: A3 có kiểm soát loại view (A4) khi có đặc điểm đọc từ mô tả.
     - **B10 giữ nguyên định nghĩa** (dù nghĩa trang làng nhỏ phổ biến trong OSM Hà Nội): không sửa định nghĩa sau khi thấy kết quả thuận chiều, để tránh chọn cách đo theo số.
     - Biến bệnh viện (−10,1%), đường sắt, cao tốc giữ là mô tả.
   - **Bước 1b** (prompt `docs/giao_viec/20261204_w5_b1b.md`): sửa regex theo 15 quy ước; đo độ đúng regex trên 150 nhãn điều phối; thử LLM (DeepSeek + mô hình miễn phí OpenRouter) trên cùng 150 tin, so hai cách gửi (câu chứa từ khóa / cả mô tả) và cỡ lô; chọn nguồn cho từng cột (precision ≥ 0,9); nếu đạt thì chạy LLM nền cho phần khám phá + kiểm chứng (không đọc phần giữ lại), trong trần lượt và chi phí. Không tính giá.
     - Ước đoán (tự tin thấp): regex đạt ≥ 0,9 ở can_goc, loai_hinh, uu_dai; dưới 0,9 ở tang_so (~0,8), view (~0,7), nguoi_dang (~0,7). LLM đạt ≥ 0,9 ở tang_so, view; nguoi_dang ~0,8.

431. **Nhãn người dùng dừng ở 14/50 tin; nhãn điều phối 150 tin là nhãn chuẩn (04/12 tối).**
   - Người dùng gán 16 tin trên trang HTML: 14 tin đủ 5 ô ★, 2 tin bỏ qua (tin nhiều căn). Điều phối lấy nhãn từ bộ nhớ trình duyệt (chưa tải CSV), lưu `data/labels/w5/nhan_nguoi_dung.csv` (md5 `5e7ae7a3…`, cột `trang_thai` = du_sao / bo_qua).
   - So với nhãn điều phối trên 14 tin: 5 cột ★ khớp 14/14 (giá trị khác "không rõ": tầng 1, view 2, căn góc 3, người đăng 6 — đều khớp). Các cột khác lệch 17/182 ô; đọc lại văn bản theo bảng quy ước: cả 17 ô nhãn điều phối đúng theo quy ước (6 ô `tinh_trang` người dùng để mặc định; sổ hồng theo quy ước 3; ưu đãi theo quy ước 5; NOXH; nội thất). Một ô (ưu đãi "có ô xe hầm") có thể tranh luận.
   - **Quyết định:** dùng nhãn điều phối 150 tin làm nhãn chuẩn cho đo độ đúng regex/LLM (như Bước 1b đã làm). 14 tin người dùng chỉ là kiểm chéo nhỏ, **không** báo hệ số đồng thuận giữa hai người (n quá nhỏ; phần phân xử do chính điều phối làm nên không độc lập). Báo cáo ghi: "nhãn chuẩn do một người gán theo bảng quy ước, kiểm chéo 14 tin với người thứ hai: 5 cột chính khớp hoàn toàn".
   - **Quy ước bổ sung 16:** tin có một căn chính (tiêu đề, giá chính) kèm "giỏ hàng" căn khác → gán cột của căn theo căn chính, bỏ qua giỏ hàng; chỉ tin danh sách không có căn chính mới là NHIEU_CAN. (Ca v2312083: người dùng bỏ qua, điều phối gán theo căn chính.)
   - Bài học công cụ: trang gán điền sẵn giá trị mặc định nên không phân biệt được "đã xem, giữ mặc định" với "chưa xem"; lần sau để trống mặc định.

432. **Duyệt Bước 1b; quyết các chỗ làm khác giao việc; mở Bước 1c (04/12 tối).**
   - Điều phối kiểm nhanh: bảng chọn nguồn `results/w5/c1b_chon_nguon.csv` khớp file kết quả; quét khóa trong cache/results/docs/src w5: không thấy. Tiến trình nền: 14.850 tin khám phá đã đọc lúc 20:42; ernie đang bị 429 từng đợt.
   - **Chấp nhận 3 chỗ làm khác:** (1) chỉ gửi LLM tin có từ khóa 3 cột đợt 1 — đúng, vì đợt 2 dùng regex (xem dưới). (2) Nhóm ngẫu nhiên quá ít tin được gán → **chọn nguồn theo precision trên cả 150 tin** (ngưỡng 0,9), nhóm ngẫu nhiên báo kèm. (3) `tang_nhom` chỉ lấy từ DeepSeek; tin do ernie đọc → `tang_nhom` coi là thiếu. `tang_so` nhận cả hai.
   - **View (A4):** không nguồn nào đạt 0,9 ở 5 loại. Luật quyết trước khi đo hiệu ứng: tính precision trên 150 tin của cờ nhị phân `view_dep` = mặt nước hoặc công viên (đúng nội dung A4), cho regex và LLM. Regex đạt ≥ 0,9 → A4 giữ "quyết định" ở đợt 1 (phủ đủ mọi tin). Chỉ LLM đạt → A4 xuống "phụ" ở đợt 1 (LLM chỉ đọc tin có từ khóa tầng/góc nên độ phủ lệch). Không nguồn nào đạt → A4 "phụ", báo kèm cảnh báo.
   - **Đợt 2 không chạy thêm LLM:** A8 (nội thất), A9 (sổ hồng), A10 (người đăng) dùng regex nếu precision 150 tin ≥ 0,9; P1/P3/P5 gán theo dự án (tên dự án, bảng khu) thay cho `loai_hinh` cấp tin (regex 0,75). Chốt khi khám phá đợt 2.
   - **Đổi thứ tự chạy nền:** khám phá đã có ~15.000 tin đọc bằng LLM, đủ cho khám phá; cho phần kiểm chứng chạy trước, phần khám phá còn lại sau, để kiểm chứng đợt 1 chạy được sớm (mục tiêu T7 05/12).
   - **Bước 1c** (`docs/giao_viec/20261204_w5_b1c.md`): khám phá A1, A4, A5, A3 có kiểm soát view và đo chung, trên phần khám phá đã đọc; viết sẵn script kiểm chứng đợt 1 (chạy thử trên khám phá, chưa chạy kiểm chứng).
     - Ước đoán (tự tin thấp, giữ mục 5): A1 +0,3 đến +1%/tầng; A5 +2 đến +5%; A4 +3 đến +8%; A3 sau khi kiểm soát view vẫn ngược chiều hoặc về gần 0 (tự tin thấp; 1a thấy +1,6%).

433. **Cho dùng tín dụng trả phí OpenRouter để đọc mô tả bằng LLM (người dùng đồng ý 04/12 tối); đổi lại thứ tự chạy.**
   - Mô hình `deepseek/deepseek-v4.1-flash-1017` qua OpenRouter, **ghim một nhà cung cấp, tắt chuyển nhà cung cấp dự phòng** (để cả bộ dữ liệu do cùng một mô hình đọc). Trần **1 USD** theo `usage.cost`; chạm trần thì dừng và dùng phần đã có. Prompt, văn bản `cau`, 25 tin/lượt giữ như 1b.
   - **Điều kiện trước khi chạy:** thử trên 150 tin nhãn; precision 150 tin ≥ 0,9 ở `tang_so`, `tang_nhom`, `can_goc`, `view_dep` (và báo `nhieu_can`). Cột nào không đạt → không dùng cột đó từ nguồn này, báo điều phối.
   - **Thứ tự (thay thứ tự ở điểm 432):** (1) phần khám phá còn lại (~13.900 tin, chủ yếu TP. HCM) → chạy lại khám phá 1c đủ hai tỉnh; (2) phần kiểm chứng còn lại; (3) nếu còn trong trần: đọc lại các tin ernie đã đọc, để mọi tin do một bộ đọc. Lý do: chốt đợt 1 cần khám phá đủ cả TP. HCM; kiểm chứng chỉ cần sau khi chốt. Dừng tiến trình ernie miễn phí khi chuyển.
   - Mỗi tin giữ cột `mo_hinh`. Phép đo chính dùng một bộ đọc ưu tiên: OpenRouter-DeepSeek > DeepSeek gọi thẳng > ernie (`tang_nhom` của ernie vẫn coi là thiếu).

434. **Duyệt Bước 1c; CHỐT ĐỢT 1 (04/12 tối, trước khi chạy kiểm chứng).**
   - Kiểm: md5 bản gộp LLM cuối `9a64da31…` khớp file; cấu hình nháp đọc đủ. Chi DeepSeek gọi thẳng 1b vượt mức dự kiến 0,0015 USD (dưới trần) — ghi nhận, không cần làm gì. OpenRouter trả phí 0,59 USD / trần 1.
   - **Danh sách quyết định đợt 1 (Holm m = 8):** B1 (−, % mỗi km 0–15 km), B2 metro_800m (+), B8 nuoc_cv_500m (+), B9 mall_1km (+), B10 kho_chiu_500m (−), A1 tầng (+), A3 Tây+TN so với ĐN+N (−, như 1a, mọi tin), A5 căn góc regex (+). **Phụ:** A4 view_dep (theo luật 432: regex 0,86, chỉ LLM đạt 0,96), A2, các dạng khác của A1, A3 có kiểm soát view + góc, các phép đo chung. **Mô tả:** L0. Đại lượng quyết định đọc ở dòng "chung"; dòng từng tỉnh báo kèm.
   - **Sửa so với nháp (chưa xem kiểm chứng):** (1) `n_boot` 2.000 (nháp 1.000) để p sau Holm ổn định hơn. (2) A1 báo theo **% mỗi 10 tầng** (e^(10β) − 1): dải "không thấy hiệu ứng" ±1% mỗi tầng là quá rộng (30 tầng = ±30%); đổi thang chỉ ảnh hưởng dải này, không ảnh hưởng điều kiện xác nhận.
   - Luật đọc mục 3.3, Holm theo ghi chú của cấu hình; < 5 dự án có biến đổi → không đủ dữ liệu. A3: kiểm cơ chế TP. HCM so với Hà Nội đọc từ hai dòng tỉnh, không vào Holm.
   - Cấu hình khóa: `results/w5/c1d_cau_hinh_dot1.json` md5 `5e056333…` (bản nháp lưu tạm ở scratchpad điều phối). Tab code thêm hỗ trợ khóa `nhan` vào script, ghi md5 script **trước** khi chạy `--phan kiem_chung` một lần.
   - Ước đoán giữ nguyên mục 5. Kỳ vọng định tính từ khám phá (không phải ước đoán mới): A3 nhiều khả năng ra "ngược chiều"; A1 nhỏ (khám phá +2,5%/10 tầng).

435. **Kết quả kiểm chứng đợt 1 (chạy một lần 04/12 22:39; điều phối kiểm độc lập).**
   - Kiểm: md5 script `35577fd8…` và cấu hình `5e056333…` khớp log; log chỉ có một lượt `kiem_chung`; tính lại tay p Holm (bước xuống, đơn điệu) và mức KTC hiệu chỉnh (1 − 0,05/(8 − i + 1)) cho cả 8 dòng: khớp; luật đọc áp đúng.
   - **Kết quả (dòng chung, KTC sau Holm):** B1 −6,78%/km [−8,49; −5,08] **xác nhận**; B2 +22,0% [+2,2; +43,6] **xác nhận** (dựa vào TP. HCM, 16 dự án có metro; Hà Nội ~0 → báo kèm cảnh báo ít nhóm); A5 +1,17% [+0,10; +2,29] **xác nhận** (Hà Nội −0,5%, TP. HCM +5,2%); A3 +1,94% [+0,53; +3,25] **ngược chiều** (cả hai tỉnh dương; không đổi khi kiểm soát view và căn góc ở khám phá); B10 −9,1%, B9 +6,5%, A1 +1,3%/10 tầng, B8 +4,4%: **không đủ dữ liệu**. Phụ: A4 view mặt nước/công viên +4,6% [+3,2; +5,9]. Mô tả L0: giữa dự án (gồm quận, phường) Hà Nội 62,7%, TP. HCM 80,7%.
   - So ước đoán: thêm 9 dòng vào `docs/w5/BUOC_A_TU_LIEU.md` mục 3. Mẫu lặp lại: ước theo cơ chế trực giác (hướng, tầng, căn góc) đoán cao hoặc ngược dấu; biến vị trí giữa dự án (B1, B2) đoán thấp.
   - Đợt 1 đóng. Không sửa cách đo đợt 1 sau khi thấy số; phân tích thêm (vd. B2 bỏ tuyến metro số 1, A3 theo tầng) ghi "phân tích sau".

436. **Khai báo đợt 2 trước khi đo (04/12 khuya).**
   - Giữ ngân hàng giả thuyết và ước đoán mục 5 cho 10 giả thuyết quyết định: A6, A8, A9, A10 (hai phía), B3, B5, D1, P1, P3 (hai phía), P5; Holm m = 10. Phụ: A11, P6, P2 (đếm). **Cắt:** A7 (loai_can regex 0,52, không có nguồn đạt), B6 (năm bàn giao 0,88), C2, C3; C1 nếu còn thời gian.
   - **Không gọi LLM ở đợt 2:** đặc điểm cấp tin dùng regex (precision 150 tin ≥ 0,9: noi_that, so_hong, nguoi_dang, uu_dai, chiet_khau_pct, tinh_trang) để phủ đủ mọi tin. Loại hình (P1, P3, P5) xếp **theo dự án** (tên dự án hoặc ≥ 30% tin khớp từ khóa), điều phối soát danh sách khi chốt. Sửa regex tập thể loại "tập thể dục/thao/hình" — lỗi rõ ràng thấy ở 1b, không phải chỉnh theo số hiệu ứng.
   - B3: chỉ dự án độ tin cậy cao/vừa, một chủ đầu tư (luật đề xuất ở HANDOFF 04/12); `cdt_lon` so với vừa/nhỏ; nhà nước và không rõ loại ra. D1: V tách khỏi `cdt_lon` trong cùng mô hình.
   - Hai cách đo B5 và ngưỡng tin của nhóm P chọn sau khám phá, ghi vào cấu hình khi khóa. Giao việc: `docs/giao_viec/20261205_w5_c2a.md`.
   - Ước đoán thêm theo bài học điểm 435 (không đổi khoảng mục 5, chỉ ghi mức tự tin): giả thuyết giữa dự án (B3, D1, P1, P5) dễ lớn hơn ước đoán; đặc điểm căn theo trực giác (A8, A9) dễ nhỏ hơn.

437. **Duyệt khám phá đợt 2; CHỐT ĐỢT 2 (05/12, trước khi chạy kiểm chứng).**
   - **Sơ suất của tab code:** một lệnh dò đầu đọc 5 cột cấu trúc (`tinh, phan, du_an, khu, la_V`) của cả phần `giu_lai`, không đọc giá, chỉ in số đếm. Đánh giá: không lộ biến mục tiêu, phần giữ lại vẫn dùng được cho Bước 6; ghi nhận, không làm gì thêm. Các script sau lọc phần ngay khi đọc.
   - **Lỗi phát hiện khi soát danh sách loại hình:** tên dự án trong dữ liệu không dấu nên luật "tên khớp" không bắt được (vd. các dự án tên "nha o xa hoi …" có cờ 0). Sửa: thêm từ khóa không dấu cho tên. Đây là sửa lỗi cài đặt, không chỉnh theo số; danh sách sau sửa dùng nguyên theo luật, không sửa tay.
   - **Quyết định (Holm m = 8):** A6 (a) không phòng ngủ — phòng ngủ là kênh trung gian của diện tích; A8; A9; A10 hai phía, không `quang_cao`; B3 trên mẫu B3 ∪ V; **B5 chọn cách (i) đại đô thị** — chọn theo độ đúng của cách đo (vùng OSM trung vị 0,004 km² là một tòa, không phải khu), dù khám phá (i) ra −8,5% ngược dự kiến; **D1 trên mọi dự án** (V so với phần còn lại, đúng tên nhóm D); P1 ngưỡng dự án ≥ 5 tin.
   - **Hạ xuống phụ (bỏ khỏi Holm, theo mục 3.3 bước 2 "bỏ giả thuyết không đo được"):** P3 — tin tập thể gần như không gắn dự án (1.392 không dự án / 55 có); đo phụ cấp tin so trong phường nếu có dữ liệu. P5 — 3 dự án; loại hình 50 năm thực tế là căn officetel lẫn trong dự án hỗn hợp, nên đo phụ cấp tin trong dự án. Chấp nhận các chỗ tab code tự chọn (không lọc `nhieu_can`; cờ "không rõ" riêng; A8 mốc cơ bản; đo chung trên mọi dự án là phụ).
   - `n_boot` 2.000. Để kịp tiến độ, **tab code khóa cấu hình theo đúng mục 1 của giao việc `docs/giao_viec/20261205_w5_c2b.md`** và ghi md5 trước khi chạy; điều phối đối chiếu cấu hình với điểm này sau khi chạy (lệch → kết quả coi là phân tích sau).
   - *Bổ sung 05/12 ~11:00:* điều phối đối chiếu cấu hình khóa `results/w5/c2b_cau_hinh_dot2.json` (md5 `d413f66c…`) với điểm này **trước** khi chạy kiểm chứng: 8 giả thuyết quyết định, chiều, đại lượng, B5 (i), D1 mọi dự án, P1 ≥ 5 tin, `n_boot` 2.000, P3/P5 ở phụ — khớp. NOXH sau sửa tên: 22 dự án Hà Nội / 12 TP. HCM (trước 18/9). Cho chạy kiểm chứng.

438. **Lượt kiểm chứng đợt 2 hỏng vì hết RAM (05/12 10:59–11:22); cho chạy lại một lần.**
   - Điều phối kiểm: log và stdout chỉ có phần đầu (md5 khớp) và thông báo lỗi; không có ước lượng, KTC hay kết luận nào; không có file kết luận. Chưa ai thấy số của phần kiểm chứng → chạy lại không vi phạm "chạy một lần" (lượt hỏng không sinh kết quả).
   - Chạy lại với 3 tiến trình, cách (a) tham số `--tien_trinh 3` (không đổi logic ước lượng; cùng trọng số bootstrap, seed 42). Ghi md5 script mới trước khi chạy; cấu hình giữ `d413f66c…`. Nếu lại hỏng trước khi in số: được chạy lại với 2 tiến trình mà không cần hỏi; nếu hỏng **sau** khi đã in một phần số → dừng, báo điều phối.
   - Bài học: lỗi là RAM (16 GB), không phải ổ đĩa. Script sau này: mặc định ≤ 3 tiến trình; không giữ ma trận trọng số bootstrap 2.000 × số tin trong mỗi tiến trình (sinh theo từng lần lặp từ seed, hoặc giữ theo khu); phép thêm mẫu lớn (vd. P3 mọi tin) chạy tách riêng.

439. **Kết quả kiểm chứng đợt 2 (chạy 05/12 11:29–11:55, 3 tiến trình) và lỗi cài đặt ở bước 2 giữa dự án.**
   - **Kết quả đã khóa (dòng chung, KTC sau Holm, m = 8):** P1 nhà ở xã hội −27,0% [−47,7; −5,7] **xác nhận**; A6 diện tích gấp đôi −3,2% [−5,9; −0,4] **xác nhận**; D1 V +43,2% [+0,0; +141,5] "xác nhận" (xem lỗi dưới); B3 +21,8%, B5 (i) +11,2%, A10 +1,3%, A9 −1,6%, A8 −0,2% [−1,06; +0,57]: **không đủ dữ liệu**. Phụ: P3 tập thể so trong phường −16,7% [−19,8; −10,5] (97 phường); đo chung mọi dự án B3 +21,5% [+7,1; +40,3]. Commit `d0c4bb16`.
   - **Lỗi cài đặt (điều phối đã xác nhận trong code):** `buoc2` (`src/w5/do_dot2_lib.py` dòng ~162) chỉ kiểm "biến không đổi" trên mẫu gốc; đợt 1 (`do_dot1_lib.py` dòng ~210) kiểm ở **từng lần bootstrap**. Lần bootstrap rút mất mọi khu có V → nghiệm chuẩn nhỏ nhất trả hệ số 0 thay vì bỏ → khối xác suất tại 0, đầu KTC = 0,0, p bị thổi lên. Cách đo đã định là "bám đợt 1", nên đây là lỗi cài đặt, không phải lựa chọn cách đo.
   - **Quyết định (ghi trước khi xem số đã sửa):** sửa `buoc2` để bỏ lần bootstrap có biến không đổi (như đợt 1); chạy lại chỉ các đặc tả giữa dự án (B3, B5, D1, P1 + phụ giữa dự án, đo chung) trên `kiem_chung`; tính lại Holm cho 8 giả thuyết (4 cấp căn giữ nguyên p). Báo số lần bootstrap bị bỏ mỗi giả thuyết. **Luật:** giả thuyết có > 5% lần bootstrap bị bỏ → kết luận "không đủ dữ liệu" (quá ít khu mang biến); ≤ 5% → dùng kết quả đã sửa. Báo cáo ghi cả hai bảng và nói rõ sửa sau khi thấy số đã khóa.
   - Chiều thiên lệch của lỗi: kéo về 0 (bảo thủ), nên các "không đủ dữ liệu" giữa dự án có thể đổi sau khi sửa; theo luật trên, vẫn dùng kết quả sửa.

440. **Đóng đợt 2 sau sửa lỗi `buoc2` (05/12 trưa; điều phối kiểm).**
   - Kiểm: md5 lib `9bfd1009…` khớp; bảng `results/w5/c2b_ket_luan_kiem_chung_sua_loi.csv` khớp báo cáo tab code; ước lượng điểm trùng bản khóa. Commit `c60ced51`.
   - Số lần bỏ (dòng chung): D1 18/2.000 (0,9%), B3, B5, P1 = 0 → theo luật điểm 439 dùng kết quả đã sửa. Kết luận không đổi so với bản khóa: **D1 +43,2% [+21,9; +141,5] xác nhận** (14 dự án V; Hà Nội 12 dự án +26,2% [+14,4; +53,6]; TP. HCM 2 dự án → không đủ dữ liệu); P1 −27,0% xác nhận; A6 −3,2% xác nhận; 5 giả thuyết còn lại không đủ dữ liệu.
   - Việc tiếp: bảng hiệu ứng nghiệp vụ `docs/w5/KET_QUA_NGHIEP_VU_W5.md` (điều phối viết), rồi báo cáo và slide.
441. **Đổi hướng: luồng `vin2`, ưu tiên 1 (05/12 tối; người dùng quyết).**
   - Lý do: cấp trên chỉ xét kết quả, không xét giới hạn trần. Mục tiêu người dùng đặt: **MdAPE 2%** (kỳ vọng thực 3–5%; tối thiểu 7%) cho căn hộ chủ đầu tư V.
   - Kịch bản chính: **căn trong phân khu đã có tin**. Phụ: phân khu mới trong đại đô thị đã có. Bỏ kịch bản đại đô thị hoàn toàn mới (giá mở bán do chủ đầu tư đặt, mô hình không phục vụ). Pipeline nhận kiểu chia làm tham số để đo kịch bản phụ không tốn thêm; tối ưu và quyết định theo kịch bản chính.
   - **Bỏ luật "không cào dữ liệu"** cho `vin2` (quy ước dự án mục 7 đã sửa): tôn trọng robots.txt, giới hạn tốc độ, không vượt đăng nhập/captcha/chặn bot, không lưu thông tin cá nhân người đăng.
   - Đánh giá mới: tập kiểm tra cuối V cũ đã mở (29/11) và chỉ gồm phân khu chưa thấy → không dùng cho kịch bản chính, vẫn để đóng. Tập kiểm tra mới: **tin rao thu thập sau 03/2026** (theo thời gian). Trước khi có: chia theo thời gian trên dữ liệu cũ (học ≤ 01/2026, kiểm 02–03/2026) làm tập phát triển.
   - Chỉ số báo: MdAPE chính, kèm PPE5/PPE10/PPE20, MdPE; "độ chính xác" = 100% − MdAPE chỉ dùng khi nói với cấp trên.
   - w5: phân tích xong; báo cáo w5 viết sau, rút gọn; kết quả w5 dùng làm danh sách đặc trưng.
   - Giao việc đầu: `docs/giao_viec/20261205_vin2_a.md` (đo nền, không chọn mô hình). **Ước đoán (ghi trước khi chạy, tự tin thấp):** có tòa 40–65%, có tầng 15–40%; sàn nhiễu giá rao cùng căn 2–5%; c3 chia ngẫu nhiên theo tài sản tái tạo 6,4% ± 0,1; chia theo thời gian 7–10%; rò rỉ cùng căn 10–30% tin kiểm tra, MdAPE tăng 0,3–1,5 điểm % sau sửa; mốc giá căn so sánh: theo phân khu 8–12%, theo tòa 6–9%.
442. **vin2_a, vin2_b xong; giao vin2_c (cào) và vin2_d (khai phá đợt 1) (05/12 tối; điều phối kiểm).**
   - vin2_a (kiểm `results/vin2/a3_a5_chi_so.csv`, 11 dòng, khớp báo cáo): c3 trên (ii) chia theo thời gian **MdAPE 5,72% [4,94; 6,70]**, PPE10 73,6%; (i) 6,43% (tái tạo); rò rỉ cùng căn 0,54% tin, sửa fold −0,02 điểm %; mốc giá căn so sánh 6,87% (phân khu), 6,83% (tòa). Có tòa 42,4%, có tầng **7,0%**. Độ lệch giá rao cùng căn: 1,17% (chặt, 65 nhóm), 2,90% (lỏng). So với ước đoán (điểm 441): tầng, rò rỉ, (ii) đều đoán sai (tệ hơn thực tế ở (ii); rò rỉ nhỏ hơn nhiều).
   - Sự cố: tab vin2_a tạo mới `docs/vin2/NHAT_KY_VIN2.md` đè mục của vin2_b (chưa vào git). Không ghi lại (nội dung ở `vin2_b_ket_qua.md`). **Từ nay mỗi giao việc một file nhật ký riêng** `docs/vin2/NHAT_KY_<mã>.md`.
   - vin2_b: chọn **OneHousing** (chính; tòa/tầng/mã căn có trường riêng; chỉ đại đô thị phía Bắc; giá gồm phí môi giới → giữ cờ) và **Homedy** (phụ); Meeyland dự phòng. Loại: trang có Cloudflare, nhatot (cấm dùng huấn luyện), rever (điều khoản cấm). Tab vin2_b đã thử Edge thật vào trang có Cloudflare và bị hệ thống quyền từ chối → đúng giới hạn điểm 441, đã dừng. Xin dữ liệu bên đăng bộ HF: người dùng quyết.
   - **Hệ quả cho thiết kế:** dữ liệu HF dừng 03/2026, nay 12/2026 → tin cào vừa là tập kiểm tra mới vừa phải vào phần học (định giá hiện tại cần giá hiện tại). Cách chia trên dữ liệu cào quyết khi có số tin.
   - vin2_d, luật đọc (tập phát triển, dùng lặp nên lạc quan; đánh giá thật trên dữ liệu cào): giữ ý nếu cận trên KTC 95% Δ MdAPE (bootstrap cặp theo phân khu) < 0 trên (ii) và cùng dấu trên (i) sửa; báo p Holm m = 8.
   - **Ước đoán vin2_d (Δ MdAPE trên (ii), điểm %, tự tin thấp):** d1 tòa −0,1 đến −0,4; d2 giá căn so sánh −0,2 đến −0,7; d3 chỉ số tháng −0,1 đến −0,5; d4 đặc điểm w5 −0,05 đến −0,3; d5 văn bản −0,1 đến −0,5; d6 L1 −0,05 đến −0,3; d7 làm sạch phần học −0,05 đến −0,3; d8 thêm chung cư khác −0,2 đến +0,3. Gộp: **4,6–5,3%**.
   - Bổ sung (người dùng, 05/12): **không bắt buộc dữ liệu mới nhất**; dữ liệu cào dùng theo nguồn khả dụng (thêm phần học, thêm tập kiểm tra), không nhất thiết đoán giá hiện tại. Gửi xin TiniX các cột tòa/tầng qua thảo luận Hugging Face + kênh liên hệ trên tinix.ai; kỳ vọng rất thấp, không chờ.
   - Bổ sung: fine-tune PhoBERT (chưa từng làm; v7 = vector đóng băng + PCA 32, T04 = Ridge trên vector 768: +0,0047 < TF-IDF +0,0179) xếp **đợt 2, có điều kiện**: chỉ làm nếu d5 (TF-IDF V) có cận trên KTC < 0. Máy chỉ có MX330 2 GB, torch bản CPU → người dùng cho phép dùng GPU Kaggle/Colab (văn bản đã che số).
443. **vin2_d xong: không ý nào qua luật; giao vin2_e (05/12 tối; điều phối kiểm).**
   - Kết quả (báo cáo `docs/giao_viec/vin2_d_ket_qua.md`): d_gop = c3, (ii) 5,72%. Δ trên (ii) / (i) sửa: d1 −0,08 / −0,21; d2 **+0,88** / −0,11; d3 +0,01 / +0,09; d4 −0,02 / −0,13; d5 +0,15 / −0,15; d6 −0,14 [−0,45; +0,14] / **−0,47**; d7 −0,16 [−0,46; +0,09] / **−0,46**; d8 **+1,04** / +0,87. Ước đoán gộp 4,6–5,3% (điểm 442) **sai**: đoán quá cao lợi ích thuật toán trên dữ liệu HF, lặp lại mẫu của luồng `vin` cũ.
   - Phân tích sai số: tin không tòa 57% số tin, 63% sai số (MdAPE 6,50% so với 4,85%); 18% phương sai phần dư trong phân khu nằm giữa các tòa (đã hiệu chỉnh nhóm nhỏ).
   - Quyết: bỏ d3, d4, d5, d8. **Fine-tune PhoBERT không làm** (điều kiện d5 không đạt). Lý do (ii) không phân định được: 21 cụm. → **tập phát triển cuốn chiếu (R)** 5 tháng, luật mới: cận trên KTC (bootstrap khối phân khu × tháng) < 0, âm ≥ 3/5 tháng, cùng dấu (i) sửa; báo kèm KTC cụm phân khu. Đổi luật trước khi xem số trên (R).
   - d2 hỏng do lệch khoảng trễ → d2' khớp khoảng trễ. Hướng chính tiếp: **tòa** (LLM bóc thêm cho 60% tin chưa có; dữ liệu cào OneHousing có tòa/tầng), tinh chỉnh tham số chọn trên 11/2025–01/2026, báo trên 02–03/2026.
   - **Ước đoán vin2_e (tự tin thấp, đã kéo về phía nhỏ):** c3 trên (R) 5,5–6,5%; d6 −0,05 đến −0,3; d7 −0,05 đến −0,3; d6+d7 −0,1 đến −0,5; d1 0 đến −0,2; d2' −0,1 đến +0,3; LLM nâng độ phủ tòa 40% → 50–65%; d1 sau LLM −0,05 đến −0,3; tinh chỉnh −0,05 đến −0,3 (trên 02–03/2026). Gộp: 5,0–5,6% trên 02–03/2026.
   - Ghi nhận: thuật toán trên dữ liệu HF chỉ còn dư địa nhỏ; đòn bẩy lớn nhất khả năng cao là **dữ liệu có tòa/tầng** (vin2_c).
444. **Đổi trọng tâm lần 2: luồng `geo` — đặc trưng không gian/vị trí có dùng được không (05/12 tối; người dùng quyết sau tin nhắn mentor).**
   - Mentor (05/12): mục đích là kiểm định ý tưởng về thông tin không gian (ảnh vệ tinh, đặc trưng địa lý mới) có giúp mô hình không, không phải tối ưu chỉ số; căn hộ V chỉ là một bộ dữ liệu; làm slide dễ hiểu trước (5–7 slide chính, phụ lục bằng hình). → **Dừng `vin2`** (vin2_c cào V, vin2_e). Kết quả vin2 (c3 theo thời gian 5,72%) để phụ lục.
   - Người dùng: kết quả phải xứng tầm đề tài định giá; phải tổng quát hóa được sang dữ liệu tốt hơn (tọa độ chính xác, giá giao dịch); tránh tự hợp lý hóa sau khi thấy số; được cào và tải; được dùng GPU Kaggle (xong tải kết quả về, xóa notebook).
   - **Thước đo chung:** mọi ý báo bằng MdAPE (kèm PPE10, R²) ở ba kịch bản: S1 có lịch sử giá (đơn vị chưa thấy), S2 khu chưa có tin (phường chưa thấy), S3 độ thưa (10%, 2%). Thêm S4 thành phố chưa có dữ liệu (học TP. HCM + Hà Nội, đoán Đà Nẵng) khi các ý đủ chín.
   - **Khung giả thuyết (ghi trước):** G1 giá trị của đặc trưng không gian giảm theo số tin quanh đó, dạng k/(n+k) (co về cấp trên); G2 có tọa độ từng tin thì vị trí vi mô đo được và đặc trưng vi mô có ích; giá giao dịch thay giá rao chủ yếu giảm nhiễu cấp căn, không đổi chiều kết luận về không gian (lập luận, không kiểm được).
   - **Cách làm:** khai phá ở Đà Nẵng, kiểm chứng ở TP. HCM và Hà Nội (và bộ tự cào có tọa độ khi có); Holm; ước đoán ghi trước.
   - Ý mới đợt này: (1) bảng giá đất nhà nước theo tuyến đường làm đặc trưng (trước đây F18 bị loại vì cần tải, chỉ chấm trên nền có mức giá khu vực); (2) văn bản là cảm biến vị trí vi mô: phân nhóm cụm từ Ridge bằng LLM, chấm riêng từng nhóm; (3) vector vị trí học sẵn (SatCLIP/GeoCLIP) so với OSM; để sau: độ sâu hẻm theo mạng đường, đô thị hóa 2016–2023 (Open Buildings 2.5D), tiếp cận theo mạng đường.
   - Giao việc: `docs/giao_viec/20261205_geo_a.md` (tab 1, high: A0 thước đo chung, A1 văn bản, A2 vector vị trí), `20261205_geo_b.md` (tab 2, medium: B1 bảng giá đất Đà Nẵng + nối đơn vị, B2 khảo sát nguồn có tọa độ từng tin).
   - **Ước đoán (tự tin thấp):** A0 MdAPE S1 v8 ≈ 12,8% (đã biết); S2 L0 25–35%, S2 đủ bậc 15–20%; S3 2%: L0 + mức giá khu vực 20–30%, đủ bậc 15–22%. A1: nhóm `vi_mo` + `dia_danh` gánh 40–70% mức tăng của văn bản ở S1, tỉ trọng lớn hơn ở S2; phần tăng chủ yếu **trong** đơn vị. A2: vector vị trí đạt 50–90% mức tăng của OSM ở S2, thêm trên OSM ≤ +0,01 R². B1: khớp 60–85% đơn vị. Bảng giá đất (chấm sau): S1 +0,002 đến +0,008 R²; S2 +0,03 đến +0,10 R² trên nền tọa độ + OSM.
445. **G2 đã có phần lớn bằng chứng ở bộ Kaggle; giao geo_c: trục làm nhiễu tọa độ (05/12 khoảng 22h; điều phối).**
   - Rà lại `results/kaggle/BAO_CAO_KG.md`: tọa độ từng tin + 4 đặc trưng vi mô từ bản đồ (E+) thêm K3 +0,0162 R², MdAPE −1,60 điểm % (KTC không chứa 0, lặp trên tập khóa); vượt cột vị trí do người đăng tự khai (K4 tỉ lệ 164%); mức tăng nằm trong đơn vị. Trung vị khoảng cách tới đường có tên của tin "Trong hẻm" 13,4 m → đặc trưng vi mô hoạt động ở thang 10–30 m.
   - Câu hỏi mới, hữu ích cho dữ liệu thật: **sai số tọa độ bao nhiêu mét thì mức tăng mất** (yêu cầu độ chính xác định vị khi thu dữ liệu). Giao `docs/giao_viec/20261205_geo_c.md` (tab 3, high, chạy đêm; phần CV, phân tích sau).
   - **Ước đoán (ghi trước, tự tin trung bình):** phần mức tăng (E+ so với E_xáo) còn lại: R = 10 m 85–100%; 25 m 60–90%; 50 m 30–70%; 100 m 5–40%; ≥ 200 m ≈ 0 (≤ 15%). Họ B+D giảm chậm hơn họ B (cột tự khai giữ một phần thông tin vi mô). Căn cứ: thang 13 m của khoảng cách hẻm.
446. **Chống gián đoạn chạy đêm 05→06/12 (điều phối, khoảng 21:45).**
   - Kiểm máy: đĩa trống 20,6 GB (đủ); **RAM trống chỉ 2,8/15,7 GB** (VS Code + 3 tab + trình duyệt) → người dùng đóng trình duyệt và ứng dụng khác trước khi ngủ. Phát hiện `src/vin2/e_chay.py` (PID 2764, runner vin2_e) **vẫn chạy nền** dù đã dừng luồng `vin2` (có thể đang gọi LLM) → điều phối dừng. Công cụ cào V (PID 16520) đã dừng.
   - Thêm `src/tools/canh_gac_dem.py` (PID 24164, chạy tới 10:00): mỗi 15 phút quét `results/geo/*_trang_thai.json`; việc có `tong = dang_chay` mà `pid` chết thì khởi động lại bằng `lenh_chay_lai` (tối đa 6 lần, cách ≥ 20 phút, hoãn nếu RAM trống < 1,5 GB). Nhật ký `results/geo/canh_gac_log.txt`.
   - Các runner nền phải ghi `tong`, `pid`, `lenh_chay_lai` vào file trạng thái và tự chặn chạy trùng (pid cũ còn sống thì thoát). Hết hạn mức tài khoản LLM chỉ làm tab đứng (không viết được báo cáo); runner nền không phụ thuộc tab.
447. **geo_c xong (điều phối kiểm `results/geo/c_bang_theo_R.csv`: khớp báo cáo); giao geo_d (05/12 khoảng 22:30).**
   - Kết quả (phân tích sau, phần CV Kaggle): mức tăng gốc (B,E+) − (B,E_xáo) = +0,0314 R², −2,65 điểm % MdAPE. Phần R² còn lại theo bán kính nhiễu R (họ B / B+D): 10 m 98/99%; 25 m 95/96%; 50 m 93/96%; 100 m 82/86%; 200 m 65/71%; 500 m 31/37%. Theo MdAPE giảm nhanh hơn: 50 m còn 73–80%, 100 m 58–62%, 200 m 28–33%. Phần nhạy là 4 đặc trưng vi mô (họ B: 79% ở 50 m, 43% ở 200 m); tọa độ + 28 cột OSM gần như không giảm tới 100 m.
   - **Ước đoán điểm 445 sai về độ dốc** (đoán 50 m còn 30–70%, thực 93–96%): lập luận "thang 13 m" sai — các đặc trưng vi mô (khoảng cách tới đường lớn, cấp đường gần nhất) biến đổi ở thang hàng chục–trăm mét, không phải thang khoảng cách hẻm.
   - Hệ quả nghiệp vụ: định vị cỡ vài chục mét (mức địa chỉ) giữ gần trọn giá trị; tâm phường thì mất. Chưa đo nhiễu có hệ thống (gắn về tâm đường).
   - Giao `docs/giao_viec/20261205_geo_d.md` (tab 3, high, chạy đêm): đường cong độ thưa ở TP. HCM, Hà Nội + tách theo số tin cùng phường (dạng k/(n+k)) ở ba thành phố.
   - **Ước đoán geo_d (tự tin trung bình):** K5 − K1 tăng khi dữ liệu thưa ở cả TP. HCM và Hà Nội: 100% +0,02 đến +0,07 R², 2% +0,10 đến +0,25 R². D2: Δ của K5 − K1 giảm đơn điệu theo n ở cả ba thành phố; nhóm n nhỏ nhất gấp ≥ 3 lần nhóm n lớn nhất.
448. **geo_b xong; giao geo_e (chấm bảng giá đất) (05/12 khoảng 22:40).**
   - B1: QĐ 59/2024 đọc được 2.551/2.557 dòng đất ở đô thị (PDF có lớp chữ OCR sẵn); khớp **75,4% đơn vị, 74,3% tin** (Hòa Vang 15,9%); khớp gần đúng chiếm 39,5% tin, kiểm tay 40 ca sai 2–3 (5–8%). QĐ 45/2025 (hiệu lực 07/07/2025) ban hành lại bảng: trung vị ×1,37, tương quan thứ hạng với QĐ 59 0,87; bản đọc còn kém (34,1% tin) → **QĐ 59 làm bảng chính**. NQ 32/2025 chưa có văn bản gốc.
   - B2: **không nguồn nào có tọa độ từng tin** (Homedy: điểm cấp khu vực, cách đường 1,6–2,1 km; Meeyland: suy từ tên đường + phường, không số nhà; OneHousing: một điểm/dự án; Mogi: không có). → **Bỏ hướng cào lấy tọa độ.** G2 dựa vào bộ Kaggle (geo_c). Hướng thay thế ghi lại: trích số nhà/số kiệt từ mô tả rồi tự định vị (chưa làm).
   - Tab 2 tự xóa cột có tên người (đường dẫn điều hướng Homedy) và bộ nhớ đệm HTML — đúng ràng buộc.
   - Giao `docs/giao_viec/20261205_geo_e.md` (tab 2, **high**, chạy đêm).
   - **Ước đoán geo_e (tự tin thấp, bổ sung 444):** (a) L0 + giá nhà nước đứng riêng đạt 50–85% mức tăng của K3 (OSM) ở S2; (b) K5 + giá nhà nước so với K5: S1 0 đến −0,3 điểm % MdAPE (+0,002 đến +0,008 R²), S2 −0,5 đến −2 điểm % (+0,02 đến +0,08 R²), S3 2% −0,5 đến −2,5 điểm %; (c) v8 + giá nhà nước ở S1: 0 đến −0,2 điểm %.
449. **geo_e xong (bảng giá đất QĐ 59 làm đặc trưng, nhà đất Đà Nẵng, phần CV, phân tích sau) — điều phối đã đối chiếu `results/geo/e1_bang*.csv`, `e1_ti_le_K3*.csv` (05/12 khoảng 23:30).**
   - Nền khớp số cũ: L0 R² 0,4452; K1 +0,3434, K2 +0,3766, K3 +0,3834 (như 2a) → code chấm đúng nền.
   - (a) L0 + giá nhà nước − L0, toàn bộ tin: S1 +0,178 R², MdAPE −7,30 điểm % [−8,67; −6,11]; **S2 +0,184, −7,65 [−9,91; −5,36] trong khi K1 (mức giá khu vực) ở S2 −0,053 (không phân biệt được với 0)**; S3 2% −4,01 điểm %. Lặp seed 43/44: S1 −7,49 / −7,13. Tỉ lệ so với mức tăng của K3 (R²): toàn bộ tin 0,46 (S1, S2), tin khớp 0,75–0,77, tin khớp đúng 0,81–0,84.
   - (b) K5 + giá nhà nước − K5: S1 +0,0043 R² [0,0005; 0,0091], −0,21 điểm % (seed 43 −0,24, seed 44 +0,08; KTC ΔR² không chứa 0 cả ba lần chia); S2 +0,0034 [−0,0013; 0,0100], +0,00 điểm %; S3 10% −0,34 / −0,43 / −0,40 (cả ba không chứa 0); S3 2% −0,17 [−0,48; +0,18].
   - (c) v8 + giá nhà nước, S1: +0,0020 R² [0,0002; 0,0040], −0,20 điểm %; seed 43 [−0,0001; 0,0053], seed 44 [−0,0003; 0,0042] → **không lặp lại → không giữ, v8 không đổi.**
   - Phụ: bản đọc QĐ 45 kém QĐ 59 trên 11.588 tin có cả hai (R² −0,100) — do bản đọc còn nhiễu, không kết luận về văn bản.
   - **So ước đoán 448:** (a) đạt một phần: tỉ lệ R² ở S2 0,46 trên toàn bộ tin (dưới khoảng 50–85%; 25% tin không khớp mang giá trị trống), 0,77–0,81 trên tin khớp (trong khoảng); theo MdAPE 7,65/14,23 = 54%. (b) **sai** ở S2 (ước −0,5 đến −2, thực tế 0) và S3 2% (ước −0,5 đến −2,5, thực tế −0,17 không phân biệt được): đã đánh giá thấp mức trùng lặp giữa bảng giá và tọa độ + OSM — bảng giá nhà nước cũng là hàm của vị trí trên đường (mặt tiền, cấp đường), nên khi đã có tọa độ + OSM thì gần như không còn thông tin mới, kể cả khi phường chưa thấy. (c) đúng (0 đến −0,2).
   - Diễn giải (lập luận trước, số khớp): bảng giá nhà nước là **mức giá khu vực có sẵn mà không cần tin rao**: thay được vai trò của K1 khi phường chưa có lịch sử giá (S2: K1 không còn tác dụng, bảng giá vẫn −7,65 điểm %). Lập luận này không phụ thuộc Đà Nẵng: mọi tỉnh đều phải ban hành bảng giá đất theo đường/đoạn → kiểm ở TP. HCM, Hà Nội (geo_f).
450. **Giao geo_f (tab 2, high, chạy đêm): kiểm chứng bảng giá đất ở TP. HCM (QĐ 79/2024), Hà Nội (QĐ 71/2024) + phép K1 + giá nhà nước ở Đà Nẵng** (`docs/giao_viec/20261205_geo_f.md`).
   - Phép chính: K1 + giá nhà nước − K1 ở S2 (phường chưa thấy), ba thành phố, Holm. Phụ: S1; L0 + giá nhà nước − L0; đối đầu L0 + giá nhà nước với K1 (mô tả).
   - **Ước đoán (ghi trước khi chạy):** tỉ lệ tin khớp TP. HCM 50–80%, Hà Nội 40–75% (thấp). S2, phép chính: Δ MdAPE −1 đến −6 điểm %, KTC không chứa 0 ở ≥ 2/3 thành phố (trung bình thấp); lý do: khi phường chưa thấy, K1 lùi về mức quận, còn bảng giá ở mức đường. S1, phép chính: −0,2 đến −2 điểm % (thấp). L0 + giá nhà nước − L0 ở S2: KTC ΔR² không chứa 0 ở cả hai thành phố mới, −3 đến −10 điểm % (trung bình về dấu, thấp về độ lớn).
   - **Luật đọc:** câu "bảng giá nhà nước thay được mức giá khu vực khi chưa có lịch sử giá" được nói chung nếu phép chính ở S2 đạt sau Holm ở ≥ 2/3 thành phố (và lặp seed 43/44 nếu kịp); chỉ Đà Nẵng đạt → giữ là kết quả riêng Đà Nẵng. Thành phố không đọc được bảng thì không tính vào mẫu số, ghi rõ.
451. **Kiểm geo_a, geo_d (06/12 khoảng 02:00); giao geo_g (tab 3), geo_h (tab 1); geo_f (tab 2) chạy đêm nay.**
   - Điều phối đối chiếu: geo_a 8/8 bước xong, không lỗi; A0 khớp `a0_thuoc_do.csv` (v8 S1 R² 0,8648, MdAPE 12,84% = geo_e); L3 − L1 ΔR²: S1 +0,045, S3 10% +0,070, S3 2% +0,200, S2 +0,468; bộ kiểm rò rỉ S2 đạt (phép giả xáo ΔR² ≈ 0; tin gần trùng chỉ 180). geo_d khớp `d1_thua_ba_tp.csv`: K5 − K1 Đà Nẵng +0,046 → +0,201 (100% → 2%), TP. HCM Kaggle +0,056 → +0,152 (MdAPE −3,9 → −9,1 điểm %); bộ HF TP. HCM, Hà Nội không có tọa độ/OSM → K5 − K1 ≈ 0 (chỉ đo cờ `co_gan_bien`). Không thấy dấu hiệu làm vội: báo cáo đủ mục, số khớp file.
   - **So ước đoán:** 444/447 G1 hướng tăng khi thưa: **đúng** (Đà Nẵng, Kaggle). 447 D2 dạng k/(n+k) theo số tin cùng phường: **sai** — k cấp phường 0,4–6 ≪ n; lợi ích ở 100% không giảm theo n (tỉ số nhóm n nhỏ/lớn 0,73 Đà Nẵng, 0,62–1,01 Kaggle). Cơ chế đúng hơn: lợi ích khi thưa đến từ **phường mất hẳn lịch sử giá** (2%: 62% tin kiểm tra Kaggle ở phường không còn tin học), không từ co rút dần theo n; ở 100% lợi ích là thông tin trong phường (khớp geo_c). → Sửa G1: giá trị đặc trưng không gian theo **có/không lịch sử giá ở cấp gần nhất**, không theo k/(n+k). Ước đoán 444 văn bản "chủ yếu trong đơn vị": **sai** (67% S1, 76% S2 giữa đơn vị). SatCLIP/GeoCLIP không thêm trên OSM (8/8 cặp KTC chứa 0) — đúng hướng ước đoán.
   - **Lỗi thiết kế của điều phối (geo_a A1b):** 2.000 cụm từ chọn bằng Ridge trên toàn phần CV → bản "chỉ nhóm …" lạc quan. Kết luận "nhóm vi mô nhỏ" bền với lỗi này (lỗi làm nhóm vi mô trông lớn hơn), nhưng vẫn làm lại lồng (geo_h H2).
   - Giao `20261206_geo_g.md` (tab 3, high): tọa độ + OSM cấp đơn vị cho TP. HCM, Hà Nội bộ HF từ pbf cả nước có sẵn, rồi thang bậc + độ thưa. Giao `20261206_geo_h.md` (tab 1, high): H2 A1(b) chọn cụm lồng; H1 A0 ở fold seed 43, 44 và hai lần chia phường khác. Ba tab `n_jobs ≤ 2` (máy 4 nhân, RAM trống ~4 GB).
   - **Ước đoán geo_g (ghi trước):** tỉ lệ tin có tọa độ mức đường 50–85% mỗi thành phố (thấp). K5 − K1 ở 100%: +0,005 đến +0,04 R² (n mỗi phường lớn hơn Đà Nẵng → nhỏ hơn), KTC không chứa 0 (trung bình). K5 − K1 ở 2%: +0,04 đến +0,20, **lớn hơn ở 100%** với KTC hiệu không chứa 0 ở cả hai thành phố (trung bình). S2 K3 − K1: +0,10 đến +0,40 (trung bình về dấu, thấp về độ lớn). **Luật đọc:** G1 (dạng sửa) được nói chung nếu hiệu (2% − 100%) > 0 có KTC không chứa 0 ở cả TP. HCM và Hà Nội; một thành phố → "đúng ở 3/4 bộ"; không thành phố nào → G1 chỉ đúng khi có tọa độ đủ mịn (Đà Nẵng, Kaggle), ghi rõ.
   - **Ước đoán geo_h (ghi trước):** H1 thứ tự S1 < S3 10% < S3 2% < S2 của ΔR² (L3 − L1) giữ ở cả ba lần chia (cao). H2: bản "chỉ 2.000 cụm" giảm 0,003–0,015 R² so với cũ; phần của nhóm vi mô vẫn ≤ 40% mức tăng văn bản (trung bình).
452. **geo_f, geo_g, geo_h xong (06/12 khoảng 08:45) — điều phối đối chiếu `results/geo/f2_bang.csv`, `g2_bang.csv`, `g2_phep_chinh.csv`, `h1_thu_tu*.csv`; trạng thái f/g/h `xong`, không bước lỗi.** Canh gác khởi động lại geo_g một lần (02:17:15, sau khi tab dừng tay để sửa lỗi Hà Nội; code đã sửa lúc 02:16) → kết quả dùng code đã sửa. Tất cả là phân tích sau (phần CV).
   - **geo_f** (bảng giá: TP. HCM, Hà Nội lấy từ bản chép lại trên thuviennhadat.vn vì vbpl/thuvienphapluat chặn — không phải văn bản gốc; HCM thiếu 1.681 dòng giá). Khớp tin: HCM 75,9%, HN 82,0%. Phép chính K1 + giá nhà nước − K1 ở S2: Đà Nẵng +0,171 R², −4,30 điểm % [−9,50; −0,20]; HCM +0,015, −0,40 [−0,70; −0,17]; HN +0,011, −0,59 [−0,94; −0,29]. Holm: ΔR² 3/3, Δ MdAPE 2/3 (Đà Nẵng p 0,062, 47 phường). Đối đầu L0 + giá nhà nước với K1 ở S2: Đà Nẵng tốt hơn K1 8,37 điểm %, HCM kém 2,01, HN ngang.
     - So ước đoán 450: tỉ lệ khớp HCM đúng, HN trên khoảng; phép chính S2 đúng dấu 3/3, **sai độ lớn ở HCM, HN** (−0,4/−0,6 so với ước −1 đến −6); S1 đúng ở Đà Nẵng, HN, HCM dưới khoảng (−0,12).
     - **Tự sửa luật đọc 450 (theo hướng nói ít đi):** phép 2 đo "bảng giá **thêm** được vào mức giá khu vực", không đo "thay được". Luật đạt → kết luận chung chỉ là: *khi phường chưa có lịch sử giá, bảng giá nhà nước thêm thông tin ở cả ba thành phố (nhỏ ở HCM, HN)*. "Thay được mức giá khu vực" chỉ đúng ở Đà Nẵng.
   - **geo_g** (tọa độ + OSM cấp đơn vị cho bộ HF, từ pbf có sẵn): tin có tọa độ mức đường HCM 91,1%, HN 84,2%; kiểm tay sai phường 0/60, sai đường 0/30 HCM, 1 nghi HN. K5 − K1: HCM 100% +0,0062 → 2% +0,0449; HN +0,0156 → +0,1769. Phép chính hiệu (2% − 100%): HCM +0,039 [+0,016; +0,061], HN +0,161 [+0,113; +0,208]; dương, KTC không chứa 0 ở 6/6 (thành phố × seed 42/43/44) theo ΔR²; theo MdAPE HCM seed 42 KTC chứa 0. S2 K3 − K1: HCM +0,036 [0,019; 0,055], HN +0,014 [−0,013; 0,034].
     - So ước đoán 451: độ phủ HCM trên khoảng; K5 − K1 ở 100% và 2% đúng (HCM sát cận dưới); **luật đọc đạt ở cả hai → G1 (dạng sửa ở 451) đúng ở 4/4 bộ** (Đà Nẵng, HCM Kaggle, HCM HF, HN HF); **S2 K3 − K1 sai** (ước +0,10 đến +0,40).
   - **geo_h:** H2 chọn cụm lồng: "chỉ 2.000 cụm" giảm −0,0050 (S1), −0,0074 (S2), còn 86% bản đủ; "chỉ vi mô" 25% mức tăng văn bản, gần hết là giữa đơn vị (trong đơn vị 3%, KTC chứa 0); bộ kiểm rò rỉ S2 đạt. H1: thứ tự S1 < S3 10% < S3 2% < S2 của ΔR²(L3 − L1) giữ ở 3/3 lần chia theo giá trị điểm; chỉ bước 10% → 2% có KTC hiệu không chứa 0 (3/3). Ở 2% phần tăng đến từ tọa độ (+0,19 đến +0,25), OSM thêm −0,006 đến +0,013. So ước đoán 451: cả ba đúng.
   - **Quan sát khám phá (thấy sau khi có số — chưa kiểm chứng độc lập, không trình bày như kết quả đã kiểm):** độ lớn mức tăng của đặc trưng không gian đi ngược với R² của K1 ở kịch bản đó (Đà Nẵng S2 K1 0,335 → +0,47; HN 2% K1 0,40 → +0,18; HCM 2% K1 0,60 → +0,045; HCM/HN S2 K1 ≈ 0,72 → +0,01 đến +0,04). Cách đọc khả dĩ: giá trị phụ thuộc mức giá của **cấp gần nhất còn lịch sử giá** đã biết được bao nhiêu (quận ở thành phố lớn nhỏ và đồng nhất hơn quận ở Đà Nẵng). Chỉ nêu là giả thuyết cho dữ liệu sau.
   - Tổng số phép so luồng geo (geo_a–h): A 92 (Holm), E 64 dòng bảng + lặp, F 22, G 66 mô hình, H theo `h2_holm.csv`; ghi chỉ mục ở `results/CHI_MUC_PHEP_THU.md` mục "Luồng geo".
453. **Giao geo_i (tab 3, high): S4 thành phố mới** (`docs/giao_viec/20261206_geo_i.md`). Ba hướng học hai thành phố → chấm thành phố thứ ba; bậc T0 L0, T1 + OSM, T2 + giá nhà nước, T3 cả hai; mức giá chung thô và hiệu chỉnh bằng trung vị phần dư trên 200 tin của thành phố đích (phép chính).
   - **Ước đoán (ghi trước khi chạy):** cách thô MdAPE ≥ 30% ở cả ba hướng (trung bình). Cách hiệu chỉnh: T1 − T0 Δ MdAPE −2 đến −10 điểm %, KTC không chứa 0 ở ≥ 2/3 hướng (thấp–trung bình; OSM mô tả cấu trúc đô thị giống nhau giữa thành phố, nhưng quan hệ giá–khoảng cách khác thang). T3 − T1: −1 đến −6 điểm % ở ≥ 2/3 hướng (thấp; giá nhà nước mang thứ hạng đường trong chính thành phố đích — thứ OSM không có — nhưng ở trong thành phố nó thừa khi có tọa độ, nên ở đây là phép kiểm "thừa vì đã có lịch sử giá" hay "thừa vì OSM đủ"). T3 vẫn kém tham chiếu S2 trong thành phố ≥ 3 điểm % (trung bình).
   - **Luật đọc:** "bản đồ OSM chuyển được sang thành phố chưa có tin" nếu T1 − T0 (cách b) đạt ở ≥ 2/3 hướng; "bảng giá nhà nước là cầu nối mức giá giữa thành phố" nếu T3 − T1 đạt ở ≥ 2/3 hướng. Hướng nào thất bại do thiếu cột thì ghi, không tính vào mẫu số.
454. **geo_i xong (06/12 09:06) — điều phối đối chiếu `results/geo/i_hieu.csv`, `i_tham_chieu.csv`, trạng thái `xong`.** Một seed (42), rút 150.000 tin mỗi thành phố nguồn; KTC chưa tính biến động rút mẫu. Đà Nẵng bỏ `co_mat_tien`, ba thành phố bỏ cột biển; `kc_bai_tam_m` giữ (ở HN không mang nghĩa biển) — ghi là giới hạn.
   - Thô (a): MdAPE 30,5–119,3%; thêm OSM khi thô làm xấu ở Đà Nẵng (+80,7 điểm %) và HN (+10,2) → mức giá chung không chuyển được.
   - Hiệu chỉnh mức bằng 200 tin đích (b, phép chính): T1 − T0 −12,88 [−15,03; −10,89] / −5,54 [−7,03; −4,38] / −5,44 [−7,21; −4,09] điểm % (Đà Nẵng / HCM / HN) → **đạt 3/3: OSM chuyển được**. T3 − T1: +0,28 / +0,48 (KTC chứa 0) / −1,01 [−1,72; −0,56] → **1/3, không đạt: bảng giá nhà nước không là cầu nối mức giá** (tỉ lệ giá rao/giá NN ~2,8 / 1,2 / 2,4). T2 − T0 đứng riêng −4,2 / −4,0 / −4,9 (3/3). Bậc đủ kém tham chiếu học trong thành phố S2 8,7–10,2 điểm %.
   - So ước đoán 453: thô ≥ 30% đúng (HCM sát 30,47); T1 − T0 đúng số hướng, Đà Nẵng vượt khoảng (−12,9 so với −2 đến −10); T3 − T1 **sai** (1/3); kém tham chiếu ≥ 3 điểm % đúng.
   - `docs/geo/GIA_TRI_VI_TRI.md` (mục Use case, phiên điều phối phụ viết 06/12) cập nhật dòng geo_i. Mục "Chứng minh kết quả âm" chưa viết.
455. **Viết mục "Chứng minh kết quả âm" và "Hướng có thể ra kết quả dương" trong `docs/geo/GIA_TRI_VI_TRI.md` (06/12 khoảng 10:00; phiên điều phối chạy khi người dùng ngủ).**
   - Toán: f(Z) chỉ dùng vị trí đơn vị ⇒ E[Y | X, Z, f(Z)] = E[Y | X, Z] (chặt) ⇒ mọi mức tăng của ảnh, vector vị trí, OSM, giá nhà nước (tính ở cấp đơn vị) là hiệu ứng mẫu hữu hạn. Chặn trên đo được ở S1: trần cấp đơn vị 0,033–0,036 (AC7); các đặc trưng đã thử lấy ≤ 10% trần. Mô hình co rút: Δ(n) = σ²(k_f − k)/((n + k)(n + k_f)), Δ(0) = ρ²τ².
   - **Ghi rõ lập luận sau khi thấy số:** giải thích geo_d (dạng k/(n + k) nằm ở cấp đơn vị; ở S1 số tin của đơn vị luôn = 0) viết sau khi có số geo_d, chưa kiểm. So cỡ độ lớn ở chia ngẫu nhiên: công thức +0,002, đo +0,005 đến +0,011 → không coi là kiểm chứng.
   - Tra tài liệu (deep-research một lần; ghi chú `docs/geo/tra_cuu/research_notes/`): đọc **trước** khi ghi ước đoán 456–458 và có dùng làm căn cứ (ghi tên bài ở từng điểm). Bỏ bước tác tử viết báo cáo của skill để tiết kiệm hạn mức.
   - Chọn: geo_j, geo_k (khởi chạy bằng tác tử phụ), geo_l (viết giao việc, chờ người dùng).
456. **Giao geo_j (tác tử phụ, runner nền): giá lân cận qua ranh hành chính** (`docs/giao_viec/20261206_geo_j.md`). Phân tích sau, phần CV, không đổi mô hình cuối.
   - Đà Nẵng, nền L3 (OOF `results/geo/a_oof/a0_L3__*.parquet`). J1 = L3 + trung bình ln(giá/m²) của 10 đơn vị gần nhất có tin trong tập huấn luyện của fold (theo tâm đơn vị, trọng số theo số tin) + khoảng cách trung bình tới 10 đơn vị đó. J2 = như J1 nhưng trên phần dư của L0 (L0 cho hàng huấn luyện lấy OOF lồng trong tập huấn luyện). Hàng huấn luyện loại chính nhóm loại trừ của kịch bản (đơn vị ở S1, S3; phường ở S2). Kịch bản S1, S2, S3 10%, S3 2%: 8 phép khai phá, Holm.
   - **Luật chọn biến thể cho kiểm chứng (ghi trước):** biến thể có Δ MdAPE nhỏ hơn ở S2 Đà Nẵng (giá trị điểm); hai biến thể cách nhau < 0,1 điểm % → J1. Không biến thể nào đạt ở S2 hay S3 2% Đà Nẵng → **không chạy kiểm chứng**, báo kết quả âm.
   - Kiểm chứng: TP. HCM, Hà Nội (bộ HF), nền K5 của geo_g, S1 100%, S2, S3 2%: 6 phép, Holm.
   - **Ước đoán (Δ MdAPE biến thể tốt hơn − L3, điểm %):** Đà Nẵng S1 0 đến −0,4 (KTC chứa 0 là khả năng cao, như 7d); S3 10% −0,2 đến −1,0; S3 2% −0,2 đến −2,0; S2 −0,3 đến −1,5 (ΔR² +0,003 đến +0,03). J2 ≥ J1 ở S2, S3 2% (thấp). Kiểm chứng: S2 HCM, HN −0,1 đến −1,0; S3 2% HN −0,3 đến −2,0, HCM −0,1 đến −1,0 (nhỏ hơn Đà Nẵng: mức quận ở thành phố lớn đã mang nhiều, quan sát điểm 452). Tự tin thấp–trung bình. Căn cứ: Bourassa, Cantoni, Hoesli 2007 (kriging thêm trên biến giả khu vực +2,2–2,5 điểm PE10, dữ liệu dày); 7d ở S1 ≈ 0; khoảng cách S2 − S1 của L3 Đà Nẵng 2,5 điểm % là trần thô cho phần "mượn giá hàng xóm" lấy lại được.
   - **Luật đọc:** "giá lân cận qua ranh có giá trị khi thưa" được nói chung nếu ở S2 hoặc S3 2%: Đà Nẵng đạt (Holm 8 phép) và cùng kịch bản đạt ở cả HCM, HN (Holm 6 phép); một thành phố → "đúng 2/3 bộ"; không thành phố nào → chỉ là khám phá Đà Nẵng. "Đạt" = Δ MdAPE < 0 và ΔR² > 0, cả hai KTC 95% (bootstrap 1.000 lần theo nhóm của kịch bản, theo cặp) không chứa 0. S1 chỉ mô tả (đã có 7d).
457. **Giao geo_k (tác tử phụ, runner nền): hiệu chỉnh mức cục bộ ở thành phố mới** (`docs/giao_viec/20261206_geo_k.md`). Phân tích sau.
   - Dùng lại dự đoán thô `results/geo/i_oof/{tp}_T{0..3}.parquet` (không học lại). Mỗi thành phố đích, 20 lần rút như geo_i, n = 200 tin hiệu chỉnh. H0 = trung vị phần dư cả thành phố (= geo_i; phải khớp `i_hieu.csv`). H1 = co rút theo quận: a + n_q/(n_q + k)·TB_q(e), a = trung vị phần dư, e = phần dư − a, k = σ̂²_trong / τ̂²_giữa ước bằng ANOVA một chiều trên chính tin hiệu chỉnh (kẹp [1; 200]). H2 = làm trơn theo khoảng cách (nhân Gauss trên tâm đơn vị, thêm k trọng số ảo về 0; băng thông chọn bằng bỏ-một-ra trong tin hiệu chỉnh, lưới 0,5/1/2/4/8 km). Phụ: n ∈ {50, 100, 500, 1.000}; rút phân tầng theo quận so rút ngẫu nhiên.
   - **Phép chính:** H1 − H0 trên T1 (L0 + OSM), 3 hướng, Holm. Chấm trên tin đích ngoài mẫu hiệu chỉnh; KTC bootstrap 1.000 lần theo nhóm đơn vị cho trung bình 20 lần rút của hiệu theo cặp; báo thêm min–max giữa 20 lần rút.
   - **Ước đoán:** H1 − H0 (T1, n = 200) −0,5 đến −3 điểm %, đạt ≥ 2/3 hướng (trung bình). H2 − H0 −0,5 đến −3,5 (thấp–trung bình). Trên T0 giảm nhiều hơn T1: −1 đến −6 (trung bình). n = 1.000: H1 − H0 −1,5 đến −5. Phân tầng − ngẫu nhiên (H1, n = 200): 0 đến −0,5 (thấp). Căn cứ: 200 tin / 7–30 quận ≈ 7–30 tin mỗi quận; nếu sai lệch mức giữa quận có độ lệch chuẩn 0,10–0,20 (thang log) và phần dư mỗi tin ~0,35 thì k ≈ 3–12, co rút lấy lại 40–90% phương sai sai lệch quận → MdAPE giảm 2–8% tương đối trên nền ~20–30%. Tài liệu: MetaTransfer (2026) thấy lợi ích chuyển giao co lại khi có thêm dữ liệu tại chỗ; không tìm thấy bài so hiệu chỉnh một mức với hiệu chỉnh theo không gian.
   - **Luật đọc:** "với ~200 giao dịch tại chỗ, hiệu chỉnh theo quận tốt hơn một mức chung" nếu phép chính đạt (Δ MdAPE < 0, KTC không chứa 0 sau Holm) ở ≥ 2/3 hướng. H2 chỉ báo cáo, không thay phép chính dù tốt hơn.
458. **geo_l: vi vị trí cấp tin từ chữ số trong văn bản — viết giao việc, CHƯA chạy, chờ người dùng** (`docs/giao_viec/20261206_geo_l.md`).
   - **Ước đoán (ghi trước):** độ phủ cột "khoảng cách vào trong kiệt" 3–10% số tin (thấp). S1 Đà Nẵng, L3 + cột mới − L3: ΔR² +0,001 đến +0,006, Δ MdAPE 0 đến −0,4 điểm % (thấp); trên v8 bằng khoảng một nửa; ≥ 50% mức tăng nằm trong đơn vị (trung bình).
   - **Luật đọc:** "vị trí cấp tin trong văn bản có giá trị" nếu ΔR² KTC không chứa 0 ở S1, lặp ở seed 43/44 và ở ≥ 1 trong HCM/HN; cột có độ đúng < 0,9 trên mẫu gán tay thì bỏ trước khi chấm.
   - Cần người dùng quyết: ai gán ~100 tin; có cho dùng LLM đọc vị trí trong mô tả không.
459. **geo_j xong (06/12 09:50–10:16, runner PID 22236, không bước lỗi) — điều phối đối chiếu `results/geo/j1_hieu.csv`, `j1_chon.json` và tự tính lại J2 − L3 ở S2 từ OOF (MdAPE 15,885 → 15,360%, Δ −0,526 điểm %, ΔR² +0,0026: khớp).** Phân tích sau, phần CV.
   - Kiểm tương đương L3 (S2 fold 0) lệch 4,4e-16 → dùng OOF cũ làm nền. Kiểm rò rỉ: 0 láng giềng cùng nhóm loại trừ trên 3.260 cặp (vét cạn).
   - Đà Nẵng, Δ MdAPE so L3 (điểm %) [KTC], p Holm (8 phép): S2 J1 −0,21 [−0,65; +0,14], J2 −0,53 [−1,18; −0,06] (p 0,062, Holm 0,49; ΔR² +0,0026 [−0,0029; +0,0113]); S3 2% J1 +0,02, J2 −0,06; S3 10% +0,08 / +0,05; S1 +0,06 / +0,10 — mọi KTC ΔR² chứa 0. **0/8 đạt.** Luật chọn ra J2 nhưng không biến thể nào đạt ở S2 hay S3 2% → **không chạy kiểm chứng HCM, HN** (đúng luật 456). Số phép thử: 8.
   - **So ước đoán 456:** S2 Δ MdAPE trong khoảng (−0,53) nhưng không đạt; ΔR² S2 dưới khoảng (+0,0026 < +0,003); S3 2%, S3 10% **sai** (ước −0,2 đến −2,0 / −1,0; thực ≈ 0); S1 ≈ 0 đúng hướng; J2 ≥ J1 đúng. Ước đoán dựa vào Bourassa 2007 (nền OLS + biến giả khu vực) đã **đánh giá cao** phần thêm khi nền là cây có tọa độ + OSM.
   - Đọc (lập luận, viết sau khi có số — ghi rõ): giá láng giềng là một cách ước khác của cùng bề mặt giá mà cây đã học từ tọa độ trong cùng tập huấn luyện, nên khớp mục 3.1–3.2 của `docs/geo/GIA_TRI_VI_TRI.md` (không thêm thông tin, chỉ đổi cách ước). Hướng "mượn giá hàng xóm qua ranh phường" không cho kết quả dương ở Đà Nẵng; ghi là kết quả âm, không làm thêm biến thể.
460. **geo_k xong (06/12 09:45–12:00, runner PID 7404, không bước lỗi; canh gác không phải khởi động lại) — điều phối tự tính lại H1 − H0 (T1, n = 200) bằng code riêng (ANOVA mô-men, không dùng `k*.py`) từ `results/geo/i_oof/`: Δ MdAPE −2,173 / −4,312 / +0,031 điểm %, min–max giữa lần rút và ΔR² khớp `results/geo/k_hieu.csv`.** Phân tích sau, phần CV.
   - Kiểm tương đương H0 với geo_i: 15/15 số MdAPE mỗi thành phố, lệch ≤ 7e-15 → chạy phần chính.
   - **Phép chính** (H1 − H0, T1 = đặc điểm + OSM, n = 200, Holm 3): Đà Nẵng −2,17 [−3,09; −1,29] (MdAPE 25,82 → 23,65%), TP. HCM −4,31 [−5,16; −3,59] (26,89 → 22,57%), cả hai p Holm < 0,006, âm ở 20/20 lần rút; Hà Nội +0,03 [−0,30; +0,38], p Holm 0,90, âm 10/20 (ΔR² vẫn +0,047). **Đạt 2/3 → theo luật 457: "với ~200 tin có giá tại chỗ, hiệu chỉnh theo quận tốt hơn một mức chung"**; ghi kèm: Hà Nội không được lợi về MdAPE.
   - Phụ (chỉ báo cáo): H2 − H0 (T1) −3,02 / −3,65 / −0,33. Đường cong n: H0 phẳng từ 50 tin; n = 1.000 H1 − H0 −2,66 / −5,33 / −0,68; Hà Nội n = 50 H1 xấu đi +0,49. Cách tốt nhất ở 1.000 tin vẫn kém mô hình đặc điểm + OSM học trong thành phố (S2) 4,4 / 3,4 / 8,3 điểm %. Rút phân tầng theo quận − rút ngẫu nhiên (H1, n = 200): −0,10 / +0,18 / +0,14; khoảng chứa 0 khi tính cả biến động giữa lần rút (`src/geo/k3_kiem_them.py`, tác tử viết thêm, không đổi phép chính) → "không tốt hơn". Số phép thử: 3 chính + 54 phụ = 57.
   - **So ước đoán 457 (không sửa):** số hướng đạt (≥ 2/3) **đúng**. Khoảng −0,5 đến −3: đúng ở Đà Nẵng; TP. HCM giảm nhiều hơn; Hà Nội không giảm. H2 −0,5 đến −3,5: Đà Nẵng trong khoảng; TP. HCM (−3,65), Hà Nội (−0,33) lệch nhẹ ra ngoài. "T0 giảm nhiều hơn T1": **sai** ở 2/3 (Đà Nẵng −2,79 so −2,17 đúng; TP. HCM −3,38 so −4,31; Hà Nội +0,78). n = 1.000 −1,5 đến −5: Đà Nẵng đúng, TP. HCM −5,33 lệch nhẹ, Hà Nội −0,68 ngoài khoảng. Phân tầng 0 đến −0,5: Đà Nẵng đúng, hai thành phố kia dương nhẹ. Căn cứ k ≈ 3–12: đo được k trung vị 5,2 / 2,1 / 3,6.
   - Đọc (lập luận, viết sau khi có số — ghi rõ): hướng mới đầu tiên của mục "Hướng có thể ra kết quả dương" (`docs/geo/GIA_TRI_VI_TRI.md`) cho kết quả dương. Khớp mục 3.3–3.4 của file đó: thông tin thêm là giá tại chỗ của thành phố đích (không phải hàm của tọa độ); vị trí (quận, khoảng cách) chỉ dùng để gom các tin hiệu chỉnh. Hà Nội: R² tăng nhưng MdAPE không → hiệu chỉnh sửa tin lệch xa, không kéo phần giữa; lý do **chưa kiểm** (giả thuyết của tác tử: độ tản trong quận lớn nhất, 30 quận / 200 tin). Không làm biến thể mới khi chưa ghi ước đoán.
   - Cần người dùng quyết: có đưa vào bảng Use case ("vào tỉnh mới: ~50 tin đặt mức chung, ~200 tin hiệu chỉnh theo quận, ≥ 1.000 tin nên học tại chỗ") không; có giao phân rã Hà Nội theo quận (ghi ước đoán trước) không.

461. **Điều phối kiểm độc lập phiên khai phá 06/12 (điểm 455–460), khoảng 13:40.**
   - Thứ tự: theo nhật ký phiên, điểm 456–457 ghi lúc 09:34, tác tử khởi chạy j0/k0 lúc 09:38, runner bắt đầu 09:45/09:50 → ước đoán ghi trước khi chạy: đạt.
   - Toán mục 3 `docs/geo/GIA_TRI_VI_TRI.md`: thử lại Δ(n) = σ²(k_f − k)/((n + k)(n + k_f)), Δ(0) = ρ²τ², Δ/V = ρ²k_f/(n + k_f), xấp xỉ n lớn, và số Đà Nẵng (τ² 0,081; k 1,52; k_f 3,42; ρ² 0,56): đúng. Mức "chặt/lập luận" ghi đúng; trích Ben-David và cs. 2010 (Machine Learning 79) có thật, phát biểu dạng gọn.
   - geo_k tính lại bằng code riêng của điều phối (seed 2026, 20 lần rút, ANOVA mô-men tự viết, nối quận từ `results/geo/i_dl_*.parquet`): H1 − H0 (T1, n = 200) Đà Nẵng −2,27 (min–max −2,87; −1,59; âm 20/20), TP. HCM −4,19 (−5,16; −3,02; 20/20), Hà Nội −0,28 (−0,65; +0,69; 17/20). Đà Nẵng, TP. HCM lặp lại; Hà Nội phụ thuộc lần rút → ghi "không rõ", không ghi "không giảm" hay "giảm".
   - geo_j: `j1_hieu.csv` 0/8 đạt, khớp báo cáo; trạng thái j, k `xong`.
   - **Sửa cách nói (giới hạn):** câu "từ ~1.000 tin nên học tại chỗ" chưa có căn cứ — tham chiếu S2 là mô hình học trên **toàn bộ** phần CV thành phố (hàng chục nghìn tin), không phải mô hình học trên 1.000 tin. Chỉ được nói: "hiệu chỉnh 1.000 tin vẫn kém mô hình học đủ dữ liệu tại chỗ 3,4–8,3 điểm %"; điểm cắt cần phép riêng (học tại chỗ với n tin).

462. **Giao geo_m (tab code, high): ở thành phố mới, cần bao nhiêu giao dịch tại chỗ thì tự học tốt hơn mượn mô hình** (`docs/giao_viec/20261206_geo_m.md`). Phân tích sau, phần CV, không đổi mô hình cuối. Lý do: sửa câu chưa có căn cứ "từ ~1.000 tin nên học tại chỗ" (điểm 461).
   - Mỗi thành phố đích, rút ngẫu nhiên n ∈ {200, 500, 1.000, 2.000, 5.000, 20.000} tin (seed 42; 10 lần rút với n ≤ 2.000, 5 lần với 5.000, 3 lần với 20.000). Ba cách, cùng n tin:
     A = mượn: dự đoán T1 của geo_i (`results/geo/i_oof/{tp}_T1.parquet`) + hiệu chỉnh H1 theo quận của geo_k trên n tin.
     B = tự học: LightGBM chỉ trên n tin, đặc trưng T1 của geo_i + tọa độ đơn vị (x, y trong thành phố) + mức giá khu vực (quận → phường → đơn vị, co về cấp trên, tính lồng trong n tin).
     C = mượn rồi học thêm: như B, thêm điểm xuất phát (init_score) = dự đoán T1 thô + trung vị phần dư trên n tin.
     Số vòng LightGBM của B, C chọn bằng CV 5 fold trong chính n tin (dừng sớm); không nhìn tập chấm.
   - Chấm trên tin đích ngoài mẫu, **bỏ tin có thể là đăng lại** của một tin trong mẫu (cùng đơn vị, cùng diện tích, số tầng, số phòng ngủ — không dùng giá để xác định). Báo thêm phần chấm đủ và phần "đơn vị chưa có trong mẫu".
   - **Ước đoán (MdAPE, điểm %):**
     A theo geo_k: Đà Nẵng ~23–24, TP. HCM ~21,5–22,5, Hà Nội ~27, gần phẳng theo n.
     B: n = 200: Đà Nẵng 26–34, TP. HCM 24–30, Hà Nội 24–30; n = 1.000: 20–25 cả ba; n = 20.000: 13–18.
     Điểm cắt n* (n nhỏ nhất mà B tốt hơn A): Đà Nẵng, TP. HCM trong (1.000; 5.000]; Hà Nội ≤ 1.000 vì mượn ở Hà Nội kém (tự tin thấp–trung bình).
     C − tốt nhất(A, B): −1 đến −4 ở n ≤ 1.000 (trung bình); ở n = 20.000 từ −0,5 đến +0,3.
   - Căn cứ: geo_k (A phẳng từ 200 tin), tham chiếu học trong thành phố đủ dữ liệu ở S2 15,9 / 17,5 / 17,9; mô hình cây trên vài trăm hàng thường kém hơn một mô hình mượn có hiệu chỉnh mức.
   - **Luật đọc:**
     (1) "Mượn rồi học thêm tốt hơn cả hai khi ít giao dịch": C − tốt nhất(A, B) < 0, KTC 95% không chứa 0 sau Holm (6 phép: 3 thành phố × n ∈ {200; 1.000}), ở ≥ 2/3 thành phố cùng mức n.
     (2) Điểm cắt n*: chỉ mô tả, với KTC từng n. Không chọn lại lưới n sau khi thấy số.
     (3) Câu trong Use case thay bằng số đo được; không đạt (1) thì ghi "học thêm không hơn".

463. **Không giao "vi vị trí từng căn từ tọa độ chính xác (Kaggle)" (điều phối đề xuất ở lượt trước, rút lại).** Kiểm lại trong kho: đã làm ở kg3/kg6 và geo_c — 4 cột vi mô (`gan_hem`, `kc_khong_hem_m`, `kc_duong_lon_m`, `cap_khong_hem`) cho +0,016 R², còn 79% ở sai số 50 m (`docs/giao_viec/geo_c_ket_qua.md`); tọa độ Kaggle chưa xác nhận là tọa độ từng căn (`results/kaggle/BAO_CAO_KG.md` Phần 1). Làm thêm cột vi mô trên 8,5 nghìn tin: kỳ vọng nhỏ, KTC rộng, không đáng trước 08/12. Chỉ giao geo_m.

464. **geo_m xong (06/12 13:53–14:50, 144/144 lần rút, không bước lỗi) — điều phối kiểm `results/geo/m_bang.csv`, `m_diem_cat.csv` và tự học lại cách B bằng code riêng.** Phân tích sau, phần CV.
   - Kiểm tương đương A với geo_k: 12/12 mỗi thành phố, trung bình lệch ≤ 0,05 điểm %.
   - MdAPE (%), A mượn + hiệu chỉnh theo quận / B tự học / C mượn rồi học thêm:
     n = 200: Đà Nẵng 23,70 / 22,18 / 21,29; TP. HCM 22,52 / 26,66 / 22,92; Hà Nội 27,59 / 25,90 / 23,44.
     n = 1.000: 23,25 / 16,84 / 17,17; 21,43 / 20,86 / 20,52; 27,09 / 20,08 / 20,34.
     n = 20.000: 23,79 / 12,80 / 12,94; 21,37 / 16,92 / 17,19; 26,79 / 16,69 / 17,09.
     Điểm cắt n* (B tốt hơn A, KTC không chứa 0): Đà Nẵng ≤ 200, TP. HCM 1.000, Hà Nội ≤ 200.
   - Phép chính (C − tốt nhất(A, B), Holm 6): KTC không chứa 0 ở cả 6 nhưng **chiều lẫn lộn**. C tốt hơn ở Đà Nẵng 200 (−0,89), Hà Nội 200 (−2,47), TP. HCM 1.000 (−0,35); kém ở Đà Nẵng, Hà Nội 1.000 (+0,26 đến +0,39) và TP. HCM 200 (kém A). → Luật 462 (1): **đạt ở n = 200** (2/3 thành phố: Đà Nẵng, Hà Nội; TP. HCM C kém A), **không đạt ở n = 1.000** (1/3). Ghi: "mượn rồi học thêm có lợi khi rất ít tin (~200) ở 2/3 thành phố, −0,9 đến −2,5 điểm %; hết lợi từ ~1.000 tin".
   - Rò rỉ qua tin đăng lại: đã bỏ khoảng 650 tin khi n = 200 ở Đà Nẵng. Riêng tin thuộc đơn vị chưa có trong mẫu: B 22,10 so với A 23,08 → lợi thế không đến từ đăng lại.
   - **Điều phối tự học lại B** (LightGBM tham số khác, 300 vòng, không mã hóa mức giá, 5 lần rút, seed 7), n = 200: Đà Nẵng 20,41% (đơn vị mới 20,28), Hà Nội 20,78% (21,49) → B còn tốt hơn số của tab; kết luận "tự học thắng mượn từ ~200 tin" ở Đà Nẵng, Hà Nội bền với cách cài đặt. TP. HCM chưa tự kiểm.
   - Duyệt hai ca biên của tab: fold trong chia theo khóa đăng lại (khớp tình huống chấm: tin cùng đơn vị với mẫu được dùng mức giá đơn vị); trần 2.000 vòng chạm 1/1.440 fold, bỏ qua được.
   - **So ước đoán 462:** A đúng; B **mạnh hơn ước đoán nhiều** (n = 200 ước 24–34, thực 22,2 / 26,7 / 25,9; n = 1.000 ước 20–25, Đà Nẵng 16,8 ngoài khoảng); n* Đà Nẵng ước (1.000; 5.000], thực ≤ 200 — **sai**; TP. HCM 1.000 nằm sát biên dưới (ước (1.000; 5.000], biên mở → sai sát biên); Hà Nội ≤ 1.000 đúng. C − tốt nhất ước −1 đến −4, thực −2,47 đến +0,39 — sai phần lớn. Ước đoán đánh giá thấp sức của đặc trưng đặc điểm + OSM + tọa độ khi mẫu rải đều khắp thành phố.
   - **Giới hạn (ghi rõ):** mẫu rút ngẫu nhiên khắp thành phố → lạc quan so với thực tế (dữ liệu đầu tiên ở thành phố mới thường dồn vào vài quận). Chưa đo kịch bản mẫu dồn.
   - **Hệ quả cho Use case (thay câu "từ ~1.000 tin nên học tại chỗ"):** 0 tin → mượn mô hình + OSM (geo_i); vài chục đến ~200 tin → mượn rồi học thêm (tốt nhất ở 2/3 thành phố) hoặc mượn + hiệu chỉnh theo quận; từ ~200 tin (Đà Nẵng, Hà Nội) đến ~1.000 tin (TP. HCM) rải đều → tự học tại chỗ tốt hơn. Giá trị của geo_k vì vậy hẹp lại: chỉ cho giai đoạn rất ít giao dịch. Số phép thử: 6 chính + phụ mô tả.

465. **Slide 08/12: chốt câu chuyện theo tin nhắn mentor (05/12, người dùng gửi ảnh 06/12) + giao geo_n (phép đo, không phải phép thử).**
   - Mentor: phần của thực tập sinh là **thử nghiệm ảnh vệ tinh / đặc trưng không gian địa lý mới**, không phải đặc trưng phổ biến; bộ dữ liệu tùy chọn (chung cư/nhà đất); **mục đích không phải chỉ số tốt nhất mà xem đặc trưng mới có dùng được không**; căn hộ V chỉ là ý phụ. Slide: chính ~5–7 trang (nhiều hơn được) sao cho người nghe hiểu mục tiêu cuối, không lan man, rẽ nhánh, có đúc kết; thử trình bày cho bạn bè trong 10 phút. Phụ lục không cần chữ, chỉ hình/ghi chú cho câu người nghe có thể hỏi.
   - Người nghe: mentor (khoa học dữ liệu, thị giác máy tính) + giám đốc dữ liệu (bất động sản). Người dùng: giữ tên đề tài đã đăng ký; **không đưa MdAPE của v8 lên trang chính** (mô hình là công cụ kiểm giả thuyết); không dùng R² trên trang chính — dùng MdAPE, PPE10, tiền.
   - geo_n (`docs/giao_viec/20261206_geo_n.md`): tính lại sai số theo tiền và bảng nguồn × tình huống từ dự đoán ngoài fold/bảng đã có, không học mô hình mới; ô thiếu ghi "chưa đo". Không có ước đoán (phép đo).

466. **Kiểm geo_n (06/12 tối): số khớp; tiền Đà Nẵng tự tính lại khớp tuyệt đối (giá cả căn trung vị 9,64 tỷ; sai số tiền S1 L1 → L3: 1.534 → 1.234 triệu; S2: 2.949 → 1.432 triệu; PPE10 S2 18,3% → 33,5%).** Ba chỗ phải sửa trước khi lên slide:
   - (1) Hình nguồn tô màu lệch bảng: ba ô bảng ghi "giúp" (OSM thêm vào tọa độ S1 −1,13; giá nhà nước thêm vào S1 −0,21; tọa độ thêm vào S2 −0,26) nhưng tô xám; "giá đơn vị lân cận S2" tô xanh theo KTC thô trong khi geo_j sau Holm không đạt (p 0,49). → Tô theo luật của thí nghiệm gốc (Holm/lặp seed), ghi luật ở chân hình.
   - (2) "Đủ lịch sử giá" (S1) thực là "đường chưa có tin, phường đã có". Thiếu tình huống "đường đã có giao dịch" (chia ngẫu nhiên) — trường hợp phổ biến của dữ liệu công ty. Giao bổ sung geo_n: L1, L3 (V6_PARAMS, như A0) ở chia ngẫu nhiên KFold 5, seed 42, Đà Nẵng (bắt buộc), TP. HCM, Hà Nội nếu còn thời gian; ưu tiên dùng dự đoán ngoài fold đã có nếu tồn tại cùng cấu hình.
   - (3) Đường cong 4 bộ theo MdAPE không đơn điệu (Đà Nẵng −3,6/−2,6/−2,9/−4,1; TP. HCM HF ≈ 0) → slide không nói "càng thưa càng có ích"; thông điệp chính: "có ích nhiều nhất ở khu chưa có giao dịch".
   - **Ước đoán (chia ngẫu nhiên, Đà Nẵng, L3 − L1):** Δ MdAPE −0,3 đến −1,5 điểm % (−30 đến −150 triệu/căn), PPE10 +0,5 đến +3 điểm %; MdAPE L1 11–14%. Căn cứ: ΔR² +0,005 đến +0,011 ở chia ngẫu nhiên tuần 2–3; S1 −3,5 điểm %. Tự tin trung bình. Luật đọc: KTC bootstrap theo nhóm đơn vị; "gần như không thêm" nếu |Δ| < 1 điểm % hoặc KTC chứa 0.

467. **Kiểm bổ sung geo_n + chốt cách nói cho slide + giao geo_o (khoảng giá cho sàng lọc) (06/12 tối).**
   - Màu hình nguồn: lỗi là màu xanh nhạt gần xám (tab đo pixel), đã sửa; luật tô mới theo luật giữ của thí nghiệm gốc — duyệt. Tình huống "đường đã có giao dịch" (fold_ngau_nhien, chia theo nhóm BĐS, duyệt): Đà Nẵng 11,29 → 10,11% (−1,18 [−1,32; −1,04], −110 triệu/căn, PPE10 +4,2); TP. HCM −0,21; Hà Nội −0,19. So ước đoán 466: Đà Nẵng trong khoảng (PPE10 vượt); TP. HCM, Hà Nội "gần như không thêm".
   - **Khu mới (S2) — phát hiện đổi câu chuyện:** −15,1 điểm % chỉ ở Đà Nẵng. TP. HCM, Hà Nội (HF) K3 − K1 ở S2 chỉ −0,82 [−1,46; −0,34] và −1,17 [−1,73; −0,67]. Lý do (đọc từ số, không phải ước đoán trước): ở S2 mức giá khu vực lùi về quận; Đà Nẵng ít quận nên mức quận gần vô dụng (K1 R² 0,34 ≈ L0 0,39), TP. HCM, Hà Nội mức quận vẫn tốt. → Thông điệp đúng: **"tọa độ + bản đồ thay được lịch sử giá đang thiếu; thêm nhiều khi lịch sử giá gần nhất còn dùng được là thô, thêm ít khi đã có"**, không nói "ở khu mới giảm một nửa" như quy luật chung.
   - Holm ở S2 Đà Nẵng (47 phường; geo_a p Holm 0,25–0,51): dùng luật lặp lại — L3 − L1 ở S2 dương ở cả 3 cách chia phường (geo_h H1: ΔR² 0,468 / 0,667 / 0,520). Trên slide ghi "lặp lại ở 3 cách chia phường; KTC rộng do 47 phường", không ghi "qua Holm".
   - **Văn bản có phải ảnh hưởng của vị trí không (trả lời người dùng):** chỉ một phần. geo_h H2 (chọn cụm lồng): đứng riêng, nhóm tên địa danh 32%, nhóm vi vị trí ("kiệt", "mặt tiền", "ô tô") 25% mức tăng văn bản; phần riêng (bỏ nhóm thì mất) chỉ 17%/12% (địa danh, S1/S2) và 3–5% (vi vị trí). Mức tăng nằm chủ yếu giữa đơn vị (67–76%); vi vị trí không giúp phân biệt căn trong cùng đơn vị (phần trong 3%, KTC chứa 0) — có thể vì cờ kiệt/độ rộng đường đã có trong đặc điểm BĐS. Giả thuyết "văn bản giúp vì mang vị trí" **không được chứng minh**; phần lớn mức tăng đến từ nhóm khác (cấu trúc, pháp lý, tình trạng, tiếp thị).
   - **geo_o (phép đo, `docs/giao_viec/20261206_geo_o.md`):** khoảng giá 80% (phân vị phần dư ngoài fold, tính chéo giữa fold) và độ đúng xếp hạng đơn vị theo giá, theo tình huống × (L1, L3), Đà Nẵng bắt buộc, TP. HCM, Hà Nội ở S2 và chia ngẫu nhiên. Ca dùng: thẩm định sơ bộ, chọn khu khảo sát, tỉnh mới (không dùng ca "rao lệch giá").
   - **Ước đoán geo_o (Đà Nẵng, tự tin thấp–trung bình):** độ phủ thật 77–83% mọi ô. Độ rộng khoảng 80% (tính theo % giá dự đoán, từ cận dưới đến cận trên): chia ngẫu nhiên L3 30–45%; S1 L3 35–55%; S2 L1 80–140%, S2 L3 40–70%. Spearman xếp hạng đơn vị (≥ 3 tin): chia ngẫu nhiên L3 0,90–0,96; S2 L1 0,40–0,70; S2 L3 0,75–0,90. TP. HCM, Hà Nội S2: L3 − L1 thu hẹp khoảng ≤ 10 điểm %. Luật đọc: mô tả, KTC bootstrap theo nhóm của tình huống; câu "đủ để sàng lọc" chỉ dùng nếu Spearman S2 L3 ≥ 0,8 (ngưỡng chốt trước).

468. **Đính chính lời điều phối (06/12, trong trao đổi với người dùng):** câu "25% mức tăng văn bản thuộc nhóm vị trí cụ thể từng căn, là bằng chứng phần sai số còn lại nằm ở thông tin từng căn" là **sai suy luận**. Số 25% đúng (geo_h H2, "chỉ vi_mo" đứng riêng), nhưng: phần riêng chỉ 3–5%; mức tăng của nhóm này nằm giữa đơn vị (phần trong đơn vị 3%, KTC chứa 0) → không chứng minh văn bản bắt được thông tin cấp căn. Kết quả "sai số còn lại nằm trong đơn vị" dựa vào: phân rã sai số (trần giữa đơn vị 0,033–0,036 so với trong đơn vị 0,12), chênh kiệt/mặt tiền trong cùng đơn vị (~37%, mô tả), bộ Kaggle tọa độ từng tin (+0,016 R², −1,60 điểm %). v8 không dùng làm bằng chứng cho ý này.

469. **geo_o xong — điều phối kiểm (06/12 tối).** Phép đo, không học mô hình mới; đầu vào khớp `n_bang_slide.csv` (lệch 0).
   - Điều phối tự tính lại Spearman cấp đơn vị (≥ 3 tin) ở S2 Đà Nẵng từ `a_oof`: L1 0,615 → L3 0,932 (tab 0,614 → 0,933 [0,893; 0,946]); nhóm 20% đắt nhất đoán đúng 43% → 78% (tab 42% → 79%); khoảng 80% (không tính chéo) L3 7,1–13,8 tỷ, khớp. **Ngưỡng chốt trước (Spearman S2 L3 ≥ 0,8) đạt, cả cận dưới KTC** → được nói "đủ để sàng lọc / xếp hạng khu".
   - Đà Nẵng, căn 9,6 tỷ, khoảng 80%: đơn vị đã có giao dịch L1 7,5–12,3 / L3 7,7–12,1 tỷ (Spearman 0,977 → 0,983); khu mới L1 5,5–26,2 tỷ (phủ 74%) / L3 7,1–13,8 tỷ (Spearman 0,614 → 0,933). TP. HCM, Hà Nội khu mới: Spearman K1 đã 0,90 / 0,94.
   - **So ước đoán 467:** độ phủ trong khoảng trừ S2 L1 (74,2%); độ rộng **sai** cả 4 (thực gấp 1,3–2,2 cận trên; điều phối hình dung độ rộng như "± nửa"); Spearman tốt hơn ước đoán (S2 L3 0,93 so 0,75–0,90; S2 L1 0,61 trong khoảng).
   - Duyệt: hình xếp hạng TP. HCM, Hà Nội dùng K5 (cùng định nghĩa L3 = mức giá khu vực + tọa độ + OSM) → slide dùng K5 − K1 cho thống nhất (S2: TP. HCM 18,89 → 17,53%, Hà Nội 19,38 → 17,91%). Không đưa độ đúng nhóm 20% cấp phường (47 phường). Nhãn tình huống theo thuật ngữ "đơn vị": "Đơn vị đã có giao dịch"; "Đơn vị mới, phường đã có giao dịch"; "Còn 10% / 2% lịch sử giá"; "Phường mới chưa có giao dịch".
   - Số phép đo (không phải phép thử): geo_n, geo_o.

470. **Đổi trục câu chuyện slide (06/12 khuya): kết quả dương chính = pipeline vị trí cấp từng căn (bộ TP. HCM có tọa độ từng tin, kg6/kg7/geo_c), đã có trên tập kiểm tra cuối.** Người dùng: 08/12 là buổi cuối, cần kết quả dương; giảm MdAPE không phải mục tiêu, mà là thước đo của phân tích vị trí.
   - Số đã có, không chạy mới:
     - CV (geo_c C1, R = 0): chỉ vị trí cấp đơn vị (U) 24,37% → tọa độ căn + 28 cột OSM tại căn + 4 đặc trưng vi mô hẻm (E+) 21,67%; so E_xáo −2,65 [−3,41; −1,97]; họ có tự khai vị trí (B+D) 21,61 → 20,09.
     - **Tập kiểm tra cuối (kg7, mở một lần 29/11, mô hình chốt trước):** (B,U) 24,00% → (B,E+) 21,69% (−2,31 điểm %), PPE10 22,8 → 25,4%, R² 0,849 → 0,879; (B+D,U) 22,48 → (B+D,E+) 20,27%.
     - Lệch tọa độ 25 m: 21,64% (giữ gần trọn); 50 m: 22,40%.
   - Tự nhận của điều phối: slide v7 dựng quanh trục cấp đơn vị (âm), để kết quả cấp căn ở phụ lục — sai trọng tâm. Trục mới: cấp đơn vị đã chạm trần (chứng minh + đo) → giá trị còn lại ở cấp căn → pipeline cấp căn giảm thêm sai số, xác nhận trên tập kiểm tra cuối.
   - A hay B (câu hỏi người dùng): B ở cấp đơn vị (có trần đo được và chứng minh); A ở cấp căn (mới có một bộ 8.553 + 1.920 tin; chưa thử trên bộ chính vì thiếu tọa độ từng tin).
   - Giới hạn ghi trên slide: một thành phố, ~1 tháng tin (08–09/2025), tọa độ do người đăng ghim, một lần chia (CV), tập kiểm tra cuối 1.920 tin.
   - Giao `docs/giao_viec/20261206_slide_v7_2.md` (dựng lại slide, tính tiền từ số có sẵn). Không chạy thử nghiệm mới trước 08/12; tùy chọn: đếm độ phủ số nhà/số kiệt trong mô tả bộ chính (chỉ đếm, cho mục đề xuất).

471. **geo_q: mở rộng pipeline vị trí cấp căn ra toàn bộ tin có tọa độ của bộ Kaggle + tập kiểm tra cuối mới + khai phá đặc trưng cấp căn (06/12 khuya).** Người dùng nhắc: bộ Kaggle có 236.226 tin, ~70 nghìn có tọa độ nhiều tỉnh; trước chỉ dùng TP. HCM cũ (10.473 tin). Điều phối đếm lại (06/12): TP. HCM mới 21.698 tin có tọa độ (10.500 ngoài TP. HCM cũ bị bỏ ở phễu kg0), Bình Dương 7.777, Đồng Nai 6.233, Đắk Lắk 5.543, Hà Nội 4.813, Lâm Đồng 3.186, Bình Phước 2.822, Bà Rịa – Vũng Tàu 2.786, Khánh Hòa 2.773, Tây Ninh 2.483…; tin cào 09/2025. Bộ chính Đà Nẵng: địa chỉ dạng "K a/b" chỉ 0,4% tin, "a/b" ~5%, số nhà 0,6% → không định vị được từng căn trên bộ chính.
   - **Thiết kế:**
     - Phát triển = TP. HCM cũ (đã dùng, gồm cả tập kiểm tra cuối cũ) + 80% đơn vị vùng mới.
     - **Tập kiểm tra cuối mới = 20% đơn vị của vùng mới** (ngoài TP. HCM cũ), phân tầng theo tỉnh, seed 42; ghi id + md5 và commit TRƯỚC mọi mô hình; chấm một lần ở pha 3.
     - Pha 1: phễu, OSM, đặc trưng như kg3/kg5, U so E+ ở CV theo tỉnh.
     - Pha 2: khai phá 4 họ cấp căn (đồ thị hẻm bằng networkx; giá căn lân cận theo bán kính trong tập huấn luyện; OSM nhiều bán kính tại căn; công trình tại điểm) trên CV, Holm theo họ, fold seed 42 và 43.
     - Pha 3: một lần trên tập kiểm tra cuối mới cho U, E+, E++ (E++ = E+ + các họ qua luật pha 2, chọn tự động theo luật ghi ở đây).
   - **Ước đoán:**
     - Phễu: tin đất/nhà riêng, bán, có tọa độ hợp lệ ngoài TP. HCM cũ 25–45 nghìn; tổng phát triển + kiểm tra 35–55 nghìn.
     - Pha 1 (CV gộp, họ B): E+ − U Δ MdAPE −1,5 đến −3,5 điểm %, KTC không chứa 0; ≥ 70% tỉnh có ≥ 2.000 tin cho ước lượng điểm âm. Tự tin trung bình (tọa độ các tỉnh có thể kém hơn TP. HCM).
     - Pha 2: E++ − E+ −0,3 đến −1,5 điểm %; khả năng ≥ 1 họ qua luật ~50%. Họ giá căn lân cận khả năng cao nhất; công trình tại điểm thấp nhất (độ phủ OSM).
     - Pha 3: E+ − U −1,0 đến −3,5, KTC không chứa 0 (tự tin trung bình–cao); E++ − E+ 0 đến −1,5 (thấp).
   - **Luật:**
     - Họ được đưa vào E++ nếu Δ MdAPE < 0 và ΔR² > 0, KTC 95% (bootstrap theo đơn vị) không chứa 0, qua Holm (4 họ) ở fold seed 42 và cùng dấu ở seed 43.
     - Câu "pipeline vị trí cấp căn giảm sai số" dùng trên slide nếu pha 3 E+ − U có KTC không chứa 0.
     - E++ chỉ lên slide nếu pha 3 E++ − E+ có KTC không chứa 0; không thì ghi "khai phá, chưa xác nhận".

472. **geo_q bổ sung (người dùng hỏi "4 họ có ít không"): thêm 4 họ cấp căn, ghi trước khi chạy.**
   - Họ 5: khoảng cách theo mạng đường (networkx, đa nguồn Dijkstra) tới chợ/siêu thị, trường, bệnh viện, trung tâm tỉnh.
   - Họ 6: độ trung tâm mạng đường quanh căn (closeness/betweenness xấp xỉ bằng lấy mẫu, bán kính 500 m và 1.000 m, kiểu space syntax).
   - Họ 7: lô góc/giao lộ từ hình học (khoảng cách tới giao lộ gần nhất, số đường có tên trong 15 m).
   - Họ 8: yếu tố bất lợi trong 300 m (đường sắt, landuse công nghiệp, nghĩa trang, đường cao tốc/trunk, kênh rạch).
   - **Ước đoán (Δ MdAPE so E+, điểm %):** họ 5: −0,1 đến −0,6; họ 6: −0,2 đến −0,8; họ 7: −0,1 đến −0,5; họ 8: 0 đến −0,4. E++ − E+ (8 họ) −0,5 đến −2,0; khả năng ≥ 1 họ qua luật ~60%. Tự tin thấp.
   - **Luật (sửa điểm 471):**
     - Holm trên 8 họ.
     - Thứ tự chạy: họ 1–4 rồi 5–8.
     - **Hạn 09:00 07/12:** họ chưa xong cả seed 42 và 43 thì loại khỏi E++ (ghi "chưa kịp"), rồi chạy Q3.
     - Luật chọn khác giữ như điểm 471.

473. **geo_q: mở rộng khai phá thành 45 ý cấp căn theo 3 tầng (người dùng: "50 ý lọc còn 41, còn 10 mới ra v8"); thay phần Q2 của điểm 471–472.** Danh sách `docs/geo/Q_DANH_SACH_Y.md`.
   - Thiết kế:
     - tầng 1 sàng ở fold seed 42 (Δ MdAPE ≤ −0,05 và ΔR² > 0);
     - tầng 2 kiểm theo nhóm ở fold seed 43 (lần chia khác, giảm lạc quan do chọn), Holm, nhóm đạt vào E++;
     - tầng 3 = Q3, chấm một lần trên tập kiểm tra cuối mới (bảo vệ chính chống lạc quan do chọn);
     - hạn 09:00 07/12.
   - **Ước đoán:**
     - tầng 1 qua 8–20/45 ý (nhóm F, A nhiều nhất; E ít nhất);
     - tầng 2 có ≥ 1 nhóm đạt: ~65%;
     - E++ − E+ ở CV −0,5 đến −2,5 điểm %;
     - ở tập kiểm tra mới bằng 50–100% mức CV (lạc quan do chọn).
     - Tự tin thấp.
   - Luật lên slide giữ như điểm 471: E+ − U và E++ − E+ phải có KTC không chứa 0 trên tập kiểm tra cuối mới.

474. **geo_q tầng 1: thêm 5 ý giả làm đối chứng nhiễu** (2 cột ngẫu nhiên; F3, A1, G2 xáo giữa các tin). Người dùng hỏi có cắt quy mô để lọc nhanh không → không cắt dữ liệu (hiệu ứng 0,1–0,5 điểm % dễ bị nhiễu che nếu ít tin); chi phí chính ở tính đặc trưng, đã có luật bỏ ý quá 60 phút/tỉnh. **Ước đoán:** 0–1/5 ý giả qua ngưỡng −0,05; nếu ≥ 2/5 qua thì coi tầng 1 nhiễu, ý thật cần vượt ý giả tốt nhất mới đáng đọc (chỉ diễn giải, không đổi luật tầng 2–3).

475. **geo_q xong (06/12 23:08–23:40; runner PID 11144) — điều phối kiểm độc lập (07/12 ~00:00).** Phân tích sau với phần phát triển; **tập kiểm tra cuối mới độc lập.**
   - Thứ tự: khóa tập kiểm tra mới commit `4eb1ff8` 23:15:55 (md5 9650a1f6…); mô hình đầu tiên 23:16 (file q1_*), giờ chấm Q3 ghi 23:34:54 trước khi dự đoán → đạt.
   - Phễu: 236.226 → 44.407 tin, 18 vùng (tỉnh cũ); phát triển 38.480 tin (gồm TP. HCM cũ 10.473), tập kiểm tra mới 5.927 tin / 1.437 đơn vị ngoài TP. HCM cũ. Kiểm khớp geo_c: lệch ≤ 0,27 điểm %.
   - Q1 (CV gộp, họ B): E+ − U −4,18 [−4,89; −3,54] điểm %; TP. HCM cũ −2,04, ngoài −5,00; 6/6 vùng ≥ 2.000 tin âm, KTC không chứa 0.
   - Q2: tầng 1 qua 40/45 ý thật, 1/5 ý giả (ngưỡng −0,05 quá lỏng, đúng như ý giả cảnh báo; tầng 2 làm phần lọc). Tầng 2 (fold seed 43, Holm 7 nhóm) đạt G (OSM nhiều bán kính), E (môi trường), C (độ trung tâm mạng đường) → E++ (24 cột, không dùng giá). Luật đọc của tab: KTC của cả Δ MdAPE và ΔR² không chứa 0 (cài trước khi chạy) — **điều phối duyệt giữ cách đọc chặt**; nhóm F (giá lân cận) đạt theo MdAPE nhưng không theo ΔR² → ghi "khai phá, chưa đạt", không thêm vào E++.
   - Sự cố: A8 lỗi kiểu cột, sửa và chạy lại sau khi thấy bảng tầng 2 (luật, ý, ngưỡng không đổi; E++ không đổi) — chấp nhận, ghi giới hạn. Q3 lỗi ở bước tính chỉ số sau khi đã ghi dự đoán; chỉ số tính từ đúng dự đoán đó.
   - **Q3, tập kiểm tra cuối mới (một lần), họ B:** MdAPE U 31,61% → E+ 26,99% → E++ 25,76%. E+ − U −4,62 [−6,19; −3,14] (~166 triệu/căn); E++ − E+ −1,23 [−2,29; −0,31] (~44 triệu/căn); PPE10 17,2 → 20,2 → 20,1 (E++ không tăng PPE10). Họ B+D: E+ − U −3,73 [−5,14; −2,50]; E++ − E+ −1,66 [−2,92; −0,40]. **Điều phối tự tính lại từ `data/interim/geo_q/q3_du_doan.parquet`: khớp tuyệt đối; KTC bootstrap riêng (seed 7, 500 lần) [−6,11; −3,18] và [−2,30; −0,32].**
   - **Theo luật 471: cả E+ − U và E++ − E+ được lên slide.**
   - **So ước đoán:**
     - Q1 −4,18 mạnh hơn khoảng −1,5 đến −3,5 → sai, thiên thấp.
     - Q3 E+ − U −4,62 ngoài khoảng −1,0 đến −3,5 → sai, thiên thấp.
     - E++ − E+ −1,23 trong khoảng (0 đến −1,5; CV −0,5 đến −2,5).
     - Tầng 1 qua 40/45 ngoài khoảng 8–20 → sai (ngưỡng quá lỏng).
     - ≥ 1 nhóm đạt (~65%): đúng.
     - Ý giả 1/5: trong khoảng.
     - Nhóm F "khả năng cao nhất" → sai.
   - Giải thích (lập luận sau khi thấy số, chưa kiểm): ngoài TP. HCM cũ, đơn vị rộng hơn (ít đường có tên) nên vị trí trong đơn vị mang nhiều thông tin hơn.
   - Số phép thử geo_q: 61 (tab đếm). Giới hạn: tin rao cào 09/2025; tọa độ do người đăng ghim; giá rao.

476. **Giao geo_r (07/12 0h): đo ảnh hưởng từng yếu tố vị trí cấp căn (so trong cùng đơn vị), độ chính xác tọa độ cần (18 vùng), độ ổn định E++ (seed 44).** Chỉ phần phát triển; không đụng tập kiểm tra cuối mới (đã dùng một lần ở geo_q). Lý do: không đuổi thêm MdAPE (tập kiểm tra đã dùng → ý mới chỉ có CV); thay vào đó trả lời "vị trí ảnh hưởng thế nào" bằng % giá/m², đúng tên đề tài, và đặc tả độ chính xác tọa độ cho dữ liệu công ty.
   - **Ước đoán R1** (% giá/m², so trong cùng đơn vị, bản (b), tự tin thấp; dấu tự tin trung bình):
     - quãng đi ra đường không phải hẻm, mỗi 100 m: −2 đến −6% (KTC không chứa 0);
     - sát hẻm: −5 đến −15%;
     - kênh rạch 100 m: −2 đến −8%;
     - khu công nghiệp 300 m: −3 đến −10%;
     - nghĩa trang 300 m: −2 đến −8%;
     - công viên 300 m: 0 đến +5%;
     - cao tốc/trunk 100 m: −5 đến +5% (dấu không chắc: mặt tiền đường lớn có thể đắt hơn);
     - sông hồ 200 m: −3 đến +6%;
     - chùa/nhà thờ 100 m: −4 đến +3%;
     - closeness, mật độ giao lộ mỗi độ lệch chuẩn: 0 đến +4%.
     - ≥ 4 yếu tố có KTC không chứa 0.
   - **Ước đoán R2** (phần mức giảm E+ − U còn lại): 25 m 85–100%; 50 m 70–90%; 100 m 45–70%; 200 m 20–45%.
   - **Ước đoán R3:** E++ − E+ ở seed 44 từ −0,5 đến −1,5 điểm %, KTC không chứa 0; E+ − U âm ở 6/6 vùng lớn.
   - **Luật đọc:** R1 chỉ mô tả (chênh trong đơn vị, không gọi là nhân quả); yếu tố lên slide khi KTC không chứa 0 ở bản (b) và cùng dấu ở cả hai nhóm (TP. HCM cũ / ngoài). R2: câu "định vị sai ≤ X m là đủ" lấy X lớn nhất mà phần còn lại ≥ 80%.

477. **Giao geo_s (07/12 ~0h30): 3 kỹ thuật vị trí cấp căn tinh vi**, theo phê bình của người dùng (kết quả chạy nhanh hơn dự kiến nhưng điều phối không đào sâu; geo_q chỉ là đặc trưng GIS tiêu chuẩn):
   - S1 định giá so sánh bằng attention (PyTorch);
   - S2 biểu diễn mạng đường học được (random walk + skip-gram);
   - S3 bề mặt giá nhiều thang (lưới 50–800 m, co rút, lồng).

   Không làm Open Buildings (phải tải vài GB, RAM chỉ ~2,5 GB khi geo_r chạy).
   - **Đánh giá:**
     - (a) CV phần phát triển, fold seed 42 và 43, Holm 3;
     - (b) bỏ-một-tỉnh trên 18 vùng;
     - luật giữ: KTC không chứa 0 sau Holm ở seed 42, cùng dấu seed 43, ≥ 60% vùng cải thiện;
     - S9: chấm một lần trên tập kiểm tra geo_q — **lần dùng thứ hai**, ghi rõ, không chỉnh theo nó.
   - **Ước đoán** (Δ MdAPE so E++, điểm %, tự tin thấp):
     - S1 −0,3 đến −1,5 (attention hơn bản trung bình nghịch đảo khoảng cách 0 đến −0,5);
     - S2 −0,1 đến −0,8;
     - S3 −0,2 đến −1,2;
     - ≥ 1 kỹ thuật đạt luật ~45%;
     - S9 E+++ − E++ 0 đến −1,2.
     - Căn cứ: nhóm F (trung vị giá lân cận) không đạt ΔR² ở geo_q → kỳ vọng S1/S3 khiêm tốn; attention có thể khắc phục việc lấy căn không giống.

478. **Giao geo_t (07/12 ~0h15): hình thái công trình tại từng căn từ Google Open Buildings v3** (người dùng muốn thử; đã đề xuất với mentor từ tuần 2, mentor bảo không nên kỳ vọng nhiều). Lý do điều phối đồng ý: ảnh vệ tinh tuần 3 làm ở cấp đơn vị (DINOv3 + PCA), bị trần cấp đơn vị chặn. Open Buildings là sản phẩm của mô hình thị giác trên ảnh ~50 cm, cho từng khối nhà, nên dùng được dưới cấp đơn vị.
   - **Đặc trưng hình thái** (7 nhóm A–G): khối tại căn (diện tích, độ thuôn, góc với đường), quan hệ với đường (khoảng lùi, mặt tiền thực), chung tường, hạt đô thị 30/60/120 m (gồm entropy hướng), khối lớn lân cận, khoảng trống, tỉ lệ khối/diện tích đất.
   - Tải: chỉ ô S2 phủ 18 vùng, kiểm dung lượng trước, trần 6 GB, lọc ≤ 150 m quanh tin khi đọc.
   - **Đánh giá:** như geo_s (Holm 8 ý, seed 42/43, bỏ-một-tỉnh ≥ 60%). **T9:** chấm chung MỘT lần trên tập kiểm tra geo_q cho E+++ = E++ + kỹ thuật đạt của geo_s + nhóm đạt của geo_t (lần dùng thứ hai của tập này; geo_s không tự chấm — sửa giao việc geo_s).
   - Khóa việc nặng dùng chung `src/tools/khoa_nang.py`: một bước nặng tại một lúc, kiểm RAM, chờ 300 s + jitter 0–120 s, gỡ khóa của tiến trình chết. Canh gác `q_canh_gac.py` quét mọi `*_trang_thai.json` tới 12:00.
   - **Ước đoán (Δ MdAPE so E++, điểm %, tự tin thấp):**
     - độ phủ khớp khối 50–80% tin (thấp hơn ở ven đô);
     - cả gói −0,2 đến −1,0; nhóm A/B (khối tại căn, mặt tiền) và D (hạt đô thị) mạnh nhất;
     - nhóm G gần 0 (trùng diện tích, rộng × dài đã có);
     - khả năng gói đạt luật ~40% (mentor hoài nghi; diện tích, rộng × dài và vi mô hẻm đã có).
     - T9 E+++ − E++ 0 đến −1,5.

479. **Chống tràn đĩa cho các việc chạy đêm (người dùng nhắc; ổ C trống 16,5 GB, D 32,1 GB, E 24,7 GB).**
   - `src/tools/khoa_nang.py` thêm `chon_thu_muc` (ưu tiên `D:/geo_tam`, `E:/geo_tam`, cuối cùng ổ C; giữ ≥ 5 GB ở D/E, ≥ 8 GB ở C), `kiem_dia`, `dia_trong_gb`. Thiếu chỗ thì raise `HET_DIA` → runner ghi "CHẶN", không làm đầy đĩa.
   - geo_t: tải Open Buildings vào D/E; trần tổng 20 GB (thay 6 GB); được xóa csv.gz gốc sau khi đã lọc xong ô (ngoại lệ có ghi nhật ký).
   - geo_s: file trung gian lớn ghi ra D/E.
   - Đã thử: ghi được `D:/geo_tam` từ Python.

480. **Kết quả đêm 07/12 (geo_r, geo_s, geo_t, phiên đêm V1–V8) — điều phối duyệt sáng 07/12.** Phiên đêm đã tự tính lại cả ba runner bằng code riêng: khớp, không thấy rò rỉ (`docs/geo/DEM_kiem_geo_{r,s,t}.md`). Điều phối đọc lại tóm tắt, đề xuất trang R1, kiểm khoảng thời gian dữ liệu.
   - **geo_r:**
     - R1 (so trong cùng đơn vị, bản b, gộp; 34.597 tin, 4.437 đơn vị) qua luật 476: sát hẻm −9,8% [−15,6; −3,6]; mật độ giao lộ +1 độ lệch chuẩn (~9 giao lộ/300 m) +5,0% [+3,4; +6,7]; xa đường không phải hẻm −0,4%/100 m [−0,7; −0,1]; tổng 4 yếu tố qua luật (closeness âm, để phụ lục).
     - R2 (18 vùng): lệch 25 m giữ ~96%, 50 m ~85% (cận dưới 79%) → theo luật 476 X = 50 m.
     - R3: E++ − E+ seed 44 khớp (cùng phần phát triển đã chọn E++).
   - **geo_s:** 0/3 kỹ thuật đạt.
     - S1 attention so sánh: −1,49 [−1,83; −1,17] ở seed 42, −0,89 ở seed 43, nhưng bỏ-một-tỉnh chỉ 4/18 vùng → **không đạt; điều phối GIỮ luật, không đổi sau khi thấy số** (tab code nêu khả năng luật không đo được S1; ghi là giới hạn của luật, để phụ lục "khai phá").
     - S3 ≈ 0; S2 tệ hơn (+0,32).
     - So ước đoán 477: S1 trong khoảng, S2 sai dấu, "≥ 1 đạt" không xảy ra.
   - **geo_t (Open Buildings, 9,52 GB tải vào D, đã xóa csv.gz gốc sau khi lọc — ngoại lệ đã cho phép ở điểm 479):**
     - độ phủ 68,8%;
     - nhóm D (hạt đô thị) đạt ở CV (−0,71 [−1,19; −0,27], seed 43 −0,59, 11/18 vùng); nhóm tại căn (A, B, C) ≈ 0;
     - **T9 (lần dùng thứ hai của tập kiểm tra geo_q): E+++ − E++ = −0,01 [−0,64; +0,76] → không xác nhận.** Không lên slide như cải thiện; phụ lục "đã thử".
     - So ước đoán 478: gói trong khoảng; A/B mạnh nhất → sai; T9 sát 0.
   - **Lưu ý trung thực cho slide:** mức giảm E+ − U 4,6 điểm % một phần đến từ tin có đơn vị = cả phường; chỉ đơn vị cấp đường ~3,4 (CV, phân tích sau); Hà Nội trên tập kiểm tra −1,3 (KTC chứa 0). Giữ số chính đã khai báo trước (31,6 → 27,0 → 25,8%), thêm phụ lục "theo loại đơn vị và theo tỉnh" và câu nói khi bị hỏi.
   - **Quyết định:**
     1. Chân trang 6: "tin cập nhật 04–09/2025" (file gốc: 40% là 09/2025).
     2. **Thêm trang R1** sau trang 6, tiêu đề "Trong cùng đơn vị, căn sát hẻm rẻ hơn khoảng 10%". Dùng số gộp đã khai báo trước cho "xa đường không phải hẻm" (−0,4%/100 m); số −4,6% (đơn vị cấp đường) chỉ ở phụ lục, ghi "phân tích sau".
     3. Giữ "S1 không đạt".
     4. Phụ lục "Đã thử thêm": S1, S2, S3, Open Buildings.
     5. Kết luận: "tọa độ lệch 25 m giữ gần trọn lợi ích, 50 m giữ khoảng 85%".
     6. Xóa csv.gz Open Buildings: đúng ngoại lệ điểm 479.
   - Số phép thử: geo_r (R1 nhiều hệ số, R2 4 mức, R3), geo_s 10, geo_t 8 ý + T9.

481. **Giao geo_u (07/12 sáng): pipeline vị trí cấp căn giúp nhiều nhất ở đâu** (người dùng chọn làm song song lúc soát slide). Mô tả, phân tích sau, không học mô hình mới; dự đoán ngoài fold phần phát triển (q1_oof), xác nhận chiều trên tập kiểm tra (q3, đã chấm). 8 cách chia chốt trước; phân khúc giá theo giá dự đoán của U, không theo giá thật.
   - **Ước đoán (Δ MdAPE E+ − U, điểm %, CV):**
     - Đất −5 đến −8; Nhà −2 đến −4.
     - Ngoài TP. HCM cũ lớn hơn TP. HCM cũ (đã biết −5,0 / −2,0).
     - Đơn vị = cả phường −8 đến −15; cấp đường −2 đến −4.
     - Xa trung tâm lớn hơn gần trung tâm (chênh 2–5 điểm).
     - Ít POI lớn hơn nhiều POI.
     - Phân khúc giá: không có chiều rõ (tự tin thấp).
     - Diện tích lớn lớn hơn nhỏ (thấp).
     - Đơn vị ít tin lớn hơn đơn vị nhiều tin (trung bình).
     - ≥ 3/8 cách chia có chênh KTC không chứa 0 sau Holm.
   - **Luật đọc:** chỉ cách chia có chênh qua Holm ở CV **và** cùng chiều trên tập kiểm tra mới được nói lên slide (1 dòng trang 7 hoặc phụ lục); còn lại để phụ lục.

482. **geo_u xong + slide v7_2 sửa xong (07/12 ~09:30) — điều phối duyệt.**
   - **geo_u (mô tả, phân tích sau; E+ − U, CV phần phát triển):**
     - Gộp −4,18 (khớp q1_hieu).
     - Đất −5,15 [−6,08; −4,25], Nhà riêng −1,77 [−2,46; −1,14].
     - Đơn vị = cả phường −6,96, đơn vị cấp đường −3,44.
     - TP. HCM cũ −2,04, ngoài −5,00.
     - 8/8 cách chia có chênh qua Holm ở CV. Trên tập kiểm tra chỉ cách 8 (số tin của đơn vị) có KTC của chênh không chứa 0; cách 2 không kiểm được.
     - Các cách chia chồng lấn nặng (nhóm giá thấp 98% là Đất, 58% thuộc đơn vị = cả phường) → **không đọc là 8 phát hiện**.
   - **Điều phối đọc:**
     - Một trục chung: vị trí từng căn giúp nhiều hơn ở nơi vị trí cấp đơn vị thô (đất nền, đơn vị rộng, ven đô), ít hơn ở nhà riêng trong đơn vị cấp đường (~−2 đến −3 điểm %).
     - Quy ra tiền khá đều: 18/21 nhóm −110 đến −210 triệu/căn.
     - PPE10 không tăng hơn ở nhóm giảm nhiều; MdAPE ở các nhóm đó vẫn 32–37% → giới hạn.
   - **So ước đoán 481:** đúng phần lớn; sai: "đơn vị ít tin lợi hơn" (ngược chiều), "phân khúc giá không có chiều".
   - **Quyết định slide:**
     - Không thêm dòng vào trang chính (luật "cùng chiều" lỏng, chồng lấn).
     - Thêm một trang phụ lục "Giúp nhiều nhất ở đâu" (hình `fig_geo_u_o_dau.png`), 1 dòng: Đất −5,2; Nhà riêng −1,8 điểm % (xác thực chéo); quy ra tiền 110–210 triệu/căn ở 18/21 nhóm.
     - Số Nhà riêng −1,8 dùng khi trả lời câu "áp dụng cho thấp tầng".
     - Không chạy hai cách chia bổ sung tab đề xuất (cần khai báo, giá trị thấp trước 08/12).
   - **Slide v7_2:** 10 trang chính + 20 phụ lục; trang sát hẻm xuống phụ lục P; kết luận ý 3 "có thể dùng được". Điều phối đã xem ảnh trang 7–10 (bản trước khi sửa nhỏ) và duyệt các chỗ tab hỏi.

483. **Slide v8 (07/12 trưa): sửa theo đợt phản biện của tab khác, người dùng duyệt; KHÔNG ghi đè v7_2.** File: `reports/final/slide/SLIDE_v8.tex` → `SLIDE_v8.pdf` (31 trang: 9 trang chính + phụ lục), `SLIDE_v8_ghichu.pdf` (43 trang); lời nói xuất từ ghi chú: `docs/geo/loi_noi_v8.md` (510 giây). `SLIDE_v7_2.*` giữ nguyên bản 09:20.
   - **Lỗi của điều phối đã sửa:** v7_2 dựng từ v7 nên mất các chỗ sửa của v7_1 ("giao dịch" → "tin rao", chú thích OSM/SatCLIP, hình `v71_*`); Kết luận 1 ghi ảnh vệ tinh, giá nhà nước "có ích" trái trang 5; trang 7 ghi 17 tỉnh mà dòng nguồn ghi 18; ghi chú nội bộ lọt ra phụ lục N, P, R.
   - **Đổi mạch:** trang "Thành phố mới" xuống phụ lục K; trang 4 thêm một dòng xếp hạng đơn vị ở phường mới (Spearman 0,61 → 0,93, `results/geo/o_bang.csv`, 1.847 đơn vị); trang 6 thu con số 37% thành dòng thường; trang 2 nêu hai cấp vị trí và hai bộ dữ liệu; trang 7 vẽ lại sơ đồ thành 3 khối cùng màu với 3 cột, thêm dòng "tính tự động từ tọa độ và OSM, không cần người đi xem thực địa", thêm PPE10 (17,2 → 20,2 → 20,1%, `results/geo/q3_mo_hinh.csv`).
   - **Giới hạn phải nói (phương án a, không chạy thêm):** kết quả cấp căn (31,6 → 25,8%) đo ở kịch bản **đơn vị mới** (tập kiểm tra cuối = 20% đơn vị ngoài TP. HCM cũ). Chưa có phép đo nào ở kịch bản "đơn vị đã có tin rao" (chia ngẫu nhiên theo tin) cho vị trí cấp căn, trong geo_q, r, s, t, u và cả bộ TP. HCM. Mốc xáo tọa độ trong đơn vị (−3,45 điểm %, CV) cho thấy phần giảm đến từ thông tin trong đơn vị, nhưng độ lớn ở nơi mô hình đã biết mức giá của chính đơn vị thì chưa biết. Slide ghi "Chỉ đo ở đơn vị mới" ở trang 7 và ở dòng giới hạn của Kết luận; không so 31,6% với các trang trước (bộ dữ liệu khác).
   - Phương án (b), chạy bổ sung trên phần phát triển 38.480 tin, chia ngẫu nhiên theo tin: **chưa làm**; nếu làm phải ghi ước đoán và luật đọc trước.

484. **Khai báo trước geo_v (07/12 chiều): ảnh vệ tinh 0,6 m ở phường chưa có tin rao (S2), Đà Nẵng.** Người dùng yêu cầu đo nốt ô còn trống trên hình trang 5 của slide v9 (ngoại lệ có chủ đích của quy ước "không chạy thử nghiệm mới" ngày 07/12). Giao việc: `docs/giao_viec/20261207_geo_v.md`. Phân tích sau, chỉ phần xác thực chéo.
   - **Phép so:** L3 + 32 cột PCA DINOv3 ảnh 0,6 m so với L3 (mức giá khu vực + tọa độ + OSM), kịch bản S2 (chia theo 47 phường), bootstrap 1.000 lần theo phường, lặp lại ở 2 cách chia phường khác.
   - **Ước đoán:** Δ MdAPE trong khoảng −0,6 đến +0,4 điểm %, ước điểm −0,1; khoảng tin cậy chứa 0. Tự tin 75%. Căn cứ: cùng nền này ở S2, ảnh 10 m cho −0,2 và SatCLIP −0,4, đều không khác 0; ảnh 0,6 m ở kịch bản đơn vị mới cho 0,0. Chỉ 47 phường nên khoảng tin cậy sẽ rộng (cỡ ±1 điểm).
   - **Luật đọc (không đổi sau khi thấy số):** dùng luật "to" của `src/geo/n4_luat.py` như các ô khác của hình: ô được tô "giảm sai số rõ" khi khoảng tin cậy 95% của Δ MdAPE không chứa 0 và cùng dấu ở cả 2 cách chia khác; còn lại ghi "không khác 0 hoặc không lặp lại". Dù ra sao cũng điền số vào ô; tiêu đề trang 5 ("Chỉ cần tọa độ và tiện ích OSM") chỉ phải đổi nếu ô này "giảm sai số rõ" với |Δ| ≥ 1 điểm %.

485. **Slide v9 (07/12 chiều): viết lại theo đợt góp ý của người dùng; v8 giữ nguyên.** File: `reports/final/slide/SLIDE_v9.tex` → `SLIDE_v9.pdf` (28 trang: 10 trang chính kể cả bìa và cảm ơn, 18 trang phụ lục), `SLIDE_v9_ghichu.pdf` (39 trang); hình `lam_viec/ve_hinh_v9.py` → `hinh/v9_*.png`, `v9p_*.png`; lời nói `docs/geo/loi_noi_v9.md` (535 giây). File tex ghép một lần bằng `lam_viec/tao_v9.py` rồi sửa tay; không chạy lại script ghép.
   - **Mạch 4 phần** (tên phần hiện nhỏ trên thanh tiêu đề): I. Bài toán (bài toán và dữ liệu; vị trí là yếu tố lớn nhất của giá) → II. Vị trí cấp đơn vị (giúp nhiều nhất ở nơi chưa có tin rao; chỉ cần tọa độ và tiện ích OSM; giới hạn: sai số còn lại nằm trong đơn vị) → III. Vị trí của từng BĐS (tọa độ của từng BĐS giảm thêm sai số; tọa độ cần chính xác tới 25–50 m) → IV. Kết luận và đề xuất.
   - **Quyết định của người dùng (đảo quyết định cũ):** đưa lại mô hình định giá lên trang chính (trang 3: Đà Nẵng, đơn vị chưa có tin rao, MdAPE 28,2 → 16,9 → 13,4 → 12,8%; mô hình cuối trên tập kiểm tra: 11,2 / 14,9 / 14,5%). Nội dung mô tả để thành phần riêng, không tính vào vị trí (geo_h).
   - **5 mức rút còn 3 tình huống** ở trang chính (đơn vị đã có tin rao; đơn vị chưa có tin rao; cả phường chưa có tin rao). Lý do: mức 10% và 2% là "đơn vị chưa có tin rao + chỉ giữ 10%/2% số đơn vị", còn mức phường thì tập huấn luyện vẫn đủ 100% ở phường khác, nên 5 mức không nằm trên một thang; chúng chỉ xếp theo sai số của mô hình nền. Đủ 5 mức ở phụ lục 4b. TP. HCM, Hà Nội hiện cùng 3 tình huống (−0,2 / −0,3 / −1,4 và −0,2 / −0,8 / −1,5 điểm %, `n_bang_slide.csv` phần b, f).
   - **Thuật ngữ đổi trên slide:** căn → BĐS; OSM → tiện ích OSM; "mới" → "chưa có tin rao"; kiệt → hẻm (ghi "hẻm (kiệt)" một lần); lịch sử giá → tin rao đã có; bối cảnh quanh căn → xung quanh BĐS; pipeline → cách làm; tập kiểm tra cuối → tập kiểm tra để riêng; véc-tơ vị trí học sẵn → mô hình (vị trí) học sẵn SatCLIP, GeoCLIP. Chỉ áp dụng cho slide v9; báo cáo đã nộp và quy ước chung không đổi.
   - **Bỏ câu nói quá** "không cần người đi xem thực địa"; còn "các đặc trưng này tính tự động từ tọa độ và bản đồ OSM". Nhóm "vị trí so với mạng đường" ghi rõ là nhiều đặc trưng (sát hẻm, khoảng cách tới đường không phải hẻm, tới đường lớn, cấp đường).
   - **Trang 7 thêm câu về độ thưa:** bộ thứ hai khoảng 5 tin rao mỗi đơn vị (44.407 / 9.708), Đà Nẵng 23 (43.187 / 1.847), nên không so sai số của hai bộ. Đây là mô tả độ thưa, không phải kết luận nhân quả về vì sao sai số cao hơn.
   - **Bố cục:** bỏ dòng nguồn ở chân mọi trang, gom vào trang "Nguồn số liệu theo trang"; phụ lục đánh số theo trang chính mà nó bổ sung (3a…9a), mỗi trang chính một nút; thêm trang "Thuật ngữ". Bỏ khỏi phụ lục: lặp lại 3 cách chia, giá đơn vị lân cận, mượn mô hình (cột), theo tỉnh, bảng đủ các yếu tố, riêng TP. HCM (vẫn còn ở v8).
   - **Còn chờ:** ô ảnh 0,6 m ở phường chưa có tin rao trên hình trang 5 đang ghi "đang đo" (geo_v, điểm 484). Có `results/geo/v_bang.csv` thì chạy lại `ve_hinh_v9.py` và biên dịch.

486. **Kết quả geo_v (07/12 chiều) — điều phối duyệt.** Ảnh vệ tinh 0,6 m thêm vào L3 ở phường chưa có tin rao (Đà Nẵng, 43.187 tin, 47 phường, 81 → 113 cột): MdAPE 15,89% → 15,66%, **Δ −0,23 điểm % [−0,76; +0,44]**; seed 43: −0,14 [−0,67; +0,58]; seed 44: +0,03 [−0,32; +0,51]. Theo luật đã khai ở điểm 484: "không khác 0 hoặc không lặp lại"; tiêu đề trang 5 không đổi.
   - **So với ước đoán 484** (−0,6 đến +0,4, ước điểm −0,1, khoảng tin cậy chứa 0, tự tin 75%): trong khoảng. Lệch ở độ rộng khoảng tin cậy: đoán cỡ ±1 điểm, thực tế nửa bề rộng khoảng 0,6.
   - **Kiểm độc lập:** điều phối tự tính MdAPE từ `results/geo/v_oof/v_L3a__S2.parquet` và `a_oof/a0_L3__S2.parquet`: 15,656 và 15,885, hiệu −0,229, khớp `v_bang.csv`. Tab code báo L3 chạy lại lệch 0 so với OOF nền ở cả 3 cách chia.
   - Hình trang 5 của slide v9 (`v9_s5_nguon.png`) đã điền ô này (−0,2, màu xám). Thư mục thử `results/geo/v_thu/` không dùng cho kết quả, không xóa.

487. **Slide v10 (07/12 chiều muộn): sửa theo nhận xét của điều phối cũ và người dùng; v9 giữ nguyên.** File: `reports/final/slide/SLIDE_v10.tex` → `SLIDE_v10.pdf` (31 trang: 10 trang chính, 21 trang phụ lục), `SLIDE_v10_ghichu.pdf` (42 trang); hình mới `lam_viec/ve_hinh_v10.py` → `hinh/v10_*.png`; lời nói `docs/geo/loi_noi_v10.md` (535 giây). Ghép một lần bằng `lam_viec/tao_v10.py` từ `SLIDE_v9.tex`, sau đó sửa tay.
   - **Trang 3 đổi hình và tiêu đề:** "Vị trí càng chi tiết, sai số càng giảm"; bậc thang Đà Nẵng 41,2 → 32,9 → 25,2 → 17,9% (không biết vị trí → biết quận → phường → đơn vị), nguồn `lam_viec/mdape_vi_tri.csv` (phân tích sau 03/12: hồi quy ln diện tích + loại hình, cộng trung bình phần dư của các tin khác cùng nhóm). Bậc "từng BĐS" vẽ nét đứt, không ghi số vì đo trên bộ khác. Lý do đổi: tiêu đề cũ "Vị trí là yếu tố lớn nhất của giá" nói quá so với hình (chỉ so với nội dung mô tả). Các bậc là mức giá theo khu vực, không phải đặc điểm vật lý của vị trí; lời nói có câu trả lời sẵn.
   - **Kết luận 3 tách hai câu** (bản v9 ghép "ở nơi đã có tin rao" với số đo ở đơn vị chưa có tin rao trong cùng một câu). Đề xuất viết theo điều kiện ("cách làm ở trang 7 cần tọa độ của từng BĐS"), không giả định dữ liệu công ty thiếu gì.
   - **Trang 5** thêm hai dòng "dùng riêng": ảnh vệ tinh 10 m −14,1; bảng giá đất nhà nước −7,3 (`n_bang_slide.csv` phần c, cách i). **Trang 6:** "sửa được" → "giảm được" (từ cấm theo `docs/QUY_UOC_TRINH_BAY.md`). **Trang 7:** hình lớn hơn; dòng PPE10 chuyển vào lời nói.
   - **Phụ lục mới:** 2a (30,3% tin Đà Nẵng bị loại vì thiếu tên đường hoặc phường; nhóm thiếu đường rẻ hơn khoảng 16%; tin chỉ biết phường sai hơn 4,3 điểm %), 3c (ảnh chụp ứng dụng thử, BĐS nhập thử), 9b (căn hộ chủ đầu tư V trên tập kiểm tra: 13,3% [9,9; 18,7]; khu đô thị đã có tin 11,2% [8,1; 16,5], 4 phân khu; chưa có tin 17,2% [13,2; 57,4], 8 phân khu; chung cư Đà Nẵng 68% phương sai nằm giữa các dự án). 6a thêm một dòng Moran's I = 0,01 (mô hình tuần 2). Trang nguồn ghi rõ kết quả bộ thứ nhất ở trang 3–6 là phân tích sau.
   - **Chưa đối chiếu được:** số xác thực chéo 24,9% của nhóm "khu đô thị chưa có tin" mà điều phối cũ nêu; không tìm thấy trong `docs/vin/NHAT_KY_VIN.md` nên không đưa vào bảng 9b.

488. **Slide v11 (07/12 tối): viết lại trang 2–8 theo góp ý của người dùng; v10 giữ nguyên.** File: `reports/final/slide/SLIDE_v11.tex` → `SLIDE_v11.pdf` (31 trang), `SLIDE_v11_ghichu.pdf` (42 trang); hình `lam_viec/ve_hinh_v11.py` → `hinh/v11_*.png`, `v11p_*.png`; lời nói `docs/geo/loi_noi_v11.md` (545 giây). Ghép một lần bằng `lam_viec/tao_v11.py` từ `SLIDE_v10.tex`. Từ bản này, mỗi lần sửa lưu thành bản mới (người dùng yêu cầu).
   - **Chuẩn tiêu đề:** mỗi tiêu đề tự đứng được (đủ chủ ngữ, động từ, đối tượng). Tiêu đề mới: "Biết vị trí càng chi tiết, sai số mô hình càng giảm"; "Tọa độ và tiện ích OSM giảm sai số nhiều nhất ở nơi chưa có tin rao"; "Đã có tọa độ và tiện ích OSM, ảnh vệ tinh không giảm thêm sai số"; "Sai số của mô hình chủ yếu do các BĐS cùng đơn vị khác nhau" (bỏ cụm "sai số còn lại" theo mentor); "Tọa độ chi tiết tới từng BĐS giảm thêm sai số mô hình"; "Tọa độ lệch 50 m vẫn dùng được và hiệu quả hơn thông tin tự khai".
   - **Trang 7 mô tả lại ba mô hình cho đúng bản chất:** U = tọa độ và tiện ích OSM tính tại tâm đơn vị; E+ = cùng những thông tin đó tính tại tọa độ của chính BĐS, cộng 4 đặc trưng về hẻm và đường; E++ = thêm đặc trưng mới (tiện ích bán kính nhỏ, môi trường, mức kết nối của đường). Bản trước ghi "tiện ích tại đúng tọa độ" và "xung quanh" khiến hai khối trông trùng nhau.
   - **Trang 8 mới:** ghép độ lệch tọa độ (`r2_nhieu.csv`, xác thực chéo) với so sánh tọa độ và ba trường người đăng tự khai (Position, Alley Width, Road Type; họ B+D ở `q3_mo_hinh.csv`, tập kiểm tra): (B,U) 31,6%; (B+D,U) 30,4%; (B,E+) 27,0%; (B+D,E+) 26,7%; (B+D,E+) − (B+D,U) = −3,7 [−5,1; −2,5]. Hiệu (B+D,U) − (B,U) = −1,2 chưa có khoảng tin cậy; lời nói ghi rõ. Không đưa "mượn mô hình sang thành phố khác" lên trang 8 vì thuộc cấp đơn vị, bộ thứ nhất.
   - **Trang 5** trình bày hai bước có tên; chú giải ô xám: "Không phân biệt được với 0, hoặc không lặp lại ở cách chia khác" (9/10 ô có khoảng tin cậy chứa 0; ô bảng giá đất ở đơn vị chưa có tin rao −0,21 [−0,38; −0,04] không lặp lại ở seed 44; không đánh dấu riêng theo ý người dùng). **Trang 6** đổi thứ tự: hình tỉ lệ bên trái, ví dụ mặt tiền và hẻm bên phải có mũi tên so sánh. **Trang 2** bỏ hình minh họa đơn vị. **Trang 3** dùng "mô hình baseline", "mô hình cuối"; bỏ câu về ứng dụng thử. **Trang 4** bỏ câu xếp hạng (còn ở phụ lục 4d và lời nói). **Trang 7** bỏ dòng PPE10 và "nghĩa trang"; "nhánh khuất" → "đường nhiều hay ít kết nối".
   - Phụ lục: bỏ chữ "mô hình nền" trên hình và chữ (đổi thành "chưa có tọa độ, tiện ích OSM"), để không lẫn với "mô hình baseline" của trang 3.
   - **Chưa sửa:** trang 9 (Kết luận) mới đổi chữ cho khớp; người dùng sẽ góp ý sau.

489. **Slide v12 (07/12 tối): Kết luận viết lại theo hướng giúp ra quyết định; v11 giữ nguyên.** File: `reports/final/slide/SLIDE_v12.tex` → `SLIDE_v12.pdf` (31 trang), `SLIDE_v12_ghichu.pdf` (42 trang); lời nói `docs/geo/loi_noi_v12.md` (545 giây). Không đổi hình nào (dùng `hinh/v11_*.png`, `v11p_*.png`). Ghép một lần bằng `lam_viec/tao_v12.py` từ `SLIDE_v11.tex`.
   - **Kết luận mới (ba ý + đề xuất), mỗi ý mang đủ điều kiện:** (1) khi đã có tọa độ và tiện ích OSM, ảnh vệ tinh và các nguồn vị trí đắt hơn không giảm thêm sai số (đo ở Đà Nẵng); (2) thông tin cấp đơn vị giúp nhiều nhất ở nơi chưa có tin rao (31% xuống 16%), ở nơi đã có tin rao chỉ còn chạm tới 10–16% sai số; (3) tọa độ của từng BĐS giảm sai số 31,6% xuống 25,8% (bộ thứ hai, đơn vị chưa có tin rao), thay được thông tin người đăng tự khai, cần chính xác tới 25–50 m. Bỏ câu bậc thang khỏi Kết luận (hướng "thêm vị trí thì giảm sai số" là hiển nhiên).
   - **Câu nói đúng mức về tự khai:** "tọa độ thay được thông tin tự khai", không nói tự khai vô ích. Lý do: khoảng 1/3 số tin không khai Position (32% ở TP. HCM, `docs/giao_viec/geo_c_ket_qua.md`), và hiệu −1,2 của thông tin tự khai chưa có khoảng tin cậy. Người dùng quyết định KHÔNG chạy thêm phép tính khoảng tin cậy hay phép so trên nhóm tin có khai (hết thời gian).
   - **Trang 6:** ví dụ thành bảng ba dòng (Đà Nẵng, số mô tả, BAO_CAO_TUAN4 mục 5.7): trong hẻm rẻ hơn mặt tiền 37%; hẻm dưới 3 m rẻ hơn hẻm từ 4,5 m 22,4% [18,9; 25,8]; sâu từ 50 m không rẻ thêm (−1,3% [−9,6; +7,6]). **Trang 5:** tiêu đề "Ảnh vệ tinh dùng riêng tốt ngang tọa độ, thêm vào không giảm sai số".
   - **Lời nói trang 4:** bỏ lời giải thích chưa kiểm ("nhiều quận nên mức giá quận đã sát"), thay bằng sự kiện: khi cả phường chưa có tin rao, sai số chưa có tọa độ ở TP. HCM 18,9%, Hà Nội 19,4%, Đà Nẵng 31,0% (`g2_bang.csv`, `n_bang_slide.csv`).

490. **Slide v13 (08/12 rạng sáng): sửa chữ trang 1–9 theo góp ý của người dùng; v12 giữ nguyên. Chỉ sửa bản chính, phần ghi chú người nói CHƯA cập nhật.** File: `reports/final/slide/SLIDE_v13.tex` → `SLIDE_v13.pdf` (31 trang, log không còn chỗ tràn). Hình trang chính vẽ lại bằng `lam_viec/ve_hinh_v13.py` → `hinh/v13_s*.png`; phụ lục vẫn dùng `v11p_*`. Không chạy phép tính mới; mọi số lấy từ file kết quả đã có.
   - **Quy ước mới của người dùng:** (1) từ nay sửa bản chính trước, chốt xong mới chép sang và viết lại ghi chú; (2) không dùng "dự đoán" (đề tài là định giá ở thời điểm có tin, không phải dự báo tương lai): dùng "định giá", "giá ước tính"; (3) "kịch bản" thay "tình huống"; (4) "app demo" thay "ứng dụng thử"; (5) "loại thông tin vị trí" thay "nguồn"; (6) tiêu đề được phép hai dòng nếu nhờ đó rõ ý.
   - **Trang 1–2:** phụ đề bìa còn "Báo cáo tổng kết"; câu hỏi chỉ giữ ở trang 2 ("thông tin vị trí cải thiện độ chính xác định giá bao nhiêu, và cần chi tiết đến cấp nào"); cột "Phạm vi"; "từng BĐS (mỗi tin rao có tọa độ riêng)".
   - **Trang 3:** tên hình ghi rõ cùng một mô hình baseline, chỉ khác mức chi tiết của vị trí (đúng với `tinh_mdape_vi_tri.py`: hồi quy ln diện tích + loại hình, thêm mức giá của quận, phường hoặc đơn vị).
   - **Trang 4:** thêm chú giải "mỗi khung: một phường; mỗi ô: một đơn vị". Số màu cam: kiểm lại thì đó là hiệu hai sai số tuyệt đối trung vị tính bằng tiền (cột `dtien` của `n_bang_slide.csv`), không phải mức giảm MdAPE nhân với 9,6 tỷ; chú thích sửa thành "mức giảm sai số tính bằng tiền trên một BĐS (giá trung vị 9,6 tỷ)". Giữ đơn vị tiền của cả BĐS vì sai số phần trăm của giá/m² bằng sai số phần trăm của giá cả BĐS (diện tích đã biết).
   - **Trang 5:** tiêu đề hai dòng; hình đổi thành hai phép thử độc lập (bỏ "Bước 1, Bước 2" và mũi tên). Phụ lục 5a ghi thêm: ở phép thử 2, SatCLIP và GeoCLIP thêm vào mô hình có tiện ích OSM nhưng chưa có tọa độ; bảng giá đất thêm vào mô hình đã có cả ảnh 10 m (theo cột `mo_ta` của `n_bang_slide.csv`).
   - **Trang 6:** tiêu đề "Phần lớn sai số đến từ khác biệt giữa các BĐS trong cùng một đơn vị"; hình bên phải có mũi tên so sánh như bản v6; bảng dùng ký hiệu; "không rẻ thêm" đổi thành "không khác rõ" (nguồn: −1,3% [−9,6; +7,6]); bỏ chữ "số mô tả". Phụ lục 6a ghi thêm tỉ lệ trên tập kiểm tra: 13–24% (BAO_CAO_TUAN4 Bảng 26: 24,1 / 13,5 / 12,6%), so với 10–16% ở phần xác thực chéo.
   - **Trang 7–8:** "vị trí của BĐS trên mạng đường"; bỏ câu về tập kiểm tra; trục hoành hình tọa độ lệch ghi "Độ lệch tối đa của tọa độ so với vị trí đúng (m)" (phép thử dời tọa độ đều trong hình tròn bán kính R, nên R là độ lệch tối đa, không phải khoảng cách đúng bằng R). Lý do hai hình đo trên hai tập khác nhau ghi ở trang nguồn: geo_r làm sau khi tập kiểm tra đã chấm một lần nên không mở lại.
   - **Trang 9:** bốn kết luận theo đúng bốn phần của slide (41% xuống 18% và mô hình cuối 11–15%; tọa độ + tiện ích OSM giúp nhiều nhất ở phường chưa có tin rao, Đà Nẵng 31% xuống 16%, thêm ảnh vệ tinh không giảm thêm; 84–90% sai số giữa các BĐS cùng đơn vị; tọa độ từng BĐS 31,6% xuống 25,8%, hơn thông tin tự khai, lệch tới 50 m giữ 85%). Đề xuất tách thành khối riêng: lưu tọa độ từng BĐS nhà thấp tầng sai lệch dưới 50 m; kiểm chứng lại trên giá giao dịch. Bỏ hai câu không có trang nào chứng minh ("giá chung cư phần lớn do dự án quyết định", "cần tòa, tầng, hướng, tầm nhìn") và các cách viết "chỉ còn chạm tới", "gần như hết tác dụng", "chỉ cần chính xác tới 25–50 m".
   - **Còn nợ:** viết lại `\note` theo v13 rồi xuất lời nói và bản ghi chú, sau khi người dùng chốt bản chính.

491. **Khai báo TRƯỚC KHI CHẠY geo_w (08/12 rạng sáng): thị trường có trả giá cho một thuộc tính vị trí cụ thể không, so trong cùng đơn vị, bộ thứ hai.** Người dùng đề nghị (ý của điều phối cũ): chạy song song với sửa slide, kết quả tốt và kịp thì đưa vào, không thì thôi; việc này là ngoại lệ có chủ ý của quy định "không chạy phép tính mới" ở điểm 489. Giao việc: `docs/giao_viec/20261208_geo_w.md`. Phân tích mô tả trên phần phát triển 38.480 tin (không đụng tập kiểm tra, không đổi mô hình); khung như R1 của geo_r (hồi quy ln giá/m² có hiệu ứng cố định đơn vị, KTC bootstrap 1.000 lần theo đơn vị), thêm phép giả xáo thuộc tính trong đơn vị 500 lần.
   - **Căn cứ để ước:** R1 của geo_r đã thử 10 yếu tố cùng khung này; 4 yếu tố về mạng đường qua luật, cả 6 yếu tố môi trường (kênh rạch, khu công nghiệp, nghĩa trang, công viên, sông hồ, cao tốc) không tách được khỏi 0 hoặc trái dấu. Trung bình chỉ khoảng 5 tin mỗi đơn vị, nên thuộc tính ít thay đổi trong đơn vị thì thiếu lực.
   - **Số chính và ước đoán** (% thay đổi giá/m²; "xác suất" là khả năng đạt luật "có phát hiện" bên dưới):
     - B1, hướng tự khai, Tây so với Đông: −1 đến −4%; xác suất 35%. Số phụ Nam so với Bắc: 0 đến +3%.
     - B2, hướng tính tự động từ đường gần nhất trong OSM, Tây so với Đông: 0 đến −3% (nhỏ hơn B1 vì sai phân loại); xác suất 25%. Tỉ lệ trùng cung giữa B2 và B1: 45–65%.
     - A, thấp hơn xung quanh 500 m từ 1 m trở lên (Copernicus DEM 30 m): 0 đến −2%; xác suất 15% (DEM là mô hình bề mặt, sai số đứng 2–4 m).
     - E, đường dây điện cao thế trong 50 m: −2 đến −8%; xác suất 20%; có thể dưới 50 đơn vị thay đổi bên trong.
     - C, trong 500 m quanh ga metro tuyến 1 TP. HCM: không ước điểm (dự kiến dưới 50 đơn vị thay đổi bên trong, chỉ báo số đếm).
     - Mức tự tin chung: thấp. Khả năng có ít nhất một số chính đạt luật: khoảng 50%.
   - **Luật đọc (không đổi sau khi thấy số):** một số chính là "có phát hiện" khi đủ ba điều: (1) KTC 95% bootstrap theo đơn vị không chứa 0; (2) p phép giả < 0,05; (3) cùng dấu ở TP. HCM cũ và ngoài TP. HCM cũ. Riêng hướng nhà: B1 và B2 phải cùng dấu; nếu tỉ lệ trùng cung < 40% thì chỉ đọc B1. Không đủ thì ghi "chưa phát hiện"; **không được viết "thị trường không định giá"**, vì thiếu lực và sai số đo đều kéo ước lượng về 0.
   - **Luật đưa lên slide:** có 4–5 số chính nên khả năng ít nhất một số đạt do ngẫu nhiên khoảng 20%; vì vậy chỉ lên **trang chính** khi p phép giả < 0,01 và người dùng còn thời gian tập nói; đạt luật ở mức 0,05 thì chỉ vào phụ lục; "chưa phát hiện" thì ghi một dòng ở phụ lục 7d. Mọi câu trên slide phải ghi rõ: giá rao, một nguồn tin, so trong cùng đơn vị, không phải nhân quả. Số phụ chỉ để tham khảo, không đưa lên trang chính.

492. **Kết quả geo_w (08/12, khoảng 01:20; khai báo ở điểm 491): 1 trong 5 số chính đạt luật "có phát hiện", nhưng yếu → chỉ để phụ lục.** Báo cáo: `docs/giao_viec/geo_w_ket_qua.md`; bảng `results/geo/w_bang.csv`, `w_luat.csv`; hình `figures/fig_geo_w_rung.png`. Điều phối đã đối chiếu 5 số chính với `w_bang.csv`, `w_luat.csv`: khớp. Phần phát triển của bộ thứ hai, hồi quy có hiệu ứng cố định đơn vị; tổng 38 hồi quy (27 theo giao việc + 11 tab code tự thêm sau khi thấy số, vai "tham khảo", không dùng cho luật).
   - **Hướng nhà, Tây so với Đông:** tự khai +2,3% [−2,2; +7,1], p phép giả 0,418 (7.643 tin); tính tự động từ OSM −0,4% [−2,1; +1,4], p 0,652 (26.600 tin); hai cách trái dấu, tỉ lệ trùng cung 47,8% → **chưa phát hiện**. Ước đoán (−1 đến −4%; 0 đến −3%): B1 ngoài khoảng về phía dương, B2 trong khoảng; tỉ lệ trùng cung trong khoảng 45–65%.
   - **Vị trí thấp hơn xung quanh 500 m từ 1 m trở lên:** −2,6% [−4,6; −0,6], p phép giả < 0,002, 1.854 đơn vị thay đổi bên trong → **có phát hiện** theo luật (ước đoán 0 đến −2%, xác suất 15%: lệch nhẹ về phía mạnh hơn). Điểm yếu, phải ghi kèm: TP. HCM cũ −0,1% [−4,2; +3,6], ngoài TP. HCM cũ −3,2%; ở đơn vị vùng thấp (nơi "trũng" mới gắn với ngập) −1,1% [−3,5; +1,4], vùng cao −4,8%; p theo sai số chuẩn gom cụm 0,016 (phép giả lạc quan với thuộc tính trơn theo không gian). Không được gọi là "trũng, dễ ngập"; chỉ gọi "vị trí thấp hơn xung quanh". Vùng nước lũ UNOSAT (số phụ): −4,1% [−9,1; +0,8].
   - **Đường dây điện cao thế trong 50 m:** −2,0% [−9,3; +4,9], p 0,458, 278 đơn vị → chưa phát hiện. **Ga metro:** 4 đơn vị thay đổi bên trong → không ước.
   - **Quyết định theo luật đã ghi:** p phép giả của số A dưới 0,01 nên về hình thức đủ điều kiện lên trang chính, nhưng điều phối đề nghị KHÔNG đưa lên trang chính vì ba điểm yếu trên (hiệu ứng không nằm ở nơi câu chuyện "ngập" cần, và p gom cụm chỉ 0,016); đây là quyết định thận trọng hơn luật, không nới luật. Đưa vào phụ lục hay không: chờ người dùng.

493. **Slide v14 (08/12 rạng sáng): rút chữ, tiêu đề gọn, trang Kết luận bố cục mới; v13 giữ nguyên (kèm phần người dùng tự sửa). Chỉ bản chính, ghi chú người nói vẫn chưa cập nhật.** File: `reports/final/slide/SLIDE_v14.tex` → `SLIDE_v14.pdf` (31 trang, log không còn chỗ tràn). Hình: `lam_viec/ve_hinh_v14.py` → `hinh/v14_s*.png` (trang 3 dùng lại `v13_s3`); phụ lục vẫn `v11p_*`. Không có phép tính mới.
   - **Nguyên tắc người dùng chốt:** chỉ giữ chữ mà người xem không tự đọc được từ hình hay bảng và người nói không muốn phải nói; cách đọc hình, định nghĩa thuật ngữ, điều kiện đo thì nói miệng; hình và bảng phải tự hiểu được (tên hình, trục, chú giải đủ). Tiêu đề ngắn; trang 4, 5, 8 dạng chủ đề, trang 6 dạng câu hỏi, trang 3, 7 dạng khẳng định. Dùng "tập test", "tập huấn luyện" (không tách "phần xác thực chéo"), "nguồn thông tin về vị trí", "tọa độ riêng" (không "tọa độ chính xác").
   - **Tiêu đề:** 3 "Vị trí càng chi tiết, sai số càng giảm"; 4 "Mức giảm sai số khi thêm tọa độ và tiện ích OSM, theo ba kịch bản"; 5 "Mức ảnh hưởng của các nguồn thông tin về vị trí" (người dùng); 6 "Sai số của mô hình cuối đến từ đâu"; 7 "Vị trí chi tiết tới từng BĐS giảm thêm sai số mô hình" (người dùng); 8 "Hai câu hỏi khi thu thập tọa độ của từng BĐS"; 9 "Kết luận".
   - **Chữ đã cắt hoặc đưa vào hình:** trang 3 bỏ dòng mô hình baseline; trang 4 và 7 đưa giá trung vị (9,6 và 3,6 tỷ/BĐS) và chú giải số màu cam vào tên hình; trang 5 bỏ cả hai dòng chú thích; trang 6 chú thích nằm ngay dưới hình vẽ; trang 7 ba ô rút gọn, "vị trí trên mạng đường" đổi thành "đường quanh BĐS dày hay thưa (số giao lộ trong 300 m)"; trang 8 không còn chữ ngoài hình, mỗi hình mang một câu hỏi làm tên.
   - **Trang 9:** bốn kết luận như v13; một câu "Khuyến nghị" (lưu thêm tọa độ từng BĐS nhà thấp tầng, sai lệch dưới 50 m); bảng "Giới hạn | Đề xuất" ba dòng (giá rao → kiểm chứng trên giá giao dịch; một nguồn tin rao → đo lại trên nguồn khác; chưa áp dụng cho chung cư vì căn hộ cùng tòa có cùng tọa độ → thử thêm tầng, hướng của căn hộ).
   - **Phụ lục 6b:** thêm một câu về geo_w (điểm 492): vị trí thấp hơn xung quanh từ 1 m, giá rao/m² thấp hơn 2,6% [−4,6; −0,6], chủ yếu ở vùng cao; hướng Tây so với Đông và đường dây điện: chưa phát hiện. Không đổi trang chính.

494. **Slide v15 (08/12): bản chốt để trình bày; trang chính giữ nguyên như v14 (người dùng đã duyệt), chỉ sửa phụ lục, nút và ghi chú.** File: `reports/final/slide/SLIDE_v15.tex` → `SLIDE_v15.pdf` (31 trang), `SLIDE_v15_ghichu.pdf` (42 trang); cả hai log không còn chỗ tràn.
   - **Phụ lục:** rà 20 trang, việc gán vào trang chính giữ nguyên (2a; 3a–3c; 4a–4e; 5a; 6a–6b; 7a–7d; 9a–9b; Thuật ngữ; Nguồn). Đặt lại 12 tên phụ lục cho rõ nghĩa (vd. 4b "Mức giảm sai số ở năm kịch bản (Đà Nẵng)", 7d "Các kỹ thuật đã thử thêm nhưng chưa được xác nhận", 9b "Căn hộ: sai số của mô hình và vai trò của dự án"); trang mục lục đổi tên thành "Mục lục phụ lục". Phụ lục 9b: bỏ câu "nằm ở tòa, tầng nào quan trọng hơn tọa độ" (chưa đo), thay bằng "tầng và hướng của căn hộ chưa được thử".
   - **Nút ở trang chính:** chỉ ghi số phụ lục ("Phụ lục 4a–4e"); trang 8 không có phụ lục riêng nên nút dẫn tới mục lục phụ lục (trước đây là "Về trang 7").
   - **Hình phụ lục** vẽ lại bằng `lam_viec/ve_hinh_v15_pl.py` → `hinh/v15p_*.png`: bỏ chữ "dự đoán", dùng "tập test", "tập huấn luyện".
   - **Ghi chú người nói** viết lại dạng tóm ý: mỗi trang gồm các ý cần nói (điều nhìn hình khó tự nhận ra) và một câu nối; không còn lời đọc nguyên văn. Xuất ra `docs/geo/loi_noi_v15.md` bằng `lam_viec/xuat_loi_noi_v15.py`.
   - **Câu hỏi phản biện:** `docs/geo/CAU_HOI_PHAN_BIEN_v15.md`, 26 câu theo trang, mỗi câu có câu trả lời ngắn, phụ lục cần mở và điểm yếu phải nói thật; số lấy từ các file đã kiểm (bản chi tiết cũ: `docs/geo/DEM_cau_hoi_kho.md`).
   - **Gói chuyển giao:** `Desktop/chuyen_giao_0812/` (ngoài kho): bản chép của HEAD không kèm lịch sử git, đã bỏ `data/lockbox/`, `W2/eval/lockbox_ids.csv`, `archive/`, các bản slide cũ và hình không còn dùng; kèm file hướng dẫn và bản chép bộ nhớ của trợ lý.

495. **Slide v16 (08/12 sáng): trang 9 "Kết luận" viết lại, thêm trang 10 "Ứng dụng và đề xuất"; trang 2–8 và phụ lục giữ nguyên như v15.** File: `reports/final/slide/SLIDE_v16.tex` → `SLIDE_v16.pdf` (32 trang), `SLIDE_v16_ghichu.pdf` (44 trang); cả hai log không còn chỗ tràn. Không có phép tính mới. Lý do: người dùng (và nhận xét của điều phối cũ) thấy bài "phân tích xong rồi để đó", bốn kết luận đều là phát hiện, không có việc nào để người nghe quyết định.
   - **Trang 9:** bốn kết luận + ba giới hạn (bỏ dòng Khuyến nghị và cột Đề xuất, chuyển sang trang 10). Kết luận 3 thêm lại vế "nên muốn giảm tiếp cần thông tin riêng của từng BĐS". Kết luận 4: đổi "hiệu quả hơn thông tin người đăng tự khai" thành "thay được thông tin người đăng tự khai" (mức đã chốt ở v12; điều phối viết lệch ở v13) và thêm phạm vi "(bộ dữ liệu thứ hai)".
   - **Trang 10:** bảng bốn ứng dụng xếp theo mức có bằng chứng (sàng lọc khu vực chưa có dữ liệu giá; ước giá tham khảo ở nơi đã có tin rao; định giá từng BĐS theo vị trí riêng: chưa dùng được; kiểm giá chào bán: không nên dùng), mỗi dòng có căn cứ là số đã có trên slide hoặc phụ lục (16% thay vì 31% và tương quan thứ hạng 0,93 ở phụ lục 4d; 11–15% trên tập test; 31,6% xuống 25,8%). Hai đề xuất: lưu tọa độ khi nhập BĐS nhà thấp tầng; thử lại trên giá giao dịch của một khu nhà thấp tầng, đặt trước mức giảm tối thiểu. Cột "Dùng được tới đâu" là nhận định của điều phối dựa trên mức sai số, không phải kết quả đo; đã ghi trong ghi chú người nói. Không ghi con số ước lượng công sức ("100 BĐS", "2 tuần") vì không có căn cứ.
   - **Sửa lỗi ghi chú trang 3:** bản v12–v15 ghi mô hình cuối "có tọa độ, tiện ích OSM"; đúng ra chỉ mô hình cuối Đà Nẵng (v8) có, còn TP. HCM (h8s) và Hà Nội (hn_7e) chỉ có mức giá khu vực (BAO_CAO_TUAN4 Bảng 2). Thêm câu trả lời sẵn: ở Đà Nẵng, mô hình không dùng thông tin vị trí 28,8%, thêm mọi thông tin vị trí 13,9% (`lam_viec/mdape_vi_tri.csv`, tập huấn luyện).
   - **Lỗi kỹ thuật gặp phải:** trong beamer, khối `{...}` đặt ngay sau `\begin{frame}{tiêu đề}` bị hiểu là phụ đề của trang và biến mất; phải mở đầu thân trang bằng lệnh khác (`\begingroup`).
   - Tài liệu đi kèm: `docs/geo/loi_noi_v16.md`; `docs/geo/CAU_HOI_PHAN_BIEN_v15.md` cập nhật theo v16 (câu 5 sửa, thêm câu 27–29).

## 09/12/2026: sau buổi trình bày, geo_sim (phân tích sau; ghi TRƯỚC KHI CHẠY)

496. **Khai báo TRƯỚC KHI CHẠY geo_sim (09/12): OSM đúng đến đâu, và kiểm lại đa giác cấp BĐS. Phân tích sau, chỉ xác thực chéo trên phần phát triển; không mở tập kiểm tra cuối nào, không đổi mô hình cuối.** Nguồn: hai câu hỏi của cấp trên sau buổi trình bày 08/12. Giao việc: `docs/giao_viec/20261209_geo_sim.md` (người dùng soạn ở máy kia; điều phối thêm mục "Bổ sung của điều phối"). Vai: tab code chạy và viết báo cáo; điều phối ghi điểm này, kiểm độc lập, ghi kết quả.
   - **Việc 1, SIMEX cho OSM (bộ thứ hai, phần phát triển 38.480 tin, khung geo_q):** chỉ xóa điểm tiện ích OSM (POI), không xóa mạng đường; cột vi mô hẻm và cột tính từ đường giữ nguyên. Mức xóa p = 0, 10%, 20%, 40%; hai kiểu: ngẫu nhiên và lệch (xóa nhiều hơn ở nơi OSM thưa); mỗi mức 3 lần xóa (seed 42, 43, 44), lấy trung bình.
     - **Số chính:** Δ_OSM(p) = MdAPE(B, E+ có OSM đã xóa p) − MdAPE(B, E+ bỏ hết cột tiện ích OSM). Số phụ (theo spec gốc): E+ − U ở từng p (lẫn phần của tọa độ, chỉ để tham khảo).
     - **Kiểm khớp trước:** p = 0 phải tái tạo (B, E+) 26,45% (geo_q), lệch ≤ 0,1 điểm %; không khớp thì dừng.
     - **Ước đoán:** Δ_OSM(0) trong [−2,0; −0,4] điểm % (căn cứ: Đà Nẵng, OSM thêm sau tọa độ −1,1 ở S1; tự tin thấp). Xóa ngẫu nhiên: Δ_OSM(40%) − Δ_OSM(0) trong [0; +0,4] (đặc trưng đếm, khoảng cách tới gần nhất chịu được xóa thưa; tự tin thấp–vừa). Xóa lệch: trong [−0,3; +0,3] (tự tin thấp).
     - **Luật đọc** (so cặp Δ_OSM(40%) với Δ_OSM(0), bootstrap 1.000 lần theo đơn vị): KTC > 0 → OSM càng đủ thì càng giảm sai số, **bác** nghi ngờ "cải thiện do nhiễu" về chiều. KTC chứa 0 → mô hình không nhạy với OSM thiếu ngẫu nhiên tới 40%; không kết luận về chiều. KTC < 0 → bất thường, kiểm lỗi trước khi đọc. Riêng xóa lệch: nếu Δ_OSM ở kiểu lệch âm hơn rõ so với kiểu ngẫu nhiên cùng p (KTC của hiệu không chứa 0) → chính kiểu OSM thiếu theo mức đô thị mang tín hiệu giá, nghi ngờ đúng một phần.
     - **Giới hạn ghi sẵn:** SIMEX chỉ cho chiều và độ dốc theo mức xóa; không biết OSM đang thiếu bao nhiêu thì không ngoại suy được tới "OSM đúng 100%". Ngoại suy về p âm chỉ để minh họa, không là số chính.
   - **Việc 2, đối chiếu mô tả với OSM (Đà Nẵng, mô tả đã che số):** 4 loại (chợ, trường, kênh/mương, biển/sông); ngưỡng 500 m, thêm 1 km cho biển/sông. Tỉ lệ "tin nói gần mà OSM không có trong ngưỡng" là **mức trần** của phần OSM bỏ sót (gộp OSM thiếu, tin nói quá, vị trí cấp đơn vị), không phải mức tối thiểu. Mốc so: xáo mô tả giữa các tin trong cùng quận.
     - **Ước đoán** (tự tin thấp): tỉ lệ không khớp với chợ 20–45%, trường 10–30%, biển/sông (1 km) 5–20%; mốc xáo cao hơn thật ít nhất 10 điểm % ở mỗi loại.
     - **Luật đọc:** chỉ mô tả, không giữ hay bỏ thành phần nào. Loại nào thật không thấp hơn xáo rõ (KTC bootstrap theo đơn vị chứa 0) → phép đối chiếu không phân biệt được với ngẫu nhiên cho loại đó, không dùng số của loại đó.
   - **Việc 3, nhóm D của geo_t với xác thực chéo chia theo ô không gian 2 km (bộ thứ hai, phần phát triển):** fold theo ô 2 km, 5 fold, seed 42; mức giá khu vực tính lại trong fold mới. Báo cả MdAPE gốc dưới cách chia mới.
     - **Ước đoán:** Δ của nhóm D trong [−0,6; 0,0], điểm giữa −0,3 (so với −0,71 khi chia theo đơn vị; tự tin thấp).
     - **Luật đọc:** KTC không chứa 0 và Δ ≤ −0,3 → lợi ích nhỏ có thật, tập test 5.927 tin không đủ lớn để thấy. KTC chứa 0 → không xác nhận; lợi ích cũ có thể do cách chia lạc quan. Không đổi luật sau khi thấy số.
   - Việc 4 (Overture) chưa khai báo; chỉ làm khi người dùng duyệt tải dữ liệu, sẽ ghi điểm riêng.

497. **Khảo sát nguồn geo_ng (09/12): mở rộng quyền cào ra ngoài luồng `vin2`, chỉ ở mức khảo sát và mẫu nhỏ.** Người dùng đồng ý 09/12: khảo sát rộng hơn 2 trang đã đề xuất để tăng khả năng tìm được nguồn tin rao có tọa độ từng tin; tìm nguồn đa giác thửa đất (hướng cấp trên gợi ý, trong công ty chưa ai làm); xem trang "My Ocean City" cho phân khúc chủ đầu tư V. Giao việc: `docs/giao_viec/20261209_geo_ng.md`; chạy song song geo_sim ở tab code khác.
   - **Phạm vi:** ≥ 15 trang tin rao; cổng quy hoạch TP. HCM (ưu tiên), Đà Nẵng, Hà Nội; trang bản đồ thương mại; mẫu ≤ 30 tin mỗi trang mỗi thành phố; thửa đất tối đa một ô ≤ 1 km². Không cào toàn bộ. Giới hạn như vin2_b: requests, ≥ 5 giây/lượt, không trình duyệt tự động để qua chặn, không đăng nhập, không gọi đường dẫn bị Disallow, không lưu thông tin người đăng.
   - **Ngưỡng "nguồn tọa độ tốt" (đặt trước):** ≥ 50% tin mẫu cách đường ghi trong tin ≤ 50 m, ≤ 20% tin cùng (đường, phường) trùng tọa độ (< 5 m), ước ≥ 3.000 tin nhà đất ở ít nhất một thành phố. Phép trùng tọa độ là phép phân biệt chính (tọa độ mã hóa từ tên đường cũng nằm sát đường, bài học Meeyland ở geo_b).
   - **Ước đoán** (tự tin thấp): 0–2 trang đạt ngưỡng; cổng quy hoạch chính thức có lớp thửa nhưng chỉ cho xem từng thửa, không cho lấy hàng loạt (≥ 60%).
   - **Định hướng người dùng chốt 09/12:** bỏ mục tiêu MdAPE 9%. Đề tài không nhằm tối ưu hiệu năng; mỗi thông tin vị trí đứng riêng chứng minh được là giảm sai số là đủ. Hướng thửa đất cũng đọc theo cách đó: câu hỏi là "thông tin thửa có giảm sai số thêm, so trong cùng mô hình, không", với luật đặt trước như các phép thử khác. Kết quả bằng 0 vẫn được báo như kết quả.
   - **Khóa DeepSeek cũ:** còn trong lịch sử git của `archive/old/Untitled4.ipynb` (bản hiện tại đã che, commit `611280e`); kho không có remote; `du_an.zip` lấy từ `git archive HEAD` nên không chứa. Chưa viết lại lịch sử vì sẽ đổi mã mọi commit, làm hỏng 101 chỗ trích mã commit trong 20 file md (có mã commit khóa tập kiểm tra cuối geo_q). Chờ người dùng chọn.

498. **Kết quả geo_sim Việc 1–3 (09/12; khai báo ở điểm 496; phân tích sau, chỉ CV phần phát triển).** Báo cáo: `docs/giao_viec/geo_sim_ket_qua.md`; bảng `results/geo/sim1_bang.csv`, `sim1_cap.csv`, `sim1_phu.csv`, `sim2_bang.csv`, `sim3_bang.csv`; hình `figures/fig_geo_sim1_simex.png`. Điều phối đã đối chiếu mọi số chính trong báo cáo với các bảng: khớp. Sự cố vai: tab code lúc đầu tự ghi một điểm 496 thứ hai và một dòng chỉ mục, rồi tự gỡ; điều phối kiểm: chỉ còn một điểm 496 (của điều phối), chỉ mục không đổi.
   - **Việc 1 (bộ thứ hai):** kiểm khớp p = 0 đạt (26,453%). Δ_OSM(0) = −0,23 [−0,58; +0,14] (fold seed 43: −0,39 [−0,74; −0,05]), **ngoài và nhỏ hơn** khoảng ước đoán [−2,0; −0,4]. Δ_OSM(40%) − Δ_OSM(0): ngẫu nhiên −0,00 [−0,22; +0,20], lệch +0,07 [−0,21; +0,30]; lệch − ngẫu nhiên chứa 0 ở mọi p (p = 20%: −0,11 [−0,24; +0,01]). Theo luật 496: không nhạy, không kết luận về chiều. E+ − U giữ 98–102% ở mọi mức xóa.
     - **Điều phối đọc thêm:** khi đã có tọa độ, tiện ích OSM gần như không góp gì ở bộ thứ hai, nên xóa bớt cũng không đổi gì; phép này **ít lực** cho câu hỏi của cấp trên. Câu hỏi thật nằm ở Đà Nẵng, nơi OSM góp nhiều (đứng riêng −14,7 ở S1; thêm sau tọa độ ở S2 −3,4, geo_n) → phép tiếp theo ở điểm 499. Câu "mức giảm đến từ tọa độ và mạng đường" trong báo cáo: phần "mạng đường" chưa được kiểm riêng (cột từ đường không bị xóa); khi trích dẫn chỉ ghi "đến từ tọa độ".
   - **Việc 2 (Đà Nẵng, mô tả, mức trần OSM bỏ sót):** chợ 500 m 33,9% (xáo cùng quận 43,5%; hiệu −9,6 [−12,4; −7,0]); trường 12,1% (14,2%; −2,1 [−3,5; −0,9]); biển/sông 1 km 3,4% (11,0%; −7,6 [−9,1; −6,1]); "chợ rộng" hiệu chứa 0 → không dùng; kênh/mương 95 tin → thô. Ước đoán: chợ 20–45% (trúng), trường 10–30% (trúng), biển/sông 5–20% (thật 3,4%, thấp hơn); "xáo cao hơn thật ≥ 10 điểm %" chỉ đúng gần với chợ (9,6) và không đúng với trường.
   - **Việc 3 (nhóm D geo_t, chia ô 2 km):** −0,55 [−0,88; −0,25] (bootstrap theo ô: [−0,92; −0,23]), giữ 77% của −0,71 chia theo đơn vị. Luật 496: **lợi ích nhỏ có thật**; tập kiểm tra 5.927 tin (−0,01 [−0,64; +0,76]) không mâu thuẫn vì KTC của nó chứa −0,55. Tách vùng không ổn định (TP. HCM cũ −0,05 khi chia theo đơn vị, −0,65 khi chia ô 2 km) → chỉ số gộp đứng vững. Ước đoán [−0,6; 0,0], điểm giữa −0,3: trúng khoảng, lệch điểm giữa 0,25.
   - Đề xuất phụ lục "7e" của tab code: **chưa duyệt**, chờ phép ở Đà Nẵng (điểm 499) vì số của bộ thứ hai chưa trả lời đúng câu hỏi.

499. **Khai báo TRƯỚC KHI CHẠY geo_sim2 (09/12): OSM sai thì sao, ở Đà Nẵng nơi OSM góp nhiều; độ bền của nhóm D. Phân tích sau, chỉ CV.** Giao việc `docs/giao_viec/20261209_geo_sim2.md`. Người dùng yêu cầu khai phá sâu và rộng tiếp theo các hướng geo_sim.
   - **A. SIMEX ở Đà Nẵng, ba mốc của geo_n:** (i) OSM đứng riêng S1 (L0 + OSM so với L0; gốc −14,72); (ii) OSM đứng riêng S2 (gốc −14,23); (iii) OSM thêm sau tọa độ, S2 (gốc −3,42). Ba kiểu nhiễu: xóa ngẫu nhiên, xóa lệch (nơi OSM thưa), **dời điểm** (lệch 50, 100, 200 m), **thêm điểm giả** (10, 20, 40% số điểm, đặt ở nút đường OSM ngẫu nhiên). Xóa p = 10, 20, 40, 60%. Mỗi mức 3 lần (seed 42, 43, 44) lấy trung bình; kiểm khớp p = 0 với geo_n (lệch ≤ 0,15 điểm %).
     - **Ước đoán** (tự tin thấp): xóa ngẫu nhiên 40%, (i) giữ 75–95% mức giảm, (ii) 60–100%, (iii) 50–100%; dời 100 m, (i) giữ ≥ 80%; thêm điểm giả 40%, (i) giữ 70–95%.
     - **Luật đọc:** so cặp Δ(nhiễu) với Δ(0), bootstrap 1.000 lần theo đơn vị (S2: theo phường). Mức giảm co lại có KTC không chứa 0 → OSM sạch hơn thì giảm nhiều hơn, **bác** nghi ngờ "cải thiện do nhiễu" về chiều; báo độ dốc làm số chính, ngoại suy chỉ minh họa. KTC chứa 0 → không nhạy. Kiểu lệch âm hơn kiểu ngẫu nhiên rõ → nghi ngờ đúng một phần. Mức giảm **tăng** khi thêm nhiễu → kiểm lỗi trước khi đọc.
   - **B. OSM thiếu chợ có đi kèm sai số lớn hơn không (Đà Nẵng, mô tả):** trong các tin nói "gần chợ", so |sai số| OOF của L3 S1 giữa nhóm "OSM không có chợ trong 500 m" và "có", so trong cùng quận, bootstrap theo đơn vị. Ước đoán hiệu MdAPE 0 đến +1,5 điểm % (tự tin thấp). Luật: chỉ mô tả; KTC dương không chứa 0 → "nơi OSM thiếu chợ thì sai số lớn hơn", không nói nhân quả.
   - **C. Độ bền nhóm D (bộ thứ hai):** chia ô 1, 2, 5 km × fold seed 42, 43, 44 (9 cấu hình). Ước đoán: 1 km −0,6 đến −0,7; 5 km −0,3 đến −0,6. Luật: "đứng vững" nếu ≥ 7/9 cấu hình KTC không chứa 0 và trung vị Δ ≤ −0,3; ≤ 4/9 → "không vững", rút lại câu "lợi ích nhỏ có thật" ở điểm 498.
   - **D. Overture Places (Việc 4 cũ):** chưa chạy; cần cài `duckdb` và tải dữ liệu → hỏi người dùng (tên, nguồn, dung lượng). Khai báo riêng khi được duyệt.

500. **Khai báo TRƯỚC KHI CHẠY geo_ov (09/12): OSM đầy đủ tới đâu (so với Overture Places), và OSM đầy đủ hơn thì mức giảm sai số có lớn hơn không, bằng dữ liệu thật thay cho mô phỏng. Phân tích sau, chỉ CV.** Người dùng duyệt 09/12 ("cài thoải mái"): cài `duckdb` (PyPI), tải Overture Places khung Việt Nam (Overture Maps Foundation, GeoParquet trên kho công khai, giấy phép CDLA Permissive 2.0; ghi mã bản phát hành). Lưu `data/external/overture/` (ngoài git); giới hạn tải 1 GB, quá thì dừng hỏi. Giao việc `docs/giao_viec/20261209_geo_ov.md`, tab code thứ ba.
   - **D1. Độ đầy đủ của OSM (bắt–thả–bắt lại):** Đà Nẵng và TP. HCM cũ; theo loại (chợ, trường, bệnh viện/phòng khám, siêu thị/cửa hàng tiện lợi, ngân hàng/ATM, quán ăn/cà phê, công viên) và theo quận. Ghép cùng loại trong 50 m (độ nhạy 25, 100 m). Độ đầy đủ OSM ≈ (số điểm Overture có điểm OSM khớp) / (số điểm Overture); ước tổng Lincoln–Petersen. **Giả định hai nguồn lập độc lập phải ghi rõ** (Overture có lấy một phần từ OSM → độ đầy đủ bị thổi lên; tab code kiểm trường nguồn của Overture và loại điểm có nguồn OSM khỏi phép này). Chỉ mô tả.
     - **Ước đoán** (tự tin thấp): toàn bộ 15–45%; trường 40–80%; chợ 25–60%; quán ăn/cà phê < 25%; nội thành cao hơn ngoại thành.
   - **D2. Thay OSM bằng OSM ∪ Overture ở Đà Nẵng, ba mốc geo_n** (i) OSM đứng riêng S1, (ii) đứng riêng S2, (iii) thêm sau tọa độ S2. Gộp: điểm Overture có độ tin ≥ 0,5 (bản phụ ≥ 0,8), không khớp điểm OSM cùng loại trong 50 m thì thêm vào; tính lại cùng bộ cột như OSM. Số chính: Δ(gộp) − Δ(OSM) ở mỗi mốc, so cặp, bootstrap 1.000 lần theo đơn vị (S2 theo phường). Bản phụ: chỉ Overture thay hẳn OSM.
     - **Ước đoán** (tự tin thấp): (i) trong [−1,0; +0,5]; (ii) trong [−2,0; +1,0]; (iii) trong [−1,0; +0,5].
     - **Luật đọc:** KTC âm không chứa 0 → tiện ích đầy đủ hơn thì giảm sai số nhiều hơn (bằng chứng dữ liệu thật **bác** nghi ngờ "cải thiện do nhiễu"). KTC chứa 0 → độ đầy đủ ở mức hiện có không quyết định mức giảm. KTC dương không chứa 0 → nguồn thêm vào nhiễu hơn, làm hại. Chỉ đọc mốc nào có kiểm khớp p = 0 đạt (lệch ≤ 0,15 so với geo_n).

501. **Kết quả geo_ng (09/12; phạm vi điểm 497): chưa có nguồn tin rao nào chắc chắn đạt ngưỡng tọa độ "tốt"; không có nguồn đa giác thửa lấy hàng loạt.** Báo cáo `docs/giao_viec/geo_ng_ket_qua.md`; `results/geo/ng_nguon.csv` (26 dòng), `ng_kiem_toa.csv`. 244 lượt tải, 24 tên miền. Điều phối đối chiếu `ng_kiem_toa.csv`: khớp.
   - **A:** chỉ guland và nhadat.cafeland có tọa độ từng tin. guland: không trùng tọa độ cùng (đường, phường) ở Đà Nẵng, TP. HCM (Hà Nội 38,5%); cách đường ≤ 50 m: TP. HCM 12/24 = 50% (đúng biên, mẫu nhỏ), Đà Nẵng 44%, Hà Nội 19% → không đạt chắc. cafeland: Hà Nội 13/30 tin dồn về một điểm mặc định; 10–27% tin có tên đường → phép trùng không đo được. Ước đoán "0–2 trang đạt": trúng (0, hoặc 1 nếu tính guland TP. HCM đúng biên).
   - **B:** cổng quy hoạch TP. HCM có lớp thửa (ranh, số tờ, số thửa, diện tích) nhưng chỉ qua API nội bộ không tài liệu, từng điểm; Đà Nẵng, Hà Nội không kết nối được; trang thương mại chỉ ảnh lát hoặc API bị Disallow; không có bộ địa chính mở. Ước đoán "cổng chính thức chỉ cho xem từng thửa": trúng.
   - **C:** myoceancity.vn: công cụ bán hàng trả phí cho môi giới (ĐT1, ĐT7, ĐT17); khách xem được bảng hàng sơ cấp (mã căn, tầng, diện tích, hướng, view, trạng thái), giá phải đăng nhập → không dùng để định giá; có thể làm bảng thuộc tính căn nối với OneHousing.
   - **Quyết định của điều phối:** (1) **đã xóa** 24 thư mục HTML thô trong `data/raw/geo_ng/` (63 MB, có tên và số điện thoại người đăng, trái quy ước dự án mục 7); giữ các file mẫu CSV (chỉ cột cho phép; đã kiểm tiêu đề cột). (2) **Không cào guland**: điều khoản có câu hạn chế khai thác dữ liệu, chất lượng tọa độ chưa đạt chắc. (3) API thửa TP. HCM: cho **thử 50 điểm** (điểm 503), quyết định quy mô lớn hơn sau.

502. **Kết quả geo_ov (09/12; khai báo điểm 500): OSM ở Đà Nẵng chỉ chứa ~12% số tiện ích Overture, nhưng gộp thêm Overture (gấp ~3,6 lần số điểm) không đổi mức giảm sai số ở cả ba mốc.** Báo cáo `docs/giao_viec/geo_ov_ket_qua.md`; `results/geo/ov_*.csv`, `ov_tuong_quan_hang.txt`; hình `figures/fig_geo_ov_d2.png`. Overture bản 2026-11-18.0, 101 MB, 2,30 triệu điểm khung Việt Nam; 0% điểm có nguồn OSM. Kiểm khớp p = 0: lệch 0,00 ở cả ba mốc. Điều phối đối chiếu `ov_d1_nhom.csv`, `ov_d1_khop_gia.csv`, `ov_d2_bang.csv`: khớp.
   - **D1:** độ đầy đủ OSM (50 m, 7 nhóm) Đà Nẵng 12,4% [9,9; 14,7], TP. HCM cũ 7,2% [6,3; 8,4] (ước đoán 15–45%: **thấp hơn khoảng**). Ngân hàng/ATM cao nhất (37%, 27%), bệnh viện/phòng khám thấp nhất (4%). Kiểm tay 14/20 cặp "khớp" là hai cơ sở khác nhau gần nhau; phép dịch 300 m (tab code thêm **sau khi thấy số**, ngoài giao việc) trừ khớp tình cờ còn 5,9% và 3,5% → giữ làm số phụ, ghi rõ là thêm sau; số chính theo khai báo là 12,4% và 7,2%.
   - **D2 (Δ(gộp) − Δ(OSM), điểm %):** (i) S1 −0,09 [−0,25; +0,05]; (ii) S2 +0,18 [−0,25; +0,57]; (iii) S2 +0,34 [−0,06; +0,79]; bộ ≥ 0,8 và "chỉ Overture" cũng chứa 0 về MdAPE ở mọi mốc; seed 43 mốc (i) như vậy. Ước đoán (i) [−1,0; +0,5], (ii) [−2,0; +1,0], (iii) [−1,0; +0,5]: **trúng cả ba**. Luật 500: **độ đầy đủ ở mức hiện có không quyết định mức giảm**. Cách giải thích khả dĩ (tab code): OSM thưa nhưng vẫn xếp đúng thứ tự khu nhiều, ít tiện ích; tương quan hạng cột đếm OSM với cột đếm sau gộp 0,86–0,97 (tính trên 43.187 tin phát triển; lần đầu tính cả dòng tập kiểm tra, chỉ đặc trưng, không giá; đã tính lại).
   - Tín hiệu phụ: "chỉ Overture" (độ tin ≥ 0,5) mốc (ii) PPE10 −0,97 [−1,72; −0,12], MdAPE +0,35 [−0,01; +0,70] → điểm độ tin thấp có thể làm kém đi ở phường chưa có tin rao; một phép trong nhiều phép, không kết luận.
   - Bảng chuyển loại: chấp nhận hai lựa chọn của tab code (grocery_store vào siêu thị/cửa hàng tiện lợi vì bản này không có loại siêu thị riêng; bar/pub vào quán ăn/cà phê); không chạy lại.
   - **Gộp với geo_sim (điểm 498):** làm OSM tệ đi (bộ thứ hai) và làm OSM đầy đủ hơn bằng dữ liệu thật (Đà Nẵng) đều không đổi mức giảm. Trả lời cấp trên: chưa thấy dấu hiệu mức cải thiện do nhiễu của OSM; OSM đầy đủ hơn cũng không giảm thêm. Đang chờ geo_sim2 (SIMEX Đà Nẵng) để chốt.

503. **Khai báo TRƯỚC KHI CHẠY geo_thua (thử 50 điểm, 09/12): tọa độ bộ thứ hai có ghép đúng thửa đất qua API cổng quy hoạch TP. HCM không.** Giao việc `docs/giao_viec/20261209_geo_thua.md` (tab geo_ng).
   - **Phạm vi:** đúng 50 tin nhà riêng/đất ở TP. HCM cũ, **phần phát triển** bộ thứ hai (loại id tập kiểm tra cuối geo_q), chọn ngẫu nhiên seed 42. Mỗi lượt ≥ 5 giây, không đăng nhập, không dùng khóa hay token lấy từ mã trang; nếu API đòi khóa, bị Disallow hoặc bị chặn → dừng. Chỉ lưu: id tin, mã thửa, diện tích thửa, đa giác thửa, khoảng cách điểm tới ranh thửa.
   - **Số đo:** tỉ lệ có thửa trả về; tỉ lệ |diện tích thửa / diện tích tin − 1| ≤ 20% (và ≤ 50%); trung vị tỉ lệ diện tích.
   - **Ước đoán** (tự tin thấp): có thửa 80–100%; diện tích lệch ≤ 20%: 25–50%.
   - **Luật đọc:** ≥ 40% khớp ≤ 20% → tọa độ đủ để ghép thửa; điều phối trình người dùng quyết định chạy rộng hơn (vd. 2.000 điểm, ~3 giờ). < 25% → tọa độ bộ thứ hai không đủ chính xác để ghép thửa; dừng hướng thửa trên bộ dữ liệu này. Ở giữa → tăng mẫu lên 200 điểm rồi đọc lại bằng cùng ngưỡng.

504. **Khai báo TRƯỚC KHI CHẠY geo_ov3 (09/12): tiện ích đầy đủ hơn có giúp ở cấp từng BĐS không (bộ thứ hai, có tọa độ từng tin).** Lý do: geo_sim cho thấy ở bộ thứ hai tiện ích OSM thêm sau tọa độ chỉ −0,23 (chứa 0), nhưng OSM ở TP. HCM cũ chỉ đủ ~7%; khoảng cách tới tiện ích gần nhất ở cấp từng nhà có thể nhạy với độ đầy đủ hơn ở cấp đơn vị. Giao việc `docs/giao_viec/20261209_geo_ov3.md` (tab geo_ov).
   - Khung geo_sim Việc 1 (B, E+; phần phát triển 38.480 tin; GroupKFold 5 theo đơn vị, seed 42). So: E+ bỏ cột tiện ích; E+ với OSM (gốc); E+ với OSM ∪ Overture (≥ 0,5; bản phụ ≥ 0,8). Kiểm khớp: E+ gốc 26,453%.
   - **Số chính:** Δ(gộp) − Δ(OSM), so cặp, bootstrap 1.000 lần theo đơn vị; tách TP. HCM cũ / ngoài.
   - **Ước đoán** (tự tin thấp): [−0,6; +0,2].
   - **Luật đọc:** như điểm 500: KTC âm không chứa 0 → tiện ích đầy đủ hơn giúp ở cấp từng BĐS; chứa 0 → không quyết định; dương → hại.

505. **geo_thua dừng ở điểm 1 (09/12; khai báo điểm 503): API cổng quy hoạch TP. HCM trả HTTP 200 với nội dung "The land is temporarily locked!".** Báo cáo `docs/giao_viec/geo_thua_ket_qua.md`, log `results/geo/th_log.txt`, mẫu `results/geo/th_mau.csv` (50 tin, ghi trước khi gọi). 2 lượt gọi. Không có số đo, chưa đọc được theo luật 503.
   - **Quyết định của điều phối:** cho gọi thêm **tối đa 5 điểm** ở 5 quận khác nhau, **cùng điểm cuối**, ≥ 5 giây/lượt (giống một người dùng bấm vài chỗ trên bản đồ, không phải lách). Không thử điểm cuối khác (`aZNew`). Nếu ≥ 3/5 điểm trả "locked" hoặc lỗi quyền → dừng hẳn hướng thửa trên bộ thứ hai, ghi kết luận "nguồn thửa không truy cập được". Nếu đa số trả thửa → chạy đủ 50 điểm, đọc theo luật 503; điểm "locked" tính là không có thửa và báo riêng.
   - **Sự cố tuân thủ:** khi tìm file khóa, tab code chạy `head` trên `data/lockbox/geo_q_test_ids.csv`, in ra tên cột và một mã id. File chỉ có cột id, không có giá hay dữ liệu tin; không ảnh hưởng đánh giá. Nhắc: chỉ đọc cột id bằng code, không in nội dung file khóa.

506. **Khai báo TRƯỚC KHI CHẠY geo_qhkt (09/12): khảo sát qhkt.hochiminhcity.gov.vn và lớp "ranh khu đất biệt thự" (Google My Maps công khai của Sở Quy hoạch – Kiến trúc TP. HCM, ~508 đa giác, đăng 03/07/2025).** Người dùng gợi ý. Tab geo_ng làm sau geo_thua.
   - **Khảo sát:** robots.txt, điều khoản, các lớp có trên trang (ranh đồ án quy hoạch, dự án, …), cách tải (KML/GeoJSON/dịch vụ bản đồ), dung lượng; không cào, không đăng nhập, ≥ 5 giây/lượt; tệp > 50 MB thì hỏi.
   - **Lớp biệt thự:** tải KML công khai của My Maps (nếu tác giả cho tải). Đếm số tin bộ thứ hai (phần phát triển, TP. HCM cũ) nằm trong lô; tách theo nhóm phân loại.
   - **Ước đoán:** 10–80 tin rơi vào lô biệt thự (tự tin thấp). **Luật:** < 50 tin hoặc < 50 đơn vị → chỉ mô tả (đếm, trung vị giá/m² so với tin cùng đơn vị ngoài lô), **không** ước hiệu ứng, không đưa vào mô hình. ≥ 50 → điều phối khai báo phép đo riêng trước khi đo.

507. **Kết quả geo_ov3 (09/12; khai báo điểm 504): số chính chứa 0 → theo luật, độ đầy đủ tiện ích không quyết định mức giảm ở cấp từng BĐS; chiều nhất quán âm nhưng nhỏ.** Báo cáo `docs/giao_viec/geo_ov3_ket_qua.md`; `results/geo/ov3_bang.csv`; hình `figures/fig_geo_ov3_hieu.png`. Kiểm khớp E+ 26,453% (lệch 0,000). Điều phối đối chiếu `ov3_bang.csv`: khớp.
   - Δ(gộp ≥ 0,5) − Δ(OSM): **−0,34 [−0,70; +0,06]** (fold seed 42, số chính); seed 43 −0,40 [−0,77; −0,07]; TP. HCM cũ −0,68 [−1,21; −0,21] và −0,57 [−1,11; −0,22] (tách nhóm, chưa hiệu chỉnh nhiều phép so); 12/12 phép so gộp − OSM âm. Ước đoán [−0,6; +0,2]: trúng.
   - **Điều phối đọc thêm:** so với bản bỏ hẳn cột tiện ích, gộp −0,56 [−0,93; −0,15] (gộp cả bộ; số phụ, không khai báo là số chính). Ở TP. HCM cũ, cột OSM so với bỏ cột tiện ích là **+0,42 [−0,01; +0,74]** (seed 43 +0,28), gộp so với bỏ cột −0,26 [−0,80; +0,15] → ở TP. HCM, phần "gộp tốt hơn OSM" chủ yếu là gỡ lại chỗ OSM thưa làm hại, chưa phải lợi thêm so với không có tiện ích.
   - **Quyết định:** cho chạy fold seed 44, 45, 46 làm **mô tả độ ổn định**; kết luận theo luật 504 (fold 42) **không đổi** dù kết quả thêm thế nào; chỉ được viết "x/5 seed âm, y/5 KTC không chứa 0". Khung lấy điểm Overture (khung bao các tin nới 0,2°) chấp nhận.

508. **Khai báo TRƯỚC KHI CHẠY geo_gl (09/12): thử guland.vn làm nguồn tọa độ từng tin, kiểm lại với mẫu lớn, nếu đạt thì lấy tin nhà đất Đà Nẵng.** Người dùng yêu cầu ("thử web guland đi") sau khi điều phối đề xuất không cào (điểm 501).
   - **Tình trạng điều khoản:** robots.txt chỉ cấm `/saved/`, `/tin-xac-thuc/`, `/tin-doc-quyen/`, `/tin-da-dang-*/`, `/tin-da-luu-*/`. Trang điều khoản và quy chế trả 403 với truy cập tự động (09/12), không đọc lại được; geo_ng trước đó đọc được: cấm robot "can thiệp hạ tầng kỹ thuật, thay đổi số dư Credit", có câu "hạn chế khai thác dữ liệu" (vùng xám). Người dùng chấp nhận rủi ro này; dùng phi thương mại, chỉ trên máy cục bộ, không chia sẻ dữ liệu.
   - **Giới hạn:** requests, User-Agent tự khai báo, ≥ 6 giây/lượt, 1 kết nối; chỉ đường dẫn không bị Disallow; không đăng nhập, không trình duyệt tự động, không gọi điểm cuối nạp thêm nếu nó đòi khóa; gặp 403/429/captcha/thử thách Cloudflare → **dừng ngay**. Không lưu HTML; đọc trong bộ nhớ, chỉ ghi: mã tin, lat, lon, đường, phường, quận, loại BĐS, diện tích, giá, ngày đăng, mặt tiền/hẻm nếu có. Không lưu tên, số điện thoại, ảnh người đăng.
   - **Bước 1 (kiểm lại):** 100 tin mỗi thành phố (Đà Nẵng, TP. HCM), lấy từ trang theo đường (tên đường của trang = đường tham chiếu). Ngưỡng như điểm 497: ≥ 50% tin cách đường ≤ 50 m **và** ≤ 20% tin cùng (đường, phường) trùng tọa độ. Ước đoán (tự tin thấp): Đà Nẵng 45–70% cách đường ≤ 50 m; trùng < 5%.
   - **Bước 2 (chỉ khi Đà Nẵng đạt):** lấy toàn bộ tin nhà đất Đà Nẵng có tọa độ (ước ~9.400 tin), tối đa 4 giờ. Chưa huấn luyện mô hình; phép đo dùng dữ liệu này sẽ khai báo riêng.

509. **Kết quả geo_thua (09/12; khai báo 503, quyết định 505): 50 điểm, có thửa 33/50 (66%); diện tích thửa lệch ≤ 20% so với tin 9/50 = 18% (9/33 = 27,3% nếu tính trên tin có thửa).** Báo cáo `docs/giao_viec/geo_thua_ket_qua.md`; `results/geo/th_tong_hop.csv`. Điều phối đối chiếu: khớp. Thăm dò: 3/3 điểm ở 3 quận trả thửa → "locked" là khóa riêng một số thửa (4/50), không khóa dịch vụ; tab code dừng thăm dò ở 3 lượt (trong giới hạn 5). 51 lượt gọi, cùng điểm cuối; 13 phản hồi không phải JSON (không lưu thô, chưa rõ loại).
   - Ước đoán: có thửa 80–100% (thật 66%, thấp hơn); lệch ≤ 20% 25–50% (thật 18% hoặc 27%, thấp hơn hoặc sát biên dưới).
   - **Điều phối ghi nhận lỗi khai báo:** điểm 503 không nói rõ mẫu số của tỉ lệ khớp (50 tin hay tin có thửa). Mẫu số 50 → 18% < 25% → dừng; mẫu số 33 → 27,3% → "ở giữa", luật bảo tăng lên 200 điểm. Không chọn cách đọc theo số đã thấy: cả hai cách đều **không** đạt mức "đủ" (≥ 40%).
   - **Quyết định (nhận định của điều phối, không phải kết quả luật):** không tăng lên 200 điểm. Lý do: 21/33 thửa trả về lớn gấp ≥ 2 lần BĐS trong tin (trung vị diện tích thửa 2.082 m² so với 159 m²; tỉ lệ trung vị 4,6) → lỗi chính có vẻ ở lớp thửa (thửa gốc chưa tách, thửa dự án) hoặc tọa độ rơi sang thửa lớn bên cạnh, thêm mẫu không tách được nguyên nhân mà tốn thêm 150 lượt gọi API nội bộ. Kết luận: **ghép thửa bằng tọa độ bộ thứ hai qua API cổng TP. HCM chưa dùng được**. Khi khớp thì khớp đúng lô (9 ca). Có thể thử lại nếu có tọa độ tin chính xác hơn (vd. guland TP. HCM, điểm 508).

510. **geo_ov3 thêm fold seed 44–46 (09/12; mô tả độ ổn định, quyết định ở điểm 507).** `results/geo/ov3_bang_seed.csv`. Điều phối đối chiếu: khớp. Gộp ≥ 0,5 − OSM (cả bộ): 5/5 seed âm, 4/5 KTC không chứa 0 (42: −0,34 chứa 0; 43 −0,40; 44 −0,35; 45 −0,47; 46 −0,45), trung bình −0,40. **Kết luận theo luật 504 (fold 42) không đổi: chứa 0.** Cách viết được phép: "5/5 seed âm, 4/5 KTC không chứa 0". TP. HCM cũ: gộp ≥ 0,5 − bỏ cột tiện ích 0/5 KTC không chứa 0 (TB −0,28); OSM − bỏ cột TB +0,25 → khớp cách đọc "gộp gỡ lại phần OSM thưa làm hại".

511. **Khai báo TRƯỚC KHI CHẠY geo_hb, H1 (09/12): BĐS nằm dưới đường bay có giá/m² thấp hơn BĐS cách sân bay cùng khoảng nhưng lệch khỏi đường bay.** Người dùng chọn 09/12 (hướng "ảnh hưởng mới của vị trí": đo mức chênh giá, mức giảm sai số chỉ là số phụ). Giao việc `docs/giao_viec/20261209_geo_hb.md`. Phân tích sau, chỉ phần phát triển (Đà Nẵng HF: loại id tập kiểm tra cuối; bộ thứ hai: loại id tập kiểm tra geo_q), không đổi mô hình cuối.
   - **Định nghĩa đặt trước:** đường băng lấy từ OSM `aeroway=runway` (sân bay Đà Nẵng, Tân Sơn Nhất). Hành lang bay = vùng dọc trục đường băng kéo dài từ đầu đường băng ra 0–6 km, nửa bề rộng 500 m (độ nhạy 300, 800 m). Nhóm so = cùng vành khoảng cách tới đầu đường băng gần nhất (0–2, 2–4, 4–6 km) nhưng cách trục > 1.000 m. Bỏ điểm nằm trong ranh sân bay.
   - **Ước lượng chính:** hồi quy ln(giá/m²) ~ trong hành lang + hiệu ứng cố định (vành × quận) + đặc điểm BĐS (diện tích, loại, như geo_w); Đà Nẵng ở cấp đơn vị (tọa độ đơn vị), TP. HCM cũ ở cấp tin (bộ thứ hai). KTC bootstrap 1.000 lần theo đơn vị. **Phép giả:** xoay hành lang 45° và 90° quanh tâm sân bay (cùng bề rộng, cùng vành).
   - **Ước đoán** (tự tin thấp): Đà Nẵng −3% đến −10%; TP. HCM cũ −2% đến −8%.
   - **Luật đọc:** hệ số âm, KTC không chứa 0, **và** cả hai hành lang giả có KTC chứa 0 → "có hiệu ứng đường bay". Hành lang giả cũng có KTC không chứa 0 → không kết luận (lẫn hướng, vùng). < 50 đơn vị trong hành lang → chỉ mô tả, không ước hiệu ứng. Số phụ: Δ MdAPE khi thêm cột hành lang vào L3 (Đà Nẵng S1) và E++ (bộ thứ hai).

512. **Khai báo TRƯỚC KHI CHẠY geo_hb, H2 (09/12): giá/m² gần đường đang xây hoặc đã quy hoạch khác giá ở xa, trong cùng phường.** Cùng giao việc với H1.
   - **Định nghĩa đặt trước:** OSM `highway=construction` hoặc `highway=proposed`/`proposal` có cấp (construction=/proposed=) thuộc motorway, trunk, primary, secondary, tertiary (và `_link`); thêm `railway=construction|proposed` (metro, đường sắt). "Gần" = cách ≤ 500 m (độ nhạy 300, 1.000 m). Kiểm soát khoảng cách tới đường **hiện có** cùng cấp gần nhất.
   - **Ước lượng chính:** hồi quy ln(giá/m²) ~ gần + hiệu ứng cố định phường + đặc điểm BĐS + khoảng cách tới đường hiện có cùng cấp; Đà Nẵng cấp đơn vị, TP. HCM cũ cấp tin. KTC bootstrap 1.000 lần theo đơn vị. **Phép giả:** dịch toàn bộ hình học đường sắp có đi một vectơ ngẫu nhiên 2–5 km (giữ trong ranh thành phố), 200 lần → phân phối hệ số giả, p một phía theo dấu quan sát được.
   - **Ước đoán** (tự tin thấp, hai phía): +2% đến +8% (kỳ vọng hạ tầng); có thể âm nếu đang thi công gây cản trở.
   - **Luật đọc:** KTC không chứa 0 **và** p phép giả < 0,05 → "có hiệu ứng hạ tầng sắp có", đọc theo dấu. Còn lại → chưa phát hiện. Giới hạn ghi sẵn: thẻ OSM chụp 28/11/2026, khác thời điểm đăng tin (HF 06/2025–03/2026; bộ thứ hai chưa rõ thời điểm) → đường xây xong trước ngày chụp bị xếp nhầm "hiện có"; độ tin của thẻ `proposed` không đều → kiểm tay 20 đoạn.

513. **Khai báo TRƯỚC KHI CHẠY geo_kp (09/12): khối phố (đa giác do mạng đường khép lại) có thêm thông tin vị trí không.** Phần đa giác còn lại, người dùng duyệt 09/12. Giao việc `docs/giao_viec/20261209_geo_kp.md`. Bộ thứ hai, phần phát triển 38.480 tin, cấp tin.
   - Khối phố = `polygonize` các đường OSM có cấp ≥ residential (bỏ footway, path, service, track; độ nhạy: có service). Cột: diện tích, chu vi, độ đặc của khối chứa tin; khoảng cách từ tin tới mép khối; độ sâu tương đối (khoảng cách tới mép / √diện tích); số cấp đường bao khối; cờ tin nằm trên mép (≤ 15 m).
   - So E++ (geo_q) + nhóm khối phố − E++, GroupKFold 5 theo đơn vị, fold seed 42 (seed 43 nhắc lại); luật như geo_q tầng 2: Δ MdAPE < 0, ΔR² > 0, cả hai KTC (bootstrap 1.000 lần theo đơn vị) không chứa 0. Thêm: so với E++ + nhóm A mạng hẻm để xem trùng.
   - **Ước đoán** (tự tin thấp): Δ MdAPE −0,1 đến −0,5.

514. **Kết quả geo_gl Bước 1 (09/12; khai báo 508): không đạt ngưỡng ở cả hai thành phố → không làm Bước 2.** `docs/giao_viec/geo_gl_ket_qua.md`, `results/geo/gl_kiem_toa.csv` (điều phối đối chiếu cờ đạt: khớp). Đà Nẵng: cách đường ≤ 50 m 76,5% (đạt), trùng tọa độ cùng (đường, phường) 22,4% (11/49, không đạt); 78 tin (thiếu 22, trần 250 trang do tab code tự đặt). TP. HCM: ≤ 50 m 38,7% (không đạt), trùng 0%. **Đọc theo luật: không đạt.** Cách gộp tin đăng lại (7,3%) là phân tích sau khi thấy số → không dùng để đổi kết luận. Thêm: chỉ ~20% tin thật của đường ở Đà Nẵng có tọa độ (58% ở geo_ng bị thẻ VIP lặp thổi lên) → Bước 2 chỉ được ~3.000–3.500 tin, ~6 giờ. 364 lượt tải, không gặp chặn.

515. **Kết quả geo_hb (09/12; khai báo 511, 512).** `docs/giao_viec/geo_hb_ket_qua.md`; `results/geo/hb_*.csv`. Điều phối đối chiếu `hb_h1_he_so.csv`, `hb_h2_he_so.csv`, `hb_h2_gia.csv`, `hb_h2_tach.csv`, `hb_so_phu.csv`: khớp. Bản nền tái tạo: L3 S1 13,387%, E++ 25,643%.
   - **H1 đường bay: chưa phát hiện.** Đà Nẵng −3,7% [−13,6; +4,6]; TP. HCM cũ −4,7% [−10,0; +1,5]. Đà Nẵng: hành lang giả 90° +16,5% (KTC không chứa 0) → theo luật không kết luận; chỉ 6 nhóm vành × quận có cả hai bên. Ước đoán (−3 đến −10%; −2 đến −8%): điểm ước nằm trong khoảng nhưng KTC chứa 0. **Không mở khai báo mới** với hiệu ứng cố định phường (đổi thiết kế sau khi thấy số).
   - **H2 hạ tầng sắp có: Đà Nẵng đạt luật ở chiều âm**, ≤ 500 m −15,8% [−20,0; −11,7], p phép giả 0,000 (≈ −1,5 tỷ/căn); 300 m −11,9%; 1.000 m −2,5% (chứa 0); chỉ 20 phường có cả gần lẫn xa; gần như toàn bộ là gần tuyến **đường sắt cao tốc Bắc – Nam quy hoạch** (tách: đường sắt −15,4%, đường bộ −13,1%). TP. HCM cũ +4,3% [−1,2; +9,8], p 0,09 → chưa phát hiện. Số phụ Δ MdAPE: mọi KTC chứa 0.
   - **Đọc của điều phối:** H2 Đà Nẵng là **liên quan, không phải nhân quả**: phép giả dịch ngẫu nhiên không loại được việc tuyến được vạch qua vùng vốn rẻ (ven, đất nông nghiệp) mà hiệu ứng cố định phường (phường ven rộng) không hấp thụ hết; dấu ngược ước đoán. Chưa đưa vào câu chuyện chính; nếu nhắc thì ghi "gần tuyến quy hoạch rẻ hơn, chưa tách được nguyên nhân". Cần kiểm tuyến trên bản đồ trước khi dùng.
   - Sự cố: một lệnh của tab code định đọc dòng tiêu đề file tập kiểm tra cuối Đà Nẵng, bị hệ thống chặn; sau đó dùng cột `tap` của eval_lib. Không lộ dữ liệu.

516. **Dừng geo_sim2 (09/12) theo người dùng (hết hạn mức, chạy lâu); geo_kp chưa giao.** Kết quả geo_sim2 (điểm 499) chưa được báo, không ghi số. Tổng kết đợt sau trình bày: điều đáng bổ sung vào câu chuyện xem tin nhắn tổng kết của điều phối ngày 09/12.

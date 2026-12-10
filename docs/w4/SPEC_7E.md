# Spec 7e: từ khóa văn bản và đặc trưng điều chế, một gói so với v7. Bản 2 (25/11/2026), ĐÃ DUYỆT (decision_log điểm 346)

## Sửa khi duyệt, 25/11
Bốn sửa dưới đây được ưu tiên hơn chỗ tương ứng trong thân spec.
1. **Kiểm mốc v7:** lệch ≤ 1e-9, thay cho "lệch 0" (mục 2).
2. **Thẻ trong văn bản đã che:** trước khi khớp TF-IDF, liệt kê mọi thẻ dạng `<...>` và ghi danh sách vào log. Thẻ nào ngoài `<số>` thì thêm vào `token_pattern` để giữ nguyên thẻ (mục 3).
   - Đã liệt kê lúc duyệt: chỉ có `<số>` (412.969 lần) và `<đv>` (64.325 lần).
   - Vì vậy `token_pattern = r"(?u)<số>|<đv>|\b\w+\b"`. Script vẫn liệt kê lại và assert không có thẻ nào khác.
3. **Nếu 7e đạt luật giữ (mục 7):**
   - Ghi v8 vào decision_log và danh sách chấm ở dạng **"ỨNG VIÊN"**.
   - **Chưa** viết phần chấm v8 vào `cham_tap_khoa.py`. Lý do: đêm nay chạy khai phá trên nền v7; các ý thắng sẽ gộp với 7e trong một phép quyết định nữa, và phần chấm chỉ viết một lần cho mô hình cuối.
4. **Độ bền s43–s46, nếu 7e đạt:** không chạy tối nay. Chạy sáng mai, sau khi phiên khai phá chạy xong.

- **Hạn giờ:** phép chính phải xong trước 21h. Nếu ước vượt thì dừng và báo người dùng.

**Loại:** một phép quyết định (QĐ), kèm hai phép phân tích (PT).
- Chỉ phần CV nhà đất Đà Nẵng, kịch bản chính `fold_don_vi_s42`. Không dùng tập khóa.
- **Ràng buộc:** không tải, không cài (scikit-learn 1.8.0 đã có); không mở lại thế hệ 2; không ghi tên công ty hay dự án nội bộ; không push.
- **Tập khóa vẫn đóng.** Nếu 7e được giữ thì nó là v8, được thêm vào danh sách chấm trước khi mở (mục 7).

## 1. Câu hỏi
v7 đã có văn bản dưới dạng 32 thành phần PCA của vector câu. Phép đo phần dư (decision_log điểm 343) cho thấy từng cụm từ riêng lẻ chỉ tương quan rất yếu với phần dư trong đơn vị (mọi |ρ| ≤ 0,045).

Câu hỏi của 7e: dùng toàn bộ từ vựng một cách có giám sát (TF-IDF n-gram + Ridge), cộng các đặc trưng điều chế, có thêm được ít nhất 0,005 R² so với v7 không?

## 2. Đầu vào
- **Văn bản:** văn bản ĐÃ CHE số của 2b (`cache/w4/2b_van_ban_che.parquet`, 43.187 tin, luật `src/w4/w4_2b_che.py`; cổng (a)–(d) đã qua ở điểm 221–223). Chữ thường, NFC.
- **Nền:** v7 = cột `V6` + mức giá khu vực + 32 PCA vector văn bản đã che (PCA khớp trong fold), `V6_PARAMS`.
- **Kiểm mốc:** trước mọi phép so, chạy lại v7 qua đúng đường code của 7e và assert lệch 0 so với OOF đã lưu (`w4_2b_D_txt__fold_don_vi_s42`). Không khớp thì dừng, báo.

## 3. Phần văn bản: điểm Ridge trên TF-IDF (cấu hình cố định, không tinh chỉnh)
- **TF-IDF** (`sklearn.feature_extraction.text.TfidfVectorizer`):
  - token: từng âm tiết, giữ `<số>` và `<đv>` là token (`token_pattern = r"(?u)<số>|<đv>|\b\w+\b"`; sửa 2), `lowercase=True`;
  - `ngram_range=(1, 3)`: tiếng Việt viết theo âm tiết, nên một từ thường gồm 1–3 token;
  - `min_df=20`, `max_df=0.5`, `max_features=50000`;
  - `sublinear_tf=True`, `norm="l2"`, `dtype=float32`.
- **Ridge:** `alpha = 3.0`, `fit_intercept=True`, `solver="auto"`. Mục tiêu là y = ln(giá/m²).
- **Không rò rỉ:**
  - **Tin kiểm tra của fold ngoài:** từ vựng, IDF và Ridge chỉ khớp trên toàn bộ tin học của fold ngoài.
  - **Tin học:** điểm Ridge lấy bằng fold trong lồng nhau, `GroupKFold(5, shuffle=True, random_state=42)` theo nhóm đơn vị (như mức giá khu vực ở `location_features_p1`).
    - Mỗi fold trong khớp từ vựng, IDF và Ridge trên 4/5 tin học, rồi chấm 1/5 còn lại.
    - Không tin nào nhận điểm từ một mô hình đã học chính nó.
- **Độ nhạy alpha (chỉ mô tả, không đổi quyết định):** báo R² ngoài fold của riêng điểm Ridge với `alpha` ∈ {1, 3, 10}. Gói 7e chỉ dùng `alpha = 3`.

## 4. Phần điều chế: 15 cột, toàn bộ danh sách của điểm 342, không lọc
- **Hai số đo:**
  - độ sâu lô = √diện tích / (mặt tiền/√diện tích), tức diện tích/mặt tiền; NaN khi không có mặt tiền;
  - diện tích sàn = diện tích × số tầng; NaN khi không có số tầng.
- **13 cờ 0/1:** đúng regex của `src/w6/chan_doan_phan_du_v7.py`, trên văn bản đã che:
  - hẻm xe hơi, nở hậu, tóp hậu, lô góc, sổ riêng, chính chủ, bán gấp, nhà nát/đất trống;
  - kinh doanh, view, pháp lý chưa hoàn chỉnh, thang máy, dòng tiền.
- Hàm tính cột chuyển sang `src/w6/w6_7e_lib.py` và được import, không chép tay. Phép kiểm: các cột tính ra trùng giá trị đã dùng ở phép đo phần dư.
- Không cột nào dùng y. Cờ tính độc lập cho từng tin, nên tính một lần cho mọi tin là được.
- Lưu ý: tóp hậu chỉ có 4 tin và pháp lý chưa hoàn chỉnh 29 tin. Hai cột này vẫn giữ, vì danh sách đã ghi trước.

## 5. Phép so và quy tắc
Bootstrap theo cặp, 1.000 lần theo nhóm đơn vị (`bootstrap_p1`, seed 42), một bộ trọng số chung cho mọi phép so.

| Mã | Mô hình | Loại | So với |
|---|---|---|---|
| **7e** | v7 + điểm Ridge + 15 cột điều chế, `V6_PARAMS` | **QĐ** | v7 |
| 7e-txt | v7 + điểm Ridge | PT (mô tả) | v7 |
| 7e-dc | v7 + 15 cột điều chế | PT (mô tả) | v7 |

- **Quy tắc giữ 7e** (PROTOCOL 7.2): KTC 95% của ΔR² nằm hẳn trên 0 **và** ΔR² ≥ 0,005 (thành phần tốn kém). Đạt thì 7e là **v8**.
- **Chặn nghi rò rỉ:** nếu ΔR² > +0,02, dừng và kiểm rò rỉ trước khi áp quy tắc. Kiểm bằng cách:
  - chấm điểm Ridge của tin học trên chính mô hình đã học nó, xem có tăng vọt không;
  - đọc 20 cụm từ có hệ số lớn nhất xem còn mẩu số hay đơn vị lọt qua che không.
- **Báo kèm (mô tả, không đổi quyết định):**
  - ΔR² có vượt 0,01 không;
  - ΔMdAPE, ΔMAE (triệu đồng/m²), ΔPPE10 và ΔPPE20 (tỉ lệ tin sai dưới 10% và dưới 20%), mỗi hiệu kèm KTC theo cặp;
  - phân rã sai số giữa/trong đơn vị (G*, như T11b) của 7e, đặt cạnh v7 (giữa 0,0328, trong 0,1203);
  - hai PT: ΔR² của 7e-txt và 7e-dc so với v7, kèm KTC. Tổng hai phần trừ ΔR² của 7e là phần trùng (mô tả).
- **Độ bền (chỉ khi 7e được giữ):** 7e − v7 trên `fold_don_vi_s43`…`s46`, cùng cấu hình. v7 phải chạy lại ở các lần chia này, vì OOF của chúng không được lưu ở điểm 336.
  - Báo ΔR², KTC và trung bình, như `do_ben_d_txt.py`. Không đổi quyết định.

## 6. Số phép thử
- 1 QĐ (7e − v7) + 2 PT (7e-txt − v7, 7e-dc − v7) = **3**.
- Tổng dự án: 43 → 46 với riêng 7e. Cộng đường cong độ thưa (35) và Hà Nội (3): **84**.

## 7. Nếu 7e được giữ (v8)
- Thêm v8 và cặp v8 − v7 vào danh sách chấm (`docs/w4/DANH_SACH_CHAM_TUAN6.md`) và decision_log **trước khi mở**. Nhà đất khi đó chấm v1, v3, v6, v7, v8. T0, U0 vẫn chỉ cho v6.
- **Thêm phần v8 vào `src/w6/cham_tap_khoa.py`:**
  - Tin học (toàn phần CV) nhận điểm Ridge ngoài fold trong (5 fold trong theo nhóm đơn vị).
  - Tin tập khóa nhận điểm từ TF-IDF và Ridge khớp trên toàn phần CV, áp lên văn bản đã che của tập khóa. Văn bản này do `che_nhung_tap_khoa.py dn` tạo khi mở, chỉ qua cổng tự động.
  - Cột điều chế của tập khóa tính bằng cùng hàm trên văn bản đã che.
- Chạy thử trên phần CV cho khớp OOF của 7e, lệch 0; rồi commit, rồi mới chờ "mở".
- **Nếu không giữ:** v7 vẫn là mô hình cuối; danh sách chấm không đổi.

## 8. Sản phẩm phụ (mô tả)
- Khớp TF-IDF và Ridge (`alpha = 3`) một lần trên **toàn phần CV**.
- Ghi 30 cụm từ có hệ số dương lớn nhất và 30 có hệ số âm lớn nhất, kèm số tin chứa mỗi cụm: `results/w6/7e_cum_tu.csv`.
- Chỉ để đọc. Không dùng chọn đặc trưng; không dùng điểm Ridge khớp trên toàn phần CV cho tin phần CV.
- Cụm từ có thể là tên đường hay tên khu. Không lọc, nhưng ghi chú khi đọc.

## 9. Ước đoán ghi trước (để đối chiếu)
- ΔR²(7e) ≈ +0,002 đến +0,006. Xác suất qua quy tắc (KTC > 0 và ≥ 0,005) khoảng 30%.
- Phần đóng góp gần như toàn bộ đến từ 7e-txt. 7e-dc ≈ 0, theo phép đo phần dư.
- MdAPE thay đổi dưới 0,2 điểm.

## 10. Chi phí máy (ước, máy rảnh)
- **TF-IDF + Ridge:** 6 lần khớp mỗi fold ngoài (5 fold trong + 1 trên toàn tin học), × 5 fold = 30 lần; mỗi lần khoảng 20–40 giây (n-gram 1–3 trên khoảng 35 nghìn văn bản). Cộng độ nhạy alpha (dùng lại ma trận TF-IDF): **khoảng 12–25 phút**.
- **LightGBM `V6_PARAMS`:** 4 lượt (kiểm mốc v7, 7e, 7e-txt, 7e-dc), khoảng 2,5–3,5 phút mỗi lượt theo log độ bền: **khoảng 10–15 phút**.
- **Bootstrap, G*, cụm từ:** khoảng 5 phút.
- **Tổng phép chính: khoảng 30–45 phút.**
- **Độ bền s43–s46 (nếu giữ):** 4 lần chia × (30 lần khớp TF-IDF + 2 lượt LightGBM): khoảng 1–1,5 giờ.
- **Nếu giữ, thêm phần chấm v8:** viết và chạy thử khoảng 20–30 phút máy.

## 11. Đầu ra
- **Script:** `src/w6/w6_7e_lib.py`, `src/w6/w6_7e_phep_thu.py`.
- **Kết quả:** `results/w6/7e.csv`, `7e_phan_ra.csv`, `7e_cum_tu.csv`, `log_7e.txt`.
- **OOF:** `results/w2/oof_p1/w6_7e*__fold_don_vi_s42.parquet`, kèm md5, và dòng trong `registry.csv` (như 2b).
- **Ghi lại:** decision_log (chép spec đã duyệt trước khi chạy), `results/CHI_MUC_PHEP_THU.md`, `results_summary.md` mục AD.

## 12. Giới hạn (ghi sẵn)
- `alpha`, `min_df` và `max_features` không được chọn tối ưu. Kết quả có thể thấp hơn mức tốt nhất; đổi lại không có lối rẽ.
- Điểm Ridge của tin học đến từ mô hình học trên 4/5 tin học, còn điểm của tin kiểm tra đến từ mô hình học trên toàn bộ. Chênh lệch nhỏ này là chuẩn của cách xếp chồng (stacking).
- Văn bản đã che vẫn còn chữ chỉ quy mô ("biệt thự", "lô góc"), như đã đo ở 2b. Các thông tin này hợp lệ vì là mô tả tài sản, không phải con số giá hay diện tích.

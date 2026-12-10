# Ghi chú chạy đêm 26–27/11 (đọc cùng poc/BAO_CAO_DEM.md)

1. **Đà Nẵng toàn bộ tập khóa, lần 1: 8.323/8.324 tin đạt.** Một tin lệch 5,5e-3 trên thang ln (khoảng 0,55% giá).
   - Nguyên nhân: PCA tính trên một dòng lệch 1,2e-6 so với PCA theo lô lúc chấm. BLAS đi nhánh nhân vectơ thay vì nhân ma trận, nên làm tròn float32 khác đi, và lệch nhỏ đó làm một điểm chia của cây đổi phía.
   - Sửa lỗi cơ học: `lib_poc.pca_van_ban` tính một vector trên lô 2 dòng. Không đổi mô hình, không đổi ngưỡng.
   - **Lần 2: 8.324/8.324 tin đạt, lệch 0.** Lần 1 vẫn giữ trong báo cáo (bước `dn_TB_ban1`).
2. **TP. HCM K2, mục "loai, huong (tập khóa)": 1 ô khác.** Đó là hướng nhà "Đông Nam, Tây Bắc", không có trong danh mục của mô hình.
   - Ma trận lúc chấm ghi ô này là trống. Đường một tin giữ chuỗi gốc ở bước so sánh, nhưng khi ráp đầu vào mô hình (danh mục lấy từ `booster.pandas_categorical`) thì cũng thành trống.
   - Đầu vào mô hình giống nhau: "dự đoán từ ma trận ráp theo lô" lệch 0, K0a 50/50 tin lệch 0. Mục này vẫn ghi "không đạt" trong báo cáo vì phép so sánh làm trên giá trị trước khi ráp; không sửa số.
   - Trong app, người dùng chỉ chọn được hướng có trong danh mục, nên không gặp trường hợp này.
3. **Tăng tốc lúc 23:20.** Bộ đếm cụm từ của Ridge được dựng một lần thay vì mỗi tin. Đã so 200 văn bản: ma trận đếm giống hệt `w6_tfidf_nhanh.dem`.
4. **Khởi động lại runner:**
   - 3 lần có chủ đích: nạp code tăng tốc, nạp bản sửa PCA (tôi tự khởi động qua WMI), và lần giám sát khởi động đầu tiên.
   - 2 lần tôi chạy tay để sinh lại báo cáo, lúc 23:00.
   - Chi tiết trong `poc/trang_thai/log_chay_dem.txt` và `log_giam_sat.txt`.
5. **TP. HCM và Hà Nội chưa có khoảng dự đoán** (T0/U0 chỉ đo cho v6, v8), nên app chỉ hiện giá đoán. Màn tra tin tập khóa chỉ có Đà Nẵng.
6. **TP. HCM toàn bộ tập khóa, lần 1 (PCA lô 2 dòng): 50.202/50.213 tin đạt.** 11 tin lệch từ 6,6e-5 đến 3,5e-3 trên thang ln.
   - Chẩn đoán (chỉ dùng vector câu và ma trận đã lưu, không đọc văn bản): ở cả 11 tin, chỉ nhóm cột văn bản lệch (PCA lệch 1,2e-6 đến 2,4e-6); mọi nhóm khác lệch 0. Cùng cơ chế với mục 1: lô 2 dòng chưa đủ để BLAS đi đúng nhánh của lúc chấm.
   - Đo cỡ lô: lô lặp lại 1–32 dòng còn lệch, từ 48 dòng trở lên lệch 0. Với lô 64 dòng, lệch PCA bằng 0 ở toàn bộ 8.324 tin Đà Nẵng và 50.213 tin TP. HCM.
   - Sửa lỗi cơ học lần 2: `lib_poc.pca_van_ban` dùng lô 64 dòng. Không đổi mô hình, không đổi ngưỡng.
   - Giữ kết quả cũ trong báo cáo: Đà Nẵng lần 2 là bước `dn_TB_ban2` (đạt), TP. HCM lần 1 là `hcm_TB_ban1` (không đạt).
   - Chạy lại bằng bản sửa (từ 03:38) mọi phép đi qua PCA một tin: K0a, K0b (Đà Nẵng 50 và 1.000 tin), Đà Nẵng toàn bộ, TP. HCM K0a, toàn bộ, K0b; cùng độ bền Đà Nẵng, TP. HCM và app. Hà Nội không có PCA nên giữ kết quả cũ.
   - Lưu ý khi chuyển máy: nhánh BLAS phụ thuộc thư viện và CPU, nên trên máy khác cần chạy lại phép toàn bộ.
   - Lần chạy lại đầu tiên (xong 05:34) còn sót: các điểm lưu theo lô của `hcm_K0b300`, `dn_K0b1000`, `dn_ben`, `hcm_ben` mang tên khác tên bước nên chưa bị xóa, và 4 phép này đã dùng lại kết quả của bản PCA 2 dòng (thấy được vì chúng xong trong 0–61 giây). Đã đổi tên các điểm lưu cũ thành `*_pca2_lo_*` (giữ lại), rồi chạy lại thật 4 phép này cùng app (từ 05:36).

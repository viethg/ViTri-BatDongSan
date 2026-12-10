# Đặc tả ba phép đo A, B, C (28/11/2026): giá trị của độ phân giải vị trí, vị trí vi mô, và văn bản khi dữ liệu thưa

Người dùng duyệt chạy cả ba, tối 28/11. Phiên chính đọc hết file này rồi làm theo thứ tự ở mục 5.

## 0. Vì sao làm, và ràng buộc

**Mục đích.** Trả lời một câu hỏi cho báo cáo cuối và cho việc đề xuất dùng dữ liệu công ty: *nếu có tọa độ chính xác của từng căn, OSM (và ảnh) có đáng thử lại không, và đo bằng cách nào?* Hiện báo cáo chỉ có lập luận gián tiếp (trần 0,036 của đặc trưng cấp đơn vị; 77% sai số nằm trong đơn vị). Ba phép đo dưới đây đưa thêm bằng chứng trực tiếp:
- **A.** Lên một bậc độ phân giải (phường → đơn vị) đáng bao nhiêu R², và phần tăng rơi vào phần sai số nào.
- **B.** Vị trí vi mô *trong* một đơn vị (mặt tiền hay trong kiệt, độ rộng, độ sâu kiệt) chênh giá bao nhiêu. Đây là thông tin mà tọa độ từng căn + OSM tính được cho mọi tin, còn hiện chỉ có khi người đăng tự viết ra.
- **C.** Khi dữ liệu giá thưa (khu vực mới), văn bản có bù được cho vị trí không. Báo cáo cuối đang ghi "chưa đo".

**Ràng buộc (bắt buộc):**
1. Tập khóa đã mở (26/11). **Cả ba là phép đo / phép phân tích, không phải phép quyết định.** Không đổi mô hình cuối (v8, h8s, hn_7e, c3), không đổi PoC, không chấm gì trên tập khóa, không đọc `W2/eval/lockbox_ids.csv` ngoài việc loại tin khỏi phần CV như mọi script khác.
2. Chỉ phần CV nhà đất Đà Nẵng (43.187 tin). Kịch bản chính `fold_don_vi_s42`; thêm `fold_phuong` khi ghi rõ.
3. Khai báo vào `decision_log.md` **trước khi chạy**, kèm ước đoán ở mục 1–3 (chép nguyên). Thêm dòng vào `results/CHI_MUC_PHEP_THU.md`. Sau khi chạy: `results_summary.md`, commit. Chỉ phiên chính ghi decision_log và commit.
4. Script đặt ở `src/w6/`, kết quả ở `results/w6/do_abc/`, hình ở `figures/fig_w6_abc_*.png`. OOF qua `save_run` như cũ (tiền tố `w6abc_`), registry chỉ ghi thêm.
5. KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị (theo phường ở `fold_phuong`), seed 42, như thư viện hiện có. Tách sai số giữa/trong đơn vị bằng đúng hàm G* đã dùng (`phan_ra` trong `src/w6/w6_phan_ra.py`), không viết lại công thức.
6. Không nới ngưỡng, không đổi ước đoán sau khi thấy số. Kết quả bất lợi vẫn báo đủ.
7. Nếu một phép chạy quá 2 giờ máy, dừng ở điểm lưu và báo trước khi chạy tiếp.

## 1. Phép A: giá trị của độ phân giải vị trí (phường → đơn vị)

**Câu hỏi.** Tọa độ + OSM đang ở cấp đơn vị (đường × phường). Nếu chỉ có chúng ở cấp phường, mô hình mất bao nhiêu? Bậc phường → đơn vị là bước tăng độ phân giải duy nhất đo được trên dữ liệu này; nó cho biết giá trị của tọa độ + OSM nằm ở cấp nào.

**Cách làm.**
- Nền: cột của v4 (V4 = V2 + XY + OSM_P1), tham số `PARAMS_V4` (như 2a, đường cong độ thưa), có mức giá khu vực trong fold như v4.
- **A_P** = v4 nhưng XY và 53 cột OSM của **mọi tin** thay bằng giá trị cấp phường: OSM lấy dòng phường của `data/interim/osm_features_ward_p1.parquet` (đúng cách đang dùng cho tin chỉ định vị tới phường, decision_log điểm 274); XY lấy tâm phường theo đúng cách đang gán cho tin cấp phường. `dac_trung_muc_phuong` đặt = 1 cho mọi tin (hoặc bỏ cột, ghi rõ chọn cách nào; chọn trước khi chạy).
- Dùng lại OOF đã lưu của v4 và v2 (kiểm md5 như 2a). Chỉ chạy mới A_P ở hai kịch bản.
- Ba phép phân tích mỗi kịch bản: **v4 − A_P** (giá trị của bước phường → đơn vị), **A_P − v2** (giá trị của tọa độ + OSM cấp phường), **v4 − v2** (đối chiếu, đã có).
- Với v4 − A_P ở kịch bản chính: tách phần giảm sai số thành phần giữa và trong đơn vị (G*).
- Báo thêm trên tập con 37.002 tin định vị tới đơn vị (ở 6.185 tin cấp phường, v4 và A_P gần như trùng nên pha loãng hiệu).
- Độ đo: R², MdAPE, MAE (triệu/m²), PPE10, PPE20; ΔR² kèm KTC.

**Ước đoán ghi trước (kiến trúc sư):**
- Kịch bản chính: v4 − A_P **+0,025 đến +0,040** (phần lớn của v4 − v2 ≈ +0,044); A_P − v2 **0 đến +0,010** (mức giá phường đã có sẵn thông tin cấp phường). Ít nhất 60% phần giảm của v4 − A_P nằm ở phần giữa đơn vị.
- Phường chưa thấy: A_P − v2 **+0,04 đến +0,15** (không còn mức giá phường, nên thông tin cấp phường có giá trị); v4 − A_P **+0,01 đến +0,06**.

**Cách đọc.** Nếu v4 − A_P chiếm phần lớn v4 − v2 ở kịch bản chính: giá trị của tọa độ + OSM đến từ độ phân giải mịn hơn mức giá khu vực, không đến từ việc "biết phường". Đây là lập luận cho bước tiếp theo đơn vị → từng căn. **Giới hạn phải ghi:** bước đơn vị → từng căn khác về bản chất (chạm phần trong đơn vị); phép A không đo bước đó, chỉ cho thấy độ phân giải đã có giá trị ở bậc trước.

## 2. Phép B: vị trí vi mô trong đơn vị (hoàn tất C2 của tuần 2)

Bộ phân loại `vi_tri` (MT / KIET / KHONG_RO, độ rộng, độ sâu kiệt) đã có và **đóng băng** từ 15/11 (`data/interim/vi_tri_vi_mo_p1.parquet`, `src/w2/g2_c_vi_tri.py`; decision_log điểm 20–29, 47–51, 82). C2.2 bước 4–6, C2.3, C2.4 chưa chạy vì chưa xác nhận nhãn. Đặc tả gốc: `docs/w2/specs/C_trong_don_vi.md`. **Theo đúng đặc tả gốc**, trừ các chỗ ghi dưới đây.

**B1. Xác nhận và chấm nhãn (C2.2).**
- `results/w2/audit/g2_vi_tri_nhan.csv` có 195 nhãn (điểm 82), nguồn chưa xác nhận. Việc cần làm:
  1. Tra git log và các file quanh 16/11 02:39–02:48 để xác định phiên nào ghi nhãn; ghi lại điều tìm được, kể cả "không xác định được".
  2. Rút **30 tin** từ 150 tin mẫu chính (seed 42, phân tầng 10 MT / 10 KIET / 10 KHONG_RO theo **nhãn**, không theo bộ phân loại), xuất ra `results/w6/do_abc/kiem_tay_30.csv` gồm id, tiêu đề, mô tả, nhãn đọc mù, cột trống `dong_y` và `ghi_chu`. **Không ghi kết quả bộ phân loại vào file này.** Người dùng sẽ kiểm song song.
  3. Không chờ người dùng: chấm bộ phân loại theo C2.2 (ngưỡng MT ≥ 90%, KIET ≥ 90%, độ rộng, độ sâu), báo Wilson 95%; nhóm A và nhóm B của lớp MT báo riêng (điểm 49). Ghi mọi số là **tạm** cho tới khi người dùng kiểm xong 30 tin.
  4. Khi người dùng trả file 30 tin: nếu tỉ lệ đồng ý < 90% thì dừng B và báo; nếu đạt, bỏ chữ "tạm".
- Nếu bộ phân loại không đạt ngưỡng: **không sửa regex** (mẫu sẽ mất tính độc lập). Báo số, chạy B2 như phép mô tả có nhãn "bộ phân loại chưa đạt", và dừng ở đó.

**B2. Hồi quy hedonic với hiệu ứng cố định đơn vị (C2.3).** Đúng như đặc tả: M1 (KIET so với MT, Đất và Nhà riêng), M2 (6 nhóm độ rộng), M3 (độ sâu, chỉ khi ≥ 300 tin), M4 (theo quận, nếu đủ cổng); sai số chuẩn theo cụm `nhom_don_vi`; R1–R8; luật V1–V5 cho câu H3 (điểm 24, 36). Cổng G2: ≥ 200 đơn vị nhận dạng và ≥ 2.000 tin kiệt (đếm 15/11: 395 đơn vị). Báo hệ số dưới dạng % chênh giá (exp(β) − 1) kèm KTC.

**B3. Vị trí vi mô có giúp dự đoán không (C2.4, phép phân tích).**
- v6 + ba cột vị trí vi mô (lớp, độ rộng, độ sâu) so theo cặp với v6, kịch bản chính, `V6_PARAMS`. Ước đoán đã ghi từ 15/11 (điểm 25): **+0,001 đến +0,004**; trên +0,02 coi là nghi rò rỉ.
- Thêm (mới): cùng phép trên nền v8 (v8 + ba cột − v8). Ước đoán: **0 đến +0,002**, vì điểm Ridge của v8 đã đọc cùng các từ "kiệt", "hẻm", "mặt tiền".
- Tách phần giảm thành giữa / trong đơn vị (G*). Ước đoán: ≥ 60% nằm ở phần trong đơn vị.
- Đây là phép phân tích; **không** thành bậc mới.

**B4. Độ phủ (mô tả, cho lập luận về tọa độ chính xác).** Trên phần CV: tỉ lệ tin có lớp MT/KIET (không phải KHONG_RO); trong lớp KIET, tỉ lệ có độ rộng, có độ sâu; số đơn vị có cả tin MT và tin KIET. (Số 15/11 ở results_summary mục AA1 là trước khi đóng băng; in lại số chính thức.)

**Câu cần ra được (nếu V1 đạt):** "Trên cùng một đường × phường, tài sản trong kiệt rẻ hơn mặt tiền khoảng x% (đất) và y% (nhà) [, kiệt dưới 2,5 m rẻ hơn kiệt từ 5 m z%]; nhưng chỉ p% số tin cho biết mình ở đâu, và chỉ q% tin trong kiệt ghi độ rộng."

## 3. Phép C: văn bản khi dữ liệu giá thưa

**Câu hỏi.** Ở khu vực có ít tin (mô phỏng bằng đường cong độ thưa), văn bản đã che số có bù được phần vị trí mà mức giá khu vực mất đi không?

**Cách làm.** Mở rộng `src/w6/duong_cong_thua.py` (đọc lại spec `docs/w6/SPEC_DUONG_CONG_THUA.md` bản 2), không sửa file cũ; script mới `src/w6/abc_c_thua_van_ban.py`.
- Mức p ∈ {100, 25, 10, 5, 2}%, seed rút 42; nếu thời gian cho phép, seed 43, 44 ở mức 10% và 2% (mức 10% đã biết là không bền).
- Bốn mô hình mỗi mức, tham số `PARAMS_V4` như đường cong cũ: **K1** (L0 + mức giá khu vực), **K5** (= V5), **K1T** = K1 + văn bản, **K5T** = K5 + văn bản. K1, K5 dùng lại OOF đã lưu của đường cong độ thưa nếu md5 khớp.
- "Văn bản" = cấu hình 7e: điểm Ridge trên TF-IDF của văn bản đã che + 15 cột dc, **không** có 32 thành phần vector câu (để chi phí thấp; ghi rõ). Ridge học **lồng trong fold**, và chỉ trên **phần học đã cắt** của mức đó (đúng như mô hình và mức giá khu vực). Tái dùng `w6_7e_lib` / mã 7e; không đổi siêu tham số của 7e.
- Phép phân tích mỗi mức: K1T − K1, K5T − K5, và **tỉ lệ bù** = (K1T − K1) / (K5 − K1) (văn bản thay được bao nhiêu phần của tọa độ + OSM + ảnh).
- Tách G* cho K5T − K5 ở mức 100% và 2%.
- Kiểm rò rỉ tối thiểu ở mức 2%: phép giả (xáo văn bản giữa các tin, chạy lại đúng đường ống), |ΔR²| ≤ 0,002.

**Ước đoán ghi trước (kiến trúc sư):**
- Mức 100%: K5T − K5 **+0,012 đến +0,025** (tương đương v8 − v7 = +0,018, dù nền khác).
- Mức 2%: K5T − K5 **+0,02 đến +0,06**; K1T − K1 **+0,08 đến +0,20**; tỉ lệ bù **30% đến 80%**.
- Lý do: lớp che chỉ che con số, nên văn bản vẫn chứa tên đường, tên khu, địa danh. Khi mức giá khu vực mất thông tin, các từ này mang lại vị trí. Nhưng Ridge học trên phần đã cắt cũng thấy ít tên đường hơn, nên bù không hết.

**Giới hạn phải ghi:** đường cong chỉ mô phỏng kiểu thưa "thiếu hẳn một số đơn vị"; văn bản ở khu vực mới thật có thể khác văn phong; không có vector câu.

## 4. Đầu ra

- `results/w6/do_abc/`: `a_do_phan_giai.csv`, `b_nhan_cham.csv`, `b_hedonic.csv`, `b_c24.csv`, `b_do_phu.csv`, `c_thua_van_ban.csv`, `kiem_tay_30.csv`, log từng phép.
- Hình (chữ đủ lớn để đọc khi chèn nửa trang A4):
  - `fig_w6_abc_a_phan_giai.png`: cột ΔR² ba phép so × hai kịch bản, vạch KTC; phần giữa/trong cho v4 − A_P.
  - `fig_w6_abc_b_vi_mo.png`: % chênh giá theo lớp và nhóm độ rộng (Đất, Nhà), vạch KTC.
  - `fig_w6_abc_c_thua.png`: trục x là mức dữ liệu (log), bốn đường R² K1, K1T, K5, K5T, vùng KTC; hoặc hai đường ΔR² nếu rõ hơn.
- `results/w6/do_abc/BAO_CAO_ABC.md`: mỗi phép một mục **Câu hỏi / Đã làm / Kết quả (bảng) / Đúng hay sai so với ước đoán / Giới hạn**, viết câu đầy đủ, không gạch đầu dòng dồn số. Cuối file: 3–5 câu "điều này nói gì về việc dùng tọa độ chính xác + OSM trên dữ liệu công ty", tách rõ điều đã đo với điều là suy luận.

## 5. Thứ tự và điểm báo

1. Khai báo A, B, C vào decision_log (một điểm mỗi phép, chép ước đoán), CHI_MUC; commit.
2. **A** (nhanh nhất) → báo số.
3. **B1** bước 1–3 (xuất file 30 tin cho người dùng **ngay**, để người dùng kiểm song song) → B2, B3, B4 với nhãn "tạm".
4. **C**: ước thời gian sau khi chạy thử một mức một fold; nếu toàn bộ > 3 giờ, chạy mức 100% và 2% trước, báo, rồi mới chạy các mức còn lại.
5. BAO_CAO_ABC.md, results_summary, commit. Báo cho người dùng: bảng số chính của A, B, C và ước đoán đúng/sai.

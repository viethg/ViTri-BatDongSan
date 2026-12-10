# Ba phép đo A, B, C: độ phân giải vị trí, vị trí vi mô, văn bản khi dữ liệu thưa

Ngày 28/11/2026. Đặc tả: `docs/w6/SPEC_DO_ABC.md`. Khai báo trước khi chạy: `decision_log.md` điểm 412–415 (commit `e80200d`). Cả ba là phép đo/phân tích sau khi đã mở tập khóa: không đổi mô hình cuối, không đổi PoC, không chấm gì trên tập khóa. Mọi số tính trên phần CV nhà đất Đà Nẵng (43.187 tin). Khoảng tin cậy 95% (KTC) lấy bằng bootstrap 1.000 lần theo nhóm đơn vị (theo phường ở kịch bản phường chưa thấy), seed 42. Kịch bản chính là "đơn vị chưa thấy" (`fold_don_vi_s42`): tin kiểm tra nằm trên đoạn đường × phường mà mô hình chưa thấy khi học.

## A. Giá trị của độ phân giải vị trí (phường → đơn vị)

**Câu hỏi.** Tọa độ và đặc trưng OSM hiện được tính ở cấp đơn vị (đường × phường). Nếu chỉ có chúng ở cấp phường, mô hình mất bao nhiêu, và phần mất nằm ở loại sai số nào?

**Đã làm.** Mô hình A_P giống hệt v4 (cùng cột, cùng tham số, cùng mức giá khu vực tính trong fold), chỉ khác là tọa độ và 52 cột OSM của mọi tin được thay bằng giá trị của phường chứa tin: OSM lấy dòng phường đã dùng cho tin chỉ định vị tới phường, tọa độ lấy tâm phường có trọng số số tin, tính lại đúng mã cũ; cột "đặc trưng mức phường" đặt bằng 1 cho mọi tin. Trước khi chạy đã kiểm: tâm phường tính lại khớp tọa độ của 7.795 tin mức phường (lệch 0), dòng OSM phường khớp giá trị của các tin đó (lệch 0), và chạy lại v4 qua cùng đường code cho đúng dự đoán đã lưu (lệch 0). v4 và v2 dùng dự đoán ngoài fold đã lưu (md5 đầu vào khớp sổ kết quả). A_P chạy ở hai kịch bản, mất 20 giây. Script `src/w6/abc_a_phan_giai.py`.

**Kết quả.**

| Kịch bản | Phép so | ΔR² [KTC 95%] | ΔMdAPE (điểm %) | ΔMAE (triệu đồng/m²) | ΔPPE20 (điểm %) |
|---|---|---|---|---|---|
| Đơn vị chưa thấy | v4 − A_P: cùng tọa độ + OSM, đổi từ cấp phường lên cấp đơn vị | +0,037 [+0,028; +0,046] | −2,8 [−3,3; −2,2] | −3,6 [−4,4; −2,7] | +7,6 [+6,2; +8,9] |
| Đơn vị chưa thấy | A_P − v2: tọa độ + OSM cấp phường so với không có | +0,008 [+0,005; +0,012] | −0,4 [−0,6; −0,2] | −0,5 [−0,7; −0,2] | +0,8 [+0,3; +1,2] |
| Đơn vị chưa thấy | v4 − v2: tọa độ + OSM cấp đơn vị so với không có | +0,045 [+0,035; +0,055] | −3,2 [−3,7; −2,6] | −4,1 [−4,9; −3,2] | +8,3 [+7,0; +9,7] |
| Phường chưa thấy | v4 − A_P | +0,128 [+0,058; +0,266] | −7,1 [−12,4; −3,4] | −6,3 [−8,5; −3,7] | +14,8 [+7,9; +22,8] |
| Phường chưa thấy | A_P − v2 | +0,319 [−0,016; +0,615] | −8,1 [−20,3; +1,9] | −14,1 [−26,3; −1,3] | +10,2 [−3,1; +20,7] |
| Phường chưa thấy | v4 − v2 | +0,447 [+0,150; +0,719] | −15,2 [−26,8; −6,9] | −20,4 [−32,9; −6,6] | +25,0 [+15,3; +33,0] |

R² của ba mô hình ở kịch bản chính là 0,8357 (v4), 0,7989 (A_P) và 0,7908 (v2); ở kịch bản phường chưa thấy là 0,8080, 0,6804 và 0,3615. Ở kịch bản chính, bước phường → đơn vị chiếm 82% toàn bộ giá trị của tọa độ + OSM. Trên tập con 37.002 tin định vị được tới đơn vị (bỏ 6.185 tin chỉ biết phường, ở đó v4 và A_P gần như trùng), v4 − A_P là +0,052 [+0,043; +0,063] và A_P − v2 là +0,010 [+0,006; +0,015].

Tách sai số giữa/trong đơn vị (G*) cho v4 − A_P ở kịch bản chính, đơn vị là phần phương sai của ln(giá/m²):

| | Phần giữa đơn vị | Phần trong đơn vị |
|---|---|---|
| A_P | 0,0664 [0,0574; 0,0771] | 0,1346 [0,1225; 0,1467] |
| v4 | 0,0373 [0,0312; 0,0444] | 0,1270 [0,1150; 0,1392] |
| Hiệu v4 − A_P | −0,0291 [−0,0373; −0,0216] | −0,0076 [−0,0093; −0,0058] |

Như vậy 79% phần giảm sai số khi lên cấp đơn vị nằm ở phần giữa các đơn vị: tọa độ + OSM cấp đơn vị chủ yếu giúp đoán đúng mức giá của đoạn đường chưa thấy, chỉ giúp rất ít cho việc phân biệt các tin trên cùng một đoạn đường.

**Đúng hay sai so với ước đoán.** Ở kịch bản chính cả ba ước đoán đều đúng: v4 − A_P = +0,037 nằm trong khoảng ước +0,025 đến +0,040; A_P − v2 = +0,008 nằm trong khoảng 0 đến +0,010; và 79% phần giảm nằm ở phần giữa đơn vị, trên mức ước "ít nhất 60%". Ở kịch bản phường chưa thấy cả hai ước đoán đều sai về phía thấp: A_P − v2 đo được +0,319 (ước +0,04 đến +0,15), nhưng khoảng tin cậy rất rộng và chứa 0 vì chỉ có 47 phường; v4 − A_P đo được +0,128 [+0,058; +0,266] (ước +0,01 đến +0,06), tức ngay cả khi không còn mức giá phường, độ phân giải cấp đơn vị vẫn đáng giá hơn dự kiến.

**Giới hạn.** Phép A chỉ đo bước phường → đơn vị. Bước đơn vị → từng căn khác về bản chất: nó chạm vào phần sai số trong đơn vị, mà ở đây bước phường → đơn vị chỉ giảm được 0,008. Phép A cho thấy độ phân giải đã có giá trị ở bậc trước, không chứng minh bậc sau cũng vậy. Tọa độ "cấp đơn vị" là trung bình các điểm dọc đoạn đường OSM, không phải vị trí thật của căn. Một lần chia fold, một seed mô hình.

## B. Vị trí vi mô trong đơn vị

**Câu hỏi.** Trên cùng một đoạn đường, tài sản nằm trong kiệt rẻ hơn tài sản mặt tiền bao nhiêu, và mức chênh có theo độ rộng, độ sâu của kiệt không? Thông tin này tọa độ từng căn cộng OSM tính được cho mọi tin, còn hiện chỉ có khi người đăng tự viết ra.

**Đã làm.** Bộ phân loại vị trí vi mô (mặt tiền / trong kiệt / không rõ, kèm độ rộng và độ sâu kiệt, đóng băng từ 15/11) được chấm trên 195 nhãn đọc mù đã có sẵn. Tra nhật ký trên máy cho thấy nhãn do một phiên LLM ghi ngày 16/11 từ 09:45 đến 09:48, theo `docs/w2/specs/prompt_doc_mu_vi_tri.md`; phiên này chỉ mở prompt, file văn bản tin và file nhãn, không mở file kết quả của bộ phân loại. Nhãn vì vậy độc lập về thông tin với bộ phân loại, nhưng là nhãn do máy đọc, không phải người, và 195 tin được đọc trong khoảng 3 phút. 30 tin (10 mỗi lớp theo nhãn, rút từ 150 tin mẫu chính, seed 42) đã xuất ra `kiem_tay_30.csv` để người dùng kiểm song song. **Người dùng đồng ý với 29/30 nhãn (97%), đạt ngưỡng 90%**, nên các số phụ thuộc nhãn không còn là số tạm (decision_log điểm 420–421). Tin duy nhất không đồng ý là r137746 (người đọc mù gán "không rõ", người dùng sửa thành mặt tiền); bộ phân loại cũng gán tin này "không rõ", nên độ đúng của lớp mặt tiền và lớp trong kiệt không đổi, chỉ số "tin bị xếp không rõ mà thật ra là mặt tiền" sẽ là 25/50 thay vì 24/50 nếu dùng nhãn của người dùng (số chính thức giữ theo nhãn đọc mù, như luật đặt trước). Sau đó chạy hồi quy hedonic với hiệu ứng cố định đơn vị theo đúng đặc tả C2.3 của tuần 2: hệ số của từng nhóm vị trí chỉ được ước từ so sánh giữa các tin trên cùng một đoạn đường, sai số chuẩn theo cụm nhóm đơn vị. Script `src/w6/abc_b1_cham_nhan.py`, `src/w6/abc_b2_hedonic.py`.

**Kết quả chấm bộ phân loại.**

| Chỉ số | Kết quả [Wilson 95%] | Ngưỡng đặt trước | Đạt? |
|---|---|---|---|
| Độ đúng lớp mặt tiền (50 tin) | 43/50 = 86% [74; 93] | ≥ 90% | Không |
| Độ đúng lớp trong kiệt (50 tin) | 36/50 = 72% [58; 83] | ≥ 90% | Không |
| Độ rộng kiệt lệch ≤ 0,5 m | 16/16 = 100% [81; 100] | ≥ 80% | Có |
| Độ sâu lệch ≤ max(5 m; 20%) | 2/2 | chỉ mô tả (dưới 15 tin) | — |
| Nhóm "mặt tiền + số" (p_A) | 25/50 = 50% [37; 63] | chỉ báo; quyết bản chính | — |
| Phần mặt tiền còn lại (p_B) | 42/45 = 93% [82; 98] | chỉ báo | — |
| Trong 50 tin bị xếp "không rõ": thật ra là mặt tiền | 24/50 = 48% | chỉ báo | — |

Bộ phân loại không đạt ngưỡng ở cả hai lớp chính. Theo đặc tả, regex không được sửa (mẫu sẽ mất tính độc lập); hồi quy chạy như một phép mô tả, gắn nhãn "bộ phân loại chưa đạt", và dừng ở đó: phần "vị trí vi mô có giúp dự đoán không" (B3) và bảng độ phủ (B4) **không chạy**. Vì p_A dưới 80%, theo luật đặt trước bản chính dùng cột `vi_tri_r8`, trong đó các tin "mặt tiền + một con số" được xếp vào lớp không rõ.

**Kết quả hồi quy (bộ phân loại chưa đạt; số mô tả).** Mức chênh giá/m² so với tin mặt tiền trên cùng đoạn đường:

| Nhóm vị trí | Đất | Nhà |
|---|---|---|
| Trong kiệt, mọi tin | −36,9% [−40,1; −33,6] | −37,3% [−39,5; −35,0] |
| Kiệt hẹp nhất sau khi gộp nhóm ít tin | dưới 4,5 m: −45,2% [−48,9; −41,2] | dưới 3 m: −44,1% [−46,8; −41,1] |
| Kiệt từ 3 đến dưới 4,5 m | (gộp vào nhóm trên) | −40,0% [−42,5; −37,3] |
| Kiệt từ 4,5 m | −30,1% [−33,5; −26,4] | −31,7% [−34,4; −28,9] |
| Kiệt không ghi độ rộng, có ghi ô tô vào | −39,8% [−43,3; −36,0] | −37,1% [−39,6; −34,6] |
| Không rõ vị trí | −12,5% [−15,2; −9,8] | −15,4% [−18,1; −12,6] |
| Số đơn vị nhận dạng / số tin | 206 / 8.589 | 238 / 8.970 |

Mô hình gộp Đất và Nhà dùng 375 đơn vị nhận dạng và 5.607 tin trong kiệt, qua cổng G2 (cần 200 và 2.000). Khối vị trí vi mô giải thích 16,6% (Đất) và 22,0% (Nhà) phương sai trong đơn vị còn lại sau biến kiểm soát. Ở mô hình gộp, kiệt hẹp nhất (dưới 3 m) rẻ hơn kiệt từ 4,5 m thêm 22,4% [18,9; 25,8]. Tin vào sâu từ 50 m trở lên (156 tin, sau khi gộp bốn nhóm độ sâu xa vì ít tin) chỉ chênh −1,3% [−9,6; +7,6] so với tin cách mặt tiền dưới 50 m. Năm quận đủ điều kiện có mức chênh khác nhau (Wald p = 0,002): Hải Châu −44,3%, Thanh Khê −39,7%, Sơn Trà −36,2%, Ngũ Hành Sơn −36,1%, Liên Chiểu −31,9%.

| Luật đặt trước | Kết quả | Đạt? |
|---|---|---|
| V1: trong kiệt rẻ hơn, KTC không chứa 0, cả Đất và Nhà | −36,9% và −37,3% | Có |
| V2: kiệt hẹp nhất khác kiệt từ 4,5 m | −22,4% [−25,8; −18,9] | Có |
| V3: khác nhau theo quận (Wald p < 0,05) | p = 0,0024, 5 quận | Có |
| V4: vào sâu hơn rẻ hơn | −1,3% [−9,6; +7,6] | Không |
| V5: R1, R4, R6, R8 cùng dấu, lệch ≤ ½ | mọi phép cùng dấu; ghép cặp R6: Đất −33,8%, Nhà −41,2%; R8 (bản `vi_tri`): Đất −35,4%, Nhà −35,1% | Có |
| V6: tính lại trọng số về mọi tin trong kiệt | theo quận −37,4%, theo mức giá −36,6% (M1 gộp −36,7%) | Có |

Hiệu chỉnh phân loại nhầm (R7, chia hệ số cho p_MT + p_KIET − 1 = 0,58) đẩy mức chênh lên khoảng −55% ở cả Đất và Nhà. Thêm cờ "kinh doanh" và "ô tô" (R2) làm mức chênh nhỏ đi còn −32,6% (Đất) và −33,3% (Nhà): một phần chênh lệch đi qua khả năng kinh doanh.

**Đúng hay sai so với ước đoán.** Ước đoán xác suất ghi ngày 15/11 (điểm 36): bộ phân loại đạt ngưỡng trong hai vòng 75%, V1 80%, V2 60%, V3 40%, V4 25%. Bộ phân loại không đạt ở vòng đầu (và theo đặc tả lần này không có vòng sửa). V1, V2, V3 xảy ra; V4 không xảy ra. Ước đoán cho B3 (+0,001 đến +0,004 trên v6; 0 đến +0,002 trên v8; ≥ 60% ở phần trong đơn vị) **không kiểm được** vì B3 không chạy.

**Giới hạn.** Bộ phân loại chưa đạt: lớp "trong kiệt" chỉ đúng 72%, và một nửa số tin bị xếp "không rõ" thật ra là mặt tiền, nên các mức chênh trên lẫn sai số phân loại (theo hướng kéo về 0, như R7 cho thấy). Nhãn đối chiếu là nhãn máy đọc; người dùng kiểm 30 trong 195 tin và đồng ý 29/30, nên nhãn đủ tin cậy làm thước đo, nhưng 165 tin còn lại chưa có người đọc. Hệ số đo chênh lệch giữa tin tự khai mặt tiền và tin tự khai trong kiệt; nhà mặt tiền cao tầng hơn, rộng hơn, hay kinh doanh, và chất lượng công trình không quan sát được, nên kết quả trên Đất là bằng chứng sạch hơn. Đơn vị nhận dạng lệch về đường dài, đắt, nhiều tin (giá/m² trung vị 89,4 so với 80,9 triệu của mọi đơn vị); Cẩm Lệ và Hòa Vang không đủ dữ liệu (6,6% số tin trong kiệt nằm ngoài phạm vi kết luận theo quận). Sai số chuẩn không hiệu chỉnh bậc tự do cho hiệu ứng cố định; kiểm chéo bằng bootstrap cho khoảng gần như trùng. Giá là giá rao.

## C. Văn bản khi dữ liệu giá thưa

**Câu hỏi.** Ở khu vực có ít tin (mô phỏng bằng đường cong độ thưa), văn bản đã che số có bù được phần thông tin vị trí mà mức giá khu vực mất đi không?

**Đã làm.** Dùng lại đường cong độ thưa (`src/w6/duong_cong_thua.py`): ở mức p, chỉ giữ dữ liệu giá của p% nhóm đơn vị trong phần học của mỗi fold; phần kiểm tra giữ nguyên. Bốn mô hình mỗi mức, cùng tham số: K1 (đặc trưng nội tại + mức giá khu vực), K5 (K1 + tọa độ, OSM, ảnh, hai cờ vị trí), K1T và K5T (thêm văn bản). "Văn bản" là cấu hình 7e không có vector câu: điểm Ridge trên TF-IDF của văn bản đã che số, học lồng trong fold và chỉ trên phần học đã cắt của mức đó, cộng 15 cột điều chế. K1, K5 dùng lại dự đoán đã lưu của đường cong cũ (md5 khớp); chạy lại K1 và K5 ở mức 2% qua đường code mới cho đúng dự đoán đã lưu (lệch 0). Đo một fold ở mức 100% mất 67 giây, ước toàn bộ 21 phút, nên chạy đủ các mức một lượt; thực tế 14,7 phút. Script `src/w6/abc_c_thua_van_ban.py`.

**Kết quả (seed rút 42; KTC 95% theo cặp).**

| Mức dữ liệu | R² K1 / K1T / K5 / K5T | K1T − K1 | K5T − K5 | K5 − K1 | Tỉ lệ bù (K1T − K1)/(K5 − K1) |
|---|---|---|---|---|---|
| 100% | 0,789 / 0,835 / 0,835 / 0,859 | +0,047 [+0,039; +0,055] | +0,024 [+0,018; +0,032] | +0,046 | 101% [84; 125] |
| 25% | 0,750 / 0,785 / 0,794 / 0,817 | +0,036 [+0,031; +0,042] | +0,023 [+0,017; +0,029] | +0,044 | 82% [66; 108] |
| 10% | 0,687 / 0,736 / 0,757 / 0,780 | +0,048 [+0,040; +0,058] | +0,022 [+0,016; +0,031] | +0,070 | 69% [57; 91] |
| 5% | 0,617 / 0,665 / 0,693 / 0,704 | +0,048 [+0,039; +0,060] | +0,011 [+0,003; +0,017] | +0,076 | 63% [49; 82] |
| 2% | 0,418 / 0,461 / 0,620 / 0,639 | +0,043 [+0,031; +0,056] | +0,019 [+0,011; +0,029] (không dùng làm kết luận: kiểm rò rỉ không đạt) | +0,201 | 21% [16; 28] |

Ở mức 10% và 2%, ba seed rút (42, 43, 44) cho K1T − K1 lần lượt +0,048, +0,039, +0,039 (10%) và +0,043, +0,034, +0,084 (2%); tỉ lệ bù ở mức 2% là 21%, 19% và 44%. Mức đóng góp của văn bản vào mô hình chỉ có mức giá khu vực gần như không đổi (khoảng +0,04 đến +0,05) dù dữ liệu thưa đến đâu, trong khi đóng góp của tọa độ + OSM + ảnh tăng từ +0,046 lên +0,201. Lý do thấy được trong số: Ridge học trên phần đã cắt cũng yếu đi, R² của riêng điểm văn bản giảm từ 0,735 (100%) xuống 0,348 (2%). Tách G* cho K5T − K5: ở mức 100% phần giữa đơn vị giảm 0,0165 và phần trong giảm 0,0074; ở mức 2% phần giữa giảm 0,0168 và phần trong chỉ giảm 0,0021.

**Kiểm rò rỉ ở mức 2%** (xáo văn bản và 15 cột điều chế giữa các tin, chạy lại đúng đường ống; đạt khi |ΔR²| ≤ 0,002 ở cả hai): K1T_xáo − K1 = −0,0003 [−0,0046; +0,0040], đạt; K5T_xáo − K5 = +0,0033 [−0,0014; +0,0081], **không đạt**, ghi là "nghi rò rỉ" theo luật đặt trước. Khoảng tin cậy chứa 0, và ở mức 2% mỗi fold chỉ học trên vài trăm tin, nên thêm 16 cột nhiễu cũng có thể làm R² dao động cỡ này; điều đó chưa được kiểm, và không chạy thêm phép xáo nào (quyết định của người dùng, decision_log điểm 420). Vì vậy **K5T − K5 ở mức 2% không được dùng làm kết luận**; con số chỉ ghi lại để đầy đủ. Các kết luận về mức thưa của phép C dựa trên K1T − K1 (phép xáo của nó đạt, −0,0003) và tỉ lệ bù; K1T − K1 ở mức 2% (+0,043) lớn hơn hẳn mức dao động của phép xáo.

**Đúng hay sai so với ước đoán.** Mức 100%: K5T − K5 = +0,024, đúng (ước +0,012 đến +0,025), sát cận trên. Mức 2%: cả ba ước đoán sai về phía thấp. K5T − K5 = +0,019 (ước +0,02 đến +0,06; ghi để đối chiếu với ước đoán, không dùng làm kết luận), K1T − K1 = +0,043 (ước +0,08 đến +0,20) và tỉ lệ bù 21% (ước 30% đến 80%). Lập luận "văn bản mang tên đường, tên khu nên bù cho vị trí khi thưa" chỉ đúng một phần: văn bản có mang thông tin vị trí (tỉ lệ bù 101% ở mức 100%), nhưng muốn đọc được thông tin đó Ridge cũng cần dữ liệu giá, nên khi thưa nó mất cùng lúc với mức giá khu vực.

**Giới hạn.** Đường cong chỉ mô phỏng kiểu thưa "thiếu hẳn một số đơn vị"; văn bản ở khu vực mới thật có thể khác văn phong. Không có vector câu (32 thành phần PCA của v8), nên K1T, K5T yếu hơn văn bản đầy đủ của v8. Siêu tham số TF-IDF của 7e giữ nguyên ở mọi mức (kể cả ngưỡng 20 tin cho mỗi cụm từ ở mức 2%), có thể bất lợi cho văn bản khi ít tin. Kiểm rò rỉ không đạt ở mô hình đủ vị trí (K5T − K5 ở mức 2% không dùng làm kết luận). Một lần chia fold.

## Điều này nói gì về việc dùng tọa độ chính xác + OSM trên dữ liệu công ty

**Đã đo.** Trên dữ liệu này, nâng độ phân giải của tọa độ + OSM từ phường lên đoạn đường tăng R² thêm +0,037 ở đơn vị chưa thấy (82% toàn bộ giá trị của tọa độ + OSM), và 79% phần tăng đó là đoán đúng hơn mức giá của cả đoạn đường; phần sai số giữa các tin trên cùng một đoạn đường chỉ giảm 0,008. Trên cùng một đoạn đường, tin tự khai nằm trong kiệt rẻ hơn tin mặt tiền khoảng 37% (cả đất và nhà), kiệt hẹp rẻ hơn kiệt rộng thêm khoảng 22%, nhưng đây là số mô tả từ bộ phân loại chưa đạt ngưỡng và chỉ dựa trên những tin người đăng tự ghi vị trí. Khi dữ liệu giá thưa, văn bản không thay được tọa độ + OSM + ảnh: ở mức 2% nó chỉ bù khoảng 21% (19–44% theo cách rút).

**Suy luận (chưa đo).** Ba kết quả này cùng chỉ về một hướng: thông tin vị trí đo được cho mọi tin, không phụ thuộc người đăng và không cần dữ liệu giá xung quanh, là thứ có giá trị lớn nhất ở nơi dữ liệu thưa. Vì vậy, nếu dữ liệu công ty có tọa độ chính xác của từng căn, đáng thử lại OSM (và ảnh) ở cấp từng căn, với hai thước đo đã dựng sẵn ở đây: (1) phép kiểu A (cấp đoạn đường so với cấp từng căn, tách G*) để xem phần sai số trong đoạn đường có giảm không; (2) hồi quy kiểu B, dùng khoảng cách tới mặt đường tính từ tọa độ thay cho lớp tự khai, để xem mức chênh mặt tiền/kiệt có giữ khi đo cho mọi tin. Phép A không chứng minh bước đoạn đường → từng căn sẽ có lợi; mức chênh ~37% của phép B là lý do để kỳ vọng phần trong đoạn đường có thông tin, nhưng con số đó chưa qua được kiểm bộ phân loại.

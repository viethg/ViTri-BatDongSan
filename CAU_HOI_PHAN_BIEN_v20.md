# Câu hỏi phản biện có thể gặp và cách trả lời (theo slide v20, 08/12/2026)

Dùng kèm [SLIDE_v20.pdf](../../reports/final/slide/SLIDE_v20.pdf) và [loi_noi_v20.md](loi_noi_v20.md). Khác bản v15: thêm câu 27–29 cho trang 10 (Ứng dụng và đề xuất); cập nhật số phụ lục (2a là phễu lọc dữ liệu, trang 30% tin bị loại thành 2b; thêm 6c là mô hình cuối của ba thành phố); v20 đổi cách quy ra tiền ở trang 4 (câu 20). Bản chi tiết hơn, có đường dẫn bằng chứng cho từng câu (viết đêm 07/12, theo slide cũ): [DEM_cau_hoi_kho.md](DEM_cau_hoi_kho.md).

**Cách dùng.** Mỗi câu gồm: câu trả lời ngắn (nói được trong 20–30 giây), phụ lục nên mở, và điểm yếu phải nói thật nếu bị hỏi tiếp. Mở phụ lục: bấm nút ở góc dưới bên phải của trang chính, hoặc vào "Mục lục phụ lục" (trang 12 của file PDF). Số của phụ lục là số trang chính mà nó bổ sung.

**Nguyên tắc chung khi trả lời.**
- Không biết thì nói chưa đo, và nói cần đo gì. Không đoán số.
- Mọi kết quả là trên giá rao, không phải giá giao dịch.
- Kết quả "so trong cùng đơn vị" là khác biệt quan sát được, không phải quan hệ nhân quả.
- Thay đổi sai số nói bằng "điểm %". Không nói R² "giải thích được".

## Bảng tra nhanh

| # | Câu hỏi | Mở phụ lục |
|---|---|---|
| 1 | Giá rao khác giá giao dịch thì kết quả còn ý nghĩa không? | 9a |
| 2 | Dữ liệu lấy ở đâu, thời gian nào, dùng cho sản phẩm được không? | 2a, Nguồn |
| 3 | Vì sao loại 30% tin rao Đà Nẵng? Có làm lệch kết quả không? | 2a, 2b |
| 4 | "Mức giá chung của khu vực" là vị trí hay là giá của tin khác? | 3a |
| 5 | Mô hình cuối gồm những gì? Vì sao 11–15%? | 6c, 3a, 3b |
| 6 | Tập test có bị dùng nhiều lần không? Có rò rỉ không? | 4a, Nguồn |
| 7 | Vì sao TP. HCM, Hà Nội giảm ít hơn Đà Nẵng nhiều? | 4c |
| 8 | "Đã có tin rao" là có bao nhiêu tin? Một tin thì sao? | 4a, 4b |
| 9 | Kịch bản 3 khoảng tin cậy rộng thế có tin được không? | 4d |
| 10 | Cả thành phố chưa có tin rao thì sao? | 4e |
| 11 | Vì sao bỏ ảnh vệ tinh? Ảnh tại đúng BĐS thì sao? | 5a, 7d |
| 12 | Hai phép thử ở trang 5 có cùng mốc so sánh không? | 5a |
| 13 | "Sai số" ở trang 6 là gì? 84–90% tính thế nào? | 6a, 6c |
| 14 | "Trong hẻm rẻ hơn 37%" có phải nhân quả không? | 6b |
| 15 | 31,6% ở bộ thứ hai có quá cao không? 25,8% thì dùng được gì? | 7c |
| 16 | Mô hình mốc ở trang 7 có yếu quá không? | 7b |
| 17 | Thử 45 đặc trưng thì kiểu gì cũng có cái "đạt"? | 7a |
| 18 | Vì sao tin được tọa độ do người đăng ghim? | 7b |
| 19 | Kết quả có do vài tỉnh lớn kéo không? | 7c |
| 20 | 166 triệu, 1,5 tỷ tính thế nào? | — |
| 21 | Cách làm này khác gì kỹ thuật GIS thông thường? | 7d |
| 22 | Tọa độ thay được thông tin tự khai: chắc chưa? | — |
| 23 | Áp dụng cho nhà thấp tầng trong khu đô thị được không? | 7c |
| 24 | Áp dụng cho chung cư được không? | 9b |
| 25 | Có phải chọn câu chuyện sau khi thấy số không? | Nguồn |
| 26 | Tọa độ từng BĐS còn dùng được vào việc gì nữa? | 6b |
| 27 | Dùng cho ngân hàng định giá tài sản đảm bảo được chưa? | 9a |
| 28 | Dùng cho dự án mới, khu đô thị chưa mở bán được không? | 9b |
| 29 | Dùng mô hình để phát hiện tin rao sai giá được không? | — |

## I. Bài toán và dữ liệu (trang 2, 3)

### 1. Giá rao khác giá giao dịch thì kết quả còn ý nghĩa không?
- **Trả lời:** đúng, đây là giới hạn lớn nhất và đã ghi ở trang Kết luận. Em đã tìm nguồn giá giao dịch công khai theo từng BĐS và không có nguồn nào dùng được. Kết quả ở đây là mức cải thiện tương đối khi thêm thông tin vị trí; bước tiếp theo là kiểm chứng lại trên giá giao dịch.
- **Mở:** phụ lục 9a (bảng 6 nguồn đã tra và lý do không dùng được).
- **Điểm yếu:** chưa biết mức lệch giữa giá rao và giá giao dịch có thay đổi theo vị trí hay không.

### 2. Dữ liệu lấy ở đâu, thời gian nào, dùng cho sản phẩm được không?
- **Trả lời:** bộ thứ nhất là bộ tin rao công khai trên Hugging Face (3,5 triệu tin toàn quốc, 06/2025–03/2026), em dùng nhà đất ở ba thành phố, 526 nghìn tin. Bộ thứ hai là một bộ tin rao công khai khác có tọa độ từng tin, 44 nghìn tin ở 18 tỉnh, thành (04–09/2025). Bộ thứ nhất có giấy phép phi thương mại (CC BY-NC 4.0), nên chỉ dùng để nghiên cứu.
- **Mở:** phụ lục 2a (phễu lọc: mỗi bộ còn khoảng một phần tư số tin); trang "Nguồn số liệu theo trang" nếu bị hỏi file cụ thể.

### 3. Vì sao loại 30% tin rao Đà Nẵng? Có làm lệch kết quả không?
- **Trả lời:** 30,3% tin (43.942 tin) thiếu tên đường hoặc phường nên không gán được vào đơn vị nào. Nhóm thiếu tên đường rẻ hơn khoảng 16%, nên dữ liệu còn lại không đại diện cho các tin đó. Đây cũng là một lý do nên có tọa độ: tin có tọa độ thì không bị loại. Tính cả phễu, Đà Nẵng còn 27,7% số tin ban đầu; bước mất nhiều nhất là gom tin đăng lại của cùng một BĐS (48,8%).
- **Mở:** phụ lục 2a (phễu lọc), 2b (nhóm bị loại khác gì).

### 4. "Mức giá chung của khu vực" là vị trí hay chỉ là giá của các tin khác?
- **Trả lời:** ở hình bậc thang, "biết vị trí" nghĩa là biết BĐS nằm ở quận, phường, đơn vị nào, và mô hình dùng mức giá của các tin rao khác trong cùng khu đó (không dùng giá của chính tin cần định giá). Tọa độ và tiện ích là bước sau, ở trang 4 đến 7.
- **Điểm yếu:** hình bậc thang là phân tích làm sau khi đã chấm tập test (03/12), dùng một mô hình hồi quy đơn giản; không đổi mô hình cuối nào. Số 17,9% không so trực tiếp với trang 4 vì khác mô hình.

### 5. Mô hình cuối gồm những gì? Vì sao đạt 11–15%?
- **Trả lời:** LightGBM với đặc điểm BĐS, mức giá khu vực, tọa độ, tiện ích OSM, và nội dung mô tả của tin rao (đã che mọi con số để giá không lọt qua chữ). Phụ lục 3a cho thấy từng bước thêm vào thì sai số giảm bao nhiêu.
- **Mở:** phụ lục 6c (thông tin mỗi mô hình dùng, sai số trên tập huấn luyện và tập test; nút "Mô hình cuối: 6c" ở trang 3), 3a (các phiên bản), 3b (nội dung mô tả giúp nhờ đâu: phần lớn không phải từ ngữ về vị trí), 3c (app demo).

### 6. Tập test có bị dùng nhiều lần không? Có rò rỉ không?
- **Trả lời:** tập test của mỗi thị trường để riêng từ đầu và chỉ chấm một lần; sau đó không đổi mô hình. Mức giá khu vực luôn tính lại trong từng phần của xác thực chéo, chỉ từ tập huấn luyện. Tin đăng lại của cùng một BĐS nằm cùng một phần. Ở bộ thứ hai, tập test được tách theo đơn vị trước khi xây mô hình đầu tiên, và các đặc trưng mới không dùng giá.
- **Điểm yếu:** các phân tích ở trang 3 đến 6 trên bộ thứ nhất đo trên tập huấn luyện (xác thực chéo), làm sau khi tập test đã chấm; đã ghi ở trang Nguồn.

## II. Vị trí cấp đơn vị (trang 4, 5, 6)

### 7. Vì sao TP. HCM và Hà Nội giảm ít hơn Đà Nẵng nhiều?
- **Trả lời:** vì chỗ để cải thiện ít hơn. Khi cả phường chưa có tin rao, sai số chưa có tọa độ ở TP. HCM là 18,9%, Hà Nội 19,4%, trong khi Đà Nẵng là 31,0%. Chiều thì giống nhau ở cả ba thành phố: càng thiếu tin rao gần đó, tọa độ và tiện ích OSM càng giúp nhiều.
- **Mở:** phụ lục 4c (ba thành phố khi tập huấn luyện thưa dần).
- **Điểm yếu:** em chưa kiểm được nguyên nhân vì sao sai số ban đầu ở hai thành phố lớn thấp hơn; chỉ nêu sự kiện.

### 8. "Đơn vị đã có tin rao" là có bao nhiêu tin? Đúng một tin thì sao?
- **Trả lời:** kịch bản 1 là chia ngẫu nhiên theo tin, tức BĐS cần định giá thường đã có các tin khác cùng đơn vị trong tập huấn luyện. Kịch bản 2 và 3 là đúng 0 tin của đơn vị (hoặc của phường) đó. Em chưa đo riêng trường hợp đơn vị có đúng một tin.
- **Mở:** phụ lục 4a (cách chia), 4b (năm kịch bản, có hai mức ở giữa: chỉ giữ 10% và 2% số đơn vị).

### 9. Kịch bản 3 khoảng tin cậy rộng thế có tin được không?
- **Trả lời:** kịch bản này chỉ có 47 phường nên khoảng tin cậy rộng (sai số chưa có tọa độ: 31,0%, khoảng tin cậy từ 22,0% đến 43,6%). Mức giảm là 15,1 điểm %, khoảng tin cậy từ 6,7 đến 27,4 điểm %, không chứa 0, và kết quả lặp lại ở ba cách chia phường.
- **Mở:** phụ lục 4d: khoảng giá hẹp lại, và mô hình xếp đúng thứ tự đắt rẻ giữa các đơn vị hơn (tương quan thứ hạng từ 0,61 lên 0,93).

### 10. Cả thành phố chưa có tin rao thì sao?
- **Trả lời:** đã thử mượn mô hình huấn luyện ở hai thành phố còn lại. Khi có từ khoảng 200 tin rao tại chỗ (Đà Nẵng, Hà Nội) hoặc 1.000 tin (TP. HCM) thì tự huấn luyện tại chỗ tốt hơn mượn.
- **Mở:** phụ lục 4e.

### 11. Vì sao bỏ ảnh vệ tinh? Ảnh tại đúng BĐS thì sao?
- **Trả lời:** ở cấp đơn vị, khi đã có tọa độ và tiện ích OSM thì thêm ảnh 10 m hay ảnh 0,6 m đều không giảm sai số (ảnh 0,6 m ở phường chưa có tin rao: −0,2 điểm %, khoảng tin cậy từ −0,8 đến +0,4). Dùng riêng thì ảnh giảm ngang tọa độ, nghĩa là ảnh mang cùng thông tin với tọa độ chứ không thêm thông tin mới. Ở cấp từng BĐS, em đã thử hình thái công trình nhận dạng từ ảnh vệ tinh: giảm 0,7 điểm % trên tập huấn luyện nhưng không lặp lại trên tập test.
- **Mở:** phụ lục 5a; phụ lục 7d (dòng "Hình thái công trình").
- **Điểm yếu:** phép so ở trang 5 chỉ làm ở Đà Nẵng. Nếu bị hỏi không dùng ảnh thì tiết kiệm bao nhiêu: em chưa đo chi phí.

### 12. Hai phép thử ở trang 5 có cùng mốc so sánh không?
- **Trả lời:** không hoàn toàn. Phép thử 1 so với mô hình chỉ có đặc điểm BĐS. Ở phép thử 2, ảnh vệ tinh được thêm vào mô hình đã có tọa độ và tiện ích OSM; SatCLIP và GeoCLIP được thêm vào mô hình có tiện ích OSM nhưng chưa có tọa độ (vì chúng là cách biểu diễn khác của tọa độ); bảng giá đất được thêm vào mô hình đã có cả ảnh 10 m.
- **Mở:** phụ lục 5a (bảng ghi rõ mỗi nguồn được thêm vào mô hình nào; dòng SatCLIP, GeoCLIP in đậm "chưa có tọa độ").

### 13. "Sai số" ở trang 6 là gì? 84–90% tính thế nào?
- **Trả lời:** là phần mô hình cuối còn định giá lệch. Em lấy bình phương độ lệch của từng tin, rồi tách tổng đó làm hai: phần do cả đơn vị bị định giá lệch cùng chiều, và phần do các BĐS trong cùng đơn vị lệch khác nhau. Thông tin có cùng giá trị cho cả đơn vị chỉ giảm được phần thứ nhất.
- **Mở:** phụ lục 6a (công thức và hình); 6c (mức sai số còn lại 1 − R² mà trang 6 chia làm hai phần: 0,135, 0,159, 0,186).
- **Điểm yếu:** 84–90% đo trên tập huấn luyện. Trên tập test, phần giữa các BĐS cùng đơn vị là 76–87% (Đà Nẵng thấp nhất). Kết luận "phần lớn" không đổi.

### 14. "Trong hẻm rẻ hơn mặt tiền 37%" có phải nhân quả không?
- **Trả lời:** không. Đây là so sánh các tin rao trong cùng một đơn vị, sau khi giữ cố định diện tích và loại hình. Mặt tiền hay hẻm được đọc tự động từ mô tả tin rao, đúng khoảng 72–86%, và khoảng một phần ba số tin không nói rõ. Hai con số ở trang 6 để minh họa rằng trong cùng đơn vị giá vẫn khác nhau nhiều.
- **Mở:** phụ lục 6b: trên bộ thứ hai, có tọa độ từng BĐS, BĐS sát hẻm rẻ hơn khoảng 10%.

## III. Vị trí của từng BĐS (trang 7, 8)

### 15. 31,6% có quá cao không? 25,8% thì dùng được gì?
- **Trả lời:** cao, vì ba lý do: bộ thứ hai không có nội dung mô tả; dữ liệu thưa (khoảng 5 tin rao mỗi đơn vị) và có nhiều tỉnh nhỏ; mọi đơn vị trong tập test đều chưa có tin rao trong tập huấn luyện. Kết quả ở trang 7 là mức cải thiện khi có tọa độ từng BĐS (giảm 5,8 điểm %), chưa phải một mô hình dùng ngay được. Với cùng cách làm, mô hình đủ thông tin ở Đà Nẵng đạt 12,8% trong kịch bản đơn vị chưa có tin rao.
- **Điểm yếu:** chưa đo được mức cải thiện khi cộng tọa độ từng BĐS vào một mô hình mạnh như mô hình cuối của Đà Nẵng, vì bộ thứ nhất không có tọa độ từng BĐS.

### 16. Mô hình mốc ở trang 7 có yếu quá không?
- **Trả lời:** mô hình mốc đã có mọi đặc điểm BĐS, mức giá khu vực, tọa độ và tiện ích tại tâm đơn vị. Em còn dùng một mốc chặt hơn: giữ nguyên mọi thứ nhưng xáo tọa độ giữa các BĐS cùng đơn vị. So với mốc xáo đó, tọa độ thật vẫn giảm 3,45 điểm % (khoảng tin cậy từ 2,84 đến 4,03), so với 4,18 điểm % khi so với mốc tâm đơn vị.
- **Mở:** phụ lục 7b.

### 17. Thử 45 đặc trưng thì kiểu gì cũng có cái "đạt"?
- **Trả lời:** em chặn theo ba lớp. Vòng lọc đầu làm ở một lần chia dữ liệu; nhóm chỉ được giữ khi đạt ở một lần chia khác, có hiệu chỉnh cho việc kiểm định nhiều nhóm (Holm, 7 nhóm); có 5 đặc trưng ngẫu nhiên làm đối chứng và chỉ 1 trong 5 qua vòng đầu. Cuối cùng mới chấm một lần trên tập test để riêng.
- **Mở:** phụ lục 7a. Bảng ghi khoảng tin cậy đã hiệu chỉnh Holm và cột "R² tăng rõ?": nhóm giá các BĐS lân cận có MdAPE giảm rõ nhưng R² không tăng rõ, nên chưa đạt.
- **Điểm yếu:** ở bước thứ ba (thêm đặc trưng mới), sai số trung vị giảm 1,2 điểm % nhưng tỉ lệ tin lệch dưới 10% không tăng (20,2% rồi 20,1%).

### 18. Vì sao tin được tọa độ do người đăng ghim?
- **Trả lời:** chưa đối chiếu được với địa chỉ thật. Có ba bằng chứng gián tiếp: tọa độ thật tốt hơn hẳn tọa độ xáo trong cùng đơn vị (nếu ghim bừa thì hai cái phải ngang nhau); chỉ 3,8% tin trùng tọa độ với tin khác; và khi cố ý làm lệch 50 m vẫn giữ 85% mức giảm, nên sai lệch vừa phải khi ghim không làm hỏng kết quả.
- **Mở:** phụ lục 7b; trang 8 (hình trái).

### 19. Kết quả có do vài tỉnh lớn kéo không?
- **Trả lời:** không chỉ do một nơi. Trên tập huấn luyện, mức giảm ở TP. HCM cũ là 2,0 điểm %, ngoài TP. HCM cũ là 5,0 điểm %; đất giảm 5,2, nhà riêng giảm 1,8. Tọa độ từng BĐS giúp nhiều hơn ở đất, ở nơi xa trung tâm và ở đơn vị rộng.
- **Mở:** phụ lục 7c.
- **Điểm yếu:** các cách chia nhóm chồng lấn nhau; đây là phân tích mô tả.

### 20. 166 triệu, 1,5 tỷ tính thế nào?
- **Trả lời:** mức giảm sai số 4,6 điểm % nhân với giá trung vị của một BĐS trong bộ thứ hai là 3,6 tỷ. Trang 4 tính cùng cách, với giá trung vị Đà Nẵng 9,6 tỷ: ví dụ 15,1 điểm % × 9,6 tỷ ≈ 1,5 tỷ. Đây là quy đổi xấp xỉ theo giá trung vị, không phải số tiền lệch đo trên từng BĐS. Sai số phần trăm của giá/m² cũng là sai số phần trăm của giá cả BĐS, vì diện tích đã biết.

### 21. Cách làm này khác gì kỹ thuật GIS thông thường?
- **Trả lời:** về đặc trưng thì không khác nhiều: khoảng cách, số tiện ích trong bán kính, mạng đường. Phần em làm là đo có kiểm định xem thứ nào thật sự giảm sai số, ở kịch bản nào, và cần tọa độ chính xác tới đâu. Em cũng đã thử ba kỹ thuật học sâu hơn; không kỹ thuật nào được xác nhận.
- **Mở:** phụ lục 7d.

### 22. "Tọa độ thay được thông tin tự khai": chắc chưa?
- **Trả lời:** khi đã có thông tin tự khai, tọa độ vẫn giảm thêm 3,7 điểm % (khoảng tin cậy từ 2,5 đến 5,1). Ngược lại, khi đã có tọa độ, thêm thông tin tự khai chỉ giảm 0,3 điểm %.
- **Điểm yếu:** mức 1,2 điểm % của riêng thông tin tự khai chưa tính khoảng tin cậy. Khoảng một phần ba số tin không khai mặt tiền hay hẻm (32% ở TP. HCM), nên một phần khác biệt là do thiếu khai. Phép lệch tọa độ (hình trái) đo trên tập huấn luyện với một lần dời ngẫu nhiên.

## IV. Kết luận, ứng dụng và đề xuất (trang 9, 10)

### 23. Áp dụng cho nhà thấp tầng trong khu đô thị được không?
- **Trả lời:** cách làm chuyển được: chỉ cần kinh độ, vĩ độ của từng BĐS, các thông tin vị trí còn lại tính tự động từ bản đồ mở. Nhưng em chưa kiểm trên dữ liệu khu đô thị. Phần về hẻm không áp dụng ở khu đã quy hoạch; phần dùng được là tiện ích, môi trường xung quanh và mạng đường. Mức giảm ở khu quy hoạch đều có thể nhỏ hơn, nên đề xuất ở trang 10 là lưu tọa độ và thử lại trên giá giao dịch của một khu nhà thấp tầng.
- **Mở:** phụ lục 7c.
- **Điểm yếu:** dữ liệu hiện có là tin rao ở khu dân cư hỗn hợp; chưa có số nào cho khu đô thị.

### 24. Áp dụng cho chung cư được không?
- **Trả lời:** tọa độ thì không, vì các căn hộ cùng tòa có cùng tọa độ. Em có mô hình riêng cho căn hộ: trên tập test, sai số 13,3% (khoảng tin cậy từ 9,9% đến 18,7%). Ở chung cư Đà Nẵng, 68% mức biến động giá/m² nằm giữa các dự án, nên biết căn hộ thuộc dự án nào quan trọng hơn tọa độ. Tầng và hướng của căn hộ thì em chưa thử, vì dữ liệu tin rao không có.
- **Mở:** phụ lục 9b.

### 25. Có phải chọn câu chuyện sau khi thấy số không?
- **Trả lời:** hướng "vị trí của từng BĐS" được chọn sau một kết quả khám phá ở TP. HCM (29/11). Vì vậy em kiểm lại trên 17 tỉnh, thành khác với quy trình ghi trước: ước đoán và luật đọc kết quả ghi vào nhật ký trước khi chạy, tập test tách trước khi xây mô hình và chỉ chấm một lần. Các phân tích làm sau khi đã chấm tập test đều ghi rõ là phân tích sau.
- **Mở:** trang "Nguồn số liệu theo trang".

### 26. Tọa độ từng BĐS còn dùng được vào việc gì nữa?
- **Trả lời:** có tọa độ từng BĐS thì đo được thị trường trả giá bao nhiêu cho từng đặc điểm vị trí, so trong cùng đơn vị. Ví dụ đã đo: sát hẻm rẻ hơn khoảng 10%; vị trí thấp hơn xung quanh từ 1 m trở lên có giá rao/m² thấp hơn 2,6% (khoảng tin cậy từ 0,6% đến 4,6%), chủ yếu ở vùng cao. Hướng Tây so với hướng Đông và đường dây điện cao thế thì chưa phát hiện khác biệt.
- **Mở:** phụ lục 6b (hình có sát hẻm; các số về vị trí thấp, hướng, đường dây điện không còn trên trang, chỉ có trong ghi chú người nói).
- **Điểm yếu:** phép "vị trí thấp" thấy rõ ở vùng cao, không rõ ở vùng thấp, nên không được gọi là "giá của rủi ro ngập". "Chưa phát hiện" không có nghĩa là thị trường không trả giá cho yếu tố đó.

### 27. Dùng cho ngân hàng định giá tài sản đảm bảo được chưa?
- **Trả lời:** chưa. Mô hình mới đo trên giá rao, chưa đo trên giá giao dịch; sai số 11–15% chỉ đủ làm giá tham khảo. Vì vậy ô ngân hàng ở trang 10 để màu xám, và đề xuất 2 là thử lại trên giá giao dịch của một khu nhà thấp tầng, đặt trước mức giảm tối thiểu, không đạt thì dừng.
- **Mở:** phụ lục 9a (chưa có nguồn giá giao dịch công khai theo từng BĐS).

### 28. Dùng cho dự án mới, khu đô thị chưa mở bán được không?
- **Trả lời:** đây không phải việc mô hình nên làm. Giá bán lần đầu do chủ đầu tư định, nên không cần mô hình để đoán lại giá đó. Ô "Nghiên cứu thị trường" ở trang 10 là ước lượng mặt bằng giá *nhà đất* quanh một khu chưa có tin rao, đo ở Đà Nẵng (sai số 16% thay vì 31%, trang 4).
- **Mở:** phụ lục 9b (căn hộ ở khu đô thị chưa có tin rao: 17,2%, khoảng tin cậy rộng vì chỉ 8 phân khu).
- **Điểm yếu:** ở TP. HCM và Hà Nội mức giảm chỉ khoảng 1,5 điểm % (bảng ở trang 4); chưa có số nào đo trên dữ liệu khu đô thị.

### 29. Dùng mô hình để phát hiện tin rao sai giá được không?
- **Trả lời:** không nên. Mô hình học từ chính giá rao, và 84–90% sai số là khác biệt giữa các BĐS trong cùng đơn vị mà mô hình không biết lý do (trang 6). Một tin lệch khỏi giá ước tính chưa chắc là rao sai giá.

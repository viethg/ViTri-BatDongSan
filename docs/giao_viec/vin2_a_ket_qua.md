# Kết quả vin2_a — đo nền cho kịch bản "căn trong phân khu đã có tin" (05/12/2026, tab code)

Giao việc: [20261205_vin2_a.md](20261205_vin2_a.md). **Chỉ đo, không chọn mô hình, không thêm đặc trưng, không tinh chỉnh.** Chưa commit.

- Script: [a_do_nen.py](../../src/vin2/a_do_nen.py) (A1–A5, một lượt ~1 phút) và [boc_toa_tang.py](../../src/vin2/boc_toa_tang.py) (regex tòa, tầng, mã căn).
- Log: [log_a.txt](../../results/vin2/log_a.txt) (ghi thêm; 6 lần chạy, số dưới đây lấy từ **lần 6**; lần 1–3 có sửa regex/sửa lỗi, xem mục 7). Bảng: [a1_ty_le_dai_do_thi.csv](../../results/vin2/a1_ty_le_dai_do_thi.csv), [a2_san_nhieu.csv](../../results/vin2/a2_san_nhieu.csv), [a3_a5_chi_so.csv](../../results/vin2/a3_a5_chi_so.csv), [a4_ro_ri.csv](../../results/vin2/a4_ro_ri.csv), [a5_cap_dung.csv](../../results/vin2/a5_cap_dung.csv). Dự đoán từng tin: [oof_a/](../../results/vin2/oof_a/). Giá trị bóc: `data/interim/vin2/a1_boc.parquet`.
- Mẫu kiểm cho điều phối: [a_mau_kiem_toa.csv](../../results/vin2/a_mau_kiem_toa.csv) (40 tin, đúng giao việc) và [a_mau_kiem_tang.csv](../../results/vin2/a_mau_kiem_tang.csv) (thêm: 20 tin có tầng + 20 tin có mã căn, vì mẫu chính chỉ có 2 tin có tầng, 1 tin có mã căn). Không có cột giá; trong đoạn trích, số điện thoại và số tiền đã che thành `[số]`, `[giá]`.
- Dữ liệu: `df_scope_vin` 18.243 tin, loại 1.865 tin tập kiểm tra cuối V (chỉ đọc cột `id`) → **16.378 tin** (khớp kỳ vọng; trùng đúng với `tap == "cv"`).
- Số phép đo: 5 (A1–A5), 13 dòng chỉ số ở [a3_a5_chi_so.csv](../../results/vin2/a3_a5_chi_so.csv).

Ký hiệu: MdAPE = trung vị |giá đoán/giá thật − 1|; MdPE = trung vị (giá đoán/giá thật − 1), dương là đoán cao; PPEx = % tin sai không quá x%; KTC 95% của MdAPE: bootstrap 1.000 lần theo phân khu, seed 42.

## A1. Bóc tòa, tầng, mã căn

| Chỉ tiêu (16.378 tin) | Tỉ lệ | Ước đoán |
|---|---|---|
| Có tòa | **42,4%** | 40–65% (trong khoảng, sát cận dưới) |
| Có tầng (số) | **7,0%** (từ chữ "tầng" 4,9%, từ mã căn 2,1%; "lầu" 0,1%) | 15–40% (**thấp hơn nhiều**) |
| Có tầng hoặc nhóm tầng (cao/trung/thấp) | 28,0% | — |
| Mã căn đầy đủ (tòa + số căn) | 2,1% (+0,1% có số căn, không rõ tòa) | — |
| Có cả tòa và tầng | 4,9% | — |
| Cờ nhiều căn (để trống) | 3,0% | — |

Theo đại đô thị (≥ 300 tin; đủ bảng ở file):

| Đại đô thị | n | Tòa | Tầng | Mã căn | Tòa + tầng |
|---|---|---|---|---|---|
| Ocean Park | 4.449 | 53,8% | 7,7% | 4,6% | 6,9% |
| Grand Park | 3.466 | 35,7% | 7,8% | 1,5% | 5,6% |
| Smart City | 2.817 | 50,8% | 8,7% | 2,3% | 5,8% |
| Central Park | 1.282 | 53,0% | 3,7% | 0,4% | 3,2% |
| Golden River | 749 | 31,1% | 2,9% | 0,3% | 1,6% |
| Times City | 634 | 47,0% | 5,7% | 0,2% | 4,6% |
| Ocean Park 2 | 610 | 10,2% | 9,2% | 0,0% | 1,6% |
| Gardenia | 504 | 22,0% | 4,0% | 0,8% | 2,2% |
| Royal City | 412 | 43,2% | 5,3% | 1,2% | 3,2% |
| Skylake | 391 | 19,9% | 3,8% | 0,5% | 1,0% |
| West Point | 361 | 29,1% | 2,5% | 0,3% | 1,1% |

(Tên đại đô thị ở bảng này lấy từ cột `dai_do_thi` của dữ liệu; báo cáo gửi đi cần đổi sang mã ĐT.)

**Tầng ít là do dữ liệu, không do regex:** ba nguồn bóc tầng độc lập cũng chỉ thấy 5–8% tin có tầng, và trùng số với A1 ở 95–98% tin cả hai cùng có:

| Nguồn so | Tin V có tầng ở nguồn đó | Cả hai có | Trùng số |
|---|---|---|---|
| `vin_regex_features` (đầu vào c3) | 1.236 (7,5%) | 749 | 95,3% |
| w5 `dac_diem_regex` | 899 (5,5%) | 672 | 97,5% |
| w5 `dac_diem_llm_tat_ca` (5.702 tin V có dòng) | 1.030 (6,3%) | 661 | 97,4% |

Nối w5: 14.243 tin V thuộc phần `kham_pha`/`kiem_chung`; 2.135 tin thuộc `giu_lai` hoặc không có ở w5 → không nối (chỉ đọc cột `id`, `phan` để lọc). Đặc trưng w5 chỉ dùng để so như trên, không đưa vào phép đo nào.

## A2. Sàn nhiễu giá rao (nhóm "cùng căn", đăng cách nhau ≤ 60 ngày)

Lệch = |ln(giá/m²) − trung vị ln(giá/m²) của nhóm|, đổi ra %.

| Bản | Loại nhóm | Số nhóm | Số tin | Trung vị lệch | P75 | P90 |
|---|---|---|---|---|---|---|
| Chặt | tất cả | 65 | 136 | **1,17%** | 3,11% | 5,61% |
| Chặt | cùng nhóm tài sản | 10 | 21 | 1,46% | 2,92% | 5,61% |
| Chặt | khác nhóm tài sản | 55 | 115 | 1,16% | 3,32% | 4,81% |
| Lỏng (bỏ tầng) | tất cả | 1.144 | 4.239 | **2,90%** | 7,38% | 14,41% |
| Lỏng | cùng nhóm tài sản | 26 | 52 | 0,06% | 1,50% | 4,14% |
| Lỏng | khác nhóm tài sản | 1.118 | 4.187 | 2,94% | 7,42% | 14,55% |

- Bản chặt: cùng phân khu + tòa + tầng + |Δ diện tích| ≤ 1 m², **hoặc** cùng phân khu + mã căn đầy đủ. Bản lỏng: cùng phân khu + tòa + |Δ diện tích| ≤ 1 m². Nhóm nối bắc cầu (A giống B, B giống C → một nhóm): bản chặt nhóm lớn nhất 3 tin; bản lỏng lớn nhất 51 tin.
- "Cùng/khác nhóm tài sản": nhóm mà mọi tin cùng một `nhom_tai_san` / nhóm có ≥ 2 `nhom_tai_san`.
- Ước đoán 2–5% (bản chặt): **thấp hơn** (1,17%), nhưng chỉ 136 tin — mẫu nhỏ và lệch (chỉ gồm tin có ghi tầng).

## A3. c3 đánh giá theo cách mới

Pipeline: chạy nguyên đoạn đầu [vin_mo_hinh.py](../../src/vin/vin_mo_hinh.py) (kiểm md5 dữ liệu, fold), cột c3 = 15 cột c0 + 39 cột OSM, `PARAMS_V4`, mức giá khu vực tắt, như chế độ `c3`.

| Phép | n (phân khu) | MdAPE [KTC 95%] | MdPE | PPE5 | PPE10 | PPE20 | MAPE |
|---|---|---|---|---|---|---|---|
| (i) `fold_ts_s42` | 16.378 (36) | **6,43%** [5,58; 7,39] | +0,03% | 40,6% | 67,7% | 90,2% | 14,58% |
| (ii) theo thời gian | 2.318 (21) | **5,72%** [4,94; 6,70] | +1,22% | 44,8% | 73,6% | 93,9% | 7,83% |
| (i), chỉ chấm trên tin của (ii) — mô tả | 2.318 (21) | 5,38% [4,63; 6,18] | +0,10% | 47,4% | 75,9% | 94,5% | 7,35% |

- (i) tái tạo đúng 6,43% của [vin_thang.csv](../../results/vin/vin_thang.csv) (ước đoán 6,4% ± 0,1: **trúng**).
- (ii): tập huấn luyện = 12.580 tin đăng ≤ 31/01/2026 (kể cả tin phân khu "(chưa rõ)"). Tin 01/02–31/03/2026: 3.798; bỏ 1.479 tin phân khu "(chưa rõ)"; bỏ 1 tin (1 phân khu) chưa có tin ở phần học → **kiểm tra 2.318 tin, 21 phân khu**. Ước đoán 7–10%: **thấp hơn** (5,72%).
- So trên **cùng tập tin**: chia theo thời gian kém chia ngẫu nhiên 0,34 điểm % (5,72% so với 5,38%) và đoán cao hơn (MdPE +1,22% so với +0,10%). (ii) thấp hơn (i) toàn bộ chủ yếu vì tập kiểm tra của (ii) không có tin phân khu "(chưa rõ)".
- KTC của (ii) chỉ dựa trên 21 cụm phân khu → thô.

## A4. Rò rỉ "cùng căn" ở (i)

| | Bản chặt | Bản lỏng (mô tả) |
|---|---|---|
| Tin kiểm tra ở (i) có tin "cùng căn" ở phần học cùng fold | **89 / 16.378 = 0,54%** (65,4% số tin thuộc nhóm ≥ 2) | 3.887 = 23,73% |
| Sau khi dựng lại fold | 0 | 3.897 = 23,79% |

- Fold mới: gộp `nhom_tai_san` ∪ nhóm cùng căn bản chặt (16.161 → 16.101 nhóm), chia 5 fold bằng `p1_lib.greedy_folds` seed 42 — **cùng hàm đã dựng `fold_ts_s42`**, không dùng `sklearn.GroupKFold` như chữ trong giao việc, để chỉ khác một chỗ là cách gộp nhóm. Cỡ fold 3.275–3.276.
- c3 trên fold mới: **MdAPE 6,41%** [5,54; 7,40], MdPE −0,04%, PPE5 40,8%, PPE10 67,9%, PPE20 90,2%, MAPE 14,53%. Trước → sau: 6,43% → 6,41% (**−0,02 điểm %**).
- Ước đoán (10–30% tin, MdAPE tăng 0,3–1,5 điểm %): **sai** — rò rỉ cùng căn đo được gần như bằng 0. Giới hạn: chỉ phát hiện được cặp cùng căn khi tin có ghi tầng hoặc mã căn (7% tin), nên tin đăng lại cùng căn mà không ghi tầng thì phép đo không thấy.
- Bản lỏng (~24%) chủ yếu là căn cùng tòa, cùng diện tích, **khác tầng hoặc không rõ tầng** — thông tin hợp lệ của kịch bản "phân khu đã có tin", không nhất thiết là rò rỉ; chỉ để mô tả.

## A5. Mốc không học máy: giá căn so sánh

Cách tính: đoán ln(giá/m²) = trung vị các tin phần học **cùng phân khu, đăng trong 90 ngày trước** tin cần đoán (cửa sổ [t − 90 ngày, t)); < 5 tin → mở 180 ngày; vẫn < 5 → trung vị mọi tin phần học của phân khu (ở (i) gồm cả tin đăng sau t); phân khu không có tin học → trung vị đại đô thị → trung vị chung. Bản tòa: cùng phân khu + cùng tòa, ≥ 3 tin trong 90 ngày, không đủ thì 180 ngày, không đủ nữa thì lùi về cách tính phân khu.

| Mốc | Kịch bản | n (phân khu) | MdAPE [KTC 95%] | MdPE | PPE5 | PPE10 | PPE20 | MAPE |
|---|---|---|---|---|---|---|---|---|
| Phân khu | (ii) | 2.318 (21) | **6,87%** [5,70; 7,95] | +0,98% | 39,5% | 65,6% | 90,9% | 9,11% |
| Phân khu | (i) sau sửa | 16.378 (36) | **8,48%** [7,52; 9,58] | −2,66% | 31,9% | 56,9% | 84,6% | 17,13% |
| Phân khu | (i) sau sửa, trên tin của (ii) | 2.318 (21) | 6,63% [5,41; 7,80] | +0,53% | 40,3% | 67,3% | 91,2% | 8,81% |
| Tòa | (ii) | 2.318 (21) | **6,83%** [5,98; 7,84] | +1,45% | 39,1% | 64,6% | 91,3% | 9,18% |
| Tòa | (i) sau sửa | 16.378 (36) | **8,47%** [7,59; 9,57] | −2,15% | 32,2% | 56,9% | 84,7% | 17,13% |
| Tòa | (i) sau sửa, trên tin của (ii) | 2.318 (21) | 6,62% [5,70; 7,65] | +1,13% | 40,1% | 66,6% | 91,2% | 8,87% |

- Cấp dùng ([a5_cap_dung.csv](../../results/vin2/a5_cap_dung.csv)): bản phân khu dùng cửa sổ 90 ngày cho 99,4% tin ở (ii), 98,8% ở (i). Bản tòa dùng được mức tòa cho 39,9% tin ở (ii) (90 ngày 30,2% + 180 ngày 9,7%) và 32,4% ở (i); còn lại lùi về phân khu.
- Ước đoán: bản phân khu 8–12% → (i) 8,48% **trong khoảng**, (ii) 6,87% **thấp hơn**; bản tòa 6–9% → **trong khoảng** ở cả hai, nhưng **không tốt hơn** bản phân khu (6,83% so với 6,87%; 8,47% so với 8,48%).
- So c3 trên (ii): 5,72% so với mốc 6,87% → c3 tốt hơn mốc 1,15 điểm % (chưa làm bootstrap so theo cặp; KTC hai bên chồng nhau một phần).

## Nhận xét ngắn

1. **Tầng hiếm được ghi** (7% tin; tòa 42%). Đây là giới hạn của dữ liệu tin rao, không phải của regex (ba nguồn bóc độc lập cũng 5–8%). Đặc trưng theo căn (tầng, mã căn) chỉ có ở số ít tin.
2. **Sàn nhiễu:** cùng căn (bản chặt) lệch trung vị ~1,2% nhưng chỉ có 136 tin; cùng tòa + cùng diện tích, không xét tầng, lệch ~2,9%. Với phần lớn tin không ghi tầng, mức ~3% là con số gần với giới hạn thực tế hơn. Đây là gợi ý, chưa phải kết luận: mẫu bản chặt nhỏ và chỉ gồm tin có ghi tầng.
3. **6,4% của (i) không bị thổi phồng bởi rò rỉ cùng căn đo được** (0,54% tin, sửa xong MdAPE chỉ đổi −0,02 điểm %); nhưng phép đo không thấy được tin đăng lại mà không ghi tầng.
4. **Chia theo thời gian** trên phân khu đã có tin: 5,72%; trên cùng tập tin kém chia ngẫu nhiên 0,34 điểm % và đoán cao ~1%.
5. **Mốc giá căn so sánh** ~6,6–6,9% trên tin 02–03/2026; c3 hơn mốc ~1,1 điểm %. Mốc theo tòa không hơn mốc theo phân khu.

## Ca khó (cho điều phối kiểm)

- **"S1", "S2" ở Ocean Park (373 tin) và "S2"–"S4" ở Smart City** không có số phân tòa (.NN): thường là cụm "Sapphire 1/2" chứ không phải một tòa → mã tòa thô. A2 bản lỏng và mốc tòa coi chúng như một tòa.
- **"L81" ở Central Park (204 tin)** có thể là câu "view Landmark 81" chứ không phải tòa của căn; tương tự "L6" ở Golden River (3 tin). Regex không phân biệt được.
- **"T16" ở Grand Park (18 tin)** đến từ luật chung "tòa/tháp + mã"; chưa rõ nghĩa.
- **Ocean Park 2** (P1–P8, L1, N1–N3, C2…): chỉ có luật chung "tòa + mã", chưa kiểm.
- **Tầng 1–3:** 147 / 1.147 giá trị tầng; đã bỏ các ngữ cảnh tiện ích, văn phòng môi giới, "N tầng 1 hầm", nhưng có thể còn sót.
- **Quy ước tự đặt:** "12A" → tầng 13, "3A" → tầng 4; tầng tối đa 81; số căn 01–40; mô tả có ≥ 3 tòa/tầng/mã căn khác nhau và tiêu đề không có → coi là tin nhiều căn, để trống (3,0% tin); có hai giá trị thì lấy giá trị đầu.
- A2 bản lỏng nối bắc cầu thành nhóm tới 51 tin.

## Việc ngoài phạm vi (ghi lại, không làm)

- Chưa thêm dòng vào [CHI_MUC_PHEP_THU.md](../../results/CHI_MUC_PHEP_THU.md) và `results_summary.md` (để điều phối quyết định ghi thế nào).
- Chưa so c3 với mốc A5 bằng bootstrap theo cặp.
- Bóc tầng bằng LLM có lẽ không tăng nhiều độ phủ (nguồn LLM w5 cũng chỉ 6,3%), nên không đề xuất làm.
- File mẫu phụ [a_mau_kiem_tang.csv](../../results/vin2/a_mau_kiem_tang.csv) là phần thêm ngoài giao việc (nhỏ, chỉ để kiểm độ đúng).

## Sự cố

- Khi tạo [NHAT_KY_VIN2.md](../vin2/NHAT_KY_VIN2.md), tab này **ghi đè mục "vin2_b"** mà tab vin2_b đã ghi trước đó. Không có bản sao lưu; đã để một dòng nhắc trong nhật ký. Cần tab vin2_b ghi lại mục của mình.

## Ghi chú các lần chạy

1. Regex bản đầu.
2. Sửa regex sau khi soát số đếm tổng hợp (không xem từng tin): bỏ mã tòa có khoảng trắng kiểu "cao 35" (luật chung bắt nhầm "tòa cao 35 tầng"); bỏ tầng của tiện ích, văn phòng môi giới, và trường hợp "45 tầng 1 hầm"; thêm các dòng so trên cùng tập tin (ii). Tỉ lệ có tầng giảm từ 8,5% xuống 7,0%; A3 (i), (ii) không đổi.
3. **Sửa lỗi mốc theo tòa:** tin không có tòa (giá trị rỗng NaN) bị coi là một tòa tên "nan", làm 86% tin "dùng mức tòa". Số A5 bản tòa ở lần 2 là sai.
4–6. Che số tiền trong đoạn trích của file mẫu (lần 4–5 mẫu che bị lỗi ký tự, che nhầm chữ sau số); số đo không đổi (md5 [a3_a5_chi_so.csv](../../results/vin2/a3_a5_chi_so.csv) giống nhau ở lần 4–6).

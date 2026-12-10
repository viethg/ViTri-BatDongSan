# Theo dõi điền báo cáo tuần 4

Báo cáo khung: `docs/w4/BAO_CAO_TUAN4_KHUNG.md`. Công cụ: `src/tools/theo_doi_bao_cao.py` (chạy từ thư mục gốc, chỉ dùng thư viện chuẩn).

## Quy trình

1. **Phiên chạy phép thử** (phiên khác) giữ đúng quy tắc của quy ước dự án:
   - khai báo trong `decision_log.md`;
   - thêm dòng vào `results/CHI_MUC_PHEP_THU.md`;
   - ghi số vào `results_summary.md`, mục AC.

   Phiên này **không sửa** báo cáo khung và file này.
2. **Phiên điền báo cáo** (một phiên duy nhất, hoặc người dùng), mỗi lần:
   - `python src/tools/theo_doi_bao_cao.py`. Lệnh in: nguồn nào đã đổi, kết quả nào mới chưa có chỗ trong báo cáo, mỗi mục còn bao nhiêu ô trống.
   - Điền mục có nguồn đổi. Số lấy từ csv/log/mục AC, không lấy từ trí nhớ.
   - Sửa cột "Trạng thái" ở bảng dưới.
   - `python src/tools/theo_doi_bao_cao.py --da-dien 3.3` để ghi mốc cho mục vừa điền. Dùng `--da-dien all` khi đã rà hết.
   - Có kết quả mới chưa có chỗ trong báo cáo: thêm một dòng vào bảng dưới (và thêm mục hoặc ô vào báo cáo khung).
3. **Ô trống trong báo cáo:**
   - `⟦CHỜ: …⟧` là chưa có số.
   - `⟦ĐIỀN: …⟧` là có số, chưa viết.
   - Nộp khi script báo 0 ô ở mọi mục.

**Trạng thái:**
- `CHỜ CHẠY`: phép chưa xong;
- `CÓ SỐ`: có số, chưa viết;
- `NHÁP`: đã viết, chưa đối chiếu số với csv;
- `ĐÃ KIỂM`: số đã đối chiếu với file gốc.

## Bảng theo dõi

Cột "Nguồn": các đường dẫn cách nhau bởi `;`.
- `results_summary.md#AC4` nghĩa là mục `### AC4.` của `results_summary.md`.
- Đường dẫn chưa tồn tại (kết quả sắp có) vẫn ghi vào. Script sẽ báo "chưa có" cho đến khi file xuất hiện.

| Mục | Nội dung | Mã | Nguồn | Trạng thái |
|---|---|---|---|---|
| 1 | Tóm tắt tuần | — | (viết sau cùng 25/11/2026, cập nhật 26/11/2026 theo 3.7–3.8) | NHÁP |
| 2 | Thuật ngữ mới | — | docs/w4/SPEC_TUAN4.md; docs/w4/SPEC_CHUNG_CU.md | NHÁP |
| 3.1 | Thiết kế, số phép thử (87), Bảng 2 | — | docs/w4/SPEC_TUAN4.md; results/CHI_MUC_PHEP_THU.md; results_summary.md#AC14; results_summary.md#AD4 | NHÁP |
| 3.2 | Mức sẵn sàng dữ liệu | Việc 1 | results_summary.md#AC1; results/w4/do_san_sang.json; results/w4/do_san_sang_ty_le_co.csv; results/w4/log_do_san_sang.txt | NHÁP |
| 3.3 | Bậc thang vị trí; Hình 1 | 2a | results_summary.md#AC4; results/w4/w4_2a.csv; results/w4/log_w4_2a.txt | ĐÃ KIỂM |
| 3.4 | Tin rao lệch giá | 2c | results_summary.md#AC3; results/w4/w4_2c_chi_so.csv; results/w4/w4_2c_do_nhay.csv; results/w4/w4_2c_nhom.csv; results/w4/log_w4_2c.txt | NHÁP |
| 3.5 | Vector mô tả, v7, phân rã, độ bền; Hình 2 | 2b; Độ bền D-txt − v6 | results_summary.md#AC5; results_summary.md#AC6; results_summary.md#AC7; results/w4/log_w4_2b.txt; results/w4/log_w4_2b_che.txt; results/w4/log_w4_2b_chay_thu.txt; results/w4/log_w4_2b_nhung_che.txt; results/w4/log_w4_2b_nhung_chua_che.txt; results/w4/log_w4_2b_do_che.txt; results/w4/log_w4_2b_phan_ra_hieu.txt; results/w4/w4_2b.csv; results/w4/w4_2b_phan_ra.csv; results/w4/w4_2b_phan_ra_hieu.csv; results/w4/w4_2b_do_che.csv; results/w4/do_ben_d_txt.csv; results/w4/log_do_ben_d_txt.txt | ĐÃ KIỂM |
| 3.6 | 7a–7d; tin chỉ biết phường | 7a–7c nhà đất; 7d giá láng giềng; Tin chỉ biết phường | results_summary.md#AC12; results_summary.md#AC14; results/w4/w4_7a.csv; results/w4/w4_7b.csv; results/w4/w4_7c.csv; results/w4/w4_7d.csv; results/w4/w4_7d_phan_ra.csv; results/w4/w4_7d_sai_so.csv; results/w4/w4_7b_cot_bo.csv; results/w4/w4_7c_trong_so.csv; results/w4/w4_7a_huong_anh_xa.csv; results/w4/w4_7a_lan1_loi.csv; results/w4/log_w4_7a.txt; results/w4/log_w4_7a_lan1_loi.txt; results/w4/log_w4_7a_osm.txt; results/w4/log_w4_7b.txt; results/w4/log_w4_7c.txt; results/w4/log_w4_7d.txt; results/w4/tin_muc_phuong.csv; results/w4/log_tin_muc_phuong.txt; figures/fig_w4_7a_kiem_osm.png | ĐÃ KIỂM |
| 3.7 | 7e → v8: kết quả, phân rã, kiểm trung thực, học thuộc, mức giá theo tên đường, độ bền | 7e; 7e học thuộc; 7e trung thực; Mức giá theo tên đường; Độ bền 7e; Phần dư v7 | results_summary.md#AD3; results_summary.md#AD1; docs/w6/SPEC_7E.md; results/w6/7e.csv; results/w6/7e_alpha.csv; results/w6/7e_phan_ra.csv; results/w6/7e_phan_ra_hieu.csv; results/w6/7e_cum_tu.csv; results/w6/7e_hoc_thuoc.csv; results/w6/7e_hoc_thuoc_phan_ra.csv; results/w6/7e_kiem_quet.csv; results/w6/7e_kiem_bo_gia.csv; results/w6/7e_kiem_gia.csv; results/w6/7e_te_duong.csv; results/w6/7e_te_duong_phan_ra_hieu.csv; results/w6/7e_ben.csv; results/w6/log_7e.txt; results/w6/log_7e_hoc_thuoc.txt; results/w6/log_7e_kiem.txt; results/w6/log_7e_ben.txt | ĐÃ KIỂM |
| 3.8 | Khai phá rộng (50 → 41 → 10 → 3), phép gộp v9 | Khai phá rộng (nền v7); v9 (gộp khai phá) | experiments/khai_pha/BAO_CAO_KHAI_PHA.md; experiments/khai_pha/KHO_Y_TUONG.md; results_summary.md#AD4; results/w6/gop.csv; results/w6/gop_phan_ra.csv; results/w6/gop_phan_ra_hieu.csv; results/w6/gop_kiem.csv; results/w6/log_gop.txt | ĐÃ KIỂM |
| 3.9 | Chung cư: dữ liệu, tọa độ tự động, c0–c6, d1–d3, chẩn đoán; Hình 3, 4 | Chung cư: chuẩn bị; Chung cư c0–c2; Chung cư: tọa độ tự động; Chung cư c3–c6, d1–d3; Chung cư chẩn đoán | results_summary.md#AC8; results_summary.md#AC9; results_summary.md#AC11; docs/w4/SPEC_CHUNG_CU.md; results/w4/log_cc_chuan_bi.txt; results/w4/log_cc_dung_pham_vi.txt; results/w4/log_cc_mau5.txt; results/w4/log_cc_regex.txt; results/w4/log_cc_regex_v2.txt; results/w4/cc_regex_do_chinh_xac.csv; results/w4/cc_regex_v2_do_chinh_xac.csv; results/w4/cc_regex_v2_giu.json; results/w4/log_cc_c0_c2.txt; results/w4/cc_c0_c2.csv; results/w4/log_cc_toa_do.txt; results/w4/cc_toa_do_du_an.csv; results/w4/cc_bac1_ung_vien.csv; results/w4/log_cc_dac_trung_vi_tri.txt; results/w4/log_cc_c3_d3.txt; results/w4/cc_c3_c6.csv; results/w4/cc_d1_d3.csv; results/w4/cc_phan_ra.csv; results/w4/cc_du_an_ghi_nham.csv; results/w4/cc_folds.parquet; results/w4/log_cc_chan_doan.txt; results/w4/cc_chan_doan_bang.csv; results/w4/cc_chan_doan_d2.csv; results/w4/cc_chan_doan_d4_du_an.csv; results/w4/cc_chan_doan_d6.csv; figures/fig_w4_cc_chan_doan_gia_du_an.png | NHÁP |
| 3.10 | TP. HCM: thang h0–h7, phân rã, phường chưa thấy; Hình 5 | TP. HCM | results_summary.md#AC10; docs/w4/SPEC_HCM.md; results/w4/hcm_pheu.csv; results/w4/hcm_thang.csv; results/w4/hcm_phan_ra.csv; results/w4/hcm_h7.csv; results/w4/hcm_h7_phan_ra.csv; results/w4/hcm_regex_cham.csv; results/w4/hcm_regex_cham_b.csv; results/w4/hcm_flags.parquet; results/w4/hcm_groups.parquet; results/w4/hcm_dup_groups.parquet; results/w4/hcm_folds.parquet; results/w4/hcm_protected_ids.csv; results/w4/log_hcm_pham_vi.txt; results/w4/log_hcm_nhom_khoa.txt; results/w4/log_hcm_dac_trung.txt; results/w4/log_hcm_regex_cham.txt; results/w4/log_hcm_regex_cham_b.txt; results/w4/log_hcm_mo_hinh.txt; results/w4/log_hcm_h7.txt; results/w4/log_hcm_h7_che.txt; results/w4/log_hcm_h7_nhung.txt | NHÁP |
| 3.11 | Chỉ số sai số ngoài R²; Hình 6 | Sai số ngoài R² | results_summary.md#AC13; results/w4/sai_so_thang_goc.csv; results/w4/sai_so_theo_nhom_gia.csv; results/w4/log_sai_so_thang_goc.txt | ĐÃ KIỂM |
| 3.12 | Rà soát độc lập | — | results_summary.md#AC15; results/w6/thu/log_cham.txt | ĐÃ KIỂM |
| 3.13 | Tổng hợp phép thử (Bảng 20), bậc cuối v8, c3, h7 (Bảng 21); Hình 7 | — | results/CHI_MUC_PHEP_THU.md; results/w2/registry.csv; results/w3/t3_xgboost.csv; results/w3/t6_osm.csv; results/w6/7e.csv; results/w6/gop.csv | ĐÃ KIỂM (trừ ô tập khóa: CHỜ CHẠY) |
| 4 | Đính chính (tin tương lai) | Đính chính tin tương lai | results_summary.md#AC2; results/w4/w4_dc_tin_tuong_lai.csv; results/w4/log_w4_dc.txt | NHÁP |
| 5 | Vướng mắc | — | (tổng hợp từ mục 3) | NHÁP |
| 6 | Kế hoạch | — | docs/w6/SPEC_DUONG_CONG_THUA.md; docs/w6/SPEC_HA_NOI.md; (ý kiến mentor: người dùng tự viết) | NHÁP |
| 7 | Tài liệu tham khảo | — | (trích dẫn vietnamese-embedding, pyvi chưa có năm, người dùng kiểm) | NHÁP |
| PL A | Quy tắc che nhãn | 2b | docs/w4/SPEC_TUAN4.md; src/w4/w4_2b_che.py; results/w4/log_w4_2b_che.txt | NHÁP |
| Hình | Hình nháp và đọc hình | — | figures/_nhap_w4/ve_hinh_w4.py; figures/_nhap_w4/doc_hinh.md; figures/_nhap_w4/so_da_ve.md | NHÁP |

Ngoài báo cáo (cố ý không đưa vào): Vinhomes đo nhanh (`results/w4/vin_do_nhanh.csv`, `vin_top5.csv`, `log_vin_do_nhanh.txt`), vì báo cáo không ghi tên doanh nghiệp. Công cụ định vị dự án (`src/w4/cc_dinh_vi.html`): đã dựng nhưng không dùng, vì tọa độ dự án chuyển sang tự động (mục 3.9). Tệp trung gian của chung cư (`results/w4/log_cc_chuan_bi.txt` đã có ở trên).

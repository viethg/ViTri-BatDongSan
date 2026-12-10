# Thế hệ 2, B1, bước 0: xem nhanh từ dự đoán đã lưu (không học mô hình). Đặc tả: docs/w2/specs/B1_khoang_du_doan.md mục 4, bước 0.
# Đọc OOF của v6 ở hai kịch bản (fold_ngau_nhien, fold_don_vi_s42) cho 43.187 tin phần CV.
# Mỗi mức 80%, 90%: lấy hai phân vị (hàm g2_b1_lib.phan_vi) của sai số kịch bản ngẫu nhiên, áp lên sai số kịch bản đơn vị chưa thấy;
# và chiều ngược lại. Khoảng tin cậy: bootstrap 1.000 lần theo nhóm đơn vị, phân vị giữ cố định.
# ĐÂY LÀ SỐ SƠ BỘ: mô hình của kịch bản ngẫu nhiên đã học cả những tin đang dùng để kiểm (xem đặc tả).
# Chạy từ thư mục dự án: python src/w2/g2_b1_xem_nhanh.py
# Đầu ra: results/w2/log_g2_b1_xem_nhanh.txt, results/w2/g2_b1_xem_nhanh.csv
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, read_oof
from g2_b1_lib import Log, vn, so, pct, phan_vi, chi_so, ma_tran_bs, bs_tb, ci, MUC

t0 = time.time()
say = Log("results/w2/log_g2_b1_xem_nhanh.txt")
say("B1, bước 0: XEM NHANH từ OOF đã lưu của v6 (số sơ bộ, không phải số chính thức)")

# ---------- dữ liệu: chỉ phần CV ----------
b_all = load_p1(with_osm=False)
cv = b_all[b_all.tap == "cv"].reset_index(drop=True)
assert len(cv) == 43187
del b_all


def oof(col):
    d = read_oof(f"results/w2/oof_p1/v6__{col}.parquet").set_index("scope_row").loc[cv.scope_row]
    assert np.allclose(d.y.values, cv.y.values) and d.pred.notna().all(), col
    return d.pred.values


y = cv.y.values
r_ngau = y - oof("fold_ngau_nhien")
r_dv = y - oof("fold_don_vi_s42")
say(f"n {so(len(y))} tin, {so(cv.unit_cv.nunique())} đơn vị, {so(cv.nhom_don_vi.nunique())} nhóm đơn vị")
say(f"Độ lệch chuẩn sai số: kịch bản ngẫu nhiên {vn(r_ngau.std())}, kịch bản đơn vị chưa thấy {vn(r_dv.std())}")

g, W = ma_tran_bs(cv.nhom_don_vi.values)
say(f"Bootstrap: {W.shape[0]} lần, lấy mẫu lại {so(W.shape[1])} nhóm đơn vị, seed 42; phân vị giữ cố định")

rows = []
for nguon, dich, r_cal, r_kiem in [("ngẫu nhiên", "đơn vị chưa thấy", r_ngau, r_dv), ("đơn vị chưa thấy", "ngẫu nhiên", r_dv, r_ngau)]:
    say(f"\nPhân vị lấy từ sai số kịch bản {nguon}, áp lên sai số kịch bản {dich}:")
    for muc, alpha in MUC.items():
        ql, qh = phan_vi(r_cal, alpha)
        c = chi_so(r_kiem, np.full(len(r_kiem), ql), np.full(len(r_kiem), qh), alpha)
        bs = {k: ci(bs_tb(m.astype(float), g, W)) for k, m in
              [("phu", (r_kiem >= ql) & (r_kiem <= qh)), ("hut_duoi", r_kiem < ql), ("hut_tren", r_kiem > qh)]}
        say(f"  mức {muc}%: q_dưới {vn(ql)}, q_trên {vn(qh)} | độ phủ {pct(c['phu'])} [{pct(bs['phu'][0])}; {pct(bs['phu'][1])}] | "
            f"hụt dưới {pct(c['hut_duoi'])} [{pct(bs['hut_duoi'][0])}; {pct(bs['hut_duoi'][1])}] | "
            f"hụt trên {pct(c['hut_tren'])} [{pct(bs['hut_tren'][0])}; {pct(bs['hut_tren'][1])}] | kỳ vọng mỗi phía {vn(100 * alpha / 2, 1)}%")
        rows.append(dict(phan_vi_tu=nguon, ap_len=dich, muc=muc, q_duoi=ql, q_tren=qh, n=len(r_kiem),
                         phu=c["phu"], phu_lo=bs["phu"][0], phu_hi=bs["phu"][1],
                         hut_duoi=c["hut_duoi"], hut_duoi_lo=bs["hut_duoi"][0], hut_duoi_hi=bs["hut_duoi"][1],
                         hut_tren=c["hut_tren"], hut_tren_lo=bs["hut_tren"][0], hut_tren_hi=bs["hut_tren"][1]))
pd.DataFrame(rows).to_csv("results/w2/g2_b1_xem_nhanh.csv", index=False, encoding="utf-8-sig")
say(f"\nXong trong {vn(time.time() - t0, 1)} giây. Không học mô hình nào; không đọc tập kiểm tra cuối.")

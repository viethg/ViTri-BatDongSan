# geo_k kiểm thêm (sau runner, chỉ đọc đầu ra; không đổi phép chính hay luật đọc):
#  (1) biến động do rút mẫu hiệu chỉnh: KTC bootstrap của giao việc cố định 20 lần rút (chỉ gồm biến động do tin chấm).
#      Ở đây tính thêm, cho mỗi hiệu: độ lệch chuẩn giữa 20 lần rút, số lần rút có hiệu < 0, khoảng xấp xỉ chuẩn TB ± 1,96·SD/√20.
#  (2) mô tả (dùng toàn bộ tin đích, chỉ để giải thích, không dùng chọn tham số): phần dư r = y − pred của T1 theo quận —
#      độ lệch chuẩn giữa quận (trọng số số tin) của trung vị và của trung bình r, sau khi trừ trung vị chung.
# Ra: results/geo/k_bien_dong_rut.csv, results/geo/k_quan_mo_ta.csv
# Chạy: python src/geo/k3_kiem_them.py
import sys, os
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import k_lib as K

OD = K.OUT + "k_o/"
rows = []
for tp in K.HUONG:
    for bac, rut, N in [(b, "nn", 200) for b in K.BAC] + [("T1", "nn", N) for N in K.N_LIST if N != 200] + [("T1", "pt", 200)]:
        z = np.load(OD + f"{tp}_{bac}_{rut}_n{N}.npz")
        cap = [("H1 − H0", z["met_H1"], z["met_H0"]), ("H2 − H0", z["met_H2"], z["met_H0"])]
        if rut == "pt":
            cap.append(("H1 phân tầng − H1 ngẫu nhiên (phần giao)", z["ss_pt"], z["ss_nn"]))
        for ten, a, b in cap:
            d = a[:, 1] - b[:, 1]; L = len(d); se = d.std(ddof=1) / np.sqrt(L)
            rows.append(dict(dich=tp, bac=bac, rut=rut, n_hc=N, so_sanh=ten, so_lan_rut=L, dMdAPE_tb=d.mean(), sd_giua_lan_rut=d.std(ddof=1),
                             so_lan_rut_hieu_am=int((d < 0).sum()), xap_xi_lo=d.mean() - 1.96 * se, xap_xi_hi=d.mean() + 1.96 * se))
K.ghi_csv(pd.DataFrame(rows), K.OUT + "k_bien_dong_rut.csv")

mt = []
for tp in K.HUONG:
    o = pd.read_parquet(K.OUT + f"i_oof/{tp}_T1.parquet", columns=["y", "pred"])
    q = pd.read_parquet(K.OUT + f"i_dl_{tp}.parquet", columns=["quan"]).quan.astype(str).values
    r = o.y.values - o.pred.values; r = r - np.median(r)
    g = pd.DataFrame({"r": r, "q": q}).groupby("q").r.agg(["count", "median", "mean"])
    w = g["count"] / g["count"].sum()
    sd = lambda v: float(np.sqrt((w * (v - (w * v).sum()) ** 2).sum()))
    mad_trong = float(np.median(np.abs(r - pd.Series(q).map(g["median"]).values)))
    mt.append(dict(dich=tp, so_quan=len(g), so_tin=len(r), sd_giua_quan_trung_vi=sd(g["median"]), sd_giua_quan_trung_binh=sd(g["mean"]),
                   trung_vi_abs_phan_du_trong_quan=mad_trong, sd_phan_du_chung=float(r.std())))
K.ghi_csv(pd.DataFrame(mt), K.OUT + "k_quan_mo_ta.csv")
print(pd.DataFrame(mt).round(3).to_string())
B = pd.DataFrame(rows)
print(B[(B.bac == "T1") & (B.n_hc == 200)].round(3).to_string())
print(B[~((B.bac == "T1") & (B.n_hc == 200))].round(3).to_string())

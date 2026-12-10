# geo_q Q3b: tính chỉ số từ dự đoán Q3 ĐÃ GHI (data/interim/geo_q/q3_du_doan.parquet). KHÔNG học lại, KHÔNG dự đoán lại.
# Lý do: q3_cham.py lỗi ở dòng giá trung vị (np.ndarray không có .median) SAU khi đã dự đoán và ghi file (23:35, 07/12 0h).
import sys, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd
from q_lib import Log, GOC_DL
import q_mo_hinh as M
log = Log("results/geo/q3_log.txt")
t0 = time.time()
log(f"===== q3b chỉ số từ dự đoán đã ghi {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
D = pd.read_parquet(GOC_DL + "q3_du_doan.parquet")
pred = {c: D[c].values for c in D.columns if c.startswith("(")}
yt = D.y.values; bt_ = D[["listing_id", "unit", "vung"]]
b = M.nap()
dev = np.arange(len(b))
DAU = "results/geo/q3_da_cham.txt"
gia_tv = float(np.median(b.Price.values[dev]))          # triệu đồng
log(f"Giá trung vị phần phát triển: {gia_tv:,.0f} triệu đồng")
rows, rows_h = [], []
pv = [("Gộp", np.ones(len(yt), bool))] + [(v, (bt_.vung == v).values) for v in bt_.vung.value_counts().index]
for ten, m in pv:
    yy = yt[m]; bs = M.Boot(bt_.unit.values[m], yy)
    for k, p in pred.items():
        cs = M.chi_so(yy, p[m])
        rows.append(dict(pham_vi=ten, n=int(m.sum()), n_don_vi=int(bt_.unit[m].nunique()), mo_hinh=k, **cs,
                         tien_trieu_moi_can=cs["MdAPE"] / 100 * gia_tv))
    for fam in ["B", "B+D"]:
        for a, c in [("E+", "U"), ("E++", "E+"), ("E++", "U")]:
            h = M.hieu(yy, pred[f"({fam},{a})"][m], pred[f"({fam},{c})"][m], bs, f"({fam},{a}) − ({fam},{c})"); h.pop("_dd")
            rows_h.append(dict(pham_vi=ten, n=int(m.sum()), n_don_vi=int(bt_.unit[m].nunique()), **h,
                               tien_trieu_moi_can=h["dMdAPE"] / 100 * gia_tv))
R = pd.DataFrame(rows); H = pd.DataFrame(rows_h)
R.to_csv("results/geo/q3_mo_hinh.csv", index=False, encoding="utf-8-sig")
H.to_csv("results/geo/q_kiem_tra_moi.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
log("Tập kiểm tra cuối mới, gộp:\n" + R[R.pham_vi == "Gộp"].round(4).to_string(index=False))
c = ["pham_vi", "n", "phep", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "dR2_lo", "dR2_hi", "dPPE10", "tien_trieu_moi_can"]
log("Hiệu (gộp):\n" + H[H.pham_vi == "Gộp"][c].round(4).to_string(index=False))
log("E+ − U theo vùng (họ B):\n" + H[H.phep == "(B,E+) − (B,U)"][c].round(3).to_string(index=False))
log(f"q3 xong {time.time() - t0:.0f} s; giờ chấm ghi ở {DAU}")

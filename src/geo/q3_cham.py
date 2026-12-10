# geo_q Q3: chấm MỘT LẦN trên tập kiểm tra cuối mới (data/lockbox/geo_q_test_ids.csv, commit 4eb1ff8).
# Học trên toàn phần phát triển; chấm (B|B+D) × (U, E+, E++). E++ lấy từ results/geo/q_epp.json (chọn tự động ở q2_tang.py).
# Chạy lại bị chặn bởi results/geo/q3_da_cham.txt (ghi trước khi dự đoán). Ra results/geo/q_kiem_tra_moi.csv, q3_*.csv.
import sys, os, json, time, hashlib
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd, psutil
from sklearn.model_selection import GroupKFold
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from q_lib import GOC_DL, Log, SEED, ghi_pq
from q_f import NguCanh, f_dac_trung
import q_mo_hinh as M

log = Log("results/geo/q3_log.txt")
DAU = "results/geo/q3_da_cham.txt"
if os.path.exists(DAU):
    log(f"Q3 ĐÃ CHẤM ({open(DAU, encoding='utf-8').read().strip()}) → không chạy lại."); sys.exit(0)
t0 = time.time()
log(f"\n===== q3 chấm tập kiểm tra cuối mới {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
md5 = hashlib.md5(open("data/lockbox/geo_q_test_ids.csv", "rb").read()).hexdigest()
assert md5 == "9650a1f636c5dade16986a5fb518c153", "khóa đã đổi"
EPP = json.load(open("results/geo/q_epp.json", encoding="utf-8"))
log(f"E++ = E+ + nhóm {EPP['nhom_dat']} ({len(EPP['cot'])} cột/ý); chọn lúc {EPP['luc']}")

b = M.nap(("phat_trien", "kiem_tra"))
ids = set(pd.read_csv("data/lockbox/geo_q_test_ids.csv").listing_id)
assert set(b.listing_id[b.tap == "kiem_tra"]) == ids
X, y = M.khung(b)
dev = np.where(b.tap.values == "phat_trien")[0]; te = np.where(b.tap.values == "kiem_tra")[0]
log(f"Phát triển {len(dev):,} tin; kiểm tra cuối {len(te):,} tin, {b.unit[te].nunique():,} đơn vị")
O = {k: M.nap_dt(b, f"q1_osm_{k}.parquet") for k in ["U", "E"]}
V = M.nap_dt(b, "q1_vimo_E.parquet")
OSMC = [c for c in O["E"].columns if c != "listing_id"]
LEV = {"U": ["vung"] + M.gan(X, O["U"], "U", OSMC)}
LEV["E+"] = ["vung"] + M.gan(X, O["E"], "E", OSMC) + M.gan(X, V, "E", M.VIMO)
st_c = [c for c in EPP["cot"] if not c.startswith("F")]
fc = sorted({c.split("__")[0] for c in EPP["cot"] if c.startswith("F")})
for nh in sorted({c[0] for c in st_c}):
    F = M.nap_dt(b, f"q2_{nh}.parquet")
    for c in [c for c in st_c if c[0] == nh]:
        X[c] = pd.Categorical(F[c].astype(str)) if not pd.api.types.is_numeric_dtype(F[c]) else F[c].values
LEV["E++"] = LEV["E+"] + st_c
log(f"E++: cột tĩnh {len(st_c)}, ý F {fc}")

ph, unit = b.phuong_k.values, b.unit.values
etr, ete = M.te_phuong(ph, unit, y, dev, te, SEED)
CTX = NguCanh(b[["X", "Y"]].values, pd.factorize(b.unit)[0], (b["Property Type"] == "Đất").values)
Fdev = Fte = None
if fc:
    resB = None
    if "F5" in fc:
        resB = np.full(len(dev), np.nan); base = M.BASE["B"] + LEV["E+"]
        for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(dev, groups=unit[dev]):
            Xa = X.iloc[dev[a]][base].assign(te_phuong=etr[a]); Xc = X.iloc[dev[c]][base].assign(te_phuong=etr[c])
            resB[c] = y[dev[c]] - M.fit_pred(Xa, y[dev[a]], Xc)
    Fdev = f_dac_trung(CTX, dev, dev, y[dev], set(fc), resB)
    Fte = f_dac_trung(CTX, te, dev, y[dev], set(fc), resB)

open(DAU, "w", encoding="utf-8").write(f"chấm lúc {time.strftime('%Y-%m-%d %H:%M:%S')}, khóa md5 {md5}, E++ nhóm {EPP['nhom_dat']}\n")
pred = {}
for fam in ["B", "B+D"]:
    for lev in ["U", "E+", "E++"]:
        cols = M.BASE[fam] + LEV[lev]
        Xtr = X.iloc[dev][cols].assign(te_phuong=etr).reset_index(drop=True)
        Xte = X.iloc[te][cols].assign(te_phuong=ete).reset_index(drop=True)
        if lev == "E++" and fc:
            Xtr = pd.concat([Xtr, Fdev.reset_index(drop=True)], axis=1); Xte = pd.concat([Xte, Fte.reset_index(drop=True)], axis=1)
        pred[f"({fam},{lev})"] = M.fit_pred(Xtr, y[dev], Xte)
        log(f"  ({fam},{lev}) xong")
yt = y[te]; bt_ = b.iloc[te].reset_index(drop=True)
ghi_pq(pd.DataFrame({"listing_id": bt_.listing_id, "unit": bt_.unit, "vung": bt_.vung, "y": yt, **pred}), GOC_DL + "q3_du_doan.parquet")

gia_tv = float(b.Price.values[dev].median())          # triệu đồng
log(f"Giá trung vị phần phát triển: {gia_tv:,.0f} triệu đồng")
rows, rows_h = [], []
pv = [("Gộp", np.ones(len(te), bool))] + [(v, (bt_.vung == v).values) for v in bt_.vung.value_counts().index]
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

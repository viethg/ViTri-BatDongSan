# H1 (geo_h): lặp A0 (thang L0 … L5 = v8) ở lần chia khác: S1, S3 10%, S3 2% với fold_don_vi_s43 / s44; S2 với lần chia phường seed 43 / 44
# (h_lib.them_fold_phuong). Bootstrap và hoán vị độ thưa vẫn seed 42. Ghi OOF từng (kịch bản, lần chia, bậc) ngay (results/geo/h_oof/h1_*).
# Chạy: python src/geo/h1_thuoc_do.py <seed> <bậc,...>  (vd. 43 L1,L3) → OOF; python src/geo/h1_thuoc_do.py <seed> danh_gia → bảng
#   results/geo/h1_thuoc_do_s<seed>.csv, h1_hieu_s<seed>.csv, h1_log.txt
import sys
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from h_lib import *

SEED_CHIA = int(sys.argv[1]); assert SEED_CHIA in (43, 44)
VIEC = sys.argv[2] if len(sys.argv) > 2 else "L0,L1,L2,L3,L4,L5"
log = Log(KQ / "h1_log.txt")
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | H1 lần chia {SEED_CHIA} | {VIEC} | thử={THU} | git {git_commit()} =====")
D = Du(); DC = D.them_dc(); them_fold_phuong(D, log=log)
KBS = [f"S1_s{SEED_CHIA}", f"S2_s{SEED_CHIA}", f"S3_10_s{SEED_CHIA}", f"S3_02_s{SEED_CHIA}"]
BAC = {"L0": (L0, False), "L1": (L0, True), "L2": (L0 + XY, True), "L3": (L0 + XY + OSM_P1, True), "L4": (L0 + XY + OSM_P1 + SAT_P1, True)}
TEN_BAC = {"L0": "đặc điểm BĐS", "L1": "+ mức giá khu vực", "L2": "+ tọa độ", "L3": "+ OSM", "L4": "+ ảnh (nhánh phụ)", "L5": "+ văn bản (= v8)"}
CAP = [("L1", "L0"), ("L2", "L1"), ("L3", "L2"), ("L4", "L3"), ("L5", "L3"), ("L3", "L1")]


def L5(kb):
    if kb.startswith("S1_") and not THU:
        S = diem_ridge_7e(D, kb, SEED_CHIA)          # điểm Ridge v8 đã lưu cho lần chia này (như A0 ở S1)
    else:
        S = diem_ridge(D, kb, {"day_du": None}, "h1", log=log)["day_du"]
    return chay(D, kb, "h1_L5", V6, True, them=[h_txt_pca, h_ridge(S), h_cot(DC)], log=log, ghi_chu=f"H1 L5 = v8, {KB[kb]['ten']}")


if VIEC != "danh_gia":
    so_loi = 0
    for bac in VIEC.split(","):
        for kb in KBS:
            try:
                if bac == "L5":
                    L5(kb)
                else:
                    cols, loc = BAC[bac]
                    chay(D, kb, f"h1_{bac}", cols, loc, log=log, ghi_chu=f"H1 {bac} {TEN_BAC[bac]}, {KB[kb]['ten']}")
            except Exception as e:
                import traceback
                log(f"  LỖI {bac} {kb}: {type(e).__name__}: {e}\n{traceback.format_exc()[-800:]}"); so_loi += 1
    log(f"Xong phần mô hình ({so_loi} lỗi).")
    sys.exit(3 if so_loi else 0)

# ---------- đánh giá (đọc OOF đã có; bậc thiếu thì bỏ, ghi lại) ----------
M_all, H_all = [], []
for kb in KBS:
    P = {}
    for bac in ["L0", "L1", "L2", "L3", "L4", "L5"]:
        p = OOF / f"h1_{bac}__{kb}.parquet"
        if p.exists():
            d = pd.read_parquet(p); assert (d.scope_row.values == D.bcv.scope_row.values).all(); P[bac] = d.pred.values
        else:
            log(f"  {kb}: thiếu {bac}")
    if not P:
        continue
    cap = [(a, c) for a, c in CAP if a in P and c in P]
    mm = np.all([np.isfinite(v) for v in P.values()], axis=0)
    M, H = danh_gia(D.yc[mm], D.cum(kb)[mm], {k: v[mm] for k, v in P.items()}, cap)
    kb0 = kb.rsplit("_s", 1)[0]
    for T in (M, H):
        T.insert(0, "kich_ban", kb0); T.insert(1, "lan_chia", SEED_CHIA); T.insert(2, "kb_day_du", kb)
    M["bac_ten"] = M.mo_hinh.map(TEN_BAC)
    M_all.append(M); H_all.append(H)
    for x in M.itertuples():
        log(f"  {kb} {x.mo_hinh} {TEN_BAC[x.mo_hinh]:20s} R² {x.R2:.4f} [{x.R2_lo:.4f}; {x.R2_hi:.4f}] | MdAPE {x.MdAPE:.2f}% [{x.MdAPE_lo:.2f}; {x.MdAPE_hi:.2f}] | PPE10 {x.PPE10:.1f}%")
    for x in H.itertuples():
        log(f"  {kb} {x.so_sanh}: ΔR² {x.dR2:+.4f} [{x.dR2_lo:+.4f}; {x.dR2_hi:+.4f}] | ΔMdAPE {x.dMdAPE:+.2f} [{x.dMdAPE_lo:+.2f}; {x.dMdAPE_hi:+.2f}] điểm %")
if M_all:
    ghi_csv(pd.concat(M_all), KQ / f"h1_thuoc_do_s{SEED_CHIA}.csv"); ghi_csv(pd.concat(H_all), KQ / f"h1_hieu_s{SEED_CHIA}.csv")

# ---------- thứ tự ΔR²(L3 − L1) giữa các kịch bản kề nhau: KTC bootstrap theo PHƯỜNG (nhóm thô nhất, chung cho cả bốn kịch bản) ----------
thu_tu = [f"S1_s{SEED_CHIA}", f"S3_10_s{SEED_CHIA}", f"S3_02_s{SEED_CHIA}", f"S2_s{SEED_CHIA}"]
P = {}
for kb in thu_tu:
    for bac in ["L1", "L3"]:
        p = OOF / f"h1_{bac}__{kb}.parquet"
        if p.exists():
            P[(kb, bac)] = pd.read_parquet(p).pred.values
ok = [kb for kb in thu_tu if (kb, "L1") in P and (kb, "L3") in P]
mm = np.all([np.isfinite(v) for v in P.values()], axis=0) if P else np.zeros(0, bool)
if len(ok) >= 2 and mm.sum() > 100:
    R = bootstrap_r2_mang(D.yc[mm], D.bcv.phuong.values[mm], {f"{k}|{b}": v[mm] for (k, b), v in P.items()})
    rows = []
    for a, c in zip(ok[:-1], ok[1:]):
        da = R[f"{a}|L3"] - R[f"{a}|L1"]; dc = R[f"{c}|L3"] - R[f"{c}|L1"]; dd = dc - da
        diem = lambda k: metrics(D.yc[mm], P[(k, "L3")][mm])["R2"] - metrics(D.yc[mm], P[(k, "L1")][mm])["R2"]
        rows.append(dict(lan_chia=SEED_CHIA, thap=a.rsplit("_s", 1)[0], cao=c.rsplit("_s", 1)[0], dR2_thap=diem(a), dR2_cao=diem(c),
                         hieu=diem(c) - diem(a), hieu_lo=np.percentile(dd, 2.5), hieu_hi=np.percentile(dd, 97.5)))
        log(f"  thứ tự: ΔR²(L3−L1) {rows[-1]['cao']} − {rows[-1]['thap']} = {rows[-1]['hieu']:+.4f} [{rows[-1]['hieu_lo']:+.4f}; {rows[-1]['hieu_hi']:+.4f}] (bootstrap theo phường)")
    ghi_csv(pd.DataFrame(rows), KQ / f"h1_thu_tu_s{SEED_CHIA}.csv")
log("Xong đánh giá H1.")

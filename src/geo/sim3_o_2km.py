# geo_sim Việc 3: nhóm D (hạt đô thị, 18 cột) của geo_t chấm lại bằng xác thực chéo chia theo ô không gian 2 km (phần phát triển 38.480 tin;
# tập kiểm tra geo_q loại qua r_lib; KHÔNG mở tập kiểm tra). Khai báo: decision_log điểm 496 (điều phối ghi), luật không đổi.
# Ô = ô vuông 2 km trên UTM 48N theo tâm đơn vị (trung bình tọa độ tin của đơn vị) → mỗi đơn vị nằm trọn một ô.
# GroupKFold 5 theo ô, seed 42; mức giá phường tính lại trong fold mới, lồng theo ô. Nền E++ (t_lib.khung_epp), E++ + D.
# KTC bootstrap 1.000 lần theo đơn vị (chính) và theo ô (độ nhạy). Đối chiếu: OOF chia theo đơn vị đã lưu của geo_t (t2_oof, không học lại).
# Mỗi (mô hình, fold) lưu một file → chạy lại thì bỏ qua. Ra: results/geo/sim3_bang.csv, sim3_log.txt
import sys, os, time
sys.path.insert(0, "src/geo")
import r_lib
import numpy as np, pandas as pd, psutil
from sklearn.model_selection import GroupKFold
import t_lib as T
import q_mo_hinh as M

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
log = r_lib.Log("results/geo/sim3_log.txt")
OO = "results/geo/sim3_oof/"; os.makedirs(OO, exist_ok=True)
t0 = time.time()
log(f"\n===== sim3 nhóm D, CV theo ô 2 km {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
SEED, CANH = 42, 2000.0

b = r_lib.nap_dev()
X, y, COLS = T.khung_epp(b)
Y, _ = T.nap_t(b, X)
CD = Y["D"]; assert len(CD) == 18
tam = b.groupby("unit")[["X", "Y"]].transform("mean").values
o = pd.Series([f"{int(a)}_{int(c)}" for a, c in np.floor(tam / CANH)]).values
assert pd.DataFrame({"u": b.unit, "o": o}).groupby("u").o.nunique().max() == 1
n_o = pd.Series(o).value_counts()
log(f"{len(b):,} tin, {b.unit.nunique():,} đơn vị, {len(n_o):,} ô 2 km (tin/ô: trung vị {n_o.median():.0f}, lớn nhất {n_o.max():,}); E++ {len(COLS)} cột, D {len(CD)} cột")

ph = b.phuong_k.values


def te_o(tr, te):
    """Mức giá phường trong fold, lồng theo ô (như M.te_phuong nhưng nhóm = ô)."""
    out_tr = np.empty(len(tr))
    for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=o[tr]):
        out_tr[c] = M._enc_apply(M._enc_fit(ph[tr[a]], y[tr[a]]), ph[tr[c]])
    return out_tr, M._enc_apply(M._enc_fit(ph[tr], y[tr]), ph[te])


FOLDS = list(GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(b)), groups=o))
log("Cỡ fold (tin): " + ", ".join(f"{len(te):,}" for _, te in FOLDS))
P = {"nen": np.full(len(y), np.nan), "D": np.full(len(y), np.nan)}
for k, (tr, te) in enumerate(FOLDS):
    etr = ete = None
    for ten, cols in [("nen", COLS), ("D", COLS + CD)]:
        f = f"{OO}{ten}_s{SEED}_f{k}.npy"
        if os.path.exists(f):
            P[ten][te] = np.load(f); continue
        if etr is None:
            etr, ete = te_o(tr, te)
        p = M.fit_pred(X.iloc[tr][cols].assign(te_phuong=etr), y[tr], X.iloc[te][cols].assign(te_phuong=ete))
        np.save(f + ".tmp.npy", p); os.replace(f + ".tmp.npy", f)
        P[ten][te] = p
    log(f"  fold {k} xong ({time.time() - t0:.0f} s)")
assert not np.isnan(P["nen"]).any() and not np.isnan(P["D"]).any()

# đối chiếu: OOF chia theo đơn vị của geo_t (seed 42), không học lại
FU, _ = M.chia(b, y, 42)
Q = {"nen": np.full(len(y), np.nan), "D": np.full(len(y), np.nan)}
for k, (_, te) in enumerate(FU):
    for ten in Q:
        Q[ten][te] = np.load(f"{T.GOC_T}t2_oof/{ten}_s42_f{k}.npy")
assert not np.isnan(Q["nen"]).any()

rows = []
pv = [("Gộp", np.ones(len(b), bool)), ("TP. HCM cũ", b.hcm_cu.values), ("Ngoài TP. HCM cũ", ~b.hcm_cu.values)]
for ten_pv, m in pv:
    yy = y[m]
    for chia, PP in [("ô 2 km", P), ("đơn vị (geo_t)", Q)]:
        for bt_ten, grp in [("đơn vị", b.unit.values[m]), ("ô 2 km", o[m])]:
            bt = M.Boot(grp, yy)
            h = M.hieu(yy, PP["D"][m], PP["nen"][m], bt, "E++ + D − E++"); h.pop("_dd")
            rows.append(dict(pham_vi=ten_pv, n=int(m.sum()), cach_chia=chia, bootstrap_theo=bt_ten,
                             MdAPE_nen=M.chi_so(yy, PP["nen"][m])["MdAPE"], MdAPE_D=M.chi_so(yy, PP["D"][m])["MdAPE"],
                             R2_nen=M.chi_so(yy, PP["nen"][m])["R2"], **h))
R = pd.DataFrame(rows)
R.to_csv("results/geo/sim3_bang.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
log(R[["pham_vi", "n", "cach_chia", "bootstrap_theo", "MdAPE_nen", "MdAPE_D", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "dR2_lo", "dR2_hi", "dPPE10"]]
    .round(3).to_string(index=False))
log(f"sim3 xong ({time.time() - t0:.0f} s)")

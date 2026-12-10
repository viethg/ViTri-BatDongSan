# geo_m: hàm chung — thành phố mới, n giao dịch tại chỗ: A mượn + H1, B tự học, C mượn rồi học thêm.
# Giao việc: docs/giao_viec/20261206_geo_m.md; ước đoán + luật đọc: decision_log.md điểm 462. Chỉ phần CV (results/geo/i_dl_{tp}.parquet).
# Dùng lại (chỉ đọc): k_lib.nap / rut_nn / hieu_chinh (H1) / cham / p_boot / holm; i_lib.cot, cols_bac("T1");
#   mức giá khu vực: src/lib/eval_lib.location_features_p1 (LocationEncoder quận → phường → đơn vị, co về cấp trên), lồng.
# Quy ước ghi trong NHAT_KY_geo_m.md: nhóm fold trong = "khóa đăng lại" (nhom + ln_area + floor_count + bedroom_count, NaN là một giá trị).
import sys, warnings
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
warnings.filterwarnings("ignore", message=".*eval_set.*")   # cảnh báo eval_set của lightgbm (không ảnh hưởng kết quả)
import numpy as np, pandas as pd, lightgbm as lgb
import k_lib as K
from i_lib import cot, cols_bac
from eval_lib import location_features_p1
from p1_model_lib import PARAMS_V4

OUT = "results/geo/"
N_LIST = [200, 500, 1000, 2000, 5000, 20000]
LAP = {200: 10, 500: 10, 1000: 10, 2000: 10, 5000: 5, 20000: 3}
CACH = ["A", "B", "C"]
TEN_CACH = {"A": "Mượn mô hình + hiệu chỉnh theo quận", "B": "Tự học tại chỗ", "C": "Mượn rồi học thêm"}
MAT = ["chinh", "du", "dv_moi"]           # tập chấm: bỏ tin có thể đăng lại (chính) | chấm đủ | chỉ đơn vị chưa có trong mẫu
PARAMS = {**PARAMS_V4, "n_jobs": 3, "random_state": 42}
MAX_VONG, DUNG_SOM, K_CV = 2000, 50, 5
TE_COLS = ["te_quan", "te_phuong", "te_unit", "n_unit_train"]
KHOI = 50_000                              # dự đoán theo khối


def nap(tp):
    """D của k_lib (y, pred T1, nhóm, quận, tọa độ km; thứ tự i_oof) + khung đặc trưng X (T1 + x, y + cột cho mã hóa)."""
    D = K.nap(tp)
    L0, OSM = cot(None); t1 = cols_bac("T1", L0, OSM)
    d = pd.read_parquet(OUT + f"i_dl_{tp}.parquet", columns=["id", "y", "nhom", "phuong", "quan"] + t1)
    assert (d.id.astype(str).values == D["ids"]).all() and np.allclose(d.y.values, D["y"]), f"{tp}: i_dl lệch thứ tự"
    assert (d.nhom.values == D["nhom"]).all()
    for c in ["loai", "huong"]:
        d[c] = pd.Categorical(d[c].astype(str))                       # danh mục cố định cả thành phố → mã khớp giữa học và chấm
    d["x_dv"], d["y_dv"] = D["xy"][:, 0], D["xy"][:, 1]
    d["unit_cv"] = d.nhom.astype(str); d["quan"] = d.quan.astype(str); d["phuong"] = d.phuong.astype(str)
    k = (d.nhom.astype(str) + "|" + d.ln_area.round(9).astype(str) + "|" + d.floor_count.fillna(-1).astype(str)
         + "|" + d.bedroom_count.fillna(-1).astype(str))
    d["nhom_tai_san"] = pd.factorize(k)[0]                             # khóa "có thể là đăng lại" (không dùng giá)
    D["X"] = d; D["F"] = t1 + ["x_dv", "y_dv"]; D["khoa"] = d.nhom_tai_san.values
    D["nhom_code"] = pd.factorize(d.nhom.values)[0]
    return D


def mat_cham(D, r):
    """Ba mặt nạ chấm cho lần rút r; số tin bị bỏ vì có thể là đăng lại."""
    n = D["n"]; du = np.ones(n, bool); du[r] = False
    k_mau = np.zeros(D["khoa"].max() + 1, bool); k_mau[D["khoa"][r]] = True
    chinh = du & ~k_mau[D["khoa"]]
    g_mau = np.zeros(D["nhom_code"].max() + 1, bool); g_mau[D["nhom_code"][r]] = True
    dv_moi = du & ~g_mau[D["nhom_code"]]
    return dict(chinh=chinh, du=du, dv_moi=dv_moi), int((du & ~chinh).sum())


def _te(D, itr, ite):
    """Mức giá khu vực lồng: hàng học = ngoài fold trong (GroupKFold 5 theo khóa đăng lại, seed 42); hàng chấm = encoder trên cả itr."""
    X = D["X"]; tr = X.iloc[itr]
    a, b = location_features_p1(tr, X.iloc[ite], D["y"][itr], "ngau_nhien")   # "ngau_nhien" → nhóm fold trong = cột nhom_tai_san
    return a[TE_COLS].values, b[TE_COLS].values


def _ma_tran(D, idx, te):
    M = D["X"].iloc[idx][D["F"]].copy()
    for j, c in enumerate(TE_COLS):
        M[c] = te[:, j]
    return M


def _folds(D, r):
    from sklearn.model_selection import GroupKFold
    return list(GroupKFold(K_CV, shuffle=True, random_state=42).split(np.arange(len(r)), groups=D["khoa"][r]))


def chon_vong(D, r, init=None):
    """CV 5 fold trong chính n tin (nhóm = khóa đăng lại), mức giá khu vực tính lại lồng trong từng fold; dừng sớm 50 vòng (l2).
    Số vòng = trung bình làm tròn best_iteration các fold (≥ 1)."""
    y = D["y"]; best = []
    for a, b in _folds(D, r):
        ia, ib = r[a], r[b]
        ta, tb = _te(D, ia, ib)
        m = lgb.LGBMRegressor(**{**PARAMS, "n_estimators": MAX_VONG})
        kw = {} if init is None else dict(init_score=init[a], eval_init_score=[init[b]])
        m.fit(_ma_tran(D, ia, ta), y[ia], eval_set=[(_ma_tran(D, ib, tb), y[ib])],
              callbacks=[lgb.early_stopping(DUNG_SOM, verbose=False)], **kw)
        best.append(max(1, int(m.best_iteration_ or MAX_VONG)))
    return max(1, int(round(np.mean(best)))), best


def hoc_du_doan(D, r, init_r=None, init_all=None):
    """Học trên cả n tin với số vòng đã chọn; dự đoán mọi tin của thành phố theo khối (đầu ra = init + cây nếu có init)."""
    vong, best = chon_vong(D, r, init_r)
    allidx = np.arange(D["n"])
    ttr, tall = _te(D, r, allidx)
    m = lgb.LGBMRegressor(**{**PARAMS, "n_estimators": vong})
    m.fit(_ma_tran(D, r, ttr), D["y"][r], **({} if init_r is None else dict(init_score=init_r)))
    p = np.empty(D["n"])
    for i in range(0, D["n"], KHOI):
        sl = slice(i, i + KHOI)
        p[sl] = m.predict(_ma_tran(D, allidx[sl], tall[sl]))
    if init_all is not None:
        p = p + init_all
    assert np.isfinite(p).all()
    return p, vong, best


def mot_lan(D, r):
    """Một lần rút → {cách: dự đoán mọi tin}, tham số."""
    pT1 = D["P"]["T1"]; y = D["y"]
    hc, ts = K.hieu_chinh(D, pT1, r, ("H1",))
    PR = {"A": hc["H1"]}
    PR["B"], vB, bB = hoc_du_doan(D, r)
    a = float(np.median(y[r] - pT1[r])); init = pT1 + a
    PR["C"], vC, bC = hoc_du_doan(D, r, init[r], init)
    ts.update(vong_B=vB, vong_C=vC, vong_B_fold=bB, vong_C_fold=bC, a_C=a)
    return PR, ts

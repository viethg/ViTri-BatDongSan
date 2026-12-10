# PoC (decision_log điểm 423): kiểm phép tách "so với khu vực" trên 200 tin tập khóa mỗi thành phố (seed 42).
# kq dựng từ dự đoán và SHAP theo nhóm của chính mô hình demo trên ma trận đã lưu lúc chấm (như lib_poc.shap_nhom); khóa khu vực từ df_scope.
# Kiểm: (1) Σ đóng góp hiện trên màn (5 nhóm + "Các yếu tố khác") = giá đoán − mức điển hình (≤ 1e-9); (2) mức điển hình, khoảng giá đọc đúng dòng của cấp đã chọn.
# Chạy: C:\Users\ADMIN\miniconda3\python.exe poc/kiem_muc_nen.py → results/w4/poc/kiem_muc_nen.csv, log_kiem_muc_nen.txt
import sys, time
sys.path.insert(0, "poc")
import numpy as np, pandas as pd, pyarrow.parquet as pq, lightgbm as lgb
import lib_poc as L, giao_tiep as G
from eval_lib import ROOT, NFC
LOG = open(ROOT / "results/w4/poc/log_kiem_muc_nen.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, file=LOG, flush=True); print(s, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | kiểm so với khu vực (điểm 423) =====")
TK = ROOT / "cache/w4/tap_khoa"; R = []
for tp in ("dn", "hcm", "hn"):
    D = L.TP_DIR[tp]
    if tp == "dn":
        T = pd.read_parquet(D / "tap_khoa_tra.parquet")
        j = np.sort(np.random.default_rng(42).choice(len(T), 200, replace=False)); T = T.iloc[j]
        y = T.du_doan_v8.values; sh = T[[f"shap|{g}" for g in L.NHOM]].rename(columns=lambda c: c[5:])
        nhap = [dict(quan=r.quan, phuong=r.phuong, phuong_khoa=r.phuong, loai=r.loai) for r in T.itertuples()]
    else:
        C = {"hcm": ("hcm_h8s", "results/w4/hcm_folds.parquet"), "hn": ("hn_7e", "results/w4/hn/hn_folds.parquet")}[tp]
        d = pq.read_table(ROOT / f"data/processed/df_scope_{tp}.parquet", columns=["id", "quan", "phuong_ten", "phuong", "property_type_name"]).to_pandas()
        khm = (pd.read_parquet(ROOT / C[1], columns=["tap"]).tap == "khoa").values; d = d[khm].reset_index(drop=True)
        XK = pd.read_parquet(TK / f"{C[0]}_dac_trung.parquet"); assert (XK.id.values == d.id.values).all()
        j = np.sort(np.random.default_rng(42).choice(len(XK), 200, replace=False)); XK, d = XK.iloc[j], d.iloc[j]
        bst = lgb.Booster(model_file=str(D / "mo_hinh.txt")); FE = bst.feature_name(); Xm = XK[FE].copy()
        for i, c in enumerate(["loai", "huong"]): Xm[c] = pd.Categorical(Xm[c].astype(str), categories=bst.pandas_categorical[i])
        phi = bst.predict(Xm, pred_contrib=True); y = phi.sum(1); P = pd.DataFrame(phi[:, :-1], columns=FE)
        sh = pd.DataFrame({g: P[[c for c in cs if c in P]].sum(axis=1) for g, cs in L.NHOM.items() if any(c in P for c in cs)})
        nhap = [dict(quan=str(r.quan), phuong=r.phuong_ten, phuong_khoa=str(r.phuong), loai=r.property_type_name) for r in d.itertuples()]
    lech, n_none, caps = [], 0, []
    for i, nh in enumerate(nhap):
        kq = dict(tu_choi=None, y=float(y[i]), gia_m2=float(np.exp(y[i])), shap={g: float(v) for g, v in sh.iloc[i].items()})
        sv = G.so_voi_khu_vuc(nh, kq, tp)
        if sv["cap"] is None: n_none += 1; caps.append("không đủ"); continue
        caps.append(sv["cap"])
        lech.append(abs(sum(sv["dong_gop"].values()) - (kq["y"] - np.log(sv["muc_dien_hinh"]))))
        K, _ = G.doc_muc_nen(tp); r = K.loc[G._khoa_kv(sv["cap"], nh)]
        assert r.n_cv >= 30 and r.n_khoa >= 30 and abs(r.p10 - sv["p10"]) < 1e-12 and len(sv["dong_gop"]) <= 6
    m = max(lech)
    R.append(dict(tp=tp, n=len(nhap), n_khong_du=n_none, lech_lon_nhat=m, dat=m <= 1e-9, cap=pd.Series(caps).value_counts().to_dict()))
    say(f"{tp}: 200 tin; không đủ tin {n_none}; |Σ đóng góp − (giá đoán − mức điển hình)| lớn nhất {m:.1e} → {'ĐẠT' if m <= 1e-9 else 'KHÔNG ĐẠT'}; cấp {R[-1]['cap']}")
pd.DataFrame(R).to_csv(ROOT / "results/w4/poc/kiem_muc_nen.csv", index=False, encoding="utf-8-sig")
say(f"Kết quả: {sum(r['dat'] for r in R)}/{len(R)} đạt")

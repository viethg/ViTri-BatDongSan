# T3 (sổ việc tuần 3): XGBoost so với LightGBM (v6). Khai báo: decision_log.md điểm 132–139 (commit 7a9f93e); quy tắc bậc cuối 143–144.
# Chỉ PHẦN CV, kịch bản chính, lần chia s42. Thống kê in ra chỉ trên phần CV (điểm 142).
# Chế độ:
#   buoc0 : (a) kiểu dữ liệu của loai, huong trong lượt v6; (b) sinh 40 cấu hình XGBoost từ cùng chỉ số rút của v6, kiểm khớp;
#           (c) chạy lại v6 qua lớp con, kiểm OOF ≤ 1e-9; (d) đo thời gian một cấu hình XGBoost (song sinh v6_thu_24), không ghi registry.
#           (điểm dừng 1)
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t3_xgboost.py <chế độ>
import sys, time, itertools
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb, xgboost as xgb
from eval_lib import iter_folds_p1, read_oof, metrics, git_commit, SEED, ROOT
from features import V4, V6, V6_PARAMS
from p1_model_lib import Data

MODE = sys.argv[1]
COL = "fold_don_vi_s42"
OUT = ROOT / "results/w3"
LOG = open(OUT / "log_t3_xgboost.txt", "a", encoding="utf-8")
CFG = OUT / "t3_cauhinh.csv"


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


# vùng tìm kiếm: cùng thứ tự và cùng giá trị như SPACE của src/w2/p1_v6.py (điểm 132–133)
SPACE = dict(lr_n=[(0.04, 400), (0.02, 1000), (0.01, 2000)], num_leaves=[15, 31, 63, 127], min_child_samples=[10, 30, 100, 300],
             subsample=[0.7, 0.8, 1.0], colsample_bytree=[0.5, 0.8, 1.0], reg_lambda=[0, 1, 10], co_toa_can_ho=["co", "khong"])
CO_DINH = dict(tree_method="hist", max_bin=255, gamma=0, reg_alpha=0, max_cat_to_onehot=4, grow_policy="lossguide", max_depth=0,
               enable_categorical=True, random_state=SEED, n_jobs=8, verbosity=0)


def xgb_params(r):
    """Ánh xạ một cấu hình của vùng v6 sang XGBoost (điểm 132)."""
    return dict(n_estimators=int(r.n_estimators), learning_rate=float(r.learning_rate), max_leaves=int(r.num_leaves),
                min_child_weight=float(r.min_child_samples), subsample=float(r.subsample), colsample_bytree=float(r.colsample_bytree),
                reg_lambda=float(r.reg_lambda), **CO_DINH)


def cols_of(r):
    return V6 if r.co_toa_can_ho == "co" else [c for c in V6 if c != "co_toa_can_ho"]


class DataModel(Data):
    """Như p1_model_lib.Data; thêm run_model nhận hàm tạo mô hình bất kỳ (cùng fold, cùng mức giá khu vực trong fold). Không sửa W2."""
    def run_model(self, cols, col, make):
        b, y = self.b, self.y
        p = np.full(len(b), np.nan)
        for f, tr, te in iter_folds_p1(b, col):
            Ltr, Lte = self.loc_feats(col, f, tr, te)
            Xtr, Xte = b.iloc[tr][cols].join(Ltr), b.iloc[te][cols].join(Lte)
            m = make().fit(Xtr, y[tr])
            p[te] = m.predict(Xte)
        return p


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T3 chế độ {MODE} | commit {git_commit()} | xgboost {xgb.__version__} | lightgbm {lgb.__version__} =====")

if MODE == "buoc0":
    D = DataModel()
    # (a) kiểu dữ liệu của loai, huong trong lượt v6 (Data của W2 đổi CAT_P1 sang category trước khi học)
    for c in ["loai", "huong"]:
        s = D.b.loc[D.cv, c]
        say(f"(a) {c}: kiểu {s.dtype}; {len(s.cat.categories) if str(s.dtype) == 'category' else s.nunique()} giá trị "
            f"(phần CV): {list(s.cat.categories) if str(s.dtype) == 'category' else ''}")
    cat = all(str(D.b[c].dtype) == "category" for c in ["loai", "huong"])
    say(f"    → v6 đưa loai, huong vào LightGBM dưới dạng {'category của pandas' if cat else 'MÃ SỐ'}; "
        f"XGBoost nhận {'category (enable_categorical=True, max_cat_to_onehot=4)' if cat else 'y như vậy'} (điểm 134)")
    assert cat, "v6 không dùng category: phải đổi cách đưa vào XGBoost theo điểm 134 trước khi chạy tiếp"
    # (b) 40 cấu hình: cùng chỉ số rút của v6
    grid = list(itertools.product(*SPACE.values()))
    idx = np.random.default_rng(SEED).choice(len(grid), 40, replace=False)
    rows = []
    for k, i in enumerate(idx, 1):
        g = dict(zip(SPACE, grid[i]))
        rows.append(dict(cau_hinh=f"w3_t3_thu_{k:02d}", song_sinh=f"v6_thu_{k:02d}", learning_rate=g["lr_n"][0], n_estimators=g["lr_n"][1],
                         **{c: g[c] for c in list(SPACE)[1:]}))
    C = pd.DataFrame(rows)
    V = pd.read_csv(ROOT / "results/w2/p1_v6_cauhinh.csv", encoding="utf-8-sig")
    so = ["learning_rate", "n_estimators", "num_leaves", "min_child_samples", "subsample", "colsample_bytree", "reg_lambda", "co_toa_can_ho"]
    khop = (C[so].reset_index(drop=True).astype(str).values == V[so].reset_index(drop=True).astype(str).values).all()
    say(f"(b) Không gian {len(grid):,} cấu hình; 40 cấu hình rút trùng đúng 40 cấu hình của v6 (results/w2/p1_v6_cauhinh.csv, cùng thứ tự): {khop}")
    assert khop
    C.to_csv(CFG, index=False, encoding="utf-8-sig")
    # (c) chạy lại v6 qua lớp con
    t0 = time.time()
    p = D.run_model(V6, COL, lambda: lgb.LGBMRegressor(**V6_PARAMS))
    t = read_oof(f"results/w2/oof_p1/v6__{COL}.parquet")
    d = np.abs(p[t.scope_row.values] - t.pred.values).max()
    say(f"(c) v6 chạy lại qua lớp con ({time.time() - t0:.0f} giây): R² {metrics(D.y[D.cv], p[D.cv])['R2']:.10f}; "
        f"lệch tuyệt đối lớn nhất so với OOF đã lưu {d:.3e} → {'khớp' if d <= 1e-9 else 'LỆCH'}")
    assert d <= 1e-9, "DỪNG: lớp con không tái lập v6"
    # (d) một cấu hình XGBoost để đo thời gian (song sinh của v6_thu_24), không ghi registry
    r = C[C.song_sinh == "v6_thu_24"].iloc[0]
    t0 = time.time()
    p = D.run_model(cols_of(r), COL, lambda: xgb.XGBRegressor(**xgb_params(r)))
    tt = time.time() - t0
    m = ~np.isnan(p)
    assert (m == D.cv).all()
    say(f"(d) XGBoost {r.cau_hinh} (song sinh v6_thu_24: lr {r.learning_rate}, {r.n_estimators} cây, {r.num_leaves} lá): {tt:.0f} giây, "
        f"R² {metrics(D.y[m], p[m])['R2']:.4f} (chỉ để kiểm đường chạy; lượt chính thức chạy lại trong 40 cấu hình)")
    tong = 0
    for x in C.itertuples():   # ước thời gian: tỉ lệ theo số cây × số lá so với cấu hình đã đo
        tong += tt * (x.n_estimators * x.num_leaves) / (r.n_estimators * r.num_leaves)
    say(f"Ước thời gian 40 cấu hình (tỉ lệ theo số cây × số lá, thô): khoảng {tong / 60:.0f} phút. Bước 0 đạt. Điểm dừng 1.")
    sys.exit()

if MODE == "chay":
    # 40 cấu hình (điểm 133), chọn theo R² s42; cấu hình chọn chạy lại, kiểm khớp, lưu w3_t3; so với v6 (điểm 136); mô tả 40 cặp (điểm 137).
    from eval_lib import bootstrap_p1
    D = DataModel()
    C = pd.read_csv(CFG, encoding="utf-8-sig")
    assert len(C) == 40
    m = D.cv
    res = []
    for r in C.itertuples():
        t0 = time.time()
        p = D.run_model(cols_of(r), COL, lambda: xgb.XGBRegressor(**xgb_params(r)))
        x = D.save_run(r.cau_hinh, COL, p, f"T3 (decision_log điểm 133): XGBoost, song sinh {r.song_sinh}; {xgb_params(r)}; cờ {r.co_toa_can_ho}")
        res.append(dict(cau_hinh=r.cau_hinh, song_sinh=r.song_sinh, R2=x["R2"], MdAPE_pct=x["MdAPE_pct"], giay=round(time.time() - t0)))
        say(f"{r.cau_hinh} (song sinh {r.song_sinh}): lr {r.learning_rate} n {r.n_estimators} lá {r.num_leaves} mcw {r.min_child_samples} "
            f"sub {r.subsample} col {r.colsample_bytree} λ {r.reg_lambda} cờ {r.co_toa_can_ho} → R² {x['R2']:.4f} MdAPE {x['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây)")
    R = pd.DataFrame(res)
    # mô tả 40 cặp song sinh (điểm 137): R² s42 của v6_thu_XX lấy từ registry
    reg = pd.read_csv(ROOT / "results/w2/registry.csv", encoding="utf-8-sig")
    lg_ = reg[reg.bac.str.fullmatch(r"v6_thu_\d\d") & (reg.lan_chia == COL)].groupby("bac").R2.last()
    R["R2_lightgbm"] = R.song_sinh.map(lg_)
    assert R.R2_lightgbm.notna().all()
    R["hieu_R2"] = R.R2 - R.R2_lightgbm
    R.to_csv(OUT / "t3_tim.csv", index=False, encoding="utf-8-sig")
    best = R.sort_values("R2", ascending=False).iloc[0]
    say(f"Chọn {best.cau_hinh} (song sinh {best.song_sinh}): R² s42 {best.R2:.4f}")
    # chạy lại cấu hình được chọn, kiểm khớp OOF lúc tìm
    r = C.set_index("cau_hinh").loc[best.cau_hinh]
    r["cau_hinh"] = best.cau_hinh
    p = D.run_model(cols_of(r), COL, lambda: xgb.XGBRegressor(**xgb_params(r)))
    t = read_oof(f"results/w2/oof_p1/{best.cau_hinh}__{COL}.parquet")
    d = np.abs(p[t.scope_row.values] - t.pred.values).max()
    say(f"Chạy lại {best.cau_hinh}: lệch tuyệt đối lớn nhất so với OOF lúc tìm {d:.3e} → {'khớp' if d <= 1e-9 else 'LỆCH'}")
    assert d <= 1e-9, "DỪNG: cấu hình được chọn không tái lập"
    x3 = D.save_run("w3_t3", COL, p, f"T3: cấu hình được chọn {best.cau_hinh} (song sinh {best.song_sinh}); {xgb_params(r)}; cờ {r.co_toa_can_ho}")
    # so với v6 (điểm 136)
    t6 = read_oof(f"results/w2/oof_p1/v6__{COL}.parquet")
    p6 = np.full(len(D.b), np.nan); p6[t6.scope_row.values] = t6.pred.values
    assert (~np.isnan(p6) == m).all()
    y, b = D.y[m], D.b[m]
    r6 = metrics(y, p6[m])
    bs = bootstrap_p1(y, {"v6": p6[m], "w3_t3": p[m]}, b, "don_vi", base="v6").set_index("mô_hình").loc["w3_t3"]
    dR = x3["R2"] - r6["R2"]
    doc = "qua luật 7.2(a)" if bs.dR2_lo > 0 else ("kém v6" if bs.dR2_hi < 0 else "không phân biệt được với 0")
    say(f"v6: R² {r6['R2']:.4f}, MdAPE {r6['MdAPE_pct']:.2f}% | w3_t3: R² {x3['R2']:.4f}, MdAPE {x3['MdAPE_pct']:.2f}% | "
        f"ΔR² (w3_t3 − v6) {dR:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}] → {doc}")
    n_hon = int((R.hieu_R2 > 0).sum())
    say(f"Mô tả (điểm 137): trong 40 cặp song sinh, XGBoost có R² s42 cao hơn LightGBM ở {n_hon}/40 cặp; trung vị hiệu R² (XGBoost − LightGBM) {R.hieu_R2.median():+.4f}")
    pd.DataFrame([dict(phep="w3_t3 − v6", cau_hinh=best.cau_hinh, song_sinh=best.song_sinh, R2_w3_t3=x3["R2"], R2_v6=r6["R2"],
                       MdAPE_w3_t3=x3["MdAPE_pct"], MdAPE_v6=r6["MdAPE_pct"], dR2=dR, lo=bs.dR2_lo, hi=bs.dR2_hi, doc_theo_luat=doc,
                       so_cap_xgb_hon=n_hon, trung_vi_hieu_cap=R.hieu_R2.median())]).to_csv(OUT / "t3_xgboost.csv", index=False, encoding="utf-8-sig")
    say("Số phép thử T3: 1. Điểm dừng 2.")

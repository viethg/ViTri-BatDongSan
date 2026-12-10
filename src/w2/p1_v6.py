# Giai đoạn 4/4, bước B và C5 (PROTOCOL 2.3): v6 = v4 + tinh chỉnh tham số. CHỈ PHẦN CV; không dự đoán tin nào của tập kiểm tra cuối.
# Chế độ (chạy lần lượt):
#   khai_bao : sinh 40 cấu hình ngẫu nhiên (seed 42) từ không gian khai báo → results/w2/p1_v6_cauhinh.csv. Commit TRƯỚC khi chạy.
#   tim      : chạy 40 cấu hình trên kịch bản chính, lần chia s42 → OOF + registry (bac v6_thu_XX); chọn theo R² → results/w2/p1_v6_chon.json
#   chon     : cấu hình được chọn trên s43–s46 và 3 kịch bản phụ (bac v6); seed mô hình 43, 44 cho v4 và v6 trên s42;
#              áp luật 2.2 cho v6 − v4 → bậc cuối ghi vào results/w2/p1_v6_chon.json
#   thu      : (C4) học lại bậc cuối trên s42 để lấy gain và SHAP (LightGBM pred_contrib, không cần gói shap);
#              (C5) bỏ tin có từng cờ chất lượng khi học (bậc cuối); bỏ từng nhóm OSM khỏi v4 (tham số v4).
# Chạy: python src/w2/p1_v6.py <chế độ>   → log results/w2/log_p1_v6.txt
import sys, json, time, itertools
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from p1_model_lib import Data, PARAMS_V4, MAIN, AUX, SCHEME, osm_groups
from eval_lib import metrics, bootstrap_p1, SEED, ROOT
from features import V4, QUALITY_FLAGS

MODE = sys.argv[1]
LOG = open(ROOT / "results/w2/log_p1_v6.txt", "a", encoding="utf-8")
CFG, CHON = ROOT / "results/w2/p1_v6_cauhinh.csv", ROOT / "results/w2/p1_v6_chon.json"


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


# ---------- không gian tìm kiếm (khai báo của người dùng, giai đoạn 4 mục B) ----------
SPACE = dict(lr_n=[(0.04, 400), (0.02, 1000), (0.01, 2000)], num_leaves=[15, 31, 63, 127], min_child_samples=[10, 30, 100, 300],
             subsample=[0.7, 0.8, 1.0], colsample_bytree=[0.5, 0.8, 1.0], reg_lambda=[0, 1, 10], co_toa_can_ho=["co", "khong"])
N_CFG = 40


def params_of(r, seed=SEED):
    return dict(n_estimators=int(r.n_estimators), learning_rate=float(r.learning_rate), num_leaves=int(r.num_leaves),
                min_child_samples=int(r.min_child_samples), subsample=float(r.subsample), subsample_freq=1,
                colsample_bytree=float(r.colsample_bytree), reg_lambda=float(r.reg_lambda), random_state=seed, n_jobs=8, verbose=-1)


def cols_of(r):
    return V4 if r.co_toa_can_ho == "co" else [c for c in V4 if c != "co_toa_can_ho"]


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | chế độ {MODE} =====")
if MODE == "khai_bao":
    grid = list(itertools.product(*SPACE.values()))
    idx = np.random.default_rng(SEED).choice(len(grid), N_CFG, replace=False)
    rows = []
    for k, i in enumerate(idx, 1):
        g = dict(zip(SPACE, grid[i]))
        rows.append(dict(cau_hinh=f"v6_thu_{k:02d}", learning_rate=g["lr_n"][0], n_estimators=g["lr_n"][1],
                         **{c: g[c] for c in list(SPACE)[1:]}))
    C = pd.DataFrame(rows)
    C.to_csv(CFG, index=False, encoding="utf-8-sig")
    say(f"Không gian {len(grid):,} cấu hình; chọn ngẫu nhiên {N_CFG} (numpy default_rng({SEED}).choice, không lặp):\n" + C.to_string(index=False))
    sys.exit()

D = Data()
C = pd.read_csv(CFG)
col0 = "fold_don_vi_s42"

if MODE == "tim":
    res = []
    for r in C.itertuples():
        t0 = time.time()
        p = D.run_gbm(cols_of(r), col0, params_of(r))
        m = D.save_run(r.cau_hinh, col0, p, json.dumps({**params_of(r), "co_toa_can_ho": r.co_toa_can_ho}))
        res.append(dict(cau_hinh=r.cau_hinh, R2=m["R2"], MdAPE_pct=m["MdAPE_pct"], giay=round(time.time() - t0)))
        say(f"{r.cau_hinh}: lr {r.learning_rate} n {r.n_estimators} lá {r.num_leaves} mcs {r.min_child_samples} sub {r.subsample} "
            f"col {r.colsample_bytree} λ {r.reg_lambda} cờ {r.co_toa_can_ho} → R² {m['R2']:.4f} MdAPE {m['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây)")
    R = C.merge(pd.DataFrame(res), on="cau_hinh").sort_values("R2", ascending=False)
    R.to_csv(ROOT / "results/w2/p1_v6_tim.csv", index=False, encoding="utf-8-sig")
    best = R.iloc[0]
    json.dump({"cau_hinh": best.cau_hinh, "R2_s42": float(best.R2), "tham_so": params_of(best), "co_toa_can_ho": best.co_toa_can_ho},
              open(CHON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    say(f"Chọn {best.cau_hinh}: R² s42 {best.R2:.4f}")

if MODE == "chon":
    ch = json.load(open(CHON, encoding="utf-8"))
    r = C.set_index("cau_hinh").loc[ch["cau_hinh"]]
    r["cau_hinh"] = ch["cau_hinh"]
    cols, note = cols_of(r), json.dumps({**params_of(r), "co_toa_can_ho": r.co_toa_can_ho})
    # s42: chính là lần chạy tìm kiếm (cùng cấu hình, cùng fold); lưu lại dưới tên v6 để đặt tên thống nhất, kiểm khớp khi chạy lại
    p42 = D.run_gbm(cols, col0, params_of(r))
    t = pd.read_parquet(ROOT / f"results/w2/oof_p1/{ch['cau_hinh']}__{col0}.parquet")
    assert np.allclose(p42[t.scope_row.values], t.pred.values), "chạy lại cấu hình được chọn không ra đúng OOF lúc tìm"
    D.save_run("v6", col0, p42, note + f" | giống {ch['cau_hinh']}")
    for col in MAIN[1:] + list(AUX):
        t0 = time.time()
        m = D.save_run("v6", col, D.run_gbm(cols, col, params_of(r)), note)
        say(f"v6 {col}: R² {m['R2']:.4f} MdAPE {m['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây)")
    for s in [43, 44]:            # dao động do seed mô hình, lần chia s42
        m4 = D.save_run(f"v4_seed{s}", col0, D.run_gbm(V4, col0, {**PARAMS_V4, "random_state": s}), "v4, seed mô hình " + str(s), seed=s)
        m6 = D.save_run(f"v6_seed{s}", col0, D.run_gbm(cols, col0, params_of(r, s)), note + f" | seed mô hình {s}", seed=s)
        say(f"seed {s}: v4 R² {m4['R2']:.4f} | v6 R² {m6['R2']:.4f}")
    # luật 2.2 cho v6 − v4: (a) KTC s42 > 0; (b) ΔR² > 0 ở ≥ 4/5 lần chia. (c) không áp (không tốn tiền/công dữ liệu).
    b, y = D.b, D.y
    def pred(tag, col):
        t = pd.read_parquet(ROOT / f"results/w2/oof_p1/{tag}__{col}.parquet"); p = np.full(len(b), np.nan); p[t.scope_row.values] = t.pred.values; return p
    d = {}
    for col in MAIN:
        p4, p6 = pred("v4", col), pred("v6", col)
        mk = ~np.isnan(p4)
        d[col] = metrics(y[mk], p6[mk])["R2"] - metrics(y[mk], p4[mk])["R2"]
    mk = ~np.isnan(pred("v4", col0))
    bs = bootstrap_p1(y[mk], {"v4": pred("v4", col0)[mk], "v6": pred("v6", col0)[mk]}, b[mk], "don_vi", base="v4").set_index("mô_hình").loc["v6"]
    ra, rb = bool(bs.dR2_lo > 0), sum(v > 0 for v in d.values()) >= 4
    ch |= dict(dR2_s42=d[col0], lo=float(bs.dR2_lo), hi=float(bs.dR2_hi), dR2_5_lan=d, dR2_tb_s43_s46=float(np.mean([d[c] for c in MAIN[1:]])),
               luat_a=ra, luat_b=bool(rb), bac_cuoi="v6" if (ra and rb) else "v4")
    json.dump(ch, open(CHON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    say(f"v6 − v4: s42 {d[col0]:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}] (a)={ra} | 5 lần chia {', '.join(f'{v:+.4f}' for v in d.values())} (b)={rb} "
        f"| TB s43–s46 {ch['dR2_tb_s43_s46']:+.4f} → bậc cuối {ch['bac_cuoi']}")

if MODE == "thu":
    ch = json.load(open(CHON, encoding="utf-8"))
    final = ch["bac_cuoi"]
    if final == "v6":
        r = C.set_index("cau_hinh").loc[ch["cau_hinh"]]
        cols, prm = cols_of(r), params_of(r)
    else:
        cols, prm = V4, PARAMS_V4
    # C4: gain và SHAP của bậc cuối, 5 mô hình fold của s42 (học lại; kiểm khớp OOF đã lưu)
    p, models = D.run_gbm(cols, col0, prm, keep_models=True)
    t = pd.read_parquet(ROOT / f"results/w2/oof_p1/{final}__{col0}.parquet")
    assert np.allclose(p[t.scope_row.values], t.pred.values), "học lại không ra đúng OOF đã lưu"
    gains, shaps = [], []
    for f, te, m, Xte in models:
        gains.append(pd.Series(m.booster_.feature_importance("gain"), index=m.feature_name_))
        sv = m.predict(Xte, pred_contrib=True)[:, :-1]          # cột cuối là giá trị kỳ vọng
        shaps.append(pd.DataFrame(np.abs(sv), columns=m.feature_name_).sum())
    G = pd.concat(gains, axis=1).mean(axis=1)
    S = pd.concat(shaps, axis=1).sum(axis=1) / len(t)
    imp = pd.DataFrame({"gain_tb_5_fold": G, "gain_pct": G / G.sum() * 100, "shap_tb_tuyet_doi": S}).sort_values("gain_pct", ascending=False)
    imp.to_csv(ROOT / "results/w2/p1_importance.csv", encoding="utf-8-sig")
    say(f"Độ quan trọng của {final} (gain % TB 5 fold; SHAP = trung bình |đóng góp| trên tin kiểm tra, thang ln):\n" + imp.head(25).round(4).to_string())
    # C5a: bỏ tin có từng cờ chất lượng khi học (tập kiểm tra giữ đủ)
    b = D.b
    for fl in QUALITY_FLAGS:
        drop = (b[fl].fillna(0).values == 1)
        t0 = time.time()
        m = D.save_run(f"{final}_bo_hoc_{fl}", col0, D.run_gbm(cols, col0, prm, drop_train=drop, key=fl),
                       f"{final}, bỏ khỏi tập học {int((drop & D.cv).sum())} tin phần CV có {fl} = 1; tập kiểm tra giữ đủ")
        say(f"{final} bỏ khi học tin có {fl} (phần CV {int((drop & D.cv).sum())} tin): R² {m['R2']:.4f} ({time.time() - t0:.0f} giây)")
    # C5b: bỏ từng nhóm OSM khỏi v4 (tham số v4)
    for g, gc in osm_groups().items():
        t0 = time.time()
        m = D.save_run(f"v4_bo_{g}", col0, D.run_gbm([c for c in V4 if c not in gc], col0, PARAMS_V4), f"v4 bỏ {len(gc)} cột OSM nhóm {g}")
        say(f"v4 bỏ OSM {g} ({len(gc)} cột): R² {m['R2']:.4f} ({time.time() - t0:.0f} giây)")
say("Xong")

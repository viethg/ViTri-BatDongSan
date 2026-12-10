"""geo_e E1 — chạy mô hình (dự đoán ngoài fold) cho một kịch bản; mỗi mô hình ghi một file ngay, chạy lại bỏ qua file đã có.
Chạy từ thư mục gốc:  python src/geo/e1_cham.py <S1|S2|S3_10|S3_02|V8> [--thu]
Dùng lại đúng cách làm của src/w4/w4_2a_thang_vi_tri.py (bậc L0, K1, K2, K3, K5 = V5 + mức giá khu vực, PARAMS_V4) và
src/w4/duong_cong_thua.py (S3: giữ ⌈p·K⌉ nhóm đơn vị đầu của hoán vị default_rng(42); chỉ cắt PHẦN HỌC của từng fold; mức giá
khu vực học trên phần đã cắt). v8 dựng qua src/w4/w6_gop_lib.py (điểm Ridge 7e đã lưu + 15 cột điều chế, V6_PARAMS), chỉ S1.
Thêm "+NN" = thêm cột ln_gia_nn, nn_nhieu_doan (results/geo/e_dac_trung.parquet). n_jobs = 3 (ba tab chạy cùng).
--thu: chạy thử nhỏ (fold đầu, 20 cây) vào results/geo/e_thu/ để bắt lỗi cú pháp/đường dẫn.
Ra: results/geo/e_oof/<mô hình>__<kịch bản>.parquet (scope_row, y, pred) + log results/geo/log_e1_<kịch bản>.txt
"""
import sys, os, time, math, json
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import load_p1, read_oof, iter_folds_p1, location_features_p1, metrics, ROOT
from features import V2, V5, XY, OSM_P1, CAT_P1, V6_PARAMS
import p1_model_lib as M

KB = sys.argv[1]; THU = "--thu" in sys.argv
# hậu tố _s43/_s44 (phần đuôi): chỉ đổi seed lần chia fold đơn vị; hoán vị độ thưa S3 và bootstrap vẫn seed 42
KB0, SEED_CHIA = (KB.rsplit("_s", 1)[0], int(KB.rsplit("_s", 1)[1])) if "_s4" in KB else (KB, 42)
assert KB0 in ("S1", "S2", "S3_10", "S3_02", "V8") and SEED_CHIA in (42, 43, 44) and not (KB0 == "S2" and SEED_CHIA != 42)
OUT = ROOT / ("results/geo/e_thu" if THU else "results/geo/e_oof"); OUT.mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / f"results/geo/log_e1_{KB}{'_thu' if THU else ''}.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

NJ = 3
P4 = dict(M.PARAMS_V4, n_jobs=NJ); P6 = dict(V6_PARAMS, n_jobs=NJ)
if THU:
    P4["n_estimators"] = 20; P6["n_estimators"] = 20
VT = ["co_gan_bien", "co_khu_do_thi"]
L0 = [c for c in V2 if c not in VT]; assert len(L0) == 22
NN = ["ln_gia_nn", "nn_nhieu_doan"]
COL = "fold_phuong" if KB0 == "S2" else f"fold_don_vi_s{SEED_CHIA}"
SCH = "phuong" if KB0 == "S2" else "don_vi"
MUC = {"S3_10": 0.10, "S3_02": 0.02}.get(KB0, 1.0)
MH = {"L0": (L0, False), "L0nn": (L0 + NN, False), "K1": (L0, True), "K2": (L0 + XY, False), "K3": (L0 + OSM_P1, False),
      "K5": (V5, True), "K5nn": (V5 + NN, True)}
if KB0 == "S1" and SEED_CHIA == 42:
    MH["L0nn45"] = (L0 + ["ln_gia_nn45"], False)     # dòng phụ QĐ 45 (chỉ S1)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | {KB} ({COL}, mức học {MUC:.0%}) | thử={THU} | pid {os.getpid()} =====")


def ghi(ten, bcv, yc, pred):
    f = OUT / f"{ten}__{KB}.parquet"; tmp = str(f) + ".tmp"
    pd.DataFrame({"scope_row": bcv.scope_row.values, "y": yc, "pred": pred}).to_parquet(tmp, index=False); os.replace(tmp, f)


def co(ten):
    return (OUT / f"{ten}__{KB}.parquet").exists()


def nap_nn(b):
    e = pd.read_parquet(ROOT / "results/geo/e_dac_trung.parquet")
    assert (e.scope_row.values == b.scope_row.values).all() and (e.id.values == b.id.values).all()
    for c in ["ln_gia_nn", "nn_nhieu_doan", "ln_gia_nn45"]:
        b[c] = e[c].values


def chay_thang():
    b = load_p1(with_osm=True, with_sat=True)
    for c in CAT_P1:
        b[c] = b[c].astype("category")
    nap_nn(b)
    y = b.y.values; cv = (b.tap == "cv").values; assert cv.sum() == 43187
    bcv = b[cv].reset_index(drop=True); yc = y[cv]
    folds = list(iter_folds_p1(b, COL))
    if THU:
        folds = folds[:1]
    if MUC < 1:
        uniq = pd.unique(b.nhom_don_vi.values[cv]); K = len(uniq)
        perm = np.random.default_rng(42).permutation(K)
        keep = np.isin(b.nhom_don_vi.values, uniq[perm[:math.ceil(MUC * K)]])
        say(f"S3: giữ {math.ceil(MUC * K):,}/{K:,} nhóm đơn vị; tin học mỗi fold {min(int(keep[tr].sum()) for _, tr, _ in folds):,}–{max(int(keep[tr].sum()) for _, tr, _ in folds):,}")
    else:
        keep = np.ones(len(b), bool)
    loc = {}
    for ten, (cols, use_loc) in MH.items():
        if co(ten):
            say(f"{ten}: đã có, bỏ qua"); continue
        try:
            t0 = time.time(); p = np.full(len(b), np.nan)
            for f, tr, te in folds:
                trk = tr[keep[tr]]
                Xtr, Xte = b.iloc[trk][cols], b.iloc[te][cols]
                if use_loc:
                    if f not in loc:
                        loc[f] = location_features_p1(b.iloc[trk], b.iloc[te], y[trk], SCH)
                    Ltr, Lte = loc[f]; Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
                p[te] = lgb.LGBMRegressor(**P4).fit(Xtr, y[trk]).predict(Xte)
            pc = p[cv]
            if THU:
                m = ~np.isnan(pc); say(f"{ten}: thử 1 fold, R² {metrics(yc[m], pc[m])['R2']:.4f} ({time.time() - t0:.0f} giây)")
                ghi(ten, bcv, yc, pc); continue
            assert np.isfinite(pc).all()
            ghi(ten, bcv, yc, pc)
            r = metrics(yc, pc); say(f"{ten}: R² {r['R2']:.4f} | MdAPE {r['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây)")
        except Exception:
            import traceback; say(f"{ten}: LỖI\n{traceback.format_exc()}")
    # kiểm chuyển code: so với OOF đã lưu của 2a / đường cong độ thưa (n_jobs khác → có thể lệch rất nhỏ)
    if not THU and SEED_CHIA == 42:
        mau = {"S1": [("L0", "results/w2/oof_p1/w4_2a_L0__fold_don_vi_s42.parquet"), ("K1", "results/w2/oof_p1/w4_2a_K1__fold_don_vi_s42.parquet")],
               "S2": [("L0", "results/w2/oof_p1/w4_2a_L0__fold_phuong.parquet"), ("K3", "results/w2/oof_p1/w4_2a_K3__fold_phuong.parquet")],
               "S3_10": [("L0", "results/w4/thua/oof/w6_thua_L0_p010__fold_don_vi_s42.parquet"), ("K5", "results/w4/thua/oof/w6_thua_K5_p010__fold_don_vi_s42.parquet")],
               "S3_02": [("L0", "results/w4/thua/oof/w6_thua_L0_p002__fold_don_vi_s42.parquet"), ("K5", "results/w4/thua/oof/w6_thua_K5_p002__fold_don_vi_s42.parquet")]}[KB]
        for ten, f in mau:
            try:
                o = pd.read_parquet(ROOT / f).set_index("scope_row").loc[bcv.scope_row]
                q = pd.read_parquet(OUT / f"{ten}__{KB}.parquet")
                say(f"Kiểm {ten} so với {f}: lệch lớn nhất {np.abs(o.pred.values - q.pred.values).max():.2e}; "
                    f"R² cũ {metrics(yc, o.pred.values)['R2']:.4f} / mới {metrics(yc, q.pred.values)['R2']:.4f}")
            except Exception as e:
                say(f"Kiểm {ten}: không làm được ({e!r})")


def chay_v8():
    import w6_gop_lib as G
    if co("v8") and co("v8nn"):
        say("v8, v8nn: đã có, bỏ qua"); return
    ctx = G.Ctx(); DC = G.them_dieu_che(ctx)
    b = ctx.b; nap_nn(b)
    yc = ctx._y[ctx.cv]; bcv = ctx.bcv
    S = G.nap_diem(b, COL)
    folds = list(iter_folds_p1(b, COL))
    if THU:
        folds = folds[:1]
    for ten, them in [("v8", []), ("v8nn", NN)]:
        if co(ten):
            say(f"{ten}: đã có, bỏ qua"); continue
        try:
            t0 = time.time(); p = np.full(len(b), np.nan)
            for f, tr, te in folds:                       # như G.chay_mo_hinh, thêm cột giá nhà nước
                ytr = ctx.ytr(tr)
                Xtr, Xte = ctx.khung(COL, f, tr, te)
                tr2, s_tr, te2, s_te = S[f]; assert (tr2 == tr).all() and (te2 == te).all()
                Xtr = Xtr.assign(txt_ridge=s_tr); Xte = Xte.assign(txt_ridge=s_te)
                Xtr = Xtr.join(b.iloc[tr][DC]); Xte = Xte.join(b.iloc[te][DC])
                if them:
                    Xtr = Xtr.join(b.iloc[tr][them]); Xte = Xte.join(b.iloc[te][them])
                p[te] = G.fit_predict(Xtr, ytr, Xte, P6)
            pc = p[ctx.cv]
            ghi(ten, bcv, yc, pc)
            m = ~np.isnan(pc); r = metrics(yc[m], pc[m])
            say(f"{ten}: R² {r['R2']:.4f} | MdAPE {r['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây)")
        except Exception:
            import traceback; say(f"{ten}: LỖI\n{traceback.format_exc()}")
    if not THU and SEED_CHIA == 42:
        try:
            o = read_oof("results/w2/oof_p1/w6_7e__fold_don_vi_s42.parquet").set_index("scope_row").loc[bcv.scope_row]
            q = pd.read_parquet(OUT / "v8__V8.parquet")
            say(f"Kiểm v8 so với OOF 7e: lệch lớn nhất {np.abs(o.pred.values - q.pred.values).max():.2e}; R² cũ {metrics(yc, o.pred.values)['R2']:.4f} / mới {metrics(yc, q.pred.values)['R2']:.4f}")
        except Exception as e:
            say(f"Kiểm v8: không làm được ({e!r})")


if __name__ == "__main__":
    t = time.time()
    chay_v8() if KB0 == "V8" else chay_thang()
    say(f"Xong {KB} ({(time.time() - t) / 60:.1f} phút)")
    LOG.close()

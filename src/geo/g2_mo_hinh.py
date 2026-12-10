# geo_g G2: thang bậc + độ thưa ở TP. HCM / Hà Nội bộ HF, có tọa độ + OSM cấp đơn vị (G1). Chỉ phần CV.
#   L0 = h2 bỏ co_gan_bien (như geo_d); K1 = L0 + mức giá khu vực (trong fold, lồng); K2 = L0 + tọa độ đơn vị (x, y_utm);
#   K3 = L0 + cột OSM (cùng định nghĩa Đà Nẵng, có dac_trung_muc_phuong); K5 = K1 + tọa độ + OSM + co_gan_bien.
#   S1 fold_don_vi_s42 (= S3 mức 100%); S3 giữ 25/10/2% nhóm đơn vị (D.giu, seed rút 42, như geo_d); S2 fold_phuong (mức giá khu vực: fold trong theo phường,
#   như hcm_mo_hinh.py). Đuôi (--duoi): fold seed 43, 44, chỉ K1, K5 ở 100% và 2% (phép chính).
# Mỗi (kịch bản, mức, bậc) ghi OOF ngay (tạm rồi os.replace) ở results/geo/g_oof/; chạy lại bỏ qua phần đã có; try/except từng ô.
# LightGBM: PARAMS_V4, n_jobs = 2 (ba tab cùng chạy). Trước mỗi ô kiểm RAM trống (< 1,5 GB: chờ 5 phút).
# Chạy: python src/geo/g2_mo_hinh.py hcm|hn [--duoi] [--thu]   (--thu: chỉ quận chạy thử của G1, ra results/geo/g_thu/)
import sys, os, time, json, traceback, gc
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb, psutil
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from sklearn.model_selection import GroupKFold
from eval_lib import LocationEncoder, SEED
import d_lib as D
from g_lib import TP, ROOT_IN, ghi_pq, Log, cho_ram

tp = sys.argv[1]; assert tp in TP
DUOI, THU = "--duoi" in sys.argv, "--thu" in sys.argv
OUT = "results/geo/g_thu/" if THU else "results/geo/"
OO = OUT + "g_oof/"; os.makedirs(OO, exist_ok=True)
log = Log(OUT + "g_log.txt" if THU else "results/geo/g_log.txt")
PARAMS = {**D.PARAMS, "n_jobs": 2}
HAU = "_thu" if THU else ""
t0 = time.time()
log(f"\n===== g2_mo_hinh {tp}{' ĐUÔI' if DUOI else ''}{' THỬ' if THU else ''} {time.strftime('%Y-%m-%d %H:%M:%S')}, pid {os.getpid()} =====")

# ---------- nạp ----------
b, y, _, MH0 = D.nap_hf(tp, "fold_don_vi_s42")
F = pd.read_parquet(TP[tp]["folds"], columns=["id", "fold_don_vi_s42", "fold_don_vi_s43", "fold_don_vi_s44", "fold_phuong"]).set_index("id").loc[b.id.values]
XY = pd.read_parquet(f"{ROOT_IN}{tp}_tin_xy{HAU}.parquet").set_index("id")
OS = pd.read_parquet(f"{ROOT_IN}{tp}_tin_osm{HAU}.parquet").set_index("id")
if THU:
    keep = b.id.isin(XY.index).values
    b, y, F = b[keep].reset_index(drop=True), y[keep], F[keep]
XY, OS = XY.loc[b.id.values], OS.loc[b.id.values]
assert (XY.index.values == b.id.values).all() and (OS.index.values == b.id.values).all()
C_XY = ["x", "y_utm"]; C_OSM = list(OS.columns)
for c in C_XY: b[c] = XY[c].values
for c in C_OSM: b[c] = OS[c].values.astype(float)
L0 = MH0["L0"][0]; H2 = MH0["K5"][0]
MH = {"L0": (L0, False), "K1": (L0, True), "K2": (L0 + C_XY, False), "K3": (L0 + C_OSM, False), "K5": (H2 + C_XY + C_OSM, True)}
log(f"{tp}: {len(b):,} tin phần CV; {b.nhom_don_vi.nunique():,} nhóm đơn vị; {b.phuong.nunique()} phường; muc_toa_do {XY.muc_toa_do.value_counts().to_dict()}; "
    f"bộ nhớ {psutil.Process().memory_info().rss / 1e9:.1f} GB")
log("  bậc: " + "; ".join(f"{m}: {len(c)} cột{' + mức giá khu vực' if l else ''}" for m, (c, l) in MH.items()))
f_khung = OO + f"{tp}_khung.parquet"
if not os.path.exists(f_khung):
    ghi_pq(pd.DataFrame({"id": b.id.values, "y": y, "quan": b.quan.values, "phuong": b.phuong.values, "nhom": b.nhom_don_vi.values,
                         "muc_toa_do": XY.muc_toa_do.values, "nguon_phuong": XY.nguon_phuong.values,
                         **{c: F[c].values for c in F.columns}}), f_khung)


def loc(trk, te, grp):
    """Như loc() của hcm_mo_hinh.py / D.loc_hf: mức giá khu vực trong fold, fold trong theo nhóm grp, chỉ trên phần học đã cắt."""
    sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(trk)), groups=grp[trk])
    parts = [LocationEncoder().fit(b.iloc[trk[a]], y[trk[a]]).transform(b.iloc[trk[c]]) for a, c in sp]
    return pd.concat(parts).loc[b.index[trk]], LocationEncoder().fit(b.iloc[trk], y[trk]).transform(b.iloc[te])


ten = lambda kb, m, p, fs: f"{tp}_{kb}_{m}_p{int(round(p * 100)):03d}" + ("" if fs == 42 else f"_s{fs}")
if DUOI:
    KE = [(kb, p, fs, ["K1", "K5"]) for fs in (43, 44) for kb, p in [("S1", 1.0), ("S1", 0.02)]]
else:                                                   # thứ tự ưu tiên: phép chính trước
    KE = [("S1", 1.0, 42, list(MH)), ("S1", 0.02, 42, list(MH)), ("S2", 1.0, 42, list(MH)), ("S1", 0.25, 42, list(MH)), ("S1", 0.10, 42, list(MH))]
so_loi = 0
for kb, p, fs, bacs in KE:
    col = "fold_phuong" if kb == "S2" else f"fold_don_vi_s{fs}"
    fold = F[col].values
    grp_in = b.phuong.values if kb == "S2" else b.nhom_don_vi.values
    keepm = D.giu(b.nhom_don_vi.values, p)[0] if p < 1 else np.ones(len(b), bool)
    LOCC = {}
    for m in bacs:
        k = ten(kb, m, p, fs); f = OO + k + ".parquet"
        if os.path.exists(f):
            log(f"  {k}: đã có, bỏ qua"); continue
        try:
            cho_ram(log)
            ts = time.time(); cols, use_loc = MH[m]; pr = np.full(len(b), np.nan)
            for fo in sorted(np.unique(fold)):
                tr, te = np.flatnonzero(fold != fo), np.flatnonzero(fold == fo); trk = tr[keepm[tr]]
                Xtr, Xte = b.iloc[trk][cols], b.iloc[te][cols]
                if use_loc:
                    if fo not in LOCC:
                        LOCC[fo] = loc(trk, te, grp_in)
                    Ltr, Lte = LOCC[fo]; Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
                pr[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, y[trk]).predict(Xte)
            assert np.isfinite(pr).all()
            ghi_pq(pd.DataFrame({"id": b.id.values, "y": y, "pred": pr}), f)
            cs = D.chi_so(y, pr)
            log(f"  {k}: R² {cs['R2']:.4f}, MdAPE {cs['MdAPE']:.2f}% ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s; RAM trống {psutil.virtual_memory().available / 1e9:.1f} GB)")
            if not THU and kb == "S1" and m in ("L0", "K1") and p in (1.0, 0.02):          # đối chiếu với OOF geo_d (n_jobs 4 → có thể lệch rất nhỏ)
                fd = f"results/geo/d_oof/{tp}_{m}_p{int(round(p * 100)):03d}" + ("" if fs == 42 else f"_s{fs}") + ".parquet"
                if os.path.exists(fd):
                    o = pd.read_parquet(fd)
                    if (o.id.values == b.id.values).all():
                        log(f"    đối chiếu geo_d {os.path.basename(fd)}: R² {D.chi_so(y, o.pred.values)['R2']:.4f}; lệch dự báo lớn nhất {np.abs(o.pred.values - pr).max():.2e}")
        except Exception:
            so_loi += 1; log(f"LỖI {k}:\n" + traceback.format_exc())
    del LOCC; gc.collect()
log(f"g2_mo_hinh {tp} xong: {so_loi} ô lỗi ({time.time() - t0:.0f} s)")
sys.exit(1 if so_loi else 0)

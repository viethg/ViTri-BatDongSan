# geo_ov D2 bước 2: chạy lại mô hình ở ba mốc geo_n với 53 cột OSM của một biến thể (thay đúng các cột OSM_P1, còn lại như cũ).
#   i   = K3 (L0 + OSM, PARAMS_V4, không mức giá khu vực), S1 (fold_don_vi_s42)  — như src/geo/e1_cham.py; nền L0 đã lưu
#   ii  = K3, S2 (fold_phuong)                                                    — như e1_cham.py; nền L0 đã lưu
#   iii = L3 (L0 + tọa độ + OSM + mức giá khu vực, V6_PARAMS), S2                  — như src/geo/a_lib.chay / a0_thuoc_do.py; nền a0_L2 đã lưu
# LightGBM n_jobs = 3 (e1_cham cũng dùng 3; a0 dùng 6 → mốc iii có thể lệch rất nhỏ).
# Chạy: python src/geo/ov2_mo_hinh.py <biến thể,...> <mốc,...> [--s43]   vd. osm i,ii,iii
# Ra: results/geo/ov_oof/<biến thể>_<mốc>[_s43].parquet (scope_row, y, pred); log results/geo/ov2_log.txt
import sys
sys.path.insert(0, "src/geo")
from ov_lib import *
import lightgbm as lgb
from eval_lib import load_p1, iter_folds_p1, location_features_p1, metrics
from features import V2, XY, OSM_P1, CAT_P1, V6_PARAMS
import p1_model_lib as M

BTS = sys.argv[1].split(","); MOCS = sys.argv[2].split(","); S43 = "--s43" in sys.argv
NJ = 3
P4 = dict(M.PARAMS_V4, n_jobs=NJ); P6 = dict(V6_PARAMS, n_jobs=NJ)
VT = ["co_gan_bien", "co_khu_do_thi"]
L0 = [c for c in V2 if c not in VT]; assert len(L0) == 22
MOC = {"i": dict(cols=L0 + OSM_P1, loc=None, P=P4, col="fold_don_vi_s42"),
       "ii": dict(cols=L0 + OSM_P1, loc=None, P=P4, col="fold_phuong"),
       "iii": dict(cols=L0 + XY + OSM_P1, loc="phuong", P=P6, col="fold_phuong")}
OUT = KQ / "ov_oof"; OUT.mkdir(parents=True, exist_ok=True)
log = Log(KQ / "ov2_log.txt")
log(f"\n===== ov2 {BTS} {MOCS} s43={S43} {time.strftime('%Y-%m-%d %H:%M:%S')} | pid {os.getpid()} =====")
cho_ram(log)

b = load_p1(with_osm=True, with_sat=False)
for c in CAT_P1:
    b[c] = b[c].astype("category")
y = b.y.values; cv = (b.tap == "cv").values; assert cv.sum() == 43187
bcv_sr = b.scope_row.values[cv]; yc = y[cv]
goc = b[OSM_P1].copy()
loc_cache = {}

for bt in BTS:
    T = pd.read_parquet(TRUNG_GIAN / f"dn_{bt}.parquet").set_index("scope_row").loc[b.scope_row.values]
    b[OSM_P1] = T[OSM_P1].values
    if bt == "osm":
        d = np.nanmax(np.abs(b[OSM_P1].values.astype(float) - goc.values.astype(float)))
        log(f"osm: 53 cột tính lại so với cột load_p1: lệch lớn nhất {d:.2e}")
    for moc in MOCS:
        cfg = MOC[moc]; col = cfg["col"]
        if S43:
            if moc != "i":
                continue
            col = "fold_don_vi_s43"
        ten = f"{bt}_{moc}{'_s43' if S43 else ''}"
        f_out = OUT / f"{ten}.parquet"
        if f_out.exists():
            log(f"{ten}: đã có, bỏ qua"); continue
        cho_ram(log)
        t0 = time.time(); p = np.full(len(b), np.nan)
        for f, tr, te in iter_folds_p1(b, col):
            Xtr, Xte = b.iloc[tr][cfg["cols"]], b.iloc[te][cfg["cols"]]
            if cfg["loc"]:
                if (col, f) not in loc_cache:
                    loc_cache[(col, f)] = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], cfg["loc"])
                Ltr, Lte = loc_cache[(col, f)]; Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
            p[te] = lgb.LGBMRegressor(**cfg["P"]).fit(Xtr, y[tr]).predict(Xte)
        pc = p[cv]; assert np.isfinite(pc).all()
        ghi_pq(pd.DataFrame({"scope_row": bcv_sr, "y": yc, "pred": pc}), f_out)
        r = metrics(yc, pc)
        log(f"{ten}: R² {r['R2']:.4f} | MdAPE {r['MdAPE_pct']:.2f}% | {Xtr.shape[1]} cột | {time.time() - t0:.0f} giây | RAM trống {ram_trong():.1f} GB")
log("xong")

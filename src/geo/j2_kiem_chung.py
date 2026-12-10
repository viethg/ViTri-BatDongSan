# geo_j phần 2 — kiểm chứng Hà Nội, TP. HCM (bộ HF): nền K5 (geo_g) + giá lân cận qua ranh, CHỈ biến thể đã chọn ở phần 1 (j1_chon.json).
# Khung theo src/geo/g2_mo_hinh.py (chỉ đọc; đoạn nạp và mức giá khu vực chép lại). Kịch bản: S2 (100%), S3 2% (S1, p = 0,02, D.giu), S1 100%.
# Nhóm loại trừ: S2 = phường; S1, S3 = nhóm đơn vị. Đơn vị = unit_cv (= don_vi). Tọa độ: data/interim/geo_g/{tp}_tin_xy.parquet.
# Kiểm tương đương: chạy lại K5 ở fold đầu của S2 Hà Nội, so với OOF g_oof (lệch > 1e-6 → chạy lại nền K5 cho mọi kịch bản của cả hai thành phố).
# Chạy: python src/geo/j2_kiem_chung.py hn|hcm   (GEO_THU=1: fold đầu, mẫu nhỏ, 30 cây, cả J1 và J2, ra results/geo/j_thu/)
import sys, os, time, json, traceback, gc
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb, psutil
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from sklearn.model_selection import GroupKFold
from eval_lib import LocationEncoder, SEED
import d_lib as D
from g_lib import TP, ROOT_IN, ghi_pq, Log, cho_ram
from j_lib import Kho, lag, du_l0, ghi_json, ghi_csv

tp = sys.argv[1]; assert tp in TP
THU = os.environ.get("GEO_THU") == "1" or "--thu" in sys.argv
OUT = "results/geo/j_thu/" if THU else "results/geo/"
OO = OUT + "j_oof/"; os.makedirs(OO, exist_ok=True)
log = Log(OUT + "j_log.txt")
PARAMS = {**D.PARAMS, "n_jobs": 2}
if THU:
    PARAMS["n_estimators"] = 30
t0 = time.time()
log(f"\n===== j2_kiem_chung {tp}{' THỬ' if THU else ''} {time.strftime('%Y-%m-%d %H:%M:%S')}, pid {os.getpid()} =====")

chon = json.load(open(OUT + "j1_chon.json", encoding="utf-8"))
if not chon.get("chay_phan_2") and not THU:
    log(f"Phần 2 không chạy theo luật điểm 456: {chon.get('ly_do_phan_2')}"); sys.exit(0)
BT = ["J1", "J2"] if THU else [chon["chon"]]
log(f"Biến thể: {BT} ({chon.get('ly_do_chon')})")

# ---------- nạp (như g2_mo_hinh.py) ----------
b, y, _, MH0 = D.nap_hf(tp, "fold_don_vi_s42")
F = pd.read_parquet(TP[tp]["folds"], columns=["id", "fold_don_vi_s42", "fold_phuong"]).set_index("id").loc[b.id.values]
XY = pd.read_parquet(f"{ROOT_IN}{tp}_tin_xy.parquet").set_index("id").loc[b.id.values]
OS = pd.read_parquet(f"{ROOT_IN}{tp}_tin_osm.parquet").set_index("id").loc[b.id.values]
assert (XY.index.values == b.id.values).all() and (OS.index.values == b.id.values).all()
C_XY = ["x", "y_utm"]; C_OSM = list(OS.columns)
for c in C_XY: b[c] = XY[c].values
for c in C_OSM: b[c] = OS[c].values.astype(float)
L0 = MH0["L0"][0]; H2 = MH0["K5"][0]; K5 = H2 + C_XY + C_OSM
log(f"{tp}: {len(b):,} tin phần CV; {b.unit_cv.nunique():,} đơn vị; {b.nhom_don_vi.nunique():,} nhóm đơn vị; {b.phuong.nunique()} phường; "
    f"K5 {len(K5)} cột + mức giá khu vực; L0 {len(L0)} cột; bộ nhớ {psutil.Process().memory_info().rss / 1e9:.1f} GB")
allm = np.ones(len(b), bool)
KHO = {"S1": Kho(b.unit_cv.values, b.nhom_don_vi.values, b.x.values, b.y_utm.values, allm),
       "S2": Kho(b.unit_cv.values, b.phuong.values, b.x.values, b.y_utm.values, allm)}
for k_, K in KHO.items():
    log(f"  kho ({'phường' if k_ == 'S2' else 'nhóm đơn vị'}): {K.mo_ta}")


def loc(trk, te, grp):
    """Như loc() của g2_mo_hinh.py: mức giá khu vực trong fold, fold trong theo nhóm grp, chỉ trên phần học đã cắt."""
    sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(trk)), groups=grp[trk])
    parts = [LocationEncoder().fit(b.iloc[trk[a]], y[trk[a]]).transform(b.iloc[trk[c]]) for a, c in sp]
    return pd.concat(parts).loc[b.index[trk]], LocationEncoder().fit(b.iloc[trk], y[trk]).transform(b.iloc[te])


def cac_fold(kb, p):
    fold = F["fold_phuong" if kb == "S2" else "fold_don_vi_s42"].values
    keepm = D.giu(b.nhom_don_vi.values, p)[0] if p < 1 else np.ones(len(b), bool)
    out = []
    for fo in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != fo), np.flatnonzero(fold == fo); trk = tr[keepm[tr]]
        if THU:
            rng = np.random.default_rng(0)
            trk = np.sort(rng.choice(trk, min(len(trk), 15000), replace=False)); te = np.sort(rng.choice(te, min(len(te), 4000), replace=False))
        out.append((fo, trk, te))
        if THU:
            break
    return out


p3 = lambda p: f"p{int(round(p * 100)):03d}"
f_kt = OUT + "j2_kiem_tuong_duong.json"
# ---------- kiểm tương đương (Hà Nội, S2, fold đầu) ----------
if tp == "hn" and not os.path.exists(f_kt):
    cho_ram(log); ts = time.time()
    fo, trk, te = cac_fold("S2", 1.0)[0]
    Ltr, Lte = loc(trk, te, b.phuong.values)
    pr = lgb.LGBMRegressor(**PARAMS).fit(b.iloc[trk][K5].join(Ltr), y[trk]).predict(b.iloc[te][K5].join(Lte))
    cu = pd.read_parquet("results/geo/g_oof/hn_S2_K5_p100.parquet"); assert (cu.id.values == b.id.values).all()
    lech = float(np.abs(cu.pred.values[te] - pr).max())
    kt = dict(thanh_pho="hn", kich_ban="S2", fold=int(fo), so_hang_kiem_tra=int(len(te)), lech_lon_nhat=lech, nguong=1e-6, dat=bool(lech <= 1e-6),
              thu=THU, giay=round(time.time() - ts))
    ghi_json(kt, f_kt)
    log(f"Kiểm tương đương K5 Hà Nội (S2, fold {fo}, {len(te):,} hàng kiểm tra): lệch dự báo lớn nhất {lech:.2e} → "
        f"{'dùng OOF g_oof làm nền' if kt['dat'] else 'LỆCH > 1e-6: chạy lại nền K5 cho mọi kịch bản'} ({kt['giay']} giây)")
if os.path.exists(f_kt):
    kt = json.load(open(f_kt, encoding="utf-8"))
else:
    kt = dict(dat=False, ghi_chu="thiếu kết quả kiểm tương đương Hà Nội → thận trọng: chạy lại nền")
    log("Thiếu j2_kiem_tuong_duong.json → thận trọng: chạy lại nền K5")
NEN_CU = kt["dat"]

# ---------- mô hình ----------
KE = [("S2", 1.0), ("S1", 0.02), ("S1", 1.0)]
mo_ta, so_loi = [], 0
f_mt = OUT + f"j2_mo_ta_{tp}.csv"
for kb, p in KE:
    ten_kb = "S2" if kb == "S2" else ("S3_02" if p < 1 else "S1")
    grp_in = b.phuong.values if kb == "S2" else b.nhom_don_vi.values
    K = KHO[kb]; FO = cac_fold(kb, p); LOCC = {}
    can = ([] if NEN_CU else ["K5"]) + BT
    can = [m for m in can if not os.path.exists(OO + f"{tp}_{kb}_{m}_{p3(p)}.parquet")]
    log(f"\n--- {tp} {ten_kb} ({kb}, {p3(p)}): cần chạy {can or 'không (đã có)'} ---")
    # mô tả + kiểm rò rỉ (rẻ)
    try:
        ct, ce = [], []
        for fo, trk, te in FO:
            Lt, Ct, Le, Ce, cd = lag(K, trk, te, y, kiem=200)
            assert cd["kiem_lang_gieng_cung_nhom"] == 0 and cd["kho_giao_don_vi_kiem_tra"] == 0, cd
            mo_ta.append(dict(thanh_pho=tp, kich_ban=ten_kb, fold=int(fo), n_hoc=len(trk), n_kt=len(te), trung_vi_kc_hoc=float(np.nanmedian(Ct)),
                              trung_vi_kc_kt=float(np.nanmedian(Ce)), **cd))
            ct.append(Ct); ce.append(Ce)
        ct, ce = np.concatenate(ct), np.concatenate(ce); R = [r for r in mo_ta if r["kich_ban"] == ten_kb]
        mo_ta.append(dict(thanh_pho=tp, kich_ban=ten_kb, fold="tong", n_hoc=len(ct), n_kt=len(ce), trung_vi_kc_hoc=float(np.nanmedian(ct)),
                          trung_vi_kc_kt=float(np.nanmedian(ce)), ty_le_co_gia_tri_hoc=float(np.isfinite(ct).mean()), ty_le_co_gia_tri_kt=float(np.isfinite(ce).mean()),
                          kiem_so_mau=sum(r["kiem_so_mau"] for r in R), kiem_lang_gieng_cung_nhom=sum(r["kiem_lang_gieng_cung_nhom"] for r in R),
                          kiem_lech_kc_lon_nhat_km=max(r["kiem_lech_kc_lon_nhat_km"] for r in R), kiem_so_lag_khac_vet_can=sum(r["kiem_so_lag_khac_vet_can"] for r in R),
                          kiem_so_mau_co_khoang_cach_bang_nhau_o_bien=sum(r["kiem_so_mau_co_khoang_cach_bang_nhau_o_bien"] for r in R),
                          kiem_so_lag_khac_khi_bang_nhau=sum(r["kiem_so_lag_khac_khi_bang_nhau"] for r in R),
                          kho_giao_don_vi_kiem_tra=sum(r["kho_giao_don_vi_kiem_tra"] for r in R), n_kho=int(np.median([r["n_kho"] for r in R])),
                          n_lay_min=min(r["n_lay_min"] for r in R)))
        x = mo_ta[-1]
        log(f"  mô tả: có giá trị {x['ty_le_co_gia_tri_hoc']:.1%} hàng học, {x['ty_le_co_gia_tri_kt']:.1%} hàng kiểm tra; trung vị lag_kc học {x['trung_vi_kc_hoc']:.2f} km, "
            f"kiểm tra {x['trung_vi_kc_kt']:.2f} km; kho ~{x['n_kho']} đơn vị/fold; láng giềng lấy ít nhất {x['n_lay_min']}")
        log(f"  kiểm rò rỉ: {x['kiem_so_mau']} (đơn vị, nhóm) học mẫu → {x['kiem_lang_gieng_cung_nhom']} láng giềng cùng nhóm loại trừ; đơn vị kiểm tra trong kho "
            f"{x['kho_giao_don_vi_kiem_tra']}; vét cạn: lệch kc lớn nhất {x['kiem_lech_kc_lon_nhat_km']:.1e} km, {x['kiem_so_lag_khac_vet_can']} lag khác ở mẫu không có khoảng cách bằng nhau ở biên "
            f"(phải 0); mẫu có khoảng cách bằng nhau ở biên: {x['kiem_so_mau_co_khoang_cach_bang_nhau_o_bien']}, trong đó lag khác {x['kiem_so_lag_khac_khi_bang_nhau']} "
            f"(chọn đơn vị ngang khoảng cách là tùy ý)")
        ghi_csv(pd.DataFrame(mo_ta), f_mt)
    except Exception:
        so_loi += 1; log(f"LỖI mô tả {tp} {ten_kb}:\n" + traceback.format_exc())
    for m in can:
        k = f"{tp}_{kb}_{m}_{p3(p)}"; f = OO + k + ".parquet"
        try:
            cho_ram(log); ts = time.time(); pr = np.full(len(b), np.nan)
            for fo, trk, te in FO:
                Xtr, Xte = b.iloc[trk][K5], b.iloc[te][K5]
                if fo not in LOCC:
                    LOCC[fo] = loc(trk, te, grp_in)
                Ltr, Lte = LOCC[fo]; Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
                if m in ("J1", "J2"):
                    if m == "J1":
                        v, cot = y, "lag_y"
                    else:
                        r = du_l0(b[L0], y, trk, grp_in, PARAMS, OO + f"{tp}_{kb}_{p3(p)}_du_L0_f{fo}.parquet", log=log, khoa=b.id.values)
                        v = np.full(len(b), np.nan); v[trk] = r; cot = "lag_du"
                    Lt, Ct, Le, Ce, _ = lag(K, trk, te, v)
                    Xtr = Xtr.join(pd.DataFrame({cot: Lt, "lag_kc": Ct}, index=b.index[trk]))
                    Xte = Xte.join(pd.DataFrame({cot: Le, "lag_kc": Ce}, index=b.index[te]))
                pr[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, y[trk]).predict(Xte)
            assert THU or np.isfinite(pr).all()
            ghi_pq(pd.DataFrame({"id": b.id.values, "y": y, "pred": pr}), f)
            mm = np.isfinite(pr); cs = D.chi_so(y[mm], pr[mm])
            log(f"  {k}: R² {cs['R2']:.4f}, MdAPE {cs['MdAPE']:.2f}% ({Xtr.shape[1]} cột; {time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s; "
                f"RAM trống {psutil.virtual_memory().available / 1e9:.1f} GB)")
        except Exception:
            so_loi += 1; log(f"LỖI {k}:\n" + traceback.format_exc())
    del LOCC; gc.collect()
log(f"j2_kiem_chung {tp} xong: {so_loi} ô lỗi ({time.time() - t0:.0f} s)")
sys.exit(1 if so_loi else 0)

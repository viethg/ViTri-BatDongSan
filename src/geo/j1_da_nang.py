# geo_j phần 1 — khai phá Đà Nẵng: L3 + giá lân cận qua ranh (J1: ln giá/m²; J2: phần dư L0 OOF lồng) ở S2, S3 2%, S3 10%, S1.
# Giao việc docs/giao_viec/20261206_geo_j.md; ước đoán + luật đọc: decision_log.md điểm 456. Chỉ phần CV.
# Chạy: python src/geo/j1_da_nang.py   (GEO_THU=1: chạy thử 1 fold mẫu nhỏ, 30 cây, ra results/geo/j_thu/)
# Đầu ra: results/geo/j1_kiem_tuong_duong.json, j1_mo_ta.csv, j1_bang.csv, j1_hieu.csv, j1_chon.json; OOF results/geo/j_oof/.
import sys, os, time, json, traceback
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from j_lib import *
import j_lib as J

ha_uu_tien()
log = Log(KQ / "j_log.txt")
log(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | j1_da_nang | thử={THU} | pid {os.getpid()} | git {git_commit()} =====")
D = Du(sat=False)
b = D.b
KHO = {sch: Kho(b.unit_cv.values, b[NHOM_KB[sch]].values, b.x.values, b.y_utm.values, D.cv) for sch in ("don_vi", "phuong")}
for sch, K in KHO.items():
    log(f"  kho ({NHOM_KB[sch]}): {K.mo_ta}")
TEN = {"L3": "L3 (nền)", "J1": "L3 + giá lân cận (ln giá/m²)", "J2": "L3 + giá lân cận (phần dư L0)"}


def kho(kb):
    return KHO[KB[kb]["scheme"]]


def h_J1(D, kb, f, tr, te):
    Lt, Ct, Le, Ce, _ = lag(kho(kb), tr, te, D.y)
    return (pd.DataFrame({"lag_y": Lt, "lag_kc": Ct}, index=D.b.index[tr]), pd.DataFrame({"lag_y": Le, "lag_kc": Ce}, index=D.b.index[te]))


def h_J2(D, kb, f, tr, te):
    g = D.b[NHOM_KB[KB[kb]["scheme"]]].values
    r = du_l0(D.b[L0], D.y, tr, g, PARAMS, OOF / f"j_du_L0__{kb}__f{f}.parquet", log=log, khoa=D.b.scope_row.values)
    v = np.full(len(D.b), np.nan); v[tr] = r
    Lt, Ct, Le, Ce, _ = lag(kho(kb), tr, te, v)
    return (pd.DataFrame({"lag_du": Lt, "lag_kc": Ct}, index=D.b.index[tr]), pd.DataFrame({"lag_du": Le, "lag_kc": Ce}, index=D.b.index[te]))


# ---------- 1. kiểm tương đương: L3 fold đầu của S2 bằng code mới so với OOF cũ ----------
f_kt = KQ / "j1_kiem_tuong_duong.json"
if f_kt.exists():
    kt = json.load(open(f_kt, encoding="utf-8")); log(f"Kiểm tương đương (đã có): {kt}")
else:
    import lightgbm as lgb
    cho_ram(log); t0 = time.time()
    f, tr, te = D.folds("S2")[0]
    Xtr, Xte = b.iloc[tr][L3], b.iloc[te][L3]
    Ltr, Lte = D.loc("S2", f, tr, te); Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
    p = lgb.LGBMRegressor(**PARAMS).fit(Xtr, D.y[tr]).predict(Xte)
    cu = pd.read_parquet(ROOT / "results/geo/a_oof/a0_L3__S2.parquet").set_index("scope_row").loc[b.scope_row.values[te]]
    lech = float(np.abs(cu.pred.values - p).max())
    kt = dict(kich_ban="S2", fold=int(f), so_hang_kiem_tra=int(len(te)), so_cot=int(Xtr.shape[1]), lech_lon_nhat=lech, nguong=1e-6,
              dat=bool(lech <= 1e-6), n_jobs=PARAMS["n_jobs"], thu=THU, giay=round(time.time() - t0))
    ghi_json(kt, f_kt)
    log(f"Kiểm tương đương L3 (S2, fold {f}, {len(te):,} hàng kiểm tra, {Xtr.shape[1]} cột): lệch dự báo lớn nhất {lech:.2e} → "
        f"{'dùng OOF cũ a0_L3 làm nền' if kt['dat'] else 'LỆCH > 1e-6: chạy lại L3 đủ 5 fold cho mọi kịch bản, dùng bản chạy lại làm nền'} ({kt['giay']} giây)")
NEN_CU = kt["dat"]


def nen(kb):
    if NEN_CU:
        d = pd.read_parquet(ROOT / f"results/geo/a_oof/a0_L3__{kb}.parquet"); assert (d.scope_row.values == D.bcv.scope_row.values).all()
        return d.pred.values
    return chay(D, kb, "j_L3", L3, True, log=log, ghi_chu="geo_j: chạy lại nền L3 (lệch kiểm tương đương > 1e-6)")


# ---------- 2. mô tả đặc trưng + kiểm rò rỉ (rẻ: chỉ KDTree) ----------
def mo_ta(kb):
    rows, kt_tr, kt_te = [], [], []
    for f, tr, te in D.folds(kb):
        Lt, Ct, Le, Ce, cd = lag(kho(kb), tr, te, D.y, kiem=200)
        rows.append(dict(kich_ban=kb, fold=int(f), n_hoc=len(tr), n_kt=len(te), trung_vi_kc_hoc=float(np.nanmedian(Ct)),
                         trung_vi_kc_kt=float(np.nanmedian(Ce)), **cd))
        kt_tr.append(Ct); kt_te.append(Ce)
        assert cd["kiem_lang_gieng_cung_nhom"] == 0, "rò rỉ: láng giềng cùng nhóm loại trừ"
        assert cd["kho_giao_don_vi_kiem_tra"] == 0, "rò rỉ: đơn vị của hàng kiểm tra có trong kho"
    ct, ce = np.concatenate(kt_tr), np.concatenate(kt_te)
    rows.append(dict(kich_ban=kb, fold="tong", n_hoc=len(ct), n_kt=len(ce), trung_vi_kc_hoc=float(np.nanmedian(ct)), trung_vi_kc_kt=float(np.nanmedian(ce)),
                     ty_le_co_gia_tri_hoc=float(np.isfinite(ct).mean()), ty_le_co_gia_tri_kt=float(np.isfinite(ce).mean()),
                     kiem_lang_gieng_cung_nhom=int(sum(r["kiem_lang_gieng_cung_nhom"] for r in rows)),
                     kiem_so_mau=int(sum(r["kiem_so_mau"] for r in rows)), kiem_lech_kc_lon_nhat_km=max(r["kiem_lech_kc_lon_nhat_km"] for r in rows),
                     kiem_so_lag_khac_vet_can=int(sum(r["kiem_so_lag_khac_vet_can"] for r in rows)),
                     kiem_so_mau_co_khoang_cach_bang_nhau_o_bien=int(sum(r["kiem_so_mau_co_khoang_cach_bang_nhau_o_bien"] for r in rows)),
                     kiem_so_lag_khac_khi_bang_nhau=int(sum(r["kiem_so_lag_khac_khi_bang_nhau"] for r in rows)),
                     kho_giao_don_vi_kiem_tra=int(sum(r["kho_giao_don_vi_kiem_tra"] for r in rows)),
                     n_kho=int(np.median([r["n_kho"] for r in rows])), n_lay_min=min(r["n_lay_min"] for r in rows)))
    x = rows[-1]
    log(f"  mô tả {kb}: có giá trị {x['ty_le_co_gia_tri_hoc']:.1%} hàng học, {x['ty_le_co_gia_tri_kt']:.1%} hàng kiểm tra; trung vị lag_kc học {x['trung_vi_kc_hoc']:.2f} km, "
        f"kiểm tra {x['trung_vi_kc_kt']:.2f} km; kho ~{x['n_kho']} đơn vị/fold; láng giềng lấy ít nhất {x['n_lay_min']}")
    log(f"  kiểm rò rỉ {kb}: {x['kiem_so_mau']} (đơn vị, nhóm) học mẫu → {x['kiem_lang_gieng_cung_nhom']} láng giềng cùng nhóm loại trừ; "
        f"đơn vị kiểm tra trong kho {x['kho_giao_don_vi_kiem_tra']}; vét cạn: lệch kc lớn nhất {x['kiem_lech_kc_lon_nhat_km']:.1e} km, "
        f"{x['kiem_so_lag_khac_vet_can']} lag khác ở mẫu không có khoảng cách bằng nhau ở biên (phải 0); mẫu có khoảng cách bằng nhau ở biên: {x['kiem_so_mau_co_khoang_cach_bang_nhau_o_bien']}, trong đó lag khác {x['kiem_so_lag_khac_khi_bang_nhau']} (chọn đơn vị ngang khoảng cách là tùy ý)")
    return rows


# ---------- 3. mô hình + đánh giá theo kịch bản ----------
f_mt = KQ / "j1_mo_ta.csv"
MT = pd.read_csv(f_mt, encoding="utf-8-sig") if f_mt.exists() else pd.DataFrame()
f_bang, f_hieu = KQ / "j1_bang.csv", KQ / "j1_hieu.csv"
BANG, HIEU, so_loi = {}, {}, 0
for kb in THU_TU_KB:
    log(f"\n--- {KB[kb]['ten']} ---"); t0 = time.time()
    try:
        if MT.empty or kb not in set(MT.kich_ban.astype(str)):
            MT = pd.concat([MT, pd.DataFrame(mo_ta(kb))], ignore_index=True); ghi_csv(MT, f_mt)
        P = {"L3": nen(kb)}
        P["J1"] = chay(D, kb, "j1_J1", L3, True, them=[h_J1], log=log, ghi_chu="geo_j J1 = L3 + lag_y + lag_kc (10 đơn vị gần nhất, loại nhóm loại trừ)")
        P["J2"] = chay(D, kb, "j1_J2", L3, True, them=[h_J2], log=log, ghi_chu="geo_j J2 = L3 + lag_du + lag_kc (phần dư L0 OOF lồng)")
        mm = np.all([np.isfinite(v) for v in P.values()], axis=0)
        M, H = danh_gia(D.yc[mm], D.cum(kb)[mm], {k: v[mm] for k, v in P.items()}, [("J1", "L3"), ("J2", "L3")])
        M.insert(0, "kich_ban", kb); H.insert(0, "kich_ban", kb); M["n"] = int(mm.sum()); M["mo_ta"] = M.mo_hinh.map(TEN)
        BANG[kb], HIEU[kb] = M, H
        for x in M.itertuples():
            log(f"  {x.mo_hinh}: R² {x.R2:.4f} [{x.R2_lo:.4f}; {x.R2_hi:.4f}] | MdAPE {x.MdAPE:.2f}% [{x.MdAPE_lo:.2f}; {x.MdAPE_hi:.2f}] | PPE10 {x.PPE10:.1f}%")
        for x in H.itertuples():
            log(f"  {x.so_sanh}: ΔMdAPE {x.dMdAPE:+.2f} [{x.dMdAPE_lo:+.2f}; {x.dMdAPE_hi:+.2f}] điểm % (p {x.p_MdAPE:.3g}) | ΔR² {x.dR2:+.4f} "
                f"[{x.dR2_lo:+.4f}; {x.dR2_hi:+.4f}] | ΔPPE10 {x.dPPE10:+.2f} [{x.dPPE10_lo:+.2f}; {x.dPPE10_hi:+.2f}]")
        ghi_csv(pd.concat(BANG.values()), f_bang); ghi_csv(pd.concat(HIEU.values()), f_hieu)
        log(f"  ({time.time() - t0:.0f} giây)")
    except Exception:
        so_loi += 1; log(f"LỖI kịch bản {kb}:\n" + traceback.format_exc())

# ---------- 4. Holm 8 phép, "đạt", chọn biến thể (luật điểm 456) ----------
if HIEU:
    H = pd.concat(HIEU.values(), ignore_index=True)
    H["so_phep_holm"] = len(H); H["p_MdAPE_holm"] = holm(H.p_MdAPE.values)
    H["dat"] = [dat(r) for _, r in H.iterrows()]
    H["dat_chua_holm"] = (H.dMdAPE < 0) & (H.dR2 > 0) & (H.dMdAPE_hi < 0) & (H.dR2_lo > 0)
    ghi_csv(H, f_hieu)
    log("\n=== Holm trên " + f"{len(H)} phép (p của Δ MdAPE) ===")
    for x in H.itertuples():
        log(f"  {x.kich_ban:6s} {x.so_sanh}: ΔMdAPE {x.dMdAPE:+.2f} [{x.dMdAPE_lo:+.2f}; {x.dMdAPE_hi:+.2f}] p Holm {x.p_MdAPE_holm:.3g} | "
            f"ΔR² {x.dR2:+.4f} [{x.dR2_lo:+.4f}; {x.dR2_hi:+.4f}] → {'ĐẠT' if x.dat else 'không đạt'}")
    chon = {"so_phep": int(len(H)), "kich_ban_co": sorted(HIEU), "thu": THU}
    if len(H) < 8:
        chon["ghi_chu_thieu"] = f"chỉ có {len(H)}/8 phép (kịch bản lỗi hoặc chạy thử); Holm tính trên số phép có"
    dat_kb = {kb: {r.a: bool(r.dat) for r in H[H.kich_ban == kb].itertuples()} for kb in HIEU}
    chon["dat"] = dat_kb
    if "S2" in HIEU:
        h2 = H[H.kich_ban == "S2"].set_index("a")
        d1, d2 = float(h2.loc["J1", "dMdAPE"]), float(h2.loc["J2", "dMdAPE"])
        chon["S2_dMdAPE"] = {"J1": d1, "J2": d2}
        if abs(d1 - d2) < 0.1:
            chon["chon"] = "J1"; chon["ly_do_chon"] = f"ở S2 hai biến thể cách nhau {abs(d1 - d2):.3f} < 0,1 điểm % → J1 (luật điểm 456)"
        else:
            chon["chon"] = "J1" if d1 < d2 else "J2"
            chon["ly_do_chon"] = f"ở S2 Δ MdAPE J1 {d1:+.3f}, J2 {d2:+.3f} điểm %; cách nhau {abs(d1 - d2):.3f} ≥ 0,1 → chọn biến thể nhỏ hơn: {chon['chon']}"
        co_dat = [(kb, a) for kb in ("S2", "S3_02") if kb in dat_kb for a, v in dat_kb[kb].items() if v]
        chon["chay_phan_2"] = bool(co_dat)
        chon["ly_do_phan_2"] = (f"có biến thể đạt ở S2 hoặc S3 2%: {co_dat} → chạy kiểm chứng với biến thể đã chọn" if co_dat else
                                "ở cả S2 và S3 2% không biến thể nào đạt (Δ MdAPE < 0, ΔR² > 0, hai KTC không chứa 0, Holm) → KHÔNG chạy phần 2")
        if "S3_02" not in HIEU and not co_dat:
            chon["chay_phan_2"] = False; chon["ly_do_phan_2"] += " (thiếu S3 2% do lỗi — thận trọng: không chạy)"
    else:
        chon.update(chon=None, chay_phan_2=False, ly_do_phan_2="thiếu S2 (lỗi) → không áp được luật chọn → không chạy phần 2 (thận trọng)")
    ghi_json(chon, KQ / "j1_chon.json")
    log(f"Chọn: {chon.get('chon')} — {chon.get('ly_do_chon', '')}; phần 2: {chon['chay_phan_2']} — {chon['ly_do_phan_2']}")
log(f"j1_da_nang xong: {so_loi} kịch bản lỗi")
sys.exit(1 if so_loi else 0)

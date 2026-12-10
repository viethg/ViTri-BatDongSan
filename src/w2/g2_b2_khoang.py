# Thế hệ 2, B2: độ khó đo cái gì. Đặc tả: docs/w2/specs/B2_do_kho.md (mục 2, 3, 4). Quy ước: docs/w2/specs/00_quy_uoc_chung.md. Quy trình gốc: docs/w2/specs/B1_khoang_du_doan.md.
# KHÔNG học lại v6. Sai số trong và giá đoán lấy từ file B1 đã lưu (results/w2/oof_g2/b1_sai_so_trong.parquet, OOF v6 s42).
#   Bước 0 (cổng): dựng lại U2 bằng code này; s_U2 và L, U của U2 ở hai mức phải khớp results/w2/oof_g2/b1_khoang.parquet, lệch < 1e-9. Không khớp thì dừng.
#   Phần 1: U3 = Z1 + Z2 + 53 cột OSM; U4 = U3 + 55 cột ảnh. Cùng quy trình B1 bước 3–4. Luật K1–K4.
# Vì sao không import code B1: src/w2/g2_b1_khoang.py là script chạy thẳng (import sẽ chạy lại và ghi đè kết quả B1). Phần dựng đầu vào Z1/Z2, mô hình độ khó,
#   hiệu chuẩn và chỉ số dưới đây làm đúng từng bước của B1 (cùng thứ tự cột, kiểu dữ liệu, tham số); hàm thuần lấy từ src/w2/g2_b1_lib.py bằng import.
#   Việc khớp tới 1e-9 ở bước 0 là bằng chứng hai bản làm cùng một việc.
# Z2 giữ NGUYÊN như B1 (gồm giới hạn đã biết: khoảng cách tới dữ liệu giá gần nhất của tin học không quy đổi theo cỡ tập tham chiếu); quyết định giữ: decision_log.md điểm 56.
# Chạy từ thư mục dự án:
#   python src/w2/g2_b2_khoang.py --kiem     phép thử nhanh (tên cột dễ hiểu đủ cho mọi cột, danh sách cột không trùng/không cấm); không đụng dữ liệu
#   python src/w2/g2_b2_khoang.py            bước 0 + phần 1 (U2 tái lập, U3, U4)
# Đầu ra: results/w2/oof_g2/b2_khoang.parquet; results/w2/g2_b2_{phan_vi,do_phu,so_cap,do_phu_nhom,tu_dinh_gia,quan_trong,luat}.csv; nhật ký results/w2/log_g2_b2_khoang.txt
import sys, re, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd

from features import OSM_P1, SAT_P1
from g2_b1_lib import (Log, vn, so, pct, phan_vi, chi_so, winkler, do_rong_pct, ape, ma_tran_bs, bs_tb, bs_trung_vi, ci, tu_dinh_gia, bs_tu_dinh_gia,
                       so_o_trong, dem_lan_dang, mat_do, MUC, Z1, Z2, COT_CAM, DK_PARAMS, TI_LE_TU_DINH_GIA)

COL = "fold_don_vi_s42"
TEN_BT = {"U2": "Theo nhóm đường, thêm mật độ dữ liệu giá xung quanh", "U3": "… thêm nội dung OSM", "U4": "… thêm ảnh vệ tinh"}

# ---------------------------------------------------------------------------------------------------------------
# Cột đầu vào của từng biến thể (thứ tự cột giống hệt B1 cho U2: Z1 + Z2)
# ---------------------------------------------------------------------------------------------------------------
OSM_THEM = [c for c in OSM_P1 if c not in Z1 + Z2]              # "chieu_dai_don_vi_m" có ở cả Z2 và OSM_P1: chỉ giữ một
COT = {"U2": Z1 + Z2, "U3": Z1 + Z2 + OSM_THEM, "U4": Z1 + Z2 + OSM_THEM + SAT_P1}
for _v, _c in COT.items():
    assert len(_c) == len(set(_c)), f"{_v}: trùng tên cột"
    assert not set(_c) & set(COT_CAM), f"{_v}: chứa cột tính từ giá của chính tin"
assert len(OSM_THEM) == len(OSM_P1) - 1 == 52 and len(SAT_P1) == 55 and len(COT["U4"]) == len(Z1 + Z2) + 52 + 55

# ---------------------------------------------------------------------------------------------------------------
# Tên dễ hiểu của cột (cho bảng độ quan trọng); thiếu tên cho cột nào thì phép thử --kiem hỏng
# ---------------------------------------------------------------------------------------------------------------
_NHOM_TIEN_ICH = {"giao_duc": "cơ sở giáo dục", "y_te": "cơ sở y tế", "cho_sieu_thi": "chợ/siêu thị", "an_uong": "điểm ăn uống", "tai_chinh": "điểm tài chính",
                   "du_lich": "điểm du lịch", "giai_tri": "điểm giải trí", "ton_giao": "cơ sở tôn giáo", "cua_hang": "cửa hàng"}
_DICH_DEN = {"truong": "trường học", "benh_vien": "bệnh viện", "cho": "chợ", "bien": "biển", "song": "sông", "mat_nuoc": "mặt nước", "bai_tam": "bãi tắm",
             "san_bay": "sân bay", "trung_tam": "trung tâm thành phố"}
_LOAI_DAT = {"dan_cu": "dân cư", "thuong_mai": "thương mại", "cong_nghiep": "công nghiệp", "xanh": "cây xanh/nông nghiệp"}
_ANH = {"ndvi": "chỉ số thực vật (NDVI)", "ndbi": "chỉ số xây dựng (NDBI)", "mndwi": "chỉ số mặt nước (MNDWI)", "do_sang": "độ sáng",
        "ti_le_xay_dung": "tỉ lệ đất xây dựng", "ti_le_nuoc": "tỉ lệ mặt nước"}
TEN_TINH = {
    "loai": "Loại hình", "la_dat": "Là đất (0/1)", "ln_area": "Diện tích (ln m²)", "gia_doan": "Giá đoán (ln giá/m²)", "so_o_trong": "Số ô trống trong thông tin của tin rao",
    "nhieu_so_m2": "Cờ: tin có nhiều số kiểu m²", "nghi_duong_rong": "Cờ: nghi độ rộng đường ghi sai", "mat_tien_goc_sau_lt3": "Cờ: mặt tiền gốc ghi nhỏ hơn 3 m (nghi chiều sâu)",
    "so_lan_dang": "Số lần đăng theo mô tả",
    "n_300m": "Số tin có giá trong 300 m", "n_1km": "Số tin có giá trong 1 km", "kc_gan_nhat_m": "Khoảng cách tới tin có giá gần nhất (m)",
    "do_phan_tan_1km": "Độ phân tán giá của các tin trong 1 km", "n_cung_phuong": "Số tin có giá cùng phường", "xy_muc_phuong": "Chỉ biết phường, không biết đường (0/1)",
    "chieu_dai_don_vi_m": "Độ dài đoạn đường của đơn vị (m)",
    "n_poi_500m": "Tổng số tiện ích trong 500 m", "n_cong_trinh_250m": "Số công trình trong 250 m", "n_cong_trinh_500m": "Số công trình trong 500 m",
    "ti_le_phu_cong_trinh_250m": "Tỉ lệ diện tích phủ công trình trong 250 m", "ti_le_phu_cong_trinh_500m": "Tỉ lệ diện tích phủ công trình trong 500 m",
    "dt_cong_trinh_tv_500m": "Diện tích công trình trung vị trong 500 m", "dai_duong_250m_km": "Chiều dài đường trong 250 m (km)", "dai_duong_500m_km": "Chiều dài đường trong 500 m (km)",
    "ti_le_phu_cong_trinh_250m_dolech": "Độ biến thiên dọc đường của tỉ lệ phủ công trình (250 m)", "n_poi_500m_dolech": "Độ biến thiên dọc đường của số tiện ích (500 m)",
    "cap_duong": "Cấp đường chính của đơn vị (6 = quốc lộ … 1 = đường nhỏ)", "so_diem": "Số điểm lấy mẫu của đơn vị", "dt_phuong_km2": "Diện tích phường (km²)",
    "mat_do_dan_so": "Mật độ dân số của phường", "dac_trung_muc_phuong": "Đặc trưng OSM lấy ở mức phường (0/1)",
    "s2_ndvi_dolech_500m": "Độ biến thiên NDVI trong 500 m (ảnh vệ tinh)", "do_cao_m": "Độ cao (m)", "do_cao_tb_500m": "Độ cao trung bình trong 500 m (m)",
    "do_cao_so_voi_1500m": "Độ cao so với trung bình 1,5 km quanh đó (m)", "do_doc_tb_500m": "Độ dốc trung bình trong 500 m",
}


def ten_de_hieu(c):
    """Tên tiếng Việt dễ hiểu của một cột đầu vào của mô hình độ khó; KeyError nếu chưa có tên."""
    if c in TEN_TINH:
        return TEN_TINH[c]
    m = re.fullmatch(r"n_(\w+)_(500|1000)m", c)
    if m and m.group(1) in _NHOM_TIEN_ICH:
        return f"Số {_NHOM_TIEN_ICH[m.group(1)]} trong {m.group(2)} m"
    m = re.fullmatch(r"kc_(\w+?)_m(_min)?", c)
    if m and m.group(1) in _DICH_DEN:
        return (f"Khoảng cách gần nhất tới {_DICH_DEN[m.group(1)]} trong các điểm của đơn vị (m)" if m.group(2) else f"Khoảng cách tới {_DICH_DEN[m.group(1)]} (m)")
    m = re.fullmatch(r"ti_le_dat_(\w+)_500m", c)
    if m and m.group(1) in _LOAI_DAT:
        return f"Tỉ lệ đất {_LOAI_DAT[m.group(1)]} trong 500 m"
    m = re.fullmatch(r"s2_(\w+?)_(150|500|1500)m", c)
    if m and m.group(1) in _ANH:
        return f"Ảnh vệ tinh: {_ANH[m.group(1)]}, bán kính {m.group(2)} m"
    m = re.fullmatch(r"pc(\d\d)_tb", c)
    if m:
        return f"Ảnh vệ tinh: thành phần mô tả hình ảnh số {int(m.group(1)) + 1}"
    raise KeyError(c)


def giam_tuong_doi(w_moi, w_cu):
    """Mức giảm tương đối của điểm Winkler (dương = giảm): (w_cu − w_moi) / w_cu."""
    return (w_cu - w_moi) / w_cu


def kiem():
    ok_all = []

    def bao(ten, ok, ct=""):
        ok_all.append(bool(ok))
        print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {ten}{(': ' + ct) if ct else ''}", flush=True)

    thieu = []
    for c in COT["U4"]:
        try:
            ten_de_hieu(c)
        except KeyError:
            thieu.append(c)
    bao("Mọi cột của U4 đều có tên dễ hiểu", not thieu, f"{len(COT['U4'])} cột; thiếu {thieu}")
    ten = [ten_de_hieu(c) for c in COT["U4"]]
    bao("Tên dễ hiểu không trùng nhau", len(set(ten)) == len(ten), f"{len(set(ten))}/{len(ten)} tên khác nhau")
    bao("Không tên nào lộ tên biến nội bộ (có dấu gạch dưới)", not [t for t in ten if "_" in t], str([t for t in ten if "_" in t][:5]))
    bao("U2 = Z1 + Z2 đúng thứ tự B1 (16 cột); U3 thêm 52 cột OSM (bỏ cột trùng Z2); U4 thêm 55 cột ảnh",
        COT["U2"] == Z1 + Z2 and len(COT["U2"]) == 16 and len(COT["U3"]) == 16 + 52 and len(COT["U4"]) == 16 + 52 + 55, f"{len(COT['U2'])}, {len(COT['U3'])}, {len(COT['U4'])} cột")
    bao("Cột trùng Z2/OSM chỉ giữ một", [c for c in OSM_P1 if c in Z1 + Z2] == ["chieu_dai_don_vi_m"] and COT["U3"].count("chieu_dai_don_vi_m") == 1)
    bao("Mức giảm tương đối", abs(giam_tuong_doi(1.1, 1.2) - 1 / 12) < 1e-15)
    print(f"\nTổng: {sum(ok_all)}/{len(ok_all)} phép thử đạt.")
    return all(ok_all)


if __name__ == "__main__" and "--kiem" in sys.argv:
    sys.exit(0 if kiem() else 1)

# ---------------------------------------------------------------------------------------------------------------
# Chạy thật
# ---------------------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    import lightgbm as lgb
    from scipy.stats import spearmanr
    from pathlib import Path
    from eval_lib import load_p1, read_oof, save_oof
    from p1_lib import norm_text

    BIEN_THE = ["U2", "U3", "U4"]
    T_BD = time.time()
    say = Log("results/w2/log_g2_b2_khoang.txt")
    say("B2, bước 0 và phần 1: U2 tái lập, U3 (thêm OSM), U4 (thêm ảnh vệ tinh). Không học lại v6.")

    # ---------- dữ liệu: chỉ phần CV ----------
    b_all = load_p1(with_osm=True, with_sat=True)
    cv = b_all[b_all.tap == "cv"].reset_index(drop=True)
    assert len(cv) == 43187 and (cv.tap == "cv").all()
    del b_all
    assert set(OSM_THEM + SAT_P1) <= set(cv.columns), "thiếu cột OSM/ảnh"
    y = cv.y.values
    fold = cv[COL].values
    pos_of = pd.Series(np.arange(len(cv)), index=cv.scope_row.values)


    def oof(col):
        d = read_oof(f"results/w2/oof_p1/v6__{col}.parquet").set_index("scope_row").loc[cv.scope_row]
        assert np.allclose(d.y.values, y) and d.pred.notna().all(), col
        return d.pred.values


    yhat = oof(COL)                       # giá đoán của tin kiểm tra (OOF đã lưu của v6)
    S = read_oof("results/w2/oof_g2/b1_sai_so_trong.parquet")
    S["pos"] = pos_of.loc[S.scope_row.values].values
    assert (fold[S.pos.values] != S.fold_ngoai.values).all() and not S.duplicated(["fold_ngoai", "scope_row"]).any()
    for k in range(5):
        assert (S.fold_ngoai == k).sum() == (fold != k).sum()
    B1 = read_oof("results/w2/oof_g2/b1_khoang.parquet")
    assert (B1.scope_row.values == cv.scope_row.values).all()
    say(f"Phần CV {so(len(cv))} tin; sai số trong của B1: {so(len(S))} dòng; cột đầu vào: U2 {len(COT['U2'])}, U3 {len(COT['U3'])}, U4 {len(COT['U4'])}")

    # ====================== Đầu vào Z1, Z2 (làm đúng như B1 bước 2) ======================
    t = time.time()
    G = pd.read_parquet("results/w2/dup_groups_p1.parquet")
    G = G[G.raw_row_giu.isin(cv.raw_row)].copy()
    assert set(G.raw_row_giu) == set(cv.raw_row)
    assert (G.groupby("nhom").raw_row_giu.nunique() == 1).all() and (G.groupby("raw_row_giu").nhom.nunique() == 1).all()
    desc = pd.read_parquet("data/raw/danang_raw.parquet", columns=["description"]).description
    assert isinstance(desc.index, pd.RangeIndex)
    G["nd"] = desc.loc[G.raw_row.values].map(norm_text).values
    del desc
    giu = G[G.raw_row == G.raw_row_giu]
    assert len(giu) == len(cv) and giu.raw_row.is_unique
    lan_dang = dem_lan_dang(G.raw_row_giu.values, G.nd.values, dict(zip(giu.raw_row, giu.nd)))
    cv["so_lan_dang"] = cv.raw_row.map(lan_dang).values
    assert (cv.so_lan_dang >= 1).all()
    cv["so_o_trong"] = so_o_trong(cv)
    cv["loai"] = pd.Categorical(cv.loai, categories=sorted(cv.loai.unique()))
    CO_DINH = ["loai", "la_dat", "ln_area", "so_o_trong", "nhieu_so_m2", "nghi_duong_rong", "mat_tien_goc_sau_lt3", "so_lan_dang"]
    assert set(CO_DINH) | {"gia_doan"} == set(Z1)
    xy = cv[["x", "y_utm"]].values
    flag = cv.xy_muc_phuong.values
    phuong = cv.phuong.values


    def z2(q, R, he_so):
        z = mat_do(xy[q], flag[q], phuong[q], xy[R], flag[R], phuong[R], y[R], he_so)
        z["xy_muc_phuong"] = flag[q]
        z["chieu_dai_don_vi_m"] = cv.chieu_dai_don_vi_m.values[q]
        return z[Z2]


    def bang_dau_vao(pos, gia_doan, z):
        X = cv.iloc[pos][CO_DINH].reset_index(drop=True)
        X["gia_doan"] = gia_doan
        X = pd.concat([X, z.reset_index(drop=True)], axis=1)
        return pd.concat([X, cv.iloc[pos][OSM_THEM + SAT_P1].reset_index(drop=True)], axis=1)       # cột OSM, ảnh của đơn vị; không dùng giá


    DV = {}
    for k in range(5):
        H = S[S.fold_ngoai == k].sort_values("pos").reset_index(drop=True)
        Tk = H.pos.values
        Kk = np.flatnonzero(fold == k)
        assert not set(Tk) & set(Kk)
        zs = []
        for j in sorted(H.fold_trong_nhom.unique()):
            m = (H.fold_trong_nhom == j).values
            R = Tk[~m]                                                   # tập tham chiếu: T_k trừ fold j (như B1)
            assert not set(cv.nhom_don_vi.values[R]) & set(cv.nhom_don_vi.values[Tk[m]])
            zj = z2(Tk[m], R, len(Tk) / len(R))
            zj.index = np.flatnonzero(m)
            zs.append(zj)
        DV[k] = dict(H=H, Kk=Kk, X_hoc=bang_dau_vao(Tk, H.yhat_nhom.values, pd.concat(zs).sort_index()), X_kiem=bang_dau_vao(Kk, yhat[Kk], z2(Kk, Tk, 1.0)))
    say(f"Đầu vào Z1, Z2 + OSM + ảnh dựng xong trong {vn(time.time() - t, 1)} giây")

    # ====================== Mô hình độ khó và hiệu chuẩn (như B1 bước 3) ======================
    L = {}; U = {}; Q = []
    s_out = {v: np.full(len(cv), np.nan) for v in BIEN_THE}
    quan_trong = None


    def hieu_chuan(v, k, e, s_kiem, Kk, extra=None):
        for muc, alpha in MUC.items():
            ql, qh = phan_vi(e, alpha)
            L.setdefault((v, muc), np.full(len(cv), np.nan))[Kk] = yhat[Kk] + ql * s_kiem
            U.setdefault((v, muc), np.full(len(cv), np.nan))[Kk] = yhat[Kk] + qh * s_kiem
            Q.append(dict(fold_ngoai=k, bien_the=v, muc=muc, q_duoi=ql, q_tren=qh, n_hieu_chuan=len(e), **(extra or {})))


    for v in BIEN_THE:
        cols = COT[v]
        assert not set(cols) & set(COT_CAM)
        for k in range(5):
            t = time.time()
            H, Kk, Xh, Xk = DV[k]["H"], DV[k]["Kk"], DV[k]["X_hoc"][cols], DV[k]["X_kiem"][cols]
            r = H.r_nhom.values.astype(float)
            c_chan = np.percentile(np.abs(r), 99)
            a = np.minimum(np.abs(r), c_chan)
            s_cheo = np.full(len(H), np.nan)
            for j in sorted(H.fold_trong_nhom.unique()):
                m = (H.fold_trong_nhom == j).values
                s_cheo[m] = lgb.LGBMRegressor(**DK_PARAMS).fit(Xh[~m], a[~m]).predict(Xh[m])
            assert not np.isnan(s_cheo).any()
            mdl = lgb.LGBMRegressor(**DK_PARAMS).fit(Xh, a)
            s_k = mdl.predict(Xk)
            san = np.percentile(s_cheo, 1)
            assert san > 0
            s_cheo, s_k = np.maximum(s_cheo, san), np.maximum(s_k, san)
            s_out[v][Kk] = s_k
            hieu_chuan(v, k, r / s_cheo, s_k, Kk, dict(chan_tren_muc_tieu=c_chan, chan_duoi_s=san))
            if v == "U3" and k == 0:
                g_ = mdl.booster_.feature_importance(importance_type="gain")
                quan_trong = pd.DataFrame({"cot": mdl.booster_.feature_name(), "gain": g_})
            say(f"   {v}, fold ngoài {k}: c = {vn(c_chan)}, chặn dưới s = {vn(san)}, tin kiểm tra bị chặn {so((s_k == san).sum())}; "
                f"Spearman(s_chéo, |r_nhom|) tin học {vn(spearmanr(s_cheo, np.abs(r))[0], 3)}; {vn(time.time() - t, 1)} giây")
    for key in L:
        assert not np.isnan(L[key]).any() and not np.isnan(U[key]).any() and (L[key] <= U[key]).all(), key
    PV = pd.DataFrame(Q)
    PV.to_csv("results/w2/g2_b2_phan_vi.csv", index=False, encoding="utf-8-sig")

    # ====================== BƯỚC 0: cổng tái lập U2 ======================
    say("\n===== Bước 0: tái lập U2 so với results/w2/oof_g2/b1_khoang.parquet =====")
    say("   (B1 lưu số thực 32 bit; ép số của B2 về 32 bit rồi so. Số thực 64 bit của B2 lệch số đã lưu khoảng 1e-7 chỉ vì làm tròn khi lưu.)")
    lech = {}
    for ten_, mine, theirs in [("s_U2", s_out["U2"], B1.s_U2.values)] + [(f"{lu}_U2_{m}", (L if lu == "L" else U)[("U2", m)], B1[f"{lu}_U2_{m}"].values)
                                                                      for m in MUC for lu in ("L", "U")]:
        lech[ten_] = float(np.abs(mine.astype("float32").astype(float) - theirs.astype(float)).max())
        say(f"   {ten_:<10} lệch tuyệt đối lớn nhất {lech[ten_]:.3e} (n {so(len(theirs))}); lệch nếu so thẳng số 64 bit {float(np.abs(mine - theirs.astype(float)).max()):.3e}")
    lech_max = max(lech.values())
    say(f"   Mức lệch lớn nhất của bước 0: {lech_max:.3e} (cổng: < 1e-9)")
    assert lech_max < 1e-9, "U2 của B2 không khớp B1: dừng, không chạy tiếp"
    say("   ĐẠT: U2 của B2 chính là U2 của B1.")

    # ====================== Chỉ số (như B1 bước 4) ======================
    say("\n===== Chỉ số trên 43.187 tin kiểm tra (gộp 5 fold ngoài) =====")
    g, W = ma_tran_bs(cv.nhom_don_vi.values)
    say(f"Bootstrap: {W.shape[0]} lần, lấy mẫu lại {so(W.shape[1])} nhóm đơn vị, seed 42; phân vị hiệu chuẩn giữ cố định")
    S_VAR = {v: s_out[v] for v in BIEN_THE}
    QF = {(r.bien_the, r.muc, r.fold_ngoai): (r.q_duoi, r.q_tren) for r in PV.itertuples()}


    def do_rong(v, muc):
        q = np.array([QF[(v, muc, f)] for f in fold])
        return do_rong_pct(q[:, 0], q[:, 1], S_VAR[v])


    BS, rows = {}, []
    for v in BIEN_THE:
        for muc, alpha in MUC.items():
            Lv, Uv = L[(v, muc)], U[(v, muc)]
            c = chi_so(y, Lv, Uv, alpha)
            dr = do_rong(v, muc)
            bs = dict(phu=bs_tb(((Lv <= y) & (y <= Uv)).astype(float), g, W), hut_duoi=bs_tb((y < Lv).astype(float), g, W), hut_tren=bs_tb((y > Uv).astype(float), g, W),
                      winkler=bs_tb(winkler(Lv, Uv, y, alpha), g, W), do_rong=bs_trung_vi(dr, g, W))
            BS[(v, muc)] = bs
            row = dict(bien_the=v, ten=TEN_BT[v], muc=muc, n=len(y), so_nhom_don_vi=W.shape[1], **c, do_rong_trung_vi_pct=float(np.median(dr)))
            for kk in bs:
                row[kk + "_lo"], row[kk + "_hi"] = ci(bs[kk])
            rows.append(row)
            say(f"{v} mức {muc}%: phủ {pct(c['phu'])} [{pct(row['phu_lo'])}; {pct(row['phu_hi'])}] | hụt dưới {pct(c['hut_duoi'])} [{pct(row['hut_duoi_lo'])}; {pct(row['hut_duoi_hi'])}] | "
                f"hụt trên {pct(c['hut_tren'])} [{pct(row['hut_tren_lo'])}; {pct(row['hut_tren_hi'])}] | độ rộng trung vị {vn(row['do_rong_trung_vi_pct'], 1)}% "
                f"[{vn(row['do_rong_lo'], 1)}; {vn(row['do_rong_hi'], 1)}] | Winkler {vn(c['winkler'])} [{vn(row['winkler_lo'])}; {vn(row['winkler_hi'])}]")
    DP = pd.DataFrame(rows)
    DP.to_csv("results/w2/g2_b2_do_phu.csv", index=False, encoding="utf-8-sig")
    w90 = lambda v: DP.query("bien_the == @v and muc == 90").winkler.item()
    phu_u2 = DP.query("bien_the == 'U2' and muc == 90").phu.item()
    say(f"   Đối chiếu B1: Winkler 90% của U2 tái lập {vn(w90('U2'), 4)} (B1: 1,1786); độ phủ {pct(phu_u2, 1)} (B1: 90,5%)")

    # so theo cặp
    say("\nSo theo cặp (cùng tin, cùng các lần lấy mẫu lại):")
    rows_sc = []
    for a_, b_ in [("U3", "U2"), ("U4", "U3"), ("U4", "U2")]:
        for muc in MUC:
            for kk in ["winkler", "phu"]:
                goc = DP.query("bien_the == @a_ and muc == @muc")[kk].item() - DP.query("bien_the == @b_ and muc == @muc")[kk].item()
                lo, hi = ci(BS[(a_, muc)][kk] - BS[(b_, muc)][kk])
                rows_sc.append(dict(so_sanh=f"{a_} − {b_}", muc=muc, chi_so=kk, hieu=goc, lo=lo, hi=hi))
                say(f"   {a_} − {b_}, mức {muc}%, {'điểm Winkler' if kk == 'winkler' else 'độ phủ (điểm %)'}: "
                    + (f"{vn(goc)} [{vn(lo)}; {vn(hi)}]" if kk == "winkler" else f"{vn(100 * goc, 2)} [{vn(100 * lo, 2)}; {vn(100 * hi, 2)}]"))
            wn, wo = DP.query("bien_the == @a_ and muc == @muc").winkler.item(), DP.query("bien_the == @b_ and muc == @muc").winkler.item()
            gt = giam_tuong_doi(wn, wo)
            lo, hi = ci(giam_tuong_doi(BS[(a_, muc)]["winkler"], BS[(b_, muc)]["winkler"]))
            rows_sc.append(dict(so_sanh=f"{a_} − {b_}", muc=muc, chi_so="giam_tuong_doi_winkler", hieu=gt, lo=lo, hi=hi))
            say(f"   {a_} so với {b_}, mức {muc}%: mức giảm tương đối của điểm Winkler {pct(gt, 2)} [{pct(lo, 2)}; {pct(hi, 2)}] (dương = giảm)")
            lo, hi = ci(BS[(a_, muc)]["do_rong"] / BS[(b_, muc)]["do_rong"] - 1)
            gr = DP.query("bien_the == @a_ and muc == @muc").do_rong_trung_vi_pct.item() / DP.query("bien_the == @b_ and muc == @muc").do_rong_trung_vi_pct.item() - 1
            rows_sc.append(dict(so_sanh=f"{a_} / {b_} − 1", muc=muc, chi_so="do_rong_trung_vi_tuong_doi", hieu=gr, lo=lo, hi=hi))
            say(f"   {a_} so với {b_}, mức {muc}%, độ rộng trung vị tương đối (mô tả): {pct(gr)} [{pct(lo)}; {pct(hi)}]")
    SC = pd.DataFrame(rows_sc)
    SC.to_csv("results/w2/g2_b2_so_cap.csv", index=False, encoding="utf-8-sig")

    # tương quan hạng và đường tự định giá
    say("\nTương quan hạng độ khó – sai số (tin kiểm tra) và đường tự định giá:")
    a_ape = ape(y, yhat)
    mdape_so = float(pd.read_csv("results/w2/registry.csv").query("bac == 'v6' and lan_chia == @COL").MdAPE_pct.iloc[0])
    rows_td, SP = [], {}
    for v in BIEN_THE:
        SP[v] = spearmanr(S_VAR[v], np.abs(y - yhat))[0]
        td = tu_dinh_gia(S_VAR[v], a_ape)
        bs = bs_tu_dinh_gia(S_VAR[v], a_ape, g, W)
        assert abs(td[-1] - mdape_so) < 0.05, f"MdAPE 100% số tin {td[-1]} lệch sổ kết quả {mdape_so}"
        say(f"   {v}: Spearman(s, |r|) {vn(SP[v], 3)} (n {so(len(y))}; theo fold: " + ", ".join(vn(spearmanr(S_VAR[v][fold == f], np.abs(y - yhat)[fold == f])[0], 3) for f in range(5)) + ")")
        for i, f in enumerate(TI_LE_TU_DINH_GIA):
            lo, hi = ci(bs[:, i])
            rows_td.append(dict(bien_the=v, ten=TEN_BT[v], ti_le_tin=f, n=int(np.floor(f * len(y))), mdape_pct=td[i], lo=lo, hi=hi, spearman=SP[v]))
            say(f"      {int(f * 100)}% tin dễ nhất (n {so(np.floor(f * len(y)))}): MdAPE {vn(td[i], 2)}% [{vn(lo, 2)}; {vn(hi, 2)}]")
    say(f"   MdAPE 100% số tin {vn(td[-1], 4)}% so với sổ kết quả {vn(mdape_so, 4)}%: lệch {vn(abs(td[-1] - mdape_so), 4)} điểm (< 0,05: đạt)")
    pd.DataFrame(rows_td).to_csv("results/w2/g2_b2_tu_dinh_gia.csv", index=False, encoding="utf-8-sig")

    # độ phủ theo nhóm (như B1)
    nhom_loai = np.where(cv.loai.astype(str).isin(["Nhà", "Biệt thự/Nhà liền kề"]), "Nhà (gồm biệt thự/nhà liền kề)", cv.loai.astype(str))
    NHOM = [("loại hình", nhom_loai), ("quận", cv.quan.values), ("vị trí", np.where(cv.xy_muc_phuong.values == 1, "chỉ biết phường", "biết đường"))]
    rows_n = []
    for v in BIEN_THE:
        for muc in MUC:
            cov = ((L[(v, muc)] <= y) & (y <= U[(v, muc)])).astype(float)
            for ten_nhom, arr in NHOM:
                for gt in sorted(pd.unique(arr)):
                    m = arr == gt
                    lo, hi = ci(bs_tb(cov, g, W, m))
                    rows_n.append(dict(bien_the=v, muc=muc, kieu_nhom=ten_nhom, nhom=gt, n=int(m.sum()), so_don_vi=int(cv.unit_cv[m].nunique()), phu=cov[m].mean(), lo=lo, hi=hi,
                                       hut_duoi=(y[m] < L[(v, muc)][m]).mean(), hut_tren=(y[m] > U[(v, muc)][m]).mean(), lech=cov[m].mean() - muc / 100))
    DN = pd.DataFrame(rows_n)
    DN.to_csv("results/w2/g2_b2_do_phu_nhom.csv", index=False, encoding="utf-8-sig")
    say("\nĐộ phủ theo nhóm: 5 nhóm lệch cam kết nhiều nhất của từng biến thể (cả hai mức):")
    for v in BIEN_THE:
        d = DN.query("bien_the == @v")
        d = d.reindex(d.lech.abs().sort_values(ascending=False).index).head(5)
        say(f"  {v}:")
        for r_ in d.itertuples():
            say(f"   {v} mức {r_.muc}%, {r_.kieu_nhom} = {r_.nhom}: phủ {pct(r_.phu)} [{pct(r_.lo)}; {pct(r_.hi)}], lệch {vn(100 * r_.lech, 1)} điểm; "
                f"hụt dưới {pct(r_.hut_duoi)}, hụt trên {pct(r_.hut_tren)} (n {so(r_.n)} tin, {so(r_.so_don_vi)} đơn vị)")

    # 15 cột quan trọng nhất của U3 ở fold ngoài 0
    quan_trong["ten_de_hieu"] = quan_trong.cot.map(ten_de_hieu)
    quan_trong["ty_le_gain"] = quan_trong.gain / quan_trong.gain.sum()
    quan_trong = quan_trong.sort_values("gain", ascending=False).reset_index(drop=True)
    quan_trong.insert(0, "hang", np.arange(1, len(quan_trong) + 1))
    quan_trong.to_csv("results/w2/g2_b2_quan_trong.csv", index=False, encoding="utf-8-sig")
    nhom_cot = lambda c: "Z1 (tin rao, tài sản)" if c in Z1 else ("Z2 (mật độ dữ liệu giá)" if c in Z2 else ("OSM" if c in OSM_P1 else "ảnh vệ tinh"))
    say(f"\n15 cột quan trọng nhất của mô hình độ khó U3 (fold ngoài 0, độ quan trọng = tổng gain; tổng gain {vn(quan_trong.gain.sum(), 2)}):")
    for r_ in quan_trong.head(15).itertuples():
        say(f"   {r_.hang:>2}. {r_.ten_de_hieu:<78} {pct(r_.ty_le_gain, 2):>7}  [{nhom_cot(r_.cot)}]")
    tg = quan_trong.assign(nhom=quan_trong.cot.map(nhom_cot)).groupby("nhom").ty_le_gain.sum()
    say("   Tổng tỉ lệ gain theo nhóm cột: " + "; ".join(f"{k} {pct(v_, 1)}" for k, v_ in tg.items()))

    # ====================== Luật K1–K4 ======================
    say("\n===== Luật đặt trước (đặc tả B2 mục 3) =====")
    sc = lambda ss, m, kk: SC.query("so_sanh == @ss and muc == @m and chi_so == @kk").iloc[0]
    k1_u3, k1_u4 = sc("U3 − U2", 90, "winkler"), sc("U4 − U3", 90, "winkler")
    g3, g4 = sc("U3 − U2", 90, "giam_tuong_doi_winkler"), sc("U4 − U3", 90, "giam_tuong_doi_winkler")
    K1a, K1b = bool(k1_u3.hi < 0), bool(k1_u4.hi < 0)
    giam_abs = w90("U2") - w90("U3")
    K2 = K1a and (giam_abs >= 0.03 * w90("U2"))
    b1_luat = pd.read_csv("results/w2/g2_b1_luat.csv")
    l3 = b1_luat[b1_luat.luat.str.startswith("L3")].dat.astype(str).str.lower().tolist()
    assert l3 == ["true", "true"], f"B1 L3 không đạt cả hai: {l3}"
    chon = "U2" if not K1a else ("U3" if not K1b else "U4")
    K4a, K4b = bool(g3.hieu > 0.15), bool(g4.hieu > 0.15)
    LU = [dict(luat="K1 (U3 so với U2)", con_so=f"hiệu Winkler 90% {vn(k1_u3.hieu)} [{vn(k1_u3.lo)}; {vn(k1_u3.hi)}]", nguong="cận trên < 0", ket_qua="ĐẠT" if K1a else "KHÔNG ĐẠT"),
          dict(luat="K1 (U4 so với U3)", con_so=f"hiệu Winkler 90% {vn(k1_u4.hieu)} [{vn(k1_u4.lo)}; {vn(k1_u4.hi)}]", nguong="cận trên < 0", ket_qua="ĐẠT" if K1b else "KHÔNG ĐẠT"),
          dict(luat="K2", con_so=f"K1(U3) {'đạt' if K1a else 'không đạt'}; U3 giảm {vn(giam_abs, 4)} ({pct(g3.hieu, 2)}) so với U2 {vn(w90('U2'), 4)}", nguong="K1(U3) đạt và giảm ≥ 3% (≥ 0,0354 so với U2 = 1,1786)",
               ket_qua="ĐẠT" if K2 else "KHÔNG ĐẠT"),
          dict(luat="K3", con_so=f"chuỗi U0 → U1 → U2 (L3 của B1 đạt cả hai) → U3 ({'có ích' if K1a else 'không có ích'})" + (f" → U4 ({'có ích' if K1b else 'không có ích'})" if K1a else ""),
               nguong="dừng ở bước đầu tiên không có ích, lấy biến thể ngay trước", ket_qua=f"biến thể được chọn: {chon}"),
          dict(luat="K4 (U3 so với U2)", con_so=f"giảm {pct(g3.hieu, 2)}", nguong="giảm > 15% là nghi rò rỉ", ket_qua="NGHI RÒ RỈ: DỪNG" if K4a else "không xảy ra"),
          dict(luat="K4 (U4 so với U3)", con_so=f"giảm {pct(g4.hieu, 2)}", nguong="giảm > 15% là nghi rò rỉ", ket_qua="NGHI RÒ RỈ: DỪNG" if K4b else "không xảy ra")]
    for x in LU:
        say(f"   {x['luat']}: {x['con_so']} | ngưỡng: {x['nguong']} | {x['ket_qua']}")
    pd.DataFrame(LU).to_csv("results/w2/g2_b2_luat.csv", index=False, encoding="utf-8-sig")

    # ====================== lưu theo tin ======================
    out = pd.DataFrame({"scope_row": cv.scope_row.values, "fold_ngoai": fold.astype("int8"), "y": y.astype("float32"), "yhat": yhat.astype("float32")})
    for v in BIEN_THE:
        out[f"s_{v}"] = S_VAR[v].astype("float32")
        for muc in MUC:
            out[f"L_{v}_{muc}"] = L[(v, muc)].astype("float32")
            out[f"U_{v}_{muc}"] = U[(v, muc)].astype("float32")
    Path("results/w2/oof_g2").mkdir(exist_ok=True)
    save_oof(out, "results/w2/oof_g2/b2_khoang.parquet")
    say(f"\nLưu results/w2/oof_g2/b2_khoang.parquet ({so(len(out))} dòng, {out.shape[1]} cột).")
    say(f"Xong trong {vn((time.time() - T_BD) / 60, 1)} phút. Không đọc tập kiểm tra cuối.")
    if K4a or K4b:
        say("DỪNG NGOÀI KẾ HOẠCH: K4 xảy ra (nghi rò rỉ). Báo trước khi làm tiếp.")
        sys.exit(3)

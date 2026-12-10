# Thế hệ 2, B1, bước 2–4: đầu vào mô hình độ khó (Z1, Z2), mô hình độ khó, hiệu chuẩn bốn biến thể T0, U0, U1, U2, chỉ số và luật L1–L5.
# Đặc tả: docs/w2/specs/B1_khoang_du_doan.md mục 3, 4 (bước 2, 3, 4), 5, 6, 8. Hàm thuần: src/w2/g2_b1_lib.py.
# Đầu vào: OOF đã lưu của v6 (fold_don_vi_s42, fold_ngau_nhien); results/w2/oof_g2/b1_sai_so_trong.parquet (bước 1);
#          results/w2/dup_groups_p1.parquet và mô tả trong data/raw/danang_raw.parquet (số lần đăng theo mô tả); eval_lib.load_p1(with_osm=True).
# Chỉ PHẦN CV (43.187 tin). Tập kiểm tra K_k của fold ngoài k không tham gia phép khớp nào của fold ngoài k.
# Chạy từ thư mục dự án: python src/w2/g2_b1_khoang.py
# Đầu ra: results/w2/oof_g2/b1_khoang.parquet; results/w2/g2_b1_phan_vi.csv, g2_b1_do_phu.csv, g2_b1_so_cap.csv, g2_b1_do_phu_nhom.csv,
#         g2_b1_tu_dinh_gia.csv, g2_b1_luat.csv; nhật ký results/w2/log_g2_b1_khoang.txt
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from scipy.stats import spearmanr
from eval_lib import load_p1, read_oof, save_oof
from p1_lib import norm_text
from g2_b1_lib import (Log, vn, so, pct, phan_vi, chi_so, winkler, do_rong_pct, ape, ma_tran_bs, bs_tb, bs_trung_vi, ci,
                       tu_dinh_gia, bs_tu_dinh_gia, so_o_trong, dem_lan_dang, mat_do, MUC, Z1, Z2, COT_CAM, DK_PARAMS, TI_LE_TU_DINH_GIA)

T0_ = time.time()
COL = "fold_don_vi_s42"
say = Log("results/w2/log_g2_b1_khoang.txt")
TEN = {"T0": "Hiệu chuẩn thông thường", "U0": "Theo nhóm đường, độ rộng cố định", "U1": "Theo nhóm đường, độ rộng theo đặc điểm tin",
       "U2": "Theo nhóm đường, thêm mật độ dữ liệu giá xung quanh"}

# ---------- dữ liệu: chỉ phần CV ----------
b_all = load_p1(with_osm=True)
cv = b_all[b_all.tap == "cv"].reset_index(drop=True)
assert len(cv) == 43187
del b_all
y = cv.y.values
fold = cv[COL].values
pos_of = pd.Series(np.arange(len(cv)), index=cv.scope_row.values)


def oof(col):
    d = read_oof(f"results/w2/oof_p1/v6__{col}.parquet").set_index("scope_row").loc[cv.scope_row]
    assert np.allclose(d.y.values, y) and d.pred.notna().all(), col
    return d.pred.values


yhat = oof(COL)                    # giá đoán của tin kiểm tra (OOF đã lưu của v6)
yhat_ngau = oof("fold_ngau_nhien")
S = read_oof("results/w2/oof_g2/b1_sai_so_trong.parquet")
S["pos"] = pos_of.loc[S.scope_row.values].values
assert (fold[S.pos.values] != S.fold_ngoai.values).all() and not S.duplicated(["fold_ngoai", "scope_row"]).any()
for k in range(5):
    assert (S.fold_ngoai == k).sum() == (fold != k).sum()
say(f"Phần CV {so(len(cv))} tin; sai số trong: {so(len(S))} dòng (fold ngoài × tin học)")

# ====================== BƯỚC 2. Đầu vào của mô hình độ khó ======================
t = time.time()
say("\n===== Bước 2. Đầu vào của mô hình độ khó =====")
# số lần đăng theo mô tả: chỉ nhóm trùng có tin được giữ thuộc phần CV (đặc tả 00 mục 4)
G = pd.read_parquet("results/w2/dup_groups_p1.parquet")
G = G[G.raw_row_giu.isin(cv.raw_row)].copy()
assert set(G.raw_row_giu) == set(cv.raw_row)
assert (G.groupby("nhom").raw_row_giu.nunique() == 1).all() and (G.groupby("raw_row_giu").nhom.nunique() == 1).all()
desc = pd.read_parquet("data/raw/danang_raw.parquet", columns=["description"]).description
assert isinstance(desc.index, pd.RangeIndex)                          # raw_row là chỉ số dòng
G["nd"] = desc.loc[G.raw_row.values].map(norm_text).values
del desc
giu = G[G.raw_row == G.raw_row_giu]
assert len(giu) == len(cv) and giu.raw_row.is_unique
lan_dang = dem_lan_dang(G.raw_row_giu.values, G.nd.values, dict(zip(giu.raw_row, giu.nd)))
cv["so_lan_dang"] = cv.raw_row.map(lan_dang).values
assert (cv.so_lan_dang >= 1).all()
vc = cv.so_lan_dang.clip(upper=5).value_counts().sort_index()
say(f"Số lần đăng theo mô tả ({so(len(G))} tin gốc trong {so(len(cv))} nhóm trùng): " + ", ".join(f"{'≥5' if i == 5 else i}: {so(n)}" for i, n in vc.items())
    + f" | mô tả của tin được giữ < 50 ký tự (gán 1): {so((giu.nd.str.len() < 50).sum())}")
cv["so_o_trong"] = so_o_trong(cv)
say("Số ô trống (0–6): " + ", ".join(f"{i}: {so(n)}" for i, n in cv.so_o_trong.value_counts().sort_index().items()))
cv["loai"] = pd.Categorical(cv.loai, categories=sorted(cv.loai.unique()))
CO_DINH = ["loai", "la_dat", "ln_area", "so_o_trong", "nhieu_so_m2", "nghi_duong_rong", "mat_tien_goc_sau_lt3", "so_lan_dang"]
assert set(CO_DINH) | {"gia_doan"} == set(Z1)
assert not set(Z1 + Z2) & set(COT_CAM), "đầu vào mô hình độ khó chứa cột tính từ giá của chính tin"

xy = cv[["x", "y_utm"]].values
flag = cv.xy_muc_phuong.values
phuong = cv.phuong.values


def z2(q, R, he_so):
    """Z2 cho các tin q (vị trí dòng) so với tập tham chiếu R (vị trí dòng)."""
    z = mat_do(xy[q], flag[q], phuong[q], xy[R], flag[R], phuong[R], y[R], he_so)
    z["xy_muc_phuong"] = flag[q]
    z["chieu_dai_don_vi_m"] = cv.chieu_dai_don_vi_m.values[q]
    return z[Z2]


def bang_dau_vao(pos, gia_doan, z):
    X = cv.iloc[pos][CO_DINH].reset_index(drop=True)
    X["gia_doan"] = gia_doan
    return pd.concat([X, z.reset_index(drop=True)], axis=1)


DV = {}            # k -> dict: hoc (bảng tin học), kiem (vị trí tin kiểm tra), X_hoc, X_kiem
for k in range(5):
    H = S[S.fold_ngoai == k].sort_values("pos").reset_index(drop=True)
    Tk = H.pos.values
    Kk = np.flatnonzero(fold == k)
    assert not set(Tk) & set(Kk)
    zs = []
    for j in sorted(H.fold_trong_nhom.unique()):
        m = (H.fold_trong_nhom == j).values
        R = Tk[~m]                                                   # T_k trừ fold j: đúng các tin mà mô hình đoán tin fold j đã học
        assert not set(cv.nhom_don_vi.values[R]) & set(cv.nhom_don_vi.values[Tk[m]])
        zj = z2(Tk[m], R, len(Tk) / len(R))
        zj.index = np.flatnonzero(m)
        zs.append(zj)
    z_hoc = pd.concat(zs).sort_index()
    z_kiem = z2(Kk, Tk, 1.0)
    DV[k] = dict(H=H, Kk=Kk, X_hoc=bang_dau_vao(Tk, H.yhat_nhom.values, z_hoc), X_kiem=bang_dau_vao(Kk, yhat[Kk], z_kiem))
    if k == 0:
        say("Z2 ở fold ngoài 0 (trung vị; tỉ lệ trống), tin học so với tin kiểm tra:")
        for c in Z2:
            a, b_ = DV[0]["X_hoc"][c], DV[0]["X_kiem"][c]
            say(f"   {c:<20} học {vn(a.median(), 2)} ({pct(a.isna().mean())} trống) | kiểm tra {vn(b_.median(), 2)} ({pct(b_.isna().mean())} trống)")
say(f"Bước 2 xong trong {vn(time.time() - t, 1)} giây.")

# ====================== BƯỚC 3. Hiệu chuẩn ======================
say("\n===== Bước 3. Mô hình độ khó và hiệu chuẩn =====")
L = {}; U = {}; Q = []
s_out = {v: np.full(len(cv), np.nan) for v in ["U1", "U2"]}
fold_trong = {}


def hieu_chuan(v, k, e, s_kiem, Kk, extra=None):
    for muc, alpha in MUC.items():
        ql, qh = phan_vi(e, alpha)
        L.setdefault((v, muc), np.full(len(cv), np.nan))[Kk] = yhat[Kk] + ql * s_kiem
        U.setdefault((v, muc), np.full(len(cv), np.nan))[Kk] = yhat[Kk] + qh * s_kiem
        Q.append(dict(fold_ngoai=k, bien_the=v, muc=muc, q_duoi=ql, q_tren=qh, n_hieu_chuan=len(e), **(extra or {})))


for k in range(5):                                                    # T0, U0: độ khó s = 1
    H, Kk = DV[k]["H"], DV[k]["Kk"]
    hieu_chuan("T0", k, H.r_thuong.values.astype(float), 1.0, Kk)
    hieu_chuan("U0", k, H.r_nhom.values.astype(float), 1.0, Kk)


def tinh_chi_so(v, muc):
    a = MUC[muc]
    return chi_so(y, L[(v, muc)], U[(v, muc)], a)


c_u0 = tinh_chi_so("U0", 90)
say(f"Kiểm dừng sớm: độ phủ U0 ở mức 90% = {pct(c_u0['phu'], 2)} (phải trong [85%; 95%])")
if not 0.85 <= c_u0["phu"] <= 0.95:
    say("DỪNG: độ phủ của U0 ở mức 90% ngoài [85%; 95%] (tiêu chí dừng sớm, đặc tả B1 mục 6). Không chạy U1, U2.")
    pd.DataFrame(Q).to_csv("results/w2/g2_b1_phan_vi.csv", index=False, encoding="utf-8-sig")
    sys.exit(2)

for v, cols in [("U1", Z1), ("U2", Z1 + Z2)]:
    assert not set(cols) & set(COT_CAM)
    for k in range(5):
        t = time.time()
        H, Kk, Xh, Xk = DV[k]["H"], DV[k]["Kk"], DV[k]["X_hoc"][cols], DV[k]["X_kiem"][cols]
        r = H.r_nhom.values.astype(float)
        c_chan = np.percentile(np.abs(r), 99)
        a = np.minimum(np.abs(r), c_chan)                            # mục tiêu bị chặn; điểm hiệu chuẩn dùng r không chặn
        s_cheo = np.full(len(H), np.nan)
        for j in sorted(H.fold_trong_nhom.unique()):
            m = (H.fold_trong_nhom == j).values
            mdl = lgb.LGBMRegressor(**DK_PARAMS).fit(Xh[~m], a[~m])
            s_cheo[m] = mdl.predict(Xh[m])
        assert not np.isnan(s_cheo).any()
        s_k = lgb.LGBMRegressor(**DK_PARAMS).fit(Xh, a).predict(Xk)
        san = np.percentile(s_cheo, 1)
        assert san > 0, "chặn dưới của độ khó không dương"
        s_cheo, s_k = np.maximum(s_cheo, san), np.maximum(s_k, san)
        s_out[v][Kk] = s_k
        hieu_chuan(v, k, r / s_cheo, s_k, Kk, dict(chan_tren_muc_tieu=c_chan, chan_duoi_s=san))
        say(f"   {v}, fold ngoài {k}: c = {vn(c_chan)}, chặn dưới s = {vn(san)}, tin kiểm tra bị chặn {so((s_k == san).sum())}; "
            f"Spearman(s_chéo, |r_nhom|) tin học {vn(spearmanr(s_cheo, np.abs(r))[0], 3)}; {vn(time.time() - t, 1)} giây")
for key in L:
    assert not np.isnan(L[key]).any() and not np.isnan(U[key]).any() and (L[key] <= U[key]).all(), key
PV = pd.DataFrame(Q)
PV.to_csv("results/w2/g2_b1_phan_vi.csv", index=False, encoding="utf-8-sig")
say("Phân vị theo fold ngoài (q_dưới; q_trên):")
for (v, muc), d in PV.groupby(["bien_the", "muc"], sort=False):
    say(f"   {v} mức {muc}%: " + " | ".join(f"f{r.fold_ngoai} {vn(r.q_duoi, 3)}; {vn(r.q_tren, 3)}" for r in d.itertuples()))

# ====================== BƯỚC 4. Chỉ số ======================
say("\n===== Bước 4. Chỉ số trên 43.187 tin kiểm tra (gộp 5 fold ngoài) =====")
g, W = ma_tran_bs(cv.nhom_don_vi.values)
say(f"Bootstrap: {W.shape[0]} lần, lấy mẫu lại {so(W.shape[1])} nhóm đơn vị, seed 42; phân vị hiệu chuẩn giữ cố định")
S_VAR = {"T0": np.ones(len(cv)), "U0": np.ones(len(cv)), "U1": s_out["U1"], "U2": s_out["U2"]}
QF = {(r.bien_the, r.muc, r.fold_ngoai): (r.q_duoi, r.q_tren) for r in PV.itertuples()}


def do_rong(v, muc):
    q = np.array([QF[(v, muc, f)] for f in fold])
    return do_rong_pct(q[:, 0], q[:, 1], S_VAR[v])


BS = {}           # (v, muc) -> dict chỉ số -> mảng B (cùng W, nên so theo cặp được)
rows = []
for v in ["T0", "U0", "U1", "U2"]:
    for muc, alpha in MUC.items():
        Lv, Uv = L[(v, muc)], U[(v, muc)]
        c = chi_so(y, Lv, Uv, alpha)
        dr = do_rong(v, muc)
        wk = winkler(Lv, Uv, y, alpha)
        bs = dict(phu=bs_tb(((Lv <= y) & (y <= Uv)).astype(float), g, W), hut_duoi=bs_tb((y < Lv).astype(float), g, W),
                  hut_tren=bs_tb((y > Uv).astype(float), g, W), winkler=bs_tb(wk, g, W), do_rong=bs_trung_vi(dr, g, W))
        BS[(v, muc)] = bs
        row = dict(bien_the=v, ten=TEN[v], muc=muc, n=len(y), so_nhom_don_vi=W.shape[1], **c, do_rong_trung_vi_pct=float(np.median(dr)))
        for kk in bs:
            row[kk + "_lo"], row[kk + "_hi"] = ci(bs[kk])
        rows.append(row)
        say(f"{v} mức {muc}%: phủ {pct(c['phu'])} [{pct(row['phu_lo'])}; {pct(row['phu_hi'])}] | hụt dưới {pct(c['hut_duoi'])} "
            f"[{pct(row['hut_duoi_lo'])}; {pct(row['hut_duoi_hi'])}] | hụt trên {pct(c['hut_tren'])} [{pct(row['hut_tren_lo'])}; {pct(row['hut_tren_hi'])}] | "
            f"độ rộng trung vị {vn(row['do_rong_trung_vi_pct'], 1)}% [{vn(row['do_rong_lo'], 1)}; {vn(row['do_rong_hi'], 1)}] | "
            f"Winkler {vn(c['winkler'])} [{vn(row['winkler_lo'])}; {vn(row['winkler_hi'])}]")

# kiểm ở đường đã có dữ liệu giá: phân vị của U0 (theo fold ngoài của từng tin) áp lên sai số của kịch bản ngẫu nhiên
say("\nKiểm ở đường đã có dữ liệu giá (mô tả): phân vị U0 áp lên sai số OOF kịch bản ngẫu nhiên")
r_ngau = y - yhat_ngau
for muc, alpha in MUC.items():
    q = np.array([QF[("U0", muc, f)] for f in fold])
    Ln, Un = yhat_ngau + q[:, 0], yhat_ngau + q[:, 1]
    c = chi_so(y, Ln, Un, alpha)
    bs = dict(phu=bs_tb(((Ln <= y) & (y <= Un)).astype(float), g, W), hut_duoi=bs_tb((y < Ln).astype(float), g, W),
              hut_tren=bs_tb((y > Un).astype(float), g, W), winkler=bs_tb(winkler(Ln, Un, y, alpha), g, W))
    row = dict(bien_the="U0_tren_ngau_nhien", ten="Theo nhóm đường, áp lên đường đã có dữ liệu giá", muc=muc, n=len(y), so_nhom_don_vi=W.shape[1], **c)
    for kk in bs:
        row[kk + "_lo"], row[kk + "_hi"] = ci(bs[kk])
    rows.append(row)
    say(f"   mức {muc}%: phủ {pct(c['phu'])} [{pct(row['phu_lo'])}; {pct(row['phu_hi'])}] | hụt dưới {pct(c['hut_duoi'])} | hụt trên {pct(c['hut_tren'])}")
DP = pd.DataFrame(rows)
DP.to_csv("results/w2/g2_b1_do_phu.csv", index=False, encoding="utf-8-sig")

# so theo cặp
say("\nSo theo cặp (cùng tin, cùng các lần lấy mẫu lại):")
rows = []
for a_, b_ in [("T0", "U0"), ("U1", "U0"), ("U2", "U1")]:
    for muc in MUC:
        for kk in ["winkler", "phu"]:
            goc = DP.query("bien_the == @a_ and muc == @muc")[kk].item() - DP.query("bien_the == @b_ and muc == @muc")[kk].item()
            lo, hi = ci(BS[(a_, muc)][kk] - BS[(b_, muc)][kk])
            rows.append(dict(so_sanh=f"{a_} − {b_}", muc=muc, chi_so=kk, hieu=goc, lo=lo, hi=hi))
            say(f"   {a_} − {b_}, mức {muc}%, {'điểm Winkler' if kk == 'winkler' else 'độ phủ (điểm %)'}: "
                + (f"{vn(goc)} [{vn(lo)}; {vn(hi)}]" if kk == "winkler" else f"{vn(100 * goc, 2)} [{vn(100 * lo, 2)}; {vn(100 * hi, 2)}]"))
    for muc in MUC:                                                  # mô tả: độ rộng trung vị tương đối
        goc = DP.query("bien_the == @a_ and muc == @muc").do_rong_trung_vi_pct.item() / DP.query("bien_the == @b_ and muc == @muc").do_rong_trung_vi_pct.item() - 1
        lo, hi = ci(BS[(a_, muc)]["do_rong"] / BS[(b_, muc)]["do_rong"] - 1)
        rows.append(dict(so_sanh=f"{a_} / {b_} − 1", muc=muc, chi_so="do_rong_trung_vi_tuong_doi", hieu=goc, lo=lo, hi=hi))
        say(f"   {a_} so với {b_}, mức {muc}%, độ rộng trung vị tương đối (mô tả): {pct(goc)} [{pct(lo)}; {pct(hi)}]")
SC = pd.DataFrame(rows)
SC.to_csv("results/w2/g2_b1_so_cap.csv", index=False, encoding="utf-8-sig")

# tương quan hạng độ khó – sai số, đường tự định giá
say("\nTương quan hạng độ khó – sai số (tin kiểm tra) và đường tự định giá:")
a_ape = ape(y, yhat)
mdape_so = pd.read_csv("results/w2/registry.csv").query("bac == 'v6' and lan_chia == @COL").MdAPE_pct
assert len(mdape_so) == 1
mdape_so = float(mdape_so.iloc[0])
rows, SP = [], {}
for v in ["U1", "U2"]:
    SP[v] = spearmanr(S_VAR[v], np.abs(y - yhat))[0]
    td = tu_dinh_gia(S_VAR[v], a_ape)
    bs = bs_tu_dinh_gia(S_VAR[v], a_ape, g, W)
    assert abs(td[-1] - mdape_so) < 0.05, f"MdAPE 100% số tin {td[-1]} lệch sổ kết quả {mdape_so}"
    say(f"   {v}: Spearman(s, |r|) {vn(SP[v], 3)} (n {so(len(y))}; theo fold: "
        + ", ".join(vn(spearmanr(S_VAR[v][fold == f], np.abs(y - yhat)[fold == f])[0], 3) for f in range(5)) + ")")
    for i, f in enumerate(TI_LE_TU_DINH_GIA):
        lo, hi = ci(bs[:, i])
        rows.append(dict(bien_the=v, ten=TEN[v], ti_le_tin=f, n=int(np.floor(f * len(y))), mdape_pct=td[i], lo=lo, hi=hi, spearman=SP[v]))
        say(f"      {int(f * 100)}% tin dễ nhất (n {so(np.floor(f * len(y)))}): MdAPE {vn(td[i], 2)}% [{vn(lo, 2)}; {vn(hi, 2)}]")
say(f"   MdAPE 100% số tin {vn(td[-1], 4)}% so với sổ kết quả {vn(mdape_so, 4)}%: lệch {vn(abs(td[-1] - mdape_so), 4)} điểm (< 0,05: đạt)")
say(f"   Tin kiểm tra có s trùng nhau ở chặn dưới (thứ tự giữa chúng theo thứ tự dòng): U1 {so((S_VAR['U1'] == S_VAR['U1'].min()).sum())}, "
    f"U2 {so((S_VAR['U2'] == S_VAR['U2'].min()).sum())}")
TD = pd.DataFrame(rows)
TD.to_csv("results/w2/g2_b1_tu_dinh_gia.csv", index=False, encoding="utf-8-sig")

# độ phủ theo nhóm (chỉ báo cáo)
say("\nĐộ phủ theo nhóm (chỉ báo cáo):")
nhom_loai = np.where(cv.loai.astype(str).isin(["Nhà", "Biệt thự/Nhà liền kề"]), "Nhà (gồm biệt thự/nhà liền kề)", cv.loai.astype(str))
NHOM = [("loại hình", nhom_loai), ("quận", cv.quan.values),
        ("vị trí", np.where(cv.xy_muc_phuong.values == 1, "chỉ biết phường", "biết đường"))]
rows = []
for v in ["T0", "U0", "U1", "U2"]:
    for muc in MUC:
        cov = ((L[(v, muc)] <= y) & (y <= U[(v, muc)])).astype(float)
        for ten_nhom, arr in NHOM:
            for gt in sorted(pd.unique(arr)):
                m = arr == gt
                lo, hi = ci(bs_tb(cov, g, W, m))
                rows.append(dict(bien_the=v, muc=muc, kieu_nhom=ten_nhom, nhom=gt, n=int(m.sum()), so_don_vi=int(cv.unit_cv[m].nunique()),
                                 phu=cov[m].mean(), lo=lo, hi=hi, hut_duoi=(y[m] < L[(v, muc)][m]).mean(), hut_tren=(y[m] > U[(v, muc)][m]).mean(),
                                 lech=cov[m].mean() - muc / 100))
DN = pd.DataFrame(rows)
DN.to_csv("results/w2/g2_b1_do_phu_nhom.csv", index=False, encoding="utf-8-sig")


def in_nhom(d, tieu_de):
    say(tieu_de)
    for r in d.itertuples():
        say(f"   {r.bien_the} mức {r.muc}%, {r.kieu_nhom} = {r.nhom}: phủ {pct(r.phu)} [{pct(r.lo)}; {pct(r.hi)}], lệch {vn(100 * r.lech, 1)} điểm; "
            f"hụt dưới {pct(r.hut_duoi)}, hụt trên {pct(r.hut_tren)} (n {so(r.n)} tin, {so(r.so_don_vi)} đơn vị)")


in_nhom(DN.reindex(DN.lech.abs().sort_values(ascending=False).index).head(5), "  5 nhóm lệch cam kết nhiều nhất (mọi biến thể, mọi mức):")
for v in ["T0", "U0", "U1", "U2"]:
    d = DN.query("bien_the == @v and muc == 90")
    in_nhom(d.reindex(d.lech.abs().sort_values(ascending=False).index).head(5), f"  {v}, mức 90%: 5 nhóm lệch nhiều nhất")

# ====================== Luật L1–L5 ======================
say("\n===== Luật đặt trước (đặc tả B1 mục 5) =====")
r = lambda v, muc: DP.query("bien_the == @v and muc == @muc").iloc[0]
t90 = r("T0", 90)
l1 = bool(t90.phu <= 0.870 and t90.phu_hi < 0.900)
l2 = {muc: abs(r("U0", muc).phu - muc / 100) <= 0.03 for muc in MUC}
w = lambda s: SC.query("so_sanh == @s and muc == 90 and chi_so == 'winkler'").iloc[0]
w10, w21 = w("U1 − U0"), w("U2 − U1")
l3a, l3b = bool(w10.hi < 0), bool(w21.hi < 0)
chon = "U0" if not l3a else ("U1" if not l3b else "U2")
LU = [dict(luat="L1", noi_dung="Độ phủ T0 mức 90% ≤ 87,0% và cận trên khoảng tin cậy < 90,0%",
           con_so=f"{pct(t90.phu)} [{pct(t90.phu_lo)}; {pct(t90.phu_hi)}]", nguong="≤ 87,0% và cận trên < 90,0%", dat=l1),
      dict(luat="L2", noi_dung="Độ phủ U0 lệch ≤ 3 điểm % ở cả hai mức",
           con_so="; ".join(f"mức {m}%: {pct(r('U0', m).phu)} (lệch {vn(100 * (r('U0', m).phu - m / 100), 1)} điểm)" for m in MUC), nguong="|lệch| ≤ 3 điểm ở cả hai mức", dat=all(l2.values())),
      dict(luat="L3 (U1 so với U0)", noi_dung="Hiệu điểm Winkler mức 90% U1 − U0 có khoảng tin cậy không chứa 0, theo chiều giảm",
           con_so=f"{vn(w10.hieu)} [{vn(w10.lo)}; {vn(w10.hi)}]", nguong="cận trên < 0", dat=l3a),
      dict(luat="L3 (U2 so với U1)", noi_dung="Hiệu điểm Winkler mức 90% U2 − U1 có khoảng tin cậy không chứa 0, theo chiều giảm",
           con_so=f"{vn(w21.hieu)} [{vn(w21.lo)}; {vn(w21.hi)}]", nguong="cận trên < 0", dat=l3b)]
if chon == "U0":
    LU.append(dict(luat="L4", noi_dung="Biến thể được chọn: MdAPE của 50% số tin dễ nhất ≤ 10,0%", con_so="U0 không có độ khó",
                   nguong="≤ 10,0%", dat="không áp dụng"))
else:
    m50 = TD.query("bien_the == @chon and ti_le_tin == 0.5").iloc[0]
    LU.append(dict(luat="L4", noi_dung=f"Biến thể được chọn ({chon}): MdAPE của 50% số tin dễ nhất ≤ 10,0%",
                   con_so=f"{vn(m50.mdape_pct, 2)}% [{vn(m50.lo, 2)}; {vn(m50.hi, 2)}]", nguong="≤ 10,0%", dat=bool(m50.mdape_pct <= 10.0)))
LU.append(dict(luat="L5", noi_dung="Biến thể được chọn: U0 → U1 → U2, dừng ở bước đầu tiên không có ích", con_so=chon, nguong="theo L3", dat=chon))
LUAT = pd.DataFrame(LU)
LUAT.to_csv("results/w2/g2_b1_luat.csv", index=False, encoding="utf-8-sig")
for x in LU:
    say(f"   {x['luat']}: {x['con_so']} | ngưỡng {x['nguong']} | {'ĐẠT' if x['dat'] is True else ('KHÔNG ĐẠT' if x['dat'] is False else x['dat'])}")
if not l1:
    say(f"   (L1 không đạt: ghi \"hiệu chuẩn thông thường phủ thiếu {vn(100 * (0.90 - t90.phu), 1)} điểm, chưa đủ lớn để là kết luận chính\")")
say("\nTiêu chí dừng sớm / báo (đặc tả B1 mục 6):")
say(f"   Độ phủ U0 mức 90% {pct(r('U0', 90).phu, 2)} trong [85%; 95%]: {'có' if 0.85 <= r('U0', 90).phu <= 0.95 else 'KHÔNG'}")
say(f"   Spearman của U2 {vn(SP['U2'], 3)} " + ("≥ 0,15" if SP["U2"] >= 0.15 else "< 0,15: DÙNG ĐỘ RỘNG CỐ ĐỊNH (báo)"))
xn = pd.read_csv("results/w2/g2_b1_xem_nhanh.csv").query("phan_vi_tu == 'ngẫu nhiên'").set_index("muc").phu
for muc in MUC:
    d = 100 * (r("T0", muc).phu - xn[muc])
    say(f"   T0 mức {muc}%: chính thức {pct(r('T0', muc).phu)} so với xem nhanh {pct(xn[muc])}: lệch {vn(d, 1)} điểm" + (" (TRÊN 3 ĐIỂM: báo)" if abs(d) > 3 else ""))

# ====================== lưu khoảng theo tin ======================
out = pd.DataFrame({"scope_row": cv.scope_row.values, "fold_ngoai": fold.astype("int8"), "y": y.astype("float32"), "yhat": yhat.astype("float32"),
                    "s_U1": S_VAR["U1"].astype("float32"), "s_U2": S_VAR["U2"].astype("float32")})
for (v, muc) in L:
    out[f"L_{v}_{muc}"] = L[(v, muc)].astype("float32")
    out[f"U_{v}_{muc}"] = U[(v, muc)].astype("float32")
save_oof(out, "results/w2/oof_g2/b1_khoang.parquet")
say(f"\nLưu results/w2/oof_g2/b1_khoang.parquet ({so(len(out))} dòng, {out.shape[1]} cột).")
say(f"Xong trong {vn((time.time() - T0_) / 60, 1)} phút. Không đọc tập kiểm tra cuối.")

# Thế hệ 2, phép đo rẻ (docs/w2/design_gen2.md mục 4; decision_log.md 14/11/2026 mục G). KHÔNG học mô hình nào.
# Chỉ đọc: dự đoán ngoài fold (OOF) đã lưu của v3, v4, v6 ở lần chia s42; tọa độ đơn vị; bảng nhóm trùng; giá và ngày đăng của tin gốc.
# Chỉ PHẦN CV (43.187 tin). Không đọc dự đoán, sai số hay nội dung tin nào của tập kiểm tra cuối.
#   Phép 1: sai số của v6 nằm GIỮA các đơn vị (đường × phường) bao nhiêu %, TRONG đơn vị bao nhiêu %.
#   Phép 2: OSM (v4 so với v3) giảm sai số bao nhiêu, chia theo mật độ dữ liệu giá quanh đơn vị.
#   Phép 3: như phép 2, chia theo độ dài đơn vị.
#   Phép 4: đếm tài sản phần CV có đổi giá giữa lần đăng đầu và lần đăng cuối (cổng của B2).
# Chạy từ thư mục dự án: python src/w2/g2_do_re.py
# Đầu ra: results/w2/log_g2_do_re.txt, results/w2/g2_do_re_phan_ra.csv, g2_do_re_lat_cat.csv, g2_do_re_bang_cheo.csv, g2_do_re_doi_gia.csv
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from eval_lib import load_p1, read_oof, SEED

B = 1000                       # số lần bootstrap
BAN_KINH = 500.0               # mét, bán kính đếm tin học quanh tọa độ đơn vị
NGUONG_LECH = np.log(5)        # tin lệch quá 5 lần (kiểm độ nhạy của phép 1)
NGUONG_DOI_GIA = 0.005         # |ln(P2/P1)| lớn hơn mức này mới tính là đổi giá
NGAY_TOI_THIEU = 14
COL = "fold_don_vi_s42"
LOG = open("results/w2/log_g2_do_re.txt", "w", encoding="utf-8")


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True); print(s, file=LOG, flush=True)


def vn(x, k=4):
    """Số kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn."""
    return f"{x:,.{k}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def khoang(a):
    lo, hi = np.percentile(a, [2.5, 97.5])
    return f"[{vn(lo)}; {vn(hi)}]"


# ---------- dữ liệu: chỉ phần CV ----------
b_all = load_p1(with_osm=True)
cv = b_all[b_all.tap == "cv"].reset_index(drop=True)
assert len(cv) == 43187


def oof(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[cv.scope_row]
    assert np.allclose(d.y.values, cv.y.values) and d.pred.notna().all(), tag
    return d.pred.values


P = {t: oof(t) for t in ["v3", "v4", "v6"]}
y = cv.y.values
for t, p in P.items():
    say(f"{t}: R² {vn(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())} | n {len(y):,} (đối chiếu sổ: v3 0,8232; v4 0,8357; v6 0,8410)")

# nhóm đơn vị là đơn vị lấy mẫu lại của bootstrap (PROTOCOL 1.10)
g_code, g_uni = pd.factorize(cv.nhom_don_vi)
NG = len(g_uni)
rng = np.random.default_rng(SEED)
W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(B)]).astype(float)      # B × số nhóm: số lần mỗi nhóm được rút
say(f"Bootstrap: {B} lần, lấy mẫu lại {NG:,} nhóm đơn vị, seed {SEED}")


# ====================== PHÉP 1: phân rã sai số giữa / trong đơn vị ======================
def phan_ra(r, mask, nhan):
    """Phân rã phương sai một nhân tố của sai số r theo đơn vị (unit_cv), có hiệu chỉnh cho đơn vị ít tin:
    tỉ lệ giữa các đơn vị = (SS giữa − (J − 1) × MS trong) / SS toàn phần (như phân rã phương sai tuần 1)."""
    d = pd.DataFrame({"u": cv.unit_cv.values[mask], "g": g_code[mask], "r": r[mask]})
    s = d.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), tong_bp=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    assert (d.groupby("u").g.nunique() == 1).all()                  # mỗi đơn vị thuộc đúng một nhóm đơn vị
    n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.tong_bp.values, s.g.values

    def tinh(c):                                                    # c: trọng số (số lần rút) của từng đơn vị
        n, J = (c * n_j).sum(), c.sum()
        m = (c * t_j).sum() / n
        ss_trong = (c * (q_j - t_j ** 2 / n_j)).sum()
        ss_giua = (c * n_j * (t_j / n_j - m) ** 2).sum()
        ms_trong = ss_trong / (n - J)
        n0 = (n - (c * n_j ** 2).sum() / n) / (J - 1)               # cỡ đơn vị hiệu dụng của ANOVA không cân
        s2_u = max(0.0, (ss_giua / (J - 1) - ms_trong) / n0)
        return dict(n=n, J=J, tb=m, mse=(c * q_j).sum() / n, tho=ss_giua / (ss_giua + ss_trong),
                    hieu_chinh=(ss_giua - (J - 1) * ms_trong) / (ss_giua + ss_trong), icc=s2_u / (s2_u + ms_trong))

    goc = tinh(np.ones(len(s)))
    bs = pd.DataFrame([tinh(w[g_j]) for w in W])
    lo, hi = np.percentile(bs.hieu_chinh, [2.5, 97.5])
    say(f"  {nhan}: n {int(goc['n']):,} tin, {int(goc['J']):,} đơn vị | sai số trung bình {vn(goc['tb'])} | MSE {vn(goc['mse'])}")
    say(f"     tỉ lệ GIỮA các đơn vị: thô {vn(goc['tho'] * 100, 1)}% | đã hiệu chỉnh {vn(goc['hieu_chinh'] * 100, 1)}% "
        f"[{vn(lo * 100, 1)}; {vn(hi * 100, 1)}] | ước lượng ANOVA ngẫu nhiên (kiểm chéo) {vn(goc['icc'] * 100, 1)}%")
    return dict(nhan=nhan, n=int(goc["n"]), so_don_vi=int(goc["J"]), sai_so_tb=goc["tb"], mse=goc["mse"], giua_tho=goc["tho"],
                giua_hieu_chinh=goc["hieu_chinh"], lo=lo, hi=hi, giua_anova=goc["icc"])


say("\n===== PHÉP 1. Sai số nằm giữa các đơn vị (đường × phường) hay trong đơn vị =====")
say("Sai số r = ln giá thật − ln giá đoán, OOF lần chia s42. Con số áp bảng luật: v6, mọi tin, đã hiệu chỉnh.")
rows1 = []
for t in ["v6", "v4", "v3"]:
    r = y - P[t]
    rows1.append(dict(mo_hinh=t, **phan_ra(r, np.ones(len(r), bool), f"{t}, mọi tin")))
    giu = np.abs(r) <= NGUONG_LECH
    say(f"  ({t}: bỏ {int((~giu).sum())} tin lệch quá 5 lần = {vn((~giu).mean() * 100, 2)}%)")
    rows1.append(dict(mo_hinh=t, **phan_ra(r, giu, f"{t}, bỏ tin lệch quá 5 lần")))
sz = cv.unit_cv.value_counts()
say(f"  Cỡ đơn vị (phần CV): {len(sz):,} đơn vị; trung vị {int(sz.median())} tin; 1 tin {int((sz == 1).sum()):,} đơn vị; ≥ 5 tin {int((sz >= 5).sum()):,}; ≥ 10 tin {int((sz >= 10).sum()):,}")
pd.DataFrame(rows1).to_csv("results/w2/g2_do_re_phan_ra.csv", index=False, encoding="utf-8-sig")

# ====================== PHÉP 2 và 3: mức giảm sai số của OSM theo lát cắt ======================
say("\n===== PHÉP 2 và 3. OSM (v4 so với v3) giảm sai số bình phương bao nhiêu, theo lát cắt =====")
e3, e4 = (y - P["v3"]) ** 2, (y - P["v4"]) ** 2
d2 = e3 - e4                                                         # dương = OSM làm giảm sai số
duong = (cv.xy_muc_phuong == 0).values                               # tin có tọa độ mức đường × phường
say(f"Tin có tọa độ mức đường × phường: {int(duong.sum()):,}/{len(cv):,} ({vn(duong.mean() * 100, 1)}%); chỉ biết phường: {int((~duong).sum()):,}")
say(f"Toàn phần CV: MSE v3 {vn(e3.mean())}, v4 {vn(e4.mean())}, mức giảm {vn(d2.mean())} ({vn(d2.mean() / e3.mean() * 100, 1)}% của MSE v3)")

# mật độ dữ liệu giá: số tin HỌC của fold (mức đường × phường) trong 500 m quanh tọa độ đơn vị của tin kiểm tra
xy = cv[["x", "y_utm"]].values
mat_do = np.full(len(cv), np.nan)
for f in sorted(cv[COL].unique()):
    te = np.flatnonzero((cv[COL] == f).values & duong)
    tr = np.flatnonzero((cv[COL] != f).values & duong)
    mat_do[te] = cKDTree(xy[tr]).query_ball_point(xy[te], BAN_KINH, return_length=True)
assert not np.isnan(mat_do[duong]).any()


def ba_nhom(v, ten):
    """Chia tin mức đường × phường thành ba nhóm theo hai điểm phân vị 1/3 và 2/3 của v. Trả mã nhóm (−1 = chỉ biết phường)."""
    q1, q2 = np.quantile(v[duong], [1 / 3, 2 / 3])
    k = np.where(v <= q1, 0, np.where(v <= q2, 1, 2))
    k[~duong] = -1
    say(f"  Ngưỡng chia {ten}: ≤ {vn(q1, 0)} | ({vn(q1, 0)}; {vn(q2, 0)}] | > {vn(q2, 0)}")
    return k


def lat_cat(k, ten_nhom, tieu_de):
    """Mức giảm MSE của OSM ở từng nhóm, khoảng tin cậy bootstrap theo nhóm đơn vị; hiệu và tỉ số (nhóm đầu so với nhóm cuối)."""
    say(f"\n  {tieu_de}")
    S = np.zeros((4, NG)); N = np.zeros((4, NG)); S3 = np.zeros((4, NG))
    for j, code in enumerate([0, 1, 2, -1]):
        m = k == code
        S[j] = np.bincount(g_code[m], weights=d2[m], minlength=NG)
        S3[j] = np.bincount(g_code[m], weights=e3[m], minlength=NG)
        N[j] = np.bincount(g_code[m], minlength=NG)
    goc = S.sum(1) / N.sum(1)
    bs = (W @ S.T) / (W @ N.T)                                       # B × 4
    out = []
    for j, nm in enumerate(ten_nhom + ["chỉ biết phường"]):
        m = k == [0, 1, 2, -1][j]
        mse3 = S3[j].sum() / N[j].sum()
        say(f"    {nm:<34} n {int(m.sum()):>6,} tin, {cv.unit_cv[m].nunique():>5,} đơn vị | MSE v3 {vn(mse3)} | mức giảm {vn(goc[j])} {khoang(bs[:, j])} | {vn(goc[j] / mse3 * 100, 1)}% của MSE v3")
        out.append(dict(lat_cat=tieu_de, nhom=nm, n=int(m.sum()), so_don_vi=int(cv.unit_cv[m].nunique()), mse_v3=mse3, muc_giam=goc[j],
                        lo=np.percentile(bs[:, j], 2.5), hi=np.percentile(bs[:, j], 97.5), phan_tram_mse_v3=goc[j] / mse3 * 100))
    hieu = bs[:, 0] - bs[:, 2]
    say(f"    Hiệu ({ten_nhom[0]} − {ten_nhom[2]}): {vn(goc[0] - goc[2])} {khoang(hieu)} | tỉ số {vn(goc[0] / goc[2], 2)} lần "
        f"(bootstrap: trung vị {vn(np.median(bs[:, 0] / bs[:, 2]), 2)}, {vn((bs[:, 0] >= 2 * bs[:, 2]).mean() * 100, 1)}% số lần ≥ 2)")
    out.append(dict(lat_cat=tieu_de, nhom=f"hiệu: {ten_nhom[0]} − {ten_nhom[2]}", muc_giam=goc[0] - goc[2], lo=np.percentile(hieu, 2.5),
                    hi=np.percentile(hieu, 97.5), ti_so=goc[0] / goc[2]))
    return out


k_md = ba_nhom(mat_do, "mật độ (số tin học trong 500 m)")
rows2 = lat_cat(k_md, ["thưa nhất", "vừa", "dày nhất"], "Phép 2: theo mật độ dữ liệu giá quanh đơn vị")
dai = cv.chieu_dai_don_vi_m.values.astype(float)
k_dai = ba_nhom(dai, "độ dài đơn vị (m)")
rows2 += lat_cat(k_dai, ["ngắn nhất", "vừa", "dài nhất"], "Phép 3: theo độ dài đơn vị")
pd.DataFrame(rows2).to_csv("results/w2/g2_do_re_lat_cat.csv", index=False, encoding="utf-8-sig")

say("\n  Bảng chéo mật độ × độ dài (tin mức đường × phường): số tin | mức giảm MSE của OSM")
rows_c = []
for i, a in enumerate(["thưa nhất", "vừa", "dày nhất"]):
    cells = []
    for j, c in enumerate(["ngắn nhất", "vừa", "dài nhất"]):
        m = (k_md == i) & (k_dai == j)
        cells.append(f"{c}: {int(m.sum()):>5,} | {vn(d2[m].mean())}")
        rows_c.append(dict(mat_do=a, do_dai=c, n=int(m.sum()), muc_giam=d2[m].mean(), mse_v3=e3[m].mean()))
    say(f"    mật độ {a:<10} " + "   ".join(cells))
pd.DataFrame(rows_c).to_csv("results/w2/g2_do_re_bang_cheo.csv", index=False, encoding="utf-8-sig")
say(f"  Tương quan hạng giữa mật độ và độ dài đơn vị (tin mức đường × phường): {vn(pd.Series(mat_do[duong]).corr(pd.Series(dai[duong]), method='spearman'), 3)}")

# ====================== PHÉP 4: tài sản phần CV có đổi giá (cổng của B2) ======================
say("\n===== PHÉP 4. Tài sản phần CV có đổi giá giữa lần đăng đầu và lần đăng cuối =====")
# tài sản = nhóm tài sản mà MỌI tin được giữ đều thuộc phần CV (bỏ nhóm có tin ở tập kiểm tra cuối)
toan_cv = b_all.groupby("nhom_tai_san").tap.agg(lambda s: bool((s == "cv").all()))
ts = b_all.loc[b_all.nhom_tai_san.map(toan_cv).values, ["raw_row", "nhom_tai_san"]]
assert set(ts.raw_row) <= set(cv.raw_row)
G = pd.read_parquet("results/w2/dup_groups_p1.parquet")
G = G[G.raw_row_giu.isin(ts.raw_row)].copy()                         # chỉ nhóm trùng của tin được giữ thuộc phần CV
G["tai_san"] = G.raw_row_giu.map(ts.set_index("raw_row").nhom_tai_san)
raw = pd.read_parquet("data/raw/danang_raw.parquet", columns=["price", "area", "published_at"])
assert isinstance(raw.index, pd.RangeIndex)
raw = raw.loc[G.raw_row.values]                                      # chỉ lấy các tin gốc thuộc nhóm trùng của phần CV
G["gia"] = pd.to_numeric(raw.price, errors="coerce").values
G["dien_tich"] = raw.area.values
G["ngay"] = pd.to_datetime(raw.published_at, format="ISO8601", errors="coerce").values      # đọc ngày như src/w2/p1_build_scope.py dòng 33
assert (G.gia > 0).all()
say(f"Tin gốc thiếu ngày đăng (bỏ khỏi phép đếm): {int(G.ngay.isna().sum()):,}/{len(G):,}")
G = G[G.ngay.notna()]
G = G.sort_values(["tai_san", "ngay", "raw_row"])
a = G.groupby("tai_san").agg(so_tin=("gia", "size"), so_nhom_trung=("nhom", "nunique"), so_muc_gia=("gia", "nunique"), p1=("gia", "first"), p2=("gia", "last"),
                             dt1=("dien_tich", "first"), dt2=("dien_tich", "last"), ngay1=("ngay", "first"), ngay2=("ngay", "last"))
a["ln_doi"] = np.log(a.p2 / a.p1)
a["so_ngay"] = (a.ngay2 - a.ngay1).dt.days
doi = a.ln_doi.abs() > NGUONG_DOI_GIA
cong = doi & (a.so_ngay >= NGAY_TOI_THIEU)
vua = cong & (a.ln_doi.abs() <= np.log(1.5))
say(f"Tài sản phần CV: {len(a):,} (từ {len(G):,} tin gốc trước khử trùng lặp)")
say(f"  có từ 2 tin gốc: {int((a.so_tin >= 2).sum()):,}")
say(f"  có từ 2 mức giá (bất kể ngày): {int((a.so_muc_gia >= 2).sum()):,}")
say(f"  giá tin đầu khác giá tin cuối (|ln P2/P1| > {vn(NGUONG_DOI_GIA, 3)}): {int(doi.sum()):,}")
say(f"  ... và hai tin cách nhau ≥ {NGAY_TOI_THIEU} ngày  →  SỐ ÁP CỔNG B2: {int(cong.sum()):,}")
say(f"  ... sau khi bỏ thay đổi quá 50% (P2/P1 > 1,5 hoặc < 1/1,5): {int(vua.sum()):,} (bỏ {int((cong & ~vua).sum()):,})")
say(f"  Trong {int(cong.sum()):,} tài sản áp cổng: nối qua một nhóm trùng {int((cong & (a.so_nhom_trung == 1)).sum()):,}; qua liên kết nhóm tài sản (≥ 2 nhóm trùng) {int((cong & (a.so_nhom_trung >= 2)).sum()):,}")
say(f"  Diện tích tin đầu và tin cuối lệch quá 1%: {int((cong & ((a.dt2 / a.dt1 - 1).abs() > 0.01)).sum()):,}")
if vua.sum():
    v = a.loc[vua]
    say(f"  Mô tả {int(vua.sum()):,} tài sản dùng được: số ngày giữa hai tin trung vị {int(v.so_ngay.median())} (phân vị 25–75%: {int(v.so_ngay.quantile(.25))}–{int(v.so_ngay.quantile(.75))}); "
        f"|thay đổi giá| trung vị {vn((np.exp(v.ln_doi.abs().median()) - 1) * 100, 1)}%; hạ giá {vn((v.ln_doi < 0).mean() * 100, 1)}%, tăng giá {vn((v.ln_doi > 0).mean() * 100, 1)}%")
a.assign(doi_gia=doi, ap_cong=cong, dung_duoc=vua)[a.so_tin >= 2].reset_index().to_csv("results/w2/g2_do_re_doi_gia.csv", index=False, encoding="utf-8-sig")
say("\nXong. Không học mô hình nào; không đọc tập kiểm tra cuối.")

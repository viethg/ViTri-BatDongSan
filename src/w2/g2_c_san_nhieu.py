# Thế hệ 2, C1: sàn nhiễu của giá rao. Đặc tả: docs/w2/specs/C_trong_don_vi.md phần C1. Quy ước: docs/w2/specs/00_quy_uoc_chung.md.
# KHÔNG học mô hình nào. Chỉ phần CV (43.187 tin).
#   1. Khử xu hướng tháng: hồi quy y theo hiệu ứng cố định đơn vị (unit_cv) + biến giả tháng + ln_area × (nhà/đất) + biến giả loại hình;
#      τ_m = hệ số tháng m (gốc: tháng đầu), sai số chuẩn vững theo cụm nhom_don_vi; bản riêng nhà, riêng đất (độ nhạy).
#   2. W = phương sai sai số trong đơn vị của v6 (OOF s42) = Σ(r − r̄_đơn vị)² / (n − số đơn vị). Cũng W riêng trên các tin có mặt trong cặp mức 3.
#   3. Phép đo L (cận dưới của σ²_tin): tài sản phần CV có tin đầu và tin cuối cách nhau ≥ 14 ngày; Δ = hiệu ln(giá/m²) − hiệu τ; L = ½ trung bình Δ².
#      Ba bản (chính khử xu hướng; không khử; bỏ |Δ| > ln 1,5) + nhóm tài sản đổi giá (KHÔNG phải cận).
#   4. Phép đo U (cận trên): cặp "sinh đôi" khác tài sản cùng đơn vị, ghép 1–1 tất định ở ba mức; U_y = ½ TB (hiệu y*)², U_r = ½ TB (hiệu sai số OOF v6)².
#   5. Bảng kết luận và luật N1–N3.
# Các lựa chọn mà đặc tả chưa nói rõ đã ghi trước khi chạy ở decision_log.md, điểm 52–53 (mục 15/11/2026 chiều tối).
# LƯU Ý: phép đo U ở mức 2 và 3 dùng lớp vi_tri của C2.1 CHƯA ĐƯỢC KIỂM (chưa có nhãn đọc tay); L, W, U mức 1 và N1 thì không dùng.
# Chạy từ thư mục dự án:
#   python src/w2/g2_c_san_nhieu.py --kiem   chỉ phép thử hàm thuần, không đụng dữ liệu
#   python src/w2/g2_c_san_nhieu.py          chạy thật
# Đầu ra: results/w2/g2_c_san_nhieu_{tau,W,L,U,ket_luan,thanh_phan_cap}.csv; results/w2/oof_g2/c_san_nhieu_cap.parquet; nhật ký results/w2/log_g2_c_san_nhieu.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd

LN5, LN15 = np.log(5), np.log(1.5)
NGUONG_DOI_GIA = 0.005            # |ln(giá cuối/giá đầu)| > mức này mới là "đổi giá" (như phép 4 của g2_do_re.py)
NGAY_TOI_THIEU = 14               # tài sản đăng lại: tin đầu và tin cuối cách nhau ≥ 14 ngày
NGAY_GHEP = 30                    # cặp sinh đôi: ngày đăng cách nhau ≤ 30 ngày ("không quá 1 tháng")
DL_DIEN_TICH = 0.05               # |hiệu ln diện tích| ≤ 0,05
DL_MET = 0.5                      # mặt tiền và độ rộng đường lệch ≤ 0,5 m (mức 3)
EPS = 1e-9


# ---------------------------------------------------------------------------------------------------------------
# Hàm thuần
# ---------------------------------------------------------------------------------------------------------------
def hoi_quy_thang(y, don_vi, thang, x_khac, cum):
    """Hồi quy y theo hiệu ứng cố định đơn vị + biến giả tháng (tháng nhỏ nhất làm gốc) + các cột của x_khac (DataFrame).
    Ước bằng phép trừ trung bình theo đơn vị rồi bình phương nhỏ nhất; sai số chuẩn vững theo cụm `cum`.
    Trả DataFrame (index = tháng, cột tau, se, n); tháng gốc có tau = 0, se = 0."""
    import statsmodels.api as sm
    y, don_vi, thang, cum = (np.asarray(v) for v in (y, don_vi, thang, cum))
    th = np.sort(pd.unique(thang))
    X = pd.DataFrame({f"t{m}": (thang == m).astype(float) for m in th[1:]})
    if x_khac is not None and x_khac.shape[1]:
        X = pd.concat([X, x_khac.reset_index(drop=True).astype(float)], axis=1)
    Xd = X - X.groupby(don_vi).transform("mean")
    yd = pd.Series(y, dtype=float) - pd.Series(y, dtype=float).groupby(don_vi).transform("mean")
    kq = sm.OLS(yd.values, Xd.values).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(cum)[0]})
    k = len(th) - 1
    out = pd.DataFrame({"tau": np.r_[0.0, kq.params[:k]], "se": np.r_[0.0, kq.bse[:k]],
                        "n": [int((thang == m).sum()) for m in th]}, index=th)
    out.index.name = "thang_idx"
    return out


def tong_binh_phuong_trong(r, don_vi):
    """(SS, n, J): SS = Σ(r − r̄_đơn vị)², n = số tin, J = số đơn vị."""
    s = pd.DataFrame({"u": np.asarray(don_vi), "r": np.asarray(r, float)})
    g = s.groupby("u").r.agg(["sum", "count"])
    q = s.assign(r2=s.r ** 2).groupby("u").r2.sum()
    ss = float((q - g["sum"] ** 2 / g["count"]).sum())
    return ss, int(g["count"].sum()), int(len(g))


def phuong_sai_trong(r, don_vi):
    """W = SS / (n − J)."""
    ss, n, j = tong_binh_phuong_trong(r, don_vi)
    return ss / (n - j)


def w_theo_nhom(r, don_vi, ma_nhom, n_nhom):
    """Theo từng nhóm đơn vị (ma_nhom: mã số nguyên 0..n_nhom−1 của nhóm mà tin thuộc; mỗi đơn vị thuộc đúng một nhóm):
    mảng (SS, n, J) độ dài n_nhom (tổng số nhóm của bootstrap, kể cả nhóm không có tin nào trong tập đang xét), để bootstrap theo nhóm:
    W_b = (Wb @ SS) / (Wb @ n − Wb @ J)."""
    s = pd.DataFrame({"u": np.asarray(don_vi), "r": np.asarray(r, float), "g": np.asarray(ma_nhom)})
    assert (s.groupby("u").g.nunique() == 1).all(), "một đơn vị thuộc hai nhóm"
    ng = int(n_nhom)
    assert s.g.max() < ng
    q = s.assign(r2=s.r ** 2).groupby("u").agg(sr=("r", "sum"), n=("r", "size"), r2=("r2", "sum"), g=("g", "first"))
    ss_u = q.r2 - q.sr ** 2 / q.n
    return (np.bincount(q.g, weights=ss_u.values, minlength=ng), np.bincount(q.g, weights=q.n.values, minlength=ng),
            np.bincount(q.g, minlength=ng).astype(float))


def ghep_cap(tang, ln_dien_tich, scope_row, kiem_cap):
    """Ghép 1–1 tất định. tang: nhãn tầng (số nguyên) của từng tin; chỉ tin cùng tầng mới được xét. kiem_cap(i, j) → bool (i, j là vị trí trong mảng đầu vào).
    Trong mỗi tầng: xếp theo (ln_dien_tich, scope_row); duyệt từ đầu; hai tin liền nhau thỏa kiem_cap thì thành một cặp và cùng bị loại khỏi lượt duyệt tiếp,
    nếu không thì sang tin kế. Trả list (i, j) với i đứng trước j trong thứ tự xếp. Mỗi tin vào nhiều nhất một cặp."""
    tang, ln_dien_tich, scope_row = np.asarray(tang), np.asarray(ln_dien_tich), np.asarray(scope_row)
    o = np.lexsort((scope_row, ln_dien_tich, tang))               # khóa cuối cùng (tang) là khóa chính
    cap, k = [], 0
    while k < len(o) - 1:
        i, j = o[k], o[k + 1]
        if tang[i] == tang[j] and kiem_cap(i, j):
            cap.append((i, j))
            k += 2
        else:
            k += 1
    return cap


def tinh_L(delta):
    """L = ½ × trung bình của Δ²."""
    return 0.5 * float(np.mean(np.square(delta)))


# ---------------------------------------------------------------------------------------------------------------
# Phép thử
# ---------------------------------------------------------------------------------------------------------------
def kiem():
    ok_all = []

    def bao(ten, ok, ct=""):
        ok_all.append(bool(ok))
        print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {ten}{(': ' + ct) if ct else ''}", flush=True)

    # 1. phương sai trong đơn vị, tính tay: A {1,3}, B {2}, C {0,4,2} → SS = 2 + 0 + 8 = 10; n = 6; J = 3; W = 10/3
    r, u = [1, 3, 2, 0, 4, 2], list("AABCCC")
    ss, n, j = tong_binh_phuong_trong(r, u)
    bao("Phương sai trong đơn vị, tính tay", abs(ss - 10) < 1e-12 and n == 6 and j == 3 and abs(phuong_sai_trong(r, u) - 10 / 3) < 1e-12, f"SS {ss}, n {n}, J {j}, W {phuong_sai_trong(r, u):.6f} (phải 10; 6; 3; 3,333333)")
    # 2. bootstrap theo nhóm với trọng số 1 cho đúng W; với trọng số nguyên bằng cách nhân bản nhóm
    rng = np.random.default_rng(0)
    r = rng.normal(size=300); u = rng.integers(0, 40, 300); g = u // 4                      # 40 đơn vị, 10 nhóm (đơn vị nằm gọn trong nhóm)
    ss_g, n_g, j_g = w_theo_nhom(r, u, g, 10)
    bao("W theo nhóm, trọng số 1 = W toàn phần", abs(ss_g.sum() / (n_g.sum() - j_g.sum()) - phuong_sai_trong(r, u)) < 1e-12)
    m_ = g < 6                                                                               # tập con chỉ gồm nhóm 0–5: vẫn trả mảng độ dài 10 (nhóm 6–9 rỗng)
    ss_s, n_s, j_s = w_theo_nhom(r[m_], u[m_], g[m_], 10)
    bao("W theo nhóm trên tập con: mảng đủ độ dài, nhóm rỗng bằng 0", len(ss_s) == 10 and (n_s[6:] == 0).all() and abs(ss_s.sum() / (n_s.sum() - j_s.sum()) - phuong_sai_trong(r[m_], u[m_])) < 1e-12)
    w = np.array([2, 0, 1, 3, 1, 0, 1, 1, 2, 1], float)
    ok = True
    mo = np.concatenate([np.flatnonzero(g == k) for k in range(10) for _ in range(int(w[k]))])
    u_moi = np.concatenate([u[g == k] + 1000 * (c + 1) for k in range(10) for c in range(int(w[k]))])    # đánh số lại đơn vị cho từng bản sao
    r_moi = np.concatenate([r[g == k] for k in range(10) for _ in range(int(w[k]))])
    bao("W bootstrap theo nhóm = W trên mẫu nhân bản", abs((w @ ss_g) / (w @ n_g - w @ j_g) - phuong_sai_trong(r_moi, u_moi)) < 1e-12)
    # 3. hồi quy hiệu ứng cố định: đơn vị đắt có nhiều tin ở tháng muộn → hồi quy gộp lệch, có hiệu ứng cố định ra đúng τ
    rng = np.random.default_rng(42)
    tau_that = np.array([0, .02, .05, .04, .09])
    J = 600; mj = rng.integers(6, 12, J); uj = rng.normal(0, .3, J)
    dv = np.repeat(np.arange(J), mj)
    th = np.array([rng.choice(5, p=np.exp(3 * np.arange(5) * uj[j]) / np.exp(3 * np.arange(5) * uj[j]).sum()) for j in dv])
    x = rng.normal(size=len(dv))
    y = uj[dv] + tau_that[th] + 0.10 * x + rng.normal(0, .05, len(dv))
    kq = hoi_quy_thang(y, dv, th, pd.DataFrame({"x": x}), dv // 5)
    sai = np.abs(kq.tau.values - tau_that).max()
    gop = np.linalg.lstsq(np.column_stack([np.ones(len(y)), x] + [(th == m).astype(float) for m in range(1, 5)]), y, rcond=None)[0][2:]
    sai_gop = np.abs(gop - tau_that[1:]).max()
    bao("Hồi quy hiệu ứng cố định ra đúng τ (dữ liệu giả, hiệu ứng đơn vị tương quan với tháng)", sai < 0.02 and sai_gop > 0.05 and (kq.se.values[1:] > 0).all(),
        f"lệch lớn nhất của FE {sai:.4f} (< 0,02); lệch của hồi quy gộp không có FE {sai_gop:.4f} (> 0,05); se {np.round(kq.se.values[1:], 4)}")
    bao("τ thật nằm trong 4 sai số chuẩn", bool((np.abs(kq.tau.values[1:] - tau_that[1:]) < 4 * kq.se.values[1:]).all()))
    # 4. ghép cặp
    ln_a = np.array([0.00, 0.01, 0.02, 0.00, 0.50, 0.51, 0.52, 0.53, 0.30])
    tang = np.array([0, 0, 0, 1, 2, 2, 2, 2, 3])
    sr = np.arange(9)
    ok_ = lambda i, j: not (i == 0 and j == 1) and not (i == 1 and j == 0)                  # cặp (0,1) bị cấm
    cap = ghep_cap(tang, ln_a, sr, ok_)
    bao("Ghép: (0,1) bị cấm thì tin 0 bỏ, ghép (1,2); tầng 2 ghép (4,5) và (6,7); tin lẻ không ghép", sorted(map(tuple, cap)) == [(1, 2), (4, 5), (6, 7)], f"{sorted((int(i), int(j)) for i, j in cap)}")
    bao("Mỗi tin vào nhiều nhất một cặp", len(set(sum(map(list, cap), []))) == 2 * len(cap))
    perm = np.random.default_rng(3).permutation(9)                                           # đảo thứ tự đầu vào: cùng các cặp (theo scope_row)
    cap2 = ghep_cap(tang[perm], ln_a[perm], sr[perm], lambda i, j: ok_(perm[i], perm[j]))
    bao("Ghép tất định, không phụ thuộc thứ tự đầu vào", sorted(tuple(sorted((perm[i], perm[j]))) for i, j in cap2) == sorted(tuple(sorted(c)) for c in cap))
    # hòa ln_dien_tich: xếp theo scope_row tăng dần: scope_row 0 ở vị trí 3, 1 ở vị trí 1, 2 ở vị trí 2, 3 ở vị trí 0
    # → thứ tự duyệt là vị trí 3, 1, 2, 0 → cặp (3,1) và (2,0) → tập {1,3}, {0,2}
    cap3 = ghep_cap(np.zeros(4, int), np.zeros(4), np.array([3, 1, 2, 0]), lambda i, j: True)
    got3 = sorted(tuple(sorted(int(v) for v in c)) for c in cap3)
    bao("Hòa diện tích thì xếp theo scope_row", got3 == [(0, 2), (1, 3)], f"{got3} (phải [(0, 2), (1, 3)])")
    # 5. L
    bao("L = ½ trung bình Δ²", abs(tinh_L([0.1, -0.2, 0.0]) - 0.5 * (0.01 + 0.04) / 3) < 1e-15)
    print(f"\nTổng: {sum(ok_all)}/{len(ok_all)} phép thử đạt.")
    return all(ok_all)


if __name__ == "__main__" and "--kiem" in sys.argv:
    sys.exit(0 if kiem() else 1)

# ---------------------------------------------------------------------------------------------------------------
# Chạy thật
# ---------------------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    import time
    from eval_lib import load_p1, read_oof
    from g2_b1_lib import Log, vn, so, pct, ma_tran_bs, bs_tb, ci, SEED

    T0 = time.time()
    say = Log("results/w2/log_g2_c_san_nhieu.txt")
    say("C1: sàn nhiễu của giá rao. Không học mô hình nào. Chỉ phần CV.")

    # ---------- dữ liệu: chỉ phần CV ----------
    b_all = load_p1(with_osm=False)
    assert len(b_all) == 51511
    vt = pd.read_parquet("data/interim/vi_tri_vi_mo_p1.parquet")
    assert (vt.scope_row.values == b_all.scope_row.values).all() and (vt.id.values == b_all.id.values).all()
    b_all["vi_tri"], b_all["mt_kem_so"] = vt.vi_tri.values, vt.mt_kem_so.values
    cv = b_all[b_all.tap == "cv"].reset_index(drop=True)
    assert len(cv) == 43187 and (cv.tap == "cv").all()
    # chỉ cờ tap và khóa nhóm của mọi tin (không nội dung) để biết tài sản nào gồm toàn tin phần CV, như phép 4 của g2_do_re.py
    toan_cv = b_all.groupby("nhom_tai_san").tap.agg(lambda s: bool((s == "cv").all()))
    ts = b_all.loc[b_all.nhom_tai_san.map(toan_cv).values, ["raw_row", "nhom_tai_san"]]
    del b_all
    assert set(ts.raw_row) <= set(cv.raw_row)
    n = len(cv)
    y = cv.y.values
    oof = read_oof("results/w2/oof_p1/v6__fold_don_vi_s42.parquet").set_index("scope_row").loc[cv.scope_row]
    assert np.allclose(oof.y.values, y) and oof.pred.notna().all()
    r = y - oof.pred.values                                         # sai số OOF của v6, kịch bản s42
    say(f"Phần CV {so(n)} tin, {so(cv.unit_cv.nunique())} đơn vị, {so(cv.nhom_don_vi.nunique())} nhóm đơn vị, {so(cv.nhom_tai_san.nunique())} nhóm tài sản; "
        f"R² của v6 s42 trên phần CV {vn(1 - (r ** 2).sum() / ((y - y.mean()) ** 2).sum())} (sổ kết quả 0,8410)")

    # tin gốc của các nhóm trùng thuộc tài sản phần CV
    G = pd.read_parquet("results/w2/dup_groups_p1.parquet")
    G = G[G.raw_row_giu.isin(ts.raw_row)].copy()
    G["tai_san"] = G.raw_row_giu.map(ts.set_index("raw_row").nhom_tai_san)
    assert set(G.raw_row_giu) <= set(cv.raw_row)
    raw = pd.read_parquet("data/raw/danang_raw.parquet", columns=["price", "area", "published_at"])
    assert isinstance(raw.index, pd.RangeIndex)
    can = np.union1d(cv.raw_row.values, G.raw_row.values)           # chỉ các tin gốc thuộc phần CV (tin được giữ và tin trong nhóm trùng của chúng)
    raw = raw.iloc[can].copy()
    raw["ngay"] = pd.to_datetime(raw.published_at, format="ISO8601", errors="coerce")
    raw["gia"] = pd.to_numeric(raw.price, errors="coerce")
    raw["dt"] = pd.to_numeric(raw.area, errors="coerce")
    raw["thang"] = ((raw.ngay.dt.year - 2025) * 12 + raw.ngay.dt.month - 6)
    raw["ngay_so"] = (raw.ngay - pd.Timestamp("2025-01-01")).dt.days
    # kiểm: giá/m² từ tin gốc của tin được giữ khớp y; tháng đăng khớp thang_idx
    kg = raw.loc[cv.raw_row.values]
    chk = np.log(kg.gia.values / kg.dt.values / 1e6) - y
    ok_t = kg.thang.notna().values
    say(f"Kiểm: ln(price/area/1e6) của tin gốc so với y: lệch tuyệt đối lớn nhất {np.nanmax(np.abs(chk)):.2e}; tin được giữ thiếu ngày đăng {so((~ok_t).sum())}; "
        f"tháng từ ngày đăng khác thang_idx: {so((kg.thang.values[ok_t] != cv.thang_idx.values[ok_t]).sum())}")
    assert np.nanmax(np.abs(chk)) < 1e-6, "giá/m² của tin gốc không khớp y"
    ngay_giu = kg.ngay_so.values.astype(float)

    # ====================== 1. Khử xu hướng tháng ======================
    say("\n===== 1. Khử xu hướng tháng: hiệu ứng cố định đơn vị + biến giả tháng + ln diện tích × nhà/đất + biến giả loại hình =====")
    nha = (cv.la_dat.values == 0)
    X_all = pd.DataFrame({"ln_dt_nha": cv.ln_area.values * nha, "ln_dt_dat": cv.ln_area.values * ~nha,
                          "bt": (cv.loai == "Biệt thự/Nhà liền kề").astype(float).values, "sh": (cv.loai == "Shophouse").astype(float).values,
                          "dat": (~nha).astype(float)})
    tau_c = hoi_quy_thang(y, cv.unit_cv.values, cv.thang_idx.values, X_all, cv.nhom_don_vi.values)
    m_n, m_d = nha, ~nha
    tau_n = hoi_quy_thang(y[m_n], cv.unit_cv.values[m_n], cv.thang_idx.values[m_n], X_all.loc[m_n, ["ln_dt_nha", "bt", "sh"]], cv.nhom_don_vi.values[m_n])
    tau_d = hoi_quy_thang(y[m_d], cv.unit_cv.values[m_d], cv.thang_idx.values[m_d], X_all.loc[m_d, ["ln_dt_dat"]], cv.nhom_don_vi.values[m_d])
    nhan = lambda m: f"{(m + 5) % 12 + 1:02d}/{2025 + (m + 5) // 12}"
    say("   Tháng (gốc = tháng đầu, τ = 0); τ [sai số chuẩn vững theo cụm nhóm đơn vị]; n tin")
    say(f"   {'tháng':<8}{'n chung':>8}  {'τ chung':>20}  {'n nhà':>7}  {'τ nhà':>20}  {'n đất':>7}  {'τ đất':>20}")
    for m in tau_c.index:
        say(f"   {nhan(m):<8}{so(tau_c.n[m]):>8}  {vn(tau_c.tau[m], 4):>9} [{vn(tau_c.se[m], 4)}]  {so(tau_n.n[m]):>7}  {vn(tau_n.tau[m], 4):>9} [{vn(tau_n.se[m], 4)}]  "
            f"{so(tau_d.n[m]):>7}  {vn(tau_d.tau[m], 4):>9} [{vn(tau_d.se[m], 4)}]")
    pd.DataFrame({"thang_idx": tau_c.index, "thang": [nhan(m) for m in tau_c.index], "n_chung": tau_c.n.values, "tau_chung": tau_c.tau.values, "se_chung": tau_c.se.values,
                  "n_nha": tau_n.n.values, "tau_nha": tau_n.tau.values, "se_nha": tau_n.se.values, "n_dat": tau_d.n.values, "tau_dat": tau_d.tau.values,
                  "se_dat": tau_d.se.values}).to_csv("results/w2/g2_c_san_nhieu_tau.csv", index=False, encoding="utf-8-sig")
    TAU = {"chung": tau_c.tau.to_dict(), "nha": tau_n.tau.to_dict(), "dat": tau_d.tau.to_dict()}
    assert set(raw.thang.dropna().astype(int)) <= set(TAU["chung"]), "có tháng đăng ngoài các tháng đã ước τ"
    tau_th = lambda m, loai="chung": np.array([TAU[loai][int(k)] for k in m])
    ystar = y - tau_th(cv.thang_idx.values)                         # giá đã khử xu hướng (τ chung)
    ystar_r = y - np.where(nha, tau_th(cv.thang_idx.values, "nha"), tau_th(cv.thang_idx.values, "dat"))   # bản τ riêng nhà/đất (độ nhạy)

    # ---------- bootstrap theo nhóm đơn vị ----------
    g_tin, W = ma_tran_bs(cv.nhom_don_vi.values)
    NG = W.shape[1]
    ma_nhom, uni_nhom = pd.factorize(cv.nhom_don_vi.values)
    assert (ma_nhom == g_tin).all()
    nhom_ma = pd.Series(np.arange(NG), index=uni_nhom)
    say(f"\nBootstrap: {W.shape[0]} lần, lấy mẫu lại {so(NG)} nhóm đơn vị, seed {SEED}")

    # ====================== 2. W ======================
    say("\n===== 2. W: phương sai sai số trong đơn vị của v6 (OOF s42) =====")
    ss, nn, JJ = tong_binh_phuong_trong(r, cv.unit_cv.values)
    Wval = ss / (nn - JJ)
    sg, ng_, jg_ = w_theo_nhom(r, cv.unit_cv.values, g_tin, NG)
    W_bs = (W @ sg) / (W @ ng_ - W @ jg_)
    say(f"   W = {vn(Wval, 5)} [{vn(ci(W_bs)[0], 5)}; {vn(ci(W_bs)[1], 5)}]  (SS {vn(ss, 1)}; n {so(nn)}; số đơn vị {so(JJ)}; n − J = {so(nn - JJ)})")
    say(f"   Để so: phương sai toàn phần của sai số {vn(r.var(ddof=0), 5)}; đơn vị chỉ 1 tin: {so((cv.unit_cv.value_counts() == 1).sum())}")

    # ====================== 3. Phép đo L ======================
    say("\n===== 3. Phép đo L: tin đăng lại của cùng tài sản → cận dưới =====")
    G = G.merge(raw[["gia", "dt", "ngay", "thang", "ngay_so"]], left_on="raw_row", right_index=True, how="left")
    say(f"   Tài sản phần CV: {so(G.tai_san.nunique())}, từ {so(len(G))} tin gốc trước khử trùng lặp; tin gốc thiếu ngày đăng (bỏ): {so(G.ngay.isna().sum())}")
    assert (G.gia.dropna() > 0).all() and (G.dt.dropna() > 0).all()
    G = G[G.ngay.notna()].sort_values(["tai_san", "ngay", "raw_row"])
    A = G.groupby("tai_san").agg(so_tin=("gia", "size"), gia1=("gia", "first"), gia2=("gia", "last"), dt1=("dt", "first"), dt2=("dt", "last"),
                                 ngay1=("ngay_so", "first"), ngay2=("ngay_so", "last"), th1=("thang", "first"), th2=("thang", "last"))
    A["so_ngay"] = A.ngay2 - A.ngay1
    A["d_tho"] = np.log(A.gia2 / A.dt2) - np.log(A.gia1 / A.dt1)             # hiệu ln(giá/m²) tin cuối − tin đầu
    A["doi_gia"] = np.abs(np.log(A.gia2 / A.gia1)) > NGUONG_DOI_GIA
    la_dat_ts = cv.groupby("nhom_tai_san").la_dat.first()
    nhom_ts = cv.groupby("nhom_tai_san").nhom_don_vi.first()
    A["la_dat"] = A.index.map(la_dat_ts).values
    A["nhom_ma"] = nhom_ma.loc[A.index.map(nhom_ts).values].values
    A["d_chinh"] = A.d_tho - (tau_th(A.th2) - tau_th(A.th1))
    A["d_rieng"] = A.d_tho - (np.where(A.la_dat == 0, tau_th(A.th2, "nha") - tau_th(A.th1, "nha"), tau_th(A.th2, "dat") - tau_th(A.th1, "dat")))
    say(f"   Tài sản có từ 2 tin gốc: {so((A.so_tin >= 2).sum())}; có tin đầu và tin cuối cách nhau ≥ {NGAY_TOI_THIEU} ngày: {so((A.so_ngay >= NGAY_TOI_THIEU).sum())}")
    L = A[A.so_ngay >= NGAY_TOI_THIEU].copy()                                  # giữ cả tài sản không đổi giá
    say(f"   Mẫu L: {so(len(L))} tài sản (trong đó đổi giá |ln(giá cuối/giá đầu)| > {vn(NGUONG_DOI_GIA, 3)}: {so(L.doi_gia.sum())}; không đổi giá {so((~L.doi_gia).sum())}); "
        f"số ngày giữa tin đầu và tin cuối: trung vị {int(L.so_ngay.median())}, phân vị 25–75% {int(L.so_ngay.quantile(.25))}–{int(L.so_ngay.quantile(.75))}; "
        f"diện tích tin đầu và tin cuối lệch quá 1%: {so(((L.dt2 / L.dt1 - 1).abs() > 0.01).sum())}")
    say(f"   Tài sản: nhà {so((L.la_dat == 0).sum())}, đất {so((L.la_dat == 1).sum())}")

    def l_ci(mask, cot):
        d = L.loc[mask, cot].values
        v = 0.5 * d ** 2
        bs = bs_tb(v, L.loc[mask, "nhom_ma"].values, W)
        return tinh_L(d), ci(bs), int(mask.sum())

    tat = np.ones(len(L), bool)
    ban = [("L chính (khử xu hướng)", tat, "d_chinh"), ("L không khử xu hướng", tat, "d_tho"),
           ("L bỏ |Δ| > ln 1,5 (khử xu hướng)", (L.d_chinh.abs() <= LN15).values, "d_chinh"),
           ("(độ nhạy) L chính, τ riêng nhà/đất", tat, "d_rieng"),
           ("(KHÔNG PHẢI CẬN) L chỉ trên tài sản đổi giá, khử xu hướng", L.doi_gia.values, "d_chinh"),
           ("(mô tả) L chỉ trên tài sản không đổi giá, khử xu hướng", ~L.doi_gia.values, "d_chinh")]
    rows_L = []
    for ten_, m_, cot in ban:
        v_, (lo_, hi_), n_ = l_ci(m_, cot)
        say(f"   {ten_:<62} {vn(v_, 5)} [{vn(lo_, 5)}; {vn(hi_, 5)}]  ({so(n_)} tài sản)")
        rows_L.append(dict(phien_ban=ten_, n_tai_san=n_, L=v_, lo=lo_, hi=hi_))
    nb = int((L.d_chinh.abs() > LN15).sum())
    say(f"   (bản bỏ lớn: bỏ {so(nb)} tài sản có |Δ| > ln 1,5)")
    L_chinh = rows_L[0]["L"]
    pd.DataFrame(rows_L).to_csv("results/w2/g2_c_san_nhieu_L.csv", index=False, encoding="utf-8-sig")

    # ====================== 4. Phép đo U ======================
    say("\n===== 4. Phép đo U: cặp 'sinh đôi' khác tài sản trên cùng đường → cận trên =====")
    say("   LƯU Ý: mức 2 và 3 dùng lớp vi_tri của C2.1, chưa được kiểm bằng nhãn đọc tay.")
    ln_a, srow = cv.ln_area.values, cv.scope_row.values
    nts = pd.factorize(cv.nhom_tai_san.values)[0]
    fl, fw, rw = cv.floor_count.values.astype(float), cv.frontage_width.values.astype(float), cv.road_width.values.astype(float)
    lo_goc = cv.co_lo_goc.values
    vi = cv.vi_tri.values
    kiem_ngay = ~np.isnan(ngay_giu)
    say(f"   Tin có ngày đăng (được ghép): {so(kiem_ngay.sum())}/{so(n)}")

    def cap_chung(i, j):
        return (nts[i] != nts[j] and abs(ln_a[i] - ln_a[j]) <= DL_DIEN_TICH + EPS and abs(ngay_giu[i] - ngay_giu[j]) <= NGAY_GHEP + EPS)

    def cap_muc3(i, j):
        return cap_chung(i, j) and abs(fw[i] - fw[j]) <= DL_MET + EPS and abs(rw[i] - rw[j]) <= DL_MET + EPS

    def ghep_muc(muc):
        hop_le = kiem_ngay.copy()
        khoa = [cv.unit_cv.values, cv.loai.values]
        if muc >= 2:
            hop_le &= ~nha | ~np.isnan(fl)                                    # nhà phải có số tầng
            khoa += [vi, np.where(nha, np.nan_to_num(fl, nan=-1), -2)]
        if muc >= 3:
            hop_le &= ~np.isnan(fw) & ~np.isnan(rw)
            khoa += [lo_goc]
        idx = np.flatnonzero(hop_le)
        tang = pd.DataFrame({f"k{c}": pd.Series(k).iloc[idx].values for c, k in enumerate(khoa)}).groupby(list(f"k{c}" for c in range(len(khoa))), dropna=False).ngroup().values
        kc = cap_muc3 if muc == 3 else cap_chung
        cap = ghep_cap(tang, ln_a[idx], srow[idx], lambda i, j: kc(idx[i], idx[j]))
        a_, b_ = idx[[c[0] for c in cap]], idx[[c[1] for c in cap]]
        assert len(set(a_) | set(b_)) == 2 * len(cap), "một tin vào hai cặp"
        assert (cv.unit_cv.values[a_] == cv.unit_cv.values[b_]).all() and (nts[a_] != nts[b_]).all() and (cv.loai.values[a_] == cv.loai.values[b_]).all()
        assert (np.abs(ngay_giu[a_] - ngay_giu[b_]) <= NGAY_GHEP + EPS).all() and (np.abs(ln_a[a_] - ln_a[b_]) <= DL_DIEN_TICH + EPS).all()
        if muc >= 2:
            assert (vi[a_] == vi[b_]).all() and (~nha[a_] | (fl[a_] == fl[b_])).all()
        if muc >= 3:
            assert (lo_goc[a_] == lo_goc[b_]).all() and (np.abs(fw[a_] - fw[b_]) <= DL_MET + EPS).all() and (np.abs(rw[a_] - rw[b_]) <= DL_MET + EPS).all()
        return a_, b_, len(idx)

    nhom_A = ((cv.vi_tri == "MT") & cv.mt_kem_so).values
    PAIRS, rows_U, rows_tp = {}, [], []
    for muc, mo_ta in [(1, "lỏng"), (2, "vừa"), (3, "chặt")]:
        a_, b_, n_hop_le = ghep_muc(muc)
        PAIRS[muc] = (a_, b_)
        dy, dyr, dr = ystar[a_] - ystar[b_], ystar_r[a_] - ystar_r[b_], r[a_] - r[b_]
        gp = g_tin[a_]
        la = cv.la_dat.values[a_]
        say(f"\n   --- Mức {muc} ({mo_ta}): {so(n_hop_le)} tin đủ điều kiện xét → {so(len(a_))} cặp, {so(len(set(cv.unit_cv.values[a_])))} đơn vị, {so(2 * len(a_))} tin")
        for nm, m_ in [("tất cả", np.ones(len(a_), bool)), ("nhà", la == 0), ("đất", la == 1)]:
            for pb, mm in [("đầy đủ", m_), ("bỏ cặp |hiệu y*| > ln 5", m_ & (np.abs(dy) <= LN5))]:
                if mm.sum() == 0:
                    continue
                uy, ur, uyr = 0.5 * dy ** 2, 0.5 * dr ** 2, 0.5 * dyr ** 2
                row = dict(muc=muc, nhom=nm, phien_ban=pb, n_cap=int(mm.sum()), n_don_vi=int(len(set(cv.unit_cv.values[a_[mm]]))),
                           U_y=float(uy[mm].mean()), U_r=float(ur[mm].mean()), U_y_tau_rieng=float(uyr[mm].mean()))
                for k_, v_ in [("U_y", uy), ("U_r", ur)]:
                    row[k_ + "_lo"], row[k_ + "_hi"] = ci(bs_tb(v_, gp, W, mm))
                rows_U.append(row)
                say(f"      {nm:<7}{pb:<28} {so(row['n_cap']):>6} cặp, {so(row['n_don_vi']):>5} đơn vị | U_y {vn(row['U_y'], 5)} [{vn(row['U_y_lo'], 5)}; {vn(row['U_y_hi'], 5)}] | "
                    f"U_r {vn(row['U_r'], 5)} [{vn(row['U_r_lo'], 5)}; {vn(row['U_r_hi'], 5)}] | (độ nhạy U_y τ riêng {vn(row['U_y_tau_rieng'], 5)})")
        say(f"      cặp bị bỏ ở bản lệch quá 5 lần: {so((np.abs(dy) > LN5).sum())}")
        # thành phần cặp theo lớp vi_tri và nhóm A (mô tả; vi_tri chưa kiểm)
        for lop in ["MT", "KIET", "KHONG_RO"]:
            m_ = vi[a_] == lop
            rows_tp.append(dict(muc=muc, lop_vi_tri=lop, n_cap=int(m_.sum()), n_cap_nha=int((m_ & (la == 0)).sum()), n_cap_dat=int((m_ & (la == 1)).sum()),
                                n_cap_co_tin_nhom_A=int((m_ & (nhom_A[a_] | nhom_A[b_])).sum())))
        tp = pd.DataFrame(rows_tp[-3:])
        say("      thành phần cặp theo lớp vi_tri (hai tin cùng lớp ở mức ≥ 2): " + "; ".join(f"{r_.lop_vi_tri} {so(r_.n_cap)}" for r_ in tp.itertuples())
            + f"; cặp có ít nhất một tin thuộc nhóm A (mặt tiền + số): {so(((nhom_A[a_]) | (nhom_A[b_])).sum())}")
        if muc == 1:
            say("      (mức 1 không dùng vi_tri; thành phần trên chỉ để mô tả)")
    U = pd.DataFrame(rows_U)
    U.to_csv("results/w2/g2_c_san_nhieu_U.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(rows_tp).to_csv("results/w2/g2_c_san_nhieu_thanh_phan_cap.csv", index=False, encoding="utf-8-sig")
    from eval_lib import save_oof
    from pathlib import Path
    Path("results/w2/oof_g2").mkdir(exist_ok=True)
    save_oof(pd.concat([pd.DataFrame({"muc": np.int8(m), "scope_row_a": srow[a], "scope_row_b": srow[b_], "hieu_y_sao": (ystar[a] - ystar[b_]).astype("float32"),
                                      "hieu_sai_so": (r[a] - r[b_]).astype("float32")}) for m, (a, b_) in PAIRS.items()], ignore_index=True), "results/w2/oof_g2/c_san_nhieu_cap.parquet")

    # W trên các tin có mặt trong cặp mức 3
    a3, b3 = PAIRS[3]
    tin3 = np.union1d(a3, b3)
    sg3, ng3, jg3 = w_theo_nhom(r[tin3], cv.unit_cv.values[tin3], g_tin[tin3], NG)
    W3 = sg3.sum() / (ng3.sum() - jg3.sum())
    W3_bs = (W @ sg3) / (W @ ng3 - W @ jg3)
    say(f"\n   W tính riêng trên các tin có mặt trong cặp mức 3 ({so(len(tin3))} tin, {so(int(jg3.sum()))} đơn vị): {vn(W3, 5)} [{vn(ci(W3_bs)[0], 5)}; {vn(ci(W3_bs)[1], 5)}] (W toàn phần CV {vn(Wval, 5)})")
    pd.DataFrame([dict(tap="toàn phần CV", n_tin=nn, n_don_vi=JJ, W=Wval, lo=ci(W_bs)[0], hi=ci(W_bs)[1]),
                  dict(tap="tin trong cặp mức 3 (dùng vi_tri chưa kiểm)", n_tin=len(tin3), n_don_vi=int(jg3.sum()), W=W3, lo=ci(W3_bs)[0], hi=ci(W3_bs)[1])]
                 ).to_csv("results/w2/g2_c_san_nhieu_W.csv", index=False, encoding="utf-8-sig")

    # ====================== 5. Bảng kết luận, N1–N3 ======================
    say("\n===== 5. Bảng kết luận =====")
    u = lambda muc, cot: U.query("muc == @muc and nhom == 'tất cả' and phien_ban == 'đầy đủ'")[cot].item()
    Ur3 = u(3, "U_r")
    say(f"   W {vn(Wval, 5)} | L chính {vn(L_chinh, 5)} | L không khử {vn(rows_L[1]['L'], 5)} | L bỏ lớn {vn(rows_L[2]['L'], 5)}")
    for muc in (1, 2, 3):
        say(f"   Mức {muc}: U_y {vn(u(muc, 'U_y'), 5)}; U_r {vn(u(muc, 'U_r'), 5)}" + ("   (dùng vi_tri chưa kiểm)" if muc >= 2 else ""))
    say(f"   Tỉ số L/W {vn(L_chinh / Wval, 4)}; U_r(mức 3)/W {vn(Ur3 / Wval, 4)}; (U_r mức 3 − L)/W {vn((Ur3 - L_chinh) / Wval, 4)}")
    N1 = L_chinh / Wval >= 0.5
    N2 = (Ur3 - L_chinh) / Wval > 0.6
    say("\n   Luật đặt trước:")
    say(f"   N1: L/W = {vn(L_chinh / Wval, 4)} | ngưỡng ≥ 0,5 | {'ĐẠT điều kiện → bỏ C3; C2 chỉ còn mô tả cấu trúc giá' if N1 else 'không thỏa'}")
    say(f"   N2: (U_r mức 3 − L)/W = {vn((Ur3 - L_chinh) / Wval, 4)} | ngưỡng > 0,6 | "
        f"{'ĐẠT điều kiện → \"hai cận cách nhau quá xa; dữ liệu giá rao không xác định được sàn nhiễu; cần giá giao dịch\"' if N2 else 'không thỏa'}  (dùng U_r mức 3: vi_tri chưa kiểm)")
    if not N1 and not N2:
        say(f"   N3 (áp dụng): khoảng [L; U_r mức 3] = [{vn(L_chinh, 5)}; {vn(Ur3, 5)}]; phần W − U_r mức 3 = {vn(Wval - Ur3, 5)} "
            f"({'dương' if Wval - Ur3 > 0 else 'không dương'}) = {vn((Wval - Ur3) / Wval, 4)} của W  (dùng U_r mức 3: vi_tri chưa kiểm)")
    else:
        say(f"   N3: không áp dụng (đã có N1 hoặc N2). Để tham khảo: [L; U_r mức 3] = [{vn(L_chinh, 5)}; {vn(Ur3, 5)}]; W − U_r mức 3 = {vn(Wval - Ur3, 5)}")
    pd.DataFrame([dict(W=Wval, W_lo=ci(W_bs)[0], W_hi=ci(W_bs)[1], L_chinh=L_chinh, L_khong_khu=rows_L[1]["L"], L_bo_lon=rows_L[2]["L"],
                       U_y_muc1=u(1, "U_y"), U_r_muc1=u(1, "U_r"), U_y_muc2=u(2, "U_y"), U_r_muc2=u(2, "U_r"), U_y_muc3=u(3, "U_y"), U_r_muc3=Ur3,
                       L_chia_W=L_chinh / Wval, Ur3_chia_W=Ur3 / Wval, hieu_chia_W=(Ur3 - L_chinh) / Wval, N1=N1, N2=N2, N3=(not N1 and not N2),
                       W_trong_cap_muc3=W3)]).to_csv("results/w2/g2_c_san_nhieu_ket_luan.csv", index=False, encoding="utf-8-sig")
    say(f"\nXong trong {vn(time.time() - T0, 1)} giây. Không học mô hình nào; không đọc tập kiểm tra cuối.")

# w5 Bước 1a (4): khám phá đợt 1, phần không cần LLM (L0, A3, B1, B2, B8, B9, B10) — CHỈ phần kham_pha.
# Giao việc docs/giao_viec/20261204_w5_b1a.md mục 2(4); decision_log.md điểm 429. Kết quả khám phá chỉ để chốt cách đo, không là kết luận.
# KTC 95%: bootstrap 1.000 lần theo nhom_chia (khu), phân tầng theo tỉnh, seed 42; bootstrap CẢ HAI bước của nhóm B.
# Chạy: python src/w5/c1a_kham_pha_dot1.py → results/w5/c1a_kham_pha_dot1.csv, results/w5/log_c1a.txt
import hashlib, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd

SEED, NB = 42, 1000
F_IN, MD5_IN = Path("data/processed/w5/df_cc_b0b.parquet"), "a938b43155983dedacefe74d69b996a4"
F_RX, F_VT = Path("data/processed/w5/dac_diem_regex.parquet"), Path("results/w5/c1a_vi_tri_du_an.csv")
F_OUT, F_LOG = Path("results/w5/c1a_kham_pha_dot1.csv"), Path("results/w5/log_c1a.txt")
HUONG8 = ["Đông", "Tây", "Nam", "Bắc", "Đông Nam", "Đông Bắc", "Tây Nam", "Tây Bắc"]
LOG = None

def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

# ---------------- hồi quy có hiệu ứng cố định dự án (khử trung bình có trọng số trong dự án) ----------------
def fe_ols(y, X, g, w, G):
    """y ~ X + FE(g), trọng số w (đếm bootstrap). Trả (beta, alpha[G], tổng trọng số theo g). Dòng w = 0 không tham gia."""
    sw = np.bincount(g, weights=w, minlength=G)
    ok = sw > 0
    my = np.bincount(g, weights=w * y, minlength=G); my[ok] /= sw[ok]
    MX = np.column_stack([np.bincount(g, weights=w * X[:, j], minlength=G) for j in range(X.shape[1])]); MX[ok] /= sw[ok, None]
    yt, Xt = y - my[g], X - MX[g]
    r = np.sqrt(w)
    beta = np.linalg.lstsq(Xt * r[:, None], yt * r, rcond=None)[0]
    alpha = np.full(G, np.nan); alpha[ok] = my[ok] - MX[ok] @ beta
    return beta, alpha, sw

def wls(y, X, w):
    r = np.sqrt(w); m = w > 0
    return np.linalg.lstsq(X[m] * r[m, None], y[m] * r[m], rcond=None)[0]

def tach4(y, q, p, d, w):
    """Phân rã phương sai lồng nhau quận → phường → dự án → trong dự án, có trừ phần ảo do nhóm ít tin (như vin_phan_ra_pv.py, mở rộng 4 cấp)."""
    m = w > 0; y, q, p, d, w = y[m], q[m], p[m], d[m], w[m]
    N = w.sum(); yb = (w * y).sum() / N
    def mean_by(k):
        s = pd.Series(w).groupby(k).sum(); sy = pd.Series(w * y).groupby(k).sum(); return sy / s, s
    mq, wq = mean_by(q); mp, wp = mean_by(p); md_, wd = mean_by(d)
    p2q = pd.Series(q).groupby(p).first(); d2p = pd.Series(p).groupby(d).first()
    sst = (w * (y - yb) ** 2).sum()
    ssq = (wq * (mq - yb) ** 2).sum()
    ssp = (wp * (mp - mq.reindex(p2q.reindex(mp.index).values).values) ** 2).sum()
    ssd = (wd * (md_ - mp.reindex(d2p.reindex(md_.index).values).values) ** 2).sum()
    ssw = (w * (y - md_.reindex(d).values) ** 2).sum()
    assert np.isclose(ssq + ssp + ssd + ssw, sst)
    Q, P, D = len(mq), len(mp), len(md_); s2 = ssw / (N - D)
    cq, cp, cd = ssq - (Q - 1) * s2, ssp - (P - Q) * s2, ssd - (D - P) * s2
    cw = sst - cq - cp - cd
    return 100 * np.array([cq, cp, cd, cw, ssq, ssp, ssd, ssw]) / sst

def main():
    global LOG
    LOG = open(F_LOG, "w", encoding="utf-8")
    t00 = time.time()
    say(f"===== w5 Bước 1a (4): khám phá đợt 1, phần không cần LLM ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    m = md5(F_IN); say(f"  đầu vào {F_IN.as_posix()} md5 {m}"); assert m == MD5_IN
    say(f"  {F_RX.as_posix()} md5 {md5(F_RX)}; {F_VT.as_posix()} md5 {md5(F_VT)}")
    A = pd.read_parquet(F_IN, columns=["id", "tinh", "phan", "du_an", "khu", "nhom_chia", "y", "area", "bedroom_count", "balcony_direction", "quang_cao", "thang"])
    say("  Toàn bộ theo phần (chưa lọc): " + "; ".join(f"{k} {v:,}" for k, v in A.phan.value_counts().items()))
    S = A[(A.phan == "kham_pha") & (A.du_an != "")].reset_index(drop=True); del A
    assert (S.phan == "kham_pha").all() and (S.du_an != "").all()
    say("  Tin dùng theo phần: " + "; ".join(f"{p} {int((S.phan == p).sum()):,}" for p in ["kham_pha", "kiem_chung", "giu_lai"]) + " (kiem_chung = 0, giu_lai = 0)")
    RX = pd.read_parquet(F_RX, columns=["id", "do_dai_mo_ta", "so_uu_diem"])
    S = S.merge(RX, on="id", how="left", validate="one_to_one"); assert S.so_uu_diem.notna().all()
    VT = pd.read_csv(F_VT, encoding="utf-8-sig", keep_default_na=False, na_values=[""])
    S = S.merge(VT[["tinh", "du_an", "quan_chinh", "phuong_chinh"]], on=["tinh", "du_an"], how="left", validate="many_to_one"); assert S.quan_chinh.notna().all()
    say(f"  Mẫu: {len(S):,} tin, {S.groupby('tinh').du_an.nunique().to_dict()} dự án, {S.nhom_chia.nunique():,} khu")

    # ---------- biến ----------
    S["dv"] = S.tinh + "|" + S.du_an
    gcode, gidx = pd.factorize(S.dv); S["g"] = gcode; G = len(gidx)
    S["k"] = pd.factorize(S.nhom_chia)[0]
    S["dt_nhom"] = S.groupby("tinh").area.transform(lambda a: pd.qcut(a, 5, labels=False, duplicates="drop")).astype(int)
    pn = S.bedroom_count
    S["pn"] = np.where(pn.isna() | (pn <= 0), "thieu", np.where(pn >= 4, "4+", pn.fillna(0).astype(int).astype(str)))
    S["huong"] = S.balcony_direction.fillna("").map(lambda x: re.sub(r"\s*-\s*", " ", x).strip()).replace("", "không ghi")
    assert set(S.huong) <= set(HUONG8 + ["không ghi"]), set(S.huong)
    S["log_mt"] = np.log1p(S.do_dai_mo_ta)
    say(f"  Phòng ngủ: {S.pn.value_counts().to_dict()}; hướng ban công: {S.huong.value_counts().to_dict()}")

    def X_co_ban(D, theo_tinh):
        cols, names = [], []
        for t in sorted(D.tinh.unique()):
            ths = sorted(D.thang[D.tinh == t].unique())
            for th in ths[1:]: cols.append(((D.tinh == t) & (D.thang == th)).values.astype(float)); names.append(f"thang:{t}:{th}")
        for b in range(1, 5): cols.append((D.dt_nhom == b).values.astype(float)); names.append(f"dt_q{b + 1}")
        for c in ["1", "3", "4+", "thieu"]: cols.append((D.pn == c).values.astype(float)); names.append(f"pn:{c}")
        cols += [D.quang_cao.values.astype(float), D.log_mt.values, D.so_uu_diem.values.astype(float)]; names += ["quang_cao", "log_mo_ta", "so_uu_diem"]
        return np.column_stack(cols), names
    def X_huong(D):
        H = [h for h in HUONG8 if h != "Đông Nam"] + ["không ghi"]
        return np.column_stack([(D.huong == h).values.astype(float) for h in H]), H

    y = S.y.values
    X0, n0 = X_co_ban(S, True)
    Xh, nh = X_huong(S)
    say(f"  Mô hình cấp căn: {X0.shape[1]} biến kiểm soát + FE dự án ({G}); A3 thêm {len(nh)} biến hướng (mốc Đông Nam)")

    # ---------- bootstrap: trọng số theo khu, phân tầng theo tỉnh ----------
    rng = np.random.default_rng(SEED)
    k_tinh = S.groupby("k").tinh.first()
    CNT = []   # (mặt nạ tỉnh, chỉ số khu trong tỉnh của từng tin, số lần rút [NB × số khu])
    for t in ["Hà Nội", "Hồ Chí Minh"]:
        ks = k_tinh.index[k_tinh == t].values
        cnt = rng.multinomial(len(ks), np.ones(len(ks)) / len(ks), size=NB).astype(np.float32)
        mapk = np.full(S.k.max() + 1, -1); mapk[ks] = np.arange(len(ks))
        msk = (S.tinh == t).values
        CNT.append((msk, mapk[S.k.values[msk]], cnt))
    class _W:
        def __getitem__(self, key):
            b, sl = key if isinstance(key, tuple) else (key, slice(None))
            w = np.ones(len(S))
            if b > 0:
                for msk, ik, cnt in CNT: w[msk] = cnt[b - 1, ik]
            return w[sl]
    W = _W()   # W[b] hoặc W[b, mặt nạ]; b = 0 là mẫu gốc
    say(f"  Bootstrap: {NB} lần, lấy mẫu lại khu trong từng tỉnh (Hà Nội {int((k_tinh == 'Hà Nội').sum())} khu, TP. HCM {int((k_tinh == 'Hồ Chí Minh').sum())} khu)")
    rows = []
    def ghi(ma, tinh, chi_tieu, uoc, B, so_tin, so_da, so_khu, ghi_chu="", la_pct=True, them=None):
        B = np.asarray(B, float); hop = B[np.isfinite(B)]
        lo, hi = (np.percentile(hop, 2.5), np.percentile(hop, 97.5)) if len(hop) else (np.nan, np.nan)
        f = (lambda v: 100 * (np.exp(v) - 1)) if la_pct else (lambda v: v)
        r = dict(ma_gia_thuyet=ma, tinh=tinh, chi_tieu=chi_tieu, uoc_luong_pct=round(f(uoc), 3), ktc_lo=round(f(lo), 3), ktc_hi=round(f(hi), 3),
                 so_tin=int(so_tin), so_du_an=int(so_da), so_khu=int(so_khu), n_boot_hop_le=len(hop), ghi_chu=ghi_chu)
        if them: r.update(them)
        rows.append(r)
        say(f"  {ma:4s} {tinh:12s} {chi_tieu:45s}: {r['uoc_luong_pct']:+8.2f} [{r['ktc_lo']:+8.2f}; {r['ktc_hi']:+8.2f}] | tin {so_tin:,}, dự án {so_da}, khu {so_khu}" + (f" | {them}" if them else ""))

    # =============== L0 ===============
    say("\n--- L0: phân rã phương sai y (%), quận → phường → dự án → trong dự án; đã trừ phần ảo do nhóm ít tin ---")
    for t in ["Hà Nội", "Hồ Chí Minh"]:
        msk = (S.tinh == t).values; D = S[msk]
        q = D.quan_chinh.values; p = (D.quan_chinh + "|" + D.phuong_chinh.fillna("")).values; d = D.du_an.values
        v0 = tach4(D.y.values, q, p, d, np.ones(msk.sum()))
        B = np.array([tach4(D.y.values, q, p, d, W[b, msk]) for b in range(1, NB + 1)])
        for i, ten in enumerate(["giữa quận", "giữa phường trong quận", "giữa dự án trong phường", "trong dự án"]):
            ghi("L0", t, ten, v0[i], B[:, i], msk.sum(), D.du_an.nunique(), D.nhom_chia.nunique(), "% phương sai (đã trừ)", la_pct=False,
                them={"tho_pct": round(v0[4 + i], 2)})
        say(f"       {t}: giữa dự án (gồm quận, phường) = {v0[0] + v0[1] + v0[2]:.1f}% (ước đoán 55–75%); trong dự án {v0[3]:.1f}% (ước đoán 25–45%)")

    # =============== mô hình cấp căn + A3 ===============
    say("\n--- Mô hình cấp căn (FE dự án + tỉnh × tháng + diện tích ngũ phân vị + phòng ngủ + quảng cáo + log(1 + độ dài mô tả) + số ưu điểm) ---")
    def a3_tu_beta(bh, D, w):
        """bh: hệ số hướng theo thứ tự nh. Trả (tương phản Tây+TN vs ĐN+N, dict từng hướng vs ĐN)."""
        b = dict(zip(nh, bh)); b["Đông Nam"] = 0.0
        n = {h: w[(D.huong == h).values].sum() for h in HUONG8}
        tay = (n["Tây"] * b["Tây"] + n["Tây Nam"] * b["Tây Nam"]) / max(n["Tây"] + n["Tây Nam"], 1e-9)
        dong = (n["Nam"] * b["Nam"] + n["Đông Nam"] * 0.0) / max(n["Nam"] + n["Đông Nam"], 1e-9)
        return tay - dong, b
    t0 = time.time()
    A3 = {}
    for t in ["Hà Nội", "Hồ Chí Minh", "chung"]:
        msk = np.ones(len(S), bool) if t == "chung" else (S.tinh == t).values
        D = S[msk]; Xb, _ = X_co_ban(D, True); Xd, _ = X_huong(D); X = np.column_stack([Xb, Xd]); g = pd.factorize(D.dv)[0]; Gt = g.max() + 1
        res = []
        for b in range(NB + 1):
            w = W[b, msk]
            beta = fe_ols(D.y.values, X, g, w, Gt)[0]
            c, bd = a3_tu_beta(beta[Xb.shape[1]:], D, w); res.append([c] + [bd[h] for h in nh])
        A3[t] = (np.array(res), D)
    say(f"  A3: {time.time() - t0:.0f} s cho {3 * (NB + 1)} lần ước")
    say("\n--- A3: hướng ban công (so trong cùng dự án; mốc Đông Nam) ---")
    for t in ["Hà Nội", "Hồ Chí Minh", "chung"]:
        R, D = A3[t]
        ntay = int(D.huong.isin(["Tây", "Tây Nam"]).sum()); ndong = int(D.huong.isin(["Đông Nam", "Nam"]).sum())
        ghi("A3", t, "(Tây + Tây Nam) so với (Đông Nam + Nam)", R[0, 0], R[1:, 0], len(D), D.du_an.nunique(), D.nhom_chia.nunique(),
            "đại lượng chính", them={"so_tin_tay_taynam": ntay, "so_tin_dongnam_nam": ndong})
        for j, h in enumerate(nh):
            ghi("A3", t, f"{h} so với Đông Nam", R[0, 1 + j], R[1:, 1 + j], len(D), D.du_an.nunique(), D.nhom_chia.nunique(), "phụ",
                them={"so_tin_nhom": int((D.huong == h).sum()), "so_tin_dong_nam": int((D.huong == "Đông Nam").sum())})

    # =============== nhóm B: bước 1 (FE dự án, mô hình không có hướng, gộp hai tỉnh) + bước 2 ===============
    say("\n--- Nhóm B: bước 1 = FE dự án từ mô hình cấp căn gộp hai tỉnh, không có biến hướng; bước 2 = hồi quy FE theo đặc trưng vị trí ---")
    n_da = np.bincount(S.g.values, minlength=G)
    DA = pd.DataFrame({"dv": gidx, "n": n_da})
    DA[["tinh", "du_an"]] = DA.dv.str.split("|", n=1, expand=True)
    DA = DA.merge(VT, on=["tinh", "du_an"], how="left", validate="one_to_one")
    DA["khu_n"] = DA.dv.map(S.groupby("dv").nhom_chia.first())
    el = (DA.n >= 20).values
    say(f"  Dự án có ≥ 20 tin khám phá: {int(el.sum())} / {G} (Hà Nội {int((el & (DA.tinh == 'Hà Nội')).sum())}, TP. HCM {int((el & (DA.tinh == 'Hồ Chí Minh')).sum())}); "
        f"trong đó toa_do_chinh_xac = 1: {int((el & (DA.toa_do_chinh_xac == 1)).sum())}")
    s1 = np.minimum(DA.kc_tt_km.values, 15); s2 = np.maximum(DA.kc_tt_km.values - 15, 0)
    hcm = (DA.tinh == "Hồ Chí Minh").values.astype(float)
    quan = pd.get_dummies(DA.tinh + "|" + DA.quan_chinh).values.astype(float)
    BIEN = {"B2": "metro_800m", "B8": "nuoc_cv_500m", "B9": "tien_ich_1km", "B10": "kho_chiu_500m"}
    MOTA = {"B9 (mall)": "mall_1km", "B9 (trường)": "truong_1km", "B9 (bệnh viện, mô tả)": "benh_vien_1km",
            "B10 (nghĩa trang)": "nghia_trang_500m", "B10 (khu công nghiệp)": "kcn_500m", "B10 (bãi rác)": "bai_rac_500m",
            "B10 (đường sắt, mô tả)": "duong_sat_500m", "B10 (cao tốc, mô tả)": "cao_toc_500m"}
    def buoc2(alpha, nb):
        """Trả dict tên → hệ số (log). nb: số tin (có trọng số bootstrap) của từng dự án."""
        o = {}
        w = np.minimum(nb, 200.0) * el * (nb > 0) * np.isfinite(alpha)
        a = np.nan_to_num(alpha)
        for t, mt in [("chung", np.ones(G, bool)), ("Hà Nội", hcm == 0), ("Hồ Chí Minh", hcm == 1)]:
            ww = w * mt
            X = np.column_stack([np.ones(G), s1, s2] + ([hcm] if t == "chung" else []))
            bb = wls(a, X, ww); o[("B1", t, "dốc 0–15 km (mỗi km)")] = bb[1]; o[("B1", t, "dốc > 15 km (mỗi km)")] = bb[2]
            wc = ww * (DA.toa_do_chinh_xac.values == 1)
            for ma, v in list(BIEN.items()) + list(MOTA.items()):
                x = DA[v].values.astype(float)
                if (wc * x).sum() == 0 or (wc * (1 - x)).sum() == 0: o[(ma, t, v)] = np.nan; continue
                bb = wls(a, np.column_stack([x, s1, s2, quan]), wc); o[(ma, t, v)] = bb[0]
            # cả bốn cùng lúc: bỏ biến không thay đổi trong mẫu (có trọng số), tránh cộng tuyến với FE quận
            co_bt = [(ma, v) for ma, v in BIEN.items() if (wc * DA[v].values).sum() > 0 and (wc * (1 - DA[v].values)).sum() > 0]
            Xj = np.column_stack([DA[v].values.astype(float) for _, v in co_bt] + [s1, s2, quan])
            bb = wls(a, Xj, wc)
            for ma, v in BIEN.items(): o[(ma, t, v + " (cả bốn cùng lúc)")] = np.nan
            for i, (ma, v) in enumerate(co_bt): o[(ma, t, v + " (cả bốn cùng lúc)")] = bb[i]
        return o
    t0 = time.time(); RB = []
    for b in range(NB + 1):
        w = W[b]
        _, alpha, sw = fe_ols(y, X0, S.g.values, w, G)
        RB.append(buoc2(alpha, sw))
    say(f"  Bootstrap hai bước: {time.time() - t0:.0f} s cho {NB + 1} lần (ước lại mô hình cấp căn mỗi lần)")
    say("")
    for key in RB[0]:
        ma, t, ct = key
        v0 = RB[0][key]; Bv = np.array([r[key] for r in RB[1:]])
        mt = np.ones(G, bool) if t == "chung" else (DA.tinh == t).values
        if ma == "B1":
            sel = el & mt
        else:
            sel = el & mt & (DA.toa_do_chinh_xac.values == 1)
        so_tin = int(DA.n[sel].sum()); so_da = int(sel.sum()); so_khu = DA.khu_n[sel].nunique()
        them = None
        if ma != "B1":
            v = ct.replace(" (cả bốn cùng lúc)", "")
            them = {"so_du_an_bien_1": int((DA[v].values[sel] == 1).sum()), "so_du_an_bien_0": int((DA[v].values[sel] == 0).sum())}
        gc = ("mô tả" if "mô tả" in ma else "phụ" if "(" in ma else "") + ("" if ma == "B1" else "; chỉ dự án toa_do_chinh_xac = 1; FE quận + kc_tt gãy khúc")
        if ma == "B1": gc = "mọi dự án ≥ 20 tin; % mỗi km" + ("; có biến tỉnh" if t == "chung" else "")
        if not np.isfinite(v0): gc += "; KHÔNG ƯỚC ĐƯỢC (biến không thay đổi trong mẫu)"
        elif them and min(them["so_du_an_bien_1"], them["so_du_an_bien_0"]) < 5: gc += "; KHÔNG ĐỦ DỮ LIỆU (< 5 dự án ở một nhóm)"
        if ma == "B1" and "> 15" in ct: gc += f"; chỉ {int((sel & (DA.kc_tt_km.values > 15)).sum())} dự án > 15 km"
        ghi(ma.split(" ")[0], t, ct if ma == "B1" else f"{ma}: {ct}", v0, Bv, so_tin, so_da, so_khu, gc.strip("; "), them=them)

    O = pd.DataFrame(rows)
    O.to_csv(F_OUT, index=False, encoding="utf-8-sig")
    say(f"\n  Ghi {F_OUT.as_posix()} ({len(O)} dòng) md5 {md5(F_OUT)}; script md5 {md5(Path('src/w5/c1a_kham_pha_dot1.py'))}; tổng {time.time() - t00:.0f} s")
    LOG.close()

if __name__ == "__main__":
    main()

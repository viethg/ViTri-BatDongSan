# Vinhomes V16: kiểm giả thuyết "OSM giúp vì nhận ra đại đô thị". PHÂN TÍCH MÔ TẢ SAU KHI MỞ TẬP KHÓA; không học lại, không đổi mô hình.
# Chỉ phần CV, kịch bản "chinh" (tin tap == "cv" & ro_pk == 1, fold_pk_s42). Chỉ dùng OOF có sẵn results/vin/oof/{c0,c1,c2,c3}__chinh.parquet.
# K2 là quy tắc đoán đơn giản (trung bình theo nhóm, tính trong fold), chỉ để mô tả. Chỉ in mã ĐTn / PKn (không in tên thật, không in văn bản tin).
# Ghi trước: docs/vin/NHAT_KY_VIN.md mục V16 (commit 00fe02e). Prompt: docs/vin/PROMPT_KIEM_OSM_DT.md.
# Chạy từ thư mục gốc: python src/vin/vin_kiem_osm_dt.py
#   → results/vin/vin_kiem_osm_dt.csv (K1, K2), results/vin/vin_kiem_osm_dt_pk.csv (bảng phân khu + K3), results/vin/log_vin_kiem_osm_dt.txt (ghi thêm)
import sys, time
sys.argv = ["vin_mo_hinh.py", "kiem_osm_dt"]
exec(open("src/vin/vin_mo_hinh.py", encoding="utf-8").read().split("KBS = [")[0])   # S, X, KB, folds(), do(), W_of(), wq(), r2w(), doc(), OSM; giữ md5 assert; không chạy chế độ nào
NHAN = "MÔ TẢ SAU KHI MỞ TẬP KHÓA (V16; không đổi mô hình)"
LG = open("results/vin/log_vin_kiem_osm_dt.txt", "a", encoding="utf-8")
def noi(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LG, flush=True)
noi(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | vin_kiem_osm_dt.py | {NHAN} =====")

k = "chinh"; m = KB[k]["m"]; idx = np.flatnonzero(m)
assert (S.tap.values[idx] == "cv").all()                       # không đụng tập khóa
TD = pd.read_csv("data/labels/vin/toa_do_phan_khu.csv", encoding="utf-8-sig").set_index("phan_khu")
ma_pk = TD.ma_phan_khu.to_dict(); ma_dt = TD.drop_duplicates("dai_do_thi").set_index("dai_do_thi").ma_dai_do_thi.to_dict()
pk_all, dt_all, fv = S.phan_khu.values, S.dai_do_thi.values, S[KB[k]["fold"]].values
assert all(p in ma_pk for p in set(pk_all[idx])) and all(d in ma_dt for d in set(dt_all[idx]))

# ---------- Bước 0: tái lập ----------
P = {b: doc(b, k) for b in ["c0", "c1", "c2", "c3"]}            # doc() assert id khớp OOF
MUC = {"c0": (15.6, 0.350), "c1": (17.0, 0.183), "c2": (9.6, 0.538), "c3": (10.8, 0.602)}
noi("Bước 0. Tái lập do('chinh', p) từ OOF (ngưỡng: |MdAPE − mốc| ≤ 0,05 điểm %; |R² − mốc| ≤ 0,0005 vì mốc ghi 3 chữ số):")
ok = True
for b, (md0, r20) in MUC.items():
    r, _ = do(k, P[b]); d1, d2 = r["MdAPE"] - md0, r["R2"] - r20
    ok &= abs(d1) <= 0.05 and abs(d2) <= 0.0005
    noi(f"  {b}: n {r['n']:,} | MdAPE {r['MdAPE']:.2f}% (mốc {md0}%, lệch {d1:+.3f}) | R² {r['R2']:.4f} (mốc {r20}, lệch {d2:+.4f})")
if not ok:
    noi("  KHÔNG KHỚP → dừng (prompt Bước 0)."); LG.close(); sys.exit(1)
noi("  Khớp cả 4 bậc.")

# ---------- Bước 1: gán nhóm ----------
nhom = np.full(len(S), "", dtype=object); FOLDS = {}
noi("\nBước 1. Nhóm theo fold (ĐT đã thấy = đại đô thị có ≥ 1 phân khu khác trong phần học của chính fold, chỉ tin kịch bản chính):")
KC1 = pd.read_csv("results/vin/vin_kiem_c1.csv", encoding="utf-8-sig"); KC1 = KC1[KC1.tap == "kiểm tra"].set_index("fold")
for f, tr, te in folds(k):
    FOLDS[f] = (tr, te)
    pk_hoc = pd.DataFrame({"dt": dt_all[tr], "pk": pk_all[tr]}).drop_duplicates()
    for d in set(dt_all[te]):
        ii = te[dt_all[te] == d]
        khac = set(pk_hoc.pk[pk_hoc.dt == d]) - set(pk_all[ii])
        nhom[ii] = "ĐT đã thấy" if khac else "ĐT chưa thấy"
    assert not (set(pk_all[tr]) & set(pk_all[te]))
    ti_le = (nhom[te] == "ĐT đã thấy").mean()
    assert abs(ti_le - KC1.loc[f, "dt_da_thay"]) < 1e-12, f"fold {f}: tỉ lệ không khớp vin_kiem_c1.csv"
    noi(f"  fold {f}: {len(te):,} tin kiểm tra, ĐT đã thấy {ti_le:.4f} (vin_kiem_c1.csv {KC1.loc[f, 'dt_da_thay']:.4f}) → khớp")
NHOM = ["ĐT đã thấy", "ĐT chưa thấy", "toàn bộ"]
mask = {"ĐT đã thấy": m & (nhom == "ĐT đã thấy"), "ĐT chưa thấy": m & (nhom == "ĐT chưa thấy"), "toàn bộ": m}

# ---------- bootstrap: đúng W_of("chinh") (multinomial theo nhom_pk, 1.000 lần, seed 42) ----------
W = W_of(k)                                                  # cột theo thứ tự idx
col = {g: mask[g][idx] for g in NHOM}
def wmed(v, Wg):
    out = wq(v, Wg); out[Wg.sum(1) == 0] = np.nan; return out
def r2g(yy, pp, Wg):
    with np.errstate(invalid="ignore", divide="ignore"):
        out = r2w(yy, pp, Wg)
    out[Wg.sum(1) == 0] = np.nan; return out
def ktc(v): v = v[np.isfinite(v)]; return (np.percentile(v, 2.5), np.percentile(v, 97.5), len(v))
yv = y
rows = []
def ghi(phep, g, chi_so, gt, lo=np.nan, hi=np.nan, n=np.nan, npk=np.nan, ghi_chu=""):
    rows.append(dict(nhan=NHAN, phep=phep, nhom=g, chi_so=chi_so, gia_tri=gt, ktc_lo=lo, ktc_hi=hi, n_tin=n, n_pk=npk, ghi_chu=ghi_chu))

# ---------- K1 ----------
noi(f"\nK1. Mức tăng tách theo nhóm ({NHAN}). R² tính trong nhóm (phương sai của chính nhóm). KTC 95%: bootstrap theo cặp 1.000 lần, cụm nhom_pk, seed 42 (W_of).")
SSE, dS = {}, {}
for g in NHOM:
    mm = mask[g]; yy = yv[mm]; Wg = W[:, col[g]]; n = int(mm.sum()); npk = len(set(pk_all[mm]))
    noi(f"  [{g}] n {n:,} tin, {npk} phân khu; số lần bootstrap có tin của nhóm: {int((Wg.sum(1) > 0).sum())}/1000")
    for b in ["c0", "c1", "c2", "c3"]:
        pp = P[b][mm]; e = np.exp(pp - yy) - 1; a = np.abs(e); sse = ((yy - pp) ** 2).sum(); SSE[(g, b)] = sse
        r2 = 1 - sse / ((yy - yy.mean()) ** 2).sum()
        lo_m, hi_m, _ = ktc(wmed(a, Wg) * 100); lo_r, hi_r, _ = ktc(r2g(yy, pp, Wg))
        noi(f"    {b}: SSE {sse:7.1f} | MdAPE {np.median(a) * 100:5.2f}% [{lo_m:.2f}; {hi_m:.2f}] | MdPE {np.median(e) * 100:+6.2f}% | R² {r2:+.4f} [{lo_r:+.4f}; {hi_r:+.4f}]")
        ghi("K1", g, f"SSE_{b}", sse, n=n, npk=npk); ghi("K1", g, f"MdAPE_{b}", np.median(a) * 100, lo_m, hi_m, n, npk)
        ghi("K1", g, f"MdPE_{b}", np.median(e) * 100, n=n, npk=npk); ghi("K1", g, f"R2_{b}", r2, lo_r, hi_r, n, npk, "R² trong nhóm")
    for b in ["c1", "c2", "c3"]:
        d0 = (yy - P["c0"][mm]) ** 2; d1 = (yy - P[b][mm]) ** 2
        ds = (d1 - d0).sum(); dS[(g, b)] = ds
        bs = (Wg * (d1 - d0)[None, :]).sum(1); bs[Wg.sum(1) == 0] = np.nan; lo, hi, _ = ktc(bs)
        dr = (1 - d1.sum() / ((yy - yy.mean()) ** 2).sum()) - (1 - d0.sum() / ((yy - yy.mean()) ** 2).sum())
        lo_r, hi_r, nb = ktc(r2g(yy, P[b][mm], Wg) - r2g(yy, P["c0"][mm], Wg))
        noi(f"    ΔSSE {b} − c0: {ds:+7.1f} [{lo:+.1f}; {hi:+.1f}] | ΔR² {b} − c0: {dr:+.4f} [{lo_r:+.4f}; {hi_r:+.4f}] (n bootstrap {nb})")
        ghi("K1", g, f"dSSE_{b}-c0", ds, lo, hi, n, npk); ghi("K1", g, f"dR2_{b}-c0", dr, lo_r, hi_r, n, npk, "R² trong nhóm")
r_all, _ = do(k, P["c3"]); assert abs(1 - SSE[("toàn bộ", "c3")] / ((yv[m] - yv[m].mean()) ** 2).sum() - r_all["R2"]) < 1e-12
noi("  Tỉ lệ phần giảm SSE (c_b − c0) nằm ở mỗi nhóm = ΔSSE_nhóm / ΔSSE_toàn bộ:")
TL = {}
for b in ["c1", "c2", "c3"]:
    for g in NHOM[:2]:
        tl = dS[(g, b)] / dS[("toàn bộ", b)]; TL[(g, b)] = tl
        d_g = (W[:, col[g]] * ((yv - P[b]) ** 2 - (yv - P["c0"]) ** 2)[mask[g]][None, :]).sum(1)
        d_t = (W * ((yv - P[b]) ** 2 - (yv - P["c0"]) ** 2)[m][None, :]).sum(1)
        with np.errstate(divide="ignore", invalid="ignore"): lo, hi, _ = ktc(d_g / d_t)
        noi(f"    {b} − c0, {g}: {tl * 100:6.1f}% (KTC bootstrap của tỉ số, chỉ mô tả: [{lo * 100:.1f}; {hi * 100:.1f}])"
            + ("  [ΔSSE toàn bộ > 0: đây là phần TĂNG SSE]" if dS[("toàn bộ", b)] > 0 else ""))
        ghi("K1", g, f"ti_le_giam_SSE_{b}-c0", tl * 100, lo * 100, hi * 100, int(mask[g].sum()), len(set(pk_all[mask[g]])), "% của ΔSSE toàn bộ")

# bảng theo phân khu
PKT = []
for p_ in sorted(set(pk_all[idx]), key=lambda z: int(ma_pk[z][2:]) if ma_pk[z][2:].isdigit() else 999):
    mm = m & (pk_all == p_); yy = yv[mm]
    r = dict(nhan=NHAN, ma_pk=ma_pk[p_], ma_dt=ma_dt[dt_all[mm][0]], fold=int(fv[mm][0]), nhom=nhom[mm][0], n=int(mm.sum()),
             toa_do_tho=TD.loc[p_, "muc"] == "tâm đại đô thị")
    for b in ["c0", "c1", "c3"]: r[f"MdAPE_{b}"] = np.median(np.abs(np.exp(P[b][mm] - yy) - 1)) * 100
    r["MdPE_c3"] = np.median(np.exp(P["c3"][mm] - yy) - 1) * 100
    r["SSE_c0"] = ((yy - P["c0"][mm]) ** 2).sum(); r["SSE_c3"] = ((yy - P["c3"][mm]) ** 2).sum(); r["dSSE_c3-c0"] = r["SSE_c3"] - r["SSE_c0"]
    PKT.append(r)
PKT = pd.DataFrame(PKT)
noi("\n  Theo phân khu (mã; MdAPE, MdPE %):\n" + PKT.drop(columns="nhan").round(2).to_string(index=False))

# ---------- K2 ----------
noi(f"\nK2. Quy tắc 'giá đại đô thị' trên tin nhóm ĐT đã thấy ({NHAN}); (a) TB y mọi tin học cùng ĐT; (b) TB các TB phân khu học cùng ĐT. Tính trong fold.")
pa = np.full(len(S), np.nan); pb = np.full(len(S), np.nan)
for f, (tr, te) in FOLDS.items():
    H = pd.DataFrame({"dt": dt_all[tr], "pk": pk_all[tr], "y": yv[tr]})
    ma_ = H.groupby("dt").y.mean(); mb_ = H.groupby(["dt", "pk"]).y.mean().groupby(level=0).mean()
    tt = te[nhom[te] == "ĐT đã thấy"]
    pa[tt] = pd.Series(dt_all[tt]).map(ma_).values; pb[tt] = pd.Series(dt_all[tt]).map(mb_).values
g = "ĐT đã thấy"; mm = mask[g]; assert np.isfinite(pa[mm]).all() and np.isfinite(pb[mm]).all() and np.isnan(pa[m & ~mm]).all()
yy = yv[mm]; Wg = W[:, col[g]]; n = int(mm.sum()); npk = len(set(pk_all[mm]))
A = {}
for ten, pp in [("(a) TB tin ĐT", pa), ("(b) TB phân khu ĐT", pb), ("c3", P["c3"]), ("c0", P["c0"]), ("c1", P["c1"])]:
    pp = pp[mm]; e = np.exp(pp - yy) - 1; a = np.abs(e); A[ten] = a
    r2 = 1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
    bm = wmed(a, Wg) * 100; be = wmed(e, Wg) * 100; br = r2g(yy, pp, Wg)
    (lm, hm, _), (le, he, _), (lr, hr, _) = ktc(bm), ktc(be), ktc(br)
    noi(f"  {ten:20s}: MdAPE {np.median(a) * 100:5.2f}% [{lm:.2f}; {hm:.2f}] | MdPE {np.median(e) * 100:+6.2f}% [{le:+.2f}; {he:+.2f}] | R² {r2:+.4f} [{lr:+.4f}; {hr:+.4f}]")
    ghi("K2", g, f"MdAPE {ten}", np.median(a) * 100, lm, hm, n, npk); ghi("K2", g, f"MdPE {ten}", np.median(e) * 100, le, he, n, npk)
    ghi("K2", g, f"R2 {ten}", r2, lr, hr, n, npk, "R² trong nhóm")
for x_, z_ in [("c3", "(a) TB tin ĐT"), ("c3", "(b) TB phân khu ĐT"), ("c1", "(a) TB tin ĐT")]:
    d = (np.median(A[x_]) - np.median(A[z_])) * 100; lo, hi, _ = ktc((wmed(A[x_], Wg) - wmed(A[z_], Wg)) * 100)
    noi(f"  Hiệu MdAPE {x_} − {z_}: {d:+.2f} điểm % [{lo:+.2f}; {hi:+.2f}] (theo cặp)")
    ghi("K2", g, f"dMdAPE {x_} − {z_}", d, lo, hi, n, npk, "điểm %, KTC theo cặp")

# ---------- K3 ----------
noi(f"\nK3. Láng giềng OSM ({NHAN}). {len(OSM)} cột OSM (đúng danh sách OSM của vin_mo_hinh.py), z trên các phân khu phần CV kịch bản chính.")
assert len(OSM) == 39 and "kc_metro_m_ii" not in OSM
O = pd.read_parquet("data/interim/vin/vin_osm_pk.parquet").set_index("phan_khu")
PKS = sorted(set(pk_all[idx]))
Z = O[OSM].reindex(PKS); XYp = pd.DataFrame({"x": [X["x"].values[m & (pk_all == p_)][0] for p_ in PKS],
                                             "y": [X["y_utm"].values[m & (pk_all == p_)][0] for p_ in PKS]}, index=PKS)
co_vec = Z.notna().all(1) & XYp.notna().all(1)
noi(f"  {len(PKS)} phân khu phần CV; thiếu OSM/tọa độ (bỏ khỏi K3, cả vai kiểm tra lẫn ứng viên): "
    f"{', '.join(ma_pk[p_] for p_ in PKS if not co_vec[p_]) or 'không'}")
Zv = Z[co_vec]; sd = Zv.std(ddof=0); hang = sd.index[sd == 0].tolist()
Zz = (Zv - Zv.mean()) / sd.replace(0, 1)
noi(f"  Cột hằng trên các phân khu này (z = 0): {', '.join(hang) or 'không'}")
THO = set(TD.index[TD.muc == "tâm đại đô thị"]); noi(f"  Phân khu tọa độ thô (tâm ĐT): {', '.join(sorted(ma_pk[p_] for p_ in THO))}; trong phần CV: "
                                                     f"{', '.join(sorted(ma_pk[p_] for p_ in THO & set(PKS)))}")
DTp = {p_: dt_all[m & (pk_all == p_)][0] for p_ in PKS}
def lang_gieng(bo_tho):
    out = []
    for f, (tr, te) in FOLDS.items():
        cand = [p_ for p_ in sorted(set(pk_all[tr])) if co_vec[p_] and not (bo_tho and p_ in THO)]
        for p_ in sorted(set(pk_all[te])):
            if not co_vec[p_] or (bo_tho and p_ in THO): continue
            r = dict(ma_pk=ma_pk[p_], fold=int(f), ban="bỏ 5 PK thô" if bo_tho else "đủ",
                     dt_da_thay_trong_ban=any(DTp[c] == DTp[p_] for c in cand))
            for kg, M_, dv in [("osm", Zz, 1.0), ("xy", XYp, 1000.0)]:
                dist = np.sqrt(((M_.loc[cand].values - M_.loc[p_].values) ** 2).sum(1)) / dv
                cung = np.array([DTp[c] == DTp[p_] for c in cand]); dmin = dist.min(); hoa = np.isclose(dist, dmin, rtol=0, atol=1e-9)
                r[f"gan_nhat_{kg}_cung_dt"] = cung[hoa].mean()       # hòa → tỉ lệ cùng ĐT trong các ứng viên hòa (= kỳ vọng khi phá hòa ngẫu nhiên)
                r[f"n_hoa_{kg}"] = int(hoa.sum()); r[f"pk_gan_nhat_{kg}"] = ";".join(ma_pk[c] for c in np.array(cand)[hoa])
                r[f"kc_{kg}_cung_dt"] = dist[cung].min() if cung.any() else np.nan
                r[f"kc_{kg}_khac_dt"] = dist[~cung].min() if (~cung).any() else np.nan
            out.append(r)
    return pd.DataFrame(out)
K3 = pd.concat([lang_gieng(False), lang_gieng(True)], ignore_index=True)
noi("  (khoảng cách OSM: Euclid trên z; tọa độ: km; hòa → tỉ lệ cùng ĐT trong nhóm hòa)")
noi(K3.round(3).to_string(index=False))
for ban in ["đủ", "bỏ 5 PK thô"]:
    T = K3[(K3.ban == ban) & K3.dt_da_thay_trong_ban]
    for kg in ["osm", "xy"]:
        v = T[f"gan_nhat_{kg}_cung_dt"].mean() * 100
        noi(f"  [{ban}] ĐT đã thấy: {len(T)} phân khu; gần nhất theo {'OSM' if kg == 'osm' else 'tọa độ'} cùng ĐT: {v:.1f}% "
            f"(số PK có hòa: {int((T[f'n_hoa_{kg}'] > 1).sum())}); trung vị kc cùng ĐT / khác ĐT: {T[f'kc_{kg}_cung_dt'].median():.3f} / {T[f'kc_{kg}_khac_dt'].median():.3f}")
        ghi("K3", f"ĐT đã thấy [{ban}]", f"ti_le_gan_nhat_{kg}_cung_dt", v, npk=len(T), ghi_chu="đơn vị = phân khu kiểm tra; hòa tính theo tỉ lệ")
PK3 = PKT.merge(K3[K3.ban == "đủ"].drop(columns=["fold"]), on="ma_pk", how="left").merge(
    K3[K3.ban == "bỏ 5 PK thô"].drop(columns=["fold", "ban"]).add_suffix("__bo_tho").rename(columns={"ma_pk__bo_tho": "ma_pk"}), on="ma_pk", how="left")
PK3.to_csv("results/vin/vin_kiem_osm_dt_pk.csv", index=False, encoding="utf-8-sig")

# ---------- luật đọc (ghi trước ở V16) ----------
k1 = TL[("ĐT đã thấy", "c3")] * 100
r_unseen = [r for r in rows if r["phep"] == "K1" and r["nhom"] == "ĐT chưa thấy" and r["chi_so"] == "dR2_c3-c0"][0]
T = K3[(K3.ban == "đủ") & K3.dt_da_thay_trong_ban]; k3 = T.gan_nhat_osm_cung_dt.mean() * 100
md = {r["chi_so"]: r["gia_tri"] for r in rows if r["phep"] == "K2"}; k2 = md["MdAPE (a) TB tin ĐT"] - md["MdAPE c3"]
noi(f"\nĐối chiếu ước đoán ghi trước ({NHAN}):")
noi(f"  K1: tỉ lệ phần giảm SSE c3 − c0 ở ĐT đã thấy {k1:.1f}% (ước ≥ 70%) → {'đúng' if k1 >= 70 else 'sai'}; "
    f"ĐT chưa thấy ΔR² {r_unseen['gia_tri']:+.4f} [{r_unseen['ktc_lo']:+.4f}; {r_unseen['ktc_hi']:+.4f}] (ước KTC chứa 0) → "
    f"{'đúng' if r_unseen['ktc_lo'] <= 0 <= r_unseen['ktc_hi'] else 'sai'}")
noi(f"  K2: MdAPE (a) − c3 = {k2:+.2f} điểm % (ước trong ±2) → {'đúng' if abs(k2) <= 2 else 'sai'}")
noi(f"  K3: gần nhất theo OSM cùng ĐT {k3:.1f}% phân khu ĐT đã thấy (ước ≥ 80%) → {'đúng' if k3 >= 80 else 'sai'}")
kl = "ủng hộ giả thuyết" if (k1 >= 70 and k3 >= 80) else ("bác giả thuyết" if k1 < 50 else "chưa rõ")
noi(f"  Luật đọc (K1 ≥ 70% và K3 ≥ 80% → ủng hộ; K1 < 50% → bác; còn lại chưa rõ): {kl.upper()}")
ghi("luật", "toàn bộ", "ket_luan", np.nan, ghi_chu=kl)

# mô tả thêm: phân khu sai số lớn nhất của c3
noi(f"\nMô tả: 6 phân khu có SSE c3 lớn nhất ({NHAN}):")
top = PKT.sort_values("SSE_c3", ascending=False).head(6)
tong = PKT.SSE_c3.sum()
for r in top.itertuples():
    noi(f"  {r.ma_pk} ({r.ma_dt}, fold {r.fold}, {r.nhom}, n {r.n}): SSE c3 {r.SSE_c3:.1f} ({r.SSE_c3 / tong * 100:.1f}% tổng), MdAPE c3 {r.MdAPE_c3:.1f}%, MdPE c3 {r.MdPE_c3:+.1f}%")
pd.DataFrame(rows).to_csv("results/vin/vin_kiem_osm_dt.csv", index=False, encoding="utf-8-sig")
noi("\nĐã ghi results/vin/vin_kiem_osm_dt.csv, results/vin/vin_kiem_osm_dt_pk.csv.")
LG.close()

# vin2_a: đo nền cho kịch bản "căn trong phân khu đã có tin" (giao việc docs/giao_viec/20261205_vin2_a.md; decision_log điểm 441). CHỈ ĐO, không chọn mô hình.
#   python src/vin2/a_do_nen.py
# Vào: data/processed/df_scope_vin.parquet (+ mọi đầu vào của pipeline c3, đọc qua đoạn đầu src/vin/vin_mo_hinh.py, không đổi gì).
# Ra:  data/interim/vin2/a1_boc.parquet; results/vin2/a1_*.csv, a2_*.csv, a3_a5_chi_so.csv, a4_*.csv, oof_a/*.parquet; results/vin2/log_a.txt (ghi thêm).
# Tập kiểm tra cuối V: chỉ đọc cột id của data/lockbox/vin_lockbox_ids.csv để loại; không đọc văn bản của các tin đó.
import json, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, lightgbm as lgb
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/vin2")
import p1_lib as L
import boc_toa_tang as B
SEED = 42
OUT = Path("results/vin2"); OUT.mkdir(parents=True, exist_ok=True); (OUT / "oof_a").mkdir(exist_ok=True)
Path("data/interim/vin2").mkdir(parents=True, exist_ok=True)
_LOG = open(OUT / "log_a.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=_LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | src/vin2/a_do_nen.py =====")

# ---------- dữ liệu + đặc trưng c3: chạy nguyên đoạn đầu vin_mo_hinh.py (tới trước phần chế độ), chỉ đổi file log ----------
src = open("src/vin/vin_mo_hinh.py", encoding="utf-8").read()
doan = src[:src.index("KBS = [")]
cu = 'LOG = open("results/vin/log_vin_mo_hinh.txt", "a", encoding="utf-8")'
assert doan.count(cu) == 1; doan = doan.replace(cu, "LOG = _LOG")
G = {"__name__": "vin_mo_hinh_doan_dau", "_LOG": _LOG}; exec(doan, G)
S, X, y, cv, OSM, C0, KB, chay, PARAMS_V4 = (G[k] for k in ["S", "X", "y", "cv", "OSM", "C0", "KB", "chay", "PARAMS_V4"])
TT = json.load(open("results/vin/vin_trang_thai.json", encoding="utf-8"))
assert TT["nen_c3"] == "c0" and not TT["xy_on"] and not TT["te_on"] and TT["bac_cuoi"] == "c3"
COLS = list(C0) + list(OSM)   # = cot_nen(tt, "c3") + OSM, mức giá khu vực tắt (như chế độ c3)
say(f"c3: {len(COLS)} cột ({len(C0)} cột c0 + {len(OSM)} cột OSM), tham số PARAMS_V4, mức giá khu vực tắt")

khoa_id = set(pd.read_csv("data/lockbox/vin_lockbox_ids.csv", usecols=["id"], encoding="utf-8-sig").id)
khoa = S.id.isin(khoa_id).values
assert (khoa == ~cv).all()
say(f"df_scope_vin: {len(S):,} tin; tập kiểm tra cuối V (loại) {int(khoa.sum()):,}; còn lại (phần CV) {int(cv.sum()):,}")
icv = np.flatnonzero(cv); C = S.iloc[icv].reset_index(drop=True); yc = y[icv]
ngay = ((C.published_at - pd.Timestamp("2025-01-01")).dt.total_seconds() / 86400).values

# ==================== A1. bóc tòa, tầng, mã căn ====================
say("\n--- A1. Bóc tòa, tầng, mã căn (regex; src/vin2/boc_toa_tang.py) ---")
t0 = time.time()
R = pd.DataFrame([B.boc(n, d, g) for n, d, g in zip(C["name"], C.description, C.dai_do_thi)])
R.insert(0, "id", C.id.values)
co_ma = R.ma_can.notna() & ~R.ma_can.fillna("").str.startswith("?")
R["ma_can_day_du"] = np.where(co_ma, R.ma_can, None)
R.drop(columns=[c for c in R.columns if c.startswith("span")]).to_parquet("data/interim/vin2/a1_boc.parquet")
say(f"  {len(R):,} tin, {time.time() - t0:.0f} s")
def ty_le(D):
    return dict(n=len(D), co_toa=D.toa.notna().mean() * 100, co_tang=D.tang.notna().mean() * 100,
                tang_tu_chu=(D.nguon_tang == "chu_tang").mean() * 100, tang_tu_ma=(D.nguon_tang == "ma_can").mean() * 100, tang_lau=D.lau.mean() * 100,
                co_tang_hoac_nhom=(D.tang.notna() | D.tang_nhom.notna()).mean() * 100,
                co_ma_can_day_du=D.ma_can_day_du.notna().mean() * 100, co_so_can_khong_toa=(D.ma_can.notna() & D.ma_can_day_du.isna()).mean() * 100,
                nhieu_can=D.nhieu_can.mean() * 100, co_toa_va_tang=(D.toa.notna() & D.tang.notna()).mean() * 100)
R["dai_do_thi"] = C.dai_do_thi.values
T1 = pd.DataFrame([dict(dai_do_thi="(tất cả)", **ty_le(R))] + [dict(dai_do_thi=g, **ty_le(D)) for g, D in R.groupby("dai_do_thi")]).sort_values("n", ascending=False)
T1.round(1).to_csv(OUT / "a1_ty_le_dai_do_thi.csv", index=False, encoding="utf-8-sig")
a = T1.iloc[0]
say(f"  Tất cả: có tòa {a.co_toa:.1f}% | có tầng (số) {a.co_tang:.1f}% (từ chữ 'tầng' {a.tang_tu_chu:.1f}%, từ mã căn {a.tang_tu_ma:.1f}%; 'lầu' {a.tang_lau:.1f}%) | "
    f"có tầng hoặc nhóm tầng {a.co_tang_hoac_nhom:.1f}% | mã căn đầy đủ {a.co_ma_can_day_du:.1f}% (+ số căn không rõ tòa {a.co_so_can_khong_toa:.1f}%) | "
    f"có cả tòa và tầng {a.co_toa_va_tang:.1f}% | cờ nhiều căn (để trống) {a.nhieu_can:.1f}%")
say("  Theo đại đô thị (≥ 300 tin; đủ bảng: results/vin2/a1_ty_le_dai_do_thi.csv):")
for r in T1.iloc[1:].itertuples():
    if r.n >= 300: say(f"    {r.dai_do_thi:28s} n {r.n:5,} | tòa {r.co_toa:5.1f}% | tầng {r.co_tang:5.1f}% | mã căn {r.co_ma_can_day_du:5.1f}% | tòa+tầng {r.co_toa_va_tang:5.1f}%")

# so với tầng đã bóc trước (chỉ đếm, không dùng): vin_regex_features (đầu vào c3) và w5 (bỏ phần giu_lai)
REG = G["REG"].set_index("id").tang_so.reindex(C.id).values
def khop(v, ten):
    a_, b_ = pd.to_numeric(pd.Series(v), errors="coerce").values, R.tang.astype(float).values
    ca = np.isfinite(a_); cb = np.isfinite(b_); hai = ca & cb
    say(f"  So tầng với {ten}: nguồn kia có {int(ca.sum()):,} tin ({ca.mean():.1%}); cả hai có {int(hai.sum()):,}; trùng số {np.mean(a_[hai] == b_[hai]):.1%}; "
        f"chỉ A1 có {int((cb & ~ca).sum()):,}; chỉ nguồn kia có {int((ca & ~cb).sum()):,}")
khop(REG, "vin_regex_features (đầu vào c3)")
PH = pd.read_parquet("data/processed/w5/df_cc_b0b.parquet", columns=["id", "phan"])
duoc = set(PH.id[PH.phan.isin(["kham_pha", "kiem_chung"])])
vao_w5 = C.id.isin(duoc).values
say(f"  Tin V (phần CV) thuộc phần kham_pha/kiem_chung của w5: {int(vao_w5.sum()):,}; thuộc giu_lai hoặc không có ở w5: {int((~vao_w5).sum()):,} (không nối)")
for f in ["dac_diem_regex", "dac_diem_llm_tat_ca"]:
    W = pd.read_parquet(f"data/processed/w5/{f}.parquet", columns=["id", "tang_so"])
    W = W[W.id.isin(duoc)].drop_duplicates("id").set_index("id")
    khop(W.tang_so.reindex(C.id).values, f"w5 {f} ({int(C.id.isin(W.index).sum()):,} tin V có dòng)")

# mẫu 40 tin để điều phối kiểm (không có cột giá; số dài ≥ 8 chữ số bị che)
che = lambda s: re.sub(r"\d+(?:[.,]\d+)*\s*(?:tỷ|tỉ|ty|triệu|trieu|tr\b|tr/|đ\b|vnđ|vnd|usd)", "[giá]", re.sub(r"(?:\d[\s.]?){8,}", "[số]", s))   # che SĐT và số tiền
def doan_(i, sp):
    if sp is None: return ""
    phan, a_, b_ = sp; t = B.NFC(C["name"].iat[i] if phan == "tieu_de" else C.description.iat[i]).lower()
    return f"[{phan}] " + che(t[max(0, a_ - 60):b_ + 60]).replace("\n", " ")
co = np.flatnonzero((R.toa.notna() | R.tang.notna() | R.ma_can.notna()).values)
mau = np.sort(np.random.default_rng(SEED).choice(co, 40, replace=False))
pd.DataFrame([dict(id=C.id.iat[i], dai_do_thi=C.dai_do_thi.iat[i], toa=R.toa.iat[i], doan_toa=doan_(i, R.span_toa.iat[i]),
                   tang=R.tang.iat[i], nguon_tang=R.nguon_tang.iat[i], doan_tang=doan_(i, R.span_tang.iat[i]),
                   ma_can=R.ma_can.iat[i], doan_ma_can=doan_(i, R.span_can.iat[i]), nhieu_can=R.nhieu_can.iat[i]) for i in mau]
             ).to_csv(OUT / "a_mau_kiem_toa.csv", index=False, encoding="utf-8-sig")
# mẫu phụ (thêm ngoài giao việc, để kiểm tầng và mã căn vì mẫu chính gần như chỉ có tòa): 20 tin có tầng + 20 tin có mã căn đầy đủ, seed 42
rg = np.random.default_rng(SEED)
m1 = rg.choice(np.flatnonzero(R.tang.notna().values), 20, replace=False); m2_ = rg.choice(np.setdiff1d(np.flatnonzero(R.ma_can_day_du.notna().values), m1), 20, replace=False)
pd.DataFrame([dict(id=C.id.iat[i], loai=l, dai_do_thi=C.dai_do_thi.iat[i], toa=R.toa.iat[i], doan_toa=doan_(i, R.span_toa.iat[i]),
                   tang=R.tang.iat[i], nguon_tang=R.nguon_tang.iat[i], doan_tang=doan_(i, R.span_tang.iat[i]),
                   ma_can=R.ma_can.iat[i], doan_ma_can=doan_(i, R.span_can.iat[i])) for l, mm_ in [("co_tang", np.sort(m1)), ("co_ma_can", np.sort(m2_))] for i in mm_]
             ).to_csv(OUT / "a_mau_kiem_tang.csv", index=False, encoding="utf-8-sig")
say(f"  Mẫu kiểm: results/vin2/a_mau_kiem_toa.csv (40 tin ngẫu nhiên seed 42 trong {len(co):,} tin có ít nhất một giá trị); mẫu phụ results/vin2/a_mau_kiem_tang.csv (20 tin có tầng + 20 tin có mã căn)")

# ==================== A2. sàn nhiễu giá rao ====================
say("\n--- A2. Sàn nhiễu giá rao: nhóm 'cùng căn' (≤ 60 ngày) ---")
pk = C.phan_khu.values; area = C.area.values; ts = C.nhom_tai_san.values
def nhom_cung_can(dung_tang, dung_ma):
    n = len(C); par = np.arange(n)
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    def u(i, j):
        a_, b_ = f(i), f(j)
        if a_ != b_: par[b_] = a_
    ok = R.toa.notna().values & (R.tang.notna().values if dung_tang else True)
    key = pd.Series(list(zip(pk, R.toa, R.tang))) if dung_tang else pd.Series(list(zip(pk, R.toa)))
    for _, idx in key[ok].groupby(key[ok]).groups.items():
        idx = np.asarray(idx)
        if len(idx) < 2: continue
        idx = idx[np.argsort(area[idx], kind="stable")]
        for p_, i in enumerate(idx):
            for j in idx[p_ + 1:]:
                if area[j] - area[i] > 1: break
                if abs(ngay[i] - ngay[j]) <= 60: u(i, j)
    if dung_ma:
        okm = R.ma_can_day_du.notna().values; km = pd.Series(list(zip(pk, R.ma_can_day_du)))
        for _, idx in km[okm].groupby(km[okm]).groups.items():
            idx = np.asarray(idx)
            for p_, i in enumerate(idx):
                for j in idx[p_ + 1:]:
                    if abs(ngay[i] - ngay[j]) <= 60: u(i, j)
    lab = np.array([f(i) for i in range(n)]); sz = pd.Series(lab).map(pd.Series(lab).value_counts()).values
    return lab, sz
def lech(lab, sz, ten):
    rows = []; m2 = sz >= 2
    D = pd.DataFrame({"g": lab[m2], "y": yc[m2], "ts": ts[m2]})
    D["dev"] = (D.y - D.groupby("g").y.transform("median")).abs()
    nts = D.groupby("g").ts.transform("nunique")
    for loai, mm in [("tat_ca", np.ones(len(D), bool)), ("cung_nhom_tai_san", (nts == 1).values), ("khac_nhom_tai_san", (nts >= 2).values)]:
        d = D[mm]
        if not len(d): continue
        q = np.percentile(d.dev, [50, 75, 90])
        rows.append(dict(ban=ten, loai=loai, so_nhom=d.g.nunique(), so_tin=len(d), co_nhom_tb=len(d) / d.g.nunique(), co_nhom_max=int(d.groupby("g").size().max()),
                         ty_le_lech_0=(d.dev < 1e-9).mean() * 100, trung_vi_lech_log=q[0], trung_vi_lech_pct=(np.exp(q[0]) - 1) * 100,
                         p75_pct=(np.exp(q[1]) - 1) * 100, p90_pct=(np.exp(q[2]) - 1) * 100))
        r = rows[-1]
        say(f"  [{ten:5s}|{loai:18s}] {r['so_nhom']:,} nhóm, {r['so_tin']:,} tin (cỡ TB {r['co_nhom_tb']:.2f}, lớn nhất {r['co_nhom_max']}); "
            f"|ln ppm − trung vị nhóm|: trung vị {r['trung_vi_lech_pct']:.2f}% | P75 {r['p75_pct']:.2f}% | P90 {r['p90_pct']:.2f}% | lệch 0: {r['ty_le_lech_0']:.1f}% tin")
    return rows
lab_c, sz_c = nhom_cung_can(True, True)
lab_l, sz_l = nhom_cung_can(False, False)
A2 = lech(lab_c, sz_c, "chat") + lech(lab_l, sz_l, "long")
pd.DataFrame(A2).round(4).to_csv(OUT / "a2_san_nhieu.csv", index=False, encoding="utf-8-sig")
say("  (bản chặt: cùng phân khu + tòa + tầng + |Δ diện tích| ≤ 1 m², hoặc cùng phân khu + mã căn; bản lỏng: bỏ tầng và mã căn; nối bắc cầu)")

# ==================== chỉ số ====================
def chi_so(ten, kb, yy, pp, cum, ghi=""):
    e = np.exp(pp - yy) - 1; a_ = np.abs(e)
    c = pd.factorize(cum)[0]; K = c.max() + 1
    W = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, c]
    o = np.argsort(a_); av, Wo = a_[o], W[:, o]; cw = np.cumsum(Wo, 1); cw /= cw[:, -1:]
    md = av[np.minimum((cw < 0.5).sum(1), len(av) - 1)] * 100
    r = dict(phep=ten, kich_ban=kb, n=len(yy), so_phan_khu=K, MdAPE=np.median(a_) * 100, MdAPE_lo=np.percentile(md, 2.5), MdAPE_hi=np.percentile(md, 97.5),
             MdPE=np.median(e) * 100, PPE5=(a_ < 0.05).mean() * 100, PPE10=(a_ < 0.10).mean() * 100, PPE20=(a_ < 0.20).mean() * 100, MAPE=a_.mean() * 100,
             R2_log=1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum(), ghi_chu=ghi)
    say(f"  {ten:28s} [{kb:9s}] n {r['n']:6,} ({K} phân khu) | MdAPE {r['MdAPE']:.2f}% [{r['MdAPE_lo']:.2f}; {r['MdAPE_hi']:.2f}] | MdPE {r['MdPE']:+.2f}% | "
        f"PPE5 {r['PPE5']:.1f}% | PPE10 {r['PPE10']:.1f}% | PPE20 {r['PPE20']:.1f}% | MAPE {r['MAPE']:.2f}% | R² log {r['R2_log']:.4f}")
    return r
KQ = []
def luu(ten, ids, yy, pp):
    pd.DataFrame({"id": ids, "y": yy, "pred": pp}).to_parquet(OUT / "oof_a" / f"{ten}.parquet")

# ==================== A3. c3 theo cách đánh giá mới ====================
say("\n--- A3. c3 (pipeline src/vin/vin_mo_hinh.py, không đổi tham số) ---")
p = chay("ts", COLS, PARAMS_V4, False)
KQ.append(chi_so("c3", "(i) ts", y[cv], p[cv], S.phan_khu.values[cv], "fold_ts_s42; tái tạo vin_thang.csv (MdAPE 6,43%)")); luu("c3__i_ts", S.id.values[cv], y[cv], p[cv])
pub = S.published_at.values
tr2 = cv & (pub < np.datetime64("2026-02-01"))
te0 = cv & (pub >= np.datetime64("2026-02-01")) & (pub < np.datetime64("2026-04-01"))
pk_hoc = set(S.phan_khu.values[tr2 & (S.ro_pk.values == 1)])
bo_cr = te0 & (S.ro_pk.values == 0); bo_moi = te0 & (S.ro_pk.values == 1) & ~S.phan_khu.isin(pk_hoc).values
te2 = te0 & ~bo_cr & ~bo_moi
say(f"  (ii) học: tin đăng ≤ 31/01/2026: {int(tr2.sum()):,} tin (kể cả phân khu '(chưa rõ)'); tin 01/02–31/03/2026: {int(te0.sum()):,}; "
    f"bỏ phân khu '(chưa rõ)': {int(bo_cr.sum()):,}; bỏ phân khu chưa có tin ở phần học: {int(bo_moi.sum()):,} ({S.phan_khu[bo_moi].nunique()} phân khu); "
    f"kiểm tra: {int(te2.sum()):,} tin, {S.phan_khu[te2].nunique()} phân khu")
i_tr, i_te = np.flatnonzero(tr2), np.flatnonzero(te2)
p2 = lgb.LGBMRegressor(**PARAMS_V4).fit(X.iloc[i_tr][COLS].reset_index(drop=True), y[i_tr]).predict(X.iloc[i_te][COLS].reset_index(drop=True))
KQ.append(chi_so("c3", "(ii) tg", y[i_te], p2, S.phan_khu.values[i_te], "học ≤ 31/01/2026; kiểm tra 02–03/2026, phân khu đã có tin")); luu("c3__ii_tg", S.id.values[i_te], y[i_te], p2)

# ==================== A4. rò rỉ "cùng căn" ở (i) ====================
say("\n--- A4. Rò rỉ 'cùng căn' ở (i) ---")
fts = S.fold_ts_s42.values[icv]
def ro_ri(lab, sz, fold, ten):
    D = pd.DataFrame({"g": lab, "f": fold}); nf = D.groupby("g").f.nunique()
    r = (sz >= 2) & (D.g.map(nf).values >= 2)
    say(f"  [{ten}] tin kiểm tra có tin 'cùng căn' ở phần học cùng fold: {int(r.sum()):,}/{len(D):,} = {r.mean():.2%} "
        f"(trong số tin thuộc nhóm ≥ 2: {r.sum() / max(1, (sz >= 2).sum()):.1%})")
    return r.mean()
rr = [dict(ban="chat", fold="fold_ts_s42", ty_le=ro_ri(lab_c, sz_c, fts, "chặt, fold_ts_s42")),
      dict(ban="long", fold="fold_ts_s42", ty_le=ro_ri(lab_l, sz_l, fts, "lỏng, fold_ts_s42 (mô tả)"))]
gop = L.components(len(C), [list(ts), [g if s >= 2 else None for g, s in zip(lab_c, sz_c)]])
say(f"  Nhóm gộp (nhóm tài sản ∪ nhóm cùng căn bản chặt): {pd.Series(gop).nunique():,} nhóm (nhóm tài sản: {pd.Series(ts).nunique():,}); "
    f"chia 5 fold theo nhóm (p1_lib.greedy_folds, như fold_ts_s42), seed 42")
fsua = L.greedy_folds(gop, k=5, seed=SEED)
S["fold_ts_sua"] = -1; S.loc[S.index[icv], "fold_ts_sua"] = fsua
say("  Cỡ fold mới: " + ", ".join(f"{k}: {v:,}" for k, v in pd.Series(fsua).value_counts().sort_index().items()))
rr.append(dict(ban="chat", fold="fold_ts_sua", ty_le=ro_ri(lab_c, sz_c, fsua, "chặt, fold sửa")))
rr.append(dict(ban="long", fold="fold_ts_sua", ty_le=ro_ri(lab_l, sz_l, fsua, "lỏng, fold sửa (mô tả)")))
pd.DataFrame(rr).to_csv(OUT / "a4_ro_ri.csv", index=False, encoding="utf-8-sig")
KB["ts_sua"] = dict(m=cv, fold="fold_ts_sua", nhom=np.where(cv, 0, -1), cum=S.phan_khu.values, them=None)
p4 = chay("ts_sua", COLS, PARAMS_V4, False)
KQ.append(chi_so("c3", "(i) sửa", y[cv], p4[cv], S.phan_khu.values[cv], "fold gộp nhóm tài sản ∪ cùng căn (chặt)")); luu("c3__i_sua", S.id.values[cv], y[cv], p4[cv])
# cùng tập tin với (ii) (tin 02–03/2026 thuộc phân khu đã có tin), điểm lấy từ (i) — để so (i) với (ii) trên cùng tin (mô tả)
KQ.append(chi_so("c3", "(i) ts∩ii", y[te2], p[te2], S.phan_khu.values[te2], "điểm (i) fold_ts_s42, chỉ chấm trên tập tin của (ii)"))
KQ.append(chi_so("c3", "(i) sửa∩ii", y[te2], p4[te2], S.phan_khu.values[te2], "điểm (i) fold sửa, chỉ chấm trên tập tin của (ii)"))
say(f"  MdAPE c3 (i): trước {KQ[0]['MdAPE']:.2f}% → sau sửa {KQ[2]['MdAPE']:.2f}% ({KQ[2]['MdAPE'] - KQ[0]['MdAPE']:+.2f} điểm %)")

# ==================== A5. mốc không học máy: giá căn so sánh ====================
say("\n--- A5. Mốc giá căn so sánh (trung vị ln ppm tin phần học) ---")
toa_all = np.full(len(S), None, dtype=object); toa_all[icv] = [v if isinstance(v, str) else None for v in R.toa.values]   # NaN → None (lần chạy 2 bị lỗi: NaN thành tòa 'nan')
ngay_all = np.full(len(S), np.nan); ngay_all[icv] = ngay
ddt = S.dai_do_thi.values; pk_all = S.phan_khu.values
def moc(i_tr, i_te, theo_toa):
    def bang(keys):
        D = pd.DataFrame({"k": keys, "t": ngay_all[i_tr], "y": y[i_tr]}).dropna(subset=["k"]).sort_values("t", kind="stable")
        return {k: (g.t.values, g.y.values) for k, g in D.groupby("k", sort=False)}
    Bpk = bang(pk_all[i_tr]); Bddt = pd.Series(y[i_tr]).groupby(ddt[i_tr]).median().to_dict(); gm = np.median(y[i_tr])
    Btoa = bang([f"{a}||{b}" if b is not None else None for a, b in zip(pk_all[i_tr], toa_all[i_tr])]) if theo_toa else {}
    out = np.full(len(i_te), np.nan); cap = np.empty(len(i_te), dtype=object)
    for n_, i in enumerate(i_te):
        t = ngay_all[i]
        if theo_toa and toa_all[i] is not None and f"{pk_all[i]}||{toa_all[i]}" in Btoa:
            tt_, yy_ = Btoa[f"{pk_all[i]}||{toa_all[i]}"]
            for w in (90, 180):
                a_, b_ = np.searchsorted(tt_, t - w, "left"), np.searchsorted(tt_, t, "left")
                if b_ - a_ >= 3: out[n_] = np.median(yy_[a_:b_]); cap[n_] = f"toa_{w}"; break
            if np.isfinite(out[n_]): continue
        if pk_all[i] in Bpk:
            tt_, yy_ = Bpk[pk_all[i]]
            for w in (90, 180):
                a_, b_ = np.searchsorted(tt_, t - w, "left"), np.searchsorted(tt_, t, "left")
                if b_ - a_ >= 5: out[n_] = np.median(yy_[a_:b_]); cap[n_] = f"pk_{w}"; break
            if not np.isfinite(out[n_]): out[n_] = np.median(yy_); cap[n_] = "pk_ca"
        elif ddt[i] in Bddt: out[n_] = Bddt[ddt[i]]; cap[n_] = "dai_do_thi"
        else: out[n_] = gm; cap[n_] = "toan_bo"
    return out, cap
CAP = []
def cham_moc(kb, cac_fold, theo_toa):
    i_all, p_all, c_all = [], [], []
    for i_tr, i_te in cac_fold:
        pp, cc = moc(i_tr, i_te, theo_toa); i_all.append(i_te); p_all.append(pp); c_all.append(cc)
    ii, pp, cc = np.concatenate(i_all), np.concatenate(p_all), np.concatenate(c_all)
    o = np.argsort(ii); ii, pp, cc = ii[o], pp[o], cc[o]
    ten = "moc_toa" if theo_toa else "moc_phan_khu"
    vc = pd.Series(cc).value_counts()
    CAP.extend(dict(phep=ten, kich_ban=kb, cap=k, so_tin=int(v), ty_le=v / len(cc) * 100) for k, v in vc.items())
    KQ.append(chi_so(ten, kb, y[ii], pp, pk_all[ii], "cấp dùng: " + ", ".join(f"{k} {v / len(cc):.1%}" for k, v in vc.items())))
    luu(f"{ten}__{'ii_tg' if kb.startswith('(ii)') else 'i_sua'}", S.id.values[ii], y[ii], pp)
    if kb == "(i) sửa":
        k_ = te2[ii]; KQ.append(chi_so(ten, "(i) sửa∩ii", y[ii][k_], pp[k_], pk_all[ii][k_], "điểm (i) fold sửa, chỉ chấm trên tập tin của (ii)"))
fold_sua = S.fold_ts_sua.values
F_i = [(np.flatnonzero(cv & (fold_sua != f)), np.flatnonzero(cv & (fold_sua == f))) for f in range(5)]
for theo_toa in (False, True):
    cham_moc("(ii) tg", [(i_tr, i_te)], theo_toa)
    cham_moc("(i) sửa", F_i, theo_toa)
pd.DataFrame(CAP).to_csv(OUT / "a5_cap_dung.csv", index=False, encoding="utf-8-sig")

pd.DataFrame(KQ).round(4).to_csv(OUT / "a3_a5_chi_so.csv", index=False, encoding="utf-8-sig")
say("\nBảng chỉ số: results/vin2/a3_a5_chi_so.csv | dự đoán: results/vin2/oof_a/*.parquet")
_LOG.close()

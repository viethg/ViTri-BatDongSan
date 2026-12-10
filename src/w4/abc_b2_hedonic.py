# Phép B2 (docs/w4/SPEC_DO_ABC.md mục 2; đặc tả gốc docs/w2/specs/C_trong_don_vi.md phần C2.3; decision_log điểm 413):
# hồi quy hedonic với hiệu ứng cố định đơn vị (unit_cv). Không học mô hình dự đoán. Chỉ phần CV nhà đất Đà Nẵng.
# Nhãn bắt buộc trên mọi bảng/hình: "bộ phân loại chưa đạt" nếu B1 không đạt; "tạm" cho tới khi người dùng kiểm 30 tin.
# Chạy: python src/w4/abc_b2_hedonic.py [--kiem]  → results/w4/do_abc/{b_hedonic.csv, b_hedonic_luat.csv, b_hedonic_dai_dien.csv, log_b2.txt},
#        figures/fig_w6_abc_b_vi_mo.png
import sys, json
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, statsmodels.api as sm
from eval_lib import load_p1, git_commit, ROOT
import abc_lib as A

OUT = ROOT / "results/w4/do_abc"
SEED = 42


# ---------------------------------------------------------------- công cụ ước lượng
def tru_tb(df, cols, g):
    """Trừ trung bình theo nhóm g (hiệu ứng cố định một chiều)."""
    X = df[cols].astype(float)
    return X - X.groupby(g.values).transform("mean").values


def uoc(y, X, unit, cum):
    """y, X: chưa trừ trung bình. Trả (kết quả statsmodels, tên cột giữ lại, X đã trừ, y đã trừ)."""
    Xd = tru_tb(X, list(X.columns), unit); yd = y - pd.Series(y).groupby(unit.values).transform("mean").values
    keep = [c for c in Xd.columns if np.abs(Xd[c].values).max() > 1e-12]
    r = sm.OLS(yd, Xd[keep].values).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(cum)[0]})
    return r, keep, Xd[keep].values, yd


def he_so(r, keep, ten):
    i = keep.index(ten); b, s = r.params[i], r.bse[i]
    return b, s, b - 1.959964 * s, b + 1.959964 * s


if "--kiem" in sys.argv:
    # dữ liệu giả: hiệu ứng đơn vị tương quan với tỉ lệ tin hẻm; β thật = −0,20
    rng = np.random.default_rng(SEED); J = 400; nj = rng.integers(6, 30, J); u = np.repeat(np.arange(J), nj)
    fe = rng.normal(0, 0.5, J); p_k = 1 / (1 + np.exp(-2 * fe)); kiet = (rng.random(len(u)) < p_k[u]).astype(float)
    x = rng.normal(0, 1, len(u)); yv = fe[u] - 0.20 * kiet + 0.3 * x + rng.normal(0, 0.3, len(u))
    X = pd.DataFrame({"KIET": kiet, "x": x}); us = pd.Series(u)
    r, keep, _, _ = uoc(yv, X, us, u); bfe = r.params[keep.index("KIET")]
    bols = sm.OLS(yv, sm.add_constant(X.values)).fit().params[1]
    print(f"--kiem: β thật −0,200; có hiệu ứng cố định {bfe:+.4f} (lệch {abs(bfe + 0.2):.4f}); không có {bols:+.4f}")
    assert abs(bfe + 0.2) < 0.01 and abs(bols + 0.2) > 0.05
    print("--kiem: ĐẠT"); sys.exit(0)

# ---------------------------------------------------------------- hình (vẽ từ b_hedonic.csv; vẽ lại riêng: --hinh)
def ve_hinh():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    H = pd.read_csv(OUT / "b_hedonic.csv", encoding="utf-8-sig"); nhan = H.nhan.iloc[0]
    NR_ = ["<1,7 m", "1,7–3 m", "3–4,5 m", "≥4,5 m"]; TREN = {"<1,7 m": "1,7", "1,7–3 m": "3", "3–4,5 m": "4,5"}
    def ten(v):
        if v == "KIET": return "Trong kiệt (mọi tin kiệt)"
        if v == "KHONG_RO": return "Không rõ vị trí"
        g = v[2:]
        if g.startswith("thiếu độ rộng"): return "Kiệt không ghi độ rộng, " + ("có ghi ô tô vào" if "có ô tô" in g else "không ghi ô tô")
        m = g.split(" + ")
        if m[0] == "≥4,5 m": return "Kiệt từ 4,5 m"
        if m[0] == "<1,7 m": return f"Kiệt dưới {TREN[m[-1]]} m"
        return "Kiệt " + m[0].replace("–", " đến dưới ").replace(" m", "") + " m" if len(m) == 1 else "Kiệt " + " + ".join(m)
    def khoa(v):
        if v in ("KIET", "KHONG_RO"): return (0, ["KIET", "KHONG_RO"].index(v), 0)
        g = v[2:]
        if g.startswith("thiếu"): return (2, 0 if "có ô tô" in g else 1, 0)
        m = g.split(" + "); return (1, NR_.index(m[0]), NR_.index(m[-1]))
    X = H[((H.mo_hinh == "M1") & H.bien.isin(["KIET", "KHONG_RO"])) | ((H.mo_hinh == "M2") & H.bien.str.startswith("R:"))]
    X = X[(X.ban == "chính") & X.mau.isin(["Đất", "Nhà"])]
    dong = sorted(X.bien.unique(), key=khoa)
    fig, ax = plt.subplots(figsize=(10, 0.62 * len(dong) + 1.8))
    for mau, mau_c, dy in [("Đất", A.MAU["cam"], -0.15), ("Nhà", A.MAU["xanh"], 0.15)]:
        for i_, v in enumerate(dong):
            x = X[(X.mau == mau) & (X.bien == v)]
            if len(x) == 0: continue
            x = x.iloc[0]
            ax.errorbar(x.pct, i_ + dy, xerr=[[x.pct - x.pct_lo], [x.pct_hi - x.pct]], fmt="o", color=mau_c, ms=7, elinewidth=1.6, capsize=3,
                        label=mau, zorder=3)
            ax.text(x.pct_hi + 0.6, i_ + dy, f"{x.pct:+.0f}%".replace("-", "−"), va="center", fontsize=9, color=A.MAU["chu"])
    h_, l_ = ax.get_legend_handles_labels(); u_ = dict(zip(l_, h_))
    ax.legend(u_.values(), u_.keys(), frameon=False, loc="lower right")
    ax.axvline(0, color=A.MAU["xam"], lw=1); ax.set_yticks(range(len(dong))); ax.set_yticklabels([ten(v) for v in dong]); ax.invert_yaxis()
    ax.set_xlim(right=5)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:+.0f}%".replace("-", "−")))
    ax.set_xlabel("Chênh giá/m² so với tin mặt tiền cùng đoạn đường (vạch: KTC 95%)"); ax.grid(axis="x", alpha=0.25, zorder=0)
    ax.set_title(f"Vị trí vi mô trong đoạn đường, Đà Nẵng\n({nhan})", fontsize=12)
    fig.tight_layout(); fig.savefig(ROOT / "figures/fig_w6_abc_b_vi_mo.png", dpi=220); plt.close(fig)


if "--hinh" in sys.argv:
    ve_hinh(); sys.exit(0)

LOG = open(OUT / "log_b2.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
TT = json.load(open(OUT / "b1_tom_tat.json", encoding="utf-8"))
NHAN = ("bộ phân loại chưa đạt; " if not TT["dat"] else "") + "số mô tả"     # điểm 420: người dùng kiểm 30 nhãn, đồng ý 29/30; trước đó "tạm"
say(f"===== phép B2 (điểm 413) | commit {git_commit()} | NHÃN: {NHAN} =====")
say(f"B1: p_MT {TT['p_MT']:.2f}, p_KIET {TT['p_KIET']:.2f}, p_A {TT['p_A']:.2f} → bản chính dùng `{TT['ban_chinh']}`")

# ---------------------------------------------------------------- dữ liệu
b = load_p1(with_osm=True); b = b[b.tap == "cv"].reset_index(drop=True); assert len(b) == 43187
vt = pd.read_parquet(ROOT / "data/interim/vi_tri_vi_mo_p1.parquet").set_index("scope_row").loc[b.scope_row]
LOP_CHINH, LOP_R8 = TT["ban_chinh"], ("vi_tri" if TT["ban_chinh"] == "vi_tri_r8" else "vi_tri_r8")
b["lop"], b["lop_r8"] = vt[LOP_CHINH].values, vt[LOP_R8].values
b["rong"], b["sau"] = vt.do_rong_hem_m.values, vt.do_sau_hem_m.values
ds = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["published_at"])
b["ngay"] = ds.published_at.values[b.scope_row.values]
b["gia_m2"] = np.exp(b.y)
say(f"Phần CV: {len(b):,} tin. Lớp bản chính: " + ", ".join(f"{k} {v:,}" for k, v in b.lop.value_counts().items()))

# biến kiểm soát (đặc tả gốc mục "Mô hình"); thiếu → 0 + biến báo thiếu
b["mt"] = b.mt_tren_can_dt.fillna(0); b["mt_thieu"] = b.mt_tren_can_dt.isna().astype(float)
b["pn"] = b.bedroom_count.fillna(0); b["pn_thieu"] = b.bedroom_count.isna().astype(float)
ft = b.floor_count
for k, m in {"tang_2": ft == 2, "tang_3": ft == 3, "tang_4": ft == 4, "tang_5p": ft >= 5, "tang_thieu": ft.isna()}.items():
    b[k] = m.astype(float)
for l in ["Biệt thự/Nhà liền kề", "Shophouse"]:
    b["loai_" + l[:4]] = (b.loai == l).astype(float)
for t in sorted(b.thang_idx.unique())[1:]:
    b[f"th_{t}"] = (b.thang_idx == t).astype(float)
THANG = [c for c in b.columns if c.startswith("th_")]
KS_DAT = ["ln_area", "mt", "mt_thieu", "co_lo_goc", "co_2_mat_tien", "co_so"]
KS_NHA = KS_DAT + ["loai_Biệt", "loai_Shop", "tang_2", "tang_3", "tang_4", "tang_5p", "tang_thieu", "pn", "pn_thieu", "co_cap4", "co_noi_that", "co_toa_can_ho"]


def ks(df, mau, them=()):
    """Ma trận biến kiểm soát + tháng. mau: 'dat' | 'nha' | 'gop' (biến kiểm soát nhân với nhà/đất)."""
    if mau == "dat": X = df[KS_DAT + list(them)].astype(float)
    elif mau == "nha": X = df[KS_NHA + list(them)].astype(float)
    else:
        d_ = df.la_dat.values.astype(float)
        X = pd.concat([df[KS_DAT + list(them)].astype(float).mul(d_, axis=0).add_suffix("·đất"),
                       df[KS_NHA + list(them)].astype(float).mul(1 - d_, axis=0).add_suffix("·nhà")], axis=1)
        X["la_dat"] = d_
    return pd.concat([X, df[THANG].astype(float)], axis=1)


def nhan_dang(df, lop="lop", k=2):
    c = pd.crosstab(df.unit_cv, df[lop])
    for l in ["MT", "KIET"]:
        if l not in c: c[l] = 0
    return set(c.index[(c.MT >= k) & (c.KIET >= k)])


MAU = {"dat": b.la_dat == 1, "nha": b.la_dat == 0, "gop": pd.Series(True, index=b.index)}
TEN_MAU = {"dat": "Đất", "nha": "Nhà", "gop": "Gộp"}


def mau_nd(mau, lop="lop", k=2, bo=None):
    df = b[MAU[mau]] if bo is None else b[MAU[mau] & ~bo]
    u = nhan_dang(df, lop, k)
    return df[df.unit_cv.isin(u)].copy(), u


# ---------------------------------------------------------------- cổng G2 (dữ liệu gộp)
G, UG = mau_nd("gop"); n_kiet_g = int((G.lop == "KIET").sum())
_, UD = mau_nd("dat"); _, UN = mau_nd("nha")
say(f"\nCổng G2 (gộp): {len(UG)} đơn vị nhận dạng, {n_kiet_g:,} tin KIET trong đó (cần ≥ 200 và ≥ 2.000). "
    f"Mẫu con: Đất {len(UD)} đơn vị, Nhà {len(UN)} đơn vị (hợp {len(UD | UN)}).")
G2 = len(UG) >= 200 and n_kiet_g >= 2000
LUAT = [dict(luat="G2", dieu_kien="≥ 200 đơn vị nhận dạng và ≥ 2.000 tin KIET (gộp)", gia_tri=f"{len(UG)} đơn vị; {n_kiet_g} tin KIET", dat=G2)]
if not G2:
    say("Cổng G2 KHÔNG ĐẠT: dừng (đặc tả gốc)."); pd.DataFrame(LUAT).to_csv(OUT / "b_hedonic_luat.csv", index=False, encoding="utf-8-sig"); sys.exit(0)

ROWS = []
def luu_hs(mo_hinh, mau, ban, r, keep, bien_list, df, u, ghi_chu=""):
    for v in bien_list:
        if v not in keep: continue
        be, se, lo, hi = he_so(r, keep, v)
        ROWS.append(dict(nhan=NHAN, mo_hinh=mo_hinh, mau=TEN_MAU.get(mau, mau), ban=ban, bien=v, beta=be, se=se, lo=lo, hi=hi,
                         pct=(np.exp(be) - 1) * 100, pct_lo=(np.exp(lo) - 1) * 100, pct_hi=(np.exp(hi) - 1) * 100,
                         n=len(df), n_don_vi_nhan_dang=len(u), n_kiet=int((df.lop == "KIET").sum()), n_bien=int(df[v].sum()) if v in df else None, ghi_chu=ghi_chu))


def m1(mau, lop="lop", k=2, bo=None, them=(), bo_kr=False, ban="chính"):
    df, u = mau_nd(mau, lop, k, bo)
    if bo_kr: df = df[df[lop] != "KHONG_RO"].copy()
    df["KIET"] = (df[lop] == "KIET").astype(float); df["KHONG_RO"] = (df[lop] == "KHONG_RO").astype(float)
    blk = ["KIET"] + ([] if bo_kr else ["KHONG_RO"])
    X = pd.concat([df[blk], ks(df, mau, them)], axis=1)
    r, keep, Xd, yd = uoc(df.y.values, X, df.unit_cv, df.nhom_don_vi.values)
    luu_hs("M1", mau, ban, r, keep, blk, df, u)
    return r, keep, df, u, Xd, yd


def rss_bo_khoi(Xd, yd, keep, blk):
    full = ((yd - Xd @ np.linalg.lstsq(Xd, yd, rcond=None)[0]) ** 2).sum()
    j = [i for i, c in enumerate(keep) if c not in blk]; X0 = Xd[:, j]
    red = ((yd - X0 @ np.linalg.lstsq(X0, yd, rcond=None)[0]) ** 2).sum()
    return 1 - full / red


say("\n=== M1 (KIET, KHONG_RO so với MT; hiệu ứng cố định unit_cv; SE theo cụm nhom_don_vi) ===")
M1 = {}
for mau in ["dat", "nha", "gop"]:
    r, keep, df, u, Xd, yd = m1(mau); M1[mau] = (r, keep, df, u, Xd, yd)
    be, se, lo, hi = he_so(r, keep, "KIET")
    say(f"  {TEN_MAU[mau]:4s}: {len(u)} đơn vị nhận dạng, {len(df):,} tin ({int((df.lop == 'KIET').sum()):,} KIET); "
        f"KIET {(np.exp(be) - 1) * 100:+.1f}% [{(np.exp(lo) - 1) * 100:+.1f}; {(np.exp(hi) - 1) * 100:+.1f}]; "
        f"phần phương sai trong đơn vị do khối vị trí: {rss_bo_khoi(Xd, yd, keep, ['KIET', 'KHONG_RO']) * 100:.2f}%")

# kiểm chéo KTC của M1 (Đất, Nhà) bằng bootstrap theo cụm (WLS trên dữ liệu đã trừ trung bình; mỗi đơn vị nằm gọn trong một cụm)
def boot_beta(Xd, yd, cum, j, B=1000):
    cl, W = A.trong_so(cum, B, SEED); out = np.empty(B)
    for i, wk in enumerate(W):
        w = wk[cl]; Xw = Xd * w[:, None]
        out[i] = np.linalg.solve(Xw.T @ Xd, Xw.T @ yd)[j]
    return out
for mau in ["dat", "nha"]:
    r, keep, df, u, Xd, yd = M1[mau]
    assert df.groupby("unit_cv").nhom_don_vi.nunique().max() == 1
    bb = boot_beta(Xd, yd, df.nhom_don_vi.values, keep.index("KIET")); be, se, lo, hi = he_so(r, keep, "KIET")
    blo, bhi = np.percentile(bb, [2.5, 97.5]); ti = (bhi - blo) / (hi - lo)
    say(f"  Kiểm chéo {TEN_MAU[mau]}: KTC β theo cụm [{lo:+.4f}; {hi:+.4f}], bootstrap [{blo:+.4f}; {bhi:+.4f}]; tỉ số độ rộng {ti:.2f}"
        + (" → LỆCH NHIỀU (> 25%)" if abs(ti - 1) > 0.25 else ""))
    ROWS.append(dict(nhan=NHAN, mo_hinh="M1 kiểm chéo bootstrap", mau=TEN_MAU[mau], ban="chính", bien="KIET", beta=be, lo=blo, hi=bhi,
                     pct=(np.exp(be) - 1) * 100, pct_lo=(np.exp(blo) - 1) * 100, pct_hi=(np.exp(bhi) - 1) * 100, ghi_chu=f"tỉ số độ rộng KTC {ti:.2f}"))


# ---------------------------------------------------------------- M2, M3 (nhóm theo bảng giá đất nhà nước, luật gộp điểm 40)
NR = ["<1,7 m", "1,7–3 m", "3–4,5 m", "≥4,5 m"]; CR = [0, 1.7, 3, 4.5, np.inf]
NS = ["<50 m", "50–100 m", "100–150 m", "150–200 m", "≥200 m"]; CS = [0, 50, 100, 150, 200, np.inf]

def gop(ten, dem, huong):
    """ten: danh sách nhóm theo thứ tự (hẹp→rộng hoặc gần→xa); dem: số tin KIET từng nhóm; huong: +1 gộp về phía sau (rộng hơn / xa hơn).
    Trả ánh xạ nhóm gốc → nhóm sau gộp (tên ghép)."""
    nh = [[t] for t in ten]; c = list(dem)
    while len(nh) > 1 and min(c) < 100:
        i = int(np.argmin(c))                                   # nhóm ít tin nhất trước
        if huong > 0: j = i + 1 if i < len(nh) - 1 else i - 1  # độ rộng: về phía rộng hơn; nhóm rộng nhất về phía hẹp hơn
        else: j = i - 1 if i > 0 else i + 1                     # độ sâu: về phía gần hơn; nhóm gần nhất về phía xa hơn
        a, z = min(i, j), max(i, j); nh[a] = nh[a] + nh[z]; c[a] = c[a] + c[z]; del nh[z]; del c[z]
    return {t: " + ".join(g) if len(g) > 1 else g[0] for g in nh for t in g}, [" + ".join(g) if len(g) > 1 else g[0] for g in nh]

def nhom_rong(df, lop="lop"):
    k = df[lop] == "KIET"; g = pd.Series(None, index=df.index, dtype=object)
    g[k & df.rong.notna()] = pd.cut(df.rong[k & df.rong.notna()], CR, right=False, labels=NR).astype(str)
    g[k & df.rong.isna() & (df.co_oto == 1)] = "thiếu độ rộng, có ô tô"
    g[k & df.rong.isna() & (df.co_oto != 1)] = "thiếu độ rộng, không ô tô"
    dem = [int((g == t).sum()) for t in NR]
    mp, sau = gop(NR, dem, +1)
    say(f"    nhóm độ rộng trước gộp: " + ", ".join(f"{t} {n}" for t, n in zip(NR, dem)) + f" | sau gộp: {sau} | thiếu+ô tô {int((g == 'thiếu độ rộng, có ô tô').sum())}, thiếu không ô tô {int((g == 'thiếu độ rộng, không ô tô').sum())}")
    g = g.map(lambda t: mp.get(t, t) if isinstance(t, str) else t)
    return g, sau

def m2(mau, lop="lop", sau_on=False, ban="chính"):
    df, u = mau_nd(mau, lop)
    say(f"  M{'3' if sau_on else '2'} {TEN_MAU[mau]}:")
    g, sau = nhom_rong(df, lop); blk = []
    for t in sau + ["thiếu độ rộng, có ô tô", "thiếu độ rộng, không ô tô"]:
        c = "R:" + t; df[c] = (g == t).astype(float); blk.append(c)
    df["KHONG_RO"] = (df[lop] == "KHONG_RO").astype(float); blk.append("KHONG_RO")
    blk_s = []
    if sau_on:
        k = df[lop] == "KIET"; s = pd.Series(None, index=df.index, dtype=object)
        s[k & df.sau.notna()] = pd.cut(df.sau[k & df.sau.notna()], CS, right=False, labels=NS).astype(str)
        dem = [int((s == t).sum()) for t in NS]; mp, sgop = gop(NS, dem, -1)
        say(f"    nhóm độ sâu trước gộp: " + ", ".join(f"{t} {n}" for t, n in zip(NS, dem)) + f" | sau gộp: {sgop} | KIET không ghi độ sâu {int((k & df.sau.isna()).sum())}")
        s = s.map(lambda t: mp.get(t, t) if isinstance(t, str) else t)
        for t in sgop[1:]:                     # gốc: nhóm gần nhất (sau gộp)
            c = "S:" + t; df[c] = (s == t).astype(float); blk_s.append(c)
        c = "S:không ghi độ sâu"; df[c] = (k & df.sau.isna()).astype(float); blk_s.append(c)
        say(f"    gốc của độ sâu: {sgop[0]}")
    X = pd.concat([df[blk + blk_s], ks(df, mau)], axis=1)
    r, keep, Xd, yd = uoc(df.y.values, X, df.unit_cv, df.nhom_don_vi.values)
    luu_hs("M3" if sau_on else "M2", mau, ban, r, keep, blk + blk_s, df, u)
    for v in blk + blk_s:
        if v in keep:
            be, se, lo, hi = he_so(r, keep, v)
            say(f"    {v:32s} n {int(df[v].sum()):5d}  {(np.exp(be) - 1) * 100:+6.1f}% [{(np.exp(lo) - 1) * 100:+6.1f}; {(np.exp(hi) - 1) * 100:+6.1f}]")
    say(f"    phần phương sai trong đơn vị do khối vị trí: {rss_bo_khoi(Xd, yd, keep, blk + blk_s) * 100:.2f}%")
    return r, keep, sau, blk, blk_s

say("\n=== M2 (6 nhóm hẻm theo độ rộng; gốc MT) ===")
M2 = {mau: m2(mau) for mau in ["gop", "dat", "nha"]}
# V2: nhóm hẹp nhất (sau gộp) so với nhóm có ≥ 4,5 m, mô hình gộp
r, keep, sau, blk, _ = M2["gop"]
hep, rong = "R:" + sau[0], "R:" + [t for t in sau if "≥4,5 m" in t][0]
if hep == rong:
    V2 = dict(luat="V2", dieu_kien="hẻm hẹp nhất khác nhóm ≥ 4,5 m (KTC hiệu không chứa 0)", gia_tri="mọi nhóm gộp làm một: không xét được", dat=False)
else:
    i, j = keep.index(hep), keep.index(rong); cvm = r.cov_params(); dlt = r.params[i] - r.params[j]
    sd = np.sqrt(cvm[i, i] + cvm[j, j] - 2 * cvm[i, j]); lo, hi = dlt - 1.959964 * sd, dlt + 1.959964 * sd
    V2 = dict(luat="V2", dieu_kien="hẻm hẹp nhất khác nhóm ≥ 4,5 m (KTC hiệu không chứa 0)",
              gia_tri=f"{hep[2:]} − {rong[2:]}: β {dlt:+.4f} [{lo:+.4f}; {hi:+.4f}] (= {(np.exp(dlt) - 1) * 100:+.1f}% [{(np.exp(lo) - 1) * 100:+.1f}; {(np.exp(hi) - 1) * 100:+.1f}])",
              dat=bool(lo > 0 or hi < 0))

say("\n=== M3 (thêm độ sâu; chỉ khi ≥ 300 tin KIET có độ sâu trong đơn vị nhận dạng gộp) ===")
n_sau = int(((G.lop == "KIET") & G.sau.notna()).sum()); say(f"  Tin KIET có độ sâu trong đơn vị nhận dạng gộp: {n_sau}")
if n_sau >= 300:
    r3, keep3, _, _, blk_s = m2("gop", sau_on=True)
    ss = [c for c in blk_s if c != "S:không ghi độ sâu"]
    if ss:
        be, se, lo, hi = he_so(r3, keep3, ss[-1])
        V4 = dict(luat="V4", dieu_kien="M3 chạy được; nhóm sâu nhất khác nhóm gần nhất (KTC không chứa 0)",
                  gia_tri=f"{ss[-1][2:]}: {(np.exp(be) - 1) * 100:+.1f}% [{(np.exp(lo) - 1) * 100:+.1f}; {(np.exp(hi) - 1) * 100:+.1f}]", dat=bool(lo > 0 or hi < 0))
    else:
        V4 = dict(luat="V4", dieu_kien="M3 chạy được; nhóm sâu nhất khác nhóm gần nhất", gia_tri="mọi nhóm độ sâu gộp làm một", dat=False)
else:
    say("  Không đủ dữ liệu: M3 không chạy.")
    V4 = dict(luat="V4", dieu_kien="M3 chạy được (≥ 300 tin KIET có độ sâu)", gia_tri=f"{n_sau} tin: không đủ dữ liệu", dat=False)

# ---------------------------------------------------------------- M4 (KIET × quận, gộp)
say("\n=== M4 (KIET theo quận; gộp) ===")
df = G.copy(); quan = sorted(df.quan.unique()); blk = []
for q in quan:
    c = "KIET×" + q; df[c] = ((df.lop == "KIET") & (df.quan == q)).astype(float); blk.append(c)
df["KHONG_RO"] = (df.lop == "KHONG_RO").astype(float)
X = pd.concat([df[blk + ["KHONG_RO"]], ks(df, "gop")], axis=1)
r4, keep4, _, _ = uoc(df.y.values, X, df.unit_cv, df.nhom_don_vi.values)
du = []
for q in quan:
    nu = df[df.quan == q].unit_cv.nunique(); nk = int(((df.lop == "KIET") & (df.quan == q)).sum())
    ok = nu >= 30 and nk >= 300 and ("KIET×" + q) in keep4
    if ok: du.append("KIET×" + q)
    be, se, lo, hi = he_so(r4, keep4, "KIET×" + q) if ("KIET×" + q) in keep4 else (np.nan,) * 4
    say(f"  {q:14s} {nu:3d} đơn vị nhận dạng, {nk:5d} tin KIET {'(đủ điều kiện)' if ok else '(không đủ: không báo)'}"
        + (f": {(np.exp(be) - 1) * 100:+.1f}% [{(np.exp(lo) - 1) * 100:+.1f}; {(np.exp(hi) - 1) * 100:+.1f}]" if ok else ""))
luu_hs("M4", "gop", "chính", r4, keep4, du, df, UG, "chỉ quận đủ điều kiện")
if len(du) >= 2:
    idx = [keep4.index(c) for c in du]; R_ = np.zeros((len(idx) - 1, len(keep4)))
    for k_, (a, z) in enumerate(zip(idx[:-1], idx[1:])): R_[k_, a], R_[k_, z] = 1, -1
    w = r4.wald_test(R_, scalar=True); pv = float(w.pvalue)
    V3 = dict(luat="V3", dieu_kien="Wald (vững theo cụm): mức chênh như nhau ở các quận đủ điều kiện, p < 0,05",
              gia_tri=f"{len(du)} quận; χ² {float(w.statistic):.2f}, p = {pv:.4f}", dat=bool(pv < 0.05))
else:
    V3 = dict(luat="V3", dieu_kien="Wald theo quận p < 0,05", gia_tri=f"{len(du)} quận đủ điều kiện: không xét được", dat=False)
say(f"  {V3['gia_tri']}")

# ---------------------------------------------------------------- R2–R8
say("\n=== Kiểm độ vững (hệ số KIET; % chênh so với MT) ===")
CHINH = {m: he_so(M1[m][0], M1[m][1], "KIET")[0] for m in ["dat", "nha", "gop"]}
RB = {}
def bao(ma, mau, r, keep):
    be, se, lo, hi = he_so(r, keep, "KIET"); RB[(ma, mau)] = be
    say(f"  {ma:3s} {TEN_MAU[mau]:4s}: {(np.exp(be) - 1) * 100:+.1f}% [{(np.exp(lo) - 1) * 100:+.1f}; {(np.exp(hi) - 1) * 100:+.1f}] (bản chính {(np.exp(CHINH[mau]) - 1) * 100:+.1f}%)")
for mau in ["dat", "nha"]:
    RB[("R1", "dat")] = CHINH["dat"]
    r, keep, *_ = m1(mau, them=("co_kinh_doanh", "co_oto"), ban="R2"); bao("R2", mau, r, keep)
    r, keep, *_ = m1(mau, bo=(b.gia_m2_bien == 1), ban="R3"); bao("R3", mau, r, keep)
    r, keep, *_ = m1(mau, k=5, ban="R4"); bao("R4", mau, r, keep)
    r, keep, *_ = m1(mau, bo_kr=True, ban="R5"); bao("R5", mau, r, keep)
    r, keep, *_ = m1(mau, lop="lop_r8", ban=f"R8 ({LOP_R8})"); bao("R8", mau, r, keep)
say("  R1 = M1 Đất (bản chính).")

# R6: ghép cặp trong đơn vị
def r6(mau):
    df = b[MAU[mau]]; mt = df[df.lop == "MT"]; ki = df[df.lop == "KIET"].sort_values("scope_row")
    pool = {k: g for k, g in mt.groupby(["unit_cv", "loai"])}; dung = set(); cap = []
    for t in ki.itertuples():
        g = pool.get((t.unit_cv, t.loai))
        if g is None: continue
        a = np.exp(g.ln_area.values); ok = (np.abs(a / np.exp(t.ln_area) - 1) <= 0.2) & (np.abs((g.ngay - t.ngay).dt.days.values) <= 30) & ~g.scope_row.isin(dung).values
        if not ok.any(): continue
        c = g[ok]; c = c.iloc[np.lexsort((c.scope_row.values, np.abs(c.ln_area.values - t.ln_area)))[0]]
        dung.add(c.scope_row); cap.append((t.y - c.y, t.nhom_don_vi, t.unit_cv))
    C = pd.DataFrame(cap, columns=["d", "cum", "u"]); cl, W = A.trong_so(C.cum.values, 1000, SEED)
    bs = (W @ np.bincount(cl, C.d.values, cl.max() + 1)) / (W @ np.bincount(cl, minlength=cl.max() + 1))
    lo, hi = np.percentile(bs, [2.5, 97.5]); m = C.d.mean(); RB[("R6", mau)] = m
    ROWS.append(dict(nhan=NHAN, mo_hinh="R6 ghép cặp", mau=TEN_MAU[mau], ban="R6", bien="KIET − MT", beta=m, lo=lo, hi=hi,
                     pct=(np.exp(m) - 1) * 100, pct_lo=(np.exp(lo) - 1) * 100, pct_hi=(np.exp(hi) - 1) * 100, n=len(C), n_don_vi_nhan_dang=C.u.nunique()))
    say(f"  R6  {TEN_MAU[mau]:4s}: {len(C):,} cặp ở {C.u.nunique()} đơn vị; {(np.exp(m) - 1) * 100:+.1f}% [{(np.exp(lo) - 1) * 100:+.1f}; {(np.exp(hi) - 1) * 100:+.1f}]")
for mau in ["dat", "nha"]: r6(mau)
f7 = 1 / (TT["p_MT"] + TT["p_KIET"] - 1)
for mau in ["dat", "nha"]:
    be, se, lo, hi = he_so(M1[mau][0], M1[mau][1], "KIET")
    ROWS.append(dict(nhan=NHAN, mo_hinh="R7 hiệu chỉnh phân loại nhầm", mau=TEN_MAU[mau], ban="R7", bien="KIET", beta=be * f7, lo=lo * f7, hi=hi * f7,
                     pct=(np.exp(be * f7) - 1) * 100, pct_lo=(np.exp(lo * f7) - 1) * 100, pct_hi=(np.exp(hi * f7) - 1) * 100, ghi_chu=f"hệ số {f7:.3f}"))
    say(f"  R7  {TEN_MAU[mau]:4s}: × {f7:.3f} → {(np.exp(be * f7) - 1) * 100:+.1f}% [{(np.exp(lo * f7) - 1) * 100:+.1f}; {(np.exp(hi * f7) - 1) * 100:+.1f}]")

# ---------------------------------------------------------------- V1, V5
v1 = [he_so(M1[m][0], M1[m][1], "KIET") for m in ["dat", "nha"]]
V1 = dict(luat="V1", dieu_kien="hệ số KIET của M1 âm, KTC không chứa 0, ở cả Đất và Nhà",
          gia_tri="; ".join(f"{TEN_MAU[m]} {(np.exp(x[0]) - 1) * 100:+.1f}% [{(np.exp(x[2]) - 1) * 100:+.1f}; {(np.exp(x[3]) - 1) * 100:+.1f}]" for m, x in zip(["dat", "nha"], v1)),
          dat=all(x[3] < 0 for x in v1))
ct = []
for mau in ["dat", "nha"]:
    for ma in (["R1"] if mau == "dat" else []) + ["R4", "R6", "R8"]:
        v, c = RB[(ma, mau)], CHINH[mau]; ok = np.sign(v) == np.sign(c) and abs(v - c) <= abs(c) / 2
        ct.append((f"{ma} {TEN_MAU[mau]}", v, ok))
V5 = dict(luat="V5", dieu_kien="R1, R4, R6, R8 cùng dấu với bản chính, lệch ≤ ½ độ lớn (Đất và Nhà)",
          gia_tri="; ".join(f"{t} β {v:+.3f} {'đạt' if o else 'KHÔNG'}" for t, v, o in ct), dat=all(o for _, _, o in ct))

# ---------------------------------------------------------------- tính đại diện, độ phủ, tính lại trọng số (V6)
say("\n=== Tính đại diện của đơn vị nhận dạng (gộp) ===")
dv = b.groupby("unit_cv").agg(gia=("gia_m2", "median"), n=("y", "size"), kiet=("lop", lambda s: (s == "KIET").sum()), dat=("la_dat", "mean"),
                              dai=("chieu_dai_don_vi_m", "first"), quan=("quan", "first"), muc_phuong=("dac_trung_muc_phuong", "mean"))
t1, t2 = np.percentile(dv.gia, [100 / 3, 200 / 3]); dv["muc_gia"] = np.where(dv.gia < t1, "thấp", np.where(dv.gia < t2, "vừa", "cao"))
b["muc_gia"] = b.unit_cv.map(dv.muc_gia); G["muc_gia"] = G.unit_cv.map(dv.muc_gia)
nhom = {"(i) nhận dạng": dv.index.isin(list(UG)), "(ii) có KIET, không nhận dạng": (dv.kiet > 0) & ~dv.index.isin(list(UG)), "(iii) mọi đơn vị": np.ones(len(dv), bool)}
DD = []
for ten, m in nhom.items():
    d_ = dv[m]; bb_ = b[b.unit_cv.isin(d_.index)]
    DD.append(dict(nhom=ten, so_don_vi=len(d_), so_tin=len(bb_), so_tin_kiet=int((bb_.lop == "KIET").sum()),
                   ti_le_quan="; ".join(f"{q} {v:.0%}" for q, v in bb_.quan.value_counts(normalize=True).items()),
                   gia_m2_trung_vi_don_vi=d_.gia.median(), do_dai_trung_vi_m=d_.dai.median(), so_tin_trung_vi=d_.n.median(),
                   ti_le_dat=bb_.la_dat.mean(), ti_le_tin_chi_biet_phuong=bb_.dac_trung_muc_phuong.mean()))
    say(f"  {ten}: {len(d_):,} đơn vị, {len(bb_):,} tin ({DD[-1]['so_tin_kiet']:,} KIET); giá/m² trung vị đơn vị {d_.gia.median():.1f} tr; "
        f"độ dài trung vị {d_.dai.median():.0f} m; tin/đơn vị {d_.n.median():.0f}; đất {bb_.la_dat.mean():.0%}; chỉ biết phường {bb_.dac_trung_muc_phuong.mean():.0%}")
    say(f"      quận: {DD[-1]['ti_le_quan']}")
phu_k = (G.lop == "KIET").sum() / (b.lop == "KIET").sum(); phu_t = len(G) / len(b)
say(f"  Độ phủ: đơn vị nhận dạng chứa {phu_k:.1%} tin KIET và {phu_t:.1%} tin phần CV.")
DD.append(dict(nhom="độ phủ", so_tin=len(G), so_tin_kiet=int((G.lop == "KIET").sum()), ti_le_quan=f"KIET {phu_k:.4f}; mọi tin {phu_t:.4f}"))

def tinh_lai(cot):
    """Ước KIET theo tầng (M1 gộp trên đơn vị nhận dạng gộp của tầng) rồi lấy trung bình theo tỉ lệ tin KIET của tầng trong mọi tin KIET phần CV."""
    tong_k = (b.lop == "KIET").sum(); tang, Xs = [], {}
    for t, g in G.groupby(cot):
        nu, nk, w = g.unit_cv.nunique(), int((g.lop == "KIET").sum()), ((b.lop == "KIET") & (b[cot] == t)).sum() / tong_k
        if nu < 30 or nk < 300:
            tang.append(dict(tang=t, so_dv=nu, so_kiet=nk, ti_le_kiet_dich=w, beta=np.nan, ghi_chu="ngoài phạm vi kết luận")); continue
        g = g.copy(); g["KIET"] = (g.lop == "KIET").astype(float); g["KHONG_RO"] = (g.lop == "KHONG_RO").astype(float)
        X = pd.concat([g[["KIET", "KHONG_RO"]], ks(g, "gop")], axis=1)
        r, keep, Xd, yd = uoc(g.y.values, X, g.unit_cv, g.nhom_don_vi.values)
        tang.append(dict(tang=t, so_dv=nu, so_kiet=nk, ti_le_kiet_dich=w, beta=he_so(r, keep, "KIET")[0], ghi_chu=""))
        Xs[t] = (Xd, yd, keep.index("KIET"), g.nhom_don_vi.values)
    T_ = pd.DataFrame(tang); ok = T_.beta.notna(); ww = T_.ti_le_kiet_dich[ok] / T_.ti_le_kiet_dich[ok].sum()
    est = float((T_.beta[ok] * ww).sum())
    # bootstrap theo nhom_don_vi trên toàn mẫu gộp (cùng bộ trọng số cho mọi tầng)
    cum_all = pd.factorize(G.nhom_don_vi.values)[0]; KC = cum_all.max() + 1
    Wm = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)
    ma = dict(zip(G.nhom_don_vi.values, cum_all)); bs = np.zeros(1000)
    for t, w_ in zip(T_.tang[ok], ww):
        Xd, yd, j, cm = Xs[t]; ci = np.array([ma[c] for c in cm])
        for i in range(1000):
            wr = Wm[i][ci]; Xw = Xd * wr[:, None]
            try: bs[i] += w_ * np.linalg.solve(Xw.T @ Xd, Xw.T @ yd)[j]
            except np.linalg.LinAlgError: bs[i] = np.nan
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    return T_, est, lo, hi, 1 - T_.ti_le_kiet_dich[ok].sum()
V6g = []
for cot, ten in [("quan", "theo quận"), ("muc_gia", "theo mức giá đơn vị")]:
    T_, est, lo, hi, ngoai = tinh_lai(cot)
    say(f"  Tính lại trọng số {ten}: β {est:+.4f} [{lo:+.4f}; {hi:+.4f}] = {(np.exp(est) - 1) * 100:+.1f}% [{(np.exp(lo) - 1) * 100:+.1f}; {(np.exp(hi) - 1) * 100:+.1f}]; "
        f"tin KIET ngoài phạm vi kết luận {ngoai:.1%}")
    for x in T_.itertuples():
        say(f"      {x.tang}: {x.so_dv} đơn vị, {x.so_kiet} KIET, tỉ lệ KIET đích {x.ti_le_kiet_dich:.1%}, β {x.beta:+.4f} {x.ghi_chu}")
        DD.append(dict(nhom=f"tầng {ten}: {x.tang}", so_don_vi=x.so_dv, so_tin_kiet=x.so_kiet, ti_le_quan=f"tỉ lệ KIET đích {x.ti_le_kiet_dich:.4f}; β {x.beta:+.4f} {x.ghi_chu}"))
    DD.append(dict(nhom=f"tính lại trọng số {ten}", ti_le_quan=f"β {est:+.4f} [{lo:+.4f}; {hi:+.4f}]; ngoài phạm vi {ngoai:.4f}"))
    V6g.append((ten, est))
cg = CHINH["gop"]
V6 = dict(luat="V6", dieu_kien="hai ước tính lại trọng số cùng dấu với KIET của M1 gộp, lệch ≤ ½ độ lớn",
          gia_tri=f"M1 gộp β {cg:+.4f}; " + "; ".join(f"{t} {e:+.4f}" for t, e in V6g),
          dat=all(np.sign(e) == np.sign(cg) and abs(e - cg) <= abs(cg) / 2 for _, e in V6g))
pd.DataFrame(DD).to_csv(OUT / "b_hedonic_dai_dien.csv", index=False, encoding="utf-8-sig")

# bảng cân bằng (đơn vị nhận dạng gộp)
say("\n=== Bảng cân bằng trong đơn vị nhận dạng gộp ===")
for l in ["MT", "KIET"]:
    g = G[G.lop == l]
    say(f"  {l:4s}: {len(g):,} tin; đất {g.la_dat.mean():.0%}; diện tích trung vị {np.exp(g.ln_area).median():.0f} m²; "
        f"số tầng trung vị (nhà) {g[g.la_dat == 0].floor_count.median():.0f}; cờ kinh doanh {g.co_kinh_doanh.mean():.0%}")

LUAT += [V1, V2, V3, V4, V5, V6]
L_ = pd.DataFrame(LUAT); L_["nhan"] = NHAN; L_.to_csv(OUT / "b_hedonic_luat.csv", index=False, encoding="utf-8-sig")
H = pd.DataFrame(ROWS); H.to_csv(OUT / "b_hedonic.csv", index=False, encoding="utf-8-sig")
say(f"\n=== Luật (NHÃN: {NHAN}) ===")
for x in LUAT: say(f"  {x['luat']}: {'ĐẠT' if x['dat'] else 'KHÔNG ĐẠT'} | {x['dieu_kien']} | {x['gia_tri']}")

ve_hinh()
say("\nXong. Hình: figures/fig_w6_abc_b_vi_mo.png")
LOG.close()

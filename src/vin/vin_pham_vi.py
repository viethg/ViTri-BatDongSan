# Vinhomes Pha 2, bước 1 (nhật ký V3; SPEC_VIN bản 2 S2, S3, mục 3–4): phạm vi, nhóm, TẬP KHÓA, fold. KHÔNG học mô hình.
# Giá chỉ dùng làm khóa nhóm tài sản (như cc_dung_pham_vi.py) và tạo y. Chạy MỘT lần:
#   python src/vin/vin_pham_vi.py → data/processed/df_scope_vin.parquet, data/lockbox/vin_lockbox_ids.csv (KHÔNG mở lại),
#                                   results/vin/vin_folds.parquet, results/vin/log_vin_pham_vi.txt
import ctypes, glob, hashlib, os, re, sys, unicodedata
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, "src/lib")
import p1_lib as L
from street_norm import norm_key
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass

SEED = 42
LOCK = Path("data/lockbox/vin_lockbox_ids.csv")
assert not LOCK.exists(), "tập khóa Vinhomes đã dựng: không dựng lại"
LOG = open("results/vin/log_vin_pham_vi.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
kt = lambda x: re.sub(r"[^a-z0-9]+", " ", bo_dau(x)).strip()
def norm_proj(x):   # chép nguyên vin_dem.py
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang|ha noi|hanoi|ho chi minh|hcm|tphcm|sai gon)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
QC = r"mở\s*bán|booking|giỏ\s*hàng|ra\s*mắt|nhận\s*đặt\s*chỗ|giá\s*(?:chỉ\s*)?từ|quỹ\s*căn|suất\s*ngoại\s*giao"
TINH_MH = ["Hà Nội", "Hồ Chí Minh", "Hưng Yên"]
WONDER = {"Vinhomes Wonder Park": "Vinhomes Wonder City"}            # S9: người dùng gộp
CHUA_RO = " | (chưa rõ phân khu)"
say("===== Vinhomes V3: phạm vi, nhóm, tập khóa, fold =====")

# ---------- 1. tin của V1 (Vinhomes có đại đô thị + ứng viên đề xuất thêm), ba tỉnh ----------
V1 = pd.read_parquet("data/interim/vin/vin_pham_vi_nhap.parquet")
V1 = V1[V1.tinh.isin(TINH_MH) & ((V1.vin & (V1.dai_do_thi != "")) | V1.ung_vien_them)].copy()
say(f"V1: {len(V1):,} tin (Vinhomes {int(V1.vin.sum()):,}, ứng viên thêm {int(V1.ung_vien_them.sum()):,})")
# kiểm: gán hai cấp của V1 (tin theo cột / ứng viên) trùng bảng ban_do_ten.csv đã duyệt
BD = pd.read_csv("data/labels/vin/ban_do_ten.csv", encoding="utf-8-sig").set_index("khoa_ten_cot")
m = V1.nguon != "tiêu đề"
assert (V1.phan_khu[m].values == BD.phan_khu.reindex(V1.k[m]).values).all() and (V1.dai_do_thi[m].values == BD.dai_do_thi.reindex(V1.k[m]).values).all(), "V1 lệch bảng hai cấp"
say("Kiểm: hai cấp của V1 trùng ban_do_ten.csv (bản người dùng duyệt)")

# ---------- 2. Hà Nội: chạy lại phễu + luật C (chép nguyên pheu() của vin_dem.py) để lấy Royal City, Times City không ghi Vinhomes ----------
SHARDS = sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet"))); assert len(SHARDS) == 10
COLS = ["name", "description", "property_type_name", "province_name", "district_name", "ward_name", "street_name", "project_name", "price", "area",
        "floor_count", "bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "published_at"]
parts, off, cnt = [], 0, 0
for f in SHARDS:
    t = pq.read_table(f, columns=["province_name", "property_type_name"]).to_pandas()
    hn = (t.province_name.astype(str) == "Hà Nội").values
    loc = np.full(len(t), -1); loc[hn] = cnt + np.arange(hn.sum()); cnt += int(hn.sum())
    pos = np.flatnonzero(hn & (t.property_type_name == "Căn hộ chung cư").values)
    r = pq.read_table(f, columns=COLS).take(pos).to_pandas(); r["g"] = off + pos; r["chi_so_tinh"] = loc[pos]
    parts.append(r); off += len(t)
R = pd.concat(parts, ignore_index=True); del parts
R["price_vnd"] = pd.to_numeric(R["price"], errors="coerce"); R["published_at"] = pd.to_datetime(R["published_at"], format="ISO8601", errors="coerce")
R["ppm"] = R.price_vnd / R.area / 1e6; R["tinh"] = "Hà Nội"; R["k"] = R.project_name.fillna("").map(kt)
R["vin_dong"] = R.k.str.contains("vinhome") | ((R.k == "") & R["name"].fillna("").map(bo_dau).str.contains("vinhome"))
def pheu(raw):
    m1 = ~L.is_rent(raw["name"]); m3 = m1 & (raw.price_vnd > 0) & (raw.area > 0)
    m4 = m3 & ~L.blank(raw.ward_name) & (~L.blank(raw.street_name) | ~L.blank(raw.project_name)); m5 = m4 & (raw.ppm >= 0.5) & (raw.ppm <= 1500)
    d = raw[m5].reset_index(drop=True); N = len(d)
    d["vt"] = d.district_name.fillna("").map(NFC) + "|" + d.ward_name.map(NFC)
    d["street_key"] = d.street_name.fillna("").map(lambda s: norm_key(NFC(s)) if NFC(s) else "")
    d["du_an_tin"] = d.project_name.fillna("").map(lambda x: norm_proj(x) if NFC(x) else "")
    d["don_vi_tin"] = np.where(d.du_an_tin != "", "da:" + d.du_an_tin, "dv:" + d.street_key + "|" + d.vt)
    title = d["name"].map(L.norm_title); desc = d.description.map(lambda s: L.norm_text(s, keep_digits=True))
    lab = L.components(N, [[(t, p, a) if t else None for t, p, a in zip(title, d.price_vnd, d.area)],
                           [(x, int(np.floor(a))) if len(x) >= 50 else None for x, a in zip(desc, d.area)],
                           [(x, int(np.floor(a + 0.5))) if len(x) >= 50 else None for x, a in zip(desc, d.area)],
                           list(zip(d.don_vi_tin, d.price_vnd, d.area))])
    d["nhom_C"] = lab
    kc = d.sort_values("published_at", kind="stable").drop_duplicates("nhom_C", keep="last").reset_index(drop=True)
    kc["n_ban_sao"] = kc.nhom_C.map(d.nhom_C.value_counts()).values
    return kc
H = pheu(R); del R
H["vin"] = H.k.str.contains("vinhome") | ((H.k == "") & H["name"].fillna("").map(bo_dau).str.contains("vinhome"))
say(f"Hà Nội chạy lại: luật C {len(H):,} tin, Vinhomes {int(H.vin.sum()):,} (V1: 102.509; 11.024)")
assert len(H) == 102509 and int(H.vin.sum()) == 11024
assert set("v" + H.g[H.vin].astype(str)) >= set(V1.id_vin[(V1.tinh == "Hà Nội") & V1.vin]), "tin Vinhomes Hà Nội lệch V1"
quan = H.district_name.fillna("").map(NFC)
rc = ~H.vin & H.k.str.contains(r"\broyal city\b") & (quan == "Thanh Xuân")
tc = ~H.vin & H.k.str.contains(r"\btimes city\b") & (quan == "Hai Bà Trưng")
da_co = set(V1.id_vin)
tc = tc & ~("v" + H.g.astype(str)).isin(da_co)                     # Park Hill đã nhận ở V1 (ứng viên) thì không đếm lại
say(f"S2: Royal City (khóa 'royal city', không 'vinhome', Thanh Xuân): {int(rc.sum()):,} tin; tên cột: " +
    "; ".join(f"{k} {v}" for k, v in H.k[rc].value_counts().items()))
say(f"    tên 'royal city' ở quận khác (không nhận): " + "; ".join(f"{k} / {q} {v}" for (k, q), v in pd.DataFrame({"k": H.k, "q": quan})[~H.vin & H.k.str.contains(r'\broyal city\b') & (quan != 'Thanh Xuân')].value_counts().items()))
say(f"S2: Times City không ghi Vinhomes, Hai Bà Trưng, chưa nhận ở V1: {int(tc.sum()):,} tin; tên cột: " + "; ".join(f"{k} {v}" for k, v in H.k[tc].value_counts().items()))
X = H[rc | tc].copy()
X["id_vin"] = "v" + X.g.astype(str); X["id_tinh"] = "n" + X.chi_so_tinh.astype(str)
X["dai_do_thi"] = np.where(rc[rc | tc], "Vinhomes Royal City", "Vinhomes Times City")
X["phan_khu"] = np.where(rc[rc | tc], "Vinhomes Royal City", np.where(X.k.str.contains(r"\bpark hill\b"), "Vinhomes Times City | Park Hill", "Vinhomes Times City" + CHUA_RO))
X["nguon"] = np.where(rc[rc | tc], "S2 Royal City", "S2 Times City"); X["vin"] = False; X["ung_vien_them"] = False
X["quang_cao"] = (X["name"].fillna("") + " . " + X.description.fillna("")).map(lambda s: NFC(s).lower()).str.contains(QC, regex=True).astype(int)
del H

# ---------- 3. phạm vi ----------
keep = ["id_vin", "id_tinh", "tinh", "district_name", "ward_name", "street_name", "project_name", "k", "name", "description", "price_vnd", "area", "ppm",
        "bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "published_at", "n_ban_sao", "nguon", "phan_khu", "dai_do_thi", "quang_cao"]
S = pd.concat([V1[keep], X[keep]], ignore_index=True)
for a, b in WONDER.items():
    S["dai_do_thi"] = S.dai_do_thi.replace(a, b); S["phan_khu"] = S.phan_khu.replace(a, b)
assert S.id_vin.is_unique
S = S.rename(columns={"id_vin": "id"}).sort_values("id", key=lambda s: s.str[1:].astype(int)).reset_index(drop=True)
S["quan"] = S.tinh + "|" + S.district_name.fillna("").map(NFC)
S["y"] = np.log(S.ppm)
S["ro_pk"] = (~S.phan_khu.str.endswith("(chưa rõ phân khu)")).astype(int)
say(f"\nPhạm vi df_scope_vin: {len(S):,} tin; rõ phân khu {int(S.ro_pk.sum()):,}; chưa rõ {int((S.ro_pk == 0).sum()):,}")
for t in TINH_MH:
    M = S[S.tinh == t]; Mr = M[M.ro_pk == 1]
    say(f"  {t}: {len(M):,} tin ({M.dai_do_thi.nunique()} đại đô thị, {M.phan_khu.nunique()} phân khu); rõ phân khu {len(Mr):,} ({Mr.phan_khu.nunique()} phân khu)")
say("  Nguồn: " + "; ".join(f"{k} {v:,}" for k, v in S.nguon.value_counts().items()))

# ---------- 4. nhóm ----------
title = S["name"].map(L.norm_title)
KT1 = [(t, p, a) if t else None for t, p, a in zip(title, S.price_vnd, S.area)]
KT2 = [(t, a, u) if t else None for t, a, u in zip(title, S.area, S.phan_khu)]
S["nhom_tai_san"] = pd.factorize(L.components(len(S), [KT1, KT2]))[0]
S["nhom_dt"] = pd.factorize(L.components(len(S), [list(S.dai_do_thi), KT1, KT2]))[0]
r = np.flatnonzero(S.ro_pk.values == 1)
lab = L.components(len(r), [list(S.phan_khu.values[r]), [KT1[i] for i in r], [KT2[i] for i in r]])
S["nhom_pk"] = -1; S.loc[r, "nhom_pk"] = pd.factorize(lab)[0]
npk = S[S.ro_pk == 1].groupby("nhom_pk").phan_khu.nunique(); ndt = S.groupby("nhom_dt").dai_do_thi.nunique()
say(f"\nNhóm tài sản {S.nhom_tai_san.nunique():,} (≥ 2 tin: {int((S.nhom_tai_san.value_counts() >= 2).sum()):,})")
say(f"Nhóm phân khu (tin rõ phân khu): {S.loc[r, 'nhom_pk'].nunique()} nhóm từ {S.phan_khu[S.ro_pk == 1].nunique()} phân khu; nhóm nối ≥ 2 phân khu: {int((npk >= 2).sum())}: " +
    "; ".join(" + ".join(sorted(S.phan_khu[(S.ro_pk == 1) & (S.nhom_pk == g)].unique())) for g in npk.index[npk >= 2]))
say(f"Nhóm đại đô thị: {S.nhom_dt.nunique()} nhóm từ {S.dai_do_thi.nunique()} đại đô thị; nhóm nối ≥ 2 đại đô thị: {int((ndt >= 2).sum())}: " +
    "; ".join(" + ".join(sorted(S.dai_do_thi[S.nhom_dt == g].unique())) for g in ndt.index[ndt >= 2]))

# ---------- 5. tập khóa (chỉ tin rõ phân khu) ----------
Rr = S[S.ro_pk == 1]
NR = len(Rr); gsize = Rr.nhom_pk.value_counts(); gt = Rr.groupby("nhom_pk").tinh.agg(lambda v: Counter(v).most_common(1)[0][0])
lon = set(gsize.index[gsize > 0.10 * NR])
say(f"\nTập khóa: chọn trong {NR:,} tin rõ phân khu; nhóm > 10% tổng ({0.10 * NR:,.0f} tin) không được rút: {len(lon)}")
rng = np.random.default_rng(SEED); chon = []
for t in sorted(Rr.tinh.unique()):
    nq = int((Rr.tinh == t).sum()); target, cap = 0.15 * nq, 0.20 * nq
    gs = gt.index[gt == t].to_numpy(); gs = gs[rng.permutation(len(gs))]; tot = 0
    for g in gs:
        if tot >= target: break
        if g in lon: continue
        if tot + gsize[g] <= cap: chon.append(g); tot += gsize[g]
khoa = S.nhom_pk.isin(chon).values & (S.ro_pk.values == 1)
ts_khoa = set(S.nhom_tai_san[khoa])
bo = ~khoa & S.nhom_tai_san.isin(ts_khoa).values
S["tap"] = np.where(khoa, "khoa", np.where(bo, "bo", "cv"))
LB = S.loc[khoa, ["id", "id_tinh", "nhom_pk", "tinh"]].rename_axis("scope_row").reset_index()
LOCK.parent.mkdir(exist_ok=True); LB.to_csv(LOCK, index=False, encoding="utf-8-sig")
S.to_parquet("data/processed/df_scope_vin.parquet")
md5 = lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()
k_, c_ = S.tap == "khoa", S.tap == "cv"
say(f"  Tập khóa: {int(k_.sum()):,} tin = {k_.sum() / NR:.1%} số tin rõ phân khu; {len(chon)} nhóm phân khu: " +
    "; ".join(f"{p} {n:,}" for p, n in S.phan_khu[k_].value_counts().items()))
say(f"  Bỏ hẳn (tin 'chưa rõ' cùng nhóm tài sản với tin tập khóa): {int(bo.sum())} | phần CV {int(c_.sum()):,} (rõ phân khu {int((c_ & (S.ro_pk == 1)).sum()):,})")
Q = pd.DataFrame({"n_ro": Rr.tinh.value_counts(), "khoa": S.tinh[k_].value_counts()}).fillna(0).astype(int); Q["ti_le"] = Q.khoa / Q.n_ro
say("  Theo tỉnh (tin rõ phân khu): " + "; ".join(f"{t} {r.khoa}/{r.n_ro} ({r.ti_le:.1%})" for t, r in Q.iterrows()))
ym = S.published_at.dt.strftime("%Y-%m")
MM = pd.DataFrame({"ro_pct": ym[S.ro_pk == 1].value_counts(normalize=True), "khoa_pct": ym[k_].value_counts(normalize=True)}).sort_index().fillna(0) * 100
say("  Theo tháng (% rõ phân khu / % tập khóa): " + "; ".join(f"{i} {r.ro_pct:.1f}/{r.khoa_pct:.1f}" for i, r in MM.iterrows()))
say(f"  Cờ quảng cáo: tập khóa {S.quang_cao[k_].mean():.1%}, phần CV rõ phân khu {S.quang_cao[c_ & (S.ro_pk == 1)].mean():.1%}")
say(f"  md5 {LOCK}: {md5(LOCK)} | md5 data/processed/df_scope_vin.parquet: {md5('data/processed/df_scope_vin.parquet')}")
assert not set(S.id[k_]) & set(S.id[c_])
assert (S[S.tap != "bo"].groupby("nhom_tai_san").tap.nunique() <= 1).all(), "nhóm tài sản trải hai phía"
assert (S[S.ro_pk == 1].groupby("nhom_pk").tap.agg(lambda v: len(set(v) - {"bo"})) <= 1).all(), "nhóm phân khu trải hai phía"
assert (Q.ti_le <= 0.20 + 1e-12).all()

# ---------- 6. kiểm rò rỉ: id tập khóa của dự án chính (chỉ cột id), tin gần trùng ----------
ids = set(S.id) | set(S.id_tinh[S.id_tinh != ""])
for f in sorted(glob.glob("data/lockbox/*.csv")) + ["W2/eval/lockbox_ids.csv"]:
    if Path(f) == LOCK: continue
    other = set(pd.read_csv(f, usecols=["id"], encoding="utf-8-sig").id.astype(str))
    say(f"  Giao id với {f}: {len(ids & other)} (kỳ vọng 0)")
    assert not ids & other
desc = S.description.map(lambda s: L.norm_text(s, keep_digits=True)); tn = title
gk = lambda keys, m: set(k for k, mm in zip(keys, m) if mm and k)
d_k, d_c = gk([d if len(d) >= 50 else "" for d in desc], k_), gk([d if len(d) >= 50 else "" for d in desc], c_)
t_k, t_c = gk(tn, k_), gk(tn, c_)
nd = int(sum((len(d) >= 50 and d in d_c) or (t and t in t_c) for d, t, kk in zip(desc, tn, k_) if kk))
say(f"  Tin tập khóa có bản gần trùng (mô tả chuẩn hóa ≥ 50 ký tự hoặc tiêu đề chuẩn hóa giống hệt) ở phần CV: {nd} / {int(k_.sum()):,}")

# ---------- 7. fold (phần CV) ----------
F = pd.DataFrame({"id": S.id, "tap": S.tap, "ro_pk": S.ro_pk})
cvr = (S.tap == "cv").values & (S.ro_pk.values == 1); cva = (S.tap == "cv").values
for s in range(42, 47):
    F[f"fold_pk_s{s}"] = -1; F.loc[cvr, f"fold_pk_s{s}"] = L.greedy_folds(S.nhom_pk.values[cvr], seed=s)
F["fold_dt"] = -1; F.loc[cva, "fold_dt"] = L.greedy_folds(S.nhom_dt.values[cva], seed=SEED)
F["fold_ts_s42"] = -1; F.loc[cva, "fold_ts_s42"] = L.greedy_folds(S.nhom_tai_san.values[cva], seed=SEED)
for col, grp, m in [("fold_pk_s42", "nhom_pk", cvr), ("fold_dt", "nhom_dt", cva), ("fold_ts_s42", "nhom_tai_san", cva)]:
    assert pd.DataFrame({"g": S[grp].values[m], "f": F[col].values[m]}).groupby("g").f.nunique().max() == 1
    sz = F.loc[m, col].value_counts().sort_index()
    say(f"  {col}: {int(m.sum()):,} tin, {len(set(S[grp].values[m]))} nhóm; cỡ fold {sz.tolist()}")
    if col in ("fold_pk_s42", "fold_dt"):
        lv = "phan_khu" if col == "fold_pk_s42" else "dai_do_thi"
        for f_ in sorted(sz.index): say(f"     fold {f_}: " + ", ".join(sorted(set(S[lv].values[m][F[col].values[m] == f_]))))
F.to_parquet("results/vin/vin_folds.parquet")
say(f"  md5 results/vin/vin_folds.parquet: {md5('results/vin/vin_folds.parquet')}")
LOG.close()

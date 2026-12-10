# Hà Nội nhà đất: nhóm, tập kiểm tra cuối, fold (docs/w4/SPEC_HA_NOI.md mục 3–4.1; decision_log điểm 340, 366). Chép nguyên src/w4/hcm_nhom_khoa.py,
# chỉ đổi đường dẫn và tiền tố id ("n"). Không học mô hình. Chạy SAU src/w4/hn_pham_vi.py và sau khi đọc mẫu (c) (K-a).
# Chạy: python src/w4/hn_nhom_khoa.py → results/w4/hn/hn_groups.parquet, hn_protected_ids.csv,
#        data/lockbox/hn_nha_dat_lockbox_ids.csv (KHÔNG mở lại sau khi dựng), results/w4/hn/hn_folds.parquet, log_hn_nhom_khoa.txt
import glob, re, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L

SEED = L.SEED
LOCK = Path("data/lockbox/hn_nha_dat_lockbox_ids.csv")
assert not LOCK.exists(), "tập khóa Hà Nội đã dựng; không dựng lại"
LOG = open("results/w4/hn/log_hn_nhom_khoa.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

S = pd.read_parquet("data/processed/df_scope_hn.parquet")
N = len(S)
say(f"data/processed/df_scope_hn.parquet: {N:,} tin; đơn vị {S.don_vi.nunique():,}; phường (quận|phường) {S.phuong.nunique()}")

# ============ nhóm (khóa (i)–(iv) như Đà Nẵng; phường = quận|phường) ============
title = S["name"].map(L.norm_title)
none_if_blank = lambda keys, t: [k if tt else None for k, tt in zip(keys, t)]
K1 = none_if_blank(list(zip(title, S.price_vnd, S.area, S.phuong)), title)
K2 = none_if_blank(list(zip(title, S.price_vnd, S.area)), title)
K3 = none_if_blank(list(zip(title, S.area, S.don_vi)), title)
desc = S.description.map(lambda s: L.norm_text(s, keep_digits=True))
K4 = [(d, w) if len(d) >= 50 else None for d, w in zip(desc, S.phuong)]
del desc
g_ts = L.components(N, [K1, K2, K3])
g_dv = L.components(N, [list(S.don_vi), K1, K4])
S["nhom_tai_san"] = pd.factorize(g_ts)[0]; S["nhom_don_vi"] = pd.factorize(g_dv)[0]
ts = S.nhom_tai_san.value_counts(); dv = S.nhom_don_vi.value_counts()
dv_units = S.groupby("nhom_don_vi").don_vi.nunique(); dv_wards = S.groupby("nhom_don_vi").phuong.nunique()
say(f"Nhóm tài sản: {ts.size:,} | nhóm ≥ 2 tin {int((ts >= 2).sum()):,} ({int(ts[ts >= 2].sum()):,} tin) | lớn nhất {int(ts.max())} tin")
say(f"Nhóm đơn vị: {S.don_vi.nunique():,} đơn vị → {dv.size:,} nhóm | nhóm ≥ 2 đơn vị {int((dv_units >= 2).sum()):,} | lớn nhất {int(dv.max())} tin "
    f"({int(dv_units[dv.idxmax()])} đơn vị) | nhóm trải ≥ 2 phường: {int((dv_wards >= 2).sum())} (kỳ vọng 0)")
assert (dv_wards == 1).all()
S[["id", "raw_row", "don_vi", "phuong", "quan", "nhom_tai_san", "nhom_don_vi"]].rename_axis("scope_row").reset_index().to_parquet("results/w4/hn/hn_groups.parquet")

# ============ tin được bảo vệ: mọi id Hà Nội đã in ra để đọc (log phễu, mẫu đọc tay), quy về tin được giữ của nhóm trùng ============
files = ["results/w4/hn/log_hn_pham_vi.txt"] + sorted(glob.glob("cache/w4/hn/*.txt"))
ids = set()
for f in files:
    ids |= set(re.findall(r"(?<![\w])(n\d{1,8})(?![\w])", open(f, encoding="utf-8").read()))
DG = pd.read_parquet("results/w4/hn/hn_dup_groups.parquet")
giu = DG[DG.giu].set_index("nhom").id
dai_dien = DG.set_index("id").nhom.map(giu)
P = pd.DataFrame({"id_doc": sorted(ids)})
P["id"] = P.id_doc.map(dai_dien)                         # tin bị loại trước bước 7 thì không có đại diện (NaN)
P = P.merge(S[["id", "nhom_don_vi", "phuong"]], on="id", how="left")
P.to_csv("results/w4/hn/hn_protected_ids.csv", index=False, encoding="utf-8-sig")
prot_groups = set(P.nhom_don_vi.dropna().astype(int))
say(f"\nTin được bảo vệ: {len(ids):,} id đã in ra trong {len(files)} file; quy về {P.id.nunique():,} tin của df_scope_hn, {len(prot_groups):,} nhóm đơn vị")

# ============ tập kiểm tra cuối (thuật toán Đà Nẵng, tầng = quận|phường) ============
rng = np.random.default_rng(SEED)
gsize = S.nhom_don_vi.value_counts(); gward = S.groupby("nhom_don_vi").phuong.first()
lock_groups = []
for w in sorted(S.phuong.unique()):
    nw = int((S.phuong == w).sum()); target, cap = 0.15 * nw, 0.20 * nw
    gs = gward.index[gward == w].to_numpy(); gs = gs[rng.permutation(len(gs))]
    tot = 0
    for g in gs:
        if tot >= target: break
        if g in prot_groups: continue
        if tot + gsize[g] <= cap:
            lock_groups.append(g); tot += gsize[g]
lock = S.nhom_don_vi.isin(lock_groups).values
LB = S.loc[lock, ["id", "raw_row", "nhom_don_vi", "don_vi", "phuong"]].rename_axis("scope_row").reset_index()
LOCK.parent.mkdir(exist_ok=True); LB.to_csv(LOCK, index=False, encoding="utf-8-sig")
import hashlib
md5 = hashlib.md5(LOCK.read_bytes()).hexdigest()
nha = (S.property_type_name != "Đất").values
say(f"Tập kiểm tra cuối: {int(lock.sum()):,} tin ({lock.mean():.1%}), {len(lock_groups):,} nhóm đơn vị | phần CV {int((~lock).sum()):,} tin | md5 {md5}")
say(f"Tỉ lệ nhà: tập khóa {nha[lock].mean():.1%} | toàn bộ {nha.mean():.1%} | phần CV {nha[~lock].mean():.1%}")
ym = S.published_at.dt.strftime("%Y-%m")
M = pd.DataFrame({"toan_bo_pct": ym.value_counts(normalize=True), "khoa_pct": ym[lock].value_counts(normalize=True)}).sort_index() * 100
M["chenh"] = M.khoa_pct - M.toan_bo_pct
say("Phân bố theo tháng (%):\n" + M.round(2).to_string())
W = pd.DataFrame({"n": S.phuong.value_counts(), "khoa": S.phuong[lock].value_counts()}).fillna(0).astype(int)
W["ti_le"] = W.khoa / W.n
assert W.ti_le.max() <= 0.20 + 1e-12
Q = pd.DataFrame({"n": S.quan.value_counts(), "khoa": S.quan[lock].value_counts()}).fillna(0).astype(int); Q["ti_le"] = (Q.khoa / Q.n).round(3)
say(f"Tỉ lệ tập khóa theo phường: nhỏ nhất {W.ti_le.min():.1%}, trung vị {W.ti_le.median():.1%}, lớn nhất {W.ti_le.max():.1%}; phường tỉ lệ 0: {int((W.khoa == 0).sum())}")
say("Theo quận:\n" + Q.sort_values("n", ascending=False).to_string())
ts_cross = pd.DataFrame({"g": S.nhom_tai_san, "k": lock}).groupby("g").k.nunique()
say(f"Nhóm tài sản có tin ở cả hai phía: {int((ts_cross > 1).sum())} nhóm, {int(S.nhom_tai_san.isin(ts_cross.index[ts_cross > 1]).sum())} tin (nối qua (ii) khác phường; như Đà Nẵng)")

# ============ fold trên phần CV ============
C = S[~lock]
F = pd.DataFrame({"id": S.id, "raw_row": S.raw_row, "tap": np.where(lock, "khoa", "cv")})
for s in range(42, 47):
    F[f"fold_don_vi_s{s}"] = -1; F.loc[C.index, f"fold_don_vi_s{s}"] = L.greedy_folds(C.nhom_don_vi.values, seed=s)
F["fold_phuong"] = -1; F.loc[C.index, "fold_phuong"] = L.greedy_folds(C.phuong.values, shuffle=False)
cv = F.tap == "cv"
for col, grp in [(f"fold_don_vi_s{s}", "nhom_don_vi") for s in range(42, 47)] + [("fold_phuong", "phuong")]:
    assert pd.DataFrame({"g": S.loc[cv, grp], "f": F.loc[cv, col]}).groupby("g").f.nunique().max() == 1, col
    assert (F.loc[cv, col] >= 0).all() and (F.loc[~cv, col] == -1).all()
assert not set(P.id.dropna()) & set(LB.id)
say("\nAssert đạt: nhóm đơn vị và phường nằm gọn trong một fold; tập khóa không giao phần CV; không tin bảo vệ nào trong tập khóa.")
for col in [c for c in F.columns if c.startswith("fold_")]:
    sz = F.loc[cv, col].value_counts().sort_index(); say(f"   {col:16s}: cỡ {sz.tolist()} | lớn/nhỏ {sz.max() / sz.min():.3f}")
st = pd.DataFrame({"g": C.nhom_tai_san.values, "f": F.loc[cv, "fold_don_vi_s42"].values}).groupby("g").f.nunique()
say(f"   Nhóm tài sản trải ≥ 2 fold (s42): {int((st > 1).sum())} nhóm, {int(C.nhom_tai_san.isin(st.index[st > 1]).sum())} tin")
F.to_parquet("results/w4/hn/hn_folds.parquet")
LOG.close()

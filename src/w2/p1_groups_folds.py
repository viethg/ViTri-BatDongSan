# Giai đoạn 1 (PROTOCOL.md bản 1, mục 1.6, 1.8, 1.9): đơn vị, nhóm, tập kiểm tra cuối (lockbox), fold. Không chạy mô hình.
# Chạy từ thư mục dự án, SAU p1_build_scope.py: python src/w2/p1_groups_folds.py
# Đầu ra:
#   data/interim/street_keys_p1.csv           tên đường gốc → khóa chuẩn hóa, số tin (KHÔNG ghi đè data/labels/label_sample.csv)
#   results/w2/groups_p1.parquet       mỗi tin: unit_cv, nhóm tài sản, nhóm đơn vị
#   results/w2/protected_ids.csv       tin được bảo vệ và nguồn của từng id
#   W2/eval/lockbox_ids.csv         tập kiểm tra cuối (KHÔNG xem dự đoán/sai số/nội dung của các tin này)
#   results/w2/folds_p1.parquet        fold của phần CV (KHÔNG BAO GIỜ TẠO LẠI)
#   results/w2/log_p1_groups_folds.txt nhật ký
import glob, re, sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L
from street_norm import norm_key

SEED = L.SEED
LOG = open("results/w2/log_p1_groups_folds.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()

S = pd.read_parquet("data/processed/df_scope_p1.parquet")
N = len(S)
say(f"data/processed/df_scope_p1.parquet: {N:,} tin")

# ============ 2. Đơn vị (chuẩn hóa tên đường như step_a_e.py / eval_lib) ============
S["phuong"] = S.ward_name.map(NFC)
S["street_key"] = S.street_name.map(lambda s: norm_key(NFC(s)))
S["unit_cv"] = S.street_key + "|" + S.phuong
sk = S.groupby(["street_name", "street_key"]).size().rename("n_tin").reset_index()
sk.to_csv("data/interim/street_keys_p1.csv", index=False, encoding="utf-8-sig")
u = S.unit_cv.value_counts()
say(f"\n2. Tên đường gốc {S.street_name.nunique():,} → khóa {S.street_key.nunique():,}; đơn vị (đường × phường) {u.size:,}; "
    f"đơn vị ≥ 10 tin {int((u >= 10).sum()):,} (chứa {int(u[u >= 10].sum()):,} tin = {u[u >= 10].sum() / N:.1%}); phường {S.phuong.nunique()}")

# ============ 3. Nhóm (mục 1.6) ============
title = S["name"].map(L.norm_title)
none_if_blank = lambda keys, t: [k if tt else None for k, tt in zip(keys, t)]          # tiêu đề trống thì không nối
K1 = none_if_blank(list(zip(title, S.price_vnd, S.area, S.phuong)), title)              # (i)
K2 = none_if_blank(list(zip(title, S.price_vnd, S.area)), title)                        # (ii)
K3 = none_if_blank(list(zip(title, S.area, S.unit_cv)), title)                          # (iii)
desc = S.description.map(lambda s: L.norm_text(s, keep_digits=True))
K4 = [(d, w) if len(d) >= 50 else None for d, w in zip(desc, S.phuong)]                # (iv) cùng mô tả chuẩn hóa, cùng phường
say(f"\n3. Tiêu đề trống: {int((title == '').sum())} tin (không nối qua khóa tiêu đề)")
g_ts = L.components(N, [K1, K2, K3])
g_dv = L.components(N, [list(S.unit_cv), K1, K4])                                        # đơn vị nối qua (i) và (iv)
S["nhom_tai_san"] = pd.factorize(g_ts)[0]
S["nhom_don_vi"] = pd.factorize(g_dv)[0]
ts = S.nhom_tai_san.value_counts(); dv = S.nhom_don_vi.value_counts()
dv_units = S.groupby("nhom_don_vi").unit_cv.nunique(); dv_wards = S.groupby("nhom_don_vi").phuong.nunique()
say(f"Nhóm tài sản: {ts.size:,} nhóm | nhóm ≥ 2 tin {int((ts >= 2).sum()):,} ({int(ts[ts >= 2].sum()):,} tin) | lớn nhất {int(ts.max())} tin")
say(f"Nhóm đơn vị: {u.size:,} đơn vị → {dv.size:,} nhóm | nhóm ≥ 2 đơn vị {int((dv_units >= 2).sum()):,} | lớn nhất {int(dv.max())} tin ({int(dv_units[dv.idxmax()])} đơn vị) | "
    f"nhóm trải ≥ 2 phường: {int((dv_wards >= 2).sum())} (kỳ vọng 0)")
assert (dv_wards == 1).all()
only_iv = L.components(N, [list(S.unit_cv), K4]); only_i = L.components(N, [list(S.unit_cv), K1])
say(f"   riêng (i): {pd.Series(only_i).nunique():,} nhóm; riêng (iv): {pd.Series(only_iv).nunique():,} nhóm")
S[["id", "raw_row", "unit_cv", "phuong", "nhom_tai_san", "nhom_don_vi"]].rename_axis("scope_row").reset_index().to_parquet("results/w2/groups_p1.parquet")

# ============ 4. Tập kiểm tra cuối (mục 1.8) ============
src = {}
def add(ids, name):
    for x in ids: src.setdefault(x, set()).add(name)
add(pd.read_csv("data/labels/label_sample.csv").id, "mau_150 (data/labels/label_sample.csv)")
add(pd.read_csv("results/w2/holdout_sample.csv").id, "holdout_40 (results/w2/holdout_sample.csv)")
FULL_LISTS = {"m2_tat_ca.csv", "m2_phan_loai.csv", "khoang_cach_tat_ca.csv", "dedup_rules.csv"}     # danh sách toàn bộ, không đọc từng tin
audit_files = sorted(set(glob.glob("results/w2/audit/*.txt")) | set(glob.glob("results/w2/audit/doc_tay_*.csv")) | {"results/w2/audit/m2_vao_mo_hinh.csv"})
audit_files = [f for f in audit_files if Path(f).name not in FULL_LISTS]
for f in audit_files:
    add(set(re.findall(r"(?<![\w])(r\d{1,6})(?![\w])", open(f, encoding="utf-8").read())), "audit: " + Path(f).name)
P = pd.DataFrame([(k, "; ".join(sorted(v))) for k, v in src.items()], columns=["id", "nguon"])
P["trong_scope_p1"] = P.id.isin(set(S.id))
P = P.merge(S[["id", "nhom_don_vi", "phuong"]], on="id", how="left")
P.to_csv("results/w2/protected_ids.csv", index=False, encoding="utf-8-sig")
say(f"\n4. Tin được bảo vệ: {len(P):,} id từ {len(audit_files) + 2} nguồn; trong df_scope_p1: {int(P.trong_scope_p1.sum()):,}; "
    f"thuộc {P.nhom_don_vi.nunique():,} nhóm đơn vị")
say("   File audit đã quét: " + ", ".join(Path(f).name for f in audit_files))
prot_groups = set(P.nhom_don_vi.dropna().astype(int))

rng = np.random.default_rng(SEED)
gsize = S.nhom_don_vi.value_counts()
gward = S.groupby("nhom_don_vi").phuong.first()
lock_groups = []
for w in sorted(S.phuong.unique()):
    nw = int((S.phuong == w).sum()); target, cap = 0.15 * nw, 0.20 * nw
    gs = gward.index[gward == w].to_numpy()
    gs = gs[rng.permutation(len(gs))]
    tot = 0
    for g in gs:
        if tot >= target: break
        if g in prot_groups: continue
        if tot + gsize[g] <= cap:
            lock_groups.append(g); tot += gsize[g]
lock = S.nhom_don_vi.isin(lock_groups).values
LB = S.loc[lock, ["id", "raw_row", "nhom_don_vi", "unit_cv", "phuong"]].rename_axis("scope_row").reset_index()
LB.to_csv("W2/eval/lockbox_ids.csv", index=False, encoding="utf-8-sig")
nha = (S.property_type_name != "Đất").values
say(f"Tập kiểm tra cuối: {int(lock.sum()):,} tin ({lock.mean():.1%}), {len(lock_groups):,} nhóm đơn vị | phần CV: {int((~lock).sum()):,} tin")
say(f"Tỉ lệ nhà: tập khóa {nha[lock].mean():.1%} | toàn bộ {nha.mean():.1%} | phần CV {nha[~lock].mean():.1%}")
ym = S.published_at.dt.strftime("%m/%Y")
order = sorted(ym.unique(), key=lambda s: (s[3:], s[:2]))
M = pd.DataFrame({"toàn bộ %": ym.value_counts(normalize=True), "tập khóa %": ym[lock].value_counts(normalize=True)}).reindex(order) * 100
M["chênh (điểm %)"] = M["tập khóa %"] - M["toàn bộ %"]
say("Phân bố theo tháng đăng:"); say(M.round(2).to_string())
W = pd.DataFrame({"n": S.phuong.value_counts(), "khoa": S.phuong[lock].value_counts()}).fillna(0).astype(int)
W["ti_le_khoa"] = W.khoa / W.n; W["cv"] = W.n - W.khoa
say(f"Tỉ lệ tập khóa theo phường: nhỏ nhất {W.ti_le_khoa.min():.1%}, trung vị {W.ti_le_khoa.median():.1%}, lớn nhất {W.ti_le_khoa.max():.1%} ({W.ti_le_khoa.idxmax()}); "
    f"phường có tỉ lệ 0: {', '.join(W.index[W.khoa == 0]) or 'không có'}")
assert W.ti_le_khoa.max() <= 0.20 + 1e-12
say("5 phường ít tin nhất ở phần CV: " + ", ".join(f"{w} {r.cv} (khóa {r.khoa}/{r.n})" for w, r in W.sort_values("cv").head(5).iterrows()))
ts_cross = S.groupby("nhom_tai_san").apply(lambda x: pd.Series(lock[x.index]).nunique() > 1, include_groups=False)
say(f"Nhóm tài sản có tin ở cả tập khóa và phần CV: {int(ts_cross.sum())} nhóm, {int(S.nhom_tai_san.isin(ts_cross.index[ts_cross]).sum())} tin "
    f"(nối qua liên kết (ii) khác phường; PROTOCOL 1.8 chọn theo nhóm đơn vị nên không chặn)")

# ============ 5. Fold (mục 1.9) trên phần CV ============
C = S[~lock].copy()
F = pd.DataFrame({"scope_row": S.index, "id": S.id, "raw_row": S.raw_row, "tap": np.where(lock, "khoa", "cv")})
for s in range(42, 47):
    F[f"fold_don_vi_s{s}"] = -1
    F.loc[C.index, f"fold_don_vi_s{s}"] = L.greedy_folds(C.nhom_don_vi.values, seed=s)
F["fold_ngau_nhien"] = -1; F.loc[C.index, "fold_ngau_nhien"] = L.greedy_folds(C.nhom_tai_san.values, seed=SEED)
F["fold_phuong"] = -1; F.loc[C.index, "fold_phuong"] = L.greedy_folds(C.phuong.values, shuffle=False)
F["fold_thoi_gian"] = -1
F.loc[C.index, "fold_thoi_gian"] = ((C.published_at.dt.year > 2025)).astype(int).values      # 0 = học (đến 31/12/2025), 1 = kiểm tra (từ 01/01/2026)
# kiểm tra
cv = F.tap == "cv"
for col, grp in [(f"fold_don_vi_s{s}", "nhom_don_vi") for s in range(42, 47)] + [("fold_ngau_nhien", "nhom_tai_san"), ("fold_phuong", "phuong")]:
    assert pd.DataFrame({"g": S.loc[cv, grp], "f": F.loc[cv, col]}).groupby("g").f.nunique().max() == 1, col
    assert (F.loc[cv, col] >= 0).all() and (F.loc[~cv, col] == -1).all()
assert not set(F.id[cv]) & set(F.id[~cv])
assert not set(P.id) & set(LB.id)
say("\n5. Assert đạt: mỗi nhóm đơn vị (5 lần chia), nhóm tài sản, phường nằm gọn trong một fold; tập khóa không giao phần CV; không id bảo vệ nào trong tập khóa.")
for col in [c for c in F.columns if c.startswith("fold_")]:
    sz = F.loc[cv, col].value_counts().sort_index()
    say(f"   {col:18s}: cỡ {sz.tolist()} | lớn/nhỏ {sz.max() / sz.min():.3f}")
st = pd.DataFrame({"g": C.nhom_tai_san.values, "f": F.loc[cv, "fold_don_vi_s42"].values}).groupby("g").f.nunique()
say(f"   Nhóm tài sản trải ≥ 2 fold của kịch bản chính (s42): {int((st > 1).sum())} nhóm, {int(C.nhom_tai_san.isin(st.index[st > 1]).sum())} tin")
F.to_parquet("results/w2/folds_p1.parquet")
say("Đã lưu results/w2/folds_p1.parquet")
LOG.close()

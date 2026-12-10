# Đặc trưng dạng bảng cho toàn bộ df_scope: cột gốc đã làm sạch + bóc bằng regex (miễn phí) + hợp nhất.
# Chạy từ thư mục dự án: python src/w2/step_tab_features.py
# Đầu vào : df_scope.parquet, data/interim/scope_ids.csv, data/interim/checkpoint_extracted_features.csv (để đối chiếu)
# Đầu ra  : data/interim/tab_features.parquet
import sys, glob
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, "src/lib")
from regex_extract import extract, FLAGS

d = pd.read_parquet("df_scope.parquet")
ids = pd.read_csv("data/interim/scope_ids.csv").sort_values("scope_row")
print("Số tin:", f"{len(d):,}")
ex = pd.DataFrame([extract(a, b) for a, b in zip(d["name"], d["description"])])
nha = (d.property_type_name != "Đất").values

# ---------- làm sạch cột gốc: ngoài khoảng hợp lý -> NaN ----------
RANGE = {"frontage_width": (1, 100), "road_width": (1, 60), "floor_count": (1, 15), "bedroom_count": (1, 30), "bathroom_count": (1, 30)}
raw = pd.DataFrame(index=d.index)
for c, (lo, hi) in RANGE.items():
    v = pd.to_numeric(d[c], errors="coerce")
    bad = v.notna() & ~v.between(lo, hi)
    print(f"Cột gốc {c}: có giá trị {int(v.notna().sum()):,}; ngoài [{lo}, {hi}] → bỏ {int(bad.sum()):,}; ví dụ {sorted(v[bad].unique())[-4:]}")
    raw[c] = v.where(~bad)

# cột gốc mất dấu phẩy thập phân (ví dụ "7,1 m" thành 71): gốc ≈ 10 × regex (lệch ≤ 2%) VÀ có bằng chứng thêm → bỏ gốc, dùng regex (thêm 10/11/2026)
# bằng chứng: số regex có phần lẻ (5,5; 7,1), hoặc (mặt tiền) giá trị gốc làm chiều sâu lô < 6 m. Không có bằng chứng thì giữ gốc
# (ví dụ "(10x1)" gõ nhầm, hay "kiệt sau nhà 3m" so với đường chính 30 m).
for c, rc in [("frontage_width", "re_frontage"), ("road_width", "re_road_width")]:
    le = (ex[rc] % 1).abs() > 1e-9
    if c == "frontage_width":
        le = le | (d.area / raw[c] < 6)
    x10 = raw[c].notna() & ex[rc].notna() & ((raw[c] - 10 * ex[rc]).abs() <= 0.02 * raw[c]) & le
    print(f"Cột gốc {c} ≈ 10 × regex (mất dấu phẩy) → dùng regex: {int(x10.sum())} tin; ví dụ {list(zip(raw.loc[x10, c].head(5), ex.loc[x10, rc].head(5)))}")
    raw[c] = raw[c].where(~x10)

PAIRS = [("frontage_width", "re_frontage", "Mặt tiền", .25), ("road_width", "re_road_width", "Độ rộng đường", .25),
         ("floor_count", "re_floors", "Số tầng", 0), ("bedroom_count", "re_bedrooms", "Phòng ngủ", 0), ("bathroom_count", "re_bathrooms", "Phòng vệ sinh", 0)]
print("\nĐộ phủ (%) và độ khớp regex với cột gốc (mét lệch ≤ 0,25; đếm khớp đúng):")
rows = []
for oc, rc, lab, tol in PAIRS:
    for nm, m in [("Nhà", nha), ("Đất", ~nha)]:
        o, r = raw.loc[m, oc], ex.loc[m, rc]
        both = o.notna() & r.notna()
        rows.append(dict(đặc_trưng=lab, nhóm=nm, n=int(m.sum()), gốc=o.notna().mean()*100, regex=r.notna().mean()*100, hợp_nhất=(o.notna() | r.notna()).mean()*100,
                         n_cả_hai=int(both.sum()), khớp=(o[both]-r[both]).abs().le(tol).mean()*100 if both.any() else np.nan))
cov = pd.DataFrame(rows).round(1); print(cov.to_string(index=False))

print("\n10 ví dụ lệch lớn (độ rộng đường, nhà và đất):")
o, r = raw.road_width, ex.re_road_width
idx = (o-r).abs().sort_values(ascending=False).dropna().index
for i in pd.Index(idx[:400]).to_series().sample(10, random_state=42):
    t = str(d["name"][i])[:70]; print(f"  gốc {o[i]} | regex {r[i]} | {t}")
print("\n10 ví dụ lệch (số tầng):")
o, r = raw.floor_count, ex.re_floors
idx = o[(o != r) & o.notna() & r.notna()].index
for i in pd.Index(idx).to_series().sample(min(10, len(idx)), random_state=42):
    t = str(d["name"][i])[:70]; print(f"  gốc {o[i]} | regex {r[i]} | {t}")

# ---------- đối chiếu với LLM cũ (checkpoint 1.000 tin) ----------
shards = sorted(glob.glob(str(Path.home() / ".cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")))
if shards:
    nat, off = [], 0
    for f in shards:
        p = pq.read_table(f, columns=["province_name"]).column(0).to_numpy(zero_copy_only=False)
        nat.append(off + np.flatnonzero(p == "Đà Nẵng")); off += len(p)
    nat = np.concatenate(nat)
    ck = pd.read_csv("data/interim/checkpoint_extracted_features.csv")
    tmp = pd.DataFrame({"sample_index": nat[ids.raw_row.values], "scope_row": ids.scope_row.values})
    ml = ck.merge(tmp, on="sample_index")
    print(f"\nĐối chiếu LLM cũ: {len(ml)} tin của checkpoint thuộc df_scope mới")
    for lc, rc, oc, lab, tol in [("extracted_frontage", "re_frontage", "frontage_width", "Mặt tiền", .25), ("extracted_road_width", "re_road_width", "road_width", "Độ rộng đường", .25),
                                 ("extracted_floors", "re_floors", "floor_count", "Số tầng", 0), ("extracted_bedrooms", "re_bedrooms", "bedroom_count", "Phòng ngủ", 0), ("extracted_bathrooms", "re_bathrooms", "bathroom_count", "Phòng vệ sinh", 0)]:
        for nm, mk in [("Nhà", nha), ("Đất", ~nha)]:
            g = ml[mk[ml.scope_row.values]]
            l = g[lc]; r = ex[rc].values[g.scope_row.values]; o = raw[oc].values[g.scope_row.values]
            l = l.values; bo = ~np.isnan(l) & ~np.isnan(r)
            if nm == "Đất" and lc in ("extracted_floors", "extracted_bedrooms", "extracted_bathrooms"):
                continue
            print(f"  {lab:14s} {nm}: n={len(g)} | phủ LLM {np.mean(~np.isnan(l)):.1%}, regex {np.mean(~np.isnan(r)):.1%}, gốc+LLM {np.mean(~np.isnan(o)|~np.isnan(l)):.1%}, gốc+regex {np.mean(~np.isnan(o)|~np.isnan(r)):.1%} | regex khớp LLM {np.mean(np.abs(l[bo]-r[bo])<=tol) if bo.any() else float('nan'):.1%} (n={int(bo.sum())})")
    for lc, rc, lab in [("extracted_is_corner", "co_lo_goc", "Lô góc"), ("extracted_is_level4", "co_cap4", "Nhà cấp 4")]:
        a = ml[lc].fillna(0).astype(int).values; b = ex[rc].values[ml.scope_row.values]
        tp = int(((a == 1) & (b == 1)).sum())
        print(f"  {lab}: LLM=1 {int(a.sum())}, regex=1 {int(b.sum())}, cả hai=1 {tp}")
else:
    print("Không có shard HF trong cache: bỏ qua đối chiếu LLM.")

# ---------- hợp nhất: cột gốc trước, regex bổ sung; thêm cột cờ thiếu ----------
out = pd.DataFrame({"scope_row": d.index, "id": "r" + ids.raw_row.astype(str).values})
for oc, rc, lab, _ in PAIRS:
    short = oc.split("_")[0] if oc != "frontage_width" else "frontage"
    out[f"{oc}_goc"] = raw[oc].values
    out[rc] = ex[rc].values
    out[oc] = raw[oc].fillna(ex[rc]).values
    out[f"{oc}_thieu"] = out[oc].isna().astype(int)
    out[f"{oc}_nguon"] = np.select([raw[oc].notna(), ex[rc].notna()], ["goc", "regex"], "thieu")
for k in FLAGS:
    out[k] = ex[k].values
out.to_parquet("data/interim/tab_features.parquet")
print("\nTỉ lệ cờ (%):", {k: (round(ex.loc[nha, k].mean()*100, 1), round(ex.loc[~nha, k].mean()*100, 1)) for k in FLAGS}, "(nhà, đất)")
y = np.log(d.price_vnd / d.area / 1e6)
print("Chênh log(giá/m²) trung bình khi cờ=1 so với cờ=0 (chưa kiểm soát vị trí):")
for k in FLAGS:
    print(f"  {k}: nhà {y[nha & (ex[k] == 1)].mean() - y[nha & (ex[k] == 0)].mean():+.3f} | đất {y[~nha & (ex[k] == 1)].mean() - y[~nha & (ex[k] == 0)].mean():+.3f}")
print("Đã lưu data/interim/tab_features.parquet:", out.shape)

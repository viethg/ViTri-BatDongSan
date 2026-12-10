# Giai đoạn 1 (PROTOCOL.md bản 1, mục 1.1–1.5, 1.7): dựng phễu 7 bước từ data/raw/danang_raw.parquet → data/processed/df_scope_p1.parquet.
# Không sửa file cũ. Không chạy mô hình.
# Chạy từ thư mục dự án: python src/w2/p1_build_scope.py
# Đầu ra:
#   data/processed/df_scope_p1.parquet, results/w2/funnel_p1.csv
#   results/w2/log_p1_build_scope.txt         nhật ký: số trước/sau từng bước, 5 ví dụ bị loại, hàm chuẩn hóa mô tả nguyên văn
#   results/w2/dup_groups_p1.parquet          bước 7: mỗi tin vào bước 7 thuộc nhóm trùng nào, tin nào được giữ
#   results/w2/p1_buoc6_loai.csv              bước 6: tin bị loại vì nghi mạnh ghi diện tích sàn
#   results/w2/flags_p1.parquet               cờ chất lượng gia_m2_bien, nhieu_so_m2 cho df_scope_p1
#   results/w2/p1_so_sanh_nguong.csv          bước 5: số tin bị cắt theo p1–p99 / IQR / ngưỡng chọn
#   figures/fig_p1_nguong_gia.png          bước 5: histogram giá/m² (thang log) với ba cách cắt
#   results/w2/audit/p1_iqr_doc.txt                10 tin bị IQR cắt mà ngưỡng chọn giữ lại, để đọc tay
import inspect, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "src/lib")
import p1_lib as L
import regex_extract as rex

SEED = L.SEED
LO, HI = 0.5, 1500.0                         # PROTOCOL 1.2: ngưỡng giá/m² (triệu đồng/m²)
BIEN = [(0.5, 1.0), (1000.0, 1500.0)]         # vùng giáp ngưỡng → cờ gia_m2_bien
LOG = open("results/w2/log_p1_build_scope.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
sp = lambda s, k: " ".join(str(s).split())[:k]

# ---------- dữ liệu ----------
raw = pd.read_parquet("data/raw/danang_raw.parquet")
raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce")
raw["published_at"] = pd.to_datetime(raw["published_at"], format="ISO8601", errors="coerce")
raw["ppm"] = raw.price_vnd / raw.area / 1e6                              # triệu đồng / m²
raw["raw_row"] = raw.index
raw["id"] = "r" + raw.index.astype(str)
say(f"data/raw/danang_raw.parquet: {len(raw):,} tin (kỳ vọng 185.973)")
assert len(raw) == 185973

funnel, removed_info = [], {}
def step(no, rule, crit, before, after):
    lost = before & ~after
    funnel.append(dict(buoc=no, quy_tac=rule, tieu_chi=crit, truoc=int(before.sum()), sau=int(after.sum()), bi_loai=int(lost.sum()),
                       pct_loai=round(lost.sum() / max(before.sum(), 1) * 100, 2)))
    say(f"\n--- Bước {no}. {rule} [{crit}] | trước {int(before.sum()):,} → sau {int(after.sum()):,} | bị loại {int(lost.sum()):,} ({lost.sum() / max(before.sum(), 1):.2%})")
    if lost.sum():
        say("    5 ví dụ bị loại (seed 42):")
        for i in raw[lost].sample(min(5, int(lost.sum())), random_state=SEED).index:
            r = raw.loc[i]
            say(f"    - {r.id} | {r.property_type_name} | {r.street_name} / {r.ward_name} | giá {r.price_vnd} | {r.area} m² | {r.ppm:.3g} tr/m² | {sp(r['name'], 90)}")
    removed_info[no] = lost

m0 = pd.Series(True, index=raw.index)
m1 = m0 & ~L.is_rent(raw["name"]);                                       step(1, "Loại tin có tên bắt đầu bằng 'cho thuê'", "chất lượng", m0, m1)
m2 = m1 & raw.property_type_name.isin(L.KEEP_TYPES);                     step(2, "Giữ Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse", "phạm vi", m1, m2)
say(f"    số tin căn hộ chung cư bị bỏ ở bước 2: {int((m1 & (raw.property_type_name == 'Căn hộ chung cư')).sum()):,}")
m3 = m2 & (raw.price_vnd > 0) & (raw.area > 0);                          step(3, "Giá > 0 và diện tích > 0", "chất lượng", m2, m3)
m4 = m3 & ~(L.blank(raw.street_name) | L.blank(raw.ward_name));          step(4, "Có đủ tên đường và tên phường", "phạm vi", m3, m4)
m5 = m4 & (raw.ppm >= LO) & (raw.ppm <= HI);                             step(5, f"Giá/m² trong [{LO:g}; {HI:g}] triệu/m²", "chất lượng", m4, m5)
say(f"    dưới {LO:g}: {int((m4 & (raw.ppm < LO)).sum())} | trên {HI:g}: {int((m4 & (raw.ppm > HI)).sum())}")

# ---------- bước 6: diện tích sàn (mục 1.3) ----------
def merged_floors(idx):
    """Số tầng hợp nhất như step_tab_features.py: cột gốc trong [1; 15], regex bổ sung."""
    g = pd.to_numeric(raw.loc[idx, "floor_count"], errors="coerce")
    g = g.where(g.between(1, 15))
    re_f = pd.Series([rex.floors(rex.norm_text(a, b)) for a, b in zip(raw.loc[idx, "name"], raw.loc[idx, "description"])], index=idx)
    return g.fillna(re_f), re_f

h_idx = raw.index[m5 & raw.property_type_name.isin(L.HOUSE)]
fc, _ = merged_floors(h_idx)
F6 = L.floor_area_flags(raw.loc[h_idx, "description"], raw.loc[h_idx, "area"], fc)
nghi = pd.Series(False, index=raw.index); nghi[h_idx] = F6.nghi_manh.values
m6 = m5 & ~nghi;                                                         step(6, "Loại tin nhà nghi mạnh ghi diện tích sàn", "chất lượng", m5, m6)
say("    theo loại hình (bị loại / số tin nhà trước bước 6): " + "; ".join(
    f"{t} {int((nghi & (raw.property_type_name == t)).sum())}/{int((m5 & (raw.property_type_name == t)).sum())} "
    f"({(nghi & (raw.property_type_name == t)).sum() / max((m5 & (raw.property_type_name == t)).sum(), 1):.2%})" for t in L.HOUSE))
out6 = raw.loc[nghi, ["id", "raw_row", "property_type_name", "area", "price_vnd"]].join(F6[["dt_bang_so_san", "dt_bang_tang_x_so", "dt_bang_so_dat"]])
out6.assign(so_tang_hop_nhat=fc[nghi[h_idx].values].values).to_csv("results/w2/p1_buoc6_loai.csv", index=False, encoding="utf-8-sig")

# ---------- bước 7: khử trùng lặp quy tắc A (mục 1.4) ----------
say("\n--- Bước 7: hàm chuẩn hóa mô tả (nguyên văn, src/lib/p1_lib.py = DEDUP_SRC của notebook R2):")
say(inspect.getsource(L.norm_text))
say(f"Khóa mô tả = norm_text(description, keep_digits=True), chỉ dùng khi dài ≥ 50 ký tự. Khóa thuộc tính = (đường, phường, giá, diện tích) với đường/phường = strip().lower(); "
    f"tên đường dạng số (RE_NUM_STREET = {L.RE_NUM_STREET.pattern!r}) không dùng khóa thuộc tính. Nối bắc cầu (union-find). Giữ tin published_at mới nhất.")
d7 = raw[m6].reset_index(drop=True)
lab, k_desc, _ = L.dedup_labels(d7, True, numeric_guard=True)
kept = L.dedup(d7, strict=True, numeric_guard=True)
m7 = pd.Series(False, index=raw.index); m7[kept.raw_row.values] = True
step(7, "Khử trùng lặp, quy tắc A (giữ tin mới nhất)", "chất lượng", m6, m7)
G = pd.DataFrame({"raw_row": d7.raw_row, "id": d7.id, "nhom": pd.factorize(lab)[0], "published_at": d7.published_at})
G["n_nhom"] = G.groupby("nhom").nhom.transform("size")
G["giu"] = G.raw_row.isin(kept.raw_row)
G["raw_row_giu"] = G.nhom.map(G[G.giu].set_index("nhom").raw_row)
assert G.groupby("nhom").giu.sum().eq(1).all()
G.drop(columns="published_at").to_parquet("results/w2/dup_groups_p1.parquet")
only_desc = L.dedup(d7, strict=True, numeric_guard=True, use_attr=False)
say(f"    nhóm ≥ 2 tin: {int((G.groupby('nhom').size() >= 2).sum()):,}; nhóm lớn nhất {int(G.n_nhom.max())} tin")
say(f"    So sánh: chỉ khớp mô tả (không dùng khóa thuộc tính) → còn {len(only_desc):,} tin; quy tắc A → {len(kept):,}")

# ---------- df_scope_p1 ----------
cols = [c for c in raw.columns if c not in ("raw_row", "id")] + ["raw_row", "id"]
S = raw.loc[m7, cols].sort_values("raw_row").reset_index(drop=True)
S.to_parquet("data/processed/df_scope_p1.parquet")
FN = pd.DataFrame([dict(buoc=0, quy_tac="Toàn bộ Đà Nẵng", tieu_chi="", truoc=len(raw), sau=len(raw), bi_loai=0, pct_loai=0.0)] + funnel)
FN["pct_con_so_voi_ban_dau"] = (FN.sau / len(raw) * 100).round(2)
FN.to_csv("results/w2/funnel_p1.csv", index=False, encoding="utf-8-sig")
say(f"\nĐã lưu data/processed/df_scope_p1.parquet: {len(S):,} tin | nhà {int((S.property_type_name != 'Đất').sum()):,} / đất {int((S.property_type_name == 'Đất').sum()):,}")
say(FN.to_string(index=False))

# ---------- cờ chất lượng (mục 1.7) ----------
fl = pd.DataFrame({"scope_row": S.index, "id": S.id, "raw_row": S.raw_row})
fl["gia_m2_bien"] = (((S.ppm >= BIEN[0][0]) & (S.ppm < BIEN[0][1])) | ((S.ppm > BIEN[1][0]) & (S.ppm <= BIEN[1][1]))).astype(int).values
fl["n_so_m2"] = S.description.fillna("").map(L.m2_values).map(L.distinct).map(len).values
fl["nhieu_so_m2"] = (fl.n_so_m2 >= 2).astype(int)
fl.to_parquet("results/w2/flags_p1.parquet")
nha = (S.property_type_name != "Đất").values
say(f"\nCờ gia_m2_bien: {int(fl.gia_m2_bien.sum())} tin ([0,5; 1): {int(((S.ppm >= 0.5) & (S.ppm < 1)).sum())}; (1.000; 1.500]: {int(((S.ppm > 1000) & (S.ppm <= 1500)).sum())})")
say(f"Cờ nhieu_so_m2 (mô tả có ≥ 2 số m² ≥ 10 lệch nhau > 2%): nhà {int(fl.nhieu_so_m2[nha].sum()):,}/{int(nha.sum()):,} ({fl.nhieu_so_m2[nha].mean():.1%}); "
    f"đất {int(fl.nhieu_so_m2[~nha].sum()):,}/{int((~nha).sum()):,} ({fl.nhieu_so_m2[~nha].mean():.1%})")
say("Cờ nghi_duong_rong, co_toa_can_ho: để giai đoạn 2 (cần tab_features bản mới).")

# ---------- kiểm tra mẫu được bảo vệ ----------
say("\n--- Mẫu 150 tin và 40 tin holdout trong df_scope_p1")
in_p1 = set(S.id)
for lab_, f in [("mẫu 150 tin (data/labels/label_sample.csv)", "data/labels/label_sample.csv"), ("holdout 40 tin (results/w2/holdout_sample.csv)", "results/w2/holdout_sample.csv")]:
    ids = pd.read_csv(f).id
    miss = [x for x in ids if x not in in_p1]
    say(f"{lab_}: còn {len(ids) - len(miss)}/{len(ids)}")
    for x in miss:
        rr = int(x[1:]); why = [k for k, v in removed_info.items() if v.get(rr, False)]
        rep = G.loc[G.raw_row == rr, "raw_row_giu"]
        say(f"   thiếu {x}: bị loại ở bước {why}" + (f"; nhóm trùng giữ r{int(rep.iloc[0])}" if 7 in why and len(rep) else ""))

# ---------- kiểm hồi quy: logic chép giữ đúng kết quả cũ ----------
say("\n--- Kiểm hồi quy với phễu cũ")
q = raw[m4].groupby("property_type_name").ppm.quantile([0.01, 0.99]).unstack(); q.columns = ["p1", "p99"]
m5_old = m4 & (raw.ppm >= raw.property_type_name.map(q.p1)) & (raw.ppm <= raw.property_type_name.map(q.p99))
old = L.dedup(raw[m5_old].reset_index(drop=True), strict=True, numeric_guard=True)
old_rows = set(pd.read_csv("data/interim/scope_ids.csv").raw_row)
assert len(old) == 50537 and set(old.raw_row) == old_rows
say(f"Phễu cũ (p1–p99, không bước 6) dựng lại bằng p1_lib: {len(old):,} tin, trùng tập raw_row của df_scope.parquet: True")
tf = pd.read_parquet("data/interim/tab_features.parquet").sort_values("scope_row").reset_index(drop=True)
ids_old = pd.read_csv("data/interim/scope_ids.csv").sort_values("scope_row").raw_row.values
dsc = pd.read_parquet("archive/w2_archive/df_scope.parquet" if not Path("df_scope.parquet").exists() else "df_scope.parquet",   # bản cũ chuyển vào archive ở giai đoạn 2
                      columns=["description", "area", "property_type_name"])
hh = (dsc.property_type_name != "Đất").values
fc_old, re_old = merged_floors(pd.Index(ids_old[hh]))
assert np.allclose(re_old.values, tf.re_floors.values[hh], equal_nan=True) and np.allclose(fc_old.values, tf.floor_count.values[hh], equal_nan=True)
F_old = L.floor_area_flags(dsc.description[hh].reset_index(drop=True), dsc.area[hh].reset_index(drop=True), pd.Series(tf.floor_count.values[hh]))
mc = pd.read_parquet("results/w2/mentor_C_flags.parquet").sort_values("scope_row")
assert (F_old.nghi_manh.values == mc.nghi_manh.values).all() and int(F_old.nghi_manh.sum()) == 136
say(f"Bước 6 trên df_scope cũ bằng p1_lib: {int(F_old.nghi_manh.sum())} tin nghi mạnh, trùng từng tin với results/w2/mentor_C_flags.parquet: True; "
    f"số tầng hợp nhất trùng tab_features: True")
n_m2_old = F_old.n_so_m2.ge(2)
say(f"nhieu_so_m2 trên nhóm nhà df_scope cũ: {int(n_m2_old.sum()):,}/{len(F_old):,} ({n_m2_old.mean():.1%}) (PROTOCOL ghi khoảng 13,6%)")

# ---------- bằng chứng bước 5 (mục 1.2) ----------
say("\n--- Bằng chứng ngưỡng giá/m² (trên tin sau bước 4)")
B = raw[m4].copy(); B["lp"] = np.log(B.ppm)
qi = B.groupby("property_type_name").lp.quantile([0.25, 0.75]).unstack(); qi.columns = ["q1", "q3"]
qi["lo"] = qi.q1 - 1.5 * (qi.q3 - qi.q1); qi["hi"] = qi.q3 + 1.5 * (qi.q3 - qi.q1)
cut = {"p1–p99 theo loại hình": ((B.ppm < B.property_type_name.map(q.p1)), (B.ppm > B.property_type_name.map(q.p99))),
       "Hàng rào IQR trên thang log, theo loại hình": ((B.lp < B.property_type_name.map(qi.lo)), (B.lp > B.property_type_name.map(qi.hi))),
       f"Ngưỡng chọn [{LO:g}; {HI:g}] triệu/m²": ((B.ppm < LO), (B.ppm > HI))}
MAU = {"p1–p99 theo loại hình": "37/40 giá thật (T4/6b: 20 dưới p1, 20 trên p99)",
       "Hàng rào IQR trên thang log, theo loại hình": "10/10 giá thật trong số tin IQR cắt mà ngưỡng chọn giữ (results/w2/audit/p1_iqr_doc.txt, đọc 12/11/2026)",
       f"Ngưỡng chọn [{LO:g}; {HI:g}] triệu/m²": "3/20 giá thật (T5/1: 10 tin < 0,5 và 10 tin > 1.500)"}
rows = []
for k, (lo_, hi_) in cut.items():
    c = lo_ | hi_
    r = dict(cach=k, bi_cat=int(c.sum()), duoi=int(lo_.sum()), tren=int(hi_.sum()), pct=round(c.mean() * 100, 2))
    r |= {f"cat_{t}": int((c & (B.property_type_name == t)).sum()) for t in L.KEEP_TYPES}
    r["cat_Hoa_Vang"] = int((c & (B.district_name == "Hòa Vang")).sum())
    r["mau_doc_gia_that"] = MAU[k]
    rows.append(r)
CMP = pd.DataFrame(rows); CMP.to_csv("results/w2/p1_so_sanh_nguong.csv", index=False, encoding="utf-8-sig")
say(CMP.drop(columns="mau_doc_gia_that").to_string(index=False))
say("Ngưỡng theo loại hình (triệu/m²): " + "; ".join(f"{t}: p1 {q.p1[t]:.2f}, p99 {q.p99[t]:.1f}, IQR [{np.exp(qi.lo[t]):.2f}; {np.exp(qi.hi[t]):.1f}]" for t in L.KEEP_TYPES))
iqr_cut = cut["Hàng rào IQR trên thang log, theo loại hình"]
pool = B[(iqr_cut[0] | iqr_cut[1]) & (B.ppm >= LO) & (B.ppm <= HI)]
with open("results/w2/audit/p1_iqr_doc.txt", "w", encoding="utf-8") as fh:
    print(f"10 tin bị hàng rào IQR (thang log, theo loại hình) cắt mà ngưỡng chọn [{LO:g}; {HI:g}] giữ lại; ngẫu nhiên seed {SEED} trong {len(pool):,} tin "
          f"(dưới hàng rào {int(iqr_cut[0][pool.index].sum())}, trên {int(iqr_cut[1][pool.index].sum())}).", file=fh)
    for k, i in enumerate(pool.sample(10, random_state=SEED).index, 1):
        r = raw.loc[i]
        print(f"{k:2d}. {r.id} | {r.property_type_name} | {r.district_name} / {r.ward_name} / {r.street_name} | {r.price_vnd / 1e9:g} tỷ | {r.area:g} m² | {r.ppm:.3g} tr/m² "
              f"| {'dưới' if iqr_cut[0][i] else 'trên'} hàng rào\n    tiêu đề: {sp(r['name'], 110)}\n    mô tả  : {sp(r.description, 200)}", file=fh)
say(f"Tin bị IQR cắt mà ngưỡng chọn giữ: {len(pool):,}; 10 tin để đọc: results/w2/audit/p1_iqr_doc.txt")

# hình: 4 ô theo loại hình; trục x là giá/m² thang log; ba cách cắt là các vạch dọc
INK, MUTED, GRID, BAR = "#1f1f1e", "#6b6a64", "#e6e5e0", "#b9b8b1"
C_P, C_I = "#2a78d6", "#eb6834"
vn = lambda x: (f"{x:,.0f}".replace(",", ".") if x >= 10 else f"{x:g}".replace(".", ","))
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK, "text.color": INK})
fig, axs = plt.subplots(2, 2, figsize=(12, 7.6), sharex=True)
bins = np.logspace(np.log10(0.01), np.log10(1e5), 90)
for ax, t in zip(axs.flat, L.KEEP_TYPES):
    v = B.ppm[B.property_type_name == t]
    ax.hist(v.clip(0.0101, 9.9e4), bins=bins, color=BAR, edgecolor="white", linewidth=0.4)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(0.7, None)
    for x in (q.p1[t], q.p99[t]): ax.axvline(x, color=C_P, ls=(0, (5, 3)), lw=2)
    for x in (np.exp(qi.lo[t]), np.exp(qi.hi[t])): ax.axvline(x, color=C_I, ls=(0, (6, 2, 1.5, 2)), lw=2)
    for x in (LO, HI): ax.axvline(x, color=INK, lw=2)
    n_lo, n_hi = int((v < LO).sum()), int((v > HI).sum())
    ax.set_title(f"{t}  (n = {vn(len(v))}; ngưỡng chọn cắt {n_lo} + {n_hi})", fontsize=10.5, loc="left", color=INK)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_xticks([0.01, 0.1, 0.5, 1, 5, 10, 50, 100, 500, 1500, 10000])
    ax.set_xticklabels([vn(x) for x in [0.01, 0.1, 0.5, 1, 5, 10, 50, 100, 500, 1500, 10000]], fontsize=8.5)
for ax in axs[1]: ax.set_xlabel("Giá/m² (triệu đồng/m², thang log)")
for ax in axs[:, 0]: ax.set_ylabel("Số tin (thang log)")
from matplotlib.lines import Line2D
fig.legend([Line2D([], [], color=C_P, ls=(0, (5, 3)), lw=2), Line2D([], [], color=C_I, ls=(0, (6, 2, 1.5, 2)), lw=2), Line2D([], [], color=INK, lw=2)],
           [f"p1 / p99 theo loại hình (cắt {vn(CMP.bi_cat[0])} tin)", f"Hàng rào IQR trên thang log (cắt {vn(CMP.bi_cat[1])} tin)",
            f"Ngưỡng chọn 0,5 và 1.500 triệu/m² (cắt {CMP.bi_cat[2]} tin)"], loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=3, frameon=False, fontsize=9.5)
fig.suptitle("Ba cách loại giá/m² bất thường, trên 100.934 tin sau bước 4", y=0.995, fontsize=12, color=INK, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.91))
fig.savefig("figures/fig_p1_nguong_gia.png", dpi=220)
say("Đã lưu figures/fig_p1_nguong_gia.png")
LOG.close()

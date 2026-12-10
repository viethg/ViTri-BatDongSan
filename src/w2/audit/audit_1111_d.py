# Kiểm chứng rà soát, vòng cuối trước protocol (12/11/2026). Quy tắc khử trùng lặp A (df_scope hiện tại, 50.537 tin).
# CHỈ ĐỌC; chỉ ghi vào results/w2/audit/. Không sửa script/dữ liệu, không lưu fold, không lưu tập khóa.
# Chạy từ thư mục dự án: python src/w2/audit/audit_1111_d.py
# Đầu ra: results/w2/audit/log_audit_1111_d.txt, results/w2/audit/khoang_cach_vi_du.txt, results/w2/audit/sau_duoi_3m_goc.txt, results/w2/audit/duong20_kiet_regex_20.txt
import re, sys, types
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.model_selection import GroupKFold
sys.path.insert(0, "src/lib")
from eval_lib import load_base

SEED = 42
OUT = Path("results/w2/audit")
LOG = open(OUT / "log_audit_1111_d.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
def hdr(t):
    say("\n" + "=" * 100); say(t); say("=" * 100)

sc = pd.read_parquet("df_scope.parquet")
b = load_base()
tf = pd.read_parquet("data/interim/tab_features.parquet").sort_values("scope_row").reset_index(drop=True)
assert len(sc) == len(b) == len(tf) and (tf.id.values == b.id.values).all()
N = len(sc)
title = sc["name"].fillna("").map(lambda s: re.sub(r"\s+", " ", __import__("unicodedata").normalize("NFC", s).lower()).strip()).values
D = pd.DataFrame({"t": title, "p": sc.price_vnd.values, "a": sc.area.values, "w": b.phuong.values, "u": b.unit_cv.values,
                  "id": b.id.values, "nha": (b.la_dat == 0).values, "thang": b.thang_idx.values})

def uf(n):
    parent = np.arange(n)
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, c):
        ra, rc = find(a), find(c)
        if ra != rc: parent[rc] = ra
    return find, union

def link_rows(keys_list):
    """Nhóm TIN: nối mọi tin cùng khóa (mỗi khóa là list cột của D)."""
    find, union = uf(N)
    for keys in keys_list:
        for idx in D.groupby(keys).indices.values():
            for x in idx[1:]: union(idx[0], x)
    return np.array([find(i) for i in range(N)])

def folds_of(groups):
    f = np.zeros(N, int)
    for k, (_, te) in enumerate(GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(N), groups=groups)):
        f[te] = k
    return np.bincount(f, minlength=5)

# ============ 1. Nhóm chia fold ============
hdr("1. NHÓM CHIA FOLD (chưa lưu)")
K1, K2, K3 = ["t", "p", "a", "w"], ["t", "p", "a"], ["t", "a", "u"]
gT = link_rows([K1, K2, K3])
sz = pd.Series(gT).value_counts(); fs = folds_of(gT)
say(f"a. Nhóm tài sản (tin nối qua (i), (ii), (iii)): {sz.size:,} nhóm từ {N:,} tin | nhóm ≥2 tin {int((sz >= 2).sum()):,} ({int(sz[sz >= 2].sum()):,} tin) | "
    f"lớn nhất {int(sz.max())} tin | cỡ 5 fold {fs.tolist()} (lớn/nhỏ {fs.max() / fs.min():.3f})")
say("   Ghi chú: khóa (ii) = (tiêu đề, giá, diện tích) chứa khóa (i) = (tiêu đề, giá, diện tích, phường), nên (i) không thêm liên kết nào ngoài (ii).")
# b. nhóm đơn vị
units = pd.Index(pd.unique(D.u)); uid = pd.Series(np.arange(len(units)), index=units)
find, union = uf(len(units))
for idx in D.groupby(K1).indices.values():
    us = pd.unique(D.u.values[idx])
    for x in us[1:]: union(uid[us[0]], uid[x])
gU = D.u.map(pd.Series([find(i) for i in range(len(units))], index=units)).values
szU = pd.Series(gU).value_counts(); fsU = folds_of(gU)
nU = pd.Series(D.u.values).groupby(gU).nunique()
wU = pd.Series(D.w.values).groupby(gU).nunique()
say(f"b. Nhóm đơn vị (unit_cv nối qua (i)): {len(units):,} đơn vị → {szU.size:,} nhóm | nhóm ≥2 đơn vị {int((nU > 1).sum())} | lớn nhất {int(szU.max())} tin | "
    f"nhóm trải ≥2 phường: {int((wU > 1).sum())} | cỡ 5 fold {fsU.tolist()} (lớn/nhỏ {fsU.max() / fsU.min():.3f})")
fsCur = np.bincount(pd.read_parquet("results/w2/folds.parquet").sort_values("scope_row").fold_unit.values, minlength=5)
say(f"   Đối chiếu fold đường chưa thấy hiện tại: {fsCur.tolist()}")
# c. phường chưa thấy
m2w = D.groupby(K2).w.transform("nunique") > 1
m2w_ta = D.groupby(["t", "a"]).w.transform("nunique") > 1
say(f"c. Phường chưa thấy (giữ 47 phường): tin có bản gần trùng (tiêu đề, giá, diện tích) ở phường khác: {int(m2w.sum())} "
    f"({m2w.mean():.2%}); nới khóa bỏ giá (tiêu đề, diện tích): {int(m2w_ta.sum())} ({m2w_ta.mean():.2%})")
fw = pd.read_parquet("results/w2/folds.parquet").sort_values("scope_row").fold_ward.values
cross = pd.Series(fw).groupby(pd.Series(D.groupby(K2).ngroup().values)).transform("nunique") > 1
say(f"   trong đó nằm ở ≥2 fold phường hiện tại: {int((m2w & cross.values).sum())} tin")

# ============ 2. Mô phỏng tập khóa ============
hdr("2. MÔ PHỎNG TẬP KHÓA (seed 42, KHÔNG LƯU)")
prot_ids = set(pd.read_csv("data/labels/label_sample.csv").id) | set(pd.read_csv("results/w2/holdout_sample.csv").id)
prot = D.id.isin(prot_ids).values
say(f"Tin được bảo vệ (mẫu 150 + holdout 40) tìm thấy trong df_scope: {int(prot.sum())}/{len(prot_ids)}")
G = pd.DataFrame({"g": gU, "w": D.w, "prot": prot})
gtab = G.groupby("g").agg(w=("w", "first"), n=("w", "size"), prot=("prot", "any"))
rng = np.random.default_rng(SEED)
pick = []
for w, gg in gtab.groupby("w"):
    k = int(round(0.15 * len(gg)))
    elig = gg.index[~gg.prot.values]
    pick += list(rng.choice(elig, size=min(k, len(elig)), replace=False))
lock = np.isin(gU, pick)
say(f"Nhóm đơn vị chọn: {len(pick):,}/{len(gtab):,} ({len(pick) / len(gtab):.1%}); nhóm bị loại khỏi diện chọn vì chứa tin bảo vệ: {int(gtab.prot.sum())}")
say(f"Tập khóa: {int(lock.sum()):,} tin ({lock.mean():.1%}) | phần CV: {int((~lock).sum()):,} tin")
say(f"Tỉ lệ nhà: tập khóa {D.nha[lock].mean():.1%} | toàn bộ {D.nha.mean():.1%} | phần CV {D.nha[~lock].mean():.1%}")
mon = pd.DataFrame({"toàn bộ %": pd.Series(D.thang).value_counts(normalize=True).sort_index() * 100,
                    "tập khóa %": pd.Series(D.thang[lock]).value_counts(normalize=True).sort_index() * 100})
mon.index = [f"{(5 + i) % 12 + 1:02d}/{2025 + (5 + i) // 12}" for i in mon.index]
mon["chênh (điểm %)"] = mon["tập khóa %"] - mon["toàn bộ %"]
say("Phân bố theo tháng đăng:"); say(mon.round(2).to_string())
wc = pd.Series(D.w[~lock]).value_counts(); wl = pd.Series(D.w[lock]).value_counts().reindex(wc.index).fillna(0).astype(int)
say(f"Phần CV: số phường {wc.size}; 5 phường ít tin nhất: " + ", ".join(f"{w} {n} tin (khóa {wl[w]})" for w, n in wc.tail(5).items()))
say(f"Phường có 0 nhóm được chọn (ít nhóm, round(15%)=0): {int((gtab.groupby('w').size().map(lambda x: round(0.15 * x)) == 0).sum())}")

# ============ 3–5: regex ============
src = open("src/lib/regex_extract.py", encoding="utf-8").read()
cur = types.ModuleType("rx"); exec(compile(src, "regex_extract_cur", "exec"), cur.__dict__)
T = [cur.norm_text(a, c) for a, c in zip(sc["name"], sc["description"])]
def front_num(t):
    """(vị trí bắt đầu số, đoạn khớp) của giá trị mặt tiền mà regex trả về; logic như regex_extract.frontage."""
    for rx_ in (cur._NGANG, cur._FRONT):
        m = rx_.search(t)
        if m and 1 <= cur._to_m(m.group(1), m.group(2)) <= 100: return m.start(1), m
    m = cur._DIM.search(t)
    if m:
        a, c = cur._to_m(m.group(1)), cur._to_m(m.group(2))
        if 1 <= min(a, c) <= 100 and max(a, c) <= 300: return (m.start(1) if a <= c else m.start(2)), m
    return None, None
def road_num(t):
    for m in cur._ROAD.finditer(t):
        if cur._ROAD_BAD_GAP.search(m.group(1)) or cur._DIST_BEFORE.search(t[max(0, m.start() - 12):m.start()]): continue
        if 1 <= cur._to_m(m.group(2), m.group(3)) <= 60: return m.start(2), m
    return None, None

fr0, rd0 = tf.frontage_width.values.astype(float), tf.road_width.values.astype(float)
fr_src, rd_src = tf.frontage_width_nguon.values, tf.road_width_nguon.values
fr_new, rd_new = fr0.copy(), rd0.copy()
CH = {}                                                     # tên hành động → tập scope_row đổi

hdr('3. REGEX "m2" THEO QUY TẮC SỬA (mặt tiền: a→x, b→x, c giữ, d trống; đường: a trống, b→x, c giữ)')
R = pd.read_csv(OUT / "m2_phan_loai.csv")
R = R[R.vao_mo_hinh]
RULE = {("mặt tiền", "a"): "x", ("mặt tiền", "b"): "x", ("mặt tiền", "c"): "giu", ("mặt tiền", "d"): "trong",
        ("độ rộng đường", "a"): "trong", ("độ rộng đường", "b"): "x", ("độ rộng đường", "c"): "giu", ("độ rộng đường", "d"): "giu"}
rows, s3 = [], set()
for r in R.itertuples():
    act = RULE[(r.dac_trung, r.loai_m2)]
    arr = fr_new if r.dac_trung == "mặt tiền" else rd_new
    old = arr[r.scope_row]
    new = old if act == "giu" else (np.nan if act == "trong" else r.x)
    changed = not (old == new or (np.isnan(old) and np.isnan(new)))
    arr[r.scope_row] = new
    if changed: s3.add(r.scope_row)
    rows.append((r.dac_trung, r.loai_m2, act, changed))
X = pd.DataFrame(rows, columns=["đặc trưng", "loại", "hành động", "đổi"])
say(X.groupby(["đặc trưng", "loại", "hành động"]).agg(ca_vao_mo_hinh=("đổi", "size"), doi=("đổi", "sum")).to_string())
say(f"Tổng giá trị mô hình đổi: {int(X['đổi'].sum())} (trên {len(s3)} tin)")
CH["3 m2"] = s3

hdr("4. SỐ KHOẢNG CÁCH: 'cách|ra|tới|đến' trong 15 ký tự ngay trước số regex đọc được")
DIST = re.compile(r"\b(cách|ra|tới|đến)\b")
rows = []
for i, t in enumerate(T):
    for feat, fn, col in [("mặt tiền", front_num, "re_frontage"), ("độ rộng đường", road_num, "re_road_width")]:
        if np.isnan(tf[col][i]): continue
        pos, m = fn(t)
        if pos is None: continue
        win = t[max(0, pos - 15):pos]
        if DIST.search(win):
            used = (fr_src if feat == "mặt tiền" else rd_src)[i] == "regex"
            rows.append(dict(scope_row=i, id=tf.id[i], dac_trung=feat, gia_tri=tf[col][i], vao_mo_hinh=used, cua_so=win,
                             ngu_canh=t[max(0, pos - 45): pos + 25].replace("\n", " ")))
Dd = pd.DataFrame(rows)
say(f"Số giá trị regex có từ khoảng cách trong 15 ký tự trước số: mặt tiền {int((Dd.dac_trung == 'mặt tiền').sum())}, độ rộng đường {int((Dd.dac_trung == 'độ rộng đường').sum())}; "
    f"đã vào mô hình (cột gốc trống): mặt tiền {int(Dd[Dd.dac_trung == 'mặt tiền'].vao_mo_hinh.sum())}, độ rộng đường {int(Dd[Dd.dac_trung == 'độ rộng đường'].vao_mo_hinh.sum())}")
say("Từ khớp:", Dd.cua_so.str.extract(r"\b(cách|ra|tới|đến)\b")[0].value_counts().to_dict())
ex = Dd.sample(min(10, len(Dd)), random_state=SEED)
with open(OUT / "khoang_cach_vi_du.txt", "w", encoding="utf-8") as fh:
    print(f"10 ví dụ ngẫu nhiên (seed {SEED}) trong {len(Dd)} giá trị; ngữ cảnh = 45 ký tự trước, 25 ký tự sau vị trí số.\n", file=fh)
    for k, r in enumerate(ex.itertuples(), 1):
        print(f"{k:2d}. {r.id} | {r.dac_trung} = {r.gia_tri} | vào mô hình {r.vao_mo_hinh}\n    …{r.ngu_canh}…", file=fh)
Dd.to_csv(OUT / "khoang_cach_tat_ca.csv", index=False, encoding="utf-8-sig")
s4 = set()
for r in Dd[Dd.vao_mo_hinh].itertuples():
    arr = fr_new if r.dac_trung == "mặt tiền" else rd_new
    if not np.isnan(arr[r.scope_row]): arr[r.scope_row] = np.nan; s4.add(r.scope_row)
say(f"Nếu bỏ mọi giá trị này (cận trên): {len(s4)} tin đổi. Ví dụ: results/w2/audit/khoang_cach_vi_du.txt; toàn bộ: results/w2/audit/khoang_cach_tat_ca.csv")
CH["4 khoảng cách (cận trên)"] = s4

hdr("5. GIÁ TRỊ KHÔNG THỂ CÓ")
area = sc.area.values
depth = area / fr0
m5a = depth < 3
say(f"Chiều sâu < 3 m: {int(m5a.sum())} tin | theo nguồn mặt tiền: {pd.Series(fr_src[m5a]).value_counts().to_dict()}")
raw_f = pd.to_numeric(sc.frontage_width, errors="coerce").values
with open(OUT / "sau_duoi_3m_goc.txt", "w", encoding="utf-8") as fh:
    idx = np.flatnonzero(m5a & (fr_src == "goc"))
    print(f"Chiều sâu < 3 m, nguồn mặt tiền = cột gốc: {len(idx)} tin; 10 ví dụ ngẫu nhiên (seed {SEED})\n", file=fh)
    for i in np.random.default_rng(SEED).choice(idx, size=min(10, len(idx)), replace=False):
        m = re.search(r"ngang|mặt tiền|\bmt\b|\d+\s*x\s*\d+", T[i])
        ctx = T[i][max(0, m.start() - 30): m.start() + 50] if m else T[i][:80]
        print(f"  {tf.id[i]} | {sc.property_type_name[i]} | dt {area[i]:g} m² | mặt tiền gốc {raw_f[i]:g} | regex {tf.re_frontage[i]} | sâu {depth[i]:.2f} m\n     …{ctx}…", file=fh)
s5a = set(np.flatnonzero(m5a & ~np.isnan(fr_new)))
fr_new[m5a] = np.nan
kiet = np.array([re.search(r"\b(kiệt|hẻm|ngõ)\b", t) is not None for t in T])
m5b = (rd0 >= 20) & kiet
say(f"Độ rộng đường ≥ 20 m và mô tả có kiệt/hẻm/ngõ: {int(m5b.sum())} tin | theo nguồn: {pd.Series(rd_src[m5b]).value_counts().to_dict()}")
with open(OUT / "duong20_kiet_regex_20.txt", "w", encoding="utf-8") as fh:
    idx = np.flatnonzero(m5b & (rd_src == "regex"))
    print(f"Đường ≥ 20 m + kiệt/hẻm/ngõ, nguồn regex: {len(idx)} tin; 20 ca ngẫu nhiên (seed {SEED}).\n"
          f"Dòng 1: đoạn regex đọc (40 ký tự trước số, 25 sau). Dòng 2: chỗ có chữ kiệt/hẻm/ngõ đầu tiên.\n", file=fh)
    for k, i in enumerate(np.random.default_rng(SEED).choice(idx, size=min(20, len(idx)), replace=False), 1):
        pos, m = road_num(T[i]); km = re.search(r"\b(kiệt|hẻm|ngõ)\b", T[i])
        print(f"{k:2d}. {tf.id[i]} | {sc.property_type_name[i]} | dt {area[i]:g} m² | đường {rd0[i]} | m2? {'m2' in T[i][m.end() - 2:m.end() + 1] if m else ''}\n"
              f"    đọc : …{T[i][max(0, pos - 40): pos + 25] if pos is not None else ''}…\n    kiệt: …{T[i][max(0, km.start() - 30): km.start() + 40]}…", file=fh)
s5b = set(np.flatnonzero(m5b & (rd_src == "regex") & ~np.isnan(rd_new)))
rd_new[m5b & (rd_src == "regex")] = np.nan
say(f"Nếu bỏ mặt tiền khi sâu < 3 m: {len(s5a)} tin đổi; nếu bỏ đường ≥ 20 m + kiệt nguồn regex: {len(s5b)} tin đổi (sau khi đã áp mục 3, 4)")
CH["5a sâu < 3 m"] = s5a; CH["5b đường ≥20 + kiệt (regex)"] = s5b

hdr("6. TỔNG HỢP: TIN ĐỔI ÍT NHẤT MỘT ĐẶC TRƯNG MÔ HÌNH DÙNG (mặt tiền, độ rộng đường)")
chg = (~((fr_new == fr0) | (np.isnan(fr_new) & np.isnan(fr0)))) | (~((rd_new == rd0) | (np.isnan(rd_new) & np.isnan(rd0))))
say(f"Áp đồng thời 3, 4, 5: {int(chg.sum())} tin đổi ({chg.mean():.2%}); mặt tiền đổi {int((~((fr_new == fr0) | (np.isnan(fr_new) & np.isnan(fr0)))).sum())}, "
    f"độ rộng đường đổi {int((~((rd_new == rd0) | (np.isnan(rd_new) & np.isnan(rd0)))).sum())}")
say("Theo từng hành động (áp tuần tự 3 → 4 → 5; tin đã đổi ở bước trước không tính lại): " + "; ".join(f"{k}: {len(v)}" for k, v in CH.items()))
say(f"Trong đó tin thuộc tập khóa mô phỏng: {int((chg & lock).sum())}; mẫu 150 + holdout 40: {int((chg & prot).sum())}")
LOG.close()

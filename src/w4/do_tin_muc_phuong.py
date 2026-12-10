# Phép đo (decision_log điểm 329; docs/w4/SPEC_7D_VI_TRI.md mục 2; không tính phép thử, không sửa gì): tin phần CV chỉ định vị tới phường.
# Chỉ phần CV: tên đường của đơn vị lấy từ tin phần CV (không dùng tin tập khóa); khoảng cách tới phường lấy từ data/interim/units_match_p1.csv (hình học OSM).
# Chạy: python src/w4/do_tin_muc_phuong.py → results/w4/tin_muc_phuong.csv, log_tin_muc_phuong.txt
import sys, re, json, difflib, unicodedata
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import SEED, ROOT, load_p1, read_oof, cluster_p1
from street_norm import norm_key

LOG = open(ROOT / "results/w4/log_tin_muc_phuong.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()

b = load_p1(); B = b[b.tap == "cv"].reset_index(drop=True)
Lc = pd.read_parquet(ROOT / "data/interim/listing_location_p1.parquet").set_index("scope_row").loc[B.scope_row].reset_index()
assert (Lc.id.values == B.id.values).all()
d = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["street_name"]).loc[B.scope_row.values].reset_index(drop=True)
B["unit_id"], B["ly_do"], B["muc"] = Lc.unit_id.values, Lc.ly_do.values, Lc.muc_vi_tri.values
B["street_name"] = d.street_name.map(NFC).values
P = B[B.muc == "phuong"].copy()
say(f"Phần CV: {len(B):,} tin; chỉ biết phường: {len(P):,} ({len(P) / len(B):.1%}). Theo lý do: {P.ly_do.value_counts().to_dict()}")
U = pd.read_csv(ROOT / "data/interim/units_match_p1.csv", encoding="utf-8-sig").set_index("unit_id")
# tin chỉ biết phường có unit_id trống: dựng lại khóa như p1_location.py (norm_key(tên đường) | phường)
P["unit_id"] = P.street_name.map(norm_key) + "|" + P.phuong.map(NFC)
khop = P.unit_id.isin(U.index); say(f"Khóa đơn vị dựng lại khớp units_match_p1: {khop.mean():.1%} tin; lý do khớp: {(U.ly_do.reindex(P.unit_id).values == P.ly_do.values).mean():.1%}")
P["dist_m"] = U.dist_m.reindex(P.unit_id).values
ten_dv = P.groupby("unit_id").street_name.agg(lambda s: s.value_counts().index[0])          # tên của đơn vị, chỉ từ tin phần CV
P["ten"] = P.unit_id.map(ten_dv)

osm = [e for e in json.load(open(ROOT / "data/external/osm/osm_named_highways_danang.json", encoding="utf-8"))["elements"] if e["type"] == "way"]
OK = sorted({norm_key(NFC(e["tags"]["name"])) for e in osm if e.get("tags", {}).get("name")} - {""})
OKS = set(OK)
say(f"Tên đường OSM (khóa chuẩn hóa): {len(OK):,}")

so = lambda k: re.findall(r"\d+", k)
def phan_loai(ten):
    k = norm_key(ten)
    # (i) kiệt/hẻm: bỏ tiền tố kiệt/hẻm/k + số/"số/số", phần còn lại khớp chính xác một đường OSM
    if re.search(r"\b(kiet|hem|ngo)\b|^k\s*\d|\d+\s*/\s*\d+", k):
        con = re.sub(r"\b(kiet|hem|ngo)\b|\bk\s*\d+[a-z]?\b|\d+[a-z]?\s*/\s*\d+[a-z]?(\s*/\s*\d+[a-z]?)*|^\d+[a-z]?\b", " ", k)
        con = re.sub(r"\s+", " ", con).strip()
        if con and con in OKS: return "(i) kiệt/hẻm, có đường chính", con, 1.0
    # (ii) tên viết khác
    m = difflib.get_close_matches(k, OK, n=1, cutoff=0.90)
    if m: return "(ii) tên viết khác", m[0], difflib.SequenceMatcher(None, k, m[0]).ratio()
    if len(k.split()) >= 2:
        for o in OK:
            if len(o.split()) >= 2 and (f" {o} " in f" {k} " or f" {k} " in f" {o} "): return "(ii) tên viết khác", o, difflib.SequenceMatcher(None, k, o).ratio()
    # (iii) đường số / tên dự án
    if re.search(r"^(duong )?so \d+|^\d+[a-z]?$|\b(khu do thi|kdt|khu dan cu|kdc|du an|khu|lo|to)\b", k): return "(iii) đường số hoặc tên dự án", "", np.nan
    return "(iv) không có ứng viên", "", np.nan

dv = P.groupby("unit_id").agg(ten=("ten", "first"), ly_do=("ly_do", "first"), dist_m=("dist_m", "first"), n_tin=("id", "size"))
def nhom_lech(x):
    return "lech_xa 300 m – 1 km" if x <= 1000 else ("lech_xa 1 – 3 km" if x <= 3000 else "lech_xa > 3 km")
rows = []
for u, r in dv.iterrows():
    if r.ly_do == "lech_xa": rows.append((u, nhom_lech(r.dist_m), "", np.nan))
    elif r.ly_do == "khong_khop": c, ung, ra = phan_loai(r.ten); rows.append((u, c, ung, ra))
    else: rows.append((u, str(r.ly_do), "", np.nan))
C = pd.DataFrame(rows, columns=["unit_id", "nhom", "ung_vien", "ratio"]).set_index("unit_id").join(dv)
C["lech_chu_so"] = [(c.startswith("(ii)") and so(norm_key(t)) != so(v)) for c, t, v in zip(C.nhom, C.ten, C.ung_vien.fillna(""))]
T = C.groupby("nhom").agg(so_don_vi=("n_tin", "size"), so_tin=("n_tin", "sum"), lech_chu_so_don_vi=("lech_chu_so", "sum"),
                          lech_chu_so_tin=("n_tin", lambda s: int(s[C.loc[s.index, "lech_chu_so"]].sum()))).reset_index()
T["pct_tin_muc_phuong"] = 100 * T.so_tin / len(P)
T.to_csv(ROOT / "results/w4/tin_muc_phuong.csv", index=False, encoding="utf-8-sig")
say("\nTheo nhóm nguyên nhân (đơn vị, tin phần CV):")
for r in T.itertuples():
    say(f"  {r.nhom:35s} {r.so_don_vi:5,} đơn vị | {r.so_tin:5,} tin ({r.pct_tin_muc_phuong:4.1f}%)" + (f" | trong đó lệch chữ số với ứng viên: {r.lech_chu_so_don_vi} đơn vị, {r.lech_chu_so_tin} tin" if r.nhom.startswith("(ii)") else ""))
rng = np.random.default_rng(SEED)
for nh in sorted(C.nhom.unique()):
    g = C[C.nhom == nh]; vd = g.sample(min(5, len(g)), random_state=SEED)
    say(f"\n  Ví dụ {nh}:")
    for u, r in vd.iterrows():
        say(f"    '{r.ten}' ({u.split('|')[1]}, {r.n_tin} tin)" + (f" → '{r.ung_vien}' (ratio {r.ratio:.2f})" if r.ung_vien else "") + (f", cách phường {r.dist_m:.0f} m" if np.isfinite(r.dist_m) else ""))
chac = int(T[T.nhom.str.startswith("(i) ")].so_tin.sum())
ii_tot = int(T[T.nhom.str.startswith("(ii)")].so_tin.sum()); ii_lech = int(T[T.nhom.str.startswith("(ii)")].lech_chu_so_tin.sum())
gan = int(T[T.nhom == "lech_xa 300 m – 1 km"].so_tin.sum())
say(f"\nƯớc số tin có thể cứu (phần CV): chắc (i) {chac:,}; cần kiểm tay: (ii) {ii_tot:,} (trong đó {ii_lech:,} lệch chữ số, nhiều khả năng sai) + lech_xa 300 m – 1 km {gan:,}"
    f" → tối đa {chac + ii_tot + gan:,} tin ({(chac + ii_tot + gan) / len(P):.1%} số tin chỉ biết phường; {(chac + ii_tot + gan) / len(B):.1%} phần CV)")

# MdAPE của v7: tin chỉ biết phường so với tin biết đường
o = read_oof("results/w2/oof_p1/w4_2b_D_txt__fold_don_vi_s42.parquet").set_index("scope_row").loc[B.scope_row]
ape = 100 * np.abs(np.exp(o.pred.values - B.y.values) - 1)
def wmedian(v, w):
    o_ = np.argsort(v); v = v[o_]; w = w[:, o_]; c = np.cumsum(w, axis=1); half = c[:, -1:] / 2
    return v[np.argmax(c >= half, axis=1)]
cl = pd.factorize(cluster_p1(B, "don_vi"))[0]; Kc = cl.max() + 1
Wm = np.random.default_rng(SEED).multinomial(Kc, np.ones(Kc) / Kc, size=1000).astype(float)
mp = (B.muc == "phuong").values
for ten, m in [("chỉ biết phường", mp), ("biết đường", ~mp)]:
    bs = np.concatenate([wmedian(ape[m], Wm[s:s + 100][:, cl[m]]) for s in range(0, 1000, 100)])
    say(f"v7, tin {ten}: {int(m.sum()):,} tin, MdAPE {np.median(ape[m]):.2f}% [{np.percentile(bs, 2.5):.2f}; {np.percentile(bs, 97.5):.2f}]")
d_ = np.concatenate([wmedian(ape[mp], Wm[s:s + 100][:, cl[mp]]) - wmedian(ape[~mp], Wm[s:s + 100][:, cl[~mp]]) for s in range(0, 1000, 100)])
say(f"Hiệu MdAPE (phường − đường): {np.median(ape[mp]) - np.median(ape[~mp]):+.2f} điểm [{np.percentile(d_, 2.5):+.2f}; {np.percentile(d_, 97.5):+.2f}]")
LOG.close()

# geo_w phần B: hướng mặt tiền. B1 = hướng tự khai (cột Direction, chỉ tin có khai); B2 = hướng tính tự động từ OSM (mọi tin):
#   góc phương vị của véc-tơ từ tọa độ BĐS tới điểm gần nhất trên đường đi được bằng xe gần nhất (kể cả hẻm), chỉ tin cách đường đó ≤ 30 m.
#   4 cung 90°: Đông 45–135°, Nam 135–225°, Tây 225–315°, Bắc còn lại. Mốc là Đông. Số chính: Tây so với Đông; số phụ: Nam so với Bắc.
#   Phần B bỏ hướng tự khai khỏi biến kiểm soát. Đối chiếu B1–B2: tỉ lệ trùng cung + bảng chéo 4 × 4.
# Chạy: python src/geo/w1_huong.py → results/geo/w_B.csv, w_b_doi_chieu.csv, w_b_tom_tat.json, w_dt_huong.parquet
import sys, os, json, time
sys.path.insert(0, "src/geo")
import w_lib
import numpy as np, pandas as pd, shapely
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
from q_lib import GOC_DL, ghi_pq
from q_osm import utm

log = w_lib.Log("results/geo/w_log.txt")
t0 = time.time()
log(f"\n===== geo_w phần B (hướng mặt tiền) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
K = w_lib.Khung(log); b = K.b
CUNG = ["Đông", "Nam", "Tây", "Bắc"]
MAP4 = {"Đông": "Đông", "Tây": "Tây", "Nam": "Nam", "Bắc": "Bắc", "Đông Nam": "Nam", "Tây Nam": "Nam", "Đông Bắc": "Bắc", "Tây Bắc": "Bắc"}
TP4 = [dict(ma_so="tay_dong", so_sanh="Tây so với Đông", vai="chinh", w={"Tây": 1}),
       dict(ma_so="nam_bac", so_sanh="Nam so với Bắc", vai="phu", w={"Nam": 1, "Bắc": -1})]
ds = []

# ---------- B1: hướng tự khai ----------
co_khai = b.Direction.notna().values
la = set(b.Direction.dropna().unique()) - set(MAP4); assert not la, la
d4 = b.Direction.map(MAP4).values
log(f"B1: {int(co_khai.sum()):,}/{len(b):,} tin có khai hướng ({co_khai.mean():.1%}); 4 cung: {pd.Series(d4[co_khai]).value_counts().to_dict()}")
ds.append(K.chay("B", "B1_4cung", "Hướng tự khai, 4 cung", d4, TP4, hop_le=co_khai, bo_huong=True, moc="Đông"))
TP8 = [dict(ma_so=f"8h_{h}", so_sanh=f"{h} so với Đông", vai="tham_khao", w={h: 1}) for h in ["Đông Nam", "Nam", "Tây Nam", "Tây", "Tây Bắc", "Bắc", "Đông Bắc"]]
ds.append(K.chay("B", "B1_8huong", "Hướng tự khai, 8 hướng", b.Direction.values, TP8, hop_le=co_khai, bo_huong=True, moc="Đông"))

# ---------- B2: hướng tính từ OSM ----------
F_DT = "results/geo/w_dt_huong.parquet"
XE = ["motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "service", "road", "track",
      "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"]
NGUONG = 30.0
if os.path.exists(F_DT):
    T = pd.read_parquet(F_DT); log(f"B2: đã có {F_DT}, đọc lại")
else:
    P = shapely.points(b[["X", "Y"]].values); cay = shapely.STRtree(P)
    pf = pq.ParquetFile(GOC_DL + "osm/duong.parquet")
    giu, giu_hw, n_way = [], [], 0
    for i in range(pf.num_row_groups):
        t = pf.read_row_group(i, columns=["highway", "lat", "lon"])
        t = t.filter(pc.is_in(t["highway"], value_set=pa.array(XE, type=t["highway"].type))).combine_chunks()
        if t.num_rows == 0:
            continue
        la_ = t["lat"].chunk(0); lo_ = t["lon"].chunk(0)
        n = pc.list_value_length(la_).to_numpy()
        x, y = utm(lo_.flatten().to_numpy(), la_.flatten().to_numpy())
        g = shapely.linestrings(np.c_[x, y], indices=np.repeat(np.arange(len(n)), n))
        k = np.unique(cay.query(g, predicate="dwithin", distance=NGUONG + 10)[0])
        giu.append(g[k]); giu_hw.append(t["highway"].to_numpy(zero_copy_only=False)[k]); n_way += len(n)
        del t, g, x, y
    G_ = np.concatenate(giu); HW = np.concatenate(giu_hw)
    log(f"B2: {n_way:,} way đi được bằng xe ({len(XE)} loại highway; bỏ footway, path, pedestrian, steps, cycleway); "
        f"giữ {len(G_):,} way trong {NGUONG + 10:.0f} m quanh tin ({time.time() - t0:.0f} s)")
    (ip, ig), dist = shapely.STRtree(G_).query_nearest(P, max_distance=NGUONG, return_distance=True, all_matches=False)
    sl = shapely.get_coordinates(shapely.shortest_line(P[ip], G_[ig])).reshape(-1, 2, 2)
    dx = sl[:, 1, 0] - sl[:, 0, 0]; dy = sl[:, 1, 1] - sl[:, 0, 1]
    T = pd.DataFrame({"listing_id": b.listing_id.values, "kc_duong_m": np.nan, "goc": np.nan, "loai_duong": None})
    T.loc[ip, "kc_duong_m"] = dist; T.loc[ip, "goc"] = np.degrees(np.arctan2(dx, dy)) % 360; T.loc[ip, "loai_duong"] = HW[ig]
    T.loc[T.kc_duong_m <= 1e-6, "goc"] = np.nan          # tọa độ nằm đúng trên đường: không xác định được hướng
    ghi_pq(T, F_DT)
assert (T.listing_id.values == b.listing_id.values).all()
goc = T.goc.values
c2 = np.full(len(b), None, dtype=object)
ok2 = np.isfinite(goc)
c2[ok2] = np.select([(goc[ok2] >= 45) & (goc[ok2] < 135), (goc[ok2] >= 135) & (goc[ok2] < 225), (goc[ok2] >= 225) & (goc[ok2] < 315)], ["Đông", "Nam", "Tây"], "Bắc")
n_xa = int(T.kc_duong_m.isna().sum()); n_tren = int((T.kc_duong_m <= 1e-6).sum())
q = T.kc_duong_m[ok2].quantile([.1, .25, .5, .75, .9]).round(1).to_dict()
log(f"B2: loại {n_xa:,} tin cách đường đi được bằng xe gần nhất > {NGUONG:.0f} m, {n_tren:,} tin nằm đúng trên đường (không có hướng); còn {int(ok2.sum()):,} tin")
log(f"B2: khoảng cách tới đường (m), phân vị 10/25/50/75/90: {q}; tỉ lệ tin cách đường < 3 m: {(T.kc_duong_m[ok2] < 3).mean():.1%}")
log(f"B2: 4 cung: {pd.Series(c2[ok2]).value_counts().to_dict()}; loại đường gần nhất: {T.loai_duong[ok2].value_counts().head(6).to_dict()}")
ds.append(K.chay("B", "B2_4cung", "Hướng tính tự động từ bản đồ OSM, 4 cung", c2, TP4, hop_le=ok2, bo_huong=True, moc="Đông"))

# ---------- đối chiếu B1 với B2 ----------
m = co_khai & ok2
trung = float((d4[m] == c2[m]).mean())
X = pd.crosstab(pd.Categorical(d4[m], CUNG), pd.Categorical(c2[m], CUNG), dropna=False)
X.index.name = "tu_khai"; X.columns.name = "tinh_tu_OSM"
X.to_csv("results/geo/w_b_doi_chieu.csv", encoding="utf-8-sig")
nguoc = {"Đông": "Tây", "Tây": "Đông", "Nam": "Bắc", "Bắc": "Nam"}
tl_nguoc = float((pd.Series(d4[m]).map(nguoc).values == c2[m]).mean())
kc = T.kc_duong_m.values
theo_kc = {f"{a}–{z} m": (int((m & (kc >= a) & (kc < z)).sum()), round(float((d4[m & (kc >= a) & (kc < z)] == c2[m & (kc >= a) & (kc < z)]).mean()), 4))
           for a, z in [(0, 3), (3, 10), (10, 20), (20, 30.0001)]}
log(f"Đối chiếu B1–B2 trên {int(m.sum()):,} tin có khai hướng và có hướng tính từ OSM: trùng cung {trung:.1%} (mốc ngẫu nhiên 25%); "
    f"ngược cung (lệch 180°) {tl_nguoc:.1%}")
log("Bảng chéo (hàng: tự khai; cột: tính từ OSM):\n" + X.to_string())
log(f"Tỉ lệ trùng theo khoảng cách tới đường (số tin, tỉ lệ trùng): {theo_kc}")
tin_b2 = "dang_tin" if trung >= 0.40 else "khong_dang_tin"
log(f"→ Luật điểm 491: tỉ lệ trùng {'≥' if trung >= .4 else '<'} 40% → {'đọc cả B1 và B2' if trung >= .4 else 'B2 KHÔNG đáng tin, chỉ đọc B1'}")
json.dump(dict(n_co_khai=int(co_khai.sum()), n_b2=int(ok2.sum()), n_loai_xa_hon_30m=n_xa, n_nam_tren_duong=n_tren, n_doi_chieu=int(m.sum()),
               ti_le_trung=trung, ti_le_nguoc=tl_nguoc, b2=tin_b2, trung_theo_kc=theo_kc, kc_phan_vi=q,
               ti_le_duoi_3m=float((T.kc_duong_m[ok2] < 3).mean()), cung_b1=pd.Series(d4[co_khai]).value_counts().to_dict(),
               cung_b2=pd.Series(c2[ok2]).value_counts().to_dict()),
          open("results/geo/w_b_tom_tat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
w_lib.gop("B", ds, log)
log(f"Phần B xong ({time.time() - t0:.0f} s)")

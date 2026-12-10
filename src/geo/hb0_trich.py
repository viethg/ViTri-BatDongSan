# geo_hb bước 0: trích từ PBF Geofabrik vietnam-261128 (CHỈ ĐỌC) các way trong khung Đà Nẵng và TP. HCM cũ (+0,02°):
#   aeroway=runway|aerodrome; highway lớn (motorway..tertiary, _link) và highway=construction|proposed|proposal; railway (đang xây, quy hoạch, hiện có).
# Quan hệ aeroway=aerodrome: ghi id way thành viên (vòng ngoài) → lượt 2 chỉ lấy hình học các way đó (khi cần).
# Không dựng đa giác bằng area handler (tốn RAM). Chỉ mục nút trên đĩa (sparse_file_array). Giao việc docs/giao_viec/20261209_geo_hb.md.
# Chạy: python src/geo/hb0_trich.py → data/interim/geo_hb/hb0_way.parquet, log results/geo/hb0_log.txt
import sys, os, time, json
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, osmium, psutil
from ov_lib import Log, cho_ram

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
PBF = "data/external/osm_vin/vietnam-261128.osm.pbf"
OUT = "data/interim/geo_hb/"; os.makedirs(OUT, exist_ok=True)
log = Log("results/geo/hb0_log.txt")
BOX = {"dn": (107.88, 15.88, 108.38, 16.24), "hcm": (106.33, 10.35, 107.07, 11.18)}     # (W, S, E, N); HCM theo khung 269 phường cũ +0,02°
HW = {"motorway", "trunk", "primary", "secondary", "tertiary", "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link",
      "construction", "proposed", "proposal"}
RW = {"construction", "proposed", "rail", "subway", "light_rail", "monorail", "narrow_gauge"}
TAGS = ["highway", "railway", "aeroway", "construction", "proposed", "proposal", "name", "ref", "iata", "icao", "layer", "bridge", "tunnel"]


def tp_cua(lo, la):
    for k, (w, s, e, n) in BOX.items():
        if w <= lo <= e and s <= la <= n:
            return k
    return None


class H(osmium.SimpleHandler):
    def __init__(s, chi_id=None):
        super().__init__(); s.rows = []; s.rel = []; s.chi_id = chi_id

    def way(s, w):
        t = w.tags
        if s.chi_id is not None:
            if w.id not in s.chi_id:
                return
        else:
            ok = (t.get("aeroway") in ("runway", "aerodrome")) or (t.get("highway") in HW) or (t.get("railway") in RW)
            if not ok:
                return
        try:
            lo = [n.location.lon for n in w.nodes]; la = [n.location.lat for n in w.nodes]
        except osmium.InvalidLocationError:
            return
        k = None
        for i in range(0, len(lo), max(1, len(lo) // 5)):
            k = tp_cua(lo[i], la[i])
            if k:
                break
        if k is None and s.chi_id is None:
            return
        s.rows.append({"way_id": w.id, "tp": k, **{c: t.get(c) for c in TAGS}, "lon": lo, "lat": la, "kin": w.is_closed()})

    def relation(s, r):
        if s.chi_id is None and r.tags.get("aeroway") == "aerodrome":
            s.rel.append({"rel_id": r.id, "name": r.tags.get("name"), "iata": r.tags.get("iata"),
                          "ways": [m.ref for m in r.members if m.type == "w" and m.role in ("outer", "")]})


t0 = time.time()
log(f"\n===== hb0 trích PBF {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
cho_ram(log)
IDX = f"{OUT}nodes_{os.getpid()}.idx"
h = H(); h.apply_file(PBF, locations=True, idx=f"sparse_file_array,{IDX}")
W = pd.DataFrame(h.rows)
log(f"Lượt 1 xong ({time.time() - t0:.0f} s; RSS {psutil.Process().memory_info().rss / 2**30:.2f} GB): {len(W):,} way; "
    f"theo loại: aeroway {W.aeroway.value_counts().to_dict()}, highway {W.highway.value_counts().to_dict()}, railway {W.railway.value_counts().to_dict()}")
R = [r for r in h.rel]
log(f"Quan hệ aerodrome toàn quốc: {len(R)}; có IATA DAD/SGN: {[(r['rel_id'], r['iata'], len(r['ways'])) for r in R if r['iata'] in ('DAD', 'SGN')]}")
can = {m for r in R if r["iata"] in ("DAD", "SGN") for m in r["ways"]}
if can:
    h2 = H(chi_id=can); h2.apply_file(PBF, locations=True, idx=f"sparse_file_array,{IDX}")
    W2 = pd.DataFrame(h2.rows); W2["aeroway"] = "aerodrome_rel"
    W2["iata"] = W2.way_id.map({m: r["iata"] for r in R if r["iata"] in ("DAD", "SGN") for m in r["ways"]})
    log(f"Lượt 2 (way thành viên quan hệ sân bay): {len(W2)} way ({time.time() - t0:.0f} s)")
    W = pd.concat([W, W2], ignore_index=True)
try:
    os.remove(IDX)
except OSError:
    pass
W.to_parquet(OUT + "hb0_way.parquet.tmp"); os.replace(OUT + "hb0_way.parquet.tmp", OUT + "hb0_way.parquet")
json.dump({"pbf": PBF, "khung": BOX, "giay": round(time.time() - t0)}, open(OUT + "hb0_way.json", "w", encoding="utf-8"), ensure_ascii=False)
log(f"đã ghi {OUT}hb0_way.parquet ({len(W):,} way, {time.time() - t0:.0f} s)")

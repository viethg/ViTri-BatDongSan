# Vinhomes V7: tọa độ phân khu và tâm đại đô thị từ OSM đã tải (data/external/osm_vin/ten_ung_vien_*.json). Không dùng giá, không tra web.
# Mỗi mục: regex tên OSM (bỏ dấu không đổi; so chữ thường) → trung bình tâm các đối tượng khớp trong 5 km quanh gợi ý. Mức chắc:
#   "chắc": khớp polygon/điểm có đúng tên phân khu hoặc đại đô thị, các đối tượng cách nhau ≤ 1 km;
#   "tương đối": khớp qua điểm địa chỉ do người dùng OSM nhập, công viên/tiện ích mang tên phân khu, hoặc trải > 1 km;
#   "tâm đại đô thị": phân khu không khớp gì → tâm đại đô thị; "KHÔNG KHỚP": cần người dùng.
# Chạy: python src/vin/vin_toa_do.py → data/labels/vin/toa_do_phan_khu.csv, data/labels/vin/tam_dai_do_thi.csv, results/vin/log_vin_toa_do.txt
import json, re
import numpy as np, pandas as pd
LOG = open("results/vin/log_vin_toa_do.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
km = lambda a, b: float(np.hypot((a[0] - b[0]) * 111.0, (a[1] - b[1]) * 111.0 * np.cos(np.radians(a[0]))))
E = []
for v in ["hn", "hcm"]:
    for e in json.load(open(f"data/external/osm_vin/ten_ung_vien_{v}.json", encoding="utf-8"))["elements"]:
        t = e.get("tags", {}); c = e.get("center") or {"lat": e.get("lat"), "lon": e.get("lon")}
        if c["lat"] is None: continue
        E.append(dict(osm=f"{e['type']}/{e['id']}", ten=t.get("name") or t.get("name:en") or "", la=c["lat"], lo=c["lon"],
                      loai=t.get("building") or t.get("landuse") or t.get("place") or t.get("leisure") or t.get("amenity") or "(điểm địa chỉ)"))
E = pd.DataFrame(E)

# (đại đô thị, phân khu hoặc None = tâm đại đô thị, regex tên OSM, loại khớp mặc định, gợi ý vị trí (lat, lon) chỉ để lọc 5 km)
HN, HCM = (21.0, 105.85), (10.8, 106.75)
MUC = [
    ("Vinhomes Ocean Park", None, r"^vinhomes ocean park$", "chắc", (20.99, 105.95)),
    ("Vinhomes Ocean Park", "The Zurich", r"^the zurich zr\d", "chắc", (20.99, 105.95)),
    ("Vinhomes Ocean Park", "The Sapphire 1", r"^sapphire 1 vinhomes ocean park$", "chắc", (20.99, 105.95)),
    ("Vinhomes Ocean Park", "The Sapphire 2", r"^sapphire 2 vinhomes ocean park$", "chắc", (20.99, 105.95)),
    ("Vinhomes Ocean Park", "The Beverly", r"^the beverly be\d", "chắc", (20.99, 105.95)),
    ("Vinhomes Ocean Park", "The Pavilion", r"^the pavilion vinhomes ocean park$", "chắc", (20.99, 105.95)),
    ("Vinhomes Ocean Park 2", None, r"^the empire vinhomes ocean park 2$", "chắc", (20.94, 105.98)),
    ("Vinhomes Ocean Park 2", "Chà Là", r"^công viên chà là", "tương đối", (20.94, 105.98)),
    ("Vinhomes Ocean Park 2", "Mega Complex", r"^mega complex$", "tương đối", (20.94, 105.98)),
    ("Vinhomes Ocean Park 3", None, r"^vinhomes ocean park 3$", "chắc", (20.96, 105.97)),
    ("Vinhomes Smart City", None, r"^vinhomes smart city$", "chắc", (21.0, 105.74)),
    ("Vinhomes Smart City", "The Canopy Residences", r"^the canopy residences$", "chắc", (21.0, 105.74)),
    ("Vinhomes Smart City", "The Victoria", r"^the victoria$", "chắc", (21.0, 105.74)),
    ("Vinhomes Smart City", "The Sakura", r"^sakura park$|the sakura$", "tương đối", (21.0, 105.74)),
    ("Vinhomes Smart City", "The Tonkin", r"^tonkin's park$|tonkin2 vinhomes smart city", "tương đối", (21.0, 105.74)),
    ("Vinhomes Smart City", "The Sapphire 2", None, "", (21.0, 105.74)),
    ("Vinhomes Smart City", "The Sapphire 3", None, "", (21.0, 105.74)),
    ("Vinhomes Smart City", "The Sapphire (không số)", None, "", (21.0, 105.74)),
    ("Vinhomes Smart City", "The Miami", None, "", (21.0, 105.74)),
    ("Vinhomes Times City", None, r"^vinhomes times city$", "chắc", (20.995, 105.868)),
    ("Vinhomes Times City", "Park Hill", r"^vinhomes times city - park hill", "chắc", (20.995, 105.868)),
    ("Vinhomes Global Gate (Cổ Loa)", None, r"^global gate$", "chắc", (21.089, 105.865), 1.0),
    ("Vinhomes Global Gate (Cổ Loa)", "The Cosmopolitan", r"^the cosmopolitan", "tương đối", (21.09, 105.87)),
    ("Vinhomes Riverside", None, r"^vinhomes riverside$", "chắc", (21.047, 105.913)),
    ("Vinhomes Riverside", "Symphony", r"^vinhomes symphony$", "chắc", (21.047, 105.913)),
    ("Vinhomes Gardenia", None, r"^vinhomes gardenia$", "chắc", (21.036, 105.761)),
    ("Vinhomes Skylake", None, r"^vinhomes skylake$", "chắc", (21.02, 105.782)),
    ("Vinhomes West Point", None, r"^vinhomes west point$", "chắc", (21.012, 105.785)),
    ("Vinhomes Metropolis", None, r"^vinhomes metropolis$", "chắc", (21.031, 105.815)),
    ("Vinhomes Green Bay", None, r"^vinhomes green bay$", "chắc", (21.0, 105.787)),
    ("Vinhomes Nguyễn Chí Thanh", None, r"^vinhomes nguyễn chí thanh$", "chắc", (21.024, 105.809)),
    ("Vinhomes Royal City", None, r"^vinhomes royal city$", "chắc", (21.003, 105.815)),
    ("Vinhomes Thăng Long", None, r"^vinhomes thăng long$", "chắc", (20.998, 105.72)),
    ("Vinhomes Green Villas", None, r"^vinhomes green villas$", "chắc", (21.0, 105.76)),
    ("Vinhomes Wonder City", None, r"^vinhomes wonder city$", "chắc", (21.098, 105.713)),
    ("Vinhomes Galaxy", None, None, "", HN),
    ("Vinhomes Sky Park", None, None, "", HN),
    ("Vinhomes Grand Park", None, r"^vinhomes grand park$", "chắc", (10.84, 106.84)),
    ("Vinhomes Grand Park", "The Rainbow", r"phân khu rainbow", "chắc", (10.84, 106.84)),
    ("Vinhomes Grand Park", "The Origami", r"khu origami", "tương đối", (10.84, 106.84)),
    ("Vinhomes Grand Park", "The Beverly", r"^beverly$", "chắc", (10.84, 106.84)),
    ("Vinhomes Grand Park", "The Beverly Solari", r"beverly solar", "tương đối", (10.84, 106.84)),
    ("Vinhomes Grand Park", "The Opus One", r"^the opus one$", "chắc", (10.84, 106.84)),
    ("Vinhomes Grand Park", "Glory Heights", None, "", (10.84, 106.84)),
    ("Vinhomes Central Park", None, r"^vinhomes central park$", "chắc", (10.794, 106.722)),
    ("Vinhomes Central Park", "The Landmark", r"landmark 81", "tương đối", (10.794, 106.722)),
    ("Vinhomes Golden River", None, r"^vinhomes golden river ba son$", "chắc", (10.786, 106.711)),
    ("Vinhomes Golden River", "The Aqua", r"^aqua [1-4]$", "chắc", (10.786, 106.711)),
    ("Vinhomes Green Paradise", None, r"vinhomes green paradise", "tương đối", (10.39, 106.92)),
]
S = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["phan_khu", "dai_do_thi", "tap", "tinh"])
can = S.groupby(["dai_do_thi", "phan_khu"]).size().rename("n").reset_index()
rows, tam = [], {}
for it in MUC:
    d, p, rx, muc, goi = it[:5]; bk = it[5] if len(it) > 5 else 5.0       # bán kính lọc (km); Global Gate: 1 km quanh polygon suburb (tên trùng ga metro quy hoạch, điểm khác)
    if rx is None: continue
    m = E.ten.str.lower().str.contains(rx, regex=True) & np.array([km((a, b), goi) <= bk for a, b in zip(E.la, E.lo)])
    M = E[m]
    if not len(M): say(f"  KHÔNG KHỚP: {d} | {p} ({rx})"); continue
    pts = M[["la", "lo"]].values; trai = max(km(a, b) for a in pts for b in pts) if len(pts) > 1 else 0.0
    muc2 = muc if trai <= 1.0 else "tương đối"
    if muc == "chắc" and (M.loai == "(điểm địa chỉ)").all(): muc2 = "tương đối"
    v = dict(dai_do_thi=d, phan_khu=(f"{d} | {p}" if p else None), vi_do=round(pts[:, 0].mean(), 6), kinh_do=round(pts[:, 1].mean(), 6), muc=muc2,
             trai_km=round(trai, 2), n_doi_tuong=len(M), doi_tuong_osm="; ".join(f"{r.ten} [{r.loai}, {r.osm}]" for r in M.head(6).itertuples()))
    if p is None: tam[d] = v
    else: rows.append(v)
out = []
for r in can.itertuples():
    pk = r.phan_khu; d = r.dai_do_thi
    hit = next((v for v in rows if v["phan_khu"] == pk), None)
    if hit is None and pk == d and d in tam: hit = dict(tam[d], phan_khu=pk)                     # đứng riêng: tâm = chính nó
    if hit is None:
        if d in tam:
            t = tam[d]; hit = dict(t, phan_khu=pk, muc=("tâm đại đô thị" if not pk.endswith("(chưa rõ phân khu)") else "tâm đại đô thị (nhóm chưa rõ)"),
                                   doi_tuong_osm="tâm đại đô thị: " + t["doi_tuong_osm"])
        else:
            hit = dict(dai_do_thi=d, phan_khu=pk, vi_do=np.nan, kinh_do=np.nan, muc="KHÔNG KHỚP: cần người dùng", trai_km=np.nan, n_doi_tuong=0, doi_tuong_osm="")
    out.append({**hit, "so_tin": r.n})
T = pd.DataFrame(out)
BD = pd.read_csv("data/labels/vin/ban_do_ten.csv", encoding="utf-8-sig")
ma_pk = dict(zip(BD.phan_khu, BD.ma_phan_khu)); ma_dt = dict(zip(BD.dai_do_thi, BD.ma_dai_do_thi))
ma_pk.setdefault("Vinhomes Royal City", "PK_RC"); ma_dt.setdefault("Vinhomes Royal City", "ĐT_RC")
T.insert(0, "ma_phan_khu", T.phan_khu.map(ma_pk)); T.insert(1, "ma_dai_do_thi", T.dai_do_thi.map(lambda x: ma_dt.get(x, ma_dt.get("Vinhomes Wonder Park") if x == "Vinhomes Wonder City" else None)))
T["can_duyet"] = np.where(T.muc.isin(["chắc", "tâm đại đô thị (nhóm chưa rõ)"]), "", "CÓ"); T["duyet"] = ""
T = T.sort_values(["dai_do_thi", "so_tin"], ascending=[True, False])
T.to_csv("data/labels/vin/toa_do_phan_khu.csv", index=False, encoding="utf-8-sig")
TD = pd.DataFrame([dict(ma_dai_do_thi=T.ma_dai_do_thi[T.dai_do_thi == d].iloc[0], dai_do_thi=d, vi_do=v["vi_do"], kinh_do=v["kinh_do"], muc=v["muc"]) for d, v in tam.items()])
TD.to_csv("data/labels/vin/tam_dai_do_thi.csv", index=False, encoding="utf-8-sig")
say(f"Bảng tọa độ: {len(T)} phân khu (gồm nhóm chưa rõ), {T.so_tin.sum():,} tin")
say("  Theo mức: " + "; ".join(f"{k} {v} phân khu ({T.so_tin[T.muc == k].sum():,} tin)" for k, v in T.muc.value_counts().items()))
say(f"  Tâm đại đô thị: {len(TD)} / {S.dai_do_thi.nunique()}; thiếu: {sorted(set(S.dai_do_thi) - set(TD.dai_do_thi))}")
say("\n" + T[["ma_phan_khu", "phan_khu", "muc", "vi_do", "kinh_do", "trai_km", "so_tin", "doi_tuong_osm"]].to_string(index=False, max_colwidth=90))
LOG.close()

# Vinhomes V6: tải OSM qua Overpass (S7; nhật ký V6). Ưu tiên thấp, nghỉ giữa truy vấn; lưu data/external/osm_vin/ (không vào git).
#   python src/vin/vin_osm_tai.py ten   → ten_ung_vien.json (đối tượng có tên khớp tên đại đô thị/phân khu)
#   python src/vin/vin_osm_tai.py moc   → moc.json (trung tâm, sân bay), metro.json (ga đường sắt đô thị)
#   python src/vin/vin_osm_tai.py lop   → lop_<ma_dt>_<lớp>.json quanh tâm mỗi đại đô thị (đọc data/labels/vin/toa_do_phan_khu.csv)
#   python src/vin/vin_osm_tai.py hcm   → hcm_named_highways.json, hcm_pois.json (toàn khung TP. HCM; để phiên khác dùng lại)
# Log: results/vin/log_vin_osm_tai.txt (ghi thêm): URL, truy vấn, thời điểm, số phần tử, dung lượng, md5.
import ctypes, hashlib, json, sys, time
from pathlib import Path
import requests
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
URL = "https://overpass-api.de/api/interpreter"
URLS = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter", URL, "https://overpass.private.coffee/api/interpreter"]   # luân phiên khi máy chủ quá tải (sửa 29/11 sau HTTP 504)
OUT = Path("data/external/osm_vin"); OUT.mkdir(parents=True, exist_ok=True)
LOG = open("results/vin/log_vin_osm_tai.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
HEAD = {"User-Agent": "research-script/1.0 (real-estate price study)"}
BB = {"hn": (20.85, 105.60, 21.20, 106.05), "hcm": (10.30, 106.55, 10.95, 107.05)}    # (nam, tây, bắc, đông): Hà Nội + Văn Giang (Hưng Yên); TP. HCM + Cần Giờ

def goi(q, ten, lan=9):
    f = OUT / ten
    if f.exists():
        say(f"  bỏ qua (đã có) {ten}"); return json.load(open(f, encoding="utf-8"))
    for k in range(lan):
        t0 = time.time()
        try:
            u = URLS[k % len(URLS)]
            r = requests.post(u, data={"data": q}, headers=HEAD, timeout=900)
            if r.status_code == 200 and r.content.lstrip().startswith(b"{"):
                d = r.json()
                if "remark" in d and "error" in d["remark"].lower(): raise RuntimeError(d["remark"][:200])
                f.write_bytes(r.content)
                say(f"  {time.strftime('%Y-%m-%d %H:%M:%S')} {ten} [{u}]: {len(d['elements']):,} phần tử, {len(r.content) / 1e6:.1f} MB, {time.time() - t0:.0f} s, md5 {hashlib.md5(r.content).hexdigest()}")
                say(f"    truy vấn: {' '.join(q.split())[:600]}")
                time.sleep(8); return d
            say(f"  {ten}: HTTP {r.status_code} (lần {k + 1}, {u}): {r.text[:80]!r}")
        except Exception as e:
            say(f"  {ten}: lỗi (lần {k + 1}): {e}")
        time.sleep(min(300, 45 * (k + 1)))
    raise SystemExit(f"không tải được {ten}")

CHE_DO = sys.argv[1]
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | vin_osm_tai.py {CHE_DO} | {URL} =====")
bb = lambda v: f"({v[0]},{v[1]},{v[2]},{v[3]})"
if CHE_DO == "ten":
    RX = ("Vinhomes|Vincom|Royal City|Times City|Park Hill|Zurich|Sapphire|Pavilion|Beverly|Origami|Rainbow|Glory Heights|Opus One|Landmark 81|Miami|"
          "Victoria|Canopy|Tonkin|Sakura|Cosmopolitan|Symphony|Gardenia|Skylake|Sky Lake|West Point|Metropolis|Green Bay|Galaxy|Green Paradise|Wonder|"
          "Golden River|Aqua|Central Park|Grand Park|Smart City|Ocean Park|Global Gate|Green Villas|Sky Park|Mega Complex|Chà Là|Masteri")
    for vung, v in BB.items():
        q = f"""[out:json][timeout:600];
(nwr["name"~"{RX}",i][!"highway"]{bb(v)}; nwr["name:en"~"{RX}",i][!"highway"]{bb(v)}; nwr["alt_name"~"{RX}",i][!"highway"]{bb(v)};);
out center tags;"""
        goi(q, f"ten_ung_vien_{vung}.json")
elif CHE_DO == "moc":
    q = f"""[out:json][timeout:300];
(nwr["name"~"^(Hồ Hoàn Kiếm|Hồ Gươm|Chợ Bến Thành)$",i]; nwr["aeroway"="aerodrome"]["iata"~"^(HAN|SGN)$"];);
out center tags;"""
    goi(q, "moc.json")
    parts = []
    for vung, v in BB.items():
        parts.append(f'nwr["railway"~"^(station|halt)$"]["station"~"^(subway|light_rail|monorail)$"]{bb(v)}; nwr["railway"~"^(station|halt)$"]["subway"="yes"]{bb(v)}; '
                     f'nwr["railway"~"^(station|halt)$"]["light_rail"="yes"]{bb(v)};')
    goi("[out:json][timeout:300];\n(" + " ".join(parts) + ");\nout center tags;", "metro.json")
elif CHE_DO == "lop":
    import pandas as pd
    T = pd.read_csv("data/labels/vin/tam_dai_do_thi.csv", encoding="utf-8-sig")
    for r in T.itertuples():
        # bán kính (sửa 29/11 sau HTTP 502/504 với 6 km): POI 2,5 km; đất, đường 2 km; công trình 1,5 km; nước 6 km. Đủ cho đếm 500 m/1 km quanh điểm phân khu
        # (phân khu cách tâm đại đô thị ≤ khoảng 1,5 km); khoảng cách tới điểm gần nhất bị chặn khi > khoảng 1–2 km (ghi giới hạn).
        c = f"{r.vi_do:.6f},{r.kinh_do:.6f}"; a6, a25, a2, a15 = (f"(around:{d},{c})" for d in (6000, 2500, 2000, 1500))
        L = {"pois": f'(nwr["amenity"]{a25}; nwr["shop"]{a25}; nwr["tourism"]{a25}; nwr["leisure"]{a25};);\nout center tags;',
             "water": f'(way["natural"="coastline"]{a6}; way["waterway"~"^(river|canal)$"]{a6}; way["natural"="water"]{a6};);\nout geom;',
             "landuse": f'(way["landuse"]{a2};);\nout geom;',
             "highways": f'(way["highway"]["name"]{a2};);\nout geom;',
             "buildings": f'(way["building"]{a15};);\nout geom;'}
        for lop, body in L.items():
            goi("[out:json][timeout:900][maxsize:1073741824];\n" + body, f"lop_{r.ma_dai_do_thi}_{lop}.json")
elif CHE_DO == "hcm":
    v = BB["hcm"]
    goi(f'[out:json][timeout:900][maxsize:2147483648];\n(way["highway"]["name"]{bb(v)};);\nout geom;', "hcm_named_highways.json")
    goi(f'[out:json][timeout:900][maxsize:2147483648];\n(nwr["amenity"]{bb(v)}; nwr["shop"]{bb(v)}; nwr["tourism"]{bb(v)}; nwr["leisure"]{bb(v)};);\nout center tags;', "hcm_pois.json")
LOG.close()

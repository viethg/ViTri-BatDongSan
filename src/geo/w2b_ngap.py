# geo_w phần A, phần thêm (SỐ PHỤ, chỉ làm vì tìm được nguồn trong hạn 20 phút): vùng nước do vệ tinh ghi nhận khi lũ, UNOSAT trên HDX
#   (data.humdata.org, qua API CKAN, không đăng nhập). Chỉ lấy các bộ phủ vùng có tin của bộ thứ hai: khu vực TP. HCM (2017), đồng bằng sông Hồng
#   (09/2024), miền Bắc (08/2025), Bắc Giang – Hải Dương (09/2024). Cờ: tọa độ BĐS nằm trong hoặc cách vùng nước đã ghi nhận ≤ 50 m.
#   Giới hạn: ảnh ra-đa gần như không thấy nước ngập giữa khu nhà dày; mỗi bộ chỉ là một đợt lũ, một ngày chụp; có thể lẫn mặt nước thường xuyên.
# Chạy: python src/geo/w2b_ngap.py → data/external/geo_w/ngap/, results/geo/w_dt_ngap.parquet, w_A2.csv, w_a2_tom_tat.json
import sys, os, json, time, glob, zipfile, urllib.request, urllib.parse
sys.path.insert(0, "src/geo")
import w_lib
import numpy as np, pandas as pd, shapely, geopandas as gpd
from q_lib import ghi_pq, UTM

log = w_lib.Log("results/geo/w_log.txt")
t0 = time.time()
log(f"\n===== geo_w phần A (thêm): vùng nước vệ tinh ghi nhận khi lũ, UNOSAT/HDX {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
OUT = "data/external/geo_w/ngap/"; os.makedirs(OUT, exist_ok=True)
NG = OUT + "nguon.json"
TIM = ["Satellite Detected Surface Waters Extent in Ho Chi Minh City Area", "Satellite detected water extents in Red River Delta",
       "Satellite detected water extents in north Viet Nam", "Satellite detected water extents in Bac Giang and Hai Duong"]
UA = {"User-Agent": "python-urllib"}


def api(duong, **k):
    u = f"https://data.humdata.org/api/3/action/{duong}?" + urllib.parse.urlencode(k)
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90))["result"]


ng = json.load(open(NG, encoding="utf-8")) if os.path.exists(NG) else {"nguon": "UNOSAT trên HDX (data.humdata.org)", "bo": {}}
if not ng.get("xong"):
    for q in TIM:
        for p in api("package_search", q=f'title:"{q}"', rows=10, fq="organization:unosat")["results"]:
            if not p["title"].lower().startswith(q.lower()) or p["name"] in ng["bo"]:
                continue
            shp = [r for r in p["resources"] if (r.get("format") or "").upper() == "SHP"]
            if not shp or (shp[0].get("size") or 0) > 150e6:
                continue
            d = OUT + p["name"][:60] + "/"; os.makedirs(d, exist_ok=True)
            url = shp[0].get("download_url") or shp[0]["url"]
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r, open(d + "du_lieu.zip", "wb") as g:
                while True:
                    buf = r.read(1 << 20)
                    if not buf:
                        break
                    g.write(buf)
            with zipfile.ZipFile(d + "du_lieu.zip") as z:
                z.extractall(d)
            ng["bo"][p["name"]] = {"tieu_de": p["title"], "ngay_du_lieu": p.get("dataset_date"), "giay_phep": p.get("license_title"), "url": url,
                                  "byte": os.path.getsize(d + "du_lieu.zip"), "thu_muc": d, "luc_tai": time.strftime("%Y-%m-%d %H:%M:%S")}
            json.dump(ng, open(NG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            log(f"  tải {p['title'][:90]}: {ng['bo'][p['name']]['byte'] / 2**20:.1f} MB; giấy phép: {p.get('license_title')}")
    ng["xong"] = True; ng["tong_byte"] = int(sum(v["byte"] for v in ng["bo"].values()))
    json.dump(ng, open(NG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log(f"{len(ng['bo'])} bộ UNOSAT, tổng {ng['tong_byte'] / 2**20:.0f} MB")

K = w_lib.Khung(log); b = K.b
P = shapely.points(b[["X", "Y"]].values)
co = np.zeros(len(b), bool); lop = []
F_DT = "results/geo/w_dt_ngap.parquet"
DA_CO = os.path.exists(F_DT) and os.path.exists("results/geo/w_a2_tom_tat.json")     # lần chạy trước đã tính cờ (bị cắt ở hạn 20 phút khi đang hồi quy)
if DA_CO:
    T = pd.read_parquet(F_DT); assert (T.listing_id.values == b.listing_id.values).all()
    co = T.nuoc_lu_50m.values > 0; lop = json.load(open("results/geo/w_a2_tom_tat.json", encoding="utf-8"))["lop"]
    log(f"Đã có {F_DT}, đọc lại cờ (không đọc lại shapefile)")
for ten, v in ([] if DA_CO else ng["bo"].items()):
    for f in sorted(glob.glob(v["thu_muc"] + "**/*.shp", recursive=True)):
        t = os.path.basename(f).lower()
        g = gpd.read_file(f)
        la_nuoc = (("water" in t or "flood" in t) and not any(k in t for k in ("aoi", "footprint", "imageextent", "analysis", "cloud", "extentofanalysis"))
                   and len(g) > 0 and g.geom_type.isin(["Polygon", "MultiPolygon"]).all())
        r = {"bo": ten[:50], "lop": os.path.basename(f), "n": len(g), "dung": bool(la_nuoc)}
        if la_nuoc:
            geo = shapely.make_valid(g.to_crs(UTM).geometry.values)
            hit = np.unique(shapely.STRtree(geo).query(P, predicate="dwithin", distance=50)[0])
            r |= {"km2": round(float(shapely.area(geo).sum() / 1e6), 1), "n_tin_trong_50m": int(len(hit))}
            co[hit] = True
        lop.append(r); log(f"  lớp {r}")
ghi_pq(pd.DataFrame({"listing_id": b.listing_id.values, "nuoc_lu_50m": co.astype(float)}), "results/geo/w_dt_ngap.parquet")
log(f"Tin nằm trong hoặc cách vùng nước vệ tinh ghi nhận khi lũ ≤ 50 m: {int(co.sum()):,} ({co.mean():.2%}); "
    f"TP. HCM cũ {int((co & K.hcm).sum()):,}, ngoài {int((co & ~K.hcm).sum()):,}")
json.dump({"lop": lop, "n_tin_co": int(co.sum())}, open("results/geo/w_a2_tom_tat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
R = K.chay("A", "A_ngap", "Trong hoặc cách vùng nước vệ tinh ghi nhận khi lũ ≤ 50 m (UNOSAT)", co.astype(float),
           [dict(ma_so="nuoc_lu_50", so_sanh="có so với không", vai="phu", w={"x": 1})])
w_lib.gop("A2", [R], log)
log(f"Phần A (thêm) xong ({time.time() - t0:.0f} s)")

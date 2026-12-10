# T9, bước 1: kiểm kê bộ ảnh 0,6 m (được cung cấp, dùng cục bộ). Chỉ đọc; không học mô hình; không ghi ảnh hay ô ảnh ra ngoài.
# Thống kê in ra chỉ trên phần CV (decision_log điểm 142).
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t9_kiem_ke.py
import os, sys, math, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd
from PIL import Image
from eval_lib import git_commit, ROOT

DIR = "D:/Download/anh-ve-tinh-da-nang"
OUT = ROOT / "results/w3"
LOG = open(OUT / "log_t9_kiem_ke.txt", "a", encoding="utf-8")


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T9 kiểm kê | commit {git_commit()} =====")
m = pd.read_parquet(f"{DIR}/tiles_manifest.parquet")
files = set(os.listdir(f"{DIR}/tiles_z18"))
say(f"Manifest: {len(m):,} dòng; tên file trùng {int(m.file_name.duplicated().sum())}; mức thu phóng {sorted(m.z.unique())}")
say(f"File thực có: {len(files):,}; có trong manifest {len(files & set(m.file_name)):,}; ngoài manifest {len(files - set(m.file_name))}; "
    f"dòng manifest thiếu file {len(set(m.file_name) - files)}")
assert (m.file_name == "18_" + m.x.astype(str) + "_" + m.y.astype(str) + ".jpg").all()

# ---------- tọa độ: tâm ô trong manifest so với tâm tính từ chỉ số ô (z18, Web Mercator) ----------
n = 2 ** 18
lon_c = (m.x + 0.5) / n * 360 - 180
lat_c = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (m.y + 0.5) / n))))
lon0, lon1 = m.x / n * 360 - 180, (m.x + 1) / n * 360 - 180
lat1 = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * m.y / n))))
lat0 = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (m.y + 1) / n))))
mpd = 111320.0
d_tam = np.hypot((m.center_lon - lon_c) * mpd * np.cos(np.radians(lat_c)), (m.center_lat - lat_c) * mpd)
d_khung = np.max(np.abs(np.c_[m.min_lon - lon0, m.max_lon - lon1, m.min_lat - lat0, m.max_lat - lat1]), axis=1) * mpd
say(f"Tâm ô (manifest so với tính từ chỉ số ô): sai lệch lớn nhất {d_tam.max():.3f} m, trung vị {np.median(d_tam):.3f} m")
say(f"Khung ô (manifest so với tính từ chỉ số ô): sai lệch lớn nhất {d_khung.max():.3f} m")
# tâm tính từ trung điểm khung lon/lat của chính manifest (để biết manifest dùng tâm hình học theo độ hay theo Mercator)
d_tb = np.hypot((m.center_lon - (m.min_lon + m.max_lon) / 2) * mpd * np.cos(np.radians(lat_c)), (m.center_lat - (m.min_lat + m.max_lat) / 2) * mpd)
say(f"Tâm ô trong manifest so với trung điểm khung của chính manifest: sai lệch lớn nhất {d_tb.max():.3f} m")

# ---------- mở từng file (giải mã thu nhỏ 1/8 để nhanh): hỏng, kích thước, ô trắng/đen toàn phần ----------
t0 = time.time()
rows = []
for k, f in enumerate(sorted(files)):
    p = f"{DIR}/tiles_z18/{f}"
    try:
        with Image.open(p) as im:
            fmt, size, mode = im.format, im.size, im.mode
            im.draft("RGB", (size[0] // 8, size[1] // 8))
            a = np.asarray(im.convert("RGB"))
        lo, hi, sd = int(a.min()), int(a.max()), float(a.std())
        rows.append((f, True, fmt, size, mode, lo, hi, sd, os.path.getsize(p)))
    except Exception as e:
        rows.append((f, False, None, None, None, None, None, None, os.path.getsize(p)))
    if (k + 1) % 20000 == 0:
        say(f"  đã mở {k + 1:,} file ({time.time() - t0:.0f} giây)")
F = pd.DataFrame(rows, columns=["file_name", "mo_duoc", "dinh_dang", "kich_thuoc", "che_do", "min", "max", "do_lech", "bytes"])
ok = F.mo_duoc
F["trang"] = ok & (F["min"] >= 250)
F["den"] = ok & (F["max"] <= 5)
F["phang"] = ok & (F.do_lech < 1.0)            # một màu gần như đồng nhất (kể cả màu khác trắng/đen)
say(f"Mở {len(F):,} file trong {time.time() - t0:.0f} giây: không mở được {int((~ok).sum())}; định dạng {F.dinh_dang.value_counts().to_dict()}; "
    f"kích thước {F.kich_thuoc.astype(str).value_counts().to_dict()}; chế độ màu {F.che_do.value_counts().to_dict()}")
say(f"Ô trắng toàn phần (mọi điểm ảnh ≥ 250): {int(F.trang.sum())}; ô đen toàn phần (≤ 5): {int(F.den.sum())}; "
    f"ô gần như một màu (độ lệch chuẩn < 1): {int(F.phang.sum())}")
say(f"Dung lượng: {F.bytes.sum() / 1e9:.2f} GB; mỗi file {F.bytes.min() / 1024:.1f}–{F.bytes.max() / 1024:.1f} KB, trung vị {F.bytes.median() / 1024:.1f} KB")
with Image.open(f"{DIR}/tiles_z18/{sorted(files)[0]}") as im:
    ex = im.getexif(); info = {k: v for k, v in im.info.items() if k not in ("icc_profile",)}
say(f"Thông tin ngày chụp: EXIF {len(ex)} thẻ; info JPEG {list(info.keys())}; cột manifest {list(m.columns)} (không có cột ngày)")
F.loc[~ok | F.trang | F.den | F.phang, ["file_name", "mo_duoc", "min", "max", "do_lech"]].to_csv(OUT / "t9_o_loi.csv", index=False, encoding="utf-8-sig")
tot = set(F.file_name[ok & ~F.trang & ~F.den & ~F.phang])
m["dung_duoc"] = m.file_name.isin(tot)

# ---------- độ phủ: điểm lấy mẫu, đơn vị phần CV, tin phần CV ----------
pts = gpd.read_file("data/interim/unit_points_p1.gpkg").to_crs(4326)
lon, la = pts.geometry.x.values, pts.geometry.y.values
tx = np.floor((lon + 180) / 360 * n).astype(int)
ty = np.floor((1 - np.log(np.tan(np.radians(la)) + 1 / np.cos(np.radians(la))) / math.pi) / 2 * n).astype(int)
co = set(zip(m.x[m.dung_duoc], m.y[m.dung_duoc]))
cov = {r: np.array([all((a + dx, b + dy) in co for dx in range(-r, r + 1) for dy in range(-r, r + 1)) for a, b in zip(tx, ty)]) for r in (0, 1, 2, 3)}
khoa = set(pd.read_csv("W2/eval/lockbox_ids.csv").scope_row)
g = pd.read_parquet("results/w2/groups_p1.parquet")[["scope_row", "unit_cv"]]
loc = pd.read_parquet("data/interim/listing_location_p1.parquet")[["scope_row", "unit_id", "phuong", "muc_vi_tri"]].merge(g, on="scope_row")
cv = loc[~loc.scope_row.isin(khoa)]
cvu = set(cv.unit_cv)
pcv = pts.unit_id.isin(cvu).values
say(f"Tổng số điểm lấy mẫu: {len(pts):,} (đủ toàn bộ; mọi thống kê dưới đây chỉ trên phần CV)")
units = gpd.read_file("data/interim/units_geom_p1.gpkg")[["unit_id", "ward"]]
for r, ten in [(0, "ô chứa điểm"), (1, "3×3 ô quanh điểm (khoảng 440 m)"), (2, "5×5 ô (khoảng 730 m)"), (3, "7×7 ô (khoảng 1,03 km)")]:
    c = cov[r]
    u_any = pd.Series(c[pcv]).groupby(pts.unit_id.values[pcv]).any()
    u_all = pd.Series(c[pcv]).groupby(pts.unit_id.values[pcv]).all()
    dp = cv[cv.muc_vi_tri == "duong_phuong"]
    tin_dp = dp.unit_id.map(u_any).fillna(False)
    ward_ok = set(units.set_index("unit_id").loc[u_any.index[u_any.values], "ward"])
    p_ = cv[cv.muc_vi_tri == "phuong"]
    tin_p = p_.phuong.isin(ward_ok)
    say(f"Độ phủ, {ten}: điểm phần CV {int(c[pcv].sum()):,}/{int(pcv.sum()):,}; đơn vị phần CV có ≥ 1 điểm {int(u_any.sum()):,}/{len(u_any):,}, "
        f"mọi điểm {int(u_all.sum()):,}; tin phần CV mức đường × phường {int(tin_dp.sum()):,}/{len(dp):,}; "
        f"tin mức phường có phường được phủ {int(tin_p.sum()):,}/{len(p_):,}; "
        f"tổng tin phần CV có đặc trưng ảnh {int(tin_dp.sum() + tin_p.sum()):,}/{len(cv):,} = {(tin_dp.sum() + tin_p.sum()) / len(cv):.1%}")
say("Xong bước 1.")

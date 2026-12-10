# Giai đoạn 2 (mục A2): tọa độ đơn vị cho từng tin của df_scope_p1, tính MỘT lần (trước đây chép lặp ở step_summary.py và step_osm_robust.py).
# Cách tính giữ nguyên step_summary.py dòng 16–24: đơn vị có hình học = trung bình (UTM 49N) các điểm lấy mẫu; tin mức phường = trung bình phường,
# trọng số = số tin của đơn vị (n_tin trong units_geom_p1.gpkg).
# Chạy: python src/w2/p1_unit_xy.py → data/interim/unit_xy_p1.parquet (scope_row, id, x, y_utm, xy_muc_phuong)
import numpy as np, pandas as pd, geopandas as gpd

loc = pd.read_parquet("data/interim/listing_location_p1.parquet").sort_values("scope_row").reset_index(drop=True)
pts = gpd.read_file("data/interim/unit_points_p1.gpkg").to_crs(32649)
xy = pd.DataFrame({"unit_id": pts.unit_id, "x": pts.geometry.x, "y_utm": pts.geometry.y}).groupby("unit_id").mean()
meta = gpd.read_file("data/interim/units_geom_p1.gpkg").set_index("unit_id")[["ward", "n_tin"]]
t = xy.join(meta)
wm = t.groupby("ward").apply(lambda g: pd.Series({"x": np.average(g.x, weights=g.n_tin), "y_utm": np.average(g.y_utm, weights=g.n_tin)}), include_groups=False)
has = loc.unit_id.isin(xy.index).values
out = pd.DataFrame({"scope_row": loc.scope_row, "id": loc.id,
                    "x": np.where(has, loc.unit_id.map(xy.x), loc.phuong.map(wm.x)),
                    "y_utm": np.where(has, loc.unit_id.map(xy.y_utm), loc.phuong.map(wm.y_utm)),
                    "xy_muc_phuong": (~has).astype(int)})
assert out.x.notna().all() and out.y_utm.notna().all()
out.to_parquet("data/interim/unit_xy_p1.parquet", index=False)
print(f"Đã lưu data/interim/unit_xy_p1.parquet: {len(out):,} tin; mức đơn vị {int(has.sum()):,}, mức phường {int((~has).sum()):,}; thiếu tọa độ 0")

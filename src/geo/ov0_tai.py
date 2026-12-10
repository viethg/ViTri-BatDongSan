# geo_ov bước 0: tải Overture Places khung Việt Nam bằng DuckDB (httpfs), lọc theo cột bbox ngay trong truy vấn.
# Giao việc docs/giao_viec/20261209_geo_ov.md; decision_log.md điểm 500. Nguồn: Overture Maps Foundation, giấy phép CDLA Permissive 2.0.
# Chạy: python src/geo/ov0_tai.py --uoc   (ước dung lượng từ metadata row group, không tải dữ liệu)
#       python src/geo/ov0_tai.py --tai   (tải, ghi data/external/overture/places_vn_<release>.parquet)
# Lược đồ bản 2026: không còn cột categories; dùng taxonomy (primary, hierarchy, alternates) và basic_category.
# Chỉ giữ: id, lon/lat, taxonomy, basic_category, confidence, operating_status, danh sách dataset nguồn, tên chính (tên cơ sở).
# KHÔNG lấy: điện thoại, email, website, mạng xã hội, địa chỉ, tên thương hiệu.
import sys, os, time, json
import duckdb

REL = "2026-11-18.0"
BASE = f"s3://overturemaps-us-west-2/release/{REL}/theme=places/type=place/*.parquet"
VN = dict(xmin=102.1, xmax=109.6, ymin=8.3, ymax=23.5)       # khung bao đất liền Việt Nam (không gồm Hoàng Sa, Trường Sa)
OUT = f"data/external/overture/places_vn_{REL}.parquet"
GIOI_HAN = 1.0 * 2**30
COTS = ["id", "bbox", "confidence", "names.primary", "sources", "operating_status", "basic_category", "taxonomy"]


def ket_noi():
    c = duckdb.connect()
    c.sql("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2'; SET memory_limit='1.5GB'; SET threads=2;")
    return c


def uoc(c):
    """Cộng dung lượng nén của các cột cần lấy, ở các row group có bbox giao khung Việt Nam (theo thống kê min/max)."""
    t = time.time()
    m = c.sql(f"SELECT file_name, row_group_id, path_in_schema, stats_min, stats_max, total_compressed_size, row_group_num_rows "
              f"FROM parquet_metadata('{BASE}')").df()
    print(f"metadata: {len(m):,} dòng, {m.file_name.nunique()} file, {time.time() - t:.0f} giây")
    k = ["file_name", "row_group_id"]
    st = {}
    for c_ in ["xmin", "xmax", "ymin", "ymax"]:
        s = m[m.path_in_schema.str.lower() == f"bbox, {c_}"].set_index(k)
        st[c_ + "_lo"] = s.stats_min.astype(float); st[c_ + "_hi"] = s.stats_max.astype(float)
    import pandas as pd
    S = pd.DataFrame(st)
    giao = (S.xmax_hi >= VN["xmin"]) & (S.xmin_lo <= VN["xmax"]) & (S.ymax_hi >= VN["ymin"]) & (S.ymin_lo <= VN["ymax"])
    rg = S.index[giao]
    goc = m.path_in_schema.str.split(", ").str[0].str.lower()
    can = goc.isin(["id", "bbox", "confidence", "names", "sources", "operating_status", "basic_category", "taxonomy"])
    # names: chỉ cần names.primary, nhưng ước gộp cả names (cận trên)
    mm = m[can].set_index(k)
    mm = mm[mm.index.isin(rg)]
    tong_rg = m.groupby(k).total_compressed_size.sum()
    print(f"row group giao khung VN: {len(rg):,}/{len(S):,}; số dòng trong các row group đó: {int(m[m.path_in_schema.str.lower() == 'id'].set_index(k).loc[rg].row_group_num_rows.sum()):,}")
    print(f"ước tải (cột cần, cận trên vì gồm cả names.common/rules): {mm.total_compressed_size.sum() / 2**20:,.0f} MB; "
          f"toàn bộ cột của các row group đó: {tong_rg.loc[rg].sum() / 2**20:,.0f} MB; toàn bản phát hành: {tong_rg.sum() / 2**30:,.1f} GB")
    return mm.total_compressed_size.sum()


def tai(c):
    """Tải từng file của bản phát hành thành một phần riêng (data/external/overture/phan/), thử lại tối đa 5 lần khi lỗi mạng,
    bỏ qua phần đã có; xong thì ghép thành một file."""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    PH = os.path.join(os.path.dirname(OUT), "phan"); os.makedirs(PH, exist_ok=True)
    t = time.time()
    files = [r[0] for r in c.sql(f"SELECT file FROM glob('{BASE}')").fetchall()]
    print(f"{len(files)} file")
    for i, f in enumerate(files):
        dst = os.path.join(PH, f"p{i:02d}.parquet")
        if os.path.exists(dst):
            continue
        for lan in range(5):
            try:
                tmp = dst + ".tmp"
                c.sql(f"""COPY (
                    SELECT id, bbox.xmin AS lon, bbox.ymin AS lat, confidence, names."primary" AS ten,
                           list_distinct(list_transform(sources, lambda s: s.dataset)) AS nguon,
                           operating_status, basic_category,
                           taxonomy."primary" AS loai_chinh, taxonomy.hierarchy AS loai_cay, taxonomy.alternates AS loai_phu
                    FROM read_parquet('{f}')
                    WHERE bbox.xmin BETWEEN {VN['xmin']} AND {VN['xmax']} AND bbox.ymin BETWEEN {VN['ymin']} AND {VN['ymax']}
                ) TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)""")
                os.replace(tmp, dst)
                print(f"file {i:02d}: xong ({time.time() - t:.0f} giây)", flush=True)
                break
            except duckdb.IOException as e:
                print(f"file {i:02d}: lỗi mạng lần {lan + 1}: {str(e)[:120]}", flush=True); time.sleep(20)
        else:
            print(f"file {i:02d}: hỏng sau 5 lần → DỪNG"); sys.exit(2)
    tmp = OUT + ".tmp"
    c.sql(f"COPY (SELECT * FROM read_parquet('{PH}/p*.parquet')) TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)")
    os.replace(tmp, OUT)
    n = c.sql(f"SELECT count(*) FROM read_parquet('{OUT}')").fetchall()[0][0]
    print(f"đã ghi {OUT}: {n:,} điểm, {os.path.getsize(OUT) / 2**20:.1f} MB, {time.time() - t:.0f} giây")
    json.dump({"release": REL, "nguon": BASE, "khung": VN, "so_diem": int(n), "giay": round(time.time() - t), "ngay_tai": time.strftime("%Y-%m-%d %H:%M"),
               "giay_phep": "CDLA Permissive 2.0 (Overture Maps Foundation)"}, open(OUT + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    c = ket_noi()
    if "--uoc" in sys.argv:
        uoc(c)
    elif "--tai" in sys.argv:
        tai(c)

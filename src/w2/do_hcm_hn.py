# Chỉ đo, không đổi phạm vi dự án: chạy đúng 6 bước lọc của df_scope cho TP.HCM và Hà Nội.
# Quy tắc chép nguyên từ src/w1/build_nb.py. Đà Nẵng chạy qua cùng code để đối chiếu với results/w1/funnel.csv.
# Khác biệt duy nhất về cách tính: làm theo từng shard và thay mô tả bằng mã băm md5 của mô tả
# đã chuẩn hóa để tiết kiệm RAM; bước 1–4 xét từng dòng và phép so mô tả không đổi nên số tin không đổi.
# Không lưu df_scope cho hai thành phố; chỉ ghi số đo vào results/w2/do_hcm_hn/.
import gc, glob, hashlib, json, re, unicodedata
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd

SEED = 42
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "w2" / "do_hcm_hn"
OUT.mkdir(exist_ok=True)
SHARDS = sorted(glob.glob(str(Path.home() / ".cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")))
CITIES = {"Đà Nẵng": "dn", "Hồ Chí Minh": "hcm", "Hà Nội": "hn"}
COLS = ["name", "description", "property_type_name", "province_name", "district_name", "ward_name", "street_name", "price", "area", "published_at"]
KEEP = ["Đất", "Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]
STEPS = ["0. Toàn bộ", "1. Loại tin cho thuê", "2. Giữ Đất/Nhà/Biệt thự/Shophouse", "3. Giá > 0 và diện tích > 0",
         "4. Đủ tên đường và phường", "5. Giá/m² trong [p1, p99] theo loại", "6. Khử trùng lặp (chặt + đường số)"]
RE_NUM_STREET = re.compile(r"^\s*(số\s*)?\d+\s*$", re.IGNORECASE)


def rx(series, pat):
    return series.fillna("").astype(object).map(lambda t: re.search(pat, t) is not None)


def norm_text(s):
    s = unicodedata.normalize("NFC", s if isinstance(s, str) else "").lower()
    s = re.sub(r"[\W_]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def desc_key(s, min_desc_len=50):
    x = norm_text(s)
    return hashlib.md5(x.encode("utf-8")).digest() if len(x) >= min_desc_len else None


def components(n, key_lists):
    parent = np.arange(n)
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for keys in key_lists:
        first = {}
        for i, k in enumerate(keys):
            if k is None:
                continue
            j = first.setdefault(k, i)
            if j != i:
                ra, rb = find(i), find(j)
                if ra != rb:
                    parent[rb] = ra
    return np.array([find(i) for i in range(n)])


def dedup(d, with_district=False):
    # Quy tắc chặt + điều kiện đường số như df_scope. with_district=True chỉ để đo độ nhạy.
    street = d.street_name.fillna("").str.strip().str.lower()
    ward = d.ward_name.fillna("").str.strip().str.lower()
    if with_district:
        dist = d.district_name.fillna("").str.strip().str.lower()
        k_attr = [(x, a, b, p, ar) for x, a, b, p, ar in zip(dist, street, ward, d.price_vnd, d.area)]
    else:
        k_attr = [(a, b, p, ar) for a, b, p, ar in zip(street, ward, d.price_vnd, d.area)]
    k_attr = [None if RE_NUM_STREET.match(s) else k for s, k in zip(street, k_attr)]
    lab = components(len(d), [list(d.k_desc), k_attr])
    d = d.assign(_grp=lab).sort_values("published_at", kind="stable", na_position="first")
    return d.drop_duplicates("_grp", keep="last").drop(columns="_grp")


def unit_stats(d):
    # Đơn vị như R3 (src/w1/build_nb2.py): quận|phường|đường viết thường.
    ward_key = d.district_name.fillna("") + "|" + d.ward_name
    street = d.street_name.str.strip().str.lower()
    sz = (ward_key + "|" + street).value_counts()
    sz_nodist = (d.ward_name + "|" + street).value_counts()
    return dict(n=len(d), n_quan=int(d.district_name.nunique()), n_phuong=int(ward_key.nunique()),
                n_ten_phuong=int(d.ward_name.nunique()), n_duong=int(street.nunique()),
                n_don_vi=int(len(sz)), don_vi_ge10=int((sz >= 10).sum()), don_vi_eq1=int((sz == 1).sum()),
                tin_tb_don_vi=round(float(sz.mean()), 1), tin_tv_don_vi=float(sz.median()),
                ti_le_tin_trong_don_vi_ge10=round(float(sz[sz >= 10].sum() / sz.sum()), 4),
                n_don_vi_khong_tinh_quan=int(len(sz_nodist)), don_vi_ge10_khong_tinh_quan=int((sz_nodist >= 10).sum()))


def run_city(prov, tag, log):
    rng = np.random.default_rng(SEED)
    counts = [0] * 5
    types_raw, types_step1 = Counter(), Counter()
    ward_month = Counter()
    examples = {i: [] for i in range(1, 5)}
    low_price = 0
    keep_parts = []

    def ex(step, s):
        if len(s):
            s = s.sample(min(2, len(s)), random_state=int(rng.integers(1 << 31)))
            examples[step] += [str(x)[:90].replace("\n", " ") for x in s["name"]]

    for f in SHARDS:
        df = pd.read_parquet(f, columns=COLS, filters=[("province_name", "==", prov)])
        if not len(df):
            continue
        df["price_vnd"] = pd.to_numeric(df["price"], errors="coerce")
        df["published_at"] = pd.to_datetime(df["published_at"], format="ISO8601", errors="coerce")
        counts[0] += len(df)
        types_raw.update(df.property_type_name.fillna("(trống)"))
        thang = df.published_at.dt.strftime("%Y-%m").fillna("(không rõ)")
        ward_month.update(zip(df.district_name.fillna("(trống)"), df.ward_name.fillna("(trống)"), thang))

        n = df["name"].fillna("")
        has_sale = rx(n, r"(?i)\b(?:bán|sang\s*nhượng|chuyển\s*nhượng)\b")
        starts_rent = rx(n, r"(?i)^[\W_]*(?:cần\s+|nhận\s+)?(?:cho\s*thuê|thuê)\b")
        is_rent = starts_rent & ~has_sale
        ex(1, df[is_rent])
        df = df[~is_rent]
        counts[1] += len(df)
        types_step1.update(df.property_type_name.fillna("(trống)"))
        low_price += int(df.price_vnd.between(1, 5e7).sum())

        ex(2, df[~df.property_type_name.isin(KEEP)])
        df = df[df.property_type_name.isin(KEEP)]
        counts[2] += len(df)

        ok = (df.price_vnd > 0) & (df.area > 0)
        ex(3, df[~ok])
        df = df[ok]
        counts[3] += len(df)

        blank = lambda s: s.isna() | (s.fillna("").str.strip() == "")
        miss = blank(df.street_name) | blank(df.ward_name)
        ex(4, df[miss])
        df = df[~miss].copy()
        counts[4] += len(df)

        df["k_desc"] = df.description.map(desc_key)
        keep_parts.append(df.drop(columns=["description", "price", "province_name"]))
        del df
        gc.collect()

    d = pd.concat(keep_parts, ignore_index=True)
    del keep_parts
    gc.collect()

    d["ppm"] = d.price_vnd / d.area / 1e6
    q = d.groupby("property_type_name").ppm.quantile([0.01, 0.99]).unstack()
    q.columns = ["p1", "p99"]
    lo, hi = d.property_type_name.map(q.p1), d.property_type_name.map(q.p99)
    out_mask = (d.ppm < lo) | (d.ppm > hi)
    ex5 = d[out_mask].sample(min(6, int(out_mask.sum())), random_state=SEED)
    nodedup = d[~out_mask].reset_index(drop=True)
    final = dedup(nodedup)
    final_dist = dedup(nodedup, with_district=True)

    remain = counts + [len(nodedup), len(final)]
    funnel = [dict(buoc=s, con_lai=r, bi_loai=(0 if i == 0 else remain[i - 1] - r),
                   pct_mat=(0.0 if i == 0 else round((remain[i - 1] - r) / remain[i - 1] * 100, 2)),
                   pct_con=round(r / remain[0] * 100, 2)) for i, (s, r) in enumerate(zip(STEPS, remain))]

    # Bảng phường: để kiểm tra tên thuộc đợt sắp xếp nào, theo từng tháng.
    wm = pd.DataFrame([(a, b, m, c) for (a, b, m), c in ward_month.items()], columns=["quan", "phuong", "thang", "so_tin"])
    w_all = wm.groupby(["quan", "phuong"]).agg(so_tin_goc=("so_tin", "sum"), so_thang=("thang", "nunique"),
                                               thang_dau=("thang", "min"), thang_cuoi=("thang", "max")).reset_index()
    w_final = final.groupby([final.district_name.fillna("(trống)"), "ward_name"]).size().rename("so_tin_sau_loc").reset_index()
    w_final.columns = ["quan", "phuong", "so_tin_sau_loc"]
    w_all = w_all.merge(w_final, how="left", on=["quan", "phuong"]).fillna({"so_tin_sau_loc": 0})
    w_all.to_csv(OUT / f"phuong_{tag}.csv", index=False, encoding="utf-8-sig")
    theo_thang = wm[(wm.phuong != "(trống)") & (wm.thang != "(không rõ)")].assign(k=lambda x: x.quan + "|" + x.phuong).groupby("thang").agg(
        so_phuong=("k", "nunique"), so_ten=("phuong", "nunique"), so_tin=("so_tin", "sum"))

    # 20 tên phường ngẫu nhiên trong tập sau lọc, không có trọng số theo số tin.
    w_sc = w_all[w_all.so_tin_sau_loc > 0]
    vd = w_sc.sample(min(20, len(w_sc)), random_state=SEED)[["quan", "phuong", "so_tin_sau_loc"]]

    res = dict(tinh=prov, funnel=funnel, truoc_khu_trung=unit_stats(nodedup), sau_khu_trung=unit_stats(final),
               sau_khu_trung_neu_khoa_co_quan=len(final_dist),
               loai_hinh_goc=dict(types_raw.most_common()), loai_hinh_sau_buoc1=dict(types_step1.most_common()),
               loai_hinh_cuoi=final.property_type_name.value_counts().to_dict(),
               trung_vi_gia_m2_cuoi=final.groupby("property_type_name").ppm.median().round(1).to_dict(),
               nguong_gia_m2=q.round(2).to_dict("index"), gia_duoi_50tr_sau_buoc1=low_price,
               thieu_ngay_cuoi=int(final.published_at.isna().sum()),
               phuong_theo_thang=theo_thang.reset_index().to_dict("records"),
               vi_du_phuong=vd.to_dict("records"))
    with open(OUT / f"ket_qua_{tag}.json", "w", encoding="utf-8") as fo:
        json.dump(res, fo, ensure_ascii=False, indent=1)

    print(f"\n===== {prov} =====", file=log)
    print(pd.DataFrame(funnel).to_string(index=False), file=log)
    for i in range(1, 5):
        print(f"Ví dụ bị loại ở bước {i}:", examples[i][:6], file=log)
    print("Ví dụ bị loại ở bước 5:", ex5[["property_type_name", "price_vnd", "area", "ppm"]].to_string(), file=log)
    print(json.dumps({k: res[k] for k in ["truoc_khu_trung", "sau_khu_trung", "sau_khu_trung_neu_khoa_co_quan", "loai_hinh_goc", "loai_hinh_cuoi", "trung_vi_gia_m2_cuoi", "gia_duoi_50tr_sau_buoc1"]}, ensure_ascii=False, indent=1), file=log)
    print(theo_thang.to_string(), file=log)
    print(vd.to_string(index=False), file=log)
    log.flush()
    del d, nodedup, final, final_dist
    gc.collect()
    return res


with open(OUT / "log.txt", "w", encoding="utf-8") as log:
    print("Số shard:", len(SHARDS), file=log)
    for prov, tag in CITIES.items():
        r = run_city(prov, tag, log)
        print(prov, [x["con_lai"] for x in r["funnel"]], flush=True)
    ref = pd.read_csv(ROOT / "results/w1/funnel.csv")["còn lại"].tolist()
    dn = json.load(open(OUT / "ket_qua_dn.json", encoding="utf-8"))
    mine = [x["con_lai"] for x in dn["funnel"]]
    print("Đối chiếu Đà Nẵng với results/w1/funnel.csv:", "KHỚP" if ref == mine else f"LỆCH {ref} vs {mine}", file=log)
    print("Đối chiếu Đà Nẵng với results/w1/funnel.csv:", "KHỚP" if ref == mine else f"LỆCH {ref} vs {mine}", flush=True)

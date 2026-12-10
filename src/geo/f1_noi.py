"""geo_f F1 — nối bảng giá đất ở (TP. HCM: QĐ 02/2020 sửa bởi QĐ 79/2024; Hà Nội: QĐ 30/2019 sửa bởi QĐ 71/2024) vào đơn vị, phần CV.

Chạy từ thư mục gốc:  python src/geo/f1_noi.py <hcm|hn>
Vào: data/external/bang_gia_dat/<ho_chi_minh|ha_noi>_tho.parquet (f1_lay_bang_gia.py), data/processed/df_scope_<tp>.parquet
     (chỉ cột id, quan, phuong, street_name, street_key, don_vi), results/w4/(hcm_folds | hn/hn_folds).parquet (cột id, tap → chỉ phần CV).
Ra:  data/external/bang_gia_dat/<tp>_bang.parquet   bảng theo (quận cũ, khóa tên đường): n_doan, VT1 trung vị/min/max (triệu đ/m²)
     results/geo/f1_dac_trung_<tp>.parquet          id (phần CV) → ln_gia_nn, nn_nhieu_doan, nn_kieu
     results/geo/f1_don_vi_<tp>.csv, f1_khop_theo_quan_<tp>.csv, f1_khong_khop_top30_<tp>.csv, f1_mau_<tp>.csv (20 dòng bảng),
     results/geo/f1_kiem_gan_dung_<tp>.csv (30 ca khớp gần đúng, seed 42, để kiểm tay)
Quy tắc như B1/geo_e: ln_gia_nn = ln(trung vị VT1 các đoạn của đường trong quận); cờ nhieu_doan (> 1 đoạn); kieu_khop chinh_xac | gan_dung.
Khớp: (1) chính xác trên (quận cũ, norm_key) rồi trên khóa bỏ khoảng trắng; (2) gần đúng CHỈ trong cùng quận: difflib ≥ 0,90 trên khóa bỏ
khoảng trắng, bắt buộc cùng các cụm chữ số, tên không phải dạng chỉ số, cách ứng viên thứ hai ≥ 0,05. Bảng là chữ sạch (không OCR) nên
ngưỡng chặt hơn B1 (0,8 trong cửa sổ STT) — thận trọng; B1 không dùng được cửa sổ STT vì bảng không xếp theo vần toàn thành phố.
"""
import sys, os, re, difflib, unicodedata
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
from street_norm import norm_key, is_numeric_name

TP = sys.argv[1]; assert TP in ("hcm", "hn")
VAO = {"hcm": "data/external/bang_gia_dat/ho_chi_minh_tho.parquet", "hn": "data/external/bang_gia_dat/ha_noi_tho.parquet"}[TP]
FOLDS = {"hcm": "results/w4/hcm_folds.parquet", "hn": "results/w4/hn/hn_folds.parquet"}[TP]
R = "results/geo"
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()


def quan_chuan(s):
    s = re.sub(r"\s+", " ", NFC(s))                               # "Huyện Đan  Phượng" (hai dấu cách ở nguồn)
    s = re.sub(r"^(Quận|Huyện|Thị xã|Thành phố|TP\.?)\s*", "", s).strip()
    return s


SO_CHU = {"thang tam": "thang 8", "thang hai": "thang 2", "thang chin": "thang 9", "thang tu": "thang 4", "thang ba": "thang 3"}   # như B1


def k_so(k):
    """Số viết bằng chữ ở cuối tên ("Cách Mạng Tháng Tám") → chữ số (quy tắc k_bang của B1), áp cho cả tin và bảng."""
    for a_, b_ in SO_CHU.items():
        if k.endswith(a_):
            return k[: -len(a_)] + b_
    return k


def khoa(s):
    s = re.sub(r"\(.*?\)", " ", NFC(s))                       # bỏ chú thích trong ngoặc (như B1)
    return k_so(norm_key(s))


def nospace(s):
    return re.sub(r"\s+", "", s)


def main():
    t = pd.read_parquet(VAO)
    n0 = len(t)
    t = t[t.loai_dat.map(NFC).str.startswith("Đất ở")].copy()
    print(f"bảng thô {n0:,} dòng; giữ loại 'Đất ở…' {len(t):,} (loại: {t.loai_dat.value_counts().to_dict()})")
    n1 = len(t); t = t[t.vt1.notna() & (t.vt1 > 0)]
    print(f"bỏ dòng không có VT1 (HCM: dòng chỉ còn giá cũ, không có trong QĐ 79): {n1 - len(t):,}; còn {len(t):,}")
    if TP == "hcm":
        # giá "mới" bằng đúng giá cũ QĐ 02/2020 (Quận 9 cả 192 dòng, Nhà Bè 31, Hóc Môn 27): nguồn điền giá cũ vào cột mới, không phải
        # giá QĐ 79 (QĐ 79 tăng giá đất ở mọi đường: trung vị mới/cũ ×6,9) → bỏ (thận trọng)
        bo = t.vt1_cu.notna() & (t.vt1 < 1.01 * t.vt1_cu)
        print(f"bỏ dòng giá mới = giá cũ (không phải giá QĐ 79): {int(bo.sum()):,} ({t[bo].quan.value_counts().to_dict()}); còn {int((~bo).sum()):,}")
        t = t[~bo].copy()
    t["quan_c"] = t.quan.map(quan_chuan)
    if TP == "hcm":
        # tin HCM ghi "Thủ Đức" cho cả TP. Thủ Đức (gộp Quận 2, Quận 9, Thủ Đức cũ; dữ liệu không có quận "2", "9")
        # → gộp ba phần bảng; tên trùng giữa ba phần thì lấy trung vị, gắn cờ nhiều đoạn
        t.loc[t.quan_c.isin(["2", "9"]), "quan_c"] = "Thủ Đức"
    t["key"] = t.duong.map(khoa)
    t = t[t.key != ""]
    t["vt1_tr"] = t.vt1 / 1e6                                  # đồng/m² → triệu đồng/m²
    g = t.groupby(["quan_c", "key"])
    bang = g.agg(n_doan=("vt1_tr", "size"), vt1=("vt1_tr", "median"), vt1_min=("vt1_tr", "min"), vt1_max=("vt1_tr", "max"),
                 ten_bang=("duong", "first")).reset_index()
    bang["nhieu_doan"] = bang.n_doan > 1
    bang["key_ns"] = bang.key.map(nospace)
    bang["van_ban"] = {"hcm": "QĐ 02/2020/QĐ-UBND sửa bởi QĐ 79/2024/QĐ-UBND (hiệu lực 31/10/2024)",
                       "hn": "QĐ 30/2019/QĐ-UBND sửa bởi QĐ 71/2024/QĐ-UBND (hiệu lực 20/12/2024)"}[TP]
    f = f"data/external/bang_gia_dat/{TP}_bang.parquet"; bang.to_parquet(f + ".tmp", index=False); os.replace(f + ".tmp", f)
    print(f"bảng theo (quận, đường): {len(bang):,}; nhiều đoạn {int(bang.nhieu_doan.sum()):,}; quận trong bảng: {sorted(bang.quan_c.unique())}")

    # tin phần CV
    F = pd.read_parquet(FOLDS, columns=["id", "tap"])
    ids = F.id[F.tap == "cv"].tolist()
    d = pd.read_parquet(f"data/processed/df_scope_{TP}.parquet", columns=["id", "quan", "phuong", "street_name", "street_key", "don_vi"],
                        filters=[("id", "in", ids)])
    assert len(d) == len(ids)
    d["quan"] = d.quan.map(NFC); d["street_key"] = d.street_key.fillna("").map(k_so)
    q_tin, q_bang = set(d.quan.unique()), set(bang.quan_c.unique())
    print(f"tin CV {len(d):,}; quận trong tin không có trong bảng: {sorted(q_tin - q_bang)}")

    ten = d.groupby(["quan", "street_key"]).agg(n_tin=("id", "size"), ten_tin=("street_name", lambda s: s.mode().iat[0] if s.notna().any() else "")).reset_index()
    idx = {(r.quan_c, r.key): r.Index for r in bang.itertuples()}
    idx_ns = {}
    for r in bang.itertuples():
        idx_ns.setdefault((r.quan_c, r.key_ns), []).append(r.Index)
    theo_quan = {q: x for q, x in bang.groupby("quan_c")}
    ket = []
    for r in ten.itertuples():
        k = r.street_key
        if not k:
            ket.append((r.quan, k, None, "khong", 0.0, "")); continue
        if (r.quan, k) in idx:
            ket.append((r.quan, k, [idx[(r.quan, k)]], "chinh_xac", 1.0, "")); continue
        if (r.quan, nospace(k)) in idx_ns:
            ket.append((r.quan, k, idx_ns[(r.quan, nospace(k))], "chinh_xac", 1.0, "")); continue
        b = theo_quan.get(r.quan)
        if b is None or is_numeric_name(k):
            ket.append((r.quan, k, None, "khong", 0.0, "")); continue
        ds = re.findall(r"\d+", k); kn = nospace(k)
        cc = sorted(((difflib.SequenceMatcher(None, kn, c.key_ns).ratio(), c.Index, c.key) for c in b.itertuples()
                     if re.findall(r"\d+", c.key) == ds), reverse=True)
        if cc and cc[0][0] >= 0.90 and (len(cc) == 1 or cc[0][0] - cc[1][0] >= 0.05):
            ket.append((r.quan, k, [cc[0][1]], "gan_dung", round(cc[0][0], 3), cc[0][2]))
        else:
            ket.append((r.quan, k, None, "mo_ho" if cc and cc[0][0] >= 0.90 else "khong", round(cc[0][0], 3) if cc else 0.0, cc[0][2] if cc else ""))
    k = pd.DataFrame(ket, columns=["quan", "street_key", "rows", "kieu", "diem", "ung_vien"])

    def gop(rows):
        if rows is None:
            return pd.Series({"gia_vt1": np.nan, "nhieu_doan": np.nan, "ten_bang": None})
        bb = bang.loc[rows]
        return pd.Series({"gia_vt1": bb.vt1.median(), "nhieu_doan": float(bb.nhieu_doan.any() or len(bb) > 1), "ten_bang": " / ".join(bb.ten_bang)})
    k = pd.concat([k, k.rows.apply(gop)], axis=1).drop(columns="rows").merge(ten, on=["quan", "street_key"])

    t2 = d.merge(k[["quan", "street_key", "kieu", "gia_vt1", "nhieu_doan"]], on=["quan", "street_key"], how="left")
    assert len(t2) == len(d)
    t2["khop"] = t2.gia_vt1.notna()
    out = pd.DataFrame({"id": t2.id.values, "ln_gia_nn": np.log(t2.gia_vt1.values), "nn_nhieu_doan": t2.nhieu_doan.values,
                        "nn_kieu": np.where(t2.khop, t2.kieu, "khong")})
    f = f"{R}/f1_dac_trung_{TP}.parquet"; out.to_parquet(f + ".tmp", index=False); os.replace(f + ".tmp", f)

    dv = t2.groupby(["don_vi", "quan", "phuong", "street_key"]).agg(n_tin=("id", "size"), khop=("khop", "first"), kieu=("kieu", "first"),
                                                                    gia_nn_vt1=("gia_vt1", "first"), nhieu_doan=("nhieu_doan", "first")).reset_index()
    dv.to_csv(f"{R}/f1_don_vi_{TP}.csv", index=False, encoding="utf-8-sig")

    def tom(x):
        return pd.Series({"n_don_vi": len(x), "pct_don_vi_khop": round(100 * x.khop.mean(), 1), "n_tin": int(x.n_tin.sum()),
                          "pct_tin_khop": round(100 * (x.n_tin * x.khop).sum() / x.n_tin.sum(), 1),
                          "pct_tin_gan_dung": round(100 * (x.n_tin * (x.kieu == "gan_dung")).sum() / x.n_tin.sum(), 1),
                          "pct_tin_nhieu_doan": round(100 * (x.n_tin * (x.nhieu_doan == 1)).sum() / x.n_tin.sum(), 1)})
    q = dv.groupby("quan").apply(tom, include_groups=False).sort_values("n_tin", ascending=False)
    q = pd.concat([q, tom(dv).to_frame("TOÀN BỘ").T])
    q.to_csv(f"{R}/f1_khop_theo_quan_{TP}.csv", encoding="utf-8-sig")
    print(q.to_string())
    print("kiểu khớp (tin):", t2.kieu.fillna("khong").value_counts().to_dict())
    kk = k[k.gia_vt1.isna()].sort_values("n_tin", ascending=False).head(30)[["quan", "street_key", "ten_tin", "kieu", "diem", "ung_vien", "n_tin"]]
    kk.to_csv(f"{R}/f1_khong_khop_top30_{TP}.csv", index=False, encoding="utf-8-sig")
    print(f"30 tên không khớp nhiều tin nhất = {100 * kk.n_tin.sum() / len(d):.1f}% tin")
    # mẫu 20 dòng bảng (để so với trang nguồn)
    t.sample(20, random_state=42)[["trang", "stt", "quan", "duong", "doan", "vt1", "vt2", "vt3", "vt4", "loai_dat"] + (["vt1_cu"] if "vt1_cu" in t else [])] \
        .sort_values("stt").to_csv(f"{R}/f1_mau_{TP}.csv", index=False, encoding="utf-8-sig")
    # 30 ca gần đúng để kiểm tay
    gd = k[k.kieu == "gan_dung"]
    gd.sample(min(30, len(gd)), random_state=42)[["quan", "ten_tin", "street_key", "ten_bang", "diem", "n_tin", "gia_vt1"]] \
        .to_csv(f"{R}/f1_kiem_gan_dung_{TP}.csv", index=False, encoding="utf-8-sig")
    m = out.ln_gia_nn.notna().values
    y = pd.read_parquet(f"data/processed/df_scope_{TP}.parquet", columns=["id", "y"], filters=[("id", "in", ids)]).set_index("id").y.reindex(out.id).values
    print(f"tương quan y với ln_gia_nn trên tin khớp: {np.corrcoef(y[m], out.ln_gia_nn.values[m])[0, 1]:.3f}; "
          f"tin CV có giá {int(m.sum()):,}/{len(out):,} ({100 * m.mean():.1f}%)")


if __name__ == "__main__":
    main()

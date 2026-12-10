# Kiểm tra chất lượng dữ liệu còn nợ từ báo cáo tuần 1. CHỈ gắn cờ, KHÔNG xóa tin nào khỏi df_scope (người dùng quyết định).
# (1) tin thuê sót, (2) giá trong mô tả lệch cột giá, (3) diện tích là diện tích sàn hay đất, (4) tin nhiều lô/nhiều căn, (5) tin dự án.
# Chạy: python src/w2/step_data_checks.py → results/w2/data_flags.parquet
import re, sys, unicodedata
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd

d = pd.read_parquet("df_scope.parquet", columns=["name", "description", "property_type_name", "price_vnd", "area", "street_name", "ward_name"])
ids = pd.read_csv("data/interim/scope_ids.csv").sort_values("scope_row")
txt = [unicodedata.normalize("NFC", f"{a} . {b}").lower() for a, b in zip(d["name"].fillna(""), d["description"].fillna(""))]
ttl = [unicodedata.normalize("NFC", str(a)).lower() for a in d["name"].fillna("")]
ppm = d.price_vnd / d.area / 1e6
nha = (d.property_type_name != "Đất").values
F = pd.DataFrame({"scope_row": d.index, "id": "r" + ids.raw_row.astype(str).values})


def show(mask, title, k=8):
    idx = np.flatnonzero(mask)
    print(f"\n--- {title}: {len(idx):,} tin ({len(idx) / len(d):.2%})")
    for i in np.random.default_rng(42).choice(idx, size=min(k, len(idx)), replace=False):
        print(f"  [{F.id[i]}] {d.price_vnd[i] / 1e9:.3f} tỷ | {d.area[i]} m² | {ppm[i]:.1f} tr/m² | {str(d['name'][i])[:95]}")


# ---------- (1) tin thuê sót ----------
RENT_T = re.compile(r"cho thuê|cần thuê|thuê nguyên căn|thuê mặt bằng")
SALE = re.compile(r"\bbán\b|chuyển nhượng|sang nhượng|sang lại|nhượng lại|chính chủ gửi|siêu phẩm|đầu tư|dòng tiền|đang thuê")
F["thue_tieu_de"] = [bool(RENT_T.search(t)) and not SALE.search(t) for t in ttl]
F["thue_gia_thap"] = [("/tháng" in t or "/th" in t or "tr/tháng" in t) and p < 1e9 for t, p in zip(txt, d.price_vnd)]
show(F.thue_tieu_de.values, "Tiêu đề có chữ thuê, không có từ bán")
show(F.thue_gia_thap.values, "Có giá theo tháng và tổng giá < 1 tỷ")

# ---------- (2) giá ghi trong văn bản so với cột giá ----------
P1 = re.compile(r"(?:giá|chào|chỉ|bán)[^\d\n]{0,18}(\d{1,3}(?:[.,]\d{1,3})?)\s*(?:tỷ|tỉ|ty\b|t\b)\s*(\d{1,3})?")
P2 = re.compile(r"(?:giá|chào|chỉ)[^\d\n]{0,18}(\d{1,3}(?:[.,]\d{1,2})?)\s*(?:tr|triệu)\s*/\s*m")
def text_price(t, area):
    m = P2.search(t)
    if m:
        return float(m.group(1).replace(",", ".")) * area * 1e6
    m = P1.search(t)
    if m:
        v = float(m.group(1).replace(",", "."))
        if m.group(2):
            s = m.group(2)
            v += float(s) / (10 ** len(s))         # "12 tỷ 300" -> 12,3; "5 tỷ 9" -> 5,9
        return v * 1e9
    return np.nan
tp = np.array([text_price(t, a) for t, a in zip(txt, d.area)])
ratio = tp / d.price_vnd.values
has = ~np.isnan(tp)
print(f"\nĐọc được giá trong văn bản: {has.sum():,}/{len(d):,} ({has.mean():.1%})")
print("Tỉ lệ giá văn bản / cột giá (phân vị):", {q: round(float(np.nanquantile(ratio, q)), 3) for q in (.01, .05, .25, .5, .75, .95, .99)})
F["gia_lech_20pct"] = has & (np.abs(ratio - 1) > 0.2)
F["gia_lech_gap_doi"] = has & ((ratio > 1.8) | (ratio < 0.55))
print(f"Lệch > 20%: {F.gia_lech_20pct.sum():,} ({F.gia_lech_20pct.sum() / has.sum():.2%} số đọc được); lệch gấp đôi trở lên: {F.gia_lech_gap_doi.sum():,}")
show(F.gia_lech_gap_doi.values, "Giá văn bản lệch cột giá gấp đôi trở lên", 12)

# ---------- (3) diện tích: sàn hay đất ----------
DT_DAT = re.compile(r"(?:dt|diện tích|s)\s*(?:đất|dat|lô|nền)\s*[:=\-]?\s*(\d{1,4}(?:[.,]\d{1,2})?)\s*m")
DT_SAN = re.compile(r"(?:dt|diện tích)\s*(?:sàn|sử dụng|xây dựng|sd\b)|\bdtsd\b|\bdts\b")
dat = np.array([float(m.group(1).replace(",", ".")) if (m := DT_DAT.search(t)) else np.nan for t in txt])
r = d.area.values / dat
hd = nha & ~np.isnan(dat)
print(f"\nTin nhà có ghi rõ diện tích đất: {hd.sum():,}; có nhắc diện tích sàn/sử dụng: {sum(bool(DT_SAN.search(t)) for t, n in zip(txt, nha) if n):,}")
print(f"  Cột area / diện tích đất trong văn bản: bằng nhau (±5%) {np.mean(np.abs(r[hd] - 1) <= .05):.1%}; lớn hơn > 1,3 lần {np.mean(r[hd] > 1.3):.1%}; nhỏ hơn < 0,7 lần {np.mean(r[hd] < .7):.1%}")
F["dt_la_san"] = nha & ~np.isnan(dat) & (r > 1.3)
show(F.dt_la_san.values, "Nhà: cột diện tích lớn hơn 1,3 lần diện tích đất ghi trong văn bản (có thể là diện tích sàn)")
print(f"  Trung vị giá/m²: nghi diện tích sàn {ppm[F.dt_la_san].median():.1f} | nhà còn lại có ghi diện tích đất {ppm[hd & ~F.dt_la_san.values].median():.1f} triệu/m²")

# ---------- (4) tin nhiều lô, nhiều căn ----------
MULTI = re.compile(r"tổng hợp các|nhiều lô|\b(?:\d{1,2}|hai|ba) lô (?:liền|đất)|bán cặp|cặp đất|cặp lô|giỏ hàng|danh sách (?:căn|lô)|\d{2,} căn")
F["nhieu_lo"] = [bool(MULTI.search(t)) for t in txt]
show(F.nhieu_lo.values, "Tin có dấu hiệu nhiều lô/nhiều căn", 8)

# ---------- (5) tin dự án (giá chủ đầu tư, nhà chưa xây) ----------
PROJ = re.compile(r"chủ đầu tư|mở bán|booking|giỏ hàng|chiết khấu|bàn giao|tiến độ thanh toán|ân hạn")
F["tin_du_an"] = [bool(PROJ.search(t)) for t in txt]
show(F.tin_du_an.values, "Tin dự án", 6)
print(f"  Trung vị giá/m²: tin dự án {ppm[F.tin_du_an].median():.1f} | còn lại {ppm[~F.tin_du_an].median():.1f} triệu/m²")

# ---------- ảnh hưởng tới sai số mô hình mốc ----------
o = pd.read_parquet("results/w2/oof_baseline.parquet").sort_values("scope_row")
e = np.abs(o["fold_unit|M6"].values - o.y.values)
print("\nSai số tuyệt đối trung bình trên thang ln (mô hình M6, kịch bản đường chưa thấy):")
print(f"  toàn bộ: {e.mean():.3f}")
for c in ["thue_tieu_de", "thue_gia_thap", "gia_lech_20pct", "gia_lech_gap_doi", "dt_la_san", "nhieu_lo", "tin_du_an"]:
    m = F[c].values
    if m.any():
        print(f"  {c}: có cờ {e[m].mean():.3f} (n={m.sum():,}) | không cờ {e[~m].mean():.3f}")
y, p = o.y.values, o["fold_unit|M6"].values
r2 = lambda k: 1 - ((y[k] - p[k]) ** 2).sum() / ((y[k] - y[k].mean()) ** 2).sum()
bad = F[["thue_tieu_de", "thue_gia_thap", "gia_lech_gap_doi"]].any(axis=1).values
print(f"R² toàn bộ {r2(np.ones(len(y), bool)):.4f}; bỏ tin thuê nghi ngờ và giá lệch gấp đôi ({bad.sum():,} tin) {r2(~bad):.4f}")
worst = np.argsort(-(e))[:12]
print("\n12 tin mô hình sai nhiều nhất:")
for i in worst:
    print(f"  [{F.id[i]}] thực {ppm[i]:.1f} | dự đoán {np.exp(p[i]):.1f} tr/m² | {d.price_vnd[i] / 1e9:.2f} tỷ, {d.area[i]} m², {d.street_name[i]}, {d.ward_name[i]} | {str(d['name'][i])[:70]}")
F.to_parquet("results/w2/data_flags.parquet")
print("\nĐã lưu results/w2/data_flags.parquet:", F.shape)

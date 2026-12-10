# decision_log điểm 368: chuyển nguyên văn từ thư mục tạm của một phiên trước (26/11/2026) vào src/w4/; nội dung không đổi. Chạy: python src/w4/vi_du_v8.py → cache/w4/vi_du_v8.md
# Ví dụ tin v8 (7e) tốt lên / tệ đi nhiều nhất so với v7, OOF s42, phần CV. Chỉ đọc file có sẵn, không học mô hình.
# Chạy từ thư mục gốc dự án: PYTHONIOENCODING=utf-8 C:/Users/ADMIN/miniconda3/python.exe <script>
import re, unicodedata, numpy as np, pandas as pd

NFC = lambda s: unicodedata.normalize("NFC", str(s))
v7 = pd.read_parquet("results/w2/oof_p1/w4_2b_D_txt__fold_don_vi_s42.parquet")
v8 = pd.read_parquet("results/w2/oof_p1/w6_7e__fold_don_vi_s42.parquet")
vb = pd.read_parquet("cache/w4/2b_van_ban_che.parquet")
assert (v7.id.values == v8.id.values).all() and np.allclose(v7.y, v8.y) and (vb.id.values == v7.id.values).all()

# chỉ giữ các tin phần CV (id có trong OOF) ngay sau khi đọc
S = pd.read_parquet("data/processed/df_scope_p1.parquet",
                    columns=["id", "ppm", "property_type_name", "district_name", "ward_name", "street_name"])
S = S[S.id.isin(set(v7.id))].drop_duplicates("id").set_index("id").loc[v7.id].reset_index()
assert np.allclose(np.exp(v7.y.values), S.ppm.values)

D = pd.DataFrame({"id": v7.id, "y": v7.y, "p7": v7.pred, "p8": v8.pred, "txt": vb.van_ban.map(NFC)})
D = pd.concat([D, S.drop(columns="id")], axis=1)
D["e7"] = (D.y - D.p7).abs(); D["e8"] = (D.y - D.p8).abs(); D["giam"] = D.e7 - D.e8

# Che tên đường trong văn bản: mọi tên đường (≥ 2 từ) của phần CV và tên đường của chính tin,
# trừ tên trùng tên quận/phường (giữ để đọc được vị trí hành chính).
hc = {NFC(x).lower() for x in pd.concat([S.district_name, S.ward_name]).dropna().unique()}
hc |= {re.sub(r"^(phường|xã|quận|huyện)\s+", "", x) for x in hc}
import json
osm = json.load(open("data/external/osm/osm_named_highways_danang.json", encoding="utf-8"))["elements"]
nguon = list(S.street_name.dropna().unique()) + [(e.get("tags") or {}).get("name") for e in osm]
ten = {re.sub(r"^(đường|phố|kiệt|hẻm|ngõ)\s+[\d/]*\s*", "", NFC(x).lower().strip()) for x in nguon if x}
ten = {re.sub(r"\s+\d+[a-z]?$", "", t) for t in ten}          # "sơn thủy 5" → "sơn thủy" (số đã bị che trong văn bản)
# hai kiểu bỏ dấu: "hòa"/"hoà", "thủy"/"thuỷ"
CU = {"òa": "oà", "óa": "oá", "ỏa": "oả", "õa": "oã", "ọa": "oạ", "òe": "oè", "óe": "oé", "ỏe": "oẻ", "õe": "oẽ", "ọe": "oẹ",
      "ùy": "uỳ", "úy": "uý", "ủy": "uỷ", "ũy": "uỹ", "ụy": "uỵ"}
def bien_the(t):
    a, b = t, t
    for k, v in CU.items(): a = a.replace(k, v); b = b.replace(v, k)
    return {t, a, b}
ten = set().union(*[bien_the(t) for t in ten])
CHUNG = {"trung tâm", "khu phố", "nối dài", "đô thị", "hành chính", "khu đô thị", "du lịch", "công nghiệp", "khu công nghiệp"}
ten = sorted({t for t in ten if len(t.split()) >= 2 and t not in hc and t not in CHUNG}, key=len, reverse=True)
PAT = re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, ten)) + r")(?!\w)", re.IGNORECASE)

def che_duong(t, own):
    t = PAT.sub("<tên đường>", t)
    if isinstance(own, str) and own.strip():                      # tên đường của chính tin, kể cả tên 1 từ
        o = re.sub(r"^(đường|phố)\s+", "", NFC(own).strip(), flags=re.I)
        if o.lower() not in hc and len(o) >= 3:
            t = re.sub(r"(?<!\w)" + re.escape(o) + r"(?!\w)", "<tên đường>", t, flags=re.I)
    return t

def vn(x, f): return format(x, f).replace(",", "§").replace(".", ",").replace("§", ".")

def nhom(t): return "đất" if t == "Đất" else "nhà"

def bang(X, tieu_de):
    out = [f"## {tieu_de}\n"]
    for i, r in enumerate(X.itertuples(), 1):
        t = che_duong(r.txt, r.street_name).replace("\n", " ")
        t = re.sub(r"\s+", " ", t).strip()
        t = t[:300] + ("…" if len(t) > 300 else "")
        out.append(f"### {i}. `{r.id}`: {nhom(r.property_type_name)} ({r.property_type_name}); {r.district_name}, {r.ward_name}\n")
        out.append(f"- Giá rao: **{vn(r.ppm, ",.1f")}** triệu/m² (ln {vn(r.y, ".3f")})")
        out.append(f"- Dự đoán v7: {vn(np.exp(r.p7), ",.1f")} triệu/m² (ln {vn(r.p7, ".3f")}; |sai số ln| {vn(r.e7, ".3f")})")
        out.append(f"- Dự đoán v8: {vn(np.exp(r.p8), ",.1f")} triệu/m² (ln {vn(r.p8, ".3f")}; |sai số ln| {vn(r.e8, ".3f")})")
        out.append(f"- |Sai số ln| giảm: **{vn(r.giam, "+.3f")}**")
        out.append(f"- Văn bản đã che (300 ký tự đầu):\n\n  > {t}\n")
    return out

tot = D.sort_values("giam", ascending=False).head(15)
te = D.sort_values("giam").head(5)
L = ["# Ví dụ tin: v8 (7e) so với v7, OOF s42 (phần CV)\n",
     "- Nguồn: `results/w2/oof_p1/w4_2b_D_txt__fold_don_vi_s42.parquet` (v7), `results/w2/oof_p1/w6_7e__fold_don_vi_s42.parquet` (v8); "
     "văn bản `cache/w4/2b_van_ban_che.parquet`; cột tin từ `data/processed/df_scope_p1.parquet` (chỉ tin phần CV).",
     f"- Số tin phần CV: {vn(len(D), ",")}. Tiêu chí: hiệu |y − v7| − |y − v8| trên thang ln(giá/m²); dương = v8 tốt hơn.",
     f"- Toàn phần CV: v8 tốt hơn ở {vn((D.giam > 0).mean(), ".1%")} tin; trung vị hiệu {vn(D.giam.median(), "+.4f")}; "
     f"MAE ln v7 {vn(D.e7.mean(), ".4f")}, v8 {vn(D.e8.mean(), ".4f")}.",
     "- Giá và dự đoán: triệu đồng/m² (exp của ln).",
     "- **Tên đường đã thay bằng `<tên đường>`** (mọi tên đường ≥ 2 từ trong phần CV, cộng tên đường của chính tin; giữ tên quận/phường). "
     "Văn bản gốc của v8 vẫn chứa tên đường, nên lý do mô hình đổi dự đoán có thể nằm ở phần đã che này.",
     "- File ở `cache/` (không vào git); không phải phép thử.\n"]
L += bang(tot, "15 tin v8 giảm sai số nhiều nhất")
L += bang(te, "5 tin v8 tệ đi nhiều nhất")
open("cache/w4/vi_du_v8.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L[:7]))
print("tot:", tot[["id", "giam", "property_type_name", "ward_name"]].to_string())
print("te:", te[["id", "giam", "property_type_name", "ward_name"]].to_string())
print("số tên đường dùng để che:", len(ten))

# Tuần 4, việc 1 (phép ĐO, không phải phép thử; không học mô hình): mức sẵn sàng của dữ liệu cho chung cư Đà Nẵng, Hà Nội, TP. HCM.
# Chỉ đọc: data/raw/danang_raw.parquet, 10 shard dữ liệu thô trong bộ nhớ đệm Hugging Face, OSM đã tải cho Đà Nẵng. Không tải, không cài gì.
# Nhà đất Đà Nẵng: thống kê trên PHẦN CV (bỏ tập kiểm tra cuối). Chung cư chưa có tập kiểm tra cuối: chỉ đếm mô tả, không học gì.
# Tên dự án và các cặp khớp lỏng KHÔNG ghi vào kho: ghi vào thư mục tạm truyền qua đối số (mặc định không ghi).
# Chạy: PYTHONIOENCODING=utf-8 python src/w4/do_san_sang.py [thư_mục_tạm]
import glob, json, os, re, sys, unicodedata, difflib, hashlib
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L

TMP = Path(sys.argv[1]) if len(sys.argv) > 1 else None
OUT = Path("results/w4"); OUT.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_do_san_sang.txt", "w", encoding="utf-8")
R = {}                                                                    # mọi số → results/w4/do_san_sang.json


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)


NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
CC = "Căn hộ chung cư"
LO, HI = 0.5, 1500.0
SHARDS = sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")))


def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower())
    return "".join(ch for ch in x if unicodedata.category(ch) != "Mn").replace("đ", "d")


def norm_proj(x):
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()


def ty_le_co(df, cols):
    out = {}
    for c in cols:
        v = df[c]
        if v.dtype == object or str(v.dtype).startswith(("str", "string")):
            ok = ~L.blank(v.astype(object))
        else:
            ok = pd.to_numeric(v, errors="coerce").fillna(0) > 0
        out[c] = round(float(ok.mean()) * 100, 2)
    return out


# ====================== 1a. Chung cư Đà Nẵng ======================
say("===== 1a. Chung cư Đà Nẵng =====")
raw = pd.read_parquet("data/raw/danang_raw.parquet")
raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce")
raw["published_at"] = pd.to_datetime(raw["published_at"], format="ISO8601", errors="coerce")
raw["ppm"] = raw.price_vnd / raw.area / 1e6
raw["raw_row"] = raw.index
m0 = pd.Series(True, index=raw.index)
m1 = m0 & ~L.is_rent(raw["name"])
m2 = m1 & (raw.property_type_name == CC)
m3 = m2 & (raw.price_vnd > 0) & (raw.area > 0)
co_duong, co_phuong = ~L.blank(raw.street_name), ~L.blank(raw.ward_name)
co_da = ~L.blank(raw.project_name)
m4 = m3 & co_duong & co_phuong
m4b = m3 & co_phuong & (co_duong | co_da)                                  # phương án: đủ phường và (đường hoặc dự án)
m5 = m4 & (raw.ppm >= LO) & (raw.ppm <= HI)
m5b = m4b & (raw.ppm >= LO) & (raw.ppm <= HI)
d7 = raw[m5].reset_index(drop=True)
k7 = L.dedup(d7, strict=True, numeric_guard=True)
d7b = raw[m5b].reset_index(drop=True)
k7b = L.dedup(d7b, strict=True, numeric_guard=True)
FN = pd.read_csv("results/w2/funnel_p1.csv", encoding="utf-8-sig")
pheu = [("0. Toàn bộ Đà Nẵng", int(m0.sum())), ("1. Loại tin cho thuê", int(m1.sum())), ("2. Chỉ giữ căn hộ chung cư", int(m2.sum())),
        ("3. Giá > 0 và diện tích > 0", int(m3.sum())), ("4. Đủ tên đường và phường", int(m4.sum())),
        ("5. Giá/m² trong [0,5; 1.500]", int(m5.sum())), ("6. Diện tích sàn (chỉ áp cho nhà): không áp", int(m5.sum())),
        ("7. Khử trùng lặp quy tắc A", len(k7))]
say("Phễu chung cư (cùng quy tắc p1_build_scope, bước 2 đổi thành chỉ giữ chung cư):")
for (b, n), nd in zip(pheu, FN.sau.tolist()):
    say(f"   {b:45s} {n:>8,} | nhà đất cùng bước: {nd:,}")
say(f"   Phương án bước 4 nới (đủ phường và (đường hoặc tên dự án)): sau bước 4 {int(m4b.sum()):,}; sau bước 5 {int(m5b.sum()):,}; sau khử trùng {len(k7b):,}")
say(f"   Sau bước 3: thiếu tên đường {int((m3 & ~co_duong).sum()):,}; thiếu phường {int((m3 & ~co_phuong).sum()):,}; "
    f"thiếu đường nhưng có tên dự án {int((m3 & ~co_duong & co_da).sum()):,}")
say(f"   Bước 5 loại: dưới {LO:g} {int((m4 & (raw.ppm < LO)).sum())}, trên {HI:g} {int((m4 & (raw.ppm > HI)).sum())}")
R["1a_pheu"] = pheu; R["1a_pheu_noi"] = dict(sau4=int(m4b.sum()), sau5=int(m5b.sum()), sau7=len(k7b))

COT = ["name", "description", "district_name", "ward_name", "street_name", "project_name", "price", "area", "floor_count", "frontage_width",
       "house_depth", "road_width", "bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "published_at"]
g = pd.read_parquet("results/w2/groups_p1.parquet"); lock = set(pd.read_csv("W2/eval/lockbox_ids.csv").scope_row)
S = pd.read_parquet("data/processed/df_scope_p1.parquet"); Scv = S.iloc[sorted(set(g.scope_row) - lock)]
fill = pd.DataFrame({"chung_cu_sau_khu_trung": ty_le_co(k7, COT), "nha_dat_phan_CV": ty_le_co(Scv, COT)})
say("Tỉ lệ có giá trị (%; số: > 0):\n" + fill.to_string())
fill.to_csv(OUT / "do_san_sang_ty_le_co.csv", encoding="utf-8-sig")
q = [0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]
pp = pd.DataFrame({"chung_cu": k7.ppm.quantile(q), "nha_dat_CV": Scv.ppm.quantile(q)})
say("Giá/m² (triệu đồng/m²), phân vị:\n" + pp.round(1).to_string())
say(f"   chung cư: trung bình {k7.ppm.mean():.1f}; độ lệch thang gốc {k7.ppm.skew():.2f}, thang log {np.log(k7.ppm).skew():.2f}; "
    f"diện tích trung vị {k7.area.median():.0f} m² (p5 {k7.area.quantile(.05):.0f}, p95 {k7.area.quantile(.95):.0f})")
R["1a_gia_m2"] = pp.round(2).to_dict()

pj = k7.project_name.fillna("").map(NFC)
co = pj != ""
pn = pj[co].map(norm_proj)
vc = pn.value_counts()
say(f"Tên dự án (sau khử trùng lặp): {int(co.sum()):,}/{len(k7):,} tin ({co.mean():.1%}); {pj[co].str.lower().nunique():,} tên gốc → {len(vc):,} tên chuẩn hóa")
say(f"   mức tập trung: 10 dự án lớn nhất {vc.head(10).sum() / vc.sum():.1%} số tin có tên dự án; dự án ≥ 10 tin {int((vc >= 10).sum())} "
    f"(chứa {vc[vc >= 10].sum() / vc.sum():.1%} tin); dự án 1 tin {int((vc == 1).sum())}; tin/dự án trung vị {vc.median():.0f}")
pw = k7[co].assign(p=pn).groupby("p").ward_name.nunique()
say(f"   dự án có tin ở ≥ 2 phường: {int((pw >= 2).sum())}/{len(pw)} (chứa {k7[co].assign(p=pn).p.isin(pw.index[pw >= 2]).mean():.1%} tin có tên dự án)")
R["1a_du_an"] = dict(tin_co=int(co.sum()), tin=len(k7), ty_le=round(float(co.mean()), 4), so_du_an_chuan_hoa=len(vc), top10=round(float(vc.head(10).sum() / vc.sum()), 4),
                    du_an_ge10=int((vc >= 10).sum()), du_an_1tin=int((vc == 1).sum()), du_an_nhieu_phuong=int((pw >= 2).sum()))

# khớp OSM sẵn có: tên của mọi phần tử trong 4 lớp đã tải
ten = {}
for f in glob.glob("data/external/osm/features/*.json"):
    for e in json.load(open(f, encoding="utf-8"))["elements"]:
        t = e.get("tags", {})
        for k in ("name", "name:vi", "name:en", "alt_name", "old_name"):
            if t.get(k):
                kk = norm_proj(t[k])
                if len(kk) >= 3:
                    ten.setdefault(kk, (t[k], Path(f).stem, t.get("building") or t.get("landuse") or t.get("amenity") or t.get("tourism") or ""))
keys = list(ten)
dung, long_ = {}, {}
for p in vc.index:
    if p in ten:
        dung[p] = ten[p]; continue
    if len(p) < 4: continue
    cand = [k for k in keys if (len(p) >= 6 and (p in k or (len(k) >= 6 and k in p)))]
    if not cand:
        cand = difflib.get_close_matches(p, keys, n=1, cutoff=0.85)
    if cand:
        long_[p] = (cand[0], ten[cand[0]])
w = lambda S_: vc[list(S_)].sum() / vc.sum() if len(S_) else 0.0
say(f"   khớp OSM (tên trong 4 lớp đã tải: {len(ten):,} tên): ĐÚNG {len(dung)}/{len(vc)} dự án ({len(dung) / len(vc):.1%}), theo tin {w(dung):.1%}; "
    f"LỎNG thêm {len(long_)} dự án, theo tin {w(long_):.1%}")
R["1a_osm"] = dict(du_an=len(vc), khop_dung=len(dung), tin_khop_dung=round(float(w(dung)), 4), khop_long=len(long_), tin_khop_long=round(float(w(long_)), 4))
if TMP:
    TMP.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([dict(du_an_chuan_hoa=p, so_tin=int(vc[p]), ten_osm=v[1][0], lop=v[1][1], loai=v[1][2], khoa_osm=v[0]) for p, v in long_.items()]
                 ).sort_values("so_tin", ascending=False).to_csv(TMP / "khop_long.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([dict(du_an_chuan_hoa=p, so_tin=int(vc[p]), ten_osm=v[0], lop=v[1], loai=v[2]) for p, v in dung.items()]
                 ).sort_values("so_tin", ascending=False).to_csv(TMP / "khop_dung.csv", index=False, encoding="utf-8-sig")
    vc.rename("so_tin").to_csv(TMP / "du_an_chung_cu.csv", encoding="utf-8-sig")

# đặc trưng riêng của chung cư trong văn bản (regex thô, chưa kiểm tay)
tx = (k7["name"].fillna("") + " " + k7.description.fillna("")).str.lower()
for k, p in [("tầng của căn (vd 'tầng 12', 'tầng cao')", r"tầng\s*(\d{1,2}|cao|trung|thấp)\b"), ("view (biển/sông/thành phố)", r"view"),
             ("sổ hồng/sổ đỏ/lâu dài", r"sổ\s*(hồng|đỏ)|lâu dài"), ("số căn hộ/mã căn (vd 'căn 12a05')", r"\bcăn\s*[a-z]?\d{2,4}")]:
    say(f"   văn bản có {k}: {tx.str.contains(p, regex=True).mean():.1%}")

# ====================== 1b. Hà Nội, TP. HCM ======================
say("\n===== 1b. Hà Nội, TP. HCM (nhà đất và chung cư) =====")
COLS = ["name", "description", "property_type_name", "province_name", "district_name", "ward_name", "street_name", "project_name", "price", "area", "published_at"]
for prov, tag in [("Hà Nội", "hn"), ("Hồ Chí Minh", "hcm"), ("Đà Nẵng", "dn")]:
    parts = []
    for f in SHARDS:
        df = pd.read_parquet(f, columns=COLS, filters=[("province_name", "==", prov)])
        if not len(df): continue
        df["price_vnd"] = pd.to_numeric(df["price"], errors="coerce")
        df["published_at"] = pd.to_datetime(df["published_at"], format="ISO8601", errors="coerce")
        df = df[~L.is_rent(df["name"])]
        df["k_desc"] = df.description.map(lambda s: (lambda x: hashlib.md5(x.encode()).digest() if len(x) >= 50 else None)(L.norm_text(s, keep_digits=True)))
        parts.append(df.drop(columns=["description", "price", "province_name"]))
    D = pd.concat(parts, ignore_index=True); del parts
    D["nhom"] = np.where(D.property_type_name == CC, "chung_cu", np.where(D.property_type_name.isin(L.KEEP_TYPES), "nha_dat", "khac"))
    D["ppm"] = D.price_vnd / D.area / 1e6
    out = {"sau_buoc1": int(len(D))}
    for nh in ["nha_dat", "chung_cu"]:
        x = D[D.nhom == nh]
        x3 = x[(x.price_vnd > 0) & (x.area > 0)]
        cd, cp, cda = ~L.blank(x3.street_name), ~L.blank(x3.ward_name), ~L.blank(x3.project_name)
        x4 = x3[cd & cp]
        x5 = x4[(x4.ppm >= LO) & (x4.ppm <= HI)].reset_index(drop=True)
        x7 = L.dedup(x5.assign(description=""), strict=True, numeric_guard=True, use_desc=False) if False else None
        # khử trùng lặp quy tắc A với khóa mô tả đã băm (như src/w2/do_hcm_hn.py)
        street = x5.street_name.fillna("").str.strip().str.lower(); ward = x5.ward_name.fillna("").str.strip().str.lower()
        k_attr = [None if L.RE_NUM_STREET.match(s) else (s, w_, p, a) for s, w_, p, a in zip(street, ward, x5.price_vnd, x5.area)]
        lab = L.components(len(x5), [list(x5.k_desc), k_attr])
        n7 = int(pd.Series(lab).nunique())
        o = dict(sau_buoc2=len(x), sau_buoc3=len(x3), co_duong=round(float(cd.mean()), 4), co_phuong=round(float(cp.mean()), 4), co_du_an=round(float(cda.mean()), 4),
                 sau_buoc4=len(x4), sau_buoc5=len(x5), sau_khu_trung=n7,
                 gia_m2_trung_vi=round(float(x5.ppm.median()), 1))
        if nh == "chung_cu":
            o["thieu_duong_co_du_an"] = int((~cd & cda).sum())
            pjn = x3.project_name[cda].map(norm_proj); vcp = pjn.value_counts()
            o["so_du_an"] = int(len(vcp)); o["top10_du_an"] = round(float(vcp.head(10).sum() / vcp.sum()), 4)
        out[nh] = o
        say(f"{prov} | {nh}: sau bước 2 {o['sau_buoc2']:,}; bước 3 {o['sau_buoc3']:,}; có tên đường {o['co_duong']:.1%}, có phường {o['co_phuong']:.1%}, "
            f"có tên dự án {o['co_du_an']:.1%}; bước 4 {o['sau_buoc4']:,}; bước 5 {o['sau_buoc5']:,}; sau khử trùng {o['sau_khu_trung']:,}; giá/m² trung vị {o['gia_m2_trung_vi']}"
            + (f"; thiếu đường nhưng có dự án {o['thieu_duong_co_du_an']:,}; {o['so_du_an']:,} dự án, 10 lớn nhất {o['top10_du_an']:.1%}" if nh == "chung_cu" else ""))
    # đơn vị hành chính
    X = D[D.nhom != "khac"]
    q_ = X.district_name.fillna("(trống)").map(NFC); p_ = X.ward_name.fillna("(trống)").map(NFC)
    thang = X.published_at.dt.strftime("%Y-%m")
    dau = set(zip(q_[thang <= "2025-08"], p_[thang <= "2025-08"])); cuoi = set(zip(q_[thang >= "2026-01"], p_[thang >= "2026-01"]))
    ten_quan = set(q_.unique())
    trung_ten_quan = p_.isin(ten_quan) & (p_ != "(trống)")
    adm = dict(so_quan=int(q_.nunique()), so_cap_quan_phuong=int(pd.Series(list(zip(q_, p_))).nunique()), so_ten_phuong=int(p_.nunique()),
               tin_thieu_quan=round(float((q_ == "(trống)").mean()), 4), tin_thieu_phuong=round(float((p_ == "(trống)").mean()), 4),
               cap_chi_co_06_08_2025=len(dau - cuoi), cap_chi_co_01_03_2026=len(cuoi - dau),
               tin_phuong_trung_ten_quan=round(float(trung_ten_quan.mean()), 4),
               ten_phuong_lap_o_nhieu_quan=int((pd.DataFrame({"q": q_, "p": p_}).drop_duplicates().p.value_counts() >= 2).sum()))
    out["hanh_chinh"] = adm
    out["quan_top"] = q_.value_counts().head(40).to_dict()
    say(f"   hành chính: {adm}")
    say(f"   quận/huyện (40 tên nhiều tin nhất): {list(out['quan_top'])}")
    if TMP:
        pd.DataFrame({"q": q_, "p": p_}).value_counts().rename("so_tin").to_csv(TMP / f"quan_phuong_{tag}.csv", encoding="utf-8-sig")
    R[f"1b_{tag}"] = out
    del D, X

json.dump(R, open(OUT / "do_san_sang.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
say("\nĐã lưu results/w4/do_san_sang.json, do_san_sang_ty_le_co.csv, log_do_san_sang.txt")
LOG.close()

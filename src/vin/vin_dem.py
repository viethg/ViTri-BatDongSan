# Vinhomes, Pha 1 (docs/vin/PROMPT_PHIEN_PHU_VIN.md mục 7; nhật ký docs/vin/NHAT_KY_VIN.md điểm V1). PHÉP ĐẾM: không học mô hình.
# Giá chỉ dùng ở phễu (giá, diện tích > 0; giá/m² trong [0,5; 1.500] triệu) và khóa khử trùng lặp luật C. Nhận diện, ứng viên tên, bảng hai cấp: KHÔNG dùng giá.
# Phễu và luật C chép từ src/w4/vin_do_nhanh.py (mỗi tỉnh khử trùng lặp trên toàn bộ căn hộ chung cư của tỉnh), rồi mới nhận diện Vinhomes.
# Nhận diện (quyết định 2.2): cột dự án chứa "vinhome"; hoặc cột trống và tiêu đề chứa "vinhome". Thêm: ứng viên tên phân khu/đại đô thị không ghi "Vinhomes" (chờ duyệt).
# Chạy (từ thư mục gốc, mức ưu tiên thấp): python src/vin/vin_dem.py
#   → results/vin/log_vin_dem.txt, results/vin/vin_dem_tinh.csv, results/vin/vin_dem_phan_khu.csv,
#     data/labels/vin/ban_do_ten.csv, data/labels/vin/ung_vien_ten.csv (người dùng duyệt), data/interim/vin/vin_pham_vi_nhap.parquet (không vào git)
import ctypes, glob, os, re, sys, unicodedata
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, "src/lib")
import p1_lib as L
from street_norm import norm_key
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)   # BELOW_NORMAL: máy dùng chung với phiên chính
except Exception: pass

for p in ["results/vin", "data/labels/vin", "data/interim/vin"]: Path(p).mkdir(parents=True, exist_ok=True)
LOG = open("results/vin/log_vin_dem.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
kt = lambda x: re.sub(r"[^a-z0-9]+", " ", bo_dau(x)).strip()                 # khóa tên: bỏ dấu, chữ thường, chỉ chữ/số
nt = lambda s: " " + kt(s) + " "
def norm_proj(x):   # như vin_do_nhanh.py (khóa đơn vị của luật C)
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang|ha noi|hanoi|ho chi minh|hcm|tphcm|sai gon)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
QC = r"mở\s*bán|booking|giỏ\s*hàng|ra\s*mắt|nhận\s*đặt\s*chỗ|giá\s*(?:chỉ\s*)?từ|quỹ\s*căn|suất\s*ngoại\s*giao"   # cờ quảng cáo (decision_log điểm 245)
CC = "Căn hộ chung cư"
SHARDS = sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")))
assert len(SHARDS) == 10
COLS = ["name", "description", "property_type_name", "province_name", "district_name", "ward_name", "street_name", "project_name", "price", "area",
        "floor_count", "bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "published_at"]

# =====================================================================================================
# Bản đồ hai cấp (BẢN NHÁP, người dùng duyệt): khóa tên cột dự án → (đại đô thị, phân khu hoặc None = ghi ở cấp đại đô thị, ghi chú)
# Dựng tay từ danh sách tên cột có "vinhome" (không dùng giá). Tên giống nhau KHÔNG tự gộp, trừ khi chỉ khác tiền tố "phân khu"/"khu đô thị"/"chung cư".
# =====================================================================================================
OP, OP2, OP3, GP, CP, GR, SC, TC, GG, RI, RV = ("Vinhomes Ocean Park", "Vinhomes Ocean Park 2", "Vinhomes Ocean Park 3", "Vinhomes Grand Park", "Vinhomes Central Park",
                                               "Vinhomes Golden River", "Vinhomes Smart City", "Vinhomes Times City", "Vinhomes Global Gate (Cổ Loa)",
                                               "Vinhomes Royal Island", "Vinhomes Riverside")
BAN_DO = {
    "vinhomes ocean park": (OP, None, ""), "the zurich vinhomes ocean park": (OP, "The Zurich", ""),
    "the sapphire 1 vinhomes ocean park": (OP, "The Sapphire 1", ""), "the sapphire 2 vinhomes ocean park": (OP, "The Sapphire 2", ""),
    "the beverly vinhomes ocean park": (OP, "The Beverly", ""), "phan khu the beverly vinhomes ocean park": (OP, "The Beverly", "gộp với 'the beverly vinhomes ocean park' (chỉ khác tiền tố)"),
    "the pavilion vinhomes ocean park": (OP, "The Pavilion", ""),
    "vinhomes ocean park 2 the empire": (OP2, None, "'The Empire' là tên thương mại của Ocean Park 2, không phải phân khu"),
    "phan khu cha la vinhomes ocean park 2 the empire van giang": (OP2, "Chà Là", ""), "phan khu san ho vinhomes ocean park 2 the empire": (OP2, "San Hô", ""),
    "mega complex vinhomes ocean park 2": (OP2, "Mega Complex", ""),
    "vinhomes ocean park 3": (OP3, None, ""), "vinhomes ocean park 3 the crown": (OP3, None, "'The Crown' là tên thương mại của Ocean Park 3"),
    "vinhomes grand park": (GP, None, ""), "the origami vinhomes grand park": (GP, "The Origami", ""), "the beverly vinhomes grand park": (GP, "The Beverly", ""),
    "the rainbow vinhomes grand park": (GP, "The Rainbow", ""), "glory heights vinhomes grand park": (GP, "Glory Heights", ""),
    "the opus one vinhomes grand park": (GP, "The Opus One", ""), "the beverly solari vinhomes grand park": (GP, "The Beverly Solari", "khác The Beverly (không gộp)"),
    "vinhomes central park": (CP, None, ""), "the landmark vinhomes central park": (CP, "The Landmark", "tòa Landmark 81"),
    "shophouse vinhomes central park": (CP, None, "tên ghi 'shophouse' nhưng loại tin là căn hộ"),
    "vinhomes golden river": (GR, None, ""), "the aqua vinhomes golden river": (GR, "The Aqua", ""),
    "vinhomes smart city": (SC, None, ""), "phan khu the sapphire 2 vinhomes smart city": (SC, "The Sapphire 2", ""),
    "the sapphire vinhomes smart city": (SC, "The Sapphire (không số)", "không ghi số phân khu Sapphire 1/2/3; không tự gộp"),
    "phan khu the sapphire 3 vinhomes smart city": (SC, "The Sapphire 3", ""), "phan khu the miami vinhomes smart city": (SC, "The Miami", ""),
    "phan khu the victoria vinhomes smart city": (SC, "The Victoria", ""), "the canopy residences vinhomes smart city": (SC, "The Canopy Residences", ""),
    "the tonkin vinhomes smart city": (SC, "The Tonkin", ""), "phan khu the sakura vinhomes smart city": (SC, "The Sakura", ""),
    "the sakura vinhomes smart city": (SC, "The Sakura", "gộp với 'phan khu the sakura …' (chỉ khác tiền tố)"),
    "khu do thi vinhomes times city": (TC, None, ""), "vinhomes times city park hill": (TC, "Park Hill", ""),
    "vinhomes global gate vinhomes co loa": (GG, None, ""), "the cosmopolitan vinhomes co loa": (GG, "The Cosmopolitan", ""),
    "phan khu miyabi vinhomes royal island": (RI, "Miyabi", ""), "phan khu golf land vinhomes royal island": (RI, "Golf Land", ""),
    "khu do thi vinhomes riverside": (RV, None, ""),
    "vinhomes symphony riverside": (RV, "Symphony", "CẦN DUYỆT: LLM không chắc Symphony thuộc đại đô thị Riverside hay đứng riêng"),
}
DUNG_RIENG = {   # dự án đứng riêng: phân khu = đại đô thị = chính nó
    "vinhomes gardenia": "Vinhomes Gardenia", "vinhomes skylake": "Vinhomes Skylake", "vinhomes west point": "Vinhomes West Point",
    "vinhomes metropolis lieu giai": "Vinhomes Metropolis", "vinhomes green bay": "Vinhomes Green Bay", "vinhomes star city": "Vinhomes Star City",
    "vinhomes nguyen chi thanh": "Vinhomes Nguyễn Chí Thanh", "vinhomes green paradise": "Vinhomes Green Paradise", "vinhomes galaxy": "Vinhomes Galaxy",
    "vinhomes bac ninh": "Vinhomes Bắc Ninh", "vinhomes wonder park dan phuong": "Vinhomes Wonder Park", "vinhomes wonder city": "Vinhomes Wonder City",
    "chung cu vinhomes lo duc tan hoang minh lo duc": "Vinhomes Lò Đúc", "vinhomes sky park bac giang": "Vinhomes Sky Park", "vinhomes green city": "Vinhomes Green City",
    "vinhomes hai van bay": "Vinhomes Hải Vân Bay", "vinhomes green villas": "Vinhomes Green Villas", "vinhomes thang long": "Vinhomes Thăng Long",
    "vinhomes ba ria vung tau": "Vinhomes Bà Rịa Vũng Tàu", "vinhomes golden city vinhomes kinh duong": "Vinhomes Golden City",
    "vinhomes marina cau rao 2": "Vinhomes Marina", "vinhomes long beach can gio": "Vinhomes Long Beach", "vinhomes ha tinh": "Vinhomes Hà Tĩnh",
    "vinhomes new center": "Vinhomes New Center",
}
GHI_CHU_DR = {"vinhomes wonder city": "CẦN DUYỆT: có thể cùng đại đô thị với Wonder Park (cùng Đan Phượng); không tự gộp",
              "vinhomes wonder park dan phuong": "CẦN DUYỆT: có thể cùng đại đô thị với Wonder City (cùng Đan Phượng); không tự gộp",
              "chung cu vinhomes lo duc tan hoang minh lo duc": "CẦN DUYỆT: tên cột kèm 'Tân Hoàng Minh' (chủ đầu tư khác?)",
              "vinhomes galaxy": "CẦN DUYỆT: LLM không nhận ra dự án này"}
for k_, v_ in DUNG_RIENG.items(): BAN_DO[k_] = (v_, "__RIENG__", GHI_CHU_DR.get(k_, ""))
DDT_CO_PK = {v[0] for v in BAN_DO.values() if v[1] not in (None, "__RIENG__")} | {OP2, OP3, CP, GR}   # đại đô thị gồm nhiều phân khu
CHUA_RO = lambda d: f"{d} | (chưa rõ phân khu)"
def hai_cap(k):
    """khóa tên cột → (phân khu, đại đô thị, loại, ghi chú)"""
    if k not in BAN_DO: return None
    d, p, g = BAN_DO[k]
    if p == "__RIENG__": return d, d, "đứng riêng", g
    if p is None: return (CHUA_RO(d), d, "cấp đại đô thị, chưa rõ phân khu", g) if d in DDT_CO_PK else (d, d, "đứng riêng", g)
    return f"{d} | {p}", d, "phân khu", g

# khóa ngắn để tìm ứng viên và đọc tiêu đề (bỏ "vinhomes", bỏ "the"); khóa là địa danh thì không dùng để tìm ứng viên
DDT_KHOA = [("ocean park 3", OP3), ("ocean park 2", OP2), ("ocean park", OP), ("grand park", GP), ("central park", CP), ("golden river", GR), ("smart city", SC),
            ("times city", TC), ("global gate", GG), ("royal island", RI), ("symphony", RV), ("riverside", RV), ("gardenia", "Vinhomes Gardenia"),
            ("skylake", "Vinhomes Skylake"), ("sky lake", "Vinhomes Skylake"), ("west point", "Vinhomes West Point"), ("metropolis", "Vinhomes Metropolis"),
            ("green bay", "Vinhomes Green Bay"), ("star city", "Vinhomes Star City"), ("green paradise", "Vinhomes Green Paradise"), ("galaxy", "Vinhomes Galaxy"),
            ("wonder park", "Vinhomes Wonder Park"), ("wonder city", "Vinhomes Wonder City"), ("sky park", "Vinhomes Sky Park"), ("green city", "Vinhomes Green City"),
            ("hai van bay", "Vinhomes Hải Vân Bay"), ("green villas", "Vinhomes Green Villas"), ("marina", "Vinhomes Marina"), ("long beach", "Vinhomes Long Beach"),
            ("golden city", "Vinhomes Golden City"), ("new center", "Vinhomes New Center")]
DIA_DANH = [("co loa", GG), ("nguyen chi thanh", "Vinhomes Nguyễn Chí Thanh"), ("bac ninh", "Vinhomes Bắc Ninh"), ("lo duc", "Vinhomes Lò Đúc"),
            ("thang long", "Vinhomes Thăng Long"), ("ha tinh", "Vinhomes Hà Tĩnh"), ("ba ria vung tau", "Vinhomes Bà Rịa Vũng Tàu"), ("kinh duong", "Vinhomes Golden City")]
PK_KHOA = {}   # phân khu → khóa ngắn
for k_, (d, p, g) in BAN_DO.items():
    if p not in (None, "__RIENG__"):
        PK_KHOA[f"{d} | {p}"] = re.sub(r"^the ", "", kt(p.replace("(không số)", "")))
def bo_khoa_con(hits):   # "beverly" nằm trong "beverly solari", "sapphire" trong "sapphire 2": giữ khóa dài
    return {h for h in hits if not any(h != o and f" {PK_KHOA[h]} " in f" {PK_KHOA[o]} " for o in hits)}
def pk_trong(text_nt, ddt):
    hits = {pk for pk, kk in PK_KHOA.items() if pk.startswith(ddt + " |") and f" {kk} " in text_nt}
    return bo_khoa_con(hits)
def ddt_tu_tieu_de(t):
    """tiêu đề (khóa) → đại đô thị: khóa ngay sau 'vinhome(s)'; không có thì đúng một đại đô thị nhắc ở bất kỳ đâu; còn lại None."""
    for kk, d in DDT_KHOA + DIA_DANH:
        if re.search(r"\bvinhomes? " + kk + r"\b", t): return d
    h = {d for kk, d in DDT_KHOA if re.search(r"\b" + kk + r"\b", t)}
    return next(iter(h)) if len(h) == 1 else None

# =====================================================================================================
# Lượt 1 (nhẹ): mọi tin; vị trí dòng trong từng mảnh, chỉ số cục bộ theo tỉnh (như hn_pham_vi.py / hcm_pham_vi.py: "n"/"h" + chỉ số)
# =====================================================================================================
say("===== Vinhomes Pha 1: phép đếm (điểm V1) =====")
parts, off, cnt_tinh = [], 0, Counter()
for si, f in enumerate(SHARDS):
    t = pq.read_table(f, columns=["province_name", "property_type_name", "project_name", "name"]).to_pandas()
    t["g"] = off + np.arange(len(t)); off += len(t)
    pv = t.province_name.astype(str).values
    loc = np.empty(len(t), dtype=np.int64)
    for pr in pd.unique(pv):
        m = pv == pr; loc[m] = cnt_tinh[pr] + np.arange(m.sum()); cnt_tinh[pr] += int(m.sum())
    t["chi_so_tinh"] = loc; t["shard"] = si; t["pos"] = np.arange(len(t))
    parts.append(t[t.property_type_name == CC])
A = pd.concat(parts, ignore_index=True); del parts
say(f"Bộ dữ liệu gốc: {off:,} tin, {len(cnt_tinh)} tỉnh; căn hộ chung cư {len(A):,}")
A["k"] = A.project_name.fillna("").map(kt)
A["vin_cot"] = A.k.str.contains("vinhome")
A["vin_td"] = (A.k == "") & A["name"].fillna("").map(bo_dau).str.contains("vinhome")
say(f"Thô (trước phễu): theo cột {int(A.vin_cot.sum()):,}; theo tiêu đề khi cột trống {int(A.vin_td.sum()):,}")
chua = sorted(set(A.k[A.vin_cot]) - set(BAN_DO))
say(f"Tên cột có 'vinhome': {A.k[A.vin_cot].nunique()} khóa; chưa có trong bản đồ: {chua or 'không'}")

# ---------- ứng viên tên không ghi "Vinhomes" (quy tắc ghi trước, không dùng giá) ----------
V0 = A[A.vin_cot].copy()
V0["pk"] = [hai_cap(k)[0] if hai_cap(k) else "" for k in V0.k]; V0["ddt"] = [hai_cap(k)[1] if hai_cap(k) else "" for k in V0.k]
mode = lambda s: Counter(s.fillna("?").astype(str)).most_common(1)[0][0]
# quận phổ biến của từng phân khu/đại đô thị (đọc lại ở lượt 2 vì lượt 1 không có quận)
N0 = A[~A.vin_cot & (A.k != "")]
TEN_N = N0.k.value_counts()
def tim_ung_vien():
    rows = []
    ddt_khoa = {d: [kk for kk, dd in DDT_KHOA if dd == d] for d in {dd for _, dd in DDT_KHOA}}
    for ten, n in TEN_N.items():
        s = f" {ten} "
        for pk, kk in PK_KHOA.items():
            if f" {kk} " in s:
                d = pk.split(" | ")[0]
                rows.append(dict(ten_cot=ten, khop="phân khu" + (" + đại đô thị" if any(x != kk and f" {x} " in s for x in ddt_khoa.get(d, [])) else ""),
                                 khoa=kk, phan_khu_de_xuat=pk, dai_do_thi_de_xuat=d, so_tin_tho=int(n)))
        for kk, d in DDT_KHOA:
            if f" {kk} " in s and not any(r["ten_cot"] == ten and r["dai_do_thi_de_xuat"] == d for r in rows):
                rows.append(dict(ten_cot=ten, khop="đại đô thị", khoa=kk, phan_khu_de_xuat=(CHUA_RO(d) if d in DDT_CO_PK else d), dai_do_thi_de_xuat=d, so_tin_tho=int(n)))
    U = pd.DataFrame(rows)
    # một tên có thể khớp nhiều khóa: giữ khớp dài nhất (khóa con bị khóa dài hơn chứa thì bỏ)
    U["dai_khoa"] = U.khoa.str.len()
    U = U.sort_values(["ten_cot", "dai_khoa"], ascending=[True, False]).drop_duplicates("ten_cot").drop(columns="dai_khoa")
    return U.reset_index(drop=True)
UV = tim_ung_vien()
say(f"Ứng viên tên không có 'vinhome' (thô): {len(UV)} tên cột, {UV.so_tin_tho.sum():,} tin")
uv_k = set(UV.ten_cot)
A["ung_vien"] = A.k.isin(uv_k)

# =====================================================================================================
# Lượt 2 (nặng): mọi căn hộ chung cư của các tỉnh có tin Vinhomes (cột, tiêu đề) hoặc ứng viên; phễu và luật C theo tỉnh
# =====================================================================================================
TINH = sorted(set(A.province_name[A.vin_cot | A.vin_td | A.ung_vien].astype(str)))
say(f"Lượt 2: {len(TINH)} tỉnh: {', '.join(TINH)}")
keep = A[A.province_name.astype(str).isin(TINH)][["shard", "pos", "g", "chi_so_tinh"]]
parts = []
for si, f in enumerate(SHARDS):
    pos = keep.pos[keep.shard == si].values
    t = pq.read_table(f, columns=COLS).take(pos).to_pandas()
    t["g"] = keep.g[keep.shard == si].values; t["chi_so_tinh"] = keep.chi_so_tinh[keep.shard == si].values
    assert (t.property_type_name == CC).all()
    parts.append(t)
R = pd.concat(parts, ignore_index=True); del parts, keep
R["price_vnd"] = pd.to_numeric(R["price"], errors="coerce"); R["published_at"] = pd.to_datetime(R["published_at"], format="ISO8601", errors="coerce")
R["ppm"] = R.price_vnd / R.area / 1e6
R["tinh"] = R.province_name.astype(str); R["k"] = R.project_name.fillna("").map(kt)
R["vin_dong"] = R.k.str.contains("vinhome") | ((R.k == "") & R["name"].fillna("").map(bo_dau).str.contains("vinhome"))   # nhận diện trên dòng (trước khử trùng lặp), để đếm nhóm trộn
say(f"Đọc {len(R):,} tin căn hộ chung cư của {len(TINH)} tỉnh")
PREF = {"Hà Nội": "n", "Hồ Chí Minh": "h"}

def pheu(raw, tinh):
    n0 = len(raw)
    m1 = ~L.is_rent(raw["name"]); m3 = m1 & (raw.price_vnd > 0) & (raw.area > 0)
    m4 = m3 & ~L.blank(raw.ward_name) & (~L.blank(raw.street_name) | ~L.blank(raw.project_name)); m5 = m4 & (raw.ppm >= 0.5) & (raw.ppm <= 1500)
    d = raw[m5].reset_index(drop=True); N = len(d)
    d["vt"] = d.district_name.fillna("").map(NFC) + "|" + d.ward_name.map(NFC)
    d["street_key"] = d.street_name.fillna("").map(lambda s: norm_key(NFC(s)) if NFC(s) else "")
    d["du_an_tin"] = d.project_name.fillna("").map(lambda x: norm_proj(x) if NFC(x) else "")
    d["don_vi_tin"] = np.where(d.du_an_tin != "", "da:" + d.du_an_tin, "dv:" + d.street_key + "|" + d.vt)
    title = d["name"].map(L.norm_title); desc = d.description.map(lambda s: L.norm_text(s, keep_digits=True))
    lab = L.components(N, [[(t, p, a) if t else None for t, p, a in zip(title, d.price_vnd, d.area)],
                           [(x, int(np.floor(a))) if len(x) >= 50 else None for x, a in zip(desc, d.area)],
                           [(x, int(np.floor(a + 0.5))) if len(x) >= 50 else None for x, a in zip(desc, d.area)],
                           list(zip(d.don_vi_tin, d.price_vnd, d.area))])
    d["nhom_C"] = lab
    kc = d.sort_values("published_at", kind="stable").drop_duplicates("nhom_C", keep="last").reset_index(drop=True)
    kc["n_ban_sao"] = kc.nhom_C.map(d.nhom_C.value_counts()).values
    # nhóm trộn: có tin Vinhomes và tin không Vinhomes (nhận diện trên dòng)
    gv = d.groupby("nhom_C").vin_dong.agg(["any", "all"])
    tron = gv[gv["any"] & ~gv["all"]].index
    mat = int((kc.nhom_C.isin(tron) & ~kc.vin_dong).sum())   # nhóm có tin Vinhomes nhưng tin được giữ không Vinhomes
    vin_m = lambda m: int(raw.vin_dong[m].sum())
    st = dict(tinh=tinh, cc_0=n0, cc_1=int(m1.sum()), cc_3=int(m3.sum()), cc_4=int(m4.sum()), cc_5=int(m5.sum()), cc_C=len(kc),
              vin_dong_0=vin_m(slice(None)), vin_dong_1=vin_m(m1), vin_dong_3=vin_m(m3), vin_dong_4=vin_m(m4), vin_dong_5=vin_m(m5),
              nhom_tron=len(tron), nhom_tron_giu_khong_vin=mat)
    return kc, st

ST, KEPT = [], []
for tinh in TINH:
    raw = R[R.tinh == tinh].reset_index(drop=True)
    kc, st = pheu(raw, tinh); ST.append(st)
    kc["id_vin"] = "v" + kc.g.astype(str)
    kc["id_tinh"] = (PREF.get(tinh, "?") + kc.chi_so_tinh.astype(str)) if tinh in PREF else ""
    kc["vin_cot"] = kc.k.str.contains("vinhome")
    kc["vin_td"] = (kc.k == "") & kc["name"].fillna("").map(bo_dau).str.contains("vinhome")
    kc["vin"] = kc.vin_cot | kc.vin_td
    kc["ung_vien"] = ~kc.vin & kc.k.isin(uv_k)
    kc["chi_mo_ta"] = ~kc.vin & ~kc.ung_vien & kc.description.fillna("").map(bo_dau).str.contains("vinhome")
    st.update(vin=int(kc.vin.sum()), vin_cot=int(kc.vin_cot.sum()), vin_td=int(kc.vin_td.sum()), ung_vien=int(kc.ung_vien.sum()), chi_mo_ta=int(kc.chi_mo_ta.sum()))
    KEPT.append(kc[kc.vin | kc.ung_vien].copy())
    del raw, kc
del R
S = pd.concat(KEPT, ignore_index=True); del KEPT
T = pd.DataFrame(ST)
say("\n=== Phễu theo tỉnh (căn hộ chung cư toàn tỉnh → … → luật C; rồi nhận diện Vinhomes trên tin được giữ) ===")
for r in T.itertuples():
    say(f"  {r.tinh}: {r.cc_0:,} → bỏ thuê {r.cc_1:,} → giá, dt > 0 {r.cc_3:,} → phường và (đường hoặc dự án) {r.cc_4:,} → giá/m² [0,5; 1.500] {r.cc_5:,} "
        f"→ luật C {r.cc_C:,} | Vinhomes {r.vin:,} [cột {r.vin_cot:,}; tiêu đề {r.vin_td:,}] | ứng viên {r.ung_vien:,} | chỉ nhắc trong mô tả (không tính) {r.chi_mo_ta:,}")
    say(f"      tin Vinhomes trên dòng qua từng bước: {r.vin_dong_0:,} → {r.vin_dong_1:,} → {r.vin_dong_3:,} → {r.vin_dong_4:,} → {r.vin_dong_5:,}; "
        f"nhóm luật C trộn Vinhomes/không Vinhomes {r.nhom_tron:,} (tin được giữ không Vinhomes: {r.nhom_tron_giu_khong_vin:,})")
for tp, cu in [("Hà Nội", 11024), ("Hồ Chí Minh", 6056)]:
    v = int(T.set_index("tinh").vin[tp]); say(f"  Kiểm khớp phép đo 25/11: {tp} {v:,} (25/11: {cu:,}) → {'KHỚP' if v == cu else 'LỆCH'}")

# ---------- hai cấp tên ----------
S["nguon"] = np.where(S.vin_cot, "cột", np.where(S.vin_td, "tiêu đề", "ứng viên"))
uvm = UV.set_index("ten_cot")
pk, dd, loai = [], [], []
tnt = (S["name"].fillna("")).map(nt)
for k, nguon, t in zip(S.k, S.nguon, tnt):
    if nguon == "cột":
        h = hai_cap(k)
        if h: pk.append(h[0]); dd.append(h[1]); loai.append(h[2])
        else: pk.append(""); dd.append(""); loai.append("chưa ánh xạ")
    elif nguon == "ứng viên":
        pk.append(uvm.phan_khu_de_xuat[k]); dd.append(uvm.dai_do_thi_de_xuat[k]); loai.append("ứng viên (chờ duyệt)")
    else:
        d = ddt_tu_tieu_de(t.strip())
        if d is None: pk.append(""); dd.append(""); loai.append("tiêu đề: không xác định đại đô thị")
        else:
            h = pk_trong(t, d)
            if len(h) == 1: pk.append(next(iter(h))); loai.append("tiêu đề: phân khu")
            else: pk.append(CHUA_RO(d) if d in DDT_CO_PK else d); loai.append("tiêu đề: cấp đại đô thị")
            dd.append(d)
S["phan_khu"], S["dai_do_thi"], S["loai_ten"] = pk, dd, loai
say("\n=== Hai cấp tên (bản nháp) ===")
say("  Loại gán (tin Vinhomes, không tính ứng viên): " + "; ".join(f"{k} {v:,}" for k, v in S[S.vin].loai_ten.value_counts().items()))
# đo (không áp): tin ghi ở cấp đại đô thị mà văn bản (tiêu đề + mô tả) nhắc đúng một phân khu của đại đô thị đó
cr = S.vin & S.phan_khu.str.endswith("(chưa rõ phân khu)")
txt = (S["name"].fillna("") + " " + S.description.fillna("")).map(nt)
mot = np.array([len(pk_trong(t, d)) == 1 if c else False for t, d, c in zip(txt, S.dai_do_thi, cr)])
say(f"  Tin Vinhomes ghi ở cấp đại đô thị (chưa rõ phân khu): {int(cr.sum()):,} ({cr.sum() / S.vin.sum():.1%}); "
    f"trong đó văn bản nhắc đúng một phân khu của đại đô thị đó: {int(mot.sum()):,} (chỉ đo, chưa áp)")
for d in sorted(S.dai_do_thi[cr].unique()):
    m = cr & (S.dai_do_thi == d); say(f"    {d}: {int(m.sum()):,} tin chưa rõ phân khu; văn bản nhắc đúng một phân khu {int((m.values & mot).sum()):,}")
S["quang_cao"] = (S["name"].fillna("") + " . " + S.description.fillna("")).map(lambda s: NFC(s).lower()).str.contains(QC, regex=True).astype(int)

# ---------- tỉnh của đại đô thị (tin ghi lệch tỉnh) ----------
V = S[S.vin & (S.dai_do_thi != "")]
tinh_dt = V.groupby("dai_do_thi").tinh.agg(mode)
lech = V[V.tinh.values != tinh_dt.reindex(V.dai_do_thi).values]
say(f"\n  Tin Vinhomes có tỉnh khác tỉnh phổ biến của đại đô thị: {len(lech):,}: " +
    "; ".join(f"{d} ({tinh_dt[d]}) ghi {t} {n}" for (d, t), n in lech.groupby(["dai_do_thi", "tinh"]).size().items()))

# ứng viên: thêm số tin sau phễu, quận/phường phổ biến; đề xuất theo quy tắc ghi trước
quan_dt = V.groupby("dai_do_thi").district_name.agg(mode); quan_pk = V.groupby("phan_khu").district_name.agg(mode)
su = S[S.ung_vien].groupby("k")
UV["so_tin_sau_pheu"] = UV.ten_cot.map(su.size()).fillna(0).astype(int)
qa = A[A.ung_vien].groupby("k").province_name.agg(mode)
UV["tinh"] = UV.ten_cot.map(qa)
UV["quan"] = UV.ten_cot.map(su.district_name.agg(mode)).fillna("(không còn tin sau phễu)")
UV["phuong"] = UV.ten_cot.map(su.ward_name.agg(mode)).fillna("")
UV["quan_cua_vinhomes"] = [quan_pk.get(p, quan_dt.get(d, "")) for p, d in zip(UV.phan_khu_de_xuat, UV.dai_do_thi_de_xuat)]
UV["tinh_cua_vinhomes"] = UV.dai_do_thi_de_xuat.map(tinh_dt)
TU_RONG = r"^(?:phan khu |khu can ho |chung cu |toa |the )*"
def de_xuat(r):
    cung_noi = (r.tinh == r.tinh_cua_vinhomes) and (r.quan == r.quan_cua_vinhomes)
    gon = re.sub(TU_RONG, "", r.ten_cot)
    if r.khop == "phân khu + đại đô thị" and r.tinh == r.tinh_cua_vinhomes: return "thêm", "tên có cả phân khu và đại đô thị, cùng tỉnh"
    if r.khop == "phân khu" and gon == r.khoa and cung_noi: return "thêm", "tên chỉ là tên phân khu, cùng tỉnh và quận"
    if r.khop == "đại đô thị" and gon == r.khoa and cung_noi: return "thêm", "tên chỉ là tên đại đô thị, cùng tỉnh và quận"
    if not cung_noi: return "bỏ", "khác tỉnh hoặc quận: tên trùng với dự án khác"
    return "bỏ", "tên có thêm chữ khác (có thể là dự án khác cùng khu, ví dụ chủ đầu tư khác)"
dx = UV.apply(de_xuat, axis=1)
UV["de_xuat"] = [a for a, b in dx]; UV["ly_do_de_xuat"] = [b for a, b in dx]; UV["quyet_dinh"] = ""; UV["ghi_chu_nguoi_dung"] = ""
UV = UV.sort_values(["de_xuat", "so_tin_sau_pheu", "so_tin_tho"], ascending=[False, False, False])
UV.to_csv("data/labels/vin/ung_vien_ten.csv", index=False, encoding="utf-8-sig")
S["ung_vien_them"] = S.ung_vien & S.k.isin(set(UV.ten_cot[UV.de_xuat == "thêm"]))

# ---------- số đếm theo tỉnh, phân khu ----------
def dem(M, ten):
    g = M.groupby("tinh")
    out = pd.DataFrame({"so_tin": g.size(), "so_dai_do_thi": g.dai_do_thi.nunique(), "so_phan_khu": g.phan_khu.nunique(),
                        "phan_khu_ge_30": g.phan_khu.agg(lambda s: int((s.value_counts() >= 30).sum())),
                        "co_phong_ngu": g.bedroom_count.agg(lambda s: (pd.to_numeric(s, errors="coerce") > 0).mean()),
                        "co_phong_tam": g.bathroom_count.agg(lambda s: (pd.to_numeric(s, errors="coerce") > 0).mean()),
                        "co_huong": g.apply(lambda x: (~L.blank(x.house_direction) | ~L.blank(x.balcony_direction)).mean(), include_groups=False),
                        "co_so_tang_toa": g.floor_count.agg(lambda s: (pd.to_numeric(s, errors="coerce") > 0).mean()),
                        "co_quan": g.district_name.agg(lambda s: (~L.blank(s)).mean()),
                        "quang_cao": g.quang_cao.mean(),
                        "thang_dau": g.published_at.agg(lambda s: s.min().strftime("%Y-%m")), "thang_cuoi": g.published_at.agg(lambda s: s.max().strftime("%Y-%m"))})
    out.insert(0, "nhom", ten)
    return out.sort_values("so_tin", ascending=False)
D1 = dem(S[S.vin & (S.dai_do_thi != "")], "Vinhomes (cột + tiêu đề), có đại đô thị")
D2 = dem(S[(S.vin | S.ung_vien_them) & (S.dai_do_thi != "")], "Vinhomes + ứng viên đề xuất thêm")
DT = pd.concat([D1, D2]).reset_index()
DT["vao_mo_hinh_neu_ge_300"] = DT.so_tin >= 300
DT.merge(T, on="tinh", how="left").to_csv("results/vin/vin_dem_tinh.csv", index=False, encoding="utf-8-sig")
say("\n=== Số đếm theo tỉnh (sau phễu và luật C) ===")
for r in DT.itertuples():
    say(f"  [{r.nhom}] {r.tinh}: {r.so_tin:,} tin, {r.so_dai_do_thi} đại đô thị, {r.so_phan_khu} phân khu ({r.phan_khu_ge_30} phân khu ≥ 30 tin) | "
        f"phòng ngủ {r.co_phong_ngu:.0%}, phòng tắm {r.co_phong_tam:.0%}, hướng {r.co_huong:.0%}, số tầng tòa {r.co_so_tang_toa:.0%}, có quận {r.co_quan:.0%} | "
        f"quảng cáo {r.quang_cao:.1%} | {r.thang_dau} → {r.thang_cuoi} | {'VÀO MÔ HÌNH' if r.vao_mo_hinh_neu_ge_300 else 'chỉ báo số đếm'}")

# phân khu (chỉ tin Vinhomes của tỉnh vào mô hình, chưa tính ứng viên)
TM = list(D1.index[D1.so_tin >= 300])
M = S[S.vin & S.tinh.isin(TM) & (S.dai_do_thi != "")]
P = M.groupby(["tinh", "dai_do_thi", "phan_khu"]).size().rename("so_tin").reset_index().sort_values("so_tin", ascending=False)
P["ti_le_tong"] = P.so_tin / len(M)
P.to_csv("results/vin/vin_dem_phan_khu.csv", index=False, encoding="utf-8-sig")
say(f"\n=== Tỉnh vào mô hình (≥ 300 tin, chưa tính ứng viên): {', '.join(TM)}; tổng {len(M):,} tin; {M.dai_do_thi.nunique()} đại đô thị; {M.phan_khu.nunique()} phân khu ===")
say(f"  Phân khu > 10% tổng số tin (không được rút vào tập khóa): {int((P.ti_le_tong > 0.10).sum())}: " +
    "; ".join(f"{r.phan_khu} {r.so_tin:,} ({r.ti_le_tong:.1%})" for r in P[P.ti_le_tong > 0.10].itertuples()))
say(f"  Phân khu theo cỡ: ≥ 500 tin {int((P.so_tin >= 500).sum())}; 100–499 {int(P.so_tin.between(100, 499).sum())}; 30–99 {int(P.so_tin.between(30, 99).sum())}; "
    f"10–29 {int(P.so_tin.between(10, 29).sum())}; < 10 {int((P.so_tin < 10).sum())}")
dtn = M.groupby("dai_do_thi").agg(so_tin=("tinh", "size"), so_pk=("phan_khu", "nunique"), tinh=("tinh", mode)).sort_values("so_tin", ascending=False)
say("  Đại đô thị: " + "; ".join(f"{d} ({r.tinh}) {r.so_tin:,} tin / {r.so_pk} phân khu" for d, r in dtn.iterrows()))
say(f"  Đại đô thị có ≥ 2 phân khu: {int((dtn.so_pk >= 2).sum())}; đứng riêng hoặc chỉ một nhóm: {int((dtn.so_pk == 1).sum())}")
say("  Theo tỉnh: " + "; ".join(f"{t} {int((M.tinh == t).sum()):,} tin, {M[M.tinh == t].phan_khu.nunique()} phân khu, {M[M.tinh == t].dai_do_thi.nunique()} đại đô thị" for t in TM))
say("\n  Danh sách phân khu (tỉnh vào mô hình):\n" + P.to_string(index=False))

# ---------- file cho người dùng duyệt ----------
# bản đồ tên: mỗi khóa tên cột (cột có 'vinhome') + ứng viên; số tin thô và sau phễu; không có giá
def bien_the(s): return " | ".join(f"{t} ({n})" for t, n in Counter(s.fillna("").map(NFC)).most_common(4))
SA = S.copy()
rows = []
for k, g in SA[(SA.nguon == "cột") | SA.ung_vien_them].groupby("k"):   # ứng viên đề xuất "bỏ" chỉ nằm ở ung_vien_ten.csv
    h = hai_cap(k) if g.nguon.iloc[0] == "cột" else (uvm.phan_khu_de_xuat[k], uvm.dai_do_thi_de_xuat[k], "ứng viên (chờ duyệt ở ung_vien_ten.csv)", "")
    rows.append(dict(khoa_ten_cot=k, bien_the=bien_the(g.project_name), nguon=g.nguon.iloc[0], phan_khu=h[0], dai_do_thi=h[1], loai=h[2],
                     so_tin_tho=int((A.k == k).sum()), so_tin_sau_pheu=len(g), tinh=mode(g.tinh), quan=mode(g.district_name), phuong=mode(g.ward_name),
                     ghi_chu=h[3], duyet=""))
for k in sorted(set(BAN_DO) - set(SA.k)):   # tên có trong bản đồ nhưng không còn tin sau phễu
    h = hai_cap(k)
    rows.append(dict(khoa_ten_cot=k, bien_the="", nguon="cột", phan_khu=h[0], dai_do_thi=h[1], loai=h[2], so_tin_tho=int((A.k == k).sum()), so_tin_sau_pheu=0,
                     tinh=mode(A.province_name[A.k == k]), quan="", phuong="", ghi_chu=h[3], duyet=""))
BD = pd.DataFrame(rows)
tin_dt = BD.groupby("dai_do_thi").so_tin_sau_pheu.sum().sort_values(ascending=False)
ma_dt = {d: f"ĐT{i}" for i, d in enumerate(tin_dt.index, 1)}
pk_n = BD.groupby(["dai_do_thi", "phan_khu"]).so_tin_sau_pheu.sum().reset_index()
pk_n["o"] = pk_n.dai_do_thi.map(lambda d: list(ma_dt).index(d))
pk_n = pk_n.sort_values(["o", "so_tin_sau_pheu"], ascending=[True, False])
ma_pk = {p: f"PK{i}" for i, p in enumerate(pk_n.phan_khu, 1)}
BD.insert(3, "ma_phan_khu", BD.phan_khu.map(ma_pk)); BD.insert(5, "ma_dai_do_thi", BD.dai_do_thi.map(ma_dt))
BD = BD.sort_values(["ma_dai_do_thi", "so_tin_sau_pheu"], key=lambda s: s.map(lambda x: int(x[2:]) if isinstance(x, str) and x.startswith("ĐT") else x) if s.name == "ma_dai_do_thi" else -s)
BD.to_csv("data/labels/vin/ban_do_ten.csv", index=False, encoding="utf-8-sig")
# tin theo tiêu đề: bảng phụ ở log (không có khóa tên cột)
td = S[S.nguon == "tiêu đề"]
say(f"\n  Tin nhận diện theo tiêu đề: {len(td):,}; gán đại đô thị được {int((td.dai_do_thi != '').sum()):,}; " +
    "; ".join(f"{k} {v}" for k, v in td.loai_ten.value_counts().items()))
say(f"\n=== Ứng viên tên (data/labels/vin/ung_vien_ten.csv): {len(UV)} tên; đề xuất thêm {int((UV.de_xuat == 'thêm').sum())} "
    f"({UV[UV.de_xuat == 'thêm'].so_tin_sau_pheu.sum():,} tin sau phễu), bỏ {int((UV.de_xuat == 'bỏ').sum())} ({UV[UV.de_xuat == 'bỏ'].so_tin_sau_pheu.sum():,} tin sau phễu) ===")
say(UV[UV.de_xuat == "thêm"][["ten_cot", "khop", "phan_khu_de_xuat", "so_tin_tho", "so_tin_sau_pheu", "tinh", "quan"]].to_string(index=False))
say(f"\n  Bản đồ tên (data/labels/vin/ban_do_ten.csv): {len(BD)} dòng; {BD.dai_do_thi.nunique()} đại đô thị, {BD.phan_khu.nunique()} phân khu (gồm ứng viên); "
    f"dòng CẦN DUYỆT trong ghi chú: {int(BD.ghi_chu.str.contains('CẦN DUYỆT').sum())}")

keepc = ["ung_vien_them", "id_vin", "id_tinh", "g", "tinh", "district_name", "ward_name", "street_name", "project_name", "k", "name", "description", "price_vnd", "area", "ppm",
         "floor_count", "bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "published_at", "nhom_C", "n_ban_sao",
         "vin", "vin_cot", "vin_td", "ung_vien", "nguon", "phan_khu", "dai_do_thi", "loai_ten", "quang_cao"]
S[keepc].to_parquet("data/interim/vin/vin_pham_vi_nhap.parquet")
say(f"\nĐã lưu data/interim/vin/vin_pham_vi_nhap.parquet: {len(S):,} tin (Vinhomes {int(S.vin.sum()):,}, ứng viên {int(S.ung_vien.sum()):,}); BẢN NHÁP, chưa là phạm vi chính thức")
LOG.close()

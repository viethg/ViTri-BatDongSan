# Phép đo nhanh (người dùng yêu cầu 25/11/2026; KHÔNG là phép thử, không học mô hình): chung cư Vinhomes ở Đà Nẵng, Hà Nội, TP. HCM.
# Chạy ở mức ưu tiên IDLE để không làm chậm 7c. Không dựng tập khóa; Đà Nẵng chỉ dùng phần CV của df_scope_cc (cột tap), không đọc gì của tập khóa.
# Hà Nội, TP. HCM: phễu bước 1–5 và khử trùng lặp luật C chép từ src/w4/cc_dung_pham_vi.py; khác: khóa vị trí có quận (tên phường trùng giữa quận);
#   dự án của tin = tên dự án ở cột (chuẩn hóa như norm_proj), chưa áp luật gán bản 2 (luật bản 2 chỉ dùng để ước tỉ lệ cột sai trên mẫu).
# Nhận diện Vinhomes: cột dự án (bỏ dấu, chữ thường) chứa "vinhome"; hoặc cột trống và TIÊU ĐỀ chứa "vinhome". Chỉ nhắc trong mô tả thì không tính (đếm riêng).
# Chạy: python src/w4/vin_do_nhanh.py → results/w4/vin_do_nhanh.csv, vin_top5.csv, log_vin_do_nhanh.txt
import ctypes, glob, os, re, sys, unicodedata
from collections import Counter
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L
from street_norm import norm_key
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)   # IDLE_PRIORITY_CLASS
except Exception: pass

SEED = 42
LOG = open("results/w4/log_vin_do_nhanh.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower())
    return "".join(ch for ch in x if unicodedata.category(ch) != "Mn").replace("đ", "d")
def norm_proj(x):   # như cc_chuan_bi.py, bỏ thêm tên ba thành phố
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang|ha noi|hanoi|ho chi minh|hcm|tphcm|sai gon)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
nt = lambda s: " " + re.sub(r"[^a-z0-9]+", " ", bo_dau(s)) + " "
QC = r"mở\s*bán|booking|giỏ\s*hàng|ra\s*mắt|nhận\s*đặt\s*chỗ|giá\s*(?:chỉ\s*)?từ|quỹ\s*căn|suất\s*ngoại\s*giao"
TANG = r"\btầng\s*(?:số\s*)?\d{1,2}\b|\blầu\s*\d{1,2}\b|\b[a-z]{1,3}\d{0,2}\s?[-.]\s?\d{1,2}\s?[-.]\s?\d{2}\b"   # tầng số hoặc mã căn dạng A-12-05 (gần đúng)
SHARDS = sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")))
assert len(SHARDS) == 10
COLS = ["name", "description", "property_type_name", "province_name", "district_name", "ward_name", "street_name", "project_name", "price", "area",
        "bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "published_at"]

def pheu_tp(tinh):
    raw = pd.concat([pd.read_parquet(f, columns=COLS, filters=[("province_name", "==", tinh), ("property_type_name", "==", "Căn hộ chung cư")]) for f in SHARDS],
                    ignore_index=True)
    n0 = len(raw)
    raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce"); raw["published_at"] = pd.to_datetime(raw["published_at"], format="ISO8601", errors="coerce")
    raw["ppm"] = raw.price_vnd / raw.area / 1e6
    m1 = ~L.is_rent(raw["name"]); m3 = m1 & (raw.price_vnd > 0) & (raw.area > 0)
    m4 = m3 & ~L.blank(raw.ward_name) & (~L.blank(raw.street_name) | ~L.blank(raw.project_name)); m5 = m4 & (raw.ppm >= 0.5) & (raw.ppm <= 1500)
    d = raw[m5].reset_index(drop=True); N = len(d)
    d["vt"] = d.district_name.map(NFC) + "|" + d.ward_name.map(NFC)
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
    say(f"{tinh}: căn hộ chung cư {n0:,} → bỏ cho thuê {int(m1.sum()):,} → giá, diện tích > 0 {int(m3.sum()):,} → có phường và (đường hoặc dự án) {int(m4.sum()):,} "
        f"→ giá/m² [0,5; 1.500] {int(m5.sum()):,} → khử trùng lặp luật C {len(kc):,}")
    return kc

def dac_diem(S, ten):
    S = S.copy()
    S["du_an"] = S.du_an_tin
    S["co_cot_vin"] = S.du_an.str.contains("vinhome")
    tieu_de = S["name"].fillna("").map(bo_dau)
    S["vin"] = S.co_cot_vin | ((S.du_an == "") & tieu_de.str.contains("vinhome"))
    S["vin_chi_mo_ta"] = ~S.vin & S.description.fillna("").map(bo_dau).str.contains("vinhome")
    return S

def tom_tat(S, nhom_ten, tp):
    y = np.log(S.ppm.values); g = np.where(S.du_an != "", "da:" + S.du_an, S.don_vi_tin)
    sst = ((y - y.mean()) ** 2).sum(); ssw = pd.DataFrame({"g": g, "y": y}).groupby("g").y.transform(lambda v: (v - v.mean())).pow(2).sum()
    co = lambda c: (pd.to_numeric(S[c], errors="coerce") > 0).mean() if c in ("bedroom_count", "bathroom_count") else (~L.blank(S[c])).mean()
    txt = (S["name"].fillna("") + " . " + S.description.fillna("")).map(lambda s: NFC(s).lower())
    return dict(thanh_pho=tp, nhom=nhom_ten, so_tin=len(S), so_du_an_co_ten=int((S.du_an != "").groupby(S.du_an).size().shape[0] - (1 if (S.du_an == "").any() else 0)),
                gia_m2_trung_vi=float(np.median(S.ppm)), p5=float(np.percentile(S.ppm, 5)), p95=float(np.percentile(S.ppm, 95)), phuong_sai_ln=float(y.var()),
                pct_pv_giua_nhom=float(100 * (1 - ssw / sst)), so_nhom=len(set(g)),
                co_phong_ngu=float(co("bedroom_count")), co_phong_tam=float(co("bathroom_count")),
                co_huong=float((~L.blank(S.house_direction) | ~L.blank(S.balcony_direction)).mean()), co_tang_ma_can_van_ban=float(txt.str.contains(TANG, regex=True).mean()),
                quang_cao=float(txt.str.contains(QC, regex=True).mean()))

def cot_sai(S, tp, nhom_ten, khoa):
    """Ước tỉ lệ cột tên dự án sai bằng luật gán bản 2 (văn bản nhắc đúng 1 khóa ≠ cột) trên mẫu 2.000 tin có cột dự án (seed 42)."""
    M = S[S.du_an != ""]; M = M.sample(min(2000, len(M)), random_state=SEED)
    t = (M["name"].fillna("") + " " + M.description.fillna("")).map(nt)
    def gan(tt):
        h = {k for k in khoa if f" {k} " in tt}
        return next(iter(h)) if len(h) == 1 else None
    g = t.map(gan)
    sai = g.notna() & (g != M.du_an)
    long = sai & pd.Series([(a in c) or (c in a) for a, c in zip(g.fillna("~"), M.du_an)], index=M.index)   # tên lồng nhau: phân khu ↔ đại đô thị
    return dict(thanh_pho=tp, nhom=nhom_ten, n_mau=len(M), pct_cot_sai_uoc=float(100 * sai.mean()), pct_lech_long_nhau=float(100 * long.mean()),
                pct_sai_that=float(100 * (sai & ~long).mean()), pct_van_ban_nhac_dung_1_khoa=float(100 * g.notna().mean()))

rows, rows_sai, top = [], [], []
# Đà Nẵng: phần CV của df_scope_cc (đã phễu, gán dự án bản 2, luật C). Không đọc gì của tập khóa ngoài cột tap.
DN = pd.read_parquet("data/processed/df_scope_cc.parquet"); DN = DN[DN.tap == "cv"].reset_index(drop=True)
DN["du_an_tin"] = DN.du_an.fillna(""); DN["don_vi_tin"] = DN.don_vi
DN = dac_diem(DN, "Đà Nẵng")
say(f"Đà Nẵng (phần CV df_scope_cc, không tính tập khóa): {len(DN):,} tin; Vinhomes {int(DN.vin.sum()):,}; chỉ nhắc 'vinhome' trong mô tả {int(DN.vin_chi_mo_ta.sum()):,}")
ds = {"Đà Nẵng": DN}
for tinh in ["Hà Nội", "Hồ Chí Minh"]:
    S = dac_diem(pheu_tp(tinh), tinh); ds[tinh] = S
    say(f"  {tinh}: Vinhomes {int(S.vin.sum()):,} tin ({S.vin.mean():.1%}) [theo cột {int(S.co_cot_vin.sum()):,}; theo tiêu đề khi cột trống {int((S.vin & ~S.co_cot_vin).sum()):,}]; "
        f"chỉ nhắc trong mô tả (không tính) {int(S.vin_chi_mo_ta.sum()):,}")
for tp, S in ds.items():
    V = S[S.vin]
    vc = V[V.du_an != ""].du_an.value_counts()
    say(f"\n{tp}: {int(S.vin.sum()):,} tin Vinhomes / {len(S):,} tin chung cư; {len(vc)} tên dự án Vinhomes (theo cột, chuẩn hóa). 5 lớn nhất: " +
        "; ".join(f"{k} {v:,}" for k, v in vc.head(5).items()))
    top += [dict(thanh_pho=tp, du_an=k, so_tin=int(v)) for k, v in vc.head(5).items()]
lon = max(["Hà Nội", "Hồ Chí Minh", "Đà Nẵng"], key=lambda t: int(ds[t].vin.sum()))
S = ds[lon]
say(f"\n=== {lon} (nhiều tin Vinhomes nhất): Vinhomes so với chung cư còn lại ===")
for ten, M in [("Vinhomes", S[S.vin]), ("chung cư còn lại", S[~S.vin])]:
    r = tom_tat(M, ten, lon); rows.append(r)
    say(f"  {ten}: {r['so_tin']:,} tin, {r['so_du_an_co_ten']} dự án có tên, {r['so_nhom']} nhóm (dự án hoặc đường|phường) | giá/m² trung vị {r['gia_m2_trung_vi']:.1f} "
        f"[p5 {r['p5']:.1f}; p95 {r['p95']:.1f}] triệu | phương sai ln {r['phuong_sai_ln']:.3f} | phương sai giữa nhóm {r['pct_pv_giua_nhom']:.1f}% | "
        f"có phòng ngủ {r['co_phong_ngu']:.0%}, phòng tắm {r['co_phong_tam']:.0%}, hướng {r['co_huong']:.0%}, tầng/mã căn trong văn bản {r['co_tang_ma_can_van_ban']:.0%} | "
        f"quảng cáo {r['quang_cao']:.0%}")
vcall = S[S.du_an != ""].du_an.value_counts()
khoa = [k for k, v in vcall.items() if v >= 10 and (len(k.split()) >= 2 or len(k) >= 7)]
say(f"  Khóa cho luật gán bản 2: {len(khoa)} tên dự án ≥ 10 tin ở {lon}")
for ten, M in [("Vinhomes", S[S.vin]), ("chung cư còn lại", S[~S.vin])]:
    r = cot_sai(M, lon, ten, khoa); rows_sai.append(r)
    say(f"  {ten}: ước cột tên dự án sai {r['pct_cot_sai_uoc']:.1f}%, trong đó lệch do tên lồng nhau {r['pct_lech_long_nhau']:.1f}%, sai thật {r['pct_sai_that']:.1f}% (mẫu {r['n_mau']:,} tin có cột; văn bản nhắc đúng 1 khóa ở {r['pct_van_ban_nhac_dung_1_khoa']:.0f}%)")
# Đà Nẵng chung cư (phần CV) để đặt cạnh
r = tom_tat(DN, "chung cư Đà Nẵng (phần CV)", "Đà Nẵng"); rows.append(r)
say(f"\nĐặt cạnh: chung cư Đà Nẵng phần CV {r['so_tin']:,} tin, phương sai ln {r['phuong_sai_ln']:.3f}, phương sai giữa nhóm {r['pct_pv_giua_nhom']:.1f}%, "
    f"phòng ngủ {r['co_phong_ngu']:.0%}, phòng tắm {r['co_phong_tam']:.0%}, hướng {r['co_huong']:.0%}, tầng/mã căn {r['co_tang_ma_can_van_ban']:.0%}, quảng cáo {r['quang_cao']:.0%}")
pd.DataFrame(rows).merge(pd.DataFrame(rows_sai), on=["thanh_pho", "nhom"], how="left").to_csv("results/w4/vin_do_nhanh.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(top).to_csv("results/w4/vin_top5.csv", index=False, encoding="utf-8-sig")
LOG.close()

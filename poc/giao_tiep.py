"""PoC: lớp giao tiếp giữa giao diện (poc/app.py) và lõi dự đoán.

HÀM GIAO TIẾP DUY NHẤT với lõi: du_doan(nhap, tp). Các hàm doc_*() chỉ đọc bảng đã xuất.
NGUON = "that": poc/data*/ và poc/lib_poc.py (kiểm khớp đã qua, decision_log điểm 400–401). NGUON = "gia": dữ liệu giả poc/data_gia/ (chỉ Đà Nẵng),
lõi giả (không nạp mô hình), chỉ để thử giao diện.
tp: "dn" (nhà đất Đà Nẵng, v8), "hcm" (TP. HCM, h8s), "hn" (Hà Nội, hn_7e). Cảnh báo (docs/app/SPEC_POC.md mục 5) dùng chung.
Chữ trên giao diện không dùng tên nội bộ (điểm 410): dùng TEN_MO_HINH; MO_HINH chỉ cho mã và tài liệu.
"""
import json, re, sys, zlib
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd

NGUON = "that"
POC = Path(__file__).resolve().parent
TEN_TP = {"dn": "Đà Nẵng", "hcm": "TP. Hồ Chí Minh", "hn": "Hà Nội"}
MO_HINH = {"dn": "v8", "hcm": "h8s", "hn": "hn_7e"}
DUONG_KHAC = "(Đường khác, không có trong danh sách)"
LOAI = ["Nhà", "Đất", "Biệt thự/Nhà liền kề", "Shophouse"]
HUONG = ["Bắc", "Nam", "Tây", "Tây - Bắc", "Tây - Nam", "Tây Bắc", "Tây Nam", "Đông", "Đông - Bắc", "Đông - Nam", "Đông Bắc", "Đông Nam"]  # danh mục trong mô hình (trừ "thieu")
THANG = [f"{m:02d}/2025" for m in range(6, 13)] + [f"{m:02d}/2026" for m in range(1, 4)]                                  # mô hình học 06/2025–03/2026
TEN_MO_HINH = {"dn": "mô hình Đà Nẵng", "hcm": "mô hình TP. HCM", "hn": "mô hình Hà Nội"}                               # chữ trên giao diện (điểm 410)
LOI_APP = "App gặp lỗi"                                                    # đầu câu lỗi đã bắt; phép kiểm app coi câu này là KHÔNG ĐẠT

def so(x, k=1, gon=True):
    """Số kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn (18.056 → '18,1'; 5000 → '5.000'). gon: bỏ ',0' ở cuối."""
    s = f"{float(x):,.{k}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    if gon and k > 0 and "," in s: s = s.rstrip("0").rstrip(",")
    return s

def lan_dau_cham(tp):
    """True nếu lần định giá này phải nạp mô hình đọc mô tả (Đà Nẵng, TP. HCM; chưa nạp trong tiến trình)."""
    return NGUON == "that" and _lib().TP_CFG[tp]["pca"] and _nhung.cache_info().currsize == 0

def cau_loi(e):
    """Câu lỗi tiếng Việt cho người dùng (không có traceback)."""
    t = str(e)
    if isinstance(e, AssertionError) and any(k in t for k in ("md5", "đoạn mã", "phiên bản", "mô hình nhúng")):
        return (f"{LOI_APP}: dữ liệu mô hình trên máy khác bản đã kiểm, nên app dừng để không đưa ra giá sai. "
                "Hãy chạy lại bước xuất dữ liệu (README_KY_THUAT.md) rồi mở lại app.")
    if isinstance(e, (FileNotFoundError, OSError)):
        return f"{LOI_APP}: thiếu file dữ liệu của app. Hãy chạy lại bước xuất dữ liệu (README_KY_THUAT.md) rồi mở lại app."
    return f"{LOI_APP} khi tính. Hãy thử lại; nếu vẫn lỗi, tắt app (Ctrl+C) và mở lại. Chi tiết kỹ thuật in ở cửa sổ PowerShell."

def thu_muc(tp):
    if NGUON == "gia":
        assert tp == "dn", "dữ liệu giả chỉ có Đà Nẵng"; return POC / "data_gia"
    return {"dn": POC / "data", "hcm": POC / "data_hcm", "hn": POC / "data_hn"}[tp]


# ---------------------------------------------------------------- bảng đã xuất
@lru_cache(maxsize=None)
def doc_danh_sach(tp="dn"):
    """Cột chung: quan, phuong (tên hiện), phuong_khoa (khóa nội bộ), ten (tên đường), muc_vi_tri, n_unit_train."""
    d = pd.read_parquet(thu_muc(tp) / "danh_sach_chon.parquet")
    if "phuong_ten" in d:
        return d.rename(columns={"phuong": "phuong_khoa"}).rename(columns={"phuong_ten": "phuong"})
    return d.assign(phuong_khoa=d.phuong)

@lru_cache(maxsize=None)
def doc_theo_phuong(tp="dn"):
    """Cột chung: khoa (khóa nội bộ của phường), phuong (tên hiện), n, MdAPE, MdPE, n_cv."""
    t = pd.read_csv(thu_muc(tp) / "theo_phuong.csv", encoding="utf-8-sig")
    if "phuong_hien" in t: return t.rename(columns={"phuong": "khoa", "phuong_hien": "phuong"})
    return t.assign(khoa=t.phuong)

def khoa_phuong(tp, quan, phuong_khoa):
    """Khóa phường trong theo_phuong.csv: Đà Nẵng = tên phường; TP. HCM, Hà Nội = 'quận | quận|phường' (như cham_tap_khoa.theo_phuong)."""
    return phuong_khoa if tp == "dn" else f"{quan} | {phuong_khoa}"

@lru_cache(maxsize=None)
def doc_chi_so(tp="dn"):
    return pd.read_csv(thu_muc(tp) / "chi_so_v8.csv", encoding="utf-8-sig")

@lru_cache(maxsize=None)
def doc_phan_vi(tp="dn"):
    return pd.read_csv(thu_muc(tp) / "phan_vi_cv.csv", encoding="utf-8-sig")

@lru_cache(maxsize=None)
def doc_khoang(tp="dn"):
    return json.loads((thu_muc(tp) / "khoang.json").read_text(encoding="utf-8"))

@lru_cache(maxsize=None)
def doc_tap_khoa():
    return pd.read_parquet(thu_muc("dn") / "tap_khoa_tra.parquet")

@lru_cache(maxsize=None)
def doc_ranh_phuong(tp="dn"):
    f = thu_muc(tp) / "phuong.geojson"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None

@lru_cache(maxsize=None)
def doc_muc_nen(tp="dn"):
    """Bảng mức nền khu vực (điểm 423; poc/xuat_muc_nen.py). None nếu chưa xuất (ví dụ dữ liệu giả)."""
    f, ft = thu_muc(tp) / "muc_nen_khu_vuc.parquet", thu_muc(tp) / "muc_nen_thang.parquet"
    if not (f.exists() and ft.exists()): return None
    return pd.read_parquet(f).set_index(["cap", "khoa", "loai_nhom"]), pd.read_parquet(ft)

def mo_ta_khoang(tp):
    """Câu giải thích khoảng 90% trên màn định giá (điểm 410: một câu chung cho 3 thành phố; cách tính để ở HUONG_DAN)."""
    return "Khoảng 90%: giá rao của khoảng 9/10 tin tương tự nằm trong khoảng này (đã kiểm trên tin mô hình chưa từng thấy)."

def tom_tat_tap_khoa():
    """Số tổng hợp cho trang tra cứu (Đà Nẵng): chỉ số v8 toàn tập khóa, độ phủ U0 90%, trạng thái kiểm khớp."""
    cs = doc_chi_so("dn"); r = cs[cs.nhom.isna()].iloc[0]
    if NGUON == "gia":
        return dict(n=int(r.n), R2=float(r.R2), MdAPE=float(r.MdAPE), phu_u0=0.93, kiem_khop="(dữ liệu giả: chưa có kiểm khớp)")
    k = pd.read_csv(POC.parent / "results/w4/tap_khoa/khoang_T0_U0.csv", encoding="utf-8-sig")
    phu = float(k[(k.mo_hinh == "v8") & (k.bien_the == "U0") & (k.muc == 90)].phu_khoa.iloc[0])
    f = POC.parent / "results/w4/poc/kiem_khop.csv"
    txt = ("Dự đoán của app khớp mô hình đã chấm trên toàn bộ tập kiểm tra cuối." if f.exists()          # điểm 401, 409: lệch 0 ở mọi tin, 3 thành phố
           else "Chưa có kết quả kiểm khớp.")
    return dict(n=int(r.n), R2=float(r.R2), MdAPE=float(r.MdAPE), phu_u0=phu, kiem_khop=txt)


# ---------------------------------------------------------------- HÀM GIAO TIẾP DUY NHẤT
def du_doan(nhap, tp="dn"):
    """nhap: dict từ form (quan, phuong [tên hiện], phuong_khoa, duong, loai, dien_tich, mat_tien, do_rong_duong, so_tang, phong_ngu, phong_tam,
    huong, thang 'MM/YYYY', tieu_de, mo_ta). Trả dict: tu_choi (None hoặc lý do), y, gia_m2, tong_ty, khoang_90 (hoặc None), shap {nhóm: φ}, hang_so,
    cum_tu_len/xuong [(cụm, đóng góp)], nguon {cột: goc/regex/thieu}, regex {cột: giá trị đọc từ mô tả}, muc_vi_tri, n_unit_train, canh_bao [(mức, nội dung)]."""
    kq = _du_doan_gia(nhap) if NGUON == "gia" else _du_doan_that(nhap, tp)
    kq["canh_bao"] = canh_bao(nhap, kq, tp)
    return kq


def _ban_ghi(nhap):
    """Form → bản ghi cùng lược đồ dòng thô của df_scope (không có giá). Ô trống = None (lõi lấy từ mô tả, như dữ liệu học)."""
    m, y = map(int, nhap["thang"].split("/"))
    return {"name": nhap.get("tieu_de") or None, "description": nhap.get("mo_ta") or None, "property_type_name": nhap["loai"],
            "district_name": nhap["quan"], "ward_name": nhap["phuong"], "street_name": nhap["duong"], "area": float(nhap["dien_tich"]),
            "frontage_width": nhap.get("mat_tien"), "road_width": nhap.get("do_rong_duong"), "floor_count": nhap.get("so_tang"),
            "bedroom_count": nhap.get("phong_ngu"), "bathroom_count": nhap.get("phong_tam"), "house_direction": nhap.get("huong") or None,
            "published_at": pd.Timestamp(year=y, month=m, day=1)}


def _lib():
    if str(POC) not in sys.path: sys.path.insert(0, str(POC))
    import lib_poc as L
    return L

@lru_cache(maxsize=1)
def _nhung():
    return _lib().NhungCau()


def _du_doan_that(nhap, tp):
    L = _lib()
    if nhap["duong"] == DUONG_KHAC:
        return dict(tu_choi="Đoạn đường không có trong dữ liệu")
    r = _ban_ghi(nhap)
    res = L.du_doan_mot_tin(r, nhung=_nhung() if L.TP_CFG[tp]["pca"] else None, tp=tp)
    if res["tu_choi"]: return dict(tu_choi=res["tu_choi"])
    len_, xuong = L.cum_tu(res["van_ban_ma_tran"][0], tp=tp)
    sh = res["shap_nhom"]; X = res["X"].iloc[0]
    dung = {"frontage_width": float(X["mt_tren_can_dt"] * np.exp(X["ln_area"] / 2)), "road_width": float(np.exp(X["ln_road"])),
            "floor_count": float(X["floor_count"]), "bedroom_count": float(X["bedroom_count"]), "bathroom_count": float(X["bathroom_count"])}
    return dict(tu_choi=None, y=res["y"], gia_m2=res["gia_m2"], tong_ty=res["tong_ty"], khoang_90=res["khoang_90"],
                shap={g: float(v) for g, v in sh.items() if g != "hang_so"}, hang_so=float(sh["hang_so"]),
                cum_tu_len=list(zip(len_.cum_tu, len_.dong_gop)), cum_tu_xuong=list(zip(xuong.cum_tu, xuong.dong_gop)),
                nguon=res["nguon"], regex=L.gia_tri_regex(r), muc_vi_tri=res["dinh_vi"]["muc_vi_tri"], n_unit_train=int(X["n_unit_train"]), dung=dung)


def _du_doan_gia(nhap):
    """LÕI GIẢ (chỉ để thử giao diện): công thức tất định, không có ý nghĩa giá."""
    if nhap["duong"] == DUONG_KHAC:
        return dict(tu_choi="Đoạn đường không có trong dữ liệu")
    ds = doc_danh_sach("dn"); d = ds[(ds.phuong == nhap["phuong"]) & (ds.ten == nhap["duong"])]
    if d.empty: return dict(tu_choi="Đoạn đường không có trong dữ liệu")
    d = d.iloc[0]; h = lambda s: (zlib.crc32(s.encode("utf-8")) % 1000) / 1000
    nhom = ["Vị trí: mức giá khu vực", "Vị trí: tọa độ", "Vị trí: tiện ích và môi trường xung quanh", "Diện tích", "Mặt tiền, hình dáng lô",
            "Đường trước nhà, kiệt/hẻm", "Số tầng, phòng, hiện trạng nhà", "Loại hình", "Hướng nhà", "Thời gian đăng", "Nội dung mô tả (văn bản)", "Pháp lý",
            "Kinh doanh, cho thuê", "Cảnh quan, khu đô thị", "Tình trạng bán (gấp, chính chủ)"]
    shap = {g: (h(g + nhap["phuong"] + nhap["loai"] + str(nhap["dien_tich"]) + (nhap.get("mo_ta") or "")) - 0.5) * 0.3 for g in nhom}
    shap["Diện tích"] = -0.15 * np.log(float(nhap["dien_tich"]) / 100)
    hang_so = 4.3; y = hang_so + sum(shap.values())
    kh = doc_khoang("dn")["v8_U0_90"]
    tu = [w for w in re.findall(r"\w+", (nhap.get("mo_ta") or "").lower()) if len(w) > 2][:10]
    cum = sorted({(w, round(h(w) - 0.5, 3)) for w in tu}, key=lambda x: -x[1])
    nguon = {}
    for f, c, (lo, hi) in [("mat_tien", "frontage_width", (1, 100)), ("do_rong_duong", "road_width", (1, 60)), ("so_tang", "floor_count", (1, 15)),
                           ("phong_ngu", "bedroom_count", (1, 30)), ("phong_tam", "bathroom_count", (1, 30))]:
        v = nhap.get(f); nguon[c] = "goc" if v is not None and lo <= v <= hi else ("regex" if re.search(r"\d", nhap.get("mo_ta") or "") else "thieu")
    return dict(tu_choi=None, y=y, gia_m2=float(np.exp(y)), tong_ty=float(np.exp(y)) * float(nhap["dien_tich"]) / 1000,
                khoang_90=(float(np.exp(y + kh[0])), float(np.exp(y + kh[1]))), shap=shap, hang_so=hang_so,
                cum_tu_len=[c for c in cum if c[1] > 0][:5], cum_tu_xuong=[c for c in cum[::-1] if c[1] < 0][:5], nguon=nguon, regex={},
                muc_vi_tri=d.muc_vi_tri, n_unit_train=int(d.n_unit_train),
                dung={c: (nhap.get(f) if nguon[c] == "goc" else None) for f, c in [("mat_tien", "frontage_width"), ("do_rong_duong", "road_width"),
                      ("so_tang", "floor_count"), ("phong_ngu", "bedroom_count"), ("phong_tam", "bathroom_count")]})


# ---------------------------------------------------------------- cảnh báo (mục 5 của spec)
O_NHAP = {"mat_tien": ("frontage_width", "Mặt tiền", "m"), "do_rong_duong": ("road_width", "Độ rộng đường", "m"), "so_tang": ("floor_count", "Số tầng", ""),
          "phong_ngu": ("bedroom_count", "Số phòng ngủ", ""), "phong_tam": ("bathroom_count", "Số phòng tắm", "")}

def tu_choi_hien(ly_do):
    """Lý do từ chối của lõi → câu trên giao diện (điểm 410). Lý do gốc vẫn giữ trong kết quả (kq['tu_choi'])."""
    if "OSM" in ly_do:
        return "Chưa định giá được: thiếu dữ liệu bản đồ OpenStreetMap của phường này."
    if "tọa độ" in ly_do:
        return "Chưa định giá được: thiếu tọa độ của phường này."
    return "Chưa định giá được: đoạn đường này chưa có trong dữ liệu của mô hình. Hãy chọn một đường trong danh sách."

def canh_bao(nhap, kq, tp="dn"):
    """Danh sách (mức, nội dung); mức: 'tu_choi' | 'vang' | 'thong_tin'. Ngưỡng lấy từ phần CV hoặc chọn trước, không chỉnh theo tập khóa.
    Câu chữ theo điểm 410: không tên nội bộ, số kiểu Việt Nam."""
    if kq.get("tu_choi"):
        return [("tu_choi", tu_choi_hien(kq["tu_choi"]))]
    o = []; cs = doc_chi_so(tp)
    gt = lambda v, dv: so(v) + (f" {dv}" if dv else "")
    if kq["muc_vi_tri"] == "phuong":
        g = {r.nhom: r for r in cs.itertuples() if isinstance(r.nhom, str)}
        a, b = g.get("định vị: chỉ biết phường"), g.get("định vị: tới đoạn đường")
        sai = (f" Với các tin như vậy, giá ước tính thường lệch khoảng {so(a.MdAPE)}% (so với {so(b.MdAPE)}% khi biết đoạn đường)."
               if a is not None and b is not None else "")
        o.append(("vang", "Chỉ biết tin nằm ở phường nào, không rõ đoạn đường, nên mô hình dùng vị trí và tiện ích trung bình của cả phường." + sai))
    if kq["n_unit_train"] == 0:
        o.append(("thong_tin", "Đoạn đường này chưa có tin nào trong dữ liệu mô hình đã học; mức giá khu vực lấy theo cả phường."))
    tpp = doc_theo_phuong(tp); r = tpp[tpp.khoa == khoa_phuong(tp, nhap["quan"], nhap.get("phuong_khoa", nhap["phuong"]))]
    if r.empty or int(r.n.iloc[0]) < 30:
        o.append(("vang", "Chưa đủ tin ở phường này để biết mô hình đoán chính xác đến đâu."))
    pv = doc_phan_vi(tp); pv = pv[pv.loai == nhap["loai"]].set_index("cot")
    for f, (c, ten, dv) in O_NHAP.items():
        v = nhap.get(f)
        if v is None: continue
        if kq["nguon"].get(c) != "goc":
            o.append(("vang", f"Không dùng {ten.lower()} bạn nhập ({gt(v, dv)}): giá trị này nằm ngoài khoảng hợp lệ hoặc có vẻ nhập nhầm "
                              f"(ví dụ thiếu dấu phẩy). Mô hình dùng số đọc được từ mô tả, nếu có."))
            continue
        if c in pv.index and not (pv.loc[c, "p005"] <= v <= pv.loc[c, "p995"]):
            o.append(("vang", f"{ten} {gt(v, dv)} ít gặp với loại hình này (99% tin mô hình đã học nằm trong khoảng "
                              f"{so(pv.loc[c, 'p005'])}–{gt(pv.loc[c, 'p995'], dv)}); giá ước tính kém tin cậy hơn."))
        rv = kq.get("regex", {}).get(c)
        if rv is not None and not pd.isna(rv) and (abs(v - rv) > max(0.5, 0.1 * abs(v)) if dv else v != rv):
            o.append(("thong_tin", f"{ten} bạn nhập ({gt(v, dv)}) khác số trong mô tả ({gt(rv, dv)}). Mô hình dùng số bạn nhập; kiểm lại nếu nhập nhầm."))
    a = float(nhap["dien_tich"])
    if "area" in pv.index and not (pv.loc["area", "p005"] <= a <= pv.loc["area", "p995"]):
        o.append(("vang", f"Diện tích {so(a)} m² ít gặp với loại hình này (99% tin mô hình đã học nằm trong khoảng "
                          f"{so(pv.loc['area', 'p005'])}–{so(pv.loc['area', 'p995'])} m²); giá ước tính kém tin cậy hơn."))
    mt = (nhap.get("mo_ta") or "").strip()
    if len(mt) < 50:
        o.append(("vang", "Mô tả trống hoặc quá ngắn. Mô hình đọc nhiều thông tin từ mô tả, nên giá ước tính có thể kém chính xác; hãy dán đầy đủ mô tả của tin."))
    t = f"{nhap.get('tieu_de') or ''} {mt}".lower()
    if "chung cư" in t or (re.search(r"căn hộ", t) and not re.search(r"tòa\s*(nhà\s*)?căn hộ|toà\s*(nhà\s*)?căn hộ|căn hộ dịch vụ|chdv", t)):
        o.append(("vang", "Tin có dấu hiệu là căn hộ chung cư: mô hình này không dành cho chung cư."))
    if re.search(r"(?<!đang )cho thuê", t):
        o.append(("vang", "Tin có dấu hiệu là tin cho thuê: mô hình đoán giá bán, không phải giá thuê."))
    if "y" in pv.index and not (pv.loc["y", "p005"] <= kq["y"] <= pv.loc["y", "p995"]):
        o.append(("vang", "Giá ước tính rất cao hoặc rất thấp so với các tin cùng loại mô hình đã học, nên kém tin cậy hơn."))
    if kq.get("khoang_90") is None:
        o.append(("thong_tin", "Chưa có khoảng 90% cho thành phố này."))
    return o


# ---------------------------------------------------------------- so với khu vực (điểm 423)
N_MIN_KV, N_MIN_THANG, SO_THANG_MIN = 30, 20, 6
CAP_KV = ["phuong_loai", "phuong_nhom", "quan_nhom"]
TEN_LOAI = {"Nhà": "nhà", "Đất": "đất", "Biệt thự/Nhà liền kề": "biệt thự/nhà liền kề", "Shophouse": "shophouse"}
KHAC = "Các yếu tố khác"

def _nhom_loai(loai):
    return "Đất" if loai == "Đất" else "nhà ở"

def _ten_kv(cap, nhap):
    loai, nhom = nhap["loai"], _nhom_loai(nhap["loai"])
    vat = TEN_LOAI.get(loai, loai) if cap == "phuong_loai" else ("đất" if nhom == "Đất" else "nhà ở (nhà, biệt thự/liền kề, shophouse)")
    noi = f"phường/xã {nhap['phuong']}" if cap != "quan_nhom" else f"quận/huyện {nhap['quan']}"
    return f"{vat} ở {noi}"

def _khoa_kv(cap, nhap):
    loai_nhom = nhap["loai"] if cap == "phuong_loai" else _nhom_loai(nhap["loai"])
    khoa = str(nhap["quan"]) if cap == "quan_nhom" else str(nhap.get("phuong_khoa", nhap["phuong"]))
    return cap, khoa, loai_nhom

def so_voi_khu_vuc(nhap, kq, tp="dn", gia_rao_m2=None, k=5):
    """Khối so sánh với khu vực. Không gọi lõi; chỉ dùng kết quả của du_doan và bảng đã xuất. gia_rao_m2 (triệu/m²) chỉ dùng ở đây.
    Khu vực: cấp đầu tiên trong CAP_KV có ≥ N_MIN_KV tin mô hình đã học (khoảng giá) và ≥ N_MIN_KV tin mô hình chưa học (mức điển hình).
    Phép tách: y − f̄ = Σ_nhóm (φ − φ̄), đúng tuyệt đối (hằng số SHAP triệt tiêu). Trả None nếu chưa có bảng; dict có cap=None nếu không cấp nào đủ tin."""
    if kq.get("tu_choi"): return None
    t = doc_muc_nen(tp)
    if t is None: return None
    K, TH = t
    r = cap = None
    for c in CAP_KV:
        key = _khoa_kv(c, nhap)
        if key in K.index and K.loc[key, "n_cv"] >= N_MIN_KV and K.loc[key, "n_khoa"] >= N_MIN_KV:
            r, cap = K.loc[key], c; break
    if r is None: return dict(cap=None)
    nhom = [c[7:] for c in K.columns if c.startswith("phi_tb|")]
    hieu = {g: float(kq["shap"].get(g, 0.0)) - float(r[f"phi_tb|{g}"]) for g in nhom}
    tong = float(kq["y"]) - float(r.f_tb)
    if NGUON == "that": assert abs(sum(hieu.values()) - tong) <= 1e-6, "phép tách so với khu vực không khớp"
    top = sorted([g for g in hieu if abs(hieu[g]) > 1e-12], key=lambda g: -abs(hieu[g]))[:k]
    dong_gop = {g: hieu[g] for g in top}; dong_gop[KHAC] = tong - sum(dong_gop.values())
    vi_tri = lambda v: "thấp hơn" if v < r.p10 else ("cao hơn" if v > r.p90 else "nằm trong")
    out = dict(cap=cap, ten_kv=_ten_kv(cap, nhap), n_cv=int(r.n_cv), n_khoa=int(r.n_khoa), p10=float(r.p10), p50=float(r.p50), p90=float(r.p90),
               muc_dien_hinh=float(np.exp(r.f_tb)), gia_doan=float(kq["gia_m2"]), chenh_doan=float(np.exp(tong) - 1), dong_gop=dong_gop,
               vi_tri_doan=vi_tri(kq["gia_m2"]), gia_rao=None, vi_tri_rao=None, chenh_rao_doan=None, chenh_rao_kv=None, lich_su=None, ten_kv_lich_su=None)
    if gia_rao_m2 is not None and gia_rao_m2 > 0:
        out.update(gia_rao=float(gia_rao_m2), vi_tri_rao=vi_tri(gia_rao_m2), chenh_rao_doan=float(gia_rao_m2 / kq["gia_m2"] - 1),
                   chenh_rao_kv=float(gia_rao_m2 / out["muc_dien_hinh"] - 1))
    for c in CAP_KV[CAP_KV.index(cap):]:                      # lịch sử giá: cấp đã chọn, lùi cấp nếu dưới SO_THANG_MIN tháng đủ tin
        c_, kh_, ln_ = _khoa_kv(c, nhap)
        ls = TH[(TH.cap == c_) & (TH.khoa == kh_) & (TH.loai_nhom == ln_) & (TH.n >= N_MIN_THANG)].copy()
        if len(ls) >= SO_THANG_MIN:
            ls["ngay"] = pd.to_datetime("01/" + ls.thang, format="%d/%m/%Y"); out.update(lich_su=ls.sort_values("ngay"), ten_kv_lich_su=_ten_kv(c, nhap)); break
    return out

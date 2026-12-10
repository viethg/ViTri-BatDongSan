# Thế hệ 2, C2.1: phân loại vị trí vi mô (mặt tiền / trong kiệt-hẻm / không rõ) từ tiêu đề và mô tả.
# Đặc tả: docs/w2/specs/C_trong_don_vi.md phần C2.1 (6 luật theo thứ tự ưu tiên, 17 phép thử). Quy ước: docs/w2/specs/00_quy_uoc_chung.md.
#
# Hàm thuần: phan_loai_vi_tri(tieu_de, mo_ta) -> dict(vi_tri, do_sau_hem_m, vi_tri_nguon). Không đọc dữ liệu.
#   vi_tri: "MT" | "KIET" | "KHONG_RO"; do_sau_hem_m: mét (chỉ luật 1, 3 ≤ X ≤ 500) hoặc NaN; vi_tri_nguon: "R<số luật>_<tieu_de|mo_ta>", "R6" nếu không luật nào quyết định.
# Cách xét: tiêu đề trước (luật 1 → 5); tiêu đề không quyết định thì xét mô tả. Lớp và độ sâu lấy từ cùng một đoạn văn đã quyết định.
# Chính tả: mỗi từ khóa nhận dạng có dấu hoặc không dấu hoàn toàn ("kiệt"/"kiet", "mặt tiền"/"mat tien", "mt"); không nhận dạng nửa dấu.
#
# Chạy từ thư mục dự án:
#   python src/w2/g2_c_vi_tri.py --kiem   chỉ chạy phép thử (17 phép của đặc tả + phép kiểm chính tả/luật thêm), không đụng dữ liệu
#   python src/w2/g2_c_vi_tri.py          chạy trên đủ 51.511 tin (đặc trưng cho mọi tin), in thống kê CHỈ trên phần CV
# Đầu vào: data/processed/df_scope_p1.parquet (raw_row), data/raw/danang_raw.parquet (name, description), data/interim/tab_features_p1.parquet (road_width, cờ cũ), eval_lib.load_p1.
# Đầu ra: data/interim/vi_tri_vi_mo_p1.parquet; nhật ký results/w2/log_g2_c_vi_tri.txt; results/w2/g2_c_vi_tri_*.csv (các bảng in ra).
# Tập kiểm tra cuối: bộ phân loại chạy máy móc trên mọi tin để có đặc trưng; MỌI thống kê, mẫu in ra chỉ lấy từ tap == "cv".
import re, sys, unicodedata
import numpy as np

# ---------------------------------------------------------------------------------------------------------------
# Hàm thuần
# ---------------------------------------------------------------------------------------------------------------
B = r"(?<!\w)"     # không đứng sau một ký tự chữ/số
E = r"(?!\w)"      # không đứng trước một ký tự chữ/số
# từ chỉ kiệt/hẻm/ngõ/ngách (có dấu hoặc không dấu hoàn toàn)
KIET_W = rf"{B}(?:kiệt|kiet|hẻm|hem|ngõ|ngo|ngách|ngach){E}"
# từ chỉ mặt tiền / mặt phố / MT
MT_W = rf"(?:{B}(?:mặt\s*tiền|mat\s*tien|mặt\s*phố|mat\s*pho|mt)){E}"

# Luật 1: "cách mặt tiền / MT / đường chính / đường lớn / trục chính ... X m"
R1_HEAD = (rf"{B}(?:cách|cach)\s+(?:ngay\s+)?(?:mặt\s*tiền|mat\s*tien|mặt\s*phố|mat\s*pho|mt|đường\s*chính|duong\s*chinh|"
           rf"đường\s*lớn|duong\s*lon|trục\s*chính|truc\s*chinh){E}")
R1 = re.compile(R1_HEAD + rf"[^\d\n]{{0,30}}?(\d{{1,3}}(?:[.,]\d{{1,2}})?)\s*(?:m|mét|met){E}")
R1_CO_CUM = re.compile(R1_HEAD)
DO_SAU_MIN, DO_SAU_MAX = 3.0, 500.0

# Luật 2: địa chỉ dạng kiệt của Đà Nẵng: K hoặc H liền số, có thể kèm /số ("k123/45", "h12/3")
R2 = re.compile(rf"{B}[kh]\d{{1,4}}(?:/\d{{1,4}}[a-z]?){{0,3}}{E}")
# NGOẠI LỆ THÊM (người viết thêm sau khi đọc tin vùng phát triển; đặc tả không nêu; tắt bằng NGOAI_LE_TEN = False):
# tên riêng trùng từ khóa, cùng kiểu với danh sách "trừ khi" của luật 4 và 5.
#   - luật 2: "K20" ngay sau "đường/phố" và không có "/số" là tên đường (đường K20, Khuê Mỹ), không phải địa chỉ kiệt;
#   - luật 4: "Võ Văn Kiệt", "Phạm Kiệt" (tên đường), "cửa ngõ" (cổng vào), "ngõ vào" / "ngõ trước" (lối vào: "ngõ vào rộng 5,5m").
NGOAI_LE_TEN = True
R2_TEN_DUONG = re.compile(rf"{B}(?:đường|đuòng|duong|đg|phố|pho)\s+$")
R4_TEN_TRUOC = re.compile(rf"{B}(?:(?:võ|vo)\s+(?:văn|van)|(?:phạm|pham))\s+$")
R4_CUA_NGO = re.compile(rf"{B}(?:cửa|cua)\s+$")
R4_NGO_VAO = re.compile(rf"\s*(?:vào|vao|trước|truoc){E}")

# Luật 3: mặt tiền của kiệt: "mặt tiền kiệt", "mặt kiệt", "mặt tiền hẻm", "2 mặt kiệt"
R3 = re.compile(rf"(?:{B}(?:mặt\s*tiền|mat\s*tien|mặt|mat|mt))\s+(?:kiệt|kiet|hẻm|hem|ngõ|ngo|ngách|ngach){E}")

# Luật 4: từ kiệt/hẻm/ngõ/ngách, trừ khi chỉ lối phụ: "kiệt sau", "kiệt hông", "kiệt bên hông", "phía sau là kiệt", "kiệt thoát hiểm", "hẻm hậu"
R4 = re.compile(KIET_W)
R4_SAU = re.compile(rf"\s*(?:sau|hông|hong|bên\s+hông|ben\s+hong|thoát\s+hiểm|thoat\s+hiem|hậu|hau){E}")
R4_TRUOC = re.compile(rf"{B}(?:(?:phía|phia)\s+)?sau\s+(?:(?:nhà|nha)\s+)?(?:là|la)\s+$")

# Luật 5: mặt tiền / mặt phố / MT, trừ "gần / sát / sau lưng / ra mặt tiền" (và "cách mặt tiền", phép thử 17)
R5 = re.compile(MT_W)
R5_TRUOC = re.compile(rf"{B}(?:gần|gan|sát|sat|sau\s+lưng|sau\s+lung|ra|cách|cach)\s+(?:ngay\s+)?$")


def _chuan(s):
    """NFC, chữ thường; không phải chuỗi thì thành rỗng."""
    return unicodedata.normalize("NFC", s if isinstance(s, str) else "").lower()


def _x(m):
    return float(m.group(1).replace(",", "."))


def _co_dia_chi_kiet(t):
    """Luật 2: có K/H liền số (kèm /số hay không). Ngoại lệ: "đường K20" (không có /số) là tên đường."""
    for m in R2.finditer(t):
        if NGOAI_LE_TEN and "/" not in m.group(0) and R2_TEN_DUONG.search(t[:m.start()]):
            continue
        return True
    return False


def _ten_rieng_r4(t, m):
    """Từ kiệt/hẻm/ngõ/ngách tại khớp m thuộc một tên riêng hoặc cụm không phải hẻm: "Võ Văn Kiệt", "Phạm Kiệt", "cửa ngõ", "ngõ vào/trước"."""
    if not NGOAI_LE_TEN:
        return False
    if R4_TEN_TRUOC.search(t[:m.start()]) or R4_CUA_NGO.search(t[:m.start()]):
        return True
    return m.group(0) in ("ngõ", "ngo") and R4_NGO_VAO.match(t, m.end()) is not None


def _doan(t):
    """Xét MỘT đoạn văn (đã chuẩn hóa) theo luật 1 → 5. Trả (lớp, độ sâu, số luật) hoặc None nếu không luật nào quyết định."""
    if not t:
        return None
    m = R1.search(t)                                    # luật 1: chỉ nhận 3 ≤ X ≤ 500; ngoài khoảng thì cụm này không quyết định
    if m and DO_SAU_MIN <= _x(m) <= DO_SAU_MAX:
        return "KIET", _x(m), 1
    if _co_dia_chi_kiet(t):                             # luật 2
        return "KIET", np.nan, 2
    if R3.search(t):                                    # luật 3
        return "KIET", np.nan, 3
    for m in R4.finditer(t):                            # luật 4: có ít nhất một từ không phải lối phụ, không phải tên riêng
        if not R4_SAU.match(t, m.end()) and not R4_TRUOC.search(t[:m.start()]) and not _ten_rieng_r4(t, m):
            return "KIET", np.nan, 4
    for m in R5.finditer(t):                            # luật 5: có ít nhất một "mặt tiền" không đứng sau gần/sát/sau lưng/ra/cách
        if not R5_TRUOC.search(t[:m.start()]):
            return "MT", np.nan, 5
    return None


def phan_loai_vi_tri(tieu_de, mo_ta):
    """Phân loại vị trí vi mô. Tiêu đề trước; tiêu đề không quyết định được thì xét mô tả."""
    for nguon, van_ban in (("tieu_de", tieu_de), ("mo_ta", mo_ta)):
        r = _doan(_chuan(van_ban))
        if r is not None:
            return dict(vi_tri=r[0], do_sau_hem_m=r[1], vi_tri_nguon=f"R{r[2]}_{nguon}")
    return dict(vi_tri="KHONG_RO", do_sau_hem_m=np.nan, vi_tri_nguon="R6")


# Nhóm "mặt tiền + số" (đăng ký trong decision_log.md, mục 15/11/2026 sau điểm dừng 1 của C đợt 1, TRƯỚC KHI ĐỌC TAY):
# văn bản (tiêu đề + " . " + mô tả, đã chuẩn hóa) có "mặt tiền / mặt phố / MT" viết liền một con số (có thể kèm "rộng", "ngang", ":"),
# VÀ không có chỗ nào "mặt tiền / mặt phố / MT" đứng liền trước "đường / phố". Cờ này xét trên cả hai đoạn văn, độc lập với đoạn đã quyết định lớp.
# Nhóm cần theo dõi = tin có vi_tri == "MT" và mt_kem_so == True. Dùng để (a) báo độ đúng lớp MT riêng cho nhóm này và nhóm còn lại (C2.2 bước 4),
# (b) phép kiểm độ vững R8 của C2.3 (xếp nhóm này vào KHONG_RO). Không đổi lớp vi_tri.
MT_KEM_SO = re.compile(rf"{MT_W}\s*(?:rộng\s*|ngang\s*|:\s*)?\d")
MT_DUONG_PHO = re.compile(rf"{MT_W}\s+(?:đường|duong|phố|pho)")


def mt_kem_so(tieu_de, mo_ta):
    """True nếu "mặt tiền" xuất hiện liền một con số và không xuất hiện liền trước "đường/phố" ở đâu cả (xem chú thích trên)."""
    t = f"{_chuan(tieu_de)} . {_chuan(mo_ta)}"
    return bool(MT_KEM_SO.search(t)) and not MT_DUONG_PHO.search(t)


# ---------------------------------------------------------------------------------------------------------------
# Phép thử
# ---------------------------------------------------------------------------------------------------------------
# 17 phép thử của đặc tả (văn bản, lớp, độ sâu; None = trống)
PHEP_THU = [
    ("nhà cách mặt tiền 15m , kiệt 5m ôtô thông", "KIET", 15), ("cách mt 30m thẳng", "KIET", 30), ("Bán nhà 3 tầng kiệt ô tô", "KIET", None),
    ("bán nhà kiệt hải phòng 40m2 thông đường lê duẩn mới xây", "KIET", None), ("K123/45 Trần Cao Vân, nhà 2 tầng", "KIET", None),
    ("lô góc 2 mặt kiệt thoáng", "KIET", None), ("nhà 2 tầng mặt tiền kiệt 5m", "KIET", None), ("hẻm xe hơi, cách đường chính 50 mét", "KIET", 50),
    ("kiệt thông ra mặt tiền Lê Duẩn", "KIET", None), ("nhà mặt tiền đường Nguyễn Văn Linh, kinh doanh", "MT", None),
    ("đất mặt tiền đường 7m5", "MT", None), ("nhà MT, phía sau là kiệt thoát hiểm", "MT", None), ("nhà 2 mặt tiền trước sau, kiệt hông 2m", "MT", None),
    ("đất nền đường bê tông 5m, gần chợ", "KHONG_RO", None), ("nhà gần mặt tiền Điện Biên Phủ", "KHONG_RO", None),
    ("cách biển 500m, đường 7m5", "KHONG_RO", None), ("cách mặt tiền 2km", "KHONG_RO", None),
]
# Phép kiểm thêm (chính tả không dấu, biến thể, ranh giới luật); người viết đặt ra, không có trong đặc tả
PHEP_THU_THEM = [
    ("ban nha kiet 3m oto, cach mat tien 20m", "KIET", 20), ("nha hem xe hoi", "KIET", None), ("nha ngo 3m sat bien", "KIET", None),
    ("H12/3 Hà Huy Tập", "KIET", None), ("nhà k20 tôn đản", "KIET", None), ("mặt tiền hẻm 4m, đường nhựa", "KIET", None),
    ("nhà mt đường 2/9", "MT", None), ("nha mat tien duong le duan", "MT", None), ("nhà mặt phố kinh doanh", "MT", None),
    ("nhà sát mặt tiền, ra mặt tiền 10m", "KHONG_RO", None), ("nhà sau lưng mặt tiền Hùng Vương", "KHONG_RO", None),
    ("nhà kiệt sau, mặt tiền 5m", "MT", None), ("hẻm hậu thông ra đường lớn, mặt tiền đường chính", "MT", None),
    ("cách mặt tiền 600m", "KHONG_RO", None), ("cách mặt tiền 2m, kiệt 3m", "KIET", None), ("cách mặt tiền đường Lê Duẩn khoảng 25,5m", "KIET", 25.5),
    ("", "KHONG_RO", None), ("tuấn 5h30 gặp nhau", "KHONG_RO", None), ("kiệt", "KIET", None),
    # ngoại lệ thêm (tên riêng trùng từ khóa)
    ("bán nhà thông võ văn kiệt, gần biển", "KHONG_RO", None), ("bán nhà mt tô hiến thành, sát võ văn kiệt", "MT", None),
    ("nhà kiệt 3m thông võ văn kiệt", "KIET", None), ("mặt tiền rộng 5m, ngõ vào rộng 5,5m", "MT", None), ("cửa ngõ đi vào khu thương mại", "KHONG_RO", None),
    ("gần đường k20 khuê mỹ", "KHONG_RO", None), ("căn hộ mini mặt tiền đường k20", "MT", None), ("nhà đường k20/5 khuê mỹ", "KIET", None),
    ("nhà kiệt k20 khuê mỹ", "KIET", None), ("ngõ vào 3m, nhà hẻm xe hơi", "KIET", None), ("lô đất phạm kiệt sát hồ xuân hương", "KHONG_RO", None),
    ("mặt tiền 5m, ngõ trước rộng 7.5m", "MT", None),
]


# (tiêu đề, mô tả, mt_kem_so mong đợi)
PHEP_THU_MT_KEM_SO = [
    ("Bán nhà mặt tiền 5m", "", True), ("Bán nhà mặt tiền đường Lê Duẩn", "", False), ("Đất mt 10m5 nguyễn thức", "", True),
    ("nhà mặt tiền đường 7m5", "mặt tiền 5m", False), ("2 mặt tiền trước sau", "", False), ("nhà mặt tiền rộng 5m", "", True),
    ("mặt tiền: 5m", "", True), ("mặt tiền ngang 5m", "", True), ("", "mặt tiền kinh doanh", False), ("nhà mặt phố 4 tầng", "", True),
    ("nha mat tien 5m", "", True), ("mặt tiền Nguyễn Văn Linh", "mặt tiền 7m", True), ("", "", False), (None, float("nan"), False),
]


def kiem():
    ok_all = []

    def bao(ten, ok, ct=""):
        ok_all.append(bool(ok))
        print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {ten}{(': ' + ct) if ct else ''}", flush=True)

    def thu(stt, van_ban, lop, sau, nhan):
        rs = [phan_loai_vi_tri(van_ban, ""), phan_loai_vi_tri("", van_ban)]        # văn bản đặt ở tiêu đề, rồi ở mô tả: hai cách phải cho cùng lớp và độ sâu
        for r in rs:
            ok = r["vi_tri"] == lop and ((sau is None and np.isnan(r["do_sau_hem_m"])) or (sau is not None and r["do_sau_hem_m"] == sau))
            if not ok:
                bao(f"{nhan} {stt}: \"{van_ban}\"", False, f"ra {r['vi_tri']}, độ sâu {r['do_sau_hem_m']}, luật {r['vi_tri_nguon']} (phải {lop}, độ sâu {sau})")
                return
        bao(f"{nhan} {stt}: \"{van_ban}\"", True, f"{lop}, độ sâu {'trống' if sau is None else sau}, luật {rs[0]['vi_tri_nguon']}")

    for i, (v, l, s) in enumerate(PHEP_THU, 1):
        thu(i, v, l, s, "Phép thử đặc tả")
    assert len(PHEP_THU) == 17
    for i, (v, l, s) in enumerate(PHEP_THU_THEM, 1):
        thu(i, v, l, s, "Phép kiểm thêm")
    # tiêu đề quyết định thì mô tả không đổi kết quả; tiêu đề không quyết định thì mô tả quyết định; None/NaN không gây lỗi
    r = phan_loai_vi_tri("Nhà mặt tiền đường X", "nhà trong kiệt 3m")
    bao("Tiêu đề quyết định trước mô tả", r["vi_tri"] == "MT" and r["vi_tri_nguon"] == "R5_tieu_de", f"{r['vi_tri']} {r['vi_tri_nguon']}")
    r = phan_loai_vi_tri("Bán nhà giá tốt", "nhà trong kiệt 3m")
    bao("Tiêu đề không quyết định thì xét mô tả", r["vi_tri"] == "KIET" and r["vi_tri_nguon"] == "R4_mo_ta", f"{r['vi_tri']} {r['vi_tri_nguon']}")
    r = phan_loai_vi_tri(None, float("nan"))
    bao("Đầu vào rỗng/NaN", r["vi_tri"] == "KHONG_RO" and r["vi_tri_nguon"] == "R6", f"{r['vi_tri']} {r['vi_tri_nguon']}")
    for i, (t_, m_, mong) in enumerate(PHEP_THU_MT_KEM_SO, 1):
        kq_ = mt_kem_so(t_, m_)
        bao(f"Phép kiểm nhóm mặt tiền + số {i}: \"{t_}\" / \"{m_}\"", kq_ == mong, f"{kq_} (phải {mong})")
    print(f"\nTổng: {sum(ok_all)}/{len(ok_all)} phép thử đạt (17 phép của đặc tả + {len(ok_all) - 17} phép kiểm thêm).")
    return all(ok_all)


if __name__ == "__main__" and "--kiem" in sys.argv:
    sys.exit(0 if kiem() else 1)

# ---------------------------------------------------------------------------------------------------------------
# Chạy trên dữ liệu (chỉ khi không có --kiem; phần này nằm dưới để import hàm thuần không đụng dữ liệu)
# ---------------------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    import time
    sys.path.insert(0, "src/lib")
    import pandas as pd
    from eval_lib import load_p1
    from g2_b1_lib import Log, vn, so, pct

    T0 = time.time()
    say = Log("results/w2/log_g2_c_vi_tri.txt")

    # ---------- dữ liệu ----------
    b = load_p1(with_osm=False)
    assert len(b) == 51511 and (b.scope_row.values == np.arange(51511)).all()
    raw = pd.read_parquet("data/raw/danang_raw.parquet", columns=["name", "description"])
    assert isinstance(raw.index, pd.RangeIndex)
    # Bộ phân loại chạy máy móc trên MỌI tin để đặc trưng có cho cả tập kiểm tra cuối. Không in, không thống kê gì của tin tap == "khoa".
    ten, mo = raw.name.values[b.raw_row.values], raw.description.values[b.raw_row.values]
    del raw
    kq = pd.DataFrame([phan_loai_vi_tri(t, m) for t, m in zip(ten, mo)])
    mks = np.array([mt_kem_so(t, m) for t, m in zip(ten, mo)])
    t = pd.read_parquet("data/interim/tab_features_p1.parquet").sort_values("scope_row").reset_index(drop=True)
    assert (t.scope_row.values == b.scope_row.values).all() and (t.id.values == b.id.values).all()
    out = pd.DataFrame({"scope_row": b.scope_row.values, "id": b.id.values, "vi_tri": kq.vi_tri.values,
                        "do_sau_hem_m": kq.do_sau_hem_m.astype("float32").values,
                        "do_rong_hem_m": np.where(kq.vi_tri.values == "KIET", t.road_width.values, np.nan).astype("float32"),
                        "vi_tri_nguon": kq.vi_tri_nguon.values, "mt_kem_so": mks})
    # vi_tri_r8: bản của phép kiểm độ vững R8 (C2.3): tin MT thuộc nhóm "mặt tiền + số" xếp vào KHONG_RO
    out["vi_tri_r8"] = np.where((out.vi_tri == "MT") & out.mt_kem_so, "KHONG_RO", out.vi_tri)
    assert len(out) == 51511 and out.vi_tri.isin(["MT", "KIET", "KHONG_RO"]).all()
    out.to_parquet("data/interim/vi_tri_vi_mo_p1.parquet")
    say(f"Đã chạy bộ phân loại trên {so(len(out))} tin (đặc trưng cho mọi tin); lưu data/interim/vi_tri_vi_mo_p1.parquet. Mọi thống kê dưới đây chỉ trên phần CV.")

    # ---------- chỉ phần CV từ đây ----------
    cv = (b.tap == "cv").values
    assert cv.sum() == 43187
    d = b[cv].reset_index(drop=True)
    o = out[cv].reset_index(drop=True)
    d["vi_tri"], d["do_sau"], d["do_rong"], d["nguon"] = o.vi_tri.values, o.do_sau_hem_m.values, o.do_rong_hem_m.values, o.vi_tri_nguon.values
    d["nha_dat"] = np.where(d.la_dat == 1, "Đất", "Nhà (gồm biệt thự/nhà liền kề, Shophouse)")
    d["co_kiet"], d["co_mat_tien"] = t.co_kiet.values[cv], t.co_mat_tien.values[cv]
    n = len(d)
    LOP = ["MT", "KIET", "KHONG_RO"]
    say(f"\nPhần CV: {so(n)} tin, {so(d.unit_cv.nunique())} đơn vị")

    say("\n1. Bảng chéo lớp vị trí × (Nhà, Đất), phần CV:")
    ct = pd.crosstab(d.nha_dat, d.vi_tri).reindex(columns=LOP, fill_value=0)
    ct.loc["Tổng"] = ct.sum()
    for k, r in ct.iterrows():
        say(f"   {k:<42} " + " | ".join(f"{c} {so(r[c])} ({pct(r[c] / r.sum())})" for c in LOP) + f" | cộng {so(r.sum())}")
    ct2 = pd.crosstab(d.loai, d.vi_tri).reindex(columns=LOP, fill_value=0)
    say("   Theo bốn loại hình: " + "; ".join(f"{k}: " + ", ".join(f"{c} {so(r[c])}" for c in LOP) for k, r in ct2.iterrows()))
    ct.reset_index().to_csv("results/w2/g2_c_vi_tri_cheo_nha_dat.csv", index=False, encoding="utf-8-sig")

    say("\n2. Bảng chéo lớp mới × cờ cũ (co_kiet, co_mat_tien), phần CV:")
    nhom_cu = np.select([(d.co_mat_tien == 1) & (d.co_kiet == 0), (d.co_mat_tien == 0) & (d.co_kiet == 1), (d.co_mat_tien == 1) & (d.co_kiet == 1)],
                        ["Chỉ nhắc mặt tiền", "Chỉ nhắc kiệt/hẻm", "Nhắc cả hai"], "Không nhắc")
    ct3 = pd.crosstab(nhom_cu, d.vi_tri).reindex(index=["Chỉ nhắc mặt tiền", "Chỉ nhắc kiệt/hẻm", "Nhắc cả hai", "Không nhắc"], columns=LOP, fill_value=0)
    ct3.insert(0, "tổng", ct3.sum(axis=1))
    for k, r in ct3.iterrows():
        say(f"   {k:<20} tổng {so(r['tổng'])} ({pct(r['tổng'] / n)}) → " + " | ".join(f"{c} {so(r[c])} ({pct(r[c] / r['tổng'])})" for c in LOP))
    say("   (tham chiếu đặc tả, đếm 15/11/2026: chỉ MT 20.320; chỉ kiệt 4.889; cả hai 4.294; không nhắc 13.684)")
    ct3.reset_index(names="nhom_co_cu").to_csv("results/w2/g2_c_vi_tri_cheo_co_cu.csv", index=False, encoding="utf-8-sig")

    k = d[d.vi_tri == "KIET"]
    say(f"\n3. Trong lớp KIET (n {so(len(k))} tin, {so(k.unit_cv.nunique())} đơn vị):")
    say(f"   có độ rộng hẻm: {so(k.do_rong.notna().sum())} ({pct(k.do_rong.notna().mean())}); có độ sâu: {so(k.do_sau.notna().sum())} ({pct(k.do_sau.notna().mean())})")
    qs = [0, .05, .25, .5, .75, .95, 1]
    for ten_, s in [("độ rộng hẻm (m)", k.do_rong.dropna()), ("độ sâu (m)", k.do_sau.dropna())]:
        say(f"   {ten_}, n {so(len(s))}: " + " | ".join(f"p{int(q * 100)} {vn(s.quantile(q), 1)}" for q in qs))
    say(f"   Chéo độ rộng × độ sâu: có cả hai {so((k.do_rong.notna() & k.do_sau.notna()).sum())}; chỉ độ rộng {so((k.do_rong.notna() & k.do_sau.isna()).sum())}; "
        f"chỉ độ sâu {so((k.do_rong.isna() & k.do_sau.notna()).sum())}; không có gì {so((k.do_rong.isna() & k.do_sau.isna()).sum())}")

    say("\n4. Số tin KIET theo bốn nhóm độ rộng của bảng giá đất nhà nước và theo năm khoảng độ sâu:")
    nhom_rong = pd.cut(k.do_rong, [0, 1.7, 3, 4.5, np.inf], right=False, labels=["dưới 1,7 m", "1,7 đến dưới 3 m", "3 đến dưới 4,5 m", "từ 4,5 m"])
    for nm, c in nhom_rong.value_counts(sort=False).items():
        say(f"   độ rộng {nm:<18} {so(c):>6} tin")
    say(f"   độ rộng thiếu             {so(k.do_rong.isna().sum()):>6} tin" + (f" (độ rộng ≤ 0: {so((k.do_rong <= 0).sum())})" if (k.do_rong <= 0).any() else ""))
    nhom_sau = pd.cut(k.do_sau, [0, 50, 100, 150, 200, np.inf], right=False, labels=["dưới 50 m", "50 đến dưới 100 m", "100 đến dưới 150 m", "150 đến dưới 200 m", "từ 200 m"])
    for nm, c in nhom_sau.value_counts(sort=False).items():
        say(f"   độ sâu {nm:<20} {so(c):>6} tin")
    say(f"   độ sâu không ghi          {so(k.do_sau.isna().sum()):>6} tin")
    pd.DataFrame({"nhom": [*nhom_rong.value_counts(sort=False).index.astype(str), "thiếu", *nhom_sau.value_counts(sort=False).index.astype(str), "không ghi"],
                  "loai_nhom": ["độ rộng"] * 5 + ["độ sâu"] * 6,
                  "so_tin": [*nhom_rong.value_counts(sort=False).values, int(k.do_rong.isna().sum()), *nhom_sau.value_counts(sort=False).values, int(k.do_sau.isna().sum())]}
                 ).to_csv("results/w2/g2_c_vi_tri_kiet_nhom.csv", index=False, encoding="utf-8-sig")

    say("\n5. Đơn vị (đường × phường) có từ 2 tin MT và từ 2 tin KIET, phần CV:")
    g = d.groupby("unit_cv").agg(n_mt=("vi_tri", lambda s: int((s == "MT").sum())), n_kiet=("vi_tri", lambda s: int((s == "KIET").sum())), quan=("quan", "first"))
    assert (d.groupby("unit_cv").quan.nunique() == 1).all()
    nd = g[(g.n_mt >= 2) & (g.n_kiet >= 2)]
    say(f"   Tổng: {so(len(nd))}/{so(len(g))} đơn vị; chứa {so(nd.n_kiet.sum())} tin KIET ({pct(nd.n_kiet.sum() / (d.vi_tri == 'KIET').sum())} số tin KIET) và {so(nd.n_mt.sum())} tin MT")
    say("   Theo quận (đơn vị; tin KIET trong đó):")
    bq = nd.groupby("quan").agg(don_vi=("n_kiet", "size"), tin_kiet=("n_kiet", "sum"), tin_mt=("n_mt", "sum")).sort_values("don_vi", ascending=False)
    for q_, r in bq.iterrows():
        say(f"      {q_:<14} {so(r.don_vi):>4} đơn vị; {so(r.tin_kiet):>5} tin KIET; {so(r.tin_mt):>5} tin MT")
    bq.reset_index().to_csv("results/w2/g2_c_vi_tri_don_vi_nhan_dang.csv", index=False, encoding="utf-8-sig")
    say("   (tham chiếu đặc tả theo cờ cũ chỉ-kiệt và chỉ-mặt-tiền: 337 đơn vị; 4.280 tin kiệt; Hải Châu 72, Sơn Trà 72, Thanh Khê 61, Ngũ Hành Sơn 50, Liên Chiểu 42, Cẩm Lệ 25, Hòa Vang 15)")

    say("\n6. Mỗi luật quyết định bao nhiêu tin (phần CV):")
    rl = d.nguon.value_counts()
    ten_luat = {"R1": "luật 1 (cách mặt tiền/đường chính X m)", "R2": "luật 2 (K/H liền số)", "R3": "luật 3 (mặt tiền kiệt/hẻm)", "R4": "luật 4 (từ kiệt/hẻm/ngõ/ngách)",
                "R5": "luật 5 (mặt tiền/mặt phố/MT)", "R6": "luật 6 (còn lại → KHONG_RO)"}
    rows = []
    for r_, nm in ten_luat.items():
        td_, mt_ = int(rl.get(f"{r_}_tieu_de", 0)), int(rl.get(f"{r_}_mo_ta", 0))
        tot = td_ + mt_ + (int(rl.get("R6", 0)) if r_ == "R6" else 0)
        say(f"   {nm:<42} {so(tot):>6} tin ({pct(tot / n)})" + ("" if r_ == "R6" else f"; từ tiêu đề {so(td_)}, từ mô tả {so(mt_)}"))
        rows.append(dict(luat=r_, mo_ta=nm, so_tin=tot, tu_tieu_de=td_, tu_mo_ta=mt_))
    assert sum(r["so_tin"] for r in rows) == n
    pd.DataFrame(rows).to_csv("results/w2/g2_c_vi_tri_luat.csv", index=False, encoding="utf-8-sig")

    # ---------- quan sát thêm (không đổi luật) ----------
    say("\n7. Quan sát thêm, phần CV (số đếm, không đổi luật nào):")
    ten_cv, mo_cv = ten[cv], mo[cv]
    chuan = lambda a: np.array([_chuan(x) for x in a], dtype=object)
    tc, mc = chuan(ten_cv), chuan(mo_cv)
    phu_dinh = re.compile(rf"{B}(?:không|khong|ko|chẳng|chứ\s+không)\s+(?:phải\s+|phai\s+)?(?:là\s+|la\s+)?(?:kiệt|kiet|hẻm|hem|ngõ|ngo){E}")
    r4 = (d.nguon.str.startswith("R4")).values
    nega = np.array([bool(phu_dinh.search(f"{a} . {c}")) for a, c in zip(tc, mc)])
    say(f"   Tin KIET do luật 4 có kèm cụm phủ định (\"không (phải) kiệt/hẻm/ngõ\"): {so((r4 & nega).sum())}/{so(r4.sum())}")
    mt5 = (d.nguon.str.startswith("R5")).values
    chi_so = out.mt_kem_so.values[cv]
    say(f"   Tin MT do luật 5 mà \"mặt tiền\" được viết liền một con số (có thể là bề ngang lô, không phải mặt đường) và không có \"mặt tiền đường/phố\": {so((mt5 & chi_so).sum())}/{so(mt5.sum())}")
    td_kiet = (d.vi_tri == "KIET").values & ~d.nguon.str.startswith("R1").values
    co_sau_mo_ta = np.array([bool(R1.search(m_)) and DO_SAU_MIN <= _x(R1.search(m_)) <= DO_SAU_MAX for m_ in mc])
    say(f"   Tin KIET không do luật 1 mà mô tả có cụm \"cách mặt tiền/đường chính X m\" hợp lệ (độ sâu có thể bổ sung, hiện để trống): {so((td_kiet & co_sau_mo_ta).sum())}/{so(td_kiet.sum())}")
    mo_cls = np.array([(_doan(x) or ("KHONG_RO",))[0] for x in mc])
    xung = (d.vi_tri == "MT").values & (d.nguon == "R5_tieu_de").values & (mo_cls == "KIET")
    say(f"   Tiêu đề quyết định MT (luật 5) nhưng mô tả một mình sẽ cho KIET: {so(xung.sum())}/{so(((d.vi_tri == 'MT').values & (d.nguon == 'R5_tieu_de').values).sum())}")
    say(f"   Tin có ít nhất một đoạn văn rỗng: tiêu đề {so((tc == '').sum())}, mô tả {so((mc == '').sum())}")
    say(f"\nXong trong {vn(time.time() - T0, 1)} giây.")

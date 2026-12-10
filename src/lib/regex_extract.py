"""Bóc đặc trưng từ tên + mô tả tin bằng regex (MIỄN PHÍ, không gọi LLM).

Lấy: mặt tiền (m), độ rộng đường (m), số tầng, phòng ngủ, phòng vệ sinh; các cờ 0/1 (kiệt/hẻm, lô góc, nhà cấp 4, ...).
Không thấy trong văn bản → NaN (trường số) hoặc 0 (cờ). Cờ 0 không chắc là "không có": tin có thể không nhắc tới.
Chạy test:  python src/lib/regex_extract.py
"""
import re, unicodedata
import numpy as np

NUM = r"(\d{1,3}(?:[.,]\d{1,2})?)"
_M = rf"{NUM}\s*m(?:ét|et)?(?:(\d{{1,2}})(?![\d²m]))?(?![²2\w])"   # 7m, 7,5m, 7m5, 10m50 (không nhận m2)

def _to_m(a, b=None):
    """'7,5' -> 7.5; ('7','5') -> 7.5; ('10','50') -> 10.5"""
    v = float(a.replace(",", "."))
    if b:
        v += float("0." + b)
    return v

# ---------- quy tắc PROTOCOL 3.3 (thêm 12/11/2026). Tắt cả hai công tắc thì kết quả giống hệt bản trước (dùng để quy lý do thay đổi) ----------
RULE_M2 = True     # "m2" ngay sau một con số
RULE_DIST = True   # số khoảng cách sau "cách / tới / đến" trong cùng mệnh đề

def _val(num, dec, kind):
    """Giá trị mét của một khớp _M. dec == '2' (đúng một chữ số 2 ngay sau 'm', không có chữ số tiếp theo) là mẫu 'x m2'.
    PROTOCOL 3.3:            mặt tiền     độ rộng đường
      (a) x ≥ 10             x            trống (là diện tích)
      (b) x có phần lẻ       x            x     (gõ nhầm 'm')
      (c) x nguyên 1 chữ số  x,2          x,2   ('5m2' = 5,2 m)
    Trả None khi 'trống'."""
    if RULE_M2 and dec == "2":
        x = float(num.replace(",", "."))
        if x >= 10:
            return x if kind == "front" else None
        if re.search(r"[.,]", num):
            return x
        return x + 0.2
    return _to_m(num, dec)

# ranh giới mệnh đề: dấu chấm/phẩy không nằm giữa hai chữ số, ; : ! ? xuống dòng, ngoặc, gạch đầu dòng có khoảng trắng hai bên
_CLAUSE = re.compile(r"(?<!\d)[.,]|[.,](?!\d)|[;:!?\n()|•]|\s[-–+]\s")
_DIST_WORD = re.compile(r"(?<!\w)(cách|tới|đến)(?!\w)")
_UP_TO = re.compile(r"(?<!\w)lên\s*$")          # "lên tới / lên đến 11m" = "tới mức", không phải khoảng cách (ca thật r72946)

def _is_distance(t, pos):
    """True nếu trong cùng mệnh đề, trước vị trí số `pos`, có 'cách / tới / đến' (PROTOCOL 3.3)."""
    if not RULE_DIST:
        return False
    start = 0
    for m in _CLAUSE.finditer(t, 0, pos):
        start = m.end()
    for m in _DIST_WORD.finditer(t, start, pos):
        if m.group(1) in ("tới", "đến") and _UP_TO.search(t, start, m.start()):
            continue
        return True
    return False

def norm_text(name, desc) -> str:
    s = f"{name if isinstance(name, str) else ''} . {desc if isinstance(desc, str) else ''}"
    s = unicodedata.normalize("NFC", s).lower()
    s = re.sub(r"\bđg\b|\bđ\.(?=\s)", "đường", s)
    s = s.replace("m²", "m2").replace("×", "x").replace("*", "x")
    return re.sub(r"[ \t]+", " ", s)

# ---------- độ rộng đường ----------
_ROAD_KW = r"(?:lòng đường|mặt đường|lộ giới|đường|kiệt|hẻm|ngõ)"
# giữa từ khóa và số cho phép tối đa 5 từ không chứa dấu ngắt, số, hay từ chỉ khoảng cách/kích thước khác
_ROAD = re.compile(rf"(?<![\w]){_ROAD_KW}((?:[ (:\-]+[^\W\d]+){{0,5}})[ (:\-]*{_M}")
_ROAD_BAD_GAP = re.compile(r"\b(cách|gần|ra|tới|đến|chỉ|khoảng|ngang|dài|sâu|mặt tiền|mt|sát|xuống|đi|bộ|diện|tích|rộng rãi)\b")
_DIST_BEFORE = re.compile(r"(cách|gần|ra|tới|đến|vào)\s*(?:mặt\s*)?$")

def road_width(t):
    for m in _ROAD.finditer(t):
        gap = m.group(1)
        if _ROAD_BAD_GAP.search(gap):
            continue
        if _DIST_BEFORE.search(t[max(0, m.start() - 12):m.start()]):
            continue
        if _is_distance(t, m.start(2)):
            continue
        v = _val(m.group(2), m.group(3), "road")
        if v is None:
            continue
        if 1 <= v <= 60:
            return v
    return np.nan

# ---------- mặt tiền ----------
_NGANG = re.compile(rf"(?:\bngang\b|mặt ngang|bề ngang)(?:\s*(?:rộng|là|:|-|khoảng|gần|hơn))*\s*{_M}")
_FRONT = re.compile(rf"(?:mặt tiền|\bmt\b)(?!\s*đường)(?:\s*(?:rộng|dài|là|:|-|khoảng|gần|hơn|tiền))*\s*{_M}")   # "dài": thêm 10/11/2026 ("mặt tiền dài 7,1 m")
# "5x20", "4,8m x 26m"; không nhận "72m2 x 3 tầng" (diện tích nhân số tầng)
_DIM = re.compile(rf"(?<![\d.,m]){NUM}\s*m?\s*(?:\d{{1,2}}\s*)?x\s*{NUM}\s*m?(?![\w²])(?!\s*(?:tầng|lầu|tấm|mê))")

def frontage(t):
    # Chỉ xét khớp ĐẦU TIÊN của mỗi mẫu như bản trước; khớp là số khoảng cách thì bỏ qua, xét khớp kế tiếp.
    for rx in (_NGANG, _FRONT):            # "ngang" đáng tin hơn: "mặt tiền 7m5 Nguyễn Đức An" có thể là độ rộng đường
        for m in rx.finditer(t):
            if _is_distance(t, m.start(1)):
                continue
            v = _val(m.group(1), m.group(2), "front")
            if v is not None and 1 <= v <= 100:
                return v
            break
    for m in _DIM.finditer(t):             # "5x20", "4,8m x 26m": cạnh nhỏ là mặt tiền theo quy ước tin đăng
        if _is_distance(t, m.start(1)):
            continue
        a, b = _to_m(m.group(1)), _to_m(m.group(2))
        v = min(a, b)
        if 1 <= v <= 100 and max(a, b) <= 300:
            return v
        break
    return np.nan

# ---------- số tầng ----------
_WORDNUM = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5, "sáu": 6, "bảy": 7}
_TRET = re.compile(r"(?:(\d)\s*)?trệt\s*[,+\-]?\s*(?:(\d)\s*lửng\s*[,+\-]?\s*)?(\d{1,2})\s*(?:lầu|tầng|tấm)")
_FLOOR = re.compile(r"(?<![\d.,/])(\d{1,2}(?:[.,]5)?|một|hai|ba|bốn|sáu|bảy)\s*(?:tầng|tấm|lầu|mê)\b")
_GAC_LUNG = re.compile(r"gác lửng|tầng lửng|trệt lửng|lửng đúc")
# "xây được 7 tầng", "cho phép 9 tầng", "quy hoạch 5 tầng": chiều cao được phép, không phải nhà hiện có
_FLOOR_NOT_ACTUAL = re.compile(r"(xây|xd|cho phép|được|quy hoạch|qh|lên|tới|đến|cao tối đa|mật độ|thiết kế được)[^.,;\n]{0,15}$")
_LEVEL4 = re.compile(r"cấp\s*(?:4|iv|bốn)\b|\bc4\b")

def floors(t):
    m = _TRET.search(t)
    if m:
        v = 1 + (1 if m.group(2) else 0) + int(m.group(3))
        if v <= 15:
            return float(v)
    for m in _FLOOR.finditer(t):
        if _FLOOR_NOT_ACTUAL.search(t[max(0, m.start() - 25):m.start()]):
            continue
        g = m.group(1)
        v = _WORDNUM.get(g) or float(g.replace(",", "."))
        if 1 <= v <= 15:
            return float(v)
    lung = _GAC_LUNG.search(t) is not None
    if _LEVEL4.search(t):                  # nhà cấp 4 = một tầng; có gác lửng thì thêm nửa tầng
        return 1.5 if lung else 1.0
    return 1.5 if lung else np.nan

# ---------- phòng ----------
_BED = re.compile(r"(?<![\d.,/])(\d{1,2})\s*(?:phòng ngủ|p\.?\s*ngủ|pn\b|ngủ\b)")
_BATH = re.compile(r"(?<![\d.,/])(\d{1,2})\s*(?:nhà vệ sinh|phòng vệ sinh|vệ sinh|wc\b|toilet|vs\b|phòng tắm|p\.?\s*tắm)")

def _count(rx, t, hi):
    m = rx.search(t)
    if m:
        v = int(m.group(1))
        if 1 <= v <= hi:
            return float(v)
    return np.nan

# ---------- cờ ----------
FLAGS = {
    "co_kiet": r"\bkiệt\b|\bhẻm\b|\bngõ\b|\bngách\b",
    "co_mat_tien": r"mặt tiền|mặt phố|\bmt\b",
    "co_lo_goc": r"lô góc|căn góc|nhà góc|góc 2 m|góc hai m|\bgóc\b.{0,12}mặt tiền",
    "co_2_mat_tien": r"(?:2|hai|3|ba) (?:mặt tiền|mt\b|mặt đường|mặt kiệt|mặt thoáng)",   # kể cả trước sau; khác lô góc
    "co_cap4": _LEVEL4.pattern,
    "co_so": r"sổ đỏ|sổ hồng|\bshr\b|sổ riêng|có sổ|sẵn sổ|đã có sổ",
    "co_oto": r"ô\s*tô|\boto\b|xe hơi",
    "co_kinh_doanh": r"kinh doanh|buôn bán|\bkd\b",
    "co_gan_bien": r"gần biển|sát biển|view biển|ra biển|cách biển|ven biển|view sông|sát sông|ven sông",
    "co_noi_that": r"nội thất",
    "co_dang_thue": r"đang cho thuê|dòng tiền|cho thuê \d",
    "co_khu_do_thi": r"khu đô thị|\bkđt\b|khu dân cư|\bkdc\b",
    "co_can_gap": r"cần bán gấp|bán gấp|giảm sâu|cắt lỗ|ngộp|giá rẻ",
}
_FLAGS_RX = {k: re.compile(v) for k, v in FLAGS.items()}

# ---------- cờ tòa căn hộ (thêm 12/11/2026, PROTOCOL 3.3): cả tòa nhà cho thuê theo phòng ----------
# Chỉ xét TIÊU ĐỀ: trong mô tả cụm này thường là gợi ý công năng ("thích hợp xây tòa căn hộ"), chữ ký môi giới hay công trình lân cận
# (đọc 8 tin Đất có cụm này trong mô tả: 0/8 là tòa căn hộ). Căn cứ T4/7: 8/10 tin nhóm nhà có "căn hộ" trong tiêu đề là loại này.
_TOA = re.compile(r"(?:tòa|toà)\s*(?:nhà\s*)?(?:căn hộ|chdv)|căn hộ dịch vụ|\bchdv\b")
_INTENT = re.compile(r"(?:xây|xd|thích hợp|phù hợp|làm|đầu tư|quy hoạch|lên|được)[^.,;\n]{0,25}$")

def toa_can_ho(name) -> int:
    """1 nếu tiêu đề nói tin là tòa căn hộ / căn hộ dịch vụ, không tính cụm chỉ ý định ('phù hợp xây tòa căn hộ')."""
    t = norm_text(name, "")
    return int(any(not _INTENT.search(t[max(0, m.start() - 40):m.start()]) for m in _TOA.finditer(t)))

def extract(name, desc) -> dict:
    t = norm_text(name, desc)
    out = {"re_road_width": road_width(t), "re_frontage": frontage(t), "re_floors": floors(t),
           "re_bedrooms": _count(_BED, t, 30), "re_bathrooms": _count(_BATH, t, 30)}
    for k, rx in _FLAGS_RX.items():
        out[k] = int(rx.search(t) is not None)
    return out

if __name__ == "__main__":
    road = {"đường 7m5 nguyễn xí": 7.5, "đường (10m5) hoàng tăng bí": 10.5, "đường: 5m lề 1m5": 5, "đường lớn 15m": 15,
            "đường trước nhà 5m5, vỉa hè": 5.5, "trục đường 7,5m": 7.5, "kiệt rộng 3,5m đường": 3.5, "kiệt bê tông 3m5": 3.5,
            "lộ giới 5.5m": 5.5, "cách đường chỉ 20m": None, "đường 2 tháng 9": None, "đường số 5 giá 3 tỷ": None,
            "ra đường lớn 200m": None, "đường trương văn đa(7m5)": 7.5, "diện tích 100m2 đường": None, "đường 100m2": None}
    for k, v in road.items():
        r = road_width(k)
        assert (np.isnan(r) if v is None else r == v), (k, r, v)
    road_extra = {"kiệt vào rộng 2.5m, kiệt sau rộng 5m": 2.5, "đường vào rộng 7.5m": 7.5}
    for k, v in road_extra.items():
        assert road_width(k) == v, (k, road_width(k), v)
    front = {"ngang 6m, đường lớn": 6, "ngang 5m5": 5.5, "mặt tiền 5m": 5, "(12.5x16m)": 12.5, "4,8m x 26m = 120m": 4.8,
             "mt đường 7m5": None, "mặt tiền đường 7,5m": None, "dt 72m2 (4x18m)": 4, "(6,6x21m)": 6.6,
             "dt: 72m2 x 3 tầng": None, "lô mặt tiền 7m5 nguyễn đức an. dt 75m2 ngang 5m": 5,
             "mặt tiền dài 7,1 m": 7.1, "mặt tiền 7,1m": 7.1, "400m2 20x20 đường": 20}
    for k, v in front.items():
        r = frontage(k)
        assert (np.isnan(r) if v is None else r == v), (k, r, v)
    fl = {"nhà 3 tầng": 3, "nhà 2 mê kiên cố": 2, "1 trệt 2 lầu": 3, "1 trệt 1 lửng 2 lầu": 4, "xây được 7 tầng": None,
          "nhà cấp 4 kiệt": 1, "gần mê linh": None, "tầng 2: 2 phòng": None, "nhà 5 tấm công năng": 5, "hai tầng": 2,
          "cho phép xây 9 tầng": None, "3 tầng 3 mê": 3, "nhà 3.5 tầng": 3.5, "nhà gác lửng đúc": 1.5, "nhà cấp 4 gác lửng": 1.5, "nhà 2,5 tầng": 2.5}
    for k, v in fl.items():
        r = floors(k)
        assert (np.isnan(r) if v is None else r == v), (k, r, v)
    e = extract("Bán nhà 3 tầng kiệt ô tô", "3pn, 2 wc, lô góc, sổ hồng")
    assert e["re_bedrooms"] == 3 and e["re_bathrooms"] == 2 and e["co_kiet"] and e["co_lo_goc"] and e["co_so"] and e["co_oto"]
    n_old = len(road) + len(front) + len(fl) + 1

    # ---- test PROTOCOL 3.3, lấy từ ca thật đã đọc trong results/w2/audit/ (id trong ngoặc) ----
    near = lambda r, v: (np.isnan(r) if v is None else abs(r - v) < 1e-9)
    front_p = {  # "m2": (a) x ≥ 10 → x; (b) có phần lẻ → x; (c) một chữ số → x,2
        "bán lô đất siêu đẹp ngang 7m2 kiệt oto chế lan viên": 7.2,                      # r35401 (c), cột gốc 7,2
        "diện tích: 532.4m2 (ngang 13.8m2 nở hậu 24m) đất full thổ cư": 13.8,           # r148144 (a, có phần lẻ), gốc 13,8
        "bán đất dt 223m2 - ngang 10m2 - tặng bản thiết kế 6 tầng": 10.0,                # r155953 (a), gốc 10
        "diện tích: 88,2m2 ngang 4.5m2. đối diện là toà căn hộ": 4.5,                    # r44490 (b), gốc 4,5
        "diện tích đất: 139m2 (ngang 8,55m2 nở hậu). đường rộng 33m": 8.55,              # r112857 (b), gốc 8,55
        "dt: 67m2 (ngang 8,3m2). - phù hợp đầu tư": 8.3,                                 # r90128 (b), gốc 8,3
        "diện tích 112m2, mặt tiền: 4m2 nở hậu: 4m3": 4.2,                                # r12618 (c), gốc 4,2
        # khoảng cách: số sau "cách / tới / đến" trong cùng mệnh đề
        "vị trí : nhà cách mặt tiền 15m , kiệt 5m ôtô thông": None,                       # r115833
        "đường nhựa 8m k249 hà huy tập cách mt 30m thẳng tưng": None,                    # r70837
        "căn nhà 2 tầng đúc cách mt 30m phường an khê mới": None,                        # r95303
        "t rộng 3m, thông thái thị bôi, cách mặt tiền 50m gần sân bay": None,            # r137920
        "lô đất diện tích lên tới 11 x 20m": 11.0,                                       # "lên tới / lên đến" = tới mức, không phải khoảng cách (như r72946)
        "nhà cách đường chính 7m x 14m": None,                                           # "a x b" sau "cách" cũng bỏ
        "cách biển 300m. diện tích 100m2 ngang 5m": 5.0,                                  # "cách" ở mệnh đề khác
    }
    road_p = {
        "bán nhà kiệt hải phòng 40m2 thông đường lê duẩn mới xây": None,                  # r3302 (a) diện tích
        "bán nhà kiệt hoàng diệu - 38m2 giá chỉ 2 tỷ 65": None,                           # r102311 (a)
        "giá 3.950 tỷ. trục đường 7.5m2 rộng - thoáng - đẹp": 7.5,                        # r24474 (b)
        "nở hậu 4,63m - đường: 5m2, lề 1,5m đặc điểm": 5.2,                              # r7861 (c)
        "bán lô góc 2 mặt tiền đường 10m2 bùi trang chước": None,                         # r85200 (a)
        "đặc điểm: góc 2 mặt tiền, đường rộng 10,5m2 quý ac nhà đầu tư": None,           # r77333 (a, ≥ 10)
        "nhà cách mặt tiền 15m , kiệt 5m ôtô thông": 5.0,                                 # r115833: mệnh đề sau dấu phẩy
        "trục đường chính hướng ra biển. đường 7m5, vỉa hè 4m": 7.5,                     # r44228: "ra" không là từ khoảng cách
        "chỉ cách mặt tiền đường chính 50m, bạn sẽ lạc vào": None,                        # r112239
    }
    for k, v in front_p.items():
        assert near(frontage(k), v), (k, frontage(k), v)
    for k, v in road_p.items():
        assert near(road_width(k), v), (k, road_width(k), v)
    toa = {"Tòa căn hộ 6 tầng mới xây MT Lê Văn Hưu - Mỹ An": 1,                         # r11137
           "Bán gấp toà CHDV 4T-Sát Lê Thanh Nghị-Sẵn dòng tiền vip": 1,                  # r149645
           "CHÀO BÁN TOÀ CĂN HỘ 5 TẦNG THANG MÁY SÁT BIỂN MỸ KHÊ": 1,                     # r74405
           "Bán căn hộ chung cư 2PN view sông": 0, "CC bán nhà Hoà Minh 15, mới 100%, gần biển": 0,   # r164263
           "Bán đất mặt tiền phù hợp xây tòa căn hộ dòng tiền": 0}                                   # cụm chỉ ý định (như r18570, r71690)
    for k, v in toa.items():
        assert toa_can_ho(k) == v, (k, v)
    # tắt hai công tắc thì trở về kết quả bản trước
    RULE_M2 = RULE_DIST = False
    assert frontage("ngang 13.8m2 nở hậu") == 14.0 and road_width("kiệt hải phòng 40m2 thông") == 40.2 and frontage("cách mt 30m thẳng") == 30
    RULE_M2 = RULE_DIST = True
    n_new = len(front_p) + len(road_p) + len(toa) + 1
    print(f"Tất cả test đạt: {n_old} test cũ (+{len(road_extra)} test phụ) và {n_new} test mới (PROTOCOL 3.3) = {n_old + len(road_extra) + n_new}")

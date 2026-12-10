"""Regex đặc điểm căn hộ (w5; bảng nhãn docs/w5/NHAN_DAC_DIEM.md bản 1 + 15 quy ước bổ sung).

Hàm thuần, import không có tác dụng phụ. Đầu vào của mọi hàm: văn bản đã chuẩn hóa bằng `van_ban(tieu_de, mo_ta)`
(NFC, chữ thường, "tiêu đề . mô tả"). Mỗi hàm trả đúng bộ giá trị của cột tương ứng trong bảng nhãn.
Nguồn: mở rộng src/w4/cc_regex_v2.py (RX1, R2, TANG, MA_CAN) và src/vin/vin_regex.py; tầng viết chặt hơn
(regex tầng Đà Nẵng không đạt, precision 0,44–0,64).
Bước 1b (04/12): sửa theo quy ước bổ sung (QƯ2 nhieu_can, QƯ3 sổ, QƯ4/11 nội thất, QƯ5/10 ưu đãi, QƯ6/13 người đăng,
QƯ7 tình trạng, QƯ8 penthouse, QƯ9 lầu/mã căn che, QƯ12 view nội khu, QƯ14 loại hình). Luật viết từ chữ của quy ước,
không xem văn bản 150 tin dùng để chấm.
"""
import math, re, unicodedata

MAC_DINH = {"tang_so": None, "tang_nhom": "khong_ro", "view": "khong_ro", "can_goc": "khong_ro", "loai_can": "thuong",
            "noi_that": "khong_ro", "so_hong": "khong_ro", "nguoi_dang": "khong_ro", "uu_dai": "khong", "chiet_khau_pct": None,
            "loai_hinh": "thuong_mai", "tinh_trang": "khong_ro", "nam_ban_giao": None, "nhieu_can": "khong"}
COT = list(MAC_DINH)
COT_CAN = ["tang_so", "tang_nhom", "view", "can_goc", "loai_can", "noi_that", "so_hong"]   # thuộc tính của căn (QƯ1, QƯ2)

def van_ban(tieu_de, mo_ta):
    f = lambda s: unicodedata.normalize("NFC", s if isinstance(s, str) else "")
    return (f(tieu_de) + " . " + f(mo_ta)).lower()

def _truoc(t, a, n): return t[max(0, a - n):a]
def _sau(t, b, n): return t[b:b + n]

# ---------- loại căn (dùng chung để loại "liệt kê loại căn của dự án") ----------
LOAI_CAN = r"(?:studio|\d\s*\+?\s*(?:pn|br)|\d\s*phòng\s*ngủ|penthouse|duplex|dual\s*key|thông\s*tầng|shophouse|sky\s*villa|garden\s*villa)"
def _trong_danh_sach(t, a, b):
    """Đoạn [a, b) nằm trong một danh sách loại căn (loại căn khác ngay trước/sau, cách bằng dấu phẩy, gạch, 'và', '/')."""
    return bool(re.search(LOAI_CAN + r"\s*(?:,|/|-|–|và|\+|đến|)\s*$", _truoc(t, a, 18)) or
                re.search(r"^\s*(?:,|/|-|–|và|\+|đến)\s*" + LOAI_CAN, _sau(t, b, 18)))
_QUY = r"(?:quỹ\s*căn|giỏ\s*hàng|các\s*căn|nhiều\s*căn|có\s*đủ|đủ\s*loại|đa\s*dạng|gồm|bao\s*gồm|từ)"

# ---------- tầng ----------
_TANG = re.compile(r"(?:tầng|lầu)\s*(?:số\s*)?[:\-]?\s*(\d{1,2})(a|b)?\b")
_MA_CAN = re.compile(r"(?<![\w.])(?:căn\s*(?:hộ\s*)?(?:số\s*|mã\s*)?[:\-]?\s*)?([a-z]{1,2}\d{0,2})\s*[-.]\s*(\d{1,2})(a)?\s*[-.]\s*(\d{2})(?![\w])")
_CAN_SO = re.compile(r"(?:căn|mã\s*căn|căn\s*hộ)\s*(?:số\s*)?[:\-]?\s*(?:[a-z]{1,2}\d?\s*[-.]?\s*)?(\d{1,2})(\d{2})(?!\d)"
                     r"(?!\s*(?:[.,]\d|m|m2|m²|㎡|m\s*2|met|mét|pn|phòng|ngủ|tr|triệu|tỷ|ty|năm))")
def tang_so(t):
    """Tầng của căn đang bán (1–70) hoặc None. Chặt hơn cc_regex_v2: bỏ tầng của tòa, dải tầng, tầng hầm/tiện ích/TTTM, tiến độ thi công."""
    for m in _TANG.finditer(t):
        a, b = m.start(), m.end(); n = int(m.group(1))
        if not 1 <= n <= 70: continue
        sau, truoc = _sau(t, b, 14), _truoc(t, a, 40)
        if re.match(r"\s*(?:tầng|hầm|nổi|block|tòa|toà|thang|/\s*\d|[-–,]\s*\d|đến|tới|trở\s*lên|trở\s*xuống|là|gồm|dành|và\s*(?:tầng|lầu)|\+\s*(?:tầng|lầu)|&|thương\s*mại|tttm|để\s*xe|đỗ\s*xe)", sau): continue
        if re.search(r"(?:thi\s*công|xây(?:\s*dựng)?|bê\s*tông|đổ|cất\s*nóc|hoàn\s*thiện|lên\s*tới|đã\s*lên)\s*(?:\S+\s*){0,3}$", truoc): continue
        if re.search(r"(?:từ|các|gồm|cao|khối\s*đế|đế|tiện\s*ích|bể\s*bơi|hồ\s*bơi|sảnh|gym|tttm|trung\s*tâm\s*thương\s*mại|shophouse|kiot|ki\s*ốt)\s*$", _truoc(t, a, 22)): continue
        if re.search(r"\d\s*$", _truoc(t, a, 3)): continue   # "30 tầng 12" — số trước chữ tầng
        if re.search(r"(?:tầng|lầu)\s*\d{1,2}\s*(?:và|\+|&|,)\s*$", _truoc(t, a, 14)): continue   # "tầng 1 và tầng 2" (hai sàn duplex)
        return n
    for m in _MA_CAN.finditer(t):
        n = int(m.group(2))
        if 1 <= n <= 70 and not re.search(r"(?:ngày|đt|sđt|hotline|zalo|lh|liên\s*hệ|giá|tỷ|tr)\s*[:\-]?\s*$", _truoc(t, m.start(), 12)) \
                and not _dong_lien_he(t, m.start()): return n
    for m in _CAN_SO.finditer(t):
        n, c = int(m.group(1)), int(m.group(2))
        if 1 <= n <= 70 and 1 <= c <= 40 and not _dong_lien_he(t, m.start()): return n
    return None

def _dong_lien_he(t, a):
    """QƯ9: số phòng ở dòng liên hệ / địa chỉ văn phòng (không phải mã căn đang bán)."""
    return bool(re.search(r"(?:phòng(?!\s*(?:ngủ|khách|tắm|vệ|wc|bếp|kinh))|văn\s*phòng|\bvp|địa\s*chỉ|\bđc|liên\s*hệ|\blh|hotline|zalo|sđt|\bđt)\b[^.\n]{0,25}$", _truoc(t, a, 30)))

def tang_nhom(t):
    if re.search(r"tầng\s*trệt", t): return "thap"
    for nhom, pat in [("cao", r"tầng\s*cao"), ("trung", r"tầng\s*trung"), ("thap", r"tầng\s*thấp")]:
        for m in re.finditer(pat, t):
            if re.search(r"(?:nhiều|các|suất|quỹ|giỏ\s*hàng|từ|những|còn|có\s*cả|đủ)\s*(?:\S+\s*){0,3}$", _truoc(t, m.start(), 25)): continue
            if re.match(r"\s*(?:tầng|nhất)", _sau(t, m.end(), 8)) and nhom != "cao": continue
            return nhom
    return "khong_ro"

# ---------- view ----------
_VIEW_DAU = r"(?:view|hướng\s*view|nhìn(?:\s*thẳng|\s*ra|\s*xuống|\s*về)?|tầm\s*nhìn(?:\s*ra)?|trực\s*diện|ngắm(?:\s*trọn)?)\s*(?:trực\s*diện\s*|thẳng\s*|ra\s*|trọn\s*|toàn\s*cảnh\s*|cả\s*)?"
_VIEW = [("mat_nuoc", r"(?:sông|hồ(?!\s*bơi)|biển|kênh|mặt\s*nước|vịnh)"), ("cong_vien", r"(?:công\s*viên|cv\b)"),
         ("thanh_pho", r"(?:thành\s*phố|tp\b|landmark|pháo\s*hoa|toàn\s*thành|city|phố\s*cổ|trung\s*tâm\s*thành\s*phố)"),
         ("noi_khu", r"(?:nội\s*khu|bể\s*bơi|hồ\s*bơi|vườn\s*nội\s*khu)")]
def view(t):
    best = None
    for nhan, obj in _VIEW:
        for m in re.finditer(_VIEW_DAU + obj, t):
            if re.search(r"(?:không|ko|k)\s*$", _truoc(t, m.start(), 6)): continue
            nh = nhan
            if nhan in ("mat_nuoc", "cong_vien") and re.match(r"[^.,;\n]{0,15}?(?:nội\s*khu|trong\s*(?:dự\s*án|khu\s*đô\s*thị|khuôn\s*viên))", _sau(t, m.end(), 30)):
                nh = "noi_khu"   # QƯ12: công viên / hồ nội khu → noi_khu
            if best is None or m.start() < best[0]: best = (m.start(), nh)
            break
    return best[1] if best else "khong_ro"

def can_goc(t):
    for m in re.finditer(r"căn\s*góc|(?:hai|2|ba|3)\s*mặt\s*thoáng|góc\s*(?:2|hai|3|ba)\s*mặt", t):
        if re.search(r"(?:không\s*phải|ko\s*phải|có\s*cả|quỹ|giỏ\s*hàng|các|nhiều|còn)\s*(?:\S+\s*){0,2}$", _truoc(t, m.start(), 22)): continue
        return "co"
    return "khong_ro"

def loai_can(t):
    best = None
    for nhan, pat in [("penthouse", r"penthouse"), ("duplex", r"duplex|thông\s*tầng|sky\s*villa"), ("dual_key", r"dual\s*key"),
                      ("studio", r"studio"), ("shophouse", r"shophouse\s*khối\s*đế|shophouse|ki\s*ốt|kiot|kiốt")]:
        for m in re.finditer(pat, t):
            if _trong_danh_sach(t, m.start(), m.end()): continue
            if re.search(_QUY + r"\s*(?:\S+\s*){0,2}$", _truoc(t, m.start(), 22)): continue
            if nhan == "shophouse" and re.search(r"(?:gần|cạnh|dưới|chân\s*đế|tầng\s*\d|khối\s*đế\s*là|hệ\s*thống)\s*(?:\S+\s*){0,2}$", _truoc(t, m.start(), 22)): continue
            if nhan == "penthouse" and re.search(r"(?:tầng|lầu)\s*$", _truoc(t, m.start(), 8)): continue   # QƯ8: "tầng penthouse" → căn thường
            if best is None or m.start() < best[0]: best = (m.start(), nhan)
            break
    if best and best[1] == "duplex" and re.search(r"penthouse", t[max(0, best[0] - 15):best[0] + 25]): return "penthouse"   # QƯ8: penthouse-duplex
    return best[1] if best else "thuong"

def noi_that(t):
    def co(pat, loai=()):
        for m in re.finditer(pat, t):
            if re.search(r"(?:tặng|gói|hỗ\s*trợ)\s*(?:\S+\s*){0,2}$", _truoc(t, m.start(), 16)): continue
            if any(re.search(x, _truoc(t, m.start(), 25) + _sau(t, m.end(), 25)) for x in loai): continue
            return True
        return False
    BG = r"bàn\s*giao|tiêu\s*chuẩn|chủ\s*đầu\s*tư|cđt"   # QƯ11: nội thất theo tiêu chuẩn bàn giao của chủ đầu tư → co_ban
    if co(r"không\s*(?:có\s*)?nội\s*thất"): return "tho"   # QƯ4
    if co(r"liền\s*tường|dính\s*tường"): return "co_ban"   # QƯ4: kể cả "full nội thất liền tường"
    for m in re.finditer(r"nội\s*thất\s*(?:cao\s*cấp|nhập\s*khẩu|sang\s*trọng|xịn)|full\s*nội\s*thất\s*cao\s*cấp", t):
        tr = _truoc(t, m.start(), 30)
        if re.search(r"(?:tặng|gói|hỗ\s*trợ)\s*(?:\S+\s*){0,2}$", tr): continue
        if re.search(r"(?:" + BG + r")\s*(?:\S+\s*){0,3}$", tr): continue   # "bàn giao nội thất cao cấp" → co_ban (dưới)
        return "cao_cap"
    if co(r"(?:full|đầy\s*đủ|trọn\s*bộ|đủ)\s*(?:nội\s*thất|đồ)|nội\s*thất\s*đầy\s*đủ|nội\s*thất\s*full|full\s*đồ", (r"liền\s*tường|dính\s*tường",)): return "day_du"
    if co(r"nội\s*thất\s*(?:cơ\s*bản|liền\s*tường|chủ\s*đầu\s*tư|cđt|bàn\s*giao)|bàn\s*giao\s*(?:cơ\s*bản|hoàn\s*thiện|full|đầy\s*đủ|kèm|thiết\s*bị|nội\s*thất)"
          r"|hoàn\s*thiện\s*cơ\s*bản|thiết\s*bị\s*(?:bàn\s*giao|cao\s*cấp)|(?:" + BG + r")\s*(?:\S+\s*){0,3}nội\s*thất\s*(?:cao\s*cấp|nhập\s*khẩu)"): return "co_ban"
    if co(r"bàn\s*giao\s*thô|nhà\s*thô|căn\s*thô|hoàn\s*thiện\s*thô"): return "tho"
    return "khong_ro"

def so_hong(t):
    if re.search(r"chờ\s*sổ|sắp\s*(?:có|ra|nhận)\s*sổ|đang\s*làm\s*sổ|chưa\s*có\s*sổ|chưa\s*ra\s*sổ", t): return "cho_so"
    # QƯ3: sổ ĐÃ có → co_so; "sổ hồng (lâu dài)", "pháp lý: sổ hồng" chỉ co_so khi căn không ở dự án đang xây / chưa bàn giao
    if re.search(r"đã\s*(?:có|ra)\s*sổ|có\s*sẵn\s*sổ|sổ\s*(?:hồng|đỏ)?\s*sẵn|sẵn\s*sổ|sổ\s*(?:hồng|đỏ)\s*chính\s*chủ|đã\s*có\s*sổ\s*(?:hồng|đỏ)|sổ\s*(?:hồng|đỏ)\s*đã\s*có", t): return "co_so"
    hd = None
    for m in re.finditer(r"hđmb|hợp\s*đồng\s*mua\s*bán", t):   # loại "giá trị / vay % / ký HĐMB" (cc_regex_v2 R2 ph_hdmb)
        if re.search(r"(?:giá\s*trị|vay|%|ký|kí|thanh\s*toán|đóng|thể\s*hiện|trong)\s*(?:\S+\s*){0,2}$", _truoc(t, m.start(), 22)): continue
        hd = "hdmb"; break
    yeu = bool(re.search(r"sổ\s*(?:hồng|đỏ)|có\s*sổ|sổ\s*lâu\s*dài|shr\b", t))
    if yeu:
        if tinh_trang(t) == "dang_xay": return hd or "khong_ro"
        return "co_so"
    return hd or "khong_ro"

# QƯ6, QƯ13. Tín hiệu mạnh phía chủ đầu tư: chính sách bán hàng của chủ đầu tư. Tín hiệu yếu: giỏ hàng / quỹ căn / booking.
_CDT = r"mở\s*bán|chính\s*sách\s*bán\s*hàng|giá\s*gốc\s*(?:chủ\s*đầu\s*tư|cđt)|trực\s*tiếp\s*(?:từ\s*)?(?:chủ\s*đầu\s*tư|cđt)|phòng\s*kinh\s*doanh|\bpkd\b|đại\s*lý\s*(?:phân\s*phối|f1|chính\s*thức)|\bf1\b|nhận\s*đặt\s*chỗ|suất\s*ngoại\s*giao|ra\s*mắt|tiến\s*độ\s*thanh\s*toán|ân\s*hạn\s*(?:nợ\s*)?gốc|chiết\s*khấu|hỗ\s*trợ\s*lãi\s*suất"
_CDT_YEU = r"giỏ\s*hàng|booking|quỹ\s*căn"
_BL = (r"(?<!sổ )(?<!sổ hồng )(?<!sổ đỏ )chính\s*chủ(?!\s*(?:sổ|đứng\s*tên))|chủ\s*(?:nhà\s*)?(?:cần\s*)?bán|tôi\s*(?:cần\s*)?bán|bán\s*lại|chuyển\s*nhượng|sang\s*nhượng|nhà\s*mình|căn\s*(?:hộ\s*)?(?:của\s*)?mình|"
       r"gia\s*đình\s*(?:mình\s*|tôi\s*)?(?:cần\s*|muốn\s*)?bán|đã\s*thanh\s*toán\s*\d|nhượng\s*lại|chuyển\s*đổi\s*đầu\s*tư|cắt\s*lỗ")
def nguoi_dang(t):
    a, ay, b = bool(re.search(_CDT, t)), bool(re.search(_CDT_YEU, t)), bool(re.search(_BL, t))
    if b and not a: return "ban_lai"          # câu nói rõ người bán thắng "giỏ hàng" / "quỹ căn"
    if a and not b: return "chu_dau_tu"
    if ay and not b: return "chu_dau_tu"
    return "khong_ro"                          # hai phía ngang nhau, hoặc chỉ có "cần bán / bán gấp"

_UD = (r"chiết\s*khấu|ưu\s*đãi|hỗ\s*trợ\s*lãi\s*suất|ân\s*hạn|giãn\s*(?:tiến\s*độ|thanh\s*toán)|\bck\s*\d|miễn\s*(?:phí\s*)?lãi|0\s*%\s*lãi|lãi\s*suất\s*0\s*%|"
       r"tặng\s*(?:gói|voucher|\d|chỗ|slot|suất|ô\s*tô|xe|phí|nội\s*thất|bộ|quà|vàng|thẻ|kỳ|năm)|quà\s*tặng|miễn\s*(?:\d+\s*(?:năm|tháng)\s*)?phí\s*(?:quản\s*lý|dịch\s*vụ|gửi\s*xe)")   # QƯ5: quà tặng
_NGAN_HANG = r"ngân\s*hàng|\bnh\b|bank|vay|cho\s*vay|\bvcb|vietcombank|bidv|vietinbank|techcombank|mb\s*bank|vpbank"
def uu_dai(t):
    """QƯ10: chỉ tính ưu đãi do bên bán đưa ra; 'ngân hàng hỗ trợ vay, lãi suất ưu đãi x%' → khong."""
    for m in re.finditer(_UD, t):
        cua_so = t[max(0, m.start() - 45):m.end() + 25]
        if re.search(_NGAN_HANG, cua_so) and not re.search(r"chủ\s*đầu\s*tư|\bcđt\b|chiết\s*khấu|ân\s*hạn|hỗ\s*trợ\s*(?:100\s*%\s*)?lãi\s*suất", cua_so):
            continue
        return "co"
    return "khong"

def chiet_khau_pct(t):
    best = None
    for m in re.finditer(r"(?:chiết\s*khấu|\bck)\s*(?:lên\s*(?:tới|đến)\s*|tới\s*|đến\s*|ngay\s*|thêm\s*)?(\d{1,2}(?:[.,]\d{1,2})?)\s*%", t):
        x = float(m.group(1).replace(",", "."))
        if 0 < x <= 50: best = x if best is None else max(best, x)
    return best

def loai_hinh(t):
    NN = r"(?:người|kh|khách(?:\s*hàng)?|cá\s*nhân)\s*(?:quốc\s*tịch\s*)?nước\s*ngoài"
    for nhan, pat in [("noxh", r"nhà\s*ở\s*xã\s*hội|\bnoxh\b|nhà\s*ở\s*thu\s*nhập\s*thấp"), ("tai_dinh_cu", r"tái\s*định\s*cư|\btđc\b"),
                      ("tap_the", r"khu\s*tập\s*thể|nhà\s*tập\s*thể|tập\s*thể\s*(?:tầng|cũ|\w+\s*tầng)|\bktt\b"), ("mini", r"chung\s*cư\s*mini|\bccmn\b"),
                      ("condotel_50nam", r"condotel|officetel|căn\s*hộ\s*khách\s*sạn|căn\s*hộ\s*(?:thương\s*mại\s*)?dịch\s*vụ|sở\s*hữu\s*50\s*năm|50\s*năm")]:   # QƯ14
        for m in re.finditer(pat, t):
            if nhan == "tai_dinh_cu" and re.search(r"(?:gần|cạnh|đối\s*diện|bên\s*cạnh|giáp)\s*(?:khu\s*)?$", _truoc(t, m.start(), 16)): continue
            if nhan == "condotel_50nam" and m.group(0).startswith("50") and re.search(NN, t[max(0, m.start() - 45):m.end() + 45]): continue
            if nhan == "condotel_50nam" and m.group(0).startswith("50") and not re.search(r"sở\s*hữu|thời\s*hạn|lâu\s*dài|hđmb|hợp\s*đồng", t[max(0, m.start() - 25):m.end() + 10]): continue
            return nhan
    return "thuong_mai"

def tinh_trang(t):
    a = bool(re.search(r"đang\s*(?:xây|thi\s*công)|dự\s*kiến\s*bàn\s*giao|sắp\s*bàn\s*giao|(?<!đã )bàn\s*giao\s*(?:vào\s*)?(?:quý|q\s*\d|tháng\s*\d|năm\s*20\d\d|cuối\s*năm|đầu\s*năm)|cất\s*nóc|hình\s*thành\s*trong\s*tương\s*lai", t))
    b = bool(re.search(r"đã\s*bàn\s*giao|đang\s*ở|đã\s*có\s*người\s*ở|đang\s*cho\s*thuê|đang\s*có\s*khách\s*thuê|dọn\s*vào\s*ở\s*ngay|về\s*ở\s*ngay|vào\s*ở\s*luôn|ở\s*ngay|nhận\s*nhà\s*ở\s*ngay|cư\s*dân\s*đông"
                       r"|(?:gần\s*như\s*)?chưa\s*ở|giao\s*nhà\s*ngay|nhận\s*nhà\s*ngay|đã\s*ở", t))   # QƯ7
    if a and not b: return "dang_xay"
    if b and not a: return "da_ban_giao"
    return "khong_ro"

def nam_ban_giao(t):
    for pat in [r"bàn\s*giao\s*(?:vào\s*)?(?:(?:quý|q)\s*(?:\d|i{1,3}|iv)\s*[/\-,]?\s*(?:năm\s*)?|tháng\s*\d{1,2}\s*[/\-,]?\s*(?:năm\s*)?|năm\s*|cuối\s*năm\s*|đầu\s*năm\s*)?((?:19|20)\d\d)",
                r"(?:xây\s*(?:dựng\s*)?|hoàn\s*thành\s*|đưa\s*vào\s*sử\s*dụng\s*)(?:từ\s*)?(?:năm\s*)?((?:19|20)\d\d)"]:
        m = re.search(pat, t)
        if m:
            y = int(m.group(1))
            if 1990 <= y <= 2032: return y
    return None

_NHIEU = (r"quỹ\s*căn|giỏ\s*hàng|list\s*căn|danh\s*sách\s*(?:các\s*)?căn|nhiều\s*căn|các\s*căn\s*(?:sau|đang|hiện|còn)|tổng\s*hợp\s*(?:các\s*)?căn|"
          r"cập\s*nhật\s*(?:quỹ|giỏ|các\s*căn|căn)|còn\s*(?:\d+|vài|một\s*số|ít)\s*căn|(?:có|nhận)\s*(?:\d+|nhiều|các)\s*căn|chuyên\s*(?:mua\s*bán|chuyển\s*nhượng|ký\s*gửi)")
def nhieu_can(t):
    """QƯ2: tin bán nhiều căn (danh sách, tin tổng hợp) → co. Dấu hiệu: cụm từ danh sách, hoặc ≥ 3 tầng / mã căn khác nhau,
    hoặc ≥ 2 dòng liệt kê kiểu 'căn 1:', '- căn ...'."""
    if re.search(_NHIEU, t): return "co"
    tang = {int(m.group(1)) for m in _TANG.finditer(t) if 1 <= int(m.group(1)) <= 70 and not re.match(r"\s*(?:tầng|[-–/]\s*\d|đến|tới)", _sau(t, m.end(), 8))}
    ma = {(m.group(1), m.group(2), m.group(4)) for m in _MA_CAN.finditer(t)}
    if len(tang) >= 3 or len(ma) >= 3: return "co"
    if len(re.findall(r"(?:^|\n|[-•+*✅▪️]\s*)căn\s*(?:số\s*)?\d{1,2}\s*[:.)]", t)) >= 2: return "co"
    return "khong"

HAM = {"tang_so": tang_so, "tang_nhom": tang_nhom, "view": view, "can_goc": can_goc, "loai_can": loai_can, "noi_that": noi_that,
       "so_hong": so_hong, "nguoi_dang": nguoi_dang, "uu_dai": uu_dai, "chiet_khau_pct": chiet_khau_pct, "loai_hinh": loai_hinh,
       "tinh_trang": tinh_trang, "nam_ban_giao": nam_ban_giao, "nhieu_can": nhieu_can}

def doc_tat_ca(tieu_de, mo_ta):
    """Một tin → dict mọi cột nhãn + do_dai_mo_ta + so_uu_diem (số cột có giá trị khác mặc định / khong_ro / trống).
    QƯ2: tin nhiều căn → các cột của căn (COT_CAN) đặt về mặc định."""
    t = van_ban(tieu_de, mo_ta)
    o = {k: f(t) for k, f in HAM.items()}
    if o["nhieu_can"] == "co":
        for k in COT_CAN: o[k] = MAC_DINH[k]
    o["do_dai_mo_ta"] = len(mo_ta) if isinstance(mo_ta, str) else 0
    o["so_uu_diem"] = sum(1 for k in HAM if o[k] is not None and o[k] != MAC_DINH[k] and o[k] != "khong_ro")
    return o

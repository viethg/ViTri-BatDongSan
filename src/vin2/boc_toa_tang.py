# vin2: bóc tòa, tầng, mã căn từ tiêu đề + mô tả tin căn hộ chủ đầu tư V (regex nhanh; giao việc vin2_a, A1).
# Quy ước theo docs/w5/NHAN_DAC_DIEM.md: 1 (chỉ của căn đang bán), 9 (không lấy tầng từ khoảng, từ mã bị che số), 16 (căn chính trước giỏ hàng).
# Cách làm: ưu tiên tiêu đề; không có thì lấy từ mô tả. Mô tả nêu ≥ 3 giá trị khác nhau (tòa/tầng/mã căn) và tiêu đề không có → coi là tin nhiều căn → để trống.
import re, unicodedata

NFC = lambda s: unicodedata.normalize("NFC", "" if s is None else str(s))

# ---------- mã tòa theo đại đô thị: (tiền tố, số nhỏ nhất, số lớn nhất, cho phép phân tòa ".NN") ----------
MA = {
    "Vinhomes Ocean Park":   [("s", 1, 2, True), ("be", 1, 4, False), ("pr", 1, 6, False), ("zr", 1, 3, False), ("z", 1, 3, False), ("h", 1, 3, False), ("r", 1, 2, True)],
    "Vinhomes Smart City":   [("s", 1, 4, True), ("gs", 1, 6, False), ("sa", 1, 5, False), ("tc", 1, 3, False), ("i", 1, 5, False), ("tk", 1, 2, False)],
    "Vinhomes Grand Park":   [("s", 1, 10, True), ("bs", 1, 16, False), ("be", 1, 7, False), ("gh", 1, 6, False)],
    "Vinhomes Central Park": [("lm", 81, 81, False), ("l", 1, 6, False), ("l", 81, 81, False), ("c", 1, 3, False), ("p", 1, 7, False)],
    "Vinhomes Golden River": [("a", 1, 4, False), ("lux", 6, 6, False)],
    "Vinhomes Times City":   [("t", 1, 11, False), ("t", 18, 18, False), ("p", 1, 12, False)],
    "Vinhomes Royal City":   [("r", 1, 6, False)],
    "Vinhomes Gardenia":     [("a", 1, 3, False)],
    "Vinhomes West Point":   [("w", 1, 3, False)],
    "Vinhomes Skylake":      [("s", 1, 3, False)],
    "Vinhomes Metropolis":   [("m", 1, 3, False)],
    "Vinhomes Riverside":    [("s", 1, 6, False)],
    "Vinhomes Green Bay":    [("g", 1, 3, False)],
}
# tên gọi có số → mã tòa (theo đại đô thị)
TEN = {
    "Vinhomes Ocean Park":   [(r"sapphire\s*(\d)", "s"), (r"zurich\s*z?(\d)", "zr"), (r"paris\s*(\d)", "pr"), (r"beverly\s*(\d)", "be")],
    "Vinhomes Smart City":   [(r"sapphire\s*(\d)", "s"), (r"sakura\s*(\d)", "sa"), (r"miami\s*(\d)", "gs"), (r"canopy\s*(\d)", "tc"), (r"tonkin\s*(\d)", "tk")],
    "Vinhomes Grand Park":   [(r"glory\s*heights?\s*(\d)", "gh"), (r"beverly\s*solari\s*(\d{1,2})", "bs")],
    "Vinhomes Central Park": [(r"landmark\s*(81|[1-6])(?!\d)", "l"), (r"central\s*([1-3])(?!\d)", "c"), (r"(?<!vinhomes central )park\s*([1-7])(?![\d.,]|\s*(?:km|m2|m²|phút|ph))", "p")],
    "Vinhomes Golden River": [(r"aqua\s*([1-4])(?![\dp])", "a"), (r"lux\s*(6)(?!\d)", "lux")],
    "Vinhomes Times City":   [(r"park\s*(?:hill\s*)?(?:premium\s*)?(?:0)?([1-9]|1[0-2])(?![\d.,]|\s*(?:km|m2|m²|phút))", "p")],
}
CO_TOA = r"(?:tòa|toà|tòa nhà|toà nhà|block|tháp)"
# mã tòa sau chữ "tòa" ở mọi đại đô thị (đại đô thị không có bảng trên)
RX_TOA_CHUNG = re.compile(CO_TOA + r"\s*:?\s*([a-z]{1,3})(\d{1,2})(?:\.(\d{1,2}))?([ab])?(?![\w.])")

def _rx_ma(ddt):
    out = []
    for pf, lo, hi, sub in MA.get(ddt, []):
        if pf == "m":   # m2 = mét vuông: chỉ nhận M1–M3 khi có chữ "tòa" đứng trước hoặc có mã căn theo sau
            rx = re.compile(r"(?<![\w.])" + CO_TOA + r"\s*(m)\s?([1-3])(?![\w.])|(?<![\w.\d])(?<!\d\s)(m)([1-3])(?=\s*[-–.]\s*\d{1,2}a?\d{2}(?!\d))")
        else:
            rx = re.compile(r"(?<![\w.])(" + pf + r")\s?(\d{1,2})" + (r"(?:\s?\.\s?(\d{2})(?!\d)|(\d{2})(?=\s*[-–.]?\s*\d{3,4}(?!\d))|(\d{2})(?!\d))?" if sub else "()()()")
                            + r"([ab])?(?![\w])(?!\s*/\s*\d)")
        out.append((pf, lo, hi, sub, rx))
    return out
_CACHE = {}

def tim_toa(t, ddt):
    """→ list (mã chuẩn, vị trí đầu, vị trí cuối) theo thứ tự xuất hiện"""
    if ddt not in _CACHE:
        _CACHE[ddt] = (_rx_ma(ddt), [(re.compile(p), pf) for p, pf in TEN.get(ddt, [])])
    rxs, ten = _CACHE[ddt]; kq = []
    for pf, lo, hi, sub, rx in rxs:
        for m in rx.finditer(t):
            if pf == "m":
                g = m.groups(); so = int(g[1] or g[3]); ma = f"M{so}"
            else:
                so = int(m.group(2))
                if not lo <= so <= hi: continue
                ps = m.group(3) or m.group(4) or m.group(5); hau = (m.group(6) or "").upper()
                ma = f"{pf.upper()}{so}{hau}" + (f".{int(ps):02d}" if sub and ps else "")
                if pf == "lm": ma = "L81"
                if pf == "z": ma = f"ZR{so}"
            kq.append((ma, m.start(), m.end()))
    for rx, pf in ten:
        for m in rx.finditer(t):
            kq.append((f"{pf.upper()}{int(m.group(1))}", m.start(), m.end()))
    for m in RX_TOA_CHUNG.finditer(t):   # mã sau chữ "tòa" ở mọi đại đô thị; khớp lồng với khớp ở trên bị gộp bên dưới
        pf = m.group(1)
        if pf in ("m", "q", "pn", "wc") and not m.group(3): continue
        ma = f"{pf.upper()}{int(m.group(2))}{(m.group(4) or '').upper()}" + (f".{int(m.group(3)):02d}" if m.group(3) else "")
        kq.append((ma, m.start(), m.end()))
    kq = [(re.sub(r"^Z(\d)$", r"ZR\1", "L81" if ma == "LM81" else ma), a, b) for ma, a, b in kq]
    kq.sort(key=lambda x: x[1])
    # bỏ khớp lồng trong khớp khác (giữ khớp dài hơn)
    out = []
    for k in kq:
        if out and k[1] < out[-1][2]:
            if k[2] - k[1] > out[-1][2] - out[-1][1]: out[-1] = k
            continue
        out.append(k)
    return out

# ---------- tầng ----------
RX_TANG = re.compile(r"(?:tầng|lầu|floor)\s*:?\s*(?:số\s*)?(\d{1,2})(a)?(?![\dx*])(?!\s*(?:[-–—~,&+>]|và|đến|tới|->)\s*\d)")
RX_TANG_NHOM = re.compile(r"tầng\s*(cao|trung|thấp|giữa|trên cao)(?!\s*cấp)")
# ngữ cảnh trước chữ "tầng" cho thấy tầng của tiện ích / văn phòng môi giới / số tầng của tòa ("45 tầng 1 hầm") → bỏ
TRUOC_BO = re.compile(r"(?:(?:hồ bơi|bể bơi|tiện ích|gym|sky\s*bar|thương mại|tttm|shophouse|shop|nhà trẻ|mầm non|hầm|sảnh|lobby|vườn|nhà hàng|cafe|cà phê|siêu thị|"
                      r"vincom|bãi đỗ|đỗ xe|khối đế|\bđế\b|onsen|spa|sân|thư viện|phòng sinh hoạt|clubhouse|kios|ki-ốt|văn phòng|\bvp\b|địa chỉ|bán hàng|sang trọng|thông)"
                      r"[^.\n]{0,15}|\d\s*)$")
SAU_BO = re.compile(r"^\W*(?:(?:là|có|gồm|với|dành)\s*(?:hồ|bể|tttm|tiện|trung tâm|sảnh|shop|gym|nhà|khu|vườn|sân|bãi)|(?:mỗi|các|của các) tòa|tầng hầm|hầm|vincom|tttm|shop)")

def tim_tang(t):
    kq = []
    for m in RX_TANG.finditer(t):
        if TRUOC_BO.search(t[max(0, m.start() - 30):m.start()]) or SAU_BO.search(t[m.end():m.end() + 25]): continue
        so = int(m.group(1)) + (1 if m.group(2) else 0)
        if 1 <= so <= 81: kq.append((so, m.start(), m.end(), "lau" if t[m.start():m.start() + 3] == "lầu" else ""))
    return kq

# ---------- mã căn: mã tòa + số căn (vd S1.05-1205, GS3 2010, R2-12A05) hoặc "căn 1205", "mã căn ..." ----------
SO_CAN = r"(\d{1,2})(a)?(\d{2})"
RX_CAN_RIENG = re.compile(r"(?:mã\s*căn|căn\s*(?:hộ\s*)?(?:số|góc)?|căn\s*hộ|căn)\s*:?\s*(?:số\s*)?" + SO_CAN + r"(?![\dx*])(?!\s*(?:m2|m²|m\b|tr|triệu|tỷ|ty|năm|căn))")

def tim_can(t, toa):
    """toa: kết quả tim_toa(t). → list (mã căn, tầng, vị trí đầu, vị trí cuối)"""
    kq = []
    for ma, a, b in toa:
        m = re.match(r"\s*[-–.:/_ ]?\s*" + SO_CAN + r"(?![\dx*,])(?!\s*(?:m2|m²|m\b|tr|triệu|tỷ|ty|năm|căn|pn|phòng))", t[b:b + 14])
        if m:
            tang = int(m.group(1)) + (1 if m.group(2) else 0)
            if 1 <= tang <= 81 and 1 <= int(m.group(3)) <= 40:
                kq.append((f"{ma}-{m.group(1)}{(m.group(2) or '').upper()}{m.group(3)}", tang, a, b + m.end()))
    for m in RX_CAN_RIENG.finditer(t):
        tang = int(m.group(1)) + (1 if m.group(2) else 0)
        if 1 <= tang <= 81 and 1 <= int(m.group(3)) <= 40 and not any(a <= m.start() < b for _, _, a, b in kq):
            kq.append((f"?-{m.group(1)}{(m.group(2) or '').upper()}{m.group(3)}", tang, m.start(), m.end()))
    return sorted(kq, key=lambda x: x[2])

def boc(name, desc, ddt):
    """→ dict: toa, tang, ma_can (của căn đang bán) + vị trí khớp để trích đoạn, cờ nhiều căn"""
    tt, md = NFC(name).lower(), NFC(desc).lower()
    o = dict(toa=None, tang=None, ma_can=None, tang_nhom=None, nguon_tang=None, nhieu_can=0, lau=0, span_toa=None, span_tang=None, span_can=None)
    for phan, t in (("tieu_de", tt), ("mo_ta", md)):
        toa = tim_toa(t, ddt); can = tim_can(t, toa); tang = tim_tang(t)
        nhieu = phan == "mo_ta" and (len({x[0] for x in toa}) >= 3 or len({x[0] for x in can}) >= 3 or len({x[0] for x in tang}) >= 3)
        if nhieu: o["nhieu_can"] = 1; continue
        if o["toa"] is None and toa: o["toa"] = toa[0][0]; o["span_toa"] = (phan, toa[0][1], toa[0][2])
        if o["ma_can"] is None and can:
            c = can[0]; o["ma_can"] = c[0]; o["span_can"] = (phan, c[2], c[3])
            if c[0].startswith("?-") and o["toa"]: o["ma_can"] = o["toa"] + c[0][1:]
        if o["tang"] is None:
            if tang: o["tang"] = tang[0][0]; o["span_tang"] = (phan, tang[0][1], tang[0][2]); o["nguon_tang"] = "chu_tang"; o["lau"] = int(tang[0][3] == "lau")
            elif can: o["tang"] = can[0][1]; o["span_tang"] = (phan, can[0][2], can[0][3]); o["nguon_tang"] = "ma_can"
        if o["tang_nhom"] is None:
            m = RX_TANG_NHOM.search(t)
            if m: o["tang_nhom"] = {"cao": "cao", "trên cao": "cao", "trung": "trung", "giữa": "trung", "thấp": "thap"}[m.group(1)]
    return o

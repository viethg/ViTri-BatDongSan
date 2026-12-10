"""Chuẩn hóa tên đường / tên phường tiếng Việt để so khớp (tin đăng ↔ OSM ↔ ranh giới).

Nguyên tắc: KHÔNG xóa chữ số (quy tắc dự án). Khóa so khớp = không dấu, chữ thường,
bỏ tiền tố "đường/phố/phường", ngày lịch sử về dạng "29 thang 3", số La Mã cuối tên về số.
Dùng:  from street_norm import norm_key, match_names
Chạy test:  python street_norm.py
"""
import re, unicodedata, difflib

def strip_accents(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D")

# Tiền tố được cắt khi chuỗi CÒN DẤU (sửa 08/11/2026): trước đây cắt sau khi bỏ dấu nên
# họ "Dương" (Dương Đình Nghệ) và "Phó" (Phó Đức Chính) bị cắt nhầm thành "dinh nghe", "duc chinh".
_PREFIX = re.compile(r"^(?:tuyến đường|đường|phố|phường|đ\.|p\.)\s+")
_SO = re.compile(r"^so\s+(?=\d)")                       # "so 5" -> "5"
_DATE = re.compile(r"\b(\d{1,2})\s*(?:/|-|\.|thang)\s*(\d{1,2})\b")
_ROMAN = {"i": "1", "ii": "2", "iii": "3", "iv": "4", "v": "5"}

def norm_key(name) -> str:
    """Khóa so khớp. Trả '' nếu rỗng/None."""
    if name is None:
        return ""
    s = unicodedata.normalize("NFC", str(name)).strip().lower()
    s = re.sub(r"[,;:()\"'’“”]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    for _ in range(2):                                   # "đường số 5", "phố đường ..."
        s = _PREFIX.sub("", s)
    s = strip_accents(s)
    s = _SO.sub("", s)
    s = _DATE.sub(lambda m: f"{int(m.group(1))} thang {int(m.group(2))}", s)
    toks = s.split()
    if len(toks) >= 2 and toks[-1] in _ROMAN:            # "hai chau ii" -> "hai chau 2"
        toks[-1] = _ROMAN[toks[-1]]
    s = " ".join(toks)
    s = re.sub(r"(\d)\s+([a-z])\b", r"\1\2", s)          # "14 b" -> "14b"
    return s

def is_numeric_name(name) -> bool:
    """Tên đường chỉ gồm số (vd '10', 'Số 5', '14B'): cần điều kiện gộp chặt hơn."""
    return bool(re.fullmatch(r"\d+[a-z]?", norm_key(name)))

def digit_groups(name) -> list:
    """Các cụm chữ số trong khóa, theo thứ tự: 'Bàu Mạc 20' -> ['20'], '29/3' -> ['29', '3']."""
    return re.findall(r"\d+", norm_key(name))

def match_names(queries, targets, fuzzy=False, fuzzy_cutoff=0.92):
    """So khớp danh sách tên (tin đăng) với danh sách tên đích (OSM).
    Trả dict: query -> (target hoặc None, 'exact'|'fuzzy'|'none').
    Mặc định CHỈ khớp exact (quyết định 08/11/2026: fuzzy cho nhiều cặp sai, vd 'Bàu Mạc 20' -> 'Bàu Mạc 2').
    Nếu fuzzy=True: chỉ xét tên đích có CÙNG các cụm chữ số với tên hỏi, và tên hỏi không phải dạng số."""
    idx = {}
    for t in targets:
        idx.setdefault(norm_key(t), t)
    out = {}
    for q in queries:
        k = norm_key(q)
        if k in idx:
            out[q] = (idx[k], "exact")
        elif fuzzy and k and not is_numeric_name(q):
            dg = re.findall(r"\d+", k)
            keys = [t for t in idx if re.findall(r"\d+", t) == dg]
            c = difflib.get_close_matches(k, keys, n=1, cutoff=fuzzy_cutoff)
            out[q] = (idx[c[0]], "fuzzy") if c else (None, "none")
        else:
            out[q] = (None, "none")
    return out

if __name__ == "__main__":
    cases = {
        "29/3": "29 thang 3", "Đường 29 Tháng 3": "29 thang 3", "29-3": "29 thang 3",
        "2/9": "2 thang 9", "Đường 2 Tháng 9": "2 thang 9", "30 tháng 4": "30 thang 4",
        "Số 5": "5", "Đường số 5": "5", "10": "10", "14B": "14b", "14 B": "14b",
        "Nguyễn Văn Linh": "nguyen van linh", "đường Nguyễn  Văn Linh ": "nguyen van linh",
        "Phường Hải Châu I": "hai chau 1", "Hải Châu 1": "hai chau 1",
        "Hòa Khê": "hoa khe", "Hoà Khê": "hoa khe",          # 2 kiểu đặt dấu
        "Đống Đa": "dong da", None: "", "": "",
        "Dương Đình Nghệ": "duong dinh nghe", "Đường Dương Đình Nghệ": "duong dinh nghe",
        "Phó Đức Chính": "pho duc chinh", "Dương Quảng Hàm": "duong quang ham",
    }
    bad = [(k, norm_key(k), v) for k, v in cases.items() if norm_key(k) != v]
    assert not bad, bad
    assert is_numeric_name("Số 5") and is_numeric_name("14B") and not is_numeric_name("2/9")
    Q = ["29/3", "Nguyen Van Lin", "5", "Lê Duẩn", "Bàu Mạc 20", "Hòa Minh 23", "Phan Chu Trinh 2"]
    T = ["Đường 29 Tháng 3", "Nguyễn Văn Linh", "Đường số 15", "Lê Duẩn", "Đường Bàu Mạc 2",
         "Đường Hòa Minh 3", "Phan Châu Trinh 2"]
    m = match_names(Q, T)                                 # mặc định: chỉ exact
    assert m["29/3"] == ("Đường 29 Tháng 3", "exact")
    assert m["Lê Duẩn"][1] == "exact"
    assert m["Nguyen Van Lin"] == (None, "none")          # fuzzy tắt mặc định
    assert m["Bàu Mạc 20"] == (None, "none")
    mf = match_names(Q, T, fuzzy=True)
    assert mf["Nguyen Van Lin"] == ("Nguyễn Văn Linh", "fuzzy")
    assert mf["5"] == (None, "none")                      # không ghép 5 với 15
    assert mf["Bàu Mạc 20"] == (None, "none")             # lệch chữ số: 20 ≠ 2
    assert mf["Hòa Minh 23"] == (None, "none")            # 23 ≠ 3
    assert mf["Phan Chu Trinh 2"] == ("Phan Châu Trinh 2", "fuzzy")   # cùng chữ số: được
    assert digit_groups("Bàu Mạc 20") == ["20"] and digit_groups("29/3") == ["29", "3"]
    print("Tất cả test đạt:", len(cases) + 11)

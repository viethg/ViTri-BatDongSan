"""geo_ng — ghi/cập nhật một dòng của results/geo/ng_nguon.csv (khóa: ten_mien). Ghi nguyên tử.
Dùng: from ng_ghi import ghi; ghi(ten_mien="x.vn", phan="A", ...)
"""
import os, csv

F = "results/geo/ng_nguon.csv"
COT = ["phan", "ten_mien", "loai", "robots_trang_tin", "dieu_khoan_thu_thap", "chan_may",
       "co_toa_do", "loai_toa_do", "so_nha_so_kiet", "tin_DN_uoc", "tin_HCM_uoc", "tin_HN_uoc", "mo_ta",
       "lop_du_lieu", "cach_truy_cap", "lay_hang_loat", "luot_tai", "ket_luan", "ghi_chu"]


def ghi(**kw):
    rows = []
    if os.path.exists(F):
        rows = list(csv.DictReader(open(F, encoding="utf-8-sig")))
    r = next((x for x in rows if x["ten_mien"] == kw["ten_mien"]), None)
    if r is None:
        r = {c: "" for c in COT}; rows.append(r)
    for k, v in kw.items():
        assert k in COT, k
        r[k] = "" if v is None else str(v)
    tmp = F + ".tmp"
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COT); w.writeheader(); w.writerows(rows)
    os.replace(tmp, F)

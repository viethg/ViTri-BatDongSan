# geo_r: hàm chung. CHỈ phần phát triển (38.480 tin). Tập kiểm tra cuối mới bị loại bằng cột id của data/lockbox/geo_q_test_ids.csv
# (chỉ đọc cột listing_id); mọi lần đọc q_scope.parquet đi qua bộ lọc này (kể cả lần đọc bên trong hàm geo_q được gọi lại).
import sys
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd

KHOA_IDS = None
_read_goc = pd.read_parquet


def khoa_ids():
    global KHOA_IDS
    if KHOA_IDS is None:
        KHOA_IDS = set(pd.read_csv("data/lockbox/geo_q_test_ids.csv", usecols=["listing_id"]).listing_id)
    return KHOA_IDS


def _read_loc(path, *a, **k):
    df = _read_goc(path, *a, **k)
    if str(path).replace("\\", "/").endswith("geo_q/q_scope.parquet"):
        assert "listing_id" in df.columns
        df = df[~df.listing_id.isin(khoa_ids())].reset_index(drop=True)
    return df


def cai_bo_loc():
    """Thay pd.read_parquet bằng bản tự loại tin của tập kiểm tra cuối mới khi đọc q_scope.parquet."""
    pd.read_parquet = _read_loc


cai_bo_loc()


class Log:
    def __init__(s, f):
        s.f = open(f, "a", encoding="utf-8")
    def __call__(s, *a):
        m = " ".join(str(x) for x in a)
        print(m, flush=True); s.f.write(m + "\n"); s.f.flush()


def nap_dev():
    import q_mo_hinh as M
    b = M.nap()
    assert len(b) == 38480 and not b.listing_id.isin(khoa_ids()).any() and (b.tap == "phat_trien").all()
    return b

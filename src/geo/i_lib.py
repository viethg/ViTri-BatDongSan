# geo_i: hàm chung — S4 thành phố mới (học ở hai thành phố, chấm thành phố thứ ba). Giao việc: docs/giao_viec/20261206_geo_i.md.
# Dùng lại đặc trưng đã có (không tính lại): Đà Nẵng L0 + OSM_P1 (load_p1) + ln_gia_nn QĐ 59 (results/geo/e_dac_trung.parquet);
# TP. HCM, Hà Nội L0 (D.nap_hf, như geo_d) + OSM cấp đơn vị geo_g (data/interim/geo_g/<tp>_tin_osm.parquet) + ln_gia_nn geo_f (results/geo/f1_dac_trung_<tp>.parquet).
# Chỉ phần CV mỗi thành phố (tập kiểm tra cuối: chỉ đọc cột id/tap để loại).
import os, sys, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from g_lib import ghi_pq, ghi_csv, Log, cho_ram, ram_gb  # noqa: F401

OUT = "results/geo/"
DL = OUT + "i_dl_{}.parquet"                 # khung đặc trưng chung từng thành phố (chỉ ghép cột đã có)
OO = OUT + "i_oof/"
TEN = {"dn": "Đà Nẵng", "hcm": "TP. HCM", "hn": "Hà Nội"}
HUONG = {"dn": ("hcm", "hn"), "hcm": ("dn", "hn"), "hn": ("dn", "hcm")}       # đích: (nguồn 1, nguồn 2)
BAC = ["T0", "T1", "T2", "T3"]
NN = ["ln_gia_nn", "nn_nhieu_doan"]
CAT = ["loai", "huong"]
N_MAX = 150_000                               # rút tối đa mỗi thành phố nguồn (seed 42)
N_HC, LAP = 200, 20                           # hiệu chỉnh mức giá chung: 200 tin ngẫu nhiên của thành phố đích, lặp 20 lần
# Tâm thành phố (kc_trung_tam_m, đã tính sẵn trong cột OSM, không tính lại):
TAM = {"dn": "trọng tâm đường OSM 'Cầu Rồng' (src/w2/p1_osm_features.py)",
       "hcm": "điểm (10,7725; 106,6980), quận 1 (src/geo/g_lib.py, như src/w5/c1a_vi_tri.py)",
       "hn": "điểm (21,0287; 105,8524), Hồ Hoàn Kiếm (src/geo/g_lib.py)"}


def cot(dl):
    """Danh sách cột chung (đọc từ file meta do i1_du_lieu ghi)."""
    import json
    m = json.load(open(OUT + "i_cot.json", encoding="utf-8"))
    return m["L0"], m["OSM"]


def cols_bac(bac, L0, OSM):
    return {"T0": L0, "T1": L0 + OSM, "T2": L0 + NN, "T3": L0 + OSM + NN}[bac]


def nap(tp, cols):
    d = pd.read_parquet(DL.format(tp))
    return d


def chi_so(y, p):
    ape = np.abs(np.exp(p - y) - 1)
    return dict(R2=1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum(), MdAPE=np.median(ape) * 100, PPE10=(ape <= 0.10).mean() * 100)

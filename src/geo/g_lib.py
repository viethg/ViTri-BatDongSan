# geo_g: hàm chung — cấu hình hai thành phố (bộ HF), ghi file nguyên tử, chờ RAM, nhật ký.
# Giao việc: docs/giao_viec/20261206_geo_g.md. Chỉ phần CV: id lấy từ file fold (tap == "cv").
import os, sys, time, re, unicodedata
import numpy as np, pandas as pd

ROOT_IN = "data/interim/geo_g/"
OUT = "results/geo/"
CRS_M = 32648                      # UTM 48N, phủ cả Hà Nội và TP. HCM (như src/w5/c0b_chuan_bi.py)
PBF = "data/external/osm_vin/vietnam-261128.osm.pbf"
KONTUR = "data/external/kontur/kontur_boundaries_VN_20230628.gpkg"
TP = {
    "hcm": dict(ten="TP. HCM", kontur="Thành phố Hồ Chí Minh", scope="data/processed/df_scope_hcm.parquet",
                folds="results/w4/hcm_folds.parquet", tam=(10.7725, 106.6980), iata="SGN"),
    "hn": dict(ten="Hà Nội", kontur="Thành phố Hà Nội", scope="data/processed/df_scope_hn.parquet",
               folds="results/w4/hn/hn_folds.parquet", tam=(21.0287, 105.8524), iata="HAN",
               san_bay=(21.2212, 105.8042)),   # Nội Bài: trong pbf là quan hệ (không vào lớp POI node/way) → điểm mốc cố định
}
# tâm thành phố: như TAM của src/w5/c1a_vi_tri.py (HN: Hồ Hoàn Kiếm; HCM: quận 1)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
sq = lambda s: re.sub(r"^(Quận|Huyện|Thị xã|Thành phố)\s+", "", NFC(s))       # như c0b
sw = lambda s: re.sub(r"^(Phường|Xã|Thị trấn)\s+", "", NFC(s))                 # như c0b
os.makedirs(ROOT_IN, exist_ok=True)


def ids_cv(tp):
    t = pd.read_parquet(TP[tp]["folds"], columns=["id", "tap"])
    return t.id[t.tap == "cv"].tolist()


def ghi_pq(df, f):
    tmp = f + ".tmp.parquet"; df.to_parquet(tmp, index=False); os.replace(tmp, f)


def ghi_csv(df, f):
    tmp = f + ".tmp"; df.to_csv(tmp, index=False, encoding="utf-8-sig"); os.replace(tmp, f)


def ram_gb():
    import psutil
    return psutil.virtual_memory().available / 1e9


def cho_ram(log, nguong=1.5, cho=300):
    """Trước bước nặng: RAM trống < nguong GB thì chờ 5 phút rồi thử lại (không chết)."""
    while True:
        r = ram_gb()
        if r >= nguong:
            return r
        log(f"  RAM trống {r:.2f} GB < {nguong} GB → chờ {cho // 60} phút")
        time.sleep(cho)


class Log:
    def __init__(self, f):
        self.f = open(f, "a", encoding="utf-8")
    def __call__(self, *a):
        s = " ".join(str(x) for x in a); print(s, flush=True); self.f.write(s + "\n"); self.f.flush()

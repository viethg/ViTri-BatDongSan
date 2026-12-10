# A2 geo_a: vector vị trí học sẵn tại tọa độ đơn vị (x, y_utm của unit_xy_p1, EPSG 32649 → WGS84) — cùng điểm dùng cho OSM.
# SatCLIP ResNet50-L40 (huggingface microsoft/SatCLIP-ResNet50-L40, mã github microsoft/satclip, chỉ phần bộ mã hóa vị trí; tải vào cache/geo_a/)
# GeoCLIP bộ mã hóa vị trí (pip geoclip 1.3.0, trọng số đi kèm gói).
# Chạy: python src/geo/a2a_vector.py → results/geo/a2_vec_satclip.parquet, a2_vec_geoclip.parquet (một dòng mỗi điểm tọa độ duy nhất), a2a_log.txt
import sys, glob
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from a_lib import *

log = Log(KQ / "a2a_log.txt")
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | A2(a) vector vị trí | thử={THU} =====")
import torch
from pyproj import Transformer
b = load_p1()
xy = b[["x", "y_utm"]].drop_duplicates().dropna().reset_index(drop=True)
log(f"Tin: {len(b):,}; thiếu tọa độ: {int(b.x.isna().sum())}; điểm tọa độ duy nhất: {len(xy):,}")
lon, lat = Transformer.from_crs(32649, 4326, always_xy=True).transform(xy.x.values, xy.y_utm.values)
xy["lon"], xy["lat"] = lon, lat
log(f"Kinh độ {lon.min():.4f}–{lon.max():.4f}, vĩ độ {lat.min():.4f}–{lat.max():.4f}")
if THU:
    xy = xy.head(200)


def luu(E, ten, nguon):
    df = pd.concat([xy[["x", "y_utm", "lon", "lat"]].reset_index(drop=True),
                    pd.DataFrame(E.astype(np.float32), columns=[f"e{i:03d}" for i in range(E.shape[1])])], axis=1)
    ghi_parquet(df, KQ / f"a2_vec_{ten}.parquet", {"nguon": nguon, "so_diem": len(df), "so_chieu": int(E.shape[1])})
    sd = E.std(0); log(f"{ten}: {E.shape}; độ lệch chuẩn theo chiều: trung vị {np.median(sd):.4f}, số chiều gần hằng (sd < 1e-6): {int((sd < 1e-6).sum())}")


# ---------- GeoCLIP ----------
if not (KQ / "a2_vec_geoclip.parquet").exists():
    try:
        from geoclip import LocationEncoder
        t0 = time.time(); m = LocationEncoder().eval()
        with torch.no_grad():
            E = np.concatenate([m(torch.tensor(np.c_[xy.lat.values[i:i + 2048], xy.lon.values[i:i + 2048]], dtype=torch.float32)).numpy()
                                for i in range(0, len(xy), 2048)])
        luu(E, "geoclip", "pip geoclip 1.3.0, LocationEncoder() trọng số kèm gói (location_encoder_weights.pth 37,8 MB); đầu vào (vĩ độ, kinh độ)")
        log(f"  GeoCLIP {time.time() - t0:.0f} giây")
    except Exception as e:
        import traceback; log("GeoCLIP LỖI:\n" + traceback.format_exc())

# ---------- SatCLIP ----------
if not (KQ / "a2_vec_satclip.parquet").exists():
    try:
        import types                                          # gói rỗng: bỏ qua satclip/__init__.py (kéo theo lightning, không cần cho bộ mã hóa vị trí)
        pkg = types.ModuleType("satclip"); pkg.__path__ = [os.path.abspath("cache/geo_a/satclip_ma/satclip-main/satclip")]; sys.modules["satclip"] = pkg
        from satclip.location_encoder import get_neural_network, get_positional_encoding, LocationEncoder as SLE
        ck = "cache/geo_a/satclip_w/satclip-resnet50-l40.ckpt"
        t0 = time.time()
        try:
            ckpt = torch.load(ck, map_location="cpu", weights_only=True)
        except Exception:
            ckpt = torch.load(ck, map_location="cpu", weights_only=False)     # checkpoint Lightning chính thức của Microsoft
        hp = ckpt["hyper_parameters"]
        log(f"  SatCLIP hp: le_type {hp['le_type']}, L {hp['legendre_polys']}, pe_type {hp['pe_type']}, embed_dim {hp['embed_dim']}")
        posenc = get_positional_encoding(hp["le_type"], hp["legendre_polys"], hp["harmonics_calculation"], hp["min_radius"], hp["max_radius"], hp["frequency_num"])
        nnet = get_neural_network(hp["pe_type"], posenc.embedding_dim, hp["embed_dim"], hp["capacity"], hp["num_hidden_layers"])
        sd = {k[k.index("nnet"):]: v for k, v in ckpt["state_dict"].items() if "nnet" in k}
        m = SLE(posenc, nnet).double(); m.load_state_dict(sd); m.eval()
        with torch.no_grad():
            E = np.concatenate([m(torch.tensor(np.c_[xy.lon.values[i:i + 1024], xy.lat.values[i:i + 1024]], dtype=torch.float64)).numpy()
                                for i in range(0, len(xy), 1024)])
        luu(E, "satclip", "huggingface microsoft/SatCLIP-ResNet50-L40 (satclip-resnet50-l40.ckpt 129,9 MB), mã github microsoft/satclip nhánh main (05/12/2026); đầu vào (kinh độ, vĩ độ)")
        log(f"  SatCLIP {time.time() - t0:.0f} giây")
    except Exception as e:
        import traceback; log("SatCLIP LỖI:\n" + traceback.format_exc())
log("Xong A2(a).")

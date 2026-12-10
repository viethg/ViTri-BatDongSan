# PoC: tạo DỮ LIỆU GIẢ cho giao diện (poc/data_gia/). Mọi tên và số là tự đặt, KHÔNG lấy từ dữ liệu thật hay tập khóa.
# Cùng lược đồ (tên file, tên cột) với poc/data/ để đổi sang lõi thật chỉ cần đổi poc/giao_tiep.NGUON.
# Chạy: C:\Users\ADMIN\miniconda3\python.exe poc/tao_data_gia.py
import json
from pathlib import Path
import numpy as np, pandas as pd

D = Path(__file__).resolve().parent / "data_gia"; D.mkdir(exist_ok=True)
rng = np.random.default_rng(42)
PHUONG = {"Quận Mẫu A": ["Phường Mẫu A1", "Phường Mẫu A2"], "Quận Mẫu B": ["Phường Mẫu B1", "Phường Mẫu B2", "Phường Mẫu B3"]}
rows = []
for q, ps in PHUONG.items():
    for p in ps:
        for k in range(1, 5):
            muc = "phuong" if k == 4 else "duong_phuong"; n_cv = 0 if k == 3 else int(rng.integers(5, 200))
            rows.append(dict(quan=q, phuong=p, key=f"duong mau {k}", ten=f"Đường Mẫu {k}", so_ten=1, n_tin=n_cv + 3, n_tin_cv=n_cv,
                             unit_id=f"duong mau {k}|{p}", muc_vi_tri=muc, unit_cv=f"duong mau {k}|{p}", n_unit_train=n_cv))
pd.DataFrame(rows).to_parquet(D / "danh_sach_chon.parquet", index=False)

tp = pd.DataFrame([dict(tap="nhà đất", mo_hinh="v8", phuong=p, n=n, MdAPE=(m if n >= 30 else np.nan), MdPE=(e if n >= 30 else np.nan), n_cv=n * 5)
                   for p, n, m, e in [("Phường Mẫu A1", 120, 9.5, 0.4), ("Phường Mẫu A2", 18, 15.0, -2.0), ("Phường Mẫu B1", 75, 12.1, 1.1),
                                      ("Phường Mẫu B2", 40, 20.3, -3.5), ("Phường Mẫu B3", 210, 8.2, 0.2)]])
tp.to_csv(D / "theo_phuong.csv", index=False, encoding="utf-8-sig")
pd.DataFrame([dict(nhom=np.nan, n=463, R2=0.88, MdAPE=11.0, MdPE=0.5), dict(nhom="định vị: tới đoạn đường", n=380, R2=0.87, MdAPE=10.5, MdPE=0.6),
              dict(nhom="định vị: chỉ biết phường", n=83, R2=0.9, MdAPE=13.5, MdPE=-0.3)]).to_csv(D / "chi_so_v8.csv", index=False, encoding="utf-8-sig")
pv = []
for l in ["Nhà", "Đất", "Biệt thự/Nhà liền kề", "Shophouse"]:
    for c, lo, hi in [("area", 30, 600), ("frontage_width", 3, 30), ("road_width", 2, 45), ("floor_count", 1, 10), ("bedroom_count", 1, 15),
                      ("bathroom_count", 1, 15), ("y", 3.0, 6.0)]:
        pv.append(dict(loai=l, cot=c, n=1000, p005=lo, p995=hi))
pd.DataFrame(pv).to_csv(D / "phan_vi_cv.csv", index=False, encoding="utf-8-sig")
(D / "khoang.json").write_text(json.dumps({"v8_U0_90": [-0.37, 0.40], "v8_T0_90": [-0.32, 0.32]}), encoding="utf-8")

NHOM = ["Vị trí: mức giá khu vực", "Vị trí: tọa độ", "Vị trí: tiện ích và môi trường xung quanh", "Diện tích", "Mặt tiền, hình dáng lô",
        "Đường trước nhà, kiệt/hẻm", "Số tầng, phòng, hiện trạng nhà", "Loại hình", "Hướng nhà", "Thời gian đăng", "Nội dung mô tả (văn bản)", "Pháp lý",
        "Kinh doanh, cho thuê", "Cảnh quan, khu đô thị", "Tình trạng bán (gấp, chính chủ)"]
tk = []
for i in range(12):
    r = rows[int(rng.integers(len(rows)))]; dt = float(rng.choice([60, 85, 100, 150, 220])); y = float(rng.normal(4.4, 0.4))
    shap = rng.normal(0, 0.08, len(NHOM)); hs = 4.3; pred = hs + shap.sum()
    tk.append({"id": f"GIA-{i + 1:03d}", "loai": ["Nhà", "Đất", "Biệt thự/Nhà liền kề"][i % 3], "quan": r["quan"], "phuong": r["phuong"], "duong": r["ten"],
               "dien_tich": dt, "mat_tien": float(rng.choice([4, 5, 6, np.nan])), "thang": f"{(i % 10) + 1:02d}/2026" if i % 10 < 3 else f"{(i % 10) + 3:02d}/2025",
               "dinh_vi": "chỉ biết phường" if r["muc_vi_tri"] == "phuong" else "tới đoạn đường", "gia_rao_m2": float(np.exp(y)), "du_doan_v8": pred,
               "u0_90_duoi": pred - 0.37, "u0_90_tren": pred + 0.40, "hang_so": hs, **{"shap|" + g: float(s) for g, s in zip(NHOM, shap)}})
pd.DataFrame(tk).to_parquet(D / "tap_khoa_tra.parquet", index=False)

feats = []
for k, (q, ps) in enumerate(PHUONG.items()):
    for j, p in enumerate(ps):
        x0, y0 = 108.15 + 0.03 * j, 16.0 + 0.03 * k
        feats.append({"type": "Feature", "properties": {"phuong": p}, "geometry": {"type": "Polygon", "coordinates": [[[x0, y0], [x0 + 0.028, y0], [x0 + 0.028, y0 + 0.028], [x0, y0 + 0.028], [x0, y0]]]}})
(D / "phuong.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False), encoding="utf-8")
(D / "LA_DU_LIEU_GIA.txt").write_text("Mọi file trong thư mục này là dữ liệu giả tự tạo (poc/tao_data_gia.py), chỉ để chạy thử giao diện.\n", encoding="utf-8")
print("Đã tạo poc/data_gia/")

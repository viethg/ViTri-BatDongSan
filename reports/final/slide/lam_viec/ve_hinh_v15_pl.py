"""Hình PHỤ LỤC cho slide v15 (SLIDE_v15.tex), 08/12/2026. Chạy từ thư mục gốc:
    C:\\Users\\ADMIN\\miniconda3\\python.exe reports/final/slide/lam_viec/ve_hinh_v15_pl.py
Chạy lại ve_hinh_v7_1.py, ve_hinh_v7_2.py với bảng thay chữ của ve_hinh_v9.py + phần thay của v11 + phần thay mới của v15
(không dùng "dự đoán"; "tập test", "tập huấn luyện"). Ghi reports/final/slide/hinh/v15p_*.png. Chỉ đọc file kết quả.
Hình trang chính vẫn là v14_s*.png (ve_hinh_v14.py) và v13_s3 (ve_hinh_v13.py).
"""
import re

v9 = open("reports/final/slide/lam_viec/ve_hinh_v9.py", encoding="utf-8").read()
m = re.search(r"\nTHAY = \[\n(.*?)\n\]\nfor duong", v9, re.S)
ns = {}
exec("THAY = [\n" + m.group(1) + "\n]", ns)
THAY = [(a, b.replace('"v9p_', '"v15p_')) for a, b in ns["THAY"]]
THAY += [('"Mô hình nền"', '"Chưa có tọa độ, tiện ích OSM"'), (r'"Mô hình\nnền"', r'"Chưa\ncó"'),
         ("So với mô hình nền", "So với mô hình chưa có tọa độ, tiện ích OSM")]
# mới ở v15
THAY += [("giá dự đoán {so(GIA)} tỷ", "giá ước tính {so(GIA)} tỷ"),
         ("(dự đoán và giá rao thực tế, theo đơn vị)", "(giá ước tính và giá rao, theo đơn vị)"),
         ("1 − R² (xác thực chéo)", "1 − R² (tập huấn luyện)"),
         ("Xác thực chéo (38.480 tin), khoảng tin cậy 95%", "Tập huấn luyện (38.480 tin), khoảng tin cậy 95%"),
         ("Tập kiểm tra để riêng (5.927 tin), chỉ để xem chiều", "Tập test (5.927 tin), chỉ để xem chiều")]
for duong in ["reports/final/slide/lam_viec/ve_hinh_v7_1.py", "reports/final/slide/lam_viec/ve_hinh_v7_2.py"]:
    ma = open(duong, encoding="utf-8").read()
    for cu, moi in THAY:
        ma = ma.replace(cu, moi)
    for cu, _ in THAY[-5:]:
        assert cu not in ma, cu
    print("=== chạy lại", duong)
    exec(compile(ma, duong, "exec"), {"__name__": "__main__"})

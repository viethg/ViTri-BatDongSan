# Sinh đoạn NGUYÊN VĂN của src/w4/w6_gop_lib.py từ experiments/khai_pha (decision_log điểm 354). Chạy: python src/w4/w6_gop_tao_lib.py
# Thay dòng "MOC = None" (lần đầu) hoặc đoạn giữa hai mốc (lần sau) bằng w6_gop_lib.trich().
import sys, importlib
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/w4")
import w6_gop_lib as G
p = G.Path(G.__file__); s = p.read_text(encoding="utf-8")
NL = "\n"; dau = NL + G.MOC_DAU + NL; cuoi = NL + G.MOC_CUOI + NL
khoi = G.MOC_DAU + NL + G.trich() + cuoi
if dau in s:
    s = s[:s.index(dau) + 1] + khoi + s[s.index(cuoi) + len(cuoi):]
else:
    assert s.endswith("MOC = None\n"); s = s[:-len("MOC = None\n")] + khoi
p.write_text(s, encoding="utf-8")
importlib.reload(G); print("kiem_nguyen_van:", G.kiem_nguyen_van())

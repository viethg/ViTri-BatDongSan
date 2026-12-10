# PoC (decision_log điểm 410): kiểm sau khi sửa câu chữ giao diện. Chỉ đo; không đổi lõi.
# 1. K0a 50 tin × 3 thành phố (đường một tin, vector câu đã lưu; ≤ 1e-6, như điểm 400–401): phần sửa chữ không chạm đường dự đoán.
# 2. Tin mẫu của poc/KIEM_THU_NGUOI_DUNG.md (lựa chọn mặc định, mô tả kiem_ben.CHU_LA[9]) hiện đúng số kiểu Việt Nam (70,1 / 168,3 / 32,0 triệu/m²).
# 3. Quét chữ mọi màn × 3 thành phố (AppTest), kể cả màn có nhiều cảnh báo và màn từ chối: không còn chữ cấm (tên mô hình, U0, CV, MdPE, MdAPE, ln(,
#    phân vị phần dư, OSM đứng riêng, Traceback); số thập phân trong nhãn/câu không dùng dấu chấm; không có câu lỗi app (giao_tiep.LOI_APP).
# 4. (điểm 423) Khối "So với khu vực" có mặt; nhập giá rao không đổi số dự đoán; quét chữ cả màn có giá rao.
# Chạy: C:\Users\ADMIN\miniconda3\python.exe poc/kiem_chu.py → results/w4/poc/kiem_chu.csv, log_kiem_chu.txt
import sys, re, time, gc
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import giao_tiep as G, kiem_ben as B, kiem_khop as K, kiem_tp as T
from kiem_khop import kq, say, ROOT
from streamlit.testing.v1 import AppTest
K._LOG[0] = open(ROOT / "results/w4/poc/log_kiem_chu.txt", "a", encoding="utf-8")      # log riêng (kq/say của kiem_khop ghi vào đây)

say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | kiểm sau khi sửa câu chữ giao diện (điểm 410) =====")
R = []

# ---------------------------------------------------------------- 1. K0a × 3
chon, _ = K.chon_50(); R += [dict(r, phep=f"dn {r['phep']}") for r in K.k0_tong(K.k0_lo(chon), "K0a")]
K.ctx.cache_clear(); gc.collect()
for tp in ("hcm", "hn"):
    R += T.tong_mot_tin(tp, T.mot_tin_lo(tp, list(T.chon(tp, 50)), shap=True), "K0a (50 tin)"); T.bo(tp)

# ---------------------------------------------------------------- 2–3. AppTest
APP = str(Path(__file__).resolve().parent / "app.py")
CAM = re.compile(r"\bv8\b|h8s|hn_7e|\bU0\b|\bCV\b|MdPE|MdAPE|ln\(|phân vị phần dư|(?<!bản đồ )\bOSM\b|Traceback")
THAP_PHAN_CHAM = re.compile(r"(?<![\d.])\d+\.\d{1,2}(?![\d])")           # 70.1, 13.7 (hàng nghìn 8.324 có 3 chữ số sau dấu chấm: không tính)
def mo():
    at = AppTest.from_file(APP, default_timeout=900); at.run(); return at
def chu(at):
    """(chữ có thể chứa số: nhãn, câu, metric) và (ô bảng)."""
    cau, o = [], []
    for k in ("markdown", "caption", "header", "subheader", "error", "warning", "info", "success", "title", "text"):
        try: cau += [str(x.value) for x in getattr(at, k)]
        except Exception: pass
    for m in at.metric: cau += [m.label, str(m.value), str(m.delta or "")]
    for r_ in at.radio: cau += [r_.label] + [str(x) for x in r_.options]
    for s_ in at.selectbox: cau.append(s_.label)
    for b_ in at.button: cau.append(b_.label)
    for d in at.dataframe:
        v = d.value; o += [str(c) for c in v.columns] + [str(x) for x in v.astype(str).values.ravel()]
    return cau, o
def quet(ten, at):
    cau, o = chu(at); cam = sorted({m.group(0) for t in cau + o for m in CAM.finditer(t)})
    cham = sorted({m.group(0) for t in cau for m in THAP_PHAN_CHAM.finditer(t)}); loi = [str(e.value) for e in at.exception] + [t for t in cau if G.LOI_APP in t]
    R.append(kq("quét chữ", ten, len(cau) + len(o), float(len(cam) + len(cham) + len(loi)), "0 chữ cấm, 0 số dấu chấm, 0 lỗi", not (cam or cham or loi),
                f"chữ cấm {cam}; số dấu chấm {cham}; lỗi {[x[:120] for x in loi]}" if (cam or cham or loi) else f"{len(cau)} câu/nhãn, {len(o)} ô bảng"))
    return cau

KY_VONG = {"dn": ("70,1 triệu đồng/m²", "7,01 tỷ đồng", "48,2 – 104,8 triệu"), "hcm": ("168,3 triệu đồng/m²", "16,83 tỷ đồng", "106,4 – 264,7 triệu"),
           "hn": ("32,0 triệu đồng/m²", "3,20 tỷ đồng", "21,1 – 49,0 triệu")}
CAU = {}
for tp in ("dn", "hcm", "hn"):
    # tin mẫu
    at = mo(); at.radio(key="tp_a").set_value(tp).run(); at.text_area[0].set_value(B.CHU_LA[9]); [b for b in at.button if "Định giá" in b.label][0].click().run()
    m = {x.label: str(x.value) for x in at.metric}; tv = (m.get("Giá rao ước tính/m²"), m.get("Tổng giá rao ước tính"), m.get("Khoảng 90% (giá/m²)"))
    R.append(kq(f"tin mẫu {tp}", "số trên màn Định giá = số kỳ vọng của checklist", 3, float(sum(a != b for a, b in zip(tv, KY_VONG[tp]))), "khớp", tv == KY_VONG[tp], " | ".join(map(str, tv))))
    CAU[f"{tp} tin mẫu"] = quet(f"{tp} màn Định giá (tin mẫu)", at)
    # điểm 423: khối "So với khu vực" có mặt; nhập giá rao (ô cuối, sau các ô cũ) rồi quét chữ lại; số dự đoán không đổi
    # (sửa sau lần chạy đầu, điểm 424: lựa chọn mặc định của Hà Nội là huyện Ba Vì, không cấp nào đủ 30 tin → khối hiện câu "chưa đủ tin", là hành vi đúng)
    co_kv = any("Khoảng giá rao phổ biến" in str(x.value) for x in at.markdown); chua_du = any("Chưa đủ tin ở khu vực này" in str(x.value) for x in at.info)
    R.append(kq(f"tin mẫu {tp}", "có khối So với khu vực: khoảng giá, hoặc câu chưa đủ tin (điểm 423)", 1, float(not (co_kv or chua_du)), "có", co_kv or chua_du,
                "khoảng giá" if co_kv else "chưa đủ tin"))
    at.number_input[-1].set_value(8.5); [b for b in at.button if "Định giá" in b.label][0].click().run()
    m2 = {x.label: str(x.value) for x in at.metric}; tv2 = (m2.get("Giá rao ước tính/m²"), m2.get("Tổng giá rao ước tính"), m2.get("Khoảng 90% (giá/m²)"))
    co_rao = any("Giá rao của tin" in str(x.value) for x in at.markdown) or not co_kv
    R.append(kq(f"tin mẫu {tp}", "nhập giá rao: số dự đoán không đổi, có câu so giá rao khi có khoảng giá (điểm 423)", 3,
                float(sum(a != b for a, b in zip(tv2, KY_VONG[tp])) + (not co_rao)), "khớp", tv2 == KY_VONG[tp] and co_rao, " | ".join(map(str, tv2))))
    CAU[f"{tp} có giá rao"] = quet(f"{tp} màn Định giá (tin mẫu, có giá rao)", at)
    if not co_kv:                                   # khu vực đủ tin của cùng thành phố: khối phải hiện đủ (khoảng giá, câu giá rao)
        at2 = mo(); at2.radio(key="tp_a").set_value(tp).run(); at2.selectbox[0].set_value({"hn": "Cầu Giấy"}.get(tp, at2.selectbox[0].options[-1])).run()
        at2.text_area[0].set_value(B.CHU_LA[9]); at2.number_input[-1].set_value(8.5); [b for b in at2.button if "Định giá" in b.label][0].click().run()
        ok2 = any("Khoảng giá rao phổ biến" in str(x.value) for x in at2.markdown) and any("Giá rao của tin" in str(x.value) for x in at2.markdown)
        R.append(kq(f"khu vực đủ tin {tp}", "có khoảng giá và câu so giá rao (điểm 424)", 1, float(not ok2), "có", ok2, f"quận {at2.selectbox[0].value}"))
        CAU[f"{tp} khu vực đủ tin"] = quet(f"{tp} màn Định giá (khu vực đủ tin, có giá rao)", at2)
    # nhiều cảnh báo: mặt tiền 45, diện tích 5000, mô tả chung cư cho thuê
    at.number_input[0].set_value(5000.0); at.number_input[1].set_value(45.0); at.text_area[0].set_value("Cho thuê căn hộ chung cư 2 phòng ngủ")
    [b for b in at.button if "Định giá" in b.label][0].click().run(); CAU[f"{tp} nhiều cảnh báo"] = quet(f"{tp} màn Định giá (nhiều cảnh báo)", at)
    # mặt tiền khác mô tả
    at.number_input[0].set_value(100.0); at.number_input[1].set_value(8.0); at.text_area[0].set_value(B.CHU_LA[9])
    [b for b in at.button if "Định giá" in b.label][0].click().run(); CAU[f"{tp} khác mô tả"] = quet(f"{tp} màn Định giá (mặt tiền khác mô tả)", at)
    # từ chối
    at.selectbox[2].set_value(G.DUONG_KHAC).run(); [b for b in at.button if "Định giá" in b.label][0].click().run()
    CAU[f"{tp} từ chối"] = quet(f"{tp} màn Định giá (Đường khác)", at)
    at = mo(); at.sidebar.radio[0].set_value("Độ tin cậy theo phường").run(); at.radio(key="tp_c").set_value(tp).run(); CAU[f"{tp} phường"] = quet(f"{tp} màn Độ tin cậy theo phường", at)
at = mo(); at.sidebar.radio[0].set_value("Tra tin tập kiểm tra cuối").run(); [b for b in at.button if "ngẫu nhiên" in b.label][0].click().run()
CAU["tra tin"] = quet("màn Tra tin tập kiểm tra cuối", at)
at = mo(); at.sidebar.radio[0].set_value("Giới hạn").run(); CAU["giới hạn"] = quet("màn Giới hạn", at)

say("  Câu cảnh báo/từ chối/thông tin đã thấy (để đối chiếu):")
for k, v in CAU.items():
    for t in v:
        if any(t.startswith(p) for p in ("Chưa", "Không dùng", "Chỉ biết", "Mặt tiền", "Diện tích", "Mô tả", "Tin có", "Giá ước tính rất", "Đoạn đường", "Khoảng 90%:", "Kiểm khớp")) or "ít gặp" in t:
            say(f"    [{k}] {t}")
pd.DataFrame(R).to_csv(ROOT / "results/w4/poc/kiem_chu.csv", index=False, encoding="utf-8-sig")
say(f"Kết quả: {sum(r['dat'] for r in R)}/{len(R)} mục đạt")

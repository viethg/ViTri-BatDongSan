# Tổng hợp geo_a: gom mọi phép so (A0, A1(b), A2), p Holm theo họ đã khai báo (ΔR² và ΔMdAPE, mỗi họ 92 phép; thiếu thì đệm p = 1),
# và viết BẢN TỰ SINH của báo cáo (docs/giao_viec/geo_a_ket_qua.md) để không mất kết quả nếu phiên bị cắt; tab code sửa tay sau.
# Chạy: python src/geo/a9_tong_hop.py → results/geo/a9_holm.csv, docs/giao_viec/geo_a_ket_qua.md
import sys, json
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from a_lib import *

SO_PHEP = 92
def doc(f):
    p = KQ / f
    return pd.read_csv(p, encoding="utf-8-sig") if p.exists() else None
def s(v, n=2, dau=False):
    if v is None or (isinstance(v, float) and not np.isfinite(v)): return "—"
    t = f"{v:+.{n}f}" if dau else f"{v:.{n}f}"
    return t.replace(".", ",").replace("-", "−")

rows = []
A0 = doc("a0_hieu.csv")
if A0 is not None:
    rows.append(A0.assign(phan="A0"))
for kb in ["S1", "S2"]:
    t = doc(f"a1b_{kb}_hieu.csv")
    if t is not None:
        rows.append(t.assign(phan="A1b"))
A2 = doc("a2_so.csv")
if A2 is not None:
    rows.append(A2.assign(phan="A2"))
H = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
if len(H):
    for m in ["R2", "MdAPE"]:
        p = np.r_[H[f"p_{m}"].values, np.ones(max(0, SO_PHEP - len(H)))]
        H[f"p_{m}_holm"] = holm(p)[:len(H)]
    H["doc_R2"] = [doc_ktc(a, b) for a, b in zip(H.dR2_lo, H.dR2_hi)]
    H["doc_MdAPE"] = [doc_ktc(a, b, tot_hon_khi_duong=False) for a, b in zip(H.dMdAPE_lo, H.dMdAPE_hi)]
    cols = ["phan", "kich_ban", "so_sanh", "dR2", "dR2_lo", "dR2_hi", "p_R2", "p_R2_holm", "doc_R2", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "p_MdAPE",
            "p_MdAPE_holm", "doc_MdAPE", "dPPE10", "dPPE10_lo", "dPPE10_hi"]
    ghi_csv(H[cols], KQ / "a9_holm.csv")

# ---------- bản tự sinh của báo cáo ----------
tt = json.load(open(OUT / "a_trang_thai.json", encoding="utf-8")) if (OUT / "a_trang_thai.json").exists() else {}
L = ["# Kết quả geo_a — A0 thước đo chung, A1 văn bản là cảm biến vị trí vi mô, A2 vector vị trí học sẵn",
     "", f"> BẢN TỰ SINH bởi `src/geo/a9_tong_hop.py` lúc {time.strftime('%d/%m/%Y %H:%M')}. Tab code sửa tay (nhận xét) sau khi đọc số.",
     "", "Nhà đất Đà Nẵng, phần CV (43.187 tin). Mọi mô hình LightGBM tham số V6_PARAMS (n_jobs 6). KTC 95% bootstrap 1.000 lần theo nhóm của kịch bản "
     "(S2: phường, ~47 nhóm, KTC thô). Δ MdAPE tính bằng điểm %. p Holm: họ ΔR² và họ ΔMdAPE, mỗi họ 92 phép (thiếu phép thì đệm p = 1).", ""]
M0 = doc("a0_thuoc_do.csv")
if M0 is not None:
    L += ["## A0. MdAPE (%) theo kịch bản × bậc", "", "| Bậc | " + " | ".join(KB[k]["ten"] for k in KB if k in set(M0.kich_ban)) + " |",
          "|---|" + "---|" * M0.kich_ban.nunique()]
    for bac, tb in [("L0", "L0 đặc điểm BĐS"), ("L1", "+ mức giá khu vực"), ("L2", "+ tọa độ"), ("L3", "+ OSM"), ("L4", "+ ảnh (nhánh phụ, từ L3)"), ("L5", "v8 = L3 + văn bản")]:
        c = []
        for k in KB:
            r = M0[(M0.kich_ban == k) & (M0.mo_hinh == bac)]
            if len(r): r = r.iloc[0]; c.append(f"{s(r.MdAPE)} [{s(r.MdAPE_lo)}; {s(r.MdAPE_hi)}] (R² {s(r.R2, 3)})")
        L.append(f"| {tb} | " + " | ".join(c) + " |")
    L += ["", "Bảng đủ (PPE10, KTC): [a0_thuoc_do.csv](../../results/geo/a0_thuoc_do.csv), hiệu theo cặp: [a0_hieu.csv](../../results/geo/a0_hieu.csv).", ""]
if len(H):
    L += ["## Mọi phép so (ΔR², ΔMdAPE, p Holm)", "", "| Phần | Kịch bản | So sánh | ΔR² [KTC] | p Holm | ΔMdAPE điểm % [KTC] | p Holm |", "|---|---|---|---|---|---|---|"]
    for r in H.itertuples():
        L.append(f"| {r.phan} | {r.kich_ban} | {r.so_sanh} | {s(r.dR2, 4, True)} [{s(r.dR2_lo, 4, True)}; {s(r.dR2_hi, 4, True)}] | {s(r.p_R2_holm, 3)} | "
                 f"{s(r.dMdAPE, 2, True)} [{s(r.dMdAPE_lo, 2, True)}; {s(r.dMdAPE_hi, 2, True)}] | {s(r.p_MdAPE_holm, 3)} |")
    L += ["", "Nguồn: [a9_holm.csv](../../results/geo/a9_holm.csv).", ""]
for kb in ["S1", "S2"]:
    t = doc(f"a1b_{kb}_hieu.csv")
    if t is not None:
        L += [f"## A1(b) {KB[kb]['ten']}: tỉ trọng và phần trong/giữa đơn vị", "", "| Biến thể | ΔR² so với v7 | tỉ trọng ΔR² | tỉ trọng ΔMdAPE | tăng giữa | tăng trong | % trong |", "|---|---|---|---|---|---|---|"]
        for r in t.itertuples():
            L.append(f"| {r.bien_the} | {s(r.dR2, 4, True)} | {s(r.ti_trong_dR2 * 100, 0)}% | {s(r.ti_trong_dMdAPE * 100, 0)}% | {s(r.tang_giua, 4, True)} | {s(r.tang_trong, 4, True)} | {s(r.phan_trong_pct, 0)}% |")
        for f, ten in [(f"a1b_{kb}_kiem_gia.csv", "Phép giả"), (f"a1b_{kb}_kiem_gan_trung.csv", "Gần trùng")]:
            g = doc(f)
            if g is not None:
                L += ["", f"{ten}: [{f}](../../results/geo/{f})"]
        L.append("")
N = doc("a1_nhom_cum_tu.csv")
if N is not None:
    L += ["## A1(a) nhóm cụm từ", "", "| Nhóm | Số cụm | Tổng |hệ số| |", "|---|---|---|"]
    for g, x in N.groupby("nhom"):
        L.append(f"| {g} | {len(x)} | {s(np.abs(x.he_so).sum(), 1)} |")
    L += ["", "Mẫu 60 cụm cho điều phối kiểm: [a1_mau_kiem_nhom.csv](../../results/geo/a1_mau_kiem_nhom.csv).", ""]
C = doc("a1c_do_b.csv")
if C is not None:
    L += ["## A1(c) hiệu ứng vi mô (trích Đo B 28/11, không chạy lại)", "", "| Mô hình | Mẫu | Biến | % giá [KTC] | Số tin |", "|---|---|---|---|---|"]
    for r in C.itertuples():
        L.append(f"| {r.mo_hinh} | {r.mau} | {r.bien} | {s(r.pct, 1, True)} [{s(r.pct_lo, 1, True)}; {s(r.pct_hi, 1, True)}] | {s(r.n, 0)} |")
    L.append("")
B = tt.get("buoc", {})
if B:
    L += ["## Trạng thái các bước", "", "| Bước | Trạng thái | Ghi chú |", "|---|---|---|"]
    for k, v in B.items():
        L.append(f"| {k} | {v.get('trang_thai')} | {str(v.get('loi', '') or '')[:200]} |")
    L += ["", "Chạy lại (bỏ qua phần đã có), từ thư mục gốc:", "", "```", r"C:\Users\ADMIN\miniconda3\python.exe src/geo/a_chay.py", "```", ""]
L += ["## Nhận xét", "", "(tab code bổ sung sau khi đọc số)", ""]
if not THU:
    p = ROOT / "docs/giao_viec/geo_a_ket_qua.md"
    if p.exists() and "BẢN TỰ SINH" not in p.read_text(encoding="utf-8")[:400]:
        p = KQ / "a9_bao_cao_tu_sinh.md"            # đã có báo cáo viết tay → không ghi đè
    tmp = str(p) + ".tmp"
    open(tmp, "w", encoding="utf-8").write("\n".join(L)); os.replace(tmp, p)
else:
    open(KQ / "geo_a_ket_qua_thu.md", "w", encoding="utf-8").write("\n".join(L))
print(f"A9: {len(H)} phép so; báo cáo tự sinh {'(thử)' if THU else 'docs/giao_viec/geo_a_ket_qua.md'}")

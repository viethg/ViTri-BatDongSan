"""geo_b B1 — đọc bảng giá đất ở QĐ 45/2025/QĐ-UBND Đà Nẵng (hiệu lực 07/07/2025), PDF scan có lớp chữ OCR.
Chạy từ thư mục gốc:  python src/geo/b1_doc_qd45.py [--trang 2,41] [--ra <file>]
Ra: data/external/bang_gia_dat/qd45_dong_tho.parquet — mỗi dòng bảng: STT, tên đường, đoạn (từ–đến), giá đất ở VT1..VT5
    (nghìn đồng/m²), cờ. Khác QĐ 59: có cột "Đoạn đường Từ – Đến"; scan nghiêng mạnh → khử nghiêng bằng dò lưới
    độ dốc + độ lệch sao cho số giá rơi đúng vào dòng STT.
"""
import sys, re, os, argparse
import numpy as np, pandas as pd, pymupdf
sys.path.insert(0, "src/geo")
from b1_doc_bang_gia import so, gop_so, RE_GIA, RE_GIA3

GOC = "data/external/bang_gia_dat/goc/"
NGUON = [("I", GOC + "45-qd-dn-pl1.pdf"), ("II", GOC + "45-qd-dn-pl2.pdf")]
RA = "data/external/bang_gia_dat/qd45_dong_tho.parquet"

def doc_trang(page, pl, idx):
    W = gop_so(page.get_text("words"))
    W = [w for w in W if not re.search(r"\d{2}:\d{2}:\d{2}", w[4])]      # dấu giờ in đè
    gia = [w for w in W if RE_GIA.match(w[4])]
    if len(gia) < 3:
        return [], {"trang": idx + 1, "loi": "it_so"}
    x_gia = min(w[0] for w in gia) - 2
    hdr = [w for w in W if w[1] < min(w2[1] for w2 in gia) + 5 and re.fullmatch(r"(?i)[dđb][o0]?[aă]?n", w[4]) and w[0] < x_gia]
    x_doan = min(w[0] for w in hdr) - 25 if hdr else None
    # cột Từ / Đến: tiêu đề 'Từ'/'TO' và 'Đến'/'Dn'
    y_dau = min(w[1] for w in gia) - 12
    trai = [w for w in W if w[2] <= x_gia + 3 and w[1] >= y_dau and not RE_GIA.match(w[4])]
    stt = [w for w in trai if re.fullmatch(r"[\dIl]{1,4}", w[4]) and w[0] < 100 and re.search(r"\d", w[4])]
    gia_all = [w for w in W if w[0] >= x_gia and (RE_GIA.match(w[4]) or RE_GIA3.match(w[4]))]
    if not stt:
        return [], {"trang": idx + 1, "loi": "khong_stt"}
    x0 = float(np.median([w[0] for w in stt]))
    ys = np.array(sorted((w[1] + w[3]) / 2 for w in stt))
    gx = np.array([(w[0] + w[2]) / 2 for w in gia_all]); gy = np.array([(w[1] + w[3]) / 2 for w in gia_all])
    # dò lưới độ dốc s và độ lệch c: y_dòng ≈ y_số - s*(x - x0) - c
    best = (1e9, 0, 0)
    for s in np.arange(-0.01, 0.05, 0.001):
        for c in np.arange(-4, 6.5, 0.5):
            yy = gy - s * (gx - x0) - c
            r = np.min(np.abs(yy[:, None] - ys[None, :]), axis=1)
            sc = np.mean(np.minimum(r, 5))
            if sc < best[0]:
                best = (sc, s, c)
    _, s, c = best
    # gán chữ trái (tên, đoạn) và số vào dòng STT gần nhất (sau khử nghiêng cho số)
    rows = {}
    for i, y in enumerate(ys):
        rows[i] = {"phu_luc": pl, "trang": idx + 1, "y": y, "ten": [], "doan": [], "so": [], "stt": None}
    for w in stt:
        i = int(np.argmin(np.abs(ys - (w[1] + w[3]) / 2))); rows[i]["stt"] = so(w[4])
    for w in trai:
        if w in stt:
            continue
        yc = (w[1] + w[3]) / 2 - s * ((w[0] + w[2]) / 2 - x0) * 0.5
        # chữ thuộc dòng có y_STT ≤ yc + 4 gần nhất (tên dài xuống dòng → gắn vào dòng trên)
        cand = np.where(ys <= yc + 4)[0]
        if not len(cand):
            continue
        i = cand[-1]
        (rows[i]["doan"] if (x_doan is not None and w[0] >= x_doan) else rows[i]["ten"]).append(w)
    for k in range(len(gx)):
        yy = gy[k] - s * (gx[k] - x0) - c
        i = int(np.argmin(np.abs(ys - yy)))
        if abs(ys[i] - yy) < 6:
            rows[i]["so"].append((gx[k], so(gia_all[k][4])))
    # cột ở VT1 và TM VT1 từ các dòng có đúng 3 số
    ba = [sorted(r["so"]) for r in rows.values() if len(r["so"]) == 3]
    x_o1 = float(np.median([b[0][0] for b in ba])) if len(ba) >= 2 else None
    x_tm1 = float(np.median([b[1][0] for b in ba])) if len(ba) >= 2 else None
    out = []
    for r in rows.values():
        rec = {"phu_luc": pl, "trang": idx + 1, "stt": r["stt"],
               "ten": " ".join(w[4] for w in sorted(r["ten"], key=lambda w: (round(w[1] / 6), w[0]))),
               "doan": " ".join(w[4] for w in sorted(r["doan"], key=lambda w: (round(w[1] / 6), w[0]))),
               "n_so": len(r["so"]), "o1": None, "o2": None, "o3": None, "o4": None, "o5": None, "co": ""}
        if r["so"] and x_o1 is not None:
            wd = (x_tm1 - x_o1) / 5
            for xc, v in sorted(r["so"]):
                kk = int(round((xc - x_o1) / wd))
                if 0 <= kk <= 4 and xc < x_tm1 - wd / 2:
                    if rec[f"o{kk+1}"] is None:
                        rec[f"o{kk+1}"] = v
                    else:
                        rec["co"] += "trung_cot;"
        elif r["so"]:
            rec["o1"] = sorted(r["so"])[0][1]; rec["co"] += "khong_co_cot;"
        out.append(rec)
    return out, {"trang": idx + 1, "slope": round(float(s), 4), "lech": float(c), "diem_khop": round(float(best[0]), 2),
                 "x_o1": x_o1, "x_tm1": x_tm1, "n_stt": len(ys), "x_doan": x_doan}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--trang", default=""); ap.add_argument("--ra", default=RA)
    a = ap.parse_args()
    chon = set(int(x) for x in a.trang.split(",")) if a.trang else None
    rows, meta = [], []
    for pl, f in NGUON:
        doc = pymupdf.open(f)
        for i in range(len(doc)):
            if chon is not None and (pl != "I" or (i + 1) not in chon):
                continue
            try:
                r, m = doc_trang(doc[i], pl, i); rows += r; meta.append(dict(m, pl=pl))
            except Exception as e:
                meta.append({"pl": pl, "trang": i + 1, "loi": repr(e)})
    df = pd.DataFrame(rows)
    tmp = a.ra + ".tmp"; df.to_parquet(tmp, index=False); os.replace(tmp, a.ra)
    pd.DataFrame(meta).to_csv(a.ra.replace(".parquet", "_trang.csv"), index=False, encoding="utf-8-sig")
    print("so dong:", len(df), "| co o1:", int(df.o1.notna().sum()) if len(df) else 0)
    for pl, g in df.groupby("phu_luc"):
        s = g.stt.dropna().astype(int)
        print(pl, "dong", len(g), "stt max", s.max(), "thieu", len(set(range(1, s.max() + 1)) - set(s)), "o1 co", int(g.o1.notna().sum()))

if __name__ == "__main__":
    main()

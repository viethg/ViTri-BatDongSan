"""geo_b B1 — đọc bảng giá đất ở từ PDF scan (lớp chữ OCR có sẵn) của QĐ 59/2024/QĐ-UBND Đà Nẵng.

Chạy từ thư mục gốc:  python src/geo/b1_doc_bang_gia.py [--trang 5,6] [--pdf <đường dẫn>] [--ra <file>]
Ra: data/external/bang_gia_dat/qd59_dong_tho.parquet — mỗi dòng = một dòng bảng (tên đường hoặc đoạn),
    giá đất ở vị trí 1..5 (nghìn đồng/m², như văn bản), cờ chất lượng đọc.
Cách đọc: gom chữ theo tọa độ; cột tên = bên trái cột số đầu tiên; số giá = dạng 12.345;
khử nghiêng trang (ảnh scan lệch) bằng độ dốc trung vị; vùng "đất ở" = trái cột "thương mại vị trí 1"
(ước từ các dòng có đúng 3 số: ở VT1, TM VT1, SX VT1).
Không cần OCR mới, không cài thêm thư viện (pymupdf có sẵn).
"""
import sys, re, os, json, argparse
import numpy as np, pandas as pd, pymupdf

PDF = "data/external/bang_gia_dat/goc/Quyet-dinh-59-2024-DN.pdf"
RA = "data/external/bang_gia_dat/qd59_dong_tho.parquet"
# Phạm vi trang (chỉ số từ 0) theo mục lục đã xem: PL I đô thị 3–131, PL II nông thôn 132–163,
# PL III khu dân cư (không có tên đường, bỏ) 164–181, PL IV–V (khu CNC, nông nghiệp, bỏ) 182–183,
# PL VI (146 đường mới đặt tên) + PL VII (19 vị trí bổ sung) 184–196.
PHU_LUC = [("I", range(3, 132)), ("II", range(132, 164)), ("VI_VII", range(184, 197))]

RE_GIA = re.compile(r"^[\dOoIlL]{1,3}(?:[.,][\dOoIl]{3})+$")
RE_GIA3 = re.compile(r"^\d{3}$")          # giá < 1.000 (nghìn đ/m²) ở nông thôn, vd 950
RE_STT = re.compile(r"^\d{1,4}$")
RE_LA_MA = re.compile(r"^(I|II|III|IV|V|VI|VII|VIII|IX|X|H|Il|Ill|lI)$")

def so(tok):
    t = tok.replace("O", "0").replace("o", "0").replace("I", "1").replace("l", "1").replace("L", "1")
    t = t.replace(",", ".").replace(".", "")
    return int(t) if t.isdigit() else None

def gop_so(words):
    """Gộp token số bị tách ('9.0' '10' -> '9.010') khi cùng dòng, cách nhau < 4pt."""
    words = sorted(words, key=lambda w: (round(w[1] / 3), w[0]))
    out = []
    for w in words:
        if out:
            p = out[-1]
            if abs(p[1] - w[1]) < 3 and 0 <= w[0] - p[2] < 4 and re.fullmatch(r"[\d.,]+", p[4]) \
                    and re.fullmatch(r"[\d.,]+", w[4]):
                ghep = p[4] + w[4]
                if RE_GIA.match(ghep):
                    out[-1] = (p[0], p[1], w[2], max(p[3], w[3]), ghep)
                    continue
        out.append(tuple(w[:5]))
    return out

def doc_trang(page, pl, idx):
    W = gop_so(page.get_text("words"))
    gia = [w for w in W if RE_GIA.match(w[4])]
    if len(gia) < 3:
        return [], {"trang": idx, "loi": "it_so"}
    x_ten_phai = min(w[0] for w in gia) - 2
    # dải đầu bảng: bỏ các chữ phía trên số giá đầu tiên trừ 1 dòng
    y_dau = min(w[1] for w in gia) - 8
    ten = [w for w in W if w[2] <= x_ten_phai + 3 and w[1] >= y_dau - 40 and not RE_GIA.match(w[4])]
    gia_all = [w for w in W if w[0] >= x_ten_phai and (RE_GIA.match(w[4]) or RE_GIA3.match(w[4]))]
    # dòng cột tên
    ten.sort(key=lambda w: (w[1], w[0]))
    dong = []
    for w in ten:
        yc = (w[1] + w[3]) / 2
        if dong and abs(dong[-1]["y"] - yc) < 4:
            dong[-1]["w"].append(w)
        else:
            dong.append({"y": yc, "w": [w]})
    for d in dong:
        d["w"].sort(key=lambda w: w[0])
        d["txt"] = " ".join(w[4] for w in d["w"])
        d["x0"] = d["w"][0][0]
    # khử nghiêng: độ dốc trung vị dy/dx của số (x < giữa trang) so với dòng tên gần nhất
    ys = np.array([d["y"] for d in dong]) if dong else np.array([0.0])
    xs_ten = min((d["x0"] for d in dong), default=100)
    sl = []
    for w in gia_all:
        yc = (w[1] + w[3]) / 2
        j = np.argmin(np.abs(ys - yc))
        dy = yc - ys[j]
        dx = (w[0] + w[2]) / 2 - xs_ten
        if abs(dy) < 4 and dx > 60:
            sl.append(dy / dx)
    slope = float(np.median(sl)) if len(sl) >= 5 else 0.0
    # neo dòng: dòng tên bắt đầu bằng STT hoặc '-' / 'Doan' / 'Đường'
    neo = []
    for d in dong:
        t0 = d["w"][0][4]
        if re.fullmatch(r"(?:Phu|Ph|Phi|PHU).*", t0) or re.search(r"(?i)^(stt|ten|tt|dvt)", t0):
            continue
        if RE_LA_MA.match(t0) and len(d["w"]) >= 2 and re.search(r"(?i)qu|huy", d["w"][1][4]):
            neo.append({"loai": "quan", "y": d["y"], "txt": d["txt"]})
        elif t0 in ("A", "B", "C", "D") and len(d["w"]) >= 2:
            neo.append({"loai": "muc", "y": d["y"], "txt": d["txt"]})
        elif (RE_STT.match(t0) or (pl in ("I", "II") and re.fullmatch(r"[\dIl|O]{1,4}", t0) and re.search(r"\d|^[Il|]$", t0))) \
                and d["x0"] < xs_ten + 25 and (len(d["w"]) >= 2 or RE_STT.match(t0)):
            # STT (OCR hay đọc '1' thành 'I'/'l', '0' thành 'O' — chỉ áp ở PL I, II, nơi không có tiêu đề số La Mã)
            neo.append({"loai": "duong", "y": d["y"], "stt": so(t0), "txt": " ".join(w[4] for w in d["w"][1:])})
        elif t0.startswith("-") or re.match(r"(?i)^-?\s*(doan|đoạn|dwong|duong|ththng|dithng|du)", t0) \
                or re.fullmatch(r"(?i)[dđbf][o0]?\W?[a@]?\W?n", t0):           # 'Don', 'Do?n', 'Dan' = Đoạn méo chữ
            neo.append({"loai": "doan", "y": d["y"], "txt": d["txt"]})
        elif neo:
            neo[-1]["txt"] += " " + d["txt"]       # dòng tên xuống dòng
        else:
            neo.append({"loai": "tiep", "y": d["y"], "txt": d["txt"]})  # nối từ trang trước
    # gán số vào neo
    for n in neo:
        n["so"] = []
    ny = np.array([n["y"] for n in neo]) if neo else np.array([])
    for w in gia_all:
        xc = (w[0] + w[2]) / 2
        yc = (w[1] + w[3]) / 2 - slope * (xc - xs_ten)
        if not len(ny):
            break
        cand = np.where(ny <= yc + 5)[0]
        if not len(cand):
            continue
        neo[cand[-1]]["so"].append((xc, so(w[4]), w[4]))
    # cột TM VT1 và ở VT1 từ dòng có đúng 3 số
    ba = [sorted(n["so"]) for n in neo if len(n["so"]) == 3]
    if len(ba) >= 2:
        x_o1 = float(np.median([r[0][0] for r in ba])); x_tm1 = float(np.median([r[1][0] for r in ba]))
    else:
        x_o1 = x_tm1 = None
    rows = []
    for n in neo:
        s = sorted(n["so"])
        r = {"phu_luc": pl, "trang": idx + 1, "loai": n["loai"], "stt": n.get("stt"), "txt": n["txt"].strip(),
             "n_so": len(s), "o1": None, "o2": None, "o3": None, "o4": None, "o5": None, "co": ""}
        if s:
            if x_o1 is not None:
                w = (x_tm1 - x_o1) / 5
                for xc, v, raw in s:
                    k = int(round((xc - x_o1) / w))
                    if 0 <= k <= 4 and xc < x_tm1 - w / 2:
                        if r[f"o{k+1}"] is None:
                            r[f"o{k+1}"] = v
                        else:
                            r["co"] += "trung_cot;"
            else:
                r["o1"] = s[0][1]; r["co"] += "khong_co_cot;"
        rows.append(r)
    return rows, {"trang": idx + 1, "slope": round(slope, 4), "x_o1": x_o1, "x_tm1": x_tm1, "n_neo": len(neo)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trang", default="")
    ap.add_argument("--pdf", default=PDF)
    ap.add_argument("--ra", default=RA)
    a = ap.parse_args()
    doc = pymupdf.open(a.pdf)
    chon = set(int(x) - 1 for x in a.trang.split(",")) if a.trang else None
    rows, meta = [], []
    for pl, rg in PHU_LUC:
        for i in rg:
            if i >= len(doc) or (chon is not None and i not in chon):
                continue
            try:
                r, m = doc_trang(doc[i], pl, i)
                rows += r; meta.append(m)
            except Exception as e:
                meta.append({"trang": i + 1, "loi": repr(e)})
    df = pd.DataFrame(rows)
    tmp = a.ra + ".tmp"
    df.to_parquet(tmp, index=False); os.replace(tmp, a.ra)
    pd.DataFrame(meta).to_csv(a.ra.replace(".parquet", "_trang.csv"), index=False, encoding="utf-8-sig")
    print("so dong:", len(df), "| theo loai:", df["loai"].value_counts().to_dict() if len(df) else {})
    if len(df):
        print("dong co gia o1:", int(df["o1"].notna().sum()), "| co canh bao:", int((df["co"] != "").sum()))
        print("trang khong co cot (x_o1 None):", sum(1 for m in meta if m.get("x_o1") is None))

if __name__ == "__main__":
    main()

"""geo_b B1 — làm sạch bảng giá đất QĐ 59/2024 đã đọc + nối vào đơn vị (tên đường trong phường).

Chạy từ thư mục gốc:  python src/geo/b1_noi_don_vi.py
Vào: data/external/bang_gia_dat/qd59_dong_tho.parquet (từ b1_doc_bang_gia.py), data/processed/df_scope_p1.parquet
Ra:  data/external/bang_gia_dat/dn_2025.parquet   bảng theo tên đường (PL I đô thị, PL II nông thôn)
     results/geo/b1_mau.csv                     20 dòng mẫu để so với văn bản gốc
     results/geo/b1_don_vi.csv                  đơn vị -> giá nhà nước VT1 (triệu đ/m²), cờ
     results/geo/b1_khop_theo_quan.csv          % đơn vị, % tin khớp theo quận
     results/geo/b1_khong_khop_top30.csv        30 tên đường không khớp nhiều tin nhất
Khớp tên: tên OCR mất dấu/méo chữ → so trên khóa bỏ dấu, bỏ khoảng trắng; chính xác trước,
rồi gần đúng (difflib, ngưỡng 0,85; bắt buộc cùng các cụm chữ số) với tập tên đường của tin rao.
Giá đơn vị: đường một dòng → giá dòng đó; đường nhiều đoạn → trung vị VT1 các đoạn, cờ nhieu_doan.
"""
import sys, re, os, difflib
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
from street_norm import norm_key, strip_accents

TH = "data/external/bang_gia_dat/qd59_dong_tho.parquet"
RA = "data/external/bang_gia_dat/dn_2025.parquet"
R = "results/geo"

def khoa_ocr(s):
    s = strip_accents(str(s)).lower()
    s = s.replace("0", "o") if not re.search(r"\d", re.sub(r"[o0]", "", s)) else s
    s = re.sub(r"\(.*", "", s)                       # bỏ phần chú thích đoạn trong ngoặc
    s = re.split(r"\+", s)[0]                         # "Thăng Long + Đoạn thuộc ..." → chỉ lấy tên
    s = re.sub(r"[^a-z0-9 ]", "", s)
    s = re.sub(r"(?<=[a-z])\d+(?=[a-z])", "", s)      # số kẹp giữa chữ = chữ có dấu bị đọc thành số ('thu9ng')
    s = re.sub(r"\bnguyn", "nguyen", s)   # Nguyễn mất ễ rất thường gặp
    s = re.sub(r"\btrn\b", "tran", s)
    return s

def so_hop(ds, cd):
    """Cụm số của tên tin (ds) và của dòng OCR (cd) có tương thích không.
    Cho phép một chữ có dấu dính trước số bị đọc thành số: 'ph610' ~ '10'."""
    if cd == ds:
        return True
    if ds and cd and len(cd) == len(ds) and cd[:-1] == ds[:-1]:
        return cd[-1].endswith(ds[-1]) and len(cd[-1]) - len(ds[-1]) <= 1
    return False

def nospace(s):
    return re.sub(r"\s+", "", s)

def cum_so(s):
    return re.findall(r"\d+", s)

import unicodedata
_THU_TU = "0123456789aăâbcdđeêfghijklmnoôơpqrstuưvwxyz"
def vn_key(s):
    """Khóa xếp theo vần tiếng Việt: bỏ thanh điệu, giữ ă â đ ê ô ơ ư là chữ riêng; cụm số so như số."""
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if c not in "̣̀́̃̉")
    s = unicodedata.normalize("NFC", s)
    out = []
    for tok in re.findall(r"\d+|[^\W\d_]+", s):
        if tok.isdigit():
            out.append((0, int(tok)))
        else:
            out.append((1, tuple(_THU_TU.find(c) for c in tok)))
    return tuple(out)

def lis(pairs):
    """Dãy con có STT tăng dài nhất (pairs đã xếp theo khóa vần)."""
    import bisect
    tails, tidx, prev = [], [], [-1] * len(pairs)
    for i, (_, s) in enumerate(pairs):
        j = bisect.bisect_left(tails, s)
        if j == len(tails):
            tails.append(s); tidx.append(i)
        else:
            tails[j] = s; tidx[j] = i
        prev[i] = tidx[j - 1] if j > 0 else -1
    out, i = [], tidx[-1] if tidx else -1
    while i >= 0:
        out.append(pairs[i]); i = prev[i]
    return out[::-1]

def doc_qd45():
    """Đưa bảng QĐ 45 về cùng dạng dòng như QĐ 59: dòng có tên = 'duong'; không tên nhưng có chữ ở cột đoạn = 'doan'
    (đoạn của đường phía trên); không tên, không đoạn = OCR sót chữ → 'mat' (bỏ)."""
    q = pd.read_parquet("data/external/bang_gia_dat/qd45_dong_tho.parquet")
    q["loai"] = np.where(q.ten.str.len() > 2, "duong", np.where(q.doan.str.len() > 2, "doan", "mat"))
    q["txt"] = q.ten
    return q

def main():
    os.makedirs(R, exist_ok=True)
    vb = sys.argv[1] if len(sys.argv) > 1 else "59"
    global RA
    SFX = "" if vb == "59" else "_qd45"
    if vb == "59":
        d = pd.read_parquet(TH)
    else:
        d = doc_qd45(); RA = "data/external/bang_gia_dat/dn_2025_qd45.parquet"
    d = d[d.phu_luc.isin(["I", "II"])].copy()       # PL VI–VII: ô nhiều dòng, đọc chưa tin cậy → không dùng
    # gắn đoạn vào đường cha (kể cả dòng 'tiep' đầu trang)
    cha, muc = [], []
    cur = None; cur_muc = ""
    for r in d.itertuples():
        if r.loai == "duong":
            cur = (r.phu_luc, r.stt, r.txt)
        if r.loai == "muc":
            cur_muc = r.txt
        cha.append(cur); muc.append(cur_muc if r.phu_luc == "II" else "")
    d["cha"] = cha; d["muc"] = muc
    d = d[d.cha.notna() & d.loai.isin(["duong", "doan", "tiep"])]
    d["pl"] = d.cha.str[0]; d["stt_cha"] = d.cha.str[1]; d["ten_ocr"] = d.cha.str[2]
    d = d[d.o1.notna()].copy()
    d["co_doc"] = ""
    d.loc[d.o1 < 300, "co_doc"] += "o1_qua_nho;"     # < 300 nghìn đ/m²: nghi lỗi đọc số
    for k in range(2, 6):
        d.loc[d[f"o{k}"].notna() & (d[f"o{k}"] > d.o1), "co_doc"] += f"o{k}_gt_o1;"
    # bảng theo đường
    g = d.groupby(["pl", "stt_cha", "ten_ocr"], dropna=False)
    bang = g.agg(n_doan=("o1", "size"), vt1_med=("o1", "median"), vt1_min=("o1", "min"), vt1_max=("o1", "max"),
                 vt2_med=("o2", "median"), vt3_med=("o3", "median"), vt4_med=("o4", "median"), vt5_med=("o5", "median"),
                 trang=("trang", "first"), muc=("muc", "first"), co_doc=("co_doc", lambda s: "".join(s))).reset_index()
    bang["nhieu_doan"] = bang.n_doan > 1
    bang["khoa"] = bang.ten_ocr.map(khoa_ocr)
    bang["khoa_ns"] = bang.khoa.map(nospace)

    # tin rao, đơn vị
    t = pd.read_parquet("data/processed/df_scope_p1.parquet", columns=["id", "district_name", "ward_name", "street_name"])
    t["key"] = t.street_name.map(norm_key)
    # khóa dùng để so với bảng: số viết bằng chữ ở cuối tên ("Cách Mạng Tháng Tám") → chữ số như trong bảng
    SO_CHU = {"thang tam": "thang 8", "thang hai": "thang 2", "thang chin": "thang 9", "thang tu": "thang 4", "thang ba": "thang 3"}
    def k_bang(k):
        for a, b_ in SO_CHU.items():
            if k.endswith(a): return k[: -len(a)] + b_
        return k
    t["unit_id"] = t.key + "|" + t.ward_name
    t["pl"] = np.where(t.district_name == "Hòa Vang", "II", "I")
    ten_tin = t.groupby(["pl", "key"]).size().rename("n_tin").reset_index()

    # khớp: với mỗi phụ lục, mỗi khóa tên tin → dòng bảng.
    # (1) chính xác trên khóa bỏ dấu, bỏ khoảng trắng; (2) gần đúng CHỈ trong cửa sổ STT kẹp giữa hai tên
    # đã khớp chính xác liền kề theo thứ tự vần (bảng xếp theo vần tiếng Việt) — tránh nhận nhầm tên xa.
    ten_dau = t.groupby(["pl", "key"]).street_name.agg(lambda s: s.mode().iat[0]).to_dict()
    ket = []
    for pl in ["I", "II"]:
        b = bang[bang.pl == pl]
        idx = {}
        for r in b.itertuples():
            idx.setdefault(r.khoa_ns, []).append(r.Index)
        tt = ten_tin[ten_tin.pl == pl]
        exact = {}
        for r in tt.itertuples():
            kns = nospace(k_bang(r.key))
            if kns in idx:
                exact[r.key] = idx[kns]
        # neo: tên khớp chính xác, một dòng bảng; giữ dãy con tăng dài nhất (STT theo thứ tự vần)
        neo = sorted([(vn_key(ten_dau[(pl, k)]), float(bang.loc[v[0], "stt_cha"])) for k, v in exact.items() if len(v) == 1])
        neo = lis(neo)
        neo_k = [a for a, _ in neo]; neo_s = [s for _, s in neo]
        import bisect
        for r in tt.itertuples():
            if r.key in exact:
                ket.append((pl, r.key, exact[r.key], "chinh_xac", 1.0)); continue
            if pl == "II":   # PL II nhiều mục, STT đánh lại → không dùng cửa sổ; gần đúng toàn phụ lục, ngưỡng 0,9
                ds = cum_so(r.key); kns = nospace(r.key)
                cc = sorted(((difflib.SequenceMatcher(None, kns, c.khoa_ns).ratio(), c.Index) for c in b.itertuples()
                             if so_hop(ds, cum_so(c.khoa_ns))), reverse=True)
                if cc and cc[0][0] >= 0.9 and (len(cc) == 1 or cc[0][0] - cc[1][0] >= 0.05):
                    ket.append((pl, r.key, [cc[0][1]], "gan_dung_pl2", round(cc[0][0], 3)))
                else:
                    ket.append((pl, r.key, None, "khong", round(cc[0][0], 3) if cc else 0.0))
                continue
            kv = vn_key(ten_dau[(pl, r.key)])
            j = bisect.bisect_left(neo_k, kv)
            lo = neo_s[j - 1] if j > 0 else 0
            hi = neo_s[j] if j < len(neo_s) else 1e9
            win = b[(b.stt_cha >= lo - 1) & (b.stt_cha <= hi + 1)]
            ds = cum_so(k_bang(r.key)); kns = nospace(k_bang(r.key))
            kns_b = nospace(re.sub(r"\bd", "b", r.key))     # OCR hay đọc 'Đ' đầu từ thành 'B'
            cands = []
            for c in win.itertuples():
                cd = cum_so(c.khoa_ns)
                if not so_hop(ds, cd):
                    continue
                kc = c.khoa_ns
                sc = max(difflib.SequenceMatcher(None, kns, kc).ratio(), difflib.SequenceMatcher(None, kns_b, kc).ratio())
                nguong = 0.8 if cd == ds else 0.85            # số chỉ gần khớp ('ph610'~'10') → đòi điểm cao hơn
                cands.append((sc, kc, c.Index, nguong))
            # gộp các dòng cùng khóa OCR (cùng một tên lặp lại) thành một ứng viên
            gom = {}
            for sc, kc, ix, ng in cands:
                g0 = gom.setdefault(kc, [sc, [], ng]); g0[1].append(ix)
            cands = sorted(((v[0], v[1], v[2]) for v in gom.values()), key=lambda x: -x[0])
            if cands and cands[0][0] >= cands[0][2] and (len(cands) == 1 or cands[0][0] - cands[1][0] >= 0.05):
                ket.append((pl, r.key, cands[0][1], "cua_so", round(cands[0][0], 3)))
            elif cands and cands[0][0] >= cands[0][2]:
                ket.append((pl, r.key, None, "mo_ho", round(cands[0][0], 3)))
            else:
                ket.append((pl, r.key, None, "khong", round(cands[0][0], 3) if cands else 0.0))
    k = pd.DataFrame(ket, columns=["pl", "key", "rows", "kieu", "diem"])
    # khi tên trùng nhiều dòng bảng (trung_ten) → trung vị, gắn cờ
    def gop(rows):
        if rows is None:
            return pd.Series({"gia_vt1": np.nan, "gia_vt2": np.nan, "gia_vt3": np.nan, "gia_vt4": np.nan, "gia_vt5": np.nan,
                              "nhieu_doan": False, "trung_ten": False, "ten_ocr": None, "stt": None})
        bb = bang.loc[rows]
        return pd.Series({"gia_vt1": bb.vt1_med.median(), "gia_vt2": bb.vt2_med.median(), "gia_vt3": bb.vt3_med.median(),
                          "gia_vt4": bb.vt4_med.median(), "gia_vt5": bb.vt5_med.median(),
                          "nhieu_doan": bool(bb.nhieu_doan.any()), "trung_ten": len(bb) > 1,
                          "ten_ocr": " / ".join(bb.ten_ocr), "stt": " / ".join(str(int(x)) for x in bb.stt_cha)})
    k = pd.concat([k, k.rows.apply(gop)], axis=1).drop(columns="rows")
    for c in ["gia_vt1", "gia_vt2", "gia_vt3", "gia_vt4", "gia_vt5"]:
        k[c] = k[c] / 1000.0                          # nghìn đ/m² → triệu đ/m²
    k = k.merge(ten_tin, on=["pl", "key"])
    k.to_csv(f"{R}/b1_khop_ten{SFX}.csv", index=False, encoding="utf-8-sig")

    # kiểm thứ tự vần: STT bảng tăng theo vần → tên khớp gần đúng mà lệch thứ tự nhiều thì nghi
    # (in ra số liệu để điều phối xem; không tự loại)
    t2 = t.merge(k[["pl", "key", "kieu", "diem", "gia_vt1", "gia_vt2", "nhieu_doan", "trung_ten", "ten_ocr", "stt"]],
                 on=["pl", "key"], how="left")
    t2["khop"] = t2.gia_vt1.notna()
    dv = t2.groupby(["unit_id", "district_name", "ward_name", "street_name"]).agg(
        n_tin=("id", "size"), khop=("khop", "first"), kieu=("kieu", "first"), diem=("diem", "first"),
        gia_nn_vt1=("gia_vt1", "first"), gia_nn_vt2=("gia_vt2", "first"), nhieu_doan=("nhieu_doan", "first"),
        trung_ten=("trung_ten", "first"), ten_bang_ocr=("ten_ocr", "first"), stt_bang=("stt", "first")).reset_index()
    dv.to_csv(f"{R}/b1_don_vi{SFX}.csv", index=False, encoding="utf-8-sig")

    q = dv.groupby("district_name").apply(lambda x: pd.Series({
        "n_don_vi": len(x), "pct_don_vi_khop": round(100 * x.khop.mean(), 1),
        "n_tin": int(x.n_tin.sum()), "pct_tin_khop": round(100 * (x.n_tin * x.khop).sum() / x.n_tin.sum(), 1),
        "pct_tin_cua_so": round(100 * (x.n_tin * (x.kieu == "cua_so")).sum() / x.n_tin.sum(), 1),
        "pct_tin_nhieu_doan": round(100 * (x.n_tin * (x.nhieu_doan == True)).sum() / x.n_tin.sum(), 1)}))
    tong = pd.Series({"n_don_vi": len(dv), "pct_don_vi_khop": round(100 * dv.khop.mean(), 1), "n_tin": int(dv.n_tin.sum()),
                      "pct_tin_khop": round(100 * (dv.n_tin * dv.khop).sum() / dv.n_tin.sum(), 1),
                      "pct_tin_cua_so": round(100 * (dv.n_tin * (dv.kieu == "cua_so")).sum() / dv.n_tin.sum(), 1),
                      "pct_tin_nhieu_doan": round(100 * (dv.n_tin * (dv.nhieu_doan == True)).sum() / dv.n_tin.sum(), 1)},
                     name="TOÀN BỘ")
    q = pd.concat([q, tong.to_frame().T])
    q.to_csv(f"{R}/b1_khop_theo_quan{SFX}.csv", encoding="utf-8-sig")
    print(q.to_string())

    kk = k[~k.gia_vt1.notna()].sort_values("n_tin", ascending=False).head(30)
    kk.to_csv(f"{R}/b1_khong_khop_top30{SFX}.csv", index=False, encoding="utf-8-sig")
    print("khong khop top 5:", kk[["pl", "key", "kieu", "n_tin"]].head(5).values.tolist())
    print("kieu khop (ten):", k.kieu.value_counts().to_dict())

    # bảng dn_2025 theo đường (đã gắn tên chuẩn nếu khớp)
    ten_chuan = (t.groupby(["pl", "key"]).street_name.agg(lambda s: s.mode().iat[0]).rename("ten_chuan_tin").reset_index())
    out = bang.copy()
    for c in ["vt1_med", "vt1_min", "vt1_max", "vt2_med", "vt3_med", "vt4_med", "vt5_med"]:
        out[c.replace("_med", "") + "_trieu" if c.endswith("_med") else c + "_trieu"] = out[c] / 1000.0
    out = out.drop(columns=["vt1_med", "vt1_min", "vt1_max", "vt2_med", "vt3_med", "vt4_med", "vt5_med"])
    out["van_ban"] = "QĐ 59/2024/QĐ-UBND (hiệu lực 01/01/2025)" if vb == "59" else "QĐ 45/2025/QĐ-UBND (hiệu lực 07/07/2025)"
    tmp = RA + ".tmp"; out.to_parquet(tmp, index=False); os.replace(tmp, RA)
    print("dn_2025: so dong (duong) =", len(out), "| theo PL:", out.pl.value_counts().to_dict(),
          "| nhieu_doan:", int(out.nhieu_doan.sum()), "| co canh bao doc:", int((out.co_doc != "").sum()))
    # mẫu 20 dòng: ngẫu nhiên seed 42 trên các dòng bảng gốc (để điều phối mở PDF so trang)
    mau = d.sample(20, random_state=42)[["phu_luc", "trang", "stt_cha", "ten_ocr", "loai", "txt", "o1", "o2", "o3", "o4", "o5", "co_doc"]]
    mau.sort_values(["phu_luc", "trang"]).to_csv(f"{R}/b1_mau{SFX}.csv", index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    main()

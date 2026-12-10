"""geo_f F1 — lấy bảng giá đất ở TP. HCM (QĐ 02/2020 sửa bởi QĐ 79/2024) và Hà Nội (QĐ 30/2019 sửa bởi QĐ 71/2024)
từ bản số hóa dạng chữ của thuviennhadat.vn (trang /bang-gia-dat/<tp>?trang=k, 100 dòng/trang; robots.txt: Allow /).

Vì sao nguồn này: vbpl.vn chặn IP máy (trang "you have been blocked", kể cả robots.txt), thuvienphapluat.vn/files trả 403
(→ không vượt). Trang thuviennhadat ghi rõ căn cứ pháp lý là đúng hai văn bản cần, có cột (quận/huyện, tên đường, đoạn, VT1–VT5, loại đất).

Chạy từ thư mục gốc:  python src/geo/f1_lay_bang_gia.py <ha-noi|ho-chi-minh> [--toi-da N] [--quan <slug>]
  --quan: lấy theo trang của một quận (máy chủ trả trang rỗng sau trang 121 của trang thành phố HCM = 12.100 dòng) → thư mục tvnd_<tp>__<slug>
Ra: data/external/bang_gia_dat/goc/tvnd_<tp>/trang_<k>.csv (ghi ngay sau mỗi trang; chạy lại bỏ qua trang đã có)
    data/external/bang_gia_dat/<tp>_tho.parquet (gộp, sau khi đủ trang)
Lịch sự: một kết nối, ≥ 6 giây/lượt, UA tự khai báo; gặp 403/429 → dừng (không vượt). Không lưu HTML
(trang có tên người biên soạn); chỉ lưu các cột của bảng.
"""
import sys, os, re, time, html, json, argparse
import pandas as pd, requests

UA = "Mozilla/5.0 (compatible; khao-sat-nguon-nghien-cuu/0.1; 1 ket noi, >=6s/luot)"
GOC = "data/external/bang_gia_dat/goc"
NGHI = 6.0
RE_TR = re.compile(r"<tr>\s*<td style=\"text-align:center\">(\d+)</td>(.*?)</tr>", re.S)
RE_A = re.compile(r"<a href=\"/bang-gia-dat/[^/\"]+/([^/\"]+)(?:/([^\"]+))?\">([^<]*)</a>")
RE_TD = re.compile(r"<td[^>]*>(.*?)</td>", re.S)


def so(s):
    s = s.strip().replace(".", "")
    return int(s) if s.isdigit() else None


def doc_trang(s):
    rows = {}
    i = s.find("<table"); j = s.find("</table>", i)
    s = s[i:j] if i >= 0 and j > i else s           # trang lặp bảng hai lần (bản máy tính + bản điện thoại) → chỉ bảng đầu
    for m in RE_TR.finditer(s):
        stt = int(m.group(1)); body = m.group(2)
        tds = RE_TD.findall(body)
        if len(tds) < 9:
            continue
        a_q = RE_A.search(tds[0]); a_d = RE_A.search(tds[1])
        # ô giá: số đầu = giá hiện hành của bảng; HCM có thêm giá cũ (QĐ 02/2020) gạch ngang trong <div> → lưu riêng VT1 cũ
        gia = [so(html.unescape(re.sub(r"<[^>]+>", "", x.split("<div")[0]))) for x in tds[3:8]]
        cu = re.search(r"<div[^>]*>(.*?)</div>", tds[3], re.S)
        doan_txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", tds[2]))).strip()
        doan_txt = re.sub(r"\s*\b\d{8}-\S+\s*$", "", doan_txt)      # nhãn lô nhập liệu của trang ("20250115-AddHaNoi")
        rows[stt] = dict(stt=stt, quan=html.unescape(a_q.group(3)).strip() if a_q else html.unescape(re.sub(r"<[^>]+>", "", tds[0])).strip(),
                         quan_slug=a_q.group(1) if a_q else None,
                         duong=html.unescape(a_d.group(3)).strip() if a_d else html.unescape(re.sub(r"<[^>]+>", "", tds[1])).strip(),
                         duong_slug=a_d.group(2) if a_d else None,
                         doan=doan_txt,
                         vt1=gia[0], vt2=gia[1], vt3=gia[2], vt4=gia[3], vt5=gia[4],
                         vt1_cu=so(html.unescape(cu.group(1))) if cu else None,
                         loai_dat=html.unescape(re.sub(r"<[^>]+>", "", tds[8])).strip())
    return list(rows.values())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("tp", choices=["ha-noi", "ho-chi-minh"]); ap.add_argument("--toi-da", type=int, default=0); ap.add_argument("--quan", default="")
    a = ap.parse_args()
    out = f"{GOC}/tvnd_{a.tp}" + (f"__{a.quan}" if a.quan else ""); os.makedirs(out, exist_ok=True)
    nk = open(f"{out}/_nhat_ky.txt", "a", encoding="utf-8")
    def ghi_nk(*x):
        s = " ".join(str(v) for v in x); print(s, flush=True); nk.write(s + "\n"); nk.flush()
    ses = requests.Session(); ses.headers.update({"User-Agent": UA, "Accept-Language": "vi,en;q=0.5"})
    url = f"https://thuviennhadat.vn/bang-gia-dat/{a.tp}" + (f"/{a.quan}" if a.quan else "")
    so_luot = 0; t_truoc = 0.0

    def lay(k):
        nonlocal so_luot, t_truoc
        for lan in range(2):
            cho = NGHI - (time.time() - t_truoc)
            if cho > 0:
                time.sleep(cho)
            t_truoc = time.time(); so_luot += 1
            try:
                r = ses.get(url, params={"trang": k}, timeout=60)
            except requests.RequestException as e:
                ghi_nk(f"trang {k}: lỗi mạng {e!r}"); time.sleep(30); continue
            if r.status_code in (403, 429):
                ghi_nk(f"trang {k}: HTTP {r.status_code} → DỪNG (không vượt)"); return None, True
            if r.status_code != 200:
                ghi_nk(f"trang {k}: HTTP {r.status_code}"); time.sleep(30); continue
            r.encoding = "utf-8"
            return r.text, False
        return None, False

    ghi_nk(f"\n== {time.strftime('%Y-%m-%d %H:%M:%S')} {a.tp} ==")
    s, dung = lay(1)
    if s is None:
        sys.exit(1)
    so_trang = max(int(x) for x in re.findall(r"trang=(\d+)", s))
    tong = re.search(r"Tìm thấy\s*</?[^>]*>?\s*([\d.]+)", s)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))
    m = re.search(r"Tìm thấy ([\d.]+) kết quả", txt)
    can_cu = re.search(r"Căn cứ pháp lý: (.{0,260})", txt)
    meta = dict(url=url, so_trang=so_trang, tong_ket_qua=int(m.group(1).replace(".", "")) if m else None,
                can_cu=can_cu.group(1).split("Chuyên viên")[0].strip() if can_cu else None, ngay_lay=time.strftime("%Y-%m-%d"))
    json.dump(meta, open(f"{out}/_meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ghi_nk(f"số trang {so_trang}, tổng kết quả {meta['tong_ket_qua']}; căn cứ: {meta['can_cu'][:200] if meta['can_cu'] else '?'}")
    if a.toi_da:
        so_trang = min(so_trang, a.toi_da)
    rong = 0
    for k in range(1, so_trang + 1):
        f = f"{out}/trang_{k:04d}.csv"
        if os.path.exists(f):
            continue
        if k > 1:
            s, dung = lay(k)
            if dung:
                break
            if s is None:
                ghi_nk(f"trang {k}: bỏ qua sau 2 lần lỗi"); continue
        rows = doc_trang(s)
        if not rows:
            ghi_nk(f"trang {k}: 0 dòng đọc được"); rong += 1
            if rong >= 2:
                ghi_nk("hai trang rỗng liên tiếp → dừng (máy chủ không trả thêm dòng)"); break
            continue
        rong = 0
        pd.DataFrame(rows).assign(trang=k).to_csv(f + ".tmp", index=False, encoding="utf-8-sig"); os.replace(f + ".tmp", f)
        if k % 10 == 0 or k == so_trang:
            ghi_nk(f"trang {k}/{so_trang}: {len(rows)} dòng (số lượt {so_luot})")
    fs = sorted(x for x in os.listdir(out) if x.startswith("trang_"))
    d = pd.concat([pd.read_csv(f"{out}/{x}") for x in fs], ignore_index=True).drop_duplicates("stt").sort_values("stt")
    ghi_nk(f"gộp {len(fs)} trang, {len(d):,} dòng (tổng ghi trên trang {meta['tong_ket_qua']}); số lượt lần này {so_luot}")
    if (len(fs) >= meta["so_trang"] or rong >= 2) and not a.quan:     # HCM: máy chủ chỉ hiện 12.100/13.624 dòng (xem nhật ký)
        ra = f"data/external/bang_gia_dat/{a.tp.replace('-', '_')}_tho.parquet"
        d.to_parquet(ra + ".tmp", index=False); os.replace(ra + ".tmp", ra); ghi_nk(f"ghi {ra}")


if __name__ == "__main__":
    main()

"""Theo dõi việc điền báo cáo tuần 4 song song với phiên chạy phép thử.

Chạy từ thư mục gốc:
    python src/tools/theo_doi_bao_cao.py                 # báo cáo trạng thái
    python src/tools/theo_doi_bao_cao.py --da-dien 3.3   # ghi mốc: đã điền mục 3.3 theo nguồn hiện tại
    python src/tools/theo_doi_bao_cao.py --da-dien all   # ghi mốc cho mọi mục + đánh dấu đã xem mọi kết quả mới

Script chỉ đọc file, chỉ ghi file mốc ở cache/w4/theo_doi_bao_cao.json (không vào git).
In ra ba phần:
  (a) nguồn đã đổi kể từ lần ghi mốc của mục đó (so md5; mục AC của results_summary so theo đoạn văn);
  (b) kết quả mới chưa có chỗ trong bảng theo dõi / báo cáo khung;
  (c) số ô ⟦CHỜ⟧ / ⟦ĐIỀN⟧ còn lại theo mục của báo cáo khung.
Chỉ dùng thư viện chuẩn.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

TRACK = Path("docs/w4/THEO_DOI_BAO_CAO_TUAN4.md")
REPORT = Path("docs/w4/BAO_CAO_TUAN4_KHUNG.md")
SNAP = Path("cache/w4/theo_doi_bao_cao.json")
RES_DIR = Path("results/w4")
FIG_DIR = Path("figures")
SUMMARY = Path("results_summary.md")
DLOG = Path("decision_log.md")
INDEX = Path("results/CHI_MUC_PHEP_THU.md")
REGISTRY = Path("results/w2/registry.csv")
DLOG_FIRST_W4 = 205  # điểm đầu tiên của tuần 4 trong decision_log


def md5_text(s):
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def md5_file(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


def read(p):
    return p.read_text(encoding="utf-8-sig")


def md_section(text, sec_id):
    """Đoạn văn của mục có tiêu đề bắt đầu bằng sec_id (ví dụ 'AC4'), đến tiêu đề cùng cấp hoặc cao hơn."""
    lines = text.splitlines()
    pat = re.compile(r"^(#{1,6})\s+" + re.escape(sec_id) + r"[.\s:]")
    for i, ln in enumerate(lines):
        m = pat.match(ln)
        if m:
            lvl = len(m.group(1))
            out = [ln]
            for ln2 in lines[i + 1:]:
                m2 = re.match(r"^(#{1,6})\s", ln2)
                if m2 and len(m2.group(1)) <= lvl:
                    break
                out.append(ln2)
            return "\n".join(out)
    return None


def fingerprint(src):
    """md5 của một nguồn; None nếu chưa có."""
    if "#" in src:
        f, sec = src.split("#", 1)
        p = Path(f)
        if not p.exists():
            return None
        s = md_section(read(p), sec)
        return md5_text(s) if s is not None else None
    p = Path(src)
    return md5_file(p) if p.is_file() else None


def parse_track():
    rows = []
    text = read(TRACK)
    body = text.split("## Bảng theo dõi", 1)[1]
    for ln in body.splitlines():
        if not ln.startswith("|") or ln.startswith("|---") or ln.startswith("| Mục"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        muc, nd, ma, nguon, tt = cells[:5]
        srcs = [s.strip() for s in nguon.split(";") if s.strip() and not s.strip().startswith("(")]
        rows.append(dict(muc=muc, nd=nd, ma=ma, srcs=srcs, tt=tt))
    return rows


def report_sections():
    """Đếm ô trống theo mục của báo cáo khung (theo tiêu đề cấp 2–3)."""
    counts, cur = {}, "đầu"
    text = re.sub(r"<!--.*?-->", "", read(REPORT), flags=re.S)  # bỏ chú thích (chứa ví dụ ô trống)
    for ln in text.splitlines():
        m = re.match(r"^#{2,3}\s+(Phụ lục [A-Z]|[0-9]+(?:\.[0-9]+)?)", ln)
        if m:
            cur = m.group(1).replace("Phụ lục ", "PL ")
            counts.setdefault(cur, [0, 0])
            continue
        c = counts.setdefault(cur, [0, 0])
        c[0] += ln.count("⟦CHỜ")
        c[1] += ln.count("⟦ĐIỀN")
    return counts


def current_items():
    """Các kết quả hiện có trong kho, để tìm cái chưa có chỗ trong báo cáo."""
    items = {}
    items["file_w4"] = sorted(str(p).replace("\\", "/") for p in RES_DIR.glob("*") if p.is_file())
    items["hinh_w4"] = sorted(str(p).replace("\\", "/") for p in FIG_DIR.glob("fig_w4_*"))
    summ = read(SUMMARY)
    w4 = summ.split("## AC.", 1)[1] if "## AC." in summ else ""
    items["muc_AC"] = re.findall(r"^### (AC\d+)\.", w4, flags=re.M)
    pts = [int(x) for x in re.findall(r"^\s*(\d{3})\.\s", read(DLOG), flags=re.M)]
    items["diem_dlog"] = sorted(p for p in set(pts) if p >= DLOG_FIRST_W4)
    idx = read(INDEX)
    w4i = idx.split("## Tuần 4", 1)[1] if "## Tuần 4" in idx else ""
    items["ma_chi_muc"] = [c.split("|")[1].strip() for c in w4i.splitlines()
                           if c.startswith("|") and not c.startswith("|---") and not c.startswith("| Mã")]
    with REGISTRY.open(encoding="utf-8-sig", newline="") as fh:
        items["bac_w4"] = sorted({r["bac"] for r in csv.DictReader(fh) if r.get("bac", "").startswith("w4_")})
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--da-dien", help="mã mục vừa điền (ví dụ 3.3, 4, 'PL A') hoặc 'all'")
    args = ap.parse_args()

    rows = parse_track()
    snap = json.loads(SNAP.read_text(encoding="utf-8")) if SNAP.exists() else {"nguon": {}, "da_xem": {}}

    if args.da_dien:
        target = args.da_dien.strip()
        hit = [r for r in rows if target == "all" or r["muc"] == target]
        if not hit:
            sys.exit(f"Không có mục '{target}' trong bảng theo dõi.")
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        for r in hit:
            for s in r["srcs"]:
                snap["nguon"][f'{r["muc"]}|{s}'] = {"md5": fingerprint(s), "luc": now}
        if target == "all":
            snap["da_xem"] = current_items()
        SNAP.parent.mkdir(parents=True, exist_ok=True)
        SNAP.write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Đã ghi mốc cho {len(hit)} mục ({now}) vào {SNAP}.")
        return

    # (a) nguồn đã đổi
    print("=== (a) Nguồn đã đổi kể từ lần ghi mốc của mục ===")
    any_a = False
    for r in rows:
        for s in r["srcs"]:
            fp = fingerprint(s)
            old = snap["nguon"].get(f'{r["muc"]}|{s}')
            if fp is None:
                msg = "chưa có"
            elif old is None:
                msg = "chưa ghi mốc"
            elif old["md5"] != fp:
                msg = f"ĐÃ ĐỔI (mốc {old['luc']})" if old["md5"] else f"MỚI XUẤT HIỆN (mốc {old['luc']})"
            else:
                continue
            any_a = True
            print(f"  [{r['muc']:>4}] {msg:<28} {s}")
    if not any_a:
        print("  (không có)")

    # (b) kết quả mới chưa có chỗ
    print("\n=== (b) Kết quả chưa có chỗ trong bảng theo dõi / báo cáo khung ===")
    cur = current_items()
    seen = snap.get("da_xem", {})
    ref_text = read(TRACK) + "\n" + read(REPORT)
    new = []
    for f in cur["file_w4"] + cur["hinh_w4"]:
        if f not in ref_text and Path(f).name not in ref_text:
            new.append(("file", f))
    for ac in cur["muc_AC"]:
        if f"#{ac}" not in ref_text:
            new.append(("mục results_summary", ac))
    for ma in cur["ma_chi_muc"]:
        if ma not in ref_text:
            new.append(("mã trong chỉ mục", ma))
    for p in cur["diem_dlog"]:
        if p not in seen.get("diem_dlog", []):
            new.append(("điểm decision_log", str(p)))
    for b in cur["bac_w4"]:
        if b not in seen.get("bac_w4", []):
            new.append(("bậc registry", b))
    for k, v in new:
        print(f"  {k:<22} {v}")
    if not new:
        print("  (không có)")
    if any(k in ("điểm decision_log", "bậc registry") for k, _ in new):
        print("  → đọc rồi chạy --da-dien all (hoặc thêm dòng vào bảng theo dõi) để đánh dấu đã xem.")

    # (c) ô trống còn lại
    print("\n=== (c) Ô trống còn lại trong báo cáo khung (⟦CHỜ⟧ / ⟦ĐIỀN⟧) ===")
    counts = report_sections()
    tot = [0, 0]
    status = {r["muc"]: r["tt"] for r in rows}
    for sec, (c, d) in counts.items():
        if c or d:
            tt = status.get(sec, "")
            print(f"  {sec:<6} CHỜ {c:>2}  ĐIỀN {d:>2}   {tt}")
        tot[0] += c
        tot[1] += d
    print(f"  Tổng   CHỜ {tot[0]:>2}  ĐIỀN {tot[1]:>2}")


if __name__ == "__main__":
    main()

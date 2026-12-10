# Sắp xếp kho ngày 02/12/2026 (docs/KE_HOACH_DON_DEP.md): gộp w6 vào w4, dọn gốc, cache, reports/final/slide.
# Chạy từ thư mục gốc:
#   python src/tools/sap_xep_0212.py          -> chỉ in kế hoạch (không đổi gì)
#   python src/tools/sap_xep_0212.py --lam    -> thực hiện
# Chỉ chuyển, không xóa (trừ __pycache__ và thư mục rỗng sau khi chuyển). Mọi lần chuyển ghi thêm vào PATH_MAP.csv.
# Không đụng: W2/, data/lockbox/, results/w2/registry.csv, tên file OOF, decision_log.md, báo cáo đã nộp (.docx).
import csv, re, shutil, sys
from pathlib import Path

ROOT = Path(".").resolve()
assert (ROOT / "decision_log.md").exists() and (ROOT / "W2" / "eval").exists(), "Phải chạy từ thư mục gốc của kho"
LAM = "--lam" in sys.argv
MOVES = []          # (cũ, mới, lý do, loại)
LOI = []

def chuyen(cu, moi, ly_do):
    cu, moi = ROOT / cu, ROOT / moi
    if not cu.exists():
        LOI.append(f"không thấy: {cu.relative_to(ROOT)}"); return
    if moi.exists():
        LOI.append(f"đích đã có: {moi.relative_to(ROOT)}"); return
    MOVES.append((cu, moi, ly_do, "thu_muc" if cu.is_dir() else "file"))

# ---------------- 1. w6 -> w4 (src, results, docs, cache) ----------------
for cay in ["src", "results", "docs", "cache"]:
    for x in sorted((ROOT / cay / "w6").iterdir()):
        if x.name == "__pycache__":
            continue
        if cay == "cache" and x.name == "hcm":                      # trùng tên thư mục: gộp từng file
            for y in sorted(x.iterdir()):
                chuyen(f"cache/w6/hcm/{y.name}", f"cache/w4/hcm/{y.name}", "gộp w6 vào w4 (02/12)")
            continue
        chuyen(f"{cay}/w6/{x.name}", f"{cay}/w4/{x.name}", "gộp w6 vào w4 (02/12)")

# ---------------- 2. file rời ở cache/ ----------------
for x in sorted((ROOT / "cache").glob("w6_*.txt")):
    chuyen(f"cache/{x.name}", f"cache/w4/nhat_ky_chay/{x.name}", "log chạy rời ở cache/ (02/12)")
for x in sorted((ROOT / "cache").glob("thua_lan1*.csv")):
    chuyen(f"cache/{x.name}", f"cache/w4/thua/{x.name}", "file rời ở cache/ (02/12)")

# ---------------- 3. thư mục gốc ----------------
chuyen("New Text Document (2).txt", "archive/tam/New Text Document (2).txt", "file tạm ở gốc (02/12)")
chuyen("VN-real-estate-Apr-Sept-2025.csv", "archive/trung_lap/VN-real-estate-Apr-Sept-2025_ban_goc_30-11.csv",
       "bản trùng của data/external/kaggle_vn/ (cùng 238.924 dòng, khác cách xuống dòng trong ô); kết quả dùng bản data/external")

# ---------------- 4. reports/final ----------------
S = "reports/final/slide"
for f in ["KICH_BAN_SLIDE.md", "KICH_BAN_SLIDE_nhap3.md", "KICH_BAN_SLIDE_nhap4.md", "DANH_SACH_SUA_nhap3.md",
          "KHO_NOI_DUNG.md", "PROMPT_SLIDE_TONG_KET.md"]:
    chuyen(f"{S}/{f}", f"{S}/lam_viec/{f}", "bản nháp, file làm việc của slide (02/12)")
for f in ["SLIDE_BAO_CAO_CUOI.tex", "SLIDE_BAO_CAO_CUOI.pdf"]:
    chuyen(f"{S}/{f}", f"archive/bao_cao_ban_cu/{f}", "slide cũ 27/11, thay bằng SLIDE_TONG_KET (02/12)")
chuyen("reports/final/BaoCao_Cuoi_LeVietHoang_nhap2.docx", "archive/bao_cao_ban_cu/BaoCao_Cuoi_LeVietHoang_nhap2.docx",
       "nháp cũ, đã có nhap5 (02/12)")

# ---------------- kiểm: file sắp chuyển ở mục 3–4 không được code nào gọi tới ----------------
# Gọi tới = có đường dẫn tương đối đầy đủ, hoặc tên file đứng riêng (không đứng sau "/").
# Ngoại lệ đã biết: dòng chú thích 2 của SLIDE_TONG_KET.tex nhắc nhap4 -> sửa thành lam_viec/ ở bước 5.
NGOAI_LE = {"KICH_BAN_SLIDE_nhap4.md"}
CODE = [p for g in ["src/**/*.py", "poc/**/*.py", "experiments/**/*.py", "figures/**/*.py",
                    f"{S}/*.tex", f"{S}/*.py"] for p in ROOT.glob(g)
        if "__pycache__" not in p.parts and not p.name.startswith("sap_xep_")]
for cu, moi, _, _ in MOVES:
    if (cu.parent.name in ("slide", "final") or cu.parent == ROOT) and cu.name not in NGOAI_LE:
        rel = str(cu.relative_to(ROOT)).replace("\\", "/").encode()
        pats = [re.compile(rb"(?<![\w./\\-])" + re.escape(x) + rb"(?![\w.-])") for x in {rel, cu.name.encode()}]
        dung = [p.relative_to(ROOT) for p in CODE if p != cu and any(q.search(p.read_bytes()) for q in pats)]
        if dung:
            LOI.append(f"{cu.relative_to(ROOT)} đang được gọi trong: {dung}")

# ---------------- 5. sửa đường dẫn trong code và file tra cứu ----------------
def lay_sua():
    """Danh sách file cần sửa, tính lại sau khi chuyển (file trong w6 lúc đó đã ở w4). Không sửa BAO_CAO_DEM.md (bản ghi cũ)."""
    return sorted({p for g in ["src/**/*.py", "poc/**/*.py", "poc/**/*.md", "experiments/**/*.py", "figures/**/*.py",
                               f"{S}/*.tex", f"{S}/*.py", f"{S}/*.md",
                               "results/CHI_MUC_PHEP_THU.md", "results_summary.md", "CAU_TRUC.md"]
                   for p in ROOT.glob(g) if "__pycache__" not in p.parts and p.name != "BAO_CAO_DEM.md"})
PAT = re.compile(rb"\b(src|results|docs|cache|figures)/w6(?=[/\"'`\s)\],;:]|$)")
def so_cho(p):
    return len(PAT.findall(p.read_bytes()))
SUA = lay_sua()

# ---------------- in kế hoạch ----------------
print(f"Số lần chuyển: {len(MOVES)}")
for cu, moi, ly_do, loai in MOVES:
    print(f"  {loai:7s} {cu.relative_to(ROOT)}  ->  {moi.relative_to(ROOT)}")
truoc = {p: so_cho(p) for p in SUA}
print(f"\nFile cần sửa đường dẫn (tính cả file đang ở w6): {sum(1 for v in truoc.values() if v)}, "
      f"tổng {sum(truoc.values())} chỗ")
if LOI:
    print("\nLỖI / CẦN XEM:"); [print("  " + e) for e in LOI]
if not LAM:
    print("\nChưa làm gì. Chạy lại với --lam để thực hiện."); sys.exit(0)
if LOI:
    sys.exit("Có lỗi ở trên: dừng, không làm gì.")

# ---------------- thực hiện ----------------
for cu, moi, _, _ in MOVES:
    moi.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(cu), str(moi))
# bỏ __pycache__ trong w6 (sinh lại được) và các thư mục w6 rỗng
for cay in ["src", "results", "docs", "cache"]:
    d = ROOT / cay / "w6"
    shutil.rmtree(d / "__pycache__", ignore_errors=True)
    con = list(d.iterdir()) if d.exists() else []
    if con:
        print(f"CÒN SÓT trong {d.relative_to(ROOT)}: {[c.name for c in con]}")
    elif d.exists():
        d.rmdir()
h = ROOT / "cache" / "w6" / "hcm"
if h.exists() and not any(h.iterdir()):
    h.rmdir(); (ROOT / "cache" / "w6").rmdir()

SUA = lay_sua()
n_file = n_cho = 0
for p in SUA:
    b = p.read_bytes(); b2, k = PAT.subn(rb"\1/w4", b)
    if k:
        p.write_bytes(b2); n_file += 1; n_cho += k
t = ROOT / S / "SLIDE_TONG_KET.tex"
t.write_bytes(t.read_bytes().replace("(dựng từ KICH_BAN_SLIDE_nhap4.md".encode(),
                                   "(dựng từ lam_viec/KICH_BAN_SLIDE_nhap4.md".encode()))
print(f"Đã sửa {n_cho} chỗ trong {n_file} file.")

# PATH_MAP.csv: ghi thêm
with open(ROOT / "PATH_MAP.csv", "a", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    for cu, moi, ly_do, loai in MOVES:
        w.writerow([str(cu.relative_to(ROOT)).replace("\\", "/") + ("/" if loai == "thu_muc" else ""),
                    str(moi.relative_to(ROOT)).replace("\\", "/") + ("/" if loai == "thu_muc" else ""),
                    ly_do, "", loai])
print(f"Đã ghi {len(MOVES)} dòng vào PATH_MAP.csv. Xong.")

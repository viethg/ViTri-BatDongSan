# Sắp xếp lại thư mục dự án (22/11/2026). Chỉ đổi VỊ TRÍ và ĐƯỜNG DẪN; không đổi nội dung kết quả, số liệu hay logic code.
# Chạy thử (in kế hoạch, không chuyển gì):  python src/tools/sap_xep_2211.py
# Chạy thật:                                 python src/tools/sap_xep_2211.py --chay
# Bước: (1) mở rộng danh sách chuyển thành từng file; (2) git mv file trong git, chuyển thường file ngoài git;
#       (3) ghi PATH_MAP.csv; (4) thay đường dẫn cũ → mới trong code và tài liệu (không đụng archive/, cache/, log và bảng kết quả).
# Tập kiểm tra cuối W2/eval/lockbox_ids.csv: KHÔNG đọc, KHÔNG chuyển, đường dẫn giữ nguyên.
import csv, os, re, subprocess, sys
from collections import defaultdict
from pathlib import Path

CHAY = "--chay" in sys.argv
ROOT = Path.cwd()
assert (ROOT / "decision_log.md").exists(), "chạy từ thư mục gốc dự án"
GIU = {"W2/eval/lockbox_ids.csv"}                     # giữ nguyên chỗ cũ

# (cũ, mới, lý do). Thư mục được mở rộng thành từng file.
MOVES = [
    # ---------- dữ liệu ----------
    ("danang_raw.parquet", "data/raw/danang_raw.parquet", "dữ liệu thô Đà Nẵng (lọc từ bộ dữ liệu gốc)"),
    ("data_ext", "data/external", "dữ liệu ngoài đã tải (OSM, Sentinel-2, DEM, ranh giới, trọng số)"),
    ("W2/ward_crosswalk_2020_to_2025.csv", "data/reference/ward_crosswalk_2020_to_2025.csv", "bảng tra lập tay (quy đổi phường)"),
    ("W2/label_sample.csv", "data/labels/label_sample.csv", "mẫu gán nhãn tay"),
    ("W2/label_sample_prefill.csv", "data/labels/label_sample_prefill.csv", "mẫu gán nhãn tay (điền sẵn)"),
    ("W3/audit", "data/labels/w3", "nhãn tay và khóa của T4, T7"),
    ("checkpoint_extracted_features.csv", "data/interim/checkpoint_extracted_features.csv", "bóc tách LLM 1.000 tin (tuần 1)"),
    ("W2/sat", "data/interim/sat", "đặc trưng ảnh trung gian"),
    ("df_scope_p1.parquet", "data/processed/df_scope_p1.parquet", "phạm vi dùng cho mô hình (tầng 1)"),
    ("df_scope_nodedup.parquet", "data/processed/df_scope_nodedup.parquet", "phạm vi tuần 1 trước khử trùng lặp"),
] + [(f"W2/{f}", f"data/interim/{f}", "bảng trung gian (vị trí, OSM, đặc trưng, hình học)") for f in [
    "listing_location.parquet", "listing_location_p1.parquet", "listing_osm_features.parquet", "listing_osm_features_p1.parquet",
    "osm_features_unit.parquet", "osm_features_unit_p1.parquet", "osm_features_ward.parquet", "osm_features_ward_p1.parquet",
    "scope_ids.csv", "street_keys.csv", "street_keys_p1.csv", "tab_features.parquet", "tab_features_p1.parquet",
    "unit_points.gpkg", "unit_points_p1.gpkg", "unit_xy_p1.parquet", "units_geom.gpkg", "units_geom_p1.gpkg",
    "units_match.csv", "units_match_p1.csv", "vi_tri_vi_mo_p1.parquet", "ward_mismatch.csv", "ward_mismatch_p1.csv",
    "wards_danang_47.gpkg", "wards_danang_56_old.gpkg"]] + [
    (f"W3/{f}", f"data/interim/{f}", "bảng trung gian tuần 3") for f in ["osm_ban_kinh_p1.parquet", "sat_anh06_p1.parquet", "sat_dinov3_p1.parquet"]] + [
    # ---------- code ----------
] + [(f"W2/{f}", f"src/lib/{f}", "thư viện dùng chung") for f in
     ["eval_lib.py", "features.py", "street_norm.py", "p1_model_lib.py", "regex_extract.py", "p1_lib.py"]] + [
    ("build_nb.py", "src/w1/build_nb.py", "code tuần 1"), ("build_nb2.py", "src/w1/build_nb2.py", "code tuần 1"),
    ("build_nb3.py", "src/w1/build_nb3.py", "code tuần 1"),
    ("R1_R3_phuong_sai.ipynb", "src/w1/R1_R3_phuong_sai.ipynb", "notebook tuần 1"),
    ("R2_phieu_du_lieu.ipynb", "src/w1/R2_phieu_du_lieu.ipynb", "notebook tuần 1"),
    ("R4_R5_dac_trung.ipynb", "src/w1/R4_R5_dac_trung.ipynb", "notebook tuần 1"),
    ("W2/label_tool.html", "src/w2/label_tool.html", "công cụ gán nhãn tay"),
    ("W4/do_san_sang.py", "src/w4/do_san_sang.py", "code tuần 4"),
    # ---------- kết quả ----------
    ("W2/eval", "results/w2", "kết quả tuần 2 (log, bảng, dự đoán ngoài fold, registry); lockbox_ids.csv giữ nguyên"),
    ("W2/do_hcm_hn", "results/w2/do_hcm_hn", "kết quả đo phễu TP. HCM, Hà Nội"),
    ("funnel_p1.csv", "results/w2/funnel_p1.csv", "phễu tầng 1 (đầu ra p1_build_scope.py)"),
    ("funnel.csv", "results/w1/funnel.csv", "phễu tuần 1"), ("r1_r3_results.json", "results/w1/r1_r3_results.json", "kết quả tuần 1"),
    ("r5_results.json", "results/w1/r5_results.json", "kết quả tuần 1"),
    ("W3/eval", "results/w3", "kết quả tuần 3"),
    ("W3/hinh_tuan3.md", "results/w3/hinh_tuan3.md", "bảng số của hình tuần 3 (đầu ra hinh_tuan3.py)"),
    ("W4/eval", "results/w4", "kết quả tuần 4"),
    # ---------- tài liệu ----------
    ("W2/specs", "docs/w2/specs", "đặc tả thế hệ 2 (đóng băng)"),
    ("docs/gen2", "docs/w2/gen2", "tài liệu thế hệ 2 (đóng băng)"),
    ("W2/A_ranh_gioi_phuong.md", "docs/w2/A_ranh_gioi_phuong.md", "tài liệu tuần 2"),
    ("W2/B_nguon_anh_ve_tinh.md", "docs/w2/B_nguon_anh_ve_tinh.md", "tài liệu tuần 2"),
    ("W2/README_location.md", "docs/w2/README_location.md", "tài liệu tuần 2"),
    ("W2/README_pipeline.md", "docs/w2/README_pipeline.md", "tài liệu tuần 2"),
    ("W2/design_gen2.md", "docs/w2/design_gen2.md", "thiết kế thế hệ 2 (đóng băng)"),
    ("W2/README (9).md", "docs/w2/README_tai_nguyen_W2_0811.md", "đổi tên khó hiểu: README tài nguyên W2 ngày 08/11"),
    ("W3/SO_VIEC_TUAN3.md", "docs/w3/SO_VIEC_TUAN3.md", "sổ việc tuần 3"),
    ("W3/tu_lieu_bao_cao_tuan3.md", "docs/w3/tu_lieu_bao_cao_tuan3.md", "tư liệu báo cáo tuần 3"),
    ("W3/phu_luc_A_doi_chieu.md", "docs/w3/phu_luc_A_doi_chieu.md", "phụ lục A đối chiếu code"),
    ("W4/SPEC_TUAN4.md", "docs/w4/SPEC_TUAN4.md", "spec tuần 4 (chưa chạy)"),
    # ---------- báo cáo đã nộp (ngoài git) ----------
    ("reports/VSF_08-11-2026-Week01_LeVietHoang_v2.docx", "reports/w1/VSF_08-11-2026-Week01_LeVietHoang_v2.docx", "báo cáo tuần 1"),
    ("Report_W1_summary.docx", "reports/w1/Report_W1_summary.docx", "tóm tắt tuần 1"),
    ("reports/VSF_12-11-2026-Week02_LeVietHoang_8.docx", "reports/w2/VSF_12-11-2026-Week02_LeVietHoang_8.docx", "báo cáo tuần 2"),
    ("reports/VSF_21-11-2026-Week03_LeVietHoang.docx", "reports/w3/VSF_21-11-2026-Week03_LeVietHoang.docx", "báo cáo tuần 3"),
    # ---------- bộ nhớ đệm, chỉ dùng cục bộ (gitignore) ----------
    ("W2/cache", "cache/w2", "bộ nhớ đệm tuần 2 (không vào git)"),
    ("W3/cache", "cache/w3", "bộ nhớ đệm tuần 3, gồm dẫn xuất từ ảnh 0,6 m (không vào git)"),
    # ---------- lưu trữ ----------
    ("old", "archive/old", "notebook cũ, không đáng tin"),
    ("backup_truoc_sua_ngay", "archive/backup_truoc_sua_ngay", "bản sao lưu tuần 1"),
    ("W2/archive", "archive/w2_archive", "script và bảng cũ của tuần 2"),
    ("W2/__pycache__", "archive/pycache_w2", "file biên dịch Python cũ (tự sinh)"),
    ("W3/tmp_kiem_mat", "archive/tam/w3_tmp_kiem_mat", "file tạm: kiểm bằng mắt, đếm dữ liệu (22/11)"),
    ("VSF_08-11-2026-Week01_LeVietHoang_v2.docx", "archive/trung_lap/VSF_08-11-2026-Week01_LeVietHoang_v2.docx", "trùng md5 với bản trong reports/w1"),
    ("VSF_12-11-2026-Week02_LeVietHoang_5.docx", "archive/bao_cao_ban_cu/VSF_12-11-2026-Week02_LeVietHoang_5.docx", "bản nháp cũ của báo cáo tuần 2 (bản nộp là _8)"),
]


def git_ls():
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout.decode("utf-8")
    return {p for p in out.split("\0") if p}


TRACKED = git_ls()
# code còn lại của W2, W3 (sau khi đã liệt kê các file riêng ở trên)
liet_ke = {o for o, _, _ in MOVES}
for f in sorted(os.listdir("W2")):
    p = f"W2/{f}"
    if p in liet_ke or os.path.isdir(p): continue
    if f.endswith(".py"): MOVES.append((p, f"src/w2/{f}", "code tuần 2"))
for f in sorted(os.listdir("W2/audit")):
    MOVES.append((f"W2/audit/{f}", (f"src/w2/audit/{f}" if f.endswith(".py") else f"results/w2/audit/{f}"),
                  "code rà soát tuần 2" if f.endswith(".py") else "kết quả rà soát tay tuần 2"))
for f in sorted(os.listdir("W3")):
    p = f"W3/{f}"
    if p in liet_ke or os.path.isdir(p): continue
    if f.endswith((".py", ".html")): MOVES.append((p, f"src/w3/{f}", "code tuần 3" if f.endswith(".py") else "công cụ chấm/gán tay tuần 3"))

# ---------- mở rộng thành từng file ----------
FILES, DIRS = [], []
for old, new, why in MOVES:
    if not os.path.exists(old):
        sys.exit(f"KHÔNG THẤY: {old}")
    if os.path.isdir(old):
        DIRS.append((old, new, why))
        for d, _, fs in os.walk(old):
            for f in fs:
                o = Path(d, f).as_posix()
                if o in GIU: continue
                FILES.append((o, new + o[len(old):], why))
    else:
        FILES.append((old, new, why))
olds = [o for o, _, _ in FILES]
assert len(olds) == len(set(olds)), "trùng đường dẫn cũ"
news = [n for _, n, _ in FILES]
assert len(news) == len(set(news)), "trùng đường dẫn mới"
assert not any(os.path.exists(n) for n in news), [n for n in news if os.path.exists(n)][:5]
assert not GIU & set(olds)
print(f"{len(FILES):,} file ({sum(o in TRACKED for o in olds):,} trong git), {len(DIRS)} thư mục chuyển nguyên khối")
if not CHAY:
    for o, n, w in MOVES: print(f"  {o:55s} → {n}")
    sys.exit(0)

# ---------- chuyển ----------
nhom = defaultdict(list)                                   # file trong git, cùng tên, cùng thư mục đích → một lệnh git mv
for o, n, _ in FILES:
    if o in TRACKED and Path(o).name == Path(n).name:
        nhom[str(Path(n).parent.as_posix())].append(o)
for dst, srcs in nhom.items():
    os.makedirs(dst, exist_ok=True)
    for i in range(0, len(srcs), 100):
        subprocess.run(["git", "mv", "--", *srcs[i:i + 100], dst + "/"], check=True)
for o, n, _ in FILES:
    if os.path.exists(o):                                  # còn lại: đổi tên (git) hoặc ngoài git
        os.makedirs(Path(n).parent, exist_ok=True)
        if o in TRACKED: subprocess.run(["git", "mv", "--", o, n], check=True)
        else: os.replace(o, n)
assert all(os.path.exists(n) for n in news) and not any(os.path.exists(o) for o in olds)
# thư mục cũ đã rỗng (không còn file nào): gỡ thư mục rỗng; W2/eval còn lockbox_ids.csv nên được giữ
for old, _, _ in sorted(DIRS, key=lambda x: -len(x[0])) + [("W2/audit", "", ""), ("W3", "", ""), ("W4", "", ""), ("W2", "", ""), ("reports", "", "")]:
    for d, _, _ in sorted(os.walk(old, topdown=False), key=lambda x: -len(x[0])) if os.path.isdir(old) else []:
        if not os.listdir(d): os.rmdir(d)

# ---------- PATH_MAP.csv ----------
with open("PATH_MAP.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["duong_dan_cu", "duong_dan_moi", "ly_do", "trong_git", "loai"])
    for o, n, why in DIRS: w.writerow([o + "/", n + "/", why, "", "thu_muc"])
    for o, n, why in sorted(FILES): w.writerow([o, n, why, "co" if o in TRACKED else "khong", "file"])
    for g in sorted(GIU): w.writerow([g, g, "tập kiểm tra cuối: giữ nguyên, không đọc, không chuyển", "co" if g in TRACKED else "khong", "file_giu_nguyen"])
print("Đã ghi PATH_MAP.csv")

# ---------- thay đường dẫn trong code và tài liệu ----------
MAP = {o: n for o, n, _ in FILES}
MAP |= {o: n for o, n, _ in DIRS}
MAP |= {g: g for g in GIU}
GOC = {o: n for o, n, _ in FILES if "/" not in o}           # file ở gốc: thay cả tên trần
khoa = sorted((k for k in MAP if "/" in k), key=len, reverse=True)
RE_PATH = re.compile(r"(?<![\w.\-])(" + "|".join(map(re.escape, khoa)) + r")(?![\w\-])")
RE_GOC = re.compile(r"(?<![\w./\\\-])(" + "|".join(map(re.escape, sorted(GOC, key=len, reverse=True))) + r")(?![\w\-])")
RE_SYS = re.compile(r'sys\.path\.insert\(0, "W2"\)')


def dich(s):
    s = RE_PATH.sub(lambda m: MAP[m.group(1)], s)
    s = RE_GOC.sub(lambda m: GOC[m.group(1)], s)
    return RE_SYS.sub('sys.path.insert(0, "src/lib")', s)


DUOI = (".py", ".md", ".ipynb", ".html")
dich_file = []
for p in ["quy ước dự án", "PROTOCOL.md", "PROGRESS.md", "decision_log.md", "results_summary.md", "results/w2/manifest_p1.csv"] + \
         [str(x.as_posix()) for top in ["src", "docs", "results"] for x in Path(top).rglob("*") if x.is_file() and x.suffix in DUOI]:
    if p.endswith("sap_xep_2211.py"): continue
    t = open(p, encoding="utf-8", newline="").read()
    t2 = dich(t)
    if t2 != t:
        open(p, "w", encoding="utf-8", newline="").write(t2); dich_file.append(p)
print(f"Đã thay đường dẫn trong {len(dich_file)} file:"); [print("  ", p) for p in dich_file]

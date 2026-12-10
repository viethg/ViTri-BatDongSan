"""Ghép SLIDE_v10.tex từ SLIDE_v9.tex (07/12/2026): thay một số trang, chèn trang phụ lục mới, vá chữ.
Chạy một lần từ thư mục gốc:  python reports/final/slide/lam_viec/tao_v10.py <file_khung>
Sau khi SLIDE_v10.tex đã có và được sửa tay thì KHÔNG chạy lại (sẽ ghi đè)."""
import io, re, sys

D = "reports/final/slide/"
s = io.open(D + "SLIDE_v9.tex", encoding="utf-8", newline="").read().replace("\r\n", "\n")
khung = io.open(sys.argv[1], encoding="utf-8").read().replace("\r\n", "\n")


def vi_tri(nhan):
    a = s.index(r"\begin{frame}[label=%s]" % nhan)
    b = s.index(r"\end{frame}", a) + len(r"\end{frame}")
    return a, b


def thay1(cu, moi):
    global s
    assert s.count(cu) == 1, (s.count(cu), cu[:70])
    s = s.replace(cu, moi)


for m in re.finditer(r"%%% (THAY|CHEN_TRUOC):(\w+)\n(.*?)(?=%%% (?:THAY|CHEN_TRUOC):|\Z)", khung, re.S):
    lenh, nhan, than = m.group(1), m.group(2), m.group(3).rstrip("\n")
    a, b = vi_tri(nhan)
    if lenh == "THAY":
        s = s[:a] + than + s[b:]
    else:
        s = s[:a] + than + "\n\n" + s[a:]
    print(lenh, nhan)

# ---------- đầu file
s = re.sub(r"\A(%[^\n]*\n){3}", lambda m: (
    "% Slide v10 (07/12/2026): từ SLIDE_v9.tex; trang 3 dùng hình bậc thang quận → phường → đơn vị; thêm phụ lục 2a, 3c, 9b.\n"
    "% Hình mới: lam_viec/ve_hinh_v10.py -> hinh/v10_*.png; còn lại dùng hinh/v9_*.png, v9p_*.png. Biên dịch: xelatex SLIDE_v10.tex (2 lần).\n"
    "% Bản có ghi chú người nói: xelatex -jobname=SLIDE_v10_ghichu \"\\def\\GHICHU{}\\input{SLIDE_v10.tex}\"\n"), s)

# ---------- trang 2: nút sang phụ lục 2a; câu nối
thay1("    \\item \\textbf{Nối:} trước hết, vị trí quan trọng tới mức nào?", "    \\item \\textbf{Nối:} trước hết, cần biết vị trí chi tiết tới mức nào?")
a, b = vi_tri("S2")
k = s[a:b]
assert k.count("  \\note{\\begin{itemize}") == 1
k = k.replace("  \\note{\\begin{itemize}", "  \\nut{\\sangpl{PL2a}{Phụ lục 2: thiếu vị trí thì mất tin rao}}\n  \\note{\\begin{itemize}")
s = s[:a] + k + s[b:]

# ---------- trang 4: câu nối đầu
thay1("(80 giây) Em thêm tọa độ và tiện ích OSM của đơn vị vào mô hình, rồi đo ở ba tình huống.",
      "(80 giây) Khi đã biết bất động sản thuộc đơn vị nào, em thêm tọa độ và tiện ích OSM của đơn vị vào mô hình, rồi đo ở ba tình huống.")

# ---------- trang 5: hình mới, lời nói
thay1("{v9_s5_nguon.png}", "{v10_s5_nguon.png}")
thay1("(45 giây) Dùng riêng thì tọa độ hay tiện ích OSM đều giảm sai số khoảng 14 điểm phần trăm. Ảnh vệ tinh dùng riêng cũng có ích.",
      "(45 giây) Dùng riêng thì tọa độ, tiện ích OSM hay ảnh vệ tinh đều giảm sai số khoảng 14 điểm phần trăm; ba nguồn này thay được cho nhau. Bảng giá đất nhà nước giảm khoảng 7 điểm.")

# ---------- trang 6: 'giảm được'
thay1("{v9_s6_tach.png}", "{v10_s6_tach.png}")
thay1("→ Thêm thông tin cấp đơn vị chỉ sửa được phần màu xanh.", "→ Thêm thông tin cấp đơn vị chỉ giảm được phần màu xanh.")
thay1("tối đa chỉ sửa được phần này", "tối đa chỉ giảm được phần này")
assert "sửa được" not in s

# ---------- phụ lục 6a: Moran's I
thay1("mức \\RR{} nếu xóa hết phần này.",
      "mức \\RR{} nếu xóa hết phần này.\\\\[1.5mm]\n    Sai số trung bình của các đơn vị không tạo thành cụm trên bản đồ (Moran's I = 0,01; p = 0,27; tính trên mô hình tuần 2).")

# ---------- nút cuối các trang phụ lục
thay1("\\nut{\\vechinh{S3}{Về trang 3} \\vepl}\n\\end{frame}\n\n\\begin{frame}[label=PL3c]", "\\nut{\\vechinh{S3}{Về trang 3} \\sangpl{PL3c}{3c} \\vepl}\n\\end{frame}\n\n\\begin{frame}[label=PL3c]")
thay1("\\nut{\\vechinh{S9}{Về trang 9} \\vepl}\n\\end{frame}\n\n\\begin{frame}[label=PL9b]", "\\nut{\\vechinh{S9}{Về trang 9} \\sangpl{PL9b}{9b} \\vepl}\n\\end{frame}\n\n\\begin{frame}[label=PL9b]")

# ---------- trang nguồn
thay1("    2 & results/geo/n\\_bang\\_slide.csv, g2\\_bang.csv",
      "    2, 2a & results\\_summary.md (bước lọc 4: 43.942 tin, 30,33\\%; nhóm thiếu đường rẻ hơn khoảng 16\\%; tin chỉ biết phường 17,2\\% so với 12,9\\%); BAO\\_CAO\\_TUAN4 (14,3\\% tin chỉ định vị tới phường); results/geo/n\\_bang\\_slide.csv, g2\\_bang.csv")
thay1("    3, 3a & results/geo/n\\_bang\\_slide.csv phần a (Đà Nẵng, L0, L1, L3, L5);",
      "    3, 3a & reports/final/slide/lam\\_viec/mdape\\_vi\\_tri.csv (bậc thang: hồi quy ln diện tích + loại hình, thêm trung bình phần dư của các tin khác cùng quận, phường, đơn vị);")
thay1("    9a & docs/geo/tra\\_cuu/nguon\\_gia\\_giao\\_dich.md (tra cứu web 06/12/2026) \\\\",
      "    9a & docs/geo/tra\\_cuu/nguon\\_gia\\_giao\\_dich.md (tra cứu web 06/12/2026) \\\\\n"
      "    9b & results/vin/vin\\_tap\\_khoa.csv, vin\\_tap\\_khoa\\_phan\\_khu.csv; results\\_summary.md (chung cư Đà Nẵng: 32,4\\% phương sai nằm trong dự án) \\\\")
a, b = vi_tri("PLNG")
k = s[a:b]
assert k.count("  \\end{tabular}\n  \\nut{\\vepl}") == 1
k = k.replace("  \\end{tabular}\n  \\nut{\\vepl}",
              "  \\end{tabular}\\\\[1.5mm]\n  {\\tiny Các kết quả trên bộ thứ nhất ở trang 3–6 tính trên phần xác thực chéo, làm sau khi đã chấm tập kiểm tra để riêng (phân tích sau); không đổi mô hình cuối.\\par}\n  \\nut{\\vepl}")
s = s[:a] + k + s[b:]

io.open(D + "SLIDE_v10.tex", "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n"))
print("đã ghi", D + "SLIDE_v10.tex", len(s))

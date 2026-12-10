"""Ghép SLIDE_v11.tex từ SLIDE_v10.tex (07/12/2026): viết lại trang 2–8, đổi hình, bỏ chữ "mô hình nền".
Chạy một lần từ thư mục gốc:  python reports/final/slide/lam_viec/tao_v11.py <file_khung>
Sau khi SLIDE_v11.tex đã có và được sửa tay thì KHÔNG chạy lại (sẽ ghi đè)."""
import io, re, sys

D = "reports/final/slide/"
s = io.open(D + "SLIDE_v10.tex", encoding="utf-8", newline="").read().replace("\r\n", "\n")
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
    s = s[:a] + than + (s[b:] if lenh == "THAY" else "\n\n" + s[a:])
    print(lenh, nhan)

s = re.sub(r"\A(%[^\n]*\n){3}", lambda m: (
    "% Slide v11 (07/12/2026): từ SLIDE_v10.tex; viết lại trang 2–8 (tiêu đề tự đứng được, bớt chữ), trang 8 mới.\n"
    "% Hình: lam_viec/ve_hinh_v11.py -> hinh/v11_*.png (trang chính), v11p_*.png (phụ lục); ảnh ứng dụng thử hinh/v10_app.png. Biên dịch: xelatex SLIDE_v11.tex (2 lần).\n"
    "% Bản có ghi chú người nói: xelatex -jobname=SLIDE_v11_ghichu \"\\def\\GHICHU{}\\input{SLIDE_v11.tex}\"\n"), s)

# hình phụ lục: v9p_ -> v11p_
n = s.count("{v9p_")
s = s.replace("{v9p_", "{v11p_")
print("đổi hình phụ lục:", n)

# Kết luận: theo chữ mới
thay1("18\\% khi biết tới đơn vị (Đà Nẵng, mô hình đơn giản).", "18\\% khi biết tới đơn vị (Đà Nẵng, mô hình baseline).")
thay1("    \\item Sai số còn lại của mô hình chủ yếu nằm giữa các BĐS trong cùng đơn vị. Tọa độ của từng BĐS giảm sai số",
      "    \\item Sai số của mô hình chủ yếu do các BĐS cùng đơn vị khác nhau. Tọa độ của từng BĐS giảm sai số")
thay1("Thứ ba, sai số còn lại chủ yếu nằm giữa các bất động sản trong cùng đơn vị.", "Thứ ba, sai số của mô hình chủ yếu do các bất động sản cùng đơn vị khác nhau.")

# phụ lục: bỏ chữ "mô hình nền"
thay1("Năm mức xếp theo sai số của mô hình nền, không theo một thang duy nhất", "Năm mức xếp theo sai số của mô hình chưa có tọa độ và tiện ích OSM, không theo một thang duy nhất")
thay1("  {\\scriptsize Đà Nẵng, cả phường chưa có tin rao. Mô hình nền: đặc điểm BĐS + mức giá của quận.\\par}", "  {\\scriptsize Nhà đất Đà Nẵng, cả phường chưa có tin rao.\\par}")
thay1("    Mô hình nền (chỉ dùng trong phụ lục) & Mô hình có đặc điểm BĐS và mức giá của quận, phường, đơn vị; chưa có tọa độ và tiện ích OSM. \\\\\n",
      "    Mô hình baseline (trang 3) & Mô hình chỉ có diện tích, loại hình và mức giá của các tin rao khác cùng quận, phường, đơn vị. \\\\\n")
assert "ô hình nền" not in s, [m.start() for m in re.finditer("ô hình nền", s)]

# trang nguồn
thay1("    8 & results/geo/r2\\_nhieu.csv (gộp, 38.480 tin) \\\\",
      "    8 & results/geo/r2\\_nhieu.csv (gộp, 38.480 tin, xác thực chéo); results/geo/q3\\_mo\\_hinh.csv, q\\_kiem\\_tra\\_moi.csv (họ B và B+D: có thêm ba trường người đăng tự khai; (B+D,E+) − (B+D,U) = $-$3,7 [$-$5,1; $-$2,5]) \\\\")

io.open(D + "SLIDE_v11.tex", "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n"))
print("đã ghi", D + "SLIDE_v11.tex", len(s))

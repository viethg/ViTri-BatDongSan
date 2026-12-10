"""Ghép SLIDE_v9.tex (07/12/2026): phần mở đầu lấy từ SLIDE_v8.tex, phần thân lấy từ file thân viết tay (đối số 1),
các bảng phụ lục dùng lại từ SLIDE_v8.tex qua dấu %%LAY:<nhãn>%%. Chạy một lần từ thư mục gốc:
    python reports/final/slide/lam_viec/tao_v9.py <duong_dan_file_than>
Sau khi SLIDE_v9.tex đã có và được sửa tay thì KHÔNG chạy lại (sẽ ghi đè)."""
import io, re, sys

D = "reports/final/slide/"
v8 = io.open(D + "SLIDE_v8.tex", encoding="utf-8", newline="").read().replace("\r\n", "\n")
than = io.open(sys.argv[1], encoding="utf-8").read().replace("\r\n", "\n")


def thay1(s, cu, moi):
    assert s.count(cu) == 1, (s.count(cu), cu[:60])
    return s.replace(cu, moi)


# ---------- phần mở đầu
dau = v8[:v8.index(r"\begin{document}") + len(r"\begin{document}")] + "\n"
DONG_DAU = (
             "% Slide v9 (07/12/2026): viết lại mạch 4 phần, thuật ngữ mới (BĐS, tiện ích OSM, chưa có tin rao), bỏ dòng nguồn ở chân trang.\n"
             "% Hình: lam_viec/ve_hinh_v9.py -> hinh/v9_*.png (trang chính), v9p_*.png (phụ lục). Biên dịch: xelatex SLIDE_v9.tex (2 lần).\n"
             "% Bản có ghi chú người nói: xelatex -jobname=SLIDE_v9_ghichu \"\\def\\GHICHU{}\\input{SLIDE_v9.tex}\"\n")
dau = re.sub(r"\A(%[^\n]*\n){3}", lambda m: DONG_DAU, dau)
dau = thay1(dau, r"\subtitle{Đặc trưng không gian có giúp mô hình định giá không, và khi nào}",
            r"\subtitle{Thông tin vị trí giúp dự đoán giá tới đâu, và cần chi tiết tới mức nào}")
dau = thay1(dau, r"\ifnum\value{section}>0{\fontsize{6.5}{7}\selectfont\color{white!78!structure.fg}\Roman{section}. \insertsection}\\[-0.2ex]\fi",
            r"\ifx\chuong\empty\else{\fontsize{8}{9}\selectfont\color{white!78!structure.fg}\chuong}\\[-0.2ex]\fi")
dau = thay1(dau, r"\newcommand{\vepl}{\vechinh{PL0}{Mục lục phụ lục}}",
            r"\newcommand{\vepl}{\vechinh{PL0}{Mục lục phụ lục}}" + "\n"
            r"\newcommand{\chuong}{}" + "\n"
            r"% Nút ở chân trang (không còn dòng nguồn; nguồn gom ở trang phụ lục 'Nguồn số liệu theo trang')" + "\n"
            r"\newcommand{\nut}[1]{\par\vfill\noindent\hfill{\tiny #1}}")

# ---------- chương
so_la_ma = iter(["I", "II", "III", "IV"])
than = re.sub(r"\\section\{([^}]*)\}", lambda m: r"\renewcommand{\chuong}{%s. %s}" % (next(so_la_ma), m.group(1)), than)
than = than.replace(r"\section*{}", r"\renewcommand{\chuong}{}")


# ---------- bảng dùng lại từ v8
def lay(nhan):
    a = v8.index(r"\begin{frame}[label=%s]" % nhan)
    a = v8.index("\n", a) + 1
    b = v8.index(r"  \chan{", a)
    return v8[a:b].rstrip("\n")


SUA = {
    "PLA": [("+ 53 cột OSM", "+ 53 cột tiện ích OSM"),
            ("Nhà đất Đà Nẵng, xác thực chéo theo đơn vị.", "Xác thực chéo, dự đoán cho đơn vị chưa có tin rao.")],
    "PLB": [("Đơn vị mới, phường đã có tin rao", "Đơn vị chưa có tin rao"), (r"Chỉ còn 10\% lịch sử giá", r"Chỉ giữ 10\% số đơn vị"),
            (r"Chỉ còn 2\% lịch sử giá", r"Chỉ giữ 2\% số đơn vị"), ("& Phường mới &", "& Cả phường chưa có tin rao &"),
            ("(phường mới: theo phường)", "(cả phường chưa có tin rao: theo phường)"),
            ("Mức giá khu vực luôn", "Mức giá của quận, phường, đơn vị luôn")],
    "PLH": [("của căn $i$", "của BĐS $i$"), ("giữa các căn trong cùng đơn vị", "giữa các BĐS trong cùng đơn vị"),
            ("cho mọi căn trong đơn vị", "cho mọi BĐS trong đơn vị"), ("v71_plH_tran.png", "v9p_plH_tran.png")],
    "PLN": [("Hình học khối nhà quanh căn", "Hình học khối nhà quanh BĐS"), ("Giá các căn lân cận &", "Giá các BĐS lân cận &"),
            ("Nhóm giá các căn lân cận chưa đạt", "Nhóm giá các BĐS lân cận chưa đạt")],
    "PLO": [("So sánh với các căn tương tự bằng attention", "So sánh với các BĐS tương tự bằng attention"),
            ("So với mô hình đã có vị trí từng căn và bối cảnh quanh căn.", "So với mô hình đã có tọa độ của từng BĐS và đặc trưng xung quanh BĐS.")],
    "PLJ": [],
}
for nhan, ds in SUA.items():
    k = lay(nhan)
    for cu, moi in ds:
        k = thay1(k, cu, moi)
    than = thay1(than, "%%%%LAY:%s%%%%" % nhan, k)
assert "%%LAY" not in than

io.open(D + "SLIDE_v9.tex", "w", encoding="utf-8", newline="").write((dau + than).replace("\n", "\r\n"))
print("đã ghi", D + "SLIDE_v9.tex", len(dau + than))

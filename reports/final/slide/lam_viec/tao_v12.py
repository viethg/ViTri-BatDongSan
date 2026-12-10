"""Ghép SLIDE_v12.tex từ SLIDE_v11.tex (07/12/2026): Kết luận mới, trang 6 ba dòng ví dụ, tiêu đề trang 5, lời nói.
Chạy một lần từ thư mục gốc:  python reports/final/slide/lam_viec/tao_v12.py <file_khung>
Sau khi SLIDE_v12.tex đã có và được sửa tay thì KHÔNG chạy lại (sẽ ghi đè)."""
import io, re, sys

D = "reports/final/slide/"
s = io.open(D + "SLIDE_v11.tex", encoding="utf-8", newline="").read().replace("\r\n", "\n")
khung = io.open(sys.argv[1], encoding="utf-8").read().replace("\r\n", "\n")


def vi_tri(nhan):
    a = s.index(r"\begin{frame}[label=%s]" % nhan)
    b = s.index(r"\end{frame}", a) + len(r"\end{frame}")
    return a, b


def thay1(cu, moi):
    global s
    assert s.count(cu) == 1, (s.count(cu), cu[:70])
    s = s.replace(cu, moi)


for m in re.finditer(r"%%% THAY:(\w+)\n(.*?)(?=%%% THAY:|\Z)", khung, re.S):
    a, b = vi_tri(m.group(1))
    s = s[:a] + m.group(2).rstrip("\n") + s[b:]
    print("THAY", m.group(1))

s = re.sub(r"\A(%[^\n]*\n){3}", lambda m: (
    "% Slide v12 (07/12/2026): từ SLIDE_v11.tex; Kết luận viết lại, trang 6 ba dòng ví dụ, tiêu đề trang 5. Không đổi hình.\n"
    "% Hình: lam_viec/ve_hinh_v11.py -> hinh/v11_*.png, v11p_*.png; ảnh ứng dụng thử hinh/v10_app.png. Biên dịch: xelatex SLIDE_v12.tex (2 lần).\n"
    "% Bản có ghi chú người nói: xelatex -jobname=SLIDE_v12_ghichu \"\\def\\GHICHU{}\\input{SLIDE_v12.tex}\"\n"), s)

thay1("\\begin{frame}[label=S5]{Đã có tọa độ và tiện ích OSM, ảnh vệ tinh không giảm thêm sai số}",
      "\\begin{frame}[label=S5]{Ảnh vệ tinh dùng riêng tốt ngang tọa độ, nhưng thêm vào thì không giảm sai số}")
thay1("Hai thành phố này nhiều quận hơn, nên mức giá của quận đã khá sát.",
      "Ở hai thành phố này, ngay cả khi cả phường chưa có tin rao, sai số khi chưa có tọa độ cũng chỉ khoảng 19 phần trăm, trong khi ở Đà Nẵng là 31 phần trăm; vì vậy chỗ để cải thiện ít hơn.")
thay1("Khi đã có tọa độ, thông tin tự khai gần như không thêm gì nữa.",
      "Khi đã có tọa độ, thêm thông tin tự khai thì sai số chỉ giảm thêm 0,3 điểm. Nghĩa là tọa độ thay được thông tin tự khai. Em nói rõ một điều: khoảng một phần ba số tin không khai mặt tiền hay hẻm, nên một phần chênh lệch là do thiếu khai.")
thay1("    \\item \\textbf{Nối:} tóm lại có bốn điều.", "    \\item \\textbf{Nối:} tóm lại có ba kết luận và một đề xuất.")
thay1("    6, 6a & BAO\\_CAO\\_TUAN4 mục 5.7 (hẻm rẻ hơn mặt tiền: 36,9\\% với đất, 37,3\\% với nhà; bộ đọc hẻm/mặt tiền đúng 72–86\\%)",
      "    6, 6a & BAO\\_CAO\\_TUAN4 mục 5.7 (hẻm rẻ hơn mặt tiền: 36,9\\% với đất, 37,3\\% với nhà; hẻm dưới 3 m rẻ hơn hẻm từ 4,5 m 22,4\\% [18,9; 25,8]; sâu từ 50 m: $-$1,3\\% [$-$9,6; +7,6]; bộ đọc hẻm/mặt tiền đúng 72–86\\%)")

io.open(D + "SLIDE_v12.tex", "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n"))
print("đã ghi", D + "SLIDE_v12.tex", len(s))

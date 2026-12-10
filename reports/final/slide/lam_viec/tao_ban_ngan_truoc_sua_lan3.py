# Dựng SLIDE_TONG_KET_ngan.tex (bản rút gọn 11 trang) từ SLIDE_TONG_KET.tex: lấy phần đầu, khung M2, M3 nguyên văn; các khung khác viết mới.
import re
s = open("SLIDE_TONG_KET.tex", encoding="utf-8", newline="").read().replace("\r\n", "\n")
dau = s[s.index(r"\documentclass"):s.index(r"\begin{document}")]
dau = re.sub(r"\\ifdefined\\CHINH.*?\\fi\n", "", dau, flags=re.S)
dau += "\\renewcommand{\\nut}[1]{}\n"
def khung(nhan):
    i = s.index(r"\begin{frame}[label=%s]" % nhan); j = s.index(r"\end{frame}", i) + len(r"\end{frame}")
    k = s[i:j]
    return re.sub(r"\n  \\note\{.*?\n  \}\n", "\n", k, flags=re.S)
F = []
F.append(r"""\begin{frame}
  \titlepage
\end{frame}""")
F.append(khung("M2"))
F.append(khung("M3"))
F.append(r"""\begin{frame}{Phương pháp và cách đánh giá}
  \begin{columns}[T]
    \column{0.50\textwidth}
    \begin{tikzpicture}[node distance=2.4mm]
      \node[sbox,text width=5.4cm] (a) {Làm sạch tin rao, bỏ tin đăng lại, xác định đơn vị của từng tin trên bản đồ};
      \node[sbox,text width=5.4cm,below=of a] (b) {Tạo đặc trưng: căn nhà (cột gốc và thông tin đọc từ mô tả), vị trí (mức giá khu vực, tọa độ, OSM, ảnh vệ tinh), nội dung mô tả};
      \node[hbox,font=\scriptsize,text width=5.4cm,below=of b] (c) {LightGBM dự đoán ln(giá/\mii)};
      \node[sbox,text width=5.4cm,below=of c] (d) {Thêm lần lượt từng nhóm thông tin (v1 đến v8), chỉ giữ nhóm làm mô hình tốt lên rõ ràng};
      \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d);
    \end{tikzpicture}
    \column{0.47\textwidth}
    \small\textbf{Cách đánh giá}\\[1mm]
    \begin{itemize}\setlength{\itemsep}{1.8mm}
      \item Mô hình phải dự đoán cho những đơn vị chưa có tin nào trong tập huấn luyện (xác thực chéo 5 fold).
      \item Tập kiểm tra cuối gồm 8.324 tin (16,2\%), được tách riêng từ đầu và chỉ chấm một lần.
      \item Chỉ số chính: R² và sai số phần trăm trung vị (MdAPE).
      \item Một nhóm thông tin chỉ được giữ khi khoảng tin cậy 95\% của mức tăng R² nằm hẳn trên 0.
    \end{itemize}
  \end{columns}
  \chan{TT4 mục 2.1.3; T4 mục 3.2; T2 mục 3.6}{}
\end{frame}""")
F.append(r"""\begin{frame}{Độ chính xác của mô hình ở Đà Nẵng, TP. HCM và Hà Nội}
  \centering
  \includegraphics[width=0.84\textwidth]{H1b_bac_thang_cot.png}\\[1mm]
  \begin{columns}[T]
    \column{0.50\textwidth}
    \scriptsize
    \begin{tabular}{@{}lccc@{}}
      \toprule
      Tập kiểm tra cuối & Đà Nẵng & TP. HCM & Hà Nội \\
      \midrule
      \RR & 0,898 & 0,849 & 0,828 \\
      Sai số \% trung vị (MdAPE) & 11,2\% & 14,9\% & 14,5\% \\
      Sai số trung vị (triệu đồng/\mii) & 8,9 & 17,5 & 33,4 \\
      \bottomrule
    \end{tabular}
    \column{0.46\textwidth}
    \scriptsize Ở Đà Nẵng, R² tăng từ 0,726 lên 0,865 khi xác thực chéo và đạt 0,898 trên tập kiểm tra cuối. Áp dụng cùng cách làm cho TP. HCM và Hà Nội, sai số phần trăm trung vị khoảng 15\%.
  \end{columns}
  \chan{T2 Bảng 11; T4 Bảng 25; TT4 Bảng 10; log\_cham}{}
\end{frame}""")
F.append(r"""\begin{frame}{Vị trí giải thích phần lớn chênh lệch giá}
  \begin{columns}[T]
    \column{0.55\textwidth}
    \includegraphics[width=\linewidth]{m5_phan_ra.png}\\[2mm]
    \includegraphics[width=0.92\linewidth]{m6_shapley.png}
    \column{0.43\textwidth}
    \footnotesize
    \begin{itemize}\setlength{\itemsep}{1.5mm}
      \item Sau khi trừ diện tích và loại hình, quận, phường và đơn vị giải thích khoảng 3/4 chênh lệch giá/\mii.
      \item Thêm thông tin vị trí làm R² tăng từ 0,445 (chỉ dùng thông số căn nhà) lên 0,835.
      \item Bốn nguồn thông tin vị trí phần lớn trùng nhau: mỗi nguồn đứng riêng đã đạt 88–98\% mức cải thiện của cả bốn. Ảnh vệ tinh không thêm gì khi mô hình đã có tọa độ và OSM.
      \item Ở khu vực ít tin rao, tọa độ và OSM quan trọng hơn hẳn: khi chỉ 2\% đơn vị có tin trong dữ liệu học, chúng tăng R² thêm 0,20, so với 0,046 khi đủ dữ liệu.
    \end{itemize}
  \end{columns}
  \chan{T2 mục 3.3.2; TT4 Bảng 3, Bảng 4; T3 Bảng 7–8}{}
\end{frame}""")
F.append(r"""\begin{frame}{Vị trí của từng căn trong cùng đơn vị: mặt tiền, kiệt và tọa độ}
  \begin{columns}[T]
    \column{0.38\textwidth}
    \small
    Sau khi đã có vị trí ở mức đơn vị, 84\% sai số của mô hình cuối là chênh lệch giữa các căn trong cùng một đơn vị. Một phần chênh lệch này đến từ vị trí cụ thể của từng căn.\\[3mm]
    Trong cùng một đơn vị, nhà trong kiệt có giá/\mii{} thấp hơn nhà mặt tiền khoảng \textbf{37\%}, sau khi đã tính đến diện tích, số tầng và các đặc điểm khác của căn nhà.
    \column{0.60\textwidth}
    \small\textbf{Bộ tin rao thứ hai (TP. HCM), có tọa độ từng tin}\\[1mm]
    \footnotesize
    \begin{tabular}{@{}p{0.66\linewidth}cc@{}}
      \toprule
      Mô hình & \RR{} & MdAPE \\
      \midrule
      Chỉ biết vị trí ở mức đơn vị (tọa độ hoán đổi giữa các tin cùng đơn vị) & 0,847 & 23,8\% \\
      Tọa độ đúng của từng tin & 0,865 & 23,2\% \\
      Thêm đặc trưng vị trí chi tiết (gần hẻm, cách đường lớn) & \textbf{0,879} & 21,7\% \\
      \bottomrule
    \end{tabular}\\[2mm]
    \scriptsize Đo trên tập kiểm tra riêng của bộ này. Biết tọa độ từng căn tăng R² thêm 0,018. Con số 37\% chỉ mang tính mô tả vì việc đọc kiệt/mặt tiền từ mô tả mới đúng 72–86\%.
  \end{columns}
  \chan{TT4 Bảng 5, Bảng 7, Bảng 8, mục 2.4.2}{}
\end{frame}""")
F.append(r"""\begin{frame}{Nội dung mô tả tin rao giúp tăng độ chính xác, đổi thuật toán thì không}
  \begin{columns}[T]
    \column{0.46\textwidth}
    \begin{tikzpicture}[node distance=2.4mm]
      \node[sbox,text width=4.6cm] (a) {Tiêu đề và mô tả, đã xóa mọi con số xuất hiện};
      \node[sbox,text width=4.6cm,below=of a] (b) {Biểu diễn bằng TF-IDF (khoảng 50.000 cụm từ)};
      \node[sbox,text width=4.6cm,below=of b] (c) {Hồi quy Ridge ước tính giá từ văn bản mô tả};
      \node[hbox,font=\scriptsize,text width=4.6cm,below=of c] (d) {Thêm cột giá ước tính từ mô tả vào LightGBM (phiên bản v8)};
      \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d);
    \end{tikzpicture}
    \column{0.52\textwidth}
    \scriptsize
    \begin{tabular}{@{}lccc@{}}
      \toprule
      R² tăng nhờ mô tả & Đà Nẵng & TP. HCM & Hà Nội \\
      \midrule
      Xác thực chéo & +0,018 & +0,041 & +0,063 \\
      Tập kiểm tra cuối & +0,019 & +0,043 & +0,062 \\
      \bottomrule
    \end{tabular}\\[2mm]
    \small
    \begin{itemize}\setlength{\itemsep}{1.5mm}
      \item Mức tăng gần như giống nhau ở xác thực chéo và tập kiểm tra cuối, ở cả ba thành phố.
      \item Đã kiểm tra mô hình không đọc được giá từ mô tả: bỏ các cụm từ có thể chứa giá, gán mô tả của tin khác, bỏ tin gần trùng.
      \item Đổi sang XGBoost, ghép nhiều mô hình, lọc bớt đặc trưng và thử thêm 50 ý tưởng khác đều không cải thiện rõ ràng.
    \end{itemize}
  \end{columns}
  \chan{TT4 Bảng 6, Bảng 10, mục 2.4; T4 Bảng 12, 14}{}
\end{frame}""")
F.append(r"""\begin{frame}{Hạn chế và hướng cải thiện}
  \begin{columns}[T]
    \column{0.56\textwidth}
    \small\textbf{Mô hình còn yếu ở đâu}
    \begin{itemize}\setlength{\itemsep}{1.8mm}
      \item \textbf{Căn hộ ở dự án mới.} Giá căn hộ phụ thuộc chủ yếu vào dự án (68–71\% chênh lệch giá nằm giữa các dự án hoặc đại đô thị). Với dự án chưa có tin rao, sai số tăng khoảng gấp đôi: chung cư Đà Nẵng từ 8,7\% lên 18,6\%.
      \item \textbf{Tin đăng ở các tháng sau.} Mô hình học trên tin đến 12/2025. Với tin tháng 1, 2, 3/2026, giá dự đoán thấp hơn giá rao 2,8\%, 3,4\% và 5,2\% (trung vị).
      \item \textbf{Dữ liệu là giá rao}, chưa phải giá giao dịch.
    \end{itemize}
    \column{0.40\textwidth}
    \begin{block}{Dùng được}
      \small Tham khảo nhanh mặt bằng giá/\mii, kèm khoảng giá. Chưa thay được thẩm định giá cho từng căn.
    \end{block}
    \begin{block}{Để cải thiện cần}
      \small
      \begin{enumerate}\setlength{\itemsep}{1mm}
        \item Giá giao dịch thật thay cho giá rao.
        \item Địa chỉ hoặc tọa độ từng căn.
        \item Huấn luyện lại mô hình định kỳ.
      \end{enumerate}
    \end{block}
  \end{columns}
  \chan{TT4 mục 2.5, 2.6, mục 4; T4 mục 7.4, 7.5}{}
\end{frame}""")
F.append(r"""\begin{frame}{Kết luận}
  \begin{enumerate}\setlength{\itemsep}{4mm}
    \item \textbf{Vị trí giải thích phần lớn chênh lệch giá/m²}. Các nguồn thông tin vị trí phần lớn trùng nhau; tọa độ và bản đồ có ích nhất ở nơi ít tin rao.
    \item \textbf{Vị trí cụ thể của từng căn trong đơn vị vẫn ảnh hưởng rõ đến giá}, ví dụ nhà trong kiệt rẻ hơn nhà mặt tiền khoảng 37\%. Muốn mô hình chính xác hơn nữa cần vị trí và đặc điểm của từng căn.
    \item \textbf{Mô hình cuối có sai số phần trăm trung vị (MdAPE) 11\%} trên dữ liệu chưa dùng để học, và kết quả ổn định ở cả ba thành phố lớn.
  \end{enumerate}
\end{frame}""")
F.append(r"""\begin{frame}
  \centering\vspace{1.6cm}
  {\huge\bfseries\color{structure.fg} Cảm ơn anh chị đã lắng nghe}
\end{frame}""")
out = "% Bản rút gọn 11 trang (dựng bằng lam_viec/tao_ban_ngan.py từ SLIDE_TONG_KET.tex). Biên dịch: xelatex SLIDE_TONG_KET_ngan.tex (2 lần).\n" + dau + "\\begin{document}\n\n" + "\n\n% ----------------------------------------------------------------\n".join(F) + "\n\n\\end{document}\n"
open("SLIDE_TONG_KET_ngan.tex", "w", encoding="utf-8", newline="").write(out.replace("\n", "\r\n"))
print("ok", out.count(r"\begin{frame}"))

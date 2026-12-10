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
      \node[sbox,text width=4.9cm] (a) {Làm sạch tin rao, bỏ tin đăng lại, xác định đơn vị của từng tin trên bản đồ};
      \node[sbox,text width=4.9cm,below=of a] (b) {Mô hình nền (v1): LightGBM dự đoán ln(giá/\mii) từ đặc trưng gốc (cột gốc của tin rao) và mức giá khu vực};
      \node[sbox,text width=4.9cm,below=of b] (c) {Thêm một nhóm đặc trưng: số tầng, độ rộng đường đọc từ mô tả; tọa độ; OSM; ảnh vệ tinh; nội dung mô tả};
      \node[sbox,text width=4.9cm,below=of c] (d) {Huấn luyện lại LightGBM, so R² với phiên bản trước. Giữ nhóm mới nếu R² tăng rõ};
      \node[hbox,font=\scriptsize,text width=4.9cm,below=of d] (e) {Phiên bản cuối (v8 ở Đà Nẵng)};
      \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d); \draw[arr] (d)--(e);
      \draw[arr] (d.east) -- ++(3mm,0) |- node[pos=0.25,right,font=\tiny,align=left]{lặp\\lại} (c.east);
    \end{tikzpicture}
    \column{0.47\textwidth}
    \small\textbf{Cách đánh giá}\\[1mm]
    \begin{itemize}\setlength{\itemsep}{1.8mm}
      \item Mô hình phải dự đoán cho những đơn vị chưa có tin nào trong tập huấn luyện (xác thực chéo 5 fold).
      \item Tập kiểm tra cuối gồm 8.324 tin (16,2\%), được tách riêng từ đầu và chỉ chấm một lần.
      \item Chỉ số chính: R² và sai số phần trăm trung vị (MdAPE).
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
      Giá rao trung vị (triệu đồng/\mii) & 84,0 & 129,6 & 250,0 \\
      \bottomrule
    \end{tabular}
    \column{0.46\textwidth}
    \scriptsize Ở Đà Nẵng, R² tăng từ 0,726 lên 0,865 khi xác thực chéo và đạt 0,898 trên tập kiểm tra cuối. Sai số trung vị khoảng 9 triệu đồng/\mii, trong khi giá rao trung vị là 84 triệu đồng/\mii.\\[1mm]
    Áp dụng cùng cách làm cho TP. HCM và Hà Nội, sai số phần trăm trung vị khoảng 15\%.
  \end{columns}
  \chan{T2 Bảng 11; T4 Bảng 25; TT4 Bảng 10; log\_cham}{}
\end{frame}""")
F.append(r"""\begin{frame}{Vị trí giải thích phần lớn chênh lệch giá}
  \begin{columns}[T]
    \column{0.46\textwidth}
    \includegraphics[width=\linewidth]{m5_phan_ra.png}\\[2mm]
    \includegraphics[width=0.92\linewidth]{m6_shapley.png}
    \column{0.52\textwidth}
    \footnotesize
    \begin{itemize}\setlength{\itemsep}{0.5mm}
      \item Hình trên: hồi quy tuyến tính ln(giá/\mii) theo diện tích và loại hình, rồi lần lượt thêm quận, phường, đơn vị; mỗi phần là R² tăng thêm. Cộng lại, ba cấp vị trí giải thích khoảng 3/4 chênh lệch giá/\mii{} còn lại sau diện tích và loại hình.
      \item Với LightGBM, thêm thông tin vị trí làm R² tăng từ 0,445 (chỉ có đặc trưng gốc của căn nhà) lên 0,835.
      \item Hình dưới: chia mức tăng này cho bốn nguồn vị trí bằng giá trị Shapley. Các nguồn được chia gần đều vì phần lớn trùng nhau: mỗi nguồn đứng riêng đạt 88–98\% mức cải thiện của cả bốn.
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
    \footnotesize\textbf{Nhà trong kiệt so với nhà mặt tiền cùng đơn vị (Đà Nẵng)}\\[1mm]
    \scriptsize
    \begin{tabular}{@{}lcc@{}}
      \toprule
       & Đất & Nhà \\
      \midrule
      Số đơn vị dùng để so & 206 & 238 \\
      Chênh lệch giá/\mii & $-$\textbf{36,9\%} & $-$\textbf{37,3\%} \\
      \bottomrule
    \end{tabular}\\[1.5mm]
    Đã tính đến diện tích, số tầng và các đặc điểm khác của căn nhà. Đây là số mô tả, vì việc đọc kiệt/mặt tiền từ mô tả mới đúng 72–86\%.
    \column{0.60\textwidth}
    \small\textbf{Bộ tin rao thứ hai (TP. HCM), có tọa độ từng tin}\\[1mm]
    \footnotesize
    \begin{tabular}{@{}p{0.66\linewidth}cc@{}}
      \toprule
      Mô hình & \RR{} & MdAPE \\
      \midrule
      Chỉ biết vị trí ở mức đơn vị & 0,847 & 23,8\% \\
      Tọa độ đúng của từng tin & 0,865 & 23,2\% \\
      Thêm đặc trưng vị trí chi tiết (gần hẻm, cách đường lớn) & \textbf{0,879} & 21,7\% \\
      \bottomrule
    \end{tabular}\\[2mm]
    \scriptsize Đo trên tập kiểm tra riêng của bộ dữ liệu này (1.920 tin).
  \end{columns}
  \chan{TT4 Bảng 5, Bảng 7, Bảng 8, mục 2.4.2}{}
\end{frame}""")
F.append(r"""\begin{frame}{Chỉ nội dung mô tả tin rao còn giúp tăng độ chính xác}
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
      R² & Đà Nẵng & TP. HCM & Hà Nội \\
      \midrule
      \multicolumn{4}{@{}l}{\textit{Xác thực chéo}} \\
      \quad Trước & 0,847 & 0,800 & 0,751 \\
      \quad Sau & \textbf{0,865} & \textbf{0,841} & \textbf{0,814} \\
      \quad Mức tăng & +0,018 & +0,041 & +0,063 \\
      \multicolumn{4}{@{}l}{\textit{Tập kiểm tra cuối}} \\
      \quad Trước & 0,880 & 0,806 & 0,766 \\
      \quad Sau & \textbf{0,898} & \textbf{0,849} & \textbf{0,828} \\
      \quad Mức tăng & +0,019 & +0,043 & +0,062 \\
      \bottomrule
    \end{tabular}\\[0.5mm]
    {\scriptsize Trước/sau khi thêm giá ước tính từ mô tả.}\\[2mm]
  \end{columns}
  \vspace{2mm}
  \footnotesize
  \begin{itemize}\setlength{\itemsep}{1mm}
      \item Mức tăng gần như giống nhau ở xác thực chéo và tập kiểm tra cuối, ở cả ba thành phố.
      \item Đã kiểm tra mô hình không đọc được giá từ mô tả: bỏ các cụm từ có thể chứa giá, gán mô tả của tin khác, bỏ tin gần trùng.
      \item Đổi sang XGBoost, ghép nhiều mô hình, lọc bớt đặc trưng và thử thêm 50 ý tưởng khác đều không cải thiện rõ ràng.
  \end{itemize}
  \chan{TT4 Bảng 6, Bảng 10, mục 2.4; T4 Bảng 12, 14}{}
\end{frame}""")
F.append(r"""\begin{frame}{Hạn chế và hướng cải thiện}
  \begin{columns}[T]
    \column{0.56\textwidth}
    \small\textbf{Mô hình còn yếu ở đâu}
    \begin{itemize}\setlength{\itemsep}{1.8mm}
      \item \textbf{Căn hộ ở dự án mới.} Giá căn hộ phụ thuộc chủ yếu vào dự án (68–71\% chênh lệch giá nằm giữa các dự án hoặc đại đô thị). Với dự án chưa có tin rao, sai số tăng khoảng gấp đôi: chung cư Đà Nẵng từ 8,7\% lên 18,6\%.
      \item \textbf{Tin đăng ở các tháng sau.} Thử cho mô hình học trên tin đến 12/2025 rồi dự đoán tin tháng 1, 2, 3/2026: giá dự đoán thấp hơn giá rao 2,8\%, 3,4\% và 5,2\% (trung vị).
      \item \textbf{Dữ liệu là giá rao}, chưa phải giá giao dịch.
    \end{itemize}
    \vspace{1mm}\scriptsize Dự án: tòa hoặc cụm chung cư mang cùng tên. Đại đô thị: khu đô thị lớn của chủ đầu tư V, gồm nhiều phân khu.
    \column{0.40\textwidth}
    \begin{block}{Có thể dùng để}
      \small Tham khảo nhanh mặt bằng giá/\mii{} của một khu vực, kèm khoảng giá. Chưa thay được thẩm định giá cho từng căn.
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
  \small
  \begin{enumerate}\setlength{\itemsep}{3mm}
    \item \textbf{Vị trí giải thích phần lớn chênh lệch giá/\mii.} Sau khi trừ diện tích và loại hình thì quận, phường và đơn vị giải thích khoảng 3/4 chênh lệch còn lại. Các nguồn thông tin vị trí phần lớn trùng nhau; tọa độ và OSM có ích nhất ở nơi ít tin rao.
    \item \textbf{Vị trí cụ thể của từng căn trong đơn vị vẫn ảnh hưởng rõ đến giá.} Nhà trong kiệt rẻ hơn nhà mặt tiền cùng đơn vị khoảng 37\%. Trên bộ dữ liệu thứ hai có tọa độ từng tin, biết tọa độ và vị trí chi tiết của từng căn làm R² tăng từ 0,847 lên 0,879. Muốn mô hình chính xác hơn nữa cần vị trí của từng căn.
    \item \textbf{Nội dung mô tả tin rao giúp tăng độ chính xác}: R² tăng 0,02--0,06 ở cả ba thành phố, và mức tăng lặp lại trên tập kiểm tra cuối. Đổi mô hình (XGBoost, ghép nhiều mô hình) hay thêm các đặc trưng khác đều không cải thiện thêm.
    \item \textbf{Sai số của mô hình cuối.} Ở Đà Nẵng, sai số trung vị trên tập kiểm tra cuối là 8,9 triệu đồng/\mii{} (11,2\%), với giá rao trung vị 84 triệu đồng/\mii. Ở TP. HCM và Hà Nội, sai số phần trăm trung vị khoảng 15\%.
  \end{enumerate}
\end{frame}""")
F.append(r"""\begin{frame}
  \centering\vspace{1.6cm}
  {\huge\bfseries\color{structure.fg} Cảm ơn anh chị đã lắng nghe}
\end{frame}""")
out = "% Bản rút gọn 11 trang (dựng bằng lam_viec/tao_ban_ngan.py từ SLIDE_TONG_KET.tex). Biên dịch: xelatex SLIDE_TONG_KET_ngan.tex (2 lần).\n" + dau + "\\begin{document}\n\n" + "\n\n% ----------------------------------------------------------------\n".join(F) + "\n\n\\end{document}\n"
open("SLIDE_TONG_KET_ngan.tex", "w", encoding="utf-8", newline="").write(out.replace("\n", "\r\n"))
print("ok", out.count(r"\begin{frame}"))

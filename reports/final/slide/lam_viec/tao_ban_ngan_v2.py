# Dựng SLIDE_TONG_KET_ngan_v2.tex (bản ngắn thiết kế lại, 15 trang) từ phần đầu của SLIDE_TONG_KET.tex.
# Chạy từ thư mục slide: python3 lam_viec/tao_ban_ngan_v2.py ; rồi xelatex SLIDE_TONG_KET_ngan_v2.tex (2 lần).
# Tin rao ví dụ: id r5544 (lấy từ results/w4/do_abc/kiem_tay_30.csv, phần CV); cột gốc đọc từ data/raw/danang_raw.parquet,
# số tầng đọc từ mô tả theo data/interim/tab_features_p1.parquet; câu đã che số chạy bằng hàm che của src/w4/w4_2b_che.py.
import re
s = open("SLIDE_TONG_KET.tex", encoding="utf-8", newline="").read().replace("\r\n", "\n")
dau = s[s.index(r"\documentclass"):s.index(r"\begin{document}")]
dau = re.sub(r"\\ifdefined\\CHINH.*?\\fi\n", "", dau, flags=re.S)
dau += "\\renewcommand{\\nut}[1]{}\n"
dau += "\\graphicspath{{hinh/}{../../../figures/bao_cao_w4/tom_tat_30-11h/}{../../w4/nguon/figs/}}\n"
dau += "\\colorlet{cam}{orange!85!black}\n\\newcommand{\\doc}[1]{\\textcolor{cam}{\\textbf{#1}}}\n\\newcommand{\\trong}[1]{\\textcolor{red!65!black}{#1}}\n"
def khung(nhan):
    i = s.index(r"\begin{frame}[label=%s]" % nhan); j = s.index(r"\end{frame}", i) + len(r"\end{frame}")
    return re.sub(r"\n  \\note\{.*?\n  \}\n", "\n", s[i:j], flags=re.S)
F = []
F.append(r"""\begin{frame}
  \titlepage
\end{frame}""")

# ---------- 2. Bài toán, kèm một tin rao thật
F.append(r"""\begin{frame}{Bài toán: hai câu hỏi}
  \centering
  \begin{tikzpicture}
    \node[hbox,text width=0.43\textwidth] (q1) at (-3.6,2.95) {\textbf{1.} Vị trí ảnh hưởng đến giá ra sao?};
    \node[hbox,text width=0.43\textwidth] (q2) at (3.6,2.95) {\textbf{2.} Mô hình đoán giá/\mii{} chính xác đến đâu, nhờ yếu tố gì?};
    \node[box,text width=4.55cm,align=left,font=\tiny,anchor=west] (tin) at (-6.45,-0.05) {\textbf{\scriptsize Một tin rao trong dữ liệu}\\[0.8mm]
      Nhà · 53,3 \mii{} · 3,93 tỷ đồng · đăng 6/2025\\
      Phan Kế Bính, P. Thuận Phước, Q. Hải Châu\\
      Mặt tiền 5 m · 3 phòng ngủ · 2 WC · hướng Đông\\
      Số tầng: \trong{trống} · Độ rộng đường: \trong{trống}\\
      Tọa độ: \trong{không có}\\[0.8mm]
      \textit{Mô tả:} Nhà \doc{2 tầng} \doc{kiệt} … Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng. Khu an ninh dân trí cao, kiệt thoáng mát. DT: 53.3m2, ngang 4.8m. Công năng: PK, bếp, 3 PN, 2 WC, phòng thờ… Giá: 3 tỷ 930 tr…};
    \node[box,text width=3.75cm,font=\scriptsize] (nha) at (0.8,1.55) {\textbf{Căn nhà}: các cột của tin, thêm phần đọc từ mô tả: \doc{số tầng = 2, trong kiệt}};
    \node[hbox,text width=3.75cm,font=\scriptsize] (vt) at (0.8,-0.05) {\textbf{Vị trí} của đơn vị \textit{Phan Kế Bính, Thuận Phước}: mức giá khu vực, tọa độ, OSM, ảnh vệ tinh};
    \node[box,text width=3.75cm,font=\scriptsize] (vb) at (0.8,-1.65) {\textbf{Nội dung mô tả}: tiêu đề và mô tả, đã che số};
    \node[box,text width=2.1cm] (y) at (5.15,-0.05) {LightGBM\\[0.5mm]\textbf{ln(giá/\mii)}\\[0.5mm]\tiny tin này: 73,7 triệu đồng/\mii};
    \draw[arr] (tin.east) -- (nha.west); \draw[arr] (tin.east) -- (vt.west); \draw[arr] (tin.east) -- (vb.west);
    \draw[arr] (nha.east) -- (y.west); \draw[arr] (vt.east) -- (y.west); \draw[arr] (vb.east) -- (y.west);
    \node[lbl,text width=12.4cm] at (0,-2.75) {Đơn vị = \textbf{một tên đường trong một phường}.
      Đề tài dựa trên nghiên cứu của Law và cộng sự (2019) về giá nhà ở London, với điều chỉnh: không dùng ảnh mặt đường, vẫn dùng ảnh vệ tinh, bổ sung dữ liệu OpenStreetMap và nội dung mô tả của tin rao.};
  \end{tikzpicture}
  \chan{T2 mục 3.3, 3.5.3; tin rao r5544}{}
\end{frame}""")

# ---------- 3. Dữ liệu (giữ nguyên M3)
F.append(khung("M3"))

# ---------- 4. Phương pháp và cách đánh giá
F.append(r"""\begin{frame}{Phương pháp và cách đánh giá}
  \begin{columns}[T]
    \column{0.50\textwidth}
    \begin{tikzpicture}[node distance=2.4mm]
      \node[sbox,text width=4.9cm] (a) {Làm sạch tin rao, bỏ tin đăng lại, xác định đơn vị của từng tin trên bản đồ};
      \node[sbox,text width=4.9cm,below=of a] (b) {Mô hình nền (v1): LightGBM với các cột của tin rao, tháng đăng và mức giá của quận, phường (target encoding)};
      \node[sbox,text width=4.9cm,below=of b] (c) {Thêm một nhóm đặc trưng: thông tin đọc từ mô tả, tọa độ, OSM, ảnh vệ tinh, nội dung mô tả};
      \node[sbox,text width=4.9cm,below=of c] (d) {Huấn luyện lại LightGBM, so R² với phiên bản trước. Giữ nhóm mới nếu R² tăng rõ};
      \node[hbox,font=\scriptsize,text width=4.9cm,below=of d] (e) {Phiên bản cuối (v8 ở Đà Nẵng)};
      \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d); \draw[arr] (d)--(e);
      \draw[arr] (d.east) -- ++(3mm,0) |- node[pos=0.25,right,font=\tiny,align=left]{lặp\\lại} (c.east);
    \end{tikzpicture}
    \column{0.47\textwidth}
    \footnotesize\textbf{Chia dữ liệu (nhà đất Đà Nẵng)}\\[2mm]
    \begin{tikzpicture}[f/.style={draw=white,line width=0.8pt,minimum height=0.62cm,minimum width=0.78cm,font=\tiny,align=center,inner sep=0pt}]
      \foreach \i in {1,2,4,5} \node[f,fill=structure.fg!22] at (0.78*\i-0.78,0) {F\i\\học};
      \node[f,fill=cam!45] at (0.78*2,0) {F3\\kiểm tra};
      \node[f,fill=black!25,minimum width=1.25cm] at (4.55,0) {Tập kiểm\\tra cuối};
      \draw[decorate,decoration={brace,amplitude=3pt}] (-0.39,0.4) -- (3.51,0.4) node[midway,above=2pt,font=\tiny] {Xác thực chéo: 43.187 tin};
      \draw[decorate,decoration={brace,amplitude=3pt}] (3.93,0.4) -- (5.17,0.4) node[midway,above=2pt,font=\tiny] {8.324 tin};
    \end{tikzpicture}\\[2mm]
    \scriptsize
    \begin{itemize}\setlength{\itemsep}{1.2mm}
      \item GroupKFold theo đơn vị: tin của cùng một đơn vị nằm chung một fold, nên đơn vị ở fold kiểm tra không có tin nào trong dữ liệu học.
      \item Tập kiểm tra cuối được tách từ đầu, chỉ chấm một lần sau khi đã chốt mô hình.
      \item Chỉ số: R², MdAPE.
    \end{itemize}
  \end{columns}
  \chan{TT4 mục 2.1.3; T4 mục 3.2; T2 mục 3.6}{}
\end{frame}""")

# ---------- 5. Bậc thang mô hình
F.append(r"""\begin{frame}{Độ chính xác qua các phiên bản mô hình (nhà đất Đà Nẵng)}
  \centering\footnotesize
  \begin{tabular}{@{}llccc@{}}
    \toprule
    & Thêm vào & R² & Mức tăng R² & MdAPE \\
    \midrule
    v0 & Hồi quy tuyến tính: ln diện tích, loại hình & 0,052 & & 41,4\% \\
    v1 & LightGBM: các cột của tin rao, tháng đăng, mức giá quận và phường & 0,726 & +0,674 & 20,6\% \\
    v2 & + thông tin đọc từ mô tả (regex) & 0,791 & +0,065 & 17,2\% \\
    v3 & + tọa độ đơn vị & 0,823 & +0,032 & 14,9\% \\
    v4 & + 53 cột OSM & 0,836 & +0,012 & 14,0\% \\
    \textcolor{black!45}{v5} & \textcolor{black!45}{+ 55 cột ảnh vệ tinh (không giữ)} & \textcolor{black!45}{0,835} & \textcolor{black!45}{$-$0,001} & \textcolor{black!45}{13,9\%} \\
    v6 & v4 + tinh chỉnh tham số & 0,841 & +0,005 & 13,4\% \\
    v7 & + vector câu của mô tả (32 chiều) & 0,847 & +0,006 & 13,5\% \\
    \textbf{v8} & \textbf{+ giá ước tính từ mô tả (Ridge trên TF-IDF)} & \textbf{0,865} & \textbf{+0,018} & \textbf{12,8\%} \\
    \bottomrule
  \end{tabular}\\[2mm]
  \raggedright\scriptsize Xác thực chéo GroupKFold theo đơn vị.
  \chan{Báo cáo tổng kết Bảng 3; T2 Bảng 11; T4 Bảng 12}{}
\end{frame}""")

# ---------- 6. Ba thành phố, tập kiểm tra cuối
F.append(r"""\begin{frame}{Kết quả trên tập kiểm tra cuối và ở TP. HCM, Hà Nội}
  \centering
  \includegraphics[width=0.76\textwidth]{H1b_bac_thang_cot.png}\\[1mm]
  \footnotesize
  \begin{tabular}{@{}lccc@{}}
    \toprule
    Mô hình cuối & Đà Nẵng & TP. HCM & Hà Nội \\
    \midrule
    R² xác thực chéo & 0,865 & 0,841 & 0,814 \\
    R² tập kiểm tra cuối & \textbf{0,898} & \textbf{0,849} & \textbf{0,828} \\
    MdAPE tập kiểm tra cuối & \textbf{11,2\%} & \textbf{14,9\%} & \textbf{14,5\%} \\
    MdAE tập kiểm tra cuối (triệu đồng/\mii) & 8,9 & 17,5 & 33,4 \\
    Giá rao trung vị, tập kiểm tra cuối (triệu đồng/\mii) & 84,0 & 129,6 & 250,0 \\
    \bottomrule
  \end{tabular}
  \chan{T4 Bảng 25, Bảng 27; TT4 Bảng 1, Bảng 10}{}
\end{frame}""")

# ---------- 7. Vị trí quan trọng nhất
def thanh(nhan, v, y, mau, chu):
    return (r"\fill[%s] (0,%.2f) rectangle (%.3f,%.2f); \node[anchor=east,font=\scriptsize] at (-0.1,%.2f) {%s}; "
            r"\node[anchor=west,font=\scriptsize] at (%.3f,%.2f) {%s};" % (mau, y - 0.22, 5.2 * v, y + 0.22, y, nhan, 5.2 * v + 0.08, y, chu))
ols = [("Diện tích, loại hình", 0.0629, "0,063", "black!30"), ("+ quận", 0.4581, "0,458", "structure.fg!45"),
       ("+ phường", 0.6420, "0,642", "structure.fg!70"), ("+ đơn vị", 0.7750, "0,775", "structure.fg")]
gbm = [("Không có thông tin vị trí", 0.445, "0,445", "black!30"), ("+ bốn nguồn vị trí", 0.830, "0,830", "structure.fg")]
t1 = "\n      ".join(thanh(n, v, -0.65 * k, m, c) for k, (n, v, c, m) in enumerate(ols))
t2 = "\n      ".join(thanh(n, v, -0.65 * k, m, c) for k, (n, v, c, m) in enumerate(gbm))
F.append(r"""\begin{frame}{Vị trí là nhóm thông tin quan trọng nhất}
  \footnotesize\textbf{Hồi quy tuyến tính ln(giá/\mii), thêm dần biến giả vị trí} \hfill {\scriptsize R² hiệu chỉnh}\\[2mm]
  \hspace*{3.1cm}\begin{tikzpicture}
      %s
      \draw[black!60] (0,0.35) -- (0,-2.33);
    \end{tikzpicture}\\[5mm]
  \footnotesize\textbf{LightGBM, xác thực chéo} \hfill {\scriptsize R²}\\[2mm]
  \hspace*{3.1cm}\begin{tikzpicture}
      %s
      \draw[black!60] (0,0.35) -- (0,-1.03);
    \end{tikzpicture}
  \chan{T2 mục 3.3.2; TT4 Bảng 3}{}
\end{frame}""" % (t1, t2))

# ---------- 8. Bốn nguồn trùng nhau, Shapley
F.append(r"""\begin{frame}{Các nguồn thông tin vị trí phần lớn trùng nhau}
  \begin{columns}[T]
    \column{0.61\textwidth}
    \scriptsize
    \begin{tabular}{@{}lccc@{}}
      \toprule
      & R² tăng khi chỉ & \multicolumn{2}{c}{Phần chia Shapley, fold theo} \\
      \cmidrule(l){3-4}
      Nguồn vị trí & thêm nguồn đó & đơn vị & phường \\
      \midrule
      Mức giá khu vực & +0,342 & 23\% & $-$1\% \\
      Tọa độ & +0,376 & 25\% & 31\% \\
      OSM & +0,380 & 27\% & \textbf{43\%} \\
      Ảnh vệ tinh & +0,371 & 25\% & 27\% \\
      \midrule
      Cả bốn nguồn & \textbf{+0,385} & 100\% & 100\% \\
      \bottomrule
    \end{tabular}\\[1.5mm]
    \scriptsize So với LightGBM không có thông tin vị trí (R² 0,445), xác thực chéo.
    \column{0.36\textwidth}
    \begin{block}{Ví dụ chia Shapley}
      \scriptsize R² tăng +0,342 (chỉ mức giá), +0,376 (chỉ tọa độ), +0,375 (cả hai).\\[1.5mm]
      \begin{tabular}{@{}lcc@{}}
        Thêm trước & Mức giá & Tọa độ \\
        \midrule
        Mức giá & +0,342 & +0,033 \\
        Tọa độ & $-$0,001 & +0,376 \\
        \midrule
        \textbf{Trung bình} & \textbf{0,171} & \textbf{0,204} \\
      \end{tabular}\\[1.5mm]
      Bốn nguồn: trung bình trên 24 thứ tự, tính từ R² của 16 tổ hợp.
    \end{block}
  \end{columns}
  \chan{TT4 Bảng 3, mục 2.2.1}{}
\end{frame}""")

# ---------- 9. Dữ liệu thưa
F.append(r"""\begin{frame}{Tọa độ và bản đồ tiện ích có ích nhất ở khu vực ít tin rao}
  \centering
  \includegraphics[width=0.78\textwidth]{m7_do_thua.png}\\[1mm]
  \raggedright\scriptsize Giảm dần số đơn vị có tin trong dữ liệu học, giữ nguyên tập cần dự đoán.
  \chan{TT4 Bảng 4; T3 Bảng 7–8}{}
\end{frame}""")

# ---------- 10. Vị trí trong đơn vị
F.append(r"""\begin{frame}{Vị trí cụ thể của từng căn ảnh hưởng rõ đến giá}
  \begin{columns}[T]
    \column{0.47\textwidth}
    \footnotesize\textbf{Nhà trong kiệt so với nhà mặt tiền (Đà Nẵng)}\\[2mm]
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}p{0.52\linewidth}cc@{}}
      \toprule
      & Đất & Nhà \\
      \midrule
      Số đơn vị có cả tin kiệt và mặt tiền & 206 & 238 \\
      $e^{\beta}-1$ & \textbf{$-$36,9\%} & \textbf{$-$37,3\%} \\
      \bottomrule
    \end{tabular*}\\[1.5mm]
    \scriptsize $\ln(\text{giá}/\text{m}^2) = \alpha_{\text{đơn vị}} + \beta\cdot\text{kiệt} + \gamma^{\top}X + \varepsilon$\\[1mm]
    \tiny X: diện tích, số tầng và các đặc trưng khác của căn nhà. Nhãn kiệt/mặt tiền đọc từ mô tả, đúng 72–86\%.
    \column{0.49\textwidth}
    \footnotesize\textbf{Bộ tin rao thứ hai (TP. HCM), có tọa độ từng tin}\\[2mm]
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}p{0.62\linewidth}cc@{}}
      \toprule
      Mô hình & R² & MdAPE \\
      \midrule
      Chỉ biết vị trí ở mức đơn vị & 0,847 & 23,8\% \\
      Tọa độ đúng của từng tin & 0,865 & 23,2\% \\
      \textbf{Thêm đặc trưng vị trí chi tiết (gần hẻm, cách đường lớn)} & \textbf{0,879} & \textbf{21,7\%} \\
      \bottomrule
    \end{tabular*}\\[1.5mm]
    \tiny Tập kiểm tra riêng của bộ này, 1.920 tin.
  \end{columns}
  \chan{TT4 Bảng 5, Bảng 7, Bảng 8, mục 2.4.2}{}
\end{frame}""")

# ---------- 11. Nội dung mô tả
F.append(r"""\begin{frame}{Nội dung mô tả tin rao giúp tăng độ chính xác}
  \begin{columns}[T]
    \column{0.46\textwidth}
    \begin{tikzpicture}[node distance=2.2mm]
      \node[sbox,text width=4.6cm] (a) {Tiêu đề và mô tả, che mọi con số};
      \node[sbox,text width=4.6cm,below=of a] (b) {TF-IDF (khoảng 50.000 cụm từ)};
      \node[sbox,text width=4.6cm,below=of b] (c) {Ridge dự đoán ln(giá/\mii), out-of-fold};
      \node[hbox,font=\scriptsize,text width=4.6cm,below=of c] (d) {Thêm cột giá ước tính từ mô tả vào LightGBM (v8)};
      \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d);
    \end{tikzpicture}\\[2mm]
    \fcolorbox{black!40}{black!3}{\parbox{0.94\linewidth}{\scriptsize\textbf{Ví dụ che số}\\[0.5mm]
    Nhà 2 tầng kiệt … DT: 53.3m2, ngang 4.8m … Giá: 3 tỷ 930 tr\\
    → Nhà \textless số\textgreater{} tầng kiệt \textless số\textgreater{} … DT: \textless số\textgreater{} ngang \textless số\textgreater{} … Giá: \textless số\textgreater{} \textless đv\textgreater{} \textless số\textgreater{} \textless đv\textgreater}}
    \column{0.52\textwidth}
    \footnotesize
    \begin{tabular}{@{}lccc@{}}
      \toprule
      R² & Đà Nẵng & TP. HCM & Hà Nội \\
      \midrule
      \multicolumn{4}{@{}l}{\textit{Xác thực chéo}} \\
      \quad Trước & 0,847 & 0,800 & 0,751 \\
      \quad Sau & \textbf{0,865} & \textbf{0,841} & \textbf{0,814} \\
      \multicolumn{4}{@{}l}{\textit{Tập kiểm tra cuối}} \\
      \quad Trước & 0,880 & 0,806 & 0,766 \\
      \quad Sau & \textbf{0,898} & \textbf{0,849} & \textbf{0,828} \\
      \bottomrule
    \end{tabular}\\[1mm]
    \scriptsize Trước/sau khi thêm giá ước tính từ mô tả.\\[3mm]
    \footnotesize Kiểm tra rò rỉ: gán cho mỗi tin mô tả của một tin khác thì R² chỉ tăng +0,0004.
  \end{columns}
  \chan{TT4 Bảng 6, Bảng 10, mục 2.4; T4 Bảng 12, 14, mục 5.4}{}
\end{frame}""")

# ---------- 12. Các thay đổi khác
F.append(r"""\begin{frame}{Từ v6, chỉ các bước dùng nội dung mô tả được giữ}
  \centering\vspace*{4mm}
  \includegraphics[width=\textwidth]{m12_phep_thu.png}
  \chan{T4 mục 5, Phụ lục B}{}
\end{frame}""")

# ---------- 13. Căn hộ
F.append(r"""\begin{frame}{Căn hộ: giá phụ thuộc chủ yếu vào dự án}
  \begin{columns}[T]
    \column{0.55\textwidth}
    \centering\includegraphics[height=0.76\textheight]{H7_cc_gia_theo_du_an.png}
    \column{0.42\textwidth}
    \vspace{12mm}
    \footnotesize\textbf{Chung cư Đà Nẵng, mô hình c3}\\[2mm]
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lcc@{}}
      \toprule
      & Dự án đã có tin & Dự án mới \\
      \midrule
      R² & 0,683 & 0,198 \\
      MdAPE & 8,7\% & \textbf{18,6\%} \\
      \bottomrule
    \end{tabular*}\\[2mm]
    \scriptsize Dự án mới: dự án chưa có tin nào trong dữ liệu học (GroupKFold theo dự án).
  \end{columns}
  \chan{T4 mục 6.4, Hình 9, Bảng 13}{}
\end{frame}""")

# ---------- 13b. Tin các tháng sau
F.append(r"""\begin{frame}{Với tin đăng ở các tháng sau, mô hình đoán thấp dần}
  \centering\vspace*{2mm}
  \includegraphics[width=0.82\textwidth]{H5b_tin_tuong_lai.png}
  \chan{T4 mục 7.5; TT4 mục 2.6}{}
\end{frame}""")

# ---------- 14. Kết luận
F.append(r"""\begin{frame}{Kết luận}
  \small
  \begin{enumerate}\setlength{\itemsep}{2.5mm}
    \item \textbf{Vị trí là nhóm thông tin quan trọng nhất.} Với LightGBM, R² tăng từ 0,445 lên 0,830 khi thêm thông tin vị trí. Các nguồn vị trí phần lớn trùng nhau; tọa độ và OSM có ích nhất ở khu vực ít tin rao.
    \item \textbf{Vị trí cụ thể của từng căn trong đơn vị vẫn ảnh hưởng rõ đến giá.} Nhà trong kiệt có giá/\mii{} thấp hơn nhà mặt tiền cùng đơn vị khoảng 37\%. Trên bộ dữ liệu thứ hai, biết tọa độ và vị trí chi tiết của từng căn làm R² tăng từ 0,847 lên 0,879.
    \item \textbf{Nội dung mô tả tin rao giúp tăng độ chính xác}: R² tăng 0,02–0,06 ở cả ba thành phố. Đổi sang XGBoost, ghép nhiều mô hình hay lọc bớt đặc trưng đều không cải thiện thêm.
    \item \textbf{Mô hình cuối ở Đà Nẵng} có MdAPE 11,2\% và MdAE 8,9 triệu đồng/\mii{} trên tập kiểm tra cuối, với giá rao trung vị 84 triệu đồng/\mii. Ở TP. HCM và Hà Nội, MdAPE khoảng 15\%.
  \end{enumerate}
  \vspace{2mm}
  \textbf{Để cải thiện cần:} giá giao dịch thật thay cho giá rao, địa chỉ hoặc tọa độ từng căn, và huấn luyện lại mô hình định kỳ.
\end{frame}""")
F.append(r"""\begin{frame}
  \centering\vspace{1.6cm}
  {\huge\bfseries\color{structure.fg} Cảm ơn anh chị đã lắng nghe}
\end{frame}""")
out = "% Bản ngắn thiết kế lại (dựng bằng lam_viec/tao_ban_ngan_v2.py). Biên dịch: xelatex SLIDE_TONG_KET_ngan_v2.tex (2 lần).\n" + dau + "\\begin{document}\n\n" + "\n\n% ----------------------------------------------------------------\n".join(F) + "\n\n\\end{document}\n"
open("SLIDE_TONG_KET_ngan_v2.tex", "w", encoding="utf-8", newline="").write(out.replace("\n", "\r\n"))
print("ok", out.count(r"\begin{frame}"))

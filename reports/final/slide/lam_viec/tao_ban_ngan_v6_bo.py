# Dựng SLIDE_TONG_KET_ngan_v6.tex (từ v5: cắt chữ, rút gọn sơ đồ, hình, bảng). Bản ngắn theo khung chốt 03/12.
# Chạy từ thư mục slide: python3 lam_viec/ve_hinh_ngan.py ; python3 lam_viec/tao_ban_ngan_v3.py ; xelatex SLIDE_TONG_KET_ngan_v3.tex (2 lần).
# Tin rao ví dụ: r5544 (results/w4/do_abc/kiem_tay_30.csv, phần CV); cột gốc từ data/raw/danang_raw.parquet; số tầng đọc từ mô tả
# theo data/interim/tab_features_p1.parquet; câu đã che số chạy bằng hàm che của src/w4/w4_2b_che.py.
import re
s = open("SLIDE_TONG_KET.tex", encoding="utf-8", newline="").read().replace("\r\n", "\n")
dau = s[s.index(r"\documentclass"):s.index(r"\begin{document}")]
dau = re.sub(r"\\ifdefined\\CHINH.*?\\fi\n", "", dau, flags=re.S)
dau += r"""\renewcommand{\nut}[1]{}
\graphicspath{{hinh/}{../../../figures/bao_cao_w4/tom_tat_30-11h/}{../../w4/nguon/figs/}}
\colorlet{cam}{orange!85!black}
\newcommand{\doc}[1]{\textcolor{cam}{\textbf{#1}}}
\newcommand{\trong}[1]{\textcolor{red!65!black}{#1}}
\newcommand{\so}{\textless số\textgreater}
\newcommand{\dv}{\textless đv\textgreater}
\AtBeginSection[]{}
\newcommand{\sangpl}[2]{\hyperlink{#1}{\beamerbutton{→ #2}}}
\newcommand{\vechinh}[2]{\hyperlink{#1}{\beamerreturnbutton{#2}}}
% Thanh tiêu đề: tên phần nhỏ ở trên, tiêu đề slide ở dưới
\setbeamertemplate{frametitle}{%
  \nointerlineskip
  \begin{beamercolorbox}[wd=\paperwidth,sep=0.16cm,leftskip=0.12cm,rightskip=0.12cm]{frametitle}%
    \ifnum\value{section}>0{\fontsize{6.5}{7}\selectfont\color{white!78!structure.fg}\Roman{section}. \insertsection}\\[-0.2ex]\fi
    \usebeamerfont{frametitle}\insertframetitle
  \end{beamercolorbox}}
"""
F = []
F.append(r"""\begin{frame}
  \titlepage
\end{frame}""")
F.append(r"""\begin{frame}{Nội dung}
  \vspace{4mm}
  \tableofcontents
\end{frame}""")

# ===================== I
F.append(r"""\section{Bài toán và dữ liệu}
\begin{frame}{Bài toán}
  \centering
  \begin{tikzpicture}
    \node[hbox,text width=0.40\textwidth,font=\small] (q1) at (-3.6,2.7) {\textbf{1.} Vị trí ảnh hưởng đến giá ra sao?};
    \node[hbox,text width=0.40\textwidth,font=\small] (q2) at (3.6,2.7) {\textbf{2.} Ngoài vị trí, thông tin nào trong tin rao giúp định giá chính xác hơn?};
    \node[box,text width=1.8cm,font=\small] (tin) at (-5.4,-0.2) {Tin rao};
    \node[box,text width=3.2cm,font=\small] (nha) at (-1.6,1.0) {Đặc điểm BĐS};
    \node[hbox,text width=3.2cm,font=\small] (vt) at (-1.6,-0.2) {Vị trí cấp đơn vị};
    \node[box,text width=3.2cm,font=\small] (vb) at (-1.6,-1.4) {Nội dung mô tả};
    \node[box,text width=2.0cm,font=\small] (m) at (2.3,-0.2) {LightGBM};
    \node[box,text width=2.6cm,font=\small] (y) at (5.5,-0.2) {ln(giá/\mii) dự đoán};
    \draw[arr] (tin.east) -- (nha.west); \draw[arr] (tin.east) -- (vt.west); \draw[arr] (tin.east) -- (vb.west);
    \draw[arr] (nha.east) -- (m.west); \draw[arr] (vt.east) -- (m.west); \draw[arr] (vb.east) -- (m.west);
    \draw[arr] (m.east) -- (y.west);
    \node[lbl] at (0,-2.5) {Đơn vị = \textbf{một tên đường trong một phường}};
  \end{tikzpicture}
  \chan{T2 mục 3.3, 3.5.3}{}
\end{frame}""")

F.append(r"""\begin{frame}{Dữ liệu}
  \begin{columns}[T]
    \column{0.53\textwidth}
    \footnotesize\textbf{Lọc dữ liệu nhà đất Đà Nẵng} (6/2025–3/2026)\\[1mm]
    \begin{tikzpicture}[x=0.32mm,y=1cm]
      \fill[black!40] (0,0) rectangle (186,-0.28);
      \node[anchor=south west,font=\tiny,inner sep=1pt] at (0,0) {Toàn bộ tin Đà Nẵng: 185.973};
      \fill[structure.fg!55] (0,-0.72) rectangle (100.9,-1.0);
      \node[anchor=south west,font=\tiny,inner sep=1pt] at (0,-0.72) {Tin bán nhà đất có giá, đủ tên đường và phường: 100.934};
      \fill[structure.fg] (0,-1.44) rectangle (51.5,-1.72);
      \node[anchor=south west,font=\tiny,inner sep=1pt] at (0,-1.44) {Bỏ tin đăng lại (−49.153; chiếm 48,8\%): còn \textbf{51.511} tin};
    \end{tikzpicture}\\[1.5mm]
    \footnotesize\textbf{Sáu phần dữ liệu}\\[0.5mm]
    \scriptsize
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lrrr@{}}
      \toprule
      & Xác thực & Tập kiểm & Giá/\mii{} trung vị \\
      Phần & chéo & tra cuối & (triệu đồng) \\
      \midrule
      Nhà đất Đà Nẵng & 43.187 & 8.324 & 86,0 \\
      Chung cư Đà Nẵng & 7.848 & 1.585 & 69,2 \\
      Nhà đất TP. HCM & 256.354 & 50.213 & 127,3 \\
      Nhà đất Hà Nội & 227.281 & 41.458 & 239,1 \\
      Căn hộ chủ đầu tư V & 9.549 & 1.865 & 71,7 \\
      TP. HCM, bộ có tọa độ & 8.553 & 1.920 & 47,5 \\
      \bottomrule
    \end{tabular*}
    \column{0.44\textwidth}
    \footnotesize\textbf{Một tin rao trong dữ liệu}\\[2mm]
    \fcolorbox{black!35}{black!3}{\parbox{0.95\linewidth}{\scriptsize
      \textit{Tiêu đề:} Nhà \doc{2 tầng} \doc{kiệt} 18/42 Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng\\[1mm]
      Loại hình: Nhà · Diện tích: 53,3 \mii\\
      Giá: 3,93 tỷ đồng (73,7 triệu đồng/\mii)\\
      Đường Phan Kế Bính, P. Thuận Phước, Q. Hải Châu\\
      Mặt tiền: 5 m · Phòng ngủ: 3 · WC: 2\\
      Hướng: Đông · Đăng: 6/2025\\
      Số tầng: \trong{trống} · Độ rộng đường: \trong{trống}\\[1mm]
      \textit{Mô tả:} Nhà \doc{2 tầng} \doc{kiệt} 18/42 Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng. Khu an ninh dân trí cao, kiệt thoáng mát. DT: 53.3m2, ngang 4.8m. Công năng: PK, bếp, 3 PN, 2 WC, phòng thờ… Giá: 3 tỷ 930 tr…}}\\[1mm]
    {\scriptsize \trong{Đỏ}: cột trống. \doc{Cam}: đọc được từ mô tả.}
  \end{columns}
  \chan{T2 Bảng 3, mục 3.3.1; T3 Bảng 4; TT4 Bảng 1; tin rao r5544}{}
\end{frame}""")

# ===================== II
F.append(r"""\section{Phương pháp}
\begin{frame}{Phương pháp và cách đánh giá}
  \begin{columns}[T]
    \column{0.46\textwidth}
    \centering
    \begin{tikzpicture}[node distance=3.2mm]
      \node[sbox,font=\small,text width=4.4cm] (a) {Làm sạch dữ liệu, gắn đơn vị};
      \node[sbox,font=\small,text width=4.4cm,below=of a] (b) {Mô hình nền: LightGBM};
      \node[sbox,font=\small,text width=4.4cm,below=of b] (c) {Thêm một nhóm đặc trưng hoặc đổi kỹ thuật};
      \node[sbox,font=\small,text width=4.4cm,below=of c] (d) {Huấn luyện lại, giữ nếu tốt hơn rõ};
      \node[hbox,font=\small,text width=4.4cm,below=of d] (e) {Mô hình cuối};
      \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d); \draw[arr] (d)--(e);
      \draw[arr] (d.east) -- ++(3mm,0) |- (c.east);
    \end{tikzpicture}
    \column{0.50\textwidth}
    \footnotesize\textbf{Chia dữ liệu (nhà đất Đà Nẵng)}\\[3mm]
    \begin{tikzpicture}[f/.style={draw=white,line width=0.8pt,minimum height=0.95cm,minimum width=1.02cm,font=\tiny,align=center,inner sep=0pt}]
      \foreach \i in {1,2,4,5} \node[f,fill=structure.fg!22] at (1.02*\i-1.02,0) {F\i\\huấn\\luyện};
      \node[f,fill=cam!45] at (1.02*2,0) {F3\\kiểm\\tra};
      \node[f,fill=black!25,minimum width=1.35cm] at (5.75,0) {Tập kiểm\\tra cuối};
      \draw[decorate,decoration={brace,amplitude=3pt}] (-0.51,0.58) -- (4.59,0.58) node[midway,above=2pt,font=\tiny] {Xác thực chéo GroupKFold theo đơn vị: 43.187 tin};
      \draw[decorate,decoration={brace,amplitude=3pt}] (5.08,0.58) -- (6.42,0.58) node[midway,above=2pt,font=\tiny] {8.324 tin};
    \end{tikzpicture}\\[5mm]
    \scriptsize
    \begin{itemize}\setlength{\itemsep}{1.5mm}
      \item Tập kiểm tra cuối chỉ chấm một lần, sau khi chốt mô hình.
      \item Chỉ số: MdAPE (sai số phần trăm trung vị, trên giá gốc) và R².
    \end{itemize}
  \end{columns}
  \chan{TT4 mục 2.1.3; T4 mục 3.2; T2 mục 3.6}{}
\end{frame}""")

# ===================== III
F.append(r"""\section{Ảnh hưởng của vị trí}
\begin{frame}[label=S4]{Vị trí là yếu tố ảnh hưởng lớn nhất đến giá/\mii}
  \centering\vspace{-1mm}
  \includegraphics[width=0.80\textwidth]{n_vi_tri.png}\\[-0.5mm]
  \raggedright\scriptsize Giá/\mii{} trung vị: 86,0 triệu đồng.
  \chan{T2 mục 3.3.2; TT4 Bảng 3; tính thêm MdAPE từ dữ liệu và dự đoán out-of-fold đã có (03/12)}{\sangpl{PLA}{Phụ lục A: cách tính}}
\end{frame}""")

F.append(r"""\begin{frame}[label=S5]{Các nguồn vị trí trùng nhau nhiều, có ích nhất ở nơi ít tin rao}
  \begin{columns}[T]
    \column{0.40\textwidth}
    \vspace{6mm}
    \scriptsize
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lccc@{}}
      \toprule
      & & \multicolumn{2}{c}{Shapley, fold theo} \\
      \cmidrule(l){3-4}
      Nguồn vị trí & R² tăng thêm & đơn vị & phường \\
      \midrule
      Mức giá khu vực & +0,342 & 23\% & $-$1\% \\
      Tọa độ & +0,376 & 25\% & 31\% \\
      OSM & +0,380 & 27\% & \textbf{43\%} \\
      Ảnh vệ tinh & +0,371 & 25\% & 27\% \\
      \midrule
      Cả bốn nguồn & \textbf{+0,385} & 100\% & 100\% \\
      \bottomrule
    \end{tabular*}\\[1mm]
    \tiny So với LightGBM không dùng vị trí (R² = 0,445).
    \column{0.58\textwidth}
    \centering\includegraphics[width=\linewidth]{n_do_thua.png}
  \end{columns}
  \chan{TT4 Bảng 3, Bảng 4, mục 2.2.1; T3 Bảng 7–8}{\sangpl{PLB}{Phụ lục B: cách tính Shapley}}
\end{frame}""")

minh_hoa = r"""
    \begin{tikzpicture}[x=1cm,y=1cm]
      \useasboundingbox (-0.2,-0.5) rectangle (5.8,1.75);
      \fill[black!18] (0,0) rectangle (5.6,0.32);
      \node[font=\tiny,text=black!70] at (2.8,-0.3) {một đơn vị};
      %s
    \end{tikzpicture}"""
kiet = minh_hoa % r"""\foreach \x in {0.3,1.1,1.9,3.9,4.7} \node[draw=structure.fg,fill=structure.fg!20,minimum size=0.42cm,inner sep=0pt,font=\tiny] at (\x,0.6) {MT};
      \fill[black!12] (2.75,0.32) rectangle (3.05,1.8);
      \foreach \y in {0.75,1.4} \node[draw=cam,fill=cam!25,minimum size=0.42cm,inner sep=0pt,font=\tiny] at (3.45,\y) {K};
      \draw[<->,thick,black!70] (1.9,0.86) to[bend left=30] node[above,font=\tiny]{so sánh} (3.2,1.4);"""
toado = minh_hoa % r"""\foreach \x in {0.3,1.1,1.9,2.7,3.5,4.3,5.1} {\node[draw=black!50,fill=black!6,minimum size=0.42cm,inner sep=0pt] at (\x,0.6) {}; \fill[red!70!black] (\x,0.6) circle (0.05);}
      \fill[black] (2.8,0.16) circle (0.09);
      \node[font=\tiny,anchor=west] at (0.05,1.35) {\textcolor{black}{$\bullet$} tọa độ chung của đơn vị \quad \textcolor{red!70!black}{$\bullet$} tọa độ từng tin};"""
F.append(r"""\begin{frame}[label=S6]{Vị trí cụ thể của từng BĐS trong đơn vị ảnh hưởng rõ đến giá}
  \begin{columns}[T]
    \column{0.47\textwidth}
    \footnotesize\textbf{Trong kiệt so với mặt tiền (Đà Nẵng)}\\[0.5mm]
    \centering@@KIET@@\\[1mm]
    \raggedright\vspace{1mm}
    \footnotesize
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}p{0.56\linewidth}cc@{}}
      \toprule
      & Đất & Nhà \\
      \midrule
      Số đơn vị dùng để so & 206 & 238 \\
      Giá/\mii{} trong kiệt thấp hơn mặt tiền & \textbf{36,9\%} & \textbf{37,3\%} \\
      \bottomrule
    \end{tabular*}
    \column{0.49\textwidth}
    \footnotesize\textbf{Bộ tin rao thứ hai (TP. HCM), có tọa độ từng tin}\\[0.5mm]
    \centering@@TOADO@@\\[1mm]
    \raggedright\vspace{1mm}
    \footnotesize
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}p{0.62\linewidth}cc@{}}
      \toprule
      Mô hình & R² & MdAPE \\
      \midrule
      Vị trí ở mức đơn vị & 0,847 & 23,8\% \\
      Tọa độ từng tin & 0,865 & 23,2\% \\
      \textbf{+ vị trí chi tiết (gần hẻm, cách đường lớn)} & \textbf{0,879} & \textbf{21,7\%} \\
      \bottomrule
    \end{tabular*}
  \end{columns}
  \chan{TT4 Bảng 5, Bảng 7, Bảng 8, mục 2.4.2}{\sangpl{PLC}{Phụ lục C: cách tính}}
\end{frame}""".replace("@@KIET@@", kiet).replace("@@TOADO@@", toado))

# ===================== IV
F.append(r"""\section{Mô hình định giá}
\begin{frame}{Độ chính xác qua các phiên bản mô hình (nhà đất Đà Nẵng)}
  \vspace{3mm}
  \centering\footnotesize
  \renewcommand{\arraystretch}{1.12}
  \begin{tabular}{@{}llcc@{}}
    \toprule
    & Thêm vào & MdAPE & R² \\
    \midrule
    v0 & Hồi quy tuyến tính: ln diện tích, loại hình & 41,4\% & 0,052 \\
    v1 & LightGBM: các cột của tin rao, tháng đăng, mức giá quận, phường & 20,6\% & 0,726 \\
    v2 & + thông tin đọc từ mô tả (regex) & 17,2\% & 0,791 \\
    v3 & + tọa độ đơn vị & 14,9\% & 0,823 \\
    v4 & + 53 cột OSM & 14,0\% & 0,836 \\
    \textcolor{black!45}{v5} & \textcolor{black!45}{+ 55 cột ảnh vệ tinh (không giữ)} & \textcolor{black!45}{13,9\%} & \textcolor{black!45}{0,835} \\
    v6 & v4 + tinh chỉnh tham số & 13,4\% & 0,841 \\
    v7 & + vector câu của mô tả (32 chiều) & 13,5\% & 0,847 \\
    \textbf{v8} & \textbf{+ giá ước tính từ mô tả (Ridge trên TF-IDF)} & \textbf{12,8\%} & \textbf{0,865} \\
    \bottomrule
  \end{tabular}\\[2mm]
  \raggedright\scriptsize Giá/\mii{} trung vị (xác thực chéo): 86,0 triệu đồng.
  \chan{Báo cáo tổng kết Bảng 3; T2 Bảng 11; T4 Bảng 12}{}
\end{frame}""")

F.append(r"""\begin{frame}[label=S8]{Nội dung mô tả tin rao giúp tăng độ chính xác ở cả ba thành phố}
  \centering\vspace{1mm}
  \includegraphics[width=0.80\textwidth]{n_ket_qua.png}\\[1.5mm]
  \footnotesize
  \begin{tabular}{@{}lccc@{}}
    \toprule
    Tập kiểm tra cuối, mô hình cuối & Đà Nẵng & TP. HCM & Hà Nội \\
    \midrule
    MdAE (triệu đồng/\mii) & 8,9 & 17,5 & 33,4 \\
    Giá rao trung vị (triệu đồng/\mii) & 84,0 & 129,6 & 250,0 \\
    Số tin & 8.324 & 50.213 & 41.458 \\
    \bottomrule
  \end{tabular}
  \chan{T4 Bảng 25, Bảng 27; TT4 Bảng 1, Bảng 10}{\sangpl{PLD}{Phụ lục D: cách dùng mô tả}}
\end{frame}""")

# ===================== V
F.append(r"""\section{Hạn chế}
\begin{frame}[label=S9]{Thông tin cấp đơn vị chỉ còn tăng R² được khoảng 0,02}
  \centering\vspace{1mm}
  \includegraphics[width=0.66\textwidth]{n_tran.png}
  \chan{T3 mục 3.4; T4 Bảng 13, Bảng 26}{\sangpl{PLE}{Phụ lục E: cách tính}}
\end{frame}""")

F.append(r"""\begin{frame}{Mô hình còn yếu với căn hộ ở dự án mới và tin đăng ở các tháng sau}
  \begin{columns}[T]
    \column{0.55\textwidth}
    \footnotesize\textbf{Căn hộ: giá phụ thuộc chủ yếu vào dự án (chung cư Đà Nẵng)}\\[1mm]
    \centering\includegraphics[width=\linewidth]{n_can_ho.png}\\[1mm]
    \footnotesize
    \begin{tabular*}{0.8\linewidth}{@{\extracolsep{\fill}}lcc@{}}
      \toprule
      & Dự án đã có tin & Dự án mới \\
      \midrule
      R² & 0,683 & 0,198 \\
      MdAPE & 8,7\% & \textbf{18,6\%} \\
      \bottomrule
    \end{tabular*}
    \column{0.42\textwidth}
    \footnotesize\textbf{Tin đăng ở các tháng sau: mô hình đoán thấp dần}\\[1mm]
    \centering\includegraphics[width=\linewidth]{n_thang_sau.png}
  \end{columns}
  \chan{T4 mục 6.4, Bảng 13; T4 mục 7.5}{}
\end{frame}""")

# ===================== Kết luận
F.append(r"""\section{Kết luận}
\begin{frame}{Kết luận}
  \begin{enumerate}\setlength{\itemsep}{4mm}
    \item \textbf{Vị trí là yếu tố ảnh hưởng lớn nhất đến giá/\mii.} Thêm thông tin vị trí, MdAPE giảm từ 28,8\% xuống 13,9\%. Các nguồn vị trí trùng nhau nhiều, có ích nhất ở nơi ít tin rao. Trong cùng đơn vị, BĐS trong kiệt rẻ hơn mặt tiền khoảng 37\%.
    \item \textbf{Ngoài vị trí, nội dung mô tả tin rao giúp tăng độ chính xác} ở cả ba thành phố.
    \item \textbf{Mô hình cuối} có MdAPE 11,2\% ở Đà Nẵng (giá rao trung vị 84 triệu đồng/\mii), khoảng 15\% ở TP. HCM và Hà Nội.
  \end{enumerate}
  \vspace{4mm}
  \textbf{Để cải thiện cần:} dữ liệu của từng BĐS (địa chỉ, tọa độ), giá giao dịch thật, huấn luyện lại định kỳ.
\end{frame}""")
F.append(r"""\begin{frame}
  \centering\vspace{1.6cm}
  {\huge\bfseries\color{structure.fg} Cảm ơn anh chị đã lắng nghe}
\end{frame}""")
F.append(r"""\appendix
\section*{Phụ lục}
\begin{frame}[label=PLA]{Phụ lục A. MdAPE theo cấp vị trí}
  \small
  \begin{itemize}\setlength{\itemsep}{2.5mm}
    \item \textbf{Dữ liệu:} phần xác thực chéo nhà đất Đà Nẵng, 43.187 tin; $y_i$ = ln(giá/\mii) của tin $i$; $x_i$: ln diện tích, loại hình.
    \item \textbf{Hồi quy tuyến tính theo cấp $g$} (quận, phường, đơn vị): ước lượng $\hat\beta_g$ trong hồi quy $y_i = x_i^{\top}\beta + \mu_{g(i)} + \varepsilon_i$ (mỗi nhóm một hệ số chặn). Mỗi tin được đoán bằng giá trung bình của các tin \emph{khác} cùng nhóm:
      \[ \hat y_i = x_i^{\top}\hat\beta_g + \frac{1}{n_{g(i)}-1}\sum_{k \in g(i),\, k\neq i} \big(y_k - x_k^{\top}\hat\beta_g\big) \]
      Nhóm chỉ có 1 tin (815 đơn vị) thì lấy dự đoán của cấp trên.
    \item \textbf{LightGBM:} dự đoán out-of-fold đã lưu, GroupKFold theo đơn vị; không dùng vị trí (L0) và dùng mọi thông tin vị trí (v5).
    \item \textbf{MdAPE} = trung vị của $|e^{\hat y_i - y_i} - 1|$, tức sai số phần trăm trên giá gốc. R² trên slide tính từ cùng các dự đoán này.
  \end{itemize}
  \chan{lam\_viec/tinh\_mdape\_vi\_tri.py (03/12, phân tích làm sau, không học lại mô hình)}{\vechinh{S4}{Về slide}}
\end{frame}""")

F.append(r"""\begin{frame}[label=PLB]{Phụ lục B. Cách tính tỉ lệ đóng góp bằng Shapley}
  \begin{columns}[T]
    \column{0.50\textwidth}
    \small
    \begin{itemize}\setlength{\itemsep}{2.5mm}
      \item Huấn luyện lại LightGBM với mọi cách chọn trong 4 nguồn vị trí: $2^4 = 16$ mô hình, mỗi mô hình cho một R².
      \item Phần tăng của một nguồn phụ thuộc thứ tự thêm vào, vì các nguồn trùng thông tin nhau: thêm trước thì được ghi nhiều, thêm sau thì gần như không thêm gì.
      \item Giá trị Shapley của một nguồn = trung bình phần R² tăng thêm khi thêm nguồn đó, qua mọi thứ tự thêm 4 nguồn ($4! = 24$ thứ tự). Tỉ lệ đóng góp = Shapley / tổng.
    \end{itemize}
    \column{0.46\textwidth}
    \begin{block}{Ví dụ với hai nguồn}
      \scriptsize Chỉ thêm mức giá khu vực: R² tăng +0,342. Chỉ thêm tọa độ: +0,376. Thêm cả hai: +0,375.\\[2mm]
      \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lcc@{}}
        Thứ tự thêm vào mô hình & Mức giá & Tọa độ \\
        \midrule
        Mức giá trước, tọa độ sau & +0,342 & +0,033 \\
        Tọa độ trước, mức giá sau & $-$0,001 & +0,376 \\
        \midrule
        \textbf{Trung bình (Shapley)} & \textbf{0,171} & \textbf{0,204} \\
      \end{tabular*}
    \end{block}
  \end{columns}
  \chan{TT4 mục 2.2.1; src/w4/w6\_shapley\_vi\_tri.py}{\vechinh{S5}{Về slide}}
\end{frame}""")

F.append(r"""\begin{frame}[label=PLC]{Phụ lục C. Cách tính mức chênh giá/\mii{} trong kiệt so với mặt tiền}
  \scriptsize
  \begin{itemize}\setlength{\itemsep}{1mm}
    \item \textbf{Mẫu (đất):} các đơn vị có ít nhất 2 tin mặt tiền và 2 tin trong kiệt, phần xác thực chéo: 206 đơn vị $d_1,\dots,d_{206}$, 8.589 tin (1.729 tin trong kiệt). Nhà: 238 đơn vị.
    \item \textbf{Mô hình:} với tin $i$ của đơn vị $j$,
      \[ y_{j,i} = \alpha_j + \beta\, K_{j,i} + \delta\, U_{j,i} + \gamma^{\top} X_{j,i} + \varepsilon_{j,i} \]
      $y_{j,i}$: ln(giá/\mii); $\alpha_j$: mức giá nền riêng của đơn vị $j$; $K_{j,i}=1$ nếu tin trong kiệt, $U_{j,i}=1$ nếu mô tả không nói rõ (mốc: mặt tiền); $X_{j,i}$: ln diện tích, mặt tiền/$\sqrt{\text{diện tích}}$, lô góc, hai mặt tiền, có sổ, tháng đăng (nhà thêm loại hình, số tầng, số phòng ngủ, cấp 4, nội thất).
    \item \textbf{Ước lượng:} trừ trung bình theo đơn vị cho mọi biến ($\alpha_j$ triệt tiêu), rồi OLS. Sai số chuẩn theo cụm nhóm đơn vị; kiểm chéo bằng bootstrap.
    \item \textbf{Kết quả:} đất $\hat\beta \approx -0{,}460$, nên $1 - e^{\hat\beta} = 36{,}9\%$ [33,6; 40,1]; nhà $37{,}3\%$ [35,0; 39,5].
    \item \textbf{Trực giác:} nếu không có $X$, $\hat\beta$ là trung bình có trọng số, qua các đơn vị, của (trung bình $y$ của tin trong kiệt $-$ trung bình $y$ của tin mặt tiền) trong cùng đơn vị. Đơn vị chỉ có một loại tin không đóng góp gì.
    \item \textbf{Độ tin cậy của nhãn:} kiệt/mặt tiền đọc từ mô tả, kiểm tay đúng 72–86\%, nên mức chênh chỉ mang tính mô tả.
    \item \textbf{Bảng bên phải của slide (bộ tin rao thứ hai, TP. HCM):} cùng một LightGBM, chỉ khác thông tin vị trí đưa vào; dòng đầu hoán đổi tọa độ giữa các tin cùng đơn vị; chấm trên tập kiểm tra riêng của bộ này (1.920 tin).
  \end{itemize}
  \chan{TT4 mục 2.4.2; T4 mục 4.5, 5.7; src/w4/abc\_b2\_hedonic.py}{\vechinh{S6}{Về slide}}
\end{frame}""")

F.append(r"""\begin{frame}[label=PLD]{Phụ lục D. Cách dùng nội dung mô tả và kiểm tra rò rỉ}
  \centering
  \begin{tikzpicture}[node distance=5mm]
    \node[sbox,text width=2.9cm,minimum height=0.95cm] (a) {Tiêu đề và mô tả, che mọi con số};
    \node[sbox,text width=2.9cm,minimum height=0.95cm,right=of a] (b) {TF-IDF (khoảng 50.000 cụm từ)};
    \node[sbox,text width=2.9cm,minimum height=0.95cm,right=of b] (c) {Ridge dự đoán ln(giá/\mii), out-of-fold};
    \node[hbox,font=\scriptsize,text width=3.1cm,minimum height=0.95cm,right=of c] (d) {Thêm cột giá ước tính từ mô tả vào LightGBM (v8)};
    \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d);
  \end{tikzpicture}\\[3mm]
  \begin{columns}[T]
    \column{0.44\textwidth}
    \fcolorbox{black!35}{black!3}{\parbox{0.95\linewidth}{\scriptsize\textbf{Ví dụ: mô tả trước và sau khi che số}\\[1mm]
      \textit{Trước:} Nhà 2 tầng kiệt 18/42 Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng. … DT: 53.3m2, ngang 4.8m. … Giá: 3 tỷ 930 tr (TL nhẹ, bàn giao nhà sau 5 ngày).\\[1mm]
      \textit{Sau:} Nhà \so{} tầng kiệt \so{} Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng. … DT: \so{} ngang \so{} … Giá: \so{} \dv{} \so{} \dv{} (TL nhẹ, bàn giao nhà sau \so{} ngày).\\[1mm]
      {\tiny \so: con số; \dv: đơn vị tiền hoặc diện tích.}}}
    \column{0.53\textwidth}
    \scriptsize\textbf{Kiểm tra rò rỉ (Đà Nẵng, xác thực chéo)}\\[1mm]
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lc@{}}
      \toprule
      Phép kiểm & Mức tăng R² \\
      \midrule
      Mô tả thật của từng tin & \textbf{+0,018} \\
      Bỏ mọi cụm từ có thể chứa giá & +0,017 \\
      Năm cách chia fold khác & +0,016 đến +0,020 \\
      Mô tả xáo ngẫu nhiên giữa các tin (placebo) & +0,0004 \\
      \bottomrule
    \end{tabular*}
  \end{columns}
  \chan{TT4 mục 2.4; T4 mục 3, 5.4, Bảng 14}{\vechinh{S8}{Về slide}}
\end{frame}""")

F.append(r"""\begin{frame}[label=PLE]{Phụ lục E. Cách tính phần sai số giữa và trong đơn vị}
  \small
  \begin{itemize}\setlength{\itemsep}{2mm}
    \item $r_{j,i} = y_{j,i} - \hat y_{j,i}$: sai số out-of-fold (thang log) của tin $i$ trong đơn vị $j$; $N$ tin, $J$ đơn vị, $n_j$ tin ở đơn vị $j$; $\bar r_j$: sai số trung bình của đơn vị $j$; $V$: phương sai của $y$.
    \item \textbf{Tách tổng bình phương sai số:} $\sum r_{j,i}^2 = G + T$, với $G = \sum_j n_j \bar r_j^2$ (giữa các đơn vị) và $T = \sum_j \sum_i (r_{j,i} - \bar r_j)^2$ (trong đơn vị).
    \item \textbf{Hiệu chỉnh cho đơn vị ít tin:} $\bar r_j$ của đơn vị chỉ 1–2 tin còn lẫn dao động ngẫu nhiên của từng tin, nên trừ phần kỳ vọng: $G^{*} = G - J s^2$, với $s^2 = T/(N-J)$ (cùng ý với R² hiệu chỉnh; phân tích phương sai một yếu tố).
    \item \textbf{Trần:} thông tin cấp đơn vị chỉ giảm được tối đa $G^{*}$, nên trần R² $= R^2 + G^{*}/(N V)$.
    \item \textbf{Số trên slide:} mô hình cuối của mỗi thành phố, dự đoán out-of-fold. Đà Nẵng (v8): $1 - R^2 = 0{,}135$; $G^{*}/(NV) = 0{,}021$ [0,018; 0,024]; trần R² $\approx 0{,}886$.
    \item \textbf{Giả định:} thông tin cấp đơn vị dời đều cả đơn vị. Mô hình cây có thể kết hợp nó với đặc trưng riêng của từng tin, nên đây là ước lượng, không phải giới hạn tuyệt đối.
  \end{itemize}
  \chan{T3 mục 3.4; T4 Bảng 13, Bảng 26}{\vechinh{S9}{Về slide}}
\end{frame}""")
out = "% Bản ngắn v6 (dựng bằng lam_viec/tao_ban_ngan_v6.py). Biên dịch: xelatex SLIDE_TONG_KET_ngan_v6.tex (2 lần).\n" + dau + "\\begin{document}\n\n" + "\n\n% ----------------------------------------------------------------\n".join(F) + "\n\n\\end{document}\n"
open("SLIDE_TONG_KET_ngan_v6.tex", "w", encoding="utf-8", newline="").write(out.replace("\n", "\r\n"))
print("ok", out.count(r"\begin{frame}"))

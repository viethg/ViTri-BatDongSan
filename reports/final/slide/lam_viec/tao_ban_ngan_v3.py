# Dựng SLIDE_TONG_KET_ngan_v3.tex: bản ngắn theo khung đã chốt 03/12 (vị trí trước, mô hình sau; 14 slide chính).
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
    \node[hbox,text width=0.27\textwidth,font=\small] (q1) at (-4.75,3.05) {\textbf{1.} Vị trí ảnh hưởng đến giá ra sao?};
    \node[hbox,text width=0.27\textwidth,font=\small] (q2) at (0,3.05) {\textbf{2.} Ngoài vị trí, thông tin nào giúp mô hình chính xác hơn?};
    \node[hbox,text width=0.27\textwidth,font=\small] (q3) at (4.75,3.05) {\textbf{3.} Mô hình cuối đoán giá/\mii{} chính xác đến đâu?};
    \node[box,text width=4.75cm,align=left,font=\tiny,anchor=west] (tin) at (-6.95,-0.25) {\textbf{\scriptsize Một tin rao trong dữ liệu}\\[0.8mm]
      \textit{Tiêu đề:} Nhà \doc{2 tầng} \doc{kiệt} 18/42 Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng\\[0.5mm]
      Nhà · 53,3 \mii{} · 3,93 tỷ đồng · đăng 6/2025\\
      Đường Phan Kế Bính, P. Thuận Phước, Q. Hải Châu\\
      Mặt tiền 5 m · 3 phòng ngủ · 2 WC · hướng Đông\\
      Số tầng: \trong{trống} · Độ rộng đường: \trong{trống}\\
      Tọa độ: \trong{không có}\\[0.5mm]
      \textit{Mô tả:} Nhà \doc{2 tầng} \doc{kiệt} 18/42 Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng. Khu an ninh dân trí cao, kiệt thoáng mát. DT: 53.3m2, ngang 4.8m. Công năng: PK, bếp, 3 PN, 2 WC, phòng thờ… Giá: 3 tỷ 930 tr…};
    \node[box,text width=3.8cm,font=\scriptsize] (nha) at (0.85,1.45) {\textbf{Đặc điểm BĐS}: các cột của tin, thêm phần đọc từ mô tả: \doc{số tầng = 2, trong kiệt}};
    \node[hbox,text width=3.8cm,font=\scriptsize] (vt) at (0.85,-0.25) {\textbf{Vị trí} của đơn vị \textit{Phan Kế Bính, Thuận Phước}: mức giá khu vực, tọa độ, OSM, ảnh vệ tinh};
    \node[box,text width=3.8cm,font=\scriptsize] (vb) at (0.85,-1.9) {\textbf{Nội dung mô tả}: tiêu đề và mô tả, đã che số};
    \node[box,text width=2.3cm] (y) at (5.55,-0.25) {LightGBM\\[0.5mm]\textbf{ln(giá/\mii)}\\[0.5mm]\tiny tin này: 73,7 triệu đồng/\mii};
    \draw[arr] (tin.east) -- (nha.west); \draw[arr] (tin.east) -- (vt.west); \draw[arr] (tin.east) -- (vb.west);
    \draw[arr] (nha.east) -- (y.west); \draw[arr] (vt.east) -- (y.west); \draw[arr] (vb.east) -- (y.west);
    \node[lbl] at (0.85,-2.75) {Đơn vị = \textbf{một tên đường trong một phường}};
  \end{tikzpicture}
  \chan{T2 mục 3.3, 3.5.3; tin rao r5544}{}
\end{frame}""")

F.append(r"""\begin{frame}{Dữ liệu}
  \begin{columns}[T]
    \column{0.44\textwidth}
    \footnotesize\textbf{Lọc dữ liệu nhà đất Đà Nẵng} (6/2025–3/2026)\\[2.5mm]
    \begin{tikzpicture}[x=0.29mm,y=1cm]
      \fill[black!40] (0,0) rectangle (186,-0.32);
      \node[anchor=south west,font=\tiny,inner sep=1pt] at (0,0) {Toàn bộ tin Đà Nẵng: 185.973};
      \fill[structure.fg!55] (0,-0.8) rectangle (100.9,-1.12);
      \node[anchor=south west,font=\tiny,inner sep=1pt] at (0,-0.8) {Tin bán nhà đất có giá, đủ tên đường và phường: 100.934};
      \fill[structure.fg] (0,-1.6) rectangle (51.5,-1.92);
      \node[anchor=south west,font=\tiny,inner sep=1pt] at (0,-1.6) {Bỏ tin đăng lại (−49.153; chiếm 48,8\%): còn \textbf{51.511} tin};
    \end{tikzpicture}
    \column{0.53\textwidth}
    \footnotesize\textbf{Sáu phần dữ liệu}\\[2mm]
    \scriptsize
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lrrr@{}}
      \toprule
      & Xác thực & Tập kiểm & Giá/\mii{} \\
      Phần & chéo & tra cuối & trung vị \\
      \midrule
      Nhà đất Đà Nẵng & 43.187 & 8.324 & 86,0 \\
      Chung cư Đà Nẵng & 7.848 & 1.585 & 69,2 \\
      Nhà đất TP. HCM & 256.354 & 50.213 & 127,3 \\
      Nhà đất Hà Nội & 227.281 & 41.458 & 239,1 \\
      Căn hộ chủ đầu tư V & 9.549 & 1.865 & 71,7 \\
      TP. HCM, bộ có tọa độ & 8.553 & 1.920 & 47,5 \\
      \bottomrule
    \end{tabular*}\\[1mm]
    {\tiny Số tin; giá/\mii{} trung vị tính trên phần xác thực chéo, triệu đồng.}
  \end{columns}
  \chan{T2 Bảng 3, mục 3.3.1; T3 Bảng 4; TT4 Bảng 1}{}
\end{frame}""")

# ===================== II
F.append(r"""\section{Phương pháp}
\begin{frame}{Phương pháp và cách đánh giá}
  \begin{columns}[T]
    \column{0.50\textwidth}
    \centering
    \begin{tikzpicture}[node distance=2.6mm]
      \node[sbox,text width=5.0cm] (a) {Làm sạch tin rao, bỏ tin đăng lại, xác định đơn vị của từng tin trên bản đồ};
      \node[sbox,text width=5.0cm,below=of a] (b) {Mô hình nền (v1): LightGBM với các cột của tin rao, tháng đăng và mức giá khu vực (quận, phường)};
      \node[sbox,text width=5.0cm,below=of b] (c) {Thêm một nhóm đặc trưng: thông tin đọc từ mô tả, tọa độ, OSM, ảnh vệ tinh, nội dung mô tả};
      \node[sbox,text width=5.0cm,below=of c] (d) {Huấn luyện lại LightGBM, so R² với phiên bản trước. Giữ nhóm mới nếu R² tăng rõ};
      \node[hbox,font=\scriptsize,text width=5.0cm,below=of d] (e) {Phiên bản cuối (v8 ở Đà Nẵng)};
      \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d); \draw[arr] (d)--(e);
      \draw[arr] (d.east) -- ++(3mm,0) |- node[pos=0.25,right,font=\tiny,align=left]{lặp\\lại} (c.east);
    \end{tikzpicture}
    \column{0.46\textwidth}
    \footnotesize\textbf{Chia dữ liệu (nhà đất Đà Nẵng)}\\[3mm]
    \begin{tikzpicture}[f/.style={draw=white,line width=0.8pt,minimum height=0.7cm,minimum width=0.86cm,font=\tiny,align=center,inner sep=0pt}]
      \foreach \i in {1,2,4,5} \node[f,fill=structure.fg!22] at (0.86*\i-0.86,0) {F\i\\học};
      \node[f,fill=cam!45] at (0.86*2,0) {F3\\kiểm tra};
      \node[f,fill=black!25,minimum width=1.3cm] at (4.95,0) {Tập kiểm\\tra cuối};
      \draw[decorate,decoration={brace,amplitude=3pt}] (-0.43,0.45) -- (3.87,0.45) node[midway,above=2pt,font=\tiny] {Xác thực chéo: 43.187 tin};
      \draw[decorate,decoration={brace,amplitude=3pt}] (4.3,0.45) -- (5.6,0.45) node[midway,above=2pt,font=\tiny] {8.324 tin};
    \end{tikzpicture}\\[4mm]
    \scriptsize
    \begin{itemize}\setlength{\itemsep}{1.5mm}
      \item GroupKFold theo đơn vị: tin của cùng một đơn vị nằm chung một fold.
      \item Tập kiểm tra cuối được tách từ đầu, chỉ chấm một lần sau khi đã chốt mô hình.
      \item Chỉ số: R², MdAPE.
    \end{itemize}
  \end{columns}
  \chan{TT4 mục 2.1.3; T4 mục 3.2; T2 mục 3.6}{}
\end{frame}""")

# ===================== III
def thanh(nhan, v, y, mau, chu):
    return (r"\fill[%s] (0,%.2f) rectangle (%.3f,%.2f); \node[anchor=east,font=\scriptsize] at (-0.12,%.2f) {%s}; "
            r"\node[anchor=west,font=\scriptsize] at (%.3f,%.2f) {%s};" % (mau, y - 0.21, 7.0 * v, y + 0.21, y, nhan, 7.0 * v + 0.08, y, chu))
ols = [("Diện tích, loại hình", 0.0629, "0,063", "black!30"), ("+ quận", 0.4581, "0,458", "structure.fg!45"),
       ("+ phường", 0.6420, "0,642", "structure.fg!70"), ("+ đơn vị", 0.7750, "0,775", "structure.fg")]
gbm = [("Không dùng thông tin vị trí", 0.445, "0,445", "black!30"), ("Thêm bốn nguồn thông tin vị trí", 0.830, "0,830", "structure.fg")]
t1 = "\n      ".join(thanh(n, v, -0.6 * k, m, c) for k, (n, v, c, m) in enumerate(ols))
t2 = "\n      ".join(thanh(n, v, -0.6 * k, m, c) for k, (n, v, c, m) in enumerate(gbm))
F.append(r"""\section{Ảnh hưởng của vị trí}
\begin{frame}{Vị trí là yếu tố ảnh hưởng lớn nhất đến giá/\mii}
  \vspace{0mm}
  \footnotesize\textbf{Hồi quy tuyến tính trên ln(giá/\mii): bắt đầu với diện tích và loại hình, rồi lần lượt thêm quận, phường, đơn vị (one-hot)}\\[1mm]
  {\scriptsize\color{black!65} R² hiệu chỉnh (trong mẫu)}\\[2mm]
  \hspace*{3.6cm}\begin{tikzpicture}
      %s
      \draw[black!60] (0,0.33) -- (0,-2.13);
    \end{tikzpicture}\\[3mm]
  \footnotesize\textbf{LightGBM}\\[1mm]
  {\scriptsize\color{black!65} R² xác thực chéo}\\[2mm]
  \hspace*{3.6cm}\begin{tikzpicture}
      %s
      \draw[black!60] (0,0.33) -- (0,-0.93);
    \end{tikzpicture}
  \chan{T2 mục 3.3.2; TT4 Bảng 3}{}
\end{frame}""" % (t1, t2))

F.append(r"""\begin{frame}{Các nguồn thông tin vị trí phần lớn trùng nhau}
  \begin{columns}[T]
    \column{0.55\textwidth}
    \vspace{2mm}
    \footnotesize
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lccc@{}}
      \toprule
      & & \multicolumn{2}{p{3.1cm}}{\centering Tỉ lệ đóng góp tính bằng Shapley, khi chia fold theo cấp} \\
      \cmidrule(l){3-4}
      Nguồn vị trí & R² tăng thêm & đơn vị & phường \\
      \midrule
      \multicolumn{4}{@{}l}{\textit{Không dùng thông tin vị trí: R² = 0,445}} \\
      Mức giá khu vực & +0,342 & 23\% & $-$1\% \\
      Tọa độ & +0,376 & 25\% & 31\% \\
      OSM & +0,380 & 27\% & \textbf{43\%} \\
      Ảnh vệ tinh & +0,371 & 25\% & 27\% \\
      \midrule
      Cả bốn nguồn & \textbf{+0,385} & 100\% & 100\% \\
      \bottomrule
    \end{tabular*}
    \column{0.42\textwidth}
    \begin{block}{Ví dụ tính Shapley với hai nguồn}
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
  \chan{TT4 Bảng 3, mục 2.2.1}{}
\end{frame}""")

F.append(r"""\begin{frame}{Tọa độ và bản đồ tiện ích có ích nhất ở khu vực ít tin rao}
  \centering\vspace{1mm}
  \includegraphics[width=0.74\textwidth]{n_do_thua.png}
  \chan{TT4 Bảng 4; T3 Bảng 7–8}{}
\end{frame}""")

minh_hoa = r"""
    \begin{tikzpicture}[x=1cm,y=1cm]
      \useasboundingbox (-0.2,-0.55) rectangle (5.8,1.85);
      \fill[black!18] (0,0) rectangle (5.6,0.32);
      \node[font=\tiny,text=black!70] at (2.8,-0.3) {một đơn vị: một tên đường trong một phường};
      %s
    \end{tikzpicture}"""
kiet = minh_hoa % r"""\foreach \x in {0.3,1.1,1.9,3.9,4.7} \node[draw=structure.fg,fill=structure.fg!20,minimum size=0.42cm,inner sep=0pt,font=\tiny] at (\x,0.6) {MT};
      \fill[black!12] (2.75,0.32) rectangle (3.05,1.8);
      \foreach \y in {0.75,1.4} \node[draw=cam,fill=cam!25,minimum size=0.42cm,inner sep=0pt,font=\tiny] at (3.45,\y) {K};
      \draw[<->,thick,black!70] (1.9,0.86) to[bend left=30] node[above,font=\tiny]{so sánh} (3.2,1.4);"""
toado = minh_hoa % r"""\foreach \x in {0.3,1.1,1.9,2.7,3.5,4.3,5.1} {\node[draw=black!50,fill=black!6,minimum size=0.42cm,inner sep=0pt] at (\x,0.6) {}; \fill[red!70!black] (\x,0.6) circle (0.05);}
      \fill[black] (2.8,0.16) circle (0.09);
      \node[font=\tiny,anchor=west] at (0.05,1.35) {\textcolor{black}{$\bullet$} tọa độ chung của đơn vị \quad \textcolor{red!70!black}{$\bullet$} tọa độ từng tin};"""
F.append(r"""\begin{frame}{Vị trí cụ thể của từng BĐS trong đơn vị ảnh hưởng rõ đến giá}
  \begin{columns}[T]
    \column{0.47\textwidth}
    \footnotesize\textbf{Trong kiệt so với mặt tiền (Đà Nẵng)}\\[1mm]
    \centering@@KIET@@\\[1mm]
    \raggedright\scriptsize\parbox[t][2.6em]{\linewidth}{Chỉ so các tin trên cùng một đơn vị, sau khi tính đến diện tích, số tầng và các đặc điểm BĐS khác.}\\[1mm]
    \footnotesize
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}p{0.56\linewidth}cc@{}}
      \toprule
      & Đất & Nhà \\
      \midrule
      Số đơn vị dùng để so & 206 & 238 \\
      Giá/\mii{} trong kiệt thấp hơn mặt tiền & \textbf{36,9\%} & \textbf{37,3\%} \\
      \bottomrule
    \end{tabular*}\\[1mm]
    \tiny Kiệt/mặt tiền đọc từ mô tả, kiểm tay đúng 72–86\%.
    \column{0.49\textwidth}
    \footnotesize\textbf{Bộ tin rao thứ hai (TP. HCM), có tọa độ từng tin}\\[1mm]
    \centering@@TOADO@@\\[1mm]
    \raggedright\scriptsize\parbox[t][2.6em]{\linewidth}{Cùng một mô hình, chỉ khác thông tin vị trí đưa vào.}\\[1mm]
    \footnotesize
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}p{0.62\linewidth}cc@{}}
      \toprule
      Mô hình & R² & MdAPE \\
      \midrule
      Chỉ biết vị trí ở mức đơn vị & 0,847 & 23,8\% \\
      Tọa độ đúng của từng tin & 0,865 & 23,2\% \\
      \textbf{Thêm đặc trưng vị trí chi tiết (gần hẻm, cách đường lớn)} & \textbf{0,879} & \textbf{21,7\%} \\
      \bottomrule
    \end{tabular*}\\[1mm]
    \tiny Tập kiểm tra riêng của bộ này, 1.920 tin.
  \end{columns}
  \chan{TT4 Bảng 5, Bảng 7, Bảng 8, mục 2.4.2}{}
\end{frame}""".replace("@@KIET@@", kiet).replace("@@TOADO@@", toado))

# ===================== IV
F.append(r"""\section{Mô hình định giá}
\begin{frame}{Độ chính xác qua các phiên bản mô hình (nhà đất Đà Nẵng)}
  \vspace{3mm}
  \centering\footnotesize
  \renewcommand{\arraystretch}{1.12}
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
  \end{tabular}
  \chan{Báo cáo tổng kết Bảng 3; T2 Bảng 11; T4 Bảng 12}{}
\end{frame}""")

F.append(r"""\begin{frame}{Nội dung mô tả tin rao giúp tăng độ chính xác}
  \centering
  \begin{tikzpicture}[node distance=5mm]
    \node[sbox,text width=2.9cm,minimum height=0.95cm] (a) {Tiêu đề và mô tả, che mọi con số};
    \node[sbox,text width=2.9cm,minimum height=0.95cm,right=of a] (b) {TF-IDF (khoảng 50.000 cụm từ)};
    \node[sbox,text width=2.9cm,minimum height=0.95cm,right=of b] (c) {Ridge dự đoán ln(giá/\mii), out-of-fold};
    \node[hbox,font=\scriptsize,text width=3.1cm,minimum height=0.95cm,right=of c] (d) {Thêm cột giá ước tính từ mô tả vào LightGBM (v8)};
    \draw[arr] (a)--(b); \draw[arr] (b)--(c); \draw[arr] (c)--(d);
  \end{tikzpicture}\\[3mm]
  \begin{columns}[T]
    \column{0.52\textwidth}
    \raggedright
    \fcolorbox{black!35}{black!3}{\parbox{0.95\linewidth}{\scriptsize\textbf{Ví dụ: mô tả trước và sau khi che số}\\[1mm]
      \textit{Trước:} Nhà 2 tầng kiệt 18/42 Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng. - Khu an ninh dân trí cao, kiệt thoáng mát. - DT: 53.3m2, ngang 4.8m. - Công năng: PK, bếp, 3 PN (1 PN dưới), 2 WC, phòng thờ… - Giá: 3 tỷ 930 tr (TL nhẹ, bàn giao nhà sau 5 ngày).\\[1mm]
      \textit{Sau:} Nhà \so{} tầng kiệt \so{} Phan Kế Bính, Thuận Phước, Hải Châu, Đà Nẵng. - Khu an ninh dân trí cao, kiệt thoáng mát. - DT: \so{} ngang \so{} - Công năng: PK, bếp, \so{} PN \so{} PN dưới), \so{} WC, phòng thờ… - Giá: \so{} \dv{} \so{} \dv{} (TL nhẹ, bàn giao nhà sau \so{} ngày).\\[1mm]
      {\tiny \so: con số; \dv: đơn vị tiền hoặc diện tích.}}}
    \column{0.45\textwidth}
    \scriptsize\textbf{R² trước và sau khi thêm giá ước tính từ mô tả}\\[1mm]
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lccc@{}}
      \toprule
      & Đà Nẵng & TP. HCM & Hà Nội \\
      \midrule
      \multicolumn{4}{@{}l}{\textit{Xác thực chéo}} \\
      \quad Trước & 0,847 & 0,800 & 0,751 \\
      \quad Sau & \textbf{0,865} & \textbf{0,841} & \textbf{0,814} \\
      \multicolumn{4}{@{}l}{\textit{Tập kiểm tra cuối}} \\
      \quad Trước & 0,880 & 0,806 & 0,766 \\
      \quad Sau & \textbf{0,898} & \textbf{0,849} & \textbf{0,828} \\
      \bottomrule
    \end{tabular*}\\[3mm]
    \textbf{Mức tăng R² (Đà Nẵng, xác thực chéo)}\\[1mm]
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lc@{}}
      \toprule
      Mô tả thật của từng tin & \textbf{+0,018} \\
      Mô tả xáo ngẫu nhiên giữa các tin (placebo) & +0,0004 \\
      \bottomrule
    \end{tabular*}
  \end{columns}
  \chan{TT4 Bảng 6, Bảng 10, mục 2.4; T4 Bảng 12, 14, mục 5.4}{}
\end{frame}""")

F.append(r"""\begin{frame}{Các thay đổi khác đã thử không làm mô hình tốt hơn}
  \centering\vspace{5mm}
  \includegraphics[width=0.96\textwidth]{n_thay_doi.png}
  \chan{T3 mục 3.6, 3.7; T4 mục 5.3, 5.5}{}
\end{frame}""")

F.append(r"""\begin{frame}{Kết quả trên tập kiểm tra cuối}
  \centering\vspace{1mm}
  \includegraphics[width=0.90\textwidth]{n_ba_tp.png}\\[3mm]
  \footnotesize
  \begin{tabular}{@{}lccc@{}}
    \toprule
    Tập kiểm tra cuối & Đà Nẵng & TP. HCM & Hà Nội \\
    \midrule
    Số tin & 8.324 & 50.213 & 41.458 \\
    MdAE (triệu đồng/\mii) & 8,9 & 17,5 & 33,4 \\
    Giá rao trung vị (triệu đồng/\mii) & 84,0 & 129,6 & 250,0 \\
    \bottomrule
  \end{tabular}
  \chan{T4 Bảng 25, Bảng 27; TT4 Bảng 1, Bảng 10}{}
\end{frame}""")

# ===================== V
F.append(r"""\section{Hạn chế}
\begin{frame}{Thông tin cấp đơn vị chỉ còn tăng R² được khoảng 0,02}
  \begin{columns}[T]
    \column{0.45\textwidth}
    \footnotesize\textbf{Cách tính (ví dụ: 2 đơn vị, mỗi đơn vị 2 tin)}\\[1mm]
    \centering
    \begin{tikzpicture}[x=1cm,y=3.0cm]
      \draw[black!45] (0,0) -- (5.6,0); \node[font=\tiny,anchor=east] at (0,0) {sai số 0};
      \draw[structure.fg,very thick] (0.3,0.2) -- (1.5,0.2); \draw[structure.fg,very thick] (4.1,-0.3) -- (5.3,-0.3);
      \foreach \x/\y/\t in {0.65/0.3/+0{,}3,1.2/0.1/+0{,}1,4.45/-0.2/$-$0{,}2,5.0/-0.4/$-$0{,}4} {\fill[black] (\x,\y) circle[radius=1.6pt]; \node[font=\tiny,anchor=east] at (\x-0.07,\y) {\t};}
      \node[font=\tiny] at (0.9,-0.1) {Đơn vị A}; \node[font=\tiny] at (4.7,0.1) {Đơn vị B};
      \draw[decorate,decoration={brace,amplitude=2.5pt},structure.fg,thick] (1.7,0) -- (1.7,0.195) node[midway,right=3pt,font=\tiny,align=left,text=structure.fg]{mảnh chung của đơn vị};
      \draw[decorate,decoration={brace,amplitude=2pt},cam,thick] (1.7,0.205) -- (1.7,0.3) node[midway,right=3pt,font=\tiny,text=cam]{mảnh riêng của tin};
    \end{tikzpicture}\\[1.5mm]
    \raggedright\scriptsize Tọa độ, OSM, ảnh, mức giá khu vực giống nhau cho mọi tin trong đơn vị, nên chỉ sửa được mảnh chung.\\[1.5mm]
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lr@{}}
      \toprule
      Tổng bình phương sai số & 0,30 \\
      \quad phần mảnh riêng & 0,04 \\
      \quad phần mảnh chung & 0,26 \\
      Trừ nhiễu do đơn vị ít tin: 2 đơn vị × 0,02 & $-$0,04 \\
      \textbf{Mảnh chung sau khi trừ nhiễu} & \textbf{0,22} \\
      \bottomrule
    \end{tabular*}\\[1mm]
    {\tiny 0,02 = 0,04 / (4 tin $-$ 2 đơn vị): độ tản trong đơn vị. Trần R² = R² hiện tại + mảnh chung sau khi trừ nhiễu, chia cho tổng phương sai.}
    \column{0.52\textwidth}
    \centering
    \includegraphics[width=\linewidth]{n_tran.png}\\[1mm]
    \raggedright\tiny Mô hình cuối của mỗi thành phố, tính trên dự đoán out-of-fold. Đà Nẵng: phần giữa các đơn vị 0,021, khoảng tin cậy 95\% 0,018–0,024.
  \end{columns}
  \chan{T3 mục 3.4; T4 Bảng 13, Bảng 26}{}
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
  \small
  \begin{enumerate}\setlength{\itemsep}{3mm}
    \item \textbf{Vị trí là yếu tố ảnh hưởng lớn nhất đến giá/\mii.} Với LightGBM, R² tăng từ 0,445 lên 0,830 khi thêm thông tin vị trí. Các nguồn vị trí phần lớn trùng nhau; tọa độ và OSM có ích nhất ở khu vực ít tin rao. Trong cùng một đơn vị, vị trí cụ thể vẫn quan trọng: BĐS trong kiệt có giá/\mii{} thấp hơn mặt tiền khoảng 37\%, và tọa độ từng tin làm R² tăng từ 0,847 lên 0,879.
    \item \textbf{Ngoài vị trí, nội dung mô tả tin rao giúp tăng độ chính xác}: R² tăng 0,02–0,06 ở cả ba thành phố. Đổi sang XGBoost, ghép nhiều mô hình hay lọc bớt đặc trưng đều không cải thiện thêm.
    \item \textbf{Mô hình cuối ở Đà Nẵng} có MdAPE = 11,2\% và MdAE = 8,9 triệu đồng/\mii{} trên tập kiểm tra cuối, với giá rao trung vị 84 triệu đồng/\mii. Ở TP. HCM và Hà Nội, MdAPE khoảng 15\%.
  \end{enumerate}
  \vspace{3mm}
  \textbf{Để cải thiện cần:} dữ liệu của từng BĐS (địa chỉ hoặc tọa độ từng căn), giá giao dịch thật thay cho giá rao, và huấn luyện lại mô hình định kỳ.
\end{frame}""")
F.append(r"""\begin{frame}
  \centering\vspace{1.6cm}
  {\huge\bfseries\color{structure.fg} Cảm ơn anh chị đã lắng nghe}
\end{frame}""")
out = "% Bản ngắn v3 (dựng bằng lam_viec/tao_ban_ngan_v3.py). Biên dịch: xelatex SLIDE_TONG_KET_ngan_v3.tex (2 lần).\n" + dau + "\\begin{document}\n\n" + "\n\n% ----------------------------------------------------------------\n".join(F) + "\n\n\\end{document}\n"
open("SLIDE_TONG_KET_ngan_v3.tex", "w", encoding="utf-8", newline="").write(out.replace("\n", "\r\n"))
print("ok", out.count(r"\begin{frame}"))

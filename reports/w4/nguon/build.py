import re,os,sys,docx,subprocess
from docx.shared import Pt,Inches,RGBColor,Emu
from docx.enum.text import WD_COLOR_INDEX,WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
src,out=sys.argv[1],sys.argv[2]
tmp='/tmp/_pd.docx'
subprocess.run(['pandoc',src,'-f','markdown-auto_identifiers','-o',tmp],check=True)
d=docx.Document(tmp)
STY={st.name:st for st in d.styles if st.type==1}
FONT='Times New Roman'
def setfont(st,size=None,bold=None,italic=None,color=True):
    f=st.font; f.name=FONT
    rpr=st.element.get_or_add_rPr(); rf=rpr.find(qn('w:rFonts'))
    if rf is None: rf=OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ['w:ascii','w:hAnsi','w:eastAsia','w:cs']: rf.set(qn(a),FONT)
    for a in ['w:asciiTheme','w:hAnsiTheme','w:eastAsiaTheme','w:cstheme']:
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    if size: f.size=Pt(size)
    if bold is not None: f.bold=bold
    if italic is not None: f.italic=italic
    if color: f.color.rgb=RGBColor(0,0,0)
for st in d.styles:
    if st.type==1: setfont(st)
for n,sz in [('Normal',12),('Body Text',12),('First Paragraph',12),('Compact',12)]:
    if n in STY: setfont(STY[n],sz)
for n,sz in [('Heading 1',16),('Heading 2',14),('Heading 3',13),('Heading 4',12)]:
    st=STY[n]; setfont(st,sz,bold=True,italic=False)
    pf=st.paragraph_format; pf.space_before=Pt(12 if n!='Heading 4' else 8); pf.space_after=Pt(6); pf.keep_with_next=True
for n in ['Body Text','First Paragraph','Compact']:
    if n in STY:
        pf=STY[n].paragraph_format; pf.space_after=Pt(4); pf.space_before=Pt(0); pf.line_spacing=1.1
for s in d.sections:
    s.page_width=Emu(7772400); s.page_height=Emu(10058400)
    for m in ['left_margin','right_margin','top_margin','bottom_margin']: setattr(s,m,Inches(0.75 if os.environ.get('WIDE') and m in ('left_margin','right_margin') else 1))
# tables
def borders(tbl):
    tblPr=tbl._tbl.tblPr
    b=OxmlElement('w:tblBorders')
    for e in ['top','left','bottom','right','insideH','insideV']:
        x=OxmlElement('w:'+e); x.set(qn('w:val'),'single'); x.set(qn('w:sz'),'4'); x.set(qn('w:color'),'808080'); b.append(x)
    old=tblPr.find(qn('w:tblBorders'))
    if old is not None: tblPr.remove(old)
    tblPr.append(b)
    w=tblPr.find(qn('w:tblW'))
    if w is None: w=OxmlElement('w:tblW'); tblPr.append(w)
    w.set(qn('w:type'),'pct'); w.set(qn('w:w'),'5000')
import math
TOT=10080 if os.environ.get('WIDE') else 9360
def widths(t):
    n=len(t.columns); L=[0]*n
    for row in t.rows:
        for j,c in enumerate(row.cells[:n]):
            txt=c.text; L[j]=max(L[j],min(len(txt),90))
    w=[max(math.sqrt(x+4),2.2) for x in L]; S=sum(w)
    ws=[int(TOT*x/S) for x in w]; ws[-1]+=TOT-sum(ws); return ws
def setw(t):
    ws=widths(t); tblPr=t._tbl.tblPr
    w=tblPr.find(qn('w:tblW')); w.set(qn('w:type'),'dxa'); w.set(qn('w:w'),str(TOT))
    lay=OxmlElement('w:tblLayout'); lay.set(qn('w:type'),'fixed'); tblPr.append(lay)
    grid=t._tbl.tblGrid
    for g,x in zip(grid.findall(qn('w:gridCol')),ws): g.set(qn('w:w'),str(x))
    for row in t.rows:
        for c,x in zip(row.cells,ws):
            tcPr=c._tc.get_or_add_tcPr(); tw=tcPr.find(qn('w:tcW'))
            if tw is None: tw=OxmlElement('w:tcW'); tcPr.insert(0,tw)
            tw.set(qn('w:type'),'dxa'); tw.set(qn('w:w'),str(x))
for t in d.tables:
    borders(t); setw(t)
    if os.environ.get('CAP_CENTER'):
        jc=OxmlElement('w:jc'); jc.set(qn('w:val'),'center'); t._tbl.tblPr.append(jc)
    for i,row in enumerate(t.rows):
        trPr=row._tr.get_or_add_trPr()
        cs=OxmlElement('w:cantSplit'); trPr.append(cs)
        if i==0:
            th=OxmlElement('w:tblHeader'); trPr.append(th)
        for c in row.cells:
            if i==0:
                tcPr=c._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:color'),'auto'); sh.set(qn('w:fill'),'E7E6E6'); tcPr.append(sh)
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(0); p.paragraph_format.space_before=Pt(0); p.paragraph_format.line_spacing=1.0
                for r in p.runs:
                    r.font.size=Pt(9.5); r.font.name=FONT
                    if i==0: r.font.bold=True
# paragraphs: captions, placeholders, images
cap=re.compile(r'^(Bảng|Hình) \d+\.')
body=d.element.body
for p in list(d.paragraphs):
    t=p.text
    m=re.fullmatch(r'⟦HÌNH: ([^⟧]+)⟧.*',t.strip())
    if m:
        f=os.path.join(os.path.dirname(src),'figs',m.group(1))
        if os.path.exists(f):
            for r in p.runs: r._r.getparent().remove(r._r)
            from PIL import Image as _I
            _w,_h=_I.open(f).size; W=(7.0 if os.environ.get('WIDE') else 6.3); HM=(7.5 if os.environ.get('WIDE') else 5.8)
            if _h/_w*W>HM: W=HM*_w/_h
            p.add_run().add_picture(f,width=Inches(W))
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True
            continue
    if cap.match(t):
        p.paragraph_format.space_before=Pt(3); p.paragraph_format.space_after=Pt(10)
        for r in p.runs: r.font.size=Pt(10.5); r.font.italic=True
        k=re.match(r'^(Bảng|Hình) \d+\.',t).group(0)
        if os.environ.get('CAP_CENTER'):
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs: r.font.bold=False
        elif p.runs and p.runs[0].text.startswith(k): p.runs[0].font.bold=True  # bold the label
    for r in p.runs:
        if '⟦' in r.text or '⟧' in r.text: r.font.highlight_color=WD_COLOR_INDEX.YELLOW
# placeholders split across runs: highlight whole paragraph runs if contains ⟦
for p in d.paragraphs:
    if '⟦' in p.text:
        on=False
        for r in p.runs:
            if '⟦' in r.text: on=True
            if on: r.font.highlight_color=WD_COLOR_INDEX.YELLOW
            if '⟧' in r.text: on=False
for tb in d.tables:
    for row in tb.rows:
        for c in row.cells:
            for p in c.paragraphs:
                if '⟦' in p.text:
                    for r in p.runs: r.font.highlight_color=WD_COLOR_INDEX.YELLOW
# caption after table: keep table rows with next? set keep_with_next on last row paragraphs
for t in d.tables:
    for c in t.rows[-1].cells:
        for p in c.paragraphs: p.paragraph_format.keep_with_next=True
d.core_properties.author='Lê Việt Hoàng'; d.core_properties.title=(os.environ.get('DOC_TITLE') or 'Báo cáo tuần 4')
d.save(out)
print('saved',out)

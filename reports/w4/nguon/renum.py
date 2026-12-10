import re,sys
def renum(doc):
    prot={'Bảng 1 của báo cáo tuần 3':'@@P1@@','Hình 3 và mục 3.3 của tuần 3':'@@P2@@','Hình 4 tuần 3':'@@P3@@'}
    for a,b in prot.items(): doc=doc.replace(a,b)
    for kind in ['Bảng','Hình']:
        caps=re.findall(r'(?m)^%s (\d+|⟨\w+⟩)\.'%kind,doc)
        assert len(caps)==len(set(caps)),(kind,caps)
        mp={c:str(i+1) for i,c in enumerate(caps)}
        def f(m):
            k=m.group(1)
            if k not in mp: raise SystemExit(f'unmapped {kind} {k}')
            return f'{kind} §{mp[k]}§'
        doc=re.sub(r'%s (\d+|⟨\w+⟩)(?![\d,])'%kind,f,doc)
        doc=re.sub(r'§(\d+)§',r'\1',doc)
    for a,b in prot.items(): doc=doc.replace(b,a)
    return doc
if __name__=='__main__':
    p=sys.argv[1]; s=open(p,encoding='utf-8').read(); open(p,'w',encoding='utf-8').write(renum(s)); print('renumbered')

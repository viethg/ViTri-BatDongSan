import pandas as pd, difflib
t = pd.read_csv('results/w5/c0a_ten_du_an.csv', encoding='utf-8-sig')
t['tok'] = t.du_an_tin.str.split().map(frozenset)
print('so ten_goc > 1:', int((t.so_ten_goc > 1).sum()), '| tong tin cua chung:', int(t.so_tin[t.so_ten_goc > 1].sum()))
rows = []
for (tinh, quan), g in t.groupby(['tinh', 'quan_chinh']):
    g = g.reset_index(drop=True)
    for i in range(len(g)):
        for j in range(len(g)):
            if i == j: continue
            a, b = g.loc[i], g.loc[j]
            if len(b.tok) >= 2 and b.tok < a.tok:
                rows.append((tinh, quan, 'chua', a.du_an_tin, int(a.so_tin), b.du_an_tin, int(b.so_tin)))
            elif i < j and difflib.SequenceMatcher(None, a.du_an_tin, b.du_an_tin).ratio() >= 0.88:
                rows.append((tinh, quan, 'gan', a.du_an_tin, int(a.so_tin), b.du_an_tin, int(b.so_tin)))
c = pd.DataFrame(rows, columns=['tinh', 'quan', 'kieu', 'ten_a', 'tin_a', 'ten_b', 'tin_b'])
c.to_csv('results/w5/c0a_ung_vien_gop.csv', index=False, encoding='utf-8-sig')
print('so cap ung vien', len(c), c.kieu.value_counts().to_dict())
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400)
print(c.sort_values('tin_a', ascending=False).to_string(index=False))

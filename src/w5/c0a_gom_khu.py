import pandas as pd
SP = None  # chạy trong kho, đường dẫn tương đối
t = pd.read_csv('results/w5/c0a_ten_du_an.csv', encoding='utf-8-sig')
c = pd.read_csv('results/w5/c0a_ung_vien_gop.csv', encoding='utf-8-sig')
LOAI = {frozenset({'thu thiem zeit river', 'river thu thiem'})}          # hai dự án khác nhau
TRUNG = {('Hồ Chí Minh', 'contrexim copac square'): 'constrexim copac square',  # cùng dự án, viết khác
         ('Hồ Chí Minh', 'new hoang anh gia lai 3'): 'new saigon hoang anh gia lai 3'}
key = lambda tinh, ten: tinh + '||' + ten
par = {key(r.tinh, r.du_an_tin): key(r.tinh, r.du_an_tin) for r in t.itertuples()}
def f(x):
    while par[x] != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def u(a, b):
    a, b = f(a), f(b)
    if a != b: par[max(a, b)] = min(a, b)
n_loai = 0
for r in c.itertuples():
    if frozenset({r.ten_a, r.ten_b}) in LOAI: n_loai += 1; continue
    u(key(r.tinh, r.ten_a), key(r.tinh, r.ten_b))
# V: gộp các tên có tin V cùng đại đô thị
d = pd.read_parquet('data/processed/w5/df_cc_hn_hcm.parquet', columns=['id', 'tinh', 'du_an_tin'])
v = pd.read_parquet('data/processed/df_scope_vin.parquet', columns=['id', 'dai_do_thi'])
dv = d.merge(v, on='id')
dv = dv[dv.du_an_tin != '']
n_v = 0
for ddt, g in dv.groupby('dai_do_thi'):
    ks = [key(a, b) for a, b in g[['tinh', 'du_an_tin']].drop_duplicates().itertuples(index=False)]
    for k in ks[1:]: u(ks[0], k); n_v += 1
t['khu_goc'] = [f(key(r.tinh, r.du_an_tin)) for r in t.itertuples()]
# tên khu = tên có nhiều tin nhất trong nhóm
top = t.sort_values('so_tin', ascending=False).drop_duplicates('khu_goc').set_index('khu_goc').du_an_tin
t['khu'] = t.khu_goc.map(top)
t['du_an'] = [TRUNG.get((r.tinh, r.du_an_tin), r.du_an_tin) for r in t.itertuples()]
print('cap loai', n_loai, '| lien ket V', n_v, '| trung ten sua', len(TRUNG))
k = t.groupby(['tinh', 'khu']).agg(so_ten=('du_an_tin', 'size'), so_tin=('so_tin', 'sum'), quan=('quan_chinh', 'nunique')).reset_index()
print('so khu', len(k), k.groupby('tinh').size().to_dict(), '| khu >1 ten', int((k.so_ten > 1).sum()))
print('khu nhieu quan:', k[k.quan > 1].to_string(index=False))
print(k.sort_values('so_tin', ascending=False).head(25).to_string(index=False))
tong = t.groupby('tinh').so_tin.sum()
print('ty le tin cua khu lon nhat', (k.groupby('tinh').so_tin.max() / tong).round(4).to_dict())
t[['tinh', 'du_an_tin', 'du_an', 'khu', 'so_tin', 'quan_chinh', 'ty_le_la_V']].to_csv('data/labels/w5/khu_du_an.csv', index=False, encoding='utf-8-sig')

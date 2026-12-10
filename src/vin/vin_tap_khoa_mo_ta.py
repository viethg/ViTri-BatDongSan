# Vinhomes V15: phân tích MÔ TẢ trên tập khóa đã mở (người dùng yêu cầu). Không đổi mô hình, không chấm mô hình nào khác:
# tính lại đúng dự đoán c3 của V13 (cùng dữ liệu học, cột, tham số, seed), assert chỉ số tổng khớp results/vin/vin_tap_khoa.csv, rồi tách theo phân khu và
# theo "đại đô thị đã thấy / chưa thấy" (đại đô thị có / không có tin rõ phân khu khác trong phần học = phần CV rõ phân khu). Dự đoán từng tin chỉ trong bộ nhớ.
# Chỉ in mã (PK/ĐT). Phân khu < 30 tin chỉ báo n (như danh sách chấm).
# Chạy: python src/vin/vin_tap_khoa_mo_ta.py → results/vin/vin_tap_khoa_phan_khu.csv, results/vin/log_vin_tap_khoa_mo_ta.txt
import sys
sys.argv = ["vin_mo_hinh.py", "mo_ta"]
exec(open("src/vin/vin_mo_hinh.py", encoding="utf-8").read().split("KBS = [")[0])
sys.path.insert(0, "src/w2")
import g2_b1_lib as G
LG = open("results/vin/log_vin_tap_khoa_mo_ta.txt", "w", encoding="utf-8")
def noi(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LG, flush=True)
assert md5("data/lockbox/vin_lockbox_ids.csv") == "2fe70b3639dabc8a67c4cca2f034dd51"
kh = (S.tap == "khoa").values; tr, te = np.flatnonzero(cv & ro), np.flatnonzero(kh)
C3 = list(C0) + OSM
p = lgb.LGBMRegressor(**PARAMS_V4).fit(X.iloc[tr][C3].reset_index(drop=True), y[tr]).predict(X.iloc[te][C3].reset_index(drop=True))
yk = y[te]; a = np.abs(np.exp(p - yk) - 1); e = np.exp(p - yk) - 1
K = pd.read_csv("results/vin/vin_tap_khoa.csv", encoding="utf-8-sig").set_index("bac").loc["c3"]
assert abs(np.median(a) * 100 - K.MdAPE) < 1e-9 and abs(1 - ((yk - p) ** 2).sum() / ((yk - yk.mean()) ** 2).sum() - K.R2) < 1e-9, "không tái lập được c3 của V13"
noi(f"Tái lập c3 của V13: MdAPE {np.median(a) * 100:.4f}% (V13 {K.MdAPE:.4f}%), R² khớp. {len(te):,} tin tập khóa; học trên {len(tr):,} tin phần CV rõ phân khu.")
TD = pd.read_csv("data/labels/vin/toa_do_phan_khu.csv", encoding="utf-8-sig").set_index("phan_khu")
ma_pk, ma_dt = TD.ma_phan_khu.to_dict(), TD.drop_duplicates("dai_do_thi").set_index("dai_do_thi").ma_dai_do_thi.to_dict()
dt_hoc = pd.Series(S.dai_do_thi.values[tr]).value_counts()
dt_cr = pd.Series(S.dai_do_thi.values[cv & ~ro]).value_counts()
pk, dt, tinh = S.phan_khu.values[te], S.dai_do_thi.values[te], S.tinh.values[te]
thay = np.array([dt_hoc.get(d, 0) > 0 for d in dt])
rows = []
for k in pd.Series(pk).value_counts().index:
    m = pk == k; d = dt[m][0]
    r = dict(ma_phan_khu=ma_pk[k], ma_dai_do_thi=ma_dt[d], tinh=tinh[m][0], n=int(m.sum()), dai_do_thi_da_thay=bool(dt_hoc.get(d, 0) > 0),
             so_tin_hoc_cung_dai_do_thi=int(dt_hoc.get(d, 0)), so_tin_chua_ro_cung_dai_do_thi_phan_cv=int(dt_cr.get(d, 0)))
    if m.sum() >= 30: r.update(MdAPE=np.median(a[m]) * 100, MdPE=np.median(e[m]) * 100, PPE10=(a[m] < .1).mean() * 100)
    rows.append(r)
P = pd.DataFrame(rows); P.to_csv("results/vin/vin_tap_khoa_phan_khu.csv", index=False, encoding="utf-8-sig")
noi("\nTheo phân khu (c3; < 30 tin chỉ báo n):\n" + P.round(2).to_string(index=False))
gk, W = G.ma_tran_bs(S.nhom_pk.values[te])
noi("\nTheo nhóm đại đô thị (c3):")
for ten, m in [("đại đô thị đã thấy", thay), ("đại đô thị chưa thấy", ~thay)]:
    md = G.bs_trung_vi(a, gk, W, mask=m) * 100; mpe = G.bs_trung_vi(e, gk, W, mask=m) * 100; p10 = G.bs_tb((a < .1).astype(float), gk, W, mask=m) * 100
    yy, pp = yk[m], p[m]
    noi(f"  {ten}: n {int(m.sum()):,}, {len(set(pk[m]))} phân khu ({', '.join(sorted(ma_pk[x] for x in set(pk[m])))}) | MdAPE {np.median(a[m]) * 100:.2f}% "
        f"[{np.nanpercentile(md, 2.5):.2f}; {np.nanpercentile(md, 97.5):.2f}] | MdPE {np.median(e[m]) * 100:+.2f}% [{np.nanpercentile(mpe, 2.5):+.2f}; {np.nanpercentile(mpe, 97.5):+.2f}] | "
        f"PPE10 {(a[m] < .1).mean() * 100:.1f}% [{np.nanpercentile(p10, 2.5):.1f}; {np.nanpercentile(p10, 97.5):.1f}] | R² {1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum():.4f} | "
        f"phần trong tổng bình phương sai số {((yk - p) ** 2)[m].sum() / ((yk - p) ** 2).sum() * 100:.1f}%")
del p
LG.close()

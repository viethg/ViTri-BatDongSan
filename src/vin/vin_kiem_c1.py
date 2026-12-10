# Vinhomes V11: kiểm c1 (phép đo). (a) fold trong, (b) tỉ lệ trống, (c) c0/c1 theo nhóm đại đô thị đã thấy / chưa thấy. Chỉ phần CV.
# Chạy: python src/vin/vin_kiem_c1.py → results/vin/log_vin_kiem_c1.txt, results/vin/vin_kiem_c1.csv
import sys
sys.argv = ["vin_mo_hinh.py", "kiem"]
src = open("src/vin/vin_mo_hinh.py", encoding="utf-8").read()
exec(src.split("KBS = [")[0])                       # dùng đúng hàm của script mô hình (không chạy chế độ nào)
LOG2 = open("results/vin/log_vin_kiem_c1.txt", "w", encoding="utf-8")
def nói(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG2, flush=True)
k = "chinh"; rows = []
p0, p1 = doc("c0", k), doc("c1", k)
nhom_kt = np.full(len(S), "", dtype=object)
for f, tr, te in folds(k):
    a, b = te_feats(k, f, tr, te)
    A = pd.DataFrame(a, columns=TE); B = pd.DataFrame(b, columns=TE)
    for ten, M, idx in [("học", A, tr), ("kiểm tra", B, te)]:
        thay = M.n_dt_hoc.values > 0
        rows.append(dict(fold=f, tap=ten, n=len(idx), te_pk_trong=M.te_pk.isna().mean(), te_dt_trong=M.te_dt.isna().mean(), te_quan_trong=M.te_quan.isna().mean(),
                         n_pk_hoc_gt0=(M.n_pk_hoc > 0).mean(), dt_da_thay=thay.mean(),
                         pk_trung_hoc_kiem=len(set(S.phan_khu.values[tr]) & set(S.phan_khu.values[te])) if ten == "kiểm tra" else np.nan))
    nhom_kt[te] = np.where(B.n_dt_hoc.values > 0, "đại đô thị đã thấy", "đại đô thị chưa thấy")
T = pd.DataFrame(rows); T.to_csv("results/vin/vin_kiem_c1.csv", index=False, encoding="utf-8-sig")
nói("(a)+(b) theo fold (tỉ lệ):\n" + T.round(3).to_string(index=False))
nói("\n(a) mã: te_feats() dùng GroupKFold(5, shuffle, seed 42) với groups = KB['chinh']['nhom'] = nhom_pk (38 nhóm = 38 phân khu, không nhóm nối 2 phân khu; V3);"
    " tin học nhận giá trị từ LocationEncoder khớp trên 4/5 tin học (ngoài fold trong).")
m = KB[k]["m"]
nói("\n(c) c0, c1 theo nhóm tin kiểm tra:")
for g in ["đại đô thị đã thấy", "đại đô thị chưa thấy"]:
    mm = m & (nhom_kt == g); yy = y[mm]
    for bac, p in [("c0", p0), ("c1", p1)]:
        pp = p[mm]; r2 = 1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
        nói(f"  {g:22s} {bac}: n {int(mm.sum()):,} ({S.phan_khu.values[mm].tolist().__len__() and len(set(S.phan_khu.values[mm]))} phân khu) | R² {r2:.4f} | MdAPE {np.median(np.abs(np.exp(pp - yy) - 1)) * 100:.2f}% | "
            f"sai số TB {np.mean(pp - yy):+.3f} | SSE {((yy - pp) ** 2).sum():.1f}")
    nói(f"      phân khu: {', '.join(sorted(set(S.phan_khu.values[mm])))}")
LOG2.close()

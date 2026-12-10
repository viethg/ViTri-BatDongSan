# T7 (sổ việc tuần 3): nhãn tay 50 tin để đo độ chính xác của regex. Khai báo: decision_log.md điểm 149–155 (commit 593b6e8).
# Phép ĐO, không tính vào số phép thử. Chỉ PHẦN CV. Thống kê in ra chỉ trên phần CV (điểm 142).
# Chế độ "rut" (điểm dừng 1): rút 25 tin nhà + 25 tin đất, dựng src/w3/t7_gan_nhan.html, khóa data/labels/w3/t7_khoa.csv.
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t7_regex.py <chế độ>
import sys, json, re, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import git_commit, ROOT

MODE = sys.argv[1]
OUT, AUD = ROOT / "results/w3", ROOT / "data/labels/w3"
LOG = open(OUT / "log_t7_regex.txt", "a", encoding="utf-8")
TRUONG = ["frontage", "road_width", "floors", "bedrooms", "bathrooms"]
COT = {"frontage": ("re_frontage", "frontage_width_goc", "frontage_width"),
       "road_width": ("re_road_width", "road_width_goc", "road_width"),
       "floors": ("re_floors", "floor_count_goc", "floor_count"),
       "bedrooms": ("re_bedrooms", "bedroom_count_goc", "bedroom_count"),
       "bathrooms": ("re_bathrooms", "bathroom_count_goc", "bathroom_count")}


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T7 chế độ {MODE} | commit {git_commit()} =====")

if MODE == "rut":
    df = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["id", "name", "description", "property_type_name"])
    df["scope_row"] = np.arange(len(df))
    khoa_cuoi = set(pd.read_csv(ROOT / "W2/eval/lockbox_ids.csv").scope_row)
    cv = df[~df.scope_row.isin(khoa_cuoi)]
    assert len(cv) == 43187
    # loại trừ (điểm 149)
    bao_ve = set(pd.read_csv(ROOT / "results/w2/protected_ids.csv", encoding="utf-8-sig").id)
    g2 = set(re.findall(r"\br\d+\b", open(ROOT / "results/w2/audit/g2_vi_tri_doc.txt", encoding="utf-8").read()))
    loc = pd.read_parquet(ROOT / "data/interim/listing_location_p1.parquet")[["scope_row"]].merge(
        pd.read_parquet(ROOT / "results/w2/groups_p1.parquet")[["scope_row", "unit_cv"]], on="scope_row")
    t4u = set(pd.read_csv(AUD / "t4_khoa.csv", encoding="utf-8-sig").unit_id)
    t4 = set(loc[loc.unit_cv.isin(t4u) & ~loc.scope_row.isin(khoa_cuoi)].sort_values("scope_row").groupby("unit_cv").head(3).scope_row)
    loai = {"vùng phát triển regex": cv.scope_row % 5 == 0, "id được bảo vệ": cv.id.isin(bao_ve),
            "195 tin đọc tay thế hệ 2": cv.id.isin(g2), "tiêu đề đã hiện ở thẻ T4": cv.scope_row.isin(t4)}
    bo = np.zeros(len(cv), bool)
    for k, v in loai.items():
        say(f"Loại {k}: {int(v.sum()):,} tin phần CV (mới thêm {int((v.values & ~bo).sum()):,})")
        bo |= v.values
    say(f"Số id thế hệ 2 đọc được từ g2_vi_tri_doc.txt: {len(g2)}; số tin tiêu đề T4: {len(t4)}")
    F = cv[~bo].sort_values("scope_row").reset_index(drop=True)
    F["nhom"] = np.where(F.property_type_name == "Đất", "dat", "nha")
    say(f"Khung: {len(F):,} tin (nhà {int((F.nhom == 'nha').sum()):,}, đất {int((F.nhom == 'dat').sum()):,})")
    rng = np.random.default_rng(42)
    S = pd.concat([F[F.nhom == g].iloc[np.sort(rng.choice(int((F.nhom == g).sum()), 25, replace=False))] for g in ["nha", "dat"]]).reset_index(drop=True)
    S["ma_the"] = [f"tin_{i + 1:02d}" for i in np.argsort(np.random.default_rng(42).permutation(len(S)))]
    S = S.sort_values("ma_the").reset_index(drop=True)
    assert S.id.is_unique and not S.id.isin(bao_ve).any() and not S.id.isin(g2).any() and (S.scope_row % 5 != 0).all()
    # khóa: regex, cột gốc, hợp nhất (không đưa vào file gán)
    tf = pd.read_parquet(ROOT / "data/interim/tab_features_p1.parquet").set_index("scope_row")
    K = S[["ma_the", "id", "scope_row", "nhom", "property_type_name"]].copy()
    for f, (re_, goc, hn) in COT.items():
        for c, ten in [(re_, "regex"), (goc, "goc"), (hn, "hop_nhat")]:
            K[f"{f}_{ten}"] = tf.loc[S.scope_row, c].values
    K.to_csv(AUD / "t7_khoa.csv", index=False, encoding="utf-8-sig")
    cards = [dict(ma=r.ma_the, id=r.id, nhom=r.nhom, loai=r.property_type_name, tieu_de=str(r.name), mo_ta=str(r.description))
             for r in S.itertuples()]
    tpl = open(ROOT / "src/w3/t7_gan_nhan_mau.html", encoding="utf-8").read()
    assert tpl.count("/*DATA*/[]") == 1
    (ROOT / "src/w3/t7_gan_nhan.html").write_text(tpl.replace("/*DATA*/[]", json.dumps(cards, ensure_ascii=False)), encoding="utf-8")
    say(f"Mẫu: {len(S)} tin (nhà 25, đất 25); khóa data/labels/w3/t7_khoa.csv; file gán src/w3/t7_gan_nhan.html. Điểm dừng 1.")

if MODE == "cham":
    # Điểm dừng 2: chỉ số theo decision_log điểm 153–154. Không sửa regex.
    N_ = pd.read_csv(AUD / "t7_nhan.csv", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    K = pd.read_csv(AUD / "t7_khoa.csv", encoding="utf-8-sig")
    assert len(N_) == 50 and N_.ma_the.is_unique and set(N_.ma_the) == set(K.ma_the)
    D = K.merge(N_, on="ma_the", suffixes=("", "_nhan"))
    assert (D.id == D.id_nhan).all() and (D.nhom == D.nhom_nhan).all()
    df = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["id", "name", "description"]).set_index("id")
    D["van_ban"] = (df.loc[D.id, "name"].astype(str) + " . " + df.loc[D.id, "description"].astype(str)).values
    NHAN = {"frontage": "mat_tien", "road_width": "duong", "floors": "tang", "bedrooms": "phong_ngu", "bathrooms": "ve_sinh"}
    TEN = {"frontage": "Mặt tiền", "road_width": "Độ rộng đường", "floors": "Số tầng (tin không có lửng)", "bedrooms": "Phòng ngủ", "bathrooms": "Phòng vệ sinh"}
    MET = {"frontage", "road_width"}
    KW = {"frontage": r"mặt tiền|ngang|\bmt\b|x\s*\d", "road_width": r"đường|kiệt|hẻm|ngõ|lộ giới", "floors": r"tầng|lầu|tấm|\bmê\b|trệt|lửng|cấp 4",
          "bedrooms": r"phòng ngủ|\bpn\b|ngủ", "bathrooms": r"vệ sinh|\bwc\b|toilet|tắm|\bvs\b"}
    num = lambda s: pd.to_numeric(pd.Series(s).astype(str).str.strip().str.replace(",", ".", regex=False).replace("", np.nan), errors="coerce").values
    bool_ = lambda s: pd.Series(s).astype(str).str.lower().eq("true").values

    def wilson(k, n, z=1.959964):
        if n == 0: return np.nan, np.nan
        p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
        return c - h, c + h

    def khop(f, a, b):
        return np.abs(a - b) <= 0.1 + 1e-9 if f in MET else (a == b)

    def ba_ti_le(f, L, R):
        co_l, co_r = ~np.isnan(L), ~np.isnan(R)
        both = co_l & co_r
        k_dung = int(khop(f, L[both], R[both]).sum()); n_dung = int(both.sum())
        k_bs = int((co_l & ~co_r).sum()); n_bs = int(co_l.sum())
        k_dt = int((~co_l & co_r).sum()); n_dt = int((~co_l).sum())
        return (k_dung, n_dung), (k_bs, n_bs), (k_dt, n_dt)

    def doc(k, n):
        if n == 0: return "không có tin"
        p = k / n; lo, hi = wilson(k, n)
        if p >= 0.90: return "đạt"
        if p < 0.85 and hi < 0.90: return "kém rõ rệt"
        return "chưa rõ"

    def doan(text, f, vals, w=55):
        t = text.replace("\n", " ")
        pos = [m.start() for m in re.finditer(KW[f], t, flags=re.I)]
        for v in vals:
            if v == v:
                s = (f"{v:g}").replace(".", "[.,]")
                pos += [m.start() for m in re.finditer(rf"(?<![\d.,]){s}(?![\d])", t)]
        pos = sorted(set(pos))[:2]
        return " … ".join(t[max(0, p - w):p + w] for p in pos) if pos else t[:110]

    rows, sai = [], []
    for f, col in NHAN.items():
        G = D if f in MET else D[D.nhom == "nha"]
        hoi = bool_(G[f"{col}_hoi"])
        lung = bool_(G["co_lung"]) if f == "floors" else np.zeros(len(G), bool)
        dung_cho = ~hoi & ~lung
        L = num(G[col])[dung_cho]
        for nguon, cc in [("regex", f"{f}_regex"), ("hợp nhất (mô tả)", f"{f}_hop_nhat")]:
            R = G[cc].values.astype(float)[dung_cho]
            (kd, nd), (kb, nb), (kt, nt) = ba_ti_le(f, L, R)
            r = dict(truong=TEN[f], nguon=nguon, so_tin=int(dung_cho.sum()), so_o_hoi=int(hoi.sum()), so_tin_lung=int(lung.sum()) if f == "floors" else 0)
            for ten, k, n in [("doc_dung", kd, nd), ("bo_sot", kb, nb), ("doc_thua", kt, nt)]:
                lo, hi = wilson(k, n)
                r |= {f"{ten}_k": k, f"{ten}_n": n, f"{ten}_pct": k / n * 100 if n else np.nan, f"{ten}_lo": lo * 100, f"{ten}_hi": hi * 100}
            r["doc_theo_luat"] = doc(kd, nd) if nguon == "regex" else "mô tả"
            rows.append(r)
        # danh sách regex sai (đọc sai, bỏ sót, đọc thừa) trên các tin được chấm
        Gs = G[dung_cho]
        Rr = Gs[f"{f}_regex"].values.astype(float)
        for (_, g), l, rr in zip(Gs.iterrows(), L, Rr):
            loai = None
            if l == l and rr == rr and not khop(f, np.array([l]), np.array([rr]))[0]: loai = "đọc sai"
            elif l == l and rr != rr: loai = "bỏ sót"
            elif l != l and rr == rr: loai = "đọc thừa"
            if loai:
                sai.append(dict(ma_the=g.ma_the, id=g.id, truong=TEN[f], loai=loai, nhan=l, regex=rr, doan_mo_ta=doan(g.van_ban, f, [l, rr])))
    # số tầng có lửng: hai quy ước, chỉ mô tả
    Gn = D[D.nhom == "nha"]
    lung = bool_(Gn["co_lung"]) & ~bool_(Gn["tang_hoi"])
    Lg = num(Gn["tang"])[lung]; Rg = Gn["floors_regex"].values.astype(float)[lung]
    lung_rows = [dict(ma_the=m_, nhan_khong_ke_lung=l, regex=rr, khop_lung_0_5=bool(rr == l + 0.5), khop_lung_1=bool(rr == l + 1),
                      doan_mo_ta=doan(t, "floors", [l, rr])) for m_, l, rr, t in zip(Gn.ma_the[lung], Lg, Rg, Gn.van_ban[lung])]
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "t7_regex.csv", index=False, encoding="utf-8-sig")
    S_ = pd.DataFrame(sai); S_.to_csv(OUT / "t7_regex_sai.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(lung_rows).to_csv(OUT / "t7_regex_lung.csv", index=False, encoding="utf-8-sig")
    f1 = lambda v: "—" if v != v else f"{v:.1f}"
    for r in T.itertuples():
        say(f"{r.truong} [{r.nguon}] (tin chấm {r.so_tin}, ô ? {r.so_o_hoi}{', có lửng ' + str(r.so_tin_lung) if r.truong.startswith('Số tầng') else ''}): "
            f"đọc đúng {r.doc_dung_k}/{r.doc_dung_n} = {f1(r.doc_dung_pct)}% [{f1(r.doc_dung_lo)}; {f1(r.doc_dung_hi)}]; "
            f"bỏ sót {r.bo_sot_k}/{r.bo_sot_n} = {f1(r.bo_sot_pct)}% [{f1(r.bo_sot_lo)}; {f1(r.bo_sot_hi)}]; "
            f"đọc thừa {r.doc_thua_k}/{r.doc_thua_n} = {f1(r.doc_thua_pct)}% [{f1(r.doc_thua_lo)}; {f1(r.doc_thua_hi)}] → {r.doc_theo_luat}")
    say(f"Số tầng có lửng (mô tả): {lung_rows}")
    say(f"Tin regex đọc sai / bỏ sót / đọc thừa: {len(S_)} dòng → results/w3/t7_regex_sai.csv. Điểm dừng 2.")

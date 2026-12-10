# w5 Bước 0a (giao việc docs/giao_viec/20261204_w5_b0a.md; decision_log.md điểm 426): phễu chung cư Hà Nội + TP. HCM.
# Phễu + luật C CHÉP từ src/vin/vin_pham_vi.py (dòng 21–29, 46–77, 79, 97). KHÔNG import vin_pham_vi.py / vin_dem.py
# (chúng mở log ghi đè và ghi data/lockbox/ ngay khi nạp). Script này chỉ chuẩn bị dữ liệu: không gán dự án cuối,
# không tọa độ, không chia tập, không đo hiệu ứng; không in giá theo nhóm (chỉ trung vị giá/m² toàn tỉnh để kiểm phễu).
# Chạy từ thư mục gốc:  python src/w5/c0a_pheu_cc.py
#   → data/processed/w5/df_cc_hn_hcm.parquet (sau luật C), data/processed/w5/df_cc_hn_hcm_nodedup.parquet (trước, có nhom_C),
#     results/w5/c0a_ten_du_an.csv, results/w5/c0a_pheu.csv, results/w5/log_c0a.txt
import glob, hashlib, os, re, sys, unicodedata
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, "src/lib")
import p1_lib as L
from street_norm import norm_key

TINH_DS = ["Hà Nội", "Hồ Chí Minh"]
CC = "Căn hộ chung cư"
OUT_DIR, RES_DIR = Path("data/processed/w5"), Path("results/w5")
F_KC, F_D = OUT_DIR / "df_cc_hn_hcm.parquet", OUT_DIR / "df_cc_hn_hcm_nodedup.parquet"
F_TEN, F_PHEU, F_LOG = RES_DIR / "c0a_ten_du_an.csv", RES_DIR / "c0a_pheu.csv", RES_DIR / "log_c0a.txt"
LOG = None

def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

# ---------- chép nguyên vin_pham_vi.py dòng 21–29 ----------
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
kt = lambda x: re.sub(r"[^a-z0-9]+", " ", bo_dau(x)).strip()
def norm_proj(x):   # chép nguyên vin_dem.py
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang|ha noi|hanoi|ho chi minh|hcm|tphcm|sai gon)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
QC = r"mở\s*bán|booking|giỏ\s*hàng|ra\s*mắt|nhận\s*đặt\s*chỗ|giá\s*(?:chỉ\s*)?từ|quỹ\s*căn|suất\s*ngoại\s*giao"

# ---------- pheu(): chép vin_pham_vi.py dòng 61–77; sửa: trả cả d (trước khử trùng lặp) và kc, kèm số từng bước ----------
def pheu(raw):
    m1 = ~L.is_rent(raw["name"]); m3 = m1 & (raw.price_vnd > 0) & (raw.area > 0)
    m4 = m3 & ~L.blank(raw.ward_name) & (~L.blank(raw.street_name) | ~L.blank(raw.project_name)); m5 = m4 & (raw.ppm >= 0.5) & (raw.ppm <= 1500)
    d = raw[m5].reset_index(drop=True); N = len(d)
    d["vt"] = d.district_name.fillna("").map(NFC) + "|" + d.ward_name.map(NFC)
    d["street_key"] = d.street_name.fillna("").map(lambda s: norm_key(NFC(s)) if NFC(s) else "")
    d["du_an_tin"] = d.project_name.fillna("").map(lambda x: norm_proj(x) if NFC(x) else "")
    d["don_vi_tin"] = np.where(d.du_an_tin != "", "da:" + d.du_an_tin, "dv:" + d.street_key + "|" + d.vt)
    title = d["name"].map(L.norm_title); desc = d.description.map(lambda s: L.norm_text(s, keep_digits=True))
    lab = L.components(N, [[(t, p, a) if t else None for t, p, a in zip(title, d.price_vnd, d.area)],
                           [(x, int(np.floor(a))) if len(x) >= 50 else None for x, a in zip(desc, d.area)],
                           [(x, int(np.floor(a + 0.5))) if len(x) >= 50 else None for x, a in zip(desc, d.area)],
                           list(zip(d.don_vi_tin, d.price_vnd, d.area))])
    d["nhom_C"] = lab
    kc = d.sort_values("published_at", kind="stable").drop_duplicates("nhom_C", keep="last").reset_index(drop=True)
    kc["n_ban_sao"] = kc.nhom_C.map(d.nhom_C.value_counts()).values
    d["n_ban_sao"] = d.nhom_C.map(d.nhom_C.value_counts()).values
    buoc = [("0 căn hộ chung cư toàn tỉnh", len(raw), ""),
            ("1 bỏ tin thuê", int(m1.sum()), "tiêu đề bắt đầu bằng cho thuê/cần thuê/thuê và không có bán/sang nhượng/chuyển nhượng (L.is_rent)"),
            ("2 giá > 0 và diện tích > 0", int(m3.sum()), "giá hoặc diện tích trống, không đọc được số, hoặc ≤ 0"),
            ("3 có phường và (đường hoặc tên dự án)", int(m4.sum()), "thiếu phường, hoặc thiếu cả đường lẫn tên dự án"),
            ("4 giá/m² trong [0,5; 1.500] triệu", int(m5.sum()), "giá/m² ngoài khoảng (nhập sai đơn vị, giá thỏa thuận ...)"),
            ("5 khử trùng lặp luật C", len(kc), "cùng nhóm luật C (tiêu đề+giá+dt; mô tả ≥ 50 ký tự + dt hai cách làm tròn; đơn vị/dự án+giá+dt): giữ tin đăng sau cùng")]
    return d, kc, buoc

def them_cot(x, tinh, id_v):
    x["id"] = "v" + x.g.astype(str)
    x["tinh"] = tinh
    x["quan"] = tinh + "|" + x.district_name.fillna("").map(NFC)
    x["y"] = np.log(x.ppm)
    x["thang"] = x.published_at.dt.strftime("%Y-%m")
    x["quang_cao"] = (x["name"].fillna("") + " . " + x.description.fillna("")).map(lambda s: NFC(s).lower()).str.contains(QC, regex=True).astype(int)
    x["la_V"] = x.id.isin(id_v)
    x["vin_ten"] = x.k.str.contains("vinhome") | ((x.k == "") & x["name"].fillna("").map(bo_dau).str.contains("vinhome"))   # luật dòng 79
    return x

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def main():
    global LOG
    OUT_DIR.mkdir(parents=True, exist_ok=True); RES_DIR.mkdir(parents=True, exist_ok=True)
    LOG = open(F_LOG, "w", encoding="utf-8")
    say("===== w5 Bước 0a: phễu chung cư Hà Nội + TP. HCM (phễu + luật C của luồng vin) =====")
    SHARDS = sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")))
    assert len(SHARDS) == 10
    COLS = list(pq.read_schema(SHARDS[0]).names)   # giữ đủ 19 cột gốc (vin_pham_vi đọc 16; 3 cột thêm không dùng trong phễu)
    say(f"Cột gốc đọc: {len(COLS)}")

    # ---- đọc: cách của vin_pham_vi.py dòng 49–59, cho hai tỉnh; đồng thời đếm 'chung cư mini' ở loại khác (mục 3.6) ----
    pat_mini = re.compile(r"\b(?:chung cu mini|ccmn)\b")
    mini = Counter(); mini_cc = Counter(); n_tinh_loai = Counter()
    parts = {t: [] for t in TINH_DS}; cnt = Counter(); off = 0; tinh_cua_g = []
    for f in SHARDS:
        t = pq.read_table(f, columns=["province_name", "property_type_name", "name"]).to_pandas()
        pv = t.province_name.astype(str).values
        tab = pq.read_table(f, columns=COLS)
        gtinh = np.full(len(t), "", dtype=object)
        for tinh in TINH_DS:
            m = pv == tinh; gtinh[m] = tinh
            loc = np.full(len(t), -1); loc[m] = cnt[tinh] + np.arange(m.sum()); cnt[tinh] += int(m.sum())
            pos = np.flatnonzero(m & (t.property_type_name == CC).values)
            r = tab.take(pos).to_pandas(); r["g"] = off + pos; r["chi_so_tinh"] = loc[pos]
            parts[tinh].append(r)
            # đếm 'chung cư mini' / 'ccmn' trong tiêu đề (bỏ dấu), mọi loại bất động sản của tỉnh, trước phễu
            sub = t[m]
            hit = sub["name"].fillna("").map(lambda s: pat_mini.search(kt(s)) is not None)
            for loai, n in sub.property_type_name.fillna("(trống)")[hit.values].value_counts().items():
                (mini_cc if loai == CC else mini)[(tinh, loai)] += int(n)
            for loai, n in sub.property_type_name.fillna("(trống)").value_counts().items():
                n_tinh_loai[(tinh, loai)] += int(n)
        tinh_cua_g.append(gtinh); off += len(t); del tab
    tinh_cua_g = np.concatenate(tinh_cua_g)
    say(f"Bộ dữ liệu gốc: {off:,} tin")

    # ---- cờ V: id của df_scope_vin (chỉ đọc cột id) ----
    id_v = set(pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["id"]).id.astype(str))
    gv = np.array([int(s[1:]) for s in id_v])
    tv = Counter(tinh_cua_g[gv]); tv = {(k if k else "tỉnh khác"): v for k, v in tv.items()}
    say(f"df_scope_vin: {len(id_v):,} id; theo tỉnh (suy từ chỉ số dòng toàn cục): " + "; ".join(f"{k} {v:,}" for k, v in sorted(tv.items())))

    PHEU, KC, D = [], [], []
    for tinh in TINH_DS:
        R = pd.concat(parts[tinh], ignore_index=True); parts[tinh] = None
        R["price_vnd"] = pd.to_numeric(R["price"], errors="coerce"); R["published_at"] = pd.to_datetime(R["published_at"], format="ISO8601", errors="coerce")
        R["ppm"] = R.price_vnd / R.area / 1e6; R["k"] = R.project_name.fillna("").map(kt)
        d, kc, buoc = pheu(R); del R
        say(f"\n--- {tinh}: phễu ---")
        truoc = None
        for ten, n, ly_do in buoc:
            loai = (truoc - n) if truoc is not None else 0
            if truoc is None: say(f"  {ten}: {n:,}")
            else: say(f"  {ten}: trước {truoc:,} → sau {n:,}, loại {loai:,} ({loai / truoc:.2%}); lý do: {ly_do}")
            PHEU.append(dict(tinh=tinh, buoc=ten, truoc=truoc if truoc is not None else n, sau=n, loai=loai, ly_do=ly_do)); truoc = n
        d = them_cot(d, tinh, id_v); kc = them_cot(kc, tinh, id_v)
        assert kc.id.is_unique and d.id.is_unique
        nv = int(kc.vin_ten.sum())
        say(f"  Sau luật C: {len(kc):,} tin; nhóm luật C có ≥ 2 bản: {int((kc.n_ban_sao >= 2).sum()):,} ({(kc.n_ban_sao >= 2).mean():.1%})")
        say(f"  'vinhome' theo luật dòng 79 (cột dự án, hoặc tiêu đề khi cột trống): {nv:,}")
        say(f"  la_V (id có trong df_scope_vin): {int(kc.la_V.sum()):,}; trong đó vin_ten {int((kc.la_V & kc.vin_ten).sum()):,}, không vin_ten {int((kc.la_V & ~kc.vin_ten).sum()):,}; "
            f"vin_ten nhưng không la_V {int((~kc.la_V & kc.vin_ten).sum()):,}")
        say(f"  la_V trên bản trước khử trùng lặp: {int(d.la_V.sum()):,} (tin bản sao của nhóm có tin V được giữ không tự mang cờ)")
        say(f"  Có tên dự án (du_an_tin khác rỗng): {int((kc.du_an_tin != '').sum()):,} ({(kc.du_an_tin != '').mean():.1%}); số du_an_tin khác nhau {kc.du_an_tin[kc.du_an_tin != ''].nunique():,}")
        say(f"  Tháng đăng: {kc.thang.nunique()} tháng ({kc.thang.min()} → {kc.thang.max()}); thiếu ngày đăng {int(kc.thang.isna().sum()):,}")
        say(f"  Cờ quảng cáo: {int(kc.quang_cao.sum()):,} ({kc.quang_cao.mean():.1%})")
        say(f"  Trung vị giá/m² toàn tỉnh (kiểm phễu): {kc.ppm.median():.1f} triệu đồng/m²")
        miss = {s for s in id_v if tinh_cua_g[int(s[1:])] == tinh} - set(kc.id)
        say(f"  id df_scope_vin thuộc {tinh} mà không có trong bản sau luật C: {len(miss):,}")
        KC.append(kc); D.append(d)

    kc = pd.concat(KC, ignore_index=True); d = pd.concat(D, ignore_index=True); del KC, D
    # kiểm tiêu chí
    hn, hcm = kc[kc.tinh == "Hà Nội"], kc[kc.tinh == "Hồ Chí Minh"]
    say("\n--- Kiểm tiêu chí (mục 5 file giao việc) ---")
    ok1 = len(hn) == 102509 and int(hn.vin_ten.sum()) == 11024
    say(f"  Hà Nội: {len(hn):,} (cần 102.509), vinhome {int(hn.vin_ten.sum()):,} (cần 11.024) → {'ĐẠT' if ok1 else 'KHÔNG ĐẠT'}")
    lech = (len(hcm) - 70300) / 70300
    say(f"  TP. HCM: {len(hcm):,} (khoảng 70.300; lệch {lech:+.2%}, ngưỡng ±0,5%) → {'ĐẠT' if abs(lech) <= 0.005 else 'KHÔNG ĐẠT'}")
    say(f"  Cờ V: Hà Nội {int(hn.la_V.sum()):,} (BAO_CAO_VIN: 11.519), TP. HCM {int(hcm.la_V.sum()):,} (6.055) → "
        f"{'ĐẠT' if int(hn.la_V.sum()) == 11519 and int(hcm.la_V.sum()) == 6055 else 'LỆCH'}")
    say(f"  Tổng sau luật C: {len(kc):,}; trước khử trùng lặp: {len(d):,}")

    # ---- mục 3.6: đếm 'chung cư mini' / 'ccmn' trong tiêu đề ----
    say("\n--- Tiêu đề có 'chung cư mini' hoặc 'ccmn' (bỏ dấu; trước phễu), loại bất động sản khác 'Căn hộ chung cư' ---")
    for tinh in TINH_DS:
        rows = sorted([(l, n) for (t, l), n in mini.items() if t == tinh], key=lambda z: -z[1])
        say(f"  {tinh}: tổng {sum(n for _, n in rows):,}")
        for l, n in rows: say(f"    {l}: {n:,} / {n_tinh_loai[(tinh, l)]:,} tin của loại ({n / n_tinh_loai[(tinh, l)]:.2%})")
        say(f"    (tham khảo) trong 'Căn hộ chung cư': {mini_cc[(tinh, CC)]:,} / {n_tinh_loai[(tinh, CC)]:,} tin")
    cc_mini = kc.name.fillna("").map(lambda s: pat_mini.search(kt(s)) is not None)
    say("  (tham khảo) trong bản chung cư sau luật C: " + "; ".join(f"{t} {int(cc_mini[kc.tinh == t].sum()):,}" for t in TINH_DS))

    # ---- mục 3.5: bảng tên dự án thô (bản sau luật C; không có giá) ----
    P = kc[kc.du_an_tin != ""].copy()
    P["ten_goc"] = P.project_name.fillna("").map(NFC)
    rows = []
    for (tinh, da), g in P.groupby(["tinh", "du_an_tin"], sort=False):
        n = len(g); q = g.district_name.fillna("").map(NFC).value_counts(); ph = g.vt.value_counts(); tg = g.ten_goc.value_counts()
        r = dict(tinh=tinh, du_an_tin=da, so_tin=n, so_phuong=g.vt.nunique(),
                 quan_chinh=q.index[0], ty_le_quan_chinh=round(q.iloc[0] / n, 4), phuong_chinh=ph.index[0], ty_le_phuong_chinh=round(ph.iloc[0] / n, 4))
        for i in range(3):
            r[f"ten_goc_{i + 1}"] = tg.index[i] if i < len(tg) else ""; r[f"so_tin_ten_{i + 1}"] = int(tg.iloc[i]) if i < len(tg) else 0
        r["so_ten_goc"] = len(tg); r["ty_le_la_V"] = round(g.la_V.mean(), 4)
        rows.append(r)
    T = pd.DataFrame(rows).sort_values(["so_tin", "tinh", "du_an_tin"], ascending=[False, True, True]).reset_index(drop=True)
    assert not any(c in T.columns for c in ["price", "price_vnd", "ppm", "y"])
    T.to_csv(F_TEN, index=False, encoding="utf-8-sig")
    say(f"\n--- Bảng tên dự án thô: {len(T):,} dòng (Hà Nội {int((T.tinh == 'Hà Nội').sum()):,}; TP. HCM {int((T.tinh == 'Hồ Chí Minh').sum()):,}) ---")
    for t in TINH_DS:
        Tt = T[T.tinh == t]
        say(f"  {t}: dự án ≥ 30 tin {int((Tt.so_tin >= 30).sum()):,} (phủ {Tt.so_tin[Tt.so_tin >= 30].sum():,} tin); ≥ 10 tin {int((Tt.so_tin >= 10).sum()):,}; "
            f"1 tin {int((Tt.so_tin == 1).sum()):,}; quận chính < 80% số tin: {int((Tt.ty_le_quan_chinh < 0.8).sum()):,}")

    pd.DataFrame(PHEU).to_csv(F_PHEU, index=False, encoding="utf-8-sig")
    kc.to_parquet(F_KC, index=False); d.to_parquet(F_D, index=False)
    say(f"\nCột ({len(kc.columns)}): {', '.join(kc.columns)}")
    say("\n--- md5 đầu ra ---")
    for p in [F_KC, F_D, F_TEN, F_PHEU, Path("src/w5/c0a_pheu_cc.py")]:
        say(f"  {md5(p)}  {p.as_posix()}  ({p.stat().st_size:,} byte)")
    LOG.close()

if __name__ == "__main__":
    main()

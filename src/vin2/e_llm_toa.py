# vin2_e E3: LLM bóc tòa / cụm tòa / tầng / mã căn cho tin V (phần CV, không đụng tập kiểm tra cuối) mà regex (d_boc) không ra tòa.
# Luồng như w5 bước 1c (src/w5/c1c_or_tra_phi.py): OpenRouter trả phí, deepseek/deepseek-v4.1-flash-1017, ghim một nhà cung cấp, tắt dự phòng,
# tắt reasoning; khóa đọc từ .env/biến môi trường (không in, không ghi). Số điện thoại che bằng llm_khach.che trước khi gửi.
# An toàn khi mất điện/mạng: mỗi lô 50 tin ghi một tệp (tạm → os.replace) ngay khi xong; chạy lại chỉ gọi lô chưa có tệp; lỗi mạng/HTTP 5xx → chờ, thử lại, không đánh dấu xong.
# Chi phí: chạy thử 2 lô (100 tin) → ước tính toàn bộ; ≥ 1 USD → dừng, trả "cho_hoi"; < 1 USD → chạy hết, trần cứng 1 USD (cộng dồn, tệp chi_phi.json).
import json, re, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
import sys; sys.path.insert(0, "src/w5"); sys.path.insert(0, "src/vin2")
import llm_khach as K
import boc_toa_tang as B
import e_chung as C
MO_HINH, NHA = "deepseek/deepseek-v4.1-flash-1017", "sail-research/fp4"
EXTRA = {"provider": {"order": [NHA], "allow_fallbacks": False}, "reasoning": {"enabled": False}}
TRAN, CO_LO, MOI_LUOT, LUONG = 1.0, 50, 25, 3
D = C.OUT / "e_llm"; F_CP, F_UOC, F_DUNG = D / "chi_phi.json", D / "uoc_tinh.json", D / "DUNG"
F_KQ = C.OUT / "e_llm_toa.parquet"
CUM = {"Vinhomes Ocean Park": {"S1", "S2"}, "Vinhomes Smart City": {"S1", "S2", "S3", "S4"}}

HUONG_DAN = """Bạn đọc tin rao bán căn hộ chung cư trong các đại đô thị. Mỗi tin có dòng [ĐĐT: …; PK: …] cho biết đại đô thị, phân khu.
Với MỖI tin, bóc thông tin của CĂN ĐANG BÁN:
- "toa": mã tòa/tháp/block của căn, viết ngắn như tin viết (ví dụ "S2.17", "GS3", "SA5", "TC1", "BS8", "GH3", "T10", "R1", "W2", "A1", "P6", "L3").
  Tên có số thì đổi về mã: Landmark 81 → "L81", Landmark 3 → "L3", Park 6 → "P6", Central 2 → "C2", Aqua 1 → "A1", Lux 6 → "LUX6", Zurich 1 → "ZR1", Paris 6 → "PR6", Beverly 2 → "BE2", Sakura 3 → "SA3", Miami 5 → "GS5", Canopy 1 → "TC1", Glory Heights 3 → "GH3", Park Hill 5 → "P5".
- "cum_toa": chỉ khi tin nêu cụm (ví dụ "Sapphire 1", "S2") mà KHÔNG có số phân tòa; khi đó để trống "toa".
- "tang": số tầng của căn (số nguyên; "12A" ghi "12A"). "lầu N" → N.
- "ma_can": mã căn đầy đủ nếu tin ghi (ví dụ "S2.17-1508", "GS3-2010").
- "nhieu_can": "co" nếu tin bán nhiều căn mà không có một căn chính.
Quy tắc:
1. Chỉ lấy của chính căn đang bán. Tòa/tầng nhắc trong giới thiệu dự án, tiện ích (hồ bơi tầng 3, TTTM tầng 1–4), văn phòng môi giới, căn khác → bỏ.
2. Tin liệt kê nhiều căn, không có căn chính → nhieu_can = "co", để trống các trường khác. Có một căn chính (tiêu đề, giá chính) kèm "giỏ hàng" căn khác → lấy căn chính.
3. Không lấy tầng từ khoảng ("tầng 16–20"), từ mã bị che số ("12xx", "1x05"), từ số điện thoại. "Tầng trung", "tầng cao" không phải số → bỏ.
4. "view Landmark 81", "nhìn ra tòa X", "hướng về tháp Y" là cảnh nhìn, KHÔNG phải tòa của căn.
5. Tầng 1, 2, 3 chỉ ghi khi tin viết rõ "tầng 1/2/3" cho căn, hoặc nằm trong mã căn.
6. Có mã căn thì suy tầng từ mã ("S2.17-1508" → tầng 15) và tòa từ mã.
7. Không đoán. Không chắc thì để trống.
ĐẦU RA: DUY NHẤT một JSON {"ket_qua": [...]}, mỗi tin một phần tử, đúng thứ tự, khóa "stt" là số thứ tự tin; CHỈ ghi trường có giá trị. Ví dụ:
{"ket_qua": [{"stt": 1, "toa": "GS3", "tang": 12}, {"stt": 2}, {"stt": 3, "cum_toa": "S2"}, {"stt": 4, "nhieu_can": "co"}]}"""

def tao_prompt(ds):
    tin = "\n\n".join(f"### Tin {k}\n{v}" for k, v in enumerate(ds, 1))
    return [{"role": "system", "content": HUONG_DAN}, {"role": "user", "content": f"Có {len(ds)} tin.\n\n{tin}"}]

def van_ban(r):
    return K.che(f"[ĐĐT: {r.dai_do_thi}; PK: {r.phan_khu.split(' | ')[-1]}]\nTiêu đề: {B.NFC(r['name'])}\nMô tả: {B.NFC(r.description)[:1200]}")

class ChiPhi:
    def __init__(self):
        self.lk = threading.Lock(); self.v = json.loads(F_CP.read_text(encoding="utf-8")) if F_CP.exists() else {"usd": 0.0, "luot": 0, "nha": {}}
    def cong(self, cp, ncc):
        with self.lk:
            self.v["usd"] += cp; self.v["luot"] += 1; self.v["nha"][str(ncc)] = self.v["nha"].get(str(ncc), 0) + 1; C.ghi(self.v, F_CP)

def danh_sach():
    S = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["id", "name", "description", "dai_do_thi", "phan_khu", "tap"])
    S = S[S.tap == "cv"].reset_index(drop=True)
    BOC = pd.read_parquet(C.OUT / "d_boc.parquet").set_index("id")
    can = S[BOC.toa.reindex(S.id).isna().values].reset_index(drop=True)
    return S, can

def doc_lo(kh, cp, lo, log):
    """một lô (list (id, văn bản)) → dict id → kết quả; lỗi mạng/5xx: chờ và thử lại vô hạn (dừng khi có tệp DUNG)"""
    kq_lo, cho = {}, 30
    phan = [lo[i:i + MOI_LUOT] for i in range(0, len(lo), MOI_LUOT)]
    for lan in range(2):                                   # lần 2: gọi lại tin bị thiếu
        con = [[t for t in p if t[0] not in kq_lo] for p in phan] if lan else phan
        for p in con:
            if not p: continue
            while True:
                if F_DUNG.exists(): raise K.HetTran("gặp tệp DUNG")
                if cp.v["usd"] >= TRAN: raise K.HetTran(f"chạm trần {TRAN} USD")
                r = kh.goi(tao_prompt([v for _, v in p]), max_tokens=4000)
                cp.cong(r.get("chi_phi_usd", 0.0), r.get("nha_cung_cap"))
                if r["loi"] is None: cho = 30; break
                log(f"    lỗi lô ({r['loi'][:80]}); chờ {cho} s rồi thử lại"); time.sleep(cho); cho = min(cho * 2, 600)
            j = K.doc_json(r["noi_dung"]); rows = (j or {}).get("ket_qua") if isinstance(j, dict) else None
            for x in rows or []:
                if not isinstance(x, dict): continue
                try: k = int(x.get("stt"))
                except (TypeError, ValueError): continue
                if 1 <= k <= len(p): kq_lo[p[k - 1][0]] = {a: b for a, b in x.items() if a != "stt"}
    return kq_lo

def chay(log):
    if F_KQ.exists(): return "xong"
    khoa = K.doc_khoa("OPENROUTER_API_KEY")
    if not khoa: return "cho_hoi: thiếu OPENROUTER_API_KEY"
    D.mkdir(parents=True, exist_ok=True)
    S, can = danh_sach()
    tin = [(r.id, van_ban(r)) for _, r in can.iterrows()]
    LO = [tin[i:i + CO_LO] for i in range(0, len(tin), CO_LO)]
    log(f"  E3: {len(can):,} tin chưa có tòa (regex) / {len(S):,} → {len(LO)} lô {CO_LO} tin")
    cp = ChiPhi()
    kh = K.Khach("openrouter", MO_HINH, khoa, tran_usd=1e9, gia_vao=0.10, gia_ra=1.0, extra=EXTRA, so_lan_429=4, timeout=240,
                 ghi_loi=lambda h, m: log(f"    [HTTP {h}] {m[:120]}"))
    f_lo = lambda k: D / f"lo_{k:04d}.json"
    def lam(k):
        if f_lo(k).exists(): return
        kq = doc_lo(kh, cp, LO[k], log)
        C.ghi(dict(lo=k, ids=[i for i, _ in LO[k]], ket_qua=kq, thieu=[i for i, _ in LO[k] if i not in kq]), f_lo(k))
    try:
        if not F_UOC.exists():
            usd0 = cp.v["usd"]
            for k in range(2): lam(k)
            da = sum(len(json.loads(f_lo(k).read_text(encoding="utf-8"))["ids"]) for k in range(2))
            uoc = (cp.v["usd"] - usd0) / da * len(tin) if f_lo(0).exists() and cp.v["usd"] > usd0 else float("nan")
            C.ghi(dict(tin_thu=da, usd_thu=cp.v["usd"] - usd0, usd_uoc_toan_bo=uoc, so_tin=len(tin), nha=cp.v["nha"]), F_UOC)
        U = json.loads(F_UOC.read_text(encoding="utf-8"))
        log(f"  E3 chạy thử {U['tin_thu']} tin: {U['usd_thu']:.5f} USD → ước tính toàn bộ {U['so_tin']:,} tin: {U['usd_uoc_toan_bo']:.4f} USD; nhà cung cấp {U['nha']}")
        if not (U["usd_uoc_toan_bo"] < 1.0): return f"cho_hoi: ước tính {U['usd_uoc_toan_bo']:.3f} USD ≥ 1 USD"
        con = [k for k in range(len(LO)) if not f_lo(k).exists()]
        log(f"  E3: còn {len(con)} lô; {LUONG} luồng")
        t0 = time.time(); xong = [0]
        def lam_dem(k):
            lam(k); xong[0] += 1
            if xong[0] % 20 == 0: log(f"    {xong[0]}/{len(con)} lô, {time.time() - t0:.0f} s, chi phí cộng dồn {cp.v['usd']:.4f} USD")
        with ThreadPoolExecutor(LUONG) as ex: list(ex.map(lam_dem, con))
    except K.HetTran as e:
        return f"dung: {e}"
    if any(not f_lo(k).exists() for k in range(len(LO))): return "dung: còn lô chưa xong"
    gop(S, can, log, cp)
    return "xong"

def chuan_toa(v, ddt):
    if not isinstance(v, str) or not v.strip(): return None
    t = B.tim_toa("tòa " + B.NFC(v).lower().strip(), ddt)
    if t: return t[0][0]
    c = re.sub(r"[^0-9A-Z.]", "", B.NFC(v).upper().replace("TÒA", "").replace("TOÀ", "").replace("BLOCK", "").replace("THÁP", ""))
    return c if 0 < len(c) <= 10 else None
def chuan_tang(v):
    m = re.match(r"^\s*(\d{1,2})\s*([aA])?\s*$", str(v)) if v is not None else None
    if not m: return None
    t = int(m.group(1)) + (1 if m.group(2) else 0); return t if 1 <= t <= 81 else None

def gop(S, can, log, cp):
    R = {}
    for f in sorted(D.glob("lo_*.json")):
        R.update(json.loads(f.read_text(encoding="utf-8"))["ket_qua"])
    ddt = can.set_index("id").dai_do_thi; rows = []
    for i in can.id:
        x = R.get(i, {}); g = ddt[i]; nh = str(x.get("nhieu_can", "")).lower() == "co"
        toa = None if nh else chuan_toa(x.get("toa"), g); cum = None if nh else chuan_toa(x.get("cum_toa"), g)
        cs = CUM.get(g, set())
        if toa in cs: cum, toa = cum or toa, None
        if toa and "." in toa and toa.split(".")[0] in cs: cum = toa.split(".")[0]
        if cum is not None and cs and cum not in cs and "." not in cum: cum = cum if re.match(r"^S\d$", cum) else None
        rows.append(dict(id=i, co_ket_qua=i in R, toa_llm=toa, cum_llm=cum, tang_llm=None if nh else chuan_tang(x.get("tang")),
                         ma_can_llm=None if nh else (x.get("ma_can") if isinstance(x.get("ma_can"), str) else None), nhieu_can_llm=int(nh),
                         toa_tho=x.get("toa") if isinstance(x.get("toa"), str) else None))
    T = pd.DataFrame(rows); C.ghi(T, F_KQ)
    log(f"  E3 gộp: {len(T):,} tin, có kết quả {T.co_ket_qua.mean():.1%}; tòa mới {T.toa_llm.notna().sum():,}, cụm mới {T.cum_llm.notna().sum():,}, tầng {T.tang_llm.notna().sum():,}, "
        f"nhiều căn {T.nhieu_can_llm.sum():,}; chi phí cộng dồn {cp.v['usd']:.4f} USD")
    # mẫu 40 tin có tòa mới (seed 42): đoạn ±60 ký tự quanh chỗ nhắc tòa trong văn bản (che số tiền, SĐT)
    che = lambda s: re.sub(r"\d+(?:[.,]\d+)*\s*(?:tỷ|tỉ|ty\b|triệu|trieu|tr\b|tr/|đ\b|vnđ|vnd|usd)", "[giá]", re.sub(r"(?:\d[\s.]?){8,}", "[số]", s))
    Sx = S.set_index("id"); co = T[T.toa_llm.notna()]
    mau = co.iloc[np.sort(np.random.default_rng(C.SEED).choice(len(co), min(40, len(co)), replace=False))]
    out = []
    for r in mau.itertuples():
        t = (B.NFC(Sx.at[r.id, "name"]) + " . " + B.NFC(Sx.at[r.id, "description"])).lower(); k = t.find((r.toa_tho or "").lower()) if r.toa_tho else -1
        doan = che(t[max(0, k - 60):k + len(r.toa_tho) + 60]) if k >= 0 else "(không tìm thấy nguyên văn) " + che(t[:150])
        out.append(dict(id=r.id, dai_do_thi=Sx.at[r.id, "dai_do_thi"], toa_llm_tho=r.toa_tho, toa_chuan=r.toa_llm, tang_llm=r.tang_llm, ma_can_llm=r.ma_can_llm,
                        doan=doan.replace("\n", " ")))
    C.ghi(pd.DataFrame(out), C.OUT / "e_mau_kiem_llm_toa.csv")

def cot_toa_moi(G):
    """(toa, cum) cho d1L: regex trước, thiếu thì LLM"""
    T = pd.read_parquet(F_KQ).set_index("id"); S = G["S"]; cv = G["cv"]
    toa, cum = G["toa_regex"].copy(), G["cum_regex"].copy()
    tl = np.full(len(S), None, dtype=object); cl = np.full(len(S), None, dtype=object)
    tl[cv] = [v if isinstance(v, str) else None for v in T.toa_llm.reindex(S.id[cv]).values]
    cl[cv] = [v if isinstance(v, str) else None for v in T.cum_llm.reindex(S.id[cv]).values]
    for i in range(len(S)):
        if toa[i] is None and tl[i] is not None: toa[i] = tl[i]
        if cum[i] is None and cl[i] is not None: cum[i] = cl[i]
    return toa, cum

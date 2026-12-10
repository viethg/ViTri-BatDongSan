# A1(a) geo_a: 2.000 cụm từ |hệ số| lớn nhất của Ridge TF-IDF (cấu hình 7e, alpha 3, khớp trên toàn phần CV), rồi LLM xếp mỗi cụm vào một nhóm.
# Quy tắc và 10 ca biên: docs/geo/NHAT_KY_geo_a.md (ghi trước khi gọi). Khóa API đọc từ .env, không in.
# Chạy: python src/geo/a1a_cum_tu.py → results/geo/a1_cum_tu.csv, a1_llm_tho.jsonl, a1_nhom_cum_tu.csv, a1_mau_kiem_nhom.csv, a1a_log.txt
# GEO_THU=1: chỉ 2 lô x 20 cụm (kiểm kết nối), đầu ra results/geo/a_thu/.
import sys, json
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/w5")
import numpy as np, pandas as pd
from a_lib import *
from a_lib import _tfidf
import llm_khach as K

log = Log(KQ / "a1a_log.txt")
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | A1(a) | thử={THU} =====")
NHOM = ["vi_mo", "dia_danh", "cau_truc", "phap_ly", "tinh_trang", "tiep_thi", "khac"]
F_CT = KQ / "a1_cum_tu.csv"
if not F_CT.exists():
    from sklearn.linear_model import Ridge
    D = Du(sat=False); txt = D.txt()
    vec = _tfidf(); X = vec.fit_transform(txt[D.cv]); rd = Ridge(alpha=3.0).fit(X, D.yc)
    ten = vec.get_feature_names_out(); so_tin = np.asarray((X > 0).sum(0)).ravel()
    o = np.argsort(-np.abs(rd.coef_))[:2000]
    CT = pd.DataFrame({"hang": np.arange(1, 2001), "cum_tu": ten[o], "he_so": rd.coef_[o], "so_tin": so_tin[o]})
    log(f"Từ vựng {len(ten):,} cụm; 2.000 cụm |hệ số| lớn nhất: |hệ số| {np.abs(CT.he_so).min():.3f}–{np.abs(CT.he_so).max():.3f}; "
        f"dương {int((CT.he_so > 0).sum())}, âm {int((CT.he_so < 0).sum())}; cụm có chữ số (phải 0): {int(CT.cum_tu.str.contains(r'[0-9]').sum())}")
    ghi_csv(CT, F_CT)
CT = pd.read_csv(F_CT, encoding="utf-8-sig")
if THU:
    CT = CT.head(40)

HE = """Bạn phân loại cụm từ (1–3 âm tiết, chữ thường) trích từ tin rao bán nhà đất ở Đà Nẵng. Con số đã được che thành <số>, đơn vị thành <đv>.
Xếp MỖI cụm vào ĐÚNG MỘT nhóm:
- vi_mo: vị trí vi mô của lô, KHÔNG có tên riêng: mặt tiền / mặt đường / mặt phố, kiệt / hẻm / ngõ, độ rộng đường hay kiệt, ô tô vào / đỗ, lô góc / hai mặt tiền, view (sông, biển, hồ, công viên), gần / cách tiện ích chung (gần chợ, cách biển, gần trường), đường thông, vỉa hè, khu dân cư đông đúc, trung tâm (không tên), tính kinh doanh buôn bán của vị trí.
- dia_danh: có tên riêng: tên đường, phường, quận, khu đô thị / khu dân cư / dự án có tên, cầu, chợ, bãi biển, sông có tên.
- cau_truc: tầng, phòng ngủ, WC, diện tích sàn, kiểu nhà (cấp 4, nhà phố, biệt thự, đất nền), gác lửng, sân thượng, ban công, kích thước và hình dáng lô (ngang, dài, nở hậu).
- phap_ly: sổ đỏ / sổ hồng, sổ riêng, pháp lý, công chứng, thổ cư, quy hoạch (pháp lý), giấy tờ.
- tinh_trang: mới xây, nhà nát / cũ, xuống cấp, nội thất, đang cho thuê, hiện trạng sử dụng.
- tiep_thi: lời rao: chính chủ, bán gấp, cắt lỗ, giá tốt, đầu tư sinh lời, liên hệ, xem nhà, thương lượng, hỗ trợ vay, môi giới.
- khac: hư từ, mảnh câu không rõ nghĩa, chỉ có <số> / <đv>, chung chung.
Ca biên đã quyết:
1. "gần biển mỹ khê" → dia_danh (có tên riêng thì tên riêng thắng).
2. "cách biển <số>" → vi_mo.
3. "đường <số> <đv>" (độ rộng đường) → vi_mo; "đường quy hoạch <số> m" → vi_mo.
4. "ngang <số> <đv>", "nở hậu" → cau_truc.
5. "nhà cấp <số>" → cau_truc.
6. "kinh doanh", "buôn bán" → vi_mo.
7. "khu đô thị" không tên → vi_mo; có tên → dia_danh.
8. "chính chủ", "bán gấp", "cắt lỗ" → tiep_thi.
9. "full nội thất", "nhà mới xây", "đang cho thuê" → tinh_trang.
10. "đất thổ cư", "quy hoạch" đứng riêng → phap_ly; tên quận/phường đứng riêng ("hải châu", "sơn trà") → dia_danh; "và", "của nhà", "<số> <đv> <số>" → khac.
11. Một âm tiết hoặc mảnh rõ ràng là một phần tên riêng địa danh ở Đà Nẵng ("vang" của Hòa Vang, "khương", "nghinh", "thượng" của An Thượng) → dia_danh.
12. "biển", "sông", "suối", "hồ" đứng riêng, không tên → vi_mo.
13. "xã", "thôn" (nông thôn, không tên) → vi_mo.
14. Loại hình BĐS: "khách sạn", "nhà trọ", "nhà vườn", "đất vườn", "căn hộ dịch vụ" → cau_truc.
Chỉ trả JSON: {"ket_qua": [{"stt": 1, "nhom": "vi_mo"}, ...]} đủ mọi stt, nhom là một trong: vi_mo, dia_danh, cau_truc, phap_ly, tinh_trang, tiep_thi, khac."""


def tao_prompt(ds):
    return [{"role": "system", "content": HE},
            {"role": "user", "content": "\n".join(f"{i + 1}. {c}" for i, c in enumerate(ds))}]


F_THO = KQ / "a1_llm_tho.jsonl"; F_TT = KQ / "a1_llm_chi_phi.json"
def ghi_loi(http, mo_ta): log(f"  LLM lỗi HTTP {http}: {mo_ta[:160]}")
k_or, k_ds = K.doc_khoa("OPENROUTER_API_KEY"), K.doc_khoa("DEEPSEEK_API_KEY")
log(f"Khóa: OpenRouter {'có' if k_or else 'KHÔNG'}; DeepSeek {'có' if k_ds else 'KHÔNG'} (không in giá trị)")
khach = []
if k_ds:
    khach.append(K.Khach("deepseek", "deepseek-flash", k_ds, tran_usd=2.0, file_trang_thai=KQ / "a1_llm_chi_phi_ds.json", gia_vao=0.30, gia_ra=1.20,
                         extra={"thinking": {"type": "disabled"}}, so_lan_429=6, ghi_loi=ghi_loi, timeout=240))
if k_or:
    khach.append(K.Khach("openrouter", "deepseek/deepseek-v4.1-flash-1017", k_or, tran_usd=2.0, file_trang_thai=F_TT, gia_vao=0.30, gia_ra=1.20,
                         extra={"provider": {"order": ["sail-research/fp4"], "allow_fallbacks": False}, "reasoning": {"enabled": False}},
                         so_lan_429=2, ghi_loi=ghi_loi, timeout=240))
assert khach, "không có khóa API nào — bỏ qua A1(a) LLM"


def da_co():
    s = {}
    if F_THO.exists():
        for line in F_THO.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line); s[str(r["id"])] = r
            except Exception:
                pass
    return s


tin = [(str(r.hang), r.cum_tu) for r in CT.itertuples()]
co_lo = 20 if THU else 100
t_bat_dau = time.time()
for vong in range(12):                                  # lỗi mạng/API: lùi dần, không bỏ trước 30 phút
    dc = da_co(); con = [x for x in tin if x[0] not in dc or dc[x[0]].get("nhom") not in NHOM]
    if not con:
        break
    if dc:   # bỏ các dòng sai nhóm để gọi lại (ghi lại file không có chúng)
        hop = [json.dumps(r, ensure_ascii=False) for r in dc.values() if r.get("nhom") in NHOM]
        tmp = str(F_THO) + ".tmp"; open(tmp, "w", encoding="utf-8").write("\n".join(hop) + ("\n" if hop else "")); os.replace(tmp, F_THO)
    kh = khach[vong % len(khach)]
    log(f"Vòng {vong + 1}: còn {len(con)} cụm, gọi {kh.nha}/{kh.model}")
    tk = K.doc_lo_stt(kh, con, tao_prompt, F_THO, co_lo=co_lo, max_tokens=4000,
                      nhat_ky=lambda t: log(f"  lô: {t.get('khop')}/{t.get('so_tin')} cụm, {t.get('token_vao')}+{t.get('token_ra')} token, {t.get('chi_phi_usd', 0):.4f} USD, {t.get('trang_thai')}"))
    if any(str(t.get("trang_thai", "")).startswith("dừng") for t in tk):
        log("  chạm trần chi phí — dừng LLM"); break
    if time.time() - t_bat_dau > 3600:
        break
    if not tk or all(t.get("khop", 0) == 0 for t in tk):
        cho = min(60 * 2 ** vong, 600); log(f"  không có kết quả, chờ {cho} giây"); time.sleep(cho)

dc = da_co()
CT["nhom"] = [dc.get(str(h), {}).get("nhom") if dc.get(str(h), {}).get("nhom") in NHOM else "khong_ro" for h in CT.hang]
CT["mo_hinh_llm"] = [dc.get(str(h), {}).get("_mo_hinh") for h in CT.hang]
cp = sum(json.loads(f.read_text(encoding="utf-8")).get("chi_phi_usd", 0) for f in [F_TT, KQ / "a1_llm_chi_phi_ds.json"] if f.exists())
log(f"Chi phí LLM cộng dồn: {cp:.4f} USD; khong_ro: {int((CT.nhom == 'khong_ro').sum())}")
ghi_csv(CT, KQ / "a1_nhom_cum_tu.csv")
tk = CT.groupby("nhom").agg(so_cum=("cum_tu", "size"), tong_abs_he_so=("he_so", lambda v: np.abs(v).sum()),
                            duong=("he_so", lambda v: int((v > 0).sum())), am=("he_so", lambda v: int((v < 0).sum()))).reset_index()
log(tk.to_string(index=False))
# mẫu kiểm 60 cụm cho điều phối
rng = np.random.default_rng(SEED); n = CT.nhom.value_counts(); muc = 60 if not THU else 10
phan = {g: min(c, 5) for g, c in n.items()}
con_lai = muc - sum(phan.values())
if con_lai > 0:
    du = (n - pd.Series(phan)).clip(lower=0); them = np.floor(du / du.sum() * con_lai).astype(int)
    for g in them.index: phan[g] += int(them[g])
    for g in du.sort_values(ascending=False).index[: muc - sum(phan.values())]: phan[g] += 1
mau = pd.concat([CT[CT.nhom == g].sample(k, random_state=SEED) for g, k in phan.items() if k > 0]).sample(frac=1, random_state=SEED)
mau = mau[["hang", "cum_tu", "he_so", "so_tin", "nhom"]].rename(columns={"nhom": "nhom_llm"}).assign(nhom_dieu_phoi="", ghi_chu="")
ghi_csv(mau, KQ / "a1_mau_kiem_nhom.csv")
log(f"Mẫu kiểm: {len(mau)} cụm ({dict(mau.nhom_llm.value_counts())}). Xong A1(a).")

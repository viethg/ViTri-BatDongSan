# H2a (geo_h): chọn 2.000 cụm từ LỒNG trong từng fold ngoài (Ridge TF-IDF cấu hình 7e, alpha 3, chỉ khớp trên phần học của fold) ở S1, S2.
# Nhãn nhóm: lấy từ bảng LLM đã có (results/geo/a1_nhom_cum_tu.csv, chỉ đọc); cụm mới chưa có nhãn → DeepSeek cùng prompt của a1a
# (đọc nguyên văn từ src/geo/a1a_cum_tu.py), lỗi API → "khac" (ghi số cụm). Khóa đọc từ .env, không in.
# Chạy: python src/geo/h2a_chon_cum.py → results/geo/h_chon/<kb>__f<f>.csv, h2_cum_tu_fold.csv, h2_llm_tho.jsonl, h2_nhan.csv, h2a_log.txt
import sys, json, re, hashlib
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/w5")
import numpy as np, pandas as pd
from h_lib import *
from a_lib import _tfidf

log = Log(KQ / "h2a_log.txt")
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | H2a chọn cụm lồng | thử={THU} | git {git_commit()} =====")
NHOM = ["vi_mo", "dia_danh", "cau_truc", "phap_ly", "tinh_trang", "tiep_thi", "khac"]
CHON = KQ / "h_chon"; CHON.mkdir(exist_ok=True)
NH = pd.read_csv(OUT / "a1_nhom_cum_tu.csv", encoding="utf-8-sig")
assert len(NH) == 2000 and NH.nhom.isin(NHOM).all()
D = Du(sat=False); txt = D.txt()
N_CHON = 200 if THU else 2000

# kiểm đường code: chọn trên toàn phần CV phải tái tạo đúng a1_cum_tu.csv (cùng cấu hình) — chỉ khi chạy thật
F_KIEM = KQ / "h2a_kiem_toan_cv.json"
if not THU and not F_KIEM.exists():
    from sklearn.linear_model import Ridge
    cho_ram(log)
    vec = _tfidf(); X = vec.fit_transform(txt[D.cv]); rd = Ridge(alpha=3.0).fit(X, D.yc)
    ten = vec.get_feature_names_out(); o = np.argsort(-np.abs(rd.coef_))[:2000]
    trung = len(set(ten[o]) & set(NH.cum_tu))
    ghi_json({"so_cum_trung_voi_a1_cum_tu": trung, "lech_he_so_lon_nhat": float(np.abs(rd.coef_[o] - NH.set_index("cum_tu").he_so.reindex(ten[o]).values).max())}, F_KIEM)
    log(f"Kiểm: chọn trên toàn phần CV (như a1a) trùng {trung}/2000 cụm với a1_cum_tu.csv")
    del X, rd, vec

# ---------- chọn trong từng fold ngoài ----------
from sklearn.linear_model import Ridge
rows = []
for kb in ["S1", "S2"]:
    for f, tr, te in D.folds(kb):
        p = CHON / f"{kb}__f{f}.csv"
        if not p.exists():
            cho_ram(log); t0 = time.time()
            vec = _tfidf(); X = vec.fit_transform(txt[tr]); rd = Ridge(alpha=3.0).fit(X, D.y[tr])     # chỉ phần học của fold ngoài
            ten = vec.get_feature_names_out(); so_tin = np.asarray((X > 0).sum(0)).ravel()
            o = np.argsort(-np.abs(rd.coef_))[:N_CHON]
            ghi_csv(pd.DataFrame({"kich_ban": kb, "fold": int(f), "hang": np.arange(1, len(o) + 1), "cum_tu": ten[o], "he_so": rd.coef_[o],
                                  "so_tin": so_tin[o], "so_tin_hoc": len(tr), "tu_vung": len(ten)}), p)
            log(f"  {kb} fold {f}: {len(tr):,} tin học, từ vựng {len(ten):,}, |hệ số| cụm thứ {len(o)} = {np.abs(rd.coef_[o[-1]]):.3f} ({time.time() - t0:.0f} giây)")
            del X, rd, vec
        rows.append(pd.read_csv(p, encoding="utf-8-sig"))
CF = pd.concat(rows, ignore_index=True)
ghi_csv(CF, KQ / "h2_cum_tu_fold.csv")
cu = set(NH.cum_tu)
for (kb, f), x in CF.groupby(["kich_ban", "fold"]):
    log(f"  {kb} fold {f}: {x.cum_tu.isin(cu).sum()}/{len(x)} cụm đã có nhãn (thuộc 2.000 cụm của a1), {(~x.cum_tu.isin(cu)).sum()} cụm mới")
moi = sorted(set(CF.cum_tu) - cu)
log(f"Hợp các fold: {CF.cum_tu.nunique()} cụm khác nhau; {len(moi)} cụm mới cần gán nhãn")

# ---------- gán nhãn LLM cho cụm mới (cùng prompt a1a) ----------
src = open("src/geo/a1a_cum_tu.py", encoding="utf-8").read()
i = src.index('HE = """') + len('HE = """'); HE = src[i:src.index('"""', i)]
assert "Ca biên đã quyết" in HE and HE.count("\n") > 20
log(f"Prompt: chép nguyên văn từ a1a_cum_tu.py ({len(HE)} ký tự, md5 {hashlib.md5(HE.encode()).hexdigest()[:8]})")
def tao_prompt(ds):
    return [{"role": "system", "content": HE}, {"role": "user", "content": "\n".join(f"{i + 1}. {c}" for i, c in enumerate(ds))}]

F_THO = KQ / "h2_llm_tho.jsonl"
def da_co():
    s = {}
    if F_THO.exists():
        for line in F_THO.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line); s[str(r["id"])] = r
            except Exception:
                pass
    return s

tin = [(f"m{k}", c) for k, c in enumerate(moi)]
loi_llm = None
if THU:
    tin = tin[:20]
try:
    import llm_khach as K
    k_ds = K.doc_khoa("DEEPSEEK_API_KEY"); k_or = K.doc_khoa("OPENROUTER_API_KEY")
    log(f"Khóa: DeepSeek {'có' if k_ds else 'KHÔNG'}; OpenRouter {'có' if k_or else 'KHÔNG'} (không in giá trị)")
    def ghi_loi(http, mo_ta): log(f"  LLM lỗi HTTP {http}: {mo_ta[:160]}")
    khach = []
    if k_ds:
        khach.append(K.Khach("deepseek", "deepseek-flash", k_ds, tran_usd=1.0, file_trang_thai=KQ / "h2_llm_chi_phi_ds.json", gia_vao=0.30, gia_ra=1.20,
                             extra={"thinking": {"type": "disabled"}}, so_lan_429=6, ghi_loi=ghi_loi, timeout=240))
    if k_or:      # dự phòng như a1a (cùng họ mô hình DeepSeek)
        khach.append(K.Khach("openrouter", "deepseek/deepseek-v4.1-flash-1017", k_or, tran_usd=1.0, file_trang_thai=KQ / "h2_llm_chi_phi_or.json",
                             gia_vao=0.30, gia_ra=1.20, extra={"provider": {"order": ["sail-research/fp4"], "allow_fallbacks": False}, "reasoning": {"enabled": False}},
                             so_lan_429=2, ghi_loi=ghi_loi, timeout=240))
    assert khach, "không có khóa API"
    t_bd = time.time()
    for vong in range(8):
        dc = da_co(); con = [x for x in tin if x[0] not in dc or dc[x[0]].get("nhom") not in NHOM]
        if not con:
            break
        if dc:
            hop = [json.dumps(r, ensure_ascii=False) for r in dc.values() if r.get("nhom") in NHOM]
            tmp = str(F_THO) + ".tmp"; open(tmp, "w", encoding="utf-8").write("\n".join(hop) + ("\n" if hop else "")); os.replace(tmp, F_THO)
        kh = khach[vong % len(khach)]
        log(f"Vòng {vong + 1}: còn {len(con)} cụm, gọi {kh.nha}/{kh.model}")
        tk = K.doc_lo_stt(kh, con, tao_prompt, F_THO, co_lo=100, max_tokens=4000,
                          nhat_ky=lambda t: log(f"  lô: {t.get('khop')}/{t.get('so_tin')} cụm, {t.get('token_vao')}+{t.get('token_ra')} token, {t.get('chi_phi_usd', 0):.4f} USD, {t.get('trang_thai')}"))
        if any(str(t.get("trang_thai", "")).startswith("dừng") for t in tk):
            log("  chạm trần chi phí — dừng LLM"); break
        if time.time() - t_bd > 2400:
            log("  quá 40 phút — dừng LLM"); break
        if not tk or all(t.get("khop", 0) == 0 for t in tk):
            cho = min(60 * 2 ** vong, 600); log(f"  không có kết quả, chờ {cho} giây"); time.sleep(cho)
except Exception as e:
    loi_llm = f"{type(e).__name__}: {str(e)[:200]}"
    log(f"LLM lỗi, bỏ qua: {loi_llm}")

dc = da_co()
moi_nhan = pd.DataFrame({"cum_tu": [c for _, c in tin], "id": [i for i, _ in tin]})
moi_nhan["nhom"] = [dc.get(i, {}).get("nhom") for i in moi_nhan.id]
moi_nhan["nguon"] = np.where(moi_nhan.nhom.isin(NHOM), "llm_moi", "loi_api_xep_khac")
moi_nhan.loc[~moi_nhan.nhom.isin(NHOM), "nhom"] = "khac"
con_thieu = [c for c in moi if c not in set(moi_nhan.cum_tu)]            # chỉ có khi chạy thử
NHAN = pd.concat([NH[["cum_tu", "nhom"]].assign(nguon="a1"), moi_nhan[["cum_tu", "nhom", "nguon"]],
                  pd.DataFrame({"cum_tu": con_thieu, "nhom": "khac", "nguon": "chay_thu_khong_goi"})], ignore_index=True)
ghi_csv(NHAN, KQ / "h2_nhan.csv")
cp = sum(json.loads(f.read_text(encoding="utf-8")).get("chi_phi_usd", 0) for f in [KQ / "h2_llm_chi_phi_ds.json", KQ / "h2_llm_chi_phi_or.json"] if f.exists())
log(f"Nhãn cụm mới: {moi_nhan.nguon.value_counts().to_dict()}; nhóm: {moi_nhan.nhom.value_counts().to_dict()}; chi phí LLM {cp:.4f} USD; lỗi {loi_llm}")
# số cụm mỗi nhóm trong từng fold
T = CF.merge(NHAN[["cum_tu", "nhom"]], on="cum_tu", how="left"); assert T.nhom.notna().all()
B = T.pivot_table(index=["kich_ban", "fold"], columns="nhom", values="cum_tu", aggfunc="size", fill_value=0)
log("Số cụm mỗi nhóm theo fold:\n" + B.to_string())
ghi_csv(B.reset_index(), KQ / "h2_so_cum_nhom_fold.csv")
log("Xong H2a.")

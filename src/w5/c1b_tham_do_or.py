# w5 Bước 1b (3, phụ): chẩn đoán vì sao mô hình :free của OpenRouter trả hết max_tokens (finish=length) ở lượt thăm dò.
# Gửi lại đúng lượt thăm dò (25 tin đầu, văn bản 'cau') với "reasoning": {"enabled": false}; ghi độ dài (KHÔNG ghi nội dung)
# của content và reasoning, số tin đọc được. Mỗi mô hình 1 lượt. Chạy: python src/w5/c1b_tham_do_or.py <model_id> [...]
import json, sys, time
from pathlib import Path
import pandas as pd, requests
sys.path.insert(0, "src/w5")
import llm_khach as K
import llm_prompt_dac_diem as LP

F_LOG, F_TT_OR = Path("results/w5/log_c1b.txt"), Path("cache/w5/llm_thu/trang_thai_openrouter.json")

def main():
    LOG = open(F_LOG, "a", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    say(f"\n===== w5 Bước 1b (3, phụ): chẩn đoán OpenRouter, tắt reasoning ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    k = K.doc_khoa("OPENROUTER_API_KEY")
    V = pd.read_csv("data/labels/w5/mau_150_van_ban.csv", dtype={"id": str})
    vb = [LP.van_ban_gui(a, b, "cau") for a, b in zip(V.tieu_de[:25], V.mo_ta[:25])]
    st = json.loads(F_TT_OR.read_text(encoding="utf-8"))
    for mh in sys.argv[1:]:
        assert mh.endswith(":free")
        body = {"model": mh, "messages": LP.tao_prompt(vb), "max_tokens": 8000, "temperature": 0, "usage": {"include": True},
                "reasoning": {"enabled": False}, "response_format": {"type": "json_object"}}
        t0 = time.time()
        r = requests.post("https://openrouter.ai/api/v1/chat/completions", headers={"Authorization": f"Bearer {k}"}, json=body, timeout=300)
        ngay = time.strftime("%Y-%m-%d", time.gmtime()); st["free_ngay"][ngay] = st["free_ngay"].get(ngay, 0) + 1; st["luot"] += 1
        F_TT_OR.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
        if r.status_code != 200:
            say(f"  {mh}: HTTP {r.status_code}; {r.text[:200]}"); continue
        j = r.json(); ch = (j.get("choices") or [{}])[0]; m = ch.get("message") or {}
        nd = m.get("content") or ""; rs = m.get("reasoning") or ""
        jj = K.doc_json(nd); rows = (jj or {}).get("ket_qua") if isinstance(jj, dict) else None
        u = j.get("usage") or {}
        say(f"  {mh}: HTTP 200, {time.time() - t0:.1f} s; finish {ch.get('finish_reason')}; ký tự content {len(nd)}, reasoning {len(rs)}; "
            f"token vào {u.get('prompt_tokens')}, ra {u.get('completion_tokens')} (reasoning {((u.get('completion_tokens_details') or {}).get('reasoning_tokens'))}); "
            f"cost {u.get('cost')}; JSON đọc được {jj is not None}; số tin trả {len(rows) if isinstance(rows, list) else 0}/25")
        time.sleep(4)
    LOG.close()

if __name__ == "__main__":
    main()

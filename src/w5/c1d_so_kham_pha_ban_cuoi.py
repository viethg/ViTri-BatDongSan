# w5 Bước 1d (phân tích sau, CHỈ ĐỂ SO): chạy lại khám phá 1c (src/w5/c1c_kham_pha.py, không sửa) trên bản gộp LLM cuối
# data/processed/w5/dac_diem_llm.parquet (md5 9a64da31…; phần kham_pha toàn DeepSeek) thay cho bản chụp kham_pha_or (md5 8a198da0…, có ernie).
# Chạy SAU khi --phan kiem_chung của c1d đã xong; không đổi cấu hình, cách đo hay kết luận đợt 1.
# Chạy: python src/w5/c1d_so_kham_pha_ban_cuoi.py → results/w5/c1d_so_kham_pha_ban_cuoi.csv, results/w5/log_c1d_so_kham_pha_ban_cuoi.txt
import json, sys
from pathlib import Path
sys.path.insert(0, "src/w5")
import c1c_kham_pha as C   # đọc --nb=… như 1c; mọi tiến trình con (spawn) chạy lại phần đầu file này nên cũng nhận các thay thế dưới đây

F_LLM_CUOI, MD5_CUOI = Path("data/processed/w5/dac_diem_llm.parquet"), "9a64da315ab65bfc5232b988d1b2f29c"
_F_NGUON_GOC = C.F_NGUON

class _NguonBanCuoi:
    """Như file nguồn 1c (can_goc regex, view_dep llm, …), chỉ thay md5 LLM bằng bản gộp cuối."""
    def read_text(self, encoding="utf-8"):
        ng = json.loads(_F_NGUON_GOC.read_text(encoding="utf-8"))
        ng["md5_llm"] = MD5_CUOI; ng["file_llm"] = F_LLM_CUOI.as_posix(); ng["ghi_chu"] = "so sánh: bản gộp cuối thay bản chụp kham_pha_or"
        return json.dumps(ng, ensure_ascii=False)

C.F_LLM, C.F_NGUON = F_LLM_CUOI, _NguonBanCuoi()
if C.NB == 1000:
    C.F_OUT, C.F_LOG = Path("results/w5/c1d_so_kham_pha_ban_cuoi.csv"), Path("results/w5/log_c1d_so_kham_pha_ban_cuoi.txt")
else:
    import os; _t = Path(os.environ.get("TEMP", ".")); C.F_OUT, C.F_LOG = _t / "c1d_so_thu.csv", _t / "log_c1d_so_thu.txt"

if __name__ == "__main__":
    with open(C.F_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n# c1d_so_kham_pha_ban_cuoi.py md5 {C.L.md5(Path(__file__))} — bọc c1c_kham_pha.py md5 {C.L.md5(Path(C.__file__))}; "
                f"LLM {F_LLM_CUOI.as_posix()} md5 {MD5_CUOI}. Dòng 'script md5' bên dưới là md5 của c1c_kham_pha.py.\n")
    C.main()

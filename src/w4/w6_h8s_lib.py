# Định nghĩa từ vựng h8s (decision_log điểm 361): loai_h8s chép nguyên văn từ src/w4/w6_h8s.py bằng ast; kiem_h8s_lib() so lại từng ký tự.
import ast
from pathlib import Path


def loai_h8s(ng):
    """True nếu n-gram bị loại khỏi từ vựng h8s."""
    t = ng.split(" ")
    return ("tỏi" in t) or ("lít" in t) or any(t[i] == "<số>" and t[i + 1] in ("củ", "k") for i in range(len(t) - 1))


def kiem_h8s_lib():
    goc = Path(__file__).with_name("w6_h8s.py").read_text(encoding="utf-8"); t = ast.parse(goc)
    a = [ast.get_source_segment(goc, n) for n in t.body if isinstance(n, ast.FunctionDef) and n.name == "loai_h8s"][0]
    me = Path(__file__).read_text(encoding="utf-8"); m = ast.parse(me)
    b = [ast.get_source_segment(me, n) for n in m.body if isinstance(n, ast.FunctionDef) and n.name == "loai_h8s"][0]
    assert a == b, "loai_h8s khác w6_h8s.py"
    return True

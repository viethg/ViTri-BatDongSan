# Test cho eval_lib.git_commit() (giai đoạn 4, bước A): chạy trong một kho git tạm, không đụng kho dự án.
#   1. kho sạch → không hậu tố; 2. thêm file .py CHƯA THEO DÕI → vẫn không hậu tố;
#   3. sửa file .py đã theo dõi → có '+sua_chua_commit'; 4. sửa file không phải .py → không hậu tố.
# Chạy: python src/w2/p1_test_git_commit.py
import sys, subprocess, tempfile
from pathlib import Path
sys.path.insert(0, "src/lib")
from eval_lib import git_commit

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    run = lambda *a: subprocess.run(["git", *a], cwd=d, capture_output=True, text=True, check=True)
    run("init", "-q"); run("config", "user.email", "test@example.invalid"); run("config", "user.name", "test")
    (d / "a.py").write_text("x = 1\n"); (d / "ghi_chu.txt").write_text("a\n")
    run("add", "-A"); run("commit", "-q", "-m", "init")
    h = run("rev-parse", "HEAD").stdout.strip()
    assert git_commit(d) == h, "1. kho sạch"
    (d / "moi.py").write_text("y = 2\n")
    assert git_commit(d) == h, "2. file .py chưa theo dõi không được tính"
    (d / "ghi_chu.txt").write_text("b\n")
    assert git_commit(d) == h, "4. file không phải .py không tính"
    (d / "a.py").write_text("x = 3\n")
    assert git_commit(d) == h + "+sua_chua_commit", "3. sửa file .py đã theo dõi phải có hậu tố"
print("git_commit: 4/4 test đạt")

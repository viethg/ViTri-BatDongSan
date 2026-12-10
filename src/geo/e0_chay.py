"""geo_e — runner nền: chạy tuần tự các bước E1, E2; bỏ qua bước đã có đầu ra; lỗi một bước thì ghi và chạy bước sau.
Chạy từ thư mục gốc:  python src/geo/e0_chay.py
Trạng thái cho bộ canh gác: results/geo/e_trang_thai.json (tong, pid, lenh_chay_lai, buoc{...}, cap_nhat).
Chống chạy trùng: trạng thái "dang_chay" với pid khác còn sống → thoát ngay. Mỗi lúc chỉ một tiến trình con (≤ 2 tiến trình).
"""
import sys, os, json, subprocess, datetime, traceback, time
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[2])
TT = "results/geo/e_trang_thai.json"
PY = sys.executable
OOF = Path("results/geo/e_oof")
MH = {"S1": ["L0", "L0nn", "K1", "K2", "K3", "K5", "K5nn", "L0nn45"], "S2": ["L0", "L0nn", "K1", "K2", "K3", "K5", "K5nn"],
      "S3_10": ["L0", "L0nn", "K1", "K2", "K3", "K5", "K5nn"], "S3_02": ["L0", "L0nn", "K1", "K2", "K3", "K5", "K5nn"], "V8": ["v8", "v8nn"]}


def du_oof(kb):
    return all((OOF / f"{m}__{kb}.parquet").exists() for m in MH[kb])


def moi_hon_oof(f):
    if not Path(f).exists():
        return False
    ds = list(OOF.glob("*.parquet"))
    return not ds or Path(f).stat().st_mtime > max(p.stat().st_mtime for p in ds)


BUOC = [("e1_dac_trung", ["src/geo/e1_dac_trung.py"], lambda: Path("results/geo/e_dac_trung.parquet").exists())]
BUOC += [(f"e1_cham_{kb}", ["src/geo/e1_cham.py", kb], (lambda kb=kb: du_oof(kb))) for kb in ["S1", "S2", "S3_10", "S3_02", "V8"]]
BUOC += [("e1_tong_hop", ["src/geo/e1_tong_hop.py"], lambda: moi_hon_oof("results/geo/e1_bang.csv")),
         ("e2_ti_le", ["src/geo/e2_ti_le.py"], lambda: Path("figures/fig_geo_e2_ti_le.png").exists() and Path("results/geo/e2_ti_le.csv").exists())]

# ---- phần đuôi (ưu tiên thấp): lặp các phép chính trên lần chia fold seed 43, 44; chỉ chạy khi mọi bước chính đã xong ----
CHINH = [t for t, _, _ in BUOC]
for hau in ["s43", "s44"]:
    for kb in ["S1", "S3_10", "S3_02", "V8"]:
        MH[f"{kb}_{hau}"] = [m for m in MH[kb] if m != "L0nn45"]
        BUOC.append((f"duoi_cham_{kb}_{hau}", ["src/geo/e1_cham.py", f"{kb}_{hau}"], (lambda k=f"{kb}_{hau}": du_oof(k))))
    BUOC.append((f"duoi_tong_hop_{hau}", ["src/geo/e1_tong_hop.py", hau],
                 (lambda h=hau: moi_hon_oof(f"results/geo/e1_bang_{h}.csv"))))


def doc():
    try:
        return json.load(open(TT, encoding="utf-8"))
    except Exception:
        return {}


def ghi(d):
    d["cap_nhat"] = datetime.datetime.now().isoformat(timespec="seconds")
    tmp = TT + ".tmp"; json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, TT)


def main():
    d = doc()
    pid_cu = d.get("pid")
    if d.get("tong") == "dang_chay" and pid_cu and pid_cu != os.getpid():
        try:
            import psutil
            if psutil.pid_exists(pid_cu):
                print(f"đang có bản khác chạy (pid {pid_cu}) → thoát"); return
        except ImportError:
            pass
    d.update({"tong": "dang_chay", "pid": os.getpid(), "lenh_chay_lai": ["src/geo/e0_chay.py"]}); d.setdefault("buoc", {}); ghi(d)
    log = open("results/geo/log_e0_chay.txt", "a", encoding="utf-8")
    log.write(f"\n===== {datetime.datetime.now():%Y-%m-%d %H:%M:%S} bắt đầu, pid {os.getpid()} =====\n"); log.flush()
    for ten, lenh, xong in BUOC:
        try:
            if ten.startswith("duoi_") and any(doc()["buoc"].get(c, {}).get("tt") not in ("xong", "da_co") for c in CHINH):
                d = doc(); d["buoc"][ten] = {"tt": "bo_qua", "ly_do": "bước chính chưa xong"}; ghi(d); continue
            if xong():
                d = doc(); d["buoc"][ten] = {"tt": "da_co"}; ghi(d); continue
            d = doc(); d["buoc"][ten] = {"tt": "dang_chay", "bat_dau": datetime.datetime.now().isoformat(timespec="seconds")}; ghi(d)
            t0 = time.time()
            r = subprocess.run([PY] + lenh, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=4 * 3600)
            log.write(f"\n--- {ten} (mã {r.returncode}, {(time.time() - t0) / 60:.1f} phút)\n{r.stdout[-6000:]}\n{r.stderr[-4000:]}\n"); log.flush()
            d = doc()
            ok = r.returncode == 0 and xong()
            d["buoc"][ten] = {"tt": "xong" if ok else "loi", "ma": r.returncode, "phut": round((time.time() - t0) / 60, 1)}
            if not ok:
                d["buoc"][ten]["loi"] = (r.stderr or r.stdout)[-1500:]
            ghi(d)
        except Exception:
            d = doc(); d["buoc"][ten] = {"tt": "loi", "loi": traceback.format_exc()[-1500:]}; ghi(d)
    d = doc(); d["tong"] = "xong"; ghi(d)
    log.write(f"===== {datetime.datetime.now():%H:%M:%S} xong: {json.dumps({k: v.get('tt') for k, v in d['buoc'].items()}, ensure_ascii=False)}\n"); log.close()


if __name__ == "__main__":
    main()

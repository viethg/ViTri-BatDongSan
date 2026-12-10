# Tạo công cụ gán nhãn mù 30 địa chỉ Hà Nội (mẫu c) thành một file HTML chạy cục bộ.
# Nguồn: cache/w4/hn/hn_doc_mau_c.txt (do hn_pham_vi.py tạo). Đầu ra: tools/gan_nhan_hn.html.
# File HTML chứa dữ liệu tin nên nằm ngoài git (.gitignore). KHÔNG đọc nhãn của LLM
# (data/labels/w6/hn_doc_mau_c.csv): phép gán mù.
# Chạy từ thư mục gốc: python src/w4/tao_gan_nhan_hn.py
import json
import re
from pathlib import Path

NGUON = Path("cache/w4/hn/hn_doc_mau_c.txt")
DICH = Path("tools/gan_nhan_hn.html")

DAU = re.compile(r"^## (\d+)\. (\S+) \| (.*?) \| đã ghi: đường '(.*)' / phường '(.*)' / quận '(.*)'$")


def doc_mau(path):
    tin, cur = [], None
    for dong in path.read_text(encoding="utf-8").splitlines():
        m = DAU.match(dong)
        if m:
            cur = dict(stt=int(m[1]), ma_tin=m[2], loai=m[3], duong=m[4], phuong=m[5], quan=m[6],
                       tieu_de="", mo_ta="")
            tin.append(cur)
        elif cur is not None and dong.startswith("    tiêu đề: "):
            cur["tieu_de"] = dong[len("    tiêu đề: "):]
        elif cur is not None and dong.startswith("    mô tả  : "):
            cur["mo_ta"] = dong[len("    mô tả  : "):]
    assert len(tin) == 30, len(tin)
    assert [t["stt"] for t in tin] == list(range(1, 31))
    assert len({t["ma_tin"] for t in tin}) == 30
    assert all(t["tieu_de"] and t["mo_ta"] for t in tin)
    return tin


TRANG = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gán nhãn Hà Nội</title>
<style>
:root{--nen:#f6f6f4;--the:#fff;--chu:#1d1d1b;--phu:#5f5f5a;--vien:#d9d9d4;--nhan:#2f5fb3;--nhan-nen:#e6eefb;--to:#fff2b3;--to-chu:#1d1d1b;--xong:#2e7d4f}
@media (prefers-color-scheme: dark){:root{--nen:#18181a;--the:#232326;--chu:#ececea;--phu:#a9a9a4;--vien:#3a3a3e;--nhan:#8fb3f5;--nhan-nen:#25324a;--to:#5a4a12;--to-chu:#fff7d6;--xong:#6fc794}}
*{box-sizing:border-box}
body{margin:0;background:var(--nen);color:var(--chu);font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.khung{max-width:880px;margin:0 auto;padding:16px}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;margin-bottom:12px}
h1{font-size:18px;margin:0}
.tien-do{flex:1 1 240px;display:flex;align-items:center;gap:10px}
.thanh{flex:1;height:8px;background:var(--vien);border-radius:4px;overflow:hidden}
.thanh>div{height:100%;background:var(--xong);width:0;transition:width .2s}
button{font:inherit;color:inherit;background:var(--the);border:1px solid var(--vien);border-radius:6px;padding:6px 12px;cursor:pointer}
button:hover{border-color:var(--nhan)}
button:focus-visible{outline:2px solid var(--nhan);outline-offset:2px}
.luoi{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:12px}
.luoi button{width:34px;padding:4px 0;font-size:13px}
.luoi button.da{background:var(--xong);color:#fff;border-color:var(--xong)}
.luoi button.dang{outline:2px solid var(--nhan);outline-offset:1px}
.the{background:var(--the);border:1px solid var(--vien);border-radius:10px;padding:16px}
.dau-the{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:baseline;margin-bottom:10px}
.ma{font-family:ui-monospace,Consolas,monospace;font-weight:600}
.phu{color:var(--phu);font-size:13px}
.khoa{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;background:var(--nhan-nen);border-radius:8px;padding:10px 12px;margin:10px 0}
.khoa b{font-weight:600}
h2{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--phu);margin:14px 0 4px}
.tieu-de{font-weight:600}
.doan{margin:0;padding-left:18px}
.doan li{margin:2px 0}
mark{background:var(--to);color:var(--to-chu);border-radius:2px;padding:0 1px}
details{margin-top:8px}
summary{cursor:pointer;color:var(--phu);font-size:13px}
.nut-nhan{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 10px}
.nut-nhan button{flex:1 1 150px;text-align:left}
.nut-nhan button.chon{background:var(--nhan);color:#fff;border-color:var(--nhan)}
.nut-nhan kbd{font-family:ui-monospace,Consolas,monospace;font-size:12px;opacity:.75;margin-right:6px}
textarea{width:100%;min-height:56px;font:inherit;color:inherit;background:var(--nen);border:1px solid var(--vien);border-radius:6px;padding:8px}
.chan{display:flex;justify-content:space-between;gap:8px;margin-top:12px;flex-wrap:wrap}
.goi-y{color:var(--phu);font-size:13px;margin-top:12px}
</style>
</head>
<body>
<div class="khung">
<header>
  <h1>Gán nhãn địa chỉ Hà Nội (mẫu c, gán mù)</h1>
  <div class="tien-do"><div class="thanh"><div id="thanh"></div></div><span id="dem">0/30</span></div>
  <button id="xuat">Xuất CSV</button>
</header>
<div class="luoi" id="luoi"></div>
<div class="the" id="the"></div>
<p class="goi-y">Phím tắt: <b>1–5</b> chọn nhãn (rồi tự sang tin sau), <b>←</b>/<b>→</b> chuyển tin. Khi đang gõ ghi chú, phím tắt tạm tắt; bấm Esc để thoát ô ghi chú. Tiến độ tự lưu trong trình duyệt này.</p>
</div>
<script>
const TIN = __DU_LIEU__;
const NHAN = ["khớp", "không rõ", "khác phường cùng quận", "khác quận", "khác thành phố"];
const KHOA_LUU = "gan_nhan_hn_mau_c_v1";
const TU_DIA_CHI = ["phường","quận","huyện","thị xã","thị trấn","xã","phố","đường","ngõ","ngách","hẻm","kiệt","khu đô thị","kđt","khu tập thể","ktt","tòa","dự án","thôn","làng","hà nội","tp","thành phố"];

let trang = {nhan:{}, ghi_chu:{}, i:0};
try { const s = localStorage.getItem(KHOA_LUU); if (s) { const o = JSON.parse(s); if (o && o.nhan) trang = Object.assign(trang, o); } } catch (e) {}
function luu(){ try { localStorage.setItem(KHOA_LUU, JSON.stringify(trang)); } catch (e) {} }

const thoat = s => s.replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const thoatRe = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

function to(van, t){
  const tu = [t.duong, t.phuong, t.quan].filter(Boolean).concat(TU_DIA_CHI)
    .sort((a,b) => b.length - a.length).map(thoatRe);
  const re = new RegExp("(^|[^\\p{L}\\p{N}])(" + tu.join("|") + ")(?=$|[^\\p{L}\\p{N}])", "giu");
  return thoat(van).replace(re, (m, a, b) => a + "<mark>" + b + "</mark>");
}
function coDiaChi(cau, t){
  const re = new RegExp("(^|[^\\p{L}\\p{N}])(" + [t.duong, t.phuong, t.quan].filter(Boolean).concat(TU_DIA_CHI).map(thoatRe).join("|") + ")(?=$|[^\\p{L}\\p{N}])", "iu");
  return re.test(cau);
}
function doanDiaChi(t){
  const cau = t.mo_ta.split(/(?<=[.!?;\n])\s+|\s+-\s+|\s+\+\s+/).map(s => s.trim()).filter(Boolean);
  const chon = cau.filter(c => coDiaChi(c, t));
  return chon.length ? chon : ["(không thấy câu nào có từ chỉ địa chỉ; xem toàn văn bên dưới)"];
}

const elThe = document.getElementById("the"), elLuoi = document.getElementById("luoi");
function veLuoi(){
  elLuoi.innerHTML = "";
  TIN.forEach((t, i) => {
    const b = document.createElement("button");
    b.textContent = t.stt;
    b.title = t.ma_tin + (trang.nhan[t.ma_tin] ? " – " + trang.nhan[t.ma_tin] : "");
    if (trang.nhan[t.ma_tin]) b.classList.add("da");
    if (i === trang.i) b.classList.add("dang");
    b.onclick = () => { trang.i = i; luu(); ve(); };
    elLuoi.appendChild(b);
  });
  const n = TIN.filter(t => trang.nhan[t.ma_tin]).length;
  document.getElementById("dem").textContent = n + "/" + TIN.length;
  document.getElementById("thanh").style.width = (100 * n / TIN.length) + "%";
}
function ve(){
  const t = TIN[trang.i], chon = trang.nhan[t.ma_tin] || "";
  elThe.innerHTML =
    '<div class="dau-the"><span class="ma">' + thoat(t.ma_tin) + '</span><span class="phu">Tin ' + t.stt + '/' + TIN.length + ' · ' + thoat(t.loai) + '</span></div>' +
    '<div class="khoa"><b>Quận</b><span>' + thoat(t.quan) + '</span><b>Phường</b><span>' + thoat(t.phuong) + '</span><b>Đường</b><span>' + thoat(t.duong) + '</span></div>' +
    '<h2>Tiêu đề</h2><div class="tieu-de">' + to(t.tieu_de, t) + '</div>' +
    '<h2>Đoạn có địa chỉ trong mô tả</h2><ul class="doan">' + doanDiaChi(t).map(c => '<li>' + to(c, t) + '</li>').join("") + '</ul>' +
    '<details><summary>Toàn văn mô tả</summary><p>' + to(t.mo_ta, t) + '</p></details>' +
    '<div class="nut-nhan">' + NHAN.map((x, k) => '<button data-k="' + k + '" class="' + (x === chon ? "chon" : "") + '"><kbd>' + (k + 1) + '</kbd>' + x + '</button>').join("") + '</div>' +
    '<textarea id="gc" placeholder="Ghi chú (không bắt buộc)">' + thoat(trang.ghi_chu[t.ma_tin] || "") + '</textarea>' +
    '<div class="chan"><button id="truoc">← Tin trước</button><button id="sau">Tin sau →</button></div>';
  elThe.querySelectorAll(".nut-nhan button").forEach(b => b.onclick = () => gan(+b.dataset.k));
  document.getElementById("gc").oninput = e => { trang.ghi_chu[t.ma_tin] = e.target.value; luu(); };
  document.getElementById("truoc").onclick = () => chuyen(-1);
  document.getElementById("sau").onclick = () => chuyen(1);
  veLuoi();
}
function chuyen(d){ trang.i = Math.max(0, Math.min(TIN.length - 1, trang.i + d)); luu(); ve(); }
function gan(k){
  const t = TIN[trang.i];
  trang.nhan[t.ma_tin] = NHAN[k]; luu();
  if (trang.i < TIN.length - 1) trang.i++;
  ve();
}
document.addEventListener("keydown", e => {
  if (e.target.tagName === "TEXTAREA") { if (e.key === "Escape") e.target.blur(); return; }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key >= "1" && e.key <= "5") { gan(+e.key - 1); e.preventDefault(); }
  else if (e.key === "ArrowRight") { chuyen(1); e.preventDefault(); }
  else if (e.key === "ArrowLeft") { chuyen(-1); e.preventDefault(); }
});
function o(s){ s = String(s == null ? "" : s); return /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }
document.getElementById("xuat").onclick = () => {
  const thieu = TIN.filter(t => !trang.nhan[t.ma_tin]).length;
  if (thieu && !confirm("Còn " + thieu + " tin chưa gán. Vẫn xuất?")) return;
  const dong = ["ma_tin,nhan,ghi_chu"].concat(TIN.map(t => [t.ma_tin, trang.nhan[t.ma_tin] || "", trang.ghi_chu[t.ma_tin] || ""].map(o).join(",")));
  const blob = new Blob(["﻿" + dong.join("\r\n") + "\r\n"], {type: "text/csv;charset=utf-8"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = "hn_doc_mau_c_nguoi.csv";
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
ve();
</script>
</body>
</html>
"""


def main():
    tin = doc_mau(NGUON)
    du_lieu = json.dumps(tin, ensure_ascii=False).replace("</", "<\\/")
    DICH.parent.mkdir(parents=True, exist_ok=True)
    DICH.write_text(TRANG.replace("__DU_LIEU__", du_lieu), encoding="utf-8")
    print(f"{len(tin)} tin -> {DICH}")


if __name__ == "__main__":
    main()

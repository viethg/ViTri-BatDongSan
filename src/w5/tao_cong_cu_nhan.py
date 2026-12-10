# w5: sinh trang HTML gán nhãn cho người dùng (50 tin) — giao việc docs/giao_viec/20261204_w5_cong_cu_nhan.md.
# Đọc data/labels/w5/mau_50_nguoi_dung_van_ban.xlsx (sheet gan_nhan) + docs/w5/NHAN_DAC_DIEM.md (bảng giá trị, "Quy ước bổ sung")
# + định nghĩa dễ hiểu ở mục 4 của file giao việc (chép nguyên văn). Không đọc giá. Dữ liệu nhúng vào HTML dạng JSON.
# Chạy: python src/w5/tao_cong_cu_nhan.py → data/labels/w5/cong_cu_gan_nhan_van_ban.html (ngoài git)
import html, json, re
from pathlib import Path

F_X = Path("data/labels/w5/mau_50_nguoi_dung_van_ban.xlsx")
F_MD = Path("docs/w5/NHAN_DAC_DIEM.md")
F_GV = Path("docs/giao_viec/20261204_w5_cong_cu_nhan.md")
F_OUT = Path("data/labels/w5/cong_cu_gan_nhan_van_ban.html")
COT = ["tang_so", "tang_nhom", "view", "can_goc", "loai_can", "noi_that", "so_hong", "nguoi_dang", "uu_dai", "chiet_khau_pct",
       "loai_hinh", "tinh_trang", "nam_ban_giao", "ghi_chu"]
SAO = ["tang_so", "tang_nhom", "view", "can_goc", "nguoi_dang"]
MAC_DINH = {"loai_can": "thuong", "noi_that": "khong_ro", "so_hong": "khong_ro", "uu_dai": "khong", "loai_hinh": "thuong_mai",
            "tinh_trang": "khong_ro", "chiet_khau_pct": "", "nam_ban_giao": "", "ghi_chu": ""}
SO = {"tang_so", "chiet_khau_pct", "nam_ban_giao"}

def md_inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", s)

def doc_md():
    txt = F_MD.read_text(encoding="utf-8")
    gia_tri = {}
    for line in txt.splitlines():
        m = re.match(r"^\|\s*`(\w+)`\s*\|\s*(.*?)\s*\|", line)
        if m and "/" in m.group(2) and not re.search(r"số|chữ", m.group(2)):
            gia_tri[m.group(1)] = [x.strip() for x in m.group(2).split("/")]
    # mục "Quy ước bổ sung": từ dòng tiêu đề tới trước "**Ghi chú:**" — chép nguyên văn
    a = txt.index("**Quy ước bổ sung"); b = txt.index("**Ghi chú:**", a)
    khoi = txt[a:b].strip().splitlines()
    out, trong_ul = [], 0
    for line in khoi:
        m1 = re.match(r"^(\d+)\.\s+(.*)$", line); m2 = re.match(r"^\s+-\s+(.*)$", line)
        if m1:
            if trong_ul: out.append("</ul>"); trong_ul = 0
            out.append(f"<p class='qu'><span class='so'>{m1.group(1)}.</span> {md_inline(m1.group(2))}</p>")
        elif m2:
            if not trong_ul: out.append("<ul>"); trong_ul = 1
            out.append(f"<li>{md_inline(m2.group(1))}</li>")
        elif line.strip():
            out.append(f"<h3>{md_inline(line.strip())}</h3>")
    if trong_ul: out.append("</ul>")
    n = sum(1 for l in khoi if re.match(r"^\d+\.\s", l))
    return gia_tri, "\n".join(out), n

def doc_dinh_nghia():
    """Mục 4 của file giao việc: mỗi biến một dòng '- [★ ]**ten — tiêu đề.** giải thích'. Chép nguyên văn."""
    txt = F_GV.read_text(encoding="utf-8")
    a = txt.index("## 4."); b = txt.index("## 5.", a)
    d = {}
    for line in txt[a:b].splitlines():
        m = re.match(r"^-\s+(★\s+)?\*\*(\w+)\s+—\s+(.+?)\*\*\s*(.*)$", line)
        if m: d[m.group(2)] = (m.group(3).strip(), m.group(4).strip())
    return d

def main():
    from openpyxl import load_workbook
    ws = load_workbook(F_X, read_only=True)["gan_nhan"]
    rows = list(ws.iter_rows(values_only=True)); hdr = list(rows[0])
    i_stt, i_id, i_td, i_mt = (hdr.index(c) for c in ["stt", "id", "tieu_de", "mo_ta"])
    TIN = [{"stt": int(r[i_stt]), "id": str(r[i_id]), "td": r[i_td] or "", "mt": r[i_mt] or ""} for r in rows[1:] if r[i_stt] is not None]
    TIN.sort(key=lambda x: x["stt"])
    gia_tri, quy_uoc_html, n_qu = doc_md()
    dn = doc_dinh_nghia()
    thieu = [c for c in COT if c not in dn]
    assert not thieu, f"thiếu định nghĩa: {thieu}"
    for c in COT:
        if c not in SO and c != "ghi_chu": assert c in gia_tri, c
    BIEN = [{"ten": c, "sao": c in SAO, "so": c in SO, "chu": c == "ghi_chu", "gt": gia_tri.get(c, []),
             "tieu_de": dn[c][0], "dinh_nghia": md_inline(dn[c][1]), "mac_dinh": MAC_DINH.get(c)} for c in COT]
    data = json.dumps({"tin": TIN, "bien": BIEN, "cot": COT}, ensure_ascii=False).replace("</", "<\\/")
    page = TEMPLATE.replace("__DATA__", data).replace("__QUY_UOC__", quy_uoc_html).replace("__NQU__", str(n_qu)).replace("__N__", str(len(TIN)))
    F_OUT.write_text(page, encoding="utf-8")
    print(f"Ghi {F_OUT.as_posix()}: {len(TIN)} tin, {len(BIEN)} biến, quy ước {n_qu} điểm, {len(page):,} ký tự")

TEMPLATE = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gán nhãn căn hộ</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#1d232b;--mute:#5f6b7a;--line:#d9dee5;--acc:#1f6feb;--acc2:#e8f0fe;--star:#b7791f;--starbg:#fff8e6;--ok:#1a7f37;--warn:#b42318;--mark:#ffe58a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Segoe UI",system-ui,sans-serif}
header{position:sticky;top:0;z-index:5;background:var(--card);border-bottom:1px solid var(--line);padding:8px 16px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
header .dem{font-weight:600;font-size:16px;margin-right:8px}header .tien{color:var(--mute)}
button{font:inherit;border:1px solid var(--line);background:#fff;border-radius:6px;padding:5px 11px;cursor:pointer}button:hover{border-color:var(--acc)}
button.chinh{background:var(--acc);color:#fff;border-color:var(--acc)}input[type=number],input[type=text]{font:inherit;padding:4px 8px;border:1px solid var(--line);border-radius:6px}
#nhay{width:64px}.sp{flex:1}
#canh_bao{display:none;background:#fdecea;color:var(--warn);padding:6px 16px;border-bottom:1px solid #f5c2c0}
main{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(360px,1fr);gap:16px;padding:16px;max-width:1500px;margin:0 auto}
@media(max-width:900px){main{grid-template-columns:1fr}}
.the{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px}
#trai{position:sticky;top:64px;align-self:start;max-height:calc(100vh - 80px);overflow:auto}
#tieu_de{font-size:19px;font-weight:600;margin:0 0 10px}#mo_ta{font-size:16.5px;line-height:1.65;white-space:pre-wrap;word-wrap:break-word}
mark{background:var(--mark);padding:0 1px;border-radius:2px}
.nhom{border:2px solid var(--star);background:var(--starbg);border-radius:10px;padding:10px 12px;margin-bottom:12px}
.nhom h2{margin:0 0 6px;font-size:15px;color:var(--star)}details.nhom2{border:1px solid var(--line);border-radius:10px;padding:8px 12px}
details.nhom2 summary{cursor:pointer;font-weight:600}
.bien{padding:8px 6px;border-radius:8px;margin:4px 0;border:1px solid transparent}.bien.dang{border-color:var(--acc);background:var(--acc2)}
.bien .ten{font-weight:600}.bien .ten code{font-weight:400;color:var(--mute);font-size:13px}
.bien .dn{font-size:12.5px;color:var(--mute);margin:2px 0 6px}
.lua{display:flex;flex-wrap:wrap;gap:6px}.lua label{display:inline-flex;align-items:center;gap:4px;border:1px solid var(--line);border-radius:999px;padding:3px 10px;background:#fff;cursor:pointer;font-size:14px}
.lua label .ph{font-size:11px;color:var(--mute);border:1px solid var(--line);border-radius:4px;padding:0 4px}
.lua input{margin:0}.lua label:has(input:checked){background:var(--acc);color:#fff;border-color:var(--acc)}.lua label:has(input:checked) .ph{color:#fff;border-color:#fff}
.thieu .ten::after{content:" — chưa gán";color:var(--warn);font-weight:400;font-size:12px}
textarea{width:100%;font:inherit;border:1px solid var(--line);border-radius:6px;padding:6px;min-height:54px}
.nut_trong{font-size:13px;padding:2px 8px}.nut_trong.bat{background:var(--acc);color:#fff;border-color:var(--acc)}
#hop{display:none;position:fixed;inset:0;background:rgba(0,0,0,.35);z-index:20;align-items:center;justify-content:center}
#hop .the{max-width:860px;max-height:85vh;overflow:auto;margin:16px}#hop h3{margin:0 0 8px}#hop .qu{margin:6px 0}#hop .so{font-weight:700}
.goi_y{font-size:12px;color:var(--mute)}
</style></head><body>
<header>
  <span class="dem">Tin <span id="vi_tri">1</span> / __N__</span>
  <span class="tien">Đủ ô ★: <b id="du_sao">0</b> / __N__</span>
  <button id="truoc" title="Phím ←">◀ Trước</button><button id="sau" title="Phím →">Sau ▶</button>
  <span>Tới tin <input id="nhay" type="number" min="1" max="__N__"> <button id="di">Đi</button></span>
  <button id="nut_qu">Quy ước bổ sung (__NQU__ điểm)</button>
  <label><input type="checkbox" id="to"> Tô từ khóa</label>
  <span class="sp"></span>
  <button id="nhap">Nhập lại từ CSV</button><input type="file" id="tep" accept=".csv,text/csv" hidden>
  <button id="tai" class="chinh">Tải nhan_nguoi_dung.csv</button>
</header>
<div id="canh_bao"></div>
<main>
  <section id="trai" class="the"><h1 id="tieu_de"></h1><div id="mo_ta"></div></section>
  <section id="phai" class="the">
    <div class="nhom"><h2>★ Nhóm ưu tiên (bắt buộc, gán trước)</h2><div id="o_sao"></div></div>
    <details class="nhom2" id="khoi2" open><summary>Nhóm còn lại (gán nếu còn thời gian)</summary><div id="o_khac"></div></details>
    <p class="goi_y">Phím tắt: ← → chuyển tin. Bấm vào một biến để chọn nó (viền xanh), rồi phím 1–9 chọn giá trị theo số thứ tự. Mọi thay đổi tự lưu trong trình duyệt.</p>
  </section>
</main>
<div id="hop"><div class="the"><div style="display:flex;justify-content:space-between;align-items:center"><b>Quy ước bổ sung (chép nguyên văn từ NHAN_DAC_DIEM.md)</b><button id="dong">Đóng ✕</button></div>
__QUY_UOC__
</div></div>
<script>
"use strict";
const D = __DATA__;
const KHOA = "w5_gan_nhan_nguoi_dung_v1";
const TU_KHOA = ["tầng","view","góc","sổ","nội thất","chiết khấu","chính chủ","giỏ hàng"];
let nhan = {}, i = 0, dang = null, luu_ok = true;
const $ = s => document.querySelector(s);
function mac_dinh(){ const o = {}; for (const b of D.bien){ o[b.ten] = b.sao ? null : (b.mac_dinh ?? ""); } o._khong_tang = false; return o; }
function canh(msg){ const e = $("#canh_bao"); e.textContent = msg; e.style.display = msg ? "block" : "none"; }
function nap(){ try { const s = localStorage.getItem(KHOA); if (s) nhan = JSON.parse(s) || {}; } catch(e){ luu_ok = false; canh("Không đọc được bộ nhớ trình duyệt (localStorage). Nhãn sẽ KHÔNG tự lưu — hãy tải CSV thường xuyên."); }
  for (const t of D.tin) if (!nhan[t.id]) nhan[t.id] = mac_dinh(); }
function luu(){ try { localStorage.setItem(KHOA, JSON.stringify(nhan)); if (!luu_ok){ luu_ok = true; canh(""); } }
  catch(e){ luu_ok = false; canh("Không lưu được vào bộ nhớ trình duyệt (localStorage). Nhãn sẽ mất khi đóng trang — hãy bấm “Tải nhan_nguoi_dung.csv”."); } }
function du_sao(n){ return D.bien.filter(b=>b.sao).every(b => b.ten === "tang_so" ? (n._khong_tang || (n.tang_so !== null && n.tang_so !== "")) : (n[b.ten] !== null && n[b.ten] !== "")); }
function esc(s){ return String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }
function to_tu(s){ let h = esc(s); if (!$("#to").checked) return h;
  const re = new RegExp("(" + TU_KHOA.map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")).join("|") + ")", "giu"); return h.replace(re, "<mark>$1</mark>"); }
function o_bien(b, n){
  const d = document.createElement("div"); d.className = "bien"; d.dataset.ten = b.ten;
  d.innerHTML = `<div class="ten">${b.sao ? "★ " : ""}${esc(b.tieu_de)} <code>${b.ten}</code></div><div class="dn">${b.dinh_nghia}</div>`;
  const v = document.createElement("div"); v.className = "lua";
  if (b.so){
    const inp = document.createElement("input"); inp.type = "number"; inp.step = b.ten === "chiet_khau_pct" ? "0.1" : "1";
    inp.min = b.ten === "nam_ban_giao" ? "1950" : "0"; inp.max = b.ten === "nam_ban_giao" ? "2040" : (b.ten === "chiet_khau_pct" ? "100" : "100");
    inp.value = n[b.ten] ?? ""; inp.style.width = "110px";
    inp.addEventListener("input", () => { n[b.ten] = inp.value; if (b.ten === "tang_so" && inp.value !== "") { n._khong_tang = false; } luu(); ve_dem(); cap_nhat_thieu(); ve_nut_tang(); });
    v.appendChild(inp);
    if (b.ten === "tang_so"){
      const k = document.createElement("button"); k.type = "button"; k.className = "nut_trong"; k.id = "khong_tang"; k.textContent = "Tin không ghi tầng (để trống)";
      k.addEventListener("click", () => { n._khong_tang = !n._khong_tang; if (n._khong_tang){ n.tang_so = ""; inp.value = ""; } luu(); ve_dem(); cap_nhat_thieu(); ve_nut_tang(); });
      v.appendChild(k);
    }
  } else if (b.chu){
    const ta = document.createElement("textarea"); ta.value = n[b.ten] ?? ""; ta.placeholder = "Ca khó, lý do chọn khong_ro; tin bán nhiều căn: bắt đầu bằng NHIEU_CAN";
    ta.addEventListener("input", () => { n[b.ten] = ta.value; luu(); }); v.appendChild(ta);
  } else {
    b.gt.forEach((g, j) => { const l = document.createElement("label");
      l.innerHTML = `<input type="radio" name="r_${b.ten}" value="${g}" ${n[b.ten] === g ? "checked" : ""}> ${g} <span class="ph">${j+1}</span>`;
      l.querySelector("input").addEventListener("change", () => { n[b.ten] = g; luu(); ve_dem(); cap_nhat_thieu(); }); v.appendChild(l); });
  }
  d.appendChild(v);
  d.addEventListener("mousedown", () => chon_bien(b.ten));
  d.addEventListener("focusin", () => chon_bien(b.ten));
  return d;
}
function chon_bien(ten){ dang = ten; document.querySelectorAll(".bien").forEach(e => e.classList.toggle("dang", e.dataset.ten === ten)); }
function ve_nut_tang(){ const k = $("#khong_tang"); if (!k) return; const n = nhan[D.tin[i].id]; k.classList.toggle("bat", !!n._khong_tang); }
function cap_nhat_thieu(){ const n = nhan[D.tin[i].id];
  document.querySelectorAll("#o_sao .bien").forEach(e => { const t = e.dataset.ten;
    const ok = t === "tang_so" ? (n._khong_tang || (n.tang_so !== null && n.tang_so !== "")) : (n[t] !== null && n[t] !== "");
    e.classList.toggle("thieu", !ok); }); }
function ve_dem(){ $("#du_sao").textContent = D.tin.filter(t => du_sao(nhan[t.id])).length; }
function ve(){
  const t = D.tin[i], n = nhan[t.id];
  $("#vi_tri").textContent = i + 1; $("#tieu_de").innerHTML = to_tu(t.td); $("#mo_ta").innerHTML = to_tu(t.mt); $("#trai").scrollTop = 0;
  const a = $("#o_sao"), b = $("#o_khac"); a.innerHTML = ""; b.innerHTML = "";
  for (const bi of D.bien) (bi.sao ? a : b).appendChild(o_bien(bi, n));
  chon_bien(dang || "tang_so"); ve_dem(); cap_nhat_thieu(); ve_nut_tang();
  try { localStorage.setItem(KHOA + "_vi_tri", String(i)); } catch(e){}
}
function di(k){ if (k < 0 || k >= D.tin.length) return; i = k; ve(); window.scrollTo(0,0); }
function csv_o(x){ x = x == null ? "" : String(x); return /[",\n\r]/.test(x) ? '"' + x.replace(/"/g,'""') + '"' : x; }
function tai(){
  const thieu = D.tin.filter(t => !du_sao(nhan[t.id])).map(t => t.stt);
  if (thieu.length && !confirm(`Còn ${thieu.length} tin chưa đủ ô ★ (stt: ${thieu.slice(0,20).join(", ")}${thieu.length>20?" …":""}).\nVẫn tải về?`)) return;
  const dong = [["stt","id"].concat(D.cot).join(",")];
  for (const t of D.tin){ const n = nhan[t.id]; dong.push([t.stt, t.id].concat(D.cot.map(c => n[c] ?? "")).map(csv_o).join(",")); }
  const blob = new Blob(["﻿" + dong.join("\r\n") + "\r\n"], {type: "text/csv;charset=utf-8"});
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "nhan_nguoi_dung.csv"; document.body.appendChild(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}
function doc_csv(txt){ txt = txt.replace(/^﻿/, ""); const R = []; let r = [], f = "", q = false;
  for (let k = 0; k < txt.length; k++){ const c = txt[k];
    if (q){ if (c === '"'){ if (txt[k+1] === '"'){ f += '"'; k++; } else q = false; } else f += c; }
    else if (c === '"') q = true; else if (c === ","){ r.push(f); f = ""; } else if (c === "\n" || c === "\r"){ if (c === "\r" && txt[k+1] === "\n") k++; r.push(f); R.push(r); r = []; f = ""; } else f += c; }
  if (f !== "" || r.length){ r.push(f); R.push(r); } return R.filter(x => x.length > 1); }
function nhap(file){ const fr = new FileReader(); fr.onload = () => { try {
    const R = doc_csv(fr.result), h = R[0], iid = h.indexOf("id"); if (iid < 0) throw new Error("thiếu cột id");
    let so = 0; for (const r of R.slice(1)){ const id = r[iid]; if (!nhan[id]) continue; const n = mac_dinh();
      D.cot.forEach(c => { const j = h.indexOf(c); if (j >= 0) n[c] = r[j] === "" && D.bien.find(b=>b.ten===c).sao && c !== "tang_so" ? null : r[j]; });
      if (n.tang_so === "" ) n._khong_tang = du_sao_khac(n); nhan[id] = n; so++; }
    luu(); ve(); alert(`Đã nhập ${so} tin từ CSV.`); } catch(e){ alert("Không đọc được CSV: " + e.message); } }; fr.readAsText(file, "utf-8"); }
function du_sao_khac(n){ return ["tang_nhom","view","can_goc","nguoi_dang"].every(c => n[c] !== null && n[c] !== ""); }
document.addEventListener("keydown", e => {
  if ($("#hop").style.display === "flex"){ if (e.key === "Escape") $("#hop").style.display = "none"; return; }
  const tg = e.target.tagName; if (tg === "TEXTAREA" || (tg === "INPUT" && e.target.type !== "radio" && e.target.type !== "checkbox")) return;
  if (e.key === "ArrowRight"){ di(i+1); e.preventDefault(); } else if (e.key === "ArrowLeft"){ di(i-1); e.preventDefault(); }
  else if (/^[1-9]$/.test(e.key) && dang){ const b = D.bien.find(x => x.ten === dang); if (b && b.gt.length){ const g = b.gt[+e.key - 1];
      if (g !== undefined){ nhan[D.tin[i].id][dang] = g; luu(); const r = document.querySelector(`input[name="r_${dang}"][value="${g}"]`); if (r) r.checked = true; ve_dem(); cap_nhat_thieu(); } } }
});
$("#truoc").onclick = () => di(i-1); $("#sau").onclick = () => di(i+1);
$("#di").onclick = () => { const k = parseInt($("#nhay").value, 10); if (k >= 1 && k <= D.tin.length) di(k-1); };
$("#nhay").addEventListener("keydown", e => { if (e.key === "Enter") $("#di").click(); });
$("#nut_qu").onclick = () => { $("#hop").style.display = "flex"; }; $("#dong").onclick = () => { $("#hop").style.display = "none"; };
$("#hop").addEventListener("click", e => { if (e.target.id === "hop") $("#hop").style.display = "none"; });
$("#to").onchange = () => { const t = D.tin[i]; $("#tieu_de").innerHTML = to_tu(t.td); $("#mo_ta").innerHTML = to_tu(t.mt); };
$("#tai").onclick = tai; $("#nhap").onclick = () => $("#tep").click(); $("#tep").onchange = e => { if (e.target.files[0]) nhap(e.target.files[0]); e.target.value = ""; };
nap(); try { const v = parseInt(localStorage.getItem(KHOA + "_vi_tri") || "0", 10); if (v >= 0 && v < D.tin.length) i = v; } catch(e){}
ve();
</script></body></html>
"""

if __name__ == "__main__":
    main()

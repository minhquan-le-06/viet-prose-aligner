"""Review pages that also collect the correct text: one card per difference.

Four choices (reading 1, reading 2, both wrong, unsure); a text box appears for "both wrong".
chon_AC.html holds the A/C differences, chon_B.html the B ones. Verdicts from the judged
samples are pre-selected. Does not touch the xlsx or the deliverable.

  python textlayer_edit.py [--deliver DIR] [--out DIR]
"""
from __future__ import annotations

import argparse
import base64
import csv
import html
import json
import random
import sys
from pathlib import Path

import textlayer_diff as t

PAD_LINES = 3.5  # print lines kept above and below the difference


def crop(doc, d):
    import pymupdf

    page = doc[d["page"] - 1]
    h = max(d["box"][3] - d["box"][1], 10)
    clip = pymupdf.Rect(page.rect.x0, d["box"][1] - PAD_LINES * h, page.rect.x1,
                        d["box"][3] + PAD_LINES * h) & page.rect
    pix = page.get_pixmap(dpi=100, clip=clip, colorspace=pymupdf.csGRAY)
    return "data:image/jpeg;base64," + base64.b64encode(pix.tobytes("jpeg", jpg_quality=60)).decode()


PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
body{font:15px/1.55 system-ui;max-width:900px;margin:0 auto;padding:0 16px 60vh;background:#fff;color:#111}
header{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:2px solid #333;z-index:1}
section{border-bottom:1px solid #bbb;padding:10px 8px;border-left:4px solid transparent}
section.cur{border-left-color:#2563eb}section.done{background:#eef8ee}h4{margin:0 0 6px}
img{display:block;max-width:100%;border:1px solid #ddd}p{margin:6px 0}
label.o{display:inline-block;margin:2px 14px 2px 0;padding:3px 0}
.fix input{box-sizing:border-box;width:100%;font:16px system-ui;padding:6px;margin-top:4px}
button,select{font:inherit;margin:2px 6px 2px 0}
</style>
<header><b>__TITLE__</b> — <span id="n"></span>
<select id="book"><option value="">cả hai quyển</option><option>VPR_01</option><option>VPR_03</option></select>
<label><input type="checkbox" id="hide"> ẩn mục đã chọn</label>
<button id="x">Xuất CSV</button><label>Nạp CSV đã làm <input type="file" id="imp" accept=".csv"></label></header>
<p>Chọn cách đọc đúng với chữ in. Phím tắt: <b>1</b> <b>2</b> <b>3</b> <b>4</b> chọn cho mục có vạch xanh rồi tự nhảy sang mục sau.
Chọn <i>Cả hai sai</i> thì gõ chữ đúng để thay đúng phần được tô.</p>
__CARDS__
<script>
const M=__META__,KEY=__KEY__;let S={},cur=0,warned=false;
try{S=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
M.forEach(m=>{if(!(m.id in S)&&m.judged)S[m.id]={v:m.judged}});
const $=id=>document.getElementById(id),card=k=>$('c'+k);
const opt=(m,v)=>v==='casai'||v==='khongro'?v:v===m.one?'1':'2';
const val=(m,o)=>o==='1'?m.one:o==='2'?(m.one==='review'?'lopchu':'review'):o;
function paint(k){const m=M[k],s=S[m.id],c=card(k),box=c.querySelector('.fix'),inp=box.querySelector('input');
 c.querySelectorAll('input[type=radio]').forEach(r=>r.checked=!!s&&r.value===opt(m,s.v));
 box.hidden=!(s&&s.v==='casai');inp.value=s&&s.t!==undefined?s.t:m.final;
 c.classList.toggle('done',!!s&&(s.v!=='casai'||s.t!==undefined))}
const count=()=>$('n').textContent=M.filter(m=>S[m.id]).length+'/'+M.length+' đã chọn';
function view(){const b=$('book').value,h=$('hide').checked;
 M.forEach((m,k)=>card(k).hidden=(!!b&&m.book!==b)||(h&&!!S[m.id]&&k!==cur));count()}
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){if(!warned){warned=true;alert('Trình duyệt không lưu được bài làm: hãy Xuất CSV trước khi đóng.')}}}
function focusCard(k){card(cur).classList.remove('cur');cur=k;card(cur).classList.add('cur')}
function next(k){for(let i=k+1;i<M.length;i++)if(!card(i).hidden){focusCard(i);card(i).scrollIntoView({block:'center'});break}}
function choose(k,o){const m=M[k],old=S[m.id]||{};S[m.id]={v:val(m,o),t:old.t};focusCard(k);paint(k);save();count()}
function pick(k,o){const v=o==='3'?'casai':o==='4'?'khongro':o;choose(k,v);
 if(v==='casai')card(k).querySelector('.fix input').focus();else{next(k);if($('hide').checked)view()}}
const index=el=>+el.closest('section').id.slice(1);
document.addEventListener('change',e=>{if(e.target.type!=='radio')return;const k=index(e.target),v=e.target.value;
 pick(k,v==='casai'?'3':v==='khongro'?'4':v)});
document.addEventListener('input',e=>{if(e.target.className!=='txt')return;const k=index(e.target);
 S[M[k].id]={v:'casai',t:e.target.value};card(k).classList.add('done');save();count()});
document.addEventListener('click',e=>{const s=e.target.closest&&e.target.closest('section');if(s)focusCard(+s.id.slice(1))});
document.addEventListener('keydown',e=>{if(e.target.className==='txt'){if(e.key==='Enter'){e.target.blur();next(index(e.target))}return}
 if(e.ctrlKey||e.metaKey||e.altKey||!'1234'.includes(e.key)||e.key.length!==1)return;e.preventDefault();pick(cur,e.key)});
$('book').onchange=()=>{view();const k=M.findIndex((_,i)=>!card(i).hidden);if(k>=0)focusCard(k)};$('hide').onchange=view;
const q=v=>'"'+String(v).replace(/"/g,'""')+'"';
$('x').onclick=()=>{const rows=['id,nhom,loai,quyet_dinh,tac_pham,trang_pdf,dong_viet_txt,ban_cu,lop_chu,chu_dung'];
 M.forEach(m=>{const s=S[m.id];if(!s)return;
  const right=s.v==='review'?m.final:s.v==='lopchu'?m.layer:s.v==='casai'&&s.t!==undefined?s.t:'';
  rows.push([m.id,m.grp,m.cls,s.v,m.book,m.page,m.line,m.final,m.layer,right].map((v,i)=>i<4?v:q(v)).join(','))});
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\\ufeff'+rows.join('\\r\\n')],{type:'text/csv'}));
 a.download=KEY+'.csv';a.click()};
function parse(s){const R=[[]];let v='',inq=false;s=s.replace(/^\\ufeff/,'');
 for(let i=0;i<s.length;i++){const c=s[i];
  if(inq){if(c==='"'){if(s[i+1]==='"'){v+='"';i++}else inq=false}else v+=c}
  else if(c==='"')inq=true;else if(c===','){R.at(-1).push(v);v=''}
  else if(c==='\\n'){R.at(-1).push(v);v='';R.push([])}else if(c!=='\\r')v+=c}
 R.at(-1).push(v);return R}
$('imp').onchange=async e=>{const R=parse(await e.target.files[0].text()),H=R.shift(),at=n=>H.indexOf(n);
 const ids=new Set(M.map(m=>m.id));let n=0;
 for(const r of R){const id=r[at('id')],v=r[at('quyet_dinh')];if(!ids.has(id)||!v)continue;
  S[id]={v,t:v==='casai'&&r[at('chu_dung')]?r[at('chu_dung')]:undefined};n++}
 M.forEach((_,k)=>paint(k));save();view();alert('Đã nạp '+n+' mục')};
M.forEach((_,k)=>paint(k));focusCard(0);view();
</script>"""


def write_page(path, title, items, docs, seed=3):
    rng = random.Random(seed)
    cards, meta = [], []
    for k, d in enumerate(items):
        one = "lopchu" if rng.random() < 0.5 else "review"  # which reading is shown first
        a, b = (d["layer"], d["final"]) if one == "lopchu" else (d["final"], d["layer"])

        def ctx(s):
            mid = html.escape(s) or "<i>(không có chữ)</i>"
            return f"{html.escape(d['left'])} <mark>{mid}</mark> {html.escape(d['right'])}"

        radios = "".join(
            f'<label class="o"><input type="radio" name="{d["id"]}" value="{v}"> {text}</label>'
            for v, text in [("1", "Cách 1 đúng"), ("2", "Cách 2 đúng"), ("casai", "Cả hai sai"), ("khongro", "Không rõ")])
        cards.append(
            f'<section id="c{k}"><h4>{d["id"]} · {d["book"]} · trang {d["page"]} · dòng {d["line"]}</h4>'
            f'<img loading="lazy" src="{crop(docs[d["book"]], d)}" alt="ảnh trang">'
            f'<p>1: {ctx(a)}</p><p>2: {ctx(b)}</p><div>{radios}</div>'
            '<div class="fix" hidden>Chữ đúng (Enter để sang mục sau):<input type="text" class="txt"></div></section>')
        meta.append({key: d[key] for key in ("id", "grp", "cls", "book", "page", "line", "final", "layer", "judged")}
                    | {"one": one})
    js = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")
    page = PAGE.replace("__TITLE__", title).replace("__CARDS__", "".join(cards))
    path.write_text(page.replace("__KEY__", js(path.stem)).replace("__META__", js(meta)), encoding="utf-8")


def main():
    from openpyxl import load_workbook

    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--deliver", default=str(Path.home() / "Downloads" / "deliver_v02"))
    ap.add_argument("--out", default="analysis/textlayer")
    args = ap.parse_args()
    out, docs, every = Path(args.out), {}, []
    for book in t.BOOKS:
        diffs, _, _, docs[book] = t.compare_book(book, Path(args.deliver))
        ws = load_workbook(out / f"{book}_lech.xlsx", read_only=True)["LECH"]
        listed = [(r[0], r[1], r[2], r[4] or "", r[5] or "") for r in ws.iter_rows(min_row=2, values_only=True)]
        for n, d in enumerate(diffs, 1):
            d["id"] = f"{book[-2:]}-{n:04d}"
        if listed != [(d["id"], d["page"], d["line"], d["final"], d["layer"]) for d in diffs]:
            raise SystemExit(f"{book}: differences no longer match {book}_lech.xlsx (source text changed?)")
        csv_path = out / f"duyet_{book}_mau.csv"
        judged = {r["id"]: r["quyet_dinh"] for r in csv.DictReader(open(csv_path, encoding="utf-8-sig"))} \
            if csv_path.exists() else {}
        for d in diffs:
            d["book"], d["judged"] = book, judged.get(d["id"], "")
        every += diffs
    for name, title, items in [("chon_AC", "Duyệt nhóm A+C", [d for d in every if d["grp"] != "B"]),
                               ("chon_B", "Duyệt nhóm B", [d for d in every if d["grp"] == "B"])]:
        path = out / f"{name}.html"
        write_page(path, title, items, docs)
        print(name, "items", len(items), "pre-judged", sum(bool(d["judged"]) for d in items),
              {b: sum(d["book"] == b for d in items) for b in t.BOOKS}, f"{path.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

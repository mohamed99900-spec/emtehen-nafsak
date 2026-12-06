# -*- coding: utf-8 -*-
"""History screen: search by lesson name + sort chips (newest / highest / lowest)."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_histfilter'

OLD = open('/tmp/hist_block.txt', encoding='utf-8').read()

NEW = r"""/* ================= history ================= */
/* The results log: search by lesson name, and order it by newest or by score. */
let HIST_Q='',HIST_SORT=(LS.get('imt_hsort','new')||'new');
function histRows(){
  let rows=S.attempts.slice();
  const q=HIST_Q.trim();
  if(q)rows=rows.filter(r=>String(r.title||'').indexOf(q)>=0);
  if(HIST_SORT==='hi')rows.sort((a,b)=>pctOf(b)-pctOf(a)||b.date-a.date);
  else if(HIST_SORT==='lo')rows.sort((a,b)=>pctOf(a)-pctOf(b)||b.date-a.date);
  else rows.sort((a,b)=>b.date-a.date);
  return rows;
}
function histChipStyle(on){
  return 'padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid '+
    (on?'transparent':'rgba(232,200,122,.2)')+';'+
    (on?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
}
function renderHistRows(){
  const list=$('#histList');if(!list)return;
  list.innerHTML='';
  const rows=histRows();
  if(!rows.length){
    list.innerHTML='<div class="empty">مفيش نتايج بالاسم ده.<br>جرّب كلمة تانية.</div>';
    return;
  }
  rows.forEach(r=>{
    const d=document.createElement('div');d.className='hrow';
    d.innerHTML=`<div class="hp">${ar(pctOf(r))}٪</div><div class="ht"><div class="a">${r.title}</div><div class="b">${ar(r.score)}/${ar(r.total)} · ${ARDATE(r.date)}</div></div>
      <button class="btn sm ghost">الشهادة</button>`;
    const hb=d.querySelector('button');
    if(pctOf(r)>=70){hb.onclick=()=>showCert(r);}
    else{hb.textContent='الشهادة من ٧٠٪';hb.disabled=true;hb.style.opacity='.45';hb.style.cursor='default';}
    list.appendChild(d);
  });
}
function renderHist(){
  const list=$('#histList');if(!list)return;
  const host=list.parentNode;
  let ctl=$('#histCtl');
  if(!ctl){
    ctl=document.createElement('div');ctl.id='histCtl';
    ctl.style.cssText='display:flex;flex-direction:column;gap:8px;margin:14px 0 2px';
    host.insertBefore(ctl,list);
  }
  if(!S.attempts.length){
    ctl.innerHTML='';
    list.innerHTML='<div class="empty">لم تؤدِّ أي امتحان بعد.<br>ابدأ بامتحان من درس في الرئيسية.</div>';
    return;
  }
  ctl.innerHTML='<input id="histQ" type="search" dir="auto" placeholder="دوّر باسم الدرس أو الامتحان" autocomplete="off" spellcheck="false" '+
    'style="width:100%;box-sizing:border-box;padding:11px 13px;border-radius:13px;border:1px solid rgba(232,200,122,.18);background:rgba(255,255,255,.03);color:#f5f1e6;font-family:inherit;font-size:13px">'+
    '<div id="histChips" style="display:flex;gap:8px;flex-wrap:wrap"></div>';
  const qEl=$('#histQ');qEl.value=HIST_Q;
  qEl.oninput=()=>{HIST_Q=qEl.value;renderHistRows();};
  const cb=$('#histChips');
  [['new','الأحدث'],['hi','الأعلى نتيجة'],['lo','الأقل نتيجة']].forEach(c=>{
    const b=document.createElement('button');b.type='button';b.textContent=c[1];
    b.style.cssText=histChipStyle(c[0]===HIST_SORT);
    b.onclick=()=>{HIST_SORT=c[0];LS.set('imt_hsort',c[0]);renderHist();};
    cb.appendChild(b);
  });
  renderHistRows();
}
$('#histBtn').onclick=()=>{
  $('#histSub').textContent=S.attempts.length?ar(S.attempts.length)+' محاولة محفوظة':'لا محاولات بعد';
  renderHist();go('history');
};"""


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'renderHistRows' in s:
        print('%-14s already has it' % label)
        return
    if s.count(OLD) != 1:
        print('%-14s ANCHOR %dx' % (label, s.count(OLD)))
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    open(path, 'w', encoding='utf-8').write(s.replace(OLD, NEW, 1))
    print('%-14s patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')

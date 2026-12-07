# -*- coding: utf-8 -*-
"""History screen: 'تصدير CSV' exports the visible results (respects search + sort) as a CSV file."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_histcsv'

HELP_OLD = "function renderHist(){"
HELP_NEW = r"""function csvCell(v){
  const s=(v===null||v===undefined)?'':String(v);
  return /[",\r\n;]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;
}
function subLabelNow(){
  try{if(typeof SUBLABEL!=='undefined'&&ACTIVE&&SUBLABEL[ACTIVE])return SUBLABEL[ACTIVE];}catch(e){}
  const t=document.title||'',i=t.lastIndexOf('\u2014');
  return i>=0?t.slice(i+1).trim():'';
}
function histCsvText(rows){
  const sub=subLabelNow();
  const pad=n=>String(n).padStart(2,'0');
  const out=[['التاريخ','المادة','الامتحان','الدرجة','من','النسبة','رقم الشهادة'].map(csvCell).join(',')];
  rows.forEach(r=>{
    const d=new Date(r.date);
    const ds=d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())+' '+pad(d.getHours())+':'+pad(d.getMinutes());
    out.push([ds,sub,r.title,r.score,r.total,pctOf(r),r.serial||''].map(csvCell).join(','));
  });
  return '\ufeff'+out.join('\r\n')+'\r\n';
}
function renderHist(){"""

BTN_OLD = "  ctl.appendChild(clr);\n  renderHistRows();"
BTN_NEW = r"""  const bar=document.createElement('div');
  bar.id='histBar';
  bar.style.cssText='display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:4px';
  clr.style.alignSelf='auto';clr.style.marginTop='0';
  ctl.appendChild(bar);bar.appendChild(clr);
  const exp=document.createElement('button');
  exp.type='button';exp.id='histCsv';exp.textContent='تصدير CSV';
  exp.style.cssText='padding:7px 12px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
  const flash=msg=>{if(!exp._t0)exp._t0=exp.textContent;exp.textContent=msg;clearTimeout(exp._t);exp._t=setTimeout(()=>{exp.textContent=exp._t0;},2200);};
  const copyTxt=t=>{
    try{
      const ta=document.createElement('textarea');ta.value=t;ta.style.cssText='position:fixed;left:-9999px;top:0';
      document.body.appendChild(ta);ta.focus();ta.select();document.execCommand('copy');document.body.removeChild(ta);return true;
    }catch(e){return false;}
  };
  exp.onclick=()=>{
    const rows=histRows();
    if(!rows.length){flash('مفيش نتايج تتصدّر');return;}
    const txt=histCsvText(rows);
    let ok=false;
    try{
      const blob=new Blob([txt],{type:'text/csv;charset=utf-8'});
      const url=URL.createObjectURL(blob);
      const a=document.createElement('a');
      a.href=url;a.download='emtehen-results-'+new Date().toISOString().slice(0,10)+'.csv';
      document.body.appendChild(a);a.click();
      setTimeout(()=>{URL.revokeObjectURL(url);if(a.parentNode)a.parentNode.removeChild(a);},2000);
      ok=true;
    }catch(e){ok=false;}
    if(ok){flash('اتنزّل ✓');}
    else if(copyTxt(txt)){flash('اتنسخ ✓');}
    else{flash('مش متاح هنا');}
  };
  bar.appendChild(exp);
  renderHistRows();"""


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'histCsv' in s:
        print('%-14s already has it' % label)
        return
    ch, cb = s.count(HELP_OLD), s.count(BTN_OLD)
    if ch != 1 or cb != 1:
        print('%-14s ANCHOR help=%dx btn=%dx' % (label, ch, cb))
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    s = s.replace(HELP_OLD, HELP_NEW, 1).replace(BTN_OLD, BTN_NEW, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('%-14s patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')

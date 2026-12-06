# -*- coding: utf-8 -*-
"""Add the 'النسخة الاحتياطية' card (export / import of local data) to the merged app and the ten subject pages."""
import os, shutil
SUBS=['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK='/downloads/fix/_pre_backup'

MOD = r"""/* ================= backup (export / import) ================= */
/* Everything is stored on the device only, so the student can export it to a file
   before reinstalling the app or changing phones, then import it back. */
function bkDump(){
  const out={app:'emtehen',v:1,at:new Date().toISOString(),data:{}};
  try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&k.indexOf('imt_')===0)out.data[k]=localStorage.getItem(k);}}catch(e){}
  return out;
}
function bkExport(){
  const d=bkDump();
  const blob=new Blob([JSON.stringify(d)],{type:'application/json'});
  const url=URL.createObjectURL(blob);
  const a=document.createElement('a');
  a.href=url;a.download='emtehen-backup-'+new Date().toISOString().slice(0,10)+'.json';
  document.body.appendChild(a);a.click();
  setTimeout(function(){URL.revokeObjectURL(url);a.remove();},2000);
}
function bkApply(o){
  const d=o&&o.data?o.data:null;
  if(!d||typeof d!=='object'){alert('الملف مش نسخة احتياطية من التطبيق.');return false;}
  const keys=Object.keys(d).filter(function(k){return k.indexOf('imt_')===0;});
  if(!keys.length){alert('مفيش بيانات في النسخة دي.');return false;}
  if(!confirm('هيتم استبدال بياناتك الحالية ببيانات النسخة ('+ar(keys.length)+' عنصر). نكمل؟'))return false;
  try{keys.forEach(function(k){localStorage.setItem(k,String(d[k]));});}catch(e){alert('مش قادر أكتب البيانات على الجهاز.');return false;}
  location.reload();
  return true;
}
function bkImportFile(f){
  const r=new FileReader();
  r.onload=function(){
    let o=null;
    try{o=JSON.parse(String(r.result));}catch(e){alert('الملف مش مقروء — اختار ملف النسخة الاحتياطية اللي طلعته من التطبيق.');return;}
    bkApply(o);
  };
  r.readAsText(f);
}
function renderBackup(){
  const bc=$('#backupCard');if(!bc)return;
  const n=Object.keys(bkDump().data).length;
  bc.innerHTML='<div class="card pad"><h3 style="margin:0 0 6px">النسخة الاحتياطية</h3><p style="margin:0 0 12px;color:#a3a196;font-size:13px;line-height:1.8">'+(n?ar(n)+' عنصر محفوظ على الجهاز':'مفيش بيانات محفوظة لسه')+' · صدّر بياناتك قبل ما تشيل التطبيق أو تغيّر الموبايل، واستوردها بعد التثبيت.</p><div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn sm" id="bkOut">صدّر بياناتي</button><button class="btn sm ghost" id="bkIn">استورد من ملف</button><button class="btn sm ghost" id="bkPasteBtn">الصق كود النسخة</button></div><div id="bkPaste" style="display:none;margin-top:10px"><textarea id="bkText" dir="ltr" placeholder="الصق كود النسخة هنا" style="width:100%;min-height:86px;border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.03);color:var(--cream);padding:10px;font-size:12px"></textarea><button class="btn sm" id="bkApplyBtn" style="margin-top:8px">استورد الكود</button></div><input type="file" id="bkFile" accept=".json,application/json" style="display:none"></div>';
  $('#bkOut').onclick=bkExport;
  $('#bkIn').onclick=function(){$('#bkFile').click();};
  $('#bkPasteBtn').onclick=function(){const p=$('#bkPaste');p.style.display=(p.style.display==='none'||!p.style.display)?'':'none';};
  $('#bkFile').onchange=function(e){const f=e.target.files&&e.target.files[0];if(f)bkImportFile(f);e.target.value='';};
  $('#bkApplyBtn').onclick=function(){
    const t=($('#bkText').value||'').trim();
    if(!t){alert('الصق كود النسخة الأول.');return;}
    let o=null;
    try{o=JSON.parse(t);}catch(e){alert('الكود مش مقروء — اتأكد إنك لصقت النسخة كلها.');return;}
    bkApply(o);
  };
}

"""

EDITS=[
 ("/* ================= search ================= */", MOD + "/* ================= search ================= */"),
 ("  renderPlan();\n  renderQuick();\n", "  renderPlan();\n  renderQuick();\n  renderBackup();\n"),
 ('        <div id="mistCard"></div>\n', '        <div id="mistCard"></div>\n        <div id="backupCard"></div>\n'),
]

targets=[('/downloads/merged/src/app.js','merged-app.js')]+[('/downloads/fix/%s/index.html'%s,s+'.html') for s in SUBS]
os.makedirs(BAK,exist_ok=True)
for p,label in targets:
    s=open(p,encoding='utf-8').read()
    if 'id="backupCard"' in s:
        print('%-12s already has it'%label); continue
    b=os.path.join(BAK,label)
    if not os.path.exists(b): shutil.copy(p,b)
    ok=True
    for old,new in EDITS:
        n=s.count(old)
        if n!=1: print('%-12s ANCHOR %dx: %r'%(label,n,old[:50])); ok=False; break
        s=s.replace(old,new,1)
    if ok:
        open(p,'w',encoding='utf-8').write(s)
        print('%-12s patched %d bytes'%(label,len(s.encode())))

t='/downloads/merged/src/index.template.html'
h=open(t,encoding='utf-8').read()
if 'id="backupCard"' in h:
    print('template already has it')
else:
    shutil.copy(t, os.path.join(BAK,'index.template.html'))
    old='        <div id="mistCard"></div>\n'
    assert h.count(old)==1, h.count(old)
    h=h.replace(old, old+'        <div id="backupCard"></div>\n',1)
    open(t,'w',encoding='utf-8').write(h)
    print('template patched %d bytes'%len(h.encode()))

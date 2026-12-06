# -*- coding: utf-8 -*-
"""Add a 'آخر ٧ أيام' progress card to the home screen (exams, average, active days)."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_week'

MOD = """/* ================= last seven days ================= */
/* A small home card: how much the student actually studied this week. */
function weekStats(){
  const from=Date.now()-7*24*3600*1000;
  const rows=S.attempts.filter(a=>a&&a.date&&a.date>=from);
  const days={};
  rows.forEach(a=>{const d=new Date(a.date);days[d.getFullYear()+'-'+d.getMonth()+'-'+d.getDate()]=1;});
  const avg=rows.length?Math.round(rows.reduce((s,a)=>s+pctOf(a),0)/rows.length):null;
  return {n:rows.length,avg:avg,days:Object.keys(days).length};
}
function renderWeek(){
  const pc=$('#planCard');
  if(!pc||!pc.parentNode)return;
  let wc=$('#weekCard');
  if(!wc){wc=document.createElement('div');wc.id='weekCard';pc.parentNode.insertBefore(wc,pc);}
  const w=weekStats();
  if(!w.n){
    wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 6px">آخر ٧ أيام</h3><p style="margin:0;color:#a3a196;font-size:13px;line-height:1.8">لسه مفيش امتحانات في آخر أسبوع — ابدأ بدرس واحد النهاردة.</p></div>';
    return;
  }
  wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 8px">آخر ٧ أيام</h3><div class="stats">'+
    '<div class="stat"><div class="v">'+ar(w.n)+'</div><div class="k">امتحان</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.avg)+'٪</div><div class="k">متوسط النتيجة</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.days)+' من ٧</div><div class="k">أيام مذاكرة</div></div></div></div>';
}

"""

EDITS = [
 ("function renderHome(){", MOD + "function renderHome(){"),
 ("  renderPlan();\n", "  renderWeek();\n  renderPlan();\n"),
]

targets = [('/downloads/merged/src/app.js','merged-app.js')] + \
          [('/downloads/fix/%s/index.html'%s, s+'.html') for s in SUBS]
os.makedirs(BAK, exist_ok=True)
for p,label in targets:
    s = open(p,encoding='utf-8').read()
    if 'renderWeek' in s:
        print('%-14s already has it'%label); continue
    b = os.path.join(BAK,label)
    if not os.path.exists(b): shutil.copy(p,b)
    ok = True
    for old,new in EDITS:
        n = s.count(old)
        if n != 1:
            print('%-14s ANCHOR %dx: %r'%(label,n,old[:40])); ok=False; break
        s = s.replace(old,new,1)
    if ok:
        open(p,'w',encoding='utf-8').write(s)
        print('%-14s patched %d bytes'%(label,len(s.encode())))

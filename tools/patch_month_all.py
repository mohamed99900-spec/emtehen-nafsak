# -*- coding: utf-8 -*-
"""Add a 30-day summary line inside the last-seven-days card (and use it when the week is empty)."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_month'

OLD = open('/tmp/renderweek.txt', encoding='utf-8').read()

NEW = r"""function monthStats(){
  const from=Date.now()-30*24*3600*1000;
  const rows=S.attempts.filter(a=>a&&a.date&&a.date>=from);
  const days={};
  rows.forEach(a=>{const d=new Date(a.date);days[d.getFullYear()+'-'+d.getMonth()+'-'+d.getDate()]=1;});
  const avg=rows.length?Math.round(rows.reduce((s,a)=>s+pctOf(a),0)/rows.length):null;
  return {n:rows.length,avg:avg,days:Object.keys(days).length};
}
/* Arabic counts: 1 and 2 have their own words, 3-10 take the plural, 11+ the singular. */
function cntPhrase(n,one,two,few,many){
  if(n===1)return one;
  if(n===2)return two;
  return ar(n)+' '+(n<=10?few:many);
}
function monthLine(){
  const m=monthStats();
  if(!m.n)return '';
  const b=v=>'<b style="color:#e8c87a">'+v+'</b>';
  const exams=cntPhrase(m.n,'امتحان واحد','امتحانين','امتحانات','امتحان');
  const days=cntPhrase(m.days,'يوم واحد','يومين','أيام','يوم');
  return '<p style="margin:9px 0 0;padding-top:9px;border-top:1px solid rgba(232,200,122,.14);font-size:12px;color:#a3a196">'+
    'آخر ٣٠ يوم: '+b(exams)+' · متوسط '+b(ar(m.avg)+'٪')+' · مذاكرة في '+b(days)+'</p>';
}
function renderWeek(){
  const pc=$('#planCard');
  if(!pc||!pc.parentNode)return;
  let wc=$('#weekCard');
  if(!wc){wc=document.createElement('div');wc.id='weekCard';pc.parentNode.insertBefore(wc,pc);}
  const w=weekStats();
  if(!w.n){
    wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 6px">آخر ٧ أيام</h3><p style="margin:0;color:#a3a196;font-size:13px;line-height:1.8">لسه مفيش امتحانات في آخر أسبوع — ابدأ بدرس واحد النهاردة.</p>'+monthLine()+'</div>';
    return;
  }
  wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 8px">آخر ٧ أيام</h3><div class="stats">'+
    '<div class="stat"><div class="v">'+ar(w.n)+'</div><div class="k">امتحان</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.avg)+'٪</div><div class="k">متوسط النتيجة</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.days)+' من ٧</div><div class="k">أيام مذاكرة</div></div></div>'+
    '<p style="margin:10px 0 0;font-size:12.5px;color:#e8c87a">'+streakText(streakDays())+'</p>'+monthLine()+'</div>';
}
"""


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'monthLine' in s:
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

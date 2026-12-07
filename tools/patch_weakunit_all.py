# -*- coding: utf-8 -*-
"""Week card: a 'أضعف وحدة' line naming the unit with the lowest average, one tap to drill it."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_weakunit'

FUNCS_OLD = "function renderWeek(){"
FUNCS_NEW = r"""/* ================= weakest unit ================= */
/* Which unit the student scores lowest in, from their own attempts, one tap to drill it. */
function unitStats(){
  return UNITS.map(u=>{
    const keys=u.lessons.map(l=>l.key);
    let sum=0,n=0;
    S.attempts.forEach(a=>{
      const k=String((a&&a.key)||'');
      let inUnit=false;
      if(k.indexOf('lesson:')===0){inUnit=keys.indexOf(k.split(':')[1])>=0;}
      else if(k==='unit:'+u.title)inUnit=true;
      if(inUnit){sum+=pctOf(a);n++;}
    });
    return {title:u.title,avg:n?Math.round(sum/n):null,n:n};
  });
}
function renderWeakUnit(){
  const host=$('#weakUnit');if(!host)return;
  const tried=unitStats().filter(u=>u.avg!==null).sort((a,b)=>a.avg-b.avg);
  if(tried.length<2){host.innerHTML='';return;}
  const st=tried[0];
  host.innerHTML='<button type="button" id="weakUnitGo" style="display:block;width:100%;box-sizing:border-box;padding:10px 12px;border-radius:13px;font-family:inherit;font-size:12.5px;cursor:pointer;text-align:right;border:1px solid rgba(232,200,122,.2);background:rgba(255,255,255,.03);color:#f5f1e6;unicode-bidi:plaintext">'+
    'أضعف وحدة: <b style="color:#e8c87a">'+st.title+'</b> · متوسط '+ar(st.avg)+'٪ — دوس تذاكرها</button>';
  const b=$('#weakUnitGo');
  if(b)b.onclick=()=>startExam('unit:'+st.title);
}
function renderWeek(){"""

WEEK_OLD = """  const w=weekStats();
  if(!w.n){
    wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 6px">آخر ٧ أيام</h3><p style="margin:0;color:#a3a196;font-size:13px;line-height:1.8">لسه مفيش امتحانات في آخر أسبوع — ابدأ بدرس واحد النهاردة.</p>'+weekGoal()+monthLine()+'</div>';
    return;
  }
  wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 8px">آخر ٧ أيام</h3><div class="stats">'+
    '<div class="stat"><div class="v">'+ar(w.n)+'</div><div class="k">امتحان</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.avg)+'٪</div><div class="k">متوسط النتيجة</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.days)+' من ٧</div><div class="k">أيام مذاكرة</div></div></div>'+
    '<p style="margin:10px 0 0;font-size:12.5px;color:#e8c87a">'+streakText(streakDays())+'</p>'+weekGoal()+monthLine()+'</div>';
}"""
WEEK_NEW = """  const w=weekStats();
  if(!w.n){
    wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 6px">آخر ٧ أيام</h3><p style="margin:0;color:#a3a196;font-size:13px;line-height:1.8">لسه مفيش امتحانات في آخر أسبوع — ابدأ بدرس واحد النهاردة.</p>'+weekGoal()+monthLine()+'<div id="weakUnit" style="margin-top:10px"></div></div>';
    renderWeakUnit();
    return;
  }
  wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 8px">آخر ٧ أيام</h3><div class="stats">'+
    '<div class="stat"><div class="v">'+ar(w.n)+'</div><div class="k">امتحان</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.avg)+'٪</div><div class="k">متوسط النتيجة</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.days)+' من ٧</div><div class="k">أيام مذاكرة</div></div></div>'+
    '<p style="margin:10px 0 0;font-size:12.5px;color:#e8c87a">'+streakText(streakDays())+'</p>'+weekGoal()+monthLine()+'<div id="weakUnit" style="margin-top:10px"></div></div>';
  renderWeakUnit();
}"""


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'renderWeakUnit' in s:
        print('%-16s already has it' % label)
        return
    counts = [s.count(FUNCS_OLD), s.count(WEEK_OLD)]
    if counts != [1, 1]:
        print('%-16s ANCHORS %s' % (label, counts))
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    s = s.replace(FUNCS_OLD, FUNCS_NEW, 1).replace(WEEK_OLD, WEEK_NEW, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('%-16s patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')

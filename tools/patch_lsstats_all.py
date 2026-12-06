# -*- coding: utf-8 -*-
"""Per-lesson stats: attempts count + average score, in the lesson screen and on the lesson row."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_lsstats'

HELPERS = """/* ================= per-lesson stats ================= */
/* how many tries the student took in this lesson, the average and the best */
function lessonStats(key){
  const pre='lesson:'+key+':';
  const rows=S.attempts.filter(a=>String(a.key||'').indexOf(pre)===0);
  const avg=rows.length?Math.round(rows.reduce((s,a)=>s+pctOf(a),0)/rows.length):null;
  const best=rows.length?Math.max(...rows.map(pctOf)):null;
  return {n:rows.length,avg:avg,best:best};
}
function renderLessonStats(key){
  const hero=document.querySelector('#lesson .lhero');
  if(!hero||!hero.parentNode)return;
  let el=$('#lsStats');
  if(!el){el=document.createElement('div');el.id='lsStats';el.className='card pad';}
  if(el.parentNode!==hero.parentNode||el.previousElementSibling!==hero)hero.parentNode.insertBefore(el,hero.nextSibling);
  const st=lessonStats(key);
  if(!st.n){
    el.innerHTML='<h3 style="margin:0 0 6px;font-size:14px">إحصاءاتك في الدرس ده</h3>'+
      '<p style="margin:0;color:#a3a196;font-size:12.5px;line-height:1.8">لسه ما امتحنتش الدرس ده — أول امتحان هيبدأ إحصاءاتك هنا.</p>';
    return;
  }
  el.innerHTML='<h3 style="margin:0 0 2px;font-size:14px">إحصاءاتك في الدرس ده</h3>'+
    '<div class="stats">'+
    '<div class="stat"><div class="v">'+ar(st.n)+'</div><div class="k">محاولة</div></div>'+
    '<div class="stat"><div class="v">'+ar(st.avg)+'٪</div><div class="k">متوسط النتيجة</div></div>'+
    '<div class="stat"><div class="v">'+ar(st.best)+'٪</div><div class="k">أفضل نتيجة</div></div></div>';
}
"""

EDITS = [
    ("function openLesson(key){", HELPERS + "function openLesson(key){"),
    ("      const bestL=bestOf('lesson:'+l.key);",
     "      const bestL=bestOf('lesson:'+l.key);\n      const avgL=lessonStats(l.key).avg;"),
    ("<div class=\"b\">${ar(l.pool.length)} سؤالًا · ${ar(doneN)} محاولة</div>",
     "<div class=\"b\">${ar(l.pool.length)} سؤالًا · ${ar(doneN)} محاولة${avgL!==null?' · متوسط '+ar(avgL)+'٪':''}</div>"),
    ("  $('#reviewBtn').onclick=()=>startExam('review:'+key,l,true);\n  go('lesson');",
     "  $('#reviewBtn').onclick=()=>startExam('review:'+key,l,true);\n  renderLessonStats(key);\n  go('lesson');"),
]


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'renderLessonStats' in s:
        print('%-14s already has it' % label)
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    for old, new in EDITS:
        n = s.count(old)
        if n != 1:
            print('%-14s ANCHOR %dx: %r' % (label, n, old[:60]))
            return
        s = s.replace(old, new, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('%-14s patched %d bytes' % (label, len(s.encode())))


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')

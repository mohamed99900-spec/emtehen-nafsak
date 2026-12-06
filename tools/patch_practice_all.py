# -*- coding: utf-8 -*-
"""Add 'تدريب فوري' (instant-feedback practice) to the merged app and the ten subject pages.

Practice: 25 questions from the lesson bank in random order, the choice is judged the
moment it is picked (green/red, then locked), no timer, not saved as a resumable exam,
wrong answers still feed the mistakes notebook, and the score is shown but not counted
as an attempt (so it never mints a certificate or inflates the student's stats).
"""
import os, shutil
SUBS = ['english', 'math', 'psych', 'ar', 'phys', 'chem', 'pr', 'ac', 'bm', 'hist']
BAK = '/downloads/fix/_pre_practice'

EDITS = [
 ("  if(key==='mistakes') return seeded(mistPool(),11);",
  "  if(key==='mistakes') return seeded(mistPool(),11);\n  if(key.startsWith('practice:')) return seeded(lesson?lesson.pool:[],Math.floor(Math.random()*99991));"),
 ("  if(key==='mistakes') return 'امتحان الأخطاء';",
  "  if(key==='mistakes') return 'امتحان الأخطاء';\n  if(key.startsWith('practice:')) return 'تدريب — '+(lesson?lesson.title:'');"),
 ("""  E={key,title:examTitle(key,lesson),qs,ans:new Array(qs.length).fill(-1),i:0,review:!!review,
     secs:review?0:(key==='quick'?360:Math.round(qs.length*72)),left:review?0:(key==='quick'?360:Math.round(qs.length*72)),started:Date.now(),scope:lesson?lesson.key:''};""",
  """  const pr=key.startsWith('practice:');
  E={key,title:examTitle(key,lesson),qs,ans:new Array(qs.length).fill(-1),i:0,review:!!review,practice:pr,notimer:pr,
     secs:(review||pr)?0:(key==='quick'?360:Math.round(qs.length*72)),left:(review||pr)?0:(key==='quick'?360:Math.round(qs.length*72)),started:Date.now(),scope:lesson?lesson.key:''};"""),
 ("  if(!review){clearInterval(TICK);TICK=setInterval(tick,1000);}",
  "  if(!review&&!pr){clearInterval(TICK);TICK=setInterval(tick,1000);}"),
 ("  $('#qType').textContent=review?'مراجعة':'اختيار من متعدد';",
  "  $('#qType').textContent=review?'مراجعة':(pr?'تدريب فوري':'اختيار من متعدد');"),
 ("function tick(){\n  if(!E||E.review)return;",
  "function tick(){\n  if(!E||E.review||E.notimer)return;"),
 ("  if(!E||E.review){t.textContent='مراجعة';t.classList.remove('low');return;}",
  "  if(!E||E.review||E.notimer){t.textContent=(E&&E.notimer)?'تدريب':'مراجعة';t.classList.remove('low');return;}"),
 ("    }else if(E.ans[E.i]===oi)d.classList.add('sel');",
  "    }else if(E.practice&&E.ans[E.i]>=0){if(oi===q.answer)d.classList.add('correct');if(oi===E.ans[E.i]&&oi!==q.answer)d.classList.add('wrong');}\n    else if(E.ans[E.i]===oi)d.classList.add('sel');"),
 ("    d.onclick=()=>{if(E.review)return;E.ans[E.i]=oi;renderQ();saveLive();};",
  "    d.onclick=()=>{if(E.review||(E.practice&&E.ans[E.i]>=0))return;E.ans[E.i]=oi;renderQ();saveLive();};"),
 ("  if(!E||E.review||!E.qs||!E.qs.length)return;",
  "  if(!E||E.review||E.practice||!E.qs||!E.qs.length)return;"),
 ("  mistUpdate(E.qs,E.ans);\n  S.attempts.unshift(rec);save();",
  "  mistUpdate(E.qs,E.ans);\n  if(!E.practice){S.attempts.unshift(rec);save();}"),
 ("  const canCert=pct>=70;",
  "  const canCert=pct>=70&&!E.practice;"),
 ("  if(chEl){chEl.textContent=canCert?'شهادتك جاهزة — الشهادة تُمنح من ٧٠٪ وطالع':'الشهادة تُمنح من ٧٠٪ وطالع — نتيجتك '+ar(pct)+'٪، ذاكر وحاول تاني.';chEl.style.color=canCert?'var(--ok)':'var(--warn)';}",
  "  if(chEl){if(E.practice){chEl.textContent='تدريب — النتيجة دي مش بتتحسب في الشهادة ولا في محاولاتك.';chEl.style.color='var(--muted)';}else{chEl.textContent=canCert?'شهادتك جاهزة — الشهادة تُمنح من ٧٠٪ وطالع':'الشهادة تُمنح من ٧٠٪ وطالع — نتيجتك '+ar(pct)+'٪، ذاكر وحاول تاني.';chEl.style.color=canCert?'var(--ok)':'var(--warn)';}}"),
 ("  $('#reviewInfo').textContent=",
  """  const pt=document.createElement('div');
  pt.className='extile';
  pt.innerHTML='<div class="en">تدريب فوري</div><div class="em">تصحيح على طول، من غير وقت</div>';
  pt.onclick=()=>startExam('practice:'+key,l);
  grid.appendChild(pt);
  $('#reviewInfo').textContent="""),
]

targets = [('/downloads/merged/src/app.js', 'merged-app.js')] + \
          [('/downloads/fix/%s/index.html' % s, s + '.html') for s in SUBS]
os.makedirs(BAK, exist_ok=True)
for p, label in targets:
    s = open(p, encoding='utf-8').read()
    if "تدريب فوري" in s:
        print('%-14s already has it' % label); continue
    b = os.path.join(BAK, label)
    if not os.path.exists(b): shutil.copy(p, b)
    ok = True
    for old, new in EDITS:
        n = s.count(old)
        if n != 1:
            print('%-14s ANCHOR %dx: %r' % (label, n, old[:60])); ok = False; break
        s = s.replace(old, new, 1)
    if ok:
        open(p, 'w', encoding='utf-8').write(s)
        print('%-14s patched %d bytes' % (label, len(s.encode())))

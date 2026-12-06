# -*- coding: utf-8 -*-
"""Order the lessons inside each unit by weakest average first (untried lessons keep curriculum order after them)."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_weakorder'

HELPERS = """/* ================= lesson order ================= */
/* Inside a unit, the lessons the student already tried come first, weakest
   average at the top, so the ones that need work are the first thing they see.
   Lessons never tried keep their curriculum order after them. */
function orderLessonsByWeak(list){
  const tried=[],fresh=[];
  list.forEach(l=>{const a=lessonStats(l.key).avg;a===null?fresh.push(l):tried.push({l:l,a:a});});
  tried.sort((x,y)=>x.a-y.a);
  return tried.map(x=>x.l).concat(fresh);
}
function weakNote(list){
  return list.some(l=>lessonStats(l.key).avg!==null)?' · مرتّبة بالأضعف الأول':'';
}
"""

EDITS = [
    ("function renderHome(){", HELPERS + "function renderHome(){"),
    ("    vis.forEach(l=>{", "    orderLessonsByWeak(vis).forEach(l=>{"),
    ('<p>${ar(vis.length)} دروس · ${ar(q)} سؤالًا في البنك</p>',
     '<p>${ar(vis.length)} دروس · ${ar(q)} سؤالًا في البنك${weakNote(vis)}</p>'),
    # the lesson row badge looked up the bare 'lesson:<key>' key, which no real
    # attempt ever has (real keys are 'lesson:<key>:<n>'), so a tried lesson
    # still said «جديد». Use the prefix-based best instead.
    ("      const bestL=bestOf('lesson:'+l.key);",
     "      const bestL=lessonStats(l.key).best;"),
]


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'orderLessonsByWeak' in s:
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

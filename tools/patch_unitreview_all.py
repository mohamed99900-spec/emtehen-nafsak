# -*- coding: utf-8 -*-
"""Result screen: after a unit exam under 70%, a button opens a review of the whole unit."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_unitreview'

A_OLD = """  const rb=$('#revBtn');
  if(rb){
    const l=LESSONS.find(x=>x.key===E.scope);
    if(l&&pct<70){rb.style.display='';rb.onclick=()=>startExam('review:'+l.key,l,true);}
    else{rb.style.display='none';}
  }"""
A_NEW = """  const rb=$('#revBtn');
  if(rb){
    const l=LESSONS.find(x=>x.key===E.scope);
    const uk=(E.key&&E.key.indexOf('unit:')===0)?E.key.slice(5):'';
    if(l&&pct<70){rb.style.display='';rb.textContent='راجع الدرس';rb.onclick=()=>startExam('review:'+l.key,l,true);}
    else if(uk&&pct<70){rb.style.display='';rb.textContent='راجع دروس الوحدة';rb.onclick=()=>startExam('ureview:'+uk,null,true);}
    else{rb.style.display='none';}
  }"""

B_OLD = "  if(key.startsWith('review:')) return lesson.pool.slice();"
B_NEW = """  if(key.startsWith('review:')) return lesson.pool.slice();
  if(key.startsWith('ureview:')){const u=UNITS.find(x=>x.title===key.slice(8));
    return u?u.lessons.flatMap(l=>l.pool):[];}"""

C_OLD = "  if(key.startsWith('review:')) return 'مراجعة '+lesson.title;"
C_NEW = """  if(key.startsWith('review:')) return 'مراجعة '+lesson.title;
  if(key.startsWith('ureview:')) return 'مراجعة وحدة '+key.slice(8);"""

D_OLD = "  if(E.review){go('lesson');return;}"
D_NEW = """  if(E.review){
    if(E.key&&E.key.indexOf('ureview:')===0){renderHome();go('home');return;}
    go('lesson');return;
  }"""


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'ureview' in s:
        print('%-16s already has it' % label)
        return
    counts = [s.count(A_OLD), s.count(B_OLD), s.count(C_OLD), s.count(D_OLD)]
    if counts != [1, 1, 1, 1]:
        print('%-16s ANCHORS %s' % (label, counts))
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    s = (s.replace(A_OLD, A_NEW, 1).replace(B_OLD, B_NEW, 1)
          .replace(C_OLD, C_NEW, 1).replace(D_OLD, D_NEW, 1))
    open(path, 'w', encoding='utf-8').write(s)
    print('%-16s patched' % label)


MSG_OLD = "  const msg=pct>=90?'ممتاز — إتقان كامل':pct>=75?'جيد جدًا — أنت على الطريق':pct>=50?'مقبول — راجع الأخطاء':'تحتاج مراجعة الدرس';"
MSG_NEW = "  const msg=pct>=90?'ممتاز — إتقان كامل':pct>=75?'جيد جدًا — أنت على الطريق':pct>=50?'مقبول — راجع الأخطاء':(E.scope?'تحتاج مراجعة الدرس':(E.key&&E.key.indexOf('unit:')===0)?'تحتاج مراجعة الوحدة':'تحتاج مراجعة');"


def patch_msg(path, label):
    s = open(path, encoding='utf-8').read()
    if MSG_NEW in s:
        print('%-16s msg already' % label)
        return
    if s.count(MSG_OLD) != 1:
        print('%-16s MSG ANCHOR %dx' % (label, s.count(MSG_OLD)))
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    open(path, 'w', encoding='utf-8').write(s.replace(MSG_OLD, MSG_NEW, 1))
    print('%-16s msg patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
patch_msg('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')
    patch_msg('/downloads/fix/%s/index.html' % sub, sub + '.html')

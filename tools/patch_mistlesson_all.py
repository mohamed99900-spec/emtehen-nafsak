# -*- coding: utf-8 -*-
"""Mistakes card: show which lessons the wrong answers come from, tap one to drill it."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_mistlesson'

FUNCS_OLD = "function renderHome(){"
FUNCS_NEW = r"""/* ================= mistakes by lesson ================= */
/* Where the wrong answers come from: the lessons with the most mistakes first,
   each one a tap away from an exam built only from that lesson's mistakes. */
function mistByLesson(){
  const out=new Map();
  mistPool().forEach(q=>{out.set(q.lesson,(out.get(q.lesson)||0)+1);});
  return [...out.entries()].sort((a,b)=>b[1]-a[1]);
}
function mistLessonList(host){
  const groups=mistByLesson();
  if(groups.length<2)return;
  const card=host.querySelector('.card');if(!card)return;
  const box=document.createElement('div');
  box.id='mistByLesson';
  box.style.cssText='padding:0 14px 10px;display:flex;flex-direction:column;gap:6px';
  const head=document.createElement('div');
  head.style.cssText='font-size:11.5px;color:#a3a196;margin:0 0 1px;unicode-bidi:plaintext';
  head.textContent='غلطاتك متجمّعة في '+cntPhrase(groups.length,'درس واحد','درسين','دروس','درس')+':';
  box.appendChild(head);
  groups.slice(0,3).forEach(g=>{
    const title=g[0],n=g[1];
    const l=LESSONS.find(x=>x.title===title);
    const row=document.createElement('button');
    row.type='button';
    row.style.cssText='display:flex;align-items:center;gap:8px;width:100%;box-sizing:border-box;padding:9px 11px;border-radius:12px;font-family:inherit;font-size:12.5px;cursor:pointer;border:1px solid rgba(232,200,122,.18);background:rgba(255,255,255,.03);color:#f5f1e6;text-align:right';
    row.innerHTML='<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'+title+'</span>'+
      '<span style="flex:none;color:#e8c87a;font-weight:700;unicode-bidi:plaintext">'+cntPhrase(n,'سؤال واحد','سؤالين','أسئلة','سؤالًا')+'</span>';
    row.onclick=(ev)=>{if(ev)ev.stopPropagation();startExam('mistakes:'+(l?l.key:''),l);};
    box.appendChild(row);
  });
  const clr=card.querySelector('#mistClear');
  const holder=clr?clr.parentNode:null;
  if(holder&&holder.parentNode===card)card.insertBefore(box,holder);else card.appendChild(box);
}
function renderHome(){"""

POOL_OLD = "  if(key==='mistakes') return seeded(mistPool(),11);"
POOL_NEW = r"""  if(key==='mistakes') return seeded(mistPool(),11);
  if(key.startsWith('mistakes:')){const lk=key.slice(9);const l=LESSONS.find(x=>x.key===lk);
    return seeded(mistPool().filter(q=>!l||q.lesson===l.title),11);}"""

TITLE_OLD = "  if(key==='mistakes') return 'امتحان الأخطاء';"
TITLE_NEW = r"""  if(key==='mistakes') return 'امتحان الأخطاء';
  if(key.startsWith('mistakes:')){const l=LESSONS.find(x=>x.key===key.slice(9));return 'امتحان أخطاء '+(l?l.title:'');}"""

GO_OLD = "      $('#mistGo').onclick=()=>startExam('mistakes');"
GO_NEW = "      $('#mistGo').onclick=()=>startExam('mistakes');\n      mistLessonList(mc);"


def _prep(path, label, anchors, marker):
    s = open(path, encoding='utf-8').read()
    if marker in s:
        print('%-16s already has it' % label)
        return None
    counts = [s.count(a) for a in anchors]
    if counts != [1] * len(anchors):
        print('%-16s ANCHORS %s' % (label, counts))
        return None
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    return s


def patch(path, label):
    anchors = [FUNCS_OLD, POOL_OLD, TITLE_OLD, GO_OLD]
    s = _prep(path, label, anchors, 'mistByLesson')
    if s is None:
        return
    s = (s.replace(FUNCS_OLD, FUNCS_NEW, 1).replace(POOL_OLD, POOL_NEW, 1)
          .replace(TITLE_OLD, TITLE_NEW, 1).replace(GO_OLD, GO_NEW, 1))
    open(path, 'w', encoding='utf-8').write(s)
    print('%-16s patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')

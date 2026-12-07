# -*- coding: utf-8 -*-
"""Home card: retake the most recent exam that scored under 70%."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_retry'

FUNCS_OLD = "function renderHome(){"
FUNCS_NEW = r"""/* ================= retake the last failing exam ================= */
/* The most recent exam under 70% comes back as a card, one tap to try it again. */
function lastFail(){
  const rows=S.attempts.filter(a=>a&&a.key&&pctOf(a)<70&&String(a.key).indexOf('mistakes')!==0);
  if(!rows.length)return null;
  return rows.slice().sort((a,b)=>(b.date||0)-(a.date||0))[0];
}
function retryExam(a){
  const k=String((a&&a.key)||'');
  if(k.indexOf('lesson:')===0){const l=LESSONS.find(x=>x.key===a.scope);startExam(k,l);return true;}
  if(k.indexOf('unit:')===0||k==='final'||k==='quick'){startExam(k);return true;}
  return false;
}
function renderRetry(){
  const rc=$('#retryCard');if(!rc)return;
  const a=lastFail();
  if(!a||loadLive()){rc.innerHTML='';return;}
  const total=a.total||0;
  rc.innerHTML='<div class="card unit open"><div class="head" id="retryGo"><div class="dot"></div>'+
    '<div class="t"><h3>أعد آخر امتحان</h3><p>'+a.title+' · '+ar(a.score)+' من '+ar(total)+' · '+ARDATE(a.date)+'</p></div>'+
    '<div class="badge">أعد</div></div></div>';
  const b=$('#retryGo');
  if(b)b.onclick=()=>{if(!retryExam(a))renderHome();};
}
function renderHome(){"""

CALL_OLD = "  renderLastExam();"
CALL_NEW = "  renderLastExam();\n  renderRetry();"

MARK_OLD = '<div id="lastExamCard"></div>'
MARK_NEW = '<div id="lastExamCard"></div>\n        <div id="retryCard"></div>'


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


def patch_code(path, label):
    s = _prep(path, label, [FUNCS_OLD, CALL_OLD], 'renderRetry')
    if s is None:
        return
    s = s.replace(FUNCS_OLD, FUNCS_NEW, 1).replace(CALL_OLD, CALL_NEW, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('%-16s patched' % label)


def patch_markup(path, label):
    s = _prep(path, label, [MARK_OLD], '<div id="retryCard"></div>')
    if s is None:
        return
    open(path, 'w', encoding='utf-8').write(s.replace(MARK_OLD, MARK_NEW, 1))
    print('%-16s markup patched' % label)


os.makedirs(BAK, exist_ok=True)
patch_code('/downloads/merged/src/app.js', 'merged-app.js')
patch_markup('/downloads/merged/src/index.template.html', 'merged-template.html')
for sub in SUBS:
    patch_code('/downloads/fix/%s/index.html' % sub, sub + '.html')
    patch_markup('/downloads/fix/%s/index.html' % sub, sub + '.html')

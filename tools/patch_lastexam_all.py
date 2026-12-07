# -*- coding: utf-8 -*-
"""Home card: 'راجع آخر امتحان' reopens the questions of the last finished exam with the answers."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_lastexam'

FUNCS_OLD = "function renderHome(){"
FUNCS_NEW = r"""/* ================= last exam review ================= */
/* A home card that reopens the questions of the last exam the student finished,
   with their own answers and the correct ones — the same review screen as the result. */
function lastExamKey(){return 'imt_lastx_'+((typeof ACTIVE!=='undefined'&&ACTIVE)?ACTIVE:'');}
function lastExamSnap(){try{return LS.get(lastExamKey(),null);}catch(e){return null;}}
function openLastExam(){
  const sn=lastExamSnap();
  if(!sn||!sn.ids||!sn.ids.length)return false;
  const qs=sn.ids.map(findQ).filter(Boolean);
  if(qs.length!==sn.ids.length)return false;
  const total=sn.total||qs.length;
  const rec={id:'R'+sn.date,key:sn.key,title:sn.title,scope:sn.scope||'',score:sn.score,total:total,
    pct:Math.round(sn.score/total*100),date:sn.date,serial:sn.serial||''};
  E={key:sn.key,title:sn.title,scope:sn.scope||'',qs:qs,ans:(sn.ans||[]).slice(),i:0,review:false,
    practice:false,notimer:true,done:true,left:0,secs:0,started:sn.date,
    flags:(sn.flags&&sn.flags.length===qs.length)?sn.flags.slice():new Array(qs.length).fill(false)};
  clearInterval(TICK);
  renderResult(rec,false);
  go('result');
  return true;
}
function renderLastExam(){
  const lc=$('#lastExamCard');if(!lc)return;
  const sn=lastExamSnap();
  if(!sn||!sn.ids||!sn.ids.length||loadLive()){lc.innerHTML='';return;}
  const total=sn.total||sn.ids.length;
  const p=Math.round(sn.score/total*100);
  lc.innerHTML='<div class="card unit open"><div class="head" id="lastExamGo"><div class="dot"></div>'+
    '<div class="t"><h3>راجع آخر امتحان</h3><p>'+sn.title+' · '+ar(sn.score)+' من '+ar(total)+' · '+ARDATE(sn.date)+'</p></div>'+
    '<div class="badge done">'+ar(p)+'٪</div></div></div>';
  const el=$('#lastExamGo');if(el)el.onclick=openLastExam;
}
function renderHome(){"""

CALL_OLD = "  renderWeek();\n  renderPlan();\n  renderQuick();\n  renderBackup();"
CALL_NEW = "  renderWeek();\n  renderPlan();\n  renderQuick();\n  renderBackup();\n  renderLastExam();"

SAVE_OLD = "  if(!E.practice){S.attempts.unshift(rec);save();}"
SAVE_NEW = r"""  if(!E.practice){S.attempts.unshift(rec);save();
    try{LS.set(lastExamKey(),{key:E.key,title:E.title,scope:E.scope||'',date:rec.date,score:correct,total:total,
      serial:rec.serial||'',ans:E.ans.slice(),ids:E.qs.map(q=>q.id),flags:(E.flags||[]).slice()});}catch(e){}}"""

SAVELIVE_OLD = "  if(!E||E.review||E.practice||!E.qs||!E.qs.length)return;"
SAVELIVE_NEW = "  if(!E||E.review||E.practice||E.done||!E.qs||!E.qs.length)return;"
SUBMIT_OLD = "  E.result=rec;"
SUBMIT_NEW = "  E.result=rec;E.done=true;"

GO_OLD = "if(id==='home'){try{renderLast();}catch(e){}}"
GO_NEW = "if(id==='home'){try{renderLast();}catch(e){}try{renderLastExam();}catch(e){}}"

MARK_OLD = '<div id="mistCard"></div>'
MARK_NEW = '<div id="lastExamCard"></div>\n        <div id="mistCard"></div>'


def _prep(path, label, anchors, marker='lastExamCard'):
    s = open(path, encoding='utf-8').read()
    if marker in s:
        print('%-20s already has it' % label)
        return None
    counts = [s.count(a) for a in anchors]
    if counts != [1] * len(anchors):
        print('%-20s ANCHORS %s' % (label, counts))
        return None
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    return s


def patch_code(path, label):
    anchors = [FUNCS_OLD, CALL_OLD, SAVE_OLD, GO_OLD, SAVELIVE_OLD, SUBMIT_OLD]
    s = _prep(path, label, anchors, 'function openLastExam(')
    if s is None:
        return
    s = (s.replace(FUNCS_OLD, FUNCS_NEW, 1).replace(CALL_OLD, CALL_NEW, 1)
          .replace(SAVE_OLD, SAVE_NEW, 1).replace(GO_OLD, GO_NEW, 1)
          .replace(SAVELIVE_OLD, SAVELIVE_NEW, 1).replace(SUBMIT_OLD, SUBMIT_NEW, 1))
    open(path, 'w', encoding='utf-8').write(s)
    print('%-20s patched' % label)


def patch_markup(path, label):
    s = _prep(path, label, [MARK_OLD], '<div id="lastExamCard"></div>')
    if s is None:
        return
    open(path, 'w', encoding='utf-8').write(s.replace(MARK_OLD, MARK_NEW, 1))
    print('%-20s patched' % label)


os.makedirs(BAK, exist_ok=True)
patch_code('/downloads/merged/src/app.js', 'merged-app.js')
patch_markup('/downloads/merged/src/index.template.html', 'merged-template.html')
for sub in SUBS:
    patch_code('/downloads/fix/%s/index.html' % sub, sub + '.html')
    patch_markup('/downloads/fix/%s/index.html' % sub, sub + '.html')

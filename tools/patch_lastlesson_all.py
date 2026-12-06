# -*- coding: utf-8 -*-
"""Add a 'كمّل من آخر درس' shortcut card above the lessons list: jumps back to the last lesson opened."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_lastlesson'

HELPERS = """/* shortcut to the last lesson the student opened */
function lrmIf(s){s=String(s||'');return /[?\\u061f]/.test(s)&&s.slice(-1)!=='\\u200e'?s+'\\u200e':s;}
function lastLessonKey(){return LS.get(llKey(),'');}
function renderLast(){
  const host=$('#units');
  if(!host)return;
  const key=lastLessonKey();
  const l=key?LESSONS.find(x=>x.key===key):null;
  let card=$('#lastCard');
  if(!l){if(card)card.innerHTML='';return;}
  if(!card){card=document.createElement('div');card.id='lastCard';}
  let anchorEl=host,p=host.previousElementSibling;
  while(p&&!(p.className&&String(p.className).indexOf('sect')===0))p=p.previousElementSibling;
  if(p)anchorEl=p;
  const parent=anchorEl.parentNode;
  if(parent&&(card.parentNode!==parent||card.nextElementSibling!==anchorEl))parent.insertBefore(card,anchorEl);
  const pre='lesson:'+l.key+':';
  const rows=S.attempts.filter(a=>String(a.key||'').indexOf(pre)===0);
  const b=rows.length?Math.max(...rows.map(pctOf)):null;
  card.innerHTML='<div class="card unit open"><div class="head" id="lastGo"><div class="dot"></div>'+
    '<div class="t"><h3>كمّل من آخر درس</h3><p>'+lrmIf(l.unit)+' · '+lrmIf(l.title)+(b!==null?' · أفضل نتيجة '+ar(b)+'٪':'')+'</p></div>'+
    '<div class="badge">افتح</div></div></div>';
  $('#lastGo').onclick=()=>openLesson(l.key);
}
"""

OLD_OPEN = "  CUR_LESSON=l;"
NEW_OPEN = "  CUR_LESSON=l;LS.set(llKey(),key);"

OLD_CHIPS = """    fbar.appendChild(b);
  });"""
NEW_CHIPS = """    fbar.appendChild(b);
  });
  renderLast();"""

OLD_GO = "document.body.dataset.scr=id;}"
NEW_GO = "document.body.dataset.scr=id;if(id==='home'){try{renderLast();}catch(e){}}}"


def patch(path, label, keyexpr):
    s = open(path, encoding='utf-8').read()
    if 'lastLessonKey' in s:
        print('%-14s already has it' % label)
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    edits = [
        ("function openLesson(key){", "function llKey(){return %s;}\n" % keyexpr + HELPERS + "function openLesson(key){"),
        (OLD_OPEN, NEW_OPEN),
        (OLD_CHIPS, NEW_CHIPS),
        (OLD_GO, NEW_GO),
    ]
    for old, new in edits:
        n = s.count(old)
        if n != 1:
            print('%-14s ANCHOR %dx: %r' % (label, n, old[:60]))
            return
        s = s.replace(old, new, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('%-14s patched %d bytes' % (label, len(s.encode())))


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js', "'imt_ll_'+ACTIVE")
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html', "'imt_ll'")

# -*- coding: utf-8 -*-
"""Add a 'علّم' (flag) toggle in the exam: mark a question to come back to it later."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_flag'

FLAG_JS = """  const fOn=!!(E.flags&&E.flags[E.i]);
  $('#qNum').innerHTML='<span>'+(E.review?'سؤال ':'سؤال ')+ar(E.i+1)+' من '+ar(E.qs.length)+'</span>'+
    (E.review?'':'<button type="button" id="qFlag" style="float:left;font-family:inherit;font-size:11px;padding:3px 9px;border-radius:999px;cursor:pointer;border:1px solid '+(fOn?'transparent':'rgba(232,200,122,.28)')+';'+(fOn?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.04);color:#f5f1e6;')+'">'+(fOn?'معلّم ✓':'علّم')+'</button>');
  const fbtn=$('#qFlag');
  if(fbtn)fbtn.onclick=()=>{if(!E.flags)E.flags=new Array(E.qs.length).fill(false);E.flags[E.i]=!E.flags[E.i];renderQ();saveLive();};"""

DOTS_JS = ("  E.qs.forEach((_,ix)=>{const i=document.createElement('i');if(E.ans[ix]>=0)i.className='d';"
           "if(E.flags&&E.flags[ix])i.style.boxShadow='0 0 0 1.5px rgba(232,200,122,.85)';dots.appendChild(i);});")

EDITS = [
    ("E={key,title:examTitle(key,lesson),qs,ans:new Array(qs.length).fill(-1),i:0,review:!!review,practice:pr,notimer:pr,",
     "E={key,title:examTitle(key,lesson),qs,ans:new Array(qs.length).fill(-1),i:0,review:!!review,practice:pr,notimer:pr,\n     flags:new Array(qs.length).fill(false),"),
    ("ans:E.ans.slice(),i:E.i,left:E.left,started:E.started,paused:!!E.paused,ts:Date.now()});}catch(e){}",
     "ans:E.ans.slice(),flags:(E.flags||[]).slice(),i:E.i,left:E.left,started:E.started,paused:!!E.paused,ts:Date.now()});}catch(e){}"),
    ("     secs:Math.round(qs.length*72),left:L.left,started:d.started,scope:d.scope||'',paused:!!d.paused};",
     "     secs:Math.round(qs.length*72),left:L.left,started:d.started,scope:d.scope||'',paused:!!d.paused,\n     flags:(d.flags&&d.flags.length===qs.length)?d.flags.slice():new Array(qs.length).fill(false)};"),
    ("  $('#qNum').textContent=(E.review?'سؤال ':'سؤال ')+ar(E.i+1)+' من '+ar(E.qs.length);", FLAG_JS),
    ("  E.qs.forEach((_,ix)=>{const i=document.createElement('i');if(E.ans[ix]>=0)i.className='d';dots.appendChild(i);});", DOTS_JS),
]


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'qFlag' in s:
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

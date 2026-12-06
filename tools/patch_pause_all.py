# -*- coding: utf-8 -*-
"""Add a pause button to the exam: stop the clock mid-exam without losing anything."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_pause'

PAUSE = """
/* ================= pause ================= */
/* The student can stop the clock mid-exam (a phone call, a break): the timer
   stops, the question is covered, and nothing is lost. The paused state is
   saved with the exam, so closing the app keeps the time that was left. */
function pauseSync(){
  const b=$('#pauseBtn');
  if(b){b.style.display=(E&&!E.review&&!E.practice)?'':'none';b.textContent=(E&&E.paused)?'كمّل':'إيقاف';}
  const ov=$('#pauseOv');
  if(ov)ov.style.display=(E&&E.paused)?'flex':'none';
}
function pauseSet(on){
  if(!E||E.review||E.practice)return;
  E.paused=!!on;
  clearInterval(TICK);TICK=null;
  if(!E.paused){TICK=setInterval(tick,1000);updateTimer();}
  pauseSync();saveLive();
}
function buildPause(){
  const bar=$('#quitBtn')?$('#quitBtn').parentNode:null;
  if(bar&&!$('#pauseBtn')){
    const b=document.createElement('button');
    b.type='button';b.id='pauseBtn';b.className='iconbtn';b.textContent='إيقاف';
    b.style.cssText='width:auto;min-width:52px;padding:0 10px;font-size:12px;font-family:inherit';
    b.onclick=()=>pauseSet(!(E&&E.paused));
    bar.insertBefore(b,bar.children[1]||null);
  }
  if(!$('#pauseOv')){
    const ov=document.createElement('div');
    ov.id='pauseOv';
    ov.style.cssText='position:fixed;inset:0;z-index:130;display:none;align-items:center;justify-content:center;padding:22px;background:rgba(9,8,5,.88)';
    ov.innerHTML='<div class="card pad" style="max-width:330px;text-align:center">'+
      '<h3 style="margin:0 0 8px">الامتحان متوقف</h3>'+
      '<p style="margin:0 0 16px;font-size:13px;color:#a3a196;line-height:1.9">الوقت واقف وإجاباتك محفوظة. كمّل لما تكون جاهز.</p>'+
      '<button class="btn" id="pauseResume" type="button" style="width:100%">كمّل الامتحان</button></div>';
    document.body.appendChild(ov);
    $('#pauseResume').onclick=()=>pauseSet(false);
  }
}
buildPause();
"""

EDITS = [
    ("function tick(){\n  if(!E||E.review||E.notimer)return;",
     "function tick(){\n  if(!E||E.review||E.notimer||E.paused)return;"),
    ("ans:E.ans.slice(),i:E.i,left:E.left,started:E.started,ts:Date.now()});}catch(e){}",
     "ans:E.ans.slice(),i:E.i,left:E.left,started:E.started,paused:!!E.paused,ts:Date.now()});}catch(e){}"),
    ("  const spent=Math.max(0,Math.round((Date.now()-d.ts)/1000));",
     "  const spent=d.paused?0:Math.max(0,Math.round((Date.now()-d.ts)/1000));"),
    ("     secs:Math.round(qs.length*72),left:L.left,started:d.started,scope:d.scope||''};",
     "     secs:Math.round(qs.length*72),left:L.left,started:d.started,scope:d.scope||'',paused:!!d.paused};"),
    ("  renderQ();go('exam');updateTimer();saveLive();",
     "  renderQ();go('exam');updateTimer();saveLive();pauseSync();"),
    ("  renderQ();go('exam');updateTimer();\n}",
     "  renderQ();go('exam');updateTimer();pauseSync();\n}"),
    ("function submit(auto){\n  clearInterval(TICK);clearLive();",
     "function submit(auto){\n  clearInterval(TICK);clearLive();if(E)E.paused=false;pauseSync();"),
    ("  clearInterval(TICK);clearLive();go('lesson');\n};",
     "  clearInterval(TICK);clearLive();if(E)E.paused=false;pauseSync();go('lesson');\n};" + PAUSE),
]


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'pauseSync' in s:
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

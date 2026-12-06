# -*- coding: utf-8 -*-
"""Test the exam flag toggle: mark a question, dots show it, it survives a reload, cleared on submit."""
import sys, time
sys.path.insert(0, '/downloads/e2e')
import live_test as L

path, tag = sys.argv[1], sys.argv[2]
URL = path if path.startswith('http') else 'file://' + path
proc, ws = L.start_chrome()
c = L.CDP(ws)
c.cmd('Page.enable'); c.cmd('Runtime.enable')
c.cmd('Emulation.setDeviceMetricsOverride', {'width': 390, 'height': 844, 'deviceScaleFactor': 2, 'mobile': True})
c.cmd('Page.navigate', {'url': URL})
time.sleep(3.5 if URL.startswith('http') else 3.0)
js = c.js

js("window.alert=function(){}; window.confirm=function(){return true}; try{localStorage.clear()}catch(e){}; location.reload()")
time.sleep(3.4)
js("$('#nameIn').value='محمد فرج'; $('#startBtn').click()")
time.sleep(1.0)
if js("!!document.querySelector('#subGrid .subcard')"):
    js("[...document.querySelectorAll('#subGrid .subcard')][0].click()")
    time.sleep(1.0)

# 1) start a lesson exam: the flag button exists and says «علّم»
print('%s start:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 const b=$('#qFlag');
 return JSON.stringify({screen:document.body.dataset.scr,btn:!!b,label:b&&b.textContent,
   vis:b?!!b.getClientRects().length:false,flags:(E.flags||[]).length,
   dots:document.querySelectorAll('#qDots i').length,
   ringed:document.querySelectorAll('#qDots i[style]').length});
})()"""))

# 2) flag the first question: label flips and its dot gets a ring
print('%s flag:' % tag, js(r"""
(function(){
 const b=document.getElementById('qFlag');b.click();
 const dots=document.querySelectorAll('#qDots i');
 return JSON.stringify({label:document.getElementById('qFlag').textContent,
   flags:E.flags.filter(Boolean).length,
   firstDot:dots[0].getAttribute('style')||'',
   secondDot:dots[1].getAttribute('style')||''});
})()"""))

# 3) flag one more, then move on: the flags stay with their questions
print('%s flag-third:' % tag, js(r"""
(function(){
 document.getElementById('nextBtn').click();
 document.getElementById('nextBtn').click();
 document.getElementById('qFlag').click();
 const dots=document.querySelectorAll('#qDots i');
 return JSON.stringify({label:document.getElementById('qFlag').textContent,
   flags:E.flags.map((f,i)=>f?i:-1).filter(i=>i>=0),
   ringed:[...dots].map((d,i)=>d.getAttribute('style')?i:-1).filter(i=>i>=0),
   qnum:document.getElementById('qNum').textContent.trim()});
})()"""))

# 4) answer a question and reload: the flags must come back with the exam
print('%s answer-and-reload:' % tag, js(r"""
(function(){
 const q=E.qs[E.i];
 document.querySelectorAll('#qOpts .opt')[q.answer].click();
 return JSON.stringify({flags:E.flags.map((f,i)=>f?i:-1).filter(i=>i>=0),ans:E.ans.filter(a=>a>=0).length});
})()"""))
js("location.reload()")
time.sleep(3.6)
print('%s resume:' % tag, js(r"""
(function(){
 const rc=document.getElementById('resumeCard');
 const txt=rc?rc.innerText.replace(/\n/g,' | '):'none';
 document.getElementById('resumeGo').click();
 const dots=document.querySelectorAll('#qDots i');
 return JSON.stringify({resume:txt,screen:document.body.dataset.scr,
   flags:E.flags.map((f,i)=>f?i:-1).filter(i=>i>=0),
   ringed:[...dots].map((d,i)=>d.getAttribute('style')?i:-1).filter(i=>i>=0),
   answered:E.ans.filter(a=>a>=0).length});
})()"""))
c.shot('/downloads/merged/FL-%s-flagged.png' % tag)

# 5) finish the exam: no flag button on the result, and a new exam starts clean
print('%s finish:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 for(let i=0;i<E.qs.length;i++){E.i=i;renderQ();const q=E.qs[i];
   if(E.ans[i]<0)document.querySelectorAll('#qOpts .opt')[q.answer].click();
   $('#nextBtn').click();}
 if(document.body.dataset.scr==='exam')$('#nextBtn').click();
 const res={screen:document.body.dataset.scr,pct:$('#resPct').textContent,flagBtn:!!document.getElementById('qFlag')};
 $('#resHome').click();
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 res.newExamFlags=(E.flags||[]).filter(Boolean).length;
 res.newLabel=document.getElementById('qFlag').textContent;
 res.ringed=document.querySelectorAll('#qDots i[style]').length;
 return JSON.stringify(res);
})()"""))

# 6) review mode: no flag button at all, everything else still renders
print('%s regression:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 go('lesson');
 $('#reviewBtn').click();
 const inReview=!!document.getElementById('qFlag');
 const back=[...document.querySelectorAll('[data-back]')].find(b=>b.getClientRects().length);
 if(back)back.click(); else go('home');
 return JSON.stringify({reviewFlagBtn:inReview,screen:document.body.dataset.scr,
   chips:document.querySelectorAll('#lsFilter button').length,
   last:(document.getElementById('lastCard')||{}).innerText?'yes':'no',
   week:$('#weekCard').innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   units:document.querySelectorAll('#units .unit').length,att:S.attempts.length});
})()"""))

print('%s errors:' % tag, c.errors()[:400])
proc.kill()

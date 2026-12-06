# -*- coding: utf-8 -*-
"""Test the exam pause button: stops the clock, survives a reload, never shows on review/practice."""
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

# start a lesson exam
print('%s start:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 const b=document.getElementById('pauseBtn');
 return JSON.stringify({screen:document.body.dataset.scr,btn:!!b,label:b&&b.textContent,
   vis:b?!!b.getClientRects().length:false,left:E.left,timer:$('#timer').textContent,
   ov:document.getElementById('pauseOv')?getComputedStyle(document.getElementById('pauseOv')).display:'none'});
})()"""))

# pause: clock must stop
print('%s pause:' % tag, js(r"""
(function(){
 const b=document.getElementById('pauseBtn');b.click();
 const ov=document.getElementById('pauseOv');
 return JSON.stringify({paused:E.paused,label:b.textContent,
   ov:getComputedStyle(ov).display,title:(ov.innerText||'').replace(/\n/g,' | ').slice(0,60),left:E.left});
})()"""))
time.sleep(3.2)
print('%s paused-3s:' % tag, js("JSON.stringify({paused:E.paused,left:E.left,timer:document.querySelector('#timer').textContent})"))

# resume: clock must run again
print('%s resume:' % tag, js(r"""
(function(){
 document.getElementById('pauseResume').click();
 const ov=document.getElementById('pauseOv');
 return JSON.stringify({paused:E.paused,label:document.getElementById('pauseBtn').textContent,
   ov:getComputedStyle(ov).display,left:E.left});
})()"""))
time.sleep(2.4)
print('%s resumed-2s:' % tag, js("JSON.stringify({paused:E.paused,left:E.left})"))

# answer one question, pause, then reload the page: the pause and the time left must survive
print('%s pause-before-reload:' % tag, js(r"""
(function(){
 const q=E.qs[E.i];
 document.querySelectorAll('#qOpts .opt')[q.answer].click();
 document.getElementById('pauseBtn').click();
 return JSON.stringify({paused:E.paused,left:E.left,ans:E.ans.filter(a=>a>=0).length});
})()"""))
js("location.reload()")
time.sleep(3.6)
print('%s after-reload-home:' % tag, js(r"""
(function(){
 const rc=document.getElementById('resumeCard');
 return JSON.stringify({screen:document.body.dataset.scr,resume:rc?rc.innerText.replace(/\n/g,' | '):'none',
   ov:document.getElementById('pauseOv')?getComputedStyle(document.getElementById('pauseOv')).display:'none'});
})()"""))
print('%s resume-from-card:' % tag, js(r"""
(function(){
 document.getElementById('resumeGo').click();
 const ov=document.getElementById('pauseOv');
 return JSON.stringify({screen:document.body.dataset.scr,paused:E.paused,left:E.left,
   ov:getComputedStyle(ov).display,label:document.getElementById('pauseBtn').textContent,
   answered:E.ans.filter(a=>a>=0).length});
})()"""))
c.shot('/downloads/merged/PS-%s-paused.png' % tag)

# resume and finish the exam: the overlay must go away and the result must be recorded
print('%s finish:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 document.getElementById('pauseResume').click();
 for(let i=0;i<E.qs.length;i++){E.i=i;renderQ();const q=E.qs[i];
   if(E.ans[i]<0)document.querySelectorAll('#qOpts .opt')[q.answer].click();
   $('#nextBtn').click();}
 if(document.body.dataset.scr==='exam')$('#nextBtn').click();
 const ov=document.getElementById('pauseOv');
 return JSON.stringify({screen:document.body.dataset.scr,pct:$('#resPct').textContent,
   ov:getComputedStyle(ov).display,paused:E.paused,att:S.attempts.length});
})()"""))

# review mode has no pause button, and the home cards are all still there
print('%s review-and-home:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 $('#resHome').click();
 const b=document.getElementById('pauseBtn');
 const homeVis=b?!!b.getClientRects().length:false;
 openLesson(LESSONS[0].key);
 $('#reviewBtn').click();
 const inReview=document.getElementById('pauseBtn');
 return JSON.stringify({homeBtnVisible:homeVis,reviewScreen:document.body.dataset.scr,
   reviewBtnVisible:inReview?!!inReview.getClientRects().length:false,
   week:$('#weekCard').innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   chips:document.querySelectorAll('#lsFilter button').length,
   last:(document.getElementById('lastCard')||{}).innerText?'yes':'no'});
})()"""))

print('%s errors:' % tag, c.errors()[:400])
proc.kill()

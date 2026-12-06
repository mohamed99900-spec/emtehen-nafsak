# -*- coding: utf-8 -*-
"""Test that lessons inside a unit are ordered weakest-average first, untouched ones after."""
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

# 1) fresh: curriculum order, no note
print('%s fresh:' % tag, js(r"""
(function(){
 const u=document.querySelectorAll('#units .unit')[0];
 const got=[...u.querySelectorAll('.lessons .lesson .a')].map(e=>e.textContent);
 const want=UNITS[0].lessons.map(l=>l.title);
 return JSON.stringify({same:JSON.stringify(got)===JSON.stringify(want),rows:got.length,
   note:u.querySelector('.head p').textContent});
})()"""))

# 2) seed: three tried lessons with different averages, the rest untouched
SEED = r"""
(function(){
 const DAY=86400000, now=Date.now();
 const u=UNITS[0], ls=u.lessons;
 const mk=(k,score,off)=>({id:'W'+k+off,key:'lesson:'+k+':1',title:'تست',scope:k,score:score,total:25,pct:Math.round(score/25*100),date:now-off*DAY,serial:'W'+off});
 S.attempts=[];
 if(ls.length>=5){
   S.attempts.push(mk(ls[0].key,20,0));   // 80%
   S.attempts.push(mk(ls[2].key,10,1));   // 40%
   S.attempts.push(mk(ls[4].key,15,2));   // 60%
 } else {
   S.attempts.push(mk(ls[0].key,20,0));
   S.attempts.push(mk(ls[1].key,10,1));
 }
 save(); renderHome();
 const card=document.querySelectorAll('#units .unit')[0];
 const got=[...card.querySelectorAll('.lessons .lesson .a')].map(e=>e.textContent);
 const want=orderLessonsByWeak(u.lessons).map(l=>l.title);
 return JSON.stringify({same:JSON.stringify(got)===JSON.stringify(want),got:got,
   note:card.querySelector('.head p').textContent,
   avgs:orderLessonsByWeak(u.lessons).map(l=>lessonStats(l.key).avg)});
})()
"""
print('%s seeded:' % tag, js(SEED))

# 3) clicking a reordered row still opens the right lesson
print('%s click-first-row:' % tag, js(r"""
(function(){
 const card=document.querySelectorAll('#units .unit')[0];
 const row=card.querySelector('.lessons .lesson');
 const want=orderLessonsByWeak(UNITS[0].lessons)[0];
 row.click();
 const opened=document.getElementById('lsName').textContent;
 const ok=opened===want.title;
 const back=[...document.querySelectorAll('[data-back]')].find(b=>b.getClientRects().length);
 if(back)back.click(); else go('home');
 return JSON.stringify({ok:ok,opened:opened,want:want.title,screen:document.body.dataset.scr});
})()"""))

# 3b) the row badge shows the real best score for a tried lesson, «جديد» for an untouched one
print('%s badges:' % tag, js(r"""
(function(){
 const card=document.querySelectorAll('#units .unit')[0];
 const rows=[...card.querySelectorAll('.lessons .lesson')].map(r=>({
   title:r.querySelector('.a').textContent,
   badge:r.querySelector('.badge').textContent,
   meta:r.querySelector('.b').textContent}));
 const u=UNITS[0];
 const tried=rows.filter(r=>r.meta.indexOf('٠ محاولة')<0);
 const fresh=rows.filter(r=>r.meta.indexOf('٠ محاولة')>=0);
 return JSON.stringify({rows:rows,triedBadges:tried.map(r=>r.badge),
   freshBadges:fresh.map(r=>r.badge)});
})()"""))

# 4) the review filter hides the untouched ones and drops the note
print('%s filter-new:' % tag, js(r"""
(function(){
 const chip=[...document.querySelectorAll('#lsFilter button')].find(b=>b.textContent.indexOf('مبدأتهاش')===0);
 chip.click();
 const card=document.querySelectorAll('#units .unit')[0];
 const got=[...card.querySelectorAll('.lessons .lesson .a')].map(e=>e.textContent);
 const note=card.querySelector('.head p').textContent;
 const allChip=[...document.querySelectorAll('#lsFilter button')].find(b=>b.textContent.indexOf('الكل')===0);
 allChip.click();
 return JSON.stringify({rows:got.length,note:note});
})()"""))

# 5) regression: every earlier feature still renders and works
print('%s regression:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 const chips=document.querySelectorAll('#lsFilter button').length;
 const last=document.getElementById('lastCard');
 openLesson(LESSONS[0].key);
 const stats=$('#lsStats')?$('#lsStats').innerText.replace(/\n/g,' | '):'none';
 $('#exams .extile').click();
 const examOK=document.body.dataset.scr==='exam';
 const pauseVis=document.getElementById('pauseBtn')?!!document.getElementById('pauseBtn').getClientRects().length:false;
 document.getElementById('pauseBtn').click();
 const paused=E.paused;
 document.getElementById('pauseResume').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const res=$('#resPct').textContent;
 $('#resHome').click();
 return JSON.stringify({chips:chips,lastCard:last?!!last.innerText:false,stats:stats,
   examOK:examOK,pauseVis:pauseVis,paused:paused,res:res,
   week:$('#weekCard').innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   units:document.querySelectorAll('#units .unit').length,att:S.attempts.length});
})()"""))

c.shot('/downloads/merged/WO-%s-order.png' % tag)
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

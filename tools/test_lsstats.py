# -*- coding: utf-8 -*-
"""Test the per-lesson stats card (attempts / average / best) and the average on the lesson row."""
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

# 1) fresh lesson: the card says there is no data yet
print('%s fresh:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 const el=document.getElementById('lsStats');
 return JSON.stringify({screen:document.body.dataset.scr,has:!!el,
   text:el?el.innerText.replace(/\n/g,' | '):'none',
   afterHero: el&&el.previousElementSibling?el.previousElementSibling.className:'?',
   row:[...document.querySelectorAll('#units .lesson .b')][0].textContent});
})()"""))

# 2) seed three attempts in this lesson (80, 60, 100) and reopen
SEED = r"""
(function(){
 const $=s=>document.querySelector(s);
 const DAY=86400000, now=Date.now();
 const mk=(k,score,total,off)=>({id:'T'+k+off,key:'lesson:'+k+':1',title:'تست',scope:k,score:score,total:total,pct:Math.round(score/total*100),date:now-off*DAY,serial:'T'+off});
 const key=LESSONS[0].key;
 S.attempts=[mk(key,20,25,0),mk(key,15,25,1),mk(key,25,25,2)];
 save(); renderHome();
 return JSON.stringify({stats:lessonStats(key),row0:[...document.querySelectorAll('#units .lesson .b')][0].textContent,
   row1:[...document.querySelectorAll('#units .lesson .b')][1].textContent});
})()
"""
print('%s seeded:' % tag, js(SEED))
print('%s reopen:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 const el=document.getElementById('lsStats');
 return JSON.stringify({text:el?el.innerText.replace(/\n/g,' | '):'none',
   statsInCard:document.querySelectorAll('#lsStats .stat').length,
   hero:document.querySelector('#lesson .lhero')?'yes':'no'});
})()"""))
c.shot('/downloads/merged/LS-%s-stats.png' % tag)

# 3) a real exam updates the numbers
print('%s after-real-exam:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 $('#resHome').click();
 openLesson(LESSONS[0].key);
 const el=document.getElementById('lsStats');
 return JSON.stringify({n:lessonStats(LESSONS[0].key).n,
   text:el?el.innerText.replace(/\n/g,' | '):'none',
   row0:[...document.querySelectorAll('#units .lesson .b')][0].textContent});
})()"""))

# 4) regression: every earlier card/feature still works
print('%s regression:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 const back=[...document.querySelectorAll('[data-back]')].find(b=>b.getClientRects().length);
 if(back)back.click(); else go('home');
 const chips=document.querySelectorAll('#lsFilter button').length;
 const last=document.getElementById('lastCard');
 const openL=LESSONS[2];
 openLesson(openL.key);
 const empty=(document.getElementById('lsStats')||{}).innerText||'';
 const pauseBtn=document.getElementById('pauseBtn');
 $('#exams .extile').click();
 const examOK=document.body.dataset.scr==='exam';
 const pauseVis=pauseBtn?!!pauseBtn.getClientRects().length:false;
 document.getElementById('pauseBtn').click();
 const paused=E.paused;
 document.getElementById('pauseResume').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const res=$('#resPct').textContent;
 $('#resHome').click();
 return JSON.stringify({chips:chips,lastCard:last?!!last.innerText:false,
   emptyLessonStats:empty.indexOf('لسه ما امتحنتش')>=0,
   examOK:examOK,pauseVis:pauseVis,paused:paused,res:res,
   week:$('#weekCard').innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   units:document.querySelectorAll('#units .unit').length,att:S.attempts.length});
})()"""))

print('%s errors:' % tag, c.errors()[:400])
proc.kill()

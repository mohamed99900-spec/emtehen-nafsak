# -*- coding: utf-8 -*-
"""Test the 'آخر ٧ أيام' card: empty prompt, then real numbers, practice excluded, survives reload."""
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

CARD = "(document.getElementById('weekCard')||{}).innerText ? document.getElementById('weekCard').innerText.replace(/\\n/g,' | ') : 'MISSING'"
print('%s empty card:' % tag, js(CARD))
print('%s stats:' % tag, js("JSON.stringify(weekStats())"))

js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson('L0-0');$('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[(i%2===0)?q.answer:(q.answer+1)%4].click();$('#nextBtn').click();}
 $('#resHome').click();
 openLesson(LESSONS[1].key);$('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 $('#resHome').click();
})()""")
time.sleep(1.0)
print('%s after 2 exams:' % tag, js(CARD))
print('%s stats:' % tag, js("JSON.stringify(weekStats())"))

js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 [...document.querySelectorAll('#exams .extile')].find(x=>x.querySelector('.en').textContent.indexOf('تدريب')===0).click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[(q.answer+1)%4].click();$('#nextBtn').click();}
 $('#resHome').click();
})()""")
time.sleep(0.9)
print('%s after practice:' % tag, js("JSON.stringify(weekStats())"))
c.shot('/downloads/merged/WK-%s-card.png' % tag)

js("location.reload()")
time.sleep(3.2)
if js("!!document.querySelector('#subGrid .subcard')"):
    js("[...document.querySelectorAll('#subGrid .subcard')][0].click()")
    time.sleep(1.0)
print('%s after reload:' % tag, js(CARD))

print('%s order:' % tag, js(r"""
(function(){
 const ids=[...document.querySelectorAll('#home aside > div')].map(d=>d.id).filter(Boolean);
 return JSON.stringify({ids:ids,weekBeforePlan:ids.indexOf('weekCard')>=0&&ids.indexOf('weekCard')<ids.indexOf('planCard')});
})()"""))

print('%s regression:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 const hasPractice=[...document.querySelectorAll('#exams .extile')].some(x=>x.querySelector('.en').textContent.indexOf('تدريب')===0);
 $('#exams .extile').click();
 clearInterval(TICK); E.left=61; tick();
 const warned=(document.getElementById('examWarn')||{}).textContent||'';
 const n=E.qs.length;
 for(let i=0;i<n;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const pct=$('#resPct').textContent, cert=$('#certBtn').style.display!=='none';
 $('#resHome').click();
 return JSON.stringify({practice:hasPractice,warned:warned.slice(0,22),pct:pct,cert:cert,
   filter:document.querySelectorAll('#lsFilter button').length,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   week:!!document.getElementById('weekCard')});
})()"""))
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

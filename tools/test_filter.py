# -*- coding: utf-8 -*-
"""Test the lesson filter chips: counts, filtering the unit list, and the choice surviving a reload."""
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

CHIPS = "JSON.stringify([...document.querySelectorAll('#lsFilter button')].map(b=>b.textContent))"
ROWS = "document.querySelectorAll('#units .lesson').length"
UNITS = "document.querySelectorAll('#units .unit').length"

print('%s chips:' % tag, js(CHIPS))
print('%s all rows:' % tag, js(ROWS), 'units:', js(UNITS))
print('%s lessons total:' % tag, js("LESSONS.length"))

# one weak exam
js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson('L0-0');$('#exams .extile').click();
 const n=E.qs.length;
 for(let i=0;i<n;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[(i%2===0)?q.answer:(q.answer+1)%4].click();$('#nextBtn').click();}
 $('#resHome').click();
})()""")
time.sleep(0.8)
print('%s after weak exam chips:' % tag, js(CHIPS))

# needs-review filter
print('%s weak filter:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#lsFilter button')].find(x=>x.textContent.indexOf('محتاجة مراجعة')===0);
 b.click();
 return JSON.stringify({rows:document.querySelectorAll('#units .lesson').length,
   units:document.querySelectorAll('#units .unit').length,
   titles:[...document.querySelectorAll('#units .lesson .a')].map(x=>x.textContent).slice(0,3),
   saved:LS.get('imt_lsf','')});
})()"""))
c.shot('/downloads/merged/LF-%s-weak.png' % tag)

# not-started filter
print('%s new filter:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#lsFilter button')].find(x=>x.textContent.indexOf('لسه مبدأتهاش')===0);
 b.click();
 return JSON.stringify({rows:document.querySelectorAll('#units .lesson').length,saved:LS.get('imt_lsf','')});
})()"""))

# a perfect exam on another lesson, then the done filter
js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[1].key);$('#exams .extile').click();
 const n=E.qs.length;
 for(let i=0;i<n;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 $('#resHome').click();
})()""")
time.sleep(0.8)
print('%s done filter:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#lsFilter button')].find(x=>x.textContent.indexOf('خلصتها')===0);
 b.click();
 return JSON.stringify({rows:document.querySelectorAll('#units .lesson').length,
   chips:[...document.querySelectorAll('#lsFilter button')].map(x=>x.textContent)});
})()"""))

# the choice survives a reload
js("location.reload()")
time.sleep(3.2)
if js("!!document.querySelector('#subGrid .subcard')"):
    js("[...document.querySelectorAll('#subGrid .subcard')][0].click()")
    time.sleep(1.0)
print('%s after reload:' % tag, js("JSON.stringify({saved:LS.get('imt_lsf',''),rows:document.querySelectorAll('#units .lesson').length,screen:document.body.dataset.scr})"))

# back to all, and the empty-state message path
print('%s back to all:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#lsFilter button')].find(x=>x.textContent.indexOf('كل الدروس')===0);
 b.click();
 return JSON.stringify({rows:document.querySelectorAll('#units .lesson').length,units:document.querySelectorAll('#units .unit').length});
})()"""))
c.shot('/downloads/merged/LF-%s-all.png' % tag)

# regression: practice tile, quick card, plan card, backup card, a normal exam, certificate
print('%s regression:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 const hasPractice=[...document.querySelectorAll('#exams .extile')].some(x=>x.querySelector('.en').textContent.indexOf('تدريب')===0);
 $('#exams .extile').click();
 const n=E.qs.length, timer=$('#timer').textContent;
 for(let i=0;i<n;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const pct=$('#resPct').textContent, cert=$('#certBtn').style.display!=='none';
 $('#resHome').click();
 return JSON.stringify({practice:hasPractice,timer:timer,pct:pct,cert:cert,
   plan:$('#planCard').innerText.length>0,quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   filter:document.querySelectorAll('#lsFilter button').length});
})()"""))
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

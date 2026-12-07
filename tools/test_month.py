# -*- coding: utf-8 -*-
"""Test the 30-day summary line in the week card."""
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

SEED = r"""
(function(offsets){
 const DAY=86400000, now=Date.now();
 S.attempts=offsets.map(function(k,i){return {id:'M'+i,key:'lesson:L0-0:1',title:'تست',scope:'L0-0',score:20,total:25,pct:80,date:now-k*DAY,serial:'M'+i};});
 save(); renderHome();
 const wc=document.getElementById('weekCard');
 return JSON.stringify({week:(wc.innerText||'').replace(/\n/g,' | '),month:monthStats()});
})
"""

# a fresh student: no week, no month line
print('%s fresh:' % tag, js("JSON.stringify({week:(document.getElementById('weekCard').innerText||'').replace(/\\n/g,' | '),month:monthStats()})"))

cases = [
    ([0, 1, 2], 'week+month'),
    ([1], 'yesterday-only'),
    ([10, 12], 'outside-week'),
    ([0, 1, 5, 10, 20, 29], 'spread'),
    ([0, 1, 2, 31, 40], 'old-out-of-30'),
]
for offsets, label in cases:
    out = js(SEED + "(%s)" % str(offsets).replace(' ', ''))
    print('%s %-14s %s' % (tag, label, out))

# real exam today keeps everything consistent
js(SEED + "([0,1,2])")
print('%s after-exam:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 $('#resHome').click();
 const wc=document.getElementById('weekCard');
 return JSON.stringify({week:(wc.innerText||'').replace(/\n/g,' | '),
   month:monthStats(),streak:streakDays(),
   plan:$('#planCard').innerText.length>0,quick:$('#quickCard').innerText.length>0,
   backup:$('#backupCard').innerText.length>0,chips:document.querySelectorAll('#lsFilter button').length,
   last:(document.getElementById('lastCard')||{}).innerText?'yes':'no'});
})()"""))

c.shot('/downloads/merged/MO-%s-card.png' % tag)
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

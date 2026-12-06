# -*- coding: utf-8 -*-
"""Test the study-streak line inside the 'آخر ٧ أيام' card."""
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
 S.attempts=offsets.map(function(k,i){return {id:'T'+i,key:'lesson:L0-0:1',title:'تست',scope:'L0-0',score:20,total:25,pct:80,date:now-k*DAY,serial:'T'+i};});
 save(); renderHome();
 return JSON.stringify({streak:streakDays(),text:(document.getElementById('weekCard')||{}).innerText.replace(/\n/g,' | ')});
})
"""

print('%s fresh:' % tag, js("JSON.stringify({streak:streakDays(),text:(document.getElementById('weekCard')||{}).innerText.replace(/\\n/g,' | ')})"))

for offsets, label in [([0,1,2], 'today+-1+-2'), ([0], 'today only'), ([1], 'yesterday only'), ([3], 'three days ago'), ([0,1,3], 'gap at -2'), ([0,1,2,3,4,5,6], 'full week')]:
    out = js(SEED + "(%s)" % str(offsets).replace(' ', ''))
    print('%s %-14s %s' % (tag, label, out))

# keep a real streak and take one exam for the regression path
js(SEED + "([0,1,2])")
js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);$('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[(i%2===0)?q.answer:(q.answer+1)%4].click();$('#nextBtn').click();}
 return 'exam '+$('#resPct').textContent;
})()""")
time.sleep(0.5)
print('%s after exam:' % tag, js(r"""
(function(){
 const bar=document.getElementById('revBar');
 const b=bar?[...bar.querySelectorAll('button')].find(x=>x.textContent.indexOf('غلطي')===0):null;
 if(b)b.click();
 const shown=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length).length;
 document.getElementById('resHome').click();
 return JSON.stringify({revShown:shown,streak:streakDays(),
   week:(document.getElementById('weekCard')||{}).innerText.replace(/\n/g,' | '),
   plan:$('#planCard').innerText.length>0,quick:$('#quickCard').innerText.length>0,
   backup:$('#backupCard').innerText.length>0,filter:document.querySelectorAll('#lsFilter button').length,
   att:S.attempts.length});
})()"""))
c.shot('/downloads/merged/ST-%s-card.png' % tag)
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

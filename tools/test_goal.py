# -*- coding: utf-8 -*-
"""Test the weekly goal bar inside the week card."""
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

READ = r"""
(function(){
 const wc=document.getElementById('weekCard');
 const bar=wc.querySelector('div > i');
 const txt=(wc.innerText||'').replace(/\n/g,' | ');
 return JSON.stringify({txt:txt,barWidth:bar?bar.style.width:null,
   goalDone:txt.indexOf('خلص')>=0,weekN:weekStats().n});
})
"""

SEED = r"""
(function(offsets){
 const DAY=86400000, now=Date.now();
 S.attempts=offsets.map(function(k,i){return {id:'G'+i,key:'lesson:L0-0:1',title:'تست',scope:'L0-0',score:20,total:25,pct:80,date:now-k*DAY,serial:'G'+i};});
 save(); renderHome();
 return 'ok';
})
"""

print('%s fresh:' % tag, js(READ+'()'))
for offsets, label in [([0], 'one'), ([0, 1], 'two'), ([0, 1, 2], 'three'), ([0, 1, 2, 3, 4], 'five'), ([0, 1, 2, 3, 4, 5, 6], 'seven'), ([10, 12], 'none-this-week')]:
    js(SEED + "(%s)" % str(offsets).replace(' ', ''))
    print('%s %-15s %s' % (tag, label, js(READ+'()')))

# a real exam still updates it, and the bar is inside the card, not overflowing
js(SEED + "([0,1,2])")
print('%s after-exam:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 $('#resHome').click();
 const wc=document.getElementById('weekCard');
 const r=wc.getBoundingClientRect();
 const bar=wc.querySelector('div > i');
 const br=bar.getBoundingClientRect();
 return JSON.stringify({weekN:weekStats().n,barWidth:bar.style.width,
   barInside:br.left>=r.left-1&&br.right<=r.right+1,
   barHeight:Math.round(br.height),
   cards:{plan:$('#planCard').innerText.length>0,quick:$('#quickCard').innerText.length>0,
     backup:$('#backupCard').innerText.length>0,last:(document.getElementById('lastCard')||{}).innerText?'yes':'no'},
   chips:document.querySelectorAll('#lsFilter button').length});
})()"""))

c.shot('/downloads/merged/GL-%s-card.png' % tag)
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

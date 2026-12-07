# -*- coding: utf-8 -*-
"""Test 'امسح دفتر الأخطاء': confirmation first, cancel keeps the notebook, confirm empties it only."""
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

# no mistakes yet: the card is empty, no clear button
print('%s empty:' % tag, js("JSON.stringify({card:(document.getElementById('mistCard').innerText||'').length,btn:!!document.getElementById('mistClear')})"))

# seed: three wrong answers plus one result in the log
SEED = r"""
(function(){
 const now=Date.now();
 S.attempts=[{id:'X1',key:'lesson:'+LESSONS[0].key+':1',title:'تست',scope:LESSONS[0].key,score:20,total:25,pct:80,date:now,serial:'X1'}];
 save();
 const m={};m[BANK[0].id]=1;m[BANK[1].id]=1;m[BANK[2].id]=1;mistSave(m);
 renderHome();
 return JSON.stringify({mist:mistPool().length,
   btn:!!document.getElementById('mistClear'),
   btnVis:document.getElementById('mistClear')?!!document.getElementById('mistClear').getClientRects().length:false,
   card:(document.getElementById('mistCard').innerText||'').replace(/\n/g,' | ').slice(0,60)});
})()
"""
print('%s seeded:' % tag, js(SEED))

# cancel: nothing is deleted, and the card click still starts the mistakes exam
print('%s cancel:' % tag, js(r"""
(function(){
 const seen=[];const old=window.confirm;
 window.confirm=function(m){seen.push(m);return false;};
 document.getElementById('mistClear').click();
 window.confirm=old;
 return JSON.stringify({asked:seen.length,msg:(seen[0]||'').slice(0,40),
   mist:mistPool().length,btnStill:!!document.getElementById('mistClear'),
   screen:document.body.dataset.scr});
})()"""))

# clicking the clear button must not also start the exam
print('%s no-bubble:' % tag, js(r"""
(function(){
 const old=window.confirm;window.confirm=function(){return false;};
 document.getElementById('mistClear').click();
 window.confirm=old;
 return JSON.stringify({screen:document.body.dataset.scr});
})()"""))

# confirm: the notebook empties, the results stay
print('%s confirm:' % tag, js(r"""
(function(){
 const old=window.confirm;window.confirm=function(){return true;};
 document.getElementById('mistClear').click();
 window.confirm=old;
 return JSON.stringify({mist:mistPool().length,
   card:(document.getElementById('mistCard').innerText||'').length,
   btn:!!document.getElementById('mistClear'),
   att:S.attempts.length,
   stored:JSON.stringify(mistAll()).length});
})()"""))

# a wrong answer after clearing puts it back
print('%s refill:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[(q.answer+1)%4].click();$('#nextBtn').click();}
 $('#resHome').click();
 return JSON.stringify({mist:mistPool().length,btn:!!document.getElementById('mistClear'),
   att:S.attempts.length,week:$('#weekCard').innerText.length>0,goal:($('#weekCard').innerText||'').indexOf('هدف الأسبوع')>=0});
})()"""))

c.shot('/downloads/merged/MC-%s.png' % tag)
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

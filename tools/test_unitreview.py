# -*- coding: utf-8 -*-
"""Test 'راجع دروس الوحدة': a unit exam under 70% offers a full-unit review."""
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

js("window.alert=function(){}; try{localStorage.clear()}catch(e){}; location.reload()")
time.sleep(3.4)
js("$('#nameIn').value='محمد فرج'; $('#startBtn').click()")
time.sleep(1.0)
if js("!!document.querySelector('#subGrid .subcard')"):
    js("[...document.querySelectorAll('#subGrid .subcard')][0].click()")
    time.sleep(1.0)

print('%s unit fail:' % tag, js(r"""
(function(){
 const u=UNITS[0];
 startExam('unit:'+u.title);
 for(let i=0;i<E.qs.length;i++)E.ans[i]=(i<10)?E.qs[i].answer:((E.qs[i].answer+1)%4);
 submit();
 const rb=document.getElementById('revBtn');
 return JSON.stringify({screen:document.body.dataset.scr,pct:document.getElementById('resPct').textContent,
   revVis:rb?rb.style.display:'',revText:rb?rb.textContent:'',n:E.qs.length,unitPool:u.lessons.reduce((a,l)=>a+l.pool.length,0)});
})()"""))

print('%s open review:' % tag, js(r"""
(function(){
 document.getElementById('revBtn').click();
 return JSON.stringify({screen:document.body.dataset.scr,key:E?E.key:'',review:E?E.review:null,
   n:E?E.qs.length:0,qtype:document.getElementById('qType').textContent,
   num:document.getElementById('qNum').innerText.replace(/\n/g,' '),
   correct:document.querySelectorAll('#qOpts .correct').length,
   timer:document.getElementById('timer').textContent,
   next:document.getElementById('nextBtn').textContent});
})()"""))

print('%s walk:' % tag, js(r"""
(function(){
 document.getElementById('nextBtn').click();
 const after=document.getElementById('qNum').innerText.replace(/\n/g,' ');
 E.i=E.qs.length-1;renderQ();
 const last=document.getElementById('nextBtn').textContent;
 document.getElementById('nextBtn').click();
 return JSON.stringify({after:after,lastLabel:last,screen:document.body.dataset.scr,
   week:!!document.getElementById('weekCard'),weak:!!document.getElementById('weakUnit')});
})()"""))

print('%s pass:' % tag, js(r"""
(function(){
 const u=UNITS[0];
 startExam('unit:'+u.title);
 for(let i=0;i<E.qs.length;i++)E.ans[i]=E.qs[i].answer;
 submit();
 const rb=document.getElementById('revBtn');
 return JSON.stringify({pct:document.getElementById('resPct').textContent,revVis:rb?rb.style.display:'',revText:rb?rb.textContent:''});
})()"""))

print('%s lesson still:' % tag, js(r"""
(function(){
 go('home');
 const l=LESSONS[0];
 startExam('lesson:'+l.key+':1',l);
 for(let i=0;i<E.qs.length;i++)E.ans[i]=((E.qs[i].answer+1)%4);
 submit();
 const rb=document.getElementById('revBtn');
 return JSON.stringify({pct:document.getElementById('resPct').textContent,revVis:rb?rb.style.display:'',revText:rb?rb.textContent:'',
   scope:E?E.scope:''});
})()"""))
time.sleep(0.3)
print('%s shot:' % tag, (c.shot('/downloads/merged/UR-%s.png' % tag), 'saved'))
print('%s errors:' % tag, repr(c.errors()))

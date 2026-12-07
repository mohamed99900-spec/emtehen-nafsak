# -*- coding: utf-8 -*-
"""Test 'أخطائي حسب الدرس': the mistakes card lists the lessons with the most wrong answers,
and a tap starts an exam built only from that lesson's mistakes."""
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

print('%s empty:' % tag, js(r"""
(function(){
 mistSave({});renderHome();
 const mc=document.getElementById('mistCard');
 return JSON.stringify({card:!!mc&&!!mc.innerHTML,box:!!document.getElementById('mistByLesson')});
})()"""))

print('%s one lesson:' % tag, js(r"""
(function(){
 const l=LESSONS[0], m={};
 l.pool.slice(0,4).forEach(q=>m[q.id]=1);
 mistSave(m);renderHome();
 return JSON.stringify({box:!!document.getElementById('mistByLesson'),
   card:(document.getElementById('mistCard')||{}).innerText?document.getElementById('mistCard').innerText.replace(/\n/g,' | ').slice(0,60):''});
})()"""))

print('%s three lessons:' % tag, js(r"""
(function(){
 const m={};
 LESSONS[0].pool.slice(0,5).forEach(q=>m[q.id]=1);
 LESSONS[1].pool.slice(0,3).forEach(q=>m[q.id]=1);
 LESSONS[2].pool.slice(0,1).forEach(q=>m[q.id]=1);
 mistSave(m);renderHome();
 const box=document.getElementById('mistByLesson');
 const rows=box?[...box.querySelectorAll('button')]:[];
 return JSON.stringify({rows:rows.length,
   head:box?box.firstChild.textContent:'',
   texts:rows.map(r=>r.innerText.replace(/\n/g,' · ')),
   widths:rows.map(r=>Math.round(r.getBoundingClientRect().width)),
   overflow:rows.some(r=>r.scrollWidth>r.clientWidth+2)});
})()"""))

print('%s drill:' % tag, js(r"""
(function(){
 const box=document.getElementById('mistByLesson');
 const first=box.querySelector('button');
 first.click();
 return JSON.stringify({screen:document.body.dataset.scr,key:E?E.key:'',n:E?E.qs.length:0,
   title:E?E.title:'',lesson:E?E.qs[0].lesson:'',
   allSameLesson:E?E.qs.every(q=>q.lesson===E.qs[0].lesson):false,
   qtype:document.getElementById('qType').textContent});
})()"""))

print('%s solve:' % tag, js(r"""
(function(){
 for(let i=0;i<E.qs.length;i++)E.ans[i]=E.qs[i].answer;
 submit();
 const left=mistPool().length;
 go('home');renderHome();
 const box=document.getElementById('mistByLesson');
 const rows=box?[...box.querySelectorAll('button')]:[];
 return JSON.stringify({screen:document.body.dataset.scr,left:left,
   rows:rows.length,texts:rows.map(r=>r.innerText.replace(/\n/g,' · ')),
   card:(document.getElementById('mistCard')||{}).innerText?document.getElementById('mistCard').innerText.replace(/\n/g,' | ').slice(0,60):''});
})()"""))

js("(function(){const e=document.getElementById('mistCard');if(e)e.scrollIntoView({block:'center'});return 1})()")
time.sleep(0.4)
print('%s shot:' % tag, (c.shot('/downloads/merged/ML-%s.png' % tag), 'saved'))
print('%s errors:' % tag, repr(c.errors()))

# -*- coding: utf-8 -*-
"""Test 'عدد أسئلة الامتحان': pick 10 / 25 / 50 on the lesson screen and the exam takes that many."""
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

print('%s lesson:' % tag, js(r"""
(function(){
 const l=LESSONS[0];openLesson(l.key);
 const bar=document.getElementById('exSize');
 const btns=bar?[...bar.querySelectorAll('button')]:[];
 const tiles=[...document.querySelectorAll('#exams .extile')].slice(0,2);
 return JSON.stringify({bar:!!bar,chips:btns.map(b=>b.textContent),
   on:btns.filter(b=>getComputedStyle(b).backgroundImage!=='none').map(b=>b.textContent),
   label:bar?bar.firstChild.textContent:'',
   tiles:tiles.map(t=>t.innerText.replace(/\n/g,' · ')),
   info:document.getElementById('lsInfo').textContent.slice(-60),
   hint:(document.querySelector('#lesson .sect .hint')||{}).textContent||'',
   rect:bar?JSON.stringify(bar.getBoundingClientRect()):''});
})()"""))

print('%s pick 10:' % tag, js(r"""
(function(){
 const bar=document.getElementById('exSize');
 const b=[...bar.querySelectorAll('button')].find(x=>x.textContent==='١٠');
 b.click();
 const tiles=[...document.querySelectorAll('#exams .extile')].slice(0,2);
 return JSON.stringify({saved:LS.get('imt_examn',0),
   tiles:tiles.map(t=>t.innerText.replace(/\n/g,' · ')),
   info:document.getElementById('lsInfo').textContent.slice(-58),
   chips:[...document.getElementById('exSize').querySelectorAll('button')].map(x=>x.textContent)});
})()"""))

print('%s start 10:' % tag, js(r"""
(function(){
 document.querySelectorAll('#exams .extile')[0].click();
 return JSON.stringify({screen:document.body.dataset.scr,n:E?E.qs.length:0,key:E?E.key:'',left:E?E.left:0});
})()"""))

print('%s pick 50:' % tag, js(r"""
(function(){
 go('home');const l=LESSONS[0];openLesson(l.key);
 const b=[...document.getElementById('exSize').querySelectorAll('button')].find(x=>x.textContent==='٥٠');
 b.click();
 const per=Math.min(50,LESSONS[0].pool.length);
 const tile=document.querySelectorAll('#exams .extile')[0];
 const info=document.getElementById('lsInfo').textContent.slice(-58);
 document.querySelectorAll('#exams .extile')[0].click();
 return JSON.stringify({pool:LESSONS[0].pool.length,per:per,tile:tile.innerText.replace(/\n/g,' · '),info:info,
   n:E?E.qs.length:0,screen:document.body.dataset.scr});
})()"""))

print('%s practice stays 25:' % tag, js(r"""
(function(){
 go('home');const l=LESSONS[0];openLesson(l.key);
 const tiles=[...document.querySelectorAll('#exams .extile')];
 const pt=tiles.find(t=>t.innerText.indexOf('تدريب فوري')>=0);
 pt.click();
 return JSON.stringify({n:E?E.qs.length:0,key:E?E.key:'',notimer:E?E.notimer:null});
})()"""))

print('%s back:' % tag, js(r"""
(function(){
 go('home');renderHome();
 const l=LESSONS[0];openLesson(l.key);
 const bar=document.getElementById('exSize');
 const y=bar?Math.round(bar.getBoundingClientRect().top):-1;
 bar.scrollIntoView({block:'center'});
 return JSON.stringify({screen:document.body.dataset.scr,barTop:y,
   tiles:[...document.querySelectorAll('#exams .extile')].slice(0,1).map(t=>t.innerText.replace(/\n/g,' · '))});
})()"""))
time.sleep(0.4)
print('%s shot:' % tag, (c.shot('/downloads/merged/ES-%s.png' % tag), 'saved'))
print('%s errors:' % tag, repr(c.errors()))

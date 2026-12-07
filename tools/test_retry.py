# -*- coding: utf-8 -*-
"""Test 'أعد آخر امتحان': the home card brings back the latest exam under 70%."""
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

print('%s empty:' % tag, js(r"""
(function(){
 S.attempts=[];save();renderHome();
 const rc=document.getElementById('retryCard');
 return JSON.stringify({card:!!rc,html:rc?rc.innerHTML.length:0});
})()"""))

print('%s all pass:' % tag, js(r"""
(function(){
 const l=LESSONS[0],now=Date.now(),DAY=86400000;
 S.attempts=[{id:'P1',key:'lesson:'+l.key+':1',title:l.title+' — امتحان ١',scope:l.key,score:22,total:25,pct:88,date:now-DAY},
   {id:'P2',key:'lesson:'+l.key+':2',title:l.title+' — امتحان ٢',scope:l.key,score:25,total:25,pct:100,date:now-2*DAY}];
 save();renderHome();
 const rc=document.getElementById('retryCard');
 return JSON.stringify({html:rc?rc.innerHTML.length:0,go:!!document.getElementById('retryGo')});
})()"""))

print('%s fail latest:' % tag, js(r"""
(function(){
 const l=LESSONS[0],now=Date.now(),DAY=86400000;
 S.attempts=[{id:'F1',key:'lesson:'+l.key+':1',title:'قديم — امتحان ١',scope:l.key,score:10,total:25,pct:40,date:now-6*DAY},
   {id:'P3',key:'lesson:'+l.key+':2',title:'ناجح — امتحان ٢',scope:l.key,score:24,total:25,pct:96,date:now-4*DAY},
   {id:'F2',key:'lesson:'+l.key+':3',title:'جديد — امتحان ٣',scope:l.key,score:15,total:25,pct:60,date:now-DAY}];
 save();renderHome();
 const b=document.getElementById('retryGo');
 return JSON.stringify({text:b?b.parentNode.innerText.replace(/\n/g,' · '):'',
   rect:b?JSON.stringify(b.getBoundingClientRect()):'',card:!!b});
})()"""))

print('%s tap:' % tag, js(r"""
(function(){
 document.getElementById('retryGo').click();
 return JSON.stringify({screen:document.body.dataset.scr,key:E?E.key:'',n:E?E.qs.length:0,title:E?E.title:''});
})()"""))

print('%s unit fail:' % tag, js(r"""
(function(){
 clearInterval(TICK);clearLive();go('home');
 const u=UNITS[0],now=Date.now();
 S.attempts=[{id:'U1',key:'unit:'+u.title,title:'امتحان '+u.title,scope:'',score:10,total:25,pct:40,date:now-3600000}];
 save();renderHome();
 const b=document.getElementById('retryGo');
 const txt=b?b.parentNode.innerText.replace(/\n/g,' · '):'';
 b.click();
 return JSON.stringify({text:txt,screen:document.body.dataset.scr,key:E?E.key:''});
})()"""))

print('%s busy:' % tag, js(r"""
(function(){
 go('home');
 const l=LESSONS[1];startExam('lesson:'+l.key+':1',l);
 renderHome();
 const rc=document.getElementById('retryCard');
 return JSON.stringify({html:rc?rc.innerHTML.length:0,resume:!!document.getElementById('resumeGo')});
})()"""))
js("document.querySelector('[data-back]').click()"); time.sleep(0.3)
js("renderHome()"); time.sleep(0.3)
js("(function(){const e=document.getElementById('retryCard');if(e)e.scrollIntoView({block:'center'});return 1})()")
time.sleep(0.3)
print('%s shot:' % tag, (c.shot('/downloads/merged/RT-%s.png' % tag), 'saved'))
print('%s errors:' % tag, repr(c.errors()))

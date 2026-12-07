# -*- coding: utf-8 -*-
"""Test 'أضعف وحدة': the week card names the unit with the lowest average and opens its exam."""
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
 const host=document.getElementById('weakUnit');
 return JSON.stringify({host:!!host,html:host?host.innerHTML.length:0,units:UNITS.length});
})()"""))

print('%s one unit:' % tag, js(r"""
(function(){
 const u0=UNITS[0].lessons[0],now=Date.now(),DAY=86400000;
 S.attempts=[{id:'W1',key:'lesson:'+u0.key+':1',title:'t1',scope:u0.key,score:22,total:25,pct:88,date:now-DAY}];
 save();renderHome();
 const host=document.getElementById('weakUnit');
 return JSON.stringify({html:host?host.innerHTML.length:0,go:!!document.getElementById('weakUnitGo')});
})()"""))

print('%s two units:' % tag, js(r"""
(function(){
 const u0=UNITS[0].lessons[0],u1=UNITS[1].lessons[0],now=Date.now(),DAY=86400000;
 S.attempts=[
  {id:'W1',key:'lesson:'+u0.key+':1',title:'t1',scope:u0.key,score:22,total:25,pct:88,date:now-DAY},
  {id:'W2',key:'lesson:'+u0.key+':2',title:'t1b',scope:u0.key,score:20,total:25,pct:80,date:now-DAY},
  {id:'W3',key:'lesson:'+u1.key+':1',title:'t2',scope:u1.key,score:12,total:25,pct:48,date:now-2*DAY},
  {id:'W4',key:'unit:'+UNITS[1].title,title:'t2u',scope:'',score:10,total:25,pct:40,date:now-3*DAY}];
 save();renderHome();
 const host=document.getElementById('weakUnit');
 const b=document.getElementById('weakUnitGo');
 const st=unitStats();
 return JSON.stringify({text:b?b.innerText.replace(/\n/g,' · '):'',
   rect:b?JSON.stringify(b.getBoundingClientRect()):'',
   stats:st.map(x=>x.title+'='+x.avg),
   weak:UNITS[1].title});
})()"""))

print('%s tap:' % tag, js(r"""
(function(){
 document.getElementById('weakUnitGo').click();
 return JSON.stringify({screen:document.body.dataset.scr,key:E?E.key:'',n:E?E.qs.length:0,title:E?E.title:''});
})()"""))

print('%s stale week:' % tag, js(r"""
(function(){
 go('home');
 const now=Date.now(),DAY=86400000,u0=UNITS[0].lessons[0],u1=UNITS[1].lessons[0];
 S.attempts=[{id:'O1',key:'lesson:'+u0.key+':1',title:'a',scope:u0.key,score:20,total:25,pct:80,date:now-40*DAY},
   {id:'O2',key:'lesson:'+u1.key+':1',title:'b',scope:u1.key,score:10,total:25,pct:40,date:now-41*DAY}];
 save();renderHome();
 const wc=document.getElementById('weekCard');
 const b=document.getElementById('weakUnitGo');
 return JSON.stringify({week:(wc?wc.innerText.replace(/\n/g,' | ').slice(0,40):''),weak:b?b.innerText.replace(/\n/g,' · '):''});
})()"""))
time.sleep(0.4)
print('%s shot:' % tag, (js("(function(){const e=document.getElementById('weekCard');if(e)e.scrollIntoView({block:'center'});return 1})()"), c.shot('/downloads/merged/WU-%s.png' % tag), 'saved'))
print('%s errors:' % tag, repr(c.errors()))

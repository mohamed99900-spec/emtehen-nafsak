# -*- coding: utf-8 -*-
"""Test 'راجع آخر امتحان': the home card reopens the last finished exam's questions with the answers."""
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
 renderHome();
 return JSON.stringify({card:!!document.getElementById('lastExamCard'),
   has:!!(document.getElementById('lastExamCard')||{}).innerHTML,
   snap:!!lastExamSnap()});
})()"""))

print('%s exam:' % tag, js(r"""
(function(){
 const l=LESSONS[0];
 startExam('lesson:'+l.key+':1', l);
 const n=E.qs.length;
 for(let i=0;i<n;i++)E.ans[i]=(i<15)?E.qs[i].answer:((E.qs[i].answer+1)%4);
 const ids=E.qs.map(q=>q.id).join(',');
 submit();
 const sn=lastExamSnap();
 return JSON.stringify({screen:document.body.dataset.scr,n:n,snap:!!sn,
   snapScore:sn?sn.score:null,snapIds:sn?sn.ids.length:0,sameIds:sn?sn.ids.join(',')===ids:false,
   snapTitle:sn?sn.title.slice(0,30):'',ansLen:sn?sn.ans.length:0});
})()"""))

print('%s home card:' % tag, js(r"""
(function(){
 document.querySelector('[data-back]').click();
 const lc=document.getElementById('lastExamCard');
 return JSON.stringify({screen:document.body.dataset.scr,card:!!lc,
   html:(lc?lc.innerText:'').replace(/\n/g,' | ').slice(0,90),
   go:!!document.getElementById('lastExamGo'),
   rect:lc&&lc.querySelector('.head')?JSON.stringify(lc.querySelector('.head').getBoundingClientRect()):''});
})()"""))

print('%s open:' % tag, js(r"""
(function(){
 document.getElementById('lastExamGo').click();
 const list=document.getElementById('reviewList');
 return JSON.stringify({screen:document.body.dataset.scr,
   rows:list?list.querySelectorAll('.revq').length:0,
   sub:document.getElementById('resSub').textContent,
   pct:document.getElementById('resPct').textContent,
   frac:document.getElementById('resFrac').textContent,
   wrongShown:list?list.querySelectorAll('.revq:not(.okq)').length:0,
   bar:!!document.getElementById('revBar'),
   certVis:(document.getElementById('certBtn')||{}).style?document.getElementById('certBtn').style.display:'n/a',
   again:!!document.getElementById('againBtn')});
})()"""))

print('%s chips:' % tag, js(r"""
(function(){
 const list=document.getElementById('reviewList');
 const bar=document.getElementById('revBar');
 const b=[...bar.querySelectorAll('button')];
 const wrong=b.find(x=>x.textContent.indexOf('غلطي')>=0);
 if(wrong)wrong.click();
 const hidden=[...list.querySelectorAll('.revq.okq')].filter(x=>getComputedStyle(x).display==='none').length;
 b[0].click();
 return JSON.stringify({buttons:b.map(x=>x.textContent),hiddenOk:hidden,
   visible:[...list.querySelectorAll('.revq')].filter(x=>getComputedStyle(x).display!=='none').length});
})()"""))

js("location.reload()"); time.sleep(3.2)
print('%s after reload:' % tag, js(r"""
(function(){
 if(document.getElementById('startBtn')&&document.getElementById('startBtn').getClientRects().length){$('#nameIn').value='محمد فرج';$('#startBtn').click();}
 renderHome();
 const lc=document.getElementById('lastExamCard');
 return JSON.stringify({card:!!lc&&!!lc.innerHTML,go:!!document.getElementById('lastExamGo'),
   html:(lc?lc.innerText:'').replace(/\n/g,' | ').slice(0,60),
   phantomResume:!!document.getElementById('resumeGo')});
})()"""))
print('%s reload open:' % tag, js("(function(){const b=document.getElementById('lastExamGo');if(!b)return 'no card';b.click();return JSON.stringify({screen:document.body.dataset.scr,rows:document.querySelectorAll('#reviewList .revq').length});})()"))

print('%s busy:' % tag, js(r"""
(function(){
 document.querySelector('[data-back]').click();
 const l=LESSONS[1];
 startExam('lesson:'+l.key+':1', l);
 renderHome();
 const lc=document.getElementById('lastExamCard');
 return JSON.stringify({cardHtml:lc?lc.innerHTML.length:0,resume:!!document.getElementById('resumeGo')});
})()"""))

js("document.querySelector('[data-back]').click()"); time.sleep(0.5)
js("renderHome()"); time.sleep(0.4)
print('%s shot:' % tag, (c.shot('/downloads/merged/LE-%s.png' % tag), 'saved'))
print('%s errors:' % tag, repr(c.errors()))

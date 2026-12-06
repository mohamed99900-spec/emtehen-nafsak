# -*- coding: utf-8 -*-
"""Test the result-screen review filter: 'غلطي بس' shows only the wrong questions,
'كل الأسئلة' brings them all back, and a perfect exam shows no filter at all."""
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

VIS = "document.querySelectorAll('#reviewList .revq').length"
SHOWN = "[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length).length"

# one exam, half wrong
print('%s exam:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);$('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[(i%2===0)?q.answer:(q.answer+1)%4].click();$('#nextBtn').click();}
 return JSON.stringify({pct:$('#resPct').textContent,frac:$('#resFrac').textContent,n:E.qs.length});
})()"""))
time.sleep(0.5)
print('%s bar:' % tag, js("(document.getElementById('revBar')||{}).innerText ? document.getElementById('revBar').innerText.replace(/\\n/g,' | ') : 'MISSING'"))
print('%s rows: total=%s shown=%s' % (tag, js(VIS), js(SHOWN)))

print('%s wrong only:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#revBar button')].find(x=>x.textContent.indexOf('غلطي')===0);
 b.click();
 const rows=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length);
 const allWrong=rows.every(d=>d.querySelector('.st span:last-child').textContent==='خاطئة');
 return JSON.stringify({shown:rows.length,allWrong:allWrong,cls:document.getElementById('reviewList').className});
})()"""))
c.shot('/downloads/merged/RF-%s-wrong.png' % tag)

print('%s back to all:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#revBar button')].find(x=>x.textContent.indexOf('كل الأسئلة')===0);
 b.click();
 const rows=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length);
 return JSON.stringify({shown:rows.length,cls:document.getElementById('reviewList').className});
})()"""))

# a perfect exam has no filter bar
print('%s perfect:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 $('#resHome').click();
 openLesson(LESSONS[1].key);$('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 return JSON.stringify({pct:$('#resPct').textContent,bar:!!document.getElementById('revBar'),cert:$('#certBtn').style.display!=='none'});
})()"""))

# practice: filter still works, result stays uncounted
print('%s practice:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 $('#resHome').click();
 openLesson(LESSONS[0].key);
 [...document.querySelectorAll('#exams .extile')].find(x=>x.querySelector('.en').textContent.indexOf('تدريب')===0).click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[(i%2===0)?q.answer:(q.answer+1)%4].click();$('#nextBtn').click();}
 const b=document.getElementById('revBar');
 const wrong=b?b.innerText.replace(/\n/g,' '):'NONE';
 const btn=b?[...b.querySelectorAll('button')].find(x=>x.textContent.indexOf('غلطي')===0):null;
 if(btn)btn.click();
 const shown=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length).length;
 return JSON.stringify({bar:wrong,shown:shown,att:S.attempts.length,cert:$('#certBtn').style.display!=='none',
   hint:$('#certHint').textContent.slice(0,30)});
})()"""))

# regression: home cards and a normal exam still fine
print('%s regression:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 $('#resHome').click();
 return JSON.stringify({week:!!document.getElementById('weekCard'),plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   filter:document.querySelectorAll('#lsFilter button').length,att:S.attempts.length,
   weekText:document.getElementById('weekCard').innerText.replace(/\n/g,' | ').slice(0,60)});
})()"""))
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

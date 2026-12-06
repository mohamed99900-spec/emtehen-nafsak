# -*- coding: utf-8 -*-
"""Test the 'time is nearly up' toast: appears once at 60s and once at 10s, auto-submits at 0,
and never shows during practice."""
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

# a normal exam, driven by hand
print('%s exam:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);$('#exams .extile').click();
 clearInterval(TICK);
 return JSON.stringify({left:E.left,timer:$('#timer').textContent,practice:!!E.practice});
})()"""))

print('%s at 61s:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 E.left=61; tick();
 const el=$('#examWarn');
 return JSON.stringify({left:E.left,toast:el?el.textContent:null,opacity:el?el.style.opacity:null,timer:$('#timer').textContent});
})()"""))

print('%s at 60s:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 const el=$('#examWarn');
 return JSON.stringify({left:E.left,toast:el?el.textContent:null,opacity:el?el.style.opacity:null,low:$('#timer').classList.contains('low')});
})()"""))
c.shot('/downloads/merged/TW-%s-minute.png' % tag)

print('%s at 11s:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 E.left=11; tick();
 const el=$('#examWarn');
 return JSON.stringify({left:E.left,toast:el?el.textContent:null,opacity:el?el.style.opacity:null,timer:$('#timer').textContent});
})()"""))
c.shot('/downloads/merged/TW-%s-ten.png' % tag)

print('%s at 1s -> submit:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 E.left=1; tick();
 return JSON.stringify({screen:document.body.dataset.scr,verdict:$('#resVerdict').textContent.slice(0,40),
   sub:$('#resSub').textContent,cert:$('#certBtn').style.display!=='none'});
})()"""))

# practice must never show the toast
print('%s practice:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 $('#resHome').click();
 openLesson(LESSONS[0].key);
 [...document.querySelectorAll('#exams .extile')].find(x=>x.querySelector('.en').textContent.indexOf('تدريب')===0).click();
 let el=$('#examWarn');
 if(el){el.textContent='';el.style.opacity='0';}
 E.left=0; tick(); tick();
 el=$('#examWarn');
 return JSON.stringify({notimer:!!E.notimer,timer:$('#timer').textContent,left:E.left,
   toastText:el?el.textContent:'',toastOpacity:el?el.style.opacity:null,
   noToast:!(el&&el.textContent&&el.textContent.length>0)});
})()"""))

# regression: a full normal exam still scores, certificate at 100%, cards intact
print('%s regression:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 const y=confirm; window.confirm=()=>true;
 $('#quitBtn').click(); window.confirm=y;
 openLesson(LESSONS[0].key);$('#exams .extile').click();
 const n=E.qs.length,timer=$('#timer').textContent;
 for(let i=0;i<n;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const pct=$('#resPct').textContent,cert=$('#certBtn').style.display!=='none';
 $('#resHome').click();
 return JSON.stringify({timer:timer,pct:pct,cert:cert,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   filter:document.querySelectorAll('#lsFilter button').length,att:S.attempts.length});
})()"""))
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

# -*- coding: utf-8 -*-
"""Test 'تدريب فوري': a tile in the lesson screen that gives instant feedback with no timer,
does not count as an attempt or mint a certificate, and still feeds the mistakes notebook."""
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

MIST = "function mistCount(){try{return Object.keys(mistAll()).length;}catch(e){return -1;}}"

js("window.alert=function(){}; window.confirm=function(){return true}; try{localStorage.clear()}catch(e){}; location.reload()")
time.sleep(3.4)
js("$('#nameIn').value='محمد فرج'; $('#startBtn').click()")
time.sleep(1.0)
if js("!!document.querySelector('#subGrid .subcard')"):
    js("[...document.querySelectorAll('#subGrid .subcard')][0].click()")
    time.sleep(1.0)

# open a lesson and look for the practice tile
print('%s tiles:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 const ts=[...document.querySelectorAll('#exams .extile')];
 return JSON.stringify({n:ts.length, labels:ts.map(t=>t.querySelector('.en').textContent).slice(-3)});
})()"""))

print('%s start:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 const t=[...document.querySelectorAll('#exams .extile')].find(x=>x.querySelector('.en').textContent.indexOf('تدريب')===0);
 if(!t) return 'NO TILE';
 t.click();
 return JSON.stringify({title:E.title,qType:$('#qType').textContent,timer:$('#timer').textContent,
   n:E.qs.length,practice:!!E.practice,notimer:!!E.notimer,key:E.key,screen:document.body.dataset.scr,
   savedLive:(function(){try{return !!JSON.parse(localStorage.getItem('imt_live_'+((typeof ACTIVE!=='undefined'&&ACTIVE)||''))||'null');}catch(e){return false;}})()});
})()"""))
c.shot('/downloads/merged/PR-%s-start.png' % tag)

# first question: correct answer is judged on the spot and the choice locks
print('%s q1 correct:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 const q=E.qs[0]; const opts=[...document.querySelectorAll('#qOpts .opt')];
 opts[q.answer].click();
 const after1={correct:document.querySelectorAll('#qOpts .opt.correct').length,wrong:document.querySelectorAll('#qOpts .opt.wrong').length,ans:E.ans[0]};
 const other=(q.answer+1)%4; document.querySelectorAll('#qOpts .opt')[other].click();
 const after2={ans:E.ans[0],correct:document.querySelectorAll('#qOpts .opt.correct').length,wrong:document.querySelectorAll('#qOpts .opt.wrong').length};
 return JSON.stringify({after1,after2,locked:after1.ans===after2.ans});
})()"""))

# second question: a wrong answer shows both the wrong pick and the right one
print('%s q2 wrong:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 $('#nextBtn').click();
 const q=E.qs[1]; const bad=(q.answer+1)%4;
 document.querySelectorAll('#qOpts .opt')[bad].click();
 return JSON.stringify({ans:E.ans[1],bad:bad,answer:q.answer,
   correct:document.querySelectorAll('#qOpts .opt.correct').length,
   wrong:document.querySelectorAll('#qOpts .opt.wrong').length});
})()"""))
c.shot('/downloads/merged/PR-%s-question.png' % tag)

before = js("JSON.stringify({att:S.attempts.length,mist:(%s)(),live:Object.keys(localStorage).filter(k=>k.indexOf('imt_live_')===0).length})" % MIST)
print('%s before finish:' % tag, before)

# answer the rest (alternating right/wrong) and submit
print('%s finish:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 const n=E.qs.length;
 for(let i=E.i;i<n;i++){
   if(E.ans[i]<0){const q=E.qs[i];const pick=(i%2===0)?q.answer:(q.answer+1)%4;
     document.querySelectorAll('#qOpts .opt')[pick].click();}
   $('#nextBtn').click();
 }
 return JSON.stringify({screen:document.body.dataset.scr,sub:$('#resSub').textContent,pct:$('#resPct').textContent,
   frac:$('#resFrac').textContent,certShown:$('#certBtn').style.display!=='none',
   hint:$('#certHint').textContent.slice(0,60)});
})()"""))
time.sleep(0.6)
c.shot('/downloads/merged/PR-%s-result.png' % tag)

after = js("JSON.stringify({att:S.attempts.length,mist:(%s)(),live:Object.keys(localStorage).filter(k=>k.indexOf('imt_live_')===0).length})" % MIST)
print('%s after finish:' % tag, after)
print('%s attempts/mistakes unchanged? %s' % (tag, js("JSON.stringify({att:S.attempts.length,mist:(%s)()})" % MIST)))

# practice again from the result screen gives fresh questions
print('%s again:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 const before=E.qs.map(q=>q.id).join(',');
 $('#againBtn').click();
 return JSON.stringify({n:E.qs.length,practice:!!E.practice,timer:$('#timer').textContent,
   diff:before!==E.qs.map(q=>q.id).join(',')});
})()"""))

# regression: a normal lesson exam still counts and earns the certificate
print('%s regression:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 const att0=S.attempts.length;
 openLesson(LESSONS[0].key); $('#exams .extile').click();
 const isPractice=!!E.practice, n=E.qs.length, timer=$('#timer').textContent;
 for(let i=0;i<n;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const res={practice:isPractice,n:n,timer:timer,pct:$('#resPct').textContent,
   cert:$('#certBtn').style.display!=='none',att0:att0,att1:S.attempts.length};
 $('#resHome').click();
 res.plan=$('#planCard').innerText.length>0; res.quick=$('#quickCard').innerText.length>0; res.backup=$('#backupCard').innerText.length>0;
 return JSON.stringify(res);
})()"""))
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

# -*- coding: utf-8 -*-
"""Test 'امسح كل النتائج': confirmation first, cancel keeps everything, confirm clears only results."""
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

# seed four results and two mistakes
SEED = r"""
(function(){
 const DAY=86400000, now=Date.now(), ls=LESSONS;
 const mk=(i,key,score,off,title)=>({id:'C'+i,key:key,title:title,scope:key,score:score,total:25,pct:Math.round(score/25*100),date:now-off*DAY,serial:'C'+i});
 const l0=ls[0],l1=ls[1];
 S.attempts=[mk(1,'lesson:'+l0.key+':1',20,0,l0.title+' — امتحان ١'),
   mk(2,'lesson:'+l0.key+':2',15,1,l0.title+' — امتحان ٢'),
   mk(3,'lesson:'+l1.key+':1',25,2,l1.title+' — امتحان ١'),
   mk(4,'lesson:'+l1.key+':2',10,3,l1.title+' — امتحان ٢')];
 save();
 const m=mistAll();
 m[BANK[0].id]=1;m[BANK[1].id]=1;mistSave(m);
 renderHome();
 document.getElementById('histBtn').click();
 return JSON.stringify({rows:document.querySelectorAll('#histList .hrow').length,
   clear:!!document.getElementById('histClear'),
   clearVis:document.getElementById('histClear')?!!document.getElementById('histClear').getClientRects().length:false,
   label:(document.getElementById('histClear')||{}).textContent,
   mist:mistPool().length,att:S.attempts.length});
})
"""
print('%s seeded:' % tag, js(SEED + '()'))

# cancel: nothing is deleted
print('%s cancel:' % tag, js(r"""
(function(){
 const seen=[];
 const old=window.confirm;
 window.confirm=function(msg){seen.push(msg);return false;};
 document.getElementById('histClear').click();
 window.confirm=old;
 return JSON.stringify({asked:seen.length,msg:(seen[0]||'').slice(0,40),
   rows:document.querySelectorAll('#histList .hrow').length,att:S.attempts.length,
   stillThere:!!document.getElementById('histClear')});
})()"""))

# confirm: results go, the mistakes notebook stays
print('%s confirm:' % tag, js(r"""
(function(){
 const old=window.confirm;
 window.confirm=function(){return true;};
 document.getElementById('histClear').click();
 window.confirm=old;
 const list=document.getElementById('histList');
 return JSON.stringify({att:S.attempts.length,rows:document.querySelectorAll('#histList .hrow').length,
   empty:(list.innerText||'').replace(/\n/g,' | ').slice(0,42),
   clearGone:!document.getElementById('histClear'),
   sub:document.getElementById('histSub').textContent,
   mist:mistPool().length,
   homeStats:{exams:document.getElementById('stExams').textContent,best:document.getElementById('stBest').textContent},
   lsAttempts:(typeof ACTIVE!=='undefined')?(localStorage.getItem('imt_att_'+ACTIVE)||localStorage.getItem('imt_att')):localStorage.getItem('imt_att')});
})()"""))

# home and a new exam still work after clearing
print('%s after-clear:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 document.querySelector('#history [data-back]').click();
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const res=$('#resPct').textContent;
 $('#resHome').click();
 document.getElementById('histBtn').click();
 const rows=document.querySelectorAll('#histList .hrow').length;
 document.querySelector('#history [data-back]').click();
 return JSON.stringify({res:res,rows:rows,att:S.attempts.length,
   week:$('#weekCard').innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   chips:document.querySelectorAll('#lsFilter button').length,
   last:(document.getElementById('lastCard')||{}).innerText?'yes':'no',
   units:document.querySelectorAll('#units .unit').length});
})()"""))

c.shot('/downloads/merged/HC-%s.png' % tag)
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

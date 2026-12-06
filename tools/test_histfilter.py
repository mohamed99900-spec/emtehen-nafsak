# -*- coding: utf-8 -*-
"""Test the history screen: search by lesson name, sort chips, and the certificate buttons."""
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

# empty log: no controls, the old empty message
print('%s empty:' % tag, js(r"""
(function(){
 document.getElementById('histBtn').click();
 return JSON.stringify({screen:document.body.dataset.scr,
   ctl:!!document.getElementById('histCtl'),
   empty:(document.getElementById('histList').innerText||'').replace(/\n/g,' | ').slice(0,40),
   sub:document.getElementById('histSub').textContent});
})()"""))

# seed six attempts across three lessons with known scores, then open the log
SEED = r"""
(function(){
 const DAY=86400000, now=Date.now(), ls=LESSONS;
 const mk=(i,key,score,off,title)=>({id:'H'+i,key:key,title:title,scope:key,score:score,total:25,pct:Math.round(score/25*100),date:now-off*DAY,serial:'H'+i});
 const l0=ls[0], l1=ls[1], l2=ls[2];
 S.attempts=[
   mk(1,'lesson:'+l0.key+':1',10,0,l0.title+' — امتحان ١'),
   mk(2,'lesson:'+l0.key+':2',23,1,l0.title+' — امتحان ٢'),
   mk(3,'lesson:'+l1.key+':1',18,2,l1.title+' — امتحان ١'),
   mk(4,'lesson:'+l1.key+':2',5,3,l1.title+' — امتحان ٢'),
   mk(5,'lesson:'+l2.key+':1',25,4,l2.title+' — امتحان ١'),
   mk(6,'lesson:'+l2.key+':2',14,5,l2.title+' — امتحان ٢')];
 save();
 document.getElementById('histBtn').click();
 const rows=[...document.querySelectorAll('#histList .hrow')].map(r=>({
   pct:r.querySelector('.hp').textContent,
   title:r.querySelector('.a').textContent.slice(0,26)}));
 return JSON.stringify({n:rows.length,order:rows.map(r=>r.pct),ctl:!!document.getElementById('histCtl'),
   chips:[...document.querySelectorAll('#histChips button')].map(b=>b.textContent),
   active:[...document.querySelectorAll('#histChips button')].filter(b=>b.style.background.indexOf('gradient')>=0).map(b=>b.textContent),
   sub:document.getElementById('histSub').textContent});
})()
"""
print('%s seeded:' % tag, js(SEED))

# sort by highest / lowest
print('%s sort-hi:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#histChips button')].find(x=>x.textContent==='الأعلى نتيجة');
 b.click();
 const rows=[...document.querySelectorAll('#histList .hrow .hp')].map(x=>x.textContent);
 return JSON.stringify({order:rows,stored:localStorage.getItem('imt_hsort')});
})()"""))
print('%s sort-lo:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#histChips button')].find(x=>x.textContent==='الأقل نتيجة');
 b.click();
 return JSON.stringify({order:[...document.querySelectorAll('#histList .hrow .hp')].map(x=>x.textContent),
   stored:localStorage.getItem('imt_hsort')});
})()"""))

# search: only the lessons whose title contains the word
print('%s search:' % tag, js(r"""
(function(){
 const q=document.getElementById('histQ');
 q.value=LESSONS[1].title.slice(0,12);
 q.dispatchEvent(new Event('input'));
 const rows=[...document.querySelectorAll('#histList .hrow .a')].map(x=>x.textContent);
 return JSON.stringify({q:q.value,rows:rows.length,titles:rows.map(t=>t.slice(0,24))});
})()"""))

# a search with no match shows the empty state
print('%s search-miss:' % tag, js(r"""
(function(){
 const q=document.getElementById('histQ');
 q.value='zzz لا يوجد';
 q.dispatchEvent(new Event('input'));
 return JSON.stringify({rows:document.querySelectorAll('#histList .hrow').length,
   msg:(document.getElementById('histList').innerText||'').replace(/\n/g,' | ').slice(0,40)});
})()"""))

# clearing the search brings everything back; sort stays
print('%s clear:' % tag, js(r"""
(function(){
 const q=document.getElementById('histQ');
 q.value='';q.dispatchEvent(new Event('input'));
 return JSON.stringify({rows:document.querySelectorAll('#histList .hrow').length,
   stored:localStorage.getItem('imt_hsort'),
   order:[...document.querySelectorAll('#histList .hrow .hp')].map(x=>x.textContent)});
})()"""))

# certificate button still works from the log
print('%s cert:' % tag, js(r"""
(function(){
 const rows=[...document.querySelectorAll('#histList .hrow')];
 const withCert=rows.find(r=>{const b=r.querySelector('button');return b&&!b.disabled;});
 const noCert=rows.find(r=>{const b=r.querySelector('button');return b&&b.disabled;});
 withCert.querySelector('button').click();
 const cv=document.getElementById('certCv');
 const ok=!!cv&&cv.width>0;
 document.getElementById('certHome').click();
 return JSON.stringify({certCanvas:ok,screen:document.body.dataset.scr,
   disabledLabel:noCert?noCert.querySelector('button').textContent:'none'});
})()"""))

c.shot('/downloads/merged/HF-%s-history.png' % tag)

# regression: home cards + a full exam
print('%s regression:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 document.getElementById('histBtn').click();
 const keep=(document.getElementById('histQ')||{}).value||'';
 document.querySelector('#history [data-back]').click();
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 const examOK=document.body.dataset.scr==='exam';
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const res=$('#resPct').textContent;
 const shareVis=$('#shareBtn')?!!$('#shareBtn').getClientRects().length:false;
 $('#resHome').click();
 return JSON.stringify({examOK:examOK,res:res,shareVis:shareVis,searchCleared:keep==='',
   chips:document.querySelectorAll('#lsFilter button').length,
   last:(document.getElementById('lastCard')||{}).innerText?'yes':'no',
   week:$('#weekCard').innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   units:document.querySelectorAll('#units .unit').length,att:S.attempts.length});
})()"""))

print('%s errors:' % tag, c.errors()[:400])
proc.kill()

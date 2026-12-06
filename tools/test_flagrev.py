# -*- coding: utf-8 -*-
"""Test the 'علّمتها' chip on the result screen: only flagged questions, next to all / wrong."""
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

# an exam with flags on questions 1, 4, 7 and some wrong answers
print('%s exam:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 const flags=[0,3,6];
 for(let i=0;i<E.qs.length;i++){
   E.i=i;renderQ();
   if(flags.indexOf(i)>=0){document.getElementById('qFlag').click();}
   const q=E.qs[i];
   const ok=i%3!==0;
   document.querySelectorAll('#qOpts .opt')[ok?q.answer:(q.answer+1)%4].click();
   $('#nextBtn').click();
 }
 if(document.body.dataset.scr==='exam')$('#nextBtn').click();
 const chips=[...document.querySelectorAll('#revBar button')].map(b=>b.textContent);
 return JSON.stringify({screen:document.body.dataset.scr,chips:chips,pct:$('#resPct').textContent,
   flagN:(E.flags||[]).filter(Boolean).length,
   marked:document.querySelectorAll('#reviewList .revq.flagq').length,
   shown:document.querySelectorAll('#reviewList .revq').length});
})()"""))

# only the flagged ones
print('%s chip-flag:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#revBar button')].find(x=>x.textContent.indexOf('علّمتها')===0);
 b.click();
 const shown=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length);
 const flagged=[...document.querySelectorAll('#reviewList .revq.flagq')];
 return JSON.stringify({shown:shown.length,allFlagged:flagged.length,
   everyShownFlagged:shown.every(d=>d.classList.contains('flagq')),
   active:[...document.querySelectorAll('#revBar button')].filter(x=>x.style.background.indexOf('gradient')>=0).map(x=>x.textContent),
   classes:document.getElementById('reviewList').className});
})()"""))
c.shot('/downloads/merged/FR-%s-flagchip.png' % tag)

# back to all, then wrong only
print('%s chip-all:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#revBar button')].find(x=>x.textContent.indexOf('كل الأسئلة')===0);
 b.click();
 const shown=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length);
 return JSON.stringify({shown:shown.length,classes:document.getElementById('reviewList').className});
})()"""))
print('%s chip-wrong:' % tag, js(r"""
(function(){
 const b=[...document.querySelectorAll('#revBar button')].find(x=>x.textContent.indexOf('غلطي')===0);
 b.click();
 const shown=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length);
 const wrong=document.querySelectorAll('#reviewList .revq:not(.okq)').length;
 return JSON.stringify({shown:shown.length,wrong:wrong,classes:document.getElementById('reviewList').className});
})()"""))

# an exam with no flags shows no 'علّمتها' chip
print('%s no-flags:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 $('#resHome').click();
 openLesson(LESSONS[1].key);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){E.i=i;renderQ();const q=E.qs[i];
   document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 if(document.body.dataset.scr==='exam')$('#nextBtn').click();
 const chips=[...document.querySelectorAll('#revBar button')].map(b=>b.textContent);
 const shown=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length);
 return JSON.stringify({chips:chips,flagChip:chips.some(t=>t.indexOf('علّمتها')===0),
   listClass:document.getElementById('reviewList').className,shown:shown.length});
})()"""))

# a perfect exam with one flag: no 'غلطي' chip, but 'علّمتها' is there
print('%s perfect-flag:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 $('#resHome').click();
 openLesson(LESSONS[2].key);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){E.i=i;renderQ();
   if(i===2)document.getElementById('qFlag').click();
   const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 if(document.body.dataset.scr==='exam')$('#nextBtn').click();
 const chips=[...document.querySelectorAll('#revBar button')].map(b=>b.textContent);
 const fb=[...document.querySelectorAll('#revBar button')].find(x=>x.textContent.indexOf('علّمتها')===0);
 if(fb)fb.click();
 const shown=[...document.querySelectorAll('#reviewList .revq')].filter(d=>d.getClientRects().length);
 return JSON.stringify({chips:chips,flagOnly:shown.length,shownFlagged:shown.every(d=>d.classList.contains('flagq'))});
})()"""))

# regression: home cards, share, history still fine
print('%s regression:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 $('#resHome').click();
 document.getElementById('histBtn').click();
 const hist={ctl:!!document.getElementById('histCtl'),rows:document.querySelectorAll('#histList .hrow').length,
   chips:document.querySelectorAll('#histChips button').length};
 document.querySelector('#history [data-back]').click();
 return JSON.stringify({hist:hist,share:$('#shareBtn')?'present':'missing',
   chips:document.querySelectorAll('#lsFilter button').length,
   last:(document.getElementById('lastCard')||{}).innerText?'yes':'no',
   week:$('#weekCard').innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   units:document.querySelectorAll('#units .unit').length,att:S.attempts.length});
})()"""))

print('%s errors:' % tag, c.errors()[:400])
proc.kill()

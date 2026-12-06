# -*- coding: utf-8 -*-
"""Test the 'شارك نتيجتك' button: native share, clipboard fallback, and the text itself."""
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

# take a real exam (70% correct so the certificate path is also live)
print('%s exam:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];
   const ok=i%10<7;
   document.querySelectorAll('#qOpts .opt')[ok?q.answer:(q.answer+1)%4].click();
   $('#nextBtn').click();}
 return JSON.stringify({screen:document.body.dataset.scr,pct:$('#resPct').textContent,
   share:!!document.getElementById('shareBtn'),
   shareVis:document.getElementById('shareBtn')?!!document.getElementById('shareBtn').getClientRects().length:false});
})()"""))

# the text itself
print('%s text:' % tag, js("JSON.stringify({txt:shareText(E.result),who:shareWho()})"))

# native share path
print('%s native:' % tag, js(r"""
(function(){
 let got=null;
 try{Object.defineProperty(navigator,'share',{configurable:true,value:(o)=>{got=o&&o.text;return Promise.resolve();}});}catch(e){return 'no-define:'+e.message;}
 shareResult(E.result);
 return JSON.stringify({shared:got,label:document.getElementById('shareBtn').textContent});
})()"""))

# clipboard fallback path (no share sheet)
print('%s clipboard:' % tag, js(r"""
(function(){
 let copied=null;
 try{Object.defineProperty(navigator,'share',{configurable:true,value:undefined});}catch(e){}
 try{Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:(t)=>{copied=t;return Promise.resolve();}}});}catch(e){return 'no-clip:'+e.message;}
 shareResult(E.result);
 return JSON.stringify({copied:copied,label:document.getElementById('shareBtn').textContent});
})()"""))
time.sleep(0.6)
print('%s after-copy:' % tag, js("JSON.stringify({label:document.getElementById('shareBtn').textContent})"))

# execCommand fallback: no share, no clipboard API
print('%s execCommand:' % tag, js(r"""
(function(){
 let used=false;
 const old=document.execCommand;
 document.execCommand=function(cmd){used=(cmd==='copy');return true;};
 try{Object.defineProperty(navigator,'clipboard',{configurable:true,value:undefined});}catch(e){}
 shareResult(E.result);
 document.execCommand=old;
 return JSON.stringify({execUsed:used,label:document.getElementById('shareBtn').textContent});
})()"""))

# the four result buttons must not overlap each other
print('%s buttons:' % tag, js(r"""
(function(){
 const bs=[...document.querySelectorAll('.resbtns .btn')].filter(b=>b.getClientRects().length);
 const rects=bs.map(b=>{const r=b.getBoundingClientRect();return {t:b.textContent.trim(),x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),clip:b.scrollWidth>b.clientWidth+1};});
 let overlaps=0;
 for(let i=0;i<rects.length;i++)for(let j=i+1;j<rects.length;j++){
   const a=rects[i],b=rects[j];
   if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h)overlaps++;
 }
 return JSON.stringify({rects:rects,overlaps:overlaps,clipped:rects.filter(r=>r.clip).map(r=>r.t)});
})()"""))

# regression: result buttons, certificate image, home cards
print('%s regression:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 const certVis=$('#certBtn').style.display!=='none';
 const certOK=(function(){try{$('#certBtn').click();const cv=document.getElementById('certCv');const ok=!!cv&&cv.width>0;go('result');return ok;}catch(e){return 'ERR '+e.message;}})();
 $('#resHome').click();
 return JSON.stringify({certVis:certVis,certCanvas:certOK,
   chips:document.querySelectorAll('#lsFilter button').length,
   last:(document.getElementById('lastCard')||{}).innerText?'yes':'no',
   week:$('#weekCard').innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   units:document.querySelectorAll('#units .unit').length,att:S.attempts.length});
})()"""))

c.shot('/downloads/merged/SH-%s-result.png' % tag)
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

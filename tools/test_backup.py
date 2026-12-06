# -*- coding: utf-8 -*-
"""Test 'النسخة الاحتياطية': export a JSON of the local data, then import it back
(after wiping storage) through the paste box and through the file picker."""
import json, sys, time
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


def shot(n):
    c.shot('/downloads/merged/%s.png' % n)


js("window.alert=function(){}; try{localStorage.clear()}catch(e){}; location.reload()")
time.sleep(3.4)
js("$('#nameIn').value='محمد فرج'; $('#startBtn').click()")
time.sleep(1.0)
if js("!!document.querySelector('#subGrid .subcard')"):
    js("[...document.querySelectorAll('#subGrid .subcard')][0].click()")
    time.sleep(1.0)

print('%s card:' % tag, js("(document.getElementById('backupCard')||{}).innerText||'EMPTY'").replace('\n', ' | ')[:150])

js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson('L0-1');$('#exams .extile').click();
 const n=E.qs.length;
 for(let i=0;i<n;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[(i%3===0)?q.answer:(q.answer+1)%4].click();$('#nextBtn').click();}
 $('#resHome').click();
})()""")
time.sleep(1.0)
print('%s data before:' % tag, js("JSON.stringify({keys:Object.keys(bkDump().data).length,name:S.name,att:S.attempts.length,mist:Object.keys(mistAll()).length})"))

js(r"""
(function(){window.__cap=null;
 const orig=URL.createObjectURL;
 URL.createObjectURL=function(b){try{b.text().then(t=>{window.__cap=t;});}catch(e){} return orig.call(URL,b);};
 document.getElementById('bkOut').click();
})()""")
time.sleep(1.5)
print('%s export:' % tag, js("window.__cap ? JSON.stringify({len:window.__cap.length,app:JSON.parse(window.__cap).app,v:JSON.parse(window.__cap).v,keys:Object.keys(JSON.parse(window.__cap).data).length}) : 'NO BLOB'"))

cap = js("window.__cap")
print('%s captured %d bytes' % (tag, len(cap or '')))
cap_lit = json.dumps(cap)

# scenario A: fresh install + paste the code
js("window.alert=function(){}; localStorage.clear()")
print('%s wiped:' % tag, js("Object.keys(bkDump().data).length"))
js("window.confirm=()=>true; document.getElementById('bkPasteBtn').click(); document.getElementById('bkText').value=%s; document.getElementById('bkApplyBtn').click();" % cap_lit)
time.sleep(3.6)
print('%s after paste import:' % tag, js("JSON.stringify({keys:Object.keys(bkDump().data).length,name:LS.get('imt_name',''),att:S.attempts.length,scr:document.body.dataset.scr})"))
shot('BK-%s-after' % tag)

# scenario B: fresh install + the file picker
js("window.alert=function(){}; localStorage.clear()")
time.sleep(0.4)
js("window.confirm=()=>true; const dt=new DataTransfer(); dt.items.add(new File([%s],'emtehen-backup.json',{type:'application/json'})); const inp=document.getElementById('bkFile'); inp.files=dt.files; inp.dispatchEvent(new Event('change'));" % cap_lit)
time.sleep(3.6)
print('%s after file import:' % tag, js("JSON.stringify({keys:Object.keys(bkDump().data).length,name:LS.get('imt_name',''),att:S.attempts.length,scr:document.body.dataset.scr})"))

print('%s regression:' % tag, js(r"""
(function(){const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key); $('#exams .extile').click();
 const n=E.qs.length, t=E.title;
 for(let i=0;i<n;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 const pct=$('#resPct').textContent, cert=$('#certBtn').style.display!=='none';
 $('#resHome').click();
 return 'exam='+t+' pct='+pct+' cert='+cert+' plan='+($('#planCard').innerText.length>0)+' quick='+($('#quickCard').innerText.length>0)+' backup='+($('#backupCard').innerText.length>0);
})()"""))
print('%s errors:' % tag, c.errors()[:300])
proc.kill()

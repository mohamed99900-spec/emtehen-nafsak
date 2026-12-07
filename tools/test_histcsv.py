# -*- coding: utf-8 -*-
"""Test 'تصدير CSV': the button downloads a real CSV of the visible history rows."""
import sys, time, os, glob, shutil
sys.path.insert(0, '/downloads/e2e')
import live_test as L

path, tag = sys.argv[1], sys.argv[2]
URL = path if path.startswith('http') else 'file://' + path
DL = '/tmp/dl-%s' % tag
shutil.rmtree(DL, ignore_errors=True); os.makedirs(DL)
proc, ws = L.start_chrome()
c = L.CDP(ws)
c.cmd('Page.enable'); c.cmd('Runtime.enable')
c.cmd('Emulation.setDeviceMetricsOverride', {'width': 390, 'height': 844, 'deviceScaleFactor': 2, 'mobile': True})
try:
    c.cmd('Browser.setDownloadBehavior', {'behavior': 'allow', 'downloadPath': DL})
except Exception as e:
    try:
        c.cmd('Page.setDownloadBehavior', {'behavior': 'allow', 'downloadPath': DL})
    except Exception:
        print('download behavior unsupported', e)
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

SEED = r"""
(function(){
 const DAY=86400000, now=Date.now(), ls=LESSONS;
 const mk=(i,key,score,off,title)=>({id:'C'+i,key:key,title:title,scope:key,score:score,total:25,pct:Math.round(score/25*100),date:now-off*DAY,serial:'IMT-'+i+'-77'+(i*3)});
 const l0=ls[0],l1=ls[1];
 S.attempts=[mk(1,'lesson:'+l0.key+':1',20,0,l0.title+' — امتحان ١'),
   mk(2,'lesson:'+l0.key+':2',15,1,l0.title+' — امتحان ٢'),
   mk(3,'lesson:'+l1.key+':1',25,2,l1.title+' — امتحان ١'),
   mk(4,'lesson:'+l1.key+':2',10,3,l1.title+' — امتحان ٢')];
 save(); renderHome();
 document.getElementById('histBtn').click();
 const b=document.getElementById('histCsv');
 return JSON.stringify({btn:!!b,label:b?b.textContent:'',vis:b?!!b.getClientRects().length:false,
   rect:b?JSON.stringify(b.getBoundingClientRect()):'',
   bidi:b?getComputedStyle(b).unicodeBidi:'',
   bar:!!document.getElementById('histBar'),clear:!!document.getElementById('histClear'),
   rows:document.querySelectorAll('#histList .hrow').length});
})
"""
print('%s seeded:' % tag, js(SEED + '()'))

def files():
    return sorted(glob.glob(DL + '/*.csv'))

def wait_file(n=1, secs=6):
    t0 = time.time()
    while time.time() - t0 < secs:
        if len(files()) >= n:
            return files()
        time.sleep(0.25)
    return files()

# 1) export everything, newest first
js("document.getElementById('histCsv').click()")
got = wait_file(1)
print('%s files:' % tag, got)
csv1 = open(got[0], 'rb').read().decode('utf-8') if got else ''
print('%s head:' % tag, repr(csv1.split('\r\n')[0]))
for line in csv1.split('\r\n')[1:6]:
    print('   ', line)
print('%s bom:' % tag, csv1[:1] == '\ufeff', 'lines:', len([x for x in csv1.split('\r\n') if x]))

# 2) filtered export: search narrows what is exported
js("$('#histQ').value='امتحان ٢'; $('#histQ').dispatchEvent(new Event('input'))")
time.sleep(0.4)
print('%s filtered rows:' % tag, js("document.querySelectorAll('#histList .hrow').length"))
for f in files():
    os.remove(f)
js("document.getElementById('histCsv').click()")
got = wait_file(1)
print('%s files now:' % tag, len(got))
if len(got) >= 1:
    csv2 = open(sorted(got, key=os.path.getmtime)[-1], 'rb').read().decode('utf-8')
    body = [x for x in csv2.split('\r\n')[1:] if x]
    print('%s filtered csv rows:' % tag, len(body))
    for line in body:
        print('   ', line)

# 2b) a comma / quote inside a title is escaped properly
print('%s quoting:' % tag, js(r"""(function(){
 const t=histCsvText([{date:Date.now(),title:'أ,ب "ج"',score:7,total:25,serial:'X1'}]);
 return t.split('\r\n')[1];
})()"""))

# 3) button text flashes back, page still fine
print('%s flash:' % tag, js("document.getElementById('histCsv').textContent"))
time.sleep(2.4)
print('%s restored:' % tag, js("document.getElementById('histCsv').textContent"))
print('%s back:' % tag, js("document.querySelector('[data-back]')? (document.querySelector('[data-back]').click(), document.body.dataset.scr) : 'no-back'"))
time.sleep(0.4)
js("document.getElementById('histBtn').click()"); time.sleep(0.5)
print('%s reopened:' % tag, js("JSON.stringify({screen:document.body.dataset.scr,rows:document.querySelectorAll('#histList .hrow').length,btn:!!document.getElementById('histCsv')})"))
print('%s shot:' % tag, (c.shot('/downloads/merged/HCV-%s.png' % tag), 'saved'))
print('%s errors:' % tag, repr(c.errors()))

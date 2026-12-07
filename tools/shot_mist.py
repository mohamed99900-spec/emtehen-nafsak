import sys, time
sys.path.insert(0,'/downloads/e2e')
import live_test as L
path,tag=sys.argv[1],sys.argv[2]
URL=path if path.startswith('http') else 'file://'+path
proc,ws=L.start_chrome(); c=L.CDP(ws)
c.cmd('Page.enable'); c.cmd('Runtime.enable')
c.cmd('Emulation.setDeviceMetricsOverride',{'width':390,'height':844,'deviceScaleFactor':2,'mobile':True})
c.cmd('Page.navigate',{'url':URL}); time.sleep(3.0)
js=c.js
js("window.alert=function(){}; try{localStorage.clear()}catch(e){}; location.reload()"); time.sleep(3.4)
js("$('#nameIn').value='محمد فرج'; $('#startBtn').click()"); time.sleep(1.0)
if js("!!document.querySelector('#subGrid .subcard')"):
    js("[...document.querySelectorAll('#subGrid .subcard')][0].click()"); time.sleep(1.0)
js(r"""
(function(){
 const now=Date.now();
 S.attempts=[{id:'X1',key:'lesson:'+LESSONS[0].key+':1',title:'تست',scope:LESSONS[0].key,score:18,total:25,pct:72,date:now,serial:'X1'}];
 save();
 const m={};m[BANK[0].id]=1;m[BANK[1].id]=1;m[BANK[2].id]=1;m[BANK[3].id]=1;m[BANK[4].id]=1;mistSave(m);
 renderHome();
 document.getElementById('mistCard').scrollIntoView({block:'center'});
 return 'ok';
})()""")
time.sleep(0.5)
c.shot('/downloads/merged/MCS-%s.png'%tag)
print(tag, c.errors()[:200])
proc.kill()

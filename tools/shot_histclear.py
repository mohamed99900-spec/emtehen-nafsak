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
 const DAY=86400000, now=Date.now(), ls=LESSONS;
 const mk=(i,key,score,off,title)=>({id:'C'+i,key:key,title:title,scope:key,score:score,total:25,pct:Math.round(score/25*100),date:now-off*DAY,serial:'C'+i});
 const l0=ls[0],l1=ls[1];
 S.attempts=[mk(1,'lesson:'+l0.key+':1',20,0,l0.title+' — امتحان ١'),
   mk(2,'lesson:'+l0.key+':2',15,1,l0.title+' — امتحان ٢'),
   mk(3,'lesson:'+l1.key+':1',25,2,l1.title+' — امتحان ١')];
 save();
 document.getElementById('histBtn').click();
 window.scrollTo(0,0);
 return 'ok';
})()""")
time.sleep(0.5)
c.shot('/downloads/merged/HCS-%s.png'%tag)
print(tag, c.errors()[:200])
proc.kill()

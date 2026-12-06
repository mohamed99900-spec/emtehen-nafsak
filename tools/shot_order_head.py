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
 const DAY=86400000, now=Date.now(), ls=UNITS[0].lessons;
 const mk=(k,score,off)=>({id:'W'+k+off,key:'lesson:'+k+':1',title:'تست',scope:k,score:score,total:25,pct:Math.round(score/25*100),date:now-off*DAY,serial:'W'+off});
 S.attempts=[mk(ls[0].key,20,0),mk(ls[1].key,10,1),mk(ls[3].key,15,2)];
 save(); renderHome();
 const head=document.querySelectorAll('#units .unit')[0].querySelector('.head');
 head.scrollIntoView({block:'center'});
 return 'ok';
})()""")
time.sleep(0.5)
c.shot('/downloads/merged/WOH-%s.png'%tag)
print(tag, c.errors()[:200])
proc.kill()

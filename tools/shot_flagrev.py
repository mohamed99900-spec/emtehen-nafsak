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
 const $=s=>document.querySelector(s);
 openLesson(LESSONS[0].key);
 $('#exams .extile').click();
 const flags=[0,3,6];
 for(let i=0;i<E.qs.length;i++){
   E.i=i;renderQ();
   if(flags.indexOf(i)>=0)document.getElementById('qFlag').click();
   const q=E.qs[i];
   document.querySelectorAll('#qOpts .opt')[(i%3!==0)?q.answer:(q.answer+1)%4].click();
   $('#nextBtn').click();
 }
 if(document.body.dataset.scr==='exam')$('#nextBtn').click();
 const b=[...document.querySelectorAll('#revBar button')].find(x=>x.textContent.indexOf('علّمتها')===0);
 b.click();
 window.scrollTo(0,0);
 return 'ok';
})()""")
time.sleep(0.6)
c.shot('/downloads/merged/FRS-%s.png'%tag)
print(tag, c.errors()[:200])
proc.kill()

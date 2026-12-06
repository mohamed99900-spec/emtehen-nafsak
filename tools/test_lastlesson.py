# -*- coding: utf-8 -*-
"""Test the 'كمّل من آخر درس' shortcut card."""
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

print('%s fresh:' % tag, js("JSON.stringify({card:(document.getElementById('lastCard')||{}).innerText||'',key:lastLessonKey()})"))

# 1) open a lesson, go back home without taking anything
print('%s open-lesson:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 const l=LESSONS[2];
 openLesson(l.key);
 const name=$('#lsName').textContent;
 const back=[...document.querySelectorAll('[data-back]')].find(b=>b.getClientRects().length);
 if(back)back.click(); else go('home');
 const card=document.getElementById('lastCard');
 const before=document.getElementById('lsFilter');
 return JSON.stringify({opened:name,key:lastLessonKey(),
   cardText:(card||{}).innerText||'',
   order: card&&before? (card.compareDocumentPosition(before)&4? 'card-before-filter':'filter-before-card'):'n/a',
   home:document.body.dataset.scr});
})()"""))

# 2) the card jumps back into the same lesson
print('%s click-card:' % tag, js(r"""
(function(){
 const g=document.getElementById('lastGo');
 if(!g)return 'NO CARD';
 g.click();
 return JSON.stringify({screen:document.body.dataset.scr,name:$('#lsName').textContent,tiles:document.querySelectorAll('#exams .extile').length});
})()"""))

# 3) take an exam in that lesson, finish, and check the best score shows on the card
js(r"""
(function(){const $=s=>document.querySelector(s);
 $('#exams .extile').click();
 for(let i=0;i<E.qs.length;i++){const q=E.qs[i];document.querySelectorAll('#qOpts .opt')[q.answer].click();$('#nextBtn').click();}
 return 'exam done';
})()""")
time.sleep(0.5)
print('%s after-exam:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 $('#resHome').click();
 const card=document.getElementById('lastCard');
 return JSON.stringify({cardText:(card||{}).innerText||'',att:S.attempts.length,
   week:($('#weekCard')||{}).innerText.length>0,plan:$('#planCard').innerText.length>0,
   quick:$('#quickCard').innerText.length>0,backup:$('#backupCard').innerText.length>0,
   chips:document.querySelectorAll('#lsFilter button').length,units:document.querySelectorAll('#units .unit').length});
})()"""))

# 4) switch subject in the merged app: the card is per subject
print('%s switch-subject:' % tag, js(r"""
(function(){
 const $=s=>document.querySelector(s);
 const btn=document.getElementById('subsBtn');
 if(!btn)return 'single-subject';
 btn.click();
 const cards=[...document.querySelectorAll('#subGrid .subcard')];
 if(cards.length<2)return 'no-grid';
 cards[3].click();
 const emptyCard=((document.getElementById('lastCard')||{}).innerText||'').trim();
 const l=LESSONS[0];
 openLesson(l.key);
 const back=[...document.querySelectorAll('[data-back]')].find(b=>b.getClientRects().length);
 if(back)back.click(); else go('home');
 return JSON.stringify({emptyCard:emptyCard,now:((document.getElementById('lastCard')||{}).innerText||'').replace(/\n/g,' | ')});
})()"""))

c.shot('/downloads/merged/LL-%s-card.png' % tag)
print('%s errors:' % tag, c.errors()[:400])
proc.kill()

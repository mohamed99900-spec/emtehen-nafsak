# -*- coding: utf-8 -*-
"""Add a 'time is nearly up' toast to the exam: one at 60s left, one at 10s left."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_timewarn'

HELPER = """/* a short toast at the bottom of the screen: one minute left, then ten seconds */
function examWarn(msg){
  let el=$('#examWarn');
  if(!el){
    el=document.createElement('div');el.id='examWarn';
    el.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:86px;z-index:99;background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;padding:10px 16px;border-radius:14px;font-size:13.5px;font-weight:700;box-shadow:0 10px 26px rgba(0,0,0,.45);opacity:0;transition:opacity .3s;pointer-events:none;max-width:86vw;text-align:center';
    document.body.appendChild(el);
  }
  el.textContent=msg;el.style.opacity='1';
  clearTimeout(el._t);
  el._t=setTimeout(()=>{el.style.opacity='0';},4500);
}

"""

EDITS = [
 ("function tick(){\n  if(!E||E.review||E.notimer)return;", HELPER + "function tick(){\n  if(!E||E.review||E.notimer)return;"),
 ("  t.classList.toggle('low',E.left<=60);\n}",
  "  t.classList.toggle('low',E.left<=60);\n  if(E.left<=60&&!E.warn1){E.warn1=true;examWarn('باقي دقيقة واحدة — راجع إجاباتك');}\n  if(E.left<=10&&!E.warn2){E.warn2=true;examWarn('باقي ١٠ ثواني');}\n}"),
]

targets = [('/downloads/merged/src/app.js','merged-app.js')] + \
          [('/downloads/fix/%s/index.html'%s, s+'.html') for s in SUBS]
os.makedirs(BAK, exist_ok=True)
for p,label in targets:
    s = open(p,encoding='utf-8').read()
    if 'examWarn' in s:
        print('%-14s already has it'%label); continue
    b = os.path.join(BAK,label)
    if not os.path.exists(b): shutil.copy(p,b)
    ok = True
    for old,new in EDITS:
        n = s.count(old)
        if n != 1:
            print('%-14s ANCHOR %dx: %r'%(label,n,old[:50])); ok=False; break
        s = s.replace(old,new,1)
    if ok:
        open(p,'w',encoding='utf-8').write(s)
        print('%-14s patched %d bytes'%(label,len(s.encode())))

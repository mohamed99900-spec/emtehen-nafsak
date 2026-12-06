# -*- coding: utf-8 -*-
"""Add a 'غلطي بس / كل الأسئلة' filter to the result screen's review list."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_revfilter'

BAR = """  const wrongN=E.ans.filter((a,i)=>a!==E.qs[i].answer).length;
  if(wrongN&&wrongN<E.qs.length){
    let st=document.getElementById('revStyle');
    if(!st){st=document.createElement('style');st.id='revStyle';st.textContent='#reviewList.onlyWrong .revq.okq{display:none}';document.head.appendChild(st);}
    const chipStyle=on=>'padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid '+(on?'transparent':'rgba(232,200,122,.2)')+';'+(on?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
    const bar=document.createElement('div');
    bar.id='revBar';
    bar.style.cssText='display:flex;gap:8px;flex-wrap:wrap;margin:0 0 2px;grid-column:1/-1';
    const bAll=document.createElement('button'),bWrong=document.createElement('button');
    bAll.type=bWrong.type='button';
    bAll.textContent='كل الأسئلة ('+ar(E.qs.length)+')';
    bWrong.textContent='غلطي بس ('+ar(wrongN)+')';
    const paint=only=>{list.classList.toggle('onlyWrong',only);bAll.style.cssText=chipStyle(!only);bWrong.style.cssText=chipStyle(only);};
    bAll.onclick=()=>paint(false);
    bWrong.onclick=()=>paint(true);
    paint(false);
    bar.appendChild(bAll);bar.appendChild(bWrong);
    list.insertBefore(bar,list.firstChild);
  }
"""

EDITS = [
 ("    d.className='revq';", "    d.className='revq'+(ok?' okq':'');"),
 ("      <b>الصحيحة: ${letters[q.answer]} — ${q.options[q.answer]}</b></div>`;\n    list.appendChild(d);\n  });\n",
  "      <b>الصحيحة: ${letters[q.answer]} — ${q.options[q.answer]}</b></div>`;\n    list.appendChild(d);\n  });\n" + BAR),
]

targets = [('/downloads/merged/src/app.js','merged-app.js')] + \
          [('/downloads/fix/%s/index.html'%s, s+'.html') for s in SUBS]
os.makedirs(BAK, exist_ok=True)
for p,label in targets:
    s = open(p,encoding='utf-8').read()
    if 'revBar' in s:
        print('%-14s already has it'%label); continue
    b = os.path.join(BAK,label)
    if not os.path.exists(b): shutil.copy(p,b)
    ok = True
    for old,new in EDITS:
        n = s.count(old)
        if n != 1:
            print('%-14s ANCHOR %dx: %r'%(label,n,old[:40])); ok=False; break
        s = s.replace(old,new,1)
    if ok:
        open(p,'w',encoding='utf-8').write(s)
        print('%-14s patched %d bytes'%(label,len(s.encode())))

# -*- coding: utf-8 -*-
"""Result screen: a 'علّمتها' chip that shows only the questions the student flagged during the exam."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_flagrev'

OLD_BAR = open('/tmp/revbar_block.txt', encoding='utf-8').read()

NEW_BAR = r"""  const wrongN=E.ans.filter((a,i)=>a!==E.qs[i].answer).length;
  const flagN=(E.flags||[]).filter(Boolean).length;
  if((wrongN&&wrongN<E.qs.length)||flagN){
    let st=document.getElementById('revStyle');
    if(!st){st=document.createElement('style');st.id='revStyle';
      st.textContent='#reviewList.onlyWrong .revq.okq{display:none}#reviewList.onlyFlag .revq:not(.flagq){display:none}';
      document.head.appendChild(st);}
    const chipStyle=on=>'padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid '+(on?'transparent':'rgba(232,200,122,.2)')+';'+(on?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
    const bar=document.createElement('div');
    bar.id='revBar';
    bar.style.cssText='display:flex;gap:8px;flex-wrap:wrap;margin:0 0 2px;grid-column:1/-1';
    const bAll=document.createElement('button');
    bAll.type='button';bAll.textContent='كل الأسئلة ('+ar(E.qs.length)+')';
    const btns=[[bAll,'all']];
    if(wrongN&&wrongN<E.qs.length){
      const bWrong=document.createElement('button');
      bWrong.type='button';bWrong.textContent='غلطي بس ('+ar(wrongN)+')';
      btns.push([bWrong,'wrong']);
    }
    if(flagN){
      const bFlag=document.createElement('button');
      bFlag.type='button';bFlag.textContent='علّمتها ('+ar(flagN)+')';
      btns.push([bFlag,'flag']);
    }
    const paint=mode=>{
      list.classList.toggle('onlyWrong',mode==='wrong');
      list.classList.toggle('onlyFlag',mode==='flag');
      btns.forEach(p=>{p[0].style.cssText=chipStyle(p[1]===mode);});
    };
    btns.forEach(p=>{p[0].onclick=()=>paint(p[1]);bar.appendChild(p[0]);});
    paint('all');
    list.insertBefore(bar,list.firstChild);
  }
"""

OLD_RESET = "  const list=$('#reviewList');list.innerHTML='';"
NEW_RESET = "  const list=$('#reviewList');list.innerHTML='';list.className='rev';"

OLD_CLS = "    d.className='revq'+(ok?' okq':'');"
NEW_CLS = "    d.className='revq'+(ok?' okq':'')+((E.flags&&E.flags[i])?' flagq':'');"


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'onlyFlag' in s:
        print('%-14s already has it' % label)
        return
    for old in (OLD_BAR, OLD_RESET, OLD_CLS):
        if s.count(old) != 1:
            print('%-14s ANCHOR %dx: %r' % (label, s.count(old), old[:50]))
            return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    s = (s.replace(OLD_BAR, NEW_BAR, 1).replace(OLD_RESET, NEW_RESET, 1)
          .replace(OLD_CLS, NEW_CLS, 1))
    open(path, 'w', encoding='utf-8').write(s)
    print('%-14s patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')

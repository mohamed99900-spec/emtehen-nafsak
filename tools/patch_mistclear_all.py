# -*- coding: utf-8 -*-
"""Mistakes card: a 'امسح دفتر الأخطاء' button that asks for confirmation first."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_mistclear'

OLD = open('/tmp/mistcard.txt', encoding='utf-8').read()

NEW = """  const mc=$('#mistCard');
  if(mc){
    const mn=mistPool().length, mb=bestOf('mistakes');
    if(!mn){mc.innerHTML='';}
    else{
      mc.innerHTML=`<div class="card unit open"><div class="head" id="mistGo"><div class="dot"></div>
        <div class="t"><h3>أخطائي</h3><p>${ar(mn)} سؤالًا غلطت فيه${mb!==null?' · أفضل نتيجة '+ar(mb)+'٪':''}</p></div>
        <div class="badge">${mb!==null?ar(mb)+'٪':'ذاكرها'}</div></div>`+
        `<div style="padding:0 14px 12px"><button type="button" id="mistClear" style="padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(255,120,120,.35);background:rgba(255,90,90,.06);color:#ff9a9a">امسح دفتر الأخطاء</button></div></div>`;
      $('#mistGo').onclick=()=>startExam('mistakes');
      $('#mistClear').onclick=(ev)=>{
        ev.stopPropagation();
        if(!confirm('هل تريد مسح دفتر الأخطاء؟ الأسئلة اللي غلطت فيها هتتشال كلها، والنتايج هتفضل زي ما هي.'))return;
        mistSave({});renderHome();
      };
    }
  }
"""


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'mistClear' in s:
        print('%-14s already has it' % label)
        return
    if s.count(OLD) != 1:
        print('%-14s ANCHOR %dx' % (label, s.count(OLD)))
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    open(path, 'w', encoding='utf-8').write(s.replace(OLD, NEW, 1))
    print('%-14s patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')

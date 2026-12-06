# -*- coding: utf-8 -*-
"""History screen: a 'امسح كل النتائج' button that asks for confirmation first."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_histclear'

OLD = "    cb.appendChild(b);\n  });\n  renderHistRows();"

NEW = r"""    cb.appendChild(b);
  });
  const clr=document.createElement('button');
  clr.type='button';clr.id='histClear';clr.textContent='امسح كل النتائج';
  clr.style.cssText='align-self:flex-start;margin-top:4px;padding:7px 12px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(255,120,120,.35);background:rgba(255,90,90,.06);color:#ff9a9a';
  clr.onclick=()=>{
    if(!confirm('هل تريد مسح كل النتائج؟ مش هينفع ترجعها. دفتر الأخطاء هيفضل زي ما هو.'))return;
    S.attempts=[];save();
    $('#histSub').textContent='لا محاولات بعد';
    renderHist();renderHome();
  };
  ctl.appendChild(clr);
  renderHistRows();"""


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'histClear' in s:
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

# -*- coding: utf-8 -*-
"""Result-screen buttons: two per row so four buttons (certificate, retry, mistakes, share) never overlap."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_sharecss'

GRID = (".resbtns{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-top:12px;max-width:520px}\n"
        ".resbtns .btn{min-width:0;white-space:nowrap;font-size:13.5px;padding:12px 6px}\n")

MERGED_OLD = (".resbtns{display:flex;gap:9px;margin-top:12px;max-width:520px}\n"
              ".resbtns .btn.ghost{flex:0 0 34%}\n")

SUB_OLD = (".resbtns{display:flex;flex-wrap:wrap;gap:9px;margin-top:12px;max-width:520px}\n"
           ".resbtns .btn{flex:1 1 0;min-width:0;white-space:nowrap;font-size:14px;padding:12px 8px}\n"
           ".resbtns .btn.ghost{flex:1 1 0}\n")


def patch(path, label, old):
    s = open(path, encoding='utf-8').read()
    if '.resbtns{display:grid' in s:
        print('%-14s already gridded' % label)
        return
    if s.count(old) != 1:
        print('%-14s ANCHOR %dx' % (label, s.count(old)))
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    open(path, 'w', encoding='utf-8').write(s.replace(old, GRID, 1))
    print('%-14s css patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/index.template.html', 'merged-template.html', SUB_OLD)
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html', SUB_OLD)

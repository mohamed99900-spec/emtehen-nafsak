# -*- coding: utf-8 -*-
"""Compare GitHub raw files with the live pages."""
import hashlib, urllib.request
BASE='https://raw.githubusercontent.com/mohamed99900-spec/emtehen-nafsak/main/'
SUB=['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
rows=[('merged',BASE+'merged/index.html','https://emtehen.mofarag.workers.dev/')]
rows+=[(s,BASE+'%s/index.html'%s,'https://%s.mofarag.workers.dev/'%s) for s in SUB]
bad=[]
for name,raw,live in rows:
    try:
        r=urllib.request.urlopen(urllib.request.Request(raw,headers={'cache-control':'no-cache','user-agent':'v'}),timeout=30).read()
        l=urllib.request.urlopen(urllib.request.Request(live,headers={'cache-control':'no-cache','user-agent':'v'}),timeout=30).read()
        ok=hashlib.sha256(r).hexdigest()==hashlib.sha256(l).hexdigest()
        print('%-8s raw=%d live=%d %s'%(name,len(r),len(l),'OK' if ok else 'DIFF'))
        if not ok: bad.append(name)
    except Exception as e:
        print('%-8s FAIL %s'%(name,e)); bad.append(name)
print('ALL OK' if not bad else 'BAD: '+' '.join(bad))

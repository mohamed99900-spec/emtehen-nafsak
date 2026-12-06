# -*- coding: utf-8 -*-
"""Compare the live page bytes with the local file for the merged app and the ten subjects."""
import hashlib, urllib.request
SUB = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
rows = [('merged','https://emtehen.mofarag.workers.dev/','/downloads/merged/src/index.html')]
rows += [(s,'https://%s.mofarag.workers.dev/'%s,'/downloads/fix/%s/index.html'%s) for s in SUB]
bad = []
for name,url,path in rows:
    try:
        req = urllib.request.Request(url, headers={'cache-control':'no-cache','user-agent':'verify'})
        live = urllib.request.urlopen(req, timeout=30).read()
    except Exception as e:
        print('%-8s FETCH FAIL %s' % (name, e)); bad.append(name); continue
    loc = open(path,'rb').read()
    ok = hashlib.sha256(live).hexdigest() == hashlib.sha256(loc).hexdigest()
    print('%-8s live=%d local=%d %s' % (name, len(live), len(loc), 'OK' if ok else 'DIFF'))
    if not ok: bad.append(name)
print('ALL MATCH' if not bad else 'BAD: '+' '.join(bad))

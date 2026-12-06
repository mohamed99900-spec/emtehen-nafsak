# -*- coding: utf-8 -*-
"""Read the live merged page, write LIVE_SHA256, and report whether the local build matches."""
import hashlib, urllib.request, re
url = 'https://emtehen.mofarag.workers.dev/'
req = urllib.request.Request(url, headers={'cache-control':'no-cache','user-agent':'stamp'})
live = urllib.request.urlopen(req, timeout=30).read()
loc = open('/downloads/merged/src/index.html','rb').read()
lh = hashlib.sha256(live).hexdigest(); gh = hashlib.sha256(loc).hexdigest()
print('live   %d %s' % (len(live), lh))
print('local  %d %s' % (len(loc), gh))
print('IDENTICAL' if lh==gh else 'DIFFERENT')
open('/downloads/merged/src/LIVE_SHA256','w').write(lh+'\n')
print('LIVE_SHA256 updated')

# -*- coding: utf-8 -*-
"""Rebuild index.html from the source parts. Must reproduce LIVE_SHA256 byte for byte.

    python3 build.py

Layout:
  index.template.html   the page shell (markup + CSS) with two placeholders
  app.js                the app code (in the second <script>)
  data/subjects.json    the ten subjects, in screen order
  data/bank.<key>.json  the question bank for each subject, in bank order
  index.html            the built page = exactly what https://emtehen.mofarag.workers.dev serves
  LIVE_SHA256           sha256 of that live page
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(rel):
    return open(os.path.join(HERE, rel), encoding='utf-8').read()


tpl = load('index.template.html')
app = load('app.js')
meta = json.loads(load('data/subjects.json'))

bank = []
for sub in meta:
    key = sub['key'] if 'key' in sub else sub['id']
    bank.extend(json.loads(load('data/bank.%s.json' % key)))

data = 'window.SUBMETA=' + json.dumps(meta, ensure_ascii=False) + ';\nwindow.BANK=' + \
       json.dumps(bank, ensure_ascii=False) + ';'

out = tpl.replace('{{DATA}}', data).replace('/*{{APP}}*/', app)
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(out)

h = hashlib.sha256(out.encode()).hexdigest()
want = load('LIVE_SHA256').strip()
print('questions', len(bank))
print('built', h)
print('live ', want)
print('MATCH' if h == want else 'DIFF')
sys.exit(0 if h == want else 1)

# -*- coding: utf-8 -*-
"""Add a 'شارك نتيجتك' button on the result screen: native share sheet, else copy the summary text."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_share'

SHARE_JS = """/* ================= share ================= */
/* One tap sends the result as text: the phone's share sheet when it exists,
   otherwise the text is copied so it can be pasted anywhere. */
function shareWho(){
  const pick=sel=>{const el=document.querySelector(sel);return el?String(el.textContent||'').replace(/\\s+/g,' ').trim():'';};
  const raw=pick('#certWhoSub')||pick('#subWho')||pick('#home .who .s')||pick('.tag')||'';
  const first=raw.split('·')[0].trim();
  return first||'بكالوريا';
}
function shareText(rec){
  if(!rec)return '';
  const who=shareWho();
  const lines=['امتحن نفسك — '+who, rec.title,
    'النتيجة: '+ar(rec.score)+' من '+ar(rec.total)+' ('+ar(pctOf(rec))+'٪)',
    ARDATE(rec.date)];
  if(/^https?:/.test(location.protocol))lines.push(location.origin);
  return lines.join('\\n');
}
function shareFlash(msg){
  const b=$('#shareBtn');
  if(b){if(!b._t0)b._t0=b.textContent;b.textContent=msg;clearTimeout(b._t);b._t=setTimeout(()=>{b.textContent=b._t0;},2400);}
}
function shareCopy(txt){
  const fallback=()=>{
    try{
      const ta=document.createElement('textarea');ta.value=txt;
      ta.style.cssText='position:fixed;left:-9999px;top:0';
      document.body.appendChild(ta);ta.focus();ta.select();
      document.execCommand('copy');document.body.removeChild(ta);
      shareFlash('اتنسخت ✓');
    }catch(e){shareFlash('النسخ مش متاح هنا');}
  };
  try{
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(txt).then(()=>shareFlash('اتنسخت ✓'),fallback);return;
    }
  }catch(e){}
  fallback();
}
function shareResult(rec){
  const txt=shareText(rec);
  if(!txt)return;
  try{
    if(navigator.share){navigator.share({text:txt}).catch(()=>shareCopy(txt));return;}
  }catch(e){}
  shareCopy(txt);
}
"""

EDITS = [
    ('          <button class="btn ghost" id="revBtn" style="display:none">راجع الدرس</button>\n        </div>',
     '          <button class="btn ghost" id="revBtn" style="display:none">راجع الدرس</button>\n'
     '          <button class="btn ghost" id="shareBtn">شارك نتيجتك</button>\n        </div>'),
    ("  const cbEl=$('#certBtn');\n  if(cbEl){cbEl.style.display=canCert?'':'none';}",
     "  const cbEl=$('#certBtn');\n  if(cbEl){cbEl.style.display=canCert?'':'none';}\n"
     "  const sbEl=$('#shareBtn');\n  if(sbEl)sbEl.onclick=()=>shareResult(rec);"),
    ("/* ================= history ================= */", SHARE_JS + "/* ================= history ================= */"),
]


def patch(path, label, which):
    s = open(path, encoding='utf-8').read()
    if 'shareResult' in s:
        print('%-14s already has it' % label)
        return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    edits = [EDITS[i] for i in which]
    for old, new in edits:
        n = s.count(old)
        if n != 1:
            print('%-14s ANCHOR %dx: %r' % (label, n, old[:60]))
            return
        s = s.replace(old, new, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('%-14s patched %d bytes' % (label, len(s.encode())))


os.makedirs(BAK, exist_ok=True)
# the merged app keeps its markup in index.template.html
patch('/downloads/merged/src/index.template.html', 'merged-template.html', [0])
patch('/downloads/merged/src/app.js', 'merged-app.js', [1, 2])
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html', [0, 1, 2])

# -*- coding: utf-8 -*-
"""Add a study streak line ('سلسلة: ٣ أيام ورا بعض') to the last-seven-days card."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_streak'

HELPERS = """/* how many days in a row the student has taken at least one exam */
function streakDays(){
  const days={},DAY=24*3600*1000;
  S.attempts.forEach(a=>{if(a&&a.date){const d=new Date(a.date);days[new Date(d.getFullYear(),d.getMonth(),d.getDate()).getTime()]=1;}});
  const now=new Date();
  let cur=new Date(now.getFullYear(),now.getMonth(),now.getDate()).getTime();
  if(!days[cur])cur-=DAY;
  let n=0;
  while(days[cur]){n++;cur-=DAY;}
  return n;
}
function streakText(n){
  if(n===0)return 'لسه مفيش سلسلة — ذاكر النهاردة وابدأ واحدة';
  if(n===1)return 'سلسلة: يوم واحد — كمّل بكرة';
  if(n===2)return 'سلسلة: يومين ورا بعض';
  return 'سلسلة: '+ar(n)+' أيام ورا بعض';
}
"""

OLD_TAIL = """    '<div class="stat"><div class="v">'+ar(w.days)+' من ٧</div><div class="k">أيام مذاكرة</div></div></div></div>';"""
NEW_TAIL = """    '<div class="stat"><div class="v">'+ar(w.days)+' من ٧</div><div class="k">أيام مذاكرة</div></div></div>'+
    '<p style="margin:10px 0 0;font-size:12.5px;color:#e8c87a">'+streakText(streakDays())+'</p></div>';"""

EDITS = [
 ("function weekStats(){", HELPERS + "function weekStats(){"),
 (OLD_TAIL, NEW_TAIL),
]

targets = [('/downloads/merged/src/app.js','merged-app.js')] + \
          [('/downloads/fix/%s/index.html'%s, s+'.html') for s in SUBS]
os.makedirs(BAK, exist_ok=True)
for p,label in targets:
    s = open(p,encoding='utf-8').read()
    if 'streakDays' in s:
        print('%-14s already has it'%label); continue
    b = os.path.join(BAK,label)
    if not os.path.exists(b): shutil.copy(p,b)
    ok = True
    for old,new in EDITS:
        n = s.count(old)
        if n != 1:
            print('%-14s ANCHOR %dx: %r'%(label,n,old[:50])); ok=False; break
        s = s.replace(old,new,1)
    if ok:
        open(p,'w',encoding='utf-8').write(s)
        print('%-14s patched %d bytes'%(label,len(s.encode())))

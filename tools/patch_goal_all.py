# -*- coding: utf-8 -*-
"""Weekly goal: a progress bar (5 exams in 7 days) inside the last-seven-days card."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_goal'

GOAL_JS = r"""/* a simple weekly goal: five exams in seven days, with a progress bar */
const WEEK_GOAL=5;
function weekGoal(){
  const w=weekStats();
  const done=w.n>=WEEK_GOAL;
  const pct=Math.min(100,Math.round(w.n/WEEK_GOAL*100));
  const label=done
    ? 'هدف الأسبوع خلص ✓ — '+cntPhrase(w.n,'امتحان واحد','امتحانين','امتحانات','امتحان')+' في آخر ٧ أيام'
    : 'هدف الأسبوع: '+ar(w.n)+' من '+ar(WEEK_GOAL)+' امتحانات';
  return '<div style="margin:10px 0 0">'+
    '<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:12px;color:#a3a196;margin-bottom:6px">'+
      '<span style="unicode-bidi:plaintext">'+label+'</span>'+
      '<span style="color:'+(done?'#7ee0a8':'#e8c87a')+';font-weight:700;flex:none">'+ar(pct)+'٪</span>'+
    '</div>'+
    '<div style="display:flex;justify-content:flex-start;direction:rtl;height:7px;border-radius:999px;background:rgba(255,255,255,.07);overflow:hidden">'+
      '<i style="display:block;height:100%;width:'+pct+'%;border-radius:999px;background:linear-gradient(90deg,#c9a227,#f7e7a8)"></i>'+
    '</div>'+
  '</div>';
}
"""

EDITS = [
    ("function renderWeek(){", GOAL_JS + "function renderWeek(){"),
    ("+monthLine()+'</div>';\n    return;", "+weekGoal()+monthLine()+'</div>';\n    return;"),
    ("'+streakText(streakDays())+'</p>'+monthLine()+'</div>';",
     "'+streakText(streakDays())+'</p>'+weekGoal()+monthLine()+'</div>';"),
]


def patch(path, label):
    s = open(path, encoding='utf-8').read()
    if 'weekGoal' in s:
        print('%-14s already has it' % label)
        return
    for old in [e[0] for e in EDITS]:
        if s.count(old) != 1:
            print('%-14s ANCHOR %dx: %r' % (label, s.count(old), old[:50]))
            return
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    for old, new in EDITS:
        s = s.replace(old, new, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('%-14s patched' % label)


os.makedirs(BAK, exist_ok=True)
patch('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch('/downloads/fix/%s/index.html' % sub, sub + '.html')

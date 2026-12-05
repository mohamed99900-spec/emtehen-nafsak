# -*- coding: utf-8 -*-
"""Build one merged app (all subjects) from the ten shipped pages, without changing any question content."""
import json, re, hashlib, os

SUBS = [
    ('english', 'إنجليزي', 'منهج اللغة الإنجليزية — البكالوريا المصرية، الترم الأول'),
    ('math', 'رياضيات', 'كتاب التقييمات في الرياضيات — الصف الثاني الثانوي، البكالوريا المصرية'),
    ('psych', 'علم النفس', 'كتيب تقييمات علم النفس — الصف الثاني الثانوي، البكالوريا المصرية'),
    ('ar', 'عربي', 'كتاب التقييمات في اللغة العربية — الصف الثاني الثانوي، البكالوريا المصرية'),
    ('phys', 'فيزياء', 'كتاب الوزارة في الفيزياء — الصف الثاني الثانوي، البكالوريا المصرية'),
    ('chem', 'كيمياء', 'كتب الوزارة والتقييمات في الكيمياء — الصف الثاني الثانوي، البكالوريا المصرية'),
    ('pr', 'برمجة', 'كتاب التقييمات في البرمجة — الصف الثاني الثانوي، البكالوريا المصرية'),
    ('ac', 'محاسبة', 'كتب الوزارة والتقييمات في المحاسبة — الصف الثاني الثانوي، البكالوريا المصرية'),
    ('bm', 'إدارة أعمال', 'كتب الوزارة والتقييمات في إدارة الأعمال — الصف الثاني الثانوي، البكالوريا المصرية'),
    ('hist', 'تاريخ', 'كتاب الأداءات والتقييمات في التاريخ الوطني — الصف الثاني الثانوي، البكالوريا المصرية'),
]


def split_page(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('window.BANK=')
    j = s.index('];', i) + 2
    return s[:i], json.loads(s[s.index('[', i):j - 1]), s[j:]


def rep(t, old, new, label):
    assert old in t, 'missing: ' + label
    return t.replace(old, new, 1)


base_head, _, base_tail = split_page('/downloads/fix/english/index.html')

head = base_head
head = rep(head, '<title>امتحن نفسك — إنجليزي</title>',
           '<title>امتحن نفسك · بكالوريا · الصف الثاني الثانوي</title>', 'title')
head = rep(head, '<div class="tag">إنجليزي · البكالوريا المصرية · <b>الصف الثاني الثانوي</b></div>',
           '<div class="tag"><span id="subTag">بكالوريا</span> · البكالوريا المصرية · <b>الصف الثاني الثانوي</b></div>', 'tag')
head = rep(head, '<div class="footnote">', '<div class="footnote" id="subNote">', 'footnote')
head = rep(head, '<div class="s">إنجليزي · الصف الثاني</div>',
           '<div class="s"><span id="subWho">بكالوريا</span> · الصف الثاني</div>', 'home who')
head = rep(head, '<div class="s">امتحن نفسك · إنجليزي</div>',
           '<div class="s">امتحن نفسك · <span id="certWhoSub">بكالوريا</span></div>', 'cert who')
head = rep(head, '<button class="iconbtn" id="histBtn" title="سجل النتائج">☰</button>',
           '<button class="iconbtn" id="subsBtn" title="تغيير المادة">⇄</button>\n    <button class="iconbtn" id="histBtn" title="سجل النتائج">☰</button>', 'subs btn')

EXTRA_CSS = '''<style>
.subgrid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:6px}
@media(max-width:400px){.subgrid{grid-template-columns:1fr}}
.subcard{display:flex;flex-direction:column;gap:5px;background:rgba(255,255,255,.045);border:1px solid rgba(232,200,122,.26);border-radius:14px;padding:13px 14px;cursor:pointer;transition:transform .12s,border-color .12s}
.subcard:active{transform:scale(.985);border-color:#e8c87a}
.subcard b{font-size:15px;font-weight:700}
.subcard span{font-size:11.5px;color:#a3a196;line-height:1.6}
.subcard i{font-style:normal;font-size:12px;color:#e8c87a;font-weight:700}
</style>
</head>'''
head = rep(head, '</head>', EXTRA_CSS, 'css')

SUBJECTS_MARKUP = '''<!-- ============ subjects ============ -->
<section id="subjects" class="screen">
  <div class="topbar"><div class="in">
    <div class="avatar" id="subAv">م</div>
    <div class="who"><div class="n" id="subName">—</div><div class="s">اختر المادة</div></div>
  </div></div>
  <div class="wrap"><div class="card pad">
    <h2 style="margin:0 0 6px">اختر المادة</h2>
    <p style="margin:0 0 14px;color:#a3a196;font-size:13px;line-height:1.8">عشرة تطبيقات في تطبيق واحد. كل مادة ليها دروسها وبنك أسئلتها وامتحاناتها وشهادتها.</p>
    <div class="subgrid" id="subGrid"></div>
  </div></div>
</section>

<!-- ============ home ============ -->'''
head = rep(head, '<!-- ============ home ============ -->', SUBJECTS_MARKUP, 'subjects screen')

# ---------------- tail ----------------
tail = base_tail

tail = rep(tail, "const BANK=(window.BANK||[]).filter(q=>q.type==='mcq'&&q.options&&q.options.length===4);\nconst UNITS=[];",
           """const BANK_ALL=(window.BANK||[]).filter(q=>q.type==='mcq'&&q.options&&q.options.length===4);
const SUBMETA=window.SUBMETA||[];
const SUBLABEL={};SUBMETA.forEach(s=>SUBLABEL[s.key]=s.label);
let ACTIVE=null;
let BANK=[],UNITS=[],LESSONS=[],ALL=[];
function buildBank(sub){
BANK=BANK_ALL.filter(q=>q.subject===sub);
UNITS.length=0;""", 'bank head')

tail = rep(tail, """UNITS.forEach(u=>u.lessons.forEach(l=>{l.key='L'+UNITS.indexOf(u)+'-'+u.lessons.indexOf(l);}));
const LESSONS=[];UNITS.forEach(u=>u.lessons.forEach(l=>LESSONS.push(l)));
const ALL=BANK;""",
           """UNITS.forEach(u=>u.lessons.forEach(l=>{l.key='L'+UNITS.indexOf(u)+'-'+u.lessons.indexOf(l);}));
LESSONS.length=0;UNITS.forEach(u=>u.lessons.forEach(l=>LESSONS.push(l)));
ALL=BANK;
}""", 'bank tail')

tail = rep(tail, "function load(){S.name=LS.get('imt_name','');S.attempts=LS.get('imt_att',[]);}\nfunction save(){LS.set('imt_name',S.name);LS.set('imt_att',S.attempts);}",
           """function load(){S.name=LS.get('imt_name','');S.attempts=ACTIVE?LS.get('imt_att_'+ACTIVE,[]):[];}
function save(){LS.set('imt_name',S.name);if(ACTIVE)LS.set('imt_att_'+ACTIVE,S.attempts);}""", 'state')

tail = rep(tail, """    S.name=v;save();renderHome();go('home');""",
           """    S.name=v;save();renderSubjects();go('subjects');""", 'start flow')

tail = rep(tail, "g.fillText('إنجليزي · البكالوريا المصرية · الصف الثاني الثانوي',cx,306);",
           "g.fillText((SUBLABEL[ACTIVE]||'')+' · البكالوريا المصرية · الصف الثاني الثانوي',cx,306);", 'cert label')

SUBJECT_JS = '''
/* ================= subject picker ================= */
function renderSubjects(){
  const g=$('#subGrid');if(!g)return;
  $('#subName').textContent=S.name||'طالب';
  $('#subAv').textContent=(S.name||'ط').trim().charAt(0);
  g.innerHTML='';
  SUBMETA.forEach(meta=>{
    const n=BANK_ALL.filter(q=>q.subject===meta.key).length;
    const done=LS.get('imt_att_'+meta.key,[]);
    const best=done.length?Math.max(...done.map(pctOf)):null;
    const d=document.createElement('div');
    d.className='subcard';
    d.innerHTML='<b>'+meta.label+'</b><span>'+ar(meta.lessons)+' درسًا · '+ar(n)+' سؤالًا</span>'+
      '<i>'+(best!==null?ar(best)+'٪ أفضل نتيجة':'ابدأ')+'</i>';
    d.onclick=()=>pickSubject(meta.key);
    g.appendChild(d);
  });
}
function pickSubject(key){
  ACTIVE=key;buildBank(key);load();
  const label=SUBLABEL[key]||'';
  const meta=SUBMETA.find(s=>s.key===key)||{};
  $('#subTag').textContent=label;
  $('#subWho').textContent=label;
  $('#certWhoSub').textContent=label;
  if($('#subNote')&&meta.note)$('#subNote').textContent=meta.note+' — يعمل بدون إنترنت، وكل شيء محفوظ على جهازك.';
  renderHome();go('home');
}
$('#subsBtn').onclick=()=>{renderSubjects();go('subjects');};

'''
_i = tail.rfind('</script>')
assert _i > 0
tail = tail[:_i] + SUBJECT_JS + tail[_i:]

# ---------------- merge banks ----------------
merged = []
counts = {}
for key, label, note in SUBS:
    _, bank, _ = split_page('/downloads/fix/%s/index.html' % key)
    counts[key] = len(bank)
    for q in bank:
        q2 = dict(q)
        q2['subject'] = key
        merged.append(q2)

meta = []
for key, label, note in SUBS:
    _, bank, _ = split_page('/downloads/fix/%s/index.html' % key)
    lessons = len({q['lesson'] for q in bank})
    meta.append({'key': key, 'label': label, 'note': note, 'lessons': lessons, 'questions': len(bank)})

out = head + 'window.SUBMETA=' + json.dumps(meta, ensure_ascii=False) + ';\nwindow.BANK=' + \
      json.dumps(merged, ensure_ascii=False) + ';' + tail
path = '/downloads/merged/index.html'
os.makedirs('/downloads/merged', exist_ok=True)
open(path, 'w', encoding='utf-8').write(out)
print('subjects', len(SUBS), 'questions', len(merged), 'bytes', len(out.encode()),
      'sha', hashlib.sha256(out.encode()).hexdigest()[:16])
for m in meta:
    print('%-8s %-12s lessons=%-3d questions=%d' % (m['key'], m['label'], m['lessons'], m['questions']))

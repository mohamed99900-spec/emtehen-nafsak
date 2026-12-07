# -*- coding: utf-8 -*-
"""Lesson screen: pick how many questions a lesson exam takes (10 / 25 / 50), and it stays."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_examsize'

FUNCS_OLD = "function openLesson(key){"
FUNCS_NEW = r"""/* ================= exam size ================= */
/* How many questions a lesson exam takes: 10, 25 or 50, and the choice is kept. */
const EXAM_SIZES=[10,25,50];
function examSize(){const v=LS.get('imt_examn',25);return EXAM_SIZES.indexOf(v)>=0?v:25;}
function examSizeBar(key){
  const grid=$('#exams');if(!grid)return;
  let bar=$('#exSize');
  if(!bar){
    bar=document.createElement('div');bar.id='exSize';
    bar.style.cssText='display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 10px';
    grid.parentNode.insertBefore(bar,grid);
  }
  bar.innerHTML='<span style="font-size:12px;color:#a3a196;unicode-bidi:plaintext">عدد أسئلة الامتحان:</span>';
  const cur=examSize();
  EXAM_SIZES.forEach(sz=>{
    const b=document.createElement('button');b.type='button';b.textContent=ar(sz);
    const on=sz===cur;
    b.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid '+(on?'transparent':'rgba(232,200,122,.2)')+';'+(on?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
    b.onclick=()=>{LS.set('imt_examn',sz);openLesson(key);};
    bar.appendChild(b);
  });
}
function openLesson(key){"""

SUB_HEAD_OLD = "  const n=l.pool.length;\n  $('#lsInfo').textContent="
SUB_HEAD_NEW = "  const n=l.pool.length;\n  const per=Math.min(examSize(),n);\n  $('#lsInfo').textContent="
SUB_PER_OLD = "  const per=Math.min(25,n);"
SUB_PER_NEW = "  examSizeBar(key);"
SUB_TEXT_OLD = "كل امتحان يأخذ ٢٥ سؤالًا من البنك"
SUB_TEXT_NEW = "كل امتحان يأخذ ${ar(per)} سؤالًا من البنك"
HINT_OLD = "٢٥ سؤال اختيار من متعدد في كل امتحان"
HINT_NEW = "اختار عدد أسئلة الامتحان من الشرائط"

LESSON_OLD = """  const n=l.pool.length;
  $('#lsInfo').textContent=`بنك الدرس ${ar(n)} سؤالًا اختيار من متعدد، أسئلتها مكتوبة على مفردات المنهج وقواعده ونصوصه. كل امتحان يأخذ ٢٥ سؤالًا من البنك بترتيب مختلف.`;
  const grid=$('#exams');grid.innerHTML='';
  const per=Math.min(25,n);"""
LESSON_NEW = """  const n=l.pool.length;
  const per=Math.min(examSize(),n);
  $('#lsInfo').textContent=`بنك الدرس ${ar(n)} سؤالًا اختيار من متعدد، أسئلتها مكتوبة على مفردات المنهج وقواعده ونصوصه. كل امتحان يأخذ ${ar(per)} سؤالًا من البنك بترتيب مختلف.`;
  const grid=$('#exams');grid.innerHTML='';
  examSizeBar(key);"""

START_OLD = "  let n=key==='final'?Math.min(80,pool.length):key==='quick'?Math.min(10,pool.length):Math.min(25,pool.length);"
START_NEW = "  let n=key==='final'?Math.min(80,pool.length):key==='quick'?Math.min(10,pool.length):key.startsWith('practice:')?Math.min(25,pool.length):Math.min(examSize(),pool.length);"


def _prep(path, label, anchors, marker):
    s = open(path, encoding='utf-8').read()
    if marker in s:
        print('%-18s already has it' % label)
        return None
    counts = [s.count(a) for a in anchors]
    if counts != [1] * len(anchors):
        print('%-18s ANCHORS %s' % (label, counts))
        return None
    b = os.path.join(BAK, label)
    if not os.path.exists(b):
        shutil.copy(path, b)
    return s


def patch_merged_code(path, label):
    anchors = [FUNCS_OLD, LESSON_OLD, START_OLD]
    s = _prep(path, label, anchors, 'examSizeBar')
    if s is None:
        return
    s = (s.replace(FUNCS_OLD, FUNCS_NEW, 1).replace(LESSON_OLD, LESSON_NEW, 1)
          .replace(START_OLD, START_NEW, 1))
    open(path, 'w', encoding='utf-8').write(s)
    print('%-18s patched' % label)


def patch_subject(path, label):
    anchors = [FUNCS_OLD, SUB_HEAD_OLD, SUB_PER_OLD, SUB_TEXT_OLD, START_OLD]
    s = _prep(path, label, anchors, 'examSizeBar')
    if s is None:
        return
    s = (s.replace(FUNCS_OLD, FUNCS_NEW, 1).replace(SUB_HEAD_OLD, SUB_HEAD_NEW, 1)
          .replace(SUB_PER_OLD, SUB_PER_NEW, 1).replace(SUB_TEXT_OLD, SUB_TEXT_NEW, 1)
          .replace(START_OLD, START_NEW, 1))
    open(path, 'w', encoding='utf-8').write(s)
    print('%-18s patched' % label)


def patch_hint(path, label):
    s = _prep(path, label, [HINT_OLD], 'الشرائط')
    if s is None:
        return
    open(path, 'w', encoding='utf-8').write(s.replace(HINT_OLD, HINT_NEW, 1))
    print('%-18s patched' % label)


TILE_OLD = "${ar(per)} سؤالًا${b!==null?' · أعد المحاولة':' · ابدأ'}"
TILE_NEW = "${cntPhrase(per,'سؤال واحد','سؤالين','أسئلة','سؤالًا')}${b!==null?' · أعد المحاولة':' · ابدأ'}"
INFO_OLD = "كل امتحان يأخذ ${ar(per)} سؤالًا من البنك"
INFO_NEW = "كل امتحان يأخذ ${cntPhrase(per,'سؤالًا واحدًا','سؤالين','أسئلة','سؤالًا')} من البنك"


def patch_counts(path, label):
    s = _prep(path, label, [TILE_OLD, INFO_OLD], 'cntPhrase(per')
    if s is None:
        return
    s = s.replace(TILE_OLD, TILE_NEW, 1).replace(INFO_OLD, INFO_NEW, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('%-18s counts patched' % label)


os.makedirs(BAK, exist_ok=True)
patch_merged_code('/downloads/merged/src/app.js', 'merged-app.js')
patch_hint('/downloads/merged/src/index.template.html', 'merged-template.html')
patch_counts('/downloads/merged/src/app.js', 'merged-app.js')
for sub in SUBS:
    patch_subject('/downloads/fix/%s/index.html' % sub, sub + '.html')
    patch_hint('/downloads/fix/%s/index.html' % sub, sub + '.html')
    patch_counts('/downloads/fix/%s/index.html' % sub, sub + '.html')

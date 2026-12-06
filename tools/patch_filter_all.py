# -*- coding: utf-8 -*-
"""Add lesson filter chips (الكل / محتاجة مراجعة / لسه مبدأتهاش / خلصتها) above the unit list."""
import os, shutil

SUBS = ['english','math','psych','ar','phys','chem','pr','ac','bm','hist']
BAK = '/downloads/fix/_pre_filter'
START = "  const wrap=$('#units');wrap.innerHTML='';"
END = "  renderPlan();"

NEW = """  const wrap=$('#units');wrap.innerHTML='';
  // filter chips: all / needs review / not started / done
  const fkey=LS.get('imt_lsf','all');
  const bestOfLesson=l=>{const pre='lesson:'+l.key+':';const rows=S.attempts.filter(a=>String(a.key||'').indexOf(pre)===0);return rows.length?Math.max(...rows.map(pctOf)):null;};
  const matchF=l=>{const b=bestOfLesson(l);return fkey==='all'||(fkey==='weak'&&b!==null&&b<70)||(fkey==='new'&&b===null)||(fkey==='done'&&b!==null&&b>=70);};
  const fcount={all:LESSONS.length,weak:0,new:0,done:0};
  LESSONS.forEach(l=>{const b=bestOfLesson(l);if(b===null)fcount.new++;else if(b<70)fcount.weak++;else fcount.done++;});
  let fbar=$('#lsFilter');
  if(!fbar){fbar=document.createElement('div');fbar.id='lsFilter';wrap.parentNode.insertBefore(fbar,wrap);}
  fbar.style.cssText='display:flex;gap:8px;flex-wrap:wrap;margin:0 0 10px';
  fbar.innerHTML='';
  [['all','كل الدروس',fcount.all],['weak','محتاجة مراجعة',fcount.weak],['new','لسه مبدأتهاش',fcount.new],['done','خلصتها ٧٠٪+',fcount.done]].forEach(function(c){
    const k=c[0],b=document.createElement('button');
    b.type='button';
    b.textContent=c[1]+' ('+ar(c[2])+')';
    b.style.cssText='padding:7px 12px;border-radius:999px;font-size:12.5px;cursor:pointer;font-family:inherit;border:1px solid '+(k===fkey?'transparent':'rgba(232,200,122,.2)')+';'+(k===fkey?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
    b.onclick=()=>{LS.set('imt_lsf',k);renderHome();};
    fbar.appendChild(b);
  });
  let firstUnit=true;
  UNITS.forEach((u,ui)=>{
    const vis=u.lessons.filter(matchF);
    if(!vis.length)return;
    const div=document.createElement('div');
    div.className='card unit'+(firstUnit?' open':'');
    firstUnit=false;
    const q=vis.reduce((a,l)=>a+l.pool.length,0);
    div.innerHTML=`<div class="head"><div class="dot"></div><div class="t"><h3>${u.title}</h3><p>${ar(vis.length)} دروس · ${ar(q)} سؤالًا في البنك</p></div><div class="chev">▾</div></div><div class="lessons"></div>`;
    div.querySelector('.head').onclick=()=>div.classList.toggle('open');
    const box=div.querySelector('.lessons');
    vis.forEach(l=>{
      const doneN=l.pool.length?S.attempts.filter(a=>a.scope===l.key).length:0;
      const bestL=bestOf('lesson:'+l.key);
      const row=document.createElement('div');
      row.className='lesson';
      row.innerHTML=`<div class="dot"></div><div class="lt"><div class="a">${l.title}</div><div class="b">${ar(l.pool.length)} سؤالًا · ${ar(doneN)} محاولة</div></div>
        <div class="badge ${bestL!==null?'done':''}">${bestL!==null?ar(bestL)+'٪':'جديد'}</div>`;
      row.onclick=()=>openLesson(l.key);
      box.appendChild(row);
    });
    wrap.appendChild(div);
  });
  if(!wrap.children.length){wrap.innerHTML='<div class="card pad"><p style="margin:0;color:#a3a196;font-size:13px;line-height:1.8">مفيش دروس في الفلتر ده — جرّب «كل الدروس».</p></div>';}
"""

targets = [('/downloads/merged/src/app.js','merged-app.js')] + \
          [('/downloads/fix/%s/index.html'%s, s+'.html') for s in SUBS]
os.makedirs(BAK, exist_ok=True)
for p,label in targets:
    s = open(p,encoding='utf-8').read()
    if 'lsFilter' in s:
        print('%-14s already has it'%label); continue
    i = s.find(START)
    j = s.find(END, i) if i>=0 else -1
    if i<0 or j<0:
        print('%-14s ANCHOR missing (%d,%d)'%(label,i,j)); continue
    b = os.path.join(BAK,label)
    if not os.path.exists(b): shutil.copy(p,b)
    s = s[:i] + NEW + s[j:]
    open(p,'w',encoding='utf-8').write(s)
    print('%-14s patched %d bytes'%(label,len(s.encode())))

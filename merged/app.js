/* ================= core ================= */
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const AR='٠١٢٣٤٥٦٧٨٩';
const ar=n=>String(n).replace(/[0-9]/g,d=>AR[+d]);
const ARDATE=d=>{const x=new Date(d);return `${ar(x.getDate())} ${['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'][x.getMonth()]} ${ar(x.getFullYear())}`;};
const KEY=(a,b)=>a+'|'+b;
const LS={
  get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return MEM[k]!==undefined?MEM[k]:d;}},
  set(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){MEM[k]=v;}}
};
const MEM={};
/* ================= anonymous usage log ================= */
/* One row per app per device per day in the shared baklog D1 database. The raw id
   lives in a cookie on mofarag.workers.dev (same cookie the study app uses), so every
   app under that domain sees one id and a person counts once; only the first 12 hex of
   sha256("dev|"+id) ever leaves the device. No names, no emails, no IPs. */
const LOG_COOKIE='mofarag_uid', LOG_SALT='dev|', LOG_DAY='imt_log_day';
function logCookie(name){
  const all=String(document.cookie||'').split(';');
  for(let i=0;i<all.length;i++){
    const s=all[i].replace(/^\s+/,'');
    if(s.indexOf(name+'=')===0)return decodeURIComponent(s.slice(name.length+1));
  }
  return '';
}
function logRawId(){
  const had=logCookie(LOG_COOKIE);
  if(had)return had;
  const id=(window.crypto&&crypto.randomUUID)?crypto.randomUUID():('d'+Date.now().toString(36)+Math.random().toString(36).slice(2,10));
  const host=location.hostname||'';
  const dom=/(^|\.)mofarag\.workers\.dev$/.test(host)?'; Domain=mofarag.workers.dev':'';
  document.cookie=LOG_COOKIE+'='+encodeURIComponent(id)+'; Path=/; Max-Age=63072000; SameSite=Lax'+dom;
  return id;
}
function logDayKey(){return new Date().toISOString().slice(0,10);}
function logVisit(){
  try{
    if(!/^https?:/.test(location.protocol))return;   /* the APK opens the file directly — nothing to send */
    if(!(window.crypto&&crypto.subtle&&window.TextEncoder))return;
    const day=logDayKey();
    if(LS.get(LOG_DAY,'')===day)return;
    const raw=logRawId();
    if(!raw)return;
    LS.set(LOG_DAY,day);
    crypto.subtle.digest('SHA-256',new TextEncoder().encode(LOG_SALT+raw)).then(buf=>{
      const b=new Uint8Array(buf),h=[];
      for(let i=0;i<6;i++)h.push(('0'+b[i].toString(16)).slice(-2));
      return fetch('/api/log',{method:'POST',headers:{'content-type':'application/json'},
        body:JSON.stringify({device:h.join(''),day:day}),keepalive:true});
    }).catch(()=>{});
  }catch(e){}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',logVisit);else logVisit();

/* ================= bank ================= */
const BANK_ALL=(window.BANK||[]).filter(q=>q.type==='mcq'&&q.options&&q.options.length===4);
const SUBMETA=window.SUBMETA||[];
const SUBLABEL={};SUBMETA.forEach(s=>SUBLABEL[s.key]=s.label);
let ACTIVE=null;
let BANK=[],UNITS=[],LESSONS=[],ALL=[];
function buildBank(sub){
BANK=BANK_ALL.filter(q=>q.subject===sub);
UNITS.length=0;
BANK.forEach(q=>{
  let u=UNITS.find(x=>x.title===q.unit);
  if(!u){u={title:q.unit,lessons:[]};UNITS.push(u);}
  let l=u.lessons.find(x=>x.title===q.lesson);
  if(!l){l={title:q.lesson,unit:u.title,pool:[]};u.lessons.push(l);}
  l.pool.push(q);
});
UNITS.forEach(u=>u.lessons.forEach(l=>{l.key='L'+UNITS.indexOf(u)+'-'+u.lessons.indexOf(l);}));
LESSONS.length=0;UNITS.forEach(u=>u.lessons.forEach(l=>LESSONS.push(l)));
ALL=BANK;
}

/* ================= state ================= */
let S={name:'',attempts:[],cur:null};
function load(){S.name=LS.get('imt_name','');S.attempts=ACTIVE?LS.get('imt_att_'+ACTIVE,[]):[];}
function save(){LS.set('imt_name',S.name);if(ACTIVE)LS.set('imt_att_'+ACTIVE,S.attempts);}
/* ================= mistakes notebook ================= */
/* Every wrong answer goes into a per-subject notebook (qid -> weight). Answer the
   same question right and it drops out, so the list shrinks as the student improves. */
function mistAll(){return ACTIVE?LS.get('imt_mist_'+ACTIVE,{}):{};}
function mistSave(m){if(ACTIVE)LS.set('imt_mist_'+ACTIVE,m);}
function mistPool(){const m=mistAll();return BANK_ALL.filter(q=>q.subject===ACTIVE&&m[q.id]>0);}
/* when each mistake entered the notebook: the only way «older than» can be honest */
/* the notebook as a CSV a teacher can open: lesson, question, right answer, misses, date */
function mistCsvText(){
  const m=mistAll(),ts=mistTsAll(),pad=n=>String(n).padStart(2,'0'),sub=subLabelNow();
  const out=[['المادة','الدرس','السؤال','الإجابة الصحيحة','عدد الغلطات','أول ما دخل الدفتر'].map(csvCell).join(',')];
  mistPool().filter(q=>!mistLF||q.lesson===mistLF).forEach(q=>{
    let when='';
    if(ts[q.id]>0){const d=new Date(ts[q.id]);when=d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());}
    out.push([sub,q.lesson,String(q.stem||''),String((q.options||[])[q.answer]||''),m[q.id]||0,when].map(csvCell).join(','));
  });
  return '\ufeff'+out.join('\r\n')+'\r\n';
}
function mistTsAll(){return ACTIVE?LS.get('imt_mists_'+ACTIVE,{}):{};}
function mistTsSave(t){if(ACTIVE)LS.set('imt_mists_'+ACTIVE,t);}
function mistTsMark(id){if(!id)return;const t=mistTsAll();if(!(t[id]>0)){t[id]=Date.now();mistTsSave(t);}}
function mistTsDrop(id){const t=mistTsAll();if(t[id]){delete t[id];mistTsSave(t);}}
function mistOldestDays(){
  const m=mistAll(),t=mistTsAll();
  const ids=Object.keys(m).filter(id=>m[id]>0&&t[id]>0);
  if(!ids.length)return null;
  const days=Math.floor((Date.now()-Math.min.apply(null,ids.map(id=>t[id])))/86400000);
  return days>=1?days:null;
}
function mistAgeLine(){
  const d=mistOldestDays();
  if(d===null)return '';
  return '<p style="margin:0 14px 10px;font-size:11.5px;color:#e8c87a;unicode-bidi:plaintext">أقدم غلطة لسه في الدفتر: من '+cntPhrase(d,'يوم واحد','يومين','أيام','يوم')+'</p>';
}
/* how many units the notebook's questions really sit in, from the notebook itself */
function mistUnitLine(){
  const pool=mistPool();
  if(!pool.length)return '';
  const n=UNITS.filter(u=>u.lessons.some(l=>pool.some(q=>q.lesson===l.title))).length;
  if(!n)return '';
  return '<p style="margin:0 14px 10px;font-size:11.5px;color:#a3a196;unicode-bidi:plaintext">أخطاء في <b style="color:#e8c87a">'+cntPhrase(n,'وحدة واحدة','وحدتين','وحدات','وحدة')+'</b></p>';
}
/* questions still in the notebook that have been sitting there for more than two weeks */
function oldMistPool(){
  const m=mistAll(),ts=mistTsAll(),cut=Date.now()-14*86400000;
  return BANK_ALL.filter(q=>q.subject===ACTIVE&&m[q.id]>0&&ts[q.id]>0&&ts[q.id]<cut);
}
/* questions that went into the notebook today, from real entry timestamps only */
function todayMistPool(){
  const m=mistAll(),ts=mistTsAll(),d=new Date();
  d.setHours(0,0,0,0);
  const start=d.getTime();
  return (typeof BANK_ALL!=='undefined'?BANK_ALL.filter(q=>q.subject===ACTIVE):BANK).filter(q=>m[q.id]>0&&ts[q.id]>=start);
}
function mistUpdate(qs,ans){
  const m=mistAll();
  qs.forEach((q,i)=>{
    const ok=ans[i]===q.answer, cur=m[q.id]||0;
    if(!ok){m[q.id]=Math.min(3,cur+1);mistTsMark(q.id);}
    else if(cur>0){if(cur<=1){delete m[q.id];mistTsDrop(q.id);}else m[q.id]=cur-1;}
  });
  mistSave(m);
}

/* ================= the questions you keep getting wrong ================= */
/* Only real notebook entries whose counter reached 2 or more: missed more than
   once. Nothing here is invented, and the section stays hidden when there is none. */
function hardMistPool(){
  const m=mistAll();
  const src=(typeof BANK_ALL!=='undefined')?BANK_ALL.filter(q=>q.subject===ACTIVE):BANK;
  return src.filter(q=>(m[q.id]||0)>=2).sort((a,b)=>(m[b.id]||0)-(m[a.id]||0));
}
function hardMistList(host){
  const m=mistAll();
  const src=(typeof BANK_ALL!=='undefined')?BANK_ALL.filter(q=>q.subject===ACTIVE):BANK;
  const hard=src.filter(q=>(m[q.id]||0)>=2).sort((a,b)=>(m[b.id]||0)-(m[a.id]||0)).slice(0,3);
  if(!hard.length)return;
  const card=host.querySelector('.card');if(!card)return;
  const box=document.createElement('div');
  box.id='hardMist';
  box.style.cssText='padding:0 14px 10px;display:flex;flex-direction:column;gap:6px';
  const head=document.createElement('div');
  head.style.cssText='font-size:11.5px;color:#a3a196;margin:0 0 1px;unicode-bidi:plaintext';
  head.textContent='أصعب أسئلتك — اللي غلطتها أكتر من مرة:';
  box.appendChild(head);
  hard.forEach(q=>{
    const row=document.createElement('div');
    row.style.cssText='font-size:12.5px;line-height:1.75;color:#e8e3d6';
    const t=String(q.stem||'');
    const ql=document.createElement('div');
    ql.style.cssText='unicode-bidi:plaintext';
    ql.textContent=t.slice(0,90)+(t.length>90?'…':'');
    const cl=document.createElement('div');
    cl.style.cssText='font-size:11.5px;color:#c9a227;unicode-bidi:plaintext';
    cl.textContent='غلطتها '+cntPhrase(m[q.id],'مرة واحدة','مرتين','مرات','مرة');
    row.appendChild(ql);row.appendChild(cl);
    box.appendChild(row);
  });
  const b=document.createElement('button');
  b.type='button';b.id='hardCards';
  b.style.cssText='align-self:flex-start;margin-top:2px;padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8';
  b.textContent='بطاقات أصعب الأسئلة';
  b.onclick=(ev)=>{ev.stopPropagation();openCards(hard);};
  box.appendChild(b);
  const e=document.createElement('button');
  e.type='button';e.id='hardExam';
  e.style.cssText='align-self:flex-start;margin-top:2px;padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8';
  e.textContent='امتحان أصعب أسئلتك';
  e.onclick=(ev)=>{ev.stopPropagation();startExam('hardmist');};
  box.appendChild(e);
  const hp=document.createElement('button');
  hp.type='button';hp.id='hardPrint';
  hp.style.cssText='align-self:flex-start;margin-top:2px;padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8';
  hp.textContent='اطبع بطاقات أصعب الأسئلة ('+ar(hardMistPool().length)+')';
  hp.onclick=(ev)=>{
    ev.stopPropagation();
    if(printHardCards())return;
    const t0=hp.textContent;hp.textContent='مفيش بطاقات تطبع';
    setTimeout(()=>{hp.textContent=t0;},2200);
  };
  box.appendChild(hp);
  card.appendChild(box);
}
/* ================= mistake flashcards ================= */
/* A card drill over the real mistakes notebook: the question first, tap to see
   the right answer, then say whether you knew it. "فهمتها" takes one mistake off
   the notebook, exactly like answering that question right in an exam. */
let FCDECK=[],FCI=0,FCREV=false;
function fcClose(){const ov=$('#fcOv');if(ov)ov.remove();renderHome();}
function fcRender(){
  const body=$('#fcBody'),cnt=$('#fcCount'),bar=$('#fcBar');
  if(!body)return;
  const letters=['أ','ب','ج','د'];
  if(!FCDECK.length){
    body.innerHTML='<p style="margin:0;font-size:13.5px;color:#a3a196;line-height:1.9;text-align:center">مفيش أسئلة في دفتر الأخطاء دلوقتي.<br>اعمل امتحان، وأي سؤال تغلط فيه هتلاقيه هنا كبطاقة.</p>';
    if(cnt)cnt.textContent='';
    if(bar)bar.style.display='none';
    return;
  }
  if(FCI>=FCDECK.length){
    body.innerHTML='<p style="margin:0;font-size:14px;color:#7ee0a8;line-height:1.9;text-align:center">خلصت البطاقات ✓<br>'+
      cntPhrase(FCDECK.length,'بطاقة واحدة','بطاقتين','بطاقات','بطاقة')+' راجعتهم.</p>';
    if(cnt)cnt.textContent='';
    if(bar)bar.style.display='none';
    return;
  }
  const q=FCDECK[FCI];
  if(cnt)cnt.textContent=ar(FCI+1)+' من '+ar(FCDECK.length);
  if(bar)bar.style.display='flex';
  let html='<div style="font-size:11.5px;color:#a3a196;margin:0 0 6px;unicode-bidi:plaintext">'+(q.section||'')+'</div>'+
    '<div style="font-size:15px;line-height:1.95;unicode-bidi:plaintext">'+q.stem+'</div>';
  if(FCREV){
    html+='<div style="margin-top:12px;font-size:13.5px;line-height:1.9;color:#7ee0a8;unicode-bidi:plaintext">الإجابة الصحيحة: '+letters[q.answer]+' — '+q.options[q.answer]+'</div>';
  }else{
    html+='<p style="margin:12px 0 0;font-size:12.5px;color:#a3a196">دوس على البطاقة عشان تشوف الإجابة.</p>';
  }
  body.innerHTML=html;
  const k=$('#fcKnew'),g=$('#fcAgain');
  if(k)k.style.display=FCREV?'':'none';
  if(g)g.style.display=FCREV?'':'none';
}
function fcNext(knew){
  const q=FCDECK[FCI];
  if(knew&&q){
    const m=mistAll();
    if(m[q.id]){if(m[q.id]<=1)delete m[q.id];else m[q.id]=m[q.id]-1;mistSave(m);}
  }
  FCI++;FCREV=false;fcRender();
}
function openCards(deck){
  FCDECK=(deck&&deck.length?deck:mistPool().filter(q=>!mistLF||q.lesson===mistLF)).slice().sort(()=>Math.random()-0.5).slice(0,30);
  FCI=0;FCREV=false;
  let ov=$('#fcOv');
  if(!ov){
    ov=document.createElement('div');ov.id='fcOv';
    ov.style.cssText='position:fixed;inset:0;z-index:140;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(9,8,5,.92)';
    ov.innerHTML='<div class="card pad" style="max-width:420px;width:100%">'+
      '<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin:0 0 12px">'+
        '<h3 style="margin:0;font-size:16px">بطاقات الأخطاء</h3>'+
        '<span id="fcCount" style="font-size:12px;color:#a3a196;flex:none"></span></div>'+
      '<div id="fcBody" style="min-height:160px;cursor:pointer;display:flex;flex-direction:column;justify-content:center"></div>'+
      '<div id="fcBar" style="display:flex;gap:8px;margin-top:16px">'+
        '<button class="btn" id="fcKnew" type="button" style="flex:1">فهمتها</button>'+
        '<button class="btn ghost" id="fcAgain" type="button" style="flex:1">لسه محتاج أراجعها</button></div>'+
      '<button class="btn ghost" id="fcCloseBtn" type="button" style="width:100%;margin-top:9px">قفل</button></div>';
    document.body.appendChild(ov);
    $('#fcBody').onclick=()=>{if(!FCREV&&FCI<FCDECK.length){FCREV=true;fcRender();}};
    $('#fcKnew').onclick=(ev)=>{ev.stopPropagation();fcNext(true);};
    $('#fcAgain').onclick=(ev)=>{ev.stopPropagation();fcNext(false);};
    $('#fcCloseBtn').onclick=()=>fcClose();
  }
  fcRender();
}
/* ================= resume an open exam ================= */
/* The exam in progress is saved after every answer, so closing the page (or the
   app) never loses it: the home screen offers to continue with the time left. */
function liveStoreKey(){return 'imt_live_'+(ACTIVE||'');}
function saveLive(){
  if(!E||E.review||E.practice||E.done||!E.qs||!E.qs.length)return;
  try{LS.set(liveStoreKey(),{key:E.key,scope:E.scope,title:E.title,ids:E.qs.map(q=>q.id),
    ans:E.ans.slice(),flags:(E.flags||[]).slice(),i:E.i,left:E.left,started:E.started,paused:!!E.paused,ts:Date.now()});}catch(e){}
}
function clearLive(){try{LS.set(liveStoreKey(),null);}catch(e){}}
function findQ(id){return BANK_ALL.find(q=>q.id===id)||ALL.find(q=>q.id===id);}
function loadLive(){
  const d=LS.get(liveStoreKey(),null);
  if(!d||!d.ids||!d.ids.length)return null;
  const qs=d.ids.map(findQ).filter(Boolean);
  if(qs.length!==d.ids.length)return null;
  const spent=d.paused?0:Math.max(0,Math.round((Date.now()-d.ts)/1000));
  return {d,qs,left:Math.max(0,(d.left||0)-spent)};
}
function resumeExam(){
  const L=loadLive();if(!L)return;
  const d=L.d,qs=L.qs;
  E={key:d.key,title:d.title,qs,ans:d.ans.slice(),i:Math.min(d.i||0,qs.length-1),review:false,
     secs:Math.round(qs.length*72),left:L.left,started:d.started,scope:d.scope||'',paused:!!d.paused,
     flags:(d.flags&&d.flags.length===qs.length)?d.flags.slice():new Array(qs.length).fill(false)};
  clearInterval(TICK);TICK=setInterval(tick,1000);
  $('#qType').textContent='اختيار من متعدد';
  renderQ();go('exam');updateTimer();saveLive();pauseSync();
  if(L.left<=0){clearInterval(TICK);submit(true);}
}

/* ================= text size ================= */
/* The button in the home topbar scales the whole page and the choice is kept. */
const FS=[1,1.12,1.25,1.4];
function fsIdx(){return Math.min(FS.length-1,Math.max(0,LS.get('imt_fs',0)));}
function applyFS(){
  const i=fsIdx();
  document.documentElement.style.zoom=String(FS[i]);
  const b=$('#fsBtn');
  if(b){b.textContent='Aa';b.title='حجم الخط '+ar(Math.round(FS[i]*100))+'٪';b.dataset.fs=ar(i);}
}
function cycleFS(){LS.set('imt_fs',(fsIdx()+1)%FS.length);applyFS();}

/* ================= today's plan ================= */
/* The three lessons worth starting with: weakest tried lessons first, then untouched ones. */
function bestLesson(l){
  const pre='lesson:'+l.key+':';
  const rows=S.attempts.filter(a=>String(a.key||'').indexOf(pre)===0);
  return rows.length?Math.max(...rows.map(pctOf)):null;
}
function planItems(){
  const rows=LESSONS.map(l=>({l,best:bestLesson(l)}));
  const weak=rows.filter(r=>r.best!==null&&r.best<70).sort((a,b)=>a.best-b.best);
  const fresh=rows.filter(r=>r.best===null);
  let out=weak.concat(fresh).slice(0,3);
  const tp=todayPlanLesson();
  if(tp){
    out=out.filter(r=>r.l.key!==tp.l.key);
    const row=rows.find(r=>r.l.key===tp.l.key);
    if(row)out.unshift(row);
    out=out.slice(0,3);
  }
  return out;
}
/* the lesson that collected the most mistakes today, from real entry timestamps only */
function todayPlanLesson(){
  const pool=todayMistPool();
  if(!pool.length)return null;
  const by={};
  pool.forEach(q=>{by[q.lesson]=(by[q.lesson]||0)+1;});
  let title=null,bestN=0;
  Object.keys(by).forEach(k=>{if(by[k]>bestN){title=k;bestN=by[k];}});
  const l=LESSONS.find(x=>x.title===title);
  return l?{l:l,n:bestN}:null;
}
function renderPlan(){
  const pc=$('#planCard');
  if(!pc)return;
  const items=planItems();
  if(!items.length){pc.innerHTML='';return;}
  pc.innerHTML='<div class="card unit open"><div class="head"><div class="dot"></div><div class="t"><h3>خطة النهاردة</h3><p>'+ar(items.length)+' دروس ابدأ بيهم</p></div></div><div class="lessons" style="display:block"></div></div>';
  const box=pc.querySelector('.lessons');
  const tp=todayPlanLesson();
  items.forEach(r=>{
    const tried=r.best!==null;
    const why=(tp&&tp.l.key===r.l.key)?cntPhrase(tp.n,'غلطة واحدة','غلطتين','غلطات','غلطة')+' النهاردة في الدرس ده':'';
    const sub=[why,tried?'أفضل نتيجة '+ar(r.best)+'٪ · ذاكرها تاني':'لسه مبدأتهاش'].filter(Boolean).join(' · ');
    const row=document.createElement('div');
    row.className='lesson';
    row.innerHTML='<div class="dot"></div><div class="lt"><div class="a">'+r.l.title+'</div><div class="b">'+sub+'</div></div><div class="badge '+(tried?'':'')+'">'+(tried?'ذاكر':'ابدأ')+'</div>';
    row.onclick=()=>openLesson(r.l.key);
    box.appendChild(row);
  });
}

/* ================= quick challenge ================= */
/* Ten questions from the whole subject, new ones every time, six minutes. */
function renderQuick(){
  const qc=$('#quickCard');
  if(!qc)return;
  const qb=bestOf('quick');
  const n=Math.min(10,ALL.length);
  if(!n){qc.innerHTML='';return;}
  qc.innerHTML='<div class="card unit open"><div class="head" id="quickGo"><div class="dot"></div><div class="t"><h3>تحدي سريع</h3><p>'+ar(n)+' أسئلة من المنهج كله في ٦ دقايق'+(qb!==null?' · أفضل نتيجة '+ar(qb)+'٪':'')+'</p></div><div class="badge '+(qb!==null?'done':'')+'">'+(qb!==null?ar(qb)+'٪':'يلا بينا')+'</div></div></div>';
  $('#quickGo').onclick=()=>startExam('quick');
}

/* ================= backup (export / import) ================= */
/* Everything is stored on the device only, so the student can export it to a file
   before reinstalling the app or changing phones, then import it back. */
function bkDump(){
  const out={app:'emtehen',v:1,at:new Date().toISOString(),data:{}};
  try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k&&k.indexOf('imt_')===0)out.data[k]=localStorage.getItem(k);}}catch(e){}
  return out;
}
function bkExport(){
  const d=bkDump();
  const blob=new Blob([JSON.stringify(d)],{type:'application/json'});
  const url=URL.createObjectURL(blob);
  const a=document.createElement('a');
  a.href=url;a.download='emtehen-backup-'+new Date().toISOString().slice(0,10)+'.json';
  document.body.appendChild(a);a.click();
  try{LS.set('imt_bklast',Date.now());}catch(e){}
  setTimeout(function(){URL.revokeObjectURL(url);a.remove();},2000);
}
function bkApply(o){
  const d=o&&o.data?o.data:null;
  if(!d||typeof d!=='object'){alert('الملف مش نسخة احتياطية من التطبيق.');return false;}
  const keys=Object.keys(d).filter(function(k){return k.indexOf('imt_')===0;});
  if(!keys.length){alert('مفيش بيانات في النسخة دي.');return false;}
  if(!confirm('هيتم استبدال بياناتك الحالية ببيانات النسخة ('+ar(keys.length)+' عنصر). نكمل؟'))return false;
  try{keys.forEach(function(k){localStorage.setItem(k,String(d[k]));});}catch(e){alert('مش قادر أكتب البيانات على الجهاز.');return false;}
  location.reload();
  return true;
}
function bkImportFile(f){
  const r=new FileReader();
  r.onload=function(){
    let o=null;
    try{o=JSON.parse(String(r.result));}catch(e){alert('الملف مش مقروء — اختار ملف النسخة الاحتياطية اللي طلعته من التطبيق.');return;}
    bkApply(o);
  };
  r.readAsText(f);
}
function renderBackup(){
  const bc=$('#backupCard');if(!bc)return;
  const n=Object.keys(bkDump().data).length;
  bc.innerHTML='<div class="card pad"><h3 style="margin:0 0 6px">النسخة الاحتياطية</h3><p style="margin:0 0 12px;color:#a3a196;font-size:13px;line-height:1.8">'+(n?ar(n)+' عنصر محفوظ على الجهاز':'مفيش بيانات محفوظة لسه')+' · صدّر بياناتك قبل ما تشيل التطبيق أو تغيّر الموبايل، واستوردها بعد التثبيت.</p><div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn sm" id="bkOut">صدّر بياناتي</button><button class="btn sm ghost" id="bkIn">استورد من ملف</button><button class="btn sm ghost" id="bkPasteBtn">الصق كود النسخة</button></div><div id="bkPaste" style="display:none;margin-top:10px"><textarea id="bkText" dir="ltr" placeholder="الصق كود النسخة هنا" style="width:100%;min-height:86px;border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.03);color:var(--cream);padding:10px;font-size:12px"></textarea><button class="btn sm" id="bkApplyBtn" style="margin-top:8px">استورد الكود</button></div><input type="file" id="bkFile" accept=".json,application/json" style="display:none"></div>';
  /* nudge a backup when there is real work to lose and it has been a while */
  (function(){
    const n=(S.attempts||[]).length;
    if(n<5)return;
    const last=+LS.get('imt_bklast',0)||0;
    if(last&&(Date.now()-last)<14*86400000)return;
    const card=bc.querySelector('.card');if(!card)return;
    const p=document.createElement('p');
    p.id='bkRemind';
    p.style.cssText='margin:10px 0 0;font-size:12.5px;line-height:1.8;color:#e8c87a;unicode-bidi:plaintext';
    p.textContent=last?('آخر نسخة احتياطية كانت من '+cntPhrase(Math.floor((Date.now()-last)/86400000),'يوم واحد','يومين','أيام','يوم')+' — خد نسخة دلوقتي.'):'ماخدتش نسخة احتياطية قبل كده — خد نسخة دلوقتي.';
    card.appendChild(p);
  })();
  $('#bkOut').onclick=bkExport;
  $('#bkIn').onclick=function(){$('#bkFile').click();};
  $('#bkPasteBtn').onclick=function(){const p=$('#bkPaste');p.style.display=(p.style.display==='none'||!p.style.display)?'':'none';};
  $('#bkFile').onchange=function(e){const f=e.target.files&&e.target.files[0];if(f)bkImportFile(f);e.target.value='';};
  $('#bkApplyBtn').onclick=function(){
    const t=($('#bkText').value||'').trim();
    if(!t){alert('الصق كود النسخة الأول.');return;}
    let o=null;
    try{o=JSON.parse(t);}catch(e){alert('الكود مش مقروء — اتأكد إنك لصقت النسخة كلها.');return;}
    bkApply(o);
  };
}

/* ================= search ================= */
/* Type a word and jump to the lesson that question lives in. */
function normAr(t){return String(t||'').replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim().toLowerCase();}
function initSearch(){
  const inp=$('#qSearch'), box=$('#qResults');
  if(!inp||!box)return;
  inp.addEventListener('input',()=>{
    const t=normAr(inp.value);
    if(t.length<2){box.innerHTML='';return;}
    const words=t.split(' ').filter(Boolean);
    const hits=BANK.filter(q=>{
      const hay=normAr(q.stem+' '+q.options.join(' '));
      return words.every(w=>hay.indexOf(w)>=0);
    }).slice(0,20);
    box.innerHTML='';
    if(!hits.length){box.innerHTML='<div class="qempty">مفيش سؤال فيه الكلمة دي</div>';return;}
    hits.forEach(q=>{
      const l=LESSONS.find(x=>x.title===q.lesson&&x.unit===q.unit)||LESSONS.find(x=>x.title===q.lesson);
      const d=document.createElement('div');
      d.className='qrow';
      d.innerHTML='<div class="qs">'+q.stem+'</div><div class="qm">'+q.lesson+'</div>';
      d.onclick=()=>{if(l)openLesson(l.key);};
      box.appendChild(d);
    });
  });
}

/* search the whole app at once: every subject's bank, then jump straight to the lesson */
function openFromGlobal(q){
  pickSubject(q.subject);
  const l=LESSONS.find(x=>x.title===q.lesson&&x.unit===q.unit)||LESSONS.find(x=>x.title===q.lesson);
  if(l)openLesson(l.key);
}
function wireGlobalSearch(){
  const inp=$('#gSearch'),box=$('#gResults');
  if(!inp||!box||inp._wired)return;
  inp._wired=true;
  inp.addEventListener('input',()=>{
    const t=normAr(inp.value);
    if(t.length<2){box.innerHTML='';return;}
    const words=t.split(' ').filter(Boolean);
    const hits=BANK_ALL.filter(q=>{
      const hay=normAr(q.stem+' '+q.options.join(' '));
      return words.every(w=>hay.indexOf(w)>=0);
    }).slice(0,20);
    box.innerHTML='';
    if(!hits.length){box.innerHTML='<div class="qempty">مفيش سؤال فيه الكلمة دي في أي مادة</div>';return;}
    hits.forEach(q=>{
      const d=document.createElement('div');
      d.className='qrow';
      d.innerHTML='<div class="qs">'+q.stem+'</div><div class="qm">'+(SUBLABEL[q.subject]||'')+' · '+q.lesson+'</div>';
      d.onclick=()=>openFromGlobal(q);
      box.appendChild(d);
    });
  });
}

function go(id){$$('.screen').forEach(s=>s.classList.remove('on'));const el=$('#'+id);el.classList.add('on');window.scrollTo(0,0);document.body.dataset.scr=id;if(id==='home'){try{renderLast();}catch(e){}try{renderLastExam();}catch(e){}}}

/* seeded shuffle */
function rnd(seed){let x=Math.sin(seed*9301+49297)*233280;return x-Math.floor(x);}
function seeded(arr,seed){const a=arr.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd(seed+i*7.13)*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}

/* ================= welcome ================= */
function initWelcome(){
  const inp=$('#nameIn');
  inp.value=S.name||'';
  $('#startBtn').onclick=()=>{
    const v=inp.value.trim();
    if(v.length<2){inp.focus();inp.style.borderColor='#ff6f6f';return;}
    S.name=v;save();renderSubjects();go('subjects');
  };
  inp.addEventListener('keydown',e=>{if(e.key==='Enter')$('#startBtn').click();});
}

/* ================= home ================= */
/* One source of truth: a percentage is always derived from the attempt's own
   score and total, never read from a stored copy, so they can never disagree. */
function pctOf(r){
  const t=+((r&&r.total)||0), sc=+((r&&r.score)||0);
  if(!(t>0))return 0;
  return Math.max(0,Math.min(100,Math.round(sc/t*100)));
}
function bestOf(key){const a=S.attempts.filter(x=>x.key===key);return a.length?Math.max(...a.map(pctOf)):null;}
/* ================= last seven days ================= */
/* A small home card: how much the student actually studied this week. */
/* how many days in a row the student has taken at least one exam */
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
/* this week against the week before it: only when both weeks have real attempts */
function weekCompareData(){
  const now=Date.now(),W=7*24*3600*1000;
  const cur=(S.attempts||[]).filter(a=>a&&a.date&&a.date>=now-W&&a.total>0);
  const prev=(S.attempts||[]).filter(a=>a&&a.date&&a.date>=now-2*W&&a.date<now-W&&a.total>0);
  if(!cur.length||!prev.length)return null;
  const avg=rows=>Math.round(rows.reduce((s,a)=>s+pctOf(a),0)/rows.length);
  const c=avg(cur),p=avg(prev);
  return {cur:cur,prev:prev,c:c,p:p,d:c-p};
}
function weekCompareWords(d){
  return d>=3?'أحسن من اللي فات بـ '+ar(d)+'٪':(d<=-3?'أقل من اللي فات بـ '+ar(-d)+'٪':'زي اللي فات بالظبط');
}
function weekCompareCounts(dat){
  const one='امتحان واحد',two='امتحانين',few='امتحانات',many='امتحان';
  return cntPhrase(dat.cur.length,one,two,few,many)+' مقابل '+cntPhrase(dat.prev.length,one,two,few,many);
}
function weekCompare(){
  const dat=weekCompareData();if(!dat)return '';
  const col=dat.d>0?'#7ee0a8':(dat.d<0?'#ff9a9a':'#e8c87a');
  return '<p style="margin:9px 0 0;padding-top:9px;border-top:1px solid rgba(232,200,122,.14);font-size:12px;color:#a3a196;unicode-bidi:plaintext">الأسبوع ده <b style="color:'+col+'">'+weekCompareWords(dat.d)+'</b> · '+weekCompareCounts(dat)+'</p>';
}
/* the same summary as plain text, for the share sheet or the clipboard */
function weekSummaryText(){
  const now=Date.now(),W=7*24*3600*1000;
  const cur=(S.attempts||[]).filter(a=>a&&a.date&&a.date>=now-W&&a.total>0);
  if(!cur.length)return '';
  const w=weekStats();
  const lines=['امتحن نفسك — '+shareWho(),'ملخص آخر ٧ أيام'];
  lines.push('امتحانات: '+ar(w.n)+' · متوسط '+ar(w.avg)+'٪');
  lines.push('ذاكرت '+ar(w.days)+' من ٧ أيام');
  const st=streakDays();
  if(st>0)lines.push(streakText(st));
  const dat=weekCompareData();
  if(dat)lines.push('الأسبوع ده '+weekCompareWords(dat.d)+' · '+weekCompareCounts(dat));
  const kp=weekKindsParts();
  if(kp.length)lines.push('أنواع الأسبوع: '+kp.join(' · '));
  if(/^https?:/.test(location.protocol))lines.push(location.origin);
  return lines.join('\n');
}
function weekShare(){
  const now=Date.now(),W=7*24*3600*1000;
  if(!(S.attempts||[]).some(a=>a&&a.date&&a.date>=now-W&&a.total>0))return '';
  return '<button type="button" id="weekShareBtn" style="display:block;width:100%;box-sizing:border-box;margin:10px 0 0;padding:9px 12px;border-radius:12px;font-family:inherit;font-size:12.5px;cursor:pointer;text-align:center;border:1px solid rgba(232,200,122,.28);background:rgba(232,200,122,.08);color:#f5f1e6;unicode-bidi:plaintext">شارك ملخص الأسبوع</button>'+weekPrint();
}
/* print the last seven days as a paper sheet: the headline numbers, then the week's exams */
function printWeek(){
  const now=Date.now(),W=7*24*3600*1000;
  const rows=(S.attempts||[]).filter(a=>a&&a.date&&a.date>=now-W&&a.total>0);
  if(!rows.length)return false;
  const avg=Math.round(rows.reduce((s,a)=>s+pctOf(a),0)/rows.length);
  const dayKeys={};
  rows.forEach(a=>{const d=new Date(a.date);dayKeys[d.getFullYear()+'-'+d.getMonth()+'-'+d.getDate()]=1;});
  const days=Object.keys(dayKeys).length;
  const sheet=printSheetNode();
  sheet.textContent='';
  const h=document.createElement('h1');h.textContent='ملخص آخر ٧ أيام';sheet.appendChild(h);
  const meta=document.createElement('p');meta.className='meta';
  meta.textContent=(S.name||'الطالب').trim()+' · '+subLabelNow()+' · '+ARDATE(now);
  sheet.appendChild(meta);
  const facts=[
    ['عدد الامتحانات',cntPhrase(rows.length,'امتحان واحد','امتحانين','امتحانات','امتحان')],
    ['متوسط النتيجة',ar(avg)+'٪'],
    ['أيام المذاكرة',ar(days)+' من ٧']
  ];
  const st=streakDays();
  if(st>0)facts.push(['سلسلة المذاكرة',cntPhrase(st,'يوم واحد','يومين','أيام','يوم')+' ورا بعض']);
  const dat=weekCompareData();
  if(dat)facts.push(['مقارنة بالأسبوع اللي فات',weekCompareWords(dat.d)+' · '+weekCompareCounts(dat)]);
  const kp=weekKindsParts();
  if(kp.length)facts.push(['أنواع الأسبوع',kp.join(' · ')]);
  const ft=document.createElement('table');
  const fb=document.createElement('tbody');
  facts.forEach(f=>{
    const tr=document.createElement('tr');
    const c1=document.createElement('td');c1.textContent=f[0];c1.style.fontWeight='700';c1.style.width='45%';
    const c2=document.createElement('td');c2.dir='auto';c2.style.unicodeBidi='isolate';c2.textContent=f[1];
    tr.appendChild(c1);tr.appendChild(c2);fb.appendChild(tr);
  });
  ft.appendChild(fb);sheet.appendChild(ft);
  const cap=document.createElement('p');cap.className='meta';cap.style.marginTop='14px';cap.textContent='امتحانات الأسبوع';
  sheet.appendChild(cap);
  const tbl=document.createElement('table');
  const thead=document.createElement('thead'),hr=document.createElement('tr');
  ['التاريخ','الامتحان','الدرجة','النسبة'].forEach(t=>{const th=document.createElement('th');th.textContent=t;hr.appendChild(th);});
  thead.appendChild(hr);tbl.appendChild(thead);
  const tb=document.createElement('tbody');
  rows.slice().sort((a,b)=>b.date-a.date).forEach(r=>{
    const tr=document.createElement('tr');
    [ARDATE(r.date),String(r.title||''),ar(r.score)+' من '+ar(r.total),ar(pctOf(r))+'٪'].forEach(v=>{
      const td=document.createElement('td');td.dir='auto';td.style.unicodeBidi='isolate';td.textContent=v;tr.appendChild(td);
    });
    tb.appendChild(tr);
  });
  tbl.appendChild(tb);sheet.appendChild(tbl);
  window.print();
  return true;
}
/* the paper button that sits under «شارك ملخص الأسبوع» */
function weekPrint(){
  return '<button type="button" id="weekPrintBtn" style="display:block;width:100%;box-sizing:border-box;margin:8px 0 0;padding:9px 12px;border-radius:12px;font-family:inherit;font-size:12.5px;cursor:pointer;text-align:center;border:1px solid rgba(232,200,122,.28);background:rgba(232,200,122,.08);color:#f5f1e6;unicode-bidi:plaintext">اطبع ملخص الأسبوع</button>';
}
function wireWeekShare(){
  const wpb=$('#weekPrintBtn');
  if(wpb)wpb.onclick=()=>{
    if(printWeek())return;
    const t0=wpb.textContent;wpb.textContent='مفيش حاجة تطبع';
    setTimeout(()=>{wpb.textContent=t0;},2200);
  };

  const b=$('#weekShareBtn');if(!b)return;
  b.onclick=()=>{
    const txt=weekSummaryText();if(!txt)return;
    const flash=m=>{if(!b._t0)b._t0=b.textContent;b.textContent=m;clearTimeout(b._t);b._t=setTimeout(()=>{b.textContent=b._t0;},2400);};
    const manual=()=>{
      try{
        const ta=document.createElement('textarea');ta.value=txt;ta.style.cssText='position:fixed;left:-9999px;top:0';
        document.body.appendChild(ta);ta.focus();ta.select();document.execCommand('copy');document.body.removeChild(ta);
        flash('اتنسخ ✓');
      }catch(e){flash('النسخ مش متاح هنا');}
    };
    const copy=()=>{
      try{
        if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(()=>flash('اتنسخ ✓'),manual);return;}
      }catch(e){}
      manual();
    };
    try{if(navigator.share){navigator.share({text:txt}).catch(e=>{if(e&&e.name==='AbortError')return;copy();});return;}}catch(e){}
    copy();
  };
}
function weekStats(){
  const from=Date.now()-7*24*3600*1000;
  const rows=S.attempts.filter(a=>a&&a.date&&a.date>=from);
  const days={};
  rows.forEach(a=>{const d=new Date(a.date);days[d.getFullYear()+'-'+d.getMonth()+'-'+d.getDate()]=1;});
  const avg=rows.length?Math.round(rows.reduce((s,a)=>s+pctOf(a),0)/rows.length):null;
  return {n:rows.length,avg:avg,days:Object.keys(days).length};
}
function monthStats(){
  const from=Date.now()-30*24*3600*1000;
  const rows=S.attempts.filter(a=>a&&a.date&&a.date>=from);
  const days={};
  rows.forEach(a=>{const d=new Date(a.date);days[d.getFullYear()+'-'+d.getMonth()+'-'+d.getDate()]=1;});
  const avg=rows.length?Math.round(rows.reduce((s,a)=>s+pctOf(a),0)/rows.length):null;
  return {n:rows.length,avg:avg,days:Object.keys(days).length};
}
/* Arabic counts: 1 and 2 have their own words, 3-10 take the plural, 11+ the singular. */
function cntPhrase(n,one,two,few,many){
  if(n===1)return one;
  if(n===2)return two;
  return ar(n)+' '+(n<=10?few:many);
}
function monthLine(){
  const m=monthStats();
  if(!m.n)return '';
  const b=v=>'<b style="color:#e8c87a">'+v+'</b>';
  const exams=cntPhrase(m.n,'امتحان واحد','امتحانين','امتحانات','امتحان');
  const days=cntPhrase(m.days,'يوم واحد','يومين','أيام','يوم');
  return '<p style="margin:9px 0 0;padding-top:9px;border-top:1px solid rgba(232,200,122,.14);font-size:12px;color:#a3a196">'+
    'آخر ٣٠ يوم: '+b(exams)+' · متوسط '+b(ar(m.avg)+'٪')+' · مذاكرة في '+b(days)+'</p>';
}
/* a weekly goal for this subject alone: cover 3, 5 or 10 different lessons in seven days */
const SUB_GOALS=[3,5,10];
function subGoalN(){const v=+LS.get('imt_subgoal',5);return SUB_GOALS.indexOf(v)>=0?v:5;}
function setSubGoal(g){const v=+g;if(SUB_GOALS.indexOf(v)>=0)LS.set('imt_subgoal',v);renderHome();}
function subGoalLine(){
  const goal=subGoalN();
  const from=Date.now()-7*24*3600*1000;
  const seen={};
  S.attempts.forEach(a=>{if(!a||!a.date||a.date<from)return;const k=String(a.key||'');if(k.indexOf('lesson:')!==0)return;const lk=k.split(':')[1];if(lk)seen[lk]=1;});
  const n=Object.keys(seen).length;
  const done=n>=goal;
  const pct=Math.min(100,Math.round(n/goal*100));
  const chips=SUB_GOALS.map(g=>'<button type="button" onclick="setSubGoal('+g+')" style="padding:4px 10px;border-radius:999px;font-size:11.5px;cursor:pointer;font-family:inherit;border:1px solid '+(g===goal?'transparent':'rgba(232,200,122,.2)')+';'+(g===goal?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;')+'">'+ar(g)+'</button>').join('');
  const label=done
    ?'خلص هدف المادة ✓ ('+cntPhrase(n,'درس واحد','درسين','دروس','درس')+' في ٧ أيام)'
    :'هدف المادة: '+ar(n)+' من '+ar(goal)+' دروس الأسبوع ده';
  return '<div style="margin:12px 0 0;padding-top:10px;border-top:1px solid rgba(232,200,122,.14)">'+
    '<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:12px;color:#a3a196;margin-bottom:6px">'+
      '<span style="unicode-bidi:plaintext">'+label+'</span>'+
      '<span style="color:'+(done?'#7ee0a8':'#e8c87a')+';font-weight:700;flex:none">'+ar(pct)+'٪</span>'+
    '</div>'+
    '<div style="display:flex;justify-content:flex-start;direction:rtl;height:7px;border-radius:999px;background:rgba(255,255,255,.07);overflow:hidden">'+
      '<i style="display:block;height:100%;width:'+pct+'%;border-radius:999px;background:linear-gradient(90deg,#c9a227,#f7e7a8)"></i>'+
    '</div>'+
    '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px">'+chips+'</div>'+
  '</div>';
}
/* a simple weekly goal: five exams in seven days, with a progress bar */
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
/* ================= weakest unit ================= */
/* Which unit the student scores lowest in, from their own attempts, one tap to drill it. */
function unitStats(){
  return UNITS.map(u=>{
    const keys=u.lessons.map(l=>l.key);
    let sum=0,n=0;
    S.attempts.forEach(a=>{
      const k=String((a&&a.key)||'');
      let inUnit=false;
      if(k.indexOf('lesson:')===0){inUnit=keys.indexOf(k.split(':')[1])>=0;}
      else if(k==='unit:'+u.title)inUnit=true;
      if(inUnit){sum+=pctOf(a);n++;}
    });
    return {title:u.title,avg:n?Math.round(sum/n):null,n:n};
  });
}
function weakUnits(n){
  return unitStats().filter(u=>u.avg!==null).sort((a,b)=>a.avg-b.avg).slice(0,n);
}
function preFinalPool(){
  const ps=[];
  weakUnits(3).forEach(w=>{const u=UNITS.find(x=>x.title===w.title);
    if(u)u.lessons.forEach(l=>{l.pool.forEach(q=>ps.push(q));});});
  return ps;
}
function preFinalCard(){
  const fc=$('#finalCard');if(!fc)return;
  const tried=unitStats().filter(u=>u.avg!==null).sort((a,b)=>a.avg-b.avg);
  const tot=tried.reduce((s,u)=>s+u.n,0);
  if(tried.length<2||tot<3)return;
  const card=fc.firstElementChild;if(!card)return;
  const top=tried.slice(0,3);
  const cnt=Math.min(20,top.reduce((s,w)=>{const u=UNITS.find(x=>x.title===w.title);
    return s+(u?u.lessons.reduce((t,l)=>t+l.pool.length,0):0);},0));
  const rows=top.map(u=>'<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;direction:rtl;font-size:12.5px;padding:2px 0"><span style="unicode-bidi:plaintext;text-align:right;color:#f5f1e6">'+u.title+'</span><span style="flex:none;font-weight:700;color:#e8c87a">'+ar(u.avg)+'٪</span></div>').join('');
  card.insertAdjacentHTML('beforeend','<div style="padding:0 14px 12px"><p style="margin:0 0 6px;font-size:12px;color:#a3a196">أضعف وحداتك — مراجعة '+ar(cnt)+' سؤال:</p><div style="margin-bottom:10px">'+rows+'</div><button type="button" id="preFinalGo" style="display:block;width:100%;box-sizing:border-box;padding:10px 12px;border-radius:13px;font-family:inherit;font-size:12.5px;cursor:pointer;text-align:right;border:1px solid rgba(232,200,122,.2);background:rgba(255,255,255,.03);color:#f5f1e6">راجعهم الأول</button></div>');
  const b=$('#preFinalGo');
  if(b)b.onclick=(ev)=>{ev.stopPropagation();startExam('prefinal',null,true);};
}
function renderWeakUnit(){
  const host=$('#weakUnit');if(!host)return;
  const tried=unitStats().filter(u=>u.avg!==null).sort((a,b)=>a.avg-b.avg);
  if(tried.length<2){host.innerHTML='';return;}
  const st=tried[0];
  host.innerHTML='<button type="button" id="weakUnitGo" style="display:block;width:100%;box-sizing:border-box;padding:10px 12px;border-radius:13px;font-family:inherit;font-size:12.5px;cursor:pointer;text-align:right;border:1px solid rgba(232,200,122,.2);background:rgba(255,255,255,.03);color:#f5f1e6;unicode-bidi:plaintext">'+
    'أضعف وحدة: <b style="color:#e8c87a">'+st.title+'</b> · متوسط '+ar(st.avg)+'٪ — دوس تذاكرها</button>';
  const b=$('#weakUnitGo');
  if(b)b.onclick=()=>startExam('unit:'+st.title);
}
/* a small daily goal: two exams today, next to the weekly one */
const DAY_GOAL=2;
function dayStats(){
  const now=new Date();
  const start=new Date(now.getFullYear(),now.getMonth(),now.getDate()).getTime();
  return S.attempts.filter(a=>a&&a.date&&a.date>=start).length;
}
function dayGoal(){
  const n=dayStats();
  const done=n>=DAY_GOAL;
  const pct=Math.min(100,Math.round(n/DAY_GOAL*100));
  const label=done
    ? 'خلص هدف النهاردة ✓ ('+cntPhrase(n,'امتحان واحد','امتحانين','امتحانات','امتحان')+')'
    : 'هدف النهاردة: '+ar(n)+' من '+ar(DAY_GOAL)+' امتحانات';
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
/* the time of day you score best in: needs real attempts, never guessed */
const TIME_MIN=5;
/* minutes actually spent today, only from attempts that recorded a duration */
function dayStudy(){
  const now=new Date();
  const start=new Date(now.getFullYear(),now.getMonth(),now.getDate()).getTime();
  let ms=0,n=0;
  (S.attempts||[]).forEach(a=>{if(a&&a.date>=start&&a.ms>0){ms+=a.ms;n++;}});
  if(!n||ms<60000)return '';
  const min=Math.round(ms/60000);
  return '<p style="margin:6px 0 0;font-size:12.5px;color:#a3a196;unicode-bidi:plaintext">مذاكرة النهاردة: <b style="color:#e8c87a">'+
    cntPhrase(min,'دقيقة واحدة','دقيقتين','دقايق','دقيقة')+'</b></p>';
}
function bestTime(){
  const bands=[
    {h:[5,6,7,8],label:'من ٥ لـ ٩ الصبح'},
    {h:[9,10,11,12],label:'من ٩ لـ ١ الضهر'},
    {h:[13,14,15,16],label:'من ١ لـ ٥ بعد الضهر'},
    {h:[17,18,19,20],label:'من ٥ لـ ٩ بالليل'},
    {h:[21,22,23,0,1,2,3,4],label:'بالليل بعد ٩'}
  ];
  const rows=(S.attempts||[]).filter(a=>a&&a.date&&a.total>0);
  if(rows.length<TIME_MIN)return '';
  let best=null;
  bands.forEach(b=>{
    const set=rows.filter(a=>b.h.indexOf(new Date(a.date).getHours())>=0);
    if(!set.length)return;
    const avg=set.reduce((s,a)=>s+(a.score/a.total),0)/set.length*100;
    if(!best||avg>best.avg+0.5||(Math.abs(avg-best.avg)<=0.5&&set.length>best.n))best={label:b.label,avg:avg,n:set.length};
  });
  if(!best)return '';
  return '<p style="margin:8px 0 0;font-size:12.5px;color:#a3a196;unicode-bidi:plaintext">أحسن وقت لمذاكرتك: <b style="color:#e8c87a">'+best.label+'</b> (متوسط '+ar(Math.round(best.avg))+'٪)</p>';
}
/* the mix of exam kinds in the last seven days: real attempts only, nothing guessed.
   One source for the card, the share text and the printed sheet. */
function weekKindsParts(){
  const from=Date.now()-7*24*3600*1000;
  const rows=(S.attempts||[]).filter(a=>a&&a.date&&a.date>=from&&a.total>0);
  if(!rows.length)return [];
  const n=g=>rows.filter(r=>kindGroup(r)===g).length;
  const parts=[];
  const L=n('lesson'),U=n('unit'),F=n('final'),M=n('mist'),Q=n('quick');
  if(L)parts.push(cntPhrase(L,'امتحان درس واحد','امتحانين دروس','امتحانات دروس','امتحان درس'));
  if(U)parts.push(cntPhrase(U,'امتحان وحدة واحد','امتحانين وحدة','امتحانات وحدات','امتحان وحدة'));
  if(F)parts.push(cntPhrase(F,'امتحان شامل واحد','امتحانين شاملين','امتحانات شاملة','امتحان شامل'));
  if(M)parts.push(cntPhrase(M,'امتحان أخطاء واحد','امتحانين أخطاء','امتحانات أخطاء','امتحان أخطاء'));
  if(Q)parts.push(cntPhrase(Q,'تحدي واحد','تحديين','تحديات','تحدي'));
  return parts;
}
function weekKinds(){
  const parts=weekKindsParts();
  if(!parts.length)return '';
  return '<p style="margin:8px 0 0;font-size:12.5px;color:#a3a196;unicode-bidi:plaintext">أنواع الأسبوع: <b style="color:#e8c87a">'+parts.join(' · ')+'</b></p>';
}
/* one question a day: the same question all day, a different one tomorrow */
function dayQKey(){return 'imt_dq_'+((typeof ACTIVE!=='undefined'&&ACTIVE)?ACTIVE:'');}
function dayQPick(){
  const src=(typeof BANK_ALL!=='undefined')?BANK_ALL.filter(q=>q.subject===ACTIVE):BANK;
  if(!src||!src.length)return null;
  const d=new Date();
  const stamp=d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate();
  const sub=((typeof ACTIVE!=='undefined'&&ACTIVE)?ACTIVE:(document.title||''));
  const s=stamp+'|'+sub;
  let h=0;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;
  return {q:src[h%src.length],stamp:stamp};
}
function dayQAnswer(i){
  const pick=dayQPick();if(!pick)return;
  LS.set(dayQKey(),{stamp:pick.stamp,ans:i});
  renderDayQ();
}
function renderDayQ(){
  const pc=$('#planCard');if(!pc||!pc.parentNode)return;
  let host=$('#dayQ');
  if(!host){host=document.createElement('div');host.id='dayQ';}
  if(host.parentNode!==pc.parentNode||host.nextElementSibling!==pc)pc.parentNode.insertBefore(host,pc);
  const pick=dayQPick();
  if(!pick){host.innerHTML='';return;}
  const q=pick.q;
  const saved=LS.get(dayQKey(),null);
  const ans=(saved&&saved.stamp===pick.stamp)?+saved.ans:-1;
  const done=ans>=0;
  const letters=['أ','ب','ج','د'];
  const opts=q.options.map((o,i)=>{
    const right=i===q.answer;
    const bg=done?(right?'rgba(126,224,168,.14)':(i===ans?'rgba(255,90,90,.14)':'rgba(255,255,255,.03)')):'rgba(255,255,255,.03)';
    const bd=done?(right?'rgba(126,224,168,.55)':(i===ans?'rgba(255,120,120,.5)':'rgba(232,200,122,.14)')):'rgba(232,200,122,.18)';
    return '<button type="button" onclick="dayQAnswer('+i+')" '+(done?'disabled ':'')+'style="display:block;width:100%;box-sizing:border-box;text-align:right;margin:0 0 7px;padding:9px 11px;border-radius:12px;font-family:inherit;font-size:12.5px;line-height:1.6;cursor:'+(done?'default':'pointer')+';border:1px solid '+bd+';background:'+bg+';color:#f5f1e6;unicode-bidi:plaintext"><b style="color:#e8c87a">'+letters[i]+'</b> · '+o+'</button>';
  }).join('');
  const head=done
    ?(ans===q.answer?'<p style="margin:8px 0 0;font-size:12.5px;color:#7ee0a8">جاوبت سؤال النهاردة ✓ — إجابتك صح</p>'
                    :'<p style="margin:8px 0 0;font-size:12.5px;color:#ff9a9a">جاوبت سؤال النهاردة — الإجابة الصح: <b style="color:#7ee0a8">'+letters[q.answer]+'</b></p>')
    :'<p style="margin:8px 0 0;font-size:11.5px;color:#a3a196">مابيتحسبش في نتيجتك ولا في المحاولات</p>';
  host.innerHTML='<div class="card pad"><h3 style="margin:0 0 4px">سؤال اليوم</h3>'+
    '<p style="margin:0 0 8px;font-size:11.5px;color:#a3a196;unicode-bidi:plaintext">'+q.lesson+'</p>'+
    '<p style="margin:0 0 10px;font-size:13.5px;line-height:1.7;unicode-bidi:plaintext">'+q.stem+'</p>'+
    opts+head+'</div>';
}
function renderWeek(){
  const pc=$('#planCard');
  if(!pc||!pc.parentNode)return;
  let wc=$('#weekCard');
  if(!wc){wc=document.createElement('div');wc.id='weekCard';pc.parentNode.insertBefore(wc,pc);}
  const w=weekStats();
  if(!w.n){
    wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 6px">آخر ٧ أيام</h3><p style="margin:0;color:#a3a196;font-size:13px;line-height:1.8">لسه مفيش امتحانات في آخر أسبوع — ابدأ بدرس واحد النهاردة.</p>'+dayGoal()+dayStudy()+weekGoal()+subGoalLine()+monthLine()+bestTime()+weekCompare()+weekKinds()+weekShare()+'<div id="weakUnit" style="margin-top:10px"></div></div>';
    wireWeekShare();renderWeakUnit();
    return;
  }
  wc.innerHTML='<div class="card pad"><h3 style="margin:0 0 8px">آخر ٧ أيام</h3><div class="stats">'+
    '<div class="stat"><div class="v">'+ar(w.n)+'</div><div class="k">امتحان</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.avg)+'٪</div><div class="k">متوسط النتيجة</div></div>'+
    '<div class="stat"><div class="v">'+ar(w.days)+' من ٧</div><div class="k">أيام مذاكرة</div></div></div>'+
    '<p style="margin:10px 0 0;font-size:12.5px;color:#e8c87a">'+streakText(streakDays())+'</p>'+dayGoal()+dayStudy()+weekGoal()+subGoalLine()+monthLine()+bestTime()+weekCompare()+weekKinds()+weekShare()+'<div id="weakUnit" style="margin-top:10px"></div></div>';
  wireWeekShare();renderWeakUnit();
}

/* ================= lesson order ================= */
/* Inside a unit, the lessons the student already tried come first, weakest
   average at the top, so the ones that need work are the first thing they see.
   Lessons never tried keep their curriculum order after them. */
function orderLessonsByWeak(list){
  const tried=[],fresh=[];
  list.forEach(l=>{const a=lessonStats(l.key).avg;a===null?fresh.push(l):tried.push({l:l,a:a});});
  tried.sort((x,y)=>x.a-y.a);
  return tried.map(x=>x.l).concat(fresh);
}
function weakNote(list){
  return list.some(l=>lessonStats(l.key).avg!==null)?' · مرتّبة بالأضعف الأول':'';
}
/* ================= last exam review ================= */
/* A home card that reopens the questions of the last exam the student finished,
   with their own answers and the correct ones — the same review screen as the result. */
function lastExamKey(){return 'imt_lastx_'+((typeof ACTIVE!=='undefined'&&ACTIVE)?ACTIVE:'');}
function lastExamSnap(){try{return LS.get(lastExamKey(),null);}catch(e){return null;}}
function openLastExam(){
  const sn=lastExamSnap();
  if(!sn||!sn.ids||!sn.ids.length)return false;
  const qs=sn.ids.map(findQ).filter(Boolean);
  if(qs.length!==sn.ids.length)return false;
  const total=sn.total||qs.length;
  const rec={id:'R'+sn.date,key:sn.key,title:sn.title,scope:sn.scope||'',score:sn.score,total:total,
    pct:Math.round(sn.score/total*100),date:sn.date,serial:sn.serial||''};
  E={key:sn.key,title:sn.title,scope:sn.scope||'',qs:qs,ans:(sn.ans||[]).slice(),i:0,review:false,
    practice:false,notimer:true,done:true,left:0,secs:0,started:sn.date,
    flags:(sn.flags&&sn.flags.length===qs.length)?sn.flags.slice():new Array(qs.length).fill(false)};
  clearInterval(TICK);
  E.result=rec;
  renderResult(rec,false);
  go('result');
  return true;
}
function renderLastExam(){
  const lc=$('#lastExamCard');if(!lc)return;
  const sn=lastExamSnap();
  if(!sn||!sn.ids||!sn.ids.length||loadLive()){lc.innerHTML='';return;}
  const total=sn.total||sn.ids.length;
  const p=Math.round(sn.score/total*100);
  lc.innerHTML='<div class="card unit open"><div class="head" id="lastExamGo"><div class="dot"></div>'+
    '<div class="t"><h3>راجع آخر امتحان</h3><p>'+sn.title+' · '+ar(sn.score)+' من '+ar(total)+'، '+ARDATE(sn.date)+'</p></div>'+
    '<div class="badge done">'+ar(p)+'٪</div></div></div>';
  const el=$('#lastExamGo');if(el)el.onclick=openLastExam;
}
/* ================= mistakes by lesson ================= */
/* Where the wrong answers come from: the lessons with the most mistakes first,
   each one a tap away from an exam built only from that lesson's mistakes. */
var mistLF='';
function mistByLesson(){
  const out=new Map();
  mistPool().forEach(q=>{out.set(q.lesson,(out.get(q.lesson)||0)+1);});
  return [...out.entries()].sort((a,b)=>b[1]-a[1]);
}
function mistLessonList(host){
  const groups=mistByLesson();
  if(groups.length<2)return;
  const card=host.querySelector('.card');if(!card)return;
  let box=document.getElementById('mistByLesson');
  if(!box){
    box=document.createElement('div');
    box.id='mistByLesson';
    box.style.cssText='padding:0 14px 10px;display:flex;flex-direction:column;gap:6px';
    const clr=card.querySelector('#mistClear');
    const holder=clr?clr.parentNode:null;
    if(holder&&holder.parentNode===card)card.insertBefore(box,holder);else card.appendChild(box);
  }
  mistLessonFill(box,groups);
}
/* the lesson list, with a search box so a big notebook stays findable */
/* the lesson list, with a search box and a sort toggle so a big notebook stays usable */
/* the lesson list: search, sort, and the top 3 with a way to open the whole notebook */
function mistLessonFill(box,groups){
  box.textContent='';
  const fg=mistLF?groups.filter(g=>String(g[0])===mistLF):groups.slice();
  const _hp=document.querySelector('#mistCard .t p');
  if(_hp){const _n=mistPool().filter(q=>!mistLF||q.lesson===mistLF).length;const _mb=bestOf('mistakes');
    _hp.textContent=cntPhrase(_n,'سؤال واحد','سؤالين','أسئلة','سؤالًا')+' غلطت فيه'+(_mb!==null?' · أفضل نتيجة '+ar(_mb)+'٪':'');}
  const _cb=document.getElementById('mistClear');
  if(_cb)_cb.textContent=mistLF?'امسح أخطاء الدرس ده':'امسح دفتر الأخطاء';
  if(groups.length>1){
    const cw=document.createElement('div');
    cw.id='mistChips';cw.style.cssText='display:flex;gap:6px;flex-wrap:wrap;margin:0 0 4px';
    const mk=(label,val)=>{
      const b=document.createElement('button');b.type='button';b.textContent=label;
      const on=(mistLF===val);
      b.style.cssText='padding:6px 11px;border-radius:999px;font-size:11.5px;cursor:pointer;font-family:inherit;unicode-bidi:plaintext;border:1px solid '+(on?'transparent':'rgba(232,200,122,.2)')+';'+(on?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
      b.onclick=(ev)=>{if(ev)ev.stopPropagation();mistLF=val;mistLessonFill(box,groups);};
      return b;
    };
    cw.appendChild(mk('كل الدروس',''));
    const _ord=k=>{const l=LESSONS.find(x=>x.title===k);return l?LESSONS.indexOf(l):999;};
    groups.slice().sort((a,b)=>_ord(String(a[0]))-_ord(String(b[0]))).forEach(g=>{const k=String(g[0]);cw.appendChild(mk(String(lessonLabels([k])[k]||k),k));});
    box.appendChild(cw);
  }
  const q=(window.__mistQ||'').trim().toLowerCase();
  if(!window.__mistSort)window.__mistSort=LS.get('imt_mistsort','count');
  if(!window.__mistAll)window.__mistAll=LS.get('imt_mistall','0');
  const sort=window.__mistSort,expanded=window.__mistAll==='1';
  const head=document.createElement('div');
  head.style.cssText='font-size:11.5px;color:#a3a196;margin:0 0 1px;unicode-bidi:plaintext';
  head.textContent='غلطاتك متجمّعة في '+cntPhrase(fg.length,'درس واحد','درسين','دروس','درس')+':';
  box.appendChild(head);
  const line=document.createElement('div');
  line.style.cssText='display:flex;gap:8px;align-items:center';
  const inp=document.createElement('input');
  inp.type='search';inp.id='mistFind';
  inp.placeholder='دوّر على درس في دفتر الأخطاء';
  inp.value=window.__mistQ||'';
  inp.style.cssText='flex:1;min-width:0;box-sizing:border-box;padding:8px 11px;border-radius:10px;font-family:inherit;font-size:12.5px;border:1px solid rgba(232,200,122,.22);background:rgba(255,255,255,.04);color:#f5f1e6;unicode-bidi:plaintext';
  inp.oninput=()=>{
    window.__mistQ=inp.value;
    mistLessonFill(box,groups);
    const el=document.getElementById('mistFind');
    if(el){el.focus();try{el.setSelectionRange(el.value.length,el.value.length);}catch(e){}}
  };
  const sbtn=document.createElement('button');
  sbtn.type='button';sbtn.id='mistSort';
  sbtn.textContent=sort==='new'?'الأحدث':'الأكتر غلطات';
  sbtn.title='بدّل ترتيب دروس دفتر الأخطاء';
  sbtn.style.cssText='flex:none;padding:8px 10px;border-radius:10px;font-family:inherit;font-size:11.5px;cursor:pointer;border:1px solid rgba(232,200,122,.3);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
  sbtn.onclick=(ev)=>{
    ev.stopPropagation();
    window.__mistSort=(sort==='new')?'count':'new';
    LS.set('imt_mistsort',window.__mistSort);
    mistLessonFill(box,groups);
  };
  line.appendChild(inp);line.appendChild(sbtn);
  box.appendChild(line);
  const ts=mistTsAll(),newest={};
  mistPool().forEach(qq=>{const t=ts[qq.id]||0;if(t>(newest[qq.lesson]||0))newest[qq.lesson]=t;});
  let all=fg.slice();
  if(sort==='new')all.sort((a,b)=>((newest[b[0]]||0)-(newest[a[0]]||0))||(b[1]-a[1]));
  const shown=q?all.filter(g=>String(g[0]).toLowerCase().indexOf(q)>=0):(expanded?all:all.slice(0,3));
  if(!shown.length){
    const none=document.createElement('div');
    none.id='mistNoFind';
    none.style.cssText='font-size:12px;color:#a3a196;padding:2px 2px 4px;unicode-bidi:plaintext';
    none.textContent='مفيش درس بالاسم ده.';
    box.appendChild(none);
    return;
  }
  shown.forEach(g=>{
    const title=g[0],n=g[1];
    const l=LESSONS.find(x=>x.title===title);
    const row=document.createElement('button');
    row.type='button';
    row.style.cssText='display:flex;align-items:center;gap:8px;width:100%;box-sizing:border-box;padding:9px 11px;border-radius:12px;font-family:inherit;font-size:12.5px;cursor:pointer;border:1px solid rgba(232,200,122,.18);background:rgba(255,255,255,.03);color:#f5f1e6;text-align:right';
    row.innerHTML='<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'+title+'</span>'+
      '<span style="flex:none;color:#e8c87a;font-weight:700;unicode-bidi:plaintext">'+cntPhrase(n,'سؤال واحد','سؤالين','أسئلة','سؤالًا')+'</span>';
    row.onclick=(ev)=>{if(ev)ev.stopPropagation();startExam('mistakes:'+(l?l.key:''),l);};
    box.appendChild(row);
  });
  if(!q&&all.length>3){
    const more=document.createElement('button');
    more.type='button';more.id='mistMore';
    more.textContent=expanded?'اقصر القايمة':'شوف كل الدروس ('+ar(all.length)+')';
    more.style.cssText='align-self:flex-start;padding:7px 11px;border-radius:999px;font-family:inherit;font-size:11.5px;cursor:pointer;border:1px solid rgba(232,200,122,.28);background:rgba(232,200,122,.06);color:#f7e7a8;unicode-bidi:plaintext';
    more.onclick=(ev)=>{
      ev.stopPropagation();
      window.__mistAll=expanded?'0':'1';
      LS.set('imt_mistall',window.__mistAll);
      mistLessonFill(box,groups);
    };
    box.appendChild(more);
  }
}
/* ================= retake the last failing exam ================= */
/* The most recent exam under 70% comes back as a card, one tap to try it again. */
function lastFail(){
  const rows=S.attempts.filter(a=>a&&a.key&&pctOf(a)<70&&String(a.key).indexOf('mistakes')!==0);
  if(!rows.length)return null;
  return rows.slice().sort((a,b)=>(b.date||0)-(a.date||0))[0];
}
function retryExam(a){
  const k=String((a&&a.key)||'');
  if(k.indexOf('lesson:')===0){const l=LESSONS.find(x=>x.key===a.scope);startExam(k,l);return true;}
  if(k.indexOf('unit:')===0||k==='final'||k==='quick'){startExam(k);return true;}
  return false;
}
function renderRetry(){
  const rc=$('#retryCard');if(!rc)return;
  const a=lastFail();
  if(!a||loadLive()){rc.innerHTML='';return;}
  const total=a.total||0;
  rc.innerHTML='<div class="card unit open"><div class="head" id="retryGo"><div class="dot"></div>'+
    '<div class="t"><h3>أعد آخر امتحان</h3><p>'+a.title+' · '+ar(a.score)+' من '+ar(total)+'، '+ARDATE(a.date)+'</p></div>'+
    '<div class="badge">أعد</div></div></div>';
  const b=$('#retryGo');
  if(b)b.onclick=()=>{if(!retryExam(a))renderHome();};
}
function renderHome(){
  $('#whoName').textContent=S.name||'طالب';
  $('#av').textContent=(S.name||'ط').trim().charAt(0);
  const done=S.attempts.length, best=done?Math.max(...S.attempts.map(pctOf)):null;
  $('#stExams').textContent=ar(done);
  $('#stBest').textContent=best===null?'—':ar(best)+'٪';
  $('#stCerts').textContent=ar(S.attempts.filter(x=>pctOf(x)>=70).length);
  /* the ring counts lessons you actually finished, not how many exam sizes you tried */
  const seenLessons={};
  S.attempts.forEach(a=>{const k=String((a&&a.key)||'');if(k.indexOf('lesson:')!==0)return;const p=k.slice(7).split(':');if(p.length>1)seenLessons[p[0]]=1;});
  const lessonsDone=Object.keys(seenLessons).length,totL=LESSONS.length||0;
  const pct=totL?Math.min(100,Math.round(lessonsDone/totL*100)):0;
  $('#homePct').textContent=ar(pct)+'٪';
  const c=2*Math.PI*50;
  $('#homeRing').setAttribute('stroke-dasharray',c);
  $('#homeRing').setAttribute('stroke-dashoffset',c*(1-pct/100));
  const lw=(totL>=3&&totL<=10)?'دروس':'درسًا';
  $('#homeSub').textContent=!done?'لم تبدأ أي امتحان بعد':
    (lessonsDone?`خلصت ${ar(lessonsDone)} من ${ar(totL)} ${lw}، وأفضل نتيجة ${ar(best)}٪`:
     `لسه مابدأتش دروس، وأفضل نتيجة ${ar(best)}٪`);
  $('#bankHint').textContent=`بنك الأسئلة: ${ar(BANK.length)} سؤالًا`;
  const wrap=$('#units');wrap.innerHTML='';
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
  [['all','الكل',fcount.all],['weak','مراجعة',fcount.weak],['new','مبدأتهاش',fcount.new],['done','خلصتها',fcount.done]].forEach(function(c){
    const k=c[0],b=document.createElement('button');
    b.type='button';
    b.textContent=c[1]+' ('+ar(c[2])+')';
    b.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid '+(k===fkey?'transparent':'rgba(232,200,122,.2)')+';'+(k===fkey?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
    b.onclick=()=>{LS.set('imt_lsf',k);renderHome();};
    fbar.appendChild(b);
  });
  renderLast();
  let firstUnit=true;
  /* the notebook, once, so every lesson line can show its own count */
  const mp=mistPool();
  UNITS.forEach((u,ui)=>{
    const vis=u.lessons.filter(matchF);
    if(!vis.length)return;
    const div=document.createElement('div');
    div.className='card unit'+(firstUnit?' open':'');
    firstUnit=false;
    const q=vis.reduce((a,l)=>a+l.pool.length,0);
    const us=unitStats().find(x=>x.title===u.title)||{n:0,avg:null};
    const usLine=us.n?'<div style="font-size:11.5px;color:#e8c87a;margin-top:3px;unicode-bidi:plaintext">محاولاتك '+ar(us.n)+' · متوسط '+ar(us.avg)+'٪</div>':'';
    /* how much of this unit is really covered, from real attempts only */
    const uDone=u.lessons.filter(l=>S.attempts.some(a=>String((a&&a.key)||'').indexOf('lesson:'+l.key+':')===0)).length;
    const uTot=u.lessons.length,uAll=uTot>0&&uDone===uTot;
    const uNear=uDone>0&&uTot-uDone===1;
    const uProg=uDone?('<div class="uprog"><div class="fill" style="width:'+Math.round(uDone/uTot*100)+'%"></div></div>'+
      '<div class="upnote">خلصت '+ar(uDone)+' من '+ar(uTot)+' '+((uTot>=3&&uTot<=10)?'دروس':'درسًا')+
      (uNear?' · <b style="color:#e8c87a">فاضل درس واحد وتخلص الوحدة</b>':'')+'</div>'):'';
    div.innerHTML=`<div class="head"><div class="dot"></div><div class="t"><h3>${u.title}${uAll?' <span class="ubadge">خلصت ✓</span>':''}</h3><p>${ar(vis.length)} دروس · ${ar(q)} سؤالًا في البنك${weakNote(vis)}</p>${usLine}${uProg}</div><div class="chev">▾</div></div><div class="lessons"></div>`;
    div.querySelector('.head').onclick=()=>div.classList.toggle('open');
    const um=mp.filter(q=>u.lessons.some(l=>l.title===q.lesson));
    if(um.length){
      const ub=document.createElement('button');
      ub.type='button';ub.className='uerrBtn';
      ub.style.cssText='margin:0 14px 10px;padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8';
      ub.textContent='امتحان أخطاء الوحدة ('+ar(um.length)+')';
      ub.onclick=(ev)=>{ev.stopPropagation();startExam('uerr:'+u.title);};
      div.insertBefore(ub,div.querySelector('.lessons'));
      const up=document.createElement('button');
      up.type='button';up.className='uerrPrint';
      up.style.cssText='margin:0 14px 10px 4px;padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8';
      up.textContent='اطبع بطاقات الوحدة';
      up.onclick=(ev)=>{ev.stopPropagation();printMistCards(um,'بطاقات أخطاء الوحدة',u.title);};
      div.insertBefore(up,div.querySelector('.lessons'));
    }
    const box=div.querySelector('.lessons');
    orderLessonsByWeak(vis).forEach(l=>{
      const doneN=l.pool.length?S.attempts.filter(a=>a.scope===l.key).length:0;
      const mistL=mp.filter(q=>q.lesson===l.title).length;
      const bestL=lessonStats(l.key).best;
      const avgL=lessonStats(l.key).avg;
      const row=document.createElement('div');
      row.className='lesson';
      row.innerHTML=`<div class="dot"></div><div class="lt"><div class="a">${l.title}</div><div class="b">${ar(l.pool.length)} سؤالًا · ${ar(doneN)} محاولة${avgL!==null?' · متوسط '+ar(avgL)+'٪':''}${mistL?' · <b style="color:#e8c87a">'+ar(mistL)+' في دفتر الأخطاء</b>':''}</div></div>
        <div class="badge ${bestL!==null?'done':''}">${bestL!==null?ar(bestL)+'٪':'جديد'}</div>`;
      row.onclick=()=>openLesson(l.key);
      box.appendChild(row);
    });
    wrap.appendChild(div);
  });
  if(!wrap.children.length){wrap.innerHTML='<div class="card pad"><p style="margin:0;color:#a3a196;font-size:13px;line-height:1.8">مفيش دروس في الفلتر ده — جرّب «كل الدروس».</p></div>';}
  renderWeek();
  renderDayQ();
  renderPlan();
  renderQuick();
  renderBackup();
  renderLastExam();
  renderRetry();
  // final exam
  const fc=$('#finalCard');
  const fb=bestOf('final');
  fc.innerHTML=`<div class="card unit open"><div class="head" id="finalGo"><div class="dot"></div>
    <div class="t"><h3>الامتحان الشامل</h3><p>${ar(Math.min(80,ALL.length))} سؤال اختيار من متعدد على المنهج كله</p></div>
    <div class="badge ${fb!==null?'done':''}">${fb!==null?ar(fb)+'٪':'ابدأ'}</div></div></div>`;
  $('#finalGo').onclick=()=>startExam('final');
  preFinalCard();
  // resume an exam that was left open
  const rc=$('#resumeCard');
  if(rc){
    const L=loadLive();
    if(!L){rc.innerHTML='';}
    else{
      const doneN=L.d.ans.filter(a=>a>=0).length;
      const mins=Math.floor(L.left/60);
      rc.innerHTML=`<div class="card unit open"><div class="head" id="resumeGo"><div class="dot"></div>
        <div class="t"><h3>كمّل امتحانك</h3><p>${L.d.title} · ${ar(doneN)} من ${ar(L.qs.length)} مُجاب${L.left>0?' · باقي '+ar(mins)+' دقيقة':' · الوقت خلص'}</p></div>
        <div class="badge">استكمال</div></div></div>`;
      $('#resumeGo').onclick=()=>resumeExam();
    }
  }
  // mistakes notebook card
  const mc=$('#mistCard');
  if(mc){
    const mn=mistPool().filter(q=>!mistLF||q.lesson===mistLF).length, mb=bestOf('mistakes');
    if(!mn){mc.innerHTML='';}
    else{
      mc.innerHTML=`<div class="card unit open"><div class="head" id="mistGo"><div class="dot"></div>
        <div class="t"><h3>أخطائي</h3><p>${cntPhrase(mn,'سؤال واحد','سؤالين','أسئلة','سؤالًا')} غلطت فيه${mb!==null?' · أفضل نتيجة '+ar(mb)+'٪':''}</p></div>
        <div class="badge">${mb!==null?ar(mb)+'٪':'ذاكرها'}</div></div>`+mistAgeLine()+mistUnitLine()+
        `<div style="padding:0 14px 12px;display:flex;gap:8px;flex-wrap:wrap"><button type="button" id="mistCards" style="padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8">بطاقات الأخطاء</button><button type="button" id="mistClear" style="padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(255,120,120,.35);background:rgba(255,90,90,.06);color:#ff9a9a">امسح دفتر الأخطاء</button></div></div>`;
      $('#mistGo').onclick=()=>{
        if(mistLF){const _l=LESSONS.find(x=>x.title===mistLF);if(_l){startExam('mistakes:'+_l.key,_l);return;}}
        startExam('mistakes');
      };
      $('#mistCards').onclick=(ev)=>{ev.stopPropagation();openCards();};
      mistLessonList(mc);
      hardMistList(mc);
  const barM=$('#mistCards')?$('#mistCards').parentNode:null;
  const oldN=oldMistPool().length;
  if(oldN){
    const ob=document.createElement('button');
    ob.type='button';ob.id='mistOld';
    ob.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
    ob.textContent='امتحان الأخطاء القديمة ('+ar(oldN)+')';
    ob.onclick=(ev)=>{ev.stopPropagation();startExam('oldmist');};
    const bar=$('#mistCards')?$('#mistCards').parentNode:null;
    if(bar)bar.appendChild(ob);
    const ob2=document.createElement('button');
    ob2.type='button';ob2.id='mistOldCards';
    ob2.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
    ob2.textContent='بطاقات الأخطاء القديمة';
    ob2.onclick=(ev)=>{ev.stopPropagation();openCards(oldMistPool());};
    if(bar)bar.appendChild(ob2);
  }
      const todayN=todayMistPool().length;
      if(todayN){
        const tbtn=document.createElement('button');
        tbtn.type='button';tbtn.id='mistToday';
        tbtn.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
        tbtn.textContent='امتحان غلطات النهاردة ('+ar(todayN)+')';
        tbtn.onclick=(ev)=>{ev.stopPropagation();startExam('todaymist');};
        if(barM)barM.appendChild(tbtn);
        const tcbtn=document.createElement('button');
        tcbtn.type='button';tcbtn.id='mistTodayCards';
        tcbtn.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
        tcbtn.textContent='بطاقات غلطات النهاردة';
        tcbtn.onclick=(ev)=>{ev.stopPropagation();openCards(todayMistPool());};
        if(barM)barM.appendChild(tcbtn);
        const tpbtn=document.createElement('button');
        tpbtn.type='button';tpbtn.id='mistTodayPrint';
        tpbtn.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
        tpbtn.textContent='اطبع بطاقات النهاردة';
        tpbtn.onclick=(ev)=>{
          ev.stopPropagation();
          if(printTodayCards())return;
          const t0=tpbtn.textContent;tpbtn.textContent='مفيش بطاقات النهاردة';
          setTimeout(()=>{tpbtn.textContent=t0;},2200);
        };
        if(barM)barM.appendChild(tpbtn);
      }
  const ob3=document.createElement('button');
  ob3.type='button';ob3.id='mistCsv';
  ob3.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
  ob3.textContent='تصدير الأخطاء CSV';
  ob3.onclick=(ev)=>{
    ev.stopPropagation();
    const txt=mistCsvText(),t0=ob3.textContent;
    const flash=m=>{ob3.textContent=m;setTimeout(()=>{ob3.textContent=t0;},2200);};
    let ok=false;
    try{
      const blob=new Blob([txt],{type:'text/csv;charset=utf-8'});
      const url=URL.createObjectURL(blob);
      const a=document.createElement('a');
      a.href=url;a.download='emtehen-mistakes-'+new Date().toISOString().slice(0,10)+'.csv';
      document.body.appendChild(a);a.click();
      setTimeout(()=>{URL.revokeObjectURL(url);if(a.parentNode)a.parentNode.removeChild(a);},2000);
      ok=true;
    }catch(e){ok=false;}
    if(ok){flash('اتنزّل ✓');return;}
    try{
      const ta=document.createElement('textarea');ta.value=txt;ta.style.cssText='position:fixed;left:-9999px;top:0';
      document.body.appendChild(ta);ta.focus();ta.select();document.execCommand('copy');document.body.removeChild(ta);
      flash('اتنسخ ✓');
    }catch(e){flash('مش متاح هنا');}
  };
  if(barM)barM.appendChild(ob3);

      const pbtn=document.createElement('button');
      pbtn.type='button';pbtn.id='mistPrint';
      pbtn.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
      pbtn.textContent='اطبع دفتر الأخطاء';
      pbtn.onclick=(ev)=>{
        ev.stopPropagation();
        if(printMistakes())return;
        const t0=pbtn.textContent;pbtn.textContent='مفيش أخطاء تطبع';
        setTimeout(()=>{pbtn.textContent=t0;},2200);
      };
      if(barM)barM.appendChild(pbtn);

      const sbtn=document.createElement('button');
      sbtn.type='button';sbtn.id='mistShare';
      sbtn.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
      sbtn.textContent='شارك دفتر الأخطاء';
      sbtn.onclick=(ev)=>{
        ev.stopPropagation();
        const txt=mistShareText();if(!txt)return;
        const flash=m=>{if(!sbtn._t0)sbtn._t0=sbtn.textContent;sbtn.textContent=m;clearTimeout(sbtn._t);sbtn._t=setTimeout(()=>{sbtn.textContent=sbtn._t0;},2400);};
        const manual=()=>{
          try{
            const ta=document.createElement('textarea');ta.value=txt;ta.style.cssText='position:fixed;left:-9999px;top:0';
            document.body.appendChild(ta);ta.focus();ta.select();document.execCommand('copy');document.body.removeChild(ta);
            flash('اتنسخ ✓');
          }catch(e){flash('النسخ مش متاح هنا');}
        };
        const copy=()=>{
          try{
            if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(()=>flash('اتنسخ ✓'),manual);return;}
          }catch(e){}
          manual();
        };
        try{if(navigator.share){navigator.share({text:txt}).catch(e=>{if(e&&e.name==='AbortError')return;copy();});return;}}catch(e){}
        copy();
      };
      if(barM)barM.appendChild(sbtn);
      /* the three export actions live behind one toggle so the card stays readable */
      const moreBox=document.createElement('div');
      moreBox.id='mistMoreBox';
      moreBox.style.cssText='display:none;gap:8px;flex-wrap:wrap;width:100%';
      [ob3,pbtn,sbtn].forEach(b=>{if(b)moreBox.appendChild(b);});
      const moreBtn=document.createElement('button');
      moreBtn.type='button';moreBtn.id='mistMoreBtn';
      moreBtn.style.cssText='padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.28);background:rgba(232,200,122,.06);color:#f7e7a8;unicode-bidi:plaintext';
      const applyMore=(open)=>{
        moreBox.style.display=open?'flex':'none';
        moreBtn.textContent=open?'أقل ▴':'المزيد ▾';
        try{LS.set('imt_mistmore',open?'1':'0');}catch(e){}
      };
      moreBtn.onclick=(ev)=>{ev.stopPropagation();applyMore(moreBox.style.display!=='flex');};
      if(barM){barM.appendChild(moreBtn);barM.appendChild(moreBox);}
      applyMore(LS.get('imt_mistmore','0')==='1');

      $('#mistClear').onclick=(ev)=>{
        ev.stopPropagation();
        const lab=mistLF?String(lessonLabels([mistLF])[mistLF]||mistLF):'';
        const msg=mistLF
          ?'هتمسح أخطاء درس '+lab+' بس. باقي الدروس هتفضل زي ما هي، والنتايج مش هتتغير. تكمل؟'
          :'هتمسح كل دفتر الأخطاء (كل الدروس). الأسئلة اللي غلطت فيها هتتشال كلها، والنتايج هتفضل زي ما هي. تكمل؟';
        if(!confirm(msg))return;
        if(mistLF){
          const m=mistAll(),ts=mistTsAll();
          mistPool().filter(q=>q.lesson===mistLF).forEach(q=>{delete m[q.id];delete ts[q.id];});
          mistSave(m);mistTsSave(ts);
        }else{mistSave({});mistTsSave({});}
        renderHome();
      };
    }
  }

  // unit exams
  const ue=$('#unitExams');ue.innerHTML='';
  UNITS.forEach(u=>{
    const card=document.createElement('div');
    const ub=bestOf('unit:'+u.title);
    card.className='card unit';
    card.innerHTML=`<div class="head" id="u-${UNITS.indexOf(u)}"><div class="dot"></div><div class="t"><h3>امتحان ${u.title}</h3><p>${ar(Math.min(25,u.lessons.reduce((a,l)=>a+l.pool.length,0)))} سؤالًا</p></div><div class="badge ${ub!==null?'done':''}">${ub!==null?ar(ub)+'٪':'ابدأ'}</div></div>`;
    card.querySelector('.head').onclick=()=>startExam('unit:'+u.title);
    ue.appendChild(card);
  });
}

/* ================= lesson ================= */
let CUR_LESSON=null;
function llKey(){return 'imt_ll_'+ACTIVE;}
/* shortcut to the last lesson the student opened */
function lrmIf(s){s=String(s||'');return /[?\u061f]/.test(s)&&s.slice(-1)!=='\u200e'?s+'\u200e':s;}
function lastLessonKey(){return LS.get(llKey(),'');}
function renderLast(){
  const host=$('#units');
  if(!host)return;
  const key=lastLessonKey();
  const l=key?LESSONS.find(x=>x.key===key):null;
  let card=$('#lastCard');
  if(!l){if(card)card.innerHTML='';return;}
  if(!card){card=document.createElement('div');card.id='lastCard';}
  let anchorEl=host,p=host.previousElementSibling;
  while(p&&!(p.className&&String(p.className).indexOf('sect')===0))p=p.previousElementSibling;
  if(p)anchorEl=p;
  const parent=anchorEl.parentNode;
  if(parent&&(card.parentNode!==parent||card.nextElementSibling!==anchorEl))parent.insertBefore(card,anchorEl);
  const pre='lesson:'+l.key+':';
  const rows=S.attempts.filter(a=>String(a.key||'').indexOf(pre)===0);
  const b=rows.length?Math.max(...rows.map(pctOf)):null;
  card.innerHTML='<div class="card unit open"><div class="head" id="lastGo"><div class="dot"></div>'+
    '<div class="t"><h3>كمّل من آخر درس</h3><p>'+lrmIf(l.unit)+' · '+lrmIf(l.title)+(b!==null?' · أفضل نتيجة '+ar(b)+'٪':'')+'</p></div>'+
    '<div class="badge">افتح</div></div></div>';
  $('#lastGo').onclick=()=>openLesson(l.key);
}
/* ================= per-lesson stats ================= */
/* how many tries the student took in this lesson, the average and the best */
function lessonStats(key){
  const pre='lesson:'+key+':';
  const rows=S.attempts.filter(a=>String(a.key||'').indexOf(pre)===0);
  const avg=rows.length?Math.round(rows.reduce((s,a)=>s+pctOf(a),0)/rows.length):null;
  const best=rows.length?Math.max(...rows.map(pctOf)):null;
  return {n:rows.length,avg:avg,best:best};
}
function renderLessonStats(key){
  const hero=document.querySelector('#lesson .lhero');
  if(!hero||!hero.parentNode)return;
  let el=$('#lsStats');
  if(!el){el=document.createElement('div');el.id='lsStats';el.className='card pad';}
  if(el.parentNode!==hero.parentNode||el.previousElementSibling!==hero)hero.parentNode.insertBefore(el,hero.nextSibling);
  const st=lessonStats(key);
  if(!st.n){
    el.innerHTML='<h3 style="margin:0 0 6px;font-size:14px">إحصاءاتك في الدرس ده</h3>'+
      '<p style="margin:0;color:#a3a196;font-size:12.5px;line-height:1.8">لسه ما امتحنتش الدرس ده — أول امتحان هيبدأ إحصاءاتك هنا.</p>';
    return;
  }
  el.innerHTML='<h3 style="margin:0 0 2px;font-size:14px">إحصاءاتك في الدرس ده</h3>'+
    '<div class="stats">'+
    '<div class="stat"><div class="v">'+ar(st.n)+'</div><div class="k">محاولة</div></div>'+
    '<div class="stat"><div class="v">'+ar(st.avg)+'٪</div><div class="k">متوسط النتيجة</div></div>'+
    '<div class="stat"><div class="v">'+ar(st.best)+'٪</div><div class="k">أفضل نتيجة</div></div></div>';
}
/* ================= exam size ================= */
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
const BRIEFCHIP='padding:4px 9px;border-radius:999px;font-size:11.5px;background:rgba(255,255,255,.04);border:1px solid rgba(232,200,122,.14);color:#cfc9b8;unicode-bidi:plaintext';
function lsBrief(l){
  const info=$('#lsInfo');if(!info||!info.parentNode)return;
  let host=$('#lsBrief');
  if(!host){host=document.createElement('div');host.id='lsBrief';}
  if(host.parentNode!==info.parentNode||host.previousElementSibling!==info)info.parentNode.insertBefore(host,info.nextSibling);
  const n=l.pool.length,m=mistAll();
  const wrong=l.pool.filter(q=>m[q.id]>0).length;
  const st=lessonStats(l.key);
  const rows=['<span style="'+BRIEFCHIP+'">'+ar(n)+' سؤال في بنك الدرس</span>'];
  if(wrong)rows.push('<span style="'+BRIEFCHIP+'">غلطت في '+ar(wrong)+'</span>');
  if(st.avg!==null)rows.push('<span style="'+BRIEFCHIP+'">متوسطك '+ar(st.avg)+'٪</span>');
  let last=null;const pre='lesson:'+l.key+':';
  S.attempts.forEach(a=>{if(a&&a.date&&String(a.key||'').indexOf(pre)===0&&(!last||a.date>last))last=a.date;});
  if(last)rows.push('<span style="'+BRIEFCHIP+'">آخر امتحان '+ARDATE(last).split(' ').slice(0,2).join(' ')+'</span>');
  host.style.cssText='display:flex;gap:6px;flex-wrap:wrap;direction:rtl;justify-content:flex-start;margin:10px 0 0';
  host.innerHTML=rows.join('');
}
/* every notebook question of this lesson, as numbered text with its answer */
function copyLessonMistakes(l,rows){
  const letters=['أ','ب','ج','د'];
  const lines=[];
  const who=[subLabelNow(),String((l&&l.title)||'')].filter(Boolean).join(' · ');
  if(who)lines.push(who);
  lines.push('أخطاء الدرس: '+cntPhrase(rows.length,'سؤال واحد','سؤالين','أسئلة','سؤالًا'));
  rows.forEach((q,i)=>{
    lines.push('');
    lines.push(ar(i+1)+') '+String((q&&q.stem)||'').trim());
    const opts=(q&&q.options)||[];
    opts.forEach((o,oi)=>lines.push('   '+letters[oi]+') '+String(o).trim()));
    const ai=+((q&&q.answer)||0);
    if(opts[ai]!==undefined)lines.push('   الإجابة الصحيحة: '+letters[ai]+') '+String(opts[ai]).trim());
  });
  return lines.join('\n');
}
function openLesson(key){
  const l=LESSONS.find(x=>x.key===key);if(!l)return;
  CUR_LESSON=l;LS.set(llKey(),key);
  $('#lsName').textContent=l.title;
  $('#lsSub').textContent=l.unit;
  $('#lsUnit').textContent=l.unit;
  $('#lsTitle').textContent=l.title;
  const n=l.pool.length;
  const per=Math.min(examSize(),n);
  $('#lsInfo').textContent=`بنك الدرس ${ar(n)} سؤالًا اختيار من متعدد، أسئلتها مكتوبة على مفردات المنهج وقواعده ونصوصه. كل امتحان يأخذ ${cntPhrase(per,'سؤالًا واحدًا','سؤالين','أسئلة','سؤالًا')} من البنك بترتيب مختلف.`;
  const grid=$('#exams');grid.innerHTML='';
  lsBrief(l);
  examSizeBar(key);
  for(let i=1;i<=10;i++){
    const k='lesson:'+key+':'+i;
    const b=bestOf(k);
    const t=document.createElement('div');
    t.className='extile';
    t.innerHTML=`${b!==null?`<div class="sc">${ar(b)}٪</div>`:''}<div class="en">امتحان ${ar(i)}</div><div class="em">${cntPhrase(per,'سؤال واحد','سؤالين','أسئلة','سؤالًا')}${b!==null?' · أعد المحاولة':' · ابدأ'}</div>`;
    t.onclick=()=>startExam(k,l);
    grid.appendChild(t);
  }
  const pt=document.createElement('div');
  pt.className='extile';
  pt.innerHTML='<div class="en">تدريب فوري</div><div class="em">تصحيح على طول، من غير وقت</div>';
  pt.onclick=()=>startExam('practice:'+key,l);
  grid.appendChild(pt);
  /* the whole lesson review as a printed sheet: every bank question with its answer */
  const rp=document.createElement('div');
  rp.className='extile';rp.id='revPrintLesson';
  rp.innerHTML='<div class="en">اطبع مراجعة الدرس</div><div class="em">'+cntPhrase(n,'سؤال واحد','سؤالين','أسئلة','سؤالًا')+' بالإجابات</div>';
  rp.onclick=()=>printMistCards(l.pool.slice(),'مراجعة الدرس',l.title);
  grid.appendChild(rp);
  $('#reviewInfo').textContent=`${ar(n)} سؤالًا مع الإجابة الصحيحة`;
  $('#reviewBtn').onclick=()=>startExam('review:'+key,l,true);
  const mc=$('#mistCopy');
  /* the lesson's own mistakes as a cut-out card sheet, through the shared printer */
  let mp=$('#mistPrintLesson');
  if(!mp&&mc&&mc.parentNode){
    mp=document.createElement('div');
    mp.className='extile';mp.id='mistPrintLesson';
    mp.innerHTML='<div class="en">اطبع بطاقات الدرس</div><div class="em">كروت للقص من أخطاء الدرس</div>';
    mc.parentNode.insertBefore(mp,mc.nextSibling);
  }
  if(mc){
    const ml=mistPool().filter(x=>x.lesson===l.title);
    if(!ml.length){mc.style.display='none';if(mp)mp.style.display='none';}
    else{
      mc.style.display='';
      const mi=$('#mistCopyInfo');
      if(mi)mi.textContent=cntPhrase(ml.length,'سؤال واحد','سؤالين','أسئلة','سؤالًا')+' في دفتر الأخطاء';
      mc.onclick=()=>{
        const en=mc.querySelector('.en');if(!en)return;
        const t0=en.textContent;
        const flash=m=>{en.textContent=m;setTimeout(()=>{if(en)en.textContent=t0;},1800);};
        copyText(copyLessonMistakes(l,ml),()=>flash('اتنسخ ✓'),()=>flash('النسخ مش متاح'));
      };
      if(mp){
        mp.style.display='';
        const em=mp.querySelector('.em');
        if(em)em.textContent=cntPhrase(ml.length,'سؤال واحد','سؤالين','أسئلة','سؤالًا')+' للطباعة';
        mp.onclick=()=>{
          if(printMistCards(ml,'بطاقات أخطاء الدرس',l.title))return;
          const t0=em?em.textContent:'';
          if(em){em.textContent='مفيش أخطاء تطبع';setTimeout(()=>{if(em)em.textContent=t0;},1800);}
        };
      }
    }
  }

  renderLessonStats(key);
  go('lesson');
}

/* ================= exam engine ================= */
let E=null, TICK=null;

function poolFor(key,lesson){
  if(key.startsWith('lesson:')){
    const parts=key.split(':');const idx=+parts[2]||1;
    return seeded(lesson.pool,idx*17+lesson.pool.length);
  }
  if(key.startsWith('unit:')){
    const t=key.slice(5);const u=UNITS.find(x=>x.title===t);
    return seeded(u?u.lessons.flatMap(l=>l.pool):[],7);
  }
  if(key.startsWith('review:')) return lesson.pool.slice();
  if(key.startsWith('ureview:')){const u=UNITS.find(x=>x.title===key.slice(8));
    return u?u.lessons.flatMap(l=>l.pool):[];}
  if(key.startsWith('uerr:')){const t=key.slice(5);const u=UNITS.find(x=>x.title===t);
    const titles=u?u.lessons.map(l=>l.title):[];
    return seeded(mistPool().filter(q=>titles.indexOf(q.lesson)>=0),23);}
  if(key==='oldmist') return seeded(oldMistPool(),29);
  if(key==='todaymist') return seeded(todayMistPool(),31);
  if(key==='mistakes') return seeded(mistPool(),11);
  if(key.startsWith('mistakes:')){const lk=key.slice(9);const l=LESSONS.find(x=>x.key===lk);
    return seeded(mistPool().filter(q=>!l||q.lesson===l.title),11);}
  if(key.startsWith('practice:')) return seeded(lesson?lesson.pool:[],Math.floor(Math.random()*99991));
  if(key==='hardmist') return seeded(hardMistPool(),13);
  if(key==='prefinal') return seeded(preFinalPool(),17);
  if(key==='quick') return seeded(ALL,Math.floor(Math.random()*99991));
  return seeded(ALL,3);
}
function examTitle(key,lesson){
  if(key.startsWith('lesson:')) return lesson.title+' — امتحان '+ar((+key.split(':')[2])||1);
  if(key.startsWith('unit:')) return 'امتحان '+key.slice(5);
  if(key.startsWith('review:')) return 'مراجعة '+lesson.title;
  if(key.startsWith('ureview:')) return 'مراجعة وحدة '+key.slice(8);
  if(key.startsWith('uerr:')) return 'امتحان أخطاء '+key.slice(5);
  if(key==='oldmist') return 'امتحان الأخطاء القديمة';
  if(key==='todaymist') return 'امتحان غلطات النهاردة';
  if(key==='mistakes') return 'امتحان الأخطاء';
  if(key.startsWith('mistakes:')){const l=LESSONS.find(x=>x.key===key.slice(9));return 'امتحان أخطاء '+(l?l.title:'');}
  if(key.startsWith('practice:')) return 'تدريب — '+(lesson?lesson.title:'');
  if(key==='hardmist') return 'امتحان أصعب أسئلتك';
  if(key==='prefinal') return 'مراجعة قبل الامتحان الشامل';
  if(key==='quick') return 'تحدي سريع';
  return 'الامتحان الشامل';
}
function startExam(key,lesson,review){
  lesson=lesson||LESSONS.find(l=>key.includes(l.key));
  let pool=poolFor(key,lesson);
  let n=key==='final'?Math.min(80,pool.length):key==='quick'?Math.min(10,pool.length):key==='oldmist'?Math.min(20,pool.length):key==='todaymist'?Math.min(20,pool.length):key==='hardmist'?Math.min(10,pool.length):key==='prefinal'?Math.min(20,pool.length):key.startsWith('uerr:')?Math.min(20,pool.length):key.startsWith('practice:')?Math.min(25,pool.length):Math.min(examSize(),pool.length);
  if(review) n=key==='prefinal'?Math.min(20,pool.length):pool.length;
  const qs=pool.slice(0,n);
  if(!qs.length)return;
  const pr=key.startsWith('practice:');
  E={key,title:examTitle(key,lesson),qs,ans:new Array(qs.length).fill(-1),i:0,review:!!review,practice:pr,notimer:pr,
     flags:new Array(qs.length).fill(false),
     secs:(review||pr)?0:(key==='quick'?360:Math.round(qs.length*72)),left:(review||pr)?0:(key==='quick'?360:Math.round(qs.length*72)),started:Date.now(),scope:lesson?lesson.key:''};
  clearLive();saveLive();
  if(!review&&!pr){clearInterval(TICK);TICK=setInterval(tick,1000);}
  $('#qType').textContent=review?'مراجعة':(pr?'تدريب فوري':'اختيار من متعدد');
  renderQ();go('exam');updateTimer();pauseSync();
}
/* a short toast at the bottom of the screen: one minute left, then ten seconds */
function examWarn(msg){
  let el=$('#examWarn');
  if(!el){
    el=document.createElement('div');el.id='examWarn';
    el.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:86px;z-index:99;background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;padding:10px 16px;border-radius:14px;font-size:13.5px;font-weight:700;box-shadow:0 10px 26px rgba(0,0,0,.45);opacity:0;transition:opacity .3s;pointer-events:none;max-width:86vw;text-align:center';
    document.body.appendChild(el);
  }
  el.textContent=msg;el.style.opacity='1';
  clearTimeout(el._t);
  el._t=setTimeout(()=>{el.style.opacity='0';},4500);
}

function tick(){
  if(!E||E.review||E.notimer||E.paused)return;
  E.left--;updateTimer();
  if(E.left%5===0)saveLive();
  if(E.left<=0){clearInterval(TICK);submit(true);}
}
function updateTimer(){
  const t=$('#timer');
  if(!E||E.review||E.notimer){t.textContent=(E&&E.notimer)?'تدريب':'مراجعة';t.classList.remove('low');return;}
  const m=Math.floor(E.left/60),s=E.left%60;
  t.textContent=ar(m)+':'+ar(String(s).padStart(2,'0'));
  t.classList.toggle('low',E.left<=60);
  if(E.left<=60&&!E.warn1){E.warn1=true;examWarn('باقي دقيقة واحدة — راجع إجاباتك');}
  if(E.left<=10&&!E.warn2){E.warn2=true;examWarn('باقي ١٠ ثواني');}
}
/* copy one question as plain text: lesson, stem, the options, the correct answer */
function copyText(txt,done,fail){
  const manual=()=>{
    try{
      const ta=document.createElement('textarea');ta.value=txt;ta.style.cssText='position:fixed;left:-9999px;top:0';
      document.body.appendChild(ta);ta.focus();ta.select();
      const ok=document.execCommand('copy');document.body.removeChild(ta);
      if(ok)done();else fail();
    }catch(e){fail();}
  };
  try{
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(done,manual);return;}
  }catch(e){}
  manual();
}
function copyQuestionText(q){
  const letters=['أ','ب','ج','د'];
  const lines=[];
  const who=[subLabelNow(),String((q&&q.lesson)||'')].filter(Boolean).join(' · ');
  if(who)lines.push(who);
  lines.push('السؤال: '+String((q&&q.stem)||'').trim());
  const opts=(q&&q.options)||[];
  opts.forEach((o,i)=>lines.push(letters[i]+') '+String(o).trim()));
  const ai=+((q&&q.answer)||0);
  if(opts[ai]!==undefined)lines.push('الإجابة الصحيحة: '+letters[ai]+') '+String(opts[ai]).trim());
  return lines.join('\n');
}
function renderQ(){
  const q=E.qs[E.i];
  const fOn=!!(E.flags&&E.flags[E.i]);
  $('#qNum').innerHTML='<span>'+(E.review?'سؤال ':'سؤال ')+ar(E.i+1)+' من '+ar(E.qs.length)+'</span>'+
    (E.review?'<button type="button" id="qCopy" style="float:left;font-family:inherit;font-size:11px;padding:3px 9px;border-radius:999px;cursor:pointer;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext">انسخ السؤال</button><button type="button" id="qHide" style="float:left;margin-right:6px;font-family:inherit;font-size:11px;padding:3px 9px;border-radius:999px;cursor:pointer;border:1px solid rgba(232,200,122,.28);background:rgba(255,255,255,.04);color:#f5f1e6;unicode-bidi:plaintext">'+(E.hideAns?'ورّيني الإجابة':'خبّي الإجابة')+'</button>':'<button type="button" id="qFlag" style="float:left;font-family:inherit;font-size:11px;padding:3px 9px;border-radius:999px;cursor:pointer;border:1px solid '+(fOn?'transparent':'rgba(232,200,122,.28)')+';'+(fOn?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.04);color:#f5f1e6;')+'">'+(fOn?'معلّم ✓':'علّم')+'</button>');
    const cbtn=$('#qCopy');
  if(cbtn)cbtn.onclick=()=>{
    const t0=cbtn.textContent;
    const flash=m=>{cbtn.textContent=m;setTimeout(()=>{if(cbtn)cbtn.textContent=t0;},1800);};
    copyText(copyQuestionText(q),()=>flash('اتنسخ ✓'),()=>flash('النسخ مش متاح'));
  };
  const hbtn=$('#qHide');
  if(hbtn)hbtn.onclick=()=>{E.hideAns=!E.hideAns;renderQ();};
const fbtn=$('#qFlag');
  if(fbtn)fbtn.onclick=()=>{if(!E.flags)E.flags=new Array(E.qs.length).fill(false);E.flags[E.i]=!E.flags[E.i];renderQ();saveLive();};
  $('#qStem').textContent=q.stem;
  $('#qCount').textContent=q.lesson;
  $('#pfill').style.width=((E.i+1)/E.qs.length*100)+'%';
  const opts=$('#qOpts');opts.innerHTML='';
  const longest=q.options.reduce((m,o)=>Math.max(m,String(o).length),0);
  opts.className='opts'+((longest>54||q.stem.length>230)?' one':'');
  const letters=['أ','ب','ج','د'];
  q.options.forEach((o,oi)=>{
    const d=document.createElement('div');
    d.className='opt';
    d.innerHTML=`<div class="k">${letters[oi]}</div><div>${o}</div>`;
    if(E.review&&!E.hideAns){
      if(oi===q.answer)d.classList.add('correct');
      if(oi===E.ans[E.i]&&oi!==q.answer)d.classList.add('wrong');
    }else if(E.review){
      if(E.hidePick&&E.hidePick[E.i]===oi)d.classList.add('sel');
    }else if(E.practice&&E.ans[E.i]>=0){if(oi===q.answer)d.classList.add('correct');if(oi===E.ans[E.i]&&oi!==q.answer)d.classList.add('wrong');}
    else if(E.ans[E.i]===oi)d.classList.add('sel');
    d.onclick=()=>{
      if(E.review){if(E.hideAns){if(!E.hidePick)E.hidePick=[];E.hidePick[E.i]=oi;renderQ();}return;}
      if(E.practice&&E.ans[E.i]>=0)return;E.ans[E.i]=oi;renderQ();saveLive();
    };
    opts.appendChild(d);
  });
    const oldAdd=$('#qAddMist');if(oldAdd)oldAdd.remove();
  if(E.review&&E.hideAns&&E.hidePick&&E.hidePick[E.i]!==undefined&&E.hidePick[E.i]!==q.answer){
    const mb=document.createElement('button');
    mb.type='button';mb.id='qAddMist';
    mb.textContent=(mistAll()[q.id]>0)?'في أخطائي ✓':'ضيفه لأخطائي';
    mb.style.cssText='display:block;width:100%;margin:10px 0 0;padding:9px 12px;border-radius:12px;font-family:inherit;font-size:12.5px;cursor:pointer;text-align:center;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
    mb.onclick=()=>{const m=mistAll();if(!(m[q.id]>0)){m[q.id]=1;mistSave(m);mistTsMark(q.id);}renderQ();};
    opts.parentNode.insertBefore(mb,opts.nextSibling);
  }
const dots=$('#qDots');dots.innerHTML='';
  E.qs.forEach((_,ix)=>{const i=document.createElement('i');if(E.ans[ix]>=0)i.className='d';if(E.flags&&E.flags[ix])i.style.boxShadow='0 0 0 1.5px rgba(232,200,122,.85)';dots.appendChild(i);});
  $('#prevBtn').disabled=E.i===0;
  $('#nextBtn').textContent=E.i===E.qs.length-1?(E.review?'إنهاء':'تسليم الامتحان'):'التالي';
}
$('#prevBtn').onclick=()=>{if(E.i>0){E.i--;renderQ();saveLive();}};
$('#nextBtn').onclick=()=>{
  if(E.i<E.qs.length-1){E.i++;renderQ();saveLive();return;}
  if(E.review){
    if(E.key&&(E.key.indexOf('ureview:')===0||E.key==='prefinal')){renderHome();go('home');return;}
    go('lesson');return;
  }
  const un=E.ans.filter(a=>a<0).length;
  if(un>0){
    $('#nextBtn').textContent='تأكيد التسليم ('+ar(un)+' بلا إجابة)';
    $('#nextBtn').onclick=()=>submit(false);
    return;
  }
  submit(false);
};
$('#quitBtn').onclick=()=>{
  if(E&&!E.review&&!confirm('هل تريد الخروج من الامتحان؟ سيُلغى تقدمك في هذه المحاولة.'))return;
  clearInterval(TICK);clearLive();if(E)E.paused=false;pauseSync();go((E&&E.key==='prefinal')?'home':'lesson');
};
/* ================= pause ================= */
/* The student can stop the clock mid-exam (a phone call, a break): the timer
   stops, the question is covered, and nothing is lost. The paused state is
   saved with the exam, so closing the app keeps the time that was left. */
function pauseSync(){
  const b=$('#pauseBtn');
  if(b){b.style.display=(E&&!E.review&&!E.practice)?'':'none';b.textContent=(E&&E.paused)?'كمّل':'إيقاف';}
  const ov=$('#pauseOv');
  if(ov)ov.style.display=(E&&E.paused)?'flex':'none';
}
function pauseSet(on){
  if(!E||E.review||E.practice)return;
  E.paused=!!on;
  clearInterval(TICK);TICK=null;
  if(!E.paused){TICK=setInterval(tick,1000);updateTimer();}
  pauseSync();saveLive();
}
function buildPause(){
  const bar=$('#quitBtn')?$('#quitBtn').parentNode:null;
  if(bar&&!$('#pauseBtn')){
    const b=document.createElement('button');
    b.type='button';b.id='pauseBtn';b.className='iconbtn';b.textContent='إيقاف';
    b.style.cssText='width:auto;min-width:52px;padding:0 10px;font-size:12px;font-family:inherit';
    b.onclick=()=>pauseSet(!(E&&E.paused));
    bar.insertBefore(b,bar.children[1]||null);
  }
  if(!$('#pauseOv')){
    const ov=document.createElement('div');
    ov.id='pauseOv';
    ov.style.cssText='position:fixed;inset:0;z-index:130;display:none;align-items:center;justify-content:center;padding:22px;background:rgba(9,8,5,.88)';
    ov.innerHTML='<div class="card pad" style="max-width:330px;text-align:center">'+
      '<h3 style="margin:0 0 8px">الامتحان متوقف</h3>'+
      '<p style="margin:0 0 16px;font-size:13px;color:#a3a196;line-height:1.9">الوقت واقف وإجاباتك محفوظة. كمّل لما تكون جاهز.</p>'+
      '<button class="btn" id="pauseResume" type="button" style="width:100%">كمّل الامتحان</button></div>';
    document.body.appendChild(ov);
    $('#pauseResume').onclick=()=>pauseSet(false);
  }
}
buildPause();


/* ================= result ================= */
function submit(auto){
  clearInterval(TICK);clearLive();if(E)E.paused=false;pauseSync();
  const correct=E.ans.filter((a,i)=>a===E.qs[i].answer).length;
  const total=E.qs.length;
  const pct=Math.round(correct/total*100);
  const rec={id:'A'+Date.now(),key:E.key,title:E.title,scope:E.scope,score:correct,total,pct,
    date:Date.now(),ms:Math.max(0,Math.round(((E.secs||0)-(E.left||0))*1000)),serial:'IMT-'+String(Date.now()).slice(-6)+'-'+Math.floor(Math.random()*900+100)};
  E.result=rec;E.done=true;
  mistUpdate(E.qs,E.ans);
  if(!E.practice){S.attempts.unshift(rec);save();
    try{LS.set(lastExamKey(),{key:E.key,title:E.title,scope:E.scope||'',date:rec.date,score:correct,total:total,
      serial:rec.serial||'',ans:E.ans.slice(),ids:E.qs.map(q=>q.id),flags:(E.flags||[]).slice()});}catch(e){}}
  renderResult(rec,auto);
  go('result');
}
function renderResult(rec,auto){
  $('#resSub').textContent=rec.title;
  const pct=pctOf(rec);
  $('#resPct').textContent=ar(pct)+'٪';
  $('#resFrac').textContent=ar(rec.score)+' من '+ar(rec.total);
  const c=2*Math.PI*50;
  const ring=$('#resRing');
  ring.setAttribute('stroke-dasharray',c);
  ring.setAttribute('stroke-dashoffset',c);
  setTimeout(()=>ring.setAttribute('stroke-dashoffset',c*(1-pct/100)),60);
  const v=$('#resVerdict');
  const msg=pct>=90?'ممتاز — إتقان كامل':pct>=75?'جيد جدًا — أنت على الطريق':pct>=50?'مقبول — راجع الأخطاء':(E.scope?'تحتاج مراجعة الدرس':(E.key&&E.key.indexOf('unit:')===0)?'تحتاج مراجعة الوحدة':'تحتاج مراجعة');
  v.textContent=(auto?'انتهى الوقت. ':'')+msg;
  v.style.color=pct>=50?'var(--ok)':'var(--warn)';
  /* how this attempt compares with the last time on the same exam */
  (function(){
    let dl=$('#resDelta');
    if(!dl){
      dl=document.createElement('p');dl.id='resDelta';
      dl.style.cssText='margin:6px 0 0;font-size:12.5px;line-height:1.7;unicode-bidi:plaintext';
      v.parentNode.insertBefore(dl,v.nextSibling);
    }
    if(E.practice){dl.style.display='none';return;}
    const prev=(S.attempts||[]).filter(a=>a&&a.key===rec.key&&a.id!==rec.id).sort((a,b)=>b.date-a.date)[0];
    dl.style.display='';
    if(!prev){dl.textContent='أول مرة تحل الامتحان ده';dl.style.color='var(--muted)';return;}
    const d=pct-pctOf(prev);
    if(d>0){dl.textContent='أحسن من آخر مرة بـ '+ar(d)+'٪ ✓';dl.style.color='var(--ok)';}
    else if(d<0){dl.textContent='أقل من آخر مرة بـ '+ar(-d)+'٪ — راجع الأخطاء';dl.style.color='var(--warn)';}
    else{dl.textContent='زي آخر مرة بالظبط ('+ar(pctOf(prev))+'٪)';dl.style.color='var(--muted)';}
  })();
  /* how long the exam actually took, from the timer that ran */
  (function(){
    let dl=$('#resDur');
    if(!dl){
      dl=document.createElement('p');dl.id='resDur';
      dl.style.cssText='margin:4px 0 0;font-size:12px;color:#a3a196;unicode-bidi:plaintext';
      v.parentNode.insertBefore(dl,v.nextSibling);
    }
    const sp=Math.round((E.secs||0)-(E.left||0));
    if(!(sp>0)){dl.style.display='none';return;}
    dl.style.display='';
    dl.textContent='مدة الامتحان: '+(sp<60?'أقل من دقيقة':cntPhrase(Math.round(sp/60),'دقيقة واحدة','دقيقتين','دقايق','دقيقة'));
  })();
  const canCert=pct>=70&&!E.practice;
  const cbEl=$('#certBtn');
  if(cbEl){cbEl.style.display=canCert?'':'none';}
  const sbEl=$('#shareBtn');
  if(sbEl)sbEl.onclick=()=>shareResult(rec);
  const chEl=$('#certHint');
  if(chEl){if(E.practice){chEl.textContent='تدريب — النتيجة دي مش بتتحسب في الشهادة ولا في محاولاتك.';chEl.style.color='var(--muted)';}else{chEl.textContent=canCert?'شهادتك جاهزة — الشهادة تُمنح من ٧٠٪ وطالع':'الشهادة تُمنح من ٧٠٪ وطالع — نتيجتك '+ar(pct)+'٪، ذاكر وحاول تاني.';chEl.style.color=canCert?'var(--ok)':'var(--warn)';}}
  /* which lesson each question came from, when the exam mixed lessons */
  window.__rbl=function(){
    const rl=$('#reviewList');if(!rl)return;
    const host=rl.parentNode,prev=rl.previousElementSibling;
    let box=$('#resByLesson');
    if(!box){box=document.createElement('div');box.id='resByLesson';}
    if(box.parentNode!==host)host.insertBefore(box,prev||rl);
    const groups=new Map();
    const _examMulti=new Set(E.qs.map(q=>String(q.lesson||''))).size>1;
    revFilteredIndexes().forEach(i=>{
      const q=E.qs[i];
      const k=String(q.lesson||'');
      if(!groups.has(k))groups.set(k,{n:0,ok:0});
      const g=groups.get(k);g.n++;
      if(E.ans[i]===q.answer)g.ok++;
    });
    if(!_examMulti||groups.size<1){box.style.display='none';box.textContent='';return;}
    const labs=lessonLabels([...groups.keys()]);
    const rows=[...groups.entries()].map(([k,g])=>({k:labs[k]||k,n:g.n,ok:g.ok,pct:Math.round(g.ok/g.n*100)}))
      .sort((a,b)=>a.pct-b.pct||a.k.localeCompare(b.k));
    box.style.display='';
    box.textContent='';
    const card=document.createElement('div');
    card.className='card pad';card.style.margin='0 0 12px';
    const h=document.createElement('h3');
    h.style.cssText='margin:0 0 8px;font-size:14px';
    h.textContent='نتيجتك في كل درس';
    card.appendChild(h);
    rows.forEach(r=>{
      const line=document.createElement('div');
      line.style.cssText='display:flex;justify-content:space-between;gap:8px;padding:6px 0;border-top:1px solid rgba(232,200,122,.10);font-size:12.5px';
      const nm=document.createElement('span');
      nm.dir='auto';nm.style.unicodeBidi='isolate';nm.textContent=r.k;
      const sc=document.createElement('b');
      sc.style.color=r.pct>=70?'var(--ok)':'var(--warn)';
      sc.style.cssText+=';display:flex;gap:12px;align-items:baseline;white-space:nowrap';
      const lsCnt=document.createElement('span');lsCnt.dir='rtl';lsCnt.style.cssText='unicode-bidi:isolate;font-weight:500;opacity:.85';
      lsCnt.textContent=ar(r.ok)+' من '+ar(r.n);
      const lsPct=document.createElement('span');lsPct.dir='rtl';lsPct.style.cssText='unicode-bidi:isolate;min-width:3.2em;text-align:end';
      lsPct.textContent=ar(r.pct)+'٪';
      sc.appendChild(lsCnt);sc.appendChild(lsPct);
      line.appendChild(nm);line.appendChild(sc);
      card.appendChild(line);
    });
    box.appendChild(card);
  };
  window.__rbl();
  const list=$('#reviewList');list.innerHTML='';list.className='rev';
  const lksAll=[...new Set(E.qs.map(q=>String(q.lesson||'')))];
  const examMulti=lksAll.length>1;
  revLF='';
  const letters=['أ','ب','ج','د'];
  E.qs.forEach((q,i)=>{
    const mine=E.ans[i], ok=mine===q.answer;
    const d=document.createElement('div');
    d.className='revq'+(ok?' okq':'')+((E.flags&&E.flags[i])?' flagq':'');
    d.dataset.lk=String(lksAll.indexOf(String(q.lesson||'')));d.classList.add('lfHit');
    d.innerHTML=`<div class="st"><span>${ar(i+1)} · ${q.section}</span><span style="color:${ok?'var(--ok)':'var(--bad)'}">${ok?'صحيحة':'خاطئة'}</span></div>
      <div class="q" dir="auto">${q.stem}</div>
      <div class="a">${ok?'':'<s>إجابتك: '+(mine>=0?letters[mine]+' — '+q.options[mine]:'لم تُجب')+'</s><br>'}
      <b>الصحيحة: ${letters[q.answer]} — ${q.options[q.answer]}</b></div>`;
    list.appendChild(d);
  });
  const wrongN=E.ans.filter((a,i)=>a!==E.qs[i].answer).length;
  const flagN=(E.flags||[]).filter(Boolean).length;
  if(examMulti||(wrongN&&wrongN<E.qs.length)||flagN){
    let st=document.getElementById('revStyle');
    if(!st){st=document.createElement('style');st.id='revStyle';
      st.textContent='#reviewList.onlyWrong .revq.okq{display:none}#reviewList.onlyFlag .revq:not(.flagq){display:none}#reviewList.lfOn .revq:not(.lfHit){display:none}';
      document.head.appendChild(st);}
    const chipStyle=on=>'padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid '+(on?'transparent':'rgba(232,200,122,.2)')+';'+(on?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
    const bar=document.createElement('div');
    bar.id='revBar';
    bar.style.cssText='display:flex;gap:8px;flex-wrap:wrap;margin:0 0 2px;grid-column:1/-1';
    const bAll=document.createElement('button');
    bAll.type='button';bAll.textContent='كل الأسئلة ('+ar(E.qs.length)+')';
    const btns=[[bAll,'all']];
    if(wrongN&&wrongN<E.qs.length){
      const bWrong=document.createElement('button');
      bWrong.type='button';bWrong.textContent='غلطي بس ('+ar(wrongN)+')';
      btns.push([bWrong,'wrong']);
    }
    if(flagN){
      const bFlag=document.createElement('button');
      bFlag.type='button';bFlag.textContent='علّمتها ('+ar(flagN)+')';
      btns.push([bFlag,'flag']);
    }
    function updSum(){
      if(!bar.parentNode)return;
      let sm=document.getElementById('revSum');
      if(!sm){
        sm=document.createElement('div');sm.id='revSum';
        sm.style.cssText='grid-column:1/-1;font-size:12px;line-height:1.6;color:var(--muted);margin:0 0 6px;padding:0 2px;direction:rtl';
        bar.parentNode.insertBefore(sm,bar.nextSibling);
      }
      const tx=revFilterSummary();
      sm.textContent=tx;sm.style.display=tx?'':'none';
      revMistSync();
    }
    const paint=mode=>{
      list.classList.toggle('onlyWrong',mode==='wrong');
      list.classList.toggle('onlyFlag',mode==='flag');
      btns.forEach(p=>{p[0].style.cssText=chipStyle(p[1]===mode);});
    };
    btns.forEach(p=>{p[0].onclick=()=>{paint(p[1]);updSum();};bar.appendChild(p[0]);});
    paint('all');
    if(examMulti){
      const lset=lessonLabels(lksAll);
      const lb=[];
      const bAll2=document.createElement('button');
      bAll2.type='button';bAll2.textContent='كل الدروس ('+ar(lksAll.length)+')';
      lb.push([bAll2,'']);
      lksAll.forEach((k,n)=>{
        const b=document.createElement('button');
        b.type='button';b.dir='auto';b.style.unicodeBidi='isolate';
        b.textContent=ar(n+1)+' · '+(lset[k]||k);
        lb.push([b,String(n)]);
      });
      const paintL=()=>{
        list.classList.toggle('lfOn',revLF!=='');
        list.querySelectorAll('.revq').forEach(r=>{r.classList.toggle('lfHit',revLF===''||r.dataset.lk===revLF);});
        lb.forEach(p=>{p[0].style.cssText=chipStyle((p[1]===''&&revLF==='')||(p[1]!==''&&p[1]===revLF))+';width:100%;box-sizing:border-box;text-align:right;unicode-bidi:isolate;';});
        updSum();
        if(window.__rbl)window.__rbl();
      };
      let lbar=document.getElementById('revLessonBar');
      if(lbar)lbar.remove();
      lbar=document.createElement('div');lbar.id='revLessonBar';
      lbar.style.cssText='flex:0 0 100%;width:100%;grid-column:1/-1;display:grid;grid-template-columns:1fr;gap:7px;margin:8px 0 2px;direction:rtl';
      const llab=document.createElement('div');llab.textContent='الدرس';
      llab.style.cssText='font-size:11px;color:var(--muted);margin:0 2px -2px';
      lbar.appendChild(llab);
      bar.appendChild(lbar);
      lb.forEach(p=>{p[0].onclick=()=>{revLF=p[1];paintL();};lbar.appendChild(p[0]);});
      paintL();
    }
    list.insertBefore(bar,list.firstChild);updSum();
  }
  $('#certBtn').onclick=()=>showCert(rec);
  $('#againBtn').onclick=()=>{const l=LESSONS.find(x=>x.key===E.scope);startExam(E.key,l);};
  const mb=$('#mistBtn');
  if(mb){
    const mn=mistPool().length;
    if(mn){mb.style.display='';mb.textContent='امتحن أخطائي ('+ar(mn)+')';mb.onclick=()=>startExam('mistakes');}
    else{mb.style.display='none';}
  }
  const rb=$('#revBtn');
  if(rb){
    const l=LESSONS.find(x=>x.key===E.scope);
    const uk=(E.key&&E.key.indexOf('unit:')===0)?E.key.slice(5):'';
    if(l&&pct<70){rb.style.display='';rb.textContent='راجع الدرس';rb.onclick=()=>startExam('review:'+l.key,l,true);}
    else if(uk&&pct<70){rb.style.display='';rb.textContent='راجع دروس الوحدة';rb.onclick=()=>startExam('ureview:'+uk,null,true);}
    else{rb.style.display='none';}
  }
  /* the lesson's own mistakes as a card sheet, straight from the result screen */
  let pb=$('#printLessonCards');
  if(!pb&&$('#revBtn')&&$('#revBtn').parentNode){
    pb=document.createElement('button');
    pb.type='button';pb.className='btn ghost';pb.id='printLessonCards';
    pb.style.display='none';
    $('#revBtn').parentNode.insertBefore(pb,$('#revBtn').nextSibling);
  }
  if(pb){
    const l2=LESSONS.find(x=>x.key===E.scope);
    const ml2=l2?mistPool().filter(q=>q.lesson===l2.title):[];
    if(l2&&ml2.length){
      pb.style.display='';
      pb.textContent='اطبع بطاقات الدرس ده ('+ar(ml2.length)+')';
      pb.onclick=()=>printMistCards(ml2,'بطاقات أخطاء الدرس',l2.title);
    }else pb.style.display='none';
  }
  /* the whole exam as a correction sheet: every question, your answer, the right one */
  let pc=$('#printExamCorrection');
  if(!pc&&$('#revBtn')&&$('#revBtn').parentNode){
    pc=document.createElement('button');
    pc.type='button';pc.className='btn ghost';pc.id='printExamCorrection';
    pc.onclick=()=>{
      const t0='اطبع تصحيح الامتحان';
      if(!printExamCorrection()){pc.textContent='مفيش أسئلة تحت الفلتر';setTimeout(()=>{if(pc)pc.textContent=t0;},1800);}
    };
    $('#revBtn').parentNode.appendChild(pc);
  }
  if(pc){
    if(E&&E.qs&&E.qs.length){pc.style.display='';pc.textContent='اطبع تصحيح الامتحان';}
    else pc.style.display='none';
  }
  if(!document.getElementById('resGridFix')){
    const gs=document.createElement('style');gs.id='resGridFix';
    gs.textContent='.resbtns{display:grid!important;grid-template-columns:1fr 1fr;gap:9px;width:100%;max-width:520px}'+
      '.resbtns .btn,.resbtns .btn.ghost{flex:none!important;width:100%;min-width:0;white-space:normal;line-height:1.35;padding-inline:8px;font-size:14px;display:flex;align-items:center;justify-content:center;text-align:center}'+
      '.resbtns #certBtn{grid-column:1/-1}';
    document.head.appendChild(gs);
  }
  /* the same correction sheet as shareable text: share sheet, else copy */
  let ps=$('#shareExamCorrection');
  if(!ps&&pc&&pc.parentNode){
    ps=document.createElement('button');
    ps.type='button';ps.className='btn ghost';ps.id='shareExamCorrection';
    ps.onclick=()=>{
      const t0='شارك تصحيح الامتحان';
      const flash=m=>{ps.textContent=m;setTimeout(()=>{if(ps)ps.textContent=t0;},1800);};
      const txt=correctionText();
      if(!txt){flash('مفيش أسئلة تحت الفلتر');return;}
      const copy=()=>copyText(txt,()=>flash('اتنسخ ✓'),()=>flash('النسخ مش متاح'));
      try{if(navigator.share){navigator.share({text:txt}).catch(e=>{if(e&&e.name==='AbortError')return;copy();});return;}}catch(e){}
      copy();
    };
    pc.parentNode.insertBefore(ps,pc.nextSibling);
  }
  if(ps){
    if(E&&E.qs&&E.qs.length){ps.style.display='';ps.textContent='شارك تصحيح الامتحان';}
    else ps.style.display='none';
  }
}
$('#resHome').onclick=()=>{renderHome();go('home');};

/* ================= certificate ================= */
const CERTW=1400, CERTH=1000, CERTX=1.5; /* logical size, on-screen backing scale */

function goldGrad(g,x1,y1,x2,y2){
  const s=g.createLinearGradient(x1,y1,x2,y2);
  s.addColorStop(0,'#7a5a0c');s.addColorStop(.16,'#b8912e');s.addColorStop(.34,'#e9d190');
  s.addColorStop(.52,'#c9a227');s.addColorStop(.74,'#8f6d14');s.addColorStop(1,'#6d4f0a');
  return s;
}
function goldText(g,text,x,y,size,weight,family){
  g.font=(weight||'700')+' '+size+'px '+(family||'Kufi')+', sans-serif';
  const w=g.measureText(text).width;
  g.fillStyle='rgba(120,88,16,.16)';g.fillText(text,x,y+Math.max(1,size*.02));
  const vg=g.createLinearGradient(0,y-size*.76,0,y+size*.10);
  vg.addColorStop(0,'#e8cf8e');vg.addColorStop(.40,'#c19a2c');vg.addColorStop(.78,'#9c7418');vg.addColorStop(1,'#7d5c0e');
  g.fillStyle=vg;g.fillText(text,x,y);
}
function fitSize(g,text,maxW,size,weight,family,min){
  min=min||16;
  while(size>min){
    g.font=weight+' '+size+'px '+family+', sans-serif';
    if(g.measureText(text).width<=maxW)break;
    size-=2;
  }
  return size;
}
function starPath(g,cx,cy,r){
  g.beginPath();
  for(let i=0;i<16;i++){
    const a=-Math.PI/2+i*Math.PI/8, rr=(i%2)?r*.44:r;
    const x=cx+Math.cos(a)*rr, y=cy+Math.sin(a)*rr;
    if(i)g.lineTo(x,y);else g.moveTo(x,y);
  }
  g.closePath();
}
function hrule(g,cx,y,w,lw){
  g.strokeStyle=goldGrad(g,cx-w/2,0,cx+w/2,0);g.lineWidth=lw||1.4;
  g.beginPath();g.moveTo(cx-w/2,y);g.lineTo(cx+w/2,y);g.stroke();
}
function cornerFlourish(g,x,y,sx,sy){
  const gr=goldGrad(g,x,y,x+sx*200,y+sy*200);
  g.strokeStyle=gr;g.lineWidth=1.9;
  g.beginPath();g.moveTo(x+sx*18,y+sy*118);g.lineTo(x+sx*18,y+sy*18);g.lineTo(x+sx*118,y+sy*18);g.stroke();
  g.globalAlpha=.62;g.lineWidth=.9;
  g.beginPath();g.moveTo(x+sx*32,y+sy*124);g.lineTo(x+sx*32,y+sy*32);g.lineTo(x+sx*124,y+sy*32);g.stroke();
  g.globalAlpha=1;
  g.save();g.translate(x+sx*18,y+sy*18);g.rotate(Math.PI/4);
  g.fillStyle=gr;g.fillRect(-6,-6,12,12);g.restore();
  /* bead trail down the diagonal + end beads break the plain L into an ornament */
  g.fillStyle=gr;
  [[38,3.1],[54,2.2],[68,1.5]].forEach(b=>{
    g.beginPath();g.arc(x+sx*b[0],y+sy*b[0],b[1],0,Math.PI*2);g.fill();
  });
  g.globalAlpha=.85;
  [[18,118],[118,18]].forEach(p=>{
    g.beginPath();g.arc(x+sx*p[0],y+sy*p[1],2.3,0,Math.PI*2);g.fill();
  });
  g.globalAlpha=1;
}
function drawSeal(g,cx,cy,r){
  g.strokeStyle=goldGrad(g,cx-r,cy-r,cx+r,cy+r);g.lineWidth=r*.07;
  g.beginPath();g.arc(cx,cy,r,0,Math.PI*2);g.stroke();
  g.save();
  g.setLineDash([2.4,3.6]);
  g.strokeStyle='rgba(150,116,32,.55)';g.lineWidth=1.6;
  g.beginPath();g.arc(cx,cy,r*.86,0,Math.PI*2);g.stroke();
  g.restore();
  g.strokeStyle='rgba(140,108,26,.45)';g.lineWidth=1;
  g.beginPath();g.arc(cx,cy,r*.72,0,Math.PI*2);g.stroke();
  starPath(g,cx,cy,r*.5);
  g.fillStyle=goldGrad(g,cx-r*.5,cy-r*.5,cx+r*.5,cy+r*.5);g.fill();
  g.strokeStyle='rgba(110,80,12,.5)';g.lineWidth=1.2;g.stroke();
}
function drawCert(g,rec){
  const W=CERTW,H=CERTH,cx=W/2;

  /* --- paper: cream to pale gold with a soft sheen and gentle edge --- */
  const paper=g.createLinearGradient(0,0,W*.45,H);
  paper.addColorStop(0,'#fdf9ee');paper.addColorStop(.42,'#f9efd6');paper.addColorStop(.72,'#f2e4c0');paper.addColorStop(1,'#e9d6a8');
  g.fillStyle=paper;g.fillRect(0,0,W,H);
  const sheen=g.createRadialGradient(cx,120,80,cx,120,900);
  sheen.addColorStop(0,'rgba(255,255,255,.9)');sheen.addColorStop(.45,'rgba(255,255,255,.30)');sheen.addColorStop(1,'rgba(255,255,255,0)');
  g.fillStyle=sheen;g.fillRect(0,0,W,H);
  const warm=g.createLinearGradient(0,H*.55,W,H);
  warm.addColorStop(0,'rgba(201,162,39,0)');warm.addColorStop(1,'rgba(201,162,39,.11)');
  g.fillStyle=warm;g.fillRect(0,0,W,H);
  const edge=g.createRadialGradient(cx,H/2,H*.46,cx,H/2,H*1.04);
  edge.addColorStop(0,'rgba(140,104,20,0)');edge.addColorStop(1,'rgba(140,104,20,.20)');
  g.fillStyle=edge;g.fillRect(0,0,W,H);

  /* --- fine paper grain --- */
  let sd=17;
  const rndc=()=>{sd=(sd*9301+49297)%233280;return sd/233280;};
  for(let i=0;i<1500;i++){
    g.fillStyle='rgba(120,92,30,'+(0.010+rndc()*0.020).toFixed(3)+')';
    g.fillRect(rndc()*W,rndc()*H,1.7,1.7);
  }

  /* --- frame: heavy gold rule, two hairlines --- */
  g.strokeStyle=goldGrad(g,0,0,W,H);g.lineWidth=4.6;g.strokeRect(40,40,W-80,H-80);
  g.strokeStyle='rgba(150,116,32,.6)';g.lineWidth=1.4;g.strokeRect(58,58,W-116,H-116);
  g.strokeStyle='rgba(150,116,32,.30)';g.lineWidth=.8;g.strokeRect(76,76,W-152,H-152);

  /* --- guilloche bead band between the frame rules --- */
  g.fillStyle='rgba(150,116,32,.45)';
  for(let x=64;x<=W-64;x+=16){
    [49,H-49].forEach(yy=>{g.save();g.translate(x,yy);g.rotate(Math.PI/4);g.fillRect(-1.9,-1.9,3.8,3.8);g.restore();});
  }
  for(let y=64;y<=H-64;y+=16){
    [49,W-49].forEach(xx=>{g.save();g.translate(xx,y);g.rotate(Math.PI/4);g.fillRect(-1.9,-1.9,3.8,3.8);g.restore();});
  }

  /* --- corners --- */
  cornerFlourish(g,76,76,1,1);
  cornerFlourish(g,W-76,76,-1,1);
  cornerFlourish(g,76,H-76,1,-1);
  cornerFlourish(g,W-76,H-76,-1,-1);

  g.textAlign='center';g.direction='rtl';

  /* --- top crest --- */
  const cy0=104;
  g.strokeStyle=goldGrad(g,cx-190,cy0,cx-26,cy0);g.lineWidth=1.4;
  g.beginPath();g.moveTo(cx-190,cy0);g.lineTo(cx-26,cy0);g.stroke();
  g.beginPath();g.moveTo(cx+26,cy0);g.lineTo(cx+190,cy0);g.stroke();
  g.save();g.translate(cx,cy0);g.rotate(Math.PI/4);
  g.fillStyle=goldGrad(g,-10,-10,10,10);g.fillRect(-8,-8,16,16);g.restore();


  /* --- title: شهادة إتمام in gold --- */
  goldText(g,'شهادة إتمام',cx,188,68,'700','Kufi');
  /* app line */
  g.fillStyle='#1c2b47';g.font='700 31px Kufi, sans-serif';
  g.fillText('امتحن نفسك',cx,240);
  hrule(g,cx,268,660,1.4);
  g.fillStyle='#1c2b47';g.font='700 27px Kufi, sans-serif';
  g.fillText(subLabelNow(),cx,302);
  g.fillStyle='#5c5a50';g.font='400 23px SansAr, sans-serif';
  g.fillText('البكالوريا المصرية · الصف الثاني الثانوي',cx,338);

  /* --- awardee --- */
  g.fillStyle='#6d6b60';g.font='400 22px SansAr, sans-serif';
  g.fillText('أتمّ بنجاح',cx,372);
  const nm=(S.name||'الطالب').trim();
  const ns=fitSize(g,nm,1120,88,'700','Kufi',40);
  g.fillStyle='#13203a';g.font='700 '+ns+'px Kufi, sans-serif';
  g.fillText(nm,cx,466);
  hrule(g,cx,508,1000,1.3);

  /* --- exam --- */
  const tt=(rec.title||'').trim();
  const ts=fitSize(g,tt,1140,30,'700','Kufi',18);
  g.fillStyle='#1c2b47';g.font='700 '+ts+'px Kufi, sans-serif';
  g.fillText(tt,cx,562);

  /* --- figures, no boxes --- */
  /* small ornament divider */
  g.strokeStyle=goldGrad(g,cx-160,596,cx+160,596);g.lineWidth=1.2;
  g.beginPath();g.moveTo(cx-160,596);g.lineTo(cx-22,596);g.stroke();
  g.beginPath();g.moveTo(cx+22,596);g.lineTo(cx+160,596);g.stroke();
  g.save();g.translate(cx,596);g.rotate(Math.PI/4);
  g.fillStyle=goldGrad(g,-7,-7,7,7);g.fillRect(-5.5,-5.5,11,11);g.restore();

  const cells=[[ar(pctOf(rec))+'٪','النسبة',40],[ar(rec.score)+' من '+ar(rec.total),'الإجابات الصحيحة',34],[ARDATE(rec.date),'التاريخ',30]];
  const colW=360,y=660;
  cells.forEach((c,i)=>{
    const x=cx+(i-1)*colW;
    const vs=fitSize(g,c[0],255,c[2],'700','Kufi',20);
    g.fillStyle='#13203a';g.font='700 '+vs+'px Kufi, sans-serif';
    g.fillText(c[0],x,y);
    g.fillStyle='#6d6b60';g.font='400 19px SansAr, sans-serif';
    g.fillText(c[1],x,y+34);
  });
  g.strokeStyle='rgba(150,116,32,.40)';g.lineWidth=1;
  [-1,1].forEach(k=>{const x=cx+k*(colW/2);g.beginPath();g.moveTo(x,y-50);g.lineTo(x,y+44);g.stroke();});

  /* --- seal --- */
  drawSeal(g,cx,782,70);

  /* --- footer --- */
  hrule(g,cx,876,440,1);
  g.fillStyle='#6d6b60';g.font='400 19px SansAr, sans-serif';
  
  g.direction='ltr';g.textAlign='left';
  g.fillStyle='#8b8778';g.font='400 15px SansAr, sans-serif';
  g.fillText(rec.serial||'',212,916);
  g.textAlign='center';
}
function paintCert(cv,rec,scale){
  cv.width=Math.round(CERTW*scale);cv.height=Math.round(CERTH*scale);
  const g=cv.getContext('2d');
  g.setTransform(1,0,0,1,0,0);
  g.clearRect(0,0,cv.width,cv.height);
  g.scale(scale,scale);
  drawCert(g,rec);
}
let CERT_BACK='result';
function showCert(rec){
  if(!rec||pctOf(rec)<70){return;}
  CERT_BACK=(document.body.dataset.scr==='history')?'history':'result';
  CERT=rec;
  $('#certBox').innerHTML='<canvas id="certCv" class="certcv" width="'+Math.round(CERTW*CERTX)+'" height="'+Math.round(CERTH*CERTX)+'"></canvas>';
  const cv=$('#certCv');
  paintCert(cv,rec,CERTX);
  if(document.fonts&&document.fonts.ready){
    document.fonts.ready.then(()=>paintCert(cv,rec,CERTX));
  }
  go('cert');
}
$('#certBack').onclick=()=>go(CERT_BACK);
$('#certHome').onclick=()=>{renderHome();go('home');};
$('#dlBtn').onclick=()=>{
  try{
    const rec=CERT||S.attempts[0];if(!rec)return;
    const cv=document.createElement('canvas');
    paintCert(cv,rec,2);
    const a=document.createElement('a');
    a.download='شهادة-'+(rec.serial||rec.date||'امتحن-نفسك')+'.png';
    a.href=cv.toDataURL('image/png');a.click();
    dlFlash('اتحمّلت ✓');
  }catch(e){
    dlFlash('التنزيل غير متاح هنا — افتح الملف في المتصفح');
  }
};
function dlFlash(m){
  const b=$('#dlBtn');if(!b)return;
  if(!b._t0)b._t0=b.textContent;
  b.textContent=m;clearTimeout(b._t);b._t=setTimeout(()=>{b.textContent=b._t0;},2600);
}
/* share the certificate itself: the picture when the phone can take a file,
   otherwise the same text the result screen shares */
function certShareDone(e,rec,flash){
  if(e&&e.name==='AbortError')return;
  try{shareCopy(shareText(rec),flash);}catch(x){}
}
$('#certShare').onclick=()=>{
  const rec=CERT||S.attempts[0];if(!rec)return;
  const b=$('#certShare');
  const flash=m=>{if(!b._t0)b._t0=b.textContent;b.textContent=(m==='النسخ مش متاح هنا'?'مش متاح':m);clearTimeout(b._t);b._t=setTimeout(()=>{b.textContent=b._t0;},2400);};
  const asText=()=>{
    try{if(navigator.share){navigator.share({text:shareText(rec)}).then(()=>flash('اتشاركت ✓')).catch(e=>{certShareDone(e,rec,flash);});return;}}catch(e){}
    shareCopy(shareText(rec),flash);
  };
  try{
    const cv=document.createElement('canvas');
    paintCert(cv,rec,2);
    if(!cv.toBlob){asText();return;}
    cv.toBlob(blob=>{
      if(!blob){asText();return;}
      let f=null;
      try{f=new File([blob],'شهادة-'+(rec.serial||'')+'.png',{type:'image/png'});}catch(e){}
      if(f&&navigator.canShare&&navigator.canShare({files:[f]})){
        navigator.share({files:[f],text:shareText(rec)}).then(()=>flash('اتشاركت ✓')).catch(e=>{certShareDone(e,rec,flash);});
        return;
      }
      asText();
    },'image/png');
  }catch(e){asText();}
};

/* ================= share ================= */
/* One tap sends the result as text: the phone's share sheet when it exists,
   otherwise the text is copied so it can be pasted anywhere. */
function shareWho(){
  const pick=sel=>{const el=document.querySelector(sel);return el?String(el.textContent||'').replace(/\s+/g,' ').trim():'';};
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
  return lines.join('\n');
}
function shareFlash(msg){
  const b=$('#shareBtn');
  if(b){if(!b._t0)b._t0=b.textContent;b.textContent=msg;clearTimeout(b._t);b._t=setTimeout(()=>{b.textContent=b._t0;},2400);}
}
function shareCopy(txt,fl){
  const F=fl||shareFlash;
  const fallback=()=>{
    try{
      const ta=document.createElement('textarea');ta.value=txt;
      ta.style.cssText='position:fixed;left:-9999px;top:0';
      document.body.appendChild(ta);ta.focus();ta.select();
      document.execCommand('copy');document.body.removeChild(ta);
      F('اتنسخت ✓');
    }catch(e){F('النسخ مش متاح هنا');}
  };
  try{
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(txt).then(()=>F('اتنسخت ✓'),fallback);return;
    }
  }catch(e){}
  fallback();
}
function shareResult(rec){
  const txt=shareText(rec);
  if(!txt)return;
  try{
    if(navigator.share){navigator.share({text:txt}).catch(e=>{if(e&&e.name==='AbortError')return;shareCopy(txt);});return;}
  }catch(e){}
  shareCopy(txt);
}
/* ================= history ================= */
/* The results log: search by lesson name, and order it by newest or by score. */
let HIST_LF='',HIST_Q='',HIST_SORT=(LS.get('imt_hsort','new')||'new'),HIST_RANGE=(LS.get('imt_hrange','all')||'all'),HIST_KIND=(LS.get('imt_hkind','all')||'all');
/* نوع الامتحان من المفتاح الحقيقي المسجّل في المحاولة: مفيش تخمين — ولو المفتاح مش معروف مفيش لافتة */
function examKind(r){
  const k=String((r&&r.key)||'');
  if(!k)return '';
  if(k.indexOf('lesson:')===0)return 'امتحان درس';
  if(k.indexOf('unit:')===0)return 'امتحان وحدة';
  if(k.indexOf('uerr:')===0)return 'أخطاء وحدة';
  if(k==='final')return 'شامل';
  if(k==='prefinal')return 'مراجعة شامل';
  if(k==='quick')return 'تحدي سريع';
  if(k==='todaymist')return 'غلطات النهاردة';
  if(k==='oldmist')return 'أخطاء قديمة';
  if(k==='hardmist')return 'أصعب الأسئلة';
  if(k==='mistakes')return 'أخطاء';
  if(k.indexOf('mistakes:')===0)return 'أخطاء درس';
  if(k.indexOf('review:')===0)return 'مراجعة درس';
  if(k.indexOf('ureview:')===0)return 'مراجعة وحدة';
  if(k.indexOf('practice:')===0)return 'تدريب';
  return '';
}
function kindChip(r){
  const k=examKind(r);
  if(!k)return '';
  return '<span style="display:inline-block;margin-inline-start:6px;padding:1px 7px;border-radius:999px;font-size:10.5px;font-weight:700;color:#e8c87a;border:1px solid rgba(232,200,122,.3);background:rgba(232,200,122,.08);unicode-bidi:plaintext;vertical-align:middle">'+k+'</span>';
}
/* مجموعة النوع للفلتر: من نفس المفتاح الحقيقي، وأي مفتاح مش معروف مالوش مجموعة */
function kindGroup(r){
  const k=String((r&&r.key)||'');
  if(!k)return '';
  if(k.indexOf('lesson:')===0)return 'lesson';
  if(k.indexOf('unit:')===0)return 'unit';
  if(k==='final'||k==='prefinal')return 'final';
  if(k==='quick')return 'quick';
  if(k==='mistakes'||k.indexOf('mistakes:')===0||k==='todaymist'||k==='oldmist'||k==='hardmist'||k.indexOf('uerr:')===0)return 'mist';
  return '';
}
function histRows(){
  let rows=S.attempts.slice();
  const q=HIST_Q.trim();
  if(q)rows=rows.filter(r=>String(r.title||'').indexOf(q)>=0);
  if(HIST_RANGE==='7'||HIST_RANGE==='30'){
    const cut=Date.now()-(HIST_RANGE==='7'?7:30)*86400000;
    rows=rows.filter(r=>r&&r.date&&r.date>=cut);
  }
  if(HIST_KIND!=='all')rows=rows.filter(r=>kindGroup(r)===HIST_KIND);
  if(HIST_LF)rows=rows.filter(r=>r&&r.scope===HIST_LF);
  if(HIST_SORT==='hi')rows.sort((a,b)=>pctOf(b)-pctOf(a)||b.date-a.date);
  else if(HIST_SORT==='lo')rows.sort((a,b)=>pctOf(a)-pctOf(b)||b.date-a.date);
  else rows.sort((a,b)=>b.date-a.date);
  return rows;
}
function histChipStyle(on){
  return 'padding:6px 11px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid '+
    (on?'transparent':'rgba(232,200,122,.2)')+';'+
    (on?'background:linear-gradient(135deg,#f7e7a8,#c9a227);color:#231a05;':'background:rgba(255,255,255,.03);color:#f5f1e6;');
}
function histBase(){return HIST_LF?S.attempts.filter(r=>r&&r.scope===HIST_LF):S.attempts;}
function histLessonName(){
  const l=LESSONS.find(x=>x.key===HIST_LF);
  return l?String(lessonLabels([l.title])[l.title]||l.title):'';
}
function histSumLine(rows){
  let sm=document.getElementById('histSum');
  const ctl=document.getElementById('histCtl');
  if(!ctl)return;
  if(!sm){sm=document.createElement('div');sm.id='histSum';
    sm.style.cssText='font-size:12px;line-height:1.6;color:var(--muted);padding:0 2px;direction:rtl';
    sm.dir='auto';sm.style.unicodeBidi='isolate';
    const lb=document.getElementById('histLesson');
    if(lb&&lb.parentNode)lb.parentNode.insertBefore(sm,lb.nextSibling);else ctl.appendChild(sm);}
  if(!HIST_LF||!rows.length){sm.style.display='none';sm.textContent='';return;}
  const best=Math.max.apply(null,rows.map(r=>pctOf(r)));
  const avg=Math.round(rows.reduce((a,r)=>a+pctOf(r),0)/rows.length);
  sm.style.display='';
  sm.textContent='بتعرض '+cntPhrase(rows.length,'محاولة واحدة','محاولتين','محاولات','محاولة')+' في درس '+histLessonName()+' · أفضل نتيجة '+ar(best)+'٪ · المتوسط '+ar(avg)+'٪';
}
function histResetAll(){
  HIST_Q='';HIST_RANGE='all';HIST_KIND='all';HIST_LF='';
  LS.set('imt_hrange','all');LS.set('imt_hkind','all');
  renderHist();
}
function histTitleHtml(t){
  return String(t).replace(/([^\s<>&;-]+(?:-[^\s<>&;-]+)+)/g,'<span style="white-space:nowrap">$1</span>');
}
function renderHistRows(){
  const list=$('#histList');if(!list)return;
  list.innerHTML='';
  const rows=histRows();
  histSumLine(rows);
  if(!rows.length){
    const act=[];
    if(HIST_Q.trim())act.push('البحث');
    if(HIST_RANGE!=='all')act.push('الفترة');
    if(HIST_KIND!=='all')act.push('النوع');
    if(HIST_LF)act.push('الدرس');
    list.innerHTML='<div class="empty">مفيش نتايج بالفلاتر دي'+(act.length?' ('+act.join(' + ')+')':'')+'.<br><button type="button" id="histResetBtn" class="btn sm ghost" style="margin-top:10px">رجّع كل الفلاتر</button></div>';
    const rb=document.getElementById('histResetBtn');
    if(rb)rb.onclick=histResetAll;
    return;
  }
  rows.forEach(r=>{
    const d=document.createElement('div');d.className='hrow';
    d.innerHTML=`<div class="hp">${ar(pctOf(r))}٪</div><div class="ht"><div class="a">${histTitleHtml(r.title)}${kindChip(r)}</div><div class="b">${ar(r.score)}/${ar(r.total)}، ${ARDATE(r.date)}</div></div>
      <button class="btn sm ghost">الشهادة</button>`;
    const hb=d.querySelector('button');
    if(pctOf(r)>=70){hb.onclick=()=>showCert(r);}
    else{hb.textContent='الشهادة من ٧٠٪';hb.disabled=true;hb.style.opacity='.45';hb.style.cursor='default';}
    list.appendChild(d);
  });
}
function csvCell(v){
  const s=(v===null||v===undefined)?'':String(v);
  return /[",\r\n;]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;
}
function subLabelNow(){
  try{if(typeof SUBLABEL!=='undefined'&&ACTIVE&&SUBLABEL[ACTIVE])return SUBLABEL[ACTIVE];}catch(e){}
  const t=document.title||'',i=t.lastIndexOf('\u2014');
  return i>=0?t.slice(i+1).trim():'';
}
/* print the visible results log as a paper sheet: name, subject, date, the rows */
function printSheetNode(){
  let sheet=document.getElementById('printSheet');
  if(!sheet){sheet=document.createElement('div');sheet.id='printSheet';document.body.appendChild(sheet);}
  return sheet;
}
function printResults(){
  const rows=histRows();
  if(!rows.length)return false;
  const sheet=printSheetNode();
  sheet.textContent='';
  const h=document.createElement('h1');h.textContent='سجل النتائج';sheet.appendChild(h);
  const meta=document.createElement('p');meta.className='meta';
  meta.textContent=(S.name||'الطالب').trim()+' · '+subLabelNow()+' · '+ARDATE(Date.now())+' · '+
    cntPhrase(rows.length,'نتيجة واحدة','نتيجتين','نتائج','نتيجة');
  sheet.appendChild(meta);
  if(HIST_LF){
    const fl=document.createElement('p');fl.className='meta';fl.dir='auto';fl.style.unicodeBidi='isolate';
    fl.textContent='الفلتر: درس '+histLessonName();
    sheet.appendChild(fl);
  }
  const tbl=document.createElement('table');
  const thead=document.createElement('thead'),hr=document.createElement('tr');
  ['التاريخ','الامتحان','النوع','الدرجة','النسبة'].forEach(t=>{const th=document.createElement('th');th.textContent=t;hr.appendChild(th);});
  thead.appendChild(hr);tbl.appendChild(thead);
  const tb=document.createElement('tbody');
  rows.forEach(r=>{
    const tr=document.createElement('tr');
    [ARDATE(r.date),r.title,examKind(r),ar(r.score)+' من '+ar(r.total),ar(pctOf(r))+'٪'].forEach(v=>{
      const td=document.createElement('td');td.dir='auto';td.style.unicodeBidi='isolate';td.textContent=v;tr.appendChild(td);
    });
    tb.appendChild(tr);
  });
  tbl.appendChild(tb);sheet.appendChild(tbl);
  window.print();
  return true;
}
/* the notebook on paper, for a teacher or a parent: lesson, question, right answer, misses */
/* the notebook as numbered text you can send to a teacher on WhatsApp */
function mistShareText(){
  const pool=mistPool();
  if(!pool.length)return '';
  const m=mistAll();
  const out=['دفتر أخطائي · '+subLabelNow()+' · '+cntPhrase(pool.length,'سؤال واحد','سؤالين','أسئلة','سؤالًا'),
    (S.name||'الطالب').trim()+' — '+ARDATE(Date.now()),''];
  pool.forEach((q,i)=>{
    const n=m[q.id]||1;
    out.push(ar(i+1)+') '+lrmIf(q.lesson));
    out.push(lrmIf(q.stem||''));
    out.push('الإجابة الصحيحة: '+lrmIf((q.options||[])[q.answer]||'')+' — '+cntPhrase(n,'غلطة واحدة','غلطتين','غلطات','غلطة'));
    out.push('');
  });
  return out.join('\n').trim();
}
function printMistakes(){
  const pool=mistPool().filter(q=>!mistLF||q.lesson===mistLF);
  if(!pool.length)return false;
  const m=mistAll(),sheet=printSheetNode();
  sheet.textContent='';
  const h=document.createElement('h1');h.textContent='دفتر الأخطاء';sheet.appendChild(h);
  const meta=document.createElement('p');meta.className='meta';
  meta.textContent=(S.name||'الطالب').trim()+' · '+subLabelNow()+' · '+ARDATE(Date.now())+' · '+
    cntPhrase(pool.length,'سؤال واحد','سؤالين','أسئلة','سؤالًا');
  sheet.appendChild(meta);
  if(mistLF){
    const fl=document.createElement('p');fl.className='meta';fl.dir='auto';fl.style.unicodeBidi='isolate';
    fl.textContent='الفلتر: درس '+String(lessonLabels([mistLF])[mistLF]||mistLF);
    sheet.appendChild(fl);
  }
  const tbl=document.createElement('table');
  const thead=document.createElement('thead'),hr=document.createElement('tr');
  ['الدرس','السؤال','الإجابة الصحيحة','الغلطات'].forEach(t=>{const th=document.createElement('th');th.textContent=t;hr.appendChild(th);});
  thead.appendChild(hr);tbl.appendChild(thead);
  const tb=document.createElement('tbody');
  pool.forEach(q=>{
    const tr=document.createElement('tr');
    [lrmIf(q.lesson),lrmIf(q.stem||''),lrmIf((q.options||[])[q.answer]||''),ar(m[q.id]||1)].forEach(v=>{
      const td=document.createElement('td');td.dir='auto';td.style.unicodeBidi='isolate';td.textContent=v;tr.appendChild(td);
    });
    tb.appendChild(tr);
  });
  tbl.appendChild(tb);sheet.appendChild(tbl);
  window.print();
  return true;
}
/* today's mistakes as cut-out flashcards on paper: question first, the answer under it.
   Every line is its own isolated run so English and Arabic each keep their own direction. */
function printMistCards(pool,title,sub){
  if(!pool||!pool.length)return false;
  const sheet=printSheetNode();
  sheet.textContent='';
  const h=document.createElement('h1');h.textContent=title;sheet.appendChild(h);
  if(sub){
    const sb=document.createElement('div');
    sb.dir='auto';sb.style.cssText='font-size:12.5px;color:#333;margin:0 0 8px;unicode-bidi:isolate';
    sb.textContent=sub;sheet.appendChild(sb);
  }
  const meta=document.createElement('p');meta.className='meta';
  meta.textContent=(S.name||'الطالب').trim()+' · '+subLabelNow()+' · '+ARDATE(Date.now())+' · '+
    cntPhrase(pool.length,'بطاقة واحدة','بطاقتين','بطاقات','بطاقة');
  sheet.appendChild(meta);
  const wrap=document.createElement('div');
  wrap.style.cssText='display:flex;flex-wrap:wrap;gap:8px';
  pool.forEach(q=>{
    const c=document.createElement('div');
    c.style.cssText='width:48%;box-sizing:border-box;border:1px dashed #9a9a9a;border-radius:8px;padding:8px 10px;font-size:11.5px;line-height:1.7;color:#111;break-inside:avoid;page-break-inside:avoid';
    const les=document.createElement('div');
    les.style.cssText='font-size:10.5px;color:#666;margin:0 0 4px;unicode-bidi:isolate';
    les.dir='auto';
    les.textContent=q.lesson||'';
    const st=document.createElement('div');
    st.style.cssText='font-weight:700;unicode-bidi:isolate';
    st.dir='auto';
    /* the blanks get their own LTR island so they never jump to the wrong end of the line */
    String(q.stem||'').split(/(_{2,}[.?!:;،؛]?)/).forEach(part=>{
      if(!part)return;
      if(/^_{2,}/.test(part)){
        const b=document.createElement('span');
        b.dir='ltr';b.style.unicodeBidi='isolate';b.style.whiteSpace='nowrap';
        b.textContent=part;st.appendChild(b);
      }else{
        st.appendChild(document.createTextNode(part));
      }
    });
    const an=document.createElement('div');
    an.style.cssText='margin-top:6px;color:#0a6b2f;display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-start';
    const lab=document.createElement('span');lab.textContent='الإجابة:';
    const val=document.createElement('span');
    val.dir='auto';val.style.unicodeBidi='isolate';val.style.fontWeight='700';
    val.textContent=String((q.options||[])[q.answer]||'');
    an.appendChild(lab);an.appendChild(val);
    c.appendChild(les);c.appendChild(st);c.appendChild(an);
    wrap.appendChild(c);
  });
  sheet.appendChild(wrap);
  window.print();
  return true;
}
/* which questions the review list is showing right now */
var revLF='';
function revFilterMode(){
  const l=$('#reviewList');
  if(!l)return 'all';
  if(l.classList.contains('onlyWrong'))return 'wrong';
  if(l.classList.contains('onlyFlag'))return 'flag';
  return 'all';
}
function revFilterLabel(){
  const m=revFilterMode();
  return m==='wrong'?'غلطي بس':m==='flag'?'علّمتها':'كل الأسئلة';
}
function revFilteredIndexes(){
  if(!E||!E.qs)return [];
  const m=revFilterMode(),out=[];
  const _lks=[...new Set(E.qs.map(q=>String(q.lesson||'')))];
  const _want=(typeof revLF==='string'&&revLF!=='')?Number(revLF):-1;
  E.qs.forEach((q,i)=>{
    if(_want>=0&&_lks.indexOf(String(q.lesson||''))!==_want)return;
    const ok=E.ans[i]===q.answer;
    if(m==='wrong'&&ok)return;
    if(m==='flag'&&!(E.flags&&E.flags[i]))return;
    out.push(i);
  });
  return out;
}
/* what the current correction filter shows, in words */
function revFilterSummary(){
  if(typeof E==='undefined'||!E||!E.qs)return '';
  const m=revFilterMode();
  const lkOn=(typeof revLF==='string'&&revLF!=='');
  if(m==='all'&&!lkOn)return '';
  const idxs=revFilteredIndexes();
  if(!idxs.length)return '';
  const okN=idxs.filter(i=>E.ans&&E.ans[i]===E.qs[i].answer).length;
  const badN=idxs.length-okN;
  let what='';
  if(lkOn){
    const lks=[...new Set(E.qs.map(q=>String(q.lesson||'')))];
    const k=lks[Number(revLF)];
    if(k!==undefined)what='درس '+String(lessonLabels([k])[k]||k);
  }
  if(m==='wrong')what=(what?what+'، ':'')+'غلطي بس';
  if(m==='flag')what=(what?what+'، ':'')+'علّمتها';
  return 'الفلتر: '+what+' — '+cntPhrase(idxs.length,'سؤال واحد','سؤالين','أسئلة','سؤالًا')+'، منهم '+ar(okN)+' صح و'+ar(badN)+' غلط (الدرجة فوق للامتحان كله)';
}
/* with a lesson chip active, offer the student that lesson's own mistakes as an exam */
function revMistSync(){
  const bar=document.getElementById('revBar');
  if(!bar||!bar.parentNode)return;
  let b=document.getElementById('revMistLesson');
  const lkOn=(typeof revLF==='string'&&revLF!=='');
  let nt0=document.getElementById('revMistNote');
  if(!lkOn){if(b)b.style.display='none';if(nt0)nt0.style.display='none';return;}
  const lks=[...new Set(E.qs.map(q=>String(q.lesson||'')))];
  const title=lks[Number(revLF)]||'';
  const l=LESSONS.find(x=>x.title===title);
  const pool=l?mistPool().filter(q=>q.lesson===l.title):[];
  const n=Math.min(examSize(),pool.length);
  let nt=document.getElementById('revMistNote');
  if(!nt){
    nt=document.createElement('div');nt.id='revMistNote';
    nt.style.cssText='grid-column:1/-1;font-size:12px;line-height:1.6;color:var(--muted);margin:-4px 0 8px;padding:0 2px;direction:rtl';
  }
  if(!b&&n){
    b=document.createElement('button');b.type='button';b.id='revMistLesson';
    b.style.cssText='grid-column:1/-1;justify-self:start;padding:8px 13px;border-radius:999px;font-size:12.5px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.35);background:rgba(255,255,255,.03);color:#f5f1e6;margin:0 0 2px';
  }
  const sum=document.getElementById('revSum');
  const anchor=(sum&&sum.parentNode)?sum:bar;
  if(b&&!b.parentNode)anchor.parentNode.insertBefore(b,anchor.nextSibling);
  if(nt&&!nt.parentNode)anchor.parentNode.insertBefore(nt,(b&&b.parentNode)?b.nextSibling:anchor.nextSibling);
  if(!n){
    if(b)b.style.display='none';
    nt.style.display='';nt.textContent='مفيش أخطاء محفوظة في الدرس ده — تمام';
    return;
  }
  b.style.display='';
  b.textContent='امتحن أخطائي المحفوظة في الدرس ده ('+ar(n)+')';
  b.onclick=()=>{if(l)startExam('mistakes:'+l.key,l);};
  nt.style.display='';
  nt.textContent='من كل امتحاناتك المحفوظة في دفتر الأخطاء، مش الامتحان اللي فوق';
}
/* the correction sheet as plain text: same numbers as the printed sheet */
function correctionText(){
  if(!E||!E.qs||!E.qs.length)return '';
  const rec=E.result||null;
  const score=rec?rec.score:E.ans.filter((a,i)=>a===E.qs[i].answer).length;
  const total=rec?rec.total:E.qs.length;
  const out=['تصحيح الامتحان — '+String(E.title||'')];
  out.push([subLabelNow(),(S.name||'الطالب').trim(),ARDATE(rec&&rec.date?rec.date:Date.now())].filter(Boolean).join(' · '));
  out.push('الدرجة: '+ar(score)+' من '+ar(total)+'، '+ar(total?Math.round(score/total*100):0)+'٪'+(revFilterSummary()?' (الامتحان كله)':''));
  const idxs=revFilteredIndexes();
  if(!idxs.length)return '';
  if(revFilterSummary())out.push('\u2066'+revFilterSummary()+'\u2069');
  if(new Set(E.qs.map(q=>String(q.lesson||''))).size>1){
    const lk2=[...new Set(idxs.map(i=>String(E.qs[i].lesson||'')))];
    const lab2=lessonLabels(lk2);
    out.push('');
    out.push('الدروس:');
    lk2.forEach((k,n)=>out.push('\u2066'+ar(n+1)+' · '+(lab2[k]||k)+'\u2069'));
    const gp2=new Map();
    idxs.forEach(i=>{const q=E.qs[i];const k=String(q.lesson||'');if(!gp2.has(k))gp2.set(k,{n:0,ok:0});const g=gp2.get(k);g.n++;if(E.ans&&E.ans[i]===q.answer)g.ok++;});
    const br2=[...gp2.entries()].map(([k,g])=>({k:lab2[k]||k,n:g.n,ok:g.ok,pct:Math.round(g.ok/g.n*100)})).sort((a,b)=>a.pct-b.pct||a.k.localeCompare(b.k));
    out.push('نتيجتك في كل درس:');
    br2.forEach(r=>out.push('\u2066'+r.k+' — '+ar(r.ok)+' من '+ar(r.n)+'، '+ar(r.pct)+'٪'+'\u2069'));
  }
  const multiLesson=new Set(E.qs.map(q=>String(q.lesson||''))).size>1;
  const lk=[...new Set(idxs.map(i=>String(E.qs[i].lesson||'')))];
  idxs.forEach(i=>{
    const q=E.qs[i];
    const ai=(E.ans&&E.ans[i]>=0)?E.ans[i]:-1;
    const ok=ai===q.answer;
    out.push('');
    out.push(ar(i+1)+') '+String(q.stem||'').trim()+' '+(ok?'✓':'✗'));
    if(multiLesson)out.push('   الدرس: '+ar(lk.indexOf(String(q.lesson||''))+1)+' · '+(lessonLabels(lk)[String(q.lesson||'')]||String(q.lesson||'')));
    out.push('   إجابتك: '+(ai>=0?String(((q.options||[])[ai])||'—'):'—'));
    if(!ok)out.push('   الصح: '+String(((q.options||[])[q.answer])||'—'));
  });
  return out.join('\n');
}
/* "Lesson 1 · Social Media and Self-Image" -> "Lesson 1"; "الدرس ١: نص ..." -> "الدرس ١" */
function shortLesson(t){
  const s=String(t||'');
  const i=s.indexOf('·'), j=s.indexOf(':');
  let head=s;
  if(i>0)head=s.slice(0,i).trim();
  else if(j>0)head=s.slice(0,j).trim();
  const m=head.match(/^(?:Lesson|Unit)\s*(\d+)/i);
  if(m)return 'L'+m[1];
  return head;
}
/* the lesson number repeats in every unit, so it cannot identify a lesson on its own */
function lessonNo(t){
  const m=String(t||'').match(/(?:Lesson|الدرس)\s*([0-9٠-٩]+)/);
  return m?m[1]:'';
}
function lessonTopic(t){
  const s=String(t||'');
  const i=s.indexOf('·'), j=s.indexOf(':');
  const k=i>0?i:(j>0?j:-1);
  return k>0?s.slice(k+1).trim():s;
}
function lessonLabels(keys){
  const out={};
  keys.forEach(k=>{out[k]=lessonNo(k)?lessonTopic(k):k;});
  return out;
}
function printExamCorrection(){
  if(!E||!E.qs||!E.qs.length)return false;
  const rec=E.result||null;
  const score=rec?rec.score:E.ans.filter((a,i)=>a===E.qs[i].answer).length;
  const total=rec?rec.total:E.qs.length;
  const sheet=printSheetNode();sheet.textContent='';
  const h=document.createElement('h1');h.textContent='تصحيح الامتحان';sheet.appendChild(h);
  const sb=document.createElement('div');
  sb.dir='auto';sb.style.cssText='font-size:12.5px;color:#333;margin:0 0 8px;unicode-bidi:isolate';
  sb.textContent=E.title||'';sheet.appendChild(sb);
  const meta=document.createElement('p');meta.className='meta';
  meta.textContent=(S.name||'الطالب').trim()+' · '+subLabelNow()+' · '+ARDATE(rec&&rec.date?rec.date:Date.now())+' · '+
    ar(score)+' من '+ar(total)+'، '+ar(total?Math.round(score/total*100):0)+'٪'+(revFilterSummary()?' (الامتحان كله)':'');
  sheet.appendChild(meta);
  const idxs=revFilteredIndexes();
  if(!idxs.length)return false;
  const multiLesson=new Set(E.qs.map(q=>String(q.lesson||''))).size>1;
  const lk=[...new Set(idxs.map(i=>String(E.qs[i].lesson||'')))];
  if(revFilterSummary()){
    const fl=document.createElement('p');fl.className='meta';fl.style.marginTop='-6px';
    fl.dir='auto';fl.style.unicodeBidi='isolate';
    fl.textContent=revFilterSummary();
    sheet.appendChild(fl);
  }
  if(multiLesson){
    const lg=document.createElement('div');
    lg.style.cssText='margin:0 0 8px;font-size:11.5px;line-height:1.75';
    const lh=document.createElement('div');lh.style.fontWeight='700';lh.textContent='الدروس:';
    lg.appendChild(lh);
    const lab2=lessonLabels(lk);
    lk.forEach((k,n)=>{
      const d=document.createElement('div');d.dir='auto';d.style.unicodeBidi='isolate';
      d.textContent=ar(n+1)+' · '+(lab2[k]||k);
      lg.appendChild(d);
    });
    sheet.appendChild(lg);
  }
  if(multiLesson){
    const gp=new Map();
    idxs.forEach(i=>{
      const q=E.qs[i];
      const k=String(q.lesson||'');
      if(!gp.has(k))gp.set(k,{n:0,ok:0});
      const g=gp.get(k);g.n++;
      if(E.ans[i]===q.answer)g.ok++;
    });
    const labs=lessonLabels([...gp.keys()]);
    const br=[...gp.entries()].map(([k,g])=>({k:labs[k]||k,n:g.n,ok:g.ok,pct:Math.round(g.ok/g.n*100)}))
      .sort((a,b)=>a.pct-b.pct||a.k.localeCompare(b.k));
    const bl=document.createElement('div');
    bl.style.cssText='margin:0 0 8px;font-size:11.5px;line-height:1.7';
    const bt=document.createElement('div');bt.style.fontWeight='700';bt.textContent='نتيجتك في كل درس';
    bl.appendChild(bt);
    br.forEach(r=>{
      const d=document.createElement('div');d.dir='auto';d.style.unicodeBidi='isolate';
      d.textContent=r.k+' — '+ar(r.ok)+' من '+ar(r.n)+'، '+ar(r.pct)+'٪';
      bl.appendChild(d);
    });
    sheet.appendChild(bl);
  }
  const tbl=document.createElement('table');
  tbl.style.tableLayout='fixed';tbl.style.width='100%';
  const cg=document.createElement('colgroup');
  const colW=multiLesson?['24px','40px','44%','17%','17%','22px']:['28px','52%','22%','22%','24px'];
  colW.forEach(w=>{const col=document.createElement('col');col.style.width=w;cg.appendChild(col);});
  tbl.appendChild(cg);
  const th=document.createElement('thead');
  /* a caption row inside thead: it repeats on every printed page, so a loose
     sheet still says which exam, whose, and the score it came from */
  const capr=document.createElement('tr');
  const capc=document.createElement('th');
  capc.colSpan=multiLesson?6:5;capc.dir='auto';
  capc.style.cssText='background:#fff;text-align:right;font-weight:700;font-size:11.5px;padding:4px 8px;unicode-bidi:isolate';
  capc.textContent=String(E.title||'')+' · '+(S.name||'الطالب').trim()+' · '+ar(score)+' من '+ar(total)+
    '، '+ar(total?Math.round(score/total*100):0)+'٪'+(revFilterSummary()?' (الامتحان كله)':'');
  capr.appendChild(capc);th.appendChild(capr);
  const thr=document.createElement('tr');
  const headCols=multiLesson?['#','الدرس','السؤال','إجابتك','الإجابة الصحيحة','']:['#','السؤال','إجابتك','الإجابة الصحيحة',''];
  headCols.forEach((t,i)=>{
    const c=document.createElement('th');c.textContent=t;
    if(multiLesson&&i===1)c.style.fontSize='11px';
    thr.appendChild(c);
  });
  th.appendChild(thr);tbl.appendChild(th);
  const tb=document.createElement('tbody');
  idxs.forEach(i=>{
    const q=E.qs[i];
    const tr=document.createElement('tr');
    tr.style.breakInside='avoid';tr.style.pageBreakInside='avoid';
    const ok=E.ans[i]===q.answer;
    const cell=(txt,dirAuto)=>{const td=document.createElement('td');
      if(dirAuto){td.dir='auto';td.style.unicodeBidi='isolate';}
      td.textContent=txt;return td;};
    tr.appendChild(cell(ar(i+1)));
    if(multiLesson)tr.appendChild(cell(ar(lk.indexOf(String(q.lesson||''))+1),true));
    tr.appendChild(cell(String(q.stem||''),true));
    const ai=(E.ans&&E.ans[i]>=0)?E.ans[i]:-1;
    tr.appendChild(cell(ai>=0?String(((q.options||[])[ai])||'—'):'—',true));
    tr.appendChild(cell(String(((q.options||[])[q.answer])||'—'),true));
    const v=document.createElement('td');
    v.textContent=ok?'✓':'✗';v.style.color=ok?'#0a6b2f':'#b00020';v.style.fontWeight='700';
    tr.appendChild(v);
    tb.appendChild(tr);
  });
  tbl.appendChild(tb);sheet.appendChild(tbl);
  window.print();return true;
}
function printTodayCards(){return printMistCards(todayMistPool(),'بطاقات غلطات النهاردة');}
function printHardCards(){return printMistCards(hardMistPool(),'بطاقات أصعب الأسئلة');}
function histCsvText(rows){
  const sub=subLabelNow();
  const pad=n=>String(n).padStart(2,'0');
  const out=[['التاريخ','المادة','الامتحان','النوع','الدرجة','من','النسبة','رقم الشهادة'].map(csvCell).join(',')];
  rows.forEach(r=>{
    const d=new Date(r.date);
    const ds=d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())+' '+pad(d.getHours())+':'+pad(d.getMinutes());
    out.push([ds,sub,r.title,examKind(r),r.score,r.total,pctOf(r),r.serial||''].map(csvCell).join(','));
  });
  return '\ufeff'+out.join('\r\n')+'\r\n';
}
function renderHist(){
  const list=$('#histList');if(!list)return;
  const host=list.parentNode;
  let ctl=$('#histCtl');
  if(!ctl){
    ctl=document.createElement('div');ctl.id='histCtl';
    ctl.style.cssText='display:flex;flex-direction:column;gap:8px;margin:14px 0 2px';
    host.insertBefore(ctl,list);
  }
  if(!S.attempts.length){
    ctl.innerHTML='';
    list.innerHTML='<div class="empty">لم تؤدِّ أي امتحان بعد.<br>ابدأ بامتحان من درس في الرئيسية.</div>';
    return;
  }
  ctl.innerHTML='<div style="position:relative">'+
    '<input id="histQ" type="search" dir="auto" placeholder="دوّر باسم الدرس أو الامتحان" autocomplete="off" spellcheck="false" '+
    'style="width:100%;box-sizing:border-box;padding:11px 13px;padding-left:40px;border-radius:13px;border:1px solid rgba(232,200,122,.18);background:rgba(255,255,255,.03);color:#f5f1e6;font-family:inherit;font-size:13px">'+
    '<button id="histQx" type="button" aria-label="امسح البحث" style="display:none;position:absolute;top:50%;transform:translateY(-50%);left:8px;width:26px;height:26px;border-radius:50%;border:0;background:rgba(255,255,255,.08);color:#cfc9bb;font-size:13px;line-height:1;align-items:center;justify-content:center;padding:0;cursor:pointer">✕</button>'+
    '</div>'+
    '<div id="histChips" style="display:flex;gap:8px;flex-wrap:wrap"></div>'+
    '<div id="histRange" style="display:flex;gap:8px;flex-wrap:wrap"></div>'+
    '<div id="histKind" style="display:flex;gap:8px;flex-wrap:wrap"></div>'+
    '<div id="histLesson" style="display:flex;gap:8px;flex-wrap:wrap"></div>';
  const qEl=$('#histQ');qEl.value=HIST_Q;
  if(!document.getElementById('histQxStyle')){const _st=document.createElement('style');_st.id='histQxStyle';_st.textContent='#histQ::-webkit-search-cancel-button{-webkit-appearance:none;display:none}';document.head.appendChild(_st);}
  const qx=$('#histQx');
  const syncQx=()=>{if(qx)qx.style.display=(qEl.value&&qEl.value.trim())?'flex':'none';};
  qEl.oninput=()=>{HIST_Q=qEl.value;syncQx();renderHistRows();};
  if(qx)qx.onclick=()=>{qEl.value='';HIST_Q='';syncQx();renderHistRows();qEl.focus();};
  syncQx();
  const cb=$('#histChips');
  [['new','الأحدث'],['hi','الأعلى نتيجة'],['lo','الأقل نتيجة']].forEach(c=>{
    const b=document.createElement('button');b.type='button';b.textContent=c[1];
    b.style.cssText=histChipStyle(c[0]===HIST_SORT);
    b.onclick=()=>{HIST_SORT=c[0];LS.set('imt_hsort',c[0]);renderHist();};
    cb.appendChild(b);
  });
  const rb=$('#histRange');
  if(rb){
    const nowMs=Date.now();
    const hb=histBase();const nIn=ms=>hb.filter(r=>r&&r.date&&r.date>=nowMs-ms).length;
    [['all','الكل',hb.length],['7','آخر ٧ أيام',nIn(7*86400000)],['30','آخر ٣٠ يوم',nIn(30*86400000)]].forEach(c=>{
      const b=document.createElement('button');b.type='button';
      b.textContent=c[1]+' ('+ar(c[2])+')';
      b.style.cssText=histChipStyle(c[0]===HIST_RANGE)+(!c[2]&&c[0]!==HIST_RANGE?'opacity:.45;border-color:rgba(232,200,122,.10);':'');
      b.onclick=()=>{HIST_RANGE=c[0];LS.set('imt_hrange',c[0]);renderHist();};
      rb.appendChild(b);
    });
  }
  const kb=$('#histKind');
  if(kb){
    const hb=histBase();const nk=g=>hb.filter(r=>r&&kindGroup(r)===g).length;
    [['all','الكل',hb.length],['lesson','دروس',nk('lesson')],['unit','وحدات',nk('unit')],
     ['final','شامل',nk('final')],['mist','أخطاء',nk('mist')],['quick','تحدي',nk('quick')]].forEach(c=>{
      const b=document.createElement('button');b.type='button';
      b.textContent=c[1]+' ('+ar(c[2])+')';
      b.style.cssText=histChipStyle(c[0]===HIST_KIND)+(!c[2]&&c[0]!==HIST_KIND?'opacity:.45;border-color:rgba(232,200,122,.10);':'');
      b.onclick=()=>{HIST_KIND=c[0];LS.set('imt_hkind',c[0]);renderHist();};
      kb.appendChild(b);
    });
  }
  const lbx=$('#histLesson');
  if(lbx){
    const have=LESSONS.filter(l=>S.attempts.some(r=>r&&r.scope===l.key));
    if(HIST_LF&&!have.some(l=>l.key===HIST_LF))HIST_LF='';
    if(have.length>1){
      const keep=HIST_LF;HIST_LF='';const othr=histRows();HIST_LF=keep;
      const mkb=(label,val,cnt)=>{
        const b=document.createElement('button');b.type='button';
        b.textContent=label+' ('+ar(cnt)+')';
        b.dir='auto';b.style.unicodeBidi='isolate';
        b.style.cssText=histChipStyle(HIST_LF===val)+'unicode-bidi:isolate;max-width:100%;font-size:11.5px;padding:5px 10px;'+(cnt===0&&HIST_LF!==val?'opacity:.45;border-color:rgba(232,200,122,.10);':'');
        b.onclick=()=>{HIST_LF=val;renderHist();};
        lbx.appendChild(b);
      };
      mkb('كل الدروس','',othr.length);
      have.forEach(l=>mkb(String(lessonLabels([l.title])[l.title]||l.title),l.key,othr.filter(r=>r&&r.scope===l.key).length));
    }else HIST_LF='';
  }
  [['histChips','الترتيب'],['histRange','الفترة'],['histKind','النوع'],['histLesson','الدرس']].forEach(a=>{
    const el=document.getElementById(a[0]);if(!el||!el.children.length)return;
    const t=document.createElement('div');t.className='histRowLbl';t.textContent=a[1];
    t.style.cssText='font-size:11px;color:var(--muted);margin:2px 2px -4px;';
    el.parentNode.insertBefore(t,el);
  });
  const clr=document.createElement('button');
  clr.type='button';clr.id='histClear';clr.textContent='امسح كل النتائج';
  clr.style.cssText='align-self:flex-start;margin-top:4px;padding:7px 12px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(255,120,120,.35);background:rgba(255,90,90,.06);color:#ff9a9a';
  clr.onclick=()=>{
    if(!confirm(HIST_LF?'ده هيمسح كل النتائج في كل الدروس ('+ar(S.attempts.length)+' نتيجة)، مش درس '+histLessonName()+' بس. مش هينفع ترجعها. دفتر الأخطاء هيفضل زي ما هو.':'هل تريد مسح كل النتائج؟ مش هينفع ترجعها. دفتر الأخطاء هيفضل زي ما هو.'))return;
    S.attempts=[];save();
    $('#histSub').textContent='لا محاولات بعد';
    renderHist();renderHome();
  };
  const bar=document.createElement('div');
  bar.id='histBar';
  bar.style.cssText='display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:4px';
  clr.style.alignSelf='auto';clr.style.marginTop='0';
  ctl.appendChild(bar);bar.appendChild(clr);
  const exp=document.createElement('button');
  exp.type='button';exp.id='histCsv';exp.textContent='تصدير CSV';exp.title='بيصدّر اللي ظاهر بعد البحث وفلتر الفترة والنوع';
  exp.style.cssText='padding:7px 12px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
  const flash=msg=>{if(!exp._t0)exp._t0=exp.textContent;exp.textContent=msg;clearTimeout(exp._t);exp._t=setTimeout(()=>{exp.textContent=exp._t0;},2200);};
  const copyTxt=t=>{
    try{
      const ta=document.createElement('textarea');ta.value=t;ta.style.cssText='position:fixed;left:-9999px;top:0';
      document.body.appendChild(ta);ta.focus();ta.select();document.execCommand('copy');document.body.removeChild(ta);return true;
    }catch(e){return false;}
  };
  exp.onclick=()=>{
    const rows=histRows();
    if(!rows.length){flash('مفيش نتايج تتصدّر');return;}
    const txt=histCsvText(rows);
    let ok=false;
    try{
      const blob=new Blob([txt],{type:'text/csv;charset=utf-8'});
      const url=URL.createObjectURL(blob);
      const a=document.createElement('a');
      a.href=url;a.download='emtehen-results-'+new Date().toISOString().slice(0,10)+'.csv';
      document.body.appendChild(a);a.click();
      setTimeout(()=>{URL.revokeObjectURL(url);if(a.parentNode)a.parentNode.removeChild(a);},2000);
      ok=true;
    }catch(e){ok=false;}
    if(ok){flash('اتنزّل ✓');}
    else if(copyTxt(txt)){flash('اتنسخ ✓');}
    else{flash('مش متاح هنا');}
  };
  const pbtn=document.createElement('button');
  pbtn.type='button';pbtn.id='histPrint';pbtn.textContent='اطبع سجل النتائج';pbtn.title='نسخة منسّقة للورق من النتائج الظاهرة';
  pbtn.style.cssText='padding:7px 12px;border-radius:999px;font-size:12px;cursor:pointer;font-family:inherit;border:1px solid rgba(232,200,122,.45);background:rgba(232,200,122,.10);color:#f7e7a8;unicode-bidi:plaintext';
  pbtn.onclick=()=>{
    if(printResults())return;
    const t0=pbtn.textContent;pbtn.textContent='مفيش نتايج تطبع';
    setTimeout(()=>{pbtn.textContent=t0;},2200);
  };
  bar.appendChild(pbtn);
  bar.appendChild(exp);
  renderHistRows();
}
$('#histBtn').onclick=()=>{
  $('#histSub').textContent=S.attempts.length?ar(S.attempts.length)+' محاولة محفوظة':'لا محاولات بعد';
  renderHist();go('history');
};
$$('[data-back]').forEach(b=>b.onclick=()=>{const s=document.body.dataset.scr;if(s==='history'){renderHome();go('home');}else go('home');});

/* ================= boot ================= */
load();initWelcome();
applyFS();
if($('#fsBtn'))$('#fsBtn').onclick=cycleFS;
initSearch();
/* reopen in the subject the student used last, so an open exam can be resumed */
const LAST=LS.get('imt_last','');
if(LAST&&SUBLABEL[LAST]){ACTIVE=LAST;buildBank(LAST);load();
  $('#subTag').textContent=SUBLABEL[LAST];$('#subWho').textContent=SUBLABEL[LAST];$('#certWhoSub').textContent=SUBLABEL[LAST];
}
if(S.name){renderHome();go('home');}
window.addEventListener('pagehide',()=>{saveLive();});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')saveLive();});

/* ================= subject picker ================= */
function renderSubjects(){
  const g=$('#subGrid');if(!g)return;
  $('#subName').textContent=S.name||'طالب';
  $('#subAv').textContent=(S.name||'ط').trim().charAt(0);
  const intro=$('#subIntro');
  if(intro)intro.textContent=ar(SUBMETA.length)+' مواد في تطبيق واحد: '+ar(BANK_ALL.length)+' سؤالًا. كل مادة ليها دروسها وبنك أسئلتها وامتحاناتها وشهادتها.';
  g.innerHTML='';
  SUBMETA.forEach(meta=>{
    const n=BANK_ALL.filter(q=>q.subject===meta.key).length;
    const done=LS.get('imt_att_'+meta.key,[]);
    const best=done.length?Math.max(...done.map(pctOf)):null;
    /* how many of this subject's lessons have at least one real attempt */
    const seen={};
    done.forEach(a=>{const k=String((a&&a.key)||'');if(k.indexOf('lesson:')!==0)return;const p=k.slice(7).split(':');if(p.length>1)seen[p[0]]=1;});
    const doneN=Object.keys(seen).length,tot=meta.lessons||0;
    const lw=(tot>=3&&tot<=10)?'دروس':'درسًا';
    const pc=tot?Math.min(100,Math.round(doneN/tot*100)):0;
    const d=document.createElement('div');
    d.className='subcard';
    d.innerHTML='<b>'+meta.label+'</b><span>'+ar(meta.lessons)+' '+lw+' · '+ar(n)+' سؤالًا</span>'+
      (doneN>0?'<div class="sprog"><div class="fill" style="width:'+pc+'%"></div></div>'+
        '<span class="spnote">خلصت '+ar(doneN)+' من '+ar(tot)+' '+lw+'</span>':'')+
      '<i>'+(best!==null?ar(best)+'٪ أفضل نتيجة':'ابدأ')+'</i>';
    d.onclick=()=>pickSubject(meta.key);
    g.appendChild(d);
  });
  wireGlobalSearch();
}
function pickSubject(key){
  ACTIVE=key;LS.set('imt_last',key);buildBank(key);load();
  const qi=$('#qSearch'),qr=$('#qResults');
  if(qi)qi.value='';if(qr)qr.innerHTML='';
  const label=SUBLABEL[key]||'';
  const meta=SUBMETA.find(s=>s.key===key)||{};
  $('#subTag').textContent=label;
  $('#subWho').textContent=label;
  $('#certWhoSub').textContent=label;
  if($('#subNote')&&meta.note)$('#subNote').textContent=meta.note+' — يعمل بدون إنترنت، وكل شيء محفوظ على جهازك.';
  renderHome();go('home');
}
$('#subsBtn').onclick=()=>{renderSubjects();go('subjects');};


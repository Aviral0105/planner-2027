"use strict";
/* ================= constants ================= */
const OFF=[3,7,21];
const TRACK={fs:"Full-stack",ml:"CS & design",cs:"CS + design",proj:"Project",career:"Career",cert:"Certification",dsa:"DSA"};
const DIFF={B:"Basic",P:"Pattern",E:"Easy",M:"Medium",H:"Hard"};
const KIND={learn:"Learn",quiz:"Quiz",practice:"Practice",design:"Mock design",course:"Course",gap:"Gap",build:"Build",extra:"My extra"};
const STAGES=["Target","Applied","OA","Interview","Offer","Rejected"];
const DOCS={dsa:"progress/dsa",ml:"progress/v5cs",fs:"progress/v5fs",extra:"progress/extra",tasks:"progress/tasks",habits:"progress/habits",apps:"progress/apps",set:"progress/settings",custom:"progress/custom"};
const LIMIT="2028-06-30";
const XP={P:3,B:5,E:10,M:20,H:35,rev:4,mlHour:10,fs:80,cs:80,proj:150,career:50,cert:200,q:5,g:5,x:10,r:5,custom:10,perfect:50,out:2,applied:10,interview:50,offer:300};
const LV_K=14; /* level L needs LV_K*L*L total XP */
const RANKS=[[0,"Fresher"],[5,"Bug Hunter"],[10,"Array Ace"],[15,"Recursion Ronin"],[20,"Tree Climber"],[25,"Graph Explorer"],[30,"DP Sorcerer"],[35,"System Architect"],[40,"Offer Magnet"]];
const WORLD_ICON=["🌱","🧮","🗺️","🔎","🔤","🔗","🌀","⚡","🧱","🪟","⛰️","💰","🌳","🌲","🕸️","🧙","🔠","👑"];

/* ================= state ================= */
let DATA=null,STEPS=[],MODS=[];
const S={dsa:{},ml:{},fs:{},extra:{},tasks:{},habits:{},apps:[],set:{off:{},satExtra:false,internStart:null,mode:"balanced"},custom:{}};
const UI={sel:null,month:null,filter:"all",q:"",open:{},mlopen:{},fsopen:{},appForm:false,delArm:null,topic:"p2",backup:false,editC:null,rtOpen:null,exForm:false};
let db=null;const dirty={},inflight={},timers={},loaded={};let lastPlanStr=null,planTimer=null,planReady=false;let CACHE=null,GCACHE=null;

/* ================= dates ================= */
const pad=n=>String(n).padStart(2,"0");
const parse=s=>{const[y,m,d]=s.split("-").map(Number);return new Date(Date.UTC(y,m-1,d));};
const iso=d=>d.getUTCFullYear()+"-"+pad(d.getUTCMonth()+1)+"-"+pad(d.getUTCDate());
const addDays=(s,n)=>{const d=parse(s);d.setUTCDate(d.getUTCDate()+n);return iso(d);};
const diffDays=(a,b)=>Math.round((parse(b)-parse(a))/864e5);
const dow=s=>parse(s).getUTCDay();
const todayISO=()=>{const n=new Date();return n.getFullYear()+"-"+pad(n.getMonth()+1)+"-"+pad(n.getDate());};
const fmt=(s,o)=>s?parse(s).toLocaleDateString("en-IN",Object.assign({timeZone:"UTC"},o||{day:"numeric",month:"short"})):"—";
const fmtY=s=>fmt(s,{day:"numeric",month:"short",year:"numeric"});
const fmtLong=s=>fmt(s,{weekday:"long",day:"numeric",month:"long"});
const mondayOf=s=>addDays(s,-((dow(s)+6)%7));
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const internStart=()=>S.set.internStart||DATA.internStart;
const liveStart=()=>{const t=todayISO();return t<DATA.start?DATA.start:t;};
const clampSel=s=>s<DATA.start?DATA.start:(s>LIMIT?LIMIT:s);
const nowDay=()=>{const t=todayISO();return t<DATA.start?DATA.start:t;};

/* ================= scheduler ================= */
function dayType(d,ignoreOff){
  if(!ignoreOff&&S.set.off&&S.set.off[d])return"off";
  const w=dow(d);if(w===0)return"sun";
  if(DATA.exam&&d>=DATA.exam[0]&&d<=DATA.exam[1])return"exam";
  if(w===6)return"sat";
  if(d<DATA.exam[0])return"prep";
  return d<internStart()?"full":"intern";
}
function cap(kind,d,ignoreOff){
  const t=dayType(d,ignoreOff);const c=DATA.cap[kind];
  if(t==="off"||t==="sun"||t==="exam")return 0;
  if(kind==="dsa"){if(t==="sat")return S.set.satExtra?c.satExtra:0;return c[t]||0;}
  return c[t]||0;
}
function sheetItems(kind){const base=kind==="ml"?DATA.ml:DATA.fs;const map=S[kind];
  const ex=Object.entries(S.extra).filter(([,e])=>e&&e.track===kind).sort((a,b)=>(a[1].added||"")<(b[1].added||"")?-1:1)
    .map(([id,e])=>({id,sec:"X",secName:"My extra learning",title:e.title,w:+e.w||1,kind:"extra",pos:e.pos}));
  const out=base.slice();const nexts=ex.filter(e=>e.pos==="next"),ends=ex.filter(e=>e.pos!=="next");
  if(nexts.length){let i=out.findIndex(it=>!(map[it.id]&&(map[it.id].d||map[it.id].k)));if(i<0)i=out.length;out.splice(i,0,...nexts);}
  return out.concat(ends);}
function secsOf(items){const seen={},out=[];for(const m of items)if(!seen[m.sec]){seen[m.sec]=1;out.push({sec:m.sec,name:m.secName});}return out;}
function layout(items,kind,doneMap,baseline,from){
  const out={},cont={};let start=baseline?DATA.start:liveStart();if(from&&from>start)start=from;let used0=0;let queue=[];
  for(const it of items){const x=doneMap[it.id]||{};
    if(it.opt&&!x.d&&!x.inc)continue;
    if(baseline){queue.push(it);continue;}
    if(x.k&&!x.d)continue;
    if(x.d&&x.d<start)out[it.id]=x.d;
    else if(x.d===start){out[it.id]=start;used0+=it.w;}
    else queue.push(it);}
  let i=0,d=start,first=true,debt=0,debtId=null;
  while((i<queue.length||debt>0.01)&&d<=LIMIT){
    const c=cap(kind,d,baseline);let room=c-(first?used0:0);
    if(c>0&&debt>0.01){(cont[d]=cont[d]||[]).push(debtId);const pay=Math.min(debt,Math.max(room,0));debt-=pay;room-=pay;}
    while(i<queue.length&&c>0&&room>0.01&&debt<=0.01){const it=queue[i];
      if(it.w<=room+0.26){out[it.id]=d;room-=it.w;i++;}
      else if(room>=Math.min(1,c*0.5)){out[it.id]=d;debt=it.w-room;debtId=it.id;room=0;i++;}
      else break;}
    d=addDays(d,1);first=false;}
  Object.defineProperty(out,"_cont",{value:cont,enumerable:false});
  return out;
}
function chainLayout(ignoreOff){const res={};
  for(const ch of DATA.chains){let d=DATA.start;
    for(const m of ch.modules){let need=m.days,start=null,last=null;
      while(need>0&&d<=LIMIT){const t=dayType(d,ignoreOff);const ok=m.unit==="wd"?(t==="prep"||t==="full"||t==="intern"):t==="sat";
        if(ok){if(!start)start=d;last=d;need--;}d=addDays(d,1);}
      res[m.id]={start,end:last};}}
  return res;}
function careerDates(){const is=internStart();
  return DATA.career.map(c=>{const r=s=>s==="INTERN"?is:s.startsWith("INTERN+")?addDays(is,+s.slice(7)):s;return Object.assign({},c,{start:r(c.start),end:r(c.end)});});}
function compute(){
  const key=JSON.stringify([S.dsa,S.ml,S.fs,S.extra,S.set,liveStart()]);
  if(CACHE&&CACHE.key===key)return CACHE;
  const live=layout(DATA.problems,"dsa",S.dsa,false),base=layout(DATA.problems,"dsa",{},true);
  const ML=sheetItems("ml"),FSI=sheetItems("fs");
  const mlLive=layout(ML,"ml",S.ml,false),mlBase=layout(DATA.ml,"ml",{},true);
  const p2=m=>m?addDays(m,1):null;
  const fsLive=layout(FSI,"fs",S.fs,false,p2(maxDate(mlLive))),fsBase=layout(DATA.fs,"fs",{},true,p2(maxDate(mlBase)));
  const ch=chainLayout(false);const byDate={},mlByDate={};
  for(const p of DATA.problems){const d=live[p.id];if(d)(byDate[d]=byDate[d]||[]).push(p);}
  for(const m of ML){const d=mlLive[m.id];if(d)(mlByDate[d]=mlByDate[d]||[]).push(m);}
  const fsByDate={};for(const m of FSI){const d=fsLive[m.id];if(d)(fsByDate[d]=fsByDate[d]||[]).push(m);}
  const addCont=(live,byD,items)=>{const byId={};for(const m of items)byId[m.id]=m;for(const[d,ids]of Object.entries(live._cont||{}))for(const id of ids){const L=(byD[d]=byD[d]||[]);if(!L.includes(byId[id]))L.unshift(byId[id]);}};
  addCont(mlLive,mlByDate,ML);addCont(fsLive,fsByDate,FSI);
  const mods=MODS.map(m=>Object.assign({},m,ch[m.id]));
  CACHE={key,live,base,mlLive,mlBase,fsLive,fsBase,byDate,mlByDate,fsByDate,ML,FSI,mods,career:careerDates()};return CACHE;}
const maxDate=o=>{let m=Object.values(o).reduce((a,b)=>b>a?b:a,"");if(o&&o._cont)for(const k in o._cont)if(k>m)m=k;return m;};

/* ================= storage ================= */
const clone=o=>JSON.parse(JSON.stringify(o));
function bodyOf(k){return k==="apps"?{list:S.apps}:k==="habits"?{days:S.habits}:k==="set"?clone(S.set):{items:S[k]};}
function fromBody(k,b){if(!b)return;
  if(k==="apps")S.apps=Array.isArray(b.list)?b.list.slice():[];
  else if(k==="habits")S.habits=Object.assign({},b.days||{});
  else if(k==="set")S.set=Object.assign({off:{},satExtra:false,internStart:null,mode:"balanced"},b,{off:Object.assign({},b.off||{})});
  else S[k]=Object.assign({},b.items||{});}
function cacheLocal(){try{localStorage.setItem("planner2027v2",JSON.stringify(S));}catch(e){}}
function loadLocal(){try{const t=localStorage.getItem("planner2027v2");if(t){const o=JSON.parse(t);for(const k of Object.keys(DOCS))if(o[k])S[k]=o[k];}}catch(e){}}
function setSync(state,txt){const d=document.getElementById("syncdot");if(d)d.className="dot "+state;const t=document.getElementById("synctxt");if(t)t.textContent=txt;}
function save(k){cacheLocal();CACHE=null;GCACHE=null;
  if(!db){setSync("off","Saved on this device");schedulePlan();return;}
  dirty[k]=true;setSync("busy","Saving…");clearTimeout(timers[k]);timers[k]=setTimeout(()=>flush(k),600);schedulePlan();}
async function flush(k,retry){
  if(inflight[k])return;inflight[k]=true;dirty[k]=false;
  try{await db.doc(DOCS[k]).set(clone(bodyOf(k)));setSync("ok","Synced");}
  catch(e){if(e&&e.code==="unavailable"&&!retry){inflight[k]=false;dirty[k]=true;setTimeout(()=>flush(k,true),800+Math.random()*800);return;}
    setSync("off","Couldn't sync. Kept on this device.");}
  inflight[k]=false;if(dirty[k])flush(k);}
function hasLocal(k){const v=S[k];if(Array.isArray(v))return v.length>0;if(k==="set")return Object.keys(v.off||{}).length>0||v.satExtra||!!v.internStart||!!v.routines;return Object.keys(v).length>0;}
async function connect(){
  if(!window.claude||typeof window.claude.use!=="function"){setSync("off","Saved on this device");return;}
  let d=null;try{d=await window.claude.use("db");}catch(e){d=null;}
  if(!d){setSync("off","Saved on this device");return;}
  db=d;setSync("busy","Connecting…");
  try{const ps=await db.doc("progress/plan").get();if(ps.exists){lastPlanStr=JSON.stringify((ps.data()||{}).days||{});}}catch(e){}
  const n=Object.keys(DOCS).length;
  const timer=setTimeout(()=>{if(Object.keys(loaded).length<n)setSync("off","Can't reach sync yet");},10000);
  for(const k of Object.keys(DOCS)){
    try{db.doc(DOCS[k]).onSnapshot(snap=>{
      if(dirty[k]||inflight[k])return;const first=!loaded[k];loaded[k]=true;
      if(snap.exists){fromBody(k,clone(snap.data()));CACHE=null;GCACHE=null;cacheLocal();if(!isTyping())render();}
      else if(first&&hasLocal(k)){save(k);}
      if(Object.keys(loaded).length===n&&!snap.metadata.fromCache){clearTimeout(timer);planReady=true;schedulePlan();if(!Object.values(dirty).some(Boolean))setSync("ok","Synced");}
    },()=>setSync("off","Sync stopped. Changes stay on this device."));}catch(e){setSync("off","Saved on this device");}
  }
}
function isTyping(){const a=document.activeElement;return a&&(a.tagName==="TEXTAREA"||(a.tagName==="INPUT"&&a.type!=="checkbox"));}
function schedulePlan(){if(!db||!planReady)return;clearTimeout(planTimer);planTimer=setTimeout(writePlan,2500);}
async function writePlan(){
  const C=compute();const days={};let d=liveStart();
  for(let i=0;i<10;i++){
    days[d]={type:routine(routineKey(d)).name,a2z:(C.byDate[d]||[]).map(p=>p.title),csDesign:(C.mlByDate[d]||[]).map(m=>m.title),fullstack:(C.fsByDate[d]||[]).map(m=>m.title),
      modules:modsOn(d).map(m=>m.title).concat(careerOn(d).map(c=>c.title)),mine:customOn(d).map(c=>(c.time?c.time+" ":"")+c.text),tonight:tonight(d)||""};
    d=addDays(d,1);}
  const str=JSON.stringify(days);if(str===lastPlanStr)return;
  try{await db.doc("progress/plan").set({updated:todayISO(),version:"v5",a2zFinish:maxDate(C.live),csFinish:maxDate(C.mlLive),fsFinish:maxDate(C.fsLive),gym:gymOn(liveStart()).title,days});lastPlanStr=str;}catch(e){}
}

/* ================= derived ================= */
const lcUrl=q=>"https://leetcode.com/problemset/?search="+encodeURIComponent(q);
const ytUrl=q=>"https://www.youtube.com/results?search_query="+encodeURIComponent("take u forward "+q);
const gfgUrl=q=>"https://www.google.com/search?q="+encodeURIComponent(q+" geeksforgeeks");
const isDone=id=>!!(S.dsa[id]&&S.dsa[id].d);
const inPlan=p=>!p.opt||!!(S.dsa[p.id]&&(S.dsa[p.id].inc||S.dsa[p.id].d));
const mlDone=id=>!!(S.ml[id]&&S.ml[id].d);
const fsDone=id=>!!(S.fs[id]&&S.fs[id].d);
const itemDone=(kind,id)=>!!(S[kind][id]&&S[kind][id].d);
const isSkip=(map,id)=>!!(S[map][id]&&S[map][id].k&&!S[map][id].d);
const countBy=(obj,d)=>Object.values(obj).filter(v=>v<=d).length;
const doneBy=(map,d)=>Object.values(map).filter(x=>x&&x.d&&x.d<=d).length;
const doneOn=(map,d)=>Object.values(map).filter(x=>x&&x.d===d).length;
function revDue(d){const out=[];
  for(const p of DATA.problems){const x=S.dsa[p.id];if(!x||!x.d)continue;const r=x.r||[0,0,0];
    for(let k=0;k<3;k++){if(!r[k]){const due=addDays(x.d,OFF[k]);if(due<=d)out.push({p,k,due});break;}}}
  return out.sort((a,b)=>a.due<b.due?-1:1);}
const hab=d=>S.habits[d]||{};
const isPerfect=d=>{const h=hab(d);return !!(h.q&&h.g&&h.x&&(doneOn(S.dsa,d)+doneOn(S.ml,d)+doneOn(S.fs,d)>0));};
function dayScore(d){const h=hab(d);let s=0;if(h.q)s++;if(h.g)s++;if(doneOn(S.dsa,d)+doneOn(S.ml,d)+doneOn(S.fs,d)>0)s++;if(h.r||h.x)s++;return s;}
function streaks(){const t=todayISO();let best=0,run=0,d=DATA.start;
  while(d<=t){const h=hab(d);const ty=dayType(d);const rest=ty==="sun"||ty==="off";
    if(h.q&&h.g){run++;best=Math.max(best,run);}else if(d!==t&&!rest){run=0;}d=addDays(d,1);}
  return{cur:run,best};}
function routine(k){return(S.set.routines&&S.set.routines[k])||DATA.routines[k];}
function routineKey(d){const t=dayType(d);if(t==="sat"&&S.set.satExtra)return"satExtra";return t;}
function modsOn(d){const C=compute();const t=dayType(d);if(t==="sun"||t==="off"||t==="exam")return[];
  return C.mods.filter(m=>m.start&&m.start<=d&&d<=m.end&&(m.unit==="sat"?t==="sat":t!=="sat"));}
function careerOn(d){return compute().career.filter(c=>c.start<=d&&d<=c.end&&!S.tasks[c.id]);}
function customOn(d){return Object.entries(S.custom).filter(([,c])=>c&&c.date===d).map(([id,c])=>Object.assign({id},c)).sort((a,b)=>(a.time||"99")<(b.time||"99")?-1:1);}
function tonight(d){if(dayType(d)!=="intern")return null;return "20:15–22:45: today's sheet items (videos + hands-on)";}
/* ---- gym (workout only, from the gym planner) ---- */
function gymOn(d){const G=DATA.gym;if(d<DATA.start||d>G.end)return{title:"",none:true};const w=dow(d);const p=G.days[String(w)];
  const wk=Math.floor(diffDays(DATA.start,d)/7)+1;let run;
  if(w===0)run="Easy 30 minute walk (optional 10–15 min easy jog).";
  else{const legs=w===3||w===6;let t;
    if(wk<=6){let[j,wl,r]=G.run[wk];if(legs&&r>1)r-=1;t=`Walk 5 min, then jog ${j} min / walk ${wl} min × ${r}, then walk 5 min.`;}
    else{let j=wk===7?20:wk===8?25:Math.min(40,30+5*Math.floor((wk-9)/2));if(legs)j-=5;t=`Walk 5 min, jog ${j} min without stopping, walk 5 min.`;}
    run=`Run week ${wk}: ${t}${legs?" (shorter: leg day)":""}`;}
  return{title:p[0],focus:p[1],lifts:p[2],abs:p[3],forearms:w===0?[]:G.forearms,run,wk};}
function gymCard(d,compact){const g=gymOn(d);
  if(g.none)return `<div class="card"><h3>🏋️ Workout</h3><p class="small muted">The gym schedule runs 1 Dec → ${fmt(DATA.gym.end)}. Ask Claude to extend it.</p></div>`;
  const list=(t,a)=>a.length?`<div class="gx"><div class="gxh">${t}</div>${a.map(e=>`<div class="gxr"><span>${esc(e[0])}</span><span class="mono">${esc(e[1])}</span></div>`).join("")}</div>`:"";
  return `<div class="card gymc"><div class="row" style="justify-content:space-between"><h3>🏋️ ${esc(g.title)}</h3><a class="small" href="${esc(DATA.gym.link)}" target="_blank" rel="noopener">Log weights →</a></div>
  <div class="small muted">${esc(g.focus)}</div>${compact?"":list("Main lifts",g.lifts)+list("Forearms",g.forearms)+list("Abs",g.abs)}
  <div class="note small" style="margin-top:8px"><b>Evening:</b> ${esc(g.run)}</div></div>`;}
function statusOf(id,start,end,d){if(S.tasks[id])return["Done","ok"];if(!start)return["Not scheduled",""];if(d<start)return["Upcoming",""];if(d>end)return["Overdue","bad"];return["In progress","acc"];}

/* ================= game ================= */
const levelOf=xp=>Math.floor(Math.sqrt(xp/LV_K));
const rankOf=l=>{let r=RANKS[0][1];for(const[a,n]of RANKS)if(l>=a)r=n;return r;};
function xpForDay(d){let x=0;
  for(const p of DATA.problems){const s=S.dsa[p.id];if(s&&s.d===d)x+=XP[p.diff];}
  const C0=compute();for(const k of["ml","fs"])for(const m of(k==="ml"?C0.ML:C0.FSI)){const s=S[k][m.id];if(s&&s.d===d)x+=Math.round(m.w*XP.mlHour);}
  const h=hab(d);for(const k of["q","g","x","r"])if(h[k])x+=XP[k];x+=(h.o||0)*XP.out;
  for(const c of Object.values(S.custom))if(c&&c.done&&c.doneOn===d)x+=XP.custom;
  if(isPerfect(d))x+=XP.perfect;
  return x;}
function game(){
  if(GCACHE)return GCACHE;
  let xp=0,hard=0,revs=0,gym=0,perfect=0;
  for(const p of DATA.problems){const s=S.dsa[p.id];if(!s)continue;if(s.d){xp+=XP[p.diff];if(p.diff==="H")hard++;}const r=s.r||[];for(const f of r)if(f){xp+=XP.rev;revs++;}}
  const C0=compute();for(const k of["ml","fs"])for(const m of(k==="ml"?C0.ML:C0.FSI))if(itemDone(k,m.id))xp+=Math.round(m.w*XP.mlHour);
  for(const id of Object.keys(S.tasks)){const m=MODS.find(x=>x.id===id);xp+=m?XP[m.track]||80:(id.startsWith("cert")?XP.cert:XP.career);}
  for(const[d,h]of Object.entries(S.habits)){if(!h)continue;for(const k of["q","g","x","r"])if(h[k])xp+=XP[k];xp+=(h.o||0)*XP.out;if(h.x)gym++;if(isPerfect(d)){xp+=XP.perfect;perfect++;}}
  for(const c of Object.values(S.custom))if(c&&c.done)xp+=XP.custom;
  for(const a of S.apps){if(a.stage!=="Target")xp+=XP.applied;if(a.stage==="Interview"||a.stage==="Offer")xp+=XP.interview;if(a.stage==="Offer")xp+=XP.offer;}
  const level=levelOf(xp),cur=LV_K*level*level,next=LV_K*(level+1)*(level+1);
  const a2z=doneBy(S.dsa,"9999"),ml=doneBy(S.ml,"9999"),fsn=doneBy(S.fs,"9999"),st=streaks();
  const secDone=n=>DATA.ml.filter(m=>m.sec===n).every(m=>mlDone(m.id));const fsecDone=n=>DATA.fs.filter(m=>m.sec===n).every(m=>fsDone(m.id));
  const B=[
    ["first","🎯","First Blood","Solve your first A2Z problem",a2z>=1],
    ["liftoff","🚀","Liftoff","Your first perfect day",perfect>=1],
    ["s7","🔥","On Fire","7-day streak",st.best>=7],
    ["s30","☄️","Unstoppable","30-day streak",st.best>=30],
    ["s100","🌋","Volcano","100-day streak",st.best>=100],
    ["a50","🥉","Half Century","50 A2Z problems",a2z>=50],
    ["a100","🥈","Centurion","100 A2Z problems",a2z>=100],
    ["a250","🥇","Grinder","250 A2Z problems",a2z>=250],
    ["a472","🏆","A2Z Conqueror","Every core problem",DATA.problems.filter(p=>!p.opt).every(p=>isDone(p.id))],
    ["h10","💥","Hard Hitter","10 Hard problems",hard>=10],
    ["h50","🧨","Boss Slayer","50 Hard problems",hard>=50],
    ["rev50","🧘","Revision Monk","50 re-solves",revs>=50],
    ["gym20","🏋️","Gym Rat","20 gym days",gym>=20],
    ["gym100","💪","Iron Will","100 gym days",gym>=100],
    ["p10","⭐","Perfectionist","10 perfect days",perfect>=10],
    ["oop","🧩","Object Thinker","Finish OOP + Python internals (C1)",secDone("C1")],
    ["os","🖥️","Kernel Whisperer","Finish Operating Systems (C2)",secDone("C2")],
    ["sql","🗄️","Query Crafter","Finish SQL incl. LeetCode SQL 50 (C3)",secDone("C3")],
    ["net","🌐","Packet Tracer","Finish Computer Networks (C5)",secDone("C5")],
    ["lld","🏗️","Pattern Master","Finish all LLD (L1–L3)",["L1","L2","L3"].every(secDone)],
    ["hld","🏛️","System Architect","Finish all HLD (H1–H4)",["H1","H2","H3","H4"].every(secDone)],
    ["fsb","🧱","Backend Builder","Finish the backend block (F2)",fsecDone("F2")],
    ["fsf","🎨","Frontend Forger","Finish the frontend block (F4)",fsecDone("F4")],
    ["fsall","🚀","Full-stack Unlocked","Finish the whole full-stack sheet",DATA.fs.every(m=>fsDone(m.id))],
    ["cert","📜","Certified","Pass your first certification",["cert1","cert2","cert3"].some(id=>S.tasks[id])],
    ["apps10","📨","In the Game","10 applications sent",S.apps.filter(a=>a.stage!=="Target").length>=10],
    ["intv","🎤","Interview Unlocked","Reach an interview",S.apps.some(a=>a.stage==="Interview"||a.stage==="Offer")],
    ["offer","💰","Offer Magnet","Get an offer",S.apps.some(a=>a.stage==="Offer")],
  ].map(([id,icon,name,desc,got])=>({id,icon,name,desc,got}));
  GCACHE={xp,level,rank:rankOf(level),cur,next,a2z,ml,fsn,hard,revs,gym,perfect,streak:st,badges:B,todayXp:xpForDay(nowDay())};
  return GCACHE;}
function quests(d){
  const C=compute();const a=(C.byDate[d]||[]),m=(C.mlByDate[d]||[]);const h=hab(d);const due=revDue(d).length;const ty=dayType(d);
  const q=[];
  if(a.length)q.push({k:"a2z",name:"Clear today's A2Z",have:a.filter(p=>isDone(p.id)).length,need:a.length,xp:a.reduce((s,p)=>s+XP[p.diff],0)});
  if(m.length)q.push({k:"ml",name:"Finish today's CS & design items",have:m.filter(x=>mlDone(x.id)).length,need:m.length,xp:m.reduce((s,x)=>s+Math.round(x.w*XP.mlHour),0)});
  const f=(C.fsByDate[d]||[]);if(f.length)q.push({k:"fs",name:"Finish today's full-stack items",have:f.filter(x=>fsDone(x.id)).length,need:f.length,xp:f.reduce((s,x)=>s+Math.round(x.w*XP.mlHour),0)});
  if(ty==="sat"||due)q.push({k:"rev",name:due?`Re-solve ${due} due problem${due>1?"s":""}`:"Revision session",have:h.r?1:0,need:1,xp:XP.r,hab:"r"});
  q.push({k:"q",name:"LeetCode daily question",have:h.q?1:0,need:1,xp:XP.q,hab:"q"});
  q.push({k:"g",name:"Push to GitHub",have:h.g?1:0,need:1,xp:XP.g,hab:"g"});
  q.push({k:"x",name:dow(d)===0?"Easy walk":"Workout: "+(gymOn(d).title||"gym"),have:h.x?1:0,need:1,xp:XP.x,hab:"x"});
  const mine=customOn(d);if(mine.length)q.push({k:"mine",name:"Your own tasks",have:mine.filter(c=>c.done).length,need:mine.length,xp:mine.length*XP.custom});
  return q;}

/* ================= effects ================= */
function toast(html,cls){const t=document.createElement("div");t.className="toast "+(cls||"");t.innerHTML=html;document.getElementById("toasts").appendChild(t);setTimeout(()=>t.classList.add("out"),2400);setTimeout(()=>t.remove(),2900);}
function floatXP(n,el){if(!el||n<=0)return;const r=el.getBoundingClientRect();const f=document.createElement("div");f.className="floatxp";f.textContent="+"+n+" XP";f.style.left=(r.left+r.width/2)+"px";f.style.top=(r.top+window.scrollY)+"px";document.body.appendChild(f);setTimeout(()=>f.remove(),1100);}
const reduced=()=>window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
function confetti(power){if(reduced())return;const c=document.getElementById("fx");const ctx=c.getContext("2d");c.width=innerWidth;c.height=innerHeight;
  const cols=["#ffb800","#6c47ff","#12b886","#ff5a36","#3bc9db","#f06595"];const ps=[];const n=power||120;
  for(let i=0;i<n;i++)ps.push({x:innerWidth/2+(Math.random()-.5)*200,y:innerHeight*0.35,vx:(Math.random()-.5)*14,vy:-Math.random()*13-4,s:Math.random()*7+4,c:cols[i%cols.length],r:Math.random()*6,vr:(Math.random()-.5)*.3});
  let t=0;(function step(){ctx.clearRect(0,0,c.width,c.height);for(const p of ps){p.x+=p.vx;p.y+=p.vy;p.vy+=.38;p.vx*=.99;p.r+=p.vr;ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.r);ctx.fillStyle=p.c;ctx.fillRect(-p.s/2,-p.s/3,p.s,p.s*.6);ctx.restore();}
    if(++t<110)requestAnimationFrame(step);else ctx.clearRect(0,0,c.width,c.height);})();}
function showModal(html){const m=document.getElementById("modal");m.innerHTML=`<div class="modal-card" role="dialog" aria-modal="true">${html}<button class="btn primary big" data-a="closeModal">Let's go</button></div>`;m.classList.add("on");const b=m.querySelector("button");if(b)b.focus();}
function act(fn,el){
  const before=game();const bQ=quests(UI.sel).every(q=>q.have>=q.need);const bBadges=new Set(before.badges.filter(b=>b.got).map(b=>b.id));
  fn();CACHE=null;GCACHE=null;
  const after=game();const gain=after.xp-before.xp;
  render();
  if(gain>0){floatXP(gain,el);}
  const aQ=quests(UI.sel);if(!bQ&&aQ.every(q=>q.have>=q.need)&&UI.sel===nowDay()){confetti(160);toast(`<b>Perfect day!</b> Every quest cleared. +${XP.perfect} XP bonus`,"gold");}
  for(const b of after.badges)if(b.got&&!bBadges.has(b.id)){confetti(90);toast(`<span class="ti">${b.icon}</span><span><b>Badge unlocked: ${esc(b.name)}</b><br>${esc(b.desc)}</span>`,"badge");}
  if(after.level>before.level){confetti(220);showModal(`<div class="lvbig">${after.level}</div><h2>Level up!</h2><p>You're now <b>${esc(after.rank)}</b>.</p><p class="muted small">${after.next-after.xp} XP to level ${after.level+1}</p>`);}
  else if(gain>0){const qs=aQ;for(const q of qs){/* quest complete ping */}}
}

/* ================= UI pieces ================= */
function ring(pct,size,stroke,label,sub,cls){const r=(size-stroke)/2,c=2*Math.PI*r,off=c*(1-Math.max(0,Math.min(1,pct)));
  return `<div class="ring ${cls||""}" style="width:${size}px;height:${size}px"><svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" aria-hidden="true"><circle cx="${size/2}" cy="${size/2}" r="${r}" stroke-width="${stroke}" class="rt"/><circle cx="${size/2}" cy="${size/2}" r="${r}" stroke-width="${stroke}" class="rf" stroke-dasharray="${c}" stroke-dashoffset="${off}" transform="rotate(-90 ${size/2} ${size/2})"/></svg><div class="rl"><b>${label}</b>${sub?`<span>${sub}</span>`:""}</div></div>`;}
function probRow(p,o){o=o||{};const x=S.dsa[p.id]||{};const done=!!x.d,skip=isSkip("dsa",p.id);const C=compute();let rev="";
  if(done){const r=x.r||[0,0,0];rev=OFF.map((of,k)=>`<span class="pill revp ${r[k]?"ok":(addDays(x.d,of)<=todayISO()?"warn":"")}" title="Re-solve on ${fmt(addDays(x.d,of))}">D${of}${r[k]?" ✓":""}</span>`).join("");}
  const meta=[`<span class="pill diff-${p.diff}">${DIFF[p.diff]}</span>`,`<span class="xpc">+${XP[p.diff]} XP</span>`,`S${p.step} · ${esc(p.lecName)}`];
  if(o.showDate&&!done&&!skip&&C.live[p.id])meta.push(`planned ${fmt(C.live[p.id])}`);
  if(p.opt&&!done)meta.push(x.inc?`<span class="pill acc">Optional · in plan</span>`:`<span class="pill">Optional</span>`);
  if(done)meta.push(`done ${fmt(x.d)}`);if(skip)meta.push("skipped");if(o.extra)meta.push(o.extra);
  return `<div class="prob ${done?"done":""} ${skip?"skipped":""}"><button class="chk" data-a="toggleP" data-id="${p.id}" aria-pressed="${done}" aria-label="${done?"Mark not done":"Mark done"}: ${esc(p.title)}">✓</button>
  <div><div class="ptitle">${esc(p.title)}</div><div class="pmeta">${meta.join(" · ")} ${rev}</div></div>
  <div class="plinks">${o.revBtn||""}<a href="${lcUrl(p.q)}" target="_blank" rel="noopener">LeetCode</a><a href="${gfgUrl(p.q)}" target="_blank" rel="noopener">GFG</a><a href="${ytUrl(p.q)}" target="_blank" rel="noopener">Video</a>
  <button class="star ${x.s?"on":""}" data-a="star" data-id="${p.id}" aria-label="Mark as hard for me" title="Hard for me">★</button>${done?"":p.opt?`<button class="mini" data-a="incP" data-id="${p.id}">${x.inc?"Remove":"Add to plan"}</button>`:`<button class="mini" data-a="skipP" data-id="${p.id}">${skip?"Restore":"Skip"}</button>`}</div></div>`;}
function mlRow(m,o,kind){o=o||{};kind=kind||"ml";const x=S[kind][m.id]||{};const done=!!x.d,skip=isSkip(kind,m.id);const C=compute();const live=kind==="ml"?C.mlLive:C.fsLive;
  const meta=[`<span class="pill k-${m.kind}">${KIND[m.kind]||"Learn"}</span>`];if(m.iv)meta.push(`<span class="pill acc">Interview</span>`);if(m.opt)meta.push(`<span class="pill">Optional</span>`);
  meta.push(`<span class="xpc">+${Math.round(m.w*XP.mlHour)} XP</span>`,`${m.sec} · ${+(+m.w).toFixed(1)} h`);
  if(o.showDate&&!done&&!skip&&live[m.id])meta.push(`planned ${fmt(live[m.id])}`);if(done)meta.push(`done ${fmt(x.d)}`);if(skip)meta.push("skipped");
  if(!o.showDate&&!done&&live[m.id]&&live[m.id]<UI.sel)meta.push(`<span class="pill warn">continued from ${fmt(live[m.id])}</span>`);
  const ta=kind==="ml"?"toggleM":"toggleF",sa=kind==="ml"?"skipM":"skipF";
  return `<div class="prob ${done?"done":""} ${skip?"skipped":""}"><button class="chk" data-a="${ta}" data-id="${m.id}" aria-pressed="${done}" aria-label="${done?"Mark not done":"Mark done"}: ${esc(m.title)}">✓</button>
  <div><div class="ptitle">${esc(m.title)}</div>${m.detail?`<div class="pdet small muted">${esc(m.detail)}</div>`:""}<div class="pmeta">${meta.join(" · ")}</div></div>
  <div class="plinks">${(m.res||[]).slice(0,2).map(r=>`<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.name)}</a>`).join("")}${m.kind==="extra"?`<button class="mini danger" data-a="delX" data-id="${m.id}">Remove</button>`:""}${done?"":`<button class="mini" data-a="${sa}" data-id="${m.id}">${skip?"Restore":"Skip"}</button>`}</div></div>`;}
function modCard(m,d){const[st,cls]=statusOf(m.id,m.start,m.end,d);const done=!!S.tasks[m.id];const xp=XP[m.track]||XP.career;
  const res=m.res&&m.res.length?`<div class="res">${m.res.map(r=>`<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.name)}</a>`).join("")}</div>`:"";
  const when=m.start?`${fmt(m.start)}${m.end!==m.start?" → "+fmt(m.end):""}`:"";
  return `<div class="task ${done?"done":""}" style="--c:var(--t-${m.track})"><div class="hd"><span class="tr tr-${m.track}">${TRACK[m.track]}</span><span class="ttl">${esc(m.title)}</span><span class="pill ${cls}">${st}</span><span class="xpc">+${xp} XP</span><span class="small muted mono">${when}${m.unit==="sat"?" · Saturdays":""}</span>
  <span style="margin-left:auto"><button class="btn sm ${done?"":"primary"}" data-a="toggleT" data-id="${m.id}">${done?"Undo":"Complete"}</button></span></div>
  <p>${esc(m.detail)}</p>${res}${m.deliver?`<div class="dl">Proof of done: <b>${esc(m.deliver)}</b></div>`:""}</div>`;}
function customRow(c){const editing=UI.editC===c.id;
  if(editing)return `<form class="crow edit" data-id="${c.id}"><input id="ce_time" type="time" value="${esc(c.time||"")}" aria-label="Time"><input id="ce_text" value="${esc(c.text)}" aria-label="Task" required><input id="ce_date" type="date" value="${esc(c.date)}" aria-label="Date"><button class="btn sm primary" type="submit">Save</button><button class="btn sm" type="button" data-a="cancelC">Cancel</button></form>`;
  return `<div class="crow ${c.done?"done":""}"><button class="chk" data-a="toggleC" data-id="${c.id}" aria-pressed="${!!c.done}" aria-label="Done: ${esc(c.text)}">✓</button>
  <div><div class="ptitle">${c.time?`<span class="mono tm">${esc(c.time)}</span> `:""}${esc(c.text)}</div><div class="pmeta"><span class="xpc">+${XP.custom} XP</span></div></div>
  <div class="plinks"><button class="mini" data-a="editC" data-id="${c.id}">Edit</button><button class="mini" data-a="moveC" data-id="${c.id}">Tomorrow →</button><button class="mini danger" data-a="delC" data-id="${c.id}">Delete</button></div></div>`;}
function questRow(q){const done=q.have>=q.need;const pct=q.need?q.have/q.need:0;
  return `<${q.hab?"button":"div"} class="quest ${done?"done":""}" ${q.hab?`data-a="habit" data-k="${q.hab}" aria-pressed="${done}"`:""}>
  <span class="qicon" aria-hidden="true">${done?"✓":""}</span><span class="qbody"><span class="qname">${esc(q.name)}</span><span class="qbar"><span style="width:${(pct*100).toFixed(0)}%"></span></span></span>
  <span class="qside"><span class="mono">${q.have}/${q.need}</span><span class="xpc">+${q.xp}</span></span></${q.hab?"button":"div"}>`;}
function heroBar(){const G=game();const pct=(G.xp-G.cur)/(G.next-G.cur);
  return `<div class="hero"><div class="hero-l">${ring(pct,96,10,G.level,"LEVEL","lv")}<div><div class="rank">${esc(G.rank)}</div><div class="xpline"><b class="mono">${G.xp.toLocaleString("en-IN")}</b> XP · ${(G.next-G.xp).toLocaleString("en-IN")} to level ${G.level+1}</div><div class="xpbar"><span style="width:${(pct*100).toFixed(1)}%"></span></div></div></div>
  <div class="hero-r"><div class="stat fire"><span class="big">🔥 ${G.streak.cur}</span><span>day streak</span></div><div class="stat"><span class="big">+${G.todayXp}</span><span>XP today</span></div><div class="stat"><span class="big">${G.badges.filter(b=>b.got).length}<small>/${G.badges.length}</small></span><span>badges</span></div></div></div>`;}

/* ================= views ================= */
function vToday(){
  const C=compute();const d=UI.sel;const t=todayISO();const ls=liveStart();const type=dayType(d);const past=d<ls;
  let a2z=C.byDate[d]||[],mls=C.mlByDate[d]||[],fss=C.fsByDate[d]||[];let missed=0;
  if(past){a2z=DATA.problems.filter(p=>S.dsa[p.id]&&S.dsa[p.id].d===d);mls=C.ML.filter(m=>S.ml[m.id]&&S.ml[m.id].d===d);fss=C.FSI.filter(m=>S.fs[m.id]&&S.fs[m.id].d===d);missed=DATA.problems.filter(p=>C.base[p.id]===d&&!isDone(p.id)).length;}
  const due=revDue(d<t?d:t);const mods=modsOn(d);const car=careerOn(d);const mine=customOn(d);const h=hab(d);
  const isOff=type==="off";const canOff=!past&&type!=="sun"&&type!=="exam";const rest=type==="sun"||isOff||type==="exam";
  const qs=quests(d);const qDone=qs.filter(q=>q.have>=q.need).length;
  const r=routine(routineKey(d));
  return `${heroBar()}
  ${t<DATA.start?`<div class="note">Plan v5 starts <b>Tuesday 1 December</b>. Day 1: recursion basics (A2Z Step 1) + OOP.</div>`:""}
  <div class="dayhead"><div class="daynav"><button class="btn" data-a="day" data-n="-1" aria-label="Previous day">‹</button><button class="btn" data-a="day" data-n="1" aria-label="Next day">›</button>${d!==clampSel(t)?`<button class="btn" data-a="goToday">Today</button>`:""}</div>
    <div style="flex:1;min-width:200px"><h1>${fmtLong(d)}</h1><div class="small muted">${esc(r.name)} · ${diffDays(d,DATA.planEnd)} days to 9 July (internship ends)</div></div>
    ${canOff?`<button class="btn ${isOff?"":"warnb"}" data-a="dayoff" data-d="${d}">${isOff?"Cancel day off":"Take this day off"}</button>`:""}</div>
  ${buyDue(d).length&&d>=todayISO()?`<div class="note"><b>💳 To buy:</b> ${buyDue(d).map(b=>`${esc(b.name)} (by ${fmt(b.by)})`).join(" · ")} · <a href="#buy">Purchases →</a></div>`:""}
  ${rest?`<div class="card restcard"><div class="resticon" aria-hidden="true">${type==="sun"?"🌴":type==="exam"?"📝":"😌"}</div><div><h2>${type==="sun"?"Sunday. Rest day.":type==="exam"?"Exam period: plan paused":"Day off"}</h2><p class="muted">${type==="sun"?"No study quests today. Recharge, see your people, come back hungry on Monday.":type==="exam"?"End-sem exams (7–12 Dec). Nothing is scheduled 5–15 Dec, so nothing piles up. Keep the workout going.":"Everything planned for today moved to your next study days. Tap Cancel day off to bring it back."}</p></div></div>${gymCard(d)}`:`
  <div class="grid2"><div class="stack">
    <div class="card questcard"><div class="row" style="justify-content:space-between"><h2>Today's quests</h2><span class="pill ${qDone===qs.length?"ok":"acc"}">${qDone}/${qs.length} cleared${qDone===qs.length?" · Perfect day":""}</span></div>
      <p class="small muted" style="margin:2px 0 10px">Clear them all for a perfect day: +${XP.perfect} XP bonus.</p><div class="quests">${qs.map(questRow).join("")}</div></div>
    ${type==="sat"?`<div class="card"><h2>Saturday revision</h2><p class="small muted" style="margin:0 0 8px">Re-solve from a blank file. Then the starred ones. Keep it light.</p>${due.length?`<div class="plist">${due.map(x=>probRow(x.p,{extra:`<span class="pill warn">Day ${OFF[x.k]} re-solve</span>`,revBtn:`<button class="btn sm primary" data-a="rev" data-id="${x.p.id}" data-k="${x.k}">Re-solved +${XP.rev}</button>`})).join("")}</div>`:`<p class="muted">Nothing due. Re-solve your starred problems.</p>`}${starList()}</div>`:""}
    ${a2z.length||type!=="sat"?`<div class="card"><div class="row" style="justify-content:space-between"><h2>${past?"A2Z solved":"Striver A2Z"}</h2><span class="small muted">${a2z.filter(p=>isDone(p.id)).length}/${a2z.length}</span></div>
      ${a2z.length?`<div class="plist">${a2z.map(p=>probRow(p)).join("")}</div>`:`<p class="muted">${past?"Nothing logged.":"No new A2Z today."}</p>`}${missed?`<p class="small muted">${missed} planned problem(s) moved forward automatically.</p>`:""}</div>`:""}
    ${mls.length?`<div class="card"><div class="row" style="justify-content:space-between"><h2>${past?"CS & design done":"CS & system design"}</h2><a class="small" href="#ml">Whole sheet →</a></div><div class="plist">${mls.map(m=>mlRow(m,{},"ml")).join("")}</div></div>`:""}
    ${fss.length?`<div class="card"><div class="row" style="justify-content:space-between"><h2>${past?"Full-stack done":"Full-stack sheet"}</h2><a class="small" href="#fs">Whole full-stack sheet →</a></div><div class="plist">${fss.map(m=>mlRow(m,{},"fs")).join("")}</div></div>`:""}
    ${type!=="sat"&&due.length&&!past?`<div class="card"><h2>Revision queue · ${due.length}</h2><p class="small muted" style="margin:0 0 6px">Do these in a quiet slot, or save them for Saturday.</p><div class="plist">${due.slice(0,6).map(x=>probRow(x.p,{extra:`<span class="pill warn">Day ${OFF[x.k]} re-solve</span>`,revBtn:`<button class="btn sm primary" data-a="rev" data-id="${x.p.id}" data-k="${x.k}">Re-solved +${XP.rev}</button>`})).join("")}</div></div>`:""}
    ${mods.length+car.length?`<div class="card"><h2>Career &amp; certifications</h2><div class="tasks" style="margin-top:8px">${mods.map(m=>modCard(m,d)).join("")}${car.map(c=>modCard(c,d)).join("")}</div></div>`:""}
  </div><div class="stack">
    ${gymCard(d)}
    <div class="card"><div class="row" style="justify-content:space-between"><h3>My tasks</h3><span class="small muted">+${XP.custom} XP each</span></div>
      <div class="plist">${mine.map(customRow).join("")||`<p class="small muted">Add anything: lectures, errands, a date night reminder.</p>`}</div>
      <form id="addC" class="row addc"><input id="c_time" type="time" aria-label="Time (optional)"><input id="c_text" placeholder="Add a task for this day" aria-label="New task" required style="flex:1;min-width:120px"><button class="btn primary" type="submit">Add</button></form></div>
    <div class="card"><div class="row" style="justify-content:space-between"><h3>${esc(r.name)}</h3><a class="small" href="#settings" data-a="editRt" data-k="${routineKey(d)}">Edit timings</a></div><div class="tl">${r.blocks.map(b=>`<div class="b"><span class="t">${esc(b[0])}</span><span>${esc(b[1])}</span></div>`).join("")}</div>${tonight(d)?`<div class="note small" style="margin-top:8px"><b>Tonight:</b> ${esc(tonight(d))}</div>`:""}</div>
    ${d>="2027-03-01"?`<div class="card"><h3>Referral messages</h3><div class="row"><button class="btn sm" data-a="out" data-n="-1" aria-label="One less">−</button><span class="mono big2">${h.o||0}</span><button class="btn sm" data-a="out" data-n="1" aria-label="One more">+</button><span class="small muted">target 5 · +${XP.out} XP each</span></div></div>`:""}
    <div class="card"><h3>Log</h3><textarea id="dayNote" data-date="${d}" aria-label="Log for the day" placeholder="What you learned, what was hard, what's blocked">${esc(h.n||"")}</textarea></div>
  </div></div>`}
  ${rest&&mine.length?`<div class="card"><h3>My tasks</h3><div class="plist">${mine.map(customRow).join("")}</div></div>`:""}`;
}
function starList(){const st=DATA.problems.filter(p=>S.dsa[p.id]&&S.dsa[p.id].s);if(!st.length)return"";return `<h3 style="margin-top:12px">Starred · ${st.length}</h3><div class="plist">${st.slice(0,10).map(p=>probRow(p)).join("")}</div>`;}

function vMap(){const C=compute();const t=todayISO();
  const worlds=STEPS.map((s,i)=>{const ps=DATA.problems.filter(p=>p.step===s.step&&inPlan(p));if(!ps.length)return null;const dn=ps.filter(p=>isDone(p.id)).length;const pct=dn/ps.length;
    const started=dn>0;const cleared=dn===ps.length;const end=C.live[ps[ps.length-1].id];
    return {s,i,ps,dn,pct,started,cleared,end};}).filter(Boolean);
  const curIdx=worlds.findIndex(w=>!w.cleared);
  const tree=(items,live,kind)=>secsOf(items).map(s=>{const ms=items.filter(m=>m.sec===s.sec);const dn=ms.filter(m=>itemDone(kind,m.id)).length;return {s,ms,dn,pct:dn/ms.length,end:live[ms[ms.length-1].id]};});
  const secs=tree(C.ML,C.mlLive,"ml"),fsecs=tree(C.FSI,C.fsLive,"fs");
  const mcur=secs.findIndex(x=>x.dn<x.ms.length),fcur=fsecs.findIndex(x=>x.dn<x.ms.length);
  const zone=(x,i,cur,a)=>`<button class="world ${x.dn===x.ms.length?"cleared":i===cur?"current":x.dn?"started":"locked"}" data-a="${a}" data-sec="${x.s.sec}">${ring(x.pct,56,6,x.s.sec,"",a==="goSec"?"ml":"")}<span class="wdesc">${esc(x.s.name)}</span><span class="wmeta mono">${x.dn}/${x.ms.length} · ${x.dn===x.ms.length?"Mastered":"ends "+fmt(x.end)}</span>${i===cur?`<span class="you">Current</span>`:""}</button>`;
  return `${heroBar()}<div class="dayhead"><div><h1>World map</h1><div class="small muted">Phase 1: A2Z worlds + CS &amp; design zones. Phase 2: the full-stack path. ML, AI and DevOps zones appear once we sort them.</div></div></div>
  <h2 class="sech">Striver A2Z worlds</h2>
  <div class="worlds">${worlds.map(w=>`<button class="world ${w.cleared?"cleared":w===worlds[curIdx]?"current":w.started?"started":"locked"}" data-a="goStep" data-step="${w.s.step}">
    <span class="wicon" aria-hidden="true">${WORLD_ICON[w.i]||"⭐"}</span>${ring(w.pct,64,7,Math.round(w.pct*100)+"%","",w.cleared?"done":"")}
    <span class="wname">World ${w.s.step}</span><span class="wdesc">${esc(w.s.name.replace(/\[.*?\]/g,"").trim())}</span><span class="wmeta mono">${w.dn}/${w.ps.length} · ${w.cleared?"Cleared":"ends "+fmt(w.end)}</span>
    ${w===worlds[curIdx]?`<span class="you">You are here</span>`:""}${w===worlds[worlds.length-1]?`<span class="boss">BOSS</span>`:""}</button>`).join("")}</div>
  <h2 class="sech">CS fundamentals + system design (Phase 1)</h2>
  <div class="worlds ml">${secs.map((x,i)=>zone(x,i,mcur,"goSec")).join("")}</div>
  <h2 class="sech">Full-stack path (Phase 2)</h2>
  <div class="worlds ml">${fsecs.map((x,i)=>zone(x,i,fcur,"goFsec")).join("")}</div>`;}

function vWeek(){const C=compute();const mon=mondayOf(UI.sel);const days=[...Array(7)].map((_,i)=>addDays(mon,i));const t=todayISO();
  const ps=days.flatMap(d=>C.byDate[d]||[]),ms=days.flatMap(d=>C.mlByDate[d]||[]),fz=days.flatMap(d=>C.fsByDate[d]||[]);
  const steps=[...new Set(ps.map(p=>"A2Z World "+p.step+": "+p.stepName))],secs=[...new Set(ms.map(m=>"CS & design "+m.sec+": "+m.secName).concat(fz.map(m=>"Full-stack "+m.sec+": "+m.secName)))];
  const mods=C.mods.filter(m=>m.start&&m.start<=days[6]&&m.end>=days[0]);
  const wxp=days.reduce((a,d)=>a+xpForDay(d),0);
  return `<div class="dayhead"><div class="daynav"><button class="btn" data-a="wk" data-n="-7" aria-label="Previous week">‹</button><button class="btn" data-a="wk" data-n="7" aria-label="Next week">›</button><button class="btn" data-a="goToday">This week</button></div>
  <div><h1>Week of ${fmt(mon,{day:"numeric",month:"long"})}</h1><div class="small muted">${ps.length} A2Z · ${ms.length} CS &amp; design · ${fz.length} full-stack · ${wxp} XP earned</div></div></div>
  <div class="card"><h3>This week's mission</h3><ul class="clean">${steps.concat(secs).map(s=>`<li>${esc(s)}</li>`).join("")}${mods.map(m=>`<li><span class="tr tr-${m.track}">${TRACK[m.track]}</span> ${esc(m.title)} ${S.tasks[m.id]?'<span class="pill ok">Done</span>':""}</li>`).join("")}</ul></div>
  <div class="week">${days.map(d=>{const a=C.byDate[d]||[],m=C.mlByDate[d]||[],f=C.fsByDate[d]||[],mine=customOn(d);const ty=dayType(d);const pf=isPerfect(d);
    return `<button class="wd ${d===t?"today":""} ${ty==="sun"||ty==="off"?"restd":""} ${pf?"perfect":""}" data-a="open" data-d="${d}"><span class="dn">${fmt(d,{weekday:"short",day:"numeric"})}${pf?" ⭐":""}</span><span class="small muted">${esc(routine(routineKey(d)).name)}</span>
    ${a.length?`<span class="small"><b>${a.filter(p=>isDone(p.id)).length}/${a.length}</b> A2Z</span><ul>${a.slice(0,4).map(p=>`<li class="${isDone(p.id)?"d":""}">${esc(p.title)}</li>`).join("")}${a.length>4?`<li>+${a.length-4} more</li>`:""}</ul>`:""}
    ${m.length?`<span class="small"><b>${m.filter(x=>mlDone(x.id)).length}/${m.length}</b> CS &amp; design</span><ul>${m.map(x=>`<li class="${mlDone(x.id)?"d":""}">${esc(x.title)}</li>`).join("")}</ul>`:""}
    ${f.length?`<span class="small"><b>${f.filter(x=>fsDone(x.id)).length}/${f.length}</b> full-stack</span><ul>${f.map(x=>`<li class="${fsDone(x.id)?"d":""}">${esc(x.title)}</li>`).join("")}</ul>`:""}
    ${mine.length?`<span class="small"><b>${mine.filter(c=>c.done).length}/${mine.length}</b> mine</span>`:""}
    <span class="small muted">🏋️ ${esc(gymOn(d).title||"")}</span></button>`;}).join("")}</div>`;}

function vMonth(){const C=compute();const ym=UI.month||UI.sel.slice(0,7);const[y,mo]=ym.split("-").map(Number);const first=`${ym}-01`;
  const n=new Date(Date.UTC(y,mo,0)).getUTCDate();const lead=(dow(first)+6)%7;const t=todayISO();const cells=[];
  for(let i=0;i<lead;i++)cells.push(`<div class="cell empty"></div>`);
  for(let i=1;i<=n;i++){const d=`${ym}-${pad(i)}`;const a=(C.byDate[d]||[]).length,m=(C.mlByDate[d]||[]).length+(C.fsByDate[d]||[]).length;const ty=dayType(d);const sc=dayScore(d);
    const lab=ty==="sun"?"Rest":ty==="off"?"Off":ty==="exam"?"Exams":(a||m?`${a}+${m}`:(ty==="sat"?"Revision":""));
    cells.push(`<button class="cell s${sc} ${d===t?"today":""} ${ty==="off"?"offc":""}" data-a="open" data-d="${d}" aria-label="${fmtLong(d)}"><span class="n">${i}${isPerfect(d)?" ⭐":""}</span><span class="c">${lab}</span></button>`);}
  const prev=parse(first);prev.setUTCMonth(prev.getUTCMonth()-1);const next=parse(first);next.setUTCMonth(next.getUTCMonth()+1);
  const steps=[...new Set(DATA.problems.filter(p=>(C.live[p.id]||"").startsWith(ym)).map(p=>"World "+p.step))];
  const secs=[...new Set(C.ML.filter(m=>(C.mlLive[m.id]||"").startsWith(ym)).map(m=>m.sec).concat(C.FSI.filter(m=>(C.fsLive[m.id]||"").startsWith(ym)).map(m=>m.sec)))];
  const g=DATA.monthGates[ym];
  return `<div class="dayhead"><div class="daynav"><button class="btn" data-a="mo" data-m="${iso(prev).slice(0,7)}" aria-label="Previous month">‹</button><button class="btn" data-a="mo" data-m="${iso(next).slice(0,7)}" aria-label="Next month">›</button></div>
  <div><h1>${parse(first).toLocaleDateString("en-IN",{timeZone:"UTC",month:"long",year:"numeric"})}</h1></div></div>
  <div class="card"><div><b>This month:</b> ${esc(steps.concat(secs).join(" · ")||"—")}</div>${g?`<div style="margin-top:4px"><b>Boss gate by month end:</b> ${esc(g)}</div>`:""}</div>
  <div class="card"><div class="cal">${["Mon","Tue","Wed","Thu","Fri","Sat","Sun"].map(x=>`<div class="dh">${x}</div>`).join("")}${cells.join("")}</div>
  <div class="legend" style="margin-top:10px">Less <i style="background:var(--h0)"></i><i style="background:var(--h1)"></i><i style="background:var(--h2)"></i><i style="background:var(--h3)"></i><i style="background:var(--h4)"></i> More · numbers are A2Z + sheet items · ⭐ perfect day · tap a day to open it</div></div>`;}

function filterBar(id,stars){const f=UI.filter;return `<div class="card row"><div class="seg" role="group" aria-label="Filter">${(stars?[["core","Core"]]:[]).concat([["all","All"],["todo","To do"],["done","Done"],["skip","Skipped"]]).concat(stars?[["star","Starred"]]:[]).map(([k,l])=>`<button data-a="filter" data-f="${k}" aria-pressed="${f===k}">${l}</button>`).join("")}</div>
  <input id="${id}" type="search" placeholder="Search" value="${esc(UI.q)}" aria-label="Search" style="flex:1;min-width:150px"><button class="btn" data-a="openAll">Expand all</button><button class="btn" data-a="closeAll">Collapse</button></div>`;}
function vA2Z(){const C=compute();const total=DATA.problems.filter(p=>!p.opt||(S.dsa[p.id]&&(S.dsa[p.id].inc||S.dsa[p.id].d))).length,done=doneBy(S.dsa,"9999"),t=todayISO();const pl=countBy(C.base,addDays(t,-1));
  const f=UI.filter,q=UI.q.trim().toLowerCase();
  const match=p=>{const x=S.dsa[p.id]||{};if(f==="core"&&p.opt&&!x.inc)return false;if(f==="todo"&&(x.d||x.k||(p.opt&&!x.inc)))return false;if(f==="done"&&!x.d)return false;if(f==="star"&&!x.s)return false;if(f==="skip"&&!isSkip("dsa",p.id))return false;if(q&&!p.title.toLowerCase().includes(q))return false;return true;};
  const any=f!=="all"||q;
  return `<div class="dayhead"><div><h1>Striver A2Z sheet</h1><div class="small muted">Interview cut: <b>${DATA.problems.filter(p=>!p.opt).length} core problems</b> are scheduled; ${DATA.problems.filter(p=>p.opt).length} are optional (patterns, extra hards, topics you're already strong in). Tap "Add to plan" on any optional one. Finish line: <b>${fmtY(maxDate(C.live))}</b>.</div></div></div>
  <div class="kpis"><div class="kpi"><div class="l">Done</div><div class="v">${done}/${total}</div><div class="bar"><span style="width:${(done/total*100).toFixed(1)}%"></span></div></div>
  <div class="kpi"><div class="l">vs original plan</div><div class="v" style="color:var(${done>=pl?"--done":"--bad"})">${done>=pl?"+":""}${done-pl}</div><div class="s muted">${pl} planned by yesterday</div></div>
  <div class="kpi"><div class="l">Starred</div><div class="v">${Object.values(S.dsa).filter(x=>x&&x.s).length}</div><div class="s muted">Saturday revisits</div></div></div>
  ${filterBar("q",true)}
  ${STEPS.map(s=>{const all=DATA.problems.filter(p=>p.step===s.step);const ps=all.filter(inPlan);const dn=ps.filter(p=>isDone(p.id)).length;const vis=all.filter(match);if(any&&!vis.length)return"";const open=any||UI.open[s.step];
    const lecs=[...new Set(all.map(p=>p.lec))];const pl=ps.map(p=>C.live[p.id]).filter(Boolean).sort();const d0=pl[0],d1=pl[pl.length-1];
    return `<details class="step" id="step-${s.step}" data-step="${s.step}" data-kind="a2z" ${open?"open":""}><summary><div><h3>${WORLD_ICON[s.step-1]||""} World ${s.step}: ${esc(s.name)}</h3><div class="small muted mono">${ps.length?`${fmt(d0)} → ${fmt(d1)} · ${ps.length} core`:"optional world"}${all.length>ps.length?` · ${all.length-ps.length} optional`:""}</div></div><div class="bar"><span style="width:${ps.length?(dn/ps.length*100).toFixed(1):0}%"></span></div><span class="mono small">${dn}/${ps.length}</span></summary>
    <div class="body">${open?lecs.map(l=>{const lp=vis.filter(p=>p.lec===l);if(!lp.length)return"";return `<div class="lec"><h4>${esc(lp[0].lecName)}</h4><div class="plist">${lp.map(p=>probRow(p,{showDate:true})).join("")}</div></div>`;}).join(""):""}</div></details>`;}).join("")}`;}

function vSheet(kind){const C=compute();const items=kind==="ml"?C.ML:C.FSI;const live=kind==="ml"?C.mlLive:C.fsLive;const base=kind==="ml"?C.mlBase:C.fsBase;const openS=kind==="ml"?UI.mlopen:UI.fsopen;
  const total=items.length,done=items.filter(m=>itemDone(kind,m.id)).length,hrs=items.reduce((a,m)=>a+(+m.w),0),hd=items.filter(m=>itemDone(kind,m.id)).reduce((a,m)=>a+(+m.w),0);
  const t=todayISO(),pl=countBy(base,addDays(t,-1));const f=UI.filter,q=UI.q.trim().toLowerCase();
  const match=m=>{const x=S[kind][m.id]||{};if(f==="todo"&&(x.d||x.k))return false;if(f==="done"&&!x.d)return false;if(f==="skip"&&!isSkip(kind,m.id))return false;if(q&&!m.title.toLowerCase().includes(q))return false;return true;};const any=f!=="all"||q;
  const title=kind==="ml"?"CS fundamentals + system design":"Full-stack sheet";
  const lead=kind==="ml"?"Phase 1. Order: OOP → OS → SQL → DBMS → Networks → LLD → HLD. Claude writes the study notes for every item (ask for the week's pages); the links are the go-deeper sources. Each topic ends with a quiz.":"Phase 2, starts automatically when the CS & design sheet is finished. Harkirat Singh's 100xDevs course is the spine (Course items); GAP items cover the ~30% it doesn't, from Claude's notes + docs. Loop: learn → rebuild without help → add to the flagship → Claude review.";
  const exs=Object.entries(S.extra).filter(([,e])=>e&&e.track===kind);
  return `<div class="dayhead"><div><h1>${title}</h1><div class="small muted">${lead} ${total} items, about ${Math.round(hrs)} hours. Finish line: <b>${fmtY(maxDate(live))}</b>.</div></div></div>
  <div class="kpis"><div class="kpi"><div class="l">Done</div><div class="v">${done}/${total}</div><div class="bar"><span style="width:${hrs?(hd/hrs*100).toFixed(1):0}%"></span></div><div class="s muted">${Math.round(hd)} of ${Math.round(hrs)} h</div></div>
  <div class="kpi"><div class="l">vs original plan</div><div class="v" style="color:var(${done>=pl?"--done":"--bad"})">${done>=pl?"+":""}${done-pl}</div></div>
  <div class="kpi"><div class="l">Starts</div><div class="v sm2">${fmt(Object.values(live).sort()[0])}</div></div></div>
  <div class="card"><div class="row" style="justify-content:space-between"><h3>My extra learning</h3><button class="btn sm ${UI.exForm?"":"primary"}" data-a="exForm">${UI.exForm?"Close":"+ Add something to learn"}</button></div>
    <p class="small muted" style="margin:4px 0 0">Add any topic you want to learn. It gets scheduled into this sheet's daily slot, earns XP and shifts with days off.</p>
    ${UI.exForm?`<form id="exf" class="row" style="margin-top:10px;align-items:flex-end" data-track="${kind}"><label class="f" style="flex:1;min-width:200px">What will you build or learn?<input id="ex_t" required placeholder="e.g. Build a Kafka consumer for chat events"></label><label class="f">Hours<input id="ex_w" type="number" min="0.5" max="40" step="0.5" value="2" style="width:90px"></label><label class="f">Schedule it<select id="ex_p"><option value="next">Next (before current items)</option><option value="end">At the end</option></select></label><button class="btn primary" type="submit">Add</button></form>`:""}
    ${exs.length?`<div class="plist" style="margin-top:8px">${items.filter(m=>m.kind==="extra").map(m=>mlRow(m,{showDate:true},kind)).join("")}</div>`:""}</div>
  ${filterBar(kind==="ml"?"qml":"qfs",false)}
  ${secsOf(items).map(s=>{const ms=items.filter(m=>m.sec===s.sec);const dn=ms.filter(m=>itemDone(kind,m.id)).length;const vis=ms.filter(match);if(any&&!vis.length)return"";const open=any||openS[s.sec];
    return `<details class="step" id="sec-${kind}-${s.sec}" data-step="${s.sec}" data-kind="${kind}" ${open?"open":""}><summary><div><h3>${esc(s.sec)} · ${esc(s.name)}</h3><div class="small muted mono">${fmt(live[ms[0].id])} → ${fmt(live[ms[ms.length-1].id])} · ${Math.round(ms.reduce((a,m)=>a+(+m.w),0))} h</div></div><div class="bar"><span style="width:${(dn/ms.length*100).toFixed(1)}%"></span></div><span class="mono small">${dn}/${ms.length}</span></summary>
    <div class="body">${open?`<div class="plist">${vis.map(m=>mlRow(m,{showDate:true},kind)).join("")}</div>`:""}</div></details>`;}).join("")}`;}
const vML=()=>vSheet("ml"),vFS=()=>vSheet("fs");

function vGym(){const d=UI.sel;const G=DATA.gym;const mon=mondayOf(d);const days=[...Array(7)].map((_,i)=>addDays(mon,i));
  const lift=e=>`<div class="gxr"><span>${esc(e[0])}</span><span class="mono">${esc(e[1])}</span></div>`;
  return `<div class="dayhead"><div class="daynav"><button class="btn" data-a="wk" data-n="-7" aria-label="Previous week">‹</button><button class="btn" data-a="wk" data-n="7" aria-label="Next week">›</button><button class="btn" data-a="goToday">This week</button></div>
  <div><h1>Gym plan</h1><div class="small muted">Push / pull / legs, 6 days a week, from your <a href="${esc(G.link)}" target="_blank" rel="noopener">gym planner</a> (workouts only). Scheduled 1 Dec → ${fmtY(G.end)}. Tick "Workout" on Today for +${XP.x} XP.</div></div></div>
  <div class="card"><h2>Week of ${fmt(mon,{day:"numeric",month:"long"})}</h2><div class="gweek">${days.map(x=>{const g=gymOn(x);return `<button class="gday ${x===todayISO()?"today":""} ${hab(x).x?"done":""}" data-a="open" data-d="${x}"><span class="mono small">${fmt(x,{weekday:"short",day:"numeric"})}</span><b>${esc(g.title||"—")}</b><span class="small muted">${esc(g.focus||"")}</span>${hab(x).x?'<span class="pill ok">Done</span>':""}</button>`;}).join("")}</div></div>
  <div class="card"><h2>How each day runs</h2><ul class="clean">${G.how.map(h=>`<li>${esc(h)}</li>`).join("")}</ul></div>
  <div class="grid2">${["1","2","3","4","5","6"].map(k=>{const p=G.days[k];return `<div class="card"><h3>${["","Mon","Tue","Wed","Thu","Fri","Sat"][+k]} · ${esc(p[0])}</h3><div class="small muted">${esc(p[1])}</div><div class="gx"><div class="gxh">Main lifts</div>${p[2].map(lift).join("")}</div><div class="gx"><div class="gxh">Forearms</div>${G.forearms.map(lift).join("")}</div><div class="gx"><div class="gxh">Abs</div>${p[3].map(lift).join("")}</div></div>`;}).join("")}</div>
  <div class="card"><h2>Evening run build-up</h2><div class="tbl"><table><thead><tr><th>Week</th><th>Starts</th><th>Plan (one round less / 5 min less on leg days)</th></tr></thead><tbody>${[...Array(13)].map((_,i)=>{const w=i+1;const st=addDays(DATA.start,7*i);const r=w<=6?G.run[w]:null;const t=r?`Jog ${r[0]} / walk ${r[1]} min × ${r[2]}`:`Jog ${w===7?20:w===8?25:Math.min(40,30+5*Math.floor((w-9)/2))} min straight`;return `<tr><td class="mono">${w}</td><td class="mono">${fmt(st)}</td><td>${t}</td></tr>`;}).join("")}</tbody></table></div><p class="small muted">Sunday: easy 30 min walk.</p></div>`;}

function paidOn(id){return (S.set.paid||{})[id]||"";}
function buyDue(d){return (DATA.buy||[]).filter(b=>!paidOn(b.id)&&b.type!=="optional"&&diffDays(d,b.by)<=7);}
function vBuy(){const t=todayISO();const items=(DATA.buy||[]).slice().sort((a,b)=>a.by<b.by?-1:1);const paid=items.filter(b=>paidOn(b.id)).length;
  const row=b=>{const pd=paidOn(b.id);const left=diffDays(t,b.by);const st=pd?`<span class="pill ok">Paid ${fmt(pd)}</span>`:left<0?`<span class="pill bad">Overdue ${-left}d</span>`:left<=7?`<span class="pill warn">Due in ${left}d</span>`:`<span class="pill">Buy by ${fmt(b.by)}</span>`;
    return `<div class="prob ${pd?"done":""}"><button class="chk ${pd?"on":""}" data-a="paid" data-id="${b.id}" aria-label="${pd?"Mark not paid":"Mark paid"}: ${esc(b.name)}" aria-pressed="${!!pd}">✓</button>
    <div><div class="ptitle"><a href="${esc(b.url)}" target="_blank" rel="noopener">${esc(b.name)}</a></div><div class="pdet small muted">${esc(b.why)}</div>
    <div class="pmeta"><span class="pill ${b.type==="monthly"?"acc":""}">${b.type==="monthly"?"Monthly":b.type==="optional"?"Optional":"One-time"}</span> · <span class="mono">${esc(b.price)}</span> · ${st}</div></div></div>`;};
  return `<div class="dayhead"><div><h1>Purchases</h1><div class="small muted">Everything paid in the plan, with the date to buy it by. Monthly items: buy only in the month you need them, then cancel. Tick the box when paid. ${paid}/${items.length} done.</div></div></div>
  <div class="card"><div class="plist">${items.map(row).join("")}</div></div>
  <div class="card small muted">Everything else in the plan is free (docs, OSTEP, ISLP, StatQuest, DeepLearning.AI short courses, Kaggle Learn, Coursera audit). Prices marked "check" weren't verified; confirm before paying.</div>`;}

function vLater(){
  return `<div class="dayhead"><div><h1>Phase 2–3: not sorted yet</h1><div class="small muted">These sections stay empty until we decide them together. Nothing here is scheduled yet.</div></div></div>
  <div class="topics">${DATA.later.map(x=>`<div class="topic"><h3>${esc(x.title)}</h3><p class="small muted"><b>${esc(x.when)}</b></p><p>${esc(x.note)}</p></div>`).join("")}</div>
  <div class="card"><h2>Already decided for Phase 2–3</h2><ul class="clean"><li><b>Full-stack:</b> 100xDevs spine + gap items (see the Full-stack tab).</li><li><b>Certifications:</b> AWS SAA (late Apr) · Terraform Associate (early May) · AWS ML Engineer Associate (early Jun). See Career.</li><li><b>Java:</b> only if March job data demands it.</li></ul></div>`;}

function vCareer(){const C=compute();const d=clampSel(todayISO());const counts=STAGES.map(s=>[s,S.apps.filter(a=>a.stage===s).length]);const out=Object.values(S.habits).reduce((a,h)=>a+(h&&h.o||0),0);
  return `<div class="dayhead"><div><h1>Career &amp; applications</h1><div class="small muted">Applications start mid-February. Target: a new offer and resignation during the trainee period (before 9 July). An offer is worth +${XP.offer} XP.</div></div></div>
  <div class="kpis">${counts.map(([s,n])=>`<div class="kpi"><div class="l">${s}</div><div class="v">${n}</div></div>`).join("")}<div class="kpi"><div class="l">Referral messages</div><div class="v">${out}</div></div></div>
  <div class="card"><div class="row" style="justify-content:space-between"><h2>Applications tracker</h2><button class="btn primary" data-a="appForm">${UI.appForm?"Close":"Add company"}</button></div>
  ${UI.appForm?`<form id="appf" class="row" style="margin:10px 0;align-items:flex-end"><label class="f">Company<input id="a_co" required></label><label class="f">Role<input id="a_role" placeholder="AI Engineer / SDE-1"></label>
    <label class="f">Tier<select id="a_tier"><option>Stretch</option><option selected>Core</option><option>Fintech</option></select></label><label class="f">Stage<select id="a_stage">${STAGES.map(s=>`<option>${s}</option>`).join("")}</select></label>
    <label class="f">Referral<select id="a_ref"><option>No</option><option>Asked</option><option>Yes</option></select></label><label class="f">Link<input id="a_link" type="url"></label><label class="f" style="flex:1;min-width:150px">Notes<input id="a_notes"></label><button class="btn primary" type="submit">Save</button></form>`:""}
  <div class="tbl"><table><thead><tr><th>Company</th><th>Role</th><th>Tier</th><th>Stage</th><th>Referral</th><th>Updated</th><th>Notes</th><th></th></tr></thead><tbody>
  ${S.apps.length?S.apps.map(a=>`<tr><td>${a.link?`<a href="${esc(a.link)}" target="_blank" rel="noopener">${esc(a.co)}</a>`:esc(a.co)}</td><td>${esc(a.role)}</td><td>${esc(a.tier)}</td><td><select data-a="stage" data-id="${a.id}" aria-label="Stage for ${esc(a.co)}">${STAGES.map(s=>`<option ${a.stage===s?"selected":""}>${s}</option>`).join("")}</select></td><td>${esc(a.ref)}</td><td class="mono small">${a.upd?fmt(a.upd):""}</td><td class="small">${esc(a.notes)}</td><td><button class="mini danger" data-a="delApp" data-id="${a.id}">${UI.delArm===a.id?"Confirm":"Delete"}</button></td></tr>`).join(""):`<tr><td colspan="8" class="muted">No companies yet. The target list gets built late January to mid-February.</td></tr>`}
  </tbody></table></div></div>
  <div class="card"><h2>📜 Certifications</h2><div class="tasks" style="margin-top:8px">${C.career.filter(c=>c.track==="cert").map(c=>modCard(c,d)).join("")}</div></div>
  <div class="card"><h2>Career quests</h2><div class="tasks" style="margin-top:8px">${C.career.filter(c=>c.track!=="cert").map(c=>modCard(c,d)).join("")}</div></div>
  <div class="card"><h2>Where to apply</h2><ul class="clean"><li><b>Stretch:</b> Google, Microsoft, Amazon, Atlassian, Salesforce, Adobe, Uber, Walmart Global Tech, Goldman Sachs, JPMorgan, American Express, Rippling, Oracle.</li>
  <li><b>Core:</b> product unicorns, global capability centres, funded AI startups hiring AI Engineer, Full-stack AI Engineer, SDE-1 or Data Engineer.</li><li><b>Fintech angle:</b> Amex, payments companies, banks. Lead with the FinTech Olympiad.</li>
  <li><b>Floor:</b> any company paying at least ₹1L/month take-home.</li></ul></div>`;}

function vTrophies(){const C=compute();const G=game();const t=todayISO();
  const y0="2027-01-01",y1="2027-12-31";let d=mondayOf(y0);const cells=[];
  while(d<=y1){const inY=d>=y0&&d<=y1;cells.push(`<i class="${inY?"l"+dayScore(d):"x"}" title="${inY?fmt(d)+": "+dayScore(d)+"/4":""}"></i>`);d=addDays(d,1);}
  const cps=["2026-12-31","2027-01-31","2027-02-28","2027-03-31","2027-04-30","2027-05-31","2027-06-30"];
  return `${heroBar()}<div class="dayhead"><div><h1>Trophies &amp; stats</h1></div><button class="btn" data-a="copy" style="margin-left:auto">Copy weekly report</button><span id="copied" class="small muted"></span></div>
  <div class="card"><h2>Rank ladder</h2><div class="ladder">${RANKS.map(([l,n])=>`<div class="rung ${G.level>=l?"got":""} ${rankOf(G.level)===n?"cur":""}"><span class="mono">Lv ${l}</span><b>${esc(n)}</b></div>`).join("")}</div></div>
  <div class="card"><h2>Badges · ${G.badges.filter(b=>b.got).length}/${G.badges.length}</h2><div class="badges">${G.badges.map(b=>`<div class="badge ${b.got?"got":""}"><span class="bi" aria-hidden="true">${b.icon}</span><b>${esc(b.name)}</b><span>${esc(b.desc)}</span></div>`).join("")}</div></div>
  <div class="kpis"><div class="kpi"><div class="l">A2Z</div><div class="v">${G.a2z}/${DATA.problems.filter(inPlan).length}</div><div class="s muted">finish ${fmtY(maxDate(C.live))}</div></div>
  <div class="kpi"><div class="l">CS &amp; design</div><div class="v">${G.ml}/${C.ML.length}</div><div class="s muted">finish ${fmtY(maxDate(C.mlLive))}</div></div>
  <div class="kpi"><div class="l">Full-stack</div><div class="v">${G.fsn}/${C.FSI.length}</div><div class="s muted">finish ${fmtY(maxDate(C.fsLive))}</div></div>
  <div class="kpi"><div class="l">Best streak</div><div class="v">${G.streak.best}</div></div><div class="kpi"><div class="l">Perfect days</div><div class="v">${G.perfect}</div></div>
  <div class="kpi"><div class="l">Hards</div><div class="v">${G.hard}</div></div><div class="kpi"><div class="l">Gym days</div><div class="v">${G.gym}</div></div></div>
  <div class="card"><h2>2027 at a glance</h2><div class="heat-wrap"><div class="heat">${cells.join("")}</div></div><div class="legend" style="margin-top:8px">Less <i style="background:var(--h0)"></i><i style="background:var(--h1)"></i><i style="background:var(--h2)"></i><i style="background:var(--h3)"></i><i style="background:var(--h4)"></i> More</div></div>
  <div class="card"><h2>Checkpoints</h2><div class="tbl"><table><thead><tr><th>Date</th><th>A2Z planned</th><th>A2Z done</th><th>CS planned</th><th>CS done</th><th>Full-stack planned</th><th>Full-stack done</th></tr></thead><tbody>
  ${cps.map(c=>{const past=c<=t;const a=doneBy(S.dsa,c),m=doneBy(S.ml,c),pa=countBy(C.base,c),pm=countBy(C.mlBase,c),fz=doneBy(S.fs,c),pf=countBy(C.fsBase,c);
    return `<tr><td class="mono">${fmtY(c)}</td><td class="mono">${pa}</td><td class="mono">${past?`<span class="pill ${a>=pa?"ok":"bad"}">${a}</span>`:a}</td><td class="mono">${pm}</td><td class="mono">${past?`<span class="pill ${m>=pm?"ok":"bad"}">${m}</span>`:m}</td><td class="mono">${pf}</td><td class="mono">${past?`<span class="pill ${fz>=pf?"ok":"bad"}">${fz}</span>`:fz}</td></tr>`;}).join("")}</tbody></table></div></div>
  <div class="card"><h2>How XP works</h2><ul class="clean small"><li>A2Z: Pattern ${XP.P} · Basic ${XP.B} · Easy ${XP.E} · Medium ${XP.M} · Hard ${XP.H}. Each day-3/7/21 re-solve +${XP.rev}.</li><li>CS &amp; design and full-stack items: ${XP.mlHour} XP per planned hour. Career quest ${XP.career} · certification ${XP.cert}.</li><li>Daily question +${XP.q} · push +${XP.g} · gym +${XP.x} · revision +${XP.r} · your own task +${XP.custom} · perfect day +${XP.perfect}.</li><li>Application +${XP.applied} · interview +${XP.interview} · offer +${XP.offer}.</li></ul></div>`;}

function vSettings(){const C=compute();const offs=Object.keys(S.set.off||{}).sort();const sync=!!db;const keys=[["prep","Exam prep (1–4 Dec)"],["exam","Exams (5–15 Dec)"],["full","Full study day"],["intern","Internship"],["sat","Saturday"],["satExtra","Saturday + extra A2Z"],["sun","Sunday"]];
  return `<div class="dayhead"><div><h1>Settings &amp; routine</h1></div></div>
  <div class="card"><h2>Plan settings</h2><div class="stack" style="gap:12px">
    <label class="f">Internship start date<input type="date" id="internStart" value="${esc(internStart())}" style="max-width:220px"></label>
    <label class="row" style="gap:8px"><input type="checkbox" id="satExtra" ${S.set.satExtra?"checked":""}> Add 2 hours of extra A2Z on Saturdays (18:15–20:15)</label>
    <div class="note small">With these settings: A2Z core finishes <b>${fmtY(maxDate(C.live))}</b> · CS &amp; design <b>${fmtY(maxDate(C.mlLive))}</b> · full-stack <b>${fmtY(maxDate(C.fsLive))}</b>.</div></div></div>
  <div class="card"><h2>Edit your daily timings</h2><p class="small muted" style="margin:0 0 8px">Change any time or activity. Changes save automatically. The problem lists don't change, only the timetable you see.</p>
    <div class="seg" role="group" aria-label="Day type">${keys.map(([k,l])=>`<button data-a="rtTab" data-k="${k}" aria-pressed="${(UI.rtOpen||"intern")===k}">${l}</button>`).join("")}</div>
    ${rtEditor(UI.rtOpen||"intern")}</div>
  <div class="card"><h2>Days off · ${offs.length}</h2><p class="small muted" style="margin:0 0 8px">Take a day off from the Today tab or by tapping a day in Month.</p>
    ${offs.length?`<div class="row">${offs.map(d=>`<span class="pill">${fmt(d,{weekday:"short",day:"numeric",month:"short"})} <button class="mini" data-a="dayoff" data-d="${d}" aria-label="Cancel day off ${d}">✕</button></span>`).join("")}</div>`:`<p class="muted">None yet.</p>`}</div>
  <div class="card"><h2>Ground rules</h2><ol class="clean"><li><b>Sundays are fully off.</b> Full study days run 9 to 6.</li><li><b>AI help is fine, but explain every line</b> you commit.</li><li><b>NDA:</b> never paste SEW code or data into AI tools.</li><li><b>25-minute rule:</b> stuck for 25 minutes → read only the hint, then code it yourself.</li><li><b>Explain out loud</b> while solving.</li><li><b>Something green every study day:</b> LeetCode daily question + a GitHub push.</li><li><b>Need a break?</b> Take the day off in the planner. Never skip silently.</li></ol></div>
  <div class="card"><h2>Keeping GitHub and LeetCode green</h2><ol class="clean"><li>Install <a href="${esc(DATA.resources.leethub.url)}" target="_blank" rel="noopener">LeetHub v2</a>, connect it to the repo <b>dsa-2027</b>. Accepted LeetCode/GFG submissions get committed automatically.</li><li>Commits only count with an email linked to your GitHub account, on the default branch of a repo you own.</li><li>Turn on "Private contributions" on your GitHub profile.</li></ol></div>
  <div class="card"><h2>Backup &amp; move progress</h2><p class="small muted" style="margin:0 0 8px">${sync?"Progress syncs to your Claude account automatically.":"This copy saves on this device only. Copy a backup to move progress to another device."}</p>
    <div class="row"><button class="btn" data-a="backupCopy">Copy backup</button><button class="btn" data-a="backupShow">${UI.backup?"Hide":"Restore from backup"}</button><span id="bkmsg" class="small muted"></span></div>
    ${UI.backup?`<textarea id="bkText" style="margin-top:8px;min-height:120px" placeholder="Paste a backup here"></textarea><button class="btn primary" data-a="backupLoad" style="margin-top:6px">Restore</button>`:""}</div>`;}
function rtEditor(k){const r=routine(k);const custom=!!(S.set.routines&&S.set.routines[k]);
  return `<div class="rted" data-k="${k}"><label class="f">Name<input id="rtn_${k}" value="${esc(r.name)}" data-rt="${k}" data-f="name"></label>
  ${r.blocks.map((b,i)=>`<div class="row rtrow"><input id="rt_${k}_${i}_0" value="${esc(b[0])}" data-rt="${k}" data-i="${i}" data-j="0" aria-label="Time" class="mono" style="width:130px"><input id="rt_${k}_${i}_1" value="${esc(b[1])}" data-rt="${k}" data-i="${i}" data-j="1" aria-label="Activity" style="flex:1;min-width:160px"><button class="mini danger" data-a="rtDel" data-k="${k}" data-i="${i}" aria-label="Remove block">✕</button></div>`).join("")}
  <div class="row" style="margin-top:8px"><button class="btn sm" data-a="rtAdd" data-k="${k}">+ Add block</button>${custom?`<button class="btn sm" data-a="rtReset" data-k="${k}">Reset to default</button>`:""}</div></div>`;}
function ensureRt(k){const rs=Object.assign({},S.set.routines||{});if(!rs[k])rs[k]=clone(DATA.routines[k]);S.set=Object.assign({},S.set,{routines:rs});return rs[k];}

/* ================= render + events ================= */
const VIEWS={buy:vBuy,today:vToday,map:vMap,week:vWeek,month:vMonth,a2z:vA2Z,ml:vML,fs:vFS,gym:vGym,later:vLater,career:vCareer,trophies:vTrophies,settings:vSettings};
function route(){const h=(location.hash||"#today").slice(1);return VIEWS[h]?h:"today";}
function render(){if(!DATA)return;const v=route();
  document.querySelectorAll("#tabs a").forEach(a=>{if(a.getAttribute("href")==="#"+v)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current");});
  const G=game();const lb=document.getElementById("lvbadge");if(lb)lb.innerHTML=`<span class="mono">Lv ${G.level}</span> · 🔥 ${G.streak.cur}`;
  const el=document.getElementById("view");const ae=document.activeElement;const kid=ae&&ae.id;const sel=kid&&ae.selectionStart;
  el.innerHTML=VIEWS[v]();if(kid){const n=document.getElementById(kid);if(n&&n.tagName!=="BUTTON"){n.focus();try{n.setSelectionRange(sel,sel);}catch(e){}}}}
window.addEventListener("hashchange",()=>{UI.q="";UI.filter=route()==="a2z"?"core":"all";render();window.scrollTo(0,0);});
const stamp=()=>nowDay();
function markItem(map,key,id){const x=Object.assign({},S[map][id]||{});if(x.d){delete x.d;x.r=[0,0,0];}else{x.d=stamp();x.r=[0,0,0];delete x.k;}S[map][id]=x;save(key);}
document.addEventListener("click",e=>{const b=e.target.closest("[data-a]");if(!b||b.tagName==="SELECT")return;const a=b.dataset.a,id=b.dataset.id;
  if(a==="toggleP")act(()=>markItem("dsa","dsa",id),b);
  else if(a==="toggleM")act(()=>markItem("ml","ml",id),b);
  else if(a==="toggleF")act(()=>markItem("fs","fs",id),b);
  else if(a==="skipF"){const x=Object.assign({},S.fs[id]||{});x.k=!x.k;S.fs[id]=x;save("fs");render();}
  else if(a==="delX"){const o=Object.assign({},S.extra);delete o[id];S.extra=o;save("extra");render();}
  else if(a==="exForm"){UI.exForm=!UI.exForm;render();const n=document.getElementById("ex_t");if(n)n.focus();}
  else if(a==="goFsec"){UI.fsopen[b.dataset.sec]=true;location.hash="#fs";setTimeout(()=>{const n=document.getElementById("sec-fs-"+b.dataset.sec);if(n)n.scrollIntoView({behavior:reduced()?"auto":"smooth"});},60);}
  else if(a==="skipP"||a==="skipM"){const map=a==="skipP"?"dsa":"ml";const x=Object.assign({},S[map][id]||{});x.k=!x.k;S[map][id]=x;save(map);render();}
  else if(a==="paid"){const pd=Object.assign({},S.set.paid||{});if(pd[id])delete pd[id];else pd[id]=todayISO();S.set=Object.assign({},S.set,{paid:pd});save("set");render();}
  else if(a==="incP"){const x=Object.assign({},S.dsa[id]||{});x.inc=!x.inc;S.dsa[id]=x;save("dsa");render();toast(x.inc?"Added to your plan. Dates updated.":"Removed from your plan.");}
  else if(a==="star"){const x=Object.assign({},S.dsa[id]||{});x.s=!x.s;S.dsa[id]=x;save("dsa");render();}
  else if(a==="rev")act(()=>{const x=Object.assign({},S.dsa[id]);const r=(x.r||[0,0,0]).slice();r[+b.dataset.k]=1;x.r=r;S.dsa[id]=x;const d=UI.sel;const h=Object.assign({},S.habits[d]||{});if(!revDue(d).filter(q=>q.p.id!==id).length)h.r=true;S.habits[d]=h;save("dsa");save("habits");},b);
  else if(a==="toggleT")act(()=>{if(S.tasks[id])delete S.tasks[id];else S.tasks[id]=todayISO();save("tasks");},b);
  else if(a==="habit")act(()=>{const d=UI.sel;const h=Object.assign({},S.habits[d]||{});h[b.dataset.k]=!h[b.dataset.k];S.habits[d]=h;save("habits");},b);
  else if(a==="out")act(()=>{const d=UI.sel;const h=Object.assign({},S.habits[d]||{});h.o=Math.max(0,(h.o||0)+(+b.dataset.n));S.habits[d]=h;save("habits");},b);
  else if(a==="toggleC")act(()=>{const c=Object.assign({},S.custom[id]);c.done=!c.done;c.doneOn=c.done?todayISO():null;S.custom[id]=c;save("custom");},b);
  else if(a==="editC"){UI.editC=id;render();const n=document.getElementById("ce_text");if(n)n.focus();}
  else if(a==="cancelC"){UI.editC=null;render();}
  else if(a==="moveC"){const c=Object.assign({},S.custom[id]);let n=addDays(c.date,1);if(dayType(n)==="sun")n=addDays(n,1);c.date=n;S.custom[id]=c;save("custom");toast(`Moved to ${fmt(n,{weekday:"short",day:"numeric",month:"short"})}`);render();}
  else if(a==="delC"){const o=Object.assign({},S.custom);delete o[id];S.custom=o;save("custom");render();}
  else if(a==="dayoff"){const d=b.dataset.d;const off=Object.assign({},S.set.off||{});if(off[d])delete off[d];else off[d]=true;S.set=Object.assign({},S.set,{off});save("set");render();toast(off[d]?"Day off taken. Your plan shifted forward.":"Day off cancelled.");}
  else if(a==="day"||a==="wk"){UI.sel=clampSel(addDays(UI.sel,+b.dataset.n));UI.editC=null;render();}
  else if(a==="goToday"){UI.sel=clampSel(todayISO());UI.month=null;render();}
  else if(a==="open"){UI.sel=clampSel(b.dataset.d);location.hash="#today";}
  else if(a==="goStep"){UI.open[+b.dataset.step]=true;location.hash="#a2z";setTimeout(()=>{const n=document.getElementById("step-"+b.dataset.step);if(n)n.scrollIntoView({behavior:reduced()?"auto":"smooth"});},60);}
  else if(a==="goSec"){UI.mlopen[b.dataset.sec]=true;location.hash="#ml";setTimeout(()=>{const n=document.getElementById("sec-ml-"+b.dataset.sec);if(n)n.scrollIntoView({behavior:reduced()?"auto":"smooth"});},60);}
  else if(a==="mo"){UI.month=b.dataset.m;render();}
  else if(a==="filter"){UI.filter=b.dataset.f;render();}
  else if(a==="openAll"){const r=route();if(r==="ml")secsOf(compute().ML).forEach(s=>UI.mlopen[s.sec]=true);else if(r==="fs")secsOf(compute().FSI).forEach(s=>UI.fsopen[s.sec]=true);else STEPS.forEach(s=>UI.open[s.step]=true);render();}
  else if(a==="closeAll"){const r=route();if(r==="ml")UI.mlopen={};else if(r==="fs")UI.fsopen={};else UI.open={};render();}
  else if(a==="topic"){UI.topic=b.dataset.t;render();}
  else if(a==="pickTopic"){S.set=Object.assign({},S.set,{["topic_"+UI.topic]:b.dataset.v});save("set");render();}
  else if(a==="appForm"){UI.appForm=!UI.appForm;render();}
  else if(a==="delApp"){if(UI.delArm===id){S.apps=S.apps.filter(x=>x.id!==id);UI.delArm=null;save("apps");}else UI.delArm=id;render();}
  else if(a==="editRt"){UI.rtOpen=b.dataset.k;}
  else if(a==="rtTab"){UI.rtOpen=b.dataset.k;render();}
  else if(a==="rtAdd"){const r=ensureRt(b.dataset.k);r.blocks.push(["00:00","New block"]);save("set");render();}
  else if(a==="rtDel"){const r=ensureRt(b.dataset.k);r.blocks.splice(+b.dataset.i,1);save("set");render();}
  else if(a==="rtReset"){const rs=Object.assign({},S.set.routines||{});delete rs[b.dataset.k];S.set=Object.assign({},S.set,{routines:rs});save("set");render();}
  else if(a==="closeModal"){document.getElementById("modal").classList.remove("on");}
  else if(a==="copy"){copyText(report(),"copied","Copied. Paste it to Claude.");}
  else if(a==="backupCopy"){copyText(JSON.stringify(S),"bkmsg","Backup copied. Keep it somewhere safe.");}
  else if(a==="backupShow"){UI.backup=!UI.backup;render();}
  else if(a==="backupLoad"){try{const o=JSON.parse(document.getElementById("bkText").value);for(const k of Object.keys(DOCS))if(o[k]){S[k]=o[k];save(k);}UI.backup=false;render();}catch(err){document.getElementById("bkmsg").textContent="That backup couldn't be read. Paste the whole text.";}}
});
document.addEventListener("keydown",e=>{if(e.key==="Escape")document.getElementById("modal").classList.remove("on");});
document.getElementById("modal").addEventListener("click",e=>{if(e.target.id==="modal")e.target.classList.remove("on");});
function copyText(txt,outId,ok){const out=document.getElementById(outId);try{navigator.clipboard.writeText(txt).then(()=>{if(out)out.textContent=ok;},()=>showText(txt));}catch(err){showText(txt);}}
function showText(txt){const c=document.createElement("div");c.className="card";c.innerHTML=`<h3>Copy this text</h3><textarea style="min-height:200px">${esc(txt)}</textarea>`;document.getElementById("view").prepend(c);}
document.addEventListener("toggle",e=>{const dt=e.target;if(!(dt.matches&&dt.matches("details.step")))return;const k=dt.dataset.kind;const s=k==="a2z"?+dt.dataset.step:dt.dataset.step;const store=k==="ml"?UI.mlopen:k==="fs"?UI.fsopen:UI.open;const was=!!store[s];store[s]=dt.open;if(dt.open&&!was&&!dt.querySelector(".prob"))render();},true);
document.addEventListener("change",e=>{const t=e.target;
  if(t.dataset&&t.dataset.a==="stage")act(()=>{const a=S.apps.find(x=>x.id===t.dataset.id);if(a){a.stage=t.value;a.upd=todayISO();save("apps");}},t);
  else if(t.id==="internStart"&&t.value){S.set=Object.assign({},S.set,{internStart:t.value});save("set");render();}
  else if(t.id==="satExtra"){S.set=Object.assign({},S.set,{satExtra:t.checked});save("set");render();}
  else if(false){}});
let noteTimer=null,rtTimer=null;
document.addEventListener("input",e=>{const t=e.target;
  if(t.id==="dayNote"){const d=t.dataset.date;clearTimeout(noteTimer);noteTimer=setTimeout(()=>{const h=Object.assign({},S.habits[d]||{});h.n=t.value;S.habits[d]=h;save("habits");},700);}
  else if(t.id==="q"||t.id==="qml"||t.id==="qfs"){UI.q=t.value;render();}
  else if(t.dataset&&t.dataset.rt){const k=t.dataset.rt;const r=ensureRt(k);if(t.dataset.f==="name")r.name=t.value;else r.blocks[+t.dataset.i][+t.dataset.j]=t.value;clearTimeout(rtTimer);rtTimer=setTimeout(()=>save("set"),700);}});
document.addEventListener("submit",e=>{const f=e.target;e.preventDefault();
  if(f.id==="appf"){const g=id=>document.getElementById(id).value.trim();if(!g("a_co"))return;
    act(()=>{S.apps.unshift({id:"a"+Date.now().toString(36),co:g("a_co"),role:g("a_role"),tier:g("a_tier"),stage:g("a_stage"),ref:g("a_ref"),link:g("a_link"),notes:g("a_notes"),upd:todayISO()});UI.appForm=false;save("apps");},f);}
  else if(f.id==="exf"){const title=document.getElementById("ex_t").value.trim();if(!title)return;const w=Math.max(0.5,+document.getElementById("ex_w").value||1);const pos=document.getElementById("ex_p").value;
    const id="x"+Date.now().toString(36);S.extra=Object.assign({},S.extra,{[id]:{track:f.dataset.track,title,w,pos,added:new Date().toISOString()}});UI.exForm=false;save("extra");render();toast("Added to your plan. Dates updated.");}
  else if(f.id==="addC"){const text=document.getElementById("c_text").value.trim();if(!text)return;const time=document.getElementById("c_time").value;
    const id="c"+Date.now().toString(36)+Math.random().toString(36).slice(2,5);S.custom=Object.assign({},S.custom,{[id]:{date:UI.sel,text,time,done:false}});save("custom");render();const n=document.getElementById("c_text");if(n)n.focus();}
  else if(f.classList.contains("crow")){const id=f.dataset.id;const c=Object.assign({},S.custom[id]);c.text=document.getElementById("ce_text").value.trim()||c.text;c.time=document.getElementById("ce_time").value;c.date=document.getElementById("ce_date").value||c.date;S.custom[id]=c;UI.editC=null;save("custom");render();}
});
function report(){const C=compute();const G=game();const t=todayISO();const mon=mondayOf(t);const days=[...Array(7)].map((_,i)=>addDays(mon,i)).filter(d=>d<=t);
  const a=days.reduce((x,d)=>x+doneOn(S.dsa,d),0),m=days.reduce((x,d)=>x+doneOn(S.ml,d),0);
  const notes=days.map(d=>hab(d).n?`- ${fmt(d)}: ${hab(d).n.replace(/\n+/g," ")}`:"").filter(Boolean).join("\n");
  return `Weekly report (week of ${fmt(mon)}), as of ${fmt(t)}
Level ${G.level} ${G.rank} · ${G.xp} XP · streak ${G.streak.cur} (best ${G.streak.best}) · perfect days ${G.perfect}
A2Z: ${G.a2z}/${DATA.problems.filter(inPlan).length} (plan by yesterday ${countBy(C.base,addDays(t,-1))}); this week ${a}; finish ${fmt(maxDate(C.live))}
CS & design: ${G.ml}/${C.ML.length} (plan ${countBy(C.mlBase,addDays(t,-1))}); this week ${m}; finish ${fmt(maxDate(C.mlLive))}
Full-stack: ${G.fsn}/${C.FSI.length} (plan ${countBy(C.fsBase,addDays(t,-1))}); finish ${fmt(maxDate(C.fsLive))}
Revision due ${revDue(t).length} · days off ${Object.keys(S.set.off||{}).length} · applications ${S.apps.length}
Logs:\n${notes||"- none"}`;}

/* ================= boot ================= */
fetch("data.json").then(r=>{if(!r.ok)throw new Error("HTTP "+r.status);return r.json();}).then(d=>{DATA=d;
  const s1={},s2={};for(const p of DATA.problems)if(!s1[p.step]){s1[p.step]=1;STEPS.push({step:p.step,name:p.stepName});}
  for(const ch of DATA.chains)for(const m of ch.modules)MODS.push(m);
  UI.sel=clampSel(todayISO());UI.filter="core";loadLocal();render();connect();
}).catch(err=>{document.getElementById("view").innerHTML=`<div class="card"><h2>The plan didn't load</h2><p>Reload the page. If it keeps happening, tell Claude: "planner data.json failed to load (${esc(err.message)})".</p></div>`;});

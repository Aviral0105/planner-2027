"use strict";
/* ================= constants ================= */
const OFF=[3,7,21];
const TRACK={fs:"Full-stack",ml:"CS & design",cs:"CS + design",proj:"Project",career:"Career",cert:"Certification",dsa:"DSA"};
const DIFF={B:"Basic",P:"Pattern",E:"Easy",M:"Medium",H:"Hard"};
const KIND={stretch:"Stretch",learn:"Learn",quiz:"Quiz",practice:"Practice",design:"Mock design",course:"Course",gap:"Gap",build:"Build",extra:"My extra"};
const STAGES=["Target","Applied","OA","Interview","Offer","Rejected"];
const DOCS={dsa:"progress/dsa",ml:"progress/v5cs",fs:"progress/v5fs",ai:"progress/v5ai",dc:"progress/v5dc",cml:"progress/v5cml",gym:"progress/gym",extra:"progress/extra",tasks:"progress/tasks",habits:"progress/habits",apps:"progress/apps",set:"progress/settings",custom:"progress/custom",notes:"progress/notes",read:"progress/read",jobs:"progress/jobs",refs:"progress/refs",jobmeta:"progress/jobmeta"};
const LIMIT="2028-06-30";
const XP={read:10,book:100,P:3,B:5,E:10,M:20,H:35,rev:4,mlHour:10,fs:80,cs:80,proj:150,career:50,cert:200,q:5,g:5,x:10,r:5,custom:10,perfect:50,out:2,applied:10,interview:50,offer:300};
const LV_K=14; /* level L needs LV_K*L*L total XP */
const RANKS=[[0,"Fresher"],[5,"Bug Hunter"],[10,"Array Ace"],[15,"Recursion Ronin"],[20,"Tree Climber"],[25,"Graph Explorer"],[30,"DP Sorcerer"],[35,"System Architect"],[40,"Offer Magnet"]];
const WORLD_ICON=["🌱","🧮","🗺️","🔎","🔤","🔗","🌀","⚡","🧱","🪟","⛰️","💰","🌳","🌲","🕸️","🧙","🔠","👑"];

/* ================= state ================= */
let DATA=null,STEPS=[],MODS=[],SK=[],A2ZEND=null;
const SH=k=>DATA.sheets.find(x=>x.k===k);
const S={dsa:{},ml:{},fs:{},ai:{},dc:{},cml:{},gym:{logs:{},body:[]},extra:{},tasks:{},habits:{},apps:[],set:{off:{},satExtra:false,internStart:null,mode:"balanced"},custom:{},notes:{},read:null,jobs:{},refs:{},jobmeta:{}};
const UI={fold:{},sel:null,month:null,filter:"all",q:"",open:{},sopen:{ml:{},fs:{},ai:{},dc:{},cml:{}},appForm:false,delArm:null,topic:"p2",backup:false,editC:null,rtOpen:null,exForm:false,noteId:null,noteTab:"full",nopen:{},nfilter:"all",nedit:null,ncolor:"y",quiz:{},njump:null,ctab:"jobs",rco:null};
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
const pausedOn=d=>{const p=S.set&&S.set.pause;return !!(p&&p.resume&&d>=(p.from||"")&&d<p.resume);};
function dayType(d,ignoreOff){
  if(!ignoreOff&&S.set.off&&S.set.off[d])return"off";
  const w=dow(d);if(w===0)return"sun";
  if(pausedOn(d))return"exam";
  if(DATA.exam&&d>=DATA.exam[0]&&d<=DATA.exam[1])return"exam";
  if(w===6)return"sat";
  if(d<DATA.exam[0])return"prep";
  return d<internStart()?"full":"intern";
}
function cap(kind,d,ignoreOff){
  const t=dayType(d,ignoreOff);const c=DATA.cap[kind];
  if(t==="off"||t==="sun"||t==="exam")return 0;
  if(kind==="dsa"){if(t==="sat")return S.set.satExtra?c.satExtra:0;return c[t]||0;}
  if(c.boost&&A2ZEND&&d>A2ZEND&&(t==="intern"||t==="full"))return (c[t]||0)+c.boost;
  return c[t]||0;
}
function sheetItems(kind){const base=DATA[kind];const map=S[kind];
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
  const key=JSON.stringify([S.dsa,SK.map(k=>S[k]),S.extra,S.set,liveStart()]);
  if(CACHE&&CACHE.key===key)return CACHE;
  const live=layout(DATA.problems,"dsa",S.dsa,false),base=layout(DATA.problems,"dsa",{},true);
  const byDate={};for(const p of DATA.problems){const d=live[p.id];if(d)(byDate[d]=byDate[d]||[]).push(p);}
  const addCont=(live,byD,items)=>{const byId={};for(const m of items)byId[m.id]=m;for(const[d,ids]of Object.entries(live._cont||{}))for(const id of ids){const L=(byD[d]=byD[d]||[]);if(byId[id]&&!L.includes(byId[id]))L.unshift(byId[id]);}};
  const p2=m=>m?addDays(m,1):null;const X={};
  for(const sh of DATA.sheets){const k=sh.k;A2ZEND=null;const items=sheetItems(k);
    const dep=sh.after&&X[sh.after];
    A2ZEND=maxDate(live)||null;const lv=layout(items,k,S[k],false,dep?p2(maxDate(dep.live)):null);
    A2ZEND=maxDate(base)||null;const bs=layout(DATA[k],k,{},true,dep?p2(maxDate(dep.base)):null);A2ZEND=null;
    const by={};for(const m of items){const d=lv[m.id];if(d)(by[d]=by[d]||[]).push(m);}addCont(lv,by,items);
    X[k]={items,live:lv,base:bs,byDate:by};}
  const ch=chainLayout(false);const mods=MODS.map(m=>Object.assign({},m,ch[m.id]));
  CACHE={key,live,base,byDate,X,ML:X.ml.items,FSI:X.fs.items,mlLive:X.ml.live,mlBase:X.ml.base,fsLive:X.fs.live,fsBase:X.fs.base,mlByDate:X.ml.byDate,fsByDate:X.fs.byDate,mods,career:careerDates()};return CACHE;}
const maxDate=o=>{let m=Object.values(o).reduce((a,b)=>b>a?b:a,"");if(o&&o._cont)for(const k in o._cont)if(k>m)m=k;return m;};

/* ================= storage ================= */
const clone=o=>JSON.parse(JSON.stringify(o));
const uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);
function bodyOf(k){return k==="apps"?{list:S.apps}:k==="habits"?{days:S.habits}:k==="set"?clone(S.set):{items:S[k]};}
function fromBody(k,b){if(!b)return;
  if(k==="apps")S.apps=Array.isArray(b.list)?b.list.slice():[];
  else if(k==="habits")S.habits=Object.assign({},b.days||{});
  else if(k==="set")S.set=Object.assign({off:{},satExtra:false,internStart:null,mode:"balanced"},b,{off:Object.assign({},b.off||{})});
  else S[k]=Object.assign({},b.items||{});}
function cacheLocal(){try{localStorage.setItem("planner2027v2",JSON.stringify(S));}catch(e){}}
function loadLocal(){try{const t=localStorage.getItem("planner2027v2");if(t){const o=JSON.parse(t);for(const k of Object.keys(DOCS))if(o[k])S[k]=o[k];}}catch(e){}}
function setSync(state,txt){document.body.classList.toggle("saving",state==="busy");const d=document.getElementById("syncdot");if(d)d.className="dot "+state;const t=document.getElementById("synctxt");if(t)t.textContent=txt;}
function save(k){cacheLocal();CACHE=null;GCACHE=null;
  if(!db){setSync("off","Saved on this device");schedulePlan();return;}
  dirty[k]=true;setSync("busy","Saving…");clearTimeout(timers[k]);timers[k]=setTimeout(()=>flush(k),600);schedulePlan();}
async function flush(k,retry){
  if(inflight[k])return;inflight[k]=true;dirty[k]=false;
  try{const sent=clone(bodyOf(k));const saved=await db.doc(DOCS[k]).set(sent);setSync("ok","Synced");
    if(saved&&!dirty[k]&&!_eq(saved,sent)){fromBody(k,clone(saved));CACHE=null;GCACHE=null;cacheLocal();if(!isTyping())render();}}
  catch(e){if(e&&e.code==="unavailable"&&!retry){inflight[k]=false;dirty[k]=true;setTimeout(()=>flush(k,true),800+Math.random()*800);return;}
    setSync("off","Couldn't sync. Kept on this device.");}
  inflight[k]=false;if(dirty[k])flush(k);}
function hasLocal(k){const v=S[k];if(Array.isArray(v))return v.length>0;if(k==="set")return Object.keys(v.off||{}).length>0||v.satExtra||!!v.internStart||!!v.routines;return Object.keys(v).length>0;}
/* ================= GitHub database (private repo Aviral0105/planner-data) ================= */
const GH={owner:"Aviral0105",repo:"planner-data",branch:"main"};
const ghTok=()=>{try{return localStorage.getItem("pd_token")||"";}catch(e){return "";}};
const b64enc=s=>{const u=new TextEncoder().encode(s);let b="";for(let i=0;i<u.length;i+=0x8000)b+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000));return btoa(b);};
const b64dec=s=>new TextDecoder().decode(Uint8Array.from(atob(String(s).replace(/\s/g,"")),c=>c.charCodeAt(0)));
/* 3-way merge for sync conflicts: keep what this device changed, take everything else from the server */
const _eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const _isObj=v=>v&&typeof v==="object"&&!Array.isArray(v);
const _idList=v=>Array.isArray(v)&&v.length>0&&v.every(x=>_isObj(x)&&x.id!=null);
function merge3(base,local,remote){
  if(_eq(local,base))return remote;
  if(_eq(remote,base)||remote===undefined)return local;
  if(_isObj(local)&&_isObj(remote)){const b=_isObj(base)?base:{};const out={};
    for(const k of new Set([...Object.keys(remote),...Object.keys(local),...Object.keys(b)])){
      const inL=k in local,inR=k in remote,inB=k in b;
      if(!inL&&inB&&(!inR||_eq(remote[k],b[k])))continue;
      if(!inR&&inB&&(!inL||_eq(local[k],b[k])))continue;
      const v=merge3(b[k],local[k],remote[k]);if(v!==undefined)out[k]=v;}
    return out;}
  if((_idList(local)||_idList(remote))&&Array.isArray(local)&&Array.isArray(remote)){
    const toMap=a=>Object.fromEntries((a||[]).filter(_isObj).map(x=>[String(x.id),x]));
    const m=merge3(toMap(Array.isArray(base)?base:[]),toMap(local),toMap(remote));
    const order=[...local.map(x=>String(x.id)),...remote.map(x=>String(x.id))];const seen=new Set();const out=[];
    for(const id of order)if(!seen.has(id)&&m[id]){seen.add(id);out.push(m[id]);}
    for(const id of Object.keys(m))if(!seen.has(id))out.push(m[id]);
    return out;}
  return local;}
function ghDb(token){
  const base=`https://api.github.com/repos/${GH.owner}/${GH.repo}`;
  const H={Authorization:"Bearer "+token,Accept:"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"};
  const sha={},subs={},bases={};let head=null,queue=Promise.resolve(),pollT=null;
  const err=(r)=>{const e=new Error("GitHub "+r.status);e.code=(r.status===401||r.status===403||r.status===404)?"auth":"unavailable";e.status=r.status;return e;};
  async function fetchDoc(path){
    const r=await fetch(`${base}/contents/${path}.json?ref=${GH.branch}`,{headers:H,cache:"no-store"});
    if(r.status===404){sha[path]=null;return {exists:false,data:null};}
    if(!r.ok)throw err(r);
    const j=await r.json();sha[path]=j.sha;let content=j.content;
    if(!content&&j.git_url){const g=await fetch(j.git_url,{headers:H,cache:"no-store"});if(!g.ok)throw err(g);content=(await g.json()).content;}
    let data={};try{data=JSON.parse(b64dec(content||""));}catch(e){}
    bases[path]=data;return {exists:true,data};}
  const snap=d=>({exists:d.exists,data:()=>d.data,metadata:{fromCache:false}});
  async function put(path,obj,retry){
    if(!(path in sha)){try{await fetchDoc(path);}catch(e){}}
    const body={message:"planner: "+path,content:b64enc(JSON.stringify(obj)),branch:GH.branch};if(sha[path])body.sha=sha[path];
    const r=await fetch(`${base}/contents/${path}.json`,{method:"PUT",headers:Object.assign({"Content-Type":"application/json"},H),body:JSON.stringify(body)});
    if((r.status===409||r.status===422)&&(retry||0)<3){
      const mine=bases[path];let fresh=null;try{fresh=await fetchDoc(path);}catch(e){}
      const merged=fresh&&fresh.exists?merge3(mine,obj,fresh.data):obj;
      return put(path,merged,(retry||0)+1);}
    if(!r.ok)throw err(r);
    const j=await r.json();sha[path]=j.content&&j.content.sha;bases[path]=clone(obj);if(j.commit&&j.commit.sha)head=j.commit.sha;return obj;}
  async function headSha(){const r=await fetch(`${base}/commits/${GH.branch}`,{headers:Object.assign({},H,{Accept:"application/vnd.github.sha"}),cache:"no-store"});if(!r.ok)throw err(r);return (await r.text()).trim();}
  async function poll(){
    try{const h=await headSha();if(h!==head){head=h;for(const p of Object.keys(subs)){try{const d=await fetchDoc(p);for(const s of subs[p])s.ok(snap(d));}catch(e){for(const s of subs[p])s.bad&&s.bad(e);}}}}
    catch(e){if(e.code==="auth")setSync("off","GitHub key not working. Check Settings.");}
  }
  function startPoll(){if(pollT)return;pollT=setInterval(()=>{if(!document.hidden)poll();},60000);document.addEventListener("visibilitychange",()=>{if(!document.hidden)poll();});}
  return {kind:"github",
    doc(path){return {
      get:async()=>snap(await fetchDoc(path)),
      set:(obj)=>{const p=queue.then(()=>put(path,obj));queue=p.catch(()=>{});return p;},
      onSnapshot(ok,bad){(subs[path]=subs[path]||[]).push({ok,bad});fetchDoc(path).then(d=>ok(snap(d)),e=>bad&&bad(e));startPoll();return ()=>{};}
    };},
    async test(){const r=await fetch(base,{headers:H,cache:"no-store"});if(!r.ok)throw err(r);return true;},
    refresh:poll};
}

async function connect(){
  let d=null;
  if(window.claude&&typeof window.claude.use==="function"){try{d=await window.claude.use("db");}catch(e){d=null;}}
  else if(ghTok()){d=ghDb(ghTok());try{await d.test();}catch(e){d=null;setSync("off",e.code==="auth"?"GitHub key not working. Check Settings.":"Can't reach GitHub. Saved on this device.");return;}}
  if(!d){setSync("off",window.claude?"Saved on this device":"Saved on this device only. Add your GitHub key in Settings.");return;}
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
    days[d]={type:routine(routineKey(d)).name,a2z:(C.byDate[d]||[]).map(p=>p.title),csDesign:(C.mlByDate[d]||[]).map(m=>m.title),fullstack:(C.fsByDate[d]||[]).map(m=>m.title),ai:(C.X.ai.byDate[d]||[]).map(m=>m.title),devopsCloud:(C.X.dc.byDate[d]||[]).map(m=>m.title),ml:(C.X.cml.byDate[d]||[]).map(m=>m.title),
      modules:modsOn(d).map(m=>m.title).concat(careerOn(d).map(c=>c.title)),mine:customOn(d).map(c=>(c.time?c.time+" ":"")+c.text),tonight:tonight(d)||""};
    d=addDays(d,1);}
  const str=JSON.stringify(days);if(str===lastPlanStr)return;
  try{await db.doc("progress/plan").set({updated:todayISO(),version:"v5",a2zFinish:maxDate(C.live),csFinish:maxDate(C.mlLive),fsFinish:maxDate(C.fsLive),aiFinish:maxDate(C.X.ai.live),dcFinish:maxDate(C.X.dc.live),mlFinish:maxDate(C.X.cml.live),gym:gymOn(liveStart()).title,days});lastPlanStr=str;}catch(e){}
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
const sheetDoneOn=d=>SK.reduce((a,k)=>a+doneOn(S[k],d),0);
const isPerfect=d=>{const h=hab(d);return !!(h.q&&h.g&&h.x&&(doneOn(S.dsa,d)+sheetDoneOn(d)>0));};
function dayScore(d){const h=hab(d);let s=0;if(h.q)s++;if(h.g)s++;if(doneOn(S.dsa,d)+sheetDoneOn(d)>0)s++;if(h.r||h.x)s++;return s;}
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
const gymShift=d=>{const p=S.set&&S.set.pause;if(!(p&&p.resume&&p.from&&d>=p.resume&&p.resume>DATA.start))return 0;return diffDays(p.from>DATA.start?p.from:DATA.start,p.resume);};
function gymOn(d){const G=DATA.gym;if(pausedOn(d))return{title:"",none:true,paused:true};const de=addDays(d,-gymShift(d));if(d<DATA.start||de>G.end)return{title:"",none:true};const w=dow(d);const p=G.days[String(w)];
  const wk=Math.floor(diffDays(DATA.start,de)/7)+1;let run;
  if(w===0)run="Easy 30 minute walk (optional 10–15 min easy jog).";
  else{const legs=w===3||w===6;let t;
    if(wk<=6){let[j,wl,r]=G.run[wk];if(legs&&r>1)r-=1;t=`Walk 5 min, then jog ${j} min / walk ${wl} min × ${r}, then walk 5 min.`;}
    else{let j=wk===7?20:wk===8?25:Math.min(40,30+5*Math.floor((wk-9)/2));if(legs)j-=5;t=`Walk 5 min, jog ${j} min without stopping, walk 5 min.`;}
    run=`Run week ${wk}: ${t}${legs?" (shorter: leg day)":""}`;}
  return{title:p[0],focus:p[1],lifts:p[2],abs:p[3],forearms:w===0?[]:G.forearms,run,wk};}
/* ---- gym logging + double progression (ported from the gym planner) ---- */
const GL=()=>{if(!S.gym.logs)S.gym.logs={};if(!S.gym.body)S.gym.body=[];return S.gym;};
const gEx=id=>DATA.gym.ex[id];
const gPlan=d=>DATA.gym.plan[String(dow(d))];
const gIds=p=>p.lifts.concat(p.fore,p.abs);
const f2=x=>String(Math.round(x*100)/100);
const restOf=ex=>ex.t!=="load"?45:(ex.hi<=10?90:60);
const minR=sets=>sets.reduce((m,x)=>Math.min(m,x.r),Infinity);
const topW=sets=>sets.reduce((m,x)=>Math.max(m,x.w),0);
const atW=(sets,w)=>sets.filter(x=>Math.abs(x.w-w)<0.001);
const e1rm=en=>en.sets.reduce((b,x)=>x.w>0&&x.r>=1&&x.r<=12?Math.max(b,x.w*(1+x.r/30)):b,0);
function gHist(id,before){return (GL().logs[id]||[]).filter(e=>!before||e.date<before).sort((a,b)=>a.date<b.date?-1:1);}
function gEntry(id,d){return (GL().logs[id]||[]).find(e=>e.date===d);}
function gSuggest(ex,hist){
  if(!hist.length){if(ex.t==="load")return{w:ex.st,target:ex.lo,text:`First session. Start near ${f2(ex.st)} kg and adjust so the last 2 reps of each set feel hard but form stays clean. Aim for ${ex.lo} reps.`};
    if(ex.t==="bw")return{w:0,target:ex.lo,text:`First session. Aim for ${ex.lo} clean reps on every set.`};return{w:0,target:ex.lo,text:`First session. Hold ${ex.lo} seconds on every set.`};}
  const last=hist[hist.length-1];
  if(ex.t==="time"){const sh=minR(last.sets);let n=sh+5;if(n>ex.hi&&sh<ex.hi)n=ex.hi;return{w:0,target:n,text:`Shortest set was ${sh} s. Next: ${n} s on every set.${sh>=ex.hi?` You're past ${ex.hi} s: keep adding 5 s or try a harder variation.`:""}`};}
  if(ex.t==="bw"){const mr=minR(last.sets);if(mr>=ex.hi)return{w:0,target:ex.hi,text:`Every set hit ${ex.hi} reps. Make it harder (3-second lowering or hold 2 kg), then aim for ${ex.lo}+ again.`};const n=Math.min(mr+1,ex.hi);return{w:0,target:n,text:`Lowest set was ${mr} reps. Add one: aim for ${n} on every set.`};}
  const W=topW(last.sets),work=atW(last.sets,W),n=work.length,mr=minR(work);
  if(n>=ex.s&&mr>=ex.hi)return{w:W+ex.inc,target:ex.lo,up:1,text:`All ${ex.s} sets hit ${ex.hi} reps at ${f2(W)} kg. ⬆️ Add ${f2(ex.inc)} kg → ${f2(W+ex.inc)} kg. Start at ${ex.lo} reps.`};
  if(mr>=ex.lo){const rn=Math.min(mr+1,ex.hi);return{w:W,target:rn,text:n<ex.s?`Keep ${f2(W)} kg and finish all ${ex.s} sets (you logged ${n}). Aim for ${rn} reps.`:`Keep ${f2(W)} kg. Lowest set was ${mr}: aim for ${rn} on every set. At ${ex.hi} on all ${ex.s} sets the weight goes up.`};}
  if(hist.length>=2){const pv=hist[hist.length-2];const pw=topW(pv.sets);if(Math.abs(pw-W)<0.001&&minR(atW(pv.sets,pw))<ex.lo){const lo=Math.max(ex.inc,W-ex.inc);return{w:lo,target:ex.lo,down:1,text:`Two sessions under ${ex.lo} reps at ${f2(W)} kg. ⬇️ Step back to ${f2(lo)} kg and build up again.`};}}
  return{w:W,target:ex.lo,text:`Lowest set was ${mr} reps, under ${ex.lo}. Repeat ${f2(W)} kg until every set reaches ${ex.lo}.`};}
const setsTxt=(ex,sets)=>sets.map(x=>ex.t==="load"?`${f2(x.w)}×${x.r}`:ex.t==="time"?`${x.r}s`:String(x.r)).join(", ");
function spark(vals,w,h){if(vals.length<2)return"";const mn=Math.min(...vals),mx=Math.max(...vals),rg=mx-mn||1;const pts=vals.map((v,i)=>`${(i/(vals.length-1)*(w-8)+4).toFixed(1)},${(h-4-(v-mn)/rg*(h-8)).toFixed(1)}`).join(" ");
  return `<svg class="spark" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true"><polyline points="${pts}" fill="none" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="${pts.split(" ").pop().split(",")[0]}" cy="${pts.split(" ").pop().split(",")[1]}" r="3.5" fill="var(--fire)"/></svg>`;}
function exBlock(id,d){const ex=gEx(id);if(!ex)return"";const hist=gHist(id,d);const sug=gSuggest(ex,hist);const cur=gEntry(id,d);const last=hist[hist.length-1];
  const unit=ex.t==="load"?"kg":"";const rl=ex.t==="time"?"sec":"reps";const ser=hist.concat(cur?[cur]:[]).slice(-10).map(e=>ex.t==="load"?topW(e.sets):minR(e.sets));
  const rows=[...Array(ex.s)].map((_,i)=>{const v=cur&&cur.sets[i];return `<div class="gset"><span class="mono small muted">Set ${i+1}</span>${ex.t==="load"?`<input name="w${i}" type="number" inputmode="decimal" step="0.25" min="0" value="${v?f2(v.w):f2(sug.w)}" aria-label="${esc(ex.n)} set ${i+1} weight (kg)"><span class="small muted">kg ×</span>`:""}<input name="r${i}" type="number" inputmode="numeric" min="0" value="${v?v.r:""}" placeholder="${sug.target}" aria-label="${esc(ex.n)} set ${i+1} ${rl}"><span class="small muted">${rl}</span></div>`;}).join("");
  return `<form class="gex ${cur?"logged":""}" data-ex="${id}" data-date="${d}">
  <div class="row" style="justify-content:space-between;align-items:flex-start"><div><div class="ptitle">${esc(ex.n)} ${cur?'<span class="pill ok">Logged ✓</span>':""}</div><div class="small muted">${esc(ex.m)} · ${ex.s} × ${ex.lo}–${ex.hi}${ex.t==="time"?" s":""} · rest ${restOf(ex)} s</div></div>${spark(ser,90,30)}</div>
  <div class="sug ${sug.up?"up":sug.down?"down":""}">${esc(sug.text)}</div>
  ${last?`<div class="small muted">Last time (${fmt(last.date)}): <span class="mono">${esc(setsTxt(ex,last.sets))}</span></div>`:""}
  <div class="gsets">${rows}</div>
  <div class="row" style="justify-content:space-between"><span class="small muted">💡 ${esc(ex.cue)}</span><span class="row">${cur?`<button type="button" class="mini danger" data-a="gDel" data-ex="${id}" data-d="${d}">Clear</button>`:""}<button class="btn sm primary" type="submit">${cur?"Update":"Save sets"}</button></span></div></form>`;}
function gymCard(d,compact){const g=gymOn(d);
  if(g.none)return `<div class="card"><h3>🏋️ Workout</h3><p class="small muted">${g.paused?`Gym is paused. Your program picks up where you left off on ${fmt(S.set.pause.resume,{weekday:"short",day:"numeric",month:"short"})}.`:`The gym schedule runs 1 Dec → ${fmt(DATA.gym.end)}. Ask Claude to extend it.`}</p></div>`;
  const p=gPlan(d);const ids=gIds(p);const logged=ids.filter(id=>gEntry(id,d)).length;
  const lines=ids.map(id=>{const ex=gEx(id);const sg=gSuggest(ex,gHist(id,d));const done=gEntry(id,d);return `<div class="gxr ${done?"gdone":""}"><span>${done?"✅ ":""}${esc(ex.n)}</span><span class="mono">${ex.t==="load"?`${f2(sg.w)} kg × ${sg.target}`:ex.t==="time"?`${sg.target} s`:`${sg.target} reps`}${sg.up?" ⬆️":sg.down?" ⬇️":""}</span></div>`;}).join("");
  return `<div class="card gymc"><div class="row" style="justify-content:space-between"><h3><span class="emo">🏋️</span> ${esc(g.title)}</h3>${ids.length?`<span class="pill ${logged===ids.length?"ok":"acc"}">${logged}/${ids.length} logged</span>`:""}</div>
  <div class="small muted">${esc(g.focus)}${ids.length?" · today's targets:":""}</div>${lines?`<div class="gx">${lines}</div>`:""}
  ${ids.length?`<a class="btn sm primary" style="margin-top:10px;display:inline-block;text-decoration:none" href="#gym" data-a="gymGo" data-d="${d}">Log sets →</a>`:""}
  <div class="note small" style="margin-top:10px"><b>Evening:</b> ${esc(g.run)}</div></div>`;}
function statusOf(id,start,end,d){if(S.tasks[id])return["Done","ok"];if(!start)return["Not scheduled",""];if(d<start)return["Upcoming",""];if(d>end)return["Overdue","bad"];return["In progress","acc"];}

/* ================= game ================= */
const levelOf=xp=>Math.floor(Math.sqrt(xp/LV_K));
const rankOf=l=>{let r=RANKS[0][1];for(const[a,n]of RANKS)if(l>=a)r=n;return r;};
function xpForDay(d){let x=0;
  for(const p of DATA.problems){const s=S.dsa[p.id];if(s&&s.d===d)x+=XP[p.diff];}
  const C0=compute();for(const k of SK)for(const m of C0.X[k].items){const s=S[k][m.id];if(s&&s.d===d)x+=Math.round(m.w*XP.mlHour);}
  const h=hab(d);for(const k of["q","g","x","r"])if(h[k])x+=XP[k];x+=(h.o||0)*XP.out;
  for(const c of Object.values(S.custom))if(c&&c.done&&c.doneOn===d)x+=XP.custom;
  if(isPerfect(d))x+=XP.perfect;
  return x;}
function game(){
  if(GCACHE)return GCACHE;
  let xp=0,hard=0,revs=0,gym=0,perfect=0;
  for(const p of DATA.problems){const s=S.dsa[p.id];if(!s)continue;if(s.d){xp+=XP[p.diff];if(p.diff==="H")hard++;}const r=s.r||[];for(const f of r)if(f){xp+=XP.rev;revs++;}}
  const C0=compute();for(const k of SK)for(const m of C0.X[k].items)if(itemDone(k,m.id))xp+=Math.round(m.w*XP.mlHour);
  for(const id of Object.keys(S.tasks)){const m=MODS.find(x=>x.id===id);xp+=m?XP[m.track]||80:(id.startsWith("cert")?XP.cert:XP.career);}
  for(const[d,h]of Object.entries(S.habits)){if(!h)continue;for(const k of["q","g","x","r"])if(h[k])xp+=XP[k];xp+=(h.o||0)*XP.out;if(h.x)gym++;if(isPerfect(d)){xp+=XP.perfect;perfect++;}}
  for(const c of Object.values(S.custom))if(c&&c.done)xp+=XP.custom;
  {const R=rd();for(const d of Object.keys(R.log))if(readOn(d)>=R.goal)xp+=XP.read;xp+=Object.values(R.books).filter(x=>x.done).length*XP.book;}
  xp+=Object.keys(S.set.projms||{}).length*XP.proj;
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
    ["aiall","🤖","AI Engineer","Finish the whole AI sheet",DATA.ai.every(m=>itemDone("ai",m.id)||m.kind==="stretch")],
    ["dcall","☁️","Cloud Captain","Finish the DevOps + Cloud sheet",DATA.dc.every(m=>itemDone("dc",m.id)||m.kind==="stretch")],
    ["mlall","📈","Model Maker","Finish the classical ML sheet",DATA.cml.every(m=>itemDone("cml",m.id)||m.kind==="stretch")],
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
  for(const sh of DATA.sheets){const L=C.X[sh.k].byDate[d]||[];if(L.length)q.push({k:sh.k,name:`${sh.icon} Today's ${sh.tab} items`,have:L.filter(x=>itemDone(sh.k,x.id)).length,need:L.length,xp:L.reduce((s,x)=>s+Math.round(x.w*XP.mlHour),0)});}
  if(ty==="sat"||due)q.push({k:"rev",name:due?`Re-solve ${due} due problem${due>1?"s":""}`:"Revision session",have:h.r?1:0,need:1,xp:XP.r,hab:"r"});
  q.push({k:"q",name:"LeetCode daily question",have:h.q?1:0,need:1,xp:XP.q,hab:"q"});
  q.push({k:"g",name:"Push to GitHub",have:h.g?1:0,need:1,xp:XP.g,hab:"g"});
  {const R=rd();if(curBook())q.push({k:"read",name:`📖 Read ${R.goal} pages`,have:Math.min(readOn(d),R.goal),need:R.goal,xp:XP.read});}
  if(!gymOn(d).none)q.push({k:"x",name:dow(d)===0?"Easy walk":"Workout: "+(gymOn(d).title||"gym"),have:h.x?1:0,need:1,xp:XP.x,hab:"x"});
  const mine=customOn(d);if(mine.length)q.push({k:"mine",name:"Your own tasks",have:mine.filter(c=>c.done).length,need:mine.length,xp:mine.length*XP.custom});
  return q;}

/* ================= effects ================= */
function toast(html,cls,ms){ms=ms||2400;const t=document.createElement("div");t.className="toast "+(cls||"");t.innerHTML=html;document.getElementById("toasts").appendChild(t);setTimeout(()=>t.classList.add("out"),ms);setTimeout(()=>t.remove(),ms+500);}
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
  if(gain>0){floatXP(gain,el);const lg=document.querySelector(".logo i");if(lg){lg.classList.remove("yay");void lg.offsetWidth;lg.classList.add("yay");}}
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
  <div class="plinks">${o.revBtn||""}${p.lc?`<a class="lclink" href="https://leetcode.com/problems/${p.lc}/" target="_blank" rel="noopener">LeetCode ↗</a>`:`<a href="${lcUrl(p.q)}" target="_blank" rel="noopener" title="No direct LeetCode problem in Striver's sheet">LC search</a>`}<a href="${gfgUrl(p.q)}" target="_blank" rel="noopener">GFG</a><a href="${ytUrl(p.q)}" target="_blank" rel="noopener">Video</a>
  <button class="star ${x.s?"on":""}" data-a="star" data-id="${p.id}" aria-label="Mark as hard for me" title="Hard for me">★</button>${done?"":p.opt?`<button class="mini" data-a="incP" data-id="${p.id}">${x.inc?"Remove":"Add to plan"}</button>`:`<button class="mini" data-a="skipP" data-id="${p.id}">${skip?"Restore":"Skip"}</button>`}</div></div>`;}
function mlRow(m,o,kind){o=o||{};kind=kind||"ml";const x=S[kind][m.id]||{};const done=!!x.d,skip=isSkip(kind,m.id);const C=compute();const live=C.X[kind].live;
  const meta=[`<span class="pill k-${m.kind}">${KIND[m.kind]||"Learn"}</span>`];if(m.iv)meta.push(`<span class="pill acc">Interview</span>`);if(m.opt)meta.push(`<span class="pill">Optional</span>`);
  meta.push(`<span class="xpc">+${Math.round(m.w*XP.mlHour)} XP</span>`,`${m.sec} · ${+(+m.w).toFixed(1)} h`);
  if(o.showDate&&!done&&!skip&&live[m.id])meta.push(`planned ${fmt(live[m.id])}`);if(done)meta.push(`done ${fmt(x.d)}`);if(skip)meta.push("skipped");
  if(!o.showDate&&!done&&live[m.id]&&live[m.id]<UI.sel)meta.push(`<span class="pill warn">continued from ${fmt(live[m.id])}</span>`);
  return `<div class="prob ${done?"done":""} ${skip?"skipped":""}"><button class="chk" data-a="toggleS" data-k="${kind}" data-id="${m.id}" aria-pressed="${done}" aria-label="${done?"Mark not done":"Mark done"}: ${esc(m.title)}">✓</button>
  <div><div class="ptitle">${esc(m.title)}</div>${m.detail?`<div class="pdet small muted">${esc(m.detail)}</div>`:""}<div class="pmeta">${meta.join(" · ")}</div></div>
  <div class="plinks">${NOTE_ITEMS[m.id]?`<button class="mini nlink" data-a="goNote" data-t="${NOTE_ITEMS[m.id].t}" data-s="${NOTE_ITEMS[m.id].s}">📖 Notes</button>`:""}${(m.res||[]).slice(0,2).map(r=>`<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.name)}</a>`).join("")}${m.kind==="extra"?`<button class="mini danger" data-a="delX" data-id="${m.id}">Remove</button>`:""}${done?"":`<button class="mini" data-a="skipS" data-k="${kind}" data-id="${m.id}">${skip?"Restore":"Skip"}</button>`}</div></div>`;}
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
  return `<div class="herob">${ring(pct,52,6,G.level,"LV","lv")}<div class="hb-mid"><div class="row" style="gap:8px"><b class="rank">${esc(G.rank)}</b><span class="small muted mono">${G.xp.toLocaleString("en-IN")} XP</span></div><div class="xpbar"><span style="width:${(pct*100).toFixed(1)}%"><i class="runner" aria-hidden="true"></i></span></div></div>
  <div class="hb-stats"><span class="chipstat fire">🔥 <b>${G.streak.cur}</b></span><span class="chipstat">⚡ <b>+${G.todayXp}</b></span><span class="chipstat">🏅 <b>${G.badges.filter(b=>b.got).length}</b></span></div></div>`;}

/* ================= views ================= */
function fold(key,head,body,openDefault,cls){const o=key in UI.fold?UI.fold[key]:!!openDefault;
  return `<details class="fold ${cls||""}" data-fold="${key}" ${o?"open":""}><summary>${head}<span class="chev" aria-hidden="true">›</span></summary><div class="fbody">${body}</div></details>`;}
function vToday(){
  const C=compute();const d=UI.sel;const t=todayISO();const ls=liveStart();const type=dayType(d);const past=d<ls;
  let a2z=C.byDate[d]||[];let missed=0;const shs={};for(const k of SK)shs[k]=C.X[k].byDate[d]||[];
  if(past){a2z=DATA.problems.filter(p=>S.dsa[p.id]&&S.dsa[p.id].d===d);for(const k of SK)shs[k]=C.X[k].items.filter(m=>S[k][m.id]&&S[k][m.id].d===d);missed=DATA.problems.filter(p=>C.base[p.id]===d&&!isDone(p.id)).length;}
  const due=revDue(d<t?d:t);const mods=modsOn(d);const car=careerOn(d);const mine=customOn(d);const h=hab(d);
  const isOff=type==="off";const canOff=!past&&type!=="sun"&&type!=="exam";const rest=type==="sun"||isOff||type==="exam";
  const qs=quests(d);const qDone=qs.filter(q=>q.have>=q.need).length;const r=routine(routineKey(d));
  const work=[];let firstOpen=false;const op=done=>{if(!done&&!firstOpen){firstOpen=true;return true;}return false;};
  if(a2z.length){const n=a2z.filter(p=>isDone(p.id)).length;work.push(fold(d+"a2z",`<span class="fh"><span class="emo">🧩</span> A2Z</span><span class="pill ${n===a2z.length?"ok":""}">${n}/${a2z.length}</span>`,`<div class="plist">${a2z.map(p=>probRow(p)).join("")}</div>${missed?`<p class="small muted">${missed} planned problem(s) moved forward automatically.</p>`:""}`,op(n===a2z.length)));}
  for(const sh of DATA.sheets){const L=shs[sh.k];if(!L.length)continue;const n=L.filter(x=>itemDone(sh.k,x.id)).length;work.push(fold(d+sh.k,`<span class="fh"><span class="emo">${sh.icon}</span> ${esc(sh.tab)}</span><span class="pill ${n===L.length?"ok":""}">${n}/${L.length}</span>`,`<div class="plist">${L.map(m=>mlRow(m,{},sh.k)).join("")}</div><a class="small" href="#${sh.k}">Open the whole sheet →</a>`,op(n===L.length)));}
  if(due.length&&!past)work.push(fold(d+"rev",`<span class="fh"><span class="emo">🔁</span> Revision</span><span class="pill warn">${due.length} due</span>`,`<div class="plist">${due.slice(0,8).map(x=>probRow(x.p,{extra:`<span class="pill warn">Day ${OFF[x.k]} re-solve</span>`,revBtn:`<button class="btn sm" data-a="rev" data-id="${x.p.id}" data-k="${x.k}">Re-solved</button>`})).join("")}</div>`,type==="sat"));
  const extras=[];
  if(mods.length+car.length)extras.push(fold(d+"car",`<span class="fh">🎯 Career &amp; certs</span><span class="pill">${mods.length+car.length}</span>`,`<div class="tasks">${mods.map(m=>modCard(m,d)).join("")}${car.map(c=>modCard(c,d)).join("")}</div>`,false));
  extras.push(fold(d+"tasks",`<span class="fh">📝 My tasks</span><span class="pill">${mine.length}</span>`,`<div class="plist">${mine.map(customRow).join("")||`<p class="small muted">Add anything: a lecture, an errand, a reminder.</p>`}</div><form id="addC" class="row addc"><input id="c_time" type="time" aria-label="Time (optional)"><input id="c_text" placeholder="Add a task" aria-label="New task" required style="flex:1;min-width:120px"><button class="btn primary sm" type="submit">Add</button></form>`,mine.length>0));
  extras.push(fold(d+"tl",`<span class="fh">⏰ Timetable</span><span class="small muted">${esc(r.name)}</span>`,`<div class="tl">${r.blocks.map(b=>`<div class="b"><span class="t">${esc(b[0])}</span><span>${esc(b[1])}</span></div>`).join("")}</div><a class="small" href="#settings" data-a="editRt" data-k="${routineKey(d)}">Edit timings</a>`,false));
  if(d>="2027-03-01")extras.push(fold(d+"ref",`<span class="fh">✉️ Referral messages</span><span class="pill">${h.o||0}/5</span>`,`<div class="row"><button class="btn sm" data-a="out" data-n="-1" aria-label="One less">−</button><span class="mono big2">${h.o||0}</span><button class="btn sm" data-a="out" data-n="1" aria-label="One more">+</button></div>`,false));
  extras.push(fold(d+"log",`<span class="fh">📓 Daily log</span><span class="small muted">${h.n?"written":"empty"}</span>`,`<textarea id="dayNote" data-date="${d}" aria-label="Log for the day" placeholder="What you learned, what was hard, what's blocked">${esc(h.n||"")}</textarea>`,false));
  const g=gymOn(d);const gp=gPlan(d);const gids=g.none?[]:gIds(gp);const glog=gids.filter(id=>gEntry(id,d)).length;
  const gymMini=g.none?"":`<a class="gymmini" href="#gym" data-a="gymGo" data-d="${d}"><span class="emo">🏋️</span><span><b>${esc(g.title)}</b><span class="small muted"> · ${gids.length?`${glog}/${gids.length} logged`:"rest + walk"}</span></span><span class="chev">›</span></a>`;
  return `${heroBar()}
  <div class="dayhead"><div class="daynav"><button class="btn icon" data-a="day" data-n="-1" aria-label="Previous day">‹</button><button class="btn icon" data-a="day" data-n="1" aria-label="Next day">›</button>${d!==clampSel(t)?`<button class="btn sm" data-a="goToday">Today</button>`:""}</div>
    <div style="flex:1;min-width:180px"><h1>${fmtLong(d)}</h1><div class="small muted">${esc(r.name)} · ${diffDays(d,DATA.planEnd)} days to 9 July</div></div>
    ${canOff?`<button class="btn sm ${isOff?"":"warnb"}" data-a="dayoff" data-d="${d}">${isOff?"Cancel day off":"Day off"}</button>`:""}</div>
  ${t<DATA.start?`<div class="note">🌱 Fresh start: Day 1 is <b>${fmt(DATA.start,{weekday:"long",day:"numeric",month:"long"})}</b>. Nothing before it counts, so there is no backlog. Below is your first day.</div>`:""}
  ${projTodayNote(d)}
  ${buyDue(d).length&&d>=todayISO()?`<div class="note small">💳 To buy soon: ${buyDue(d).map(b=>esc(b.name.split(" (")[0])).join(" · ")} · <a href="#buy">Purchases →</a></div>`:""}
  ${rest?`<div class="card restcard"><div class="resticon" aria-hidden="true">${type==="sun"?"🌴":type==="exam"?"📝":"😌"}</div><div><h2>${type==="sun"?"Sunday. Rest day.":type==="exam"?(pausedOn(d)?"Study plan paused":"Exams: plan paused"):"Day off"}</h2><p class="muted small">${type==="sun"?"Recharge, see your people, come back hungry on Monday.":type==="exam"?(pausedOn(d)?`Your study plan restarts on ${fmt(S.set.pause.resume,{weekday:"short",day:"numeric",month:"short"})}. Gym is paused too. Jobs and referrals still update every morning in <a href="#career">Career</a>.`:"Nothing is scheduled 5–15 Dec. Keep the workout going (and your 20 pages)."):"Everything planned for today moved to your next study days."}</p></div></div>${gymMini}${readMini(d)}${mine.length?extras[0]:""}`:`
  <div class="todaygrid"><div class="stack">
    <div class="card questcard"><div class="row" style="justify-content:space-between"><h2>Today's quests</h2><span class="pill ${qDone===qs.length?"ok":"acc"}">${qDone}/${qs.length}${qDone===qs.length?" · Perfect":""}</span></div>
      <div class="quests">${qs.map(questRow).join("")}</div></div>
    ${work.length?`<div class="card"><h2>Today's work</h2><div class="folds">${work.join("")}</div></div>`:""}
  </div><div class="stack">
    ${gymMini}
    ${readMini(d)}
    <div class="card"><h2>More for today</h2><div class="folds">${extras.join("")}</div></div>
  </div></div>`}`;
}
function starList(){const st=DATA.problems.filter(p=>S.dsa[p.id]&&S.dsa[p.id].s);if(!st.length)return"";return `<h3 style="margin-top:12px">Starred · ${st.length}</h3><div class="plist">${st.slice(0,10).map(p=>probRow(p)).join("")}</div>`;}

function vMap(){const C=compute();const t=todayISO();
  const worlds=STEPS.map((s,i)=>{const ps=DATA.problems.filter(p=>p.step===s.step&&inPlan(p));if(!ps.length)return null;const dn=ps.filter(p=>isDone(p.id)).length;const pct=dn/ps.length;
    const started=dn>0;const cleared=dn===ps.length;const end=C.live[ps[ps.length-1].id];
    return {s,i,ps,dn,pct,started,cleared,end};}).filter(Boolean);
  const curIdx=worlds.findIndex(w=>!w.cleared);
  const tree=(items,live,kind)=>secsOf(items).map(s=>{const ms=items.filter(m=>m.sec===s.sec);const dn=ms.filter(m=>itemDone(kind,m.id)).length;return {s,ms,dn,pct:dn/ms.length,end:live[ms[ms.length-1].id]};});

  const zone=(x,i,cur,a)=>`<button class="world ${x.dn===x.ms.length?"cleared":i===cur?"current":x.dn?"started":"locked"}" data-a="goSec" data-k="${a}" data-sec="${x.s.sec}">${ring(x.pct,56,6,x.s.sec,"","ml")}<span class="wdesc">${esc(x.s.name)}</span><span class="wmeta mono">${x.dn}/${x.ms.length} · ${x.dn===x.ms.length?"Mastered":"ends "+fmt(x.end)}</span>${i===cur?`<span class="you">Current</span>`:""}</button>`;
  return `${heroBar()}<div class="dayhead"><div><h1>World map</h1><div class="small muted">Every world and zone in your plan. Tap one to jump to it.</div></div></div>
  <h2 class="sech">Striver A2Z worlds</h2>
  <div class="worlds">${worlds.map(w=>`<button class="world ${w.cleared?"cleared":w===worlds[curIdx]?"current":w.started?"started":"locked"}" data-a="goStep" data-step="${w.s.step}">
    <span class="wicon" aria-hidden="true">${WORLD_ICON[w.i]||"⭐"}</span>${ring(w.pct,64,7,Math.round(w.pct*100)+"%","",w.cleared?"done":"")}
    <span class="wname">World ${w.s.step}</span><span class="wdesc">${esc(w.s.name.replace(/\[.*?\]/g,"").trim())}</span><span class="wmeta mono">${w.dn}/${w.ps.length} · ${w.cleared?"Cleared":"ends "+fmt(w.end)}</span>
    ${w===worlds[curIdx]?`<span class="you">You are here</span>`:""}${w===worlds[worlds.length-1]?`<span class="boss">BOSS</span>`:""}</button>`).join("")}</div>
  ${DATA.sheets.map(sh=>{const xs=tree(C.X[sh.k].items,C.X[sh.k].live,sh.k);const cur=xs.findIndex(x=>x.dn<x.ms.length);return `<h2 class="sech">${sh.icon} ${esc(sh.title)}</h2><div class="worlds ml">${xs.map((x,i)=>zone(x,i,cur,sh.k)).join("")}</div>`;}).join("")}`;}

function vWeek(){const C=compute();const mon=mondayOf(UI.sel);const days=[...Array(7)].map((_,i)=>addDays(mon,i));const t=todayISO();
  const ps=days.flatMap(d=>C.byDate[d]||[]),ms=days.flatMap(d=>SK.flatMap(k=>(C.X[k].byDate[d]||[]).map(m=>Object.assign({_k:k},m)))),fz=[];
  const steps=[...new Set(ps.map(p=>"A2Z World "+p.step+": "+p.stepName))],secs=[...new Set(ms.map(m=>SH(m._k).tab+" "+m.sec+": "+m.secName).concat(fz.map(m=>"Full-stack "+m.sec+": "+m.secName)))];
  const mods=C.mods.filter(m=>m.start&&m.start<=days[6]&&m.end>=days[0]);
  const wxp=days.reduce((a,d)=>a+xpForDay(d),0);
  return `<div class="dayhead"><div class="daynav"><button class="btn" data-a="wk" data-n="-7" aria-label="Previous week">‹</button><button class="btn" data-a="wk" data-n="7" aria-label="Next week">›</button><button class="btn" data-a="goToday">This week</button></div>
  <div><h1>Week of ${fmt(mon,{day:"numeric",month:"long"})}</h1><div class="small muted">${ps.length} A2Z · ${ms.length} sheet items · ${wxp} XP earned</div></div></div>
  <div class="card"><h3>This week's mission</h3><ul class="clean">${steps.concat(secs).map(s=>`<li>${esc(s)}</li>`).join("")}${mods.map(m=>`<li><span class="tr tr-${m.track}">${TRACK[m.track]}</span> ${esc(m.title)} ${S.tasks[m.id]?'<span class="pill ok">Done</span>':""}</li>`).join("")}</ul></div>
  <div class="week">${days.map(d=>{const a=C.byDate[d]||[],m=SK.flatMap(k=>(C.X[k].byDate[d]||[]).map(x=>Object.assign({_k:k},x))),f=[],mine=customOn(d);const ty=dayType(d);const pf=isPerfect(d);
    return `<button class="wd ${d===t?"today":""} ${ty==="sun"||ty==="off"?"restd":""} ${pf?"perfect":""}" data-a="open" data-d="${d}"><span class="dn">${fmt(d,{weekday:"short",day:"numeric"})}${pf?" ⭐":""}</span><span class="small muted">${esc(routine(routineKey(d)).name)}</span>
    ${a.length?`<span class="small"><b>${a.filter(p=>isDone(p.id)).length}/${a.length}</b> A2Z</span><ul>${a.slice(0,4).map(p=>`<li class="${isDone(p.id)?"d":""}">${esc(p.title)}</li>`).join("")}${a.length>4?`<li>+${a.length-4} more</li>`:""}</ul>`:""}
    ${m.length?`<span class="small"><b>${m.filter(x=>itemDone(x._k,x.id)).length}/${m.length}</b> sheet items</span><ul>${m.map(x=>`<li class="${itemDone(x._k,x.id)?"d":""}">${SH(x._k).icon} ${esc(x.title)}</li>`).join("")}</ul>`:""}
    ${f.length?`<span class="small"><b>${f.filter(x=>fsDone(x.id)).length}/${f.length}</b> full-stack</span><ul>${f.map(x=>`<li class="${fsDone(x.id)?"d":""}">${esc(x.title)}</li>`).join("")}</ul>`:""}
    ${mine.length?`<span class="small"><b>${mine.filter(c=>c.done).length}/${mine.length}</b> mine</span>`:""}
    <span class="small muted">🏋️ ${esc(gymOn(d).title||"")}</span></button>`;}).join("")}</div>`;}

function vMonth(){const C=compute();const ym=UI.month||UI.sel.slice(0,7);const[y,mo]=ym.split("-").map(Number);const first=`${ym}-01`;
  const n=new Date(Date.UTC(y,mo,0)).getUTCDate();const lead=(dow(first)+6)%7;const t=todayISO();const cells=[];
  for(let i=0;i<lead;i++)cells.push(`<div class="cell empty"></div>`);
  for(let i=1;i<=n;i++){const d=`${ym}-${pad(i)}`;const a=(C.byDate[d]||[]).length,m=SK.reduce((s,k)=>s+(C.X[k].byDate[d]||[]).length,0);const ty=dayType(d);const sc=dayScore(d);
    const lab=ty==="sun"?"Rest":ty==="off"?"Off":ty==="exam"?(pausedOn(d)?"Paused":"Exams"):(a||m?`${a}+${m}`:(ty==="sat"?"Revision":""));
    cells.push(`<button class="cell s${sc} ${d===t?"today":""} ${ty==="off"?"offc":""}" data-a="open" data-d="${d}" aria-label="${fmtLong(d)}"><span class="n">${i}${isPerfect(d)?" ⭐":""}</span><span class="c">${lab}</span></button>`);}
  const prev=parse(first);prev.setUTCMonth(prev.getUTCMonth()-1);const next=parse(first);next.setUTCMonth(next.getUTCMonth()+1);
  const steps=[...new Set(DATA.problems.filter(p=>(C.live[p.id]||"").startsWith(ym)).map(p=>"World "+p.step))];
  const secs=[...new Set(SK.flatMap(k=>C.X[k].items.filter(m=>(C.X[k].live[m.id]||"").startsWith(ym)).map(m=>SH(k).icon+" "+m.sec)))];
  const g=DATA.monthGates[ym];
  return `<div class="dayhead"><div class="daynav"><button class="btn" data-a="mo" data-m="${iso(prev).slice(0,7)}" aria-label="Previous month">‹</button><button class="btn" data-a="mo" data-m="${iso(next).slice(0,7)}" aria-label="Next month">›</button></div>
  <div><h1>${parse(first).toLocaleDateString("en-IN",{timeZone:"UTC",month:"long",year:"numeric"})}</h1></div></div>
  <div class="card"><div><b>This month:</b> ${esc(steps.concat(secs).join(" · ")||"—")}</div>${g?`<div style="margin-top:4px"><b>Boss gate by month end:</b> ${esc(g)}</div>`:""}</div>
  <div class="card"><div class="cal">${["Mon","Tue","Wed","Thu","Fri","Sat","Sun"].map(x=>`<div class="dh">${x}</div>`).join("")}${cells.join("")}</div>
  <div class="legend" style="margin-top:10px">Less <i style="background:var(--h0)"></i><i style="background:var(--h1)"></i><i style="background:var(--h2)"></i><i style="background:var(--h3)"></i><i style="background:var(--h4)"></i> More · numbers are A2Z + sheet items · ⭐ perfect day · tap a day to open it</div></div>`;}

function filterBar(id,stars){const f=UI.filter;return `<div class="card row"><div class="seg" role="group" aria-label="Filter">${(stars?[["core","Core"]]:[]).concat([["all","All"],["todo","To do"],["done","Done"],["skip","Skipped"]]).concat(stars?[["star","Starred"],["lc","LeetCode"],["lccore","LeetCode · core"]]:[]).map(([k,l])=>`<button data-a="filter" data-f="${k}" aria-pressed="${f===k}">${l}</button>`).join("")}</div>
  <input id="${id}" type="search" placeholder="Search" value="${esc(UI.q)}" aria-label="Search" style="flex:1;min-width:150px"><button class="btn" data-a="openAll">Expand all</button><button class="btn" data-a="closeAll">Collapse</button></div>`;}
function vA2Z(){const C=compute();const total=DATA.problems.filter(p=>!p.opt||(S.dsa[p.id]&&(S.dsa[p.id].inc||S.dsa[p.id].d))).length,done=doneBy(S.dsa,"9999"),t=todayISO();const pl=countBy(C.base,addDays(t,-1));
  const f=UI.filter,q=UI.q.trim().toLowerCase();
  const match=p=>{const x=S.dsa[p.id]||{};if(f==="core"&&p.opt&&!x.inc)return false;if(f==="todo"&&(x.d||x.k||(p.opt&&!x.inc)))return false;if(f==="done"&&!x.d)return false;if(f==="star"&&!x.s)return false;if(f==="skip"&&!isSkip("dsa",p.id))return false;if(f==="lc"&&!p.lc)return false;if(f==="lccore"&&(!p.lc||(p.opt&&!x.inc)))return false;if(q&&!p.title.toLowerCase().includes(q))return false;return true;};
  const any=f!=="all"||q;
  return `<div class="dayhead"><div><h1>Striver A2Z sheet</h1><div class="small muted">Interview cut: <b>${DATA.problems.filter(p=>!p.opt).length} core problems</b> are scheduled; ${DATA.problems.filter(p=>p.opt).length} are optional (patterns, extra hards, topics you're already strong in). Tap "Add to plan" on any optional one. <b>${DATA.problems.filter(p=>p.lc).length} problems</b> link straight to their LeetCode page (${DATA.problems.filter(p=>p.lc&&!p.opt).length} of them core): use the <b>LeetCode</b> filter to list them. Finish line: <b>${fmtY(maxDate(C.live))}</b>.</div></div></div>
  <div class="kpis"><div class="kpi"><div class="l">Done</div><div class="v">${done}/${total}</div><div class="bar"><span style="width:${(done/total*100).toFixed(1)}%"></span></div></div>
  <div class="kpi"><div class="l">vs original plan</div><div class="v" style="color:var(${done>=pl?"--done":"--bad"})">${done>=pl?"+":""}${done-pl}</div><div class="s muted">${pl} planned by yesterday</div></div>
  <div class="kpi"><div class="l">Starred</div><div class="v">${Object.values(S.dsa).filter(x=>x&&x.s).length}</div><div class="s muted">Saturday revisits</div></div></div>
  ${filterBar("q",true)}
  ${STEPS.map(s=>{const all=DATA.problems.filter(p=>p.step===s.step);const ps=all.filter(inPlan);const dn=ps.filter(p=>isDone(p.id)).length;const vis=all.filter(match);if(any&&!vis.length)return"";const open=any||UI.open[s.step];
    const lecs=[...new Set(all.map(p=>p.lec))];const pl=ps.map(p=>C.live[p.id]).filter(Boolean).sort();const d0=pl[0],d1=pl[pl.length-1];
    return `<details class="step" id="step-${s.step}" data-step="${s.step}" data-kind="a2z" ${open?"open":""}><summary><div><h3>${WORLD_ICON[s.step-1]||""} World ${s.step}: ${esc(s.name)}</h3><div class="small muted mono">${ps.length?`${fmt(d0)} → ${fmt(d1)} · ${ps.length} core`:"optional world"}${all.length>ps.length?` · ${all.length-ps.length} optional`:""}</div></div><div class="bar"><span style="width:${ps.length?(dn/ps.length*100).toFixed(1):0}%"></span></div><span class="mono small">${dn}/${ps.length}</span></summary>
    <div class="body">${open?lecs.map(l=>{const lp=vis.filter(p=>p.lec===l);if(!lp.length)return"";return `<div class="lec"><h4>${esc(lp[0].lecName)}</h4><div class="plist">${lp.map(p=>probRow(p,{showDate:true})).join("")}</div></div>`;}).join(""):""}</div></details>`;}).join("")}`;}

function vSheet(kind){const C=compute();const sh=SH(kind);const items=C.X[kind].items;const live=C.X[kind].live;const base=C.X[kind].base;const openS=UI.sopen[kind];
  const total=items.length,done=items.filter(m=>itemDone(kind,m.id)).length,hrs=items.reduce((a,m)=>a+(+m.w),0),hd=items.filter(m=>itemDone(kind,m.id)).reduce((a,m)=>a+(+m.w),0);
  const t=todayISO(),pl=countBy(base,addDays(t,-1));const f=UI.filter,q=UI.q.trim().toLowerCase();
  const match=m=>{const x=S[kind][m.id]||{};if(f==="todo"&&(x.d||x.k))return false;if(f==="done"&&!x.d)return false;if(f==="skip"&&!isSkip(kind,m.id))return false;if(q&&!m.title.toLowerCase().includes(q))return false;return true;};const any=f!=="all"||q;
  const title=sh.icon+" "+sh.title;const lead=sh.lead;
  const exs=Object.entries(S.extra).filter(([,e])=>e&&e.track===kind);
  return `<div class="dayhead"><div><h1>${title}</h1><div class="small muted">${lead} ${total} items, about ${Math.round(hrs)} hours. Finish line: <b>${fmtY(maxDate(live))}</b>.</div></div></div>
  <div class="kpis"><div class="kpi"><div class="l">Done</div><div class="v">${done}/${total}</div><div class="bar"><span style="width:${hrs?(hd/hrs*100).toFixed(1):0}%"></span></div><div class="s muted">${Math.round(hd)} of ${Math.round(hrs)} h</div></div>
  <div class="kpi"><div class="l">vs original plan</div><div class="v" style="color:var(${done>=pl?"--done":"--bad"})">${done>=pl?"+":""}${done-pl}</div></div>
  <div class="kpi"><div class="l">Starts</div><div class="v sm2">${fmt(Object.values(live).sort()[0])}</div></div></div>
  <div class="card"><div class="row" style="justify-content:space-between"><h3>My extra learning</h3><button class="btn sm ${UI.exForm?"":"primary"}" data-a="exForm">${UI.exForm?"Close":"+ Add something to learn"}</button></div>
    <p class="small muted" style="margin:4px 0 0">Add any topic you want to learn. It gets scheduled into this sheet's daily slot, earns XP and shifts with days off.</p>
    ${UI.exForm?`<form id="exf" class="row" style="margin-top:10px;align-items:flex-end" data-track="${kind}"><label class="f" style="flex:1;min-width:200px">What will you build or learn?<input id="ex_t" required placeholder="e.g. Build a Kafka consumer for chat events"></label><label class="f">Hours<input id="ex_w" type="number" min="0.5" max="40" step="0.5" value="2" style="width:90px"></label><label class="f">Schedule it<select id="ex_p"><option value="next">Next (before current items)</option><option value="end">At the end</option></select></label><button class="btn primary" type="submit">Add</button></form>`:""}
    ${exs.length?`<div class="plist" style="margin-top:8px">${items.filter(m=>m.kind==="extra").map(m=>mlRow(m,{showDate:true},kind)).join("")}</div>`:""}</div>
  ${kind==="ml"?`<a class="hubtile" href="#notes" style="margin-bottom:12px"><span class="hubicon">📖</span><span><b>Notes for this sheet</b><span class="small muted">Full notes with diagrams, sticky short notes, quizzes</span></span><span class="chev">›</span></a>`:""}
  ${filterBar("qs",false)}
  ${secsOf(items).map(s=>{const ms=items.filter(m=>m.sec===s.sec);const dn=ms.filter(m=>itemDone(kind,m.id)).length;const vis=ms.filter(match);if(any&&!vis.length)return"";const open=any||openS[s.sec];
    return `<details class="step" id="sec-${kind}-${s.sec}" data-step="${s.sec}" data-kind="${kind}" ${open?"open":""}><summary><div><h3>${esc(s.sec)} · ${esc(s.name)}</h3><div class="small muted mono">${fmt(live[ms[0].id])} → ${fmt(live[ms[ms.length-1].id])} · ${Math.round(ms.reduce((a,m)=>a+(+m.w),0))} h</div></div><div class="bar"><span style="width:${(dn/ms.length*100).toFixed(1)}%"></span></div><span class="mono small">${dn}/${ms.length}</span></summary>
    <div class="body">${open?`<div class="plist">${vis.map(m=>mlRow(m,{showDate:true},kind)).join("")}</div>`:""}</div></details>`;}).join("")}`;}
const vML=()=>vSheet("ml"),vFS=()=>vSheet("fs"),vAI=()=>vSheet("ai"),vDC=()=>vSheet("dc"),vCML=()=>vSheet("cml");

function vGym(){const d=UI.sel;const G=DATA.gym;const g=gymOn(d);const p=gPlan(d);const ids=gIds(p);const mon=mondayOf(d);const days=[...Array(7)].map((_,i)=>addDays(mon,i));
  const allIds=Object.keys(G.ex);const pick=UI.gex||"bench";const pex=gEx(pick);const ph=gHist(pick);
  const body=GL().body.slice().sort((a,b)=>a.date<b.date?-1:1);const bw=body.map(x=>x.kg);
  const wkAvg=k=>{const L=body.filter(x=>x.date>=addDays(k,-6)&&x.date<=k);return L.length?L.reduce((a,x)=>a+x.kg,0)/L.length:null;};const a1=wkAvg(todayISO()),a0=wkAvg(addDays(todayISO(),-7));
  return `<div class="dayhead"><div class="daynav"><button class="btn" data-a="day" data-n="-1" aria-label="Previous day">‹</button><button class="btn" data-a="day" data-n="1" aria-label="Next day">›</button><button class="btn" data-a="goToday">Today</button></div>
  <div><h1>🏋️ ${esc(fmtLong(d))}: ${esc(g.title||"—")}</h1><div class="small muted">${esc(g.focus||"")} · log every set; the next target adjusts itself (double progression, same rules as your <a href="${esc(G.link)}" target="_blank" rel="noopener">gym planner</a>).</div></div></div>
  <div class="gweek">${days.map(x=>{const gx=gymOn(x);const pl=gPlan(x);const n=gIds(pl).filter(id=>gEntry(id,x)).length;const tot=gIds(pl).length;return `<button class="gday ${x===d?"today":""} ${tot&&n===tot&&!gx.paused?"done":""}" data-a="gymDay" data-d="${x}"><span class="mono small">${fmt(x,{weekday:"short",day:"numeric"})}</span><b>${esc(gx.paused?"Paused":(gx.title||"—"))}</b><span class="small muted">${gx.paused?"gym paused":tot?`${n}/${tot} logged`:"rest"}</span></button>`;}).join("")}</div>
  ${ids.length?`<div class="card"><div class="row" style="justify-content:space-between"><h2>Log today's sets</h2><span class="pill acc">${ids.filter(id=>gEntry(id,d)).length}/${ids.length} logged</span></div>
    <p class="small muted" style="margin:2px 0 8px">${esc(G.how[0])} ${esc(G.how[1])}</p>
    <h3 class="gsec">Main lifts</h3>${p.lifts.map(id=>exBlock(id,d)).join("")}
    <h3 class="gsec">Forearms</h3>${p.fore.map(id=>exBlock(id,d)).join("")}
    <h3 class="gsec">Abs</h3>${p.abs.map(id=>exBlock(id,d)).join("")}</div>`:`<div class="card restcard"><div class="resticon">😴</div><div><h2>Rest day</h2><p class="muted">No lifting. Easy 30 minute walk, stretching, sleep.</p></div></div>`}
  <div class="note"><b>🏃 Evening:</b> ${esc(g.run||"")}</div>
  <div class="grid2"><div class="card"><div class="row" style="justify-content:space-between"><h2>📈 Progress</h2><select id="gexPick" aria-label="Exercise">${allIds.map(k=>`<option value="${k}" ${k===pick?"selected":""}>${esc(gEx(k).n)}</option>`).join("")}</select></div>
    ${ph.length?`<div class="chartbox">${spark(ph.map(e=>pex.t==="load"?topW(e.sets):minR(e.sets)),520,140)}</div><div class="small muted">${pex.t==="load"?"Top working weight (kg)":pex.t==="time"?"Shortest hold (s)":"Lowest reps"} per session${pex.t==="load"?` · best estimated 1-rep max ${f2(Math.round(Math.max(...ph.map(e1rm))*10)/10)} kg`:""}</div>
    <div class="tbl" style="margin-top:8px"><table><thead><tr><th>Date</th><th>Sets</th>${pex.t==="load"?"<th>Est. 1RM</th>":""}</tr></thead><tbody>${ph.slice().reverse().slice(0,12).map(e=>`<tr><td class="mono">${fmt(e.date)}</td><td class="mono">${esc(setsTxt(pex,e.sets))}</td>${pex.t==="load"?`<td class="mono">${f2(Math.round(e1rm(e)*10)/10)}</td>`:""}</tr>`).join("")}</tbody></table></div>`:`<p class="muted small">No sessions logged for ${esc(pex.n)} yet. Log a workout and your progress line appears here.</p>`}</div>
  <div class="card"><h2>⚖️ Body weight</h2><form id="bwf" class="row" style="margin:6px 0 10px"><input id="bw_kg" type="number" inputmode="decimal" step="0.1" min="30" max="250" placeholder="kg" aria-label="Body weight in kg" style="width:110px" required><input id="bw_d" type="date" value="${esc(todayISO())}" aria-label="Date"><button class="btn primary sm" type="submit">Log</button></form>
    ${bw.length?`${spark(bw.slice(-30),300,90)}<div class="kpis" style="margin-top:8px"><div class="kpi"><div class="l">Latest</div><div class="v sm2">${f2(bw[bw.length-1])} kg</div></div><div class="kpi"><div class="l">7-day avg</div><div class="v sm2">${a1?f2(Math.round(a1*10)/10)+" kg":"—"}</div>${a1&&a0?`<div class="s muted">${a1-a0>=0?"+":""}${f2(Math.round((a1-a0)*10)/10)} vs last week</div>`:""}</div></div>
      <div class="plist" style="margin-top:8px">${body.slice().reverse().slice(0,7).map(x=>`<div class="gxr"><span class="mono">${fmt(x.date)}</span><span class="mono">${f2(x.kg)} kg <button class="mini danger" data-a="bwDel" data-d="${x.date}" aria-label="Delete ${x.date}">✕</button></span></div>`).join("")}</div>`:`<p class="small muted">Weigh in each morning (same conditions). The 7-day average is the number to watch.</p>`}</div></div>
  <div class="card"><h2>Evening run build-up</h2><div class="tbl"><table><thead><tr><th>Week</th><th>Starts</th><th>Plan (one round less / 5 min less on leg days)</th></tr></thead><tbody>${[...Array(13)].map((_,i)=>{const w=i+1;const st=addDays(DATA.start,7*i);const r=w<=6?G.run[w]:null;const t=r?`Jog ${r[0]} / walk ${r[1]} min × ${r[2]}`:`Jog ${w===7?20:w===8?25:Math.min(40,30+5*Math.floor((w-9)/2))} min straight`;return `<tr><td class="mono">${w}</td><td class="mono">${fmt(st)}</td><td>${t}</td></tr>`;}).join("")}</tbody></table></div></div>`;}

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

function secDate(k,sec,which){const C=compute();const X=C.X[k];if(!X)return null;
  const its=sec?X.items.filter(m=>m.sec===sec):X.items;const ds=its.map(m=>X.live[m.id]).filter(Boolean).sort();if(!ds.length)return null;
  if(which==="start")return ds[0];if(which==="end")return maxDate(sec?Object.fromEntries(its.map(m=>[m.id,X.live[m.id]])):X.live)||ds[ds.length-1];return ds[Math.floor(ds.length/2)];}
function projDates(P){const st=secDate(...P.start),en=secDate(...P.end);const disc=st?(dow(st)===6?st:addDays(st,-((dow(st)+1)%7))):null;return{st,en,disc};}
function projTodayNote(d){return (DATA.projects||[]).map(P=>{const x=projDates(P);if(!x.disc)return"";
  if(d===x.disc)return `<div class="note projnote">${P.icon} <b>Project ${P.n} discussion day.</b> Open a chat with Claude in project L and say "Let's define Project ${P.n}". Building starts ${fmt(x.st,{weekday:"short",day:"numeric",month:"short"})}. <a href="#proj">Projects →</a></div>`;
  const left=diffDays(d,x.disc);if(left>0&&left<=7)return `<div class="note">${P.icon} Project ${P.n} discussion in ${left} day${left>1?"s":""} (${fmt(x.disc)}). <a href="#proj">Projects →</a></div>`;return"";}).join("");}
function vProj(){const t=todayISO();
  return `<div class="dayhead"><div><h1>🚀 Projects</h1><div class="small muted">Two complete products you can defend line by line. Dates follow your live plan, so they move if you take days off. Each topic gets decided with Claude on its discussion day.</div></div></div>
  ${(DATA.projects||[]).map(P=>{const x=projDates(P);const ms=P.ms.map(m=>({t:m[0],d:secDate(m[1],m[2],m[3])}));const done=S.set.projms||{};
    return `<div class="card projcard"><div class="row" style="justify-content:space-between"><h2><span class="emo">${P.icon}</span> ${esc(P.title)}</h2><span class="pill ${x.st&&x.st<=t?"acc":""}">${x.st&&x.st<=t?"In progress":"Starts "+fmt(x.st)}</span></div>
    <p class="small muted" style="margin:4px 0 10px">${esc(P.why)} ${esc(P.lane)}.</p>
    <div class="kpis"><div class="kpi"><div class="l">Discussion</div><div class="v sm2">${fmt(x.disc,{weekday:"short",day:"numeric",month:"short"})}</div><div class="s muted">pick the topic with Claude</div></div><div class="kpi"><div class="l">Start building</div><div class="v sm2">${fmt(x.st,{weekday:"short",day:"numeric",month:"short"})}</div></div><div class="kpi"><div class="l">Finish</div><div class="v sm2">${fmt(x.en,{day:"numeric",month:"short"})}</div></div></div>
    <div class="plist" style="margin-top:10px">${ms.map((m,i)=>{const id=P.id+"_"+i;const dn=!!done[id];return `<div class="prob ${dn?"done":""}"><button class="chk" data-a="projMs" data-id="${id}" aria-pressed="${dn}" aria-label="Milestone done: ${esc(m.t)}">✓</button><div><div class="ptitle">${esc(m.t)}</div><div class="pmeta">from ~${fmt(m.d)}</div></div><div></div></div>`;}).join("")}</div>
    ${S.set["topic_"+P.id]?`<div class="note small" style="margin-top:8px"><b>Topic:</b> ${esc(S.set["topic_"+P.id])}</div>`:`<form class="row ptopic" data-p="${P.id}" style="margin-top:10px"><input name="t" placeholder="Topic (fill in after the discussion)" aria-label="Project ${P.n} topic" style="flex:1;min-width:180px"><button class="btn sm" type="submit">Save topic</button></form>`}</div>`;}).join("")}`;}

const STUDY=["a2z","ml","fs","ai","dc","cml","notes","note"];const MORE=["buy","map","trophies","settings","later","read"];
function vStudy(){const C=compute();const G=game();
  const tile=(href,icon,name,dn,tot,fin)=>`<a class="hubtile" href="#${href}">${ring(tot?dn/tot:0,54,6,Math.round(tot?dn/tot*100:0)+"%","",dn>=tot&&tot?"done":"ml")}<span><b>${icon} ${esc(name)}</b><span class="small muted">${dn}/${tot} · finish ${fmt(fin)}</span></span><span class="chev">›</span></a>`;
  const core=DATA.problems.filter(inPlan);
  return `<div class="dayhead"><div><h1>📚 Study</h1><div class="small muted">Everything you're learning, one tap away.</div></div></div>
  <div class="hub"><a class="hubtile" href="#notes"><span class="hubicon">📖</span><span><b>Notes by Claude</b><span class="small muted">Full notes, diagrams, sticky revision notes, quizzes</span></span><span class="chev">›</span></a>${tile("a2z","🧩","Striver A2Z",core.filter(p=>isDone(p.id)).length,core.length,maxDate(C.live))}
  ${DATA.sheets.map(sh=>tile(sh.k,sh.icon,sh.tab,C.X[sh.k].items.filter(m=>itemDone(sh.k,m.id)).length,C.X[sh.k].items.length,maxDate(C.X[sh.k].live))).join("")}</div>`;}
function vMore(){const tile=(h,i,n,s)=>`<a class="hubtile" href="#${h}"><span class="hubicon">${i}</span><span><b>${n}</b><span class="small muted">${s}</span></span><span class="chev">›</span></a>`;
  return `<div class="dayhead"><div><h1>⋯ More</h1></div></div><div class="hub">${tile("read","📖","Reading","Books + 20 pages a day")}${tile("buy","💳","Purchases","What to buy and when")}${tile("map","🗺️","World map","Every world and zone")}${tile("trophies","🏆","Trophies","Ranks, badges, checkpoints")}${tile("settings","⚙️","Settings","Timings, backup, day types")}</div>`;}
function vPlanSeg(cur){return `<div class="seg" role="group" aria-label="Plan view"><button data-a="goRoute" data-r="week" aria-pressed="${cur==="week"}">Week</button><button data-a="goRoute" data-r="month" aria-pressed="${cur==="month"}">Month</button></div>`;}
function vLater(){
  return `<div class="dayhead"><div><h1>Phase 2–3: not sorted yet</h1><div class="small muted">These sections stay empty until we decide them together. Nothing here is scheduled yet.</div></div></div>
  <div class="topics">${DATA.later.map(x=>`<div class="topic"><h3>${esc(x.title)}</h3><p class="small muted"><b>${esc(x.when)}</b></p><p>${esc(x.note)}</p></div>`).join("")}</div>
  <div class="card"><h2>Already decided for Phase 2–3</h2><ul class="clean"><li><b>Full-stack:</b> 100xDevs spine + gap items (see the Full-stack tab).</li><li><b>Certifications:</b> AWS SAA (late Apr) · Terraform Associate (early May) · AWS ML Engineer Associate (early Jun). See Career.</li><li><b>Java:</b> only if March job data demands it.</li></ul></div>`;}

/* ================= career: jobs + referrals ================= */
const JCAT=[["want","⭐ Wants (₹25L+ full-time)"],["need","✅ Needs (₹12L+ full-time)"],["intern","🎓 Internships (₹50k+/month)"]];
const jBucket=j=>j.cat==="check"?(/intern/i.test((j.type||"")+" "+(j.role||""))?"intern":"need"):j.cat;
/* One card per company + role: the daily task sometimes adds the same role under two requisition numbers.
   The card kept is the applied one, else an active one (not "skip"), else the oldest; the others become "also posted" links. */
const jKey=j=>((j.co||"")+"|"+(j.role||"")).toLowerCase().replace(/[^a-z0-9|]/g,"");
const jobsArr=()=>{const all=Object.entries(S.jobs||{}).map(([id,j])=>Object.assign({},j,{id}));const g=new Map();
  for(const j of all){const k=jKey(j);(g.get(k)||g.set(k,[]).get(k)).push(j);}
  const rank=j=>(j.applied?0:j.cat!=="skip"?1:2);
  return [...g.values()].map(L=>{if(L.length===1)return L[0];L.sort((x,y)=>rank(x)-rank(y)||((x.added||"")<(y.added||"")?-1:1));
    const top=Object.assign({},L[0]);top.alts=L.slice(1).filter(x=>x.cat!=="skip"&&x.link&&x.link!==top.link).map(x=>x.link).concat(top.alts||[]);return top;});};
const refsArr=()=>Object.entries(S.refs||{}).map(([id,r])=>Object.assign({},r,{id}));
const daysSince=d=>d?Math.round((new Date(todayISO())-new Date(d))/864e5):0;
const refStage=r=>r.dropped?"dropped":r.replied?"replied":!r.sent?"new":!r.accepted?"pending":!r.msgOn?"msgdue":"waiting";
const refDue=r=>{const st=refStage(r);if(st==="pending")return daysSince(r.nudgeOn||r.sentOn)>=5;if(st==="waiting")return (r.nudges||0)<2&&daysSince(r.nudgeOn||r.msgOn)>=5;return false;};
const refGhost=r=>refStage(r)==="waiting"&&(r.nudges||0)>=2&&daysSince(r.nudgeOn)>=5;
const refJobLink=r=>{const j=jobsArr().find(x=>x.co===r.co&&!x.applied&&x.cat!=="skip")||jobsArr().find(x=>x.co===r.co);return j&&j.link||"";};
const nudgeText=r=>{const f=(r.name||"").split(" ")[0];const l=refJobLink(r);return (r.nudges||0)>=1?`Hi ${f}, one last gentle follow-up on the ${r.role||"role"} at ${r.co}. If a referral isn't possible, no worries at all — I'd still be grateful for any tip on the hiring process. Thanks for your time! – Aviral`:`Hi ${f}, hope you're doing well! Just following up on my earlier message about the ${r.role||"role"} at ${r.co}${l?` (${l})`:""}. I know you're busy — if you're able to refer me, I can send my resume right away. If not, no problem at all. Thank you! – Aviral`;};
const isOpenJob=j=>!!j&&!j.applied&&j.cat!=="skip";
const dlSoon=j=>{const t=todayISO();return !!(isOpenJob(j)&&j.dl&&j.dl>=t&&j.dl<=addDays(t,3));};
function jobStats(){const J=jobsArr(),R=refsArr(),open=J.filter(isOpenJob);const c=k=>open.filter(j=>jBucket(j)===k).length;
  return {want:c("want"),need:c("need"),intern:c("intern"),dl:J.filter(dlSoon).length,applied:S.apps.filter(x=>x&&x.stage&&x.stage!=="Target").length,sent:R.filter(r=>r.sent).length,replied:R.filter(r=>r.replied).length,accepted:R.filter(r=>refStage(r)==="msgdue").length,due:R.filter(r=>refDue(r)||refGhost(r)).length};}
function jobCard(j){const nref=refsArr().filter(r=>r.co===j.co).length;
  return `<div class="jcard ${j.applied?"done":""}">
  <div class="jtop"><div><b>${esc(j.co)}</b> <span class="muted">· ${esc(j.role)}</span></div>${j.applied?`<span class="pill ok">✔ Applied ${j.appliedOn?fmt(j.appliedOn):""}</span>`:""}</div>
  <div class="pmeta">${j.verified==="live"?`<span class="pill ok">✓ Open · checked ${j.checked?fmt(j.checked):""}</span>`:j.verified==="list"?`<span class="pill">On job list ${j.checked?fmt(j.checked):""} · open link to confirm</span>`:j.verified==="unknown"?`<span class="pill warn">⚠ Couldn't check · open the link first</span>`:""}<span class="pill ${j.cat==="check"?"warn":"acc"}">${esc(j.pay||"Pay not published")}</span>${j.loc?`<span>📍 ${esc(j.loc)}</span>`:""}${j.type?`<span>${esc(j.type)}</span>`:""}${j.dl?`<span class="pill ${dlSoon(j)?"bad":""}">⏳ Deadline ${fmt(j.dl)}</span>`:""}</div>
  ${j.notes?`<div class="small muted">${esc(j.notes)}</div>`:""}
  <div class="jbtns">${j.link?`<a class="btn primary" href="${esc(j.link)}" target="_blank" rel="noopener">Apply ↗</a>`:""}${(j.alts||[]).map((u,i)=>`<a class="btn" href="${esc(u)}" target="_blank" rel="noopener" title="The same role, posted again under another requisition">Also posted ${j.alts.length>1?"#"+(i+2)+" ":""}↗</a>`).join("")}
  <button class="btn ${j.applied?"":"go"}" data-a="jApplied" data-id="${j.id}">${j.applied?"↩ Undo: I didn't apply":"✔ I applied"}</button>
  ${nref?`<button class="btn" data-a="jRefs" data-co="${esc(j.co)}">🤝 ${nref} referral${nref>1?"s":""}</button>`:""}
  ${j.alumni?`<a class="btn" href="${esc(j.alumni)}" target="_blank" rel="noopener">🎓 Thapar alumni ↗</a>`:""}
  ${j.applied?"":`<button class="btn expbtn" data-a="jExpired" data-id="${j.id}" title="The job is closed or the link doesn't work">🚫 Expired</button>`}</div></div>`;}
function refGuide(r){const st=refStage(r),d=daysSince(r.nudgeOn||r.sentOn),f=esc((r.name||"").split(" ")[0]);
  if(st==="pending"&&refDue(r))return `<div class="fguide"><b>⏳ Request not accepted yet (${daysSince(r.sentOn)} days).</b> You can't message ${f} until they accept, and a second request would annoy them. Do this:<ol><li><b>Apply to the job anyway</b> — don't wait for a referral.</li><li>Tap <b>🔁 Try someone else</b> and send a request to another person at ${esc(r.co)} (a Thapar alum if possible).</li><li>Still pending after 3 weeks? Withdraw the request on LinkedIn (My Network → Manage → Sent) and tap <b>✕ Move on</b>.</li></ol><div class="jbtns"><button class="btn go" data-a="rAcc" data-id="${r.id}">✔ They accepted</button><button class="btn" data-a="rOther" data-co="${esc(r.co)}">🔁 Try someone else at ${esc(r.co)}</button><button class="btn" data-a="rWait" data-id="${r.id}">⏳ Remind me in 5 days</button><button class="btn" data-a="rDrop" data-id="${r.id}">✕ Move on</button></div></div>`;
  if(st==="msgdue")return `<div class="fguide"><b>🤝 ${f} accepted!</b> Tap <b>5 · Copy referral message</b>, send it in your LinkedIn chat with ${f}, then tap <b>✔ Message sent</b> so I can remind you if they go quiet.<div class="jbtns"><button class="btn go" data-a="rMsg" data-id="${r.id}">✔ Message sent</button></div></div>`;
  if(st==="waiting"&&refDue(r))return `<div class="fguide"><b>👻 Accepted but no reply (${daysSince(r.nudgeOn||r.msgOn)} days).</b> ${(r.nudges||0)?"This is your last nudge.":"Send one short, polite nudge."} Copy it, send it in your LinkedIn chat, then tap <b>✔ Nudge sent</b>.<div class="jbtns"><button class="btn primary" data-a="rNudge" data-id="${r.id}">📋 Copy nudge</button><button class="btn go" data-a="rNudged" data-id="${r.id}">✔ Nudge sent</button><button class="btn" data-a="rDrop" data-id="${r.id}">✕ Move on</button></div></div>`;
  if(refGhost(r))return `<div class="fguide"><b>👻 No reply after 2 nudges.</b> Stop following up with ${f} — more messages won't help. Apply directly if you haven't, try another person at ${esc(r.co)}, then tap <b>✕ Move on</b>.<div class="jbtns"><button class="btn" data-a="rOther" data-co="${esc(r.co)}">🔁 Try someone else at ${esc(r.co)}</button><button class="btn" data-a="rDrop" data-id="${r.id}">✕ Move on</button></div></div>`;
  if(st==="waiting")return `<div class="small muted">✉ Message sent ${fmt(r.nudgeOn||r.msgOn)}${r.nudges?` · ${r.nudges} nudge${r.nudges>1?"s":""}`:""}. Waiting for a reply — I'll remind you after 5 days.</div>`;
  if(st==="dropped")return `<div class="small muted">✕ Moved on ${r.droppedOn?fmt(r.droppedOn):""}. <button class="mini" data-a="rUndrop" data-id="${r.id}">Undo</button></div>`;
  return "";}
function refCard(r){const due=refDue(r);
  return `<div class="jcard ${r.replied?"done":""} ${due?"hot":""} ${r.accepted&&!r.replied?"acc":""}">
  <div class="jtop"><div><b>${esc(r.name)}</b> <span class="muted">· ${esc(r.their||"")}</span>${r.alum==="Yes"?` <span class="pill acc">Thapar alum</span>`:""}</div>
  ${(()=>{const st=refStage(r);return st==="replied"?`<span class="pill ok">💬 Replied</span>`:st==="dropped"?`<span class="pill">✕ Moved on</span>`:st==="msgdue"?`<span class="pill acc">🤝 Accepted · send message 5</span>`:st==="waiting"?(due||refGhost(r)?`<span class="pill bad">👻 No reply</span>`:`<span class="pill acc">✉ Message sent</span>`):st==="pending"?(due?`<span class="pill bad">⏳ Not accepted yet</span>`:`<span class="pill warn">Request sent ${fmt(r.sentOn)}</span>`):"";})()}</div>
  ${refGuide(r)}
  ${r.notes?`<div class="small muted">⚠ ${esc(r.notes)}</div>`:""}
  <div class="jbtns"><a class="btn primary" href="${esc(r.link)}" target="_blank" rel="noopener">1 · Open profile ↗</a>
  <button class="btn" data-a="rCopy" data-id="${r.id}" data-f="note">2 · Copy note</button>
  <button class="btn ${r.sent?"":"go"}" data-a="rSent" data-id="${r.id}">${r.sent?"↩ Not sent":"3 · ✔ Request sent"}</button>
  <button class="btn ${r.replied?"":"go"}" data-a="rReplied" data-id="${r.id}">${r.replied?"↩ No reply":"4 · ✔ They replied"}</button>
  <button class="btn" data-a="rCopy" data-id="${r.id}" data-f="msg">5 · Copy referral message</button></div></div>`;}
function vJobs(){const J=jobsArr();if(!J.length)return `<div class="card muted">No jobs yet. The first batch lands tomorrow at 7:44 am.</div>`;
  const byDl=(a,b)=>(a.dl||"9999").localeCompare(b.dl||"9999");
  const rank=j=>(j.verified==="live"?0:1);const ord=(a,b)=>rank(a)-rank(b)||byDl(a,b)||(b.added||"").localeCompare(a.added||"");
  const jf=UI.jf||"all";const cnt=k=>J.filter(j=>jBucket(j)===k&&!j.applied).length;
  const chips=`<div class="seg" role="group" aria-label="Show" style="margin-bottom:12px"><button data-a="jf" data-k="all" aria-pressed="${jf==="all"}">All</button>${JCAT.map(([k,l])=>`<button data-a="jf" data-k="${k}" aria-pressed="${jf===k}">${l.split(" (")[0]} (${cnt(k)})</button>`).join("")}</div>`;
  if(jf==="dl"){const L=J.filter(j=>dlSoon(j)&&!j.applied).sort(byDl);return chips+`<div class="card hotcard"><h2>⏳ Deadline in the next 3 days <span class="pill bad">${L.length}</span></h2><div class="small muted" style="margin-bottom:8px">Apply to these first. <button class="mini" data-a="jf" data-k="all">✕ Show all jobs</button></div><div class="jlist">${L.length?L.map(jobCard).join(""):`<div class="muted">No deadlines in the next 3 days. 🎉</div>`}</div></div>`;}
  const sec=chips+JCAT.filter(([k])=>jf==="all"||jf===k).map(([k,l])=>{const L=J.filter(j=>jBucket(j)===k&&!j.applied).sort(ord);return L.length?`<div class="card"><h2>${l} <span class="pill">${L.length}</span></h2><div class="jlist">${L.map(jobCard).join("")}</div></div>`:"";}).join("");
  const done=J.filter(j=>j.applied);const skip=J.filter(j=>j.cat==="skip"&&!j.applied);
  return `<div class="hint">👉 Tap <b>Apply ↗</b>, apply on the company site, then tap <b>✔ I applied</b>. <br>🚫 Job closed or link not working? Tap <b>🚫 Expired</b> — it leaves your list at once, and the morning update will never add it back.</div>${sec}
  ${done.length?`<div class="card"><h2>✔ Applied <span class="pill ok">${done.length}</span></h2><div class="jlist">${done.map(jobCard).join("")}</div></div>`:""}
  ${skip.length?`<details class="card"><summary><b>🚫 Checked and skipped (${skip.length})</b> <span class="small muted">closed, below ₹12 LPA, or not eligible</span></summary><div class="jlist" style="margin-top:10px">${skip.map(j=>`<div class="jcard done"><div><b>${esc(j.co)}</b> <span class="muted">· ${esc(j.role)}</span>${j.expiredBy==="you"?` <button class="mini" data-a="jUnexpire" data-id="${j.id}">↩ Not expired</button>`:""}</div><div class="small muted">${esc(j.notes||"")}</div></div>`).join("")}</div></details>`:""}`;}
function vRefs(){const R=refsArr();if(!R.length)return `<div class="card muted">No referral contacts yet.</div>`;
  const cos=[...new Set(R.map(r=>r.co))];const pick=UI.rco&&cos.includes(UI.rco)?UI.rco:null;const due=R.filter(refDue);
  const filt=`<div class="seg" role="group" aria-label="Company"><button data-a="rco" data-co="" aria-pressed="${!pick}">All</button>${cos.map(c=>`<button data-a="rco" data-co="${esc(c)}" aria-pressed="${pick===c}">${esc(c)}</button>`).join("")}</div>`;
  const groups=(pick?[pick]:cos).map(co=>{const L=R.filter(r=>r.co===co);const j=jobsArr().find(x=>x.co===co);
    return `<div class="card"><h2>${esc(co)} <span class="small muted">· ${esc(L[0].role||"")}</span></h2>${j&&j.alumni?`<div class="small" style="margin-bottom:8px"><a href="${esc(j.alumni)}" target="_blank" rel="noopener">🎓 See all Thapar alumni at ${esc(co)} ↗</a></div>`:""}<div class="jlist">${L.map(refCard).join("")}</div></div>`;}).join("");
  const RF={unsent:["🤝 Not contacted yet",r=>!r.sent,"Tap 1 to open their profile, 2 to copy the note, send the LinkedIn request, then tick 3."],sent:["🤝 Requests you sent",r=>r.sent,"People you sent a LinkedIn request to. Waiting? Follow-ups show up after 5 days."],accepted:["🤝 Accepted: send the referral message now",r=>refStage(r)==="msgdue","They accepted. Tap 5 · Copy referral message and send it in your LinkedIn chat."],replied:["💬 They replied",r=>r.replied,"Answer them: send your resume and the job link, and thank them."],due:["⏰ Follow up today",r=>refDue(r)||refGhost(r),"Two kinds: ⏳ <b>not accepted yet</b> (you can't message them — apply anyway and try someone else) and 👻 <b>accepted but no reply</b> (send up to 2 short nudges, then move on). Each card tells you exactly what to do."]};
  if(UI.rf&&RF[UI.rf]){const [t,f,h]=RF[UI.rf];const L=R.filter(f);return `<div class="card ${UI.rf==="due"||UI.rf==="accepted"?"hotcard":""}"><div class="row" style="justify-content:space-between"><h2>${t} <span class="pill">${L.length}</span></h2><button class="btn" data-a="rfClear">✕ Show all referrals</button></div><div class="small muted" style="margin:4px 0 10px">${h}</div><div class="jlist">${L.length?L.map(refCard).join(""):`<div class="muted">Nobody here right now.</div>`}</div></div>`;}
  return `<div class="hint">👉 Do the buttons in order: <b>1</b> open profile → <b>2</b> copy note and send a LinkedIn request → <b>3</b> tick sent → when they reply <b>4</b> tick replied → <b>5</b> copy the referral message and send it.</div>
  ${R.filter(r=>refStage(r)==="msgdue").length?`<div class="card"><h2>🤝 Accepted: send the referral message now (${R.filter(r=>refStage(r)==="msgdue").length})</h2><div class="small muted">They accepted your request. Tap <b>5 · Copy referral message</b> and send it in your LinkedIn chat.</div><div class="jlist" style="margin-top:8px">${R.filter(r=>refStage(r)==="msgdue").map(refCard).join("")}</div></div>`:""}
  ${due.length?`<div class="card hotcard"><h2>⏰ Follow up today (${due.length})</h2><div class="small muted">Each card says what to do: not accepted yet → apply anyway and try someone else; accepted but quiet → send a short nudge (max 2).</div><div class="jlist" style="margin-top:8px">${due.map(refCard).join("")}</div></div>`:""}
  <div style="margin:4px 0 12px">${filt}</div>${groups}`;}
function vApps(){return `<div class="card"><div class="row" style="justify-content:space-between"><h2>Applications</h2><button class="btn primary" data-a="appForm">${UI.appForm?"Close":"+ Add one"}</button></div>
  ${UI.appForm?`<form id="appf" class="row" style="margin:10px 0;align-items:flex-end"><label class="f">Company<input id="a_co" required></label><label class="f">Role<input id="a_role" placeholder="AI Engineer / SDE-1"></label>
    <label class="f">Tier<select id="a_tier"><option>Stretch</option><option selected>Core</option><option>Fintech</option></select></label><label class="f">Stage<select id="a_stage">${STAGES.map(s=>`<option>${s}</option>`).join("")}</select></label>
    <label class="f">Referral<select id="a_ref"><option>No</option><option>Asked</option><option>Yes</option></select></label><label class="f">Link<input id="a_link" type="url"></label><label class="f" style="flex:1;min-width:150px">Notes<input id="a_notes"></label><button class="btn primary" type="submit">Save</button></form>`:""}
  <div class="tbl"><table><thead><tr><th>Company</th><th>Role</th><th>Stage</th><th>Referral</th><th>Updated</th><th>Notes</th><th></th></tr></thead><tbody>
  ${S.apps.length?S.apps.map(a=>UI.appEdit===a.id?`<tr class="editrow"><td><input id="ae_co" value="${esc(a.co)}" aria-label="Company" style="width:100%;min-width:110px"></td><td><input id="ae_role" value="${esc(/^\(.*\)$/.test(a.role||"")?"":a.role)}" placeholder="e.g. SDE-1" aria-label="Role" style="width:100%;min-width:130px"></td><td><select data-a="stage" data-id="${a.id}" aria-label="Stage for ${esc(a.co)}">${STAGES.map(s=>`<option ${a.stage===s?"selected":""}>${s}</option>`).join("")}</select></td><td><select id="ae_ref" aria-label="Referral">${["No","Asked","Yes"].map(r=>`<option ${a.ref===r?"selected":""}>${r}</option>`).join("")}</select></td><td class="mono small">${a.upd?fmt(a.upd):""}</td><td><input id="ae_notes" value="${esc(a.notes)}" aria-label="Notes" style="width:100%;min-width:160px"><input id="ae_link" type="url" value="${esc(a.link)}" placeholder="Job link (optional)" aria-label="Job link" style="width:100%;min-width:160px;margin-top:6px"></td><td style="white-space:nowrap"><button class="mini" data-a="appSave" data-id="${a.id}" style="background:var(--done-soft);color:#13875c">Save</button> <button class="mini" data-a="appCancel">Cancel</button></td></tr>`
  :`<tr><td>${a.link?`<a href="${esc(a.link)}" target="_blank" rel="noopener">${esc(a.co)}</a>`:esc(a.co)}</td><td>${/^\(.*\)$/.test(a.role||"")?`<button class="mini" data-a="appEdit" data-id="${a.id}" style="color:var(--accent)">+ Add role</button>`:esc(a.role)}</td><td><select data-a="stage" data-id="${a.id}" aria-label="Stage for ${esc(a.co)}">${STAGES.map(s=>`<option ${a.stage===s?"selected":""}>${s}</option>`).join("")}</select></td><td>${esc(a.ref)}</td><td class="mono small">${a.upd?fmt(a.upd):""}</td><td class="small">${esc(a.notes)}</td><td style="white-space:nowrap"><button class="mini" data-a="appEdit" data-id="${a.id}">✏️ Edit</button> <button class="mini danger" data-a="delApp" data-id="${a.id}">${UI.delArm===a.id?"Confirm":"Delete"}</button></td></tr>`).join(""):`<tr><td colspan="7" class="muted">Nothing yet. Tap ✔ I applied on a job and it shows up here.</td></tr>`}
  </tbody></table></div><div class="small muted" style="margin-top:8px">Tap <b>✏️ Edit</b> to fill in a role, link, referral or notes. Change the stage from the dropdown when you get an OA, interview or offer.</div></div>`;}
function vCareer(){const C=compute();const d=clampSel(todayISO());const st=jobStats();const M=S.jobmeta||{};const tab=UI.ctab||"jobs";
  const tiles=[["⭐ Wants to apply",st.want,0,"want"],["✅ Needs to apply",st.need,0,"need"],["🎓 Internships",st.intern,0,"intern"],["⏳ Deadlines in 3 days",st.dl,st.dl>0,"dl"],["✔ Applied",st.applied,0,"applied"],["🤝 Requests sent",st.sent,0,"sent"],["🤝 Accepted, message due",st.accepted,st.accepted>0,"accepted"],["💬 Replies",st.replied,0,"replied"],["⏰ Follow-ups due",st.due,st.due>0,"due"]];
  const act=UI.kfocus||"";
  const R=refsArr(),noRole=S.apps.filter(x=>/^\(.*\)$/.test(x.role||"")).length,unsent=R.filter(r=>!r.sent).length;
  const todo=[[st.accepted,`🤝 Send the referral message to <b>${st.accepted}</b> ${st.accepted>1?"people who":"person who"} accepted`,"accepted"],[st.due,`⏰ Follow up with <b>${st.due}</b> ${st.due>1?"people":"person"} (no reply in 5+ days)`,"due"],[st.replied,`💬 Answer <b>${st.replied}</b> ${st.replied>1?"replies":"reply"}`,"replied"],[st.dl,`⏳ Apply to <b>${st.dl}</b> job${st.dl>1?"s":""} closing in 3 days`,"dl"],[st.want,`⭐ Apply to <b>${st.want}</b> Want job${st.want>1?"s":""} (₹25L+)`,"want"],[unsent,`🤝 Send LinkedIn requests: <b>${unsent}</b> referral contact${unsent>1?"s":""} not contacted yet`,"unsent"],[noRole,`✏️ Add the role for <b>${noRole}</b> application${noRole>1?"s":""}`,"applied"]].filter(t=>t[0]>0);
  const todoHtml=todo.length?`<div class="card todo"><h2>👉 Do next</h2><div class="small muted" style="margin-bottom:8px">Tap a line to jump straight to it.</div>${todo.map(([n,t,k])=>`<button type="button" class="todoline" data-a="kgo" data-k="${k}">${t}<span class="arr">→</span></button>`).join("")}</div>`:`<div class="card todo"><h2>👉 Do next</h2><div class="muted">All caught up. New jobs arrive at 7:44 am.</div></div>`;
  const tabs=[["jobs","💼 Jobs"],["refs","🤝 Referrals"],["apps","📨 Applications"],["more","📜 Certs & quests"]];
  const body=tab==="refs"?vRefs():tab==="apps"?vApps():tab==="more"?`<div class="card"><h2>📜 Certifications</h2><div class="tasks" style="margin-top:8px">${C.career.filter(c=>c.track==="cert").map(c=>modCard(c,d)).join("")}</div></div>
  <div class="card"><h2>Career quests</h2><div class="tasks" style="margin-top:8px">${C.career.filter(c=>c.track!=="cert").map(c=>modCard(c,d)).join("")}</div></div>`:vJobs();
  return `<div class="dayhead"><div><h1>Career</h1><div class="small muted">🔄 Updated ${esc(M.last||"—")}${M.news?" · "+esc(M.news):""}<br>New jobs and referrals arrive here every morning at 7:44 am.</div></div><button class="btn" data-a="jCsv" style="margin-left:auto">⬇ Download for Excel</button></div>
  ${todoHtml}<div class="kpis">${tiles.map(([l,v,h,k])=>`<button type="button" class="kpi kbtn ${h?"hot":""} ${act===k?"on":""}" data-a="kgo" data-k="${k}" aria-pressed="${act===k}"><div class="l">${l}</div><div class="v">${v}</div><div class="go small">${v?"Show me →":"Nothing here yet"}</div></button>`).join("")}</div>
  <div style="margin:16px 0 12px"><div class="seg" role="group" aria-label="Career section">${tabs.map(([k,l])=>`<button data-a="ctab" data-k="${k}" aria-pressed="${tab===k}">${l}</button>`).join("")}</div></div><div id="cbody">${body}</div>`;}
function csvOf(rows){return rows.map(r=>r.map(v=>{const s=v==null?"":String(v);return /[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;}).join(",")).join("\r\n");}
function dlFile(name,txt){try{const b=new Blob(["﻿"+txt],{type:"text/csv;charset=utf-8"});const u=URL.createObjectURL(b);const a=document.createElement("a");a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000);return true;}catch(e){return false;}}
function jobsCsv(){const cat=Object.fromEntries(JCAT.concat([["skip","Skipped"],["check","Pay not published"]]));
  const J=csvOf([["Applied","Category","Company","Role","Type","Pay","Pay source","Location","Apply link","Deadline","Notes","Added"]].concat(jobsArr().map(j=>[j.applied?"Yes":"No",cat[j.cat]||j.cat,j.co,j.role,j.type,j.pay,j.src,j.loc,j.link,j.dl,j.notes,j.added])));
  const R=csvOf([["Request sent","Replied","Person","Profile","Company","Role","Their role","Thapar alum","Sent on","Connection note","Referral message","Notes"]].concat(refsArr().map(r=>[r.sent?"Yes":"No",r.replied?"Yes":"No",r.name,r.link,r.co,r.role,r.their,r.alum,r.sentOn,r.note,r.msg,r.notes])));
  const A=csvOf([["Company","Role","Stage","Referral","Updated","Notes"]].concat(S.apps.map(a=>[a.co,a.role,a.stage,a.ref,a.upd,a.notes])));
  const ok=dlFile("Jobs.csv",J)&&dlFile("Referrals.csv",R)&&dlFile("Applications.csv",A);toast(ok?"Downloaded 3 files. They open in Excel.":"Download was blocked here. Open the planner in a browser tab and try again.");}
function careerClick(a,b){const id=b.dataset.id;
  if(a==="kgo"){const k=b.dataset.k;UI.kfocus=k;UI.rf=null;UI.rco=null;
    if(k==="want"||k==="need"||k==="intern"||k==="dl"){UI.ctab="jobs";UI.jf=k;}else if(k==="applied"){UI.ctab="apps";}else{UI.ctab="refs";UI.rf=k;}
    render();const el=document.getElementById("cbody");if(el)el.scrollIntoView({behavior:"smooth",block:"start"});return true;}
  if(a==="rfClear"){UI.rf=null;UI.kfocus=null;render();return true;}
  if(a==="jf"){UI.jf=b.dataset.k;UI.kfocus=b.dataset.k==="all"?null:b.dataset.k;render();return true;}
  if(a==="appEdit"){UI.appEdit=id;UI.delArm=null;render();const n=document.getElementById("ae_role");if(n)n.focus();return true;}
  if(a==="appCancel"){UI.appEdit=null;render();return true;}
  if(a==="appSave"){const g=k=>{const el=document.getElementById(k);return el?el.value.trim():"";};const i=S.apps.findIndex(x=>x.id===id);if(i<0)return true;
    const x=Object.assign({},S.apps[i],{co:g("ae_co")||S.apps[i].co,role:g("ae_role")||S.apps[i].role,ref:g("ae_ref")||S.apps[i].ref,notes:g("ae_notes"),link:g("ae_link"),upd:todayISO()});
    S.apps=S.apps.slice();S.apps[i]=x;UI.appEdit=null;save("apps");render();toast(`<b>${esc(x.co)}</b> updated.`);return true;}
  if(a==="ctab"){UI.ctab=b.dataset.k;UI.rf=null;UI.kfocus=null;render();return true;}
  if(a==="rco"){UI.rco=b.dataset.co||null;render();return true;}
  if(a==="jRefs"){UI.ctab="refs";UI.rco=b.dataset.co;render();window.scrollTo(0,0);return true;}
  if(a==="jCsv"){jobsCsv();return true;}
  if(a==="jExpired"||a==="jUnexpire"){const j=Object.assign({},S.jobs[id]);if(!j.co)return true;const t=todayISO();
    if(a==="jExpired"&&j.cat==="skip"){toast(`${esc(j.co)} is already removed.`);return true;}
    if(a==="jUnexpire"&&j.expiredBy!=="you"){return true;}
    act(()=>{if(a==="jExpired"){j.prevCat=j.cat;j.cat="skip";j.expiredBy="you";j.expiredOn=t;j.notes=`Expired – you marked it on ${fmt(t)}. `+(j.notes||"");}
      else{j.cat=j.prevCat||"check";delete j.expiredBy;delete j.expiredOn;delete j.prevCat;j.notes=(j.notes||"").replace(/^(Expired – you marked it on [^.]*\. )+/,"");}
      S.jobs=Object.assign({},S.jobs,{[id]:j});save("jobs");},b);
    if(a==="jExpired")toast(`<span>🚫 <b>${esc(j.co)}</b> removed from your list.</span> <button class="mini undo" data-a="jUnexpire" data-id="${id}">↩ Undo</button>`,"",7000);else toast(`↩ ${esc(j.co)} is back in your job list.`);return true;}
  if(a==="jApplied"){const j=Object.assign({},S.jobs[id]);if(!j.co)return true;
    act(()=>{if(!j.applied){j.applied=true;j.appliedOn=todayISO();const R=refsArr().filter(r=>r.co===j.co);
        if(!S.apps.some(x=>x.jid===id||(x.co===j.co&&x.role===j.role)))S.apps.unshift({id:"a"+uid(),jid:id,co:j.co,role:j.role,tier:j.cat==="want"?"Stretch":"Core",stage:"Applied",ref:R.some(r=>r.replied)?"Yes":R.some(r=>r.sent)?"Asked":"No",link:j.link||"",notes:"From your job list",upd:todayISO()});
        save("apps");}
      else{j.applied=false;delete j.appliedOn;const n=S.apps.length;S.apps=S.apps.filter(x=>!(x.jid===id&&x.stage==="Applied"));if(S.apps.length!==n)save("apps");}
      S.jobs=Object.assign({},S.jobs,{[id]:j});save("jobs");},b);
    if(S.jobs[id].applied)toast(`<span><b>Nice!</b> ${esc(j.co)} added to Applications.</span> <button class="mini undo" data-a="jApplied" data-id="${id}">↩ Undo</button>`,"",7000);
    else toast(`↩ ${esc(j.co)} is back in your job list.`);return true;}
  if(a==="rSent"||a==="rReplied"){const r=Object.assign({},S.refs[id]);if(!r.name)return true;
    act(()=>{if(a==="rSent"){r.sent=!r.sent;if(r.sent){r.sentOn=r.sentOn||todayISO();const t=todayISO();const h=Object.assign({},S.habits[t]||{});h.o=(h.o||0)+1;S.habits[t]=h;save("habits");}else{delete r.sentOn;r.replied=false;}}
      else{r.replied=!r.replied;if(r.replied&&!r.sent){r.sent=true;r.sentOn=r.sentOn||todayISO();}}
      S.refs=Object.assign({},S.refs,{[id]:r});save("refs");},b);return true;}
  if(["rAcc","rMsg","rNudged","rDrop","rUndrop","rWait"].includes(a)){const r=Object.assign({},S.refs[id]);if(!r.name)return true;const t=todayISO();
    act(()=>{if(a==="rAcc"){r.accepted=true;r.acceptedOn=r.acceptedOn||t;r.sent=true;r.sentOn=r.sentOn||t;}
      if(a==="rMsg"){r.msgOn=t;r.accepted=true;r.acceptedOn=r.acceptedOn||t;}
      if(a==="rNudged"){r.nudges=(r.nudges||0)+1;r.nudgeOn=t;}
      if(a==="rWait"){r.nudgeOn=t;}
      if(a==="rDrop"){r.dropped=true;r.droppedOn=t;}
      if(a==="rUndrop"){delete r.dropped;delete r.droppedOn;}
      S.refs=Object.assign({},S.refs,{[id]:r});save("refs");},b);
    toast({rAcc:"Marked accepted. Now copy the referral message (5) and send it.",rMsg:"Got it. I'll remind you if they don't reply in 5 days.",rNudged:"Nudge logged. Next reminder in 5 days.",rWait:"OK — I'll remind you again in 5 days.",rDrop:"Moved on. Try someone else at this company.",rUndrop:"Back on your list."}[a]);return true;}
  if(a==="rOther"){UI.ctab="refs";UI.rf=null;UI.kfocus=null;UI.rco=b.dataset.co;render();window.scrollTo(0,0);const j=jobsArr().find(x=>x.co===b.dataset.co&&x.alumni);toast(`Showing everyone at ${esc(b.dataset.co)}. Pick someone not contacted yet${j?" — or tap 🎓 See all Thapar alumni":""}.`);return true;}
  if(a==="rNudge"){const r=S.refs[id];if(!r)return true;const txt=nudgeText(r);try{navigator.clipboard.writeText(txt).then(()=>toast("Nudge copied. Paste it in your LinkedIn chat, then tap ✔ Nudge sent."),()=>showText(txt));}catch(e){showText(txt);}return true;}
  if(a==="rCopy"){const r=S.refs[id];if(!r)return true;const txt=b.dataset.f==="note"?r.note:r.msg;
    try{navigator.clipboard.writeText(txt||"").then(()=>toast(b.dataset.f==="note"?"Connection note copied. Paste it in the LinkedIn invite.":"Referral message copied. Paste it in your LinkedIn chat."),()=>showText(txt));}catch(e){showText(txt);}return true;}
  return false;}

function vTrophies(){const C=compute();const G=game();const t=todayISO();
  const y0="2027-01-01",y1="2027-12-31";let d=mondayOf(y0);const cells=[];
  while(d<=y1){const inY=d>=y0&&d<=y1;cells.push(`<i class="${inY?"l"+dayScore(d):"x"}" title="${inY?fmt(d)+": "+dayScore(d)+"/4":""}"></i>`);d=addDays(d,1);}
  const cps=["2026-12-31","2027-01-31","2027-02-28","2027-03-31","2027-04-30","2027-05-31","2027-06-30"];
  return `${heroBar()}<div class="dayhead"><div><h1>Trophies &amp; stats</h1></div><button class="btn" data-a="copy" style="margin-left:auto">Copy weekly report</button><span id="copied" class="small muted"></span></div>
  <div class="card"><h2>Rank ladder</h2><div class="ladder">${RANKS.map(([l,n])=>`<div class="rung ${G.level>=l?"got":""} ${rankOf(G.level)===n?"cur":""}"><span class="mono">Lv ${l}</span><b>${esc(n)}</b></div>`).join("")}</div></div>
  <div class="card"><h2>Badges · ${G.badges.filter(b=>b.got).length}/${G.badges.length}</h2><div class="badges">${G.badges.map(b=>`<div class="badge ${b.got?"got":""}"><span class="bi" aria-hidden="true">${b.icon}</span><b>${esc(b.name)}</b><span>${esc(b.desc)}</span></div>`).join("")}</div></div>
  <div class="kpis"><div class="kpi"><div class="l">A2Z</div><div class="v">${G.a2z}/${DATA.problems.filter(inPlan).length}</div><div class="s muted">finish ${fmtY(maxDate(C.live))}</div></div>
  <div class="kpi"><div class="l">CS &amp; design</div><div class="v">${G.ml}/${C.ML.length}</div><div class="s muted">finish ${fmtY(maxDate(C.mlLive))}</div></div>
  ${DATA.sheets.slice(1).map(sh=>`<div class="kpi"><div class="l">${sh.icon} ${esc(sh.tab)}</div><div class="v">${doneBy(S[sh.k],"9999")}/${C.X[sh.k].items.length}</div><div class="s muted">finish ${fmtY(maxDate(C.X[sh.k].live))}</div></div>`).join("")}
  <div class="kpi"><div class="l">Best streak</div><div class="v">${G.streak.best}</div></div><div class="kpi"><div class="l">Perfect days</div><div class="v">${G.perfect}</div></div>
  <div class="kpi"><div class="l">Hards</div><div class="v">${G.hard}</div></div><div class="kpi"><div class="l">Gym days</div><div class="v">${G.gym}</div></div></div>
  <div class="card"><h2>2027 at a glance</h2><div class="heat-wrap"><div class="heat">${cells.join("")}</div></div><div class="legend" style="margin-top:8px">Less <i style="background:var(--h0)"></i><i style="background:var(--h1)"></i><i style="background:var(--h2)"></i><i style="background:var(--h3)"></i><i style="background:var(--h4)"></i> More</div></div>
  <div class="card"><h2>Checkpoints</h2><div class="tbl"><table><thead><tr><th>Date</th><th>A2Z planned</th><th>A2Z done</th><th>CS planned</th><th>CS done</th><th>Full-stack planned</th><th>Full-stack done</th></tr></thead><tbody>
  ${cps.map(c=>{const past=c<=t;const a=doneBy(S.dsa,c),m=doneBy(S.ml,c),pa=countBy(C.base,c),pm=countBy(C.mlBase,c),fz=doneBy(S.fs,c),pf=countBy(C.fsBase,c);
    return `<tr><td class="mono">${fmtY(c)}</td><td class="mono">${pa}</td><td class="mono">${past?`<span class="pill ${a>=pa?"ok":"bad"}">${a}</span>`:a}</td><td class="mono">${pm}</td><td class="mono">${past?`<span class="pill ${m>=pm?"ok":"bad"}">${m}</span>`:m}</td><td class="mono">${pf}</td><td class="mono">${past?`<span class="pill ${fz>=pf?"ok":"bad"}">${fz}</span>`:fz}</td></tr>`;}).join("")}</tbody></table></div></div>
  <div class="card"><h2>How XP works</h2><ul class="clean small"><li>A2Z: Pattern ${XP.P} · Basic ${XP.B} · Easy ${XP.E} · Medium ${XP.M} · Hard ${XP.H}. Each day-3/7/21 re-solve +${XP.rev}.</li><li>CS &amp; design and full-stack items: ${XP.mlHour} XP per planned hour. Career quest ${XP.career} · certification ${XP.cert}.</li><li>Daily question +${XP.q} · push +${XP.g} · gym +${XP.x} · revision +${XP.r} · your own task +${XP.custom} · perfect day +${XP.perfect}.</li><li>Application +${XP.applied} · interview +${XP.interview} · offer +${XP.offer}.</li></ul></div>`;}

function vSettings(){const C=compute();const offs=Object.keys(S.set.off||{}).sort();const sync=!!db;const keys=[["prep","Exam prep (1–4 Dec)"],["exam","Exams (5–15 Dec)"],["full","Full study day"],["intern","Internship"],["sat","Saturday"],["satExtra","Saturday + extra A2Z"],["sun","Sunday"]];
  return `<div class="dayhead"><div><h1>Settings &amp; routine</h1></div></div>
  ${window.claude?"":`<div class="card" id="ghsync"><h2>☁️ Sync with your database</h2>
    <p class="small muted" style="margin:0 0 8px">Your progress, jobs and referrals are saved in your private GitHub repo <b>${GH.owner}/${GH.repo}</b>. Paste your GitHub key once on each device (phone, laptop). It stays only in this browser.</p>
    ${ghTok()?`<div class="row" style="gap:8px;align-items:center"><span class="pill ${db&&db.kind==="github"?"ok":"bad"}">${db&&db.kind==="github"?"✔ Connected":"Key saved, not connected"}</span><button class="btn" data-a="pdRefresh">🔄 Refresh now</button><button class="mini danger" data-a="pdClear">Remove key from this device</button></div>`
    :`<form id="pdf" class="row" style="gap:8px;align-items:flex-end"><label class="f" style="flex:1;min-width:220px">GitHub key<input id="pd_tok" type="password" autocomplete="off" placeholder="github_pat_…" required></label><button class="btn primary" type="submit">Connect</button></form>
    <details style="margin-top:10px"><summary class="small"><b>How to get your key (2 minutes)</b></summary><ol class="clean small"><li>Open <a href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noopener">github.com → Settings → Fine-grained tokens → Generate new token</a>.</li><li>Name: <b>planner</b>. Expiration: 1 year.</li><li>Repository access: <b>Only select repositories</b> → <b>planner-data</b>.</li><li>Permissions → Repository → <b>Contents: Read and write</b>.</li><li>Generate, copy it, paste it above, tap Connect.</li></ol></details>`}</div>`}
  <div class="card"><h2>⏸ Pause the study plan</h2><p class="small muted" style="margin:0 0 8px">While paused, no study or gym is scheduled; every study date moves forward and the gym program picks up where you left off. Career (jobs and referrals) keeps working.</p>
    ${S.set.pause&&S.set.pause.resume?`<p style="margin:0 0 8px"><b>Paused</b> from ${fmt(S.set.pause.from)} · restarts <b>${fmt(S.set.pause.resume,{weekday:"short",day:"numeric",month:"short",year:"numeric"})}</b></p>`:`<p style="margin:0 0 8px">Not paused.</p>`}
    <div class="row" style="gap:8px;align-items:flex-end"><label class="f">Restart the plan on<input type="date" id="pauseResume" value="${esc((S.set.pause&&S.set.pause.resume)||"")}" min="${todayISO()}" style="max-width:200px"></label>${S.set.pause&&S.set.pause.resume?`<button class="btn" data-a="pauseEnd">Restart tomorrow</button><button class="mini danger" data-a="pauseClear">Cancel pause</button>`:""}</div></div>
  <div class="card"><h2>Plan settings</h2><div class="stack" style="gap:12px">
    <label class="f">Internship start date<input type="date" id="internStart" value="${esc(internStart())}" style="max-width:220px"></label>
    <label class="row" style="gap:8px"><input type="checkbox" id="satExtra" ${S.set.satExtra?"checked":""}> Add 2 hours of extra A2Z on Saturdays (18:15–20:15)</label>
    <div class="note small">With these settings: A2Z core finishes <b>${fmtY(maxDate(C.live))}</b> ${DATA.sheets.map(sh=>` · ${esc(sh.tab)} <b>${fmtY(maxDate(C.X[sh.k].live))}</b>`).join("")}.</div></div></div>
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

/* ================= study notes (full notes + sticky short notes + quiz) ================= */
let NOTES=null;const NOTE_ITEMS={};
const NCOL={y:"Sun",p:"Rose",b:"Sky",g:"Mint",v:"Lilac"};
const NSEC_COL=["y","p","b","g","v","y","p","b"];
function loadNotes(){return fetch("notes.json").then(r=>r.ok?r.json():null).then(d=>{if(!d)return;NOTES=d;
  for(const T of d.topics)for(const s of T.sections)for(const it of s.items)NOTE_ITEMS[it]={t:T.id,s:s.id};render();}).catch(()=>{});}
const noteTopic=id=>NOTES&&NOTES.topics.find(x=>x.id===id);
const nState=id=>S.notes[id]||{};
function nSave(){save("notes");}
function stickyList(T){const seeds=T.short.filter(n=>!nState(n.id).del).map(n=>({id:n.id,sec:n.sec,text:nState(n.id).text||n.text,c:nState(n.id).c||NSEC_COL[T.sections.findIndex(s=>s.id===n.sec)]||"y",seed:true}));
  const mine=Object.entries(S.notes).filter(([k,v])=>v&&v.mine&&v.t===T.id).sort((a,b)=>(a[1].at||"")<(b[1].at||"")?-1:1).map(([k,v])=>({id:k,sec:v.sec,text:v.text,c:v.c||"y",seed:false}));
  return seeds.concat(mine);}
function secNo(T,sid){const i=T.sections.findIndex(s=>s.id===sid);return i<0?"•":String(i+1);}
function vNotes(){const t=todayISO();
  if(!NOTES)return `<div class="dayhead"><div><h1>📖 Notes</h1><div class="small muted">Loading your notes…</div></div></div>`;
  const C=compute();const items=C.X.ml.items;const live=C.X.ml.live;
  const secs=secsOf(items);
  const rows=secs.map(s=>{const T=noteTopic(s.sec);const ms=items.filter(m=>m.sec===s.sec);const start=live[ms[0].id];const dn=ms.filter(m=>itemDone("ml",m.id)).length;
    if(T){const nshort=stickyList(T).length;return `<a class="hubtile ntile" href="#note-${T.id}"><span class="hubicon">📖</span><span><b>${esc(s.sec)} · ${esc(T.title)}</b><span class="small muted">${T.sections.length} sections · ${nshort} sticky notes · ${T.quiz.length}-question quiz · ${dn}/${ms.length} done</span></span><span class="pill ok">Ready</span><span class="chev">›</span></a>`;}
    const ready=start?addDays(start,-7):null;
    return `<div class="hubtile ntile off"><span class="hubicon">🔒</span><span><b>${esc(s.sec)} · ${esc(s.name)}</b><span class="small muted">You start it ${fmt(start)} · notes arrive by ${fmt(ready)}</span></span><span class="pill">Soon</span></div>`;}).join("");
  return `<div class="dayhead"><div><h1>📖 Notes</h1><div class="small muted">CS fundamentals, LLD and HLD, written by Claude. Each topic: full notes with diagrams and code, sticky short notes for revision, a quiz and hands-on tasks. Follow the order below; your planner schedules each one.</div></div></div>
  <div class="hub nhub">${rows}</div>`;}
function vNote(){if(!NOTES)return vNotes();const T=noteTopic(UI.noteId);if(!T)return `<div class="card"><h3>Those notes aren't ready yet.</h3><a href="#notes">See all notes</a></div>`;
  const tab=UI.noteTab||"full";const tabs=[["full","📘 Full notes"],["short","🗒️ Short notes"],["quiz","🎯 Quiz"],["hands","🛠️ Hands-on"],["read","🔗 Read more"]];
  const C=compute();const ids=T.sections.flatMap(s=>s.items);const dn=ids.filter(i=>itemDone("ml",i)).length;
  const best=nState("quiz-"+T.id).best;
  const head=`<div class="dayhead"><div><h1>📖 ${esc(T.id)} · ${esc(T.title)}</h1><div class="small muted">${esc(T.intro)}</div>
    <div class="row" style="margin-top:8px;gap:6px"><span class="pill acc">${dn}/${ids.length} sections done</span><span class="pill ${best>=Math.ceil(T.quiz.length*0.8)?"ok":""}">Quiz best: ${best==null?"not taken":best+"/"+T.quiz.length}</span><span class="pill">${stickyList(T).length} sticky notes</span></div></div></div>
    <div class="seg ntabs" role="tablist">${tabs.map(([k,n])=>`<button data-a="noteTab" data-t="${k}" aria-pressed="${tab===k}">${n}</button>`).join("")}</div>`;
  let body="";
  if(tab==="full")body=`<div class="card ncard">${T.mapSvg}<div class="ntoc">${T.sections.map((s,i)=>`<button class="mini" data-a="nJump" data-s="${s.id}">${i+1}. ${esc(s.title)}</button>`).join("")}</div></div>
    ${T.sections.map((s,i)=>{const open=UI.nopen[s.id]!==false&&(UI.nopen[s.id]||i===0);const done=s.items.every(id=>itemDone("ml",id));
      return `<details class="nsec card" id="nsec-${s.id}" data-sid="${s.id}" ${open?"open":""}><summary><span class="nnum ${done?"done":""}">${done?"✓":i+1}</span><h2>${esc(s.title)}</h2><span class="chev">›</span></summary>
      <div class="notes">${s.html}</div>
      <div class="nfoot"><button class="btn sm ${done?"":"primary"}" data-a="nDone" data-ids="${s.items.join(",")}">${done?"✓ Done (undo)":"Mark this section done"}</button><button class="btn sm" data-a="noteTab" data-t="short" data-f="${s.id}">Its short notes</button></div></details>`;}).join("")}`;
  else if(tab==="short"){const f=UI.nfilter||"all";const list=stickyList(T).filter(n=>f==="all"||n.sec===f);const deleted=T.short.filter(n=>nState(n.id).del).length;
    body=`<div class="card"><div class="row" style="justify-content:space-between;align-items:center"><div class="seg nf">${[["all","All"]].concat(T.sections.map((s,i)=>[s.id,String(i+1)])).map(([k,n])=>`<button data-a="nFilter" data-f="${k}" aria-pressed="${f===k}" title="${k==="all"?"All sections":esc((T.sections.find(s=>s.id===k)||{}).title||"")}">${n}</button>`).join("")}</div>
      ${deleted?`<button class="mini" data-a="nRestore" data-t="${T.id}">Restore ${deleted} deleted</button>`:""}</div>
      <form id="nadd" class="nadd" data-t="${T.id}"><textarea id="n_text" rows="2" required placeholder="Add a short note in your own words…"></textarea>
      <div class="row" style="gap:8px;align-items:center"><select id="n_sec">${T.sections.map((s,i)=>`<option value="${s.id}" ${f===s.id?"selected":""}>${i+1}. ${esc(s.title)}</option>`).join("")}</select>
      <span class="ncols">${Object.keys(NCOL).map(c=>`<label class="ncol c-${c}" title="${NCOL[c]}"><input type="radio" name="n_c" value="${c}" ${c===(UI.ncolor||"y")?"checked":""}><span></span></label>`).join("")}</span>
      <button class="btn primary sm" type="submit">+ Add sticky</button></div></form></div>
      <div class="stickies">${list.map((n,i)=>UI.nedit===n.id?`<form class="sticky c-${n.c} nedit" data-id="${n.id}"><span class="stag">${secNo(T,n.sec)}</span><textarea id="ne_text" rows="4">${esc(n.text)}</textarea><div class="row" style="gap:6px"><button class="mini" type="submit">Save</button><button class="mini" type="button" data-a="nCancel">Cancel</button></div></form>`
        :`<div class="sticky c-${n.c}" style="--rot:${[-1.2,.8,-.5,1.1,-.9,.4][i%6]}deg"><span class="stag" title="${esc((T.sections.find(s=>s.id===n.sec)||{}).title||"")}">${secNo(T,n.sec)}</span><p>${esc(n.text)}</p>
        <div class="sact"><button class="mini" data-a="nEdit" data-id="${n.id}" aria-label="Edit note">✎</button><button class="mini" data-a="nCycle" data-id="${n.id}" data-seed="${n.seed?1:""}" aria-label="Change colour">🎨</button><button class="mini danger" data-a="nDel" data-id="${n.id}" data-seed="${n.seed?1:""}" aria-label="Delete note">✕</button></div></div>`).join("")||`<p class="muted">No notes here. Add one above.</p>`}</div>`;}
  else if(tab==="quiz"){const Q=UI.quiz[T.id]||{};const answered=Object.keys(Q).length;const score=Object.entries(Q).filter(([i,a])=>T.quiz[+i].a===a).length;
    body=`<div class="card"><div class="row" style="justify-content:space-between;align-items:center"><div><b>Score ${score}/${answered}</b> <span class="small muted">· ${T.quiz.length-answered} left · pass mark ${Math.ceil(T.quiz.length*0.8)}/${T.quiz.length}</span></div><button class="mini" data-a="quizReset" data-t="${T.id}">Start again</button></div>
      ${answered===T.quiz.length?`<div class="qres ${score>=Math.ceil(T.quiz.length*0.8)?"ok":"bad"}">${score>=Math.ceil(T.quiz.length*0.8)?"🎉 Passed! ":"Not yet. "}${score}/${T.quiz.length}. ${score>=Math.ceil(T.quiz.length*0.8)?"Move on to hands-on.":"Re-read the sections you missed, then try again on Saturday."}</div>`:""}</div>
      ${T.quiz.map((q,i)=>{const pick=Q[i];const got=pick!=null;return `<div class="card quizq ${got?(pick===q.a?"right":"wrong"):""}"><div class="qn">Q${i+1}</div><div class="qt">${q.q}</div>
        <div class="qopts">${q.o.map((o,j)=>`<button class="qopt ${got&&j===q.a?"is-a":""} ${got&&j===pick&&pick!==q.a?"is-x":""}" data-a="quizPick" data-t="${T.id}" data-q="${i}" data-o="${j}" ${got?"disabled":""}>${"ABC"[j]}. ${o}</button>`).join("")}</div>
        ${got?`<div class="qwhy">${pick===q.a?"✅ Right.":"❌ Not quite."} ${esc(q.why)}</div>`:""}</div>`;}).join("")}`;}
  else if(tab==="hands")body=`<div class="card"><p class="small muted" style="margin-top:0">${T.handsIntro||"Do these in your practice repo and push them. Write every line yourself; ask Claude to review afterwards."}</p>
    <div class="plist">${T.hands.map(h=>{const d=nState(h.id).d;return `<div class="prob ${d?"done":""}"><button class="chk" data-a="hDone" data-id="${h.id}" aria-pressed="${!!d}">✓</button><div><div class="ptitle">${esc(h.t)}</div><div class="pdet small muted">${esc(h.d)}</div><div class="pmeta">${esc(h.time)}${d?` · done ${fmt(d)}`:""}</div></div></div>`;}).join("")}</div></div>`;
  else body=`<div class="card"><p class="small muted" style="margin-top:0">Read these after the notes, only the parts named.</p><div class="tblwrap"><table class="ntbl"><thead><tr><th>Read</th><th>Section</th><th>Part</th></tr></thead><tbody>${T.read.map(r=>`<tr><td><a href="${esc(r.u)}" target="_blank" rel="noopener">${esc(r.t)}</a></td><td>${esc(r.sec)}</td><td>${esc(r.part)}</td></tr>`).join("")}</tbody></table></div>
    ${T.extra?`<p class="small muted">${T.extra}</p>`:""}</div>`;
  return head+body;}
function noteClick(a,b){
  if(a==="noteTab"){UI.noteTab=b.dataset.t;if(b.dataset.f)UI.nfilter=b.dataset.f;render();window.scrollTo(0,0);return true;}
  if(a==="goNote"){UI.noteTab="full";if(b.dataset.s){UI.nopen[b.dataset.s]=true;UI.njump=b.dataset.s;}location.hash="#note-"+b.dataset.t;return true;}
  if(a==="nJump"){UI.nopen[b.dataset.s]=true;render();const n=document.getElementById("nsec-"+b.dataset.s);if(n)n.scrollIntoView({behavior:reduced()?"auto":"smooth"});return true;}
  if(a==="nDone"){const ids=b.dataset.ids.split(",");const all=ids.every(id=>itemDone("ml",id));act(()=>{for(const id of ids){const x=Object.assign({},S.ml[id]||{});if(all){delete x.d;}else if(!x.d){x.d=stamp();x.r=[0,0,0];delete x.k;}S.ml[id]=x;}save("ml");},b);return true;}
  if(a==="nFilter"){UI.nfilter=b.dataset.f;render();return true;}
  if(a==="nEdit"){UI.nedit=b.dataset.id;render();const n=document.getElementById("ne_text");if(n){n.focus();n.setSelectionRange(n.value.length,n.value.length);}return true;}
  if(a==="nCancel"){UI.nedit=null;render();return true;}
  if(a==="nDel"){const id=b.dataset.id;const o=Object.assign({},S.notes);if(b.dataset.seed)o[id]=Object.assign({},o[id]||{},{del:true});else delete o[id];S.notes=o;nSave();render();toast("Note deleted.");return true;}
  if(a==="nCycle"){const id=b.dataset.id;const ks=Object.keys(NCOL);const T=noteTopic(UI.noteId);const cur=(stickyList(T).find(n=>n.id===id)||{}).c||"y";const nx=ks[(ks.indexOf(cur)+1)%ks.length];S.notes=Object.assign({},S.notes,{[id]:Object.assign({},S.notes[id]||{},{c:nx})});nSave();render();return true;}
  if(a==="nRestore"){const T=noteTopic(b.dataset.t);const o=Object.assign({},S.notes);for(const n of T.short)if(o[n.id]&&o[n.id].del){const x=Object.assign({},o[n.id]);delete x.del;o[n.id]=x;}S.notes=o;nSave();render();toast("Deleted notes restored.");return true;}
  if(a==="quizPick"){const t=b.dataset.t;const Q=Object.assign({},UI.quiz[t]||{});Q[+b.dataset.q]=+b.dataset.o;UI.quiz[t]=Q;const T=noteTopic(t);
    if(Object.keys(Q).length===T.quiz.length){const sc=Object.entries(Q).filter(([i,x])=>T.quiz[+i].a===x).length;const prev=nState("quiz-"+t).best;if(prev==null||sc>prev){S.notes=Object.assign({},S.notes,{["quiz-"+t]:{best:sc,at:todayISO()}});nSave();}if(sc>=Math.ceil(T.quiz.length*0.8)){toast(`🎉 Quiz passed: ${sc}/${T.quiz.length}`);if(T.quizItem&&!itemDone("ml",T.quizItem)){const x=Object.assign({},S.ml[T.quizItem]||{});x.d=stamp();x.r=[0,0,0];S.ml[T.quizItem]=x;save("ml");}}}
    render();return true;}
  if(a==="quizReset"){UI.quiz[b.dataset.t]={};render();window.scrollTo(0,0);return true;}
  if(a==="hDone"){const id=b.dataset.id;act(()=>{const o=Object.assign({},S.notes);if(o[id]&&o[id].d)delete o[id];else o[id]={d:todayISO()};S.notes=o;nSave();},b);return true;}
  return false;}
function noteSubmit(f){
  if(f.id==="nadd"){const text=document.getElementById("n_text").value.trim();if(!text)return true;const sec=document.getElementById("n_sec").value;const c=(f.querySelector("input[name=n_c]:checked")||{}).value||"y";UI.ncolor=c;
    const id="n"+uid();S.notes=Object.assign({},S.notes,{[id]:{mine:true,t:f.dataset.t,sec,text,c,at:new Date().toISOString()}});nSave();render();toast("Sticky added.");const n=document.getElementById("n_text");if(n)n.focus();return true;}
  if(f.classList.contains("nedit")){const id=f.dataset.id;const v=document.getElementById("ne_text").value.trim();if(v)S.notes=Object.assign({},S.notes,{[id]:Object.assign({},S.notes[id]||{},{text:v})});UI.nedit=null;nSave();render();return true;}
  return false;}

/* ================= book reading ================= */
const READ_DEF={books:{b48:{t:"The 48 Laws of Power",a:"Robert Greene",pages:452,start:"2026-12-05",order:1}},cur:"b48",goal:20,log:{}};
const rd=()=>{const r=S.read||READ_DEF;return {books:r.books||{},cur:r.cur===undefined?null:r.cur,goal:+r.goal||20,log:r.log||{}};};
const readOn=d=>Object.values(rd().log[d]||{}).reduce((a,b)=>a+(+b||0),0);
const bookRead=id=>Object.values(rd().log).reduce((a,o)=>a+(+(o&&o[id])||0),0);
const curBook=()=>{const R=rd();return R.cur&&R.books[R.cur]?Object.assign({id:R.cur},R.books[R.cur]):null;};
function readStreak(){const R=rd();let d=todayISO();if(readOn(d)<R.goal)d=addDays(d,-1);let n=0;while(readOn(d)>=R.goal){n++;d=addDays(d,-1);}return n;}
function bookEta(b){const R=rd();const left=Math.max(0,(+b.pages||0)-bookRead(b.id));const t=todayISO();const todayLeft=Math.max(0,R.goal-readOn(t));const days=left<=todayLeft?0:Math.ceil((left-todayLeft)/R.goal);return {left,days,date:addDays(t,days)};}
function readSave(mut){const R=clone(rd());mut(R);S.read=R;save("read");}
function readMini(d){if(d>todayISO())d=todayISO();const R=rd();const b=curBook();const today=readOn(d);const pct=Math.min(1,today/R.goal);
  if(!b)return `<a class="gymmini" href="#read"><span class="emo">📖</span><span><b>Reading</b><span class="small muted"> · pick your next book</span></span><span class="chev">›</span></a>`;
  const done=bookRead(b.id);const e=bookEta(b);
  return `<div class="card readcard"><div class="row" style="justify-content:space-between;align-items:center"><a href="#read" class="readtitle"><span class="emo">📖</span> <b>${esc(b.t)}</b></a><span class="pill ${today>=R.goal?"ok":"acc"}">${today}/${R.goal} pages</span></div>
  <div class="bar"><span style="width:${(pct*100).toFixed(0)}%"><i class="runner ${pct>=1?"done":""}" aria-hidden="true"></i></span></div>
  <div class="row readbtns"><button class="btn sm" data-a="readAdd" data-n="-5" data-d="${d}" aria-label="5 pages fewer">−5</button><button class="btn sm" data-a="readAdd" data-n="5" data-d="${d}">+5</button><button class="btn sm" data-a="readAdd" data-n="10" data-d="${d}">+10</button><button class="btn sm primary" data-a="readAdd" data-n="20" data-d="${d}">+20</button></div>
  <div class="small muted">${done}/${b.pages} pages · ${e.left?`~${e.days} more day${e.days===1?"":"s"} at ${R.goal}/day → ${fmt(e.date)}`:"finished? Mark it done on the Reading page"}</div></div>`;}
function vRead(){const R=rd();const b=curBook();const t=todayISO();
  const days=[...Array(14)].map((_,i)=>addDays(t,i-13));const mx=Math.max(R.goal,...days.map(readOn));
  const total=Object.keys(R.log).reduce((a,d)=>a+readOn(d),0);const hit=Object.keys(R.log).filter(d=>readOn(d)>=R.goal).length;
  const last7=days.slice(7).reduce((a,d)=>a+readOn(d),0)/7;
  const queue=Object.entries(R.books).filter(([id,x])=>!x.done&&id!==R.cur).sort((a,b)=>(a[1].order||0)-(b[1].order||0));
  const fin=Object.entries(R.books).filter(([id,x])=>x.done).sort((a,b)=>a[1].done<b[1].done?1:-1);
  let cur="";
  if(b){const done=bookRead(b.id);const e=bookEta(b);const pct=b.pages?Math.min(1,done/b.pages):0;
    cur=`<div class="card readbig"><div class="row" style="justify-content:space-between;align-items:flex-start;gap:12px"><div><div class="small muted">Reading now</div><h2 style="margin:2px 0">${esc(b.t)}</h2><div class="muted">${esc(b.a||"")}</div></div><span class="pill acc">${Math.round(pct*100)}%</span></div>
    <div class="bar big"><span style="width:${(pct*100).toFixed(1)}%"><i class="runner ${pct>=1?"done":""}" aria-hidden="true"></i></span></div>
    <div class="kpis"><div class="kpi"><div class="l">Pages read</div><div class="v">${done}<span class="small muted">/${b.pages}</span></div></div>
    <div class="kpi"><div class="l">Finish at ${R.goal}/day</div><div class="v" style="font-size:20px">${e.left?fmt(e.date):"Done 🎉"}</div><div class="s muted">${e.left?`${e.left} pages left · ~${e.days} day${e.days===1?"":"s"}`:""}</div></div>
    <div class="kpi"><div class="l">Streak</div><div class="v">${readStreak()}🔥</div><div class="s muted">days with ${R.goal}+ pages</div></div></div>
    <form id="readEdit" class="row" style="gap:8px;flex-wrap:wrap;margin-top:10px"><input id="re_t" value="${esc(b.t)}" aria-label="Title" style="flex:2;min-width:160px"><input id="re_a" value="${esc(b.a||"")}" aria-label="Author" placeholder="Author" style="flex:1;min-width:120px"><input id="re_p" type="number" min="1" value="${b.pages}" aria-label="Total pages" style="width:90px"><button class="btn sm" type="submit">Save</button><button class="btn sm primary" type="button" data-a="readDone">Finished ✓</button></form>
    <p class="small muted" style="margin-bottom:0">Set the page count to match your edition.</p></div>`;}
  else cur=`<div class="card"><h2>No book in progress</h2><p class="muted">Start one from "Up next", or add a new book below.</p></div>`;
  return `<div class="dayhead"><div><h1>📖 Reading</h1><div class="small muted">Goal: at least <b>${R.goal} pages every day</b>, including Sundays and exam days. Log pages from Today or here.</div></div></div>
  ${cur}
  <div class="card"><div class="row" style="justify-content:space-between;align-items:center"><h2 style="margin:0">Today</h2><span class="pill ${readOn(t)>=R.goal?"ok":"acc"}">${readOn(t)}/${R.goal}</span></div>
    ${b?`<div class="row readbtns" style="margin-top:8px"><button class="btn sm" data-a="readAdd" data-n="-5" data-d="${t}">−5</button><button class="btn sm" data-a="readAdd" data-n="5" data-d="${t}">+5</button><button class="btn sm" data-a="readAdd" data-n="10" data-d="${t}">+10</button><button class="btn sm primary" data-a="readAdd" data-n="20" data-d="${t}">+20</button>
    <form id="readSet" class="row" style="gap:6px"><input id="rs_n" type="number" min="0" placeholder="exact" aria-label="Pages read today" style="width:80px"><button class="btn sm" type="submit">Set</button></form></div>`:""}
    <div class="readchart">${days.map(d=>{const v=readOn(d);return `<div class="rc"><div class="rcbar ${v>=R.goal?"ok":""}" style="height:${mx?Math.round(v/mx*100):0}%" title="${fmt(d)}: ${v} pages"></div><span>${+d.slice(8)}</span></div>`;}).join("")}</div>
    <div class="small muted">Last 14 days · avg ${last7.toFixed(1)} pages/day this week · ${total} pages all time · goal hit on ${hit} day${hit===1?"":"s"}</div></div>
  <div class="card"><h2>Up next</h2>${queue.length?`<div class="plist">${queue.map(([id,x])=>`<div class="prob"><div><div class="ptitle">${esc(x.t)}</div><div class="pmeta">${esc(x.a||"")}${x.pages?` · ${x.pages} pages`:""}</div></div><div class="row" style="gap:6px"><button class="mini" data-a="readStart" data-id="${id}">Start</button><button class="mini danger" data-a="readDel" data-id="${id}">Remove</button></div></div>`).join("")}</div>`:`<p class="small muted">Empty for now; we'll pick the next books together.</p>`}
    <form id="readQ" class="row" style="gap:8px;flex-wrap:wrap;margin-top:8px"><input id="rq_t" placeholder="Book title" required style="flex:2;min-width:160px"><input id="rq_a" placeholder="Author" style="flex:1;min-width:120px"><input id="rq_p" type="number" min="1" placeholder="Pages" style="width:90px"><button class="btn sm primary" type="submit">Add</button></form></div>
  ${fin.length?`<div class="card"><h2>Finished · ${fin.length}</h2><div class="plist">${fin.map(([id,x])=>`<div class="prob done"><div><div class="ptitle">${esc(x.t)}</div><div class="pmeta">${esc(x.a||"")} · finished ${fmt(x.done)}</div></div></div>`).join("")}</div></div>`:""}`;}
function readClick(a,b){
  if(a==="readAdd"){const d=b.dataset.d||todayISO();const R0=rd();if(!R0.cur){toast("Start a book first.");return true;}
    const before=readOn(d);readSave(R=>{const o=Object.assign({},R.log[d]||{});o[R.cur]=Math.max(0,(+o[R.cur]||0)+(+b.dataset.n));R.log[d]=o;});
    const after=readOn(d);if(before<R0.goal&&after>=R0.goal){toast(`📖 ${R0.goal} pages done today! +${XP.read} XP`);floatXP(XP.read,b);}
    const cb=curBook();if(cb&&bookRead(cb.id)>=cb.pages&&cb.pages)toast("You've reached the last page. Tap Finished ✓ on the Reading page.");
    render();return true;}
  if(a==="readDone"){const b0=curBook();if(!b0)return true;readSave(R=>{R.books[b0.id]=Object.assign({},R.books[b0.id],{done:todayISO()});const nx=Object.entries(R.books).filter(([id,x])=>!x.done).sort((p,q)=>(p[1].order||0)-(q[1].order||0))[0];R.cur=nx?nx[0]:null;if(nx&&!R.books[nx[0]].start)R.books[nx[0]].start=todayISO();});toast(`🎉 Finished ${esc(b0.t)}! +${XP.book} XP`);floatXP(XP.book,b);render();return true;}
  if(a==="readStart"){const id=b.dataset.id;readSave(R=>{R.cur=id;R.books[id]=Object.assign({},R.books[id],{start:R.books[id].start||todayISO()});});render();return true;}
  if(a==="readDel"){const id=b.dataset.id;readSave(R=>{delete R.books[id];if(R.cur===id)R.cur=null;});render();return true;}
  return false;}
function readSubmit(f){
  if(f.id==="readSet"){const v=parseInt(document.getElementById("rs_n").value,10);if(isNaN(v))return true;const t=todayISO();readSave(R=>{if(!R.cur)return;const o=Object.assign({},R.log[t]||{});o[R.cur]=Math.max(0,v);R.log[t]=o;});render();return true;}
  if(f.id==="readEdit"){const b0=curBook();if(!b0)return true;readSave(R=>{R.books[b0.id]=Object.assign({},R.books[b0.id],{t:document.getElementById("re_t").value.trim()||b0.t,a:document.getElementById("re_a").value.trim(),pages:Math.max(1,parseInt(document.getElementById("re_p").value,10)||b0.pages)});});toast("Book updated.");render();return true;}
  if(f.id==="readQ"){const t=document.getElementById("rq_t").value.trim();if(!t)return true;const id="b"+uid();readSave(R=>{const ord=Math.max(0,...Object.values(R.books).map(x=>x.order||0))+1;R.books[id]={t,a:document.getElementById("rq_a").value.trim(),pages:parseInt(document.getElementById("rq_p").value,10)||300,order:ord};if(!R.cur)R.cur=id;});toast("Added to your reading list.");render();return true;}
  return false;}

/* ================= render + events ================= */
const VIEWS={study:vStudy,more:vMore,today:vToday,week:vWeek,month:vMonth,a2z:vA2Z,ml:vML,fs:vFS,ai:vAI,dc:vDC,cml:vCML,proj:vProj,gym:vGym,career:vCareer,buy:vBuy,map:vMap,trophies:vTrophies,settings:vSettings,later:vLater,read:vRead,notes:vNotes,note:vNote};
function route(){const h=(location.hash||"#today").slice(1);if(h.startsWith("note-")){const id=h.slice(5);if(UI.noteId!==id){UI.noteId=id;UI.noteTab="full";UI.nfilter="all";UI.nedit=null;}return "note";}return VIEWS[h]?h:"today";}
function render(){if(!DATA)return;const v=route();
  const grp=STUDY.includes(v)?"study":MORE.includes(v)?"more":(v==="week"||v==="month")?"week":v;
  document.querySelectorAll("#tabs a").forEach(a=>{if(a.getAttribute("href")==="#"+grp)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current");});
  const G=game();const lb=document.getElementById("lvbadge");if(lb)lb.innerHTML=`<span class="mono">Lv ${G.level}</span> · 🔥 ${G.streak.cur}`;
  const el=document.getElementById("view");const ae=document.activeElement;const kid=ae&&ae.id;const sel=kid&&ae.selectionStart;
  const crumb=v==="note"?`<a class="crumb" href="#notes">‹ All notes</a>`:STUDY.includes(v)?`<a class="crumb" href="#study">‹ Study</a>`:MORE.includes(v)?`<a class="crumb" href="#more">‹ More</a>`:(v==="week"||v==="month")?vPlanSeg(v):"";
  el.innerHTML=crumb+VIEWS[v]();if(UI.njump&&v==="note"){const j=UI.njump;UI.njump=null;setTimeout(()=>{const n=document.getElementById("nsec-"+j);if(n)n.scrollIntoView({behavior:"auto"});},30);}if(kid){const n=document.getElementById(kid);if(n&&n.tagName!=="BUTTON"){n.focus();try{n.setSelectionRange(sel,sel);}catch(e){}}}}
function countUp(root){if(reduced())return;root.querySelectorAll(".kpi .v, .chipstat b").forEach(el=>{const m=/^(\d+)(.*)$/s.exec(el.firstChild&&el.firstChild.nodeType===3?el.firstChild.nodeValue:"");if(!m)return;const n=+m[1];if(n<2||n>100000)return;const node=el.firstChild,rest=m[2];const t0=performance.now(),dur=600;const step=t=>{const k=Math.min(1,(t-t0)/dur);node.nodeValue=Math.round(n*(1-Math.pow(1-k,3)))+rest;if(k<1)requestAnimationFrame(step);};requestAnimationFrame(step);});}
function enter(){const v=document.getElementById("view");v.classList.remove("enter");void v.offsetWidth;v.classList.add("enter");setTimeout(()=>countUp(v),0);clearTimeout(enter.t);enter.t=setTimeout(()=>v.classList.remove("enter"),900);}
window.addEventListener("hashchange",()=>{const md=document.getElementById("modal");if(md)md.classList.remove("on");enter();UI.q="";UI.filter=route()==="a2z"?"core":"all";render();window.scrollTo(0,0);});
const stamp=()=>nowDay();
function markItem(map,key,id){const x=Object.assign({},S[map][id]||{});if(x.d){delete x.d;x.r=[0,0,0];}else{x.d=stamp();x.r=[0,0,0];delete x.k;}S[map][id]=x;save(key);}
document.addEventListener("click",e=>{const b=e.target.closest("[data-a]");if(!b||b.tagName==="SELECT")return;const a=b.dataset.a,id=b.dataset.id;
  if(noteClick(a,b))return;
  if(careerClick(a,b))return;
  if(a==="pauseEnd"){const p=Object.assign({},S.set.pause||{});p.resume=addDays(todayISO(),1);S.set=Object.assign({},S.set,{pause:p});save("set");render();toast("Plan restarts tomorrow.");return;}
  if(a==="pauseClear"){const o=Object.assign({},S.set);delete o.pause;S.set=o;save("set");render();toast("Pause cancelled.");return;}
  if(a==="pdClear"){try{localStorage.removeItem("pd_token");}catch(e){}location.reload();return;}
  if(a==="pdRefresh"){if(db&&db.refresh){db.refresh().then(()=>toast("Up to date."));}return;}
  if(readClick(a,b))return;
  if(a==="toggleP")act(()=>markItem("dsa","dsa",id),b);
  else if(a==="toggleS"){const k=b.dataset.k;act(()=>markItem(k,k,id),b);}
  else if(a==="skipS"){const k=b.dataset.k;const x=Object.assign({},S[k][id]||{});x.k=!x.k;S[k][id]=x;save(k);render();}
  else if(a==="delX"){const o=Object.assign({},S.extra);delete o[id];S.extra=o;save("extra");render();}
  else if(a==="exForm"){UI.exForm=!UI.exForm;render();const n=document.getElementById("ex_t");if(n)n.focus();}
  else if(a==="skipP"){const map="dsa";const x=Object.assign({},S[map][id]||{});x.k=!x.k;S[map][id]=x;save(map);render();}
  else if(a==="goRoute"){location.hash="#"+b.dataset.r;}
  else if(a==="projMs"){const pm=Object.assign({},S.set.projms||{});if(pm[id])delete pm[id];else pm[id]=todayISO();act(()=>{S.set=Object.assign({},S.set,{projms:pm});save("set");},b);}
  else if(a==="gymDay"){UI.sel=clampSel(b.dataset.d);render();}
  else if(a==="gymGo"){UI.sel=clampSel(b.dataset.d);}
  else if(a==="gDel"){const L=GL();L.logs[b.dataset.ex]=(L.logs[b.dataset.ex]||[]).filter(e=>e.date!==b.dataset.d);save("gym");render();}
  else if(a==="bwDel"){const L=GL();L.body=L.body.filter(x=>x.date!==b.dataset.d);save("gym");render();}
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
  else if(a==="day"||a==="wk"){UI.sel=clampSel(addDays(UI.sel,+b.dataset.n));UI.editC=null;render();enter();}
  else if(a==="goToday"){UI.sel=clampSel(todayISO());UI.month=null;render();}
  else if(a==="open"){UI.sel=clampSel(b.dataset.d);location.hash="#today";}
  else if(a==="goStep"){UI.open[+b.dataset.step]=true;location.hash="#a2z";setTimeout(()=>{const n=document.getElementById("step-"+b.dataset.step);if(n)n.scrollIntoView({behavior:reduced()?"auto":"smooth"});},60);}
  else if(a==="goSec"){const k=b.dataset.k;UI.sopen[k][b.dataset.sec]=true;location.hash="#"+k;setTimeout(()=>{const n=document.getElementById("sec-"+k+"-"+b.dataset.sec);if(n)n.scrollIntoView({behavior:reduced()?"auto":"smooth"});},60);}
  else if(a==="mo"){UI.month=b.dataset.m;render();}
  else if(a==="filter"){UI.filter=b.dataset.f;render();}
  else if(a==="openAll"){const r=route();if(UI.sopen[r])secsOf(compute().X[r].items).forEach(s=>UI.sopen[r][s.sec]=true);else STEPS.forEach(s=>UI.open[s.step]=true);render();}
  else if(a==="closeAll"){const r=route();if(UI.sopen[r])UI.sopen[r]={};else UI.open={};render();}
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
document.addEventListener("toggle",e=>{const fd=e.target;if(fd.matches&&fd.matches("details.nsec")){UI.nopen[fd.dataset.sid]=fd.open;return;}if(fd.matches&&fd.matches("details.fold")){UI.fold[fd.dataset.fold]=fd.open;return;}const dt=e.target;if(!(dt.matches&&dt.matches("details.step")))return;const k=dt.dataset.kind;const s=k==="a2z"?+dt.dataset.step:dt.dataset.step;const store=UI.sopen[k]||UI.open;const was=!!store[s];store[s]=dt.open;if(dt.open&&!was&&!dt.querySelector(".prob"))render();},true);
document.addEventListener("change",e=>{const t=e.target;
  if(t.dataset&&t.dataset.a==="stage")act(()=>{const a=S.apps.find(x=>x.id===t.dataset.id);if(a){a.stage=t.value;a.upd=todayISO();save("apps");}},t);
  else if(t.id==="gexPick"){UI.gex=t.value;render();}
  else if(t.id==="pauseResume"&&t.value){const p=Object.assign({from:todayISO()},S.set.pause||{});p.resume=t.value;if(!p.from||p.from>t.value)p.from=todayISO();S.set=Object.assign({},S.set,{pause:p});save("set");render();toast("Study plan restarts on "+fmt(t.value)+". Dates updated.");}
  else if(t.id==="internStart"&&t.value){S.set=Object.assign({},S.set,{internStart:t.value});save("set");render();}
  else if(t.id==="satExtra"){S.set=Object.assign({},S.set,{satExtra:t.checked});save("set");render();}
  else if(false){}});
let noteTimer=null,rtTimer=null;
document.addEventListener("input",e=>{const t=e.target;
  if(t.id==="dayNote"){const d=t.dataset.date;clearTimeout(noteTimer);noteTimer=setTimeout(()=>{const h=Object.assign({},S.habits[d]||{});h.n=t.value;S.habits[d]=h;save("habits");},700);}
  else if(t.id==="q"||t.id==="qs"){UI.q=t.value;render();}
  else if(t.dataset&&t.dataset.rt){const k=t.dataset.rt;const r=ensureRt(k);if(t.dataset.f==="name")r.name=t.value;else r.blocks[+t.dataset.i][+t.dataset.j]=t.value;clearTimeout(rtTimer);rtTimer=setTimeout(()=>save("set"),700);}});
document.addEventListener("submit",e=>{const f=e.target;e.preventDefault();
  if(noteSubmit(f))return;
  if(f.id==="pdf"){const t=document.getElementById("pd_tok").value.trim();if(!t)return;
    ghDb(t).test().then(()=>{try{localStorage.setItem("pd_token",t);}catch(e){}toast("Connected. Loading your data…");setTimeout(()=>location.reload(),700);},e=>toast(e.code==="auth"?"That key didn't work. Check it has access to planner-data with Contents: Read and write.":"Can't reach GitHub right now. Try again."));return;}
  if(readSubmit(f))return;
  if(f.classList.contains("gex")){const id=f.dataset.ex,d=f.dataset.date,ex=gEx(id);const sets=[];
    for(let i=0;i<ex.s;i++){const rv=f.elements["r"+i].value;if(rv==="")continue;const w=ex.t==="load"?(parseFloat(f.elements["w"+i].value)||0):0;sets.push({w,r:parseInt(rv,10)||0});}
    if(!sets.length){toast("Enter reps for at least one set.");return;}
    const btn=f.querySelector("button[type=submit]");
    act(()=>{const L=GL();const arr=(L.logs[id]||[]).filter(x=>x.date!==d);arr.push({date:d,sets});L.logs[id]=arr;
      const all=gIds(gPlan(d)).every(k=>gEntry(k,d));if(all){const h=Object.assign({},S.habits[d]||{});h.x=true;S.habits[d]=h;save("habits");}save("gym");},btn);
    const ns=gSuggest(ex,gHist(id,addDays(d,1)));toast(`<b>${esc(ex.n)} saved.</b> Next time: ${esc(ns.text)}`);return;}
  if(f.classList.contains("ptopic")){const v=f.elements.t.value.trim();if(!v)return;S.set=Object.assign({},S.set,{["topic_"+f.dataset.p]:v});save("set");render();toast("Topic saved.");return;}
  if(f.id==="bwf"){const kg=parseFloat(document.getElementById("bw_kg").value);const d=document.getElementById("bw_d").value||todayISO();if(!(kg>0))return;const L=GL();L.body=L.body.filter(x=>x.date!==d).concat([{date:d,kg}]);save("gym");render();toast("Weight logged.");return;}
  if(f.id==="appf"){const g=id=>document.getElementById(id).value.trim();if(!g("a_co"))return;
    act(()=>{S.apps.unshift({id:"a"+uid(),co:g("a_co"),role:g("a_role"),tier:g("a_tier"),stage:g("a_stage"),ref:g("a_ref"),link:g("a_link"),notes:g("a_notes"),upd:todayISO()});UI.appForm=false;save("apps");},f);}
  else if(f.id==="exf"){const title=document.getElementById("ex_t").value.trim();if(!title)return;const w=Math.max(0.5,+document.getElementById("ex_w").value||1);const pos=document.getElementById("ex_p").value;
    const id="x"+uid();S.extra=Object.assign({},S.extra,{[id]:{track:f.dataset.track,title,w,pos,added:new Date().toISOString()}});UI.exForm=false;save("extra");render();toast("Added to your plan. Dates updated.");}
  else if(f.id==="addC"){const text=document.getElementById("c_text").value.trim();if(!text)return;const time=document.getElementById("c_time").value;
    const id="c"+uid();S.custom=Object.assign({},S.custom,{[id]:{date:UI.sel,text,time,done:false}});save("custom");render();const n=document.getElementById("c_text");if(n)n.focus();}
  else if(f.classList.contains("crow")){const id=f.dataset.id;const c=Object.assign({},S.custom[id]);c.text=document.getElementById("ce_text").value.trim()||c.text;c.time=document.getElementById("ce_time").value;c.date=document.getElementById("ce_date").value||c.date;S.custom[id]=c;UI.editC=null;save("custom");render();}
});
function report(){const C=compute();const G=game();const t=todayISO();const mon=mondayOf(t);const days=[...Array(7)].map((_,i)=>addDays(mon,i)).filter(d=>d<=t);
  const a=days.reduce((x,d)=>x+doneOn(S.dsa,d),0),m=days.reduce((x,d)=>x+doneOn(S.ml,d),0);
  const notes=days.map(d=>hab(d).n?`- ${fmt(d)}: ${hab(d).n.replace(/\n+/g," ")}`:"").filter(Boolean).join("\n");
  return `Weekly report (week of ${fmt(mon)}), as of ${fmt(t)}
Level ${G.level} ${G.rank} · ${G.xp} XP · streak ${G.streak.cur} (best ${G.streak.best}) · perfect days ${G.perfect}
A2Z: ${G.a2z}/${DATA.problems.filter(inPlan).length} (plan by yesterday ${countBy(C.base,addDays(t,-1))}); this week ${a}; finish ${fmt(maxDate(C.live))}
CS & design: ${G.ml}/${C.ML.length} (plan ${countBy(C.mlBase,addDays(t,-1))}); this week ${m}; finish ${fmt(maxDate(C.mlLive))}
${DATA.sheets.slice(1).map(sh=>`${sh.tab}: ${doneBy(S[sh.k],"9999")}/${C.X[sh.k].items.length}; finish ${fmt(maxDate(C.X[sh.k].live))}`).join("\n")}
Revision due ${revDue(t).length} · days off ${Object.keys(S.set.off||{}).length} · applications ${S.apps.length}
Logs:\n${notes||"- none"}`;}

/* ================= boot ================= */
fetch("data.json").then(r=>{if(!r.ok)throw new Error("HTTP "+r.status);return r.json();}).then(d=>{DATA=d;
  const s1={},s2={};for(const p of DATA.problems)if(!s1[p.step]){s1[p.step]=1;STEPS.push({step:p.step,name:p.stepName});}
  for(const ch of DATA.chains)for(const m of ch.modules)MODS.push(m);
  SK=DATA.sheets.map(x=>x.k);UI.sel=clampSel(todayISO());UI.filter="core";loadLocal();render();enter();connect();loadNotes();
}).catch(err=>{document.getElementById("view").innerHTML=`<div class="card"><h2>The plan didn't load</h2><p>Reload the page. If it keeps happening, tell Claude: "planner data.json failed to load (${esc(err.message)})".</p></div>`;});

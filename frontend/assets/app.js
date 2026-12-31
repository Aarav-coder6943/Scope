/* Scope — application script.
   All 25 pages, handlers and API calls preserved from the original prototype;
   markup templates now use the named components in assets/app.css. */

// ============ SVG ICON LIBRARY ============
// Vector icons (lucide-style) - render on ANY device without emoji fonts
const ICONS = {
  home:'<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>',
  book:'<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
  bookOpen:'<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
  chat:'<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>',
  target:'<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  grid:'<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/>',
  camera:'<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
  search:'<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
  file:'<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
  mic:'<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/>',
  stop:'<rect width="10" height="10" x="7" y="7" rx="1.5"/>',
  upload:'<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" x2="12" y1="3" y2="15"/>',
  flag:'<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" x2="4" y1="22" y2="15"/>',
  gamepad:'<line x1="6" x2="10" y1="11" y2="11"/><line x1="8" x2="8" y1="9" y2="13"/><line x1="15" x2="15.01" y1="12" y2="12"/><line x1="18" x2="18.01" y1="10" y2="10"/><path d="M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258-.007-.05-.011-.1-.017-.151A4 4 0 0 0 17.32 5z"/>',
  globe:'<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
  pen:'<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
  brain:'<path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/><path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/>',
  calendar:'<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
  pencil:'<path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/>',
  trophy:'<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
  award:'<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
  check:'<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/>',
  arrowRight:'<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
  arrowLeft:'<path d="m15 18-6-6 6-6"/>',
  chevron:'<path d="M9 18l6-6-6-6"/>',
  lightbulb:'<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
  gradCap:'<path d="M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0z"/><path d="M22 10v6"/><path d="M6 12.5V16a6 3 0 0 0 12 0v-3.5"/>',
  chart:'<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
  users:'<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  heart:'<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
  star:'<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
  send:'<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
  compass:'<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
  flask:'<path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2"/><path d="M6.453 15h11.094"/><path d="M8.5 2h7"/>',
  question:'<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
  activity:'<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
  bookmark:'<path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z"/>',
  user:'<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  shield:'<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
  eye:'<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
  ear:'<path d="M6 8.5a6 6 0 1 1 12 0c0 2-1.5 3-1.5 5.5a3 3 0 0 1-6 0"/><path d="M9 10a3 3 0 0 1 6 0"/><path d="M12 18v3"/>',
  play:'<polygon points="6 3 20 12 6 21 6 3"/>',
  languages:'<path d="m5 8 6 6"/><path d="m4 14 6-6 2-3"/><path d="M2 5h12"/><path d="M7 2h1"/><path d="m22 22-5-10-5 10"/><path d="M14 18h6"/>',
  plan:'<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/><path d="M8 2v4"/><path d="M16 2v4"/><path d="M8 14h.01"/><path d="M12 14h.01"/><path d="M16 14h.01"/><path d="M8 18h.01"/><path d="M12 18h.01"/>'
};

function ic(name, size, color){
  const s = size || 18;
  return `<svg viewBox="0 0 24 24" fill="none" stroke="${color||'currentColor'}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:${s}px;height:${s}px;flex-shrink:0">${ICONS[name]||''}</svg>`;
}
// Icon tile with a palette colour (variant: pine|amber|sage|brick|ink)
function iconBox(name, variant, size){
  const s = size || 'sm';
  const v = variant || 'pine';
  return `<span class="icon-box${s==='sm'?' is-sm':''} icon-box--${v}">${ic(name, s==='sm'?17:21)}</span>`;
}
// Coloured tag with icon
function tagWithIcon(icon, text, variant){
  return `<span class="tag tag--${variant||'neutral'}">${ic(icon,12)}${text}</span>`;
}

// ============ STATE ============
const API = (localStorage.getItem('scope_api_url') || (['localhost','127.0.0.1','0.0.0.0','[::1]'].includes(location.hostname) ? 'http://localhost:8000' : location.origin)).replace(/\/+$/,'');
let sessionId = localStorage.getItem('scope_session') || null;
let userProfile = JSON.parse(localStorage.getItem('scope_user') || 'null');
const ENCOURAGING = ["You're doing amazing!","Keep going, superstars pace themselves!","Every expert was once a beginner!","Your future self will thank you!","Small steps lead to big changes!","You've got this!","Brilliant effort! Keep pushing!","Learning today, leading tomorrow!"];
const TIPS = ["Did you know? Your personality type can tell you a lot about which careers you'll enjoy!","Tip: Start building your profile early — colleges look at your journey, not just grades.","Pro tip: Answer psychometric questions honestly — there are no wrong answers!","Remember: Your stream in 11th doesn't lock you into a career forever!","Fun fact: Most people change careers 5-7 times in their life!"];

// Palette cycles — warm paper theme, never rainbow.
const VARIANTS = ['pine','amber','sage','brick','ink'];
function variantFor(i){return VARIANTS[i%VARIANTS.length]}

const ALL_TOOLS = [
  {id:'scan-textbook',icon:'camera',title:'Scan Textbook',desc:'Analyze any chapter page',group:'study'},
  {id:'scan-object',icon:'search',title:'Science of Objects',desc:'Discover science in everyday things',group:'study'},
  {id:'chapter-summary',icon:'file',title:'Chapter Summary',desc:'Full chapter analysis',group:'study'},
  {id:'class-summary',icon:'mic',title:'Class Summary',desc:'Lecture assistant',group:'study'},
  {id:'story',icon:'bookOpen',title:'Story Mode',desc:'Learn through stories',group:'study'},
  {id:'missions',icon:'flag',title:'Missions',desc:'Real-world exploration',group:'study'},
  {id:'games',icon:'gamepad',title:'Games',desc:'Fun challenges',group:'study'},
  {id:'translation',icon:'globe',title:'Translation',desc:'Hindi, Punjabi, English',group:'study'},
  {id:'english',icon:'pen',title:'English Learning',desc:'Improve your English',group:'study'},
  {id:'study-plans',icon:'calendar',title:'Study Plans',desc:'Personalized schedule',group:'study'},
  {id:'homework-help',icon:'pencil',title:'Homework Help',desc:'AI homework assistant',group:'study'},
  {id:'exam-prep',icon:'target',title:'Exam Prep',desc:'Ace your exams',group:'exams'},
  {id:'psychometric-test',icon:'brain',title:'Psychometric Test',desc:'Discover your career path',group:'exams'},
  {id:'resources',icon:'bookmark',title:'Knowledge Hub',desc:'Career guidance articles',group:'exams'},
  {id:'profile-builder',icon:'chart',title:'Profile Builder',desc:'Competitions & goals',group:'exams'},
  {id:'wellness',icon:'heart',title:'Wellness',desc:'Mental wellness',group:'more'},
  {id:'parent-reports',icon:'chart',title:'Parent Reports',desc:'Progress for parents',group:'more'},
  {id:'teacher-dashboard',icon:'users',title:'Teacher Dashboard',desc:'Class performance',group:'more'},
];

/* Five learning principles — functional groups on the Study page.
   Each group is a way of learning that actually works; the tools inside are
   the ones that implement it. Clicking a tool navigates to the real page. */
const PRINCIPLES = [
  {num:'01', icon:'eye',      title:'See it',     why:'Visual learning: point a camera at a page or an object and let the structure come to you.', tools:['scan-textbook','chapter-summary','scan-object']},
  {num:'02', icon:'ear',      title:'Hear it',    why:'Auditory learning: record or upload the lecture, then get the summary in your own time.', tools:['class-summary']},
  {num:'03', icon:'play',     title:'Play it',    why:'Story, game and mission learning: ideas stick when you use them instead of rereading them.', tools:['story','games','missions']},
  {num:'04', icon:'languages',title:'Say it',     why:'Language learning: translate difficult text and practise English until it feels natural.', tools:['translation','english']},
  {num:'05', icon:'plan',     title:'Plan it',    why:'Structured learning: a schedule and a place to ask when you are stuck.', tools:['study-plans','homework-help']},
];

// ============ API ============
const NET_ERR_MSG = "Can't reach the server. If you opened the app from another device, use this device's address (http://<server-ip>:8000), or check the server is running.";
async function api(path, opts={}) {
  try{
    const res = await fetch(API+path, {...opts, headers:{'Content-Type':'application/json',...opts.headers}});
    if(!res.ok){const e=await res.json().catch(()=>({detail:res.statusText}));throw new Error(e.detail||'Request failed')}
    return res.json();
  }catch(e){ if(e instanceof TypeError) throw new Error(NET_ERR_MSG); throw e; }
}
async function apiForm(path, form) {
  try{
    const res = await fetch(API+path, {method:'POST',body:form});
    if(!res.ok){const e=await res.json().catch(()=>({detail:res.statusText}));throw new Error(e.detail||'Request failed')}
    return res.json();
  }catch(e){ if(e instanceof TypeError) throw new Error(NET_ERR_MSG); throw e; }
}
// Downscale large camera photos before upload (faster + safer on a Pi)
function resizeImage(file,max=1600){
  return new Promise(resolve=>{
    const img=new Image();
    const url=URL.createObjectURL(file);
    img.onload=()=>{
      let {width:w,height:h}=img;
      const scale=Math.min(1,max/Math.max(w,h));
      if(scale>=1){URL.revokeObjectURL(url);resolve(file);return}
      const c=document.createElement('canvas');c.width=Math.round(w*scale);c.height=Math.round(h*scale);
      c.getContext('2d').drawImage(img,0,0,c.width,c.height);
      URL.revokeObjectURL(url);
      c.toBlob(b=>resolve(b||file),'image/jpeg',0.85);
    };
    img.onerror=()=>resolve(file);
    img.src=url;
  });
}
function toast(msg,type){const t=document.getElementById('toast');const err=type==='error';t.classList.toggle('error',err);t.innerHTML=(err?ic('question',14):ic('check',14))+' '+esc(String(msg));t.style.display='flex';setTimeout(()=>t.style.display='none',err?4500:3000);}
// Escape untrusted (AI/user) text before inserting into innerHTML
function esc(s){return String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;')}

// ============ NAV ============
// Per-page loaders: run each time a page becomes active so data is always fresh.
const PAGE_LOADERS={
  home:()=>renderHome(),
  chat:()=>loadChatHistory(),
  missions:()=>loadMissions(),
  'study-plans':()=>loadStudyPlans(),
  resources:()=>loadResources(),
  'profile-builder':()=>initProfileBuilder(),
  wellness:()=>initWellness(),
  'parent-reports':()=>loadParentReport(),
  'teacher-dashboard':()=>loadTeacherDashboard(),
};
function navigate(page) {
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
  const el=document.getElementById('page-'+page);
  if(el){el.classList.add('active')}
  document.querySelectorAll('.nav-item').forEach(n=>n.classList.toggle('active',n.dataset.page===page));
  window.scrollTo(0,0);
  const loader=PAGE_LOADERS[page];
  if(loader){try{loader()}catch(e){console.error('page loader error',e)}}
}
document.querySelectorAll('.nav-item').forEach(btn=>{btn.addEventListener('click',()=>navigate(btn.dataset.page));});

setTimeout(()=>{if(userProfile){initApp();navigate('home')}else navigate('login')},1500);

// ============ LOGIN ============
function generateNickname(name){
  const p=["Ace","Pro","Smart","Cool","Bright","Sharp","Swift","Mighty","Wise","Knight","Dream","Star","Spark","Flash","Blaze"];
  const s=["Master","Pioneer","Champ","Genius","Wizard","Ninja","Titan","Ranger","Legend","Whiz"];
  return p[Math.floor(Math.random()*p.length)]+' '+name.split(' ')[0]+' the '+s[Math.floor(Math.random()*s.length)];
}
async function handleLogin(){
  const name=document.getElementById('loginName').value.trim();
  const cls=document.getElementById('loginClass').value;
  const loc=document.getElementById('loginLocation').value.trim();
  const cur=document.getElementById('loginCurriculum').value;
  if(!name||!cls||!loc)return toast('Please fill all fields');
  const nickname=generateNickname(name);
  userProfile={name,class:parseInt(cls),location:loc,curriculum:cur,nickname,created_at:new Date().toISOString()};
  localStorage.setItem('scope_user',JSON.stringify(userProfile));
  await initSession();initApp();navigate('home');
}
function demoLogin(){
  document.getElementById('loginName').value='Aarav';document.getElementById('loginClass').value='10';
  document.getElementById('loginLocation').value='New Delhi';document.getElementById('loginCurriculum').value='cbse';
  setTimeout(handleLogin,100);
}

// ============ SESSION ============
async function initSession(){
  try{
    if(sessionId){try{await api('/api/session/'+sessionId);return}catch{}}
    const s=await api('/api/session',{method:'POST',body:JSON.stringify({student_name:userProfile.name,student_class:userProfile.class,location:userProfile.location,curriculum:userProfile.curriculum,nickname:userProfile.nickname})});
    sessionId=s.id;localStorage.setItem('scope_session',sessionId);
  }catch(e){console.error('Session error:',e)}
}
async function ensureSession(){if(!sessionId)await initSession();return sessionId;}

// ============ HOME ============
function initApp(){renderHome();renderStudyTools();renderExamsTools();renderMoreTools();renderStaticPages()}

function makeFeatureCard(t,compact){
  const v=variantFor(ALL_TOOLS.findIndex(x=>x.id===t.id));
  if(compact) return `<div onclick="navigate('${t.id}')" class="card p-3 feature-card center"><span class="tile tile--${v} mx-auto mb-1" style="width:44px;height:44px">${ic(t.icon,20)}</span><h4 class="fc-title mt-1">${t.title}</h4></div>`;
  return `<div onclick="navigate('${t.id}')" class="card p-3 feature-card row row-top"><span class="tile tile--${v}">${ic(t.icon,20)}</span><div class="grow"><div class="fc-title">${t.title}</div><div class="fc-desc">${t.desc||''}</div></div>${ic('chevron',16)}</div>`;
}

async function renderHome(){
  const sid=await ensureSession();
  let xp=0,badges=0;
  try{const p=await api('/api/session/'+sid+'/progress');xp=p.xp;badges=(p.achievements||[]).length}catch{}
  const nickname=userProfile?.nickname||'Explorer';
  const phrase=ENCOURAGING[Math.floor(Math.random()*ENCOURAGING.length)];
  const tip=TIPS[Math.floor(Math.random()*TIPS.length)];
  document.getElementById('homeHeader').innerHTML=`
    <div class="row row-top">
      <span class="tile tile--pine">${ic('compass',20)}</span>
      <div class="grow">
        <h2 class="text-lg">Welcome, ${nickname}!</h2>
        <p class="text-xs muted mt-1">${phrase}</p>
        <div class="row row-wrap tight mt-2">
          ${tagWithIcon('gradCap','Class '+userProfile?.class,'pine')}
          ${tagWithIcon('compass',esc(userProfile?.location||''),'neutral')}
          ${tagWithIcon('book',''+(userProfile?.curriculum||'').toUpperCase(),'sage')}
        </div>
      </div>
    </div>
    <div class="row tight mt-4">
      <span class="stat stat--amber">${ic('trophy',14)}${xp} XP</span>
      <span class="stat stat--sage">${ic('award',14)}${badges} badges</span>
    </div>`;
  const qa=[{icon:'brain',label:'Psychometric Test',desc:'Discover your strengths',href:'psychometric-test'},{icon:'calendar',label:'Study Plans',desc:'Personalized schedule',href:'study-plans'},{icon:'target',label:'Exam Prep',desc:'Ace your exams',href:'exam-prep'},{icon:'grid',label:'All Tools',desc:'View everything',href:'more'}];
  document.getElementById('homeQuickActions').innerHTML=qa.map((a,i)=>`<div onclick="navigate('${a.href}')" class="card p-4 feature-card center"><span class="tile tile--${variantFor(i+1)} mx-auto mb-2">${ic(a.icon,20)}</span><h4 class="fc-title">${a.label}</h4><p class="fc-desc">${a.desc}</p></div>`).join('');
  document.getElementById('homeAllCards').innerHTML=ALL_TOOLS.map((t,i)=>makeFeatureCard(t,true)).join('');
  document.getElementById('homeTip').innerHTML=`<div class="row row-top"><span class="tile tile--sm tile--amber">${ic('lightbulb',16)}</span><div class="grow"><h4 class="fc-title">Did You Know?</h4><p class="text-xs muted mt-1">${tip}</p></div></div>`;
}

function renderStudyTools(){
  const el=document.getElementById('studyTools');
  if(!el)return;
  el.innerHTML='<ol class="principle-list">'+PRINCIPLES.map(p=>{
    const tools=p.tools.map(id=>ALL_TOOLS.find(t=>t.id===id)).filter(Boolean);
    return `<li class="principle">
      <span class="principle-num">${p.num}</span>
      <div class="principle-body">
        <h4>${p.title}</h4>
        <p class="principle-why">${p.why}</p>
        <div class="principle-tools">${tools.map(t=>`<button class="tool-chip" onclick="navigate('${t.id}')">${ic(t.icon,14)}${t.title}</button>`).join('')}</div>
      </div>
    </li>`;
  }).join('')+'</ol>';
}
function renderExamsTools(){
  const tools=ALL_TOOLS.filter(t=>t.group==='exams');
  document.getElementById('examsTools').innerHTML=tools.map(t=>makeFeatureCard(t,false)).join('');
}
function renderMoreTools(){
  document.getElementById('moreTools').innerHTML=ALL_TOOLS.map(t=>makeFeatureCard(t,true)).join('');
}

function renderStaticPages(){
  document.getElementById('examPrepActions').innerHTML=`
    <button onclick="quickExamQuestion('Generate 5 practice questions for my current topic')" class="card-sm p-3 feature-card row row-top">
      ${iconBox('pen','amber')}
      <div class="grow"><div class="fc-title">Practice Questions</div><div class="fc-desc">Generate questions on any topic</div></div>
    </button>
    <button onclick="navigate('chat')" class="card-sm p-3 feature-card row row-top">
      ${iconBox('chat','sage')}
      <div class="grow"><div class="fc-title">Chat with AI Tutor</div><div class="fc-desc">Get instant help with any subject</div></div>
    </button>`;
}

// ============ CHAT ============
let chatMode = 'inquiry';
const MODES=[{id:'inquiry',label:'Inquiry',icon:'question'},{id:'scientist',label:'Scientist',icon:'flask'},{id:'everyday',label:'Everyday',icon:'home'},{id:'story',label:'Story',icon:'bookOpen'},{id:'mission',label:'Mission',icon:'flag'},{id:'game',label:'Game',icon:'gamepad'},{id:'english',label:'English',icon:'pen'},{id:'translate',label:'Translate',icon:'globe'}];
function renderChatModes(){document.getElementById('chatModes').innerHTML=MODES.map(m=>`<button class="mode-pill ${m.id===chatMode?'active':''}" onclick="chatMode='${m.id}';renderChatModes()">${ic(m.icon,13)} ${m.label}</button>`).join('')}
renderChatModes();
let chatBusy=false;
async function sendChat(){
  if(chatBusy)return;
  const input=document.getElementById('chatInput');const msg=input.value.trim();if(!msg)return;
  input.value='';addChatMsg('user',msg);
  chatBusy=true;
  const sendBtn=document.querySelector('#chatInputBar button');if(sendBtn)sendBtn.disabled=true;
  const assistantDiv=addChatMsg('assistant','Thinking…');
  let text='';
  try{
    const sid=await ensureSession();
    const res=await fetch(API+'/api/chat/stream',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session_id:sid,message:msg,mode:chatMode})});
    if(!res.ok){const e=await res.json().catch(()=>({detail:res.statusText}));throw new Error(e.detail||'Request failed')}
    if(!res.body){
      // Very old browser without ReadableStream: use the non-streaming endpoint.
      const r=await api('/api/chat',{method:'POST',body:JSON.stringify({session_id:sid,message:msg,mode:chatMode})});
      text=r.reply;assistantDiv.innerHTML=esc(text).replace(/\n/g,'<br>');
    }else{
      const reader=res.body.getReader();const dec=new TextDecoder();let buf='';
      while(true){
        const {done,value}=await reader.read();
        if(done)break;
        buf+=dec.decode(value,{stream:true});
        let i;
        while((i=buf.indexOf('\n\n'))>=0){
          const raw=buf.slice(0,i);buf=buf.slice(i+2);
          const line=raw.split('\n').find(l=>l.startsWith('data:'));
          if(!line)continue;
          let ev;try{ev=JSON.parse(line.slice(5).trim())}catch{continue}
          if(ev.delta){text+=ev.delta;assistantDiv.innerHTML=esc(text).replace(/\n/g,'<br>');if(assistantDiv.scrollIntoView)assistantDiv.scrollIntoView({block:'end'})}
          else if(ev.error){throw new Error(ev.error)}
          else if(ev.done){chatHistoryLoaded=true}
        }
      }
      if(!text)throw new Error('The AI returned an empty response. Please try again.');
    }
  }catch(e){
    const m=(e instanceof TypeError)?NET_ERR_MSG:e.message;
    assistantDiv.innerHTML=text
      ? esc(text)+'<br><span class="text-xs error-text">[Connection interrupted: '+esc(m)+']</span>'
      : '⚠️ '+esc(m);
  }finally{chatBusy=false;if(sendBtn)sendBtn.disabled=false;}
}
function addChatMsg(role,content){
  const d=document.getElementById('chatMessages');
  const div=document.createElement('div');
  div.className=role==='user'?'chat-user':'chat-ai';
  div.innerHTML=esc(content).replace(/\n/g,'<br>');
  d.appendChild(div);
  if(div.scrollIntoView)div.scrollIntoView({block:'end'});else d.scrollTop=d.scrollHeight;
  return div;
}
let chatHistoryLoaded=false;
async function loadChatHistory(){
  if(chatHistoryLoaded||!sessionId)return;
  const d=document.getElementById('chatMessages');
  if(d.childElementCount>0){chatHistoryLoaded=true;return}
  try{
    const history=await api('/api/chat/'+sessionId+'/history');
    chatHistoryLoaded=true;
    if(!history.length)return;
    d.innerHTML='';
    history.forEach(m=>addChatMsg(m.role,m.content));
  }catch(e){/* non-fatal: chat still usable */}
}

// ============ CAMERA CAPTURE (browser getUserMedia) ============
// Works entirely in the browser: the cloud never needs to reach device
// hardware. Requires a secure context (HTTPS or localhost) — the error
// messages below say so honestly and point at the upload fallback.
let camStream=null, camShotBlob=null, camShotUrl=null, camTarget=null, camDeviceId=null;
const CAM_HANDLERS={'scan-textbook':f=>scanTextbook(f),'chapter-summary':f=>analyzeChapter(f)};

function openCamera(target){
  camTarget=target;
  document.getElementById('camCaptureBtn').disabled=false;
  document.getElementById('camError').classList.add('hidden');
  document.getElementById('camShot').classList.add('hidden');
  document.getElementById('camVideo').classList.remove('hidden');
  document.getElementById('camLoading').classList.remove('hidden');
  document.getElementById('camLiveActions').classList.remove('hidden');
  document.getElementById('camReviewActions').classList.add('hidden');
  document.getElementById('camDevice').classList.add('hidden');
  document.getElementById('camModal').classList.remove('hidden');
  startCamera();
}
async function startCamera(deviceId){
  stopCamera();
  if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){
    camFail('Camera needs a secure connection (HTTPS or localhost). Open the site over https://, or use Upload Photo instead.');
    return;
  }
  try{
    camStream=await navigator.mediaDevices.getUserMedia({
      video: deviceId?{deviceId:{exact:deviceId}}:{facingMode:{ideal:'environment'}},
      audio:false
    });
  }catch(e){
    const name=e&&e.name;
    const msg = name==='NotAllowedError'
      ? 'Camera permission denied. Allow camera access for this site in your browser settings, then try again — or use Upload Photo instead.'
      : (name==='NotFoundError'||name==='OverconstrainedError')
      ? 'No camera found on this device. Use Upload Photo instead.'
      : name==='NotReadableError'
      ? 'The camera is being used by another app. Close that app and try again.'
      : 'Could not start the camera: '+((e&&e.message)||name||'unknown error')+'. You can use Upload Photo instead.';
    camFail(msg);
    return;
  }
  const track=camStream.getVideoTracks()[0];
  if(track&&track.getSettings){const s=track.getSettings();if(s.deviceId)camDeviceId=s.deviceId;}
  const video=document.getElementById('camVideo');
  video.srcObject=camStream;
  document.getElementById('camLoading').classList.add('hidden');
  try{await video.play()}catch(e){/* muted autoplay is permitted; live frame arrives on the next paint */}
  listCameras();
}
function camFail(msg){
  stopCamera();
  document.getElementById('camLoading').classList.add('hidden');
  document.getElementById('camVideo').classList.add('hidden');
  const el=document.getElementById('camError');
  el.textContent=msg;el.classList.remove('hidden');
  document.getElementById('camCaptureBtn').disabled=true;
}
async function listCameras(){
  try{
    const cams=(await navigator.mediaDevices.enumerateDevices()).filter(d=>d.kind==='videoinput');
    const sel=document.getElementById('camDevice');
    if(cams.length>1){
      sel.innerHTML=cams.map((c,i)=>`<option value="${esc(c.deviceId)}">${esc(c.label||('Camera '+(i+1)))}</option>`).join('');
      if(camDeviceId)sel.value=camDeviceId;
      sel.classList.remove('hidden');
    }
  }catch(e){/* the device list is optional */}
}
function switchCamera(id){if(id)startCamera(id)}
function capturePhoto(){
  const video=document.getElementById('camVideo');
  const w=video.videoWidth,h=video.videoHeight;
  if(!w||!h){toast('Camera is not ready yet','error');return}
  const c=document.createElement('canvas');c.width=w;c.height=h;
  c.getContext('2d').drawImage(video,0,0,w,h);
  c.toBlob(blob=>{
    if(!blob){toast('Could not capture the photo','error');return}
    camShotBlob=blob;
    if(camShotUrl)URL.revokeObjectURL(camShotUrl);
    camShotUrl=URL.createObjectURL(blob);
    const img=document.getElementById('camShot');
    img.src=camShotUrl;img.classList.remove('hidden');
    video.classList.add('hidden');
    document.getElementById('camLiveActions').classList.add('hidden');
    document.getElementById('camReviewActions').classList.remove('hidden');
    document.getElementById('camDevice').classList.add('hidden');
  },'image/jpeg',0.92);
}
function retakePhoto(){
  document.getElementById('camShot').classList.add('hidden');
  document.getElementById('camVideo').classList.remove('hidden');
  document.getElementById('camLiveActions').classList.remove('hidden');
  document.getElementById('camReviewActions').classList.add('hidden');
  listCameras();
}
function usePhoto(){
  if(!camShotBlob){retakePhoto();return}
  let file;
  try{file=new File([camShotBlob],'capture.jpg',{type:'image/jpeg'})}
  catch(e){file=camShotBlob}
  const handler=CAM_HANDLERS[camTarget];
  closeCamera();
  if(handler)handler(file);
}
function stopCamera(){
  if(camStream){camStream.getTracks().forEach(t=>t.stop());camStream=null}
  const v=document.getElementById('camVideo');if(v)v.srcObject=null;
}
function closeCamera(){
  stopCamera();
  if(camShotUrl){URL.revokeObjectURL(camShotUrl);camShotUrl=null}
  camShotBlob=null;camTarget=null;
  document.getElementById('camModal').classList.add('hidden');
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!document.getElementById('camModal').classList.contains('hidden'))closeCamera();
});

// ============ DISPLAY MODE (standard <-> 320x480 portrait) ============
function setDisplayMode(portrait){
  document.documentElement.classList.toggle('portrait-mode',portrait);
  try{localStorage.setItem('scope_display_mode',portrait?'portrait':'standard')}catch(e){}
  const btn=document.getElementById('displayToggle');
  btn.setAttribute('aria-pressed',String(portrait));
  const label=portrait?'Exit':'320×480';
  btn.setAttribute('aria-label',portrait?'Exit 320×480 portrait display mode':'Switch to 320×480 portrait display mode');
  btn.title=btn.getAttribute('aria-label');
  document.getElementById('displayToggleLabel').textContent=label;
}
function toggleDisplayMode(){
  setDisplayMode(!document.documentElement.classList.contains('portrait-mode'));
}
setDisplayMode(document.documentElement.classList.contains('portrait-mode'));

// ============ SCAN TEXTBOOK ============
// Rebuild the upload zone (camera + upload choices) after a scan finishes.
function scanTbZone(){
  return `<div class="tile tile--lg tile--pine mx-auto">${ic('camera',34)}</div>
    <p class="upload-hint">Upload or capture another textbook page</p>
    <div class="row tight upload-choices" onclick="event.stopPropagation()">
      <button type="button" class="btn-primary upload-choice" onclick="openCamera('scan-textbook')">${ic('camera',14)} Use Camera</button>
      <button type="button" class="btn-ghost upload-choice" onclick="document.getElementById('scanTbInput').click()">${ic('upload',14)} Upload Photo</button>
    </div>
    <input id="scanTbInput" type="file" accept="image/*" capture="environment" class="hidden" onchange="scanTextbook(this.files[0]);this.value=''">`;
}
async function scanTextbook(file){
  if(!file)return;const area=document.getElementById('scanTbArea');
  area.innerHTML='<div class="spinner"></div><p class="text-sm muted mt-3">Analyzing page...</p>';
  try{
    const sid=await ensureSession();const form=new FormData();form.append('session_id',sid);form.append('file',await resizeImage(file));
    const r=await apiForm('/api/scan/textbook',form);
    document.getElementById('scanTbResult').innerHTML=`<div class="card p-5 stack fade-up">
      <h3 class="text-lg">${esc(r.topic)}</h3>
      <div class="row row-wrap tight"><span class="text-xs muted">Difficulty:</span> ${tagWithIcon('activity',esc(r.difficulty||''),'pine')}</div>
      <div><span class="text-xs muted">Subtopics:</span><div class="row row-wrap tight mt-1">${(r.subtopics||[]).map(s=>tagWithIcon('bookOpen',esc(s),'pine')).join('')}</div></div>
      <div><span class="text-xs muted">Concepts:</span><div class="row row-wrap tight mt-1">${(r.concepts||[]).map(s=>tagWithIcon('lightbulb',esc(s),'amber')).join('')}</div></div>
      <div><span class="text-xs muted">Keywords:</span><div class="row row-wrap tight mt-1">${(r.keywords||[]).map(s=>tagWithIcon('search',esc(s),'neutral')).join('')}</div></div>
    </div>`;
    area.innerHTML=scanTbZone();
    toast('+25 XP earned!');
  }catch(e){
    area.innerHTML=scanTbZone();
    document.getElementById('scanTbResult').innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>';
  }
}

// ============ ANALYZE OBJECT ============
async function analyzeObject(){
  const obj=document.getElementById('objInput').value.trim();if(!obj)return;
  const d=document.getElementById('objResult');d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();const r=await api('/api/scan/object',{method:'POST',body:JSON.stringify({session_id:sid,object_name:obj})});
    d.innerHTML=`<div class="card p-5 stack fade-up">
      <h3 class="text-lg row">${iconBox('search','amber')}${esc(r.object_name)}</h3>
      <div><span class="text-xs muted">Concepts:</span><div class="row row-wrap tight mt-1">${(r.concepts||[]).map(s=>tagWithIcon('lightbulb',esc(s),'pine')).join('')}</div></div>
      <div class="stack-sm">${(r.explanations||[]).map(e=>`<div class="card-sm p-3"><div class="fc-title">${esc(e.concept)}</div><div class="text-xs dim mt-1">${esc(e.explanation)}</div>${e.formula?`<span class="formula">${esc(e.formula)}</span>`:''}</div>`).join('')}</div>
      <div><span class="text-xs muted">Real-world examples:</span><ul class="ok-list mt-1">${(r.real_world_examples||[]).map(s=>`<li>${ic('check',14)}<span>${esc(s)}</span></li>`).join('')}</ul></div>
    </div>`;toast('+20 XP earned!');
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}

// ============ CHAPTER SUMMARY ============
async function analyzeChapter(file){
  if(!file)return;const d=document.getElementById('chSummaryResult');d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();const form=new FormData();form.append('session_id',sid);form.append('file',await resizeImage(file));
    const r=await apiForm('/api/scan/chapter',form);
    d.innerHTML=`<div class="card p-5 stack fade-up">
      <h3 class="text-lg">${esc(r.chapter_title)}</h3>
      <p class="text-sm dim">${esc(r.summary||'')}</p>
      ${r.key_concepts?.length?`<div><span class="text-xs muted">Key Concepts:</span><div class="row row-wrap tight mt-1">${r.key_concepts.map(s=>tagWithIcon('lightbulb',esc(s),'pine')).join('')}</div></div>`:''}
      ${r.definitions?.length?`<div><span class="text-xs muted">Definitions:</span><ul class="ok-list mt-1">${r.definitions.map(s=>`<li>${ic('book',14)}<span>${esc(s)}</span></li>`).join('')}</ul></div>`:''}
      ${r.formulas?.length?`<div class="card-sm p-3"><span class="text-xs muted block mb-1">Formulas:</span>${r.formulas.map(s=>`<div class="mono accent">${esc(s)}</div>`).join('')}</div>`:''}
      ${r.likely_questions?.length?`<div><span class="text-xs muted">Likely Questions:</span><div class="stack-sm mt-1">${r.likely_questions.map(s=>`<div class="card-sm p-2 text-sm accent-amber row row-top">${ic('question',14)}<span>${esc(s)}</span></div>`).join('')}</div></div>`:''}
    </div>`;toast('+40 XP earned!');
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}

// ============ CLASS SUMMARY (text / upload / record) ============
async function sendClassAudio(form){
  const d=document.getElementById('classSummaryResult');
  d.innerHTML='<div class="spinner my-8"></div><p class="text-center text-xs muted mt-3">Analyzing lecture...</p>';
  try{
    const sid=await ensureSession();form.append('session_id',sid);
    const r=await apiForm('/api/learning/class-summary',form);
    d.innerHTML=`<div class="card p-5 stack fade-up">
      <h3 class="text-lg">${esc(r.title||'Class Recording')}</h3>
      <p class="text-sm dim">${esc(r.summary||'')}</p>
      ${r.main_points?.length?`<div><span class="text-xs muted">Main Points:</span><ul class="ok-list mt-1">${r.main_points.map(s=>`<li>${ic('check',14)}<span>${esc(s)}</span></li>`).join('')}</ul></div>`:''}
      ${r.key_terms?.length?`<div><span class="text-xs muted">Key Terms:</span><div class="row row-wrap tight mt-1">${r.key_terms.map(s=>tagWithIcon('bookOpen',esc(s),'pine')).join('')}</div></div>`:''}
      ${r.quiz_questions?.length?`<div><span class="text-xs muted">Quiz Questions:</span><div class="stack-sm mt-1">${r.quiz_questions.map(s=>`<div class="card-sm p-2 text-sm accent-amber row row-top">${ic('question',14)}<span>${esc(s)}</span></div>`).join('')}</div></div>`:''}
    </div>`;toast('+35 XP earned!');
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}
async function generateClassSummary(){
  const text=document.getElementById('classSummaryText').value.trim();if(!text)return toast('Enter notes or record/upload audio');
  const form=new FormData();form.append('text',text);
  sendClassAudio(form);
}
function uploadClassFile(file){
  if(!file)return;
  const form=new FormData();form.append('file',file,file.name);
  sendClassAudio(form);
}
// ---- in-browser recording (saved as 16kHz mono WAV — works with Gemini) ----
let classRec=null;
function toggleClassRecording(){
  if(classRec){stopClassRecording();return}
  if(!navigator.mediaDevices?.getUserMedia){toast('Recording not supported in this browser');return}
  classRec={stream:null,actx:null,src:null,proc:null,samples:[],timer:null,seconds:0};
  navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true}}).then(stream=>{
    classRec.stream=stream;
    const actx=new (window.AudioContext||window.webkitAudioContext)();
    classRec.actx=actx;
    const src=actx.createMediaStreamSource(stream);
    classRec.src=src;
    const proc=actx.createScriptProcessor(4096,1,1);
    classRec.proc=proc;
    const ratio=actx.sampleRate/16000;
    let skip=0;
    proc.onaudioprocess=e=>{
      const d=e.inputBuffer.getChannelData(0);
      for(let i=0;i<d.length;i++){
        skip+=ratio;
        while(skip>=1){classRec.samples.push(d[i]);skip-=1}
      }
    };
    src.connect(proc);proc.connect(actx.destination);
    const btn=document.getElementById('classRecordBtn');
    btn.classList.add('recording');
    document.getElementById('classRecordLabel').textContent='Stop & Analyze';
    document.getElementById('recStatus').innerHTML='<div class="card-sm p-2 text-xs error-text center row" style="justify-content:center"><span class="rec-dot"></span><span id="recTimer">0:00</span>&nbsp;recording... tap Stop when done</div>';
    classRec.timer=setInterval(()=>{classRec.seconds++;const m=Math.floor(classRec.seconds/60),s=classRec.seconds%60;document.getElementById('recTimer').textContent=m+':'+String(s).padStart(2,'0')},1000);
    toast('Recording started');
  }).catch(()=>toast('Microphone permission denied'));
}
function stopClassRecording(){
  const r=classRec;classRec=null;
  clearInterval(r.timer);
  r.proc.disconnect();r.src.disconnect();r.actx.close();
  r.stream.getTracks().forEach(t=>t.stop());
  const btn=document.getElementById('classRecordBtn');
  btn.classList.remove('recording');
  document.getElementById('classRecordLabel').textContent='Record Lecture';
  document.getElementById('recStatus').innerHTML='';
  if(r.samples.length<1600){toast('Recording too short');return}
  const wav=encodeWav(r.samples,16000);
  const form=new FormData();form.append('file',wav,'lecture.wav');
  sendClassAudio(form);
}
function encodeWav(samples,sampleRate){
  const buf=new ArrayBuffer(44+samples.length*2),v=new DataView(buf);
  const ws=(o,s)=>{for(let i=0;i<s.length;i++)v.setUint8(o+i,s.charCodeAt(i))};
  ws(0,'RIFF');v.setUint32(4,36+samples.length*2,true);ws(8,'WAVE');
  ws(12,'fmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);
  v.setUint32(24,sampleRate,true);v.setUint32(28,sampleRate*2,true);v.setUint16(32,2,true);v.setUint16(34,16,true);
  ws(36,'data');v.setUint32(40,samples.length*2,true);
  let off=44;
  for(let i=0;i<samples.length;i++){let s=Math.max(-1,Math.min(1,samples[i]));v.setInt16(off,s*0x7FFF,true);off+=2}
  return new Blob([buf],{type:'audio/wav'});
}

// ============ STORY ============
async function generateStory(){
  const concept=document.getElementById('storyConcept').value.trim()||'Gravity';
  const d=document.getElementById('storyResult');d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();const r=await api('/api/learning/story',{method:'POST',body:JSON.stringify({session_id:sid,concept})});
    d.innerHTML=`<div class="card p-5 stack fade-up"><h3 class="text-lg">${esc(r.title)}</h3><div class="text-sm dim" style="white-space:pre-wrap">${esc(r.story)}</div>${tagWithIcon('bookOpen',esc(r.concept),'amber')}</div>`;
    toast('+20 XP earned!');
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}

// ============ MISSIONS ============
let missionsBusy=false;
async function loadMissions(){
  const d=document.getElementById('missionsList');
  if(!d)return;
  try{
    const sid=await ensureSession();if(!sid)return;
    const missions=await api('/api/missions/'+sid);
    if(!missions.length){d.innerHTML=`<div class="card p-5 center"><p class="text-sm dim">No missions yet. Generate your first mission to start exploring!</p></div>`;return}
    d.innerHTML=missions.map(m=>{
      let evaluation=null;try{evaluation=m.evaluation?JSON.parse(m.evaluation):null}catch{}
      const done=m.status==='completed';
      return `<div class="card p-5 stack fade-up">
        <div class="row row-top" style="justify-content:space-between">
          <h3 class="text-lg grow">${esc(m.title)}</h3>
          ${done?`<span class="tag tag--sage shrink-0">${ic('check',12)}Completed</span>`
                :`<span class="tag tag--pine shrink-0">Active</span>`}
        </div>
        <p class="text-sm dim">${esc(m.description)}</p>
        <div class="row row-wrap tight">${tagWithIcon('flag',esc(m.concept),'pine')}${tagWithIcon('trophy','+'+(m.xp_reward||0)+' XP','amber')}</div>
        ${evaluation?`<div class="card-sm p-3"><p class="text-xs muted mb-1">Coach feedback:</p><p class="text-sm dim">${esc(evaluation.feedback||'')}</p></div>`:''}
        ${done?'':`
        <div id="missionForm${m.id}" class="hidden stack-sm">
          <textarea id="missionNotes${m.id}" class="mission-notes" placeholder="What did you discover? Write your findings..."></textarea>
          <div class="mission-actions">
            <button onclick="document.getElementById('missionPhoto${m.id}').click()" class="btn-ghost">${ic('camera',14)} Add Photo</button>
            <button onclick="evaluateMission(${m.id})" id="missionSubmit${m.id}" class="btn-primary">Submit for Review</button>
          </div>
          <input type="file" accept="image/*" capture="environment" class="hidden" id="missionPhoto${m.id}" onchange="this.value=''">
          <p id="missionStatus${m.id}" class="text-xs muted center"></p>
        </div>
        ${evaluation?.passed===false?`<button onclick="toggleMissionForm(${m.id})" class="btn-primary">Try Again</button>`:`<button onclick="toggleMissionForm(${m.id})" class="btn-primary">Complete Mission</button>`}`}
      </div>`;
    }).join('');
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}
function toggleMissionForm(id){
  const f=document.getElementById('missionForm'+id);
  if(f)f.classList.toggle('hidden');
}
async function generateMission(){
  if(missionsBusy)return;missionsBusy=true;
  const btn=document.querySelector('#page-missions .btn-primary');if(btn)btn.disabled=true;
  const d=document.getElementById('missionsList');d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();await api('/api/missions/generate',{method:'POST',body:JSON.stringify({session_id:sid})});
    toast('New mission added!');
  }catch(e){toast(e.message,'error')}
  finally{missionsBusy=false;if(btn)btn.disabled=false;await loadMissions()}
}
async function evaluateMission(id){
  const notesEl=document.getElementById('missionNotes'+id);
  const photoEl=document.getElementById('missionPhoto'+id);
  const statusEl=document.getElementById('missionStatus'+id);
  const submitBtn=document.getElementById('missionSubmit'+id);
  const notes=notesEl?notesEl.value.trim():'';
  const photo=photoEl&&photoEl.files[0]?photoEl.files[0]:null;
  if(!notes&&!photo){if(statusEl)statusEl.textContent='Write your findings or add a photo first.';return}
  if(submitBtn)submitBtn.disabled=true;
  if(statusEl)statusEl.textContent='The coach is reviewing your mission...';
  try{
    const sid=await ensureSession();
    const form=new FormData();form.append('session_id',sid);form.append('mission_id',id);form.append('notes',notes);
    if(photo)form.append('file',await resizeImage(photo));
    const r=await apiForm('/api/missions/evaluate',form);
    if(r.passed){
      toast('Mission complete! +'+r.xp_earned+' XP');
    }else{
      toast('Almost there — review the feedback and try again.','error');
    }
    await loadMissions();
  }catch(e){
    if(statusEl)statusEl.textContent=e.message;
    if(submitBtn)submitBtn.disabled=false;
  }
}

// ============ GAMES ============
async function generateGame(){
  const concept=document.getElementById('gameConcept').value.trim()||'General Science';
  const d=document.getElementById('gameResult');d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();const r=await api('/api/learning/game',{method:'POST',body:JSON.stringify({session_id:sid,game_type:'science_hunt',concept})});
    d.innerHTML=`<div class="card p-5 stack fade-up"><h3 class="text-lg">Challenge</h3><p class="text-sm dim">${esc(r.challenge)}</p>${r.hints?.length?`<div><span class="text-xs muted">Hints:</span><div class="stack-sm mt-1">${r.hints.map((s,i)=>`<div class="card-sm p-2 text-sm accent-amber row row-top">${ic('lightbulb',14)}<span>Hint ${i+1}: ${esc(s)}</span></div>`).join('')}</div></div>`:''}${tagWithIcon('trophy','+'+(r.xp_reward||0)+' XP','amber')}</div>`;
    toast('+15 XP earned!');
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}

// ============ TRANSLATION ============
async function translateText(){
  const text=document.getElementById('translateText').value.trim();if(!text)return;
  const lang=document.getElementById('translateLang').value;
  const d=document.getElementById('translateResult');d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();const r=await api('/api/learning/translate',{method:'POST',body:JSON.stringify({session_id:sid,text,target_language:lang})});
    d.innerHTML=`<div class="card p-5 fade-up"><p class="text-sm dim">${esc(r.translated)}</p></div>`;
    toast('+5 XP earned!');
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}

// ============ ENGLISH ============
let englishMode='explain';
function setEnglishMode(mode,btn){englishMode=mode;document.querySelectorAll('#englishModes .mode-pill').forEach(b=>b.classList.toggle('active',b.dataset.mode===mode));}
async function englishHelp(){
  const text=document.getElementById('englishText').value.trim();if(!text)return;
  const d=document.getElementById('englishResult');d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();const r=await api('/api/learning/english',{method:'POST',body:JSON.stringify({session_id:sid,text,help_type:englishMode})});
    d.innerHTML=`<div class="card p-5 fade-up"><p class="text-sm dim">${esc(r.result)}</p></div>`;
    toast('+5 XP earned!');
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}

// ============ PSYCHOMETRIC ============
const PSYCH_STORE_KEY='scope_psych_progress';
let psychQuestions=[], psychAnswers=[], psychQ=0, psychResult=null, psychLastResult=null;
function savePsychState(){
  try{localStorage.setItem(PSYCH_STORE_KEY,JSON.stringify({questions:psychQuestions,answers:psychAnswers,qIndex:psychQ}))}catch{}
}
function clearPsychState(){try{localStorage.removeItem(PSYCH_STORE_KEY)}catch{}}
function loadPsychState(){
  try{
    const s=JSON.parse(localStorage.getItem(PSYCH_STORE_KEY)||'null');
    if(s&&Array.isArray(s.questions)&&s.questions.length&&Array.isArray(s.answers)&&s.qIndex<s.questions.length)return s;
  }catch{}
  return null;
}
async function startPsychometric(count){
  const d=document.getElementById('psychometricContent');d.innerHTML='<div class="spinner my-8"></div><p class="text-center text-xs muted mt-3">Preparing your assessment...</p>';
  try{
    const r=await api('/api/psychometric/questions',{method:'POST'});
    const all=r.questions||[];
    if(!all.length)throw new Error('No questions were generated. Please try again.');
    psychQuestions=all.slice(0,Math.min(count,all.length));
    psychQ=0;psychAnswers=[];psychResult=null;
    savePsychState();renderPsychQ();
  }catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p><button onclick="showPsychIntro()" class="btn-ghost mt-3">Go Back</button>'}
}
function resumePsychometric(state){
  psychQuestions=state.questions;psychAnswers=state.answers;psychQ=state.qIndex;renderPsychQ();
}
function renderPsychQ(){
  const d=document.getElementById('psychometricContent');
  if(!psychQuestions.length||psychQ>=psychQuestions.length){submitPsychometric();return}
  savePsychState();
  const q=psychQuestions[psychQ];const pct=psychQ/psychQuestions.length*100;
  d.innerHTML=`<div class="card p-5 stack fade-up">
    <div class="progress-meta"><span>Question ${psychQ+1} of ${psychQuestions.length}</span><span class="pct">${Math.round(pct)}%</span></div>
    <div class="progress"><span style="width:${pct}%"></span></div>
    <p class="text-lg">${esc(q.question)}</p>
    <div class="stack-sm">${q.options.map((o,i)=>`<button onclick="selectPsychOption(${i})" class="option-btn"><span class="option-key">${String.fromCharCode(65+i)}</span><span>${esc(o.text)}</span></button>`).join('')}</div>
  </div>`;
}
function selectPsychOption(idx){
  const q=psychQuestions[psychQ];
  psychAnswers.push({question_id:q.id,selected:q.options[idx].text,weight:q.options[idx].weight||{}});
  psychQ++;renderPsychQ();
}
async function submitPsychometric(){
  const d=document.getElementById('psychometricContent');
  d.innerHTML='<div class="spinner my-8"></div><p class="text-center text-sm dim mt-3">Analyzing your responses...</p>';
  try{
    const sid=await ensureSession();const r=await api('/api/psychometric/analyze',{method:'POST',body:JSON.stringify({session_id:sid,answers:psychAnswers})});
    psychResult=r;clearPsychState();
    renderPsychResult(r);
    toast('+100 XP earned!');
  }catch(e){
    d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p><div class="row mt-4"><button onclick="submitPsychometric()" class="btn-primary">Retry</button><button onclick="clearPsychState();showPsychIntro()" class="btn-ghost">Start Over</button></div>';
  }
}
function renderPsychResult(r){
  const d=document.getElementById('psychometricContent');
  d.innerHTML=`<div class="stack fade-up">
      <div class="card p-5 center">
        <span class="tile tile--lg tile--pine mx-auto mb-3">${ic('star',30)}</span>
        <h2 class="text-xl mb-1">Great Job, ${esc(userProfile?.nickname||'Explorer')}!</h2>
        <p class="text-sm accent strong">${esc(r.dominant_type)}</p>
        <div class="confidence-pill">${ic('check',14)}${esc(r.confidence_score)}% Confidence</div>
      </div>
      <div class="card p-5"><h3 class="row mb-2">${iconBox('brain','sage')}Your Analysis</h3><p class="text-sm dim">${esc(r.reasoning)}</p></div>
      ${r.stream_recommendation?`<div class="card p-5"><h3 class="row mb-3">${iconBox('gradCap','pine')}Recommended Stream</h3><span class="tag tag--sage" style="font-size:13.5px;padding:6px 14px">${esc(r.stream_recommendation)}</span>${r.subject_recommendations?.length?`<div class="mt-3"><p class="text-xs muted mb-2">Recommended Subjects:</p><div class="row row-wrap tight">${r.subject_recommendations.map(s=>tagWithIcon('book',esc(s),'sage')).join('')}</div></div>`:''}</div>`:''}
      ${r.top_careers?.length?`<div class="card p-5"><h3 class="row mb-3">${iconBox('target','amber')}Top Career Matches</h3><div class="stack-sm">${r.top_careers.slice(0,5).map((c,i)=>`<div class="card-sm p-4"><h4 class="fc-title">${i+1}. ${esc(c.title)}</h4><p class="text-sm dim mt-1">${esc(c.fit_reason)}</p>${c.required_skills?.length?`<div class="row row-wrap tight mt-2">${c.required_skills.map(s=>tagWithIcon('check',esc(s),'neutral')).join('')}</div>`:''}${c.beginner_project?`<p class="text-xs accent mt-2"><span class="strong">Try this:</span> ${esc(c.beginner_project)}</p>`:''}</div>`).join('')}</div></div>`:''}
      ${r.skill_paths?.length?`<div class="card p-5"><h3 class="row mb-2">${iconBox('book','pine')}Recommended Skill Paths</h3><div class="row row-wrap tight">${r.skill_paths.map(s=>tagWithIcon('star',esc(s),'pine')).join('')}</div></div>`:''}
      ${r.learning_roadmap?.length?`<div class="card p-5"><h3 class="row mb-3">${iconBox('chart','amber')}Learning Roadmap</h3><ol class="roadmap">${r.learning_roadmap.map((s,i)=>`<li><span class="roadmap-key">${i+1}</span><span>${esc(s)}</span></li>`).join('')}</ol></div>`:''}
      <p class="disclaimer center">This guidance is based on your responses — the final decision is always yours.</p>
      <button onclick="clearPsychState();psychResult=null;showPsychIntro()" class="btn-ghost">Back to Assessment Home</button>
    </div>`;
}
async function showPsychIntro(){
  const d=document.getElementById('psychometricContent');
  const state=loadPsychState();
  let latest=null;
  try{const sid=await ensureSession();if(sid){const r=await api('/api/psychometric/'+sid+'/latest');if(r&&r.id)latest=r}}catch{}
  psychLastResult=latest;
  d.innerHTML=`
    <div class="card intro-hero">
      <span class="tile tile--lg tile--pine mx-auto">${ic('brain',30)}</span>
      <h2 class="mt-3">Hey ${esc(userProfile?.nickname||'Explorer')}!</h2>
      <p class="intro-copy mt-2">Discover what makes you <span class="accent strong">you</span>. This assessment identifies your strengths, interests, and careers that match your unique personality — across <span class="strong" style="color:var(--sage)">all streams</span>.</p>
      <div class="intro-actions">
        ${state?`<button onclick="resumePsychometric(loadPsychState())" class="btn-primary">Resume Assessment (Q${state.qIndex+1} of ${state.questions.length})</button>`:''}
        <button onclick="startPsychometric(5)" class="btn-primary">${state?'Restart Quick Assessment':'Quick Assessment — 5 Questions'}</button>
        <button onclick="startPsychometric(25)" class="btn-ghost">Full Assessment — 25 Questions</button>
        ${latest?`<button onclick="renderPsychResult(psychLastResult)" class="btn-ghost">View My Last Result</button>`:''}
      </div>
    </div>
    <div class="grid-2">
      <div class="card p-3 center"><span class="tile tile--sm tile--outline mx-auto mb-1">${ic('chart',16)}</span><p class="fc-title">5 or 25 Questions</p><p class="fc-desc">Quick or full assessment</p></div>
      <div class="card p-3 center"><span class="tile tile--sm tile--outline mx-auto mb-1">${ic('target',16)}</span><p class="fc-title">All Streams</p><p class="fc-desc">Science-Comm-Arts</p></div>
      <div class="card p-3 center"><span class="tile tile--sm tile--outline mx-auto mb-1">${ic('brain',16)}</span><p class="fc-title">Deep Insight</p><p class="fc-desc">RIASEC+Traits</p></div>
      <div class="card p-3 center"><span class="tile tile--sm tile--outline mx-auto mb-1">${ic('trophy',16)}</span><p class="fc-title">+100 XP</p><p class="fc-desc">On completion</p></div>
    </div>`;
}

const psychPage=document.getElementById('page-psychometric-test');
new MutationObserver(()=>{
  if(!psychPage.classList.contains('active'))return;
  const state=loadPsychState();
  if(state&&psychQuestions.length===0){resumePsychometric(state);return}
  if(!psychQuestions.length&&!psychResult){showPsychIntro()}
}).observe(psychPage,{attributes:true,attributeFilter:['class']});

// ============ HOMEWORK HELP ============
async function askHomeworkHelp(){
  const text=document.getElementById('hwText').value.trim();if(!text)return;
  const d=document.getElementById('hwResult');d.innerHTML='<div class="spinner my-8"></div>';
  try{const sid=await ensureSession();const r=await api('/api/chat',{method:'POST',body:JSON.stringify({session_id:sid,message:text,mode:'inquiry'})});d.innerHTML=`<div class="card p-5 fade-up"><p class="text-sm dim">${esc(r.reply)}</p></div>`}
  catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}
async function quickExamQuestion(q){
  const d=document.getElementById('examPrepResult');d.innerHTML='<div class="spinner my-8"></div>';
  try{const sid=await ensureSession();const r=await api('/api/chat',{method:'POST',body:JSON.stringify({session_id:sid,message:q,mode:'inquiry'})});d.innerHTML=`<div class="card p-5 fade-up"><p class="text-sm dim">${esc(r.reply)}</p></div>`}
  catch(e){d.innerHTML='<p class="error-box">Error: '+esc(e.message)+'</p>'}
}

// ============ STUDY PLANS ============
function fmtWhen(s){return String(s||'').replace('T',' ').slice(0,16)}
function planCard(p){
  const sched=(p.daily_schedule||[]).map(b=>`<div class="card-sm p-3 row row-top"><div class="plan-block">${esc(b.block)}</div><div class="grow"><div class="text-sm strong">${esc(b.activity)}</div>${b.subject?`<div class="text-xs muted mt-1">${esc(b.subject)}</div>`:''}</div></div>`).join('');
  const weekly=(p.weekly_focus||[]).map(w=>`<div class="row row-top tight"><span class="tag tag--neutral shrink-0">${esc(w.day)}</span><span class="text-xs dim">${esc(w.focus)}</span></div>`).join('');
  const tips=(p.tips||[]).map(t=>`<li class="text-xs dim">${esc(t)}</li>`).join('');
  return `<div class="card p-5 stack fade-up">
    <div class="row row-top" style="justify-content:space-between">
      <div class="grow"><h3 class="text-lg">${esc(p.title||'Study Plan')}</h3>
      <p class="text-xs muted mt-1">${esc(p.goal||'')}${p.hours_per_day?' &middot; '+esc(p.hours_per_day)+' hrs/day':''}</p></div>
      ${p.id?tagWithIcon('calendar',fmtWhen(p.created_at),'pine'):''}
    </div>
    ${sched?`<div><p class="text-xs muted mb-1">Daily schedule</p><div class="stack-sm">${sched}</div></div>`:''}
    ${weekly?`<div><p class="text-xs muted mb-1">Weekly focus</p><div class="stack-sm">${weekly}</div></div>`:''}
    ${tips?`<div><p class="text-xs muted mb-1">Tips</p><ul class="note-list">${tips}</ul></div>`:''}
  </div>`;
}
async function generateStudyPlan(){
  const goalEl=document.getElementById('studyPlanGoal');
  const goal=goalEl.value.trim();
  const hours=parseInt(document.getElementById('studyPlanHours').value||'2',10);
  if(!goal)return toast('Describe your study goal first','error');
  const btn=document.getElementById('studyPlanBtn');const d=document.getElementById('studyPlanResult');
  btn.disabled=true;d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();
    const r=await api('/api/growth/study-plan',{method:'POST',body:JSON.stringify({session_id:sid,goal,hours_per_day:hours})});
    d.innerHTML=planCard(r);toast('+10 XP earned!');
    loadStudyPlans();
  }catch(e){d.innerHTML=`<p class="error-box">Error: ${esc(e.message)}</p>`}
  finally{btn.disabled=false;}
}
async function loadStudyPlans(){
  const d=document.getElementById('studyPlansContent');if(!d)return;
  if(!sessionId){d.innerHTML='<p class="text-xs muted">Log in to see your saved plans.</p>';return}
  d.innerHTML='<div class="spinner my-6"></div>';
  try{
    const plans=await api('/api/growth/study-plans/'+sessionId);
    d.innerHTML=plans.length?plans.map(planCard).join(''):'<p class="text-xs muted">No saved plans yet &mdash; build your first one above.</p>';
  }catch(e){d.innerHTML=`<p class="text-xs error-text">Could not load plans: ${esc(e.message)}</p>`}
}

// ============ KNOWLEDGE HUB ============
let resourceCache=null;
async function loadResources(){
  const d=document.getElementById('resourcesContent');if(!d)return;
  if(d.dataset.loaded==='1')return;
  d.innerHTML='<div class="spinner my-6"></div>';
  try{
    const list=await api('/api/growth/resources');
    resourceCache={};list.forEach(a=>resourceCache[a.id]=a);
    d.dataset.loaded='1';
    d.innerHTML=(list||[]).map(a=>`<button onclick="openResource('${a.id}')" class="card-sm p-3 feature-card row row-top">${iconBox(a.icon||'book','pine')}<div class="grow left"><div class="text-xs accent strong">${esc(a.category)}</div><div class="fc-title mt-1">${esc(a.title)}</div><p class="fc-desc">${esc(a.summary)}</p></div></button>`).join('');
  }catch(e){d.dataset.loaded='';d.innerHTML=`<p class="text-xs error-text">Could not load articles: ${esc(e.message)}</p>`}
}
async function openResource(id){
  const box=document.getElementById('resourceArticle');if(!box)return;
  box.innerHTML='<div class="spinner my-6"></div>';
  try{
    if(!resourceCache){const list=await api('/api/growth/resources');resourceCache={};list.forEach(a=>resourceCache[a.id]=a)}
    const a=resourceCache[id];
    if(!a)throw new Error('Article not found');
    box.innerHTML=`<div class="card p-5 stack fade-up">
      <div class="row row-top" style="justify-content:space-between">
        <div class="grow"><p class="text-xs accent strong">${esc(a.category)}</p><h3 class="mt-1">${esc(a.title)}</h3></div>
        <button onclick="document.getElementById('resourceArticle').innerHTML=''" class="btn-ghost shrink-0" style="width:auto;padding:7px 14px;font-size:12px">Close</button>
      </div>
      <div class="article-body">${(a.body||[]).map(p=>`<p>${esc(p)}</p>`).join('')}</div>
    </div>`;
    if(box.scrollIntoView)box.scrollIntoView({behavior:'smooth',block:'nearest'});
  }catch(e){box.innerHTML=`<p class="error-box">Error: ${esc(e.message)}</p>`}
}

// ============ PROFILE BUILDER ============
function profileBody(r,fresh){
  const comps=(r.competitions||[]).map(c=>`<div class="card-sm p-4"><div class="row tight">${iconBox('trophy','amber')}<h4 class="fc-title grow">${esc(c.name)}</h4></div><p class="text-xs dim mt-2">${esc(c.why)}</p>${c.when?`<p class="text-xs accent mt-1">When: ${esc(c.when)}</p>`:''}</div>`).join('');
  const exams=(r.entrance_exams||[]).map(c=>`<div class="card-sm p-4"><div class="row tight">${iconBox('target','sage')}<h4 class="fc-title grow">${esc(c.name)}</h4></div><p class="text-xs dim mt-2">${esc(c.purpose)}</p>${c.when_to_start?`<p class="text-xs accent mt-1">Start: ${esc(c.when_to_start)}</p>`:''}</div>`).join('');
  const unis=(r.university_goals||[]).map(c=>`<div class="card-sm p-4 row row-top tight">${iconBox('gradCap','pine')}<div class="grow"><h4 class="fc-title">${esc(c.path)}</h4><p class="text-xs dim mt-1">${esc(c.note)}</p></div></div>`).join('');
  const skills=(r.skill_bets||[]).map(s=>tagWithIcon('star',esc(s),'amber')).join('');
  return `<div class="card p-5 stack fade-up">
    <div class="row row-wrap tight">
      ${fresh?tagWithIcon('check','Fresh recommendations','sage'):''}
      ${r.used_psychometric?tagWithIcon('brain','Built with your psychometric result','neutral'):tagWithIcon('compass','Built from your interests & goals','pine')}
      ${r.id?tagWithIcon('calendar',fmtWhen(r.created_at),'neutral'):''}
    </div>
    ${comps?`<div><p class="text-xs muted mb-1">Competitions worth a look</p><div class="stack-sm">${comps}</div></div>`:''}
    ${exams?`<div><p class="text-xs muted mb-1">Entrance exams</p><div class="stack-sm">${exams}</div></div>`:''}
    ${unis?`<div><p class="text-xs muted mb-1">University & path goals</p><div class="stack-sm">${unis}</div></div>`:''}
    ${skills?`<div><p class="text-xs muted mb-1">Skills to bet on</p><div class="row row-wrap tight">${skills}</div></div>`:''}
    ${r.disclaimer?`<p class="disclaimer">${esc(r.disclaimer)}</p>`:''}
  </div>`;
}
async function initProfileBuilder(){
  const d=document.getElementById('profileContent');if(!d)return;
  if(!sessionId){d.innerHTML='<p class="text-xs muted">Log in to see saved recommendations.</p>';return}
  d.innerHTML='<div class="spinner my-6"></div>';
  try{
    const r=await api('/api/growth/profile/'+sessionId);
    d.innerHTML=(!r||!r.id)?'<p class="text-xs muted">No saved recommendations yet &mdash; add your interests and goals above.</p>':'<span class="label">Last saved recommendations</span>'+profileBody(r,false);
  }catch(e){d.innerHTML=`<p class="text-xs error-text">${esc(e.message)}</p>`}
}
async function buildProfile(){
  const interests=document.getElementById('profileInterests').value.split(',').map(s=>s.trim()).filter(Boolean);
  const goals=document.getElementById('profileGoals').value.split(',').map(s=>s.trim()).filter(Boolean);
  const useP=document.getElementById('profileUsePsych').checked;
  if(!interests.length&&!goals.length)return toast('Add at least one interest or goal','error');
  const btn=document.getElementById('profileBtn');const d=document.getElementById('profileResult');
  btn.disabled=true;d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();
    const r=await api('/api/growth/profile',{method:'POST',body:JSON.stringify({session_id:sid,interests,goals,use_psychometric:useP})});
    d.innerHTML=profileBody(r,true);toast('+15 XP earned!');
    initProfileBuilder();
  }catch(e){d.innerHTML=`<p class="error-box">Error: ${esc(e.message)}</p>`}
  finally{btn.disabled=false;}
}

// ============ WELLNESS ============
let wellnessData=null,breathTimer=null,breathRunning=false,breathStep=0,breathCycles=0,breathScale=0.72;
function renderBreathSteps(){
  const ex=wellnessData&&wellnessData.breathing_exercise;
  const stepsEl=document.getElementById('breathSteps');
  const noteEl=document.getElementById('breathNote');
  if(!stepsEl)return;
  if(ex){
    stepsEl.innerHTML=(ex.steps||[]).map(s=>`<div>${esc(s.phase)} &middot; ${esc(s.seconds)}s</div>`).join('');
    if(noteEl)noteEl.textContent=(ex.name||'')+(ex.note?' — '+ex.note:'');
  }else{
    stepsEl.innerHTML='';if(noteEl)noteEl.textContent='';
  }
}
function renderWellnessTips(){
  const d=document.getElementById('wellnessTips');if(!d)return;
  const tips=(wellnessData&&wellnessData.stress_tips)||[];
  d.innerHTML=tips.length?tips.map(t=>`<div class="card-sm p-3 row row-top tight"><span class="accent shrink-0 mt-1">${ic('check',14)}</span><span class="text-sm dim grow">${esc(t)}</span></div>`).join(''):'<p class="text-xs muted">Tips could not be loaded.</p>';
}
async function initWellness(){
  if(!wellnessData){
    try{wellnessData=await api('/api/growth/wellness')}catch(e){wellnessData=null}
  }
  renderBreathSteps();renderWellnessTips();
  if(!document.getElementById('affirmationText'))return;
  const at=document.getElementById('affirmationText');
  if(at.textContent.trim()==='Loading…'||!at.textContent.trim())refreshAffirmation();
}
function stopBreathing(label){
  breathRunning=false;
  if(breathTimer){clearTimeout(breathTimer);breathTimer=null}
  const btn=document.getElementById('breathBtn');if(btn)btn.textContent='Start';
  const ph=document.getElementById('breathPhase');if(ph)ph.textContent=label||'Paused';
}
function toggleBreathing(){breathRunning?stopBreathing('Paused — press Start to continue'):startBreathing()}
function startBreathing(){
  const ex=wellnessData&&wellnessData.breathing_exercise;
  if(!ex||!(ex.steps||[]).length){toast('Breathing guide is still loading, try again in a second','error');return}
  breathRunning=true;breathStep=0;breathCycles=0;
  const btn=document.getElementById('breathBtn');if(btn)btn.textContent='Stop';
  const c=document.getElementById('breathCycles');if(c)c.textContent='0 / '+(ex.cycles||6)+' cycles';
  runBreathStep();
}
function runBreathStep(){
  if(!breathRunning)return;
  const ex=wellnessData.breathing_exercise;const steps=ex.steps||[];
  if(!steps.length){stopBreathing();return}
  if(breathStep>=steps.length){
    breathStep=0;breathCycles++;
    const c=document.getElementById('breathCycles');if(c)c.textContent=breathCycles+' / '+(ex.cycles||6)+' cycles';
    if(breathCycles>=(ex.cycles||6)){
      const circle=document.getElementById('breathCircle');if(circle)circle.style.transform='scale(0.72)';
      stopBreathing('Round complete — nice work');
      toast('Breathing round complete');
      return;
    }
  }
  const s=steps[breathStep++];
  const ph=document.getElementById('breathPhase');if(ph)ph.textContent=s.phase;
  const name=String(s.phase||'').toLowerCase();
  if(name.indexOf('in')>-1)breathScale=1;else if(name.indexOf('out')>-1)breathScale=0.72;
  const circle=document.getElementById('breathCircle');
  if(circle){circle.style.transitionDuration=Math.max(1,Number(s.seconds)||4)+'s';circle.style.transform='scale('+breathScale+')'}
  breathTimer=setTimeout(runBreathStep,Math.max(1,Number(s.seconds)||4)*1000);
}
async function refreshAffirmation(){
  const t=document.getElementById('affirmationText');if(!t)return;
  t.textContent='…';
  try{
    const sid=await ensureSession();
    const r=await api('/api/growth/affirmations',{method:'POST',body:JSON.stringify({session_id:sid,focus:'confidence and steady effort'})});
    const list=(r&&r.affirmations)||[];
    const pick=list.length?list[Math.floor(Math.random()*list.length)]:'You are getting better every time you show up.';
    t.textContent=pick;
    const srcEl=document.getElementById('affirmationSource');
    if(srcEl)srcEl.textContent=r.source==='ai'?'written for you by the AI':'from our curated set';
  }catch(e){t.textContent='You are getting better every time you show up.';toast(e.message,'error')}
}

// ============ PARENT REPORTS ============
function parentReportBody(r){
  const s=r.stats||{};
  const chips=[
    tagWithIcon('trophy',(s.xp||0)+' XP','amber'),
    tagWithIcon('activity',(s.streak||0)+' day streak','neutral'),
    tagWithIcon('calendar',(s.days_active||0)+' active days','pine'),
    tagWithIcon('camera',(s.textbook_scans||0)+' textbook scans','neutral'),
    tagWithIcon('flag',(s.missions_completed||0)+' of '+(s.missions_generated||0)+' missions','sage'),
    tagWithIcon('chat',(s.chat_questions||0)+' tutor questions','pine'),
    tagWithIcon('award',((s.achievements||[]).length)+' badges','amber')
  ].join('');
  const topics=(s.topics_studied||[]).map(t=>tagWithIcon('book',esc(t),'neutral')).join('');
  const careers=s.career_assessment?tagWithIcon('brain',esc(s.career_assessment.type||'')+(s.career_assessment.confidence?' · '+esc(s.career_assessment.confidence)+'%':''),'neutral'):'';
  const srcLabel=r.source==='ai'?'Narrative written by the AI'
    :(r.source==='stored'?'Saved report':'Template summary (AI was unavailable, so the narrative is generated from the recorded numbers)');
  return `<div class="stack fade-up">
    <div class="row row-wrap tight">${chips}</div>
    ${topics?`<div><p class="text-xs muted mb-1">Topics studied</p><div class="row row-wrap tight">${topics}</div></div>`:''}
    ${careers?`<div><p class="text-xs muted mb-1">Career assessment</p><div class="row row-wrap tight">${careers}</div></div>`:''}
    <div class="card-sm p-4"><p class="text-sm dim">${esc(r.narrative||'')}</p></div>
    <p class="source-note">${esc(srcLabel)}${r.created_at?' &middot; '+esc(fmtWhen(r.created_at)):''}</p>
  </div>`;
}
async function generateParentReport(){
  const btn=document.getElementById('parentReportBtn');const d=document.getElementById('parentReportResult');
  if(!d)return;
  btn.disabled=true;d.innerHTML='<div class="spinner my-8"></div>';
  try{
    const sid=await ensureSession();
    const r=await api('/api/growth/parent-report/'+sid,{method:'POST'});
    d.innerHTML=parentReportBody(r);
    toast('Report generated');
    loadParentReport();
  }catch(e){d.innerHTML=`<p class="error-box">Error: ${esc(e.message)}</p>`}
  finally{btn.disabled=false;}
}
async function loadParentReport(){
  const d=document.getElementById('parentReportList');if(!d)return;
  if(!sessionId){d.innerHTML='<p class="text-xs muted">Log in to see saved reports.</p>';return}
  d.innerHTML='<div class="spinner my-4"></div>';
  try{
    const r=await api('/api/growth/parent-report/'+sessionId);
    d.innerHTML=(!r||!r.id)?'<p class="text-xs muted">No saved report yet &mdash; generate one above.</p>':parentReportBody(r);
  }catch(e){d.innerHTML=`<p class="text-xs error-text">${esc(e.message)}</p>`}
}

// ============ TEACHER DASHBOARD ============
async function loadTeacherDashboard(){
  const d=document.getElementById('teacherContent');if(!d)return;
  d.innerHTML='<div class="spinner my-6"></div>';
  try{
    const t=await api('/api/growth/teacher-overview');
    const kpis=[
      ['users',t.total_students,'Students','pine'],
      ['activity',t.active_last_7_days,'Active (7 days)','sage'],
      ['trophy',t.total_xp_earned,'Total XP','amber'],
      ['target',(t.missions_completed||0)+' / '+(t.missions_generated||0),'Missions done','brick'],
      ['camera',t.textbook_scans,'Textbook scans','ink'],
      ['brain',t.psychometric_completed,'Career tests','pine'],
      ['chat',t.chat_messages,'Tutor messages','sage'],
      ['book',t.class_chapter_summaries,'Summaries created','amber']
    ];
    const kpiHtml=kpis.map(k=>`<div class="card p-3"><div class="kpi">${iconBox(k[0],k[3])}<div class="grow"><div class="kpi-value">${esc(String(k[1]))}</div><div class="kpi-label">${esc(k[2])}</div></div></div></div>`).join('');
    const dist=(obj,variant)=>{
      const entries=Object.entries(obj||{});
      if(!entries.length)return '<p class="text-xs muted">No data yet.</p>';
      const max=Math.max(...entries.map(e=>e[1]),1);
      return entries.sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<div class="dist-row"><span class="dist-label">${esc(k)}</span><span class="dist-track"><span class="dist-fill${variant==='amber'?' dist-fill--amber':''}" style="width:${Math.round(v/max*100)}%"></span></span><span class="dist-count">${esc(String(v))}</span></div>`).join('');
    };
    const topics=(t.top_topics||[]).length?(t.top_topics||[]).map(x=>`<div class="row" style="justify-content:space-between"><span class="text-xs dim">${esc(x.topic)}</span>${tagWithIcon('camera',String(x.scans),'pine')}</div>`).join(''):'<p class="text-xs muted">No textbook scans recorded yet.</p>';
    d.innerHTML=`<div class="stack fade-up">
      <div class="grid-4-md">${kpiHtml}</div>
      <div class="grid-2-lg">
        <div class="card p-5"><h3 class="mb-3">Students per class</h3><div class="stack-sm">${dist(t.class_distribution,'pine')}</div></div>
        <div class="card p-5"><h3 class="mb-3">Curriculum split</h3><div class="stack-sm">${dist(t.curriculum_distribution,'amber')}</div></div>
      </div>
      <div class="card p-5"><h3 class="mb-3">Most scanned topics</h3><div class="stack-sm">${topics}</div></div>
      <p class="source-note">Average XP per student: <span class="accent strong">${esc(String(t.average_xp||0))}</span>. Snapshot generated ${esc(fmtWhen(t.generated_at))}.</p>
    </div>`;
  }catch(e){d.innerHTML=`<p class="error-box">Could not load the dashboard: ${esc(e.message)}</p>`}
}

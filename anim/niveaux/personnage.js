/* ======================================================================
   Bibliothèque commune des vidéos « 8 niveaux » : outils d'animation,
   décor de la chambre, personnage principal, visiteurs, bulles, cartons.
   Chaque vidéo définit render(t) et s'appuie sur ces fonctions.
   ====================================================================== */
const INK='#2B2D42', WALL='#F6EBD9', FLOOR='#E2C9A2', WOOD='#8D5B3C', SKIN='#F5C9A3', SKIN2='#C98B5A';
const V1COL='#2A9D8F', V2COL='#E9C46A';
const FONT=(typeof FONT_L!=='undefined')?FONT_L:"Poppins, 'DejaVu Sans', sans-serif";
const _fit=(s,size,w,maxW)=>(maxW&&typeof fitSize!=='undefined')?fitSize(s,size,w,maxW):size;

/* ---------- outils ---------- */
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2};
const ramp=(t,a,b)=>ease((t-a)/(b-a));
const lerp=(a,b,k)=>a+(b-a)*k;
const win=(t,a,b,f=0.2)=>clamp(Math.min((t-a)/f,(b-t)/f));
function interp(keys,t,f){ if(t<=keys[0][0])return keys[0][1];
  for(let i=0;i<keys.length-1;i++){const[t0,v0]=keys[i],[t1,v1]=keys[i+1];
    if(t<=t1){const k=f((t-t0)/(t1-t0));return Array.isArray(v0)?v0.map((v,j)=>lerp(v,v1[j],k)):lerp(v0,v1,k);}}
  return keys[keys.length-1][1];}
const kf=(k,t)=>interp(k,t,ease), lin=(k,t)=>interp(k,t,x=>clamp(x));
const label=(x,y,s,size=34,col=INK,w=600,maxW=0)=>`<text x="${x}" y="${y}" text-anchor="middle" font-family="${FONT}" font-weight="${w}" font-size="${_fit(s,size,w,maxW)}" fill="${col}">${s}</text>`;
function bubble(x,y,w,h,tx,ty,inner,scale=1){const cx=x+w/2,cy=y+h/2;
  return `<g transform="translate(${cx},${cy}) scale(${scale}) translate(${-cx},${-cy})">
   <path d="M${cx-22},${y+h-4} L${tx},${ty} L${cx+22},${y+h-4} Z" fill="#fff" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
   <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${Math.min(40,h/2)}" fill="#fff" stroke="${INK}" stroke-width="5"/>
   <rect x="${cx-19}" y="${y+h-8}" width="38" height="10" fill="#fff"/>${inner}</g>`;}
// bulle de parole : apparaît entre a et b, centrée sur cx, pointe vers (tx,ty)
function say(P,t,a,b,cx,y,w,tx,ty,text,size=34){const k=win(t,a,b,0.15);
  if(typeof textW!=='undefined'&&LANG!=='fr'){ w=Math.max(w,Math.min(980,textW(text,size,600)+56)); cx=Math.min(Math.max(cx,w/2+20),1060-w/2); }
  if(k>0) P.push(`<g opacity="${k}">${bubble(cx-w/2,y,w,76,tx,ty,label(cx,y+51,text,size),0.6+0.4*k)}</g>`);}

/* ---------- décor ---------- */
const SKIES={night:['#22305A','#22305A'],dusk:['#4B3A78','#E9A178'],day:['#8ECAE6','#BDE0FE'],dawn:['#F6BD60','#FFE8B0']};
function room(P,o={}){
  const sky=SKIES[o.sky||'day'];
  P.push(`<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky[0]}"/><stop offset="1" stop-color="${sky[1]}"/></linearGradient></defs>`);
  P.push(`<rect width="1080" height="770" fill="${WALL}"/><rect y="770" width="1080" height="310" fill="${FLOOR}"/>`);
  for(let i=0;i<6;i++) P.push(`<line x1="0" y1="${820+i*48}" x2="1080" y2="${820+i*48}" stroke="#D4B88E" stroke-width="4"/>`);
  P.push(`<rect y="752" width="1080" height="20" fill="#CFAE82"/>`);
  if(o.window!==false){
    const open=o.open||0, sunY=o.sunY==null?210:o.sunY;
    P.push(`<rect x="110" y="150" width="230" height="200" rx="10" fill="url(#sky)" stroke="${INK}" stroke-width="6"/>`);
    if(o.sky==='night'||o.sky==='dusk') P.push(`<circle cx="280" cy="${o.sky==='dusk'?300:205}" r="26" fill="#FFE8A3"/>`);
    else P.push(`<circle cx="275" cy="${sunY}" r="30" fill="#FFD166"/>`);
    if(o.bird!=null) P.push(`<path d="M${o.bird},230 q12,-12 24,0 q12,-12 24,0" fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>`);
    if(open<0.05) P.push(`<line x1="225" y1="150" x2="225" y2="350" stroke="#fff" stroke-width="10"/><line x1="110" y1="250" x2="340" y2="250" stroke="#fff" stroke-width="10"/>`);
    else { const w=115*(1-0.8*open);
      P.push(`<rect x="110" y="150" width="${w}" height="200" fill="none" stroke="#fff" stroke-width="10"/><rect x="${340-w}" y="150" width="${w}" height="200" fill="none" stroke="#fff" stroke-width="10"/>`); }
    P.push(`<rect x="110" y="150" width="230" height="200" rx="10" fill="none" stroke="${INK}" stroke-width="6"/>`);
  }
  if(o.frame!==false) P.push(`<g transform="rotate(${o.tilt||0},475,195)"><line x1="445" y1="230" x2="475" y2="195" stroke="${INK}" stroke-width="3"/><line x1="505" y1="230" x2="475" y2="195" stroke="${INK}" stroke-width="3"/>
    <rect x="420" y="230" width="110" height="86" rx="6" fill="#fff" stroke="${INK}" stroke-width="6"/><path d="M475,296 l-24,-24 a14,14 0 0 1 24,-14 a14,14 0 0 1 24,14 Z" fill="#E76F51"/></g>`);
}
function door(P,open){
  const dw=160*(1-0.85*open);
  P.push(`<rect x="610" y="400" width="160" height="360" fill="#FFE8B0" stroke="${INK}" stroke-width="6"/>
    <rect x="610" y="400" width="${dw}" height="360" fill="#C08552" stroke="${INK}" stroke-width="6"/>
    ${dw>40?`<circle cx="${610+dw-24}" cy="590" r="9" fill="#FFD166" stroke="${INK}" stroke-width="4"/>`:''}`);
}
function bed(P,blanket=true){
  P.push(`<rect x="60" y="560" width="38" height="215" rx="14" fill="${WOOD}" stroke="${INK}" stroke-width="6"/>
    <rect x="80" y="738" width="515" height="38" rx="10" fill="${WOOD}" stroke="${INK}" stroke-width="6"/>
    <rect x="92" y="700" width="490" height="46" rx="14" fill="#F1FAEE" stroke="${INK}" stroke-width="6"/>
    <ellipse cx="142" cy="694" rx="64" ry="25" fill="#fff" stroke="${INK}" stroke-width="6"/>`);
}
// le personnage dans son lit : s = 0 couché, 1 assis
function bedPerson(P,s,face,shirt='#E76F51'){
  const a=lerp(-80,-6,s);
  let f='';
  if(face==='closed') f=`<path d="M-26,-180 q9,8 18,0 M8,-180 q9,8 18,0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
  else f=`<circle cx="-17" cy="-180" r="7" fill="${INK}"/><circle cx="17" cy="-180" r="7" fill="${INK}"/>`+
    (face==='smile'?`<path d="M-14,-152 q14,12 28,0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`:`<path d="M-10,-150 h20" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`);
  P.push(`<g transform="translate(300,700) rotate(${a})"><rect x="-44" y="-132" width="88" height="150" rx="38" fill="${shirt}" stroke="${INK}" stroke-width="6"/>
    <circle cx="0" cy="-176" r="50" fill="${SKIN}" stroke="${INK}" stroke-width="6"/><path d="M-49,-185 A50,50 0 0 1 49,-185 Q0,-206 -49,-185Z" fill="#3D2B22"/>${f}</g>`);
  const L=lerp(186,292,s), T=lerp(626,664,s);
  P.push(`<path d="M${L},748 L${L},${T+22} Q${L},${T} ${L+30},${T} L520,${T+2} Q575,${T+4} 578,${T+40} L580,748 Z" fill="#457B9D" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M${L+20},${T+34} L565,${T+36}" stroke="#A8DADC" stroke-width="8" stroke-linecap="round"/>
    <rect x="572" y="650" width="34" height="126" rx="12" fill="${WOOD}" stroke="${INK}" stroke-width="6"/>`);
}

/* ---------- le personnage principal ---------- */
// tenues par niveau (accessoires des niveaux précédents possibles)
const OUTFITS={
  1:{shirt:'#E76F51',pants:'#457B9D'},
  2:{shirt:'#FFFFFF',pants:'#34495E',tie:'#E63946'},
  3:{shirt:'#7B6FB0',pants:'#4A4E69',tie:'#E63946',tieSmall:true,glasses:true},
  4:{shirt:'#A8DADC',pants:'#5C6B73',collar:true},
  5:{shirt:'#F28482',pants:'#2A9D8F',collar:true,stripes:'#FFD166'},
  6:{shirt:'#3D3474',pants:'#2B2D42',stars:true},
  7:{shirt:'#E88A47',pants:'#5C4033',collar:true,belt:'#2B2D42'},
  8:{shirt:'#FFF3D6',pants:'#E9E1D3',collar:true}
};
const HANDS={down:[[-46,-30],[46,-30]],up:[[-56,-268],[56,-268]],crossed:[[26,-74],[-26,-84]],hold:[[-28,-62],[28,-62]],
  desk:[[-46,-12],[46,-12]],reach:[[-46,-30],[86,-150]],cup:[[-46,-30],[44,-92]],
  juggle:[[-44,-64],[44,-64]],ground:[[-46,-30],[96,24]],wave:[[-46,-30],[62,-238]],knees:[[-58,-8],[58,-8]],
  stick:[[-46,-30],[64,-14]],give:[[-46,-30],[84,-78]],offer:[[-60,-72],[66,-80]]};
function arm(sx,sy,hx,hy,col){return `<line x1="${sx}" y1="${sy}" x2="${hx}" y2="${hy}" stroke="${INK}" stroke-width="30" stroke-linecap="round"/>
  <line x1="${sx}" y1="${sy}" x2="${hx}" y2="${hy}" stroke="${col}" stroke-width="19" stroke-linecap="round"/><circle cx="${hx}" cy="${hy}" r="15" fill="${SKIN}" stroke="${INK}" stroke-width="4"/>`;}
function face(mode,ex=0){
  const eyes=(r=7,dy=0)=>`<circle cx="${-16+ex}" cy="${-182+dy}" r="${r}" fill="${INK}"/><circle cx="${16+ex}" cy="${-182+dy}" r="${r}" fill="${INK}"/>`;
  switch(mode){
    case 'closed': return `<path d="M${-26+ex},-182 q9,8 18,0 M${8+ex},-182 q9,8 18,0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/><path d="M${-10+ex},-150 q10,7 20,0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
    case 'smile': return eyes()+`<path d="M${-14+ex},-154 q14,14 28,0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
    case 'calm': return eyes(6)+`<path d="M${-11+ex},-151 q11,7 22,0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
    case 'talk': return eyes()+`<ellipse cx="${ex}" cy="-150" rx="9" ry="7" fill="${INK}"/>`;
    case 'startled': return `<circle cx="${-16+ex}" cy="-182" r="10" fill="#fff" stroke="${INK}" stroke-width="4"/><circle cx="${16+ex}" cy="-182" r="10" fill="#fff" stroke="${INK}" stroke-width="4"/>`+eyes(4)+`<ellipse cx="${ex}" cy="-150" rx="9" ry="11" fill="${INK}"/>`;
    case 'up': return eyes(7,-8)+`<circle cx="${ex}" cy="-150" r="6" fill="${INK}"/>`;
    case 'proud': return eyes()+`<path d="M${-30+ex},-200 l22,4 M${8+ex},-196 l22,-4" stroke="${INK}" stroke-width="5" stroke-linecap="round"/><path d="M${-10+ex},-152 q10,6 20,-4" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
    case 'think': return eyes(7,-4)+`<path d="M${-6+ex},-150 h14" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
    default: return eyes()+`<path d="M${-12+ex},-150 h24" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
  }
}
// x : position, feet : hauteur des pieds ; o : options
function person(x,feet,o={}){
  const out=OUTFITS[o.level||3], ph=o.phase||0, run=o.walk||0, dir=o.dir||1;
  const hipY=feet-100, swing=Math.sin(ph)*(o.stride||26)*run, bob=-Math.abs(Math.sin(ph))*6*run+(o.bob||0);
  const leg=ang=>{const a=ang*Math.PI/180,fx=x+Math.sin(a)*100,fy=hipY+Math.cos(a)*100;
    return `<line x1="${x}" y1="${hipY}" x2="${fx}" y2="${fy}" stroke="${INK}" stroke-width="30" stroke-linecap="round"/><line x1="${x}" y1="${hipY}" x2="${fx}" y2="${fy}" stroke="${out.pants}" stroke-width="19" stroke-linecap="round"/><ellipse cx="${fx+8}" cy="${fy+2}" rx="20" ry="10" fill="${INK}"/>`;};
  const [hl,hr]=HANDS[o.arms||'down'];
  const ex=o.look||0;
  let acc='';
  if(out.tie) acc+=out.tieSmall?`<path d="M0,-128 l-7,10 7,26 7,-26z" fill="${out.tie}" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/><path d="M-30,-128 q30,22 60,0" fill="${out.shirt}" stroke="${INK}" stroke-width="4"/>`
                       :`<path d="M0,-128 l-9,14 9,58 9,-58z" fill="${out.tie}" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/>`;
  if(out.stripes) acc+=`<path d="M-42,-96 h84 M-44,-60 h88 M-42,-24 h84" stroke="${out.stripes}" stroke-width="9"/>`;
  if(out.stars) acc+=[[-20,-100],[18,-80],[-8,-50],[24,-30],[-26,-20]].map(([a,b])=>`<path d="M${a},${b-7} l2,5 5,2 -5,2 -2,5 -2,-5 -5,-2 5,-2z" fill="#FFE08A"/>`).join('');
  if(out.belt) acc+=`<rect x="-44" y="-34" width="88" height="14" fill="${out.belt}"/><rect x="-9" y="-36" width="18" height="18" rx="3" fill="#FFD166" stroke="${INK}" stroke-width="3"/>`;
  if(out.collar) acc+=`<path d="M-20,-130 l20,18 20,-18" fill="none" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
  const glasses=out.glasses?`<g fill="none" stroke="${INK}" stroke-width="4"><circle cx="${-16+ex}" cy="-182" r="14"/><circle cx="${16+ex}" cy="-182" r="14"/><path d="M${-2+ex},-184 h4"/></g>`:'';
  const crown=o.crown?`<g transform="translate(0,-232) scale(${o.crown})"><path d="M-38,10 l-6,-34 20,16 24,-30 24,30 20,-16 -6,34z" fill="#FFD166" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>${label(0,4,'JE SAIS',13,INK,800)}</g>`:'';
  const legs=o.legs===false?'':(o.lotus?`<ellipse cx="${x}" cy="${hipY+6}" rx="78" ry="24" fill="${out.pants}" stroke="${INK}" stroke-width="6"/>`:leg(-swing)+leg(swing));
  const shadow=o.shadow===false?'':`<ellipse cx="${x}" cy="${feet+12}" rx="62" ry="12" fill="#000" opacity="${o.shadowOp==null?.12:o.shadowOp}"/>`;
  return `<g opacity="${o.op==null?1:o.op}" transform="translate(${x},0) scale(${dir},1) translate(${-x},0)">${shadow}${legs}
    <g transform="translate(${x},${hipY+bob}) rotate(${o.lean||0})">
      <rect x="-44" y="-132" width="88" height="140" rx="36" fill="${out.shirt}" stroke="${INK}" stroke-width="6"/>${acc}
      <g transform="rotate(${o.tilt||0},0,-150)"><circle cx="0" cy="-176" r="50" fill="${SKIN}" stroke="${INK}" stroke-width="6"/>
      <path d="M-49,-185 A50,50 0 0 1 49,-185 Q0,-206 -49,-185Z" fill="#3D2B22"/>${face(o.face,ex)}${glasses}${crown}</g>
      ${o.behind||''}${arm(-30,-110,hl[0],hl[1],out.shirt)}${arm(30,-110,hr[0],hr[1],out.shirt)}${o.front||''}
    </g></g>`;
}

/* ---------- visiteurs ---------- */
function visitor(x,feet,body,skin,hairType,look,mood,op,prop='',shrug=0,bob=0,sit=0){
  const sd=80*sit, hy=feet-235+bob+sd;
  const hair=hairType===1
    ? `<circle cx="${x-26}" cy="${hy-32}" r="18" fill="#6B4226"/><circle cx="${x}" cy="${hy-42}" r="20" fill="#6B4226"/><circle cx="${x+26}" cy="${hy-32}" r="18" fill="#6B4226"/>`
    : `<circle cx="${x+8}" cy="${hy-50}" r="20" fill="#222"/><path d="M${x-44},${hy-6} A44,44 0 0 1 ${x+44},${hy-6} Q${x},${hy-30} ${x-44},${hy-6}Z" fill="#222"/>`;
  const mouth = mood==='talk' ? `<ellipse cx="${x+look}" cy="${hy+22}" rx="8" ry="6" fill="${INK}"/>`
    : mood==='worried' ? `<path d="M${x+look-12},${hy+24} q12,-8 24,0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`
    : `<path d="M${x+look-12},${hy+18} Q${x+look},${hy+28} ${x+look+12},${hy+18}" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
  const ay=-60*shrug;
  return `<g opacity="${op}">
   <ellipse cx="${x}" cy="${feet+6}" rx="58" ry="12" fill="#000" opacity=".12"/>
   ${sit?`<ellipse cx="${x}" cy="${feet-12}" rx="${60+30*sit}" ry="22" fill="${body}" stroke="${INK}" stroke-width="5"/>`:''}
   <ellipse cx="${x-50}" cy="${feet-110+ay+sd}" rx="14" ry="38" fill="${body}" stroke="${INK}" stroke-width="5" transform="rotate(${-40*shrug},${x-50},${feet-110+ay+sd})"/>
   <ellipse cx="${x+50}" cy="${feet-110+ay+sd}" rx="14" ry="38" fill="${body}" stroke="${INK}" stroke-width="5" transform="rotate(${40*shrug},${x+50},${feet-110+ay+sd})"/>
   <rect x="${x-46}" y="${feet-190+sd}" width="92" height="${190-sd}" rx="42" fill="${body}" stroke="${INK}" stroke-width="5"/>${prop}
   <circle cx="${x}" cy="${hy}" r="44" fill="${skin}" stroke="${INK}" stroke-width="5"/>${hair}
   <circle cx="${x+look-15}" cy="${hy-2}" r="6" fill="${INK}"/><circle cx="${x+look+15}" cy="${hy-2}" r="6" fill="${INK}"/>${mouth}</g>`;
}

/* ---------- objets ---------- */
const BOOKCOLS=['#E76F51','#2A9D8F','#E9C46A','#457B9D','#8E7DBE','#F4A261','#52B788','#C2505A'];
function book(x,y,w,h,col,ang=0,txt=''){
  return `<g transform="translate(${x},${y}) rotate(${ang})"><rect x="${-w/2}" y="${-h/2}" width="${w}" height="${h}" rx="3" fill="${col}" stroke="${INK}" stroke-width="4"/>
    <rect x="${w/2-8}" y="${-h/2+4}" width="4" height="${h-8}" fill="#fff" opacity=".6"/>${txt?label(-4,5,txt,13,'#fff',700,w-22):''}</g>`;
}
const cup=(x,y)=>`<g transform="translate(${x},${y})"><path d="M-14,-18 h28 l-3,26 h-22z" fill="#fff" stroke="${INK}" stroke-width="4"/><path d="M14,-12 q10,0 8,10 q-2,6 -9,6" fill="none" stroke="${INK}" stroke-width="4"/><path d="M-4,-26 q4,-6 0,-12 M6,-26 q4,-6 0,-12" stroke="#ADB5BD" stroke-width="3" fill="none" stroke-linecap="round"/></g>`;
const box=(x,y)=>`<g transform="translate(${x},${y})"><rect x="-44" y="-40" width="88" height="66" rx="4" fill="#D4A373" stroke="${INK}" stroke-width="4"/><path d="M-44,-40 l20,-14 h48 l20,14" fill="#E9C46A" stroke="${INK}" stroke-width="4"/><path d="M-14,-40 v20 h28 v-20" fill="none" stroke="#8D5B3C" stroke-width="4"/></g>`;
const papers=(x,y)=>`<g transform="translate(${x},${y})"><rect x="-30" y="-36" width="56" height="70" rx="4" fill="#fff" stroke="${INK}" stroke-width="4"/><rect x="-24" y="-44" width="56" height="70" rx="4" fill="#fff" stroke="${INK}" stroke-width="4"/><path d="M-14,-28 h34 M-14,-16 h34 M-14,-4 h24" stroke="#ADB5BD" stroke-width="4" stroke-linecap="round"/></g>`;

/* ---------- la steppe ---------- */
function hex2(c){return [1,3,5].map(i=>parseInt(c.slice(i,i+2),16));}
function lerpCol(a,b,k){const A=hex2(a),B=hex2(b);return '#'+A.map((v,i)=>Math.round(lerp(v,B[i],clamp(k))).toString(16).padStart(2,'0')).join('');}
const STEPPE={day:{top:'#7EC8E3',bot:'#D8F1F7',far:'#B8C9D9',mid:'#9DBF7A',ground:'#B5CF6B',tuft:'#7FA04A'},
  dusk:{top:'#3D3474',bot:'#F4A88A',far:'#8E7DBE',mid:'#6A6E8E',ground:'#7C8C5A',tuft:'#55663C'},
  morning:{top:'#8FCFE6',bot:'#FFE9C7',far:'#B7C4D8',mid:'#A6C47F',ground:'#BBD37A',tuft:'#7FA04A'},
  dawn:{top:'#4E4483',bot:'#FFB98A',far:'#9C83B5',mid:'#7F8676',ground:'#8E9A62',tuft:'#636F40'},
  night:{top:'#0E1430',bot:'#2B2F5C',far:'#3B3F6B',mid:'#2E3550',ground:'#2F3E46',tuft:'#1F2A30'}};
// k = mélange entre deux ambiances (a vers b)
function steppe(P,o={}){
  const A=STEPPE[o.a||'day'], B=STEPPE[o.b||o.a||'day'], k=o.k||0, c=key=>lerpCol(A[key],B[key],k);
  P.push(`<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c('top')}"/><stop offset="1" stop-color="${c('bot')}"/></linearGradient></defs>
    <rect width="1080" height="1080" fill="url(#sk)"/>`);
  if(o.stars) for(let i=0;i<24;i++){ const v=clamp(o.stars*24-i); if(v<=0) continue;
    const sx=(i*397)%1040+20, sy=(i*211)%420+30; P.push(`<circle cx="${sx}" cy="${sy}" r="${2+(i%3)}" fill="#FFF6D8" opacity="${v*(0.7+0.3*Math.sin((o.t||0)*3+i))}"/>`); }
  if(o.sun) P.push(`<circle cx="${o.sun[0]}" cy="${o.sun[1]}" r="${o.sun[2]}" fill="${o.sun[3]}" opacity=".95"/>`);
  P.push(`<path d="M0,640 L120,560 L230,610 L360,520 L500,600 L640,540 L780,610 L900,550 L1080,620 V700 H0Z" fill="${c('far')}"/>
    <path d="M0,690 Q200,620 420,680 T820,660 T1080,670 V760 H0Z" fill="${c('mid')}"/>
    <rect y="720" width="1080" height="360" fill="${c('ground')}"/>`);
  const sway=o.sway==null?1:o.sway, t=o.t||0;
  for(let i=0;i<34;i++){ const gx=(i*167)%1080, gy=760+((i*89)%300), sc=0.6+((i*37)%50)/100;
    const w=Math.sin(t*2.2+i)*10*sway*sc;
    P.push(`<path d="M${gx-10*sc},${gy} q${4*sc+w/2},${-26*sc} ${8*sc+w},${-40*sc} M${gx},${gy} q${w/2},${-30*sc} ${w},${-52*sc} M${gx+10*sc},${gy} q${-4*sc+w/2},${-24*sc} ${-6*sc+w},${-36*sc}" stroke="${c('tuft')}" stroke-width="${5*sc}" fill="none" stroke-linecap="round"/>`); }
}
function yurt(x,y,s=1,col='#F1FAEE'){
  return `<g transform="translate(${x},${y}) scale(${s})"><path d="M-90,0 v-60 q90,-70 180,0 v60z" fill="${col}" stroke="${INK}" stroke-width="5"/>
    <path d="M-90,-60 q90,-70 180,0" fill="#E76F51" stroke="${INK}" stroke-width="5"/><path d="M-60,-30 h120" stroke="#E76F51" stroke-width="8"/>
    <rect x="-18" y="-52" width="36" height="52" rx="4" fill="#C08552" stroke="${INK}" stroke-width="5"/></g>`;
}
function horse(x,ground,ph,run=1,col='#8D5B3C'){
  const by=ground-150, sw=a=>Math.sin(ph+a)*22*run;
  const leg=(lx,a)=>{const ang=sw(a)*Math.PI/180, fx=lx+Math.sin(ang)*110, fy=by+30+Math.cos(ang)*110;
    return `<line x1="${lx}" y1="${by+20}" x2="${fx}" y2="${fy}" stroke="${INK}" stroke-width="22" stroke-linecap="round"/><line x1="${lx}" y1="${by+20}" x2="${fx}" y2="${fy}" stroke="${col}" stroke-width="13" stroke-linecap="round"/>`;};
  const bob=-Math.abs(Math.sin(ph))*8*run;
  return `<g transform="translate(0,${bob})"><ellipse cx="${x}" cy="${ground+8}" rx="120" ry="14" fill="#000" opacity=".12"/>
    ${leg(x-62,Math.PI)}${leg(x+58,0)}
    <path d="M${x-96},${by-8} q-40,10 -36,60" stroke="${INK}" stroke-width="14" fill="none" stroke-linecap="round"/>
    <ellipse cx="${x}" cy="${by}" rx="104" ry="46" fill="${col}" stroke="${INK}" stroke-width="6"/>
    <path d="M${x+70},${by-20} L${x+112},${by-104} L${x+150},${by-92} L${x+108},${by}" fill="${col}" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <ellipse cx="${x+142}" cy="${by-92}" rx="44" ry="24" fill="${col}" stroke="${INK}" stroke-width="6" transform="rotate(28,${x+142},${by-92})"/>
    <path d="M${x+100},${by-108} q-16,30 -10,70" stroke="#3D2B22" stroke-width="12" fill="none" stroke-linecap="round"/>
    <circle cx="${x+148}" cy="${by-100}" r="5" fill="${INK}"/><path d="M${x+118},${by-122} l6,-18 8,16" fill="${col}" stroke="${INK}" stroke-width="4"/>
    ${leg(x-40,0)}${leg(x+78,Math.PI)}
    <path d="M${x-40},${by-46} q40,-8 80,0 v20 q-40,8 -80,0z" fill="#E63946" stroke="${INK}" stroke-width="4"/></g>`;
}
function flower(x,y,k,col='#FF8FA3'){
  if(k<=0) return '';
  const h=70*clamp(k*1.6), o=clamp((k-0.5)*2);
  return `<g><path d="M${x},${y} q-6,${-h/2} 0,${-h}" stroke="#52B788" stroke-width="6" fill="none" stroke-linecap="round"/>
    <path d="M${x},${y-h*0.4} q16,-10 20,-24 q-18,2 -20,24" fill="#52B788"/>
    <g transform="translate(${x},${y-h}) scale(${o})">${[0,72,144,216,288].map(a=>`<ellipse cx="0" cy="-14" rx="9" ry="15" fill="${col}" stroke="${INK}" stroke-width="3" transform="rotate(${a})"/>`).join('')}
    <circle r="8" fill="#FFD166" stroke="${INK}" stroke-width="3"/></g></g>`;
}

// un dessin réduit autour de ses pieds
const scaled=(svg,x,feet,s)=>`<g transform="translate(${x},${feet}) scale(${s}) translate(${-x},${-feet})">${svg}</g>`;
// enfant : o = {skin, hair, dir, face, tip:[x,y] (bâton tenu), arm:'up'|'down', op}
function kid(x,feet,col,ph=0,run=0,o={}){
  const sw=Math.sin(ph)*26*run, hip=feet-52, bob=-Math.abs(Math.sin(ph))*5*run, dir=o.dir||1;
  const leg=a=>{const r=a*Math.PI/180,fx=x+Math.sin(r)*50,fy=hip+Math.cos(r)*50;
    return `<line x1="${x}" y1="${hip}" x2="${fx}" y2="${fy}" stroke="${INK}" stroke-width="17" stroke-linecap="round"/><line x1="${x}" y1="${hip}" x2="${fx}" y2="${fy}" stroke="#3D405B" stroke-width="9" stroke-linecap="round"/>`;};
  const hy=hip-90+bob, skin=o.skin||SKIN;
  const hand=o.tip?[x+32*dir,hip-14+bob]:(o.arm==='up'?[x+30*dir,hy-20]:[x+30*dir,hip+4+bob]);
  const stick=o.tip?`<line x1="${hand[0]}" y1="${hand[1]-18}" x2="${o.tip[0]}" y2="${o.tip[1]}" stroke="#8D5B3C" stroke-width="7" stroke-linecap="round"/>`:'';
  const armL=`<line x1="${x-18*dir}" y1="${hip-44+bob}" x2="${x-30*dir}" y2="${hip+2+bob+sw/4}" stroke="${INK}" stroke-width="15" stroke-linecap="round"/><line x1="${x-18*dir}" y1="${hip-44+bob}" x2="${x-30*dir}" y2="${hip+2+bob+sw/4}" stroke="${col}" stroke-width="8" stroke-linecap="round"/>`;
  const armR=`<line x1="${x+18*dir}" y1="${hip-44+bob}" x2="${hand[0]}" y2="${hand[1]}" stroke="${INK}" stroke-width="15" stroke-linecap="round"/><line x1="${x+18*dir}" y1="${hip-44+bob}" x2="${hand[0]}" y2="${hand[1]}" stroke="${col}" stroke-width="8" stroke-linecap="round"/><circle cx="${hand[0]}" cy="${hand[1]}" r="8" fill="${skin}" stroke="${INK}" stroke-width="3"/>`;
  const hair=o.hair===2?`<path d="M${x-27},${hy-4} A27,27 0 0 1 ${x+27},${hy-4} Q${x},${hy-16} ${x-27},${hy-4}Z" fill="#222"/><circle cx="${x-24*dir}" cy="${hy-4}" r="9" fill="#222"/>`
    :`<path d="M${x-27},${hy-6} A27,27 0 0 1 ${x+27},${hy-6} Q${x},${hy-20} ${x-27},${hy-6}Z" fill="#6B4226"/>`;
  return `<g opacity="${o.op==null?1:o.op}"><ellipse cx="${x}" cy="${feet+5}" rx="30" ry="7" fill="#000" opacity=".12"/>${leg(-sw)}${leg(sw)}${armL}
    <rect x="${x-24}" y="${hip-58+bob}" width="48" height="64" rx="20" fill="${col}" stroke="${INK}" stroke-width="4"/>
    <circle cx="${x}" cy="${hy}" r="28" fill="${skin}" stroke="${INK}" stroke-width="4"/>${hair}
    <circle cx="${x-9+4*dir}" cy="${hy+2}" r="4" fill="${INK}"/><circle cx="${x+9+4*dir}" cy="${hy+2}" r="4" fill="${INK}"/>
    <path d="M${x-7+4*dir},${hy+12} q7,7 14,0" fill="none" stroke="${INK}" stroke-width="3.5" stroke-linecap="round"/>${stick}${armR}</g>`;
}
const bush=(x,y,k,col='#6A994E')=>k<=0?'':`<g transform="translate(${x},${y}) scale(${clamp(k)})"><rect x="-5" y="-26" width="10" height="26" fill="#8D5B3C" stroke="${INK}" stroke-width="3"/><circle cy="-44" r="26" fill="${col}" stroke="${INK}" stroke-width="4"/></g>`;

/* ---------- habillage ---------- */
function camera(P,keys,t,shakeX=0){
  let [z,cx,cy]=kf(keys,t);
  cx=clamp(cx,540/z,1080-540/z); cy=clamp(cy,540/z,1080-540/z);
  return `<g transform="translate(${540+shakeX},540) scale(${z}) translate(${-cx},${-cy})">${P.join('')}</g>`;
}
function overlay(t,title,pillW,end0,card,endTitle,endSub,subCol='#FFD166',titleCol=WALL){
  if(typeof textW!=='undefined') pillW=Math.max(pillW,textW(title,44,700)+64);
  const U=[];
  U.push(`<g opacity="${clamp(t/0.6)*(1-ramp(t,end0-0.1,end0+0.3))}"><rect x="48" y="44" width="${pillW}" height="86" rx="43" fill="${INK}"/>${label(48+pillW/2,103,title,44,WALL,700,984)}</g>`);
  const k=ramp(t,end0,end0+0.8);
  if(k>0) U.push(`<rect width="1080" height="1080" fill="${card}" opacity="${0.86*k}"/><g opacity="${k}">${label(540,515,endTitle,76,titleCol,800,1000)}${label(540,590,endSub,40,subCol,500,1000)}</g>`);
  U.push(`<rect width="1080" height="1080" fill="#000" opacity="${1-clamp(t/0.4)}"/>`);
  return U.join('');
}
function boot(render){
  if(location.search.includes('capture')){ document.body.classList.add('capture'); render(0); }
  else { const t0=performance.now(); const loop=n=>{render(((n-t0)/1000)%window.DURATION);requestAnimationFrame(loop);}; requestAnimationFrame(loop); }
}

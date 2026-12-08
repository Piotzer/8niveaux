/* ======================================================================
   NIVEAU 1 — Dormeur. Animation de 30 s dessinée en code, multilingue.
   N1.render(svg, t, lang) dessine l'image exacte de l'instant t (secondes)
   avec les textes de la langue choisie. Les horaires (bloc SCÉNARIO) sont
   aussi la feuille de minutage que suivent tous les styles musicaux.
   ====================================================================== */
(function(){
const DURATION = 30;

/* ---------- TEXTES (un bloc par langue) ---------- */
const TEXTS = {
  fr: { title:'Niveau 1 — Dormeur', grumble1:'Pff…', grumble2:'N’importe quoi !', grumble3:'Qu’on me laisse tranquille !',
        v1:'J’ai fait un gâteau !', v2:'Il fait beau, on sort ?', endTitle:'Niveau 1 — Dormeur', endSub:'Demain, même programme.' },
  ru: { title:'Уровень 1 — Спящий', grumble1:'Пфф…', grumble2:'Ерунда какая!', grumble3:'Оставьте меня в покое!',
        v1:'Я испёк торт!', v2:'Солнышко! Пойдём гулять?', endTitle:'Уровень 1 — Спящий', endSub:'Завтра — всё то же самое.' },
  en: { title:'Level 1 — Sleeper', grumble1:'Pff…', grumble2:'What nonsense!', grumble3:'Just leave me alone!',
        v1:'I baked a cake!', v2:'It’s sunny, shall we go out?', endTitle:'Level 1 — Sleeper', endSub:'Same again tomorrow.' }
};
const FONTS = { fr:"Poppins, 'Fira Sans', 'DejaVu Sans', sans-serif", en:"Poppins, 'Fira Sans', 'DejaVu Sans', sans-serif",
                ru:"'Fira Sans', 'DejaVu Sans', sans-serif" };

/* ---------- COULEURS ---------- */
const INK='#2B2D42', WALL='#F6EBD9', FLOOR='#E2C9A2', WOOD='#8D5B3C';
const SKIN='#F5C9A3', SKIN2='#C98B5A', SHIRT='#E76F51', BLANKET='#457B9D';
const V1COL='#2A9D8F', V2COL='#E9C46A', NIGHT='#1C2340';
let FONT = FONTS.fr, TXT = TEXTS.fr;

/* ---------- MESURE DES TEXTES (les bulles s'adaptent à la langue) ---------- */
let meter = null; const cache = {};
function measure(s, size, w){
  const k = FONT + '|' + s + '|' + size + '|' + w;
  if (cache[k] != null) return cache[k];
  if (!meter) {
    const NS = 'http://www.w3.org/2000/svg';
    const sv = document.createElementNS(NS, 'svg'); sv.setAttribute('width', '0'); sv.setAttribute('height', '0');
    sv.style.position = 'absolute'; sv.style.left = '-9999px';
    meter = document.createElementNS(NS, 'text'); sv.appendChild(meter); document.body.appendChild(sv);
  }
  meter.setAttribute('font-family', FONT); meter.setAttribute('font-size', size); meter.setAttribute('font-weight', w);
  meter.textContent = s;
  let v = 0; try { v = meter.getComputedTextLength(); } catch (e) {}
  if (!v) v = s.length * size * 0.56;
  return (cache[k] = v);
}
if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', () => { for (const k in cache) delete cache[k]; });
const esc = s => String(s).replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));

/* ---------- OUTILS D'ANIMATION ---------- */
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2};
const ramp=(t,a,b)=>ease((t-a)/(b-a));
const lerp=(a,b,k)=>a+(b-a)*k;
const win=(t,a,b,f=0.2)=>clamp(Math.min((t-a)/f,(b-t)/f));
function kf(keys,t){
  if(t<=keys[0][0]) return keys[0][1];
  for(let i=0;i<keys.length-1;i++){
    const [t0,v0]=keys[i],[t1,v1]=keys[i+1];
    if(t<=t1){const k=ease((t-t0)/(t1-t0));
      return Array.isArray(v0)?v0.map((v,j)=>lerp(v,v1[j],k)):lerp(v0,v1,k);}
  }
  return keys[keys.length-1][1];
}

/* ---------- SCÉNARIO (horaires en secondes) = feuille de minutage ---------- */
const CUES = { sleep:[0,3], tvOn:4.8, grumble1:6.0, grumble2:7.8, visit1:9.3, rant1:[12.0,13.7], visit2:15.8,
               rant2:[18.6,20.7], slam:21.5, grumble3:22.1, tvOff:24.0, backToSleep:25.0, endCard:27.8 };
const SIT   = t => ramp(t,3.0,3.8) - ramp(t,24.3,25.1);
const TV_ON = t => t>=4.8 && t<24.0;
const DOOR  = t => ramp(t,9.3,9.6)-ramp(t,15.0,15.3)+ramp(t,15.8,16.1)-ramp(t,21.5,21.62);
const RANT1 = t => win(t,12.0,13.7,0.15);
const RANT2 = t => win(t,18.6,20.7,0.15);
const SLEEP = t => 1-ramp(t,2.7,3.0)+ramp(t,25.0,25.4);
const V1X=[[9.5,690],[10.3,525],[12.1,525],[12.3,560],[13.8,560],[14.7,690]];
const V2X=[[15.9,690],[16.7,525],[18.7,525],[18.9,565],[20.6,565],[21.3,690]];
const REST=[372,668], REM=[455,566], FIST=[372,415];
const ARM=[[0,REST],[4.4,REST],[4.7,REM],[4.95,REM],[5.15,REST],[12.0,REST],[12.2,FIST],[13.6,FIST],
  [13.8,REST],[18.5,REST],[18.7,FIST],[20.6,FIST],[20.8,REST],[23.5,REST],[23.8,REM],[24.1,REM],[24.3,REST]];
const CAM=[[0,[1,540,540]],[3,[1,540,540]],[5,[1.1,560,560]],[9.3,[1.1,560,560]],[9.8,[1,540,540]],
  [12.0,[1,540,540]],[12.25,[1.25,360,520]],[13.6,[1.25,360,520]],[14.0,[1,540,540]],
  [18.6,[1,540,540]],[18.85,[1.32,370,480]],[20.6,[1.32,370,480]],[21.0,[1,540,540]],
  [22.0,[1.08,420,560]],[25.0,[1.15,300,620]],[30,[1.15,300,620]]];

/* ---------- PETITS DESSINS ---------- */
function bubble(x,y,w,h,tx,ty,inner,scale=1){
  const cx=x+w/2, cy=y+h/2;
  return `<g transform="translate(${cx},${cy}) scale(${scale}) translate(${-cx},${-cy})">
   <path d="M${cx-22},${y+h-4} L${tx},${ty} L${cx+22},${y+h-4} Z" fill="#fff" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
   <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${Math.min(40,h/2)}" fill="#fff" stroke="${INK}" stroke-width="5"/>
   <rect x="${cx-19}" y="${y+h-8}" width="38" height="10" fill="#fff"/>${inner}</g>`;
}
const label=(x,y,s,size=34,col=INK,w=600)=>`<text x="${x}" y="${y}" text-anchor="middle" font-family="${FONT}" font-weight="${w}" font-size="${size}" fill="${col}">${esc(s)}</text>`;
const cloud=(x,y,k=1)=>`<g transform="translate(${x},${y}) scale(${k})">
  <polygon points="-6,8 14,8 2,30 18,30 -14,62 -4,36 -18,36" fill="#FFD166" stroke="${INK}" stroke-width="3"/>
  <circle cx="-22" cy="0" r="20" fill="#ADB5BD" stroke="${INK}" stroke-width="4"/><circle cx="4" cy="-12" r="26" fill="#ADB5BD" stroke="${INK}" stroke-width="4"/>
  <circle cx="28" cy="2" r="18" fill="#ADB5BD" stroke="${INK}" stroke-width="4"/>
  <rect x="-38" y="-2" width="80" height="20" rx="10" fill="#ADB5BD"/></g>`;
const globe=(x,y,r,rot)=>`<g transform="translate(${x},${y}) rotate(${rot}) scale(${r/58})">
  <circle r="58" fill="#48CAE4" stroke="${INK}" stroke-width="5"/>
  <path d="M-30,-30 q20,-15 34,0 q6,18 -10,22 q-18,4 -24,-22Z M10,12 q20,-6 26,10 q-4,22 -22,18 q-10,-12 -4,-28Z M-40,8 q10,4 6,18 q-10,2 -6,-18Z" fill="#52B788" stroke="${INK}" stroke-width="3"/></g>`;
const sun=(x,y,k=1,t=0)=>`<g transform="translate(${x},${y}) scale(${k}) rotate(${t*40})">
  ${[0,45,90,135,180,225,270,315].map(a=>`<line x1="0" y1="-26" x2="0" y2="-38" transform="rotate(${a})" stroke="#F4A261" stroke-width="6" stroke-linecap="round"/>`).join('')}
  <circle r="20" fill="#FFD166" stroke="${INK}" stroke-width="4"/></g>`;
const cake=(x,y)=>`<g transform="translate(${x},${y})">
  <rect x="-30" y="-24" width="60" height="30" rx="6" fill="#F4A6C1" stroke="${INK}" stroke-width="4"/>
  <path d="M-30,-14 q8,8 15,0 q8,8 15,0 q8,8 15,0 q8,8 15,0 L30,-20 L-30,-20Z" fill="#fff"/>
  <rect x="-3" y="-44" width="6" height="20" fill="#BDE0FE" stroke="${INK}" stroke-width="2"/>
  <path d="M0,-58 q7,8 0,13 q-7,-5 0,-13Z" fill="#FFB703"/></g>`;
const anger=(x,y,k)=>`<g transform="translate(${x},${y}) scale(${k})" stroke="#E63946" stroke-width="7" fill="none" stroke-linecap="round">
  <path d="M-18,-6 q12,0 12,-12 M6,-18 q0,12 12,12 M18,6 q-12,0 -12,12 M-6,18 q0,-12 -12,-12"/></g>`;

function tvScreen(t,on){
  if(!on) return `<rect x="840" y="575" width="160" height="110" rx="8" fill="#14161F"/>
    <path d="M852,585 L880,585" stroke="#3A3F55" stroke-width="6" stroke-linecap="round"/>`;
  const k=Math.floor(t/1.5)%4, cols=['#BDE0FE','#FFE5EC','#E9F5DB','#FFF3C4'];
  let c=`<rect x="840" y="575" width="160" height="110" rx="8" fill="${cols[k]}"/>`;
  if(k===0) c+=cloud(920,615,0.7);
  if(k===1) c+=`<polyline points="858,600 890,620 915,612 950,650 978,668" fill="none" stroke="#D62828" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>
     <polygon points="978,668 958,668 976,650" fill="#D62828"/>`;
  if(k===2) c+=label(920,660,'€',84,'#2A9D8F',800);
  if(k===3) c+=globe(920,630,38,t*50);
  c+=`<rect x="852" y="672" width="${60+20*Math.sin(t*9)}" height="7" rx="3" fill="${INK}" opacity=".35"/>`;
  return c;
}

function visitor(x,feet,body,skin,hairType,look,mood,lean,op,prop=''){
  const hy=feet-235;
  const hair = hairType===1
    ? `<circle cx="${x-26}" cy="${hy-32}" r="18" fill="#6B4226"/><circle cx="${x}" cy="${hy-42}" r="20" fill="#6B4226"/><circle cx="${x+26}" cy="${hy-32}" r="18" fill="#6B4226"/>`
    : `<circle cx="${x+8}" cy="${hy-50}" r="20" fill="#222"/><path d="M${x-44},${hy-6} A44,44 0 0 1 ${x+44},${hy-6} Q${x},${hy-30} ${x-44},${hy-6}Z" fill="#222"/>`;
  const ex=look;
  let mouth;
  if(mood==='surprised') mouth=`<ellipse cx="${x+ex}" cy="${hy+22}" rx="9" ry="12" fill="${INK}"/>
      <path d="M${x+52},${hy-20} q8,14 0,20 q-8,-6 0,-20Z" fill="#8ECAE6" stroke="${INK}" stroke-width="3"/>`;
  else if(mood==='sad') mouth=`<path d="M${x+ex-12},${hy+26} Q${x+ex},${hy+16} ${x+ex+12},${hy+26}" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
  else mouth=`<path d="M${x+ex-12},${hy+18} Q${x+ex},${hy+28} ${x+ex+12},${hy+18}" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
  const eyeR = mood==='surprised'?8:6;
  const eyeY = mood==='sad'?hy+2:hy-2;
  return `<g opacity="${op}" transform="rotate(${lean},${x},${feet})">
   <ellipse cx="${x}" cy="${feet+6}" rx="58" ry="12" fill="#000" opacity=".12"/>
   <ellipse cx="${x-50}" cy="${feet-110}" rx="14" ry="38" fill="${body}" stroke="${INK}" stroke-width="5"/>
   <ellipse cx="${x+50}" cy="${feet-110}" rx="14" ry="38" fill="${body}" stroke="${INK}" stroke-width="5"/>
   <rect x="${x-46}" y="${feet-190}" width="92" height="190" rx="42" fill="${body}" stroke="${INK}" stroke-width="5"/>
   ${prop}
   <circle cx="${x}" cy="${hy}" r="44" fill="${skin}" stroke="${INK}" stroke-width="5"/>${hair}
   <circle cx="${x+ex-15}" cy="${eyeY}" r="${eyeR}" fill="${INK}"/><circle cx="${x+ex+15}" cy="${eyeY}" r="${eyeR}" fill="${INK}"/>
   ${mouth}</g>`;
}

/* une bulle de parole dont la largeur suit le texte, gardée dans le cadre */
function speech(cx, y, tx, ty, text, k, icon){
  const tw = measure(text, 34, 600), iw = icon ? 80 : 0, w = Math.max(150, tw + 64 + iw);
  const x = clamp(cx - w / 2, 16, 1064 - w);
  const inner = (icon ? icon(x + 50) : '') + label(x + iw + (w - iw) / 2, y + 51, text);
  return `<g opacity="${k}">${bubble(x, y, w, 76, tx, ty, inner, 0.6 + 0.4 * k)}</g>`;
}

/* ---------- L'IMAGE À L'INSTANT t ---------- */
function frame(t){
  const P=[];
  const s=SIT(t), tvOn=TV_ON(t), door=DOOR(t);
  const r1=RANT1(t), r2=RANT2(t), rant=Math.max(r1,r2);
  const sleepAmt=SLEEP(t);
  const eyesOpen=t>3.3&&t<24.9, look=(t>4.6&&t<24.2)?8:0;
  const yawn=win(t,3.4,4.2,0.2);
  const shake=rant?Math.sin(t*47)*5*rant:0;
  const slam=win(t,21.55,22.0,0.05)*Math.sin(t*90)*10;
  const tilt=8*ramp(t,21.6,21.8);

  P.push(`<rect width="1080" height="770" fill="${WALL}"/><rect y="770" width="1080" height="310" fill="${FLOOR}"/>`);
  for(let i=0;i<6;i++) P.push(`<line x1="0" y1="${820+i*48}" x2="1080" y2="${820+i*48}" stroke="#D4B88E" stroke-width="4"/>`);
  P.push(`<rect y="752" width="1080" height="20" fill="#CFAE82"/>`);
  P.push(`<rect x="110" y="170" width="230" height="200" rx="10" fill="#22305A" stroke="${INK}" stroke-width="6"/>
    <circle cx="280" cy="225" r="30" fill="#FFE8A3"/><circle cx="293" cy="215" r="27" fill="#22305A"/>
    <circle cx="160" cy="215" r="4" fill="#FFE8A3"/><circle cx="200" cy="300" r="3" fill="#FFE8A3"/><circle cx="300" cy="320" r="4" fill="#FFE8A3"/>
    <line x1="225" y1="170" x2="225" y2="370" stroke="#fff" stroke-width="10"/><line x1="110" y1="270" x2="340" y2="270" stroke="#fff" stroke-width="10"/>
    <rect x="110" y="170" width="230" height="200" rx="10" fill="none" stroke="${INK}" stroke-width="6"/>`);
  P.push(`<g transform="rotate(${tilt},475,195)"><line x1="445" y1="230" x2="475" y2="195" stroke="${INK}" stroke-width="3"/><line x1="505" y1="230" x2="475" y2="195" stroke="${INK}" stroke-width="3"/>
    <rect x="420" y="230" width="110" height="86" rx="6" fill="#fff" stroke="${INK}" stroke-width="6"/>
    <path d="M475,296 l-24,-24 a14,14 0 0 1 24,-14 a14,14 0 0 1 24,14 Z" fill="#E76F51"/></g>`);
  const dw=160*(1-0.85*door);
  P.push(`<rect x="610" y="400" width="160" height="360" fill="#FFE8B0" stroke="${INK}" stroke-width="6"/>
    <rect x="610" y="400" width="${dw}" height="360" fill="#C08552" stroke="${INK}" stroke-width="6"/>
    ${dw>40?`<circle cx="${610+dw-24}" cy="590" r="9" fill="#FFD166" stroke="${INK}" stroke-width="4"/>`:''}`);
  P.push(`<line x1="920" y1="562" x2="885" y2="505" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>
    <line x1="920" y1="562" x2="960" y2="508" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>
    <rect x="815" y="700" width="210" height="70" rx="8" fill="${WOOD}" stroke="${INK}" stroke-width="6"/>
    <rect x="825" y="560" width="190" height="142" rx="16" fill="${INK}"/>`);
  P.push(`<rect x="60" y="560" width="38" height="215" rx="14" fill="${WOOD}" stroke="${INK}" stroke-width="6"/>
    <rect x="95" y="770" width="22" height="34" fill="#6E4630"/><rect x="555" y="770" width="22" height="34" fill="#6E4630"/>
    <rect x="80" y="738" width="515" height="38" rx="10" fill="${WOOD}" stroke="${INK}" stroke-width="6"/>
    <rect x="92" y="700" width="490" height="46" rx="14" fill="#F1FAEE" stroke="${INK}" stroke-width="6"/>
    <ellipse cx="142" cy="694" rx="64" ry="25" fill="#fff" stroke="${INK}" stroke-width="6"/>`);

  const a=lerp(-80,-6,s), ar=a*Math.PI/180, Hx=300+shake, Hy=700;
  const rot=(px,py)=>[Hx+px*Math.cos(ar)-py*Math.sin(ar), Hy+px*Math.sin(ar)+py*Math.cos(ar)];
  const fx=look; let face='';
  face += eyesOpen
    ? `<circle cx="${-17+fx}" cy="-180" r="7" fill="${INK}"/><circle cx="${17+fx}" cy="-180" r="7" fill="${INK}"/>`
    : `<path d="M${-26+fx},-180 q9,8 18,0 M${8+fx},-180 q9,8 18,0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
  const brow = rant>0.01 ? 1 : (eyesOpen?0.45:0);
  if(brow>0) face+=`<g opacity="${clamp(brow+0.2)}"><line x1="${-30+fx}" y1="${-202+8*(1-brow)}" x2="${-8+fx}" y2="-194" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>
      <line x1="${8+fx}" y1="-194" x2="${30+fx}" y2="${-202+8*(1-brow)}" stroke="${INK}" stroke-width="6" stroke-linecap="round"/></g>`;
  if(rant>0.01) face+=`<circle cx="0" cy="-175" r="49" fill="#E63946" opacity="${.22*rant}"/><ellipse cx="${fx}" cy="-148" rx="${14*rant+2}" ry="${12*rant+2}" fill="${INK}"/>`;
  else if(yawn>0.01) face+=`<ellipse cx="${fx}" cy="-148" rx="${6+6*yawn}" ry="${4+12*yawn}" fill="${INK}"/>`;
  else if(eyesOpen) face+=`<path d="M${-12+fx},-148 Q${fx},-154 ${12+fx},-148" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
  else face+=`<circle cx="${fx}" cy="-150" r="5" fill="${INK}"/>`;
  P.push(`<g transform="translate(${Hx},${Hy}) rotate(${a})">
     <rect x="-44" y="-132" width="88" height="150" rx="38" fill="${SHIRT}" stroke="${INK}" stroke-width="6"/>
     <line x1="0" y1="-120" x2="0" y2="-20" stroke="#F4A261" stroke-width="6" stroke-dasharray="2 16" stroke-linecap="round"/>
     <circle cx="0" cy="-176" r="50" fill="${SKIN}" stroke="${INK}" stroke-width="6"/>
     <path d="M-49,-185 A50,50 0 0 1 49,-185 Q0,-206 -49,-185Z" fill="#3D2B22"/>${face}</g>`);
  const L=lerp(186,292,s), T=lerp(626,664,s);
  P.push(`<path d="M${L},748 L${L},${T+22} Q${L},${T} ${L+30},${T} L520,${T+2} Q575,${T+4} 578,${T+40} L580,748 Z" fill="${BLANKET}" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M${L+20},${T+34} L565,${T+36}" stroke="#A8DADC" stroke-width="8" stroke-linecap="round"/>
    <rect x="572" y="650" width="34" height="126" rx="12" fill="${WOOD}" stroke="${INK}" stroke-width="6"/>`);
  const armOp=clamp((s-0.55)/0.3);
  if(armOp>0){
    let [hx,hy]=kf(ARM,t);
    if(rant){hx+=Math.sin(t*41)*9*rant; hy+=Math.cos(t*29)*7*rant;}
    const [sx,sy]=rot(30,-108), cxm=(sx+hx)/2+25, cym=Math.max(sy,hy)+20;
    const remote=(t>4.3&&t<5.25)||(t>23.4&&t<24.4);
    P.push(`<g opacity="${armOp}">
      <path d="M${sx},${sy} Q${cxm},${cym} ${hx},${hy}" fill="none" stroke="${INK}" stroke-width="34" stroke-linecap="round"/>
      <path d="M${sx},${sy} Q${cxm},${cym} ${hx},${hy}" fill="none" stroke="${SHIRT}" stroke-width="22" stroke-linecap="round"/>
      ${remote?`<rect x="${hx+4}" y="${hy-12}" width="40" height="18" rx="6" fill="${INK}"/><circle cx="${hx+36}" cy="${hy-3}" r="4" fill="#E63946"/>`:''}
      <circle cx="${hx}" cy="${hy}" r="18" fill="${SKIN}" stroke="${INK}" stroke-width="5"/></g>`);
  }

  const bob=(keys)=>Math.abs(kf(keys,t)-kf(keys,t-0.04))>0.4?-Math.abs(Math.sin(t*13))*10:0;
  const v1x=kf(V1X,t), v1op=clamp((t-9.45)/0.2)*clamp((14.8-t)/0.2);
  if(v1op>0){
    const mood=t<12.0?'smile':(t<13.7?'surprised':'sad');
    const lk=t<13.8?-9:9;
    const prop=t<13.7?cake(v1x+4,860-120):cake(v1x+4,860-95);
    P.push(visitor(v1x,860+bob(V1X),V1COL,SKIN,1,lk,mood,9*r1,v1op,prop));
  }
  const v2x=kf(V2X,t), v2op=clamp((t-15.85)/0.2)*clamp((21.45-t)/0.2);
  if(v2op>0){
    const mood=t<18.6?'smile':(t<20.7?'surprised':'sad');
    const lk=t<20.6?-9:9;
    P.push(visitor(v2x,860+bob(V2X),V2COL,SKIN2,2,lk,mood,10*r2,v2op));
  }

  const night=0.22-(tvOn?0.07:0)+0.30*ramp(t,25.5,27.5);
  P.push(`<rect width="1080" height="1080" fill="${NIGHT}" opacity="${night}"/>`);
  if(door>0) P.push(`<polygon points="610,760 770,760 840,1000 560,1000" fill="#FFE8B0" opacity="${0.28*door}"/>`);
  if(tvOn){
    const cols=['#8ECAE6','#FFB703','#90BE6D','#F28482'];
    P.push(`<polygon points="842,578 842,680 300,790 200,520" fill="${cols[Math.floor(t/1.5)%4]}" opacity="${0.14+0.04*Math.sin(t*23)}"/>`);
  }
  P.push(tvScreen(t,tvOn));

  const hd=rot(0,-176);
  if(sleepAmt>0.01) for(let i=0;i<3;i++){
    const p=((t*0.7+i/3)%1), op=Math.sin(p*Math.PI)*clamp(sleepAmt);
    P.push(`<text x="${hd[0]+50+p*90}" y="${hd[1]-40-p*150}" font-family="${FONT}" font-weight="700" font-size="${34+p*34}" fill="#F1FAEE" stroke="${INK}" stroke-width="3" paint-order="stroke" opacity="${op}">z</text>`);
  }
  const say=(a,b,text)=>{const k=win(t,a,b,0.15); if(k>0) P.push(speech(270,330,280,465,text,k));};
  say(6.0,7.3,TXT.grumble1); say(7.8,9.1,TXT.grumble2); say(22.1,23.4,TXT.grumble3);
  const b1=win(t,10.4,11.8,0.15);
  if(b1>0) P.push(speech(v1x,400,v1x-20,575,TXT.v1,b1));
  const b2=win(t,17.0,18.4,0.15);
  if(b2>0) P.push(speech(v2x,400,v2x-20,575,TXT.v2,b2,x=>sun(x,438,0.75,t)));
  if(rant>0.01){
    const jx=Math.sin(t*37)*6*rant, jy=Math.cos(t*31)*5*rant;
    const icon = r1>r2 ? cloud(265+jx,250+jy,1.15) : globe(265+jx,262+jy,58,t*60);
    const big = r2>r1 ? 1.08 : 1;
    const txt=`<text x="${462+jx}" y="${290+jy}" text-anchor="middle" font-family="${FONT}" font-weight="800" font-size="${84*big}" fill="#D62828" stroke="${INK}" stroke-width="4" paint-order="stroke">#@%!</text>`;
    P.push(`<g opacity="${clamp(rant*1.5)}">${bubble(170,165,450,190,300,430,icon+txt,0.5+0.5*rant)}</g>`);
    const [ax,ay]=rot(62,-230);
    P.push(`<g opacity="${rant}">${anger(ax,ay,0.8+0.25*Math.sin(t*20))}${r2>0.01?anger(ax-150,ay+20,0.7+0.2*Math.cos(t*18)):''}</g>`);
  }

  let [z,cx,cy]=kf(CAM,t);
  cx=clamp(cx,540/z,1080-540/z); cy=clamp(cy,540/z,1080-540/z);
  const scene=`<g transform="translate(${540+slam},540) scale(${z}) translate(${-cx},${-cy})">${P.join('')}</g>`;

  const U=[];
  const tw = measure(TXT.title, 40, 700), pw = tw + 60;
  U.push(`<g opacity="${clamp(t/0.6)*(1-ramp(t,27.6,28.0))}"><rect x="48" y="44" width="${pw}" height="80" rx="40" fill="${INK}"/>
    ${label(48 + pw/2, 98, TXT.title, 40, WALL, 700)}</g>`);
  const endK=ramp(t,27.8,28.6);
  if(endK>0){
    const es = Math.min(84, 84 * 960 / measure(TXT.endTitle, 84, 800));
    U.push(`<rect width="1080" height="1080" fill="${NIGHT}" opacity="${0.78*endK}"/>
    <g opacity="${endK}">${label(540,520,TXT.endTitle,es,WALL,800)}${label(540,592,TXT.endSub,40,'#BDE0FE',500)}</g>`);
  }
  U.push(`<rect width="1080" height="1080" fill="#000" opacity="${1-clamp(t/0.5)}"/>`);
  return scene+U.join('');
}

window.N1 = {
  duration: DURATION, cues: CUES, texts: TEXTS,
  render(svg, t, lang){
    lang = TEXTS[lang] ? lang : 'fr';
    TXT = TEXTS[lang]; FONT = FONTS[lang];
    svg.innerHTML = frame(clamp(t, 0, DURATION));
  }
};
})();

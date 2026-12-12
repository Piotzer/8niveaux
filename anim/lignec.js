/* ======================================================================
   Personnages en « ligne claire » : contour fin, aplats, visages détaillés
   (oreilles, yeux brillants, sourcils, nez, joues) et badge de niveau sur
   la poitrine. Partagé par toutes les vidéos (niveau 1 compris).
   ====================================================================== */
const LC = (() => {
  const INK = '#2B2D42', LW = 4;
  const S = (w = LW) => `stroke="${INK}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`;
  const f = v => (+v).toFixed(1);
  // couleurs des niveaux, les mêmes que les cases du site
  const LV = ['#18203A', '#252D5C', '#3D3474', '#6A3A7C', '#A2456E', '#C2505A', '#E88A47', '#F2C14E'];

  /* ---------- cheveux (coordonnées en rayons de tête) ---------- */
  const HAIR = {
    short: [[-1.045,-.18],[-1.09,-1.18],[-.09,-1.23],[.909,-1.27],[1.045,-.27],[.818,-.82],[.364,-.86],[-.18,-.95],[-.545,-.64],[-.909,-.545],[-1.045,-.18]],
    curly: [[-1.045,-.09],[-1.18,-1.0],[-.545,-1.23],[-.36,-1.545],[0,-1.36],[.36,-1.59],[.636,-1.27],[1.18,-1.09],[1.045,-.09],[.909,-.545],[.636,-.68],
            [.4545,-.4545],[.18,-.68],[-.09,-.4545],[-.36,-.68],[-.636,-.4545],[-.818,-.636],[-1.0,-.4545],[-1.045,-.09]],
    bun: [[-1.045,-.09],[-1.09,-1.09],[0,-1.136],[1.09,-1.09],[1.045,-.09],[.818,-.727],[.09,-.818],[-.4545,-.818],[-.818,-.545],[-1.0,-.364],[-1.045,-.09]],
  };
  function hairPath(type, cx, cy, R) {
    const p = HAIR[type], P = ([a, b]) => `${f(cx + a * R)} ${f(cy + b * R)}`;
    let d = `M${P(p[0])}`;
    for (let i = 1; i + 1 < p.length; i += 2) d += ` Q${P(p[i])} ${P(p[i + 1])}`;
    return d + 'Z';
  }

  /* ---------- la tête : oreilles, visage, cheveux ---------- */
  // o : {skin, hair:'short'|'curly'|'bun', hc, r}
  function head(cx, cy, o = {}) {
    const r = o.r || 50, R = r * .96, skin = o.skin || '#F5C9A3', hc = o.hc || '#3D2B22', type = o.hair || 'short';
    let g = '';
    if (type === 'bun') g += `<circle cx="${f(cx)}" cy="${f(cy - 1.3 * R)}" r="${f(.42 * R)}" fill="${hc}" ${S()}/>`;
    g += `<ellipse cx="${f(cx - r * .97)}" cy="${f(cy + r * .1)}" rx="${f(r * .14)}" ry="${f(r * .2)}" fill="${skin}" ${S()}/>`;
    g += `<ellipse cx="${f(cx + r * .97)}" cy="${f(cy + r * .1)}" rx="${f(r * .14)}" ry="${f(r * .2)}" fill="${skin}" ${S()}/>`;
    g += `<ellipse cx="${f(cx)}" cy="${f(cy)}" rx="${f(R)}" ry="${f(r * 1.04)}" fill="${skin}" ${S()}/>`;
    g += `<path d="${hairPath(type, cx, cy, R)}" fill="${hc}" ${S()}/>`;
    if (type === 'short') g += `<path d="M${f(cx - .36 * R)} ${f(cy - 1.08 * R)} Q${f(cx + .05 * R)} ${f(cy - 1.22 * R)} ${f(cx + .5 * R)} ${f(cy - 1.08 * R)}" fill="none" stroke="#6E5240" stroke-width="${f(r * .08)}" stroke-linecap="round"/>`;
    return g;
  }

  /* ---------- le visage ---------- */
  // mode : neutral, smile, calm, closed, talk, startled, up, proud, think, worried, sad, tired, clench, open (bouche ouverte)
  function face(cx, cy, mode = 'neutral', ex = 0, o = {}) {
    const k = (o.r || 50) / 50, X = cx + ex, ey = cy - 6 * k + (mode === 'up' ? -7 * k : 0) + (o.eyeDy || 0), d = 16 * k;
    let g = '';
    const eye = x => `<ellipse cx="${f(x)}" cy="${f(ey)}" rx="${f(6.2 * k)}" ry="${f(7.8 * k)}" fill="${INK}"/><circle cx="${f(x + 2.2 * k)}" cy="${f(ey - 3 * k)}" r="${f(2.2 * k)}" fill="#fff"/>`;
    if (mode === 'closed' || o.closed)
      g += [-1, 1].map(s => `<path d="M${f(X + s * d - 8 * k)} ${f(ey)} q${f(8 * k)} ${f(7 * k)} ${f(16 * k)} 0" fill="none" ${S(4 * k)}/>`).join('');
    else if (mode === 'startled')
      g += [-1, 1].map(s => `<circle cx="${f(X + s * d)}" cy="${f(ey)}" r="${f(10 * k)}" fill="#fff" ${S(3.5 * k)}/><circle cx="${f(X + s * d + 1.5 * k)}" cy="${f(ey)}" r="${f(4.5 * k)}" fill="${INK}"/>`).join('');
    else {
      g += eye(X - d) + eye(X + d);
      if (mode === 'tired') g += [-1, 1].map(s => `<path d="M${f(X + s * d - 9 * k)} ${f(ey - 9 * k)} h${f(18 * k)} v${f(8 * k)} q${f(-9 * k)} ${f(-4 * k)} ${f(-18 * k)} 0z" fill="${o.skin || '#F5C9A3'}"/><path d="M${f(X + s * d - 8 * k)} ${f(ey - 1 * k)} q${f(8 * k)} ${f(-4 * k)} ${f(16 * k)} 0" fill="none" ${S(3.5 * k)}/>`).join('');
    }
    // sourcils
    const by = cy - 26 * k + (mode === 'up' ? -5 * k : 0) + (o.eyeDy || 0), B = {
      neutral: [0, 0], smile: [0, -1], calm: [1, 1], closed: [2, 2], talk: [-1, -1], startled: [-7, -7], up: [-3, -3], proud: [3, -3],
      think: [2, -5], worried: [-5, 3], sad: [-5, 3], tired: [2, 2], clench: [5, -1], open: [-2, -2] }[mode] || [0, 0];
    const brow = o.brow != null ? o.brow : 0;   // 0..1 : sourcils froncés (colère)
    const bi = B[0] + 6 * brow * k, bo = B[1] - 3 * brow * k;
    g += `<path d="M${f(X - d - 9 * k)} ${f(by + bo * k)} Q${f(X - d)} ${f(by - 4 * k + (bi + bo) * k / 2)} ${f(X - d + 9 * k)} ${f(by + bi * k)}" fill="none" ${S(4 * k)}/>`;
    g += `<path d="M${f(X + d - 9 * k)} ${f(by + bi * k)} Q${f(X + d)} ${f(by - 4 * k + (bi + bo) * k / 2)} ${f(X + d + 9 * k)} ${f(by + bo * k)}" fill="none" ${S(4 * k)}/>`;
    // nez et joues
    g += `<path d="M${f(X + 1 * k)} ${f(cy + 2 * k)} q${f(6 * k)} ${f(6 * k)} ${f(-1 * k)} ${f(10 * k)}" fill="none" ${S(3.2 * k)}/>`;
    if (o.cheeks !== false) g += [-1, 1].map(s => `<ellipse cx="${f(cx + s * 29 * k + ex * .5)}" cy="${f(cy + 14 * k)}" rx="${f(7.5 * k)}" ry="${f(4.5 * k)}" fill="#F08A8A" opacity=".32"/>`).join('');
    // bouche
    const my = cy + 25 * k + (o.mouthDy || 0);
    const M = {
      neutral: `<path d="M${f(X - 8 * k)} ${f(my)} q${f(8 * k)} ${f(2 * k)} ${f(16 * k)} 0" fill="none" ${S(3.6 * k)}/>`,
      smile: `<path d="M${f(X - 13 * k)} ${f(my - 3 * k)} q${f(13 * k)} ${f(13 * k)} ${f(26 * k)} 0" fill="none" ${S(3.8 * k)}/>`,
      calm: `<path d="M${f(X - 10 * k)} ${f(my - 1 * k)} q${f(10 * k)} ${f(7 * k)} ${f(20 * k)} 0" fill="none" ${S(3.6 * k)}/>`,
      closed: `<path d="M${f(X - 10 * k)} ${f(my - 1 * k)} q${f(10 * k)} ${f(7 * k)} ${f(20 * k)} 0" fill="none" ${S(3.6 * k)}/>`,
      talk: `<ellipse cx="${f(X)}" cy="${f(my)}" rx="${f(8.5 * k)}" ry="${f(6.5 * k)}" fill="#7A2B2B" ${S(3 * k)}/>`,
      startled: `<ellipse cx="${f(X)}" cy="${f(my + 1 * k)}" rx="${f(8 * k)}" ry="${f(10 * k)}" fill="#7A2B2B" ${S(3 * k)}/>`,
      up: `<circle cx="${f(X)}" cy="${f(my)}" r="${f(5.5 * k)}" fill="#7A2B2B" ${S(3 * k)}/>`,
      proud: `<path d="M${f(X - 11 * k)} ${f(my)} q${f(11 * k)} ${f(7 * k)} ${f(22 * k)} ${f(-5 * k)}" fill="none" ${S(3.8 * k)}/>`,
      think: `<path d="M${f(X - 4 * k)} ${f(my + 1 * k)} h${f(13 * k)}" fill="none" ${S(3.6 * k)}/>`,
      worried: `<path d="M${f(X - 10 * k)} ${f(my + 4 * k)} q${f(10 * k)} ${f(-8 * k)} ${f(20 * k)} 0" fill="none" ${S(3.6 * k)}/>`,
      sad: `<path d="M${f(X - 11 * k)} ${f(my + 5 * k)} q${f(11 * k)} ${f(-10 * k)} ${f(22 * k)} 0" fill="none" ${S(3.6 * k)}/>`,
      tired: `<path d="M${f(X - 9 * k)} ${f(my + 3 * k)} q${f(9 * k)} ${f(-6 * k)} ${f(18 * k)} 0" fill="none" ${S(3.6 * k)}/>`,
      clench: `<rect x="${f(X - 16 * k)}" y="${f(my - 8 * k)}" width="${f(32 * k)}" height="${f(15 * k)}" rx="${f(4 * k)}" fill="#fff" ${S(3.5 * k)}/><path d="M${f(X - 6 * k)} ${f(my - 8 * k)} v${f(15 * k)} M${f(X + 6 * k)} ${f(my - 8 * k)} v${f(15 * k)}" ${S(2.5 * k)}/>`,
      open: `<ellipse cx="${f(X)}" cy="${f(my)}" rx="${f((o.mw || 9) * k)}" ry="${f((o.mh || 8) * k)}" fill="#7A2B2B" ${S(3 * k)}/>`,
    };
    if (o.mouth !== false) g += M[mode] || M.neutral;
    return g;
  }

  /* ---------- le buste (repère : hanches en 0,0) ---------- */
  const torso = (fill, top = -132, bot = 6) =>
    `<path d="M-44,${top + 32} Q-44,${top + 2} -22,${top} L22,${top} Q44,${top + 2} 44,${top + 32} L42,${bot - 2} Q0,${bot + 6} -42,${bot - 2}Z" fill="${fill}" ${S()}/>`;

  /* ---------- le badge : demi-cercle à huit cases ---------- */
  const pt = (r, a) => { const t = (a - 90) * Math.PI / 180; return [r * Math.cos(t), r * Math.sin(t)]; };
  const sector = (r1, r2, a1, a2) => { const [x1, y1] = pt(r2, a1), [x2, y2] = pt(r2, a2), [x3, y3] = pt(r1, a2), [x4, y4] = pt(r1, a1);
    return `M${f(x1)} ${f(y1)}A${r2} ${r2} 0 0 1 ${f(x2)} ${f(y2)}L${f(x3)} ${f(y3)}A${r1} ${r1} 0 0 0 ${f(x4)} ${f(y4)}Z`; };
  const PIC = [
    c => `<text x="0" y="4.5" text-anchor="middle" font-family="Poppins,'DejaVu Sans',sans-serif" font-weight="800" font-size="11" fill="${c}">Zz</text>`,
    c => `<path d="M-6 6 L7 -7 M-7 0 L0 7" stroke="${c}" stroke-width="2.6" stroke-linecap="round"/><circle cx="-8" cy="8" r="1.8" fill="${c}"/>`,
    c => `<rect x="-7" y="2" width="14" height="4" rx="1" fill="${c}"/><rect x="-5" y="-3" width="12" height="4" rx="1" fill="${c}"/><rect x="-7" y="-8" width="12" height="4" rx="1" fill="${c}"/>`,
    c => `<circle cx="0" cy="-6" r="2.2" fill="none" stroke="${c}" stroke-width="2"/><path d="M0 -4 L0 7 M-4 -1 L4 -1 M-7 2 Q0 11 7 2" fill="none" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`,
    c => `<rect x="-7" y="-7" width="14" height="14" rx="3" fill="none" stroke="${c}" stroke-width="2"/>${[[-3,-3],[3,-3],[0,0],[-3,3],[3,3]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="1.4" fill="${c}"/>`).join('')}`,
    c => `<path d="M-6 7 L5 -4" stroke="${c}" stroke-width="2.6" stroke-linecap="round"/><path d="M6 -9 l1.2 2.6 2.6 1.2 -2.6 1.2 -1.2 2.6 -1.2 -2.6 -2.6 -1.2 2.6 -1.2z" fill="${c}"/>`,
    c => `<path d="M-8 8 V-1 Q-8 -8 0 -8 Q8 -8 8 -1 V8 M-4 8 V0 Q-4 -4 0 -4 Q4 -4 4 0 V8" fill="none" stroke="${c}" stroke-width="2.2" stroke-linejoin="round"/>`,
    c => `<circle r="4" fill="${c}"/>${[0,45,90,135,180,225,270,315].map(a=>`<path d="M0 -6.5 V-9" stroke="${c}" stroke-width="2" stroke-linecap="round" transform="rotate(${a})"/>`).join('')}`,
  ];
  // niveau n : sa case pleine avec son picto ; les niveaux en dessous, pâles ; au-dessus, vides
  function badge(n, x, y, s = .55, prof) {
    const p = prof || LV.map((_, i) => i + 1 < n ? 1 : i + 1 === n ? 2 : 0), d = p.indexOf(2), G = 2, DW = 64, OW = (180 - 7 * G - DW) / 7;
    let a = -90, o = `<g transform="translate(${f(x)} ${f(y)}) scale(${s})"><path d="M-40 0 A40 40 0 0 1 40 0 Z" fill="#fff" ${S(2.6)}/>`;
    p.forEach((v, i) => {
      const w = i === d ? DW : OW, r2 = i === d ? 36 : 30, path = sector(9, r2, a, a + w);
      o += v === 2 ? `<path d="${path}" fill="${LV[i]}" stroke="${INK}" stroke-width="1.4"/>` : v === 1 ? `<path d="${path}" fill="${LV[i]}" fill-opacity=".28"/>` : `<path d="${path}" fill="none" stroke="#d3cfda" stroke-width="1"/>`;
      if (i === d) { const [cx, cy] = pt(22, a + w / 2); o += `<g transform="translate(${f(cx)} ${f(cy)}) scale(1.05)">${PIC[i](i === 7 ? '#2a1d05' : '#fff')}</g>`; }
      a += w + G;
    });
    return o + '</g>';
  }

  /* ---------- un membre (bras ou jambe) au contour fin ---------- */
  const limb = (x1, y1, x2, y2, col, w = 19) =>
    `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${INK}" stroke-width="${w + 7}" stroke-linecap="round"/><line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
  const hand = (x, y, skin, r = 14) => `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(r)}" ry="${f(r * 1.08)}" fill="${skin}" ${S(3.5)}/>`;
  const shoe = (x, y, dir = 1) => `<path d="M${f(x - 14 * dir)} ${f(y + 8)} q0 -14 ${f(16 * dir)} -14 h${f(10 * dir)} q${f(14 * dir)} 0 ${f(14 * dir)} 14z" fill="${INK}"/><path d="M${f(x - 4 * dir)} ${f(y - 1)} h${f(10 * dir)}" stroke="#6b6e86" stroke-width="2.5" stroke-linecap="round"/>`;

  /* ---------- les visiteurs ---------- */
  // o : {body, skin, hair:1|2, look, mood, op, prop, shrug, bob, sit, lean, legs}
  function visitor(x, feet, o) {
    const sit = o.sit || 0, sd = 80 * sit, hy = feet - 235 + (o.bob || 0) + sd, body = o.body, skin = o.skin, ay = -60 * (o.shrug || 0);
    const hair = o.hair === 2 ? { hair: 'bun', hc: '#222' } : { hair: 'curly', hc: '#6B4226' };
    const mood = { talk: 'talk', worried: 'worried', sad: 'sad', surprised: 'startled', proud: 'smile', meh: 'neutral', neutral: 'neutral', smile: 'smile' }[o.mood] || 'smile';
    const pants = o.pants || '#3D405B';
    let g = `<ellipse cx="${x}" cy="${feet + 6}" rx="58" ry="12" fill="#000" opacity=".12"/>`;
    if (sit) g += `<ellipse cx="${x}" cy="${feet - 12}" rx="${60 + 30 * sit}" ry="22" fill="${pants}" ${S()}/>`;
    else if (o.legs !== false) g += `<path d="M${x - 34} ${feet - 72} L${x - 32} ${feet - 6} L${x - 4} ${feet - 6} L${x - 2} ${feet - 56} L${x + 2} ${feet - 56} L${x + 4} ${feet - 6} L${x + 32} ${feet - 6} L${x + 34} ${feet - 72}Z" fill="${pants}" ${S()}/>`
      + `<path d="M${x - 36} ${feet + 2} q0 -10 10 -10 h20 v10z M${x + 36} ${feet + 2} q0 -10 -10 -10 h-20 v10z" fill="${INK}"/>`;
    const arm = s => `<g transform="rotate(${s * 40 * (o.shrug || 0)},${x + s * 50},${feet - 110 + ay + sd})"><path d="M${x + s * 38} ${feet - 168 + ay + sd} Q${x + s * 62} ${feet - 132 + ay + sd} ${x + s * 58} ${feet - 80 + ay + sd} L${x + s * 44} ${feet - 80 + ay + sd} Q${x + s * 44} ${feet - 120 + ay + sd} ${x + s * 30} ${feet - 140 + ay + sd}Z" fill="${body}" ${S()}/>${hand(x + s * 51, feet - 76 + ay + sd, skin, 10)}</g>`;
    g += arm(-1) + arm(1);
    const top = feet - 190 + sd, bot = sit ? feet - 18 : feet - 62;
    g += `<path d="M${x - 46} ${top + 40} Q${x - 46} ${top + 2} ${x - 20} ${top} L${x + 20} ${top} Q${x + 46} ${top + 2} ${x + 46} ${top + 40} L${x + 44} ${bot} Q${x} ${bot + 8} ${x - 44} ${bot}Z" fill="${body}" ${S()}/>`;
    g += `<path d="M${x - 16} ${top} L${x} ${top + 16} L${x + 16} ${top}" fill="none" ${S(3)}/>`;
    g += (o.prop || '');
    g += `<path d="M${x - 10} ${hy + 36} h20 v14 h-20z" fill="${skin}" ${S(3)}/>`;
    g += head(x, hy, { skin, r: 44, ...hair }) + face(x, hy + 2, mood, o.look || 0, { r: 44, skin });
    return `<g opacity="${o.op == null ? 1 : o.op}"${o.lean ? ` transform="rotate(${o.lean},${x},${feet})"` : ''}>${g}</g>`;
  }

  return { INK, LW, LV, S, head, face, torso, badge, limb, hand, shoe, visitor, PIC };
})();

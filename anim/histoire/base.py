"""Dessin des vidéos « histoire + fiche » (niveaux 1 et 2), d'après la conversation BD, en ligne claire.

Le panneau d'histoire mesure 1728 x 640 (sol à GY). Le personnage est dessiné les pieds en (268, 540) puis placé avec place().
La langue (fr, ru, en) se règle avec set_lang() ; tr() traduit une chaîne française avec la table du niveau.
"""
import math

import lc

K = lc.INK
SW = 3.5
SKIN, HAIR = '#F5C9A3', '#3D2B22'
GOLD = '#E3A23E'
PW, PH, GY = 1728, 640, 604
FONTS = {'fr': "Poppins, 'Fira Sans', 'DejaVu Sans', sans-serif", 'en': "Poppins, 'Fira Sans', 'DejaVu Sans', sans-serif",
         'ru': "'Fira Sans', 'DejaVu Sans', sans-serif"}
ST = dict(lang='fr', TR={}, level=2, out=dict(shirt='#FFFFFF', pants='#34495E', tie='#E63946'))


def set_lang(lang, table):
    ST['lang'], ST['TR'] = lang, table.get(lang, {}) if lang != 'fr' else {}


def tr(s):
    return ST['TR'].get(s, s)


def SANS():
    return FONTS[ST['lang']]


def a(extra=''):
    return f' stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"{extra}'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# ------------------------------------------------------------------ le personnage
def limb(x1, y1, x2, y2, c, w=20):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{K}" stroke-width="{w + 7}" stroke-linecap="round"/>'
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')


def hand(x, y):
    return f'<ellipse cx="{x}" cy="{y}" rx="12" ry="13" fill="{SKIN}"{a()}/>'


def shoe(x, y, flip=False):
    d = -1 if flip else 1
    return (f'<path d="M{x - 14 * d} {y + 8} q0 -15 {18 * d} -15 h{8 * d} q{14 * d} 0 {14 * d} 15z" fill="{K}"/>'
            f'<path d="M{x - 2 * d} {y - 2} h{10 * d}" stroke="#6b6e86" stroke-width="2.5" stroke-linecap="round"/>')


MOOD = {'neutre': ('neutral', {}), 'determine': ('proud', dict(brow=.9)), 'fatigue': ('tired', {}), 'triste': ('sad', {}),
        'surpris': ('startled', {}), 'crie': ('open', dict(brow=1, mw=10, mh=11)), 'baille': ('open', dict(closed=True, mw=8, mh=11)),
        'sourire': ('smile', {}), 'endormi': ('closed', {})}


def head(cx, cy, mood='neutre', r=46):
    mode, kw = MOOD.get(mood, ('neutral', {}))
    neck = f'<path d="M{cx - 11} {cy + r * .7:.0f} h22 v22 h-22z" fill="{SKIN}"{a()}/>'
    return neck + lc.head(cx, cy, r=r, skin=SKIN) + lc.face(cx, cy + 2, mode, 4, r=r, skin=SKIN, **kw)


def torso(top=250, bot=440, cx=268, badge=True, **_):
    o = ST['out']
    s = (f'<path d="M{cx - 44} {top + 30} Q{cx - 44} {top + 2} {cx - 20} {top} L{cx + 20} {top} Q{cx + 44} {top + 2} {cx + 44} {top + 30} '
         f'L{cx + 52} {bot} Q{cx} {bot + 8} {cx - 52} {bot}Z" fill="{o["shirt"]}"{a()}/>')
    if o.get('tie'):
        s += f'<path d="M{cx - 20} {top} L{cx - 4} {top + 22} M{cx + 20} {top} L{cx + 4} {top + 22}" fill="none"{a()}/>'
        s += f'<path d="M{cx - 6} {top + 8} L{cx + 6} {top + 8} L{cx + 9} {top + 72} L{cx} {top + 86} L{cx - 9} {top + 72}Z" fill="{o["tie"]}"{a()}/>'
    else:
        s += f'<path d="M{cx - 20} {top} Q{cx} {top + 22} {cx + 20} {top}" fill="none"{a()}/>'
        s += f'<path d="M{cx} {top + 30} V{bot - 20}" stroke="#F4A261" stroke-width="5" stroke-dasharray="2 16" stroke-linecap="round"/>'
    if badge:
        s += lc.badge(ST['level'], cx + 26, top + 58, .5)
    return s


def legs_stand():
    p = ST['out']['pants']
    return limb(250, 440, 246, 528, p, 22) + limb(286, 440, 290, 528, p, 22) + shoe(240, 536, True) + shoe(296, 536)


def man(pose, mood='neutre', files=False):
    J, P = ST['out']['shirt'], ST['out']['pants']
    s = ''
    if pose == 'stand':
        s += legs_stand() + limb(228, 266, 214, 404, J) + limb(308, 266, 322, 404, J) + hand(214, 408) + hand(322, 408)
        s += torso() + head(268, 200, mood)
    elif pose == 'files':
        s += legs_stand() + torso() + limb(228, 266, 236, 360, J) + limb(308, 266, 300, 360, J)
        s += folders(222, 330, 96, 5) + hand(236, 372) + hand(300, 372) + head(268, 200, mood)
    elif pose == 'talk':
        s += legs_stand() + limb(228, 266, 214, 404, J) + hand(214, 408) + torso()
        s += limb(308, 266, 380, 300, J) + hand(386, 302) + head(268, 200, mood)
    elif pose == 'cheer':
        s += legs_stand() + torso() + limb(228, 262, 182, 160, J) + limb(308, 262, 354, 160, J) + hand(180, 154) + hand(356, 154) + head(268, 200, mood)
    elif pose == 'run':
        s += '<g transform="rotate(12 268 360)">'
        s += limb(258, 440, 204, 516, P, 22) + shoe(196, 530, True) + limb(282, 440, 338, 480, P, 22) + limb(338, 480, 340, 532, P, 22) + shoe(344, 538)
        s += limb(306, 266, 344, 352, J) + hand(346, 356) + torso() + limb(230, 266, 186, 330, J) + hand(184, 334)
        if files:
            s += folders(150, 318, 80, 3, rot=-10)
        s += head(268, 200, mood) + '</g>'
        s += ''.join(f'<line x1="{x}" y1="{y}" x2="{x - 60}" y2="{y}" stroke="{K}" stroke-width="3" stroke-linecap="round"/>' for x, y in [(150, 240), (140, 300), (160, 420)])
    elif pose == 'sit':
        s += torso(300, 470) + limb(228, 316, 226, 356, J) + limb(308, 316, 310, 356, J)
        s += hand(228, 358) + hand(308, 358) + head(268, 250, mood)
    elif pose == 'lift':
        s += legs_stand() + torso() + limb(228, 262, 196, 150, J) + limb(308, 262, 340, 150, J)
        s += f'<line x1="110" y1="140" x2="426" y2="140" stroke="{K}" stroke-width="10" stroke-linecap="round"/>'
        s += ''.join(f'<rect x="{x}" y="104" width="26" height="72" rx="6" fill="#555"{a()}/>' for x in (112, 140, 370, 398))
        s += hand(196, 146) + hand(340, 146) + head(268, 200, mood)
    elif pose == 'floor':
        s += limb(246, 500, 160, 534, P, 22) + limb(290, 500, 376, 534, P, 22) + shoe(150, 538, True) + shoe(388, 538)
        s += torso(360, 530) + limb(228, 376, 214, 470, J) + limb(308, 376, 322, 470, J) + hand(214, 474) + hand(322, 474)
        s += head(268, 308, mood)
    elif pose == 'cut':
        s += legs_stand() + torso() + limb(228, 266, 230, 340, J) + limb(308, 266, 306, 340, J)
        s += f'<rect x="196" y="318" width="72" height="46" rx="6" fill="#3A5BA0"{a()}/><rect x="196" y="330" width="72" height="8" fill="{K}"/>'
        s += f'<path d="M300 300 L348 352 M300 352 L348 300" stroke="#8A8F98" stroke-width="7" stroke-linecap="round"/><circle cx="296" cy="296" r="9" fill="none" stroke="#E63946" stroke-width="5"/><circle cx="296" cy="356" r="9" fill="none" stroke="#E63946" stroke-width="5"/>'
        s += hand(232, 344) + hand(306, 344) + head(268, 200, mood)
    elif pose == 'step':
        s += limb(256, 440, 236, 528, P, 22) + shoe(230, 536, True) + limb(284, 440, 330, 470, P, 22) + limb(330, 470, 334, 520, P, 22) + shoe(340, 524)
        s += limb(228, 266, 214, 404, J) + hand(214, 408) + torso() + limb(308, 266, 322, 404, J) + hand(322, 408) + head(268, 200, mood)
    return s


def place(svg, x, s=0.95, y=GY, flip=False):
    f = -1 if flip else 1
    return f'<g transform="translate({x} {y}) scale({s * f} {s}) translate(-268 -540)">{svg}</g>'


def other(tunic, hc, long=False, seated=False, legs='#3D405B', mood='sourire'):
    """un autre personnage (collègue, ami, compagne), pieds en (268, 540)"""
    s = ''
    top = 300 if seated else 250
    if not seated:
        s += limb(252, 440, 248, 528, legs, 22) + limb(284, 440, 288, 528, legs, 22) + shoe(242, 536, True) + shoe(294, 536)
    s += limb(230, top + 16, 214, top + 150, tunic) + limb(306, top + 16, 322, top + 150, tunic) + hand(214, top + 154) + hand(322, top + 154)
    s += (f'<path d="M224 {top + 30} Q224 {top + 2} 248 {top} L288 {top} Q312 {top + 2} 312 {top + 30} L318 {top + 190} Q268 {top + 198} 218 {top + 190}Z" fill="{tunic}"{a()}/>'
          f'<path d="M252 {top} L268 {top + 18} L284 {top}" fill="none"{a()}/>')
    cy = top - 50
    mode, kw = MOOD.get(mood, ('smile', {}))
    s += f'<path d="M257 {cy + 32} h22 v22 h-22z" fill="{SKIN}"{a()}/>'
    s += lc.head(268, cy, r=46, skin=SKIN, hair='long' if long else ('curly' if hc in ('#6B4129', '#6B4226') else 'short'), hc=hc)
    s += lc.face(268, cy + 2, mode, -4, r=46, skin=SKIN, **kw)
    return s


def colleague(x, tunic, hc, long=False, s=0.95, seated=False, flip=False, mood='sourire'):
    return place(other(tunic, hc, long=long, seated=seated, mood=mood), x, s, flip=flip)


def sleep(P):
    """il dort dans son lit ; pieds du repère en (268, 540)"""
    s = f'<rect x="10" y="330" width="34" height="210" rx="12" fill="#8D5B3C"{a()}/>'
    s += f'<rect x="20" y="470" width="500" height="40" rx="10" fill="#8D5B3C"{a()}/><rect x="30" y="440" width="480" height="40" rx="14" fill="#F1FAEE"{a()}/>'
    s += f'<ellipse cx="100" cy="434" rx="64" ry="24" fill="{P.get("pillow", "#FFFFFF")}"{a()}/>'
    s += f'<g transform="rotate(-78 110 400)">{lc.head(110, 400, r=40, skin=SKIN)}{lc.face(110, 402, "closed", 0, r=40)}</g>'
    s += f'<path d="M150 470 L150 430 Q150 400 190 402 L460 404 Q512 408 514 446 L516 470Z" fill="{P.get("blanket", "#457B9D")}"{a()}/>'
    s += f'<path d="M170 432 L500 436" stroke="#A8DADC" stroke-width="7" stroke-linecap="round"/>'
    s += f'<rect x="506" y="420" width="30" height="120" rx="10" fill="#8D5B3C"{a()}/>'
    s += f'<text x="190" y="330" font-family="{SANS()}" font-weight="800" font-size="40" fill="#8A8F98">z</text><text x="226" y="290" font-family="{SANS()}" font-weight="800" font-size="52" fill="#8A8F98">Z</text>'
    return s


# ------------------------------------------------------------------ accessoires
def folders(x, y, w, n, rot=0):
    cols = ['#E3A23E', '#5E9150', '#3A5BA0', '#B8543A', '#8C3F5E']
    s = ''.join(f'<rect x="{x}" y="{y - i * 14}" width="{w}" height="16" rx="3" fill="{cols[i % 5]}"{a()}/>' for i in range(n))
    return f'<g transform="rotate({rot} {x + w / 2} {y})">{s}</g>' if rot else s


def pile(x, y, n, w=120):
    return folders(x, y, w, n)


def clock(x, y, r=54, h=6, m=0, fast=False):
    ah = math.radians(h * 30 + m * 0.5 - 90); am = math.radians(m * 6 - 90)
    s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF"{a()}/>'
    s += ''.join(f'<line x1="{x + (r - 8) * math.cos(math.radians(t * 30)):.1f}" y1="{y + (r - 8) * math.sin(math.radians(t * 30)):.1f}" x2="{x + (r - 2) * math.cos(math.radians(t * 30)):.1f}" y2="{y + (r - 2) * math.sin(math.radians(t * 30)):.1f}" stroke="{K}" stroke-width="3"/>' for t in range(12))
    s += f'<line x1="{x}" y1="{y}" x2="{x + r * 0.5 * math.cos(ah):.1f}" y2="{y + r * 0.5 * math.sin(ah):.1f}" stroke="{K}" stroke-width="6" stroke-linecap="round"/>'
    s += f'<line x1="{x}" y1="{y}" x2="{x + r * 0.78 * math.cos(am):.1f}" y2="{y + r * 0.78 * math.sin(am):.1f}" stroke="{K}" stroke-width="4" stroke-linecap="round"/>'
    if fast:
        s += f'<path d="M{x + r + 10} {y - 30} q16 30 0 60 M{x - r - 10} {y - 30} q-16 30 0 60" fill="none" stroke="{K}" stroke-width="4"/>'
    return s


def alarm(x, y, ring=True):
    s = clock(x, y, 40, 6, 0) + f'<circle cx="{x - 30}" cy="{y - 38}" r="14" fill="#E63946"{a()}/><circle cx="{x + 30}" cy="{y - 38}" r="14" fill="#E63946"{a()}/>'
    if ring:
        s += f'<path d="M{x - 64} {y - 30} l-20 -14 M{x - 66} {y} h-26 M{x + 64} {y - 30} l20 -14 M{x + 66} {y} h26" stroke="{K}" stroke-width="5" stroke-linecap="round"/>'
        s += f'<text x="{x}" y="{y - 70}" text-anchor="middle" font-family="{SANS()}" font-weight="800" font-size="44" fill="#E63946">{esc(tr("DRIIING"))}</text>'
    return s


def cup(x, y, steam=True):
    s = f'<path d="M{x - 22} {y - 40} H{x + 22} L{x + 18} {y} H{x - 18}Z" fill="#FFFFFF"{a()}/><path d="M{x + 22} {y - 32} q18 4 0 22" fill="none" stroke="{K}" stroke-width="{SW}"/>'
    if steam:
        s += f'<path d="M{x - 8} {y - 52} q-8 -12 0 -24 M{x + 8} {y - 52} q-8 -12 0 -24" fill="none" stroke="#8A8F98" stroke-width="3"/>'
    return s


def battery(x, y, pct):
    c = '#5E9150' if pct > 50 else ('#E3A23E' if pct > 20 else '#C0392B')
    w = 120
    return (f'<rect x="{x}" y="{y}" width="{w}" height="50" rx="8" fill="#FFFFFF"{a()}/><rect x="{x + w}" y="{y + 15}" width="10" height="20" fill="{K}"/>'
            + (f'<rect x="{x + 6}" y="{y + 6}" width="{(w - 12) * pct / 100:.0f}" height="38" rx="4" fill="{c}"/>' if pct > 0 else '')
            + f'<text x="{x + w + 22}" y="{y + 36}" font-family="{SANS()}" font-weight="700" font-size="30" fill="{c}">{pct} %</text>')


def fire(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0 Q-60 -40 -30 -110 Q-20 -60 0 -70 Q-10 -130 30 -170 Q30 -100 60 -80 Q90 -30 0 0Z" fill="#E0874A"{a()}/>'
            f'<path d="M0 0 Q-26 -24 -10 -64 Q4 -40 14 -50 Q30 -20 0 0Z" fill="#F6C85F"/></g>')


def desk(x, w=520, y=GY - 170, c='#8D5B3C'):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="26" fill="{c}"{a()}/><rect x="{x + 20}" y="{y + 26}" width="18" height="{GY - y - 26}" fill="{c}"{a()}/>'
            f'<rect x="{x + w - 38}" y="{y + 26}" width="18" height="{GY - y - 26}" fill="{c}"{a()}/>')


def screen(x, y):
    return f'<rect x="{x}" y="{y}" width="130" height="86" rx="6" fill="#2C3E66"{a()}/><rect x="{x + 50}" y="{y + 86}" width="30" height="20" fill="#8A8F98"{a()}/><path d="M{x + 16} {y + 60} L{x + 50} {y + 36} L{x + 80} {y + 50} L{x + 112} {y + 20}" fill="none" stroke="#7ED3A6" stroke-width="4"/>'


def text_w(t, size):
    """largeur approchée d'une ligne (police sans empattement, graisse 700)"""
    return sum(0.33 if c in ' .,;:!’\'il|' else 0.72 if c in 'MWmwЖШЩМЮ' else 0.6 for c in t) * size


def bubble(x, y, w, h, tx, ty_, text, size=38, think=False):
    lines = tr(text).split('|')
    need = max(text_w(l, size) for l in lines) + 70
    if need > w:                                   # la traduction est plus longue : on élargit autour du centre
        cx = x + w / 2
        w = need
        x = min(max(cx - w / 2, 20), PW - 20 - w)
    t = ''.join(f'<text x="{x + w / 2:.0f}" y="{y + h / 2 + size * 0.35 - (len(lines) - 1) * size * 0.6 + i * size * 1.2:.0f}" text-anchor="middle">{esc(l)}</text>' for i, l in enumerate(lines))
    font = f'font-family="{SANS()}" font-weight="700" font-size="{size}" fill="{K}"'
    if think:
        tail = f'<circle cx="{tx}" cy="{ty_}" r="9" fill="#FFFFFF"{a()}/><circle cx="{(tx + x + w / 2) / 2:.0f}" cy="{(ty_ + y + h) / 2:.0f}" r="14" fill="#FFFFFF"{a()}/>'
        box = f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="{h / 2:.0f}" fill="#FFFFFF"{a()}/>'
        return tail + box + f'<g {font}>{t}</g>'
    bx = min(max(tx, x + 40), x + w - 40)
    return (f'<path d="M{bx - 16:.0f} {y + h - 2} L{tx} {ty_} L{bx + 16:.0f} {y + h - 2}Z" fill="#FFFFFF"{a()}/>'
            f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="26" fill="#FFFFFF"{a()}/>'
            f'<path d="M{bx - 14:.0f} {y + h - 2} H{bx + 14:.0f}" stroke="#FFFFFF" stroke-width="6"/>'
            f'<g {font}>{t}</g>')


def word(x, y, s, size, col, rot=0, anchor='middle'):
    """un mot dessiné dans le décor (traduit)"""
    tf = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{SANS()}" font-weight="800" font-size="{size}" fill="{col}"{tf}>{esc(tr(s))}</text>'


# ------------------------------------------------------------------ décors
def room(wall, floor='#D9C9A8'):
    return f'<rect width="{PW}" height="{PH}" fill="{wall}"/><rect x="0" y="{GY}" width="{PW}" height="{PH - GY}" fill="{floor}"/><line x1="0" y1="{GY}" x2="{PW}" y2="{GY}" stroke="{K}" stroke-width="{SW}"/>'


def window(x, y, w, h, sky, inner=''):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{sky}"{a()}/>{inner}'
            f'<path d="M{x + w / 2} {y} V{y + h} M{x} {y + h / 2} H{x + w}" stroke="{K}" stroke-width="{SW + 2}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none"{a()}/>')


def skyline(x, y, w, h, dark=False):
    cols = ['#6E8BA8', '#8FA9C4', '#5E7A96'] if not dark else ['#1B2340', '#232C4D', '#151B33']
    s, bx, i = '', x, 0
    while bx < x + w:
        bw = 40 + (i * 23) % 40
        bh = h * (0.4 + ((i * 37) % 50) / 100)
        s += f'<rect x="{bx}" y="{y + h - bh:.0f}" width="{min(bw, x + w - bx)}" height="{bh:.0f}" fill="{cols[i % 3]}"/>'
        if dark:
            s += ''.join(f'<rect x="{bx + 8 + k * 14}" y="{y + h - bh + 12 + j * 20:.0f}" width="6" height="8" fill="#F6C85F"/>' for k in range(2) for j in range(2) if (i + k + j) % 3 == 0)
        bx += bw
        i += 1
    return s


def bedroom(night=True):
    sky = '#1F2747' if night else '#BFE0F2'
    inner = '<circle cx="1420" cy="110" r="22" fill="#F0CB5E"/>' if night else '<circle cx="1440" cy="120" r="30" fill="#F6C85F"/>'
    return room('#F6EBD9', '#E2C9A2') + window(1300, 60, 260, 200, sky, inner)


def office(night=False):
    s = room('#2E3550' if night else '#EEF1F4', '#B9B2A4' if not night else '#4A4E63')
    s += window(1180, 50, 460, 250, '#141A3A' if night else '#CFE3EF', skyline(1180, 120, 460, 180, dark=night))
    s += f'<rect x="60" y="80" width="18" height="{GY - 80}" fill="#C9CFD8"/>' if not night else ''
    return s


def street():
    s = f'<rect width="{PW}" height="{PH}" fill="#CFE3EF"/>' + skyline(0, 150, PW, 400)
    s += f'<rect x="0" y="{GY - 30}" width="{PW}" height="{PH - GY + 30}" fill="#B9B2A4"/><line x1="0" y1="{GY - 30}" x2="{PW}" y2="{GY - 30}" stroke="{K}" stroke-width="{SW}"/>'
    return s


def gym():
    s = room('#E6DDD0', '#C9B79C')
    s += f'<line x1="1450" y1="0" x2="1450" y2="140" stroke="{K}" stroke-width="5"/><rect x="1410" y="140" width="80" height="230" rx="34" fill="#E63946"{a()}/>'
    s += f'<rect x="80" y="300" width="300" height="14" fill="#6B4129"{a()}/>' + ''.join(f'<rect x="{x}" y="270" width="22" height="34" rx="5" fill="{K}"/>' for x in (110, 170, 230, 290))
    return s


def home():
    s = room('#F3E9D8', '#CDB892') + window(1260, 60, 300, 200, '#1F2747', '<circle cx="1500" cy="110" r="18" fill="#F0CB5E"/>')
    s += f'<rect x="80" y="60" width="160" height="120" fill="#E3A23E"{a()}/><path d="M100 160 L150 100 L190 140 L220 110" fill="none" stroke="{K}" stroke-width="3"/>'
    return s


def stairs_door(nxt, x0=700):
    return (f'<rect width="{PW}" height="{PH}" fill="#E8E6F2"/>'
            + ''.join(f'<rect x="{x0 + i * 120}" y="{GY - (i + 1) * 70}" width="{1728 - x0 - i * 120}" height="70" fill="#C9A06A"{a()}/>' for i in range(5))
            + f'<rect x="1440" y="{GY - 590}" width="160" height="240" rx="10" fill="{nxt}"{a()}/><path d="M1440 {GY - 590} L1520 {GY - 560} V{GY - 330} L1440 {GY - 350}Z" fill="#FFF4D0" opacity="0.8"/>')


# ------------------------------------------------------------------ pictos des rubriques de la fiche
ICON = {
    'vision': 'M-20 0 Q0 -16 20 0 Q0 16 -20 0Z M-6 0 a6 6 0 1 0 12 0 a6 6 0 1 0 -12 0',
    'moteur': 'M0 20 Q-16 10 -10 -6 Q-6 2 -2 0 Q-6 -12 4 -20 Q4 -8 12 -2 Q18 12 0 20Z',
    'argent': 'M-16 0 a16 16 0 1 0 32 0 a16 16 0 1 0 -32 0 M-6 -6 H6 M-6 0 H4 M0 -10 V10',
    'rel': 'M-18 18 Q-18 4 -8 4 Q2 4 2 18 M-14 -4 a6 6 0 1 0 12 0 a6 6 0 1 0 -12 0 M2 18 Q2 6 10 6 Q18 6 18 18 M4 -2 a5 5 0 1 0 10 0 a5 5 0 1 0 -10 0',
    'corps': 'M0 16 L-16 0 Q-22 -12 -10 -16 Q-2 -16 0 -8 Q2 -16 10 -16 Q22 -12 16 0Z',
    'resp': 'M-18 0 a18 18 0 1 0 36 0 a18 18 0 1 0 -36 0 M-18 0 H18 M0 -18 Q-10 0 0 18 M0 -18 Q10 0 0 18',
    'piege': 'M-14 -2 H14 V18 H-14Z M-9 -2 V-10 Q0 -22 9 -10 V-2',
    'passage': 'M-18 18 H-6 V6 H6 V-6 H18 V-18',
}
RUB_LABEL = {
    'fr': dict(vision='Vision', moteur='Moteur', argent='Argent', rel='Relations', corps='Corps', resp='Responsabilité', piege='Piège', passage='Passage'),
    'ru': dict(vision='Взгляд', moteur='Двигатель', argent='Деньги', rel='Отношения', corps='Тело', resp='Ответственность', piege='Ловушка', passage='Переход'),
    'en': dict(vision='Outlook', moteur='Drive', argent='Money', rel='Relationships', corps='Body', resp='Responsibility', piege='Trap', passage='Way up'),
}

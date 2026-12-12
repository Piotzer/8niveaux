"""Portage Python de anim/lignec.js : tête, visage et badge en ligne claire, pour les vidéos « histoire »."""
import math

INK = '#2B2D42'
LV = ['#18203A', '#252D5C', '#3D3474', '#6A3A7C', '#A2456E', '#C2505A', '#E88A47', '#F2C14E']


def S(w=4):
    return f'stroke="{INK}" stroke-width="{w:.1f}" stroke-linejoin="round" stroke-linecap="round"'


HAIR = {
    'short': [(-1.045, -.18), (-1.09, -1.18), (-.09, -1.23), (.909, -1.27), (1.045, -.27), (.818, -.82), (.364, -.86), (-.18, -.95), (-.545, -.64), (-.909, -.545), (-1.045, -.18)],
    'curly': [(-1.045, -.09), (-1.18, -1.0), (-.545, -1.23), (-.36, -1.545), (0, -1.36), (.36, -1.59), (.636, -1.27), (1.18, -1.09), (1.045, -.09), (.909, -.545), (.636, -.68),
              (.4545, -.4545), (.18, -.68), (-.09, -.4545), (-.36, -.68), (-.636, -.4545), (-.818, -.636), (-1.0, -.4545), (-1.045, -.09)],
    'bun': [(-1.045, -.09), (-1.09, -1.09), (0, -1.136), (1.09, -1.09), (1.045, -.09), (.818, -.727), (.09, -.818), (-.4545, -.818), (-.818, -.545), (-1.0, -.364), (-1.045, -.09)],
    'long': [(-1.02, .35), (-1.1, -1.12), (0, -1.08), (1.1, -1.12), (1.02, .35), (.88, -.5), (0, -.72), (-.88, -.5), (-1.02, .35)],
}


def hair_path(kind, cx, cy, R):
    p = HAIR[kind]
    P = lambda q: f'{cx + q[0] * R:.1f} {cy + q[1] * R:.1f}'
    d = f'M{P(p[0])}'
    for i in range(1, len(p) - 1, 2):
        d += f' Q{P(p[i])} {P(p[i + 1])}'
    return d + 'Z'


def head(cx, cy, r=50, skin='#F5C9A3', hair='short', hc='#3D2B22'):
    R = r * .96
    g = ''
    if hair == 'bun':
        g += f'<circle cx="{cx:.1f}" cy="{cy - 1.3 * R:.1f}" r="{.42 * R:.1f}" fill="{hc}" {S()}/>'
    if hair == 'long':
        g += f'<path d="M{cx - 1.08 * R:.1f} {cy - .2 * R:.1f} L{cx - 1.12 * R:.1f} {cy + 1.5 * R:.1f} Q{cx:.1f} {cy + 1.7 * R:.1f} {cx + 1.12 * R:.1f} {cy + 1.5 * R:.1f} L{cx + 1.08 * R:.1f} {cy - .2 * R:.1f}Z" fill="{hc}" {S()}/>'
    for s in (-1, 1):
        g += f'<ellipse cx="{cx + s * r * .97:.1f}" cy="{cy + r * .1:.1f}" rx="{r * .14:.1f}" ry="{r * .2:.1f}" fill="{skin}" {S()}/>'
    g += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{R:.1f}" ry="{r * 1.04:.1f}" fill="{skin}" {S()}/>'
    g += f'<path d="{hair_path(hair, cx, cy, R)}" fill="{hc}" {S()}/>'
    if hair == 'short':
        g += (f'<path d="M{cx - .36 * R:.1f} {cy - 1.08 * R:.1f} Q{cx + .05 * R:.1f} {cy - 1.22 * R:.1f} {cx + .5 * R:.1f} {cy - 1.08 * R:.1f}" '
              f'fill="none" stroke="#6E5240" stroke-width="{r * .08:.1f}" stroke-linecap="round"/>')
    return g


BROWS = {'neutral': (0, 0), 'smile': (0, -1), 'calm': (1, 1), 'closed': (2, 2), 'talk': (-1, -1), 'startled': (-7, -7), 'up': (-3, -3),
         'proud': (3, -3), 'think': (2, -5), 'worried': (-5, 3), 'sad': (-5, 3), 'tired': (2, 2), 'clench': (5, -1), 'open': (-2, -2)}


def face(cx, cy, mode='neutral', ex=0, r=50, brow=0.0, skin='#F5C9A3', closed=False, mw=9, mh=8, mouth=True):
    k = r / 50
    X = cx + ex
    ey = cy - 6 * k + (-7 * k if mode == 'up' else 0)
    d = 16 * k
    g = ''
    if mode == 'closed' or closed:
        for s in (-1, 1):
            g += f'<path d="M{X + s * d - 8 * k:.1f} {ey:.1f} q{8 * k:.1f} {7 * k:.1f} {16 * k:.1f} 0" fill="none" {S(4 * k)}/>'
    elif mode == 'startled':
        for s in (-1, 1):
            g += f'<circle cx="{X + s * d:.1f}" cy="{ey:.1f}" r="{10 * k:.1f}" fill="#fff" {S(3.5 * k)}/><circle cx="{X + s * d + 1.5 * k:.1f}" cy="{ey:.1f}" r="{4.5 * k:.1f}" fill="{INK}"/>'
    else:
        for s in (-1, 1):
            x = X + s * d
            g += f'<ellipse cx="{x:.1f}" cy="{ey:.1f}" rx="{6.2 * k:.1f}" ry="{7.8 * k:.1f}" fill="{INK}"/><circle cx="{x + 2.2 * k:.1f}" cy="{ey - 3 * k:.1f}" r="{2.2 * k:.1f}" fill="#fff"/>'
        if mode == 'tired':
            for s in (-1, 1):
                x = X + s * d
                g += (f'<path d="M{x - 9 * k:.1f} {ey - 9 * k:.1f} h{18 * k:.1f} v{8 * k:.1f} q{-9 * k:.1f} {-4 * k:.1f} {-18 * k:.1f} 0z" fill="{skin}"/>'
                      f'<path d="M{x - 8 * k:.1f} {ey - 1 * k:.1f} q{8 * k:.1f} {-4 * k:.1f} {16 * k:.1f} 0" fill="none" {S(3.5 * k)}/>')
    by = cy - 26 * k + (-5 * k if mode == 'up' else 0)
    b0, b1 = BROWS.get(mode, (0, 0))
    bi, bo = b0 + 6 * brow * k, b1 - 3 * brow * k
    g += f'<path d="M{X - d - 9 * k:.1f} {by + bo * k:.1f} Q{X - d:.1f} {by - 4 * k + (bi + bo) * k / 2:.1f} {X - d + 9 * k:.1f} {by + bi * k:.1f}" fill="none" {S(4 * k)}/>'
    g += f'<path d="M{X + d - 9 * k:.1f} {by + bi * k:.1f} Q{X + d:.1f} {by - 4 * k + (bi + bo) * k / 2:.1f} {X + d + 9 * k:.1f} {by + bo * k:.1f}" fill="none" {S(4 * k)}/>'
    g += f'<path d="M{X + k:.1f} {cy + 2 * k:.1f} q{6 * k:.1f} {6 * k:.1f} {-k:.1f} {10 * k:.1f}" fill="none" {S(3.2 * k)}/>'
    for s in (-1, 1):
        g += f'<ellipse cx="{cx + s * 29 * k + ex * .5:.1f}" cy="{cy + 14 * k:.1f}" rx="{7.5 * k:.1f}" ry="{4.5 * k:.1f}" fill="#F08A8A" opacity=".32"/>'
    my = cy + 25 * k
    M = {
        'neutral': f'<path d="M{X - 8 * k:.1f} {my:.1f} q{8 * k:.1f} {2 * k:.1f} {16 * k:.1f} 0" fill="none" {S(3.6 * k)}/>',
        'smile': f'<path d="M{X - 13 * k:.1f} {my - 3 * k:.1f} q{13 * k:.1f} {13 * k:.1f} {26 * k:.1f} 0" fill="none" {S(3.8 * k)}/>',
        'calm': f'<path d="M{X - 10 * k:.1f} {my - k:.1f} q{10 * k:.1f} {7 * k:.1f} {20 * k:.1f} 0" fill="none" {S(3.6 * k)}/>',
        'talk': f'<ellipse cx="{X:.1f}" cy="{my:.1f}" rx="{8.5 * k:.1f}" ry="{6.5 * k:.1f}" fill="#7A2B2B" {S(3 * k)}/>',
        'startled': f'<ellipse cx="{X:.1f}" cy="{my + k:.1f}" rx="{8 * k:.1f}" ry="{10 * k:.1f}" fill="#7A2B2B" {S(3 * k)}/>',
        'proud': f'<path d="M{X - 11 * k:.1f} {my:.1f} q{11 * k:.1f} {7 * k:.1f} {22 * k:.1f} {-5 * k:.1f}" fill="none" {S(3.8 * k)}/>',
        'think': f'<path d="M{X - 4 * k:.1f} {my + k:.1f} h{13 * k:.1f}" fill="none" {S(3.6 * k)}/>',
        'worried': f'<path d="M{X - 10 * k:.1f} {my + 4 * k:.1f} q{10 * k:.1f} {-8 * k:.1f} {20 * k:.1f} 0" fill="none" {S(3.6 * k)}/>',
        'sad': f'<path d="M{X - 11 * k:.1f} {my + 5 * k:.1f} q{11 * k:.1f} {-10 * k:.1f} {22 * k:.1f} 0" fill="none" {S(3.6 * k)}/>',
        'tired': f'<path d="M{X - 9 * k:.1f} {my + 3 * k:.1f} q{9 * k:.1f} {-6 * k:.1f} {18 * k:.1f} 0" fill="none" {S(3.6 * k)}/>',
        'open': f'<ellipse cx="{X:.1f}" cy="{my:.1f}" rx="{mw * k:.1f}" ry="{mh * k:.1f}" fill="#7A2B2B" {S(3 * k)}/>',
    }
    M['closed'] = M['calm']
    M['up'] = f'<circle cx="{X:.1f}" cy="{my:.1f}" r="{5.5 * k:.1f}" fill="#7A2B2B" {S(3 * k)}/>'
    if mouth:
        g += M.get(mode, M['neutral'])
    return g


def _pt(r, a):
    t = math.radians(a - 90)
    return r * math.cos(t), r * math.sin(t)


def _sector(r1, r2, a1, a2):
    x1, y1 = _pt(r2, a1); x2, y2 = _pt(r2, a2); x3, y3 = _pt(r1, a2); x4, y4 = _pt(r1, a1)
    return f'M{x1:.1f} {y1:.1f}A{r2} {r2} 0 0 1 {x2:.1f} {y2:.1f}L{x3:.1f} {y3:.1f}A{r1} {r1} 0 0 0 {x4:.1f} {y4:.1f}Z'


PIC = [
    lambda c: f'<text x="0" y="4.5" text-anchor="middle" font-family="Poppins,sans-serif" font-weight="800" font-size="11" fill="{c}">Zz</text>',
    lambda c: f'<path d="M-6 6 L7 -7 M-7 0 L0 7" stroke="{c}" stroke-width="2.6" stroke-linecap="round"/><circle cx="-8" cy="8" r="1.8" fill="{c}"/>',
    lambda c: f'<rect x="-7" y="2" width="14" height="4" rx="1" fill="{c}"/><rect x="-5" y="-3" width="12" height="4" rx="1" fill="{c}"/><rect x="-7" y="-8" width="12" height="4" rx="1" fill="{c}"/>',
    lambda c: f'<circle cx="0" cy="-6" r="2.2" fill="none" stroke="{c}" stroke-width="2"/><path d="M0 -4 L0 7 M-4 -1 L4 -1 M-7 2 Q0 11 7 2" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/>',
]


def badge(n, x, y, s=.5):
    p = [1 if i + 1 < n else 2 if i + 1 == n else 0 for i in range(8)]
    d, G, DW = n - 1, 2, 64
    OW = (180 - 7 * G - DW) / 7
    a = -90
    o = f'<g transform="translate({x:.1f} {y:.1f}) scale({s})"><path d="M-40 0 A40 40 0 0 1 40 0 Z" fill="#fff" {S(2.6)}/>'
    for i, v in enumerate(p):
        w = DW if i == d else OW
        r2 = 36 if i == d else 30
        path = _sector(9, r2, a, a + w)
        if v == 2:
            o += f'<path d="{path}" fill="{LV[i]}" stroke="{INK}" stroke-width="1.4"/>'
        elif v == 1:
            o += f'<path d="{path}" fill="{LV[i]}" fill-opacity=".28"/>'
        else:
            o += f'<path d="{path}" fill="none" stroke="#d3cfda" stroke-width="1"/>'
        if i == d:
            cx, cy = _pt(22, a + w / 2)
            o += f'<g transform="translate({cx:.1f} {cy:.1f}) scale(1.05)">{PIC[i]("#fff")}</g>'
        a += w + G
    return o + '</g>'

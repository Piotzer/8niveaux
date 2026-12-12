"""Vidéos « histoire + fiche » : python3 build.py <niveau> <version v90|v30> <langue>...

Pour chaque langue : met en page chaque scène (panneau d'histoire, légende, fiche des 8 rubriques en dessous),
photographie les états dans le navigateur, les enchaîne en fondus, puis pose chaque musique :
video/n<N>-histoire-<langue>-<musique>.mp4 (1 min 30) ou video/n<N>-fiche-<langue>-<musique>.mp4 (30 s).
"""
import importlib, json, os, subprocess, sys, tempfile

from playwright.sync_api import sync_playwright

import base as B
import lc

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RUBS = ['vision', 'moteur', 'argent', 'rel', 'corps', 'resp', 'piege', 'passage']
FPS, XF = 30, 0.3


def css(level, lang):
    c = lc.LV[level - 1]
    F = B.FONTS[lang]
    return f"""
*{{box-sizing:border-box;margin:0}}
body{{width:1920px;height:1080px;overflow:hidden;background:#F6EBD9;font-family:{F}}}
.st{{position:absolute;inset:0;display:none;background:#F6EBD9}}
.st.on{{display:block}}
.panel{{position:absolute;left:96px;top:36px;width:1728px;height:640px;border:6px solid {lc.INK};border-radius:16px;overflow:hidden;background:#FFF}}
.panel svg{{display:block}}
.cap{{position:absolute;left:122px;top:58px;max-width:1080px;background:#FFF8DC;border:4px solid {lc.INK};border-radius:10px;padding:12px 22px;font:700 34px/1.2 {F};color:{lc.INK}}}
.tag{{position:absolute;right:122px;top:60px;display:flex;align-items:center;gap:12px;background:{c};color:#FFF6EC;border:4px solid {lc.INK};border-radius:40px;padding:8px 24px 8px 10px;font:700 26px {F}}}
.tag i{{width:40px;height:40px;border-radius:50%;background:#F2C14E;display:grid;place-items:center;font-style:normal;color:{lc.INK};font:800 24px {F};border:3px solid {lc.INK}}}
.band{{position:absolute;left:96px;top:700px;width:1728px;display:grid;grid-template-columns:repeat(4,1fr);gap:18px}}
.slot{{height:162px;border:4px dashed #CDB89A;border-radius:14px;padding:12px 16px;display:flex;flex-direction:column;gap:6px}}
.slot .l{{display:flex;align-items:center;gap:10px;font:700 21px {F};letter-spacing:.05em;text-transform:uppercase;color:#A89C8A}}
.slot .p{{font:500 29px/1.15 {F};color:{c}}}
.slot.on{{border:4px solid {lc.INK};background:#FFFFFF}}
.slot.on .l{{color:#B8432F}}
.slot.new{{border-color:#F2C14E;box-shadow:0 0 0 6px #F2C14E66;background:#FFF8E6}}
.title{{position:absolute;left:180px;top:150px;width:1000px;color:#FFF6EC}}
.title .n{{font:800 44px {F};opacity:.85}}
.title h1{{font:800 110px/1.05 {F};margin-top:6px}}
.title .m{{font:600 44px/1.25 {F};margin-top:26px;color:#F2C14E}}
.recap{{position:absolute;left:170px;top:96px;width:1000px}}
.recap h2{{font:800 72px/1.1 {F};color:{c}}}
.recap .dv{{font:600 italic 44px/1.25 {F};color:#B8432F;margin-top:18px}}
.recap .pp{{font:500 36px/1.32 {F};color:#4E4640;margin-top:22px}}
"""


def band(info, lang, filled, new=None):
    out = '<div class="band">'
    for k in RUBS:
        on = k in filled
        icon = (f'<svg width="32" height="32" viewBox="-28 -28 56 56"><path d="{B.ICON[k]}" fill="none" stroke="{"#B8432F" if on else "#A89C8A"}" '
                f'stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/></svg>')
        cls = 'slot' + (' on' if on else '') + (' new' if k == new else '')
        out += f'<div class="{cls}"><div class="l">{icon}{B.RUB_LABEL[lang][k]}</div><div class="p">{B.esc(info["fiche"][k]) if on else ""}</div></div>'
    return out + '</div>'


def frame(level, info, lang, svg, cap, filled, new=None, inner=''):
    tag = f'<div class="tag"><i>{level}</i>{B.esc(info["name"])}</div>'
    capd = f'<div class="cap">{B.esc(cap)}</div>' if cap else ''
    return (f'<div class="st"><div class="panel"><svg width="1728" height="640" viewBox="0 0 {B.PW} {B.PH}" xmlns="http://www.w3.org/2000/svg">{svg}</svg></div>'
            f'{inner}{capd}{tag}{band(info, lang, filled, new)}</div>')


def states(mod, variant, lang):
    B.set_lang(lang, mod.TR)
    SC = mod.scenes()
    plan = mod.plans(SC)[variant]
    info = mod.INFO[lang]
    c = lc.LV[mod.LEVEL - 1]
    hero = B.place(B.man('stand', 'sourire'), 1380, 1.0)
    st, durs = [], []
    # titre : le nom, puis la devise
    for k, d in enumerate(plan['title'][::-1][::-1]):
        show_m = (len(plan['title']) == 1) or k == 1
        title = (f'<div class="title"><div class="n">{B.esc(info["num"])}</div><h1>{B.esc(info["name"])}</h1>'
                 + (f'<div class="m">{B.esc(info["motto"])}</div>' if show_m else '') + '</div>')
        svg = f'<rect width="{B.PW}" height="{B.PH}" fill="{c}"/><circle cx="1380" cy="330" r="250" fill="#FFFFFF" opacity=".08"/>' + hero
        st.append(frame(mod.LEVEL, info, lang, svg, '', [], inner=title).replace('<div class="tag">', '<div class="tag" style="display:none">'))
        durs.append(d)
    filled = []
    for idx, d in plan['items']:
        sc = SC[idx]
        new = None
        if sc['fill']:
            filled.append(sc['fill']); new = sc['fill']
        st.append(frame(mod.LEVEL, info, lang, sc['svg'], B.tr(sc['cap']), list(filled), new)); durs.append(d)
    if plan['resume']:
        st.append(frame(mod.LEVEL, info, lang, SC[plan['items'][-1][0]]['svg'], info['resume'], list(filled))); durs.append(plan['resume'])
    rc = (f'<div class="recap"><h2>{B.esc(info["num"])} · {B.esc(info["name"])}</h2><div class="dv">{B.esc(info["motto"])}</div>'
          f'<div class="pp">{B.esc(info["recap"])}</div></div>')
    st.append(frame(mod.LEVEL, info, lang, f'<rect width="{B.PW}" height="{B.PH}" fill="#FFFAF1"/>' + hero, '', list(filled), inner=rc)); durs.append(plan['recap'])
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{css(mod.LEVEL, lang)}</style></head><body>{"".join(st)}</body></html>'
    return html, durs


def shoot(html, outdir, page):
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, 'states.html')
    open(path, 'w').write(html)
    page.goto('file://' + path)
    page.evaluate('document.fonts.ready')
    n = page.evaluate('document.querySelectorAll(".st").length')
    files = []
    for i in range(n):
        page.evaluate(f'document.querySelectorAll(".st").forEach((e,j)=>e.classList.toggle("on",j==={i}))')
        f = os.path.join(outdir, f'{i:03d}.png')
        page.screenshot(path=f)
        files.append(f)
    return files


def assemble(files, durs, out):
    """images fixes enchaînées en fondus de XF secondes, par paquets de 8"""
    work = os.path.dirname(files[0])
    segs, CH = [], 8
    enc = ['-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
    for c0 in range(0, len(files), CH):
        ds, ims = durs[c0:c0 + CH], files[c0:c0 + CH]
        k = len(ds)
        args = ['ffmpeg', '-y', '-v', 'error']
        for im in ims:
            args += ['-framerate', str(FPS), '-i', im]
        fl = [f'[{i}]loop=-1:1:0,trim=duration={d + (XF if i < k - 1 else 0):.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=1/{FPS}[v{i}]' for i, d in enumerate(ds)]
        cur, off = 'v0', 0.0
        for i in range(1, k):
            off += ds[i - 1]
            fl.append(f'[{cur}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]')
            cur = f'x{i}'
        fl.append(f'[{cur}]trim=duration={sum(ds):.3f}[out]')
        seg = os.path.join(work, f'seg{c0:03d}.mp4')
        subprocess.run(args + ['-filter_complex', ';'.join(fl), '-map', '[out]'] + enc + [seg], check=True)
        segs.append(seg)
    lst = os.path.join(work, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{s}'\n" for s in segs))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)


def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


def music(level, variant, style, T, work):
    """une piste de T secondes : le thème court pour 30 s ; pour 1 min 30, le début d'une version longue fondu dans sa fin"""
    if variant == 'v30':
        src = os.path.join(ROOT, 'musique/ecoute/audio' if style == 'escalier' else 'audio', f'n{level}-30s.mp3' if style == 'escalier' else f'n{level}-steppe-30s.mp3')
        return ['-i', src], f'[1]atrim=0:{T:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={T - 1.2:.3f}:d=1.2[a]'
    if style == 'escalier':
        src = os.path.join(ROOT, 'musique/ecoute/audio', f'n{level}-long.mp3')
    else:                       # pas de version longue « steppe » : la piste de 30 s enchaînée quatre fois
        one = os.path.join(ROOT, 'audio', f'n{level}-steppe-30s.mp3')
        src = os.path.join(work, 'steppe-long.wav')
        subprocess.run(['ffmpeg', '-y', '-v', 'error'] + sum((['-i', one] for _ in range(4)), []) + ['-filter_complex',
                        '[0][1]acrossfade=d=2[a1];[a1][2]acrossfade=d=2[a2];[a2][3]acrossfade=d=2[a]', '-map', '[a]', src], check=True)
    d, tail, xa = dur(src), 20.0, 4.0
    head = T - tail + xa
    af = (f'[1]atrim=0:{head:.3f},asetpts=PTS-STARTPTS[h];[2]atrim={d - tail:.3f}:{d:.3f},asetpts=PTS-STARTPTS[t];'
          f'[h][t]acrossfade=d={xa}:c1=tri:c2=tri,afade=t=in:d=1,afade=t=out:st={T - 2.5:.3f}:d=2.5[a]')
    return ['-i', src, '-i', src], af


def main():
    level, variant, langs = int(sys.argv[1]), sys.argv[2], sys.argv[3:]
    mod = importlib.import_module(f'n{level}')
    name = 'histoire' if variant == 'v90' else 'fiche'
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        page = b.new_page(viewport={'width': 1920, 'height': 1080})
        for lang in langs:
            work = tempfile.mkdtemp(prefix=f'h{level}{variant}{lang}-')
            html, durs = states(mod, variant, lang)
            files = shoot(html, work, page)
            silent = os.path.join(work, 'silent.mp4')
            assemble(files, durs, silent)
            T = sum(durs)
            for style in ('steppe', 'escalier'):
                ins, af = music(level, variant, style, T, work)
                out = os.path.join(ROOT, 'video', f'n{level}-{name}-{lang}-{style}.mp4')
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', silent] + ins + ['-filter_complex', af, '-map', '0:v', '-map', '[a]',
                                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True)
            print(level, variant, lang, f'{T:.1f} s', len(files), 'images', work, flush=True)
        b.close()


if __name__ == '__main__':
    main()

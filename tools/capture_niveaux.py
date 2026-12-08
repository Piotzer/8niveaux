"""Filme les vidéos 2 à 8 dans une langue et les pose sur chaque musique.

    python tools/capture_niveaux.py ru 2 3 4   -> video/n<N>-ru-<style>.mp4
Pour le français, l'image d'origine (video/n<N>.mp4) est reprise telle quelle.
"""
import pathlib, subprocess, sys
from playwright.sync_api import sync_playwright

FPS, SIZE, D = 30, 1080, 30.0
ROOT = pathlib.Path(__file__).resolve().parent.parent
lang, levels = sys.argv[1], sys.argv[2:]
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": SIZE, "height": SIZE})
    for n in levels:
        pg.goto((ROOT / f"anim/niveaux/niveau{n}_30s.html").as_uri() + f"?capture&lang={lang}")
        pg.evaluate("document.fonts.ready")
        silent = ROOT / f"video/n{n}-{lang}.silent.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                               "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                               "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
        for i in range(int(D * FPS)):
            pg.evaluate(f"render({i / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
        ff.stdin.close(); ff.wait()
        for st in ("steppe", "escalier"):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(ROOT / f"audio/n{n}-{st}-30s.mp3"),
                            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                            "-movflags", "+faststart", str(ROOT / f"video/n{n}-{lang}-{st}.mp4")], check=True)
        silent.unlink()
        print(lang, n, "ok", flush=True)
    b.close()

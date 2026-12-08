"""Filme l'animation du niveau 1 dans chaque langue et la pose sur chaque musique.

    python tools/capture.py fr ru en   -> video/n1-<langue>-<style>.mp4
"""
import pathlib, subprocess, sys
from playwright.sync_api import sync_playwright

FPS, SIZE, D = 30, 1080, 30.0
HERE = pathlib.Path(__file__).resolve().parent
STYLES = ["steppe", "escalier"]
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": SIZE, "height": SIZE})
    pg.goto((HERE / "capture.html").as_uri())
    pg.evaluate("document.fonts.ready")
    for lang in sys.argv[1:]:
        silent = HERE.parent / f"video/n1-{lang}.silent.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                               "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                               "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
        for i in range(int(D * FPS)):
            pg.evaluate(f"N1.render(document.getElementById('s'), {i / FPS}, '{lang}')")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
        ff.stdin.close(); ff.wait()
        for st in STYLES:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(HERE.parent / f"audio/n1-{st}-30s.mp3"),
                            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                            "-movflags", "+faststart", str(HERE.parent / f"video/n1-{lang}-{st}.mp4")], check=True)
        silent.unlink()
        print(lang, "ok", flush=True)
    b.close()

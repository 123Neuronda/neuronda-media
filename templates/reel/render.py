import subprocess, sys
from playwright.sync_api import sync_playwright
html, out, dur, fps = sys.argv[1], sys.argv[2], float(sys.argv[3]), 25
seed = sys.argv[4] if len(sys.argv) > 4 else "1"
import os
music = out + ".music.wav"
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "music.py"), music, str(dur), seed], check=True)
ff = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate",str(fps),"-i","-",
    "-i",music,"-shortest",
    "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",out],
    stdin=subprocess.PIPE)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file://"+html); pg.wait_for_timeout(800)
    for i in range(int(dur*fps)):
        pg.evaluate(f"render({i/fps})")
        ff.stdin.write(pg.screenshot(type="jpeg", quality=88))
    b.close()
ff.stdin.close(); ff.wait()
os.remove(music)
print(out)

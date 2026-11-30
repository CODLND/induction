"""Render a seamless 8-second idle loop of masked Mdm Chen from five stills.

Stills (same framing, in tools/realistic-stills/): 3.webp base (eyes open), 4.webp blink (eyes closed),
5/6/7.webp three small mask/jaw positions, used for breathing. Every motion is periodic over the loop
length, so the last frame runs straight into the first and the video loops with no visible cut.
Needs Python with numpy and Pillow, and ffmpeg.
Usage (from the repo root): python3 tools/render_realistic_loop.py tools/realistic-stills realistic/listening.mp4
"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
FPS, SECONDS = 30, 8
N = FPS * SECONDS

def load(i):
    return np.asarray(Image.open(f"{src}/{i}.webp").convert("RGB")).astype(np.float32)

base, blink = load(3), load(4)
ladder = [base, load(5), load(6), load(7)]  # increasing mask movement

def region_mask(img, grow=17, soften=10):
    """Soft mask of where img differs from base."""
    d = np.abs(img - base).mean(2)
    m = Image.fromarray(((d > 10) * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(soften))
    return (np.asarray(m).astype(np.float32) / 255.0)[..., None]

mouth_m = np.maximum.reduce([region_mask(x) for x in ladder[1:]])
eyes_m = region_mask(blink)

def smooth(x):  # ease in/out, 0..1
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def blink_amount(t, t0):
    """Eyelids: close in 80 ms, hold 40 ms, open in 150 ms."""
    dt = (t - t0) % SECONDS
    if dt < 0.08: return smooth(dt / 0.08)
    if dt < 0.12: return 1.0
    if dt < 0.27: return 1.0 - smooth((dt - 0.12) / 0.15)
    return 0.0

BLINKS = [1.4, 5.9]
DEPTH = 1.0  # average breathing depth (was 2.25)

ff = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{base.shape[1]}x{base.shape[0]}",
     "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
     "-movflags", "+faststart", out], stdin=subprocess.PIPE)

for n in range(N):
    t = n / FPS
    # breathing: two breaths per loop (4 s each), the second a little deeper.
    # DEPTH sets how far into the mask stills it goes (0 = none, 3 = the most-moved still); kept shallow
    # because deeper breaths read as the head bobbing up and down.
    breath = (1 - np.cos(2 * np.pi * t / 4)) / 2
    depth = DEPTH + 0.2 * np.cos(2 * np.pi * t / SECONDS)
    p = min(2.999, breath * depth)
    i, f = int(p), p - int(p)
    lower = ladder[i] * (1 - f) + ladder[i + 1] * f
    frame = base * (1 - mouth_m) + lower * mouth_m
    b = max(blink_amount(t, t0) for t0 in BLINKS)
    if b > 0:
        frame = frame * (1 - eyes_m * b) + blink * (eyes_m * b)
    ff.stdin.write(np.clip(frame + 0.5, 0, 255).astype(np.uint8).tobytes())

ff.stdin.close()
ff.wait()
print("wrote", out, N, "frames")

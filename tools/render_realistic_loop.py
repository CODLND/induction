"""Render a seamless 8-second idle loop of masked Mdm Chen from five stills.

Stills (same framing, in tools/realistic-stills/): 3.webp base (eyes open), 4.webp blink (eyes closed),
5/6/7.webp three small mask/jaw positions, used for breathing. Every motion is periodic over the loop
length, so the last frame runs straight into the first and the video loops with no visible cut.
Background: if person-alpha.png (her cut-out mask) and background.jpg (a blurred HDB room, made by
tools/paint_blurred_hdb_background.py) are in the stills folder, she is placed in front of that room, like a
video call's background blur. The mask was made once with MediaPipe's selfie segmentation model; all stills
share the same pose, so one mask fits every frame.
Needs Python with numpy and Pillow, and ffmpeg.
Usage (from the repo root): python3 tools/render_realistic_loop.py tools/realistic-stills realistic/listening.mp4
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
POSTER = os.path.join(os.path.dirname(out), "base.jpg")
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

# optional background replacement
import os
alpha_path, bg_path = f"{src}/person-alpha.png", f"{src}/background.jpg"
if os.path.exists(alpha_path) and os.path.exists(bg_path):
    person_a = (np.asarray(Image.open(alpha_path)).astype(np.float32) / 255.0)[..., None]
    room = np.asarray(Image.open(bg_path).convert("RGB")).astype(np.float32)
    wall = np.median(base[person_a[..., 0] < 0.01], axis=0)  # the plain wall colour in the stills
else:
    person_a = room = wall = None

def lift(img, k):
    """Stretch an image upwards from its bottom edge by factor (1 + k): her shoulders and head rise as she
    breathes in, while the bottom of the frame stays put (so no gap opens up under her)."""
    if k == 0:
        return img
    h, w = img.shape[:2]
    y0 = h - 1
    coeffs = (1, 0, 0, 0, 1 / (1 + k), y0 - y0 / (1 + k))
    chans = [np.asarray(Image.fromarray(img[..., c]).transform((w, h), Image.AFFINE, coeffs, resample=Image.BICUBIC))
             for c in range(img.shape[2])]
    return np.stack(chans, axis=2)

def place_in_room(frame, rise=0.0):
    """Put her in front of the blurred room, removing the wall colour that bleeds into her edges.
    rise: how far (0-1) she is through a breath in, which lifts her slightly against the still room."""
    if person_a is None:
        return frame
    a = np.maximum(person_a, 0.02)
    fg = np.where(person_a > 0.02, (frame - (1 - person_a) * wall) / a, frame)
    fg = np.clip(fg, 0, 255).astype(np.float32)
    k = RISE * rise
    fg, pa = lift(fg, k), lift(person_a.astype(np.float32), k)
    return fg * pa + room * (1 - pa)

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
DEPTH = 1.9  # average breathing depth under the mask: 2.25 looked like bobbing, 1.0 was too subtle to see
RISE = 0.0045  # breathing lift: the top of her head rises about 3 px (in the 1344x768 video) on each breath in

ff = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{base.shape[1]}x{base.shape[0]}",
     "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-g", str(N),
     # same quality on every frame and no B-frames, so the last frame matches the first when it loops
     "-x264-params", "ipratio=1.0:pbratio=1.0:bframes=0", "-pix_fmt", "yuv420p",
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
    frame = place_in_room(frame, breath)
    if n == 0:  # the still shown while the video loads
        Image.fromarray(np.clip(frame + 0.5, 0, 255).astype(np.uint8)).save(POSTER, quality=90)
    ff.stdin.write(np.clip(frame + 0.5, 0, 255).astype(np.uint8).tobytes())

ff.stdin.close()
ff.wait()
print("wrote", out, N, "frames")

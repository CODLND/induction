"""Paint a simple HDB living room and blur it heavily, like a video call's background blur.

Usage (from the repo root): python3 tools/paint_blurred_hdb_background.py tools/realistic-stills/background.jpg
Then re-render the loop with tools/render_realistic_loop.py. Any 1344x768 room photo (e.g. from Krea), blurred,
can replace background.jpg instead."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = 1344, 768
im = Image.new("RGB", (W, H))
d = ImageDraw.Draw(im)
# warm wall, lighter towards the window on the right
for x in range(W):
    k = x / W
    c = tuple(int(a + (b - a) * k ** 1.6) for a, b in zip((214, 199, 176), (238, 230, 214)))
    d.line([(x, 0), (x, H)], fill=c)
# ceiling shadow and skirting
d.rectangle([0, 0, W, 40], fill=(200, 188, 168))
# window with daylight, grilles and a curtain
d.rectangle([985, 70, 1344, 540], fill=(250, 251, 247))
d.rectangle([1000, 85, 1344, 360], fill=(214, 232, 240))            # sky
d.rectangle([1000, 300, 1344, 525], fill=(229, 233, 226))           # opposite block, pale
for gx in range(1010, 1344, 46):
    d.rectangle([gx, 85, gx + 7, 525], fill=(196, 196, 188))         # grille bars
d.rectangle([1000, 300, 1344, 306], fill=(196, 196, 188))
d.rectangle([930, 50, 1010, 600], fill=(201, 183, 150))             # curtain
# framed photo and wall calendar on the left wall
d.rectangle([110, 150, 270, 290], fill=(92, 70, 52)); d.rectangle([122, 162, 258, 278], fill=(178, 160, 132))
d.rectangle([330, 120, 430, 260], fill=(246, 243, 236)); d.rectangle([330, 120, 430, 160], fill=(196, 52, 46))
# wooden sideboard with a vase, bottom left
d.rectangle([0, 470, 400, 768], fill=(128, 88, 60)); d.rectangle([0, 470, 400, 490], fill=(146, 104, 72))
d.rectangle([20, 505, 190, 740], fill=(140, 98, 68)); d.rectangle([210, 505, 380, 740], fill=(140, 98, 68))
d.ellipse([250, 380, 310, 475], fill=(120, 150, 180))
for cx, cy, r, col in [(265, 360, 28, (226, 120, 120)), (295, 352, 24, (240, 200, 120)), (280, 335, 22, (226, 120, 120))]:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
# potted plant, bottom right
d.rectangle([1150, 610, 1290, 768], fill=(166, 120, 92))
for cx, cy, rx, ry in [(1220, 540, 110, 90), (1160, 480, 60, 80), (1285, 470, 60, 85), (1220, 420, 55, 70)]:
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(112, 134, 104))
# heavy blur, like a video-call background blur, then a little sensor grain
im = im.filter(ImageFilter.GaussianBlur(22))
a = np.asarray(im).astype(np.float32)
a += np.random.default_rng(7).normal(0, 1.6, a.shape)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(sys.argv[1], quality=92)
print("saved", sys.argv[1])

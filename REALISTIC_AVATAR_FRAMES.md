# Realistic Mdm Chen: making the face frames

How to make the pictures for a realistic version of Mdm Chen in the Call Room, using **Krea** (FLUX.1 Krea) and
**Qwen** (Qwen-Image-Edit) in ComfyUI. Claude then builds the page that animates them.

**How it works.** You make one realistic portrait, then copies of it where *only the mouth* (or only the eyes)
changes. The call room switches between them in time with her voice and blinks her now and then, with a slight
head sway so she never looks frozen. Nothing is generated live, so it costs nothing to run.

> The one rule that makes or breaks this: **every frame must be the same picture except the mouth or eyes.**
> Same size, same framing, same lighting, same hair, same background. If anything else changes, she will
> flicker when she talks.

---

## 1. Make the base portrait (Krea)

**Size:** 1920 × 1080 (16:9). If your workflow needs multiples of 64, use 1344 × 768 and keep it for every frame.

**Prompt** (FLUX Krea works best with plain descriptive sentences):

```
A realistic webcam video-call frame of a kind 93-year-old Singaporean Chinese grandmother, head and
shoulders, centred, looking straight into the camera at eye level. Short permed silver-grey hair, deep
natural wrinkles, warm gentle expression, mouth closed with a soft smile, eyes open. Thin gold-rimmed
round glasses, small jade stud earrings, a light-blue floral samfu-style blouse with a mandarin collar.
Sitting in a tidy HDB flat living room, background softly out of focus: a window with daylight, a wooden
cabinet, a potted plant. Soft even front lighting, natural skin texture, slightly soft webcam look,
photorealistic.
```

**Avoid:** strong side shadows, hands near the face, a tilted head, hair over the mouth, open mouth, heavy
makeup, text or logos.

**Starting settings:** about 28–30 steps, guidance around 3.5–4.5. Generate a batch, then pick the one where:
- she faces the camera squarely, both eyes clearly visible
- the mouth is closed and fully visible (no shadow or hair across it)
- the lighting on the lower face is even (shadows make mouth edits look pasted on)

Save it as **`base.png`**. Note the seed in case you need to regenerate.

> Glasses look lovely but can reflect light differently between edits. If the eye frames come out messy,
> try a version without glasses.

---

## 2. Make the mouth and eye frames (Qwen-Image-Edit)

Load `base.png` into your Qwen-Image-Edit workflow and make one edit at a time, **always starting from
`base.png`** (never from an edited frame, or changes pile up).

**Use a mask if your workflow has one.** Paint a mask over only the mouth and jaw (for the mouth frames), or
only the eyes (for the blink frame). Masking keeps every other pixel identical, which is what stops the
flicker. If you can't mask, the plain edit prompts below usually work; check the result in step 3.

Each prompt starts with the same instruction:

```
Keep the image exactly the same: same person, same face, same hair, same glasses, same clothes, same
lighting, same background, same framing. Change only her mouth: <shape>.
```

| File | `<shape>` to write | Used when she… |
|---|---|---|
| `mouth-1.png` | lips slightly parted, a small gap between the lips | starts or ends a word, speaks quietly |
| `mouth-2.png` | mouth half open as if saying "ah", relaxed jaw | speaks normally |
| `mouth-3.png` | mouth open wide as if saying "ah" loudly, jaw dropped | speaks loudly |
| `mouth-oo.png` | lips rounded and pushed forward as if saying "oo" | rounded sounds |
| `mouth-ee.png` | lips stretched wide as if saying "ee", teeth slightly showing | wide sounds |
| `smile.png` | a warm closed-mouth smile, a little wider than the original | listening, reacting |

For the blink, change the eyes instead of the mouth:

```
Keep the image exactly the same: same person, same face, same hair, same glasses, same clothes, same
lighting, same background, same framing. Change only her eyes: gently closed, as in the middle of a blink.
```

Save it as **`blink.png`**.

**Starting settings:** around 20–30 steps, CFG around 4. With masking, a denoise of about 0.6–0.8 on the
masked area is a good start: lower keeps it closer to the original, higher changes the shape more.

**Tips for an elderly face**
- Natural, slightly worn teeth look right; very white, perfect teeth look fake. Add "natural older teeth"
  if needed, or keep the open shapes showing mostly the dark of the mouth.
- Keep her wrinkles around the mouth. If an edit smooths them out, add "keep the wrinkles around her mouth".
- Small mouth movements look more real than big ones. If `mouth-3` looks dramatic, make it less open.

---

## 3. Check the frames before sending them

1. **Same size:** every file must be exactly the same pixel size as `base.png`.
2. **Flip test:** open `base.png` and `mouth-2.png` in an image viewer and flick quickly between them with the
   arrow keys. Only the mouth should move. If the hair, glasses, background or colours jump, redo that frame
   (use a mask, or lower the denoise).
3. **Talk test:** flick through `base → mouth-1 → mouth-2 → mouth-1 → base → mouth-3 → mouth-2`. It should look
   like talking, not like separate photos.
4. **Blink test:** flick `base → blink → base`. Only the eyelids should change.

It's fine to have imperfect frames: send them anyway and say which ones look off.

---

## 4. What to send back

Put these in one folder, zip it, and share it with Claude (attach it in the chat, or add it to the repo in a
folder such as `realistic/`):

```
base.png        (required)  mouth closed, eyes open
mouth-1.png     (required)  slightly parted
mouth-2.png     (required)  half open "ah"
mouth-3.png     (required)  wide open "ah"
blink.png       (required)  eyes closed
mouth-oo.png    (optional)  rounded "oo"
mouth-ee.png    (optional)  wide "ee"
smile.png       (optional)  listening smile
```

Use PNG (or high-quality JPG), all the same size. Claude will cut out just the mouth and eye areas and layer
them over `base.png`, so small differences elsewhere matter less, but the closer the frames match, the better
it looks.

---

## 5. Optional extra: a listening loop

For more life while she listens, you can render a short **3–5 second video** of her from `base.png` with
small natural movements only: blinking, a slight nod, breathing, no talking. Use whichever image-to-video
workflow you have in ComfyUI. Make the first and last frames match so it loops smoothly, and keep the same
size and framing as `base.png`. Send it as `listening.mp4`. The page can play it while she's quiet and switch to
the mouth frames when she speaks.

---

## A note on faces

Mdm Chen should be an invented person. Don't base her on a photo of a real person (a colleague, a relative, a
public figure) unless that person has agreed to it.

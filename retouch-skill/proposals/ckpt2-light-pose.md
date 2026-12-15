# PROPOSED — Checkpoint 2 "re-shoot": S15 light & set + pose from the Pose Library

Status: **proposal only**. Nothing here changes the current flow. Pat's RETOUCH prompt (Checkpoint 1) stays verbatim.
Undo = ignore this file. Every variable lives in the sheet's CONFIG tab, not in this file.

## Where things live
| What | Where |
|---|---|
| Pose images | Drive folder `_PROPOSED Pose Library - 2026-12-05` (id `1gMfEQ5zYfZ8cqiES6pEDanzG-z9ioDa5`) |
| Pose index, rotation log, variables | Sheet `Pose Library (PROPOSED)` (id `1OJU4x0etE13ZmYMNZQOub4eEGy_C01AW5BLAZk6nyew`): tabs POSES, USAGE, CONFIG |
| How it works (this file + prompt) | this repo, branch `proposed/v2` |

## Flow
1. Checkpoint 1 RETOUCH as today (GPT Image 2, Pat's prompt, sRGB in, colormatch) → Output 1. Face and body are locked here.
2. Checkpoint 2, per angle:
   - angle in CONFIG `pose_angles` (Front-Full, 3/4-Side) → NBP re-shoot, light & set + new pose (prompt A)
   - other angle in CONFIG `ckpt2_angles` (Back) → NBP re-shoot, light & set only (prompt A without the pose lines and Image 3, plus "same pose, camera angle and crop")
   - **Output 1 cropped (subject touches the bottom edge, no feet) → no NBP**, whatever the angle name: Output 1 → `colormatch.py` → `whiten_bg.py`. Free. On cropped input NBP invents legs and shoes, and with a pose ref it can lengthen or swap the garment (Cocoa Quinn 3/4-Side: midi → floor-length, then → ruffle gown from P24's ref). Check with the matte: bottom row of the subject mask = image bottom → cropped. In the test sets Front-3/4 and Close-up are always cropped; 3/4-Side often is.
3. `colormatch.py` against the sRGB original, then whiten (CONFIG `after_steps`).
   Cost per garment: 2 credits per full-body shot (usually 2–3 per garment) on top of checkpoint 1.
4. Append one USAGE row per image.

## Picking a pose (rotation)
- Candidates: POSES rows with `status` in CONFIG `use_statuses`, matching `angle`, `garment_fit` fits the garment, and `has_props = no` when CONFIG `block_props = yes`.
- Drop poses used by the previous `no_repeat_window` garments (USAGE tab). Pick at random from what is left.
- Pose descriptions must not say anything about hair (no "hair swept back", "hair blowing"): the hairstyle belongs to the character. P7 had "Hair swept back by the movement" and let Hanna's ponytail down (Pink Clara Front-Full); fixed 2026-12-15 to "Her hair keeps exactly the style it has in Image 1, moving only slightly with the stride."
  - Fix works on NB3. On NBP the ponytail still came down twice, even with "ignore its person, hair, …" on Image 3, so NBP seems to take the hair from the P7 photo: with NBP, don't pick P7 for characters with tied hair (Hanna).
- New image in the Drive folder with no POSES row → upload to HF, add a `draft` row with a written description; a person sets it to `active`.

## QA (in addition to the RETOUCH QA)
1. Pose matches the description.
2. Face, body proportions, garment and shoes = Output 1.
3. **Nothing from the pose or light refs is worn or held** (seen: feathers + shoulder flower copied from P13).
4. Garment ΔE vs sRGB original < 1 after colormatch; backdrop 255 after whiten.
5. **Hairstyle = the character sheet, in every angle** (loose vs tied, length, parting). Checkpoint 1 now and then copies the original model's ponytail (seen 1 in 68: White Julia Front-3/4, Claire) → rerun that angle (2 credits). Not fixed in Pat's prompt on purpose: rare, QA catches it.

## Prompt A (nano_banana_pro, medias `image_references` = [Output 1, LIGHT & SET ref, POSE photo])
```
<role>
Fashion photographer re-shooting a finished retouch in a new studio and a new pose.
</role>

<input>
Image 1: RETOUCH — person and garment truth: face, hair, skin, body proportions, garment (cut, length, colour, print, details), shoes.
Image 2: LIGHT & SET — lighting, backdrop and floor truth only. Ignore its person, garment, pose and framing.
Image 3: POSE — a photo of the pose to copy. Copy only the body position; ignore its person, garment, set and lighting.
</input>

<keep from Image 1>
- The same woman: identical face, hair, skin tone.
- The same body: long legs, long neck, narrow high waist, slim limbs. Do not shorten or widen anything.
- The same garment and shoes, exactly.
</keep from Image 1>

<pose>
{POSES.description}
The pose must clearly change from Image 1. The garment follows the new pose naturally.
</pose>

<light & set>
The studio of Image 2:
- Seamless pure-white set: backdrop and floor are one white space, no horizon line, no grey, no vignette.
- Bright, crisp, high-end commercial light on the person; clean highlights, clean deep darks; the figure stands out sharply against the white.
- Under the feet only the faint glossy reflection Image 2 shows, nothing darker or larger.
</light & set>

<framing>
Full body, head to toe, with white space above the head and below the feet, like Image 1.
</framing>

<don't>
- Nothing from Image 2 or Image 3 is worn or held: no clothing, accessories, jewellery, feathers, flowers or props from them.
- Nothing is added to the garment or the set.
</don't>

<output>
ONE photograph. Maximum resolution.
</output>
```

## Test evidence (2026-12-04/05)
See project doc `claude/retouch-light-pose-tests.md`. 2-step beat one-pass GPT on face hold, body stability and garment ΔE (0.06–0.88 vs up to 1.97).

### Round 2–3 (2026-12-05)
- 9 draft poses: P28, P33, P36, P5, P24, P29 pass; P1, P25, P30 retired (neutral stands, pose did not change from Output 1).
- Blue Julia full set: Front-Full P7, 3/4-Side P5, Back pass via NBP; Front-3/4 and Close-up fail via NBP (zoom-out + invented shoes) → pass via code white BG. Garment ΔE 0.26–0.63.
- Shoes that differ between angles come from the original shoot, not from checkpoint 2.
- Cocoa Quinn full set: Front-Full P22 and Back pass via NBP; 3/4-Side Output 1 was cropped → NBP failed twice (length, then garment swap) → code white. Earlier "passes" of P5/P29 were also on cropped 3/4-Side inputs (legs and shoes invented) and should be re-checked on full-body inputs.
- Garment ΔE alone does not catch a garment swap (the ruffle gown scored 0.79). QA must also compare the garment's shape and length with Output 1.

### v2.1 full run (2026-12-14) — all 17 garments
- Flow: checkpoint 1 unchanged → colormatch (one file at a time) → Front-Full via NBP with a rotated pose → `finish_bg.py` (upper 254 / floor 252 / reflection ~225). Other 4 angles: `whiten254.py`; Close-up then `crop_mouth.py`. Scripts in `proposals/scripts/` (main `scripts/` untouched).
- Output is the white-with-shadow image only, in BESHER/MASTER layout: `<Garment> [<Character>]/<Garment> - front full-body | 3-4 front | 3-4 45-degree | back | faceless close-up.png`.
- Garments Amii/Hanna wore before stay on them. Floral Francia has no real model: fallback = Amii Weave image, no swap, no colour fix, NBP on Front-Full only.
- Pose notes: P28 too weak on long gowns (use P3/P22); P36 weak on the Floral fallback (P33 fixed it). Swimwear can be flagged by the safety filter once; one retry passed.
- colormatch can break on prints (Serena white flowers → black) → use raw Output 1 on those angles.
- Cost: 200 credits for 17 garments (12/garment + 2 retries/reruns).

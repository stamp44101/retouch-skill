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
2. Checkpoint 2 re-shoot, per angle:
   - angle in CONFIG `pose_angles` → light & set + new pose (prompt A)
   - other angles → light & set only (prompt A without the pose lines and Image 3)
3. `colormatch.py` against the sRGB original, then whiten (CONFIG `after_steps`).
4. Append one USAGE row per image.

## Picking a pose (rotation)
- Candidates: POSES rows with `status` in CONFIG `use_statuses`, matching `angle`, `garment_fit` fits the garment, and `has_props = no` when CONFIG `block_props = yes`.
- Drop poses used by the previous `no_repeat_window` garments (USAGE tab). Pick at random from what is left.
- New image in the Drive folder with no POSES row → upload to HF, add a `draft` row with a written description; a person sets it to `active`.

## QA (in addition to the RETOUCH QA)
1. Pose matches the description.
2. Face, body proportions, garment and shoes = Output 1.
3. **Nothing from the pose or light refs is worn or held** (seen: feathers + shoulder flower copied from P13).
4. Garment ΔE vs sRGB original < 1 after colormatch; backdrop 255 after whiten.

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

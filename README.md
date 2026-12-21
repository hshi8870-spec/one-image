# One Image — Rain Starts the Second the Laundry Goes Up

Entry for the make.fun bounty: *Build a program that writes ONE PNG image:
the exact second rain starts on just-hung laundry.*

## The joke (one frame, no text, no collage)

Left half: sun still out, fresh laundry sparkling on the line — white shirt,
pink polka-dot dress, jeans. Right half: one huge dark storm cloud parked
exactly over the rest of the line, the first comically fat raindrops already
splashing on the shirts and socks, wet spots spreading. In front, the owner
— laundry basket just emptied at their feet — stares up at the cloud with
pupils rolled skyward, mouth open, one hand clutching their head, the other
reaching futilely for the clothes. The sky clearly waited.

There is no text anywhere in the image; the story reads in under two seconds
at thumbnail size.

## Files

- `generate.py` — the program. Pure Python + Pillow, deterministic
  (fixed seed), draws the scene procedurally at 2x and downscales with
  LANCZOS for clean edges.
- `entry.png` — the generated image, **1600×1200**, RGB PNG (~0.5 MB).

## Regenerate

```bash
python3 generate.py
# wrote .../entry.png  1600x1200  mode=RGB
```

Requires Pillow (`pip install Pillow`). No network, no external assets,
no fonts (there is no text to render).

## Submission

- Bounty: https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11
- First-round deadline: **2026-12-21 20:56 CST**
- Prize: **$2**
- Submit `entry.png` as the one image; attach/include `generate.py` as the
  program that writes it, if the submission form asks for source.
- Free entry — do not pay anything to submit. Confirm with the user before
  final submission.

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11) [![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/hshi8870-spec/one-image/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/leaderboard) [![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/hshi8870-spec/one-image/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)

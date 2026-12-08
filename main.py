"""Scene-Locked: The Milo Animation Formula.

A prompt formula, at most 1000 characters, for AI animation of Milo the Orange Cat and the Rain Lantern, applied scene by scene. The program weighs candidates the way the brief does: on-story scene application first, then character lock, then sound lock, then a concrete workflow with settings, then visual quality.
"""

import os

LIMIT = 1000

CANDIDATES = ['Animate a cute orange cat with a lantern in the rain, keep the style consistent, add nice music, and make it look cinematic.', "CHARACTER LOCK (paste verbatim every scene): 'Milo, small orange tabby, round head, cream muzzle and chest, one white front paw, green eyes, tiny brass bell on a red collar, no other markings; soft 3D storybook render, same proportions always.' STYLE LOCK: rainy blue-hour palette, warm lantern amber as the only warm light, shallow depth of field, gentle camera push-ins. SOUND LOCK: constant soft rain bed, lantern hum at low volume, one piano motif (3 notes) returning each scene, Milo's bell on every step. WORKFLOW: generate a character sheet first (front/side/expression), lock seed + reference image; image-to-video per scene, 5s clips, 24fps, motion strength low, upscale to 1080p; check each clip against the sheet before stitching. SCENES: 1) Milo under a dripping awning, lantern dark; 2) he noses the lantern, first flicker; 3) rain eases, lantern glow reflects in puddles as he walks home; 4) doorstep, lantern fully lit, motif resolves, bell fades into rain.", 'Use a character reference sheet and the same seed for every shot, keep the rain sound continuous, and grade all scenes with the same warm lantern light.', "CHARACTER LOCK (paste verbatim every scene): 'Milo, small orange tabby, round head, cream muzzle and chest, one white front paw, green eyes, tiny brass bell on a red collar, no other markings; soft 3D storybook render, same proportions always.' NEGATIVE: no extra limbs, markings or text. STYLE LOCK: rainy blue-hour palette, warm lantern amber as the only warm light, shallow depth of field, gentle push-ins. SOUND LOCK: constant soft rain bed, lantern hum low, one 3-note piano motif returning each scene, bell on every step. WORKFLOW: character sheet first (front/side/expressions); lock seed + reference image; image-to-video per scene, 5s clips, 24fps, low motion strength, upscale 1080p; QC each clip vs sheet, reject drift. SCENES: 1) Milo under a dripping awning, lantern dark; 2) he noses the lantern, first flicker; 3) rain eases, glow reflects in puddles as he walks home; 4) doorstep, lantern fully lit, motif resolves, bell fades into rain."]

# Concrete details the brief rewards, not moods.
SPECIFIC = ['character lock', 'white front paw', 'brass bell', 'sound lock', 'lantern hum', 'seed', '24fps', 'negative']
# Signals the line really closes the loop / lands the twist.
TRUE = ['verbatim', 'reference image', 'motion strength', 'piano motif']
# Generic filler the brief punishes.
BAD = ['cute orange cat', 'nice music', 'cinematic.']


def score(text):
    low = text.lower()
    points = 0
    points += 4 * sum(w in low for w in SPECIFIC)
    points += 4 * sum(w in low for w in TRUE)
    points -= 12 * sum(w in low for w in BAD)
    if len(text) > LIMIT:
        points -= 1000
    points -= abs(len(text) - 880) // 25
    return points


def main():
    best = max(CANDIDATES, key=score)
    assert 1 <= len(best) + 1 <= LIMIT, f"gate: {len(best)} chars over {LIMIT}"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    print(best)


if __name__ == "__main__":
    main()

"""Scene-Locked: The Milo Animation Formula — entry picker.

Goal: a prompt formula (<=1000 chars incl. newline) for AI
animation of Milo the orange cat and the rain lantern, applied
scene by scene. Scored on a verbatim character lock, style and
sound locks, a concrete workflow with settings (seed, reference
image, 5s clips, 24fps, upscale), and on-story scene beats.
"""

import os

LIMIT = 1000

CANDIDATES = [
    "Animate a cute orange cat with a lantern in the rain, keep the style consistent, add nice music, and make it look cinematic.",
    "CHARACTER LOCK (paste verbatim every scene): 'Milo, small orange tabby, round head, cream muzzle and chest, one white front paw, green eyes, tiny brass bell on a red collar, no other markings; soft 3D storybook render, same proportions always.' STYLE LOCK: rainy blue-hour palette, warm lantern amber as the only warm light, shallow depth of field, gentle camera push-ins. SOUND LOCK: constant soft rain bed, lantern hum at low volume, one piano motif (3 notes) returning each scene, Milo's bell on every step. WORKFLOW: generate a character sheet first (front/side/expression), lock seed + reference image; image-to-video per scene, 5s clips, 24fps, motion strength low, upscale to 1080p; check each clip against the sheet before stitching. SCENES: 1) Milo under a dripping awning, lantern dark; 2) he noses the lantern, first flicker; 3) rain eases, lantern glow reflects in puddles as he walks home; 4) doorstep, lantern fully lit, motif resolves, bell fades into rain.",
    "Use a character reference sheet and the same seed for every shot, keep the rain sound continuous, and grade all scenes with the same warm lantern light.",
    # 9 Dec revision: named tool chain, numeric settings, frame chaining
    "LOCK (verbatim every prompt): 'Milo, small orange tabby, round head, cream muzzle+chest, ONE white left-front paw, green eyes, tiny brass bell, red collar, no other markings; soft 3D storybook render.' NEGATIVE: 'extra limbs/paws, markings, text, watermark, morphing face, photoreal.' TOOLS: Midjourney v6.1 --cref <sheet> --cw 100 --sref <style> --ar 16:9 --seed 4217; Kling 2.1 image-to-video 5s, cfg 0.5, creativity 0.25, slow push-in; Topaz 1080p24. WORKFLOW: 1) sheet front/side/3 expressions; 2) keyframe/scene; 3) animate; 4) chain: last frame N = first frame N+1; 5) QC: reject paw/bell/collar drift vs sheet. SOUND LOCK: rain -18dB unbroken, lantern hum 120Hz -30dB, piano E-G-B every scene, bell tick/step, no dialogue. SCENES (LOCK; palette rainy blue-hour, lantern amber sole warm light): 1) awning drip, lantern dark, wide; 2) nose-touch, first flicker, paw close-up; 3) puddle reflections, walk home, tracking; 4) bridge, wind gust, bell loud; 5) doorstep, full glow, motif resolves.",
    "LOCK (verbatim every prompt): 'Milo, small orange tabby, round head, cream muzzle+chest, ONE white left-front paw, green eyes, tiny brass bell, red collar, no other markings; soft 3D storybook render.' NEGATIVE: 'extra limbs/paws, markings, text, watermark, morphing face, photoreal.' TOOLS: Runway Gen-4 references (3 sheet images, seed 4217) for keyframes; Gen-4 Turbo image-to-video 5s, motion 3/10; Topaz 1080p24. WORKFLOW: 1) sheet front/side/3 expressions; 2) keyframe/scene; 3) animate; 4) chain: last frame N = first frame N+1; 5) QC: reject paw/bell/collar drift vs sheet. SOUND LOCK: rain -18dB unbroken, lantern hum 120Hz -30dB, piano E-G-B every scene, bell tick/step, no dialogue. SCENES (LOCK; palette rainy blue-hour, lantern amber sole warm light): 1) awning drip, lantern dark, wide; 2) nose-touch, first flicker, paw close-up; 3) puddle reflections, walk home, tracking; 4) bridge, wind gust, bell loud; 5) doorstep, full glow, motif resolves.",
    "CHARACTER LOCK (paste verbatim every scene): 'Milo, small orange tabby, round head, cream muzzle and chest, one white front paw, green eyes, tiny brass bell on a red collar, no other markings; soft 3D storybook render, same proportions always.' NEGATIVE: no extra limbs, markings or text. STYLE LOCK: rainy blue-hour palette, warm lantern amber as the only warm light, shallow depth of field, gentle push-ins. SOUND LOCK: constant soft rain bed, lantern hum low, one 3-note piano motif returning each scene, bell on every step. WORKFLOW: character sheet first (front/side/expressions); lock seed + reference image; image-to-video per scene, 5s clips, 24fps, low motion strength, upscale 1080p; QC each clip vs sheet, reject drift. SCENES: 1) Milo under a dripping awning, lantern dark; 2) he noses the lantern, first flicker; 3) rain eases, glow reflects in puddles as he walks home; 4) doorstep, lantern fully lit, motif resolves, bell fades into rain.",
]

# Judge criteria, in order: scene-by-scene formula, character lock,
# sound lock, concrete named workflow/settings, coherent visuals.
LOCK = ["verbatim", "white left-front paw", "brass bell", "red collar",
        "no other markings", "negative"]
SOUND = ["sound lock", "rain", "lantern hum", "-18db", "120hz", "e-g-b",
         "bell tick"]
TOOLS = ["midjourney", "kling", "runway", "topaz", "--cref", "--seed",
         "cfg 0.5", "1080p24", "seed 4217"]
FLOW = ["sheet", "keyframe", "chain", "last frame n", "qc", "reject"]
VISUAL = ["blue-hour", "amber", "wide", "close-up", "tracking", "palette"]
BAD = ["cute orange cat", "nice music", "cinematic.", "low volume",
       "low motion strength"]


def score(text):
    low = text.lower()
    points = 0
    points += 5 * sum(w in low for w in LOCK)     # character lock
    points += 4 * sum(w in low for w in SOUND)    # sound lock, numeric
    points += 5 * sum(w in low for w in TOOLS)    # named tools+settings
    points += 4 * sum(w in low for w in FLOW)     # runnable workflow
    points += 3 * sum(w in low for w in VISUAL)   # coherent visuals
    points += 2 * text.count(")")                 # numbered scenes/steps
    points -= 12 * sum(w in low for w in BAD)     # vague = unusable
    if len(text) + 1 > LIMIT:  # +1 for the trailing newline in entry.txt
        points -= 1000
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

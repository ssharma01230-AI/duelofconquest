#!/usr/bin/env python3
"""
Duel of Conquest — build script.

Reads  src/duel.html   (template containing __PLACEHOLDER__ tokens)
Writes dist/duel.html  (a single self-contained file, no external requests)

Every asset is inlined as a base64 data-URI because the target runtime
(a sandboxed artifact page) blocks all external hosts — no CDNs, no
image/font URLs. Run this after editing src/duel.html or any asset.

    python3 build.py
"""
import base64
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src", "duel.html")
OUT = os.path.join(ROOT, "dist", "duel.html")
ASSETS = os.path.join(ROOT, "assets")
CARD_LIBRARY = os.path.join(ROOT, "src", "card-library.generated.json")


def b64(path):
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode()


def asset(*parts):
    return b64(os.path.join(ASSETS, *parts))


# Particle sprites (Kenney Particle Pack, CC0). Key = name used in the VFX
# engine's SPR table; the engine tints these at runtime per element.
SPRITE_NAMES = [
    "smoke", "flame", "spark", "star", "magic", "muzzle", "flare",
    "slash", "slash2", "ring", "twirl", "trace", "symbol", "scorch",
]


def main():
    with open(SRC, encoding="utf-8") as fh:
        html = fh.read()

    sprites = {n: asset("sprites", n + ".png") for n in SPRITE_NAMES}
    with open(CARD_LIBRARY, encoding="utf-8") as fh:
        card_library = json.load(fh)
    for card in card_library.values():
        art_file = card.pop("artFile")
        card["art"] = "data:image/jpeg;base64," + asset(*art_file.split("/"))

    replacements = {
        # typography
        "__DISPLAY__": asset("fonts", "GrenzeGotisch_normal_400.woff2"),
        "__BODY__": asset("fonts", "Spectral_normal_400.woff2"),
        "__BODY_M__": asset("fonts", "Spectral_normal_500.woff2"),
        "__BODY_SB__": asset("fonts", "Spectral_normal_600.woff2"),
        "__BODY_IT__": asset("fonts", "Spectral_italic_400.woff2"),
        # battlefield backdrop
        "__ARENA__": asset("arena.jpg"),
        # stylised stone UI frames
        "__ART_UPPER__": asset("ui", "art_upper.png"),
        "__ART_LOWER__": asset("ui", "art_lower.png"),
        "__ART_METERS__": asset("ui", "art_meters.png"),
        "__RIVAL_METERS_CLEAN__": asset("ui", "rival_meters_clean.png"),
        "__RIGHT_TURN_SLAB__": asset("ui", "right_turn_slab.png"),
        "__RIGHT_CONTROL_SLAB__": asset("ui", "right_control_slab.png"),
        "__ART_RZONE__": asset("ui", "rivalzone_frame.png"),
        "__MARIA_ART__": asset("cards", "maria_angel_of_light.png"),
        "__CARD_LIBRARY__": json.dumps(card_library, ensure_ascii=False, separators=(",", ":")),
        # particle atlas, injected as a JSON object literal
        "__SPRITES__": json.dumps(sprites),
    }

    for token, value in replacements.items():
        if token not in html:
            sys.exit("ERROR: placeholder {} missing from src/duel.html".format(token))
        html = html.replace(token, value)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html)

    print("built {} ({:.2f} MB)".format(OUT, os.path.getsize(OUT) / 1e6))


if __name__ == "__main__":
    main()

import json
import math
import os
import shutil
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = HERE
PWA = os.path.join(
    REPO_ROOT, "sol-lattice", "sol-lattice-phone-simulator-pwa-2026-12-30"
)


def emblem(size, scale_art=1.0):
    scale = 4
    s = size * scale
    img = Image.new("RGB", (s, s), (7, 16, 32))
    d = ImageDraw.Draw(img)
    cx = cy = s / 2
    k = scale_art
    for ring, col in ((0.46, (20, 70, 110)), (0.36, (30, 110, 150)), (0.26, (40, 150, 190))):
        r = s * ring * k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=max(2, int(s * 0.012)))
    pts = []
    for i in range(12):
        a = -math.pi / 2 + i * math.pi / 6
        pts.append((cx + s * 0.36 * k * math.cos(a), cy + s * 0.36 * k * math.sin(a)))
    for i in range(12):
        d.line([pts[i], pts[(i + 5) % 12]], fill=(60, 190, 220), width=max(2, int(s * 0.006)))
    for i, (x, y) in enumerate(pts):
        r = s * (0.028 if i else 0.04) * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 196, 64) if i == 0 else (120, 230, 255))
    sun = s * 0.11 * k
    d.ellipse([cx - sun, cy - sun, cx + sun, cy + sun], fill=(255, 176, 32))
    core = s * 0.055 * k
    d.ellipse([cx - core, cy - core, cx + core, cy + core], fill=(255, 236, 170))
    return img.resize((size, size), Image.LANCZOS)


def round_icon(size):
    img = emblem(size).convert("RGBA")
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    img.putalpha(mask)
    return img


android_res = os.path.join(SRC, "android", "app", "src", "main", "res")
for density, size in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
    folder = os.path.join(android_res, "mipmap-" + density)
    os.makedirs(folder, exist_ok=True)
    emblem(size).save(os.path.join(folder, "ic_launcher.png"), "PNG", optimize=True)
    round_icon(size).save(os.path.join(folder, "ic_launcher_round.png"), "PNG", optimize=True)

www_targets = [
    os.path.join(SRC, "android", "app", "src", "main", "assets", "www"),
    os.path.join(SRC, "ios", "SolLatticeOmegaPrime", "www"),
]
for www in www_targets:
    os.makedirs(os.path.join(www, "icons"), exist_ok=True)
    shutil.copyfile(os.path.join(PWA, "phone_simulator_omega_prime.html"), os.path.join(www, "index.html"))
    shutil.copyfile(os.path.join(PWA, "phone_simulator_omega_prime.html"), os.path.join(www, "phone_simulator_omega_prime.html"))
    for name in ("manifest.webmanifest", "sw.js"):
        shutil.copyfile(os.path.join(PWA, name), os.path.join(www, name))
    for name in ("icon-192.png", "icon-512.png", "apple-touch-icon.png"):
        shutil.copyfile(os.path.join(PWA, "icons", name), os.path.join(www, "icons", name))

iconset = os.path.join(SRC, "ios", "SolLatticeOmegaPrime", "Assets.xcassets", "AppIcon.appiconset")
os.makedirs(iconset, exist_ok=True)
entries = [
    ("iphone", "20x20", "2x", 40),
    ("iphone", "20x20", "3x", 60),
    ("iphone", "29x29", "2x", 58),
    ("iphone", "29x29", "3x", 87),
    ("iphone", "40x40", "2x", 80),
    ("iphone", "40x40", "3x", 120),
    ("iphone", "60x60", "2x", 120),
    ("iphone", "60x60", "3x", 180),
    ("ipad", "20x20", "1x", 20),
    ("ipad", "20x20", "2x", 40),
    ("ipad", "29x29", "1x", 29),
    ("ipad", "29x29", "2x", 58),
    ("ipad", "40x40", "1x", 40),
    ("ipad", "40x40", "2x", 80),
    ("ipad", "76x76", "1x", 76),
    ("ipad", "76x76", "2x", 152),
    ("ipad", "83.5x83.5", "2x", 167),
    ("ios-marketing", "1024x1024", "1x", 1024),
]
images = []
for idiom, size, scale, px in entries:
    fname = "AppIcon-%s-%s@%s.png" % (idiom, size, scale)
    emblem(px).save(os.path.join(iconset, fname), "PNG", optimize=True)
    images.append({"filename": fname, "idiom": idiom, "scale": scale, "size": size})
with open(os.path.join(iconset, "Contents.json"), "w") as f:
    json.dump({"images": images, "info": {"author": "xcode", "version": 1}}, f, indent=2)
    f.write("\n")
catalog = os.path.join(SRC, "ios", "SolLatticeOmegaPrime", "Assets.xcassets", "Contents.json")
with open(catalog, "w") as f:
    json.dump({"info": {"author": "xcode", "version": 1}}, f, indent=2)
    f.write("\n")
print("generated")

"""Jenamakan semula salinan Craft Anything. Guna: python jenamakan.py <folder-sumber>
Persekitaran: APP_NAME (nama baharu), APP_REPO (pemilik/repo anda, untuk semakan kemas kini)."""
import os, re, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(sys.argv[1]).resolve()
name = os.environ.get("APP_NAME", "WSWS Craft").strip()
repo = os.environ.get("APP_REPO", "").strip()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 \-]{1,30}", name):
    sys.exit("APP_NAME: huruf, nombor, ruang atau sengkang sahaja (2-31 aksara).")
if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or repo.lower().startswith("storytold/"):
    sys.exit("APP_REPO mesti repo anda sendiri, contohnya pengguna/wsws-craft.")
if not (root / "apps" / "craft-anything").is_dir():
    sys.exit("Folder sumber Craft Anything tidak dijumpai.")

KEEP = "Craft Anything contributors"  # notis hak cipta mesti kekal
changed = 0
for base in ("crates", "apps"):
    for f in (root / base).rglob("*"):
        if f.suffix not in {".rs", ".tsv", ".md", ".toml", ".html"} or not f.is_file():
            continue
        old = f.read_bytes().decode("utf-8", "surrogateescape")
        new = old.replace(KEEP, "\0KEEP\0").replace("Craft Anything", name).replace("\0KEEP\0", KEEP)
        new = new.replace("ArtCraft Launcher", "The app launcher")
        # semakan kemas kini dan pautan tidak boleh menunjuk ke binaan asal
        new = new.replace("storytold/craft-anything", repo)
        if new != old:
            f.write_bytes(new.encode("utf-8", "surrogateescape"))
            changed += 1

# Logo dan ikon asal tidak termasuk dalam lesen sumber terbuka: ganti.
shutil.rmtree(root / "docs" / "brand", ignore_errors=True)
initials = "".join(w[0] for w in name.split())[:2].upper()

def icon(size):
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, 984, 984), radius=210, fill=(11, 110, 105, 255))
    d.text((512, 512), initials, font=ImageFont.load_default(size=460), fill="white", anchor="mm")
    return im.resize((size, size), Image.LANCZOS)

icons = root / "assets" / "app-icon"
for png in icons.rglob("*.png"):
    icon(Image.open(png).width).save(png)
icon(256).save(icons / "craft-anything.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
# SVG tanpa fon (app tidak melukis teks SVG): huruf ditukar kepada jalur segi empat.
mask = Image.new("L", (256, 256), 0)
ImageDraw.Draw(mask).text((128, 128), initials, font=ImageFont.load_default(size=115), fill=255, anchor="mm")
px, runs = mask.load(), []
for y in range(256):
    x = 0
    while x < 256:
        if px[x, y] > 127:
            start = x
            while x < 256 and px[x, y] > 127:
                x += 1
            runs.append(f"M{start} {y}h{x - start}v1h{start - x}z")
        else:
            x += 1
(icons / "craft-anything.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
    '<rect x="10" y="10" width="236" height="236" rx="52" fill="#0b6e69"/>'
    f'<path fill="#fff" d="{"".join(runs)}"/></svg>',
    encoding="utf-8")
(icons / "craft-anything.icns").unlink(missing_ok=True)
(icons / "LICENSE.txt").write_text(f"Ikon {name}: dijana oleh jenamakan.py. Ikon asal telah dibuang.\n", encoding="utf-8")
print(f"Siap: {changed} fail dijenamakan sebagai '{name}'.")

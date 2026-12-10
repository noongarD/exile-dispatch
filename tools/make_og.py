"""Draws img/og.png (1200x630), the share preview image. Needs Pillow and a serif font on the machine."""
from PIL import Image, ImageDraw, ImageFont
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
W, H = 1200, 630
im = Image.new("RGB", (W, H), (18, 16, 14))
d = ImageDraw.Draw(im)
gold, bone, dim = (201, 162, 90), (228, 217, 191), (169, 156, 132)
d.rectangle((24, 24, W-24, H-24), outline=gold, width=3)
d.rectangle((38, 38, W-38, H-38), outline=(59, 47, 34), width=1)
def font(names, size):
    for n in names:
        try: return ImageFont.truetype(n, size)
        except OSError: pass
    return ImageFont.load_default()
serif = ["georgiab.ttf", "timesbd.ttf", "DejaVuSerif-Bold.ttf"]
sans = ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
def center(y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W-w)/2, y), text, font=f, fill=fill)
center(190, "EXILE DISPATCH", font(serif, 92), bone)
d.line((W/2-120, 320, W/2+120, 320), fill=gold, width=3)
center(350, "Planer drzewka pasywnego, wiki i poradniki", font(sans, 40), bone)
center(410, "Nieoficjalny projekt fanowski", font(sans, 30), dim)
im.save(root / "img" / "og.png", optimize=True)

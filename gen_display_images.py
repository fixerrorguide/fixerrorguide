#!/usr/bin/env python3
"""Unified display images: each appliance has its own picture (its shape),
with the page's code shown on its display. Same size/style/frame site-wide."""
import re, os, math
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, "images"); os.makedirs(IMG, exist_ok=True)
W, H = 1200, 675
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
src = open(os.path.join(ROOT, "build_site.py")).read()
CODES = re.findall(r'dict\(brand="([^"]+)", appliance="([^"]+)", code="([^"]+)", slug="([^"]+)"', src)
assert len(CODES) >= 40

PANEL = {
 "Washer": ("#123a5f", ["Wash", "Rinse", "Spin", "Temp"]),
 "Dryer": ("#3a2a5f", ["Dry", "Heat", "Time", "Cool"]),
 "Dishwasher": ("#0f4a44", ["Auto", "Eco", "Heavy", "Dry"]),
 "Refrigerator": ("#14425e", ["Fridge", "Freezer", "Ice", "Lock"]),
 "Oven": ("#5f2a12", ["Bake", "Broil", "Timer", "Clock"]),
 "Air Conditioner": ("#0e4a66", ["Cool", "Fan", "Dry", "Swing"]),
}
def font(p, s): return ImageFont.truetype(p, s)

def appliance_shape(d, appliance):
    """Draw each appliance's own silhouette in the left zone (90..360, 190..600)."""
    body, edge, glass = "#22384f", "#7d9cbd", "#0d2233"
    if appliance in ("Washer", "Dryer"):
        d.rounded_rectangle([110, 195, 350, 600], 22, fill=body, outline=edge, width=4)
        d.rectangle([110, 195, 350, 250], fill="#2c4a68")
        d.ellipse([140, 285, 320, 465], fill=glass, outline=edge, width=6)
        d.ellipse([168, 313, 292, 437], outline="#3d5a78", width=4)
        if appliance == "Washer":
            for i in range(5):
                d.arc([165+i*8, 360, 295-i*8, 450], 20, 160, fill="#2e6ea6", width=5)
        else:
            for i in range(4):
                d.arc([170, 330+i*26, 290, 380+i*26], 0, 180, fill="#8a6ea6", width=5)
        d.ellipse([128, 208, 158, 238], outline="#cfe2f2", width=3)
        d.line([143, 223, 143, 211], fill="#ff8c3a", width=4)
    elif appliance == "Dishwasher":
        d.rounded_rectangle([110, 195, 350, 600], 18, fill=body, outline=edge, width=4)
        d.rectangle([110, 195, 350, 258], fill="#2c4a68")
        d.rounded_rectangle([140, 285, 320, 305], 10, fill="#cfe2f2")
        for y in (360, 430, 500):
            d.line([135, y, 325, y], fill="#3d5a78", width=4)
            for x in range(150, 320, 28):
                d.line([x, y, x, y-34], fill="#3d5a78", width=3)
    elif appliance == "Refrigerator":
        d.rounded_rectangle([125, 190, 335, 605], 20, fill=body, outline=edge, width=4)
        d.line([230, 190, 230, 430], fill=edge, width=4)
        d.line([125, 430, 335, 430], fill=edge, width=4)
        d.rounded_rectangle([205, 250, 218, 360], 6, fill="#cfe2f2")
        d.rounded_rectangle([242, 250, 255, 360], 6, fill="#cfe2f2")
        d.rounded_rectangle([150, 300, 195, 380], 8, fill=glass, outline="#3d5a78", width=3)
    elif appliance == "Oven":
        d.rounded_rectangle([100, 195, 360, 600], 18, fill=body, outline=edge, width=4)
        d.rectangle([100, 195, 360, 262], fill="#2c4a68")
        for i in range(4):
            cx = 140 + i*60
            d.ellipse([cx-18, 210, cx+18, 246], fill="#0d1c2c", outline="#cfe2f2", width=3)
            d.line([cx, 228, cx, 214], fill="#ff8c3a", width=4)
        d.rounded_rectangle([130, 300, 330, 520], 14, fill=glass, outline=edge, width=5)
        d.rounded_rectangle([130, 278, 330, 294], 8, fill="#cfe2f2")
        for y in (360, 420, 480):
            d.line([150, y, 310, y], fill="#5f3a22", width=5)
    elif appliance == "Air Conditioner":
        d.rounded_rectangle([85, 230, 375, 400], 34, fill=body, outline=edge, width=4)
        for i in range(4):
            d.line([115, 330+i*16, 345, 330+i*16], fill="#3d5a78", width=5)
        d.rounded_rectangle([110, 255, 350, 300], 16, fill="#2c4a68")
        for i in range(5):
            x = 150 + i*42
            d.arc([x, 430, x+34, 540], 90, 270, fill="#2e9ea6", width=5)
        d.rounded_rectangle([300, 470, 352, 600], 14, fill="#0d1c2c", outline=edge, width=3)
        d.ellipse([316, 492, 336, 512], fill="#ff8c3a")

def panel(appliance, brand_label):
    accent, labels = PANEL.get(appliance, PANEL["Washer"])
    img = Image.new("RGB", (W, H), "#0b1622"); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(11+14*t), int(22+26*t), int(34+34*t)))
    d.rounded_rectangle([60, 70, W-60, H-70], 36, fill="#16283c", outline=accent, width=6)
    d.rounded_rectangle([60, 70, W-60, 150], 36, fill=accent)
    d.rectangle([60, 120, W-60, 150], fill=accent)
    d.text((100, 92), brand_label, font=font(SANS, 40), fill="#ffffff")
    appliance_shape(d, appliance)
    d.rounded_rectangle([400, 215, 1100, 500], 28, fill="#05090f", outline="#3d5a78", width=4)
    for i, lab in enumerate(labels):
        x = 430 + i * 170
        d.rounded_rectangle([x, 530, x+140, 585], 16, fill="#1d3550", outline="#44688c", width=3)
        tw = d.textlength(lab, font=font(SANS_R, 26))
        d.text((x + (140-tw)/2, 543), lab, font=font(SANS_R, 26), fill="#cfe2f2")
    return img, d

def led(d, center, text, size, color="#ffb02e"):
    f = font(MONO, size)
    while d.textlength(text, font=f) > 640 and size > 56:
        size -= 8; f = font(MONO, size)
    tw = d.textlength(text, font=f)
    d.text((center[0]-tw/2, center[1]-size*0.62), text, font=f, fill=color)

def save(img, name):
    img.save(os.path.join(IMG, name), "WEBP", quality=88); return name

made = []
for brand, appliance, code, slug in CODES:
    img, d = panel(appliance, f"{brand}  {appliance}")
    d.text((440, 245), "ERROR CODE", font=font(SANS, 30), fill="#7d9cbd")
    led(d, (750, 390), code, 190)
    made.append(save(img, f"display-{slug}.webp"))

hubs = {}
for brand, appliance, code, slug in CODES:
    hubs.setdefault((brand, appliance), []).append(code)
for (brand, appliance), codes in hubs.items():
    img, d = panel(appliance, f"{brand}  {appliance}")
    d.text((440, 240), "ERROR CODES", font=font(SANS, 30), fill="#7d9cbd")
    led(d, (750, 345), "  ".join(codes[:4]), 92)
    if len(codes) > 4:
        led(d, (750, 450), "  ".join(codes[4:8]), 92, "#ff8c3a")
    made.append(save(img, f"display-hub-{brand.lower()}-{appliance.lower().replace(' ','-')}.webp"))

img, d = panel("Washer", "FixErrorGuide")
d.text((440, 240), "WHAT DOES IT MEAN?", font=font(SANS, 30), fill="#7d9cbd")
led(d, (750, 350), "OE  4C  E15", 104)
led(d, (750, 455), "F21  UE  dE", 104, "#ff8c3a")
made.append(save(img, "display-home.webp"))
print(len(made), "images")

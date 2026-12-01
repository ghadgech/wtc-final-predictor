"""1200x630 preview picture for the page that opens the LinkedIn article."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 630
BG, TX, MU, TEAL, AMB, VIO, S1, LINE = (11, 16, 32), (232, 236, 248), (141, 153, 189), (45, 212, 191), (251, 191, 36), (139, 124, 246), (18, 26, 48), (38, 51, 90)
f = lambda n, s: ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", n), s)
im = Image.new("RGB", (W, H), BG)
glow = Image.new("RGB", (W, H), BG); ImageDraw.Draw(glow).ellipse((-300, -400, 700, 360), fill=(27, 38, 80))
im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(140)), 0.9); d = ImageDraw.Draw(im)
d.text((60, 48), "LINKEDIN ARTICLE", font=f("arialbd.ttf", 26), fill=TEAL)
for i, t in enumerate(["Who will reach the", "WTC final?"]):
    d.text((60, 92 + i * 76), t, font=f("arialbd.ttf", 68), fill=TX)
d.text((60, 256), "I counted 4 million endings", font=f("arialbd.ttf", 34), fill=AMB)
d.text((60, 308), "What each team needs, plus a", font=f("arial.ttf", 27), fill=MU)
d.text((60, 346), "what-if to play out the series.", font=f("arial.ttf", 27), fill=MU)
d.rounded_rectangle((60, 430, 400, 500), radius=35, fill=(10, 102, 194))
d.text((230, 465), "Tap to read", font=f("arialbd.ttf", 30), fill=(255, 255, 255), anchor="mm")
d.text((60, 580), "Model estimates, not official ICC projections", font=f("arial.ttf", 22), fill=MU)
chart = Image.open(os.path.join(ROOT, "video", "shots", "base_ind.png")).convert("RGB").crop((60, 104, 920, 496))
cw = 460; ch = int(chart.height * cw / chart.width); cx, cy = 690, 210
chart = chart.resize((cw, ch), Image.LANCZOS)
d.rounded_rectangle((cx - 10, cy - 10, cx + cw + 10, cy + ch + 10), radius=18, fill=S1, outline=LINE, width=2)
im.paste(chart, (cx, cy))
out = os.path.join(ROOT, "og-linkedin.jpg"); im.save(out, "JPEG", quality=86, optimize=True); print("saved", out, round(os.path.getsize(out)/1024), "KB")

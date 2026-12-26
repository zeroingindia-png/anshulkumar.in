"""Cuts the pictures the halo needs from the ones already here. Run once after changing a picture: python3 pictures.py"""
from PIL import Image, ImageOps, ImageFilter
import numpy as np
from scipy import ndimage as N
# the portrait: a clean matte of his own photograph. His skin stays his skin; only the green cast leaves the shadows, and the shirt falls away into the dark
m = np.asarray(Image.open("img/cut/me-matte.webp").convert("RGBA")).astype(float) / 255; h, w = m.shape[:2]; y, x = np.mgrid[0:h, 0:w]
al = np.clip((m[..., 3] - .35) / .6, 0, 1); al = np.minimum(al, N.gaussian_filter(N.grey_erosion(al, size=(5, 5)), 1.4)); c = m[..., :3]; L = (c @ [.3, .59, .11])[..., None]
sat = np.clip((L - .12) / .3, 0, 1) * .88; c = L + (c - L) * sat; c = np.clip(c, 0, 1) ** 1.18 * .97
inside = N.distance_transform_edt(al > .5); c *= 1 - .6 * (np.exp(-inside / 13) * (y < .4 * h))[..., None]; rim = np.exp(-inside / 7) * np.clip((.62 * h - y) / (.3 * h), 0, 1); c += rim[..., None] * np.array([1., .84, .6]) * .3
al = al * np.clip((h - y) / (.3 * h), 0, 1) ** 1.3
im = Image.fromarray((np.dstack([np.clip(c, 0, 1), al]) * 255).astype("uint8"), "RGBA").resize((1000, round(1000 * h / w)), Image.LANCZOS)
im.save("img/h/me.webp", quality=86, method=6); im.resize((620, round(620 * h / w)), Image.LANCZOS).save("img/h/me-s.webp", quality=82, method=6)
P = {"zeroing": ("l/291", .45, .4), "boot": ("l/284", .95, .5), "details": ("p/bridge", .5, .25), "society": ("l/47", .5, .7), "indso": ("p/indso", .25, .6), "built": ("p/built", .5, .3), "sun": ("p/sun", .5, .28)}
for k, (f, u, v) in P.items(): ImageOps.fit(Image.open(f"img/{f}.webp").convert("RGB"), (900, 900), Image.LANCZOS, centering=(u, v)).save(f"img/h/{k}.webp", quality=80, method=6)
Image.open("img/atlas.webp").convert("RGB").resize((1536, 1044), Image.LANCZOS).save("img/h/atlas-s.webp", quality=74, method=6)
# the logo of each thing, in its ring: white, over its own photograph turned down to a glow. Contact carries his name as he writes it.
from PIL import ImageDraw, ImageFont, ImageFilter, ImageEnhance
W = (255, 246, 232)
def bed(k, dark=.2): i = Image.open(f"img/h/{k}.webp").convert("RGB").resize((900, 900)).filter(ImageFilter.GaussianBlur(9)); return ImageEnhance.Brightness(ImageEnhance.Color(i).enhance(1.15)).enhance(dark)
def stamp(i, a, w, y=450):         # a: a mask of the logo; w: how wide it sits
    a = a.crop(a.getbbox()); a = a.resize((w, round(a.height * w / a.width)), Image.LANCZOS); p = (450 - w // 2, y - a.height // 2); g = Image.new("L", i.size); g.paste(a, p)
    i = Image.composite(Image.new("RGB", i.size, W), i, g.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .3))); i.paste(W, p, a); return i
def text(lines, font, size, lead):
    f = ImageFont.truetype(font, size); f.set_variation_by_axes([96, 700, 100]) if "Bricolage" in font else None; m = Image.new("L", (1800, 1000)); d = ImageDraw.Draw(m)
    for n, t in enumerate(lines): d.text((900, 200 + n * lead), t, fill=255, font=f, anchor="mm")
    return m
L = "logos/"; src = {k: bed(k) for k in ("zeroing", "boot", "details", "society", "indso", "sun")}
src["zeroing"] = stamp(src["zeroing"], Image.open(L + "zeroing.png").getchannel("A"), 470)
b = text(["boot"], L + "BricolageGrotesque.ttf", 330, 0); x0, y0, x1, y1 = b.getbbox(); o = stamp(src["boot"], b, 440); hh = round((y1 - y0) * 440 / (x1 - x0)); r = 27; ImageDraw.Draw(o := o.resize((1800, 1800), Image.LANCZOS)).ellipse([(676 + 16) * 2, (450 + hh // 2 - 2 * r) * 2, (676 + 16 + 2 * r) * 2, (450 + hh // 2) * 2], fill=(222, 62, 66)); src["boot"] = o.resize((900, 900), Image.LANCZOS)
src["details"] = stamp(src["details"], Image.open(L + "details.png").getchannel("A"), 640)
src["society"] = stamp(src["society"], text(["Independent", "Society"], L + "BricolageGrotesque.ttf", 190, 190), 560)
src["indso"] = stamp(src["indso"], Image.open(L + "indso.png").getchannel("A"), 560)
src["sign"] = stamp(src.pop("sun"), Image.open(L + "sign.png").getchannel("A"), 540, 470)
for k, i in src.items(): i.save(f"img/h/{k}{'' if k == 'sign' else '-logo'}.webp", quality=88, method=6)
s = Image.open(L + "sign.png").getchannel("A"); s = s.crop(s.getbbox()); n = Image.new("RGBA", s.size, W + (0,)); n.putalpha(s); n.thumbnail((420, 420), Image.LANCZOS); f = Image.new("RGB", n.size, (8, 7, 6)); f.paste(n, (0, 0), n); f.save("img/h/name.webp", quality=88, method=6)  # flat, never a clean cut-out of a signature

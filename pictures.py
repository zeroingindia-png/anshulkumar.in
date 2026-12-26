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

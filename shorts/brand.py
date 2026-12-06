"""The fixed closing card. It is identical in every episode (only the language changes), so the
channel always closes the same way, in the same palette. There is no opening card: the first
frame is the hook, because viewers decide in the first seconds whether to keep watching."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from .config import BRAND_EN, BRAND_ZH, CORAL, CREAM, HANDLE, INK_MUTED, NAVY, W
from .fonts import fit, font

OUTRO = 2.4   # seconds

FOLLOW = {"zh": "追蹤・每天一篇新論文", "en": "Follow · a new paper every day",
          "pt": "Siga · um estudo novo todo dia"}
# With a usable tip in the first comment, the card asks for what spreads a short (saves and shares to
# a named kind of friend), the way tool accounts that grow fast close every video.
CTA = {"zh": ("留言區有今天就能用的小工具", "先收藏，下次用得到", "轉給{share}"),
       "en": ("Today's tip is in the comments", "Save this for later", "Send this to {share}")}


def _ease(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def _mix(c, a: float):
    return tuple(int(CREAM[i] + (c[i] - CREAM[i]) * a) for i in range(3))


class Cards:
    def __init__(self, bg: Image.Image, logo: Image.Image, lang: str, share: str = ""):
        """share: who to send the video to (the script's share_zh / share_en); empty = the follow card."""
        self.bg, self.logo, self.lang = bg, logo, lang
        self.cta = [x.format(share=share) for x in CTA[lang]] if share and lang in CTA else []

    def _brand(self, img: Image.Image, t: float, y: int) -> None:
        """Logo, channel name and a coral rule, animating in over the first ~0.5 s of t."""
        a = _ease(t / 0.45)
        lg = self.logo
        if a < 1:
            s = 0.85 + 0.15 * a
            lg = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS)
            lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
        img.paste(lg, ((W - lg.width) // 2, y - lg.height // 2), lg)
        d = ImageDraw.Draw(img)
        b = _ease((t - 0.15) / 0.4)
        top = y + self.logo.height // 2 + 40
        d.text((W / 2, top + 70 + (1 - b) * 20), BRAND_ZH, font=font("black", 120), fill=_mix(NAVY, b), anchor="mm")
        d.text((W / 2, top + 175 + (1 - b) * 20), BRAND_EN, font=font("bold", 52), fill=_mix(INK_MUTED, b), anchor="mm")
        r = _ease((t - 0.3) / 0.35) * 220
        d.rounded_rectangle([W / 2 - r, top + 235, W / 2 + r + 1, top + 247], 6, fill=CORAL)

    def outro(self, t: float) -> Image.Image:
        if self.cta:
            return self._cta(t)
        img = self.bg.copy()
        self._brand(img, t, 660)
        d = ImageDraw.Draw(img)
        # quick, so a frame sampled near the end never catches cream text on a half-faded pill
        a = _ease((t - 0.2) / 0.2)
        d.rounded_rectangle([140, 1160, W - 140, 1290], 65, fill=_mix(NAVY, a))
        d.text((W / 2, 1225), FOLLOW[self.lang], font=font("bold", {"zh": 44, "en": 40}.get(self.lang, 34)),
               fill=CREAM, anchor="mm")
        d.text((W / 2, 1370), HANDLE, font=font("regular", 40), fill=_mix(INK_MUTED, a), anchor="mm")
        return img

    def _cta(self, t: float) -> Image.Image:
        """Brand on top, then three rows (tip in the comments, save, send to a friend) and the handle."""
        img = self.bg.copy()
        self._brand(img, t, 420)
        d = ImageDraw.Draw(img)
        for k, text in enumerate(self.cta):
            a = _ease((t - 0.15 - 0.12 * k) / 0.2)  # rows land one after another, all in place by ~0.6 s
            top = 860 + k * 170
            d.rounded_rectangle([110, top, W - 110, top + 130], 65, fill=_mix(NAVY if k == 0 else CORAL, a))
            f, lines = fit(text, "bold", W - 300, [46, 42], 2)
            step = f.size * 1.15
            for j, ln in enumerate(lines):
                d.text((W / 2, top + 65 + (j - (len(lines) - 1) / 2) * step), ln, font=f, fill=CREAM, anchor="mm")
        a = _ease((t - 0.55) / 0.2)
        d.text((W / 2, 1420), HANDLE, font=font("regular", 40), fill=_mix(INK_MUTED, a), anchor="mm")
        return img


def sting(sr: int, seconds: float, rising: bool) -> np.ndarray:
    """A short fixed chime (C-E-G up, or G-E-C down for the outro). Generated, not licensed."""
    n = int(sr * seconds)
    out = np.zeros(n, dtype=np.float32)
    notes = [523.25, 659.25, 783.99]
    for k, f in enumerate(notes if rising else notes[::-1]):
        lo = int(k * 0.11 * sr)
        m = min(int(0.9 * sr), n - lo)
        if m <= 0:
            continue
        s = np.arange(m) / sr
        tone = np.sin(2 * np.pi * f * s) + 0.25 * np.sin(4 * np.pi * f * s)
        out[lo:lo + m] += (0.07 * np.exp(-s * 4.5) * tone).astype(np.float32)
    fade = min(int(0.3 * sr), n)
    out[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return out


def wrap_audio(a: np.ndarray, sr: int) -> np.ndarray:
    return np.concatenate([a, sting(sr, OUTRO, False)])

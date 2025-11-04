from __future__ import annotations
import io
import math
from typing import Optional


from PIL import Image, ImageDraw, ImageFont, ImageFilter
import discord




def _load_font(size: int) -> ImageFont.FreeTypeFont:
    # Fallback to a default PIL font if no ttf available
    try:
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()




def _rounded_mask(size: int) -> Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)
    return mask




def _gradient_bg(w: int, h: int, start=(88, 101, 242), end=(35, 39, 42)) -> Image:
    base = Image.new("RGB", (w, h), start)
    top = Image.new("RGB", (w, h), end)
    mask = Image.linear_gradient("L").resize((w, h)).filter(ImageFilter.GaussianBlur(2))
    return Image.composite(top, base, mask)




def make_welcome_card(
    member: discord.Member,
    guild_name: str,
    bg_path: Optional[str] = None,
    size: tuple[int, int] = (1000, 400),
) -> io.BytesIO:
    W, H = size
    if bg_path:
        try:
            bg = Image.open(bg_path).convert("RGB").resize((W, H))
        except Exception:
            bg = _gradient_bg(W, H)
    else:
        bg = _gradient_bg(W, H)


    draw = ImageDraw.Draw(bg)


    # Avatar
    pfp_size = 260
    avatar_img = Image.new("RGB", (pfp_size, pfp_size), (54, 57, 63))
    try:
        if member.display_avatar:
            # discord.Asset -> bytes
            avatar_bytes = io.BytesIO()
            # Use a default size for fetch to limit file size
            # (caller must await display_avatar.read(), so we do it above the generator)
            # Here we assume caller already fetched the bytes and passed binary; since we can't await inside,
            # this utility should be called from an async context that has avatar_bytes ready.
    except Exception:
        pass


    # Since we can't await, the Cog will provide avatar bytes via helper


    # Card panels
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    odraw.rounded_rectangle((30, 30, W-30, H-30), radius=28, fill=(0, 0, 0, 60))
    bg = Image.alpha_composite(bg.convert("RGBA"), overlay)


    # Text
    title_font = _load_font(64)
    name_font = _load_font(48)
    small_font = _load_font(32)


    title = "Welcome to"
    draw = ImageDraw.Draw(bg)
    draw.text((320, 100), title, font=title_font, fill=(255, 255, 255))
    draw.text((320, 170), guild_name, font=title_font, fill=(255, 255, 255))


    member_line = f"{member.display_name}"
    draw.text((320, 250), member_line, font=name_font, fill=(220, 220, 220))
    draw.text((320, 300), "We're glad you're here!", font=small_font, fill=(210, 210, 210))

    # Placeholder avatar circle (cog will paste real one)
    mask = _rounded_mask(pfp_size)
    avatar_img = avatar_img.resize((pfp_size, pfp_size))
    bg.paste(avatar_img, (40, 70), mask)


    output = io.BytesIO()
    bg.convert("RGB").save(output, format="PNG", optimize=True)
    output.seek(0)
    return output




def paste_avatar_on_card(card_png: io.BytesIO, avatar_png: bytes, pos=(40, 70), size=260) -> io.BytesIO:
    card = Image.open(card_png)
    avatar = Image.open(io.BytesIO(avatar_png)).convert("RGB").resize((size, size))
    mask = _rounded_mask(size)
    card.paste(avatar, pos, mask)
    out = io.BytesIO()
    card.convert("RGB").save(out, format="PNG", optimize=True)
    out.seek(0)
    return out
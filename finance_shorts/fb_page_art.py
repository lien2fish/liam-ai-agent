"""FB 粉專封面（1640×624）。沿用頻道橫幅的深藍＋金字；手機只顯示中間約 1110 寬，字都放在中間 1000 內。
大頭貼直接用 YouTube 頻道現用的那張（同品牌）。
用法：python3 finance_shorts/fb_page_art.py → 試做成品/FB粉專/封面.png、封面_手機檢查.png
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from channel_art import GOLD, HEAVY, INK, MED, OUT, centered, navy

W, H = 1640, 624


def cover():
    img = navy(W, H, W * 0.35, H * 0.3)
    glow = Image.new("L", (W, H))
    ImageDraw.Draw(glow).ellipse((W / 2 - 600, H / 2 - 170, W / 2 + 600, H / 2 + 170), fill=90)
    img = Image.composite(Image.new("RGB", (W, H), (40, 60, 100)), img, glow.filter(ImageFilter.GaussianBlur(110)))
    d = ImageDraw.Draw(img)
    cy = H / 2
    centered(d, (W / 2, cy - 95), "金錢怪物", ImageFont.truetype(HEAVY, 128), GOLD)
    centered(d, (W / 2, cy + 15), "一睜眼，就是錢的世界", ImageFont.truetype(MED, 50), INK)
    tag = "1 分鐘看懂跟你有關的錢"
    f = ImageFont.truetype(MED, 36)
    l, t, r, b = d.textbbox((0, 0), tag, font=f)
    w = r - l + 60
    d.rounded_rectangle((W / 2 - w / 2, cy + 80, W / 2 + w / 2, cy + 80 + 60), 30, outline=GOLD, width=3)
    centered(d, (W / 2, cy + 110), tag, f, GOLD)
    out = OUT / "FB粉專"
    out.mkdir(exist_ok=True)
    img.save(out / "封面.png")
    mw = round(H * 16 / 9)
    img.crop(((W - mw) // 2, 0, (W + mw) // 2, H)).save(out / "封面_手機檢查.png")
    print(f"  🖼  {out / '封面.png'}")


if __name__ == "__main__":
    cover()

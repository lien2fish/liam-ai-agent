"""長片自訂縮圖（1280×720）：片中畫面當背景、左側漸層、兩行大字（第二行金色放重點數字）、紅色小標、右下角頻道標誌。

規則（2026-12-21，參考小豬玉經驗）：每行 ≤7 字、最多兩行＋小標；數字只用標題／片中出現過的；背景只用片中用過的素材（授權已在說明欄）。
設定在 long_thumbs.json：{"集": {"pick": 片中第幾個素材, "lines": [第一行, 第二行], "tag": 小標}}
用法：python3 finance_shorts/long_thumbs.py [集 ...] → <集>/thumb.jpg；--upload 依 youtube.json 的 video_id 上傳
"""
import json, re, subprocess, sys, urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
W, H = 1280, 720
HEAVY = "/Users/lien/Library/Fonts/SourceHanSansTC-Heavy.otf"
WHITE, GOLD, RED = (255, 255, 255), (255, 206, 64), (214, 40, 40)
LOGO = ROOT / "試做成品" / "FB粉專" / "大頭貼.jpg"


def assets(ep):
    html = (ROOT / ep / "index.html").read_text()
    seen = []
    for p in re.findall(r'src="(?:\.\./)?(shared/(?:broll|bg)/[^"]+\.(?:mp4|jpg|png|webp))"', html):
        if p not in seen and (ROOT / p).exists():
            seen.append(p)
    return seen


def background(ep, pick):
    p = ROOT / assets(ep)[pick]
    if p.suffix == ".mp4":
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                   capture_output=True, text=True).stdout)
        out = ROOT / ep / "_thumb_bg.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * 0.4:.2f}", "-i", str(p), "-frames:v", "1", str(out)], check=True)
        img = Image.open(out).convert("RGB")
        out.unlink()
    else:
        img = Image.open(p).convert("RGB")
    s = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def fit(d, text, size, maxw):
    while True:
        f = ImageFont.truetype(HEAVY, size)
        if d.textlength(text, font=f) <= maxw or size < 60:
            return f
        size -= 4


def make(ep, spec):
    img = ImageEnhance.Color(background(ep, spec["pick"])).enhance(1.15)
    shade = Image.new("L", (W, H))
    for x in range(W):
        shade.paste(int(max(0, 200 - x * 0.26)), (x, 0, x + 1, H))
    img = Image.composite(Image.new("RGB", (W, H)), img, shade)
    d = ImageDraw.Draw(img)
    y = 90
    for i, (text, color, size) in enumerate(zip(spec["lines"], (WHITE, GOLD), (150, 170))):
        f = fit(d, text, size, W - 260)
        d.text((60, y), text, font=f, fill=color, stroke_width=10, stroke_fill=(0, 0, 0))
        y = d.textbbox((60, y), text, font=f, stroke_width=10)[3] + 20
    if spec.get("tag"):
        f = ImageFont.truetype(HEAVY, 64)
        l, t, r, b = d.textbbox((0, 0), spec["tag"], font=f)
        d.rounded_rectangle((52, y + 10, 52 + r - l + 48, y + 10 + b - t + 40), 16, fill=RED)
        d.text((76 - l, y + 30 - t), spec["tag"], font=f, fill=WHITE)
    logo = Image.open(LOGO).convert("RGB").resize((130, 130), Image.LANCZOS)
    mask = Image.new("L", (130, 130))
    ImageDraw.Draw(mask).ellipse((0, 0, 129, 129), fill=255)
    img.paste(logo, (W - 160, H - 160), mask)
    out = ROOT / ep / "thumb.jpg"
    img.save(out, quality=90)
    return out


def upload(ep, path, spec):
    import publish
    vid = spec.get("video_id") or json.loads((ROOT / ep / "youtube.json").read_text())["video_id"]
    req = urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                                 data=path.read_bytes(), method="POST",
                                 headers={"Authorization": "Bearer " + publish.token(), "Content-Type": "image/jpeg"})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    return vid, r["items"][0]["maxres"]["url"] if "maxres" in r["items"][0] else r["items"][0]["default"]["url"]


def main():
    specs = json.loads((ROOT / "long_thumbs.json").read_text())
    eps = [a for a in sys.argv[1:] if not a.startswith("--")] or list(specs)
    for ep in eps:
        out = make(ep, specs[ep])
        print(f"  🖼  {out.relative_to(ROOT)}")
        if "--upload" in sys.argv:
            print("     ⬆️ ", *upload(ep, out, specs[ep]))


if __name__ == "__main__":
    main()

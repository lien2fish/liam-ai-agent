"""惜食便當捐款卡右下角愛心 — 單獨輸出版，內容改為 單位／簽名／日期 填寫欄。

來源＝成品點陣圖 惜食便當捐款卡_印刷40cm.png（無原始向量），
做法：抽出愛心輪廓 alpha → 放大 → 重繪白色填寫欄。

輸出 RGB 透明 PNG／預覽／.ai，以及送印用 DeviceCMYK PDF。

用法：python3 design/bento_heart_fields.py [--width-cm 30] [--dpi 300] [--bleed-mm 0]
"""

import argparse
import os
import zlib

import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont

BASE = "/Users/lien/Desktop/02_鉅鑫管理顧問/鉅鑫專案/惜食廚房/惜食廚房輸出/惜食便當捐款卡（已完成）"
SRC = os.path.join(BASE, "惜食便當捐款卡_印刷40cm.png")
FONT = "/System/Library/Fonts/STHeiti Medium.ttc"
ICC = "/System/Library/ColorSync/Profiles/Generic CMYK Profile.icc"

HEART_RGB = (242, 72, 50)
CARD_BG = (252, 249, 242)
FIELDS = ["單位", "簽名", "日期"]
ROW_FRACS = (0.30, 0.46, 0.62)
SIDE_MARGIN_FRAC = 0.045  # 每行文字塊距愛心邊緣
FONT_FRAC = 0.068  # 字面高 / 愛心寬
GAP_FRAC = 0.022  # 冒號到底線的間距
RULE_FRAC = 0.0035  # 底線粗細
CLEFT_FIT_ROWS = 30  # 外推凹口尖點時取樣的列數
TIP_FIT_ROWS = 150  # 外推底部尖角時取樣的列數
TIP_SUBSAMPLE = 4  # 合成尖角每列的垂直取樣數
CUT_LINE_MM = 0.25  # 模切導引線線寬（實印 K100）
CUT_SPOT = "CutContour"  # 刀模層特別色名稱
CUT_TOL_PX = 1.0  # 刀模路徑簡化容差（0.08mm，跟得上實印黑線）


def runs(row):
    idx = np.nonzero(row)[0]
    if not len(idx):
        return []
    breaks = np.nonzero(np.diff(idx) > 1)[0]
    out, start = [], idx[0]
    for i in breaks:
        out.append((start, idx[i]))
        start = idx[i + 1]
    out.append((start, idx[-1]))
    return out


def gaps(row):
    idx = np.nonzero(row)[0]
    breaks = np.nonzero(np.diff(idx) > 1)[0]
    return [(idx[i] + 1, idx[i + 1] - 1) for i in breaks]


def cut_band(alpha, px):
    """輪廓內側寬 px 的細線覆蓋率。

    畫在內側而非騎線上，外形一像素都不動。
    ⚠️ 用圓形結構元素侵蝕，不能用 MinFilter：方形 SE 走的是 Chebyshev 距離，
    45 度斜邊會侵蝕掉 px×√2，實測線寬從 0.25mm 胖到 0.36mm。
    ⚠️ 補零而非複製邊界——愛心最寬處貼齊影像左右緣，複製邊界會讓那兩段侵蝕不到。
    """
    a = np.array(alpha, np.float32) / 255.0
    H, W = a.shape
    pad = np.pad(a, px, constant_values=0.0)
    inner = np.ones_like(a)
    for dy in range(-px, px + 1):
        for dx in range(-px, px + 1):
            if dy * dy + dx * dx > px * px:
                continue
            np.minimum(inner, pad[px + dy : px + dy + H, px + dx : px + dx + W], inner)
    # 除以 a 而非直接相減：最外圈半透明像素的覆蓋率整份都屬於細線，
    # 相減會讓它只染一半黑，鋸齒邊外側留一圈淡粉色光暈。
    # 兩者的含墨量相同（band × a 恆等於 a − inner），只是顏色歸屬正確。
    return np.clip((a - inner) / np.maximum(a, 1e-6), 0, 1)


def trace_contour(mask):
    """Moore 鄰域輪廓追蹤，回傳外輪廓像素序列。愛心是單連通、無孔。"""
    nb = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    H, W = mask.shape
    ys, xs = np.nonzero(mask)
    i = int(np.argmin(ys.astype(np.int64) * W + xs))
    start = (int(ys[i]), int(xs[i]))
    cur, back = start, (start[0], start[1] - 1)
    out = [start]
    while len(out) < 8 * (H + W):
        d0 = nb.index((back[0] - cur[0], back[1] - cur[1]))
        for k in range(1, 9):
            dy, dx = nb[(d0 + k) % 8]
            n = (cur[0] + dy, cur[1] + dx)
            if 0 <= n[0] < H and 0 <= n[1] < W and mask[n]:
                py, px_ = nb[(d0 + k - 1) % 8]
                back = (cur[0] + py, cur[1] + px_)
                cur = n
                break
        else:
            break
        if cur == start:
            break
        out.append(cur)
    return np.array([(x, y) for y, x in out], np.float64)


def simplify(pts, tol):
    """Douglas-Peucker。容差取 0.25mm，順帶把來源點陣圖的鋸齒抖動濾掉。"""
    keep = np.zeros(len(pts), bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, b = pts[i], pts[j]
        d = b - a
        L = float(np.hypot(*d))
        seg = pts[i + 1 : j]
        if L < 1e-9:
            dist = np.hypot(*(seg - a).T)
        else:
            dist = np.abs(d[0] * (seg[:, 1] - a[1]) - d[1] * (seg[:, 0] - a[0])) / L
        k = int(np.argmax(dist))
        if dist[k] > tol:
            k += i + 1
            keep[k] = True
            stack += [(i, k), (k, j)]
    return pts[keep]


def cut_path(mask):
    raw = trace_contour(mask)
    pts = simplify(raw, CUT_TOL_PX)
    print(f"刀模路徑：輪廓 {len(raw)} 點 → 簡化 {len(pts)} 點（容差 {CUT_TOL_PX:g}px）")
    return pts


def path_ops(pts, dpi, H):
    s = dpi / 72.0
    seg = [
        f"{x/s:.2f} {(H-y)/s:.2f} {'m' if i == 0 else 'l'}"
        for i, (x, y) in enumerate(pts)
    ]
    return " ".join(seg) + " h"


def extend_tip(alpha):
    """補回底部尖角。

    來源卡片上的愛心被卡片下緣切平，下緣兩側外推到交點才是完整輪廓。
    半寬對 y 是二次的（線性擬合殘差 5.3px、二次 0.34px），故用二次外推。
    """
    h, w = alpha.shape
    xs = np.arange(w)

    def edge(row):
        idx = np.nonzero(row > 0.5)[0]
        lo, hi = idx.min(), idx.max()
        l = lo - (row[lo] - 0.5) / max(row[lo] - row[lo - 1], 1e-6) if lo else float(lo)
        r = (
            hi + (row[hi] - 0.5) / max(row[hi] - row[hi + 1], 1e-6)
            if hi + 1 < w
            else float(hi)
        )
        return l, r

    fit = range(h - TIP_FIT_ROWS, h - 2)
    pairs = [edge(alpha[y]) for y in fit]
    half = np.array([(r - l) / 2 for l, r in pairs])
    cx = float(np.mean([(l + r) / 2 for l, r in pairs]))
    coef = np.polyfit(np.array(fit), half, 2)
    y_tip = min(t.real for t in np.roots(coef) if abs(t.imag) < 1e-9 and t.real > h - 3)

    extra = int(np.ceil(y_tip)) - h + 1
    out = np.zeros((h + extra, w), np.float32)
    out[:h] = alpha
    for i in range(extra):
        acc = np.zeros(w)
        for s in range(TIP_SUBSAMPLE):
            hw = max(np.polyval(coef, h + i + (s + 0.5) / TIP_SUBSAMPLE), 0.0)
            acc += np.clip(
                np.minimum(xs + 1, cx + hw) - np.maximum(xs, cx - hw), 0, 1
            )
        out[h + i] = acc / TIP_SUBSAMPLE
    print(f"尖角：來源切平於 y={h-1}，外推尖點 y={y_tip:.1f}（補 {extra} 列）")
    return np.clip(out, 0, 1), h


def heart_alpha():
    """回傳愛心的去背 alpha（來源解析度）。

    上緣凹口下半段被白色線稿愛心蓋住、判不出來，改用凹口兩側邊緣線性外推到交點補回，
    否則實心化會把凹口切成平底。
    """
    rgb = np.array(Image.open(SRC).convert("RGB")).astype(int)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    red = (r > 180) & (g < 110) & (b < 90)
    ys, xs = np.nonzero(red)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1

    red = red[y0:y1, x0:x1]
    g = g[y0:y1, x0:x1]
    h, w = red.shape
    cx = (w - 1) / 2.0

    two_lobe = [
        y
        for y in range(h)
        for seg in [runs(red[y])]
        if len(seg) == 2 and seg[0][1] < cx < seg[1][0]
    ]
    y_last = max(two_lobe)  # 再往下就被白色線稿干擾，判讀不可信

    cleft = {}
    for y in range(y_last + 1):
        # 不強求該列只有兩段：邊緣鋸齒偶爾會多切出一段，漏判會讓整列填成紅槓
        for lo, hi in gaps(red[y]):
            if lo <= cx <= hi:
                cleft[y] = (lo, hi)
                break
    fit = sorted(cleft)[-CLEFT_FIT_ROWS:]
    ls, rs = np.array([cleft[y][0] for y in fit]), np.array([cleft[y][1] for y in fit])
    (la, lb), (ra, rb) = np.polyfit(fit, ls, 1), np.polyfit(fit, rs, 1)
    y_tip = int(round((rb - lb) / (la - ra)))
    for y in range(y_last + 1, y_tip + 1):
        lo, hi = int(round(la * y + lb)), int(round(ra * y + rb))
        if lo <= hi:
            cleft[y] = (lo, hi)

    sil = np.zeros((h, w), bool)
    for y in range(h):
        seg = runs(red[y])
        if not seg:
            continue
        sil[y, seg[0][0] : seg[-1][1] + 1] = True
        if y in cleft:
            lo, hi = cleft[y]
            sil[y, lo : hi + 1] = False

    # 外緣抗鋸齒沿用原圖真值（奶白底 G=249 → 紅 G=72 的覆蓋率），
    # 凹口內是白色線稿故 edge=0，不會誤填。
    edge = np.clip((CARD_BG[1] - g) / float(CARD_BG[1] - HEART_RGB[1]), 0, 1)
    silimg = Image.fromarray((sil * 255).astype(np.uint8))
    outer = np.array(silimg.filter(ImageFilter.MaxFilter(5))) > 0
    soft = np.array(silimg.filter(ImageFilter.GaussianBlur(0.7))) / 255.0

    alpha = np.maximum(np.where(outer, edge, 0.0), soft)
    print(f"凹口：可辨識到 y={y_last}，外推尖點 y={y_tip} x={la*y_tip+lb:.0f}")
    alpha, body_h = extend_tip(alpha)
    return (alpha * 255).astype(np.uint8), body_h


def steepen(alpha_img, lo=0.25, hi=0.75):
    a = np.array(alpha_img).astype(np.float32) / 255.0
    a = np.clip((a - lo) / (hi - lo), 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))


def ink_metrics(text, font):
    """CJK 的 textbbox 回傳 layout box 不是墨色框，改實際 render 取 getbbox。"""
    pad = font.size
    tmp = Image.new("L", (len(text) * font.size * 2 + 2 * pad, font.size * 3), 0)
    ImageDraw.Draw(tmp).text((pad, pad), text, font=font, fill=255)
    l, t, r, b = tmp.getbbox()
    return l - pad, t - pad, r - l, b - t


def heart_cmyk():
    """愛心紅的 CMYK 值。走 ICC 轉一次就好，不要每個像素各轉一次。"""
    patch = Image.new("RGB", (8, 8), HEART_RGB)
    out = ImageCms.profileToProfile(
        patch,
        ImageCms.createProfile("sRGB"),
        ImageCms.getOpenProfile(ICC),
        renderingIntent=ImageCms.Intent.PERCEPTUAL,
        outputMode="CMYK",
    )
    return out.getpixel((4, 4))


def cmyk_to_srgb(cmyk, w, h):
    patch = Image.new("CMYK", (w, h), tuple(int(v) for v in cmyk))
    return ImageCms.profileToProfile(
        patch,
        ImageCms.getOpenProfile(ICC),
        ImageCms.createProfile("sRGB"),
        renderingIntent=ImageCms.Intent.PERCEPTUAL,
        outputMode="RGB",
    )


def write_pdf(objs, out_pdf):
    with open(out_pdf, "wb") as f:
        f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = {}
        for n in sorted(objs):
            offsets[n] = f.tell()
            f.write(f"{n} 0 obj\n".encode() + objs[n] + b"\nendobj\n")
        xref = f.tell()
        f.write(f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode())
        for n in sorted(objs):
            f.write(f"{offsets[n]:010d} 00000 n \n".encode())
        f.write(
            f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n".encode()
        )


def cut_pdf(cut, dpi, W, H, out_pdf):
    """只有刀模路徑的向量檔，供廠商開刀模。與送印檔同尺寸同原點，可直接疊。"""
    w_pt, h_pt = W / dpi * 72.0, H / dpi * 72.0
    content = (
        f"q /CS0 CS 1 SCN {CUT_LINE_MM / 25.4 * 72.0:.2f} w 1 j 1 J\n"
        f"{path_ops(cut, dpi, H)}\nS Q"
    ).encode()
    write_pdf(
        {
            1: b"<< /Type /Catalog /Pages 2 0 R >>",
            2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            3: (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w_pt:.2f} {h_pt:.2f}] "
                f"/TrimBox [0 0 {w_pt:.2f} {h_pt:.2f}] "
                f"/Resources << /ColorSpace << /CS0 5 0 R >> >> /Contents 4 0 R >>"
            ).encode(),
            4: f"<< /Length {len(content)} >>\nstream\n".encode()
            + content
            + b"\nendstream",
            5: f"[/Separation /{CUT_SPOT} /DeviceCMYK 6 0 R]".encode(),
            6: b"<< /FunctionType 2 /Domain [0 1] /C0 [0 0 0 0] /C1 [0 1 0 0] /N 1 >>",
        },
        out_pdf,
    )


def cmyk_pdf(shape_alpha, ink, band, cut, dpi, bleed_mm, out_pdf, spot=True):
    """DeviceCMYK + FlateDecode 自組 PDF，透明走 SMask。

    白字＝不上墨（露出紙白），故直接以覆蓋率扣墨，不把整張圖丟進 ICC——
    那會讓純白被推成 1~2% 的髒墨。
    """
    base = heart_cmyk()
    a = shape_alpha
    bleed_px = int(round(bleed_mm / 25.4 * dpi))
    if bleed_px:
        a = a.filter(ImageFilter.MaxFilter(bleed_px * 2 + 1))

    keep = 1.0 - np.array(ink, dtype=np.float32) / 255.0
    W, H = ink.size
    # 輪廓外一律歸零：形狀不能只靠 SMask，RIP 沒吃到軟遮罩時
    # 滿版紅會整張印出來，歸零後最差也只是白紙上的愛心。
    inside = np.array(a) > 0
    b = band * keep  # 白字不與細線重疊，相乘只是保險
    planes = []
    for i, v in enumerate(base):
        plane = v * keep * (1.0 - b)
        if i == 3:
            plane = plane + 255.0 * b  # 細線走 K100 單色黑，不用四色黑
        planes.append(
            np.where(inside, np.clip(plane + 0.5, 0, 255), 0).astype(np.uint8)
        )
    raw = np.stack(planes, axis=-1).tobytes()

    img = zlib.compress(raw, 6)
    smask = zlib.compress(np.array(a).tobytes(), 6)
    w_pt, h_pt = W / dpi * 72.0, H / dpi * 72.0
    cut_w = CUT_LINE_MM / 25.4 * 72.0
    # 刀模層：Separation 特別色＋疊印，不上墨也不去掉底下的紅
    # ⚠️ 描邊要用大寫 CS/SCN，小寫是填色用的，設錯會靜默不畫
    body = f"q {w_pt:.2f} 0 0 {h_pt:.2f} 0 0 cm /Im0 Do Q"
    if spot:
        body += (
            f"\nq /GS0 gs /CS0 CS 1 SCN {cut_w:.2f} w 1 j 1 J\n"
            f"{path_ops(cut, dpi, H)}\nS Q"
        )
    content = body.encode()

    objs = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        3: (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w_pt:.2f} {h_pt:.2f}] "
            f"/TrimBox [0 0 {w_pt:.2f} {h_pt:.2f}] "
            f"/Resources << /XObject << /Im0 5 0 R >>"
            + (" /ColorSpace << /CS0 7 0 R >> /ExtGState << /GS0 8 0 R >>" if spot else "")
            + f" >> /Contents 4 0 R >>"
        ).encode(),
        4: f"<< /Length {len(content)} >>\nstream\n".encode()
        + content
        + b"\nendstream",
        5: (
            f"<< /Type /XObject /Subtype /Image /Width {W} /Height {H} "
            f"/ColorSpace /DeviceCMYK /BitsPerComponent 8 /Filter /FlateDecode "
            f"/SMask 6 0 R /Length {len(img)} >>\nstream\n"
        ).encode()
        + img
        + b"\nendstream",
        6: (
            f"<< /Type /XObject /Subtype /Image /Width {W} /Height {H} "
            f"/ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /FlateDecode "
            f"/Length {len(smask)} >>\nstream\n"
        ).encode()
        + smask
        + b"\nendstream",
    }
    if spot:
        objs[7] = f"[/Separation /{CUT_SPOT} /DeviceCMYK 9 0 R]".encode()
        objs[8] = b"<< /Type /ExtGState /OP true /op true /OPM 1 >>"
        objs[9] = (
            b"<< /FunctionType 2 /Domain [0 1] /C0 [0 0 0 0] /C1 [0 1 0 0] /N 1 >>"
        )

    write_pdf(objs, out_pdf)
    pct = [round(v / 255 * 100, 1) for v in base]
    print(
        f"CMYK 底色 {base} = C{pct[0]} M{pct[1]} Y{pct[2]} K{pct[3]}％，出血 {bleed_mm:g}mm"
        f"，上墨面積 {inside.mean()*100:.1f}％"
    )
    print(
        f"細黑線 K100 寬 {CUT_LINE_MM:g}mm"
        + (f"／刀模層特別色 {CUT_SPOT}（疊印、不上墨）" if spot else "／主檔不含刀模層")
    )


def build(width_cm, dpi, outdir, bleed_mm=0.0, spot=True):
    arr, body_h = heart_alpha()
    a_src = Image.fromarray(arr)
    target_w = int(round(width_cm / 2.54 * dpi))
    target_h = int(round(target_w * a_src.height / a_src.width))
    alpha = steepen(a_src.resize((target_w, target_h), Image.LANCZOS))
    body_h_px = round(body_h * target_w / a_src.width)  # 尖角不參與文字定位

    m = np.array(alpha) > 128
    ink = Image.new("L", (target_w, target_h), 0)  # 白色文字的覆蓋率，CMYK 端當作留白
    draw = ImageDraw.Draw(ink)

    font = ImageFont.truetype(FONT, int(target_w * FONT_FRAC))
    gap = int(target_w * GAP_FRAC)
    rule = max(2, int(target_w * RULE_FRAC))
    margin = int(target_w * SIDE_MARGIN_FRAC)

    rows = []
    avail = []
    for f in ROW_FRACS:
        y = int(body_h_px * f)
        xs = np.nonzero(m[y])[0]
        rows.append(y)
        avail.append((xs.min(), xs.max()))

    block_w = min(hi - lo for lo, hi in avail) - 2 * margin
    cx = (m.shape[1] - 1) / 2.0
    x_left = int(cx - block_w / 2)

    metrics = {t: ink_metrics(f"{t}：", font) for t in FIELDS}
    label_w = max(v[2] for v in metrics.values())
    line_x0 = x_left + label_w + gap
    line_x1 = x_left + block_w

    for y, name in zip(rows, FIELDS):
        dx, dy, _, ink_h = metrics[name]
        draw.text((x_left - dx, y - ink_h / 2 - dy), f"{name}：", font=font, fill=255)
        base = int(y + ink_h / 2)
        draw.rounded_rectangle(
            [line_x0, base - rule, line_x1, base], radius=rule // 2, fill=255
        )

    line_px = max(1, round(CUT_LINE_MM / 25.4 * dpi))
    band = cut_band(alpha, line_px)
    cut = cut_path(np.array(alpha) > 128)

    flat = np.array(
        Image.composite(
            Image.new("RGB", (target_w, target_h), (255, 255, 255)),
            Image.new("RGB", (target_w, target_h), HEART_RGB),
            ink,
        ),
        dtype=np.float32,
    )
    flat *= 1.0 - band[..., None]  # 細黑線
    heart = Image.fromarray(flat.astype(np.uint8)).convert("RGBA")
    heart.putalpha(alpha)
    # 同理：.ai 與透明 PNG 的遮罩外也不要留紅色底
    hp = np.array(heart)
    hp[..., :3][hp[..., 3] == 0] = 255
    heart = Image.fromarray(hp)

    os.makedirs(outdir, exist_ok=True)
    stem = f"惜食便當愛心_填寫欄_{width_cm:g}cm"
    png = os.path.join(outdir, stem + "_透明.png")
    heart.save(png)

    prev = Image.new("RGB", (target_w + 240, target_h + 240), CARD_BG)
    prev.paste(heart, (120, 120), heart)
    prev.save(os.path.join(outdir, stem + "_預覽.png"))

    ai = os.path.join(outdir, stem + ".ai")
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas

    pw, ph = target_w / dpi * 72.0, target_h / dpi * 72.0
    c = canvas.Canvas(ai, pagesize=(pw, ph))
    c.drawImage(ImageReader(png), 0, 0, pw, ph, mask="auto")
    from reportlab.lib.colors import CMYKColorSep

    c.setStrokeColor(CMYKColorSep(0, 1, 0, 0, spotName=CUT_SPOT, density=1))
    c.setLineWidth(CUT_LINE_MM / 25.4 * 72.0)
    path = c.beginPath()
    for i, (x, y) in enumerate(cut):
        pt = (x / dpi * 72.0, (target_h - y) / dpi * 72.0)
        (path.moveTo if i == 0 else path.lineTo)(*pt)
    path.close()
    c.drawPath(path, stroke=1, fill=0)
    c.showPage()
    c.save()

    pdf = os.path.join(outdir, stem + "_CMYK.pdf")
    cmyk_pdf(alpha, ink, band, cut, dpi, bleed_mm, pdf, spot=spot)
    cut_only = os.path.join(outdir, stem + "_刀模.pdf")
    cut_pdf(cut, dpi, target_w, target_h, cut_only)

    # 印刷模擬：走同一支 ICC 轉回 sRGB，審色看這張不要看 RGB 版
    sim = Image.composite(
        Image.new("RGB", (target_w, target_h), (255, 255, 255)),
        cmyk_to_srgb(heart_cmyk(), target_w, target_h),
        ink,
    )
    sim = Image.fromarray(
        (np.array(sim, np.float32) * (1.0 - band[..., None])).astype(np.uint8)
    )
    proof = Image.new("RGB", (target_w + 240, target_h + 240), (255, 255, 255))
    proof.paste(sim, (120, 120), alpha)
    proof.save(os.path.join(outdir, stem + "_印刷模擬.png"))

    print(
        f"愛心尺寸 {target_w}×{target_h}px @{dpi}dpi = {width_cm:g}×{target_h/dpi*2.54:.1f}cm"
    )
    print(
        f"文字塊寬 {block_w}px（{block_w/dpi*2.54:.1f}cm）／字面 {font.size}px／底線 {line_x1-line_x0}px"
    )
    for f, (lo, hi), y in zip(ROW_FRACS, avail, rows):
        print(f"  y={y} 可用 {lo}..{hi} 邊距 左{x_left-lo} 右{hi-line_x1}")
    print(
        "輸出：",
        png,
        os.path.join(outdir, stem + "_預覽.png"),
        ai,
        pdf,
        cut_only,
        os.path.join(outdir, stem + "_印刷模擬.png"),
        sep="\n  ",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--width-cm", type=float, default=30.0)
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--out", default=os.path.join(BASE, "愛心_填寫欄_20260831"))
    p.add_argument(
        "--bleed-mm", type=float, default=0.0, help="模切出血：沿輪廓外擴的紅色寬度"
    )
    p.add_argument(
        "--no-spot",
        action="store_true",
        help=f"主送印檔不放 {CUT_SPOT} 刀模層（廠商 RIP 認不出特別色會印成洋紅線時用）",
    )
    a = p.parse_args()
    build(a.width_cm, a.dpi, a.out, a.bleed_mm, spot=not a.no_spot)

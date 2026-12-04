"""아이콘·링크 미리보기 이미지 생성. 사용법: python3 make_icons.py <마크.png> <키아트.png> <site 폴더>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
MARK, ART, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
F = "/tmp/pt/package/dist/public/static/Pretendard-Black.otf"
FB = "/tmp/pt/package/dist/public/static/Pretendard-Bold.otf"
Y = (251, 197, 0)

mark = Image.open(MARK).convert("RGB")
w, h = mark.size
mark = mark.crop((2, 2, w - 2, h - 2))          # 바깥 테두리 선 제거
(OUT / "brand").mkdir(exist_ok=True)
big = mark.resize((mark.width * 4, mark.height * 4), Image.LANCZOS)
big.save(OUT / "brand" / "zzz-mark.png")

def icon(size, pad):
    im = Image.new("RGB", (size, size), (0, 0, 0))
    box = int(size * (1 - pad * 2))
    m = mark.copy()
    m.thumbnail((box, box), Image.LANCZOS) if m.width > box or m.height > box else None
    scale = box / max(m.width, m.height)
    m = mark.resize((int(mark.width * scale), int(mark.height * scale)), Image.LANCZOS)
    im.paste(m, ((size - m.width) // 2, (size - m.height) // 2))
    return im
ic = OUT / "icons"; ic.mkdir(exist_ok=True)
icon(192, .08).save(ic / "icon-192.png"); icon(512, .08).save(ic / "icon-512.png")
icon(512, .2).save(ic / "icon-maskable-512.png"); icon(180, .08).save(ic / "apple-touch-icon.png")

# 링크 미리보기 1200x630: 키아트 배경 + 왼쪽 어둡게 + 마크·제목
art = Image.open(ART).convert("RGB")
W, H = 1200, 630
s = max(W / art.width, H / art.height)
art = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
x = (art.width - W) // 2 + int(art.width * 0.08)
x = max(0, min(x, art.width - W))
og = art.crop((x, 0, x + W, H))
shade = Image.new("L", (W, H))
d = ImageDraw.Draw(shade)
for i in range(W):
    d.line([(i, 0), (i, H)], fill=int(max(0, 240 - i * 0.36)))
og = Image.composite(Image.new("RGB", (W, H), (8, 10, 22)), og, shade)
d = ImageDraw.Draw(og)
m = mark.resize((int(mark.width * 1.6), int(mark.height * 1.6)), Image.LANCZOS)
og.paste(m, (80, 120))
d.text((80, 360), "젠존제 셋팅 참고", font=ImageFont.truetype(F, 84), fill=(255, 255, 255), anchor="lm")
d.text((84, 450), "젠존제 셋팅 참고하라구~", font=ImageFont.truetype(FB, 42), fill=Y, anchor="lm")
og.save(ic / "og-image.jpg", quality=88, optimize=True)

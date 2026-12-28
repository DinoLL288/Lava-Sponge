from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import random

random.seed(7)

SIZE = 512
TEX = 'src/main/resources/assets/lavasponge/textures/block/'


def load_block(name):
    if not name.endswith('.png'):
        name += '.png'
    return Image.open(TEX + name).convert('RGBA')


def brighten(im, factor):
    r, g, b, a = im.split()
    r = r.point(lambda v: min(255, int(v * factor)))
    g = g.point(lambda v: min(255, int(v * factor)))
    b = b.point(lambda v: min(255, int(v * factor)))
    return Image.merge('RGBA', (r, g, b, a))


def place(canvas, tex, cx, cy, scale, light=1.0, glow=None, glow_col=None, shadow=True):
    """Draw a flat block texture (item-icon style) centered on (cx, cy).

    scale is an integer pixel multiplier (textures are 16x16).
    """
    n = scale * 16
    im = tex.resize((n, n), Image.NEAREST)
    if light != 1.0:
        im = brighten(im, light)
    x, y = cx - n // 2, cy - n // 2

    if glow and glow_col:
        g = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        radius = n * 1.15
        for i in range(14, 0, -1):
            rr = radius * i / 14
            gd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                       fill=glow_col + (int(6 + i * 6),))
        canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)), (0, 0))

    if shadow:
        sh = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        rw, rh = n * 0.62, n * 0.24
        sy = cy + n * 0.52
        sd.ellipse([cx - rw, sy - rh / 2, cx + rw, sy + rh / 2], fill=(8, 4, 2, 90))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (0, 0))

    canvas.alpha_composite(im, (x, y))

    # subtle cube shading: lighter top, darker bottom edge
    shade_layer = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    shd = ImageDraw.Draw(shade_layer)
    for yy in range(n):
        t = yy / n
        dark_top = 0.02
        dark_bot = 0.42
        a = (dark_bot - dark_top) * t + dark_top
        shd.line([(0, yy), (n, yy)], fill=(0, 0, 0, int(a * 255)))
    shade_layer = ImageEnhance.Brightness(shade_layer).enhance(1.0)
    canvas.alpha_composite(shade_layer, (x, y))


def draw_drip(canvas, x, top, bottom):
    d = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    dd = ImageDraw.Draw(d)
    w = max(4, (bottom - top) * 0.28)
    dd.ellipse([x - w / 2, top, x + w / 2, top + w * 1.2], fill=(255, 150, 40, 235))
    dd.ellipse([x - w / 3, bottom - 14, x + w / 3, bottom + 14], fill=(255, 200, 90, 255))
    dd.rectangle([x - w / 6, top + w * 0.8, x + w / 6, bottom - 12], fill=(255, 170, 50, 240))
    gl = d.filter(ImageFilter.GaussianBlur(4))
    canvas.alpha_composite(gl, (0, 0))
    canvas.alpha_composite(d, (0, 0))


canvas = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))

# ---- background: deep volcanic gradient ----
bg = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
bd = ImageDraw.Draw(bg)
for y in range(SIZE):
    t = y / SIZE
    r = int(24 + 20 * t)
    g = int(9 + 10 * t)
    b = int(5 + 5 * t)
    bd.line([(0, y), (SIZE, y)], fill=(r, g, b, 255))

# warm radial glow behind the hero
glow = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
for i in range(42, 0, -1):
    rr = 320 * i / 42
    gd.ellipse([256 - rr, 250 - rr, 256 + rr, 250 + rr],
               fill=(255, 120, 14, int(2 + i * 2.2)))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(24)))

# crackled lava veins
veins = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
vd = ImageDraw.Draw(veins)
x, y = 256, 330
for _ in range(20):
    px, py = x, y
    for _ in range(random.randint(4, 9)):
        nx = px + random.randint(-30, 30)
        ny = py + random.randint(8, 24)
        vd.line([px, py, nx, ny], fill=(255, 90, 10, random.randint(18, 42)),
                width=random.randint(1, 2))
        px, py = nx, ny
bg.alpha_composite(veins.filter(ImageFilter.GaussianBlur(2)))

canvas.alpha_composite(bg, (0, 0))

# ---- blocks (back to front) ----
sponge = load_block('lava_sponge.png')
wet = load_block('lava_sponge_wet.png')
lantern = load_block('magma_lantern.png')
prissian = load_block('prissian.png')

# prissian accent, back-left
place(canvas, prissian, 108, 128, 6, light=0.9)
# wet sponge, back-left of hero (darker, against the glow)
place(canvas, wet, 130, 330, 8, light=0.85, glow=True, glow_col=(30, 25, 35))
# magma lantern, back-right, glowing warmly
place(canvas, lantern, 385, 140, 8, light=1.3, glow=True, glow_col=(255, 150, 30))

# the hero: big crisp Lava Sponge
place(canvas, sponge, 268, 258, 14, light=1.06,
      glow=True, glow_col=(255, 130, 20))

# ---- drips / embers ----
draw_drip(canvas, 118, 430, 488)
draw_drip(canvas, 340, 458, 506)
draw_drip(canvas, 452, 434, 474)

sparks = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
sd = ImageDraw.Draw(sparks)
for _ in range(36):
    sx = random.randint(18, 492)
    sy = random.randint(14, 480)
    sr = random.randint(1, 3)
    alpha = random.randint(60, 210)
    col = random.choice([(255, 205, 85, alpha), (255, 120, 20, alpha), (255, 245, 180, alpha)])
    sd.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=col)
canvas.alpha_composite(sparks.filter(ImageFilter.GaussianBlur(1.5)), (0, 0))

# ---- vignette ----
vig = Image.new('L', (SIZE, SIZE), 110)
ImageDraw.Draw(vig).ellipse([-40, -40, SIZE + 40, SIZE + 40], fill=0)
vig = vig.filter(ImageFilter.GaussianBlur(90))
canvas.paste(Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 255)), (0, 0), vig)

# ---- rounded corners ----
mask = Image.new('L', (SIZE, SIZE), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=56, fill=255)
out = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
out.paste(canvas, (0, 0), mask)

out.save('curseforge_icon.png')
print("Saved curseforge_icon.png:", out.size, out.mode)
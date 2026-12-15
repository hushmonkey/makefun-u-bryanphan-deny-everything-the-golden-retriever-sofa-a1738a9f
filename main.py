# Deny Everything: golden retriever proudly seated in an exploded sofa cushion.
# Pure-stdlib editorial-cartoon rasterizer. Writes /output/entry.png when present,
# else ./entry.png beside this file. Deterministic from SEED_RUN.
import zlib, struct, random, math, os, sys

WIDTH, HEIGHT = 1024, 1024
SEED_RUN = 77
INK = (52, 38, 30)
GOLD = (232, 176, 84)
GOLD_LIGHT = (246, 206, 126)
CREAM = (250, 235, 206)
PAPER = (255, 252, 246)
SOFA = (146, 88, 110)
SOFA_LIGHT = (160, 96, 120)
RED = (214, 48, 49)


def encode_png(pixels):
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    rows = b"".join(b"\x00" + bytes(pixels[y * WIDTH * 3:(y + 1) * WIDTH * 3]) for y in range(HEIGHT))
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows, 6)) + chunk(b"IEND", b"")


class Canvas:
    def __init__(self):
        self.buf = bytearray(WIDTH * HEIGHT * 3)

    def put(self, x, y, color):
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            i = (y * WIDTH + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill_all(self, color):
        self.buf = bytearray(bytes(color) * WIDTH * HEIGHT)

    def rect(self, x0, y0, x1, y1, color):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(WIDTH, x1), min(HEIGHT, y1)
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * WIDTH + x0) * 3
            self.buf[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color, tilt=0.0):
        cs = math.cos(tilt) if tilt else 1.0
        sn = math.sin(tilt) if tilt else 0.0
        for y in range(max(0, int(cy - ry - 2)), min(HEIGHT, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(WIDTH, int(cx + rx + 3))):
                dx, dy = x - cx, y - cy
                ux, uy = dx * cs + dy * sn, -dx * sn + dy * cs
                if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1:
                    self.put(x, y, color)

    def polygon(self, points, color):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        count = len(points)
        for y in range(max(0, int(min(ys))), min(HEIGHT, int(max(ys)) + 1)):
            for x in range(max(0, int(min(xs))), min(WIDTH, int(max(xs)) + 1)):
                inside = False
                j = count - 1
                for i in range(count):
                    xi, yi = points[i]
                    xj, yj = points[j]
                    if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
                        inside = not inside
                    j = i
                if inside:
                    self.put(x, y, color)

    def stroke(self, a, b, color, width):
        ax, ay = a
        bx, by = b
        steps = int(math.hypot(bx - ax, by - ay) * 2) + 1
        radius = width // 2
        for i in range(steps + 1):
            self.ellipse(ax + (bx - ax) * i / steps, ay + (by - ay) * i / steps, radius, radius, color)

    def curve(self, p0, p1, p2, p3, color, width=6):
        prev = None
        for i in range(65):
            t = i / 64
            x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0]
            y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]
            if prev:
                self.stroke(prev, (x, y), color, width)
            prev = (x, y)


GLYPHS = {
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "N": ["101", "111", "111", "111", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "101", "101", "010"],
    "C": ["011", "100", "100", "100", "100", "100", "011"],
    "E": ["111", "100", "111", "100", "100", "100", "111"],
    "T": ["111", "010", "010", "010", "010", "010", "010"],
    "?": ["111", "001", "011", "010", "010", "000", "010"],
}


def draw_text(canvas, text, cx, cy, color, scale):
    cell = 3 * scale + 2 * scale
    x0 = int(cx - (len(text) * cell - 2 * scale) / 2)
    y0 = int(cy - 3.5 * scale)
    for ch in text:
        glyph = GLYPHS[ch]
        for r in range(7):
            for c in range(3):
                if glyph[r][c] == "1":
                    canvas.rect(x0 + c * scale, y0 + r * scale, x0 + (c + 1) * scale, y0 + (r + 1) * scale, color)
        x0 += cell


def draw_sofa(canvas):
    canvas.el if False else None
    canvas.ellipse(512, 700, 330, 150, SOFA)
    canvas.ellipse(352, 660, 110, 140, SOFA)
    canvas.ellipse(672, 660, 110, 140, SOFA)
    canvas.polygon([(330, 700), (694, 700), (712, 800), (312, 800)], (150, 92, 114))
    canvas.ellipse(512, 742, 248, 108, SOFA_LIGHT)
    for x in range(300, 730, 18):
        canvas.rect(x, 792, x + 3, 800, (120, 70, 92))
    canvas.ellipse(404, 856, 26, 26, (90, 60, 44))
    canvas.ellipse(620, 856, 26, 26, (90, 60, 44))
    canvas.ellipse(440, 845, 72, 46, CREAM)
    canvas.ellipse(584, 845, 72, 46, CREAM)


def draw_dog(canvas):
    canvas.polygon([(352, 300), (318, 180), (404, 196)], GOLD)
    canvas.polygon([(360, 292), (336, 204), (392, 214)], (150, 100, 60))
    canvas.polygon([(672, 300), (706, 180), (620, 196)], GOLD)
    canvas.polygon([(664, 292), (688, 204), (632, 214)], (150, 100, 60))
    canvas.ellipse(512, 310, 176, 150, GOLD)
    canvas.ellipse(512, 345, 150, 122, GOLD_LIGHT)
    canvas.ellipse(512, 310, 176, 150, GOLD)
    canvas.ellipse(512, 345, 150, 122, GOLD_LIGHT)
    canvas.ellipse(512, 330, 140, 110, GOLD)
    canvas.ellipse(452, 320, 30, 26, GOLD_LIGHT)
    canvas.ellipse(572, 320, 30, 26, GOLD_LIGHT)
    canvas.ellipse(452, 318, 9, 12, INK)
    canvas.ellipse(572, 318, 9, 12, INK)
    canvas.ellipse(452, 316, 17, 21, INK)
    canvas.ellipse(572, 316, 17, 21, INK)
    canvas.ellipse(452, 318, 9, 12, INK)
    canvas.ellipse(572, 318, 9, 12, INK)
    canvas.ellipse(452 + 5, 316 - 6, 5, 5, PAPER)
    canvas.ellipse(572 + 5, 316 - 6, 5, 5, PAPER)
    canvas.stroke((472, 352), (552, 352), (150, 100, 60), 5)
    canvas.ellipse(512, 378, 17, 14, INK)
    canvas.ellipse(509, 374, 5, 4, PAPER)
    canvas.curve((496, 404), (512, 428), (512, 428), (528, 404), INK, 5)
    canvas.curve((512, 418), (500, 444), (482, 444), (472, 430), INK, 5)
    canvas.curve((512, 418), (524, 444), (542, 444), (552, 430), INK, 5)
    canvas.stroke((440, 428), (474, 438), GOLD_LIGHT, 6)
    canvas.stroke((584, 428), (550, 438), GOLD_LIGHT, 6)
    for fx, fy in [(440, 300), (584, 300)]:
        canvas.ellipse(fx, fy, 17, 14, PAPER)
        canvas.ellipse(fx, fy - 18, 16, 12, PAPER)
        for k in range(-1, 2):
            canvas.ellipse(fx + k * 17, fy - 33 + abs(k) * 4, 7, 9, PAPER)
    canvas.ellipse(512, 378, 17, 14, INK)
    canvas.ellipse(509, 374, 5, 4, PAPER)


def draw_torso(canvas):
    canvas.polygon([(360, 452), (664, 452), (700, 830), (324, 830)], GOLD)
    canvas.ellipse(512, 560, 150, 120, GOLD_LIGHT)
    canvas.ellipse(512, 555, 128, 100, GOLD)
    canvas.ellipse(512, 600, 80, 60, CREAM)
    canvas.rect(392, 600, 440, 800, GOLD)
    canvas.rect(584, 600, 632, 800, GOLD)
    canvas.ellipse(400, 740, 40, 30, CREAM)
    canvas.ellipse(624, 740, 40, 30, CREAM)
    canvas.ellipse(512, 378, 17, 14, INK)
    canvas.curve((452, 486), (512, 522), (512, 522), (572, 486), INK, 6)


def build(seed):
    rnd = random.Random(seed)
    canvas = Canvas()
    canvas.fill_all((247, 228, 191))
    for y in range(758, 1024):
        canvas.rect(0, y, WIDTH, y + 1, (217, 188, 146))
    for i in range(10):
        canvas.rect(0, 758 + i * 26, WIDTH, 760 + i * 26, (191, 159, 120))
    for x in range(80, WIDTH, 150):
        canvas.rect(x, 758, x + 3, HEIGHT, (191, 159, 120))
    canvas.ellipse(820, 150, 150, 150, (252, 220, 165))
    canvas.ellipse(820, 150, 115, 115, (255, 240, 205))
    canvas.rect(70, 90, 236, 330, (122, 168, 188))
    canvas.rect(70, 90, 236, 100, (90, 132, 152))
    canvas.rect(70, 320, 236, 330, (90, 132, 152))
    for vx in (122, 176):
        for k in range(4):
            canvas.stroke((vx, 110 + k * 48), (vx + 42, 110 + k * 48), PAPER, 5)
        canvas.stroke((vx + 21, 112), (vx + 21, 308), PAPER, 5)
    canvas.rect(90, 120, 216, 300, (160, 120, 84))
    canvas.ellipse(153, 210, 52, 52, GOLD_LIGHT)
    canvas.ellipse(153, 210, 30, 30, CREAM)
    canvas.ellipse(120, 195, 8, 8, INK)
    canvas.ellipse(186, 195, 8, 8, INK)
    canvas.stroke((138, 225), (168, 225), INK, 4)
    for x in range(60, 980, 26):
        canvas.rect(x, 748, x + 2, 760, (200, 176, 146))
    canvas.ellipse(512, 610, 54, 54, (90, 60, 44))
    for k in range(12):
        ang = k * 30 * math.pi / 180
        canvas.stroke((512, 610), (512 + int(54 * math.cos(ang)), 610 + int(54 * math.sin(ang))), (90, 60, 44), 12)
    canvas.polygon([(60, 430), (246, 430), (206, 640), (100, 640)], (178, 142, 104))
    canvas.rect(60, 430, 246, 448, (198, 162, 122))
    for vx, vy, vc in [(95, 400, (206, 90, 90)), (153, 380, GOLD), (211, 400, RED)]:
        canvas.stroke((153, 460), (vx, vy + 20), (90, 120, 80), 5)
        canvas.ellipse(vx, vy, 26, 24, vc)
        canvas.ellipse(vx - 8, vy - 7, 9, 8, PAPER)
    draw_sofa(canvas)
    canvas.ellipse(588, 706, 18, 8, INK)
    for px_, py_ in [(590, 706), (650, 660), (560, 640)]:
        canvas.ellipse(px_, py_, 16, 12, PAPER)
    draw_dog(canvas)
    draw_torso(canvas)
    canvas.ellipse(590, 720, 36, 36, RED)
    for ox, oy in [(-16, -16), (16, -16), (-16, 16), (16, 16)]:
        canvas.stroke((590 + ox, 720 + oy), (590 - ox, 720 - oy), PAPER, 9)
    draw_text(canvas, "?", 700, 180, RED, 14)
    draw_text(canvas, "?", 792, 238, SOFA, 10)
    canvas.rect(300, 120, 520, 178, PAPER)
    canvas.rect(300, 120, 520, 128, GOLD)
    canvas.rect(300, 170, 520, 178, GOLD)
    canvas.rect(300, 120, 308, 178, GOLD)
    canvas.rect(512, 120, 520, 178, GOLD)
    canvas.ellipse(350, 300, 24, 60, GOLD)
    canvas.ellipse(674, 300, 24, 60, GOLD)
    draw_sofa(canvas)
    canvas.polygon([(360, 452), (664, 452), (700, 830), (324, 830)], GOLD)
    canvas.ellipse(512, 560, 150, 120, GOLD_LIGHT)
    canvas.ellipse(512, 555, 128, 100, GOLD)
    canvas.ellipse(512, 600, 80, 60, CREAM)
    canvas.rect(392, 600, 440, 800, GOLD)
    canvas.rect(584, 600, 632, 800, GOLD)
    canvas.ellipse(400, 740, 40, 30, CREAM)
    canvas.ellipse(624, 740, 40, 30, CREAM)
    for i in range(90):
        ang = rnd.uniform(0, 6.283)
        rad = rnd.uniform(0, 1) ** 0.5
        x = int(512 + math.cos(ang) * rad * 420)
        y = int(700 + math.sin(ang) * rad * 190)
        if y < 640:
            y = 640 + rnd.randrange(90)
        s = rnd.choice([7, 10, 13, 18])
        canvas.ellipse(x, y, s, s * 0.75, rnd.choice([PAPER, CREAM, GOLD]), rnd.uniform(0, 3))
    canvas.ellipse(512, 730, 180, 80, PAPER)
    canvas.ellipse(512, 722, 150, 66, PAPER)
    for i in range(28):
        ang = rnd.uniform(0, 6.283)
        x = int(512 + math.cos(ang) * rnd.uniform(90, 210))
        y = int(706 + math.sin(ang) * rnd.uniform(30, 80))
        s = rnd.choice([8, 11, 14])
        canvas.ellipse(x, y, s, s * 0.8, CREAM)
    for k in range(9):
        x = 512 + (k - 4) * 46
        y = 838 + ((k % 2) * 10)
        canvas.ellipse(x, y, 15, 11, (120, 75, 50))
        for dx in (-18, 0, 18):
            canvas.ellipse(x + dx, y - 16, 7, 8, (120, 75, 50))
    for x, y, s in [(220, 720, 10), (300, 770, 8), (150, 800, 9), (760, 760, 10), (840, 720, 8), (700, 800, 9), (420, 860, 8), (620, 880, 9)]:
        canvas.ellipse(x, y, s, s, PAPER)
    for x, y in [(150, 700), (880, 760), (220, 850)]:
        for dx in (-20, 0, 20):
            canvas.ellipse(x + dx, y - 14, 9, 11, CREAM)
        canvas.ellipse(x, y, 22, 16, CREAM)
    canvas.stroke((600, 430), (648, 478), (150, 100, 60), 7)
    canvas.stroke((648, 478), (640, 520), (120, 80, 48), 7)
    canvas.ellipse(640, 520, 12, 16, (150, 100, 60))
    canvas.stroke((424, 430), (376, 478), (150, 100, 60), 7)
    draw_text(canvas, "INNOCENT", 512, 962, INK, 8)
    return encode_png(canvas.buf)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in ("/output", here):
        if candidate == "/output" and not os.path.isdir(candidate):
            continue
        probe = os.path.join(candidate, ".probe")
        try:
            with open(probe, "wb") as fh:
                fh.write(b"x")
            os.remove(probe)
            out_dir = candidate
            break
        except OSError:
            continue
    else:
        out_dir = here
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(build(SEED_RUN))


if __name__ == "__main__":
    main()

"""Deny Everything: a golden retriever, an exploded sofa cushion, total innocence.

Pure-PIL editorial cartoon, drawn at 3x and downscaled for confident lines.
Writes a deterministic 1024x1024 PNG to /output/entry.png.
"""
import os

from PIL import Image, ImageDraw

S = 3  # supersample factor
W = 1024

INK = (51, 35, 26)
WALL = (246, 231, 199)
FLOOR = (201, 138, 90)
FLOOR_LINE = (172, 112, 70)
RUG = (176, 72, 52)
RUG_IN = (196, 96, 66)
TEAL = (31, 122, 114)
TEAL_LT = (43, 150, 140)
TEAL_DK = (23, 94, 88)
RUST = (193, 68, 46)
CAVITY = (84, 42, 32)
GOLD = (232, 168, 62)
GOLD_DK = (196, 127, 36)
CREAM = (252, 240, 214)
FLUFF = (255, 255, 252)
FLUFF_SH = (216, 228, 236)
NOSE = (40, 28, 24)


def sc(points):
    return [(x * S, y * S) for x, y in points]


def smooth(points, rounds=3):
    """Chaikin corner-cutting so polygons read as drawn curves."""
    pts = [(float(x), float(y)) for x, y in points]
    for _ in range(rounds):
        out = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            out.append((x1 * 0.75 + x2 * 0.25, y1 * 0.75 + y2 * 0.25))
            out.append((x1 * 0.25 + x2 * 0.75, y1 * 0.25 + y2 * 0.75))
        pts = out
    return pts


def poly(d, points, fill, outline=INK, width=7, rounds=3):
    d.polygon(sc(smooth(points, rounds)), fill=fill)
    if outline:
        d.line(sc(smooth(points, rounds)) + sc(smooth(points, rounds))[:1],
               fill=outline, width=width * S, joint="curve")


def jagged(d, points, fill, outline=INK, width=6):
    d.polygon(sc(points), fill=fill)
    if outline:
        d.line(sc(points) + sc(points)[:1], fill=outline,
               width=width * S, joint="curve")


def ell(d, cx, cy, rx, ry, fill, outline=INK, width=7):
    box = [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S]
    d.ellipse(box, fill=fill, outline=outline, width=width * S if outline else 1)


def rrect(d, x0, y0, x1, y1, r, fill, outline=INK, width=7):
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S,
                        fill=fill, outline=outline, width=width * S)


def arc(d, cx, cy, rx, ry, a0, a1, fill=INK, width=7):
    box = [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S]
    d.arc(box, a0, a1, fill=fill, width=width * S)


def line(d, points, fill=INK, width=6):
    d.line(sc(points), fill=fill, width=width * S, joint="curve")


def puff(d, cx, cy, r, outline=FLUFF_SH):
    """One cloud of cushion stuffing: overlapping lobes, soft blue-grey edge."""
    lobes = [(0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.18, 0.66),
             (-0.34, -0.42, 0.62), (0.36, -0.40, 0.60), (0, 0.34, 0.72)]
    for dx, dy, k in lobes:
        ell(d, cx + dx * r, cy + dy * r, r * k, r * k * 0.82, FLUFF,
            outline=outline, width=4)
    for dx, dy, k in lobes:
        ell(d, cx + dx * r, cy + dy * r, r * k - 3, r * k * 0.82 - 3, FLUFF,
            outline=None)
    # one soft inner crease so a puff reads as stuffing, not a cloud
    arc(d, cx - r * 0.18, cy - r * 0.05, r * 0.3, r * 0.2, 25, 145,
        fill=FLUFF_SH, width=4)


def drift(d, cx, cy, r):
    puff(d, cx - r * 0.95, cy + r * 0.16, r * 0.72)
    puff(d, cx + r * 0.95, cy + r * 0.16, r * 0.72)
    puff(d, cx, cy - r * 0.18, r)


def draw():
    img = Image.new("RGB", (W * S, W * S), WALL)
    d = ImageDraw.Draw(img)

    # --- room: wall, floor, rug ---
    d.rectangle([0, 748 * S, W * S, W * S], fill=FLOOR)
    line(d, [(0, 748), (W, 748)], fill=INK, width=6)
    for y in (812, 884, 956):
        line(d, [(0, y), (W, y)], fill=FLOOR_LINE, width=4)
    for x, y in ((180, 812), (620, 884), (330, 956), (830, 812)):
        line(d, [(x, y), (x, y + 64)], fill=FLOOR_LINE, width=4)
    ell(d, 512, 918, 452, 92, RUG, width=6)
    ell(d, 512, 918, 392, 68, RUG_IN, outline=None)
    # crooked picture frame: the blast knocked it askew
    jagged(d, [(118, 96), (286, 74), (302, 208), (134, 232)], TEAL_LT, width=7)
    jagged(d, [(140, 116), (268, 98), (280, 190), (152, 210)], CREAM, width=4)
    ell(d, 212, 146, 30, 30, GOLD, width=4)
    jagged(d, [(152, 208), (208, 156), (244, 188), (268, 168), (280, 192)],
           TEAL, width=4)

    # --- sofa ---
    for x in (150, 842):  # legs
        rrect(d, x, 806, x + 34, 868, 8, GOLD_DK, width=6)
    rrect(d, 96, 292, 928, 660, 54, TEAL)              # back
    rrect(d, 128, 322, 372, 606, 40, TEAL_LT, width=6)  # pristine left cushion
    rrect(d, 652, 322, 896, 606, 40, TEAL_LT, width=6)  # right cushion
    rrect(d, 392, 322, 632, 606, 40, TEAL_DK, width=6)  # centre, gutted
    for cx in (250, 774):  # tufting buttons on the survivors
        ell(d, cx, 464, 13, 13, TEAL_DK, width=4)
    # burst seam on centre back cushion: jagged tear, stuffing poking out
    jagged(d, [(452, 372), (498, 428), (470, 470), (522, 520), (492, 574),
               (540, 606), (584, 560), (548, 508), (590, 452), (546, 402),
               (566, 352), (508, 388)], CAVITY, width=6)
    puff(d, 520, 452, 40)
    puff(d, 500, 548, 34)
    rrect(d, 84, 618, 940, 824, 40, TEAL_DK)           # seat base
    rrect(d, 108, 596, 356, 700, 34, TEAL_LT, width=6)  # intact seat cushion
    rrect(d, 668, 596, 916, 700, 34, TEAL_LT, width=6)
    rrect(d, 52, 462, 196, 812, 56, TEAL)              # armrests
    rrect(d, 828, 462, 972, 812, 56, TEAL)
    ell(d, 124, 492, 58, 34, TEAL_LT, width=5)
    ell(d, 900, 492, 58, 34, TEAL_LT, width=5)

    # --- exploded centre seat cushion: crater + peeled torn flaps ---
    ell(d, 512, 700, 252, 96, CAVITY, width=7)
    jagged(d, [(252, 640), (356, 560), (398, 640), (330, 700), (262, 726),
               (308, 672)], RUST, width=7)                       # left flap
    jagged(d, [(772, 640), (668, 560), (626, 640), (694, 700), (762, 726),
               (716, 672)], RUST, width=7)                       # right flap
    jagged(d, [(396, 782), (512, 724), (628, 782), (588, 830), (512, 800),
               (436, 830)], RUST, width=7)                       # front flap
    # exposed spring boinging out of the crater, left of the dog
    spring = [(318, 640)]
    for i in range(5):
        spring.append((318 + (26 if i % 2 == 0 else -26), 612 - i * 26))
    spring.append((318, 472))
    line(d, spring, fill=(90, 90, 96), width=8)
    puff(d, 318, 452, 30)
    for x in range(330, 700, 46):  # burst stitching along the seam
        line(d, [(x, 646), (x + 20, 636)], fill=CREAM, width=5)

    # --- tail, curled out of the crater, feathered and unbothered ---
    poly(d, [(648, 742), (756, 716), (812, 646), (788, 596), (724, 640),
             (664, 688)], GOLD, width=7)
    poly(d, [(724, 640), (788, 596), (812, 646), (770, 692), (722, 686)],
         CREAM, width=5)

    # --- dog body: planted proudly in the crater ---
    poly(d, [(512, 470), (646, 540), (692, 700), (648, 792), (376, 792),
             (332, 700), (378, 540)], GOLD, width=8)              # torso+haunches
    poly(d, [(512, 520), (584, 600), (576, 748), (512, 786), (448, 748),
             (440, 600)], CREAM, width=5)                         # chest bib
    ell(d, 368, 762, 74, 42, GOLD, width=7)                       # hind paws
    ell(d, 656, 762, 74, 42, GOLD, width=7)
    for cx in (368, 656):
        for dx in (-26, 0, 26):
            line(d, [(cx + dx, 742), (cx + dx, 772)], width=5)
    # planted front leg (viewer left)
    poly(d, [(420, 620), (472, 620), (476, 782), (416, 782)], GOLD, width=7)
    ell(d, 446, 792, 46, 30, GOLD, width=7)
    for dx in (-20, 4):
        line(d, [(446 + dx, 776), (446 + dx, 800)], width=5)
    # raised front paw: the solemn oath of innocence
    poly(d, [(566, 610), (636, 548), (700, 452), (748, 478), (688, 592),
             (624, 664)], GOLD, width=7)
    ell(d, 730, 446, 56, 64, GOLD, width=8)                       # raised paw, palm out
    ell(d, 730, 466, 27, 32, GOLD_DK, width=4)                    # pad
    for dx in (-32, 0, 32):
        ell(d, 730 + dx, 398, 15, 19, GOLD, width=5)              # toes

    # --- head ---
    poly(d, [(404, 262), (330, 318), (330, 468), (384, 530), (434, 472),
             (438, 352)], GOLD_DK, width=8)                       # left ear
    poly(d, [(620, 262), (694, 318), (694, 468), (640, 530), (590, 472),
             (586, 352)], GOLD_DK, width=8)                       # right ear
    for sx in (368, 656):  # feathered ear fringe
        for i in range(3):
            arc(d, sx, 452 + i * 22, 26, 16, 20, 160, fill=GOLD, width=5)
    ell(d, 512, 372, 158, 146, GOLD, width=8)                     # skull
    poly(d, [(430, 300), (512, 244), (594, 300), (560, 268), (512, 292),
             (464, 268)], GOLD, width=5)                          # crown tuft
    ell(d, 512, 452, 96, 72, CREAM, width=6)                      # muzzle
    ell(d, 512, 416, 40, 28, NOSE, width=5)                       # nose
    ell(d, 498, 406, 13, 8, (255, 255, 255), outline=None)        # nose shine
    line(d, [(512, 444), (512, 468)], width=6)
    arc(d, 478, 452, 36, 26, 15, 130, width=7)                    # smug smile
    arc(d, 548, 452, 36, 26, 50, 165, width=7)
    arc(d, 578, 470, 20, 14, 300, 90, width=6)                    # smirk hook
    # side-eye: pupils slid hard left, lids half down, brows raised
    for cx in (448, 576):
        ell(d, cx, 352, 34, 28, (255, 255, 255), width=6)
        ell(d, cx - 18, 356, 13, 14, NOSE, outline=None)          # side-eye low-left
        ell(d, cx - 22, 350, 5, 5, (255, 255, 255), outline=None)
        # half-lidded: gold lid slab over the top half of each eye
        d.pieslice([(cx - 36) * S, (352 - 30) * S, (cx + 36) * S, (352 + 30) * S],
                   180, 360, fill=GOLD)
        line(d, [(cx - 36, 350), (cx + 36, 344)], width=8)        # lid line
    arc(d, 448, 298, 42, 24, 195, 340, width=9)                   # one brow up
    line(d, [(540, 312), (614, 306)], width=9)                    # other flat: smug

    # torn cushion shell in the foreground: he sits IN the wound
    jagged(d, [(238, 792), (330, 668), (392, 720), (356, 792), (398, 848),
               (300, 862), (252, 836)], TEAL, width=8)
    jagged(d, [(286, 796), (344, 706), (376, 748), (344, 800), (366, 836),
               (310, 842)], RUST, width=5)
    jagged(d, [(786, 792), (694, 668), (632, 720), (668, 792), (626, 848),
               (724, 862), (772, 836)], TEAL, width=8)
    jagged(d, [(738, 796), (680, 706), (648, 748), (680, 800), (658, 836),
               (714, 842)], RUST, width=5)
    # plume tail wagging up through the stuffing, viewer left
    poly(d, [(352, 760), (252, 742), (196, 660), (222, 592), (292, 640),
             (352, 692)], GOLD, width=7)
    poly(d, [(292, 640), (222, 592), (196, 660), (248, 712), (306, 700)],
         CREAM, width=5)
    # chest ruff feather cuts
    for i, y in enumerate((586, 632, 678)):
        arc(d, 512, y, 52 - i * 6, 26, 25, 155, fill=GOLD_DK, width=5)

    # --- fluff: drifts burying the sofa, evidence everywhere ---
    drift(d, 262, 726, 66)
    drift(d, 762, 726, 66)
    drift(d, 512, 812, 84)
    drift(d, 168, 872, 70)
    drift(d, 856, 872, 70)
    drift(d, 512, 916, 62)
    puff(d, 330, 836, 46)
    puff(d, 694, 836, 46)
    puff(d, 124, 612, 40)      # on the armrest
    puff(d, 900, 612, 40)
    puff(d, 446, 756, 34)      # stuck to planted paw
    puff(d, 610, 690, 30)      # stuck to chest
    # airborne tufts, still settling from the blast
    for cx, cy, r in ((226, 352, 26), (800, 330, 30), (168, 512, 22),
                      (862, 500, 24), (356, 196, 22), (676, 182, 26),
                      (96, 700, 26), (928, 706, 26)):
        puff(d, cx, cy, r)
    for cx, cy in ((262, 420), (768, 396), (392, 244), (636, 234)):
        arc(d, cx, cy, 30, 18, 200, 330, fill=FLUFF_SH, width=5)  # motion swoosh
    # torn fabric scrap dangling from the raised paw: the smoking gun
    jagged(d, [(700, 500), (748, 488), (736, 548), (756, 586), (714, 574),
               (692, 612), (686, 548)], TEAL_LT, width=6)
    # the wig: one tuft perched on the head, worn with dignity
    puff(d, 540, 222, 52)
    puff(d, 478, 238, 36)
    puff(d, 566, 428, 20)      # and one on the cheek, unnoticed

    img = img.resize((W, W), Image.LANCZOS)
    # flat editorial palette: quantize hard so the file stays small
    img = img.quantize(colors=96, method=Image.MEDIANCUT)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    draw()

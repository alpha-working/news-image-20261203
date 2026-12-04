#!/usr/bin/env python3
"""The World in One Day — Thursday 3 December 2026. Fresh renderer written from scratch."""
from PIL import Image, ImageDraw, ImageFont
import os
import textwrap

W = H = 1024
NAVY = (13, 35, 56)
NAVY2 = (18, 48, 74)
CREAM = (246, 241, 231)
PAPER = (252, 250, 244)
INK = (26, 30, 36)
RED = (196, 48, 42)
ORANGE = (222, 128, 36)
GOLD = (212, 160, 32)
TEAL = (0, 128, 118)
BROWN = (146, 96, 44)
PURPLE = (122, 62, 140)
GREY = (96, 100, 106)
LINE = (208, 200, 184)
SKY = (124, 168, 196)
SEA = (62, 110, 150)

_BASE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(_BASE, "fonts", "NotoSans-Bold.ttf")
FR = os.path.join(_BASE, "fonts", "NotoSans-Regular.ttf")

def F(path, size):
    return ImageFont.truetype(path, size)

# n, region, field, headline, detail, key_number, key_label, status, source, scene
DRAWN = [
 (1,"E. Europe","war","Kyiv mall hit Thu; Ukraine counts 25","Thu mall kills 4; Wed toll counted Thu.","25","counted Thu","CONFIRMED","BBC · Reuters","kyiv"),
 (2,"W. Africa","migration","Up to 224 feared dead off Mauritania","395 aboard, 171 survived; toll disputed.","224","feared dead*","REPORTED","BBC · IOM","boat"),
 (3,"Global","climate","November first month past +2.05°C","Provisional data; El Niño peaks soon.","+2.05°C","Nov record","REPORTED","AFP · Copernicus · WMO","climate"),
 (4,"S. Asia","politics","India backs 850-seat lower house","Upper house votes 177–65; one-third of seats for women.","850","seats backed","CONFIRMED","Reuters · AP","parliament"),
 (5,"E. Asia","courts","Kim Keon Hee gets final 5-year term","Supreme Court rules Thu; total 9 years with Nov 19 case.","5 yrs","final Thu","CONFIRMED","Reuters · Yonhap","court"),
 (6,"S. Asia","disaster","Nepal declares 3,915 missing dead","August flood missing declared Thu; toll now above 5,000.","3,915","declared dead","OFFICIAL","Guardian · CBC","nepal"),
 (7,"Middle East","humanitarian","Gaza storm floods 20,000 tents","Second major storm in a month; a child drowned.","20k","tents flooded","REPORTED","BBC · France 24","gaza"),
 (8,"Middle East","rights","UN finds likely war crimes in Lebanon","Report faults Israel and Hezbollah; Beirut protests follow.","UN","report Thu","OFFICIAL","UN · OHCHR","lebanon"),
 (9,"N. America","tech","Huang says chips were smuggled to China","Nvidia chief faces Senate Banking panel on export curbs.","chips","Senate Thu","REPORTED","BBC · Al Jazeera","chip"),
 (10,"Middle East","energy","Iran says tankers hit Hormuz mines","US says 163 vessels turned back; oil-shipping risk rises.","163","turned back","CLAIM","CBS · CNBC","hormuz"),
 (11,"NE Africa","hunger","UN famine warnings flashing red","Sudan: 19m acutely hungry; Somalia: 1.5m.","19m","Sudan hungry","OFFICIAL","UN News","famine"),
 (12,"E. Asia","diplomacy","Kim Jong Un ends China state visit","Returns via Tianjin after talks with Xi Jinping.","Xi","talks end","CONFIRMED","Yonhap · Euronews","train"),
 (13,"Caribbean","security","Haiti forces retake power plant","Haitian and Salvadoran troops retake Carrefour facilities.","power","plant retaken","REPORTED","Straits Times · UPI","haiti"),
 (14,"Space","space","Europa Clipper slingshots past Earth","20:14 UTC, about 3,200 km west of Africa; Jupiter next.","20:14","UTC flyby","OFFICIAL","NASA","clipper"),
 (15,"Oceania","quake","M5.3 quake shakes Mackay coast","No tsunami threat; homes rattled far from the epicentre.","M5.3","Queensland","CONFIRMED","ABC · Geoscience","quake"),
]

# n, headline, source, status
ALSO = [
 (16,"Riyadh debris injures 4","Reuters · SPA","CONFIRMED"),
 (17,"Ethiopia approves presidential system","BBC · Al Jazeera","CONFIRMED"),
 (18,"Epstein files bill reaches Trump","Euronews · CBC","CONFIRMED"),
 (19,"Rubio warns Ukraine war could spread","BBC · PBS","REPORTED"),
 (20,"Eisenkot nears Israeli coalition","Reuters · Al Jazeera","REPORTED"),
 (21,"Sri Lanka flood toll passes 350","DMC · Ada Derana","REPORTED"),
 (22,"Malaysia court acquits Muhyiddin","Straits Times","REPORTED"),
 (23,"Denmark joins French nuclear pact","Reuters","CONFIRMED"),
 (24,"EU orders Meta curb scam ads","EC","OFFICIAL"),
 (25,"US jobless claims lowest since 1969","UPI · CNBC","OFFICIAL"),
 (26,"Bitcoin falls 9% on encryption scare","CNBC · Al Jazeera","REPORTED"),
 (27,"Canada abandons 2030 climate target","BBC · UPI","REPORTED"),
 (28,"PNG rejects Bougainville independence vote","RNZ","REPORTED"),
 (29,"González returns to Venezuela","Al Jazeera","REPORTED"),
 (30,"Mercosur summit opens amid tensions","BA Times","REPORTED"),
 (31,"Japan rejects China sea claims","Reuters","REPORTED"),
 (32,"Russia summons UK/French envoys","France 24","REPORTED"),
 (33,"Pope condemns West Bank church fires","CBC · BBC","CONFIRMED"),
 (34,"Gaza force: 500 troops in 60 days","PBS · Al Jazeera","REPORTED"),
 (35,"DR Congo starts Ebola vaccine trial","Africanews","REPORTED"),
 (36,"Kenya begins commercial oil output","AFP","REPORTED"),
 (37,"Papua unrest kills at least 17","Guardian · RNZ","REPORTED"),
 (38,"Supreme Court weighs AR-15 bans","BBC · NPR","REPORTED"),
 (39,"Trump signs permitting reform law","CNBC · UPI","CONFIRMED"),
 (40,"Assad ex-general extradited to France","France 24","REPORTED"),
 (41,"Gaia maps billions of stars","BBC","REPORTED"),
 (42,"Sindarov leads Gukesh 5–3","FIDE","CONFIRMED"),
 (43,"NSW approves coal expansion","OilPrice","REPORTED"),
 (44,"Pacific albacore limit 56,096t","PINA","REPORTED"),
 (45,"Argentina poverty reaches 43.4%","BA Times","REPORTED"),
 (46,"UK moves to ban North Sea licences","BBC · OilPrice","REPORTED"),
 (47,"Yen near 161 per dollar","CNBC","REPORTED"),
 (48,"Hong Kong logs hottest December day","Phys.org","REPORTED"),
]

REGIONS = [("Middle East",7),("N. America",6),("E. Asia",5),("Europe",5),("E. Europe",3),
 ("Global",3),("S. America",3),("S. Asia",3),("NE Africa",2),("Oceania",2),("Pacific",2),
 ("SE Asia",2),("C. Africa",1),("Caribbean",1),("E. Africa",1),("Space",1),("W. Africa",1)]

DATE_CHECK = ("DATE CHECK — Thu 3 Dec 2026: Kyiv 25 = Wed strikes counted Thu; Thu mall strike is separate. "
 "Mauritania toll reported Thu, wreck earlier and disputed. Nepal declaration Thu covers August flood. "
 "LEFT OUT: Kim's separate 4-year term finalized 19 Nov; China Oct space-weapon test first reported/confirmed 1–2 Dec.")
LEGEND = "CONFIRMED = corroborated · OFFICIAL = agency/court · REPORTED = attributed · CLAIM = unverified"

STATUS_COLOR = {"CONFIRMED": TEAL, "OFFICIAL": NAVY2, "REPORTED": BROWN, "CLAIM": PURPLE}

def tw(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]

def wrap(d, s, f, maxw, maxlines=2):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines[:maxlines]

def scene(d, kind, x, y, w, h):
    if kind == "kyiv":
        d.rectangle([x, y, x+w, y+h], fill=(214, 200, 178))
        bw = w // 9
        for i in range(9):
            bx = x + i*bw
            bh = h - (i % 3) * 6
            d.rectangle([bx+1, y+h-bh, bx+bw-2, y+h], fill=(120, 116, 108))
            for r in range(4):
                for c in range(3):
                    d.rectangle([bx+4+c*7, y+h-bh+5+r*9, bx+7+c*7, y+h-bh+8+r*9], fill=(60, 58, 54))
        cx, cy = x + w//2, y + h - 26
        d.ellipse([cx-13, cy-13, cx+13, cy+13], fill=(232, 116, 32))
        d.ellipse([cx-6, cy-6, cx+6, cy+6], fill=(250, 196, 60))
        d.line([cx, cy, cx-30, y+6], fill=(120, 80, 40), width=2)
    elif kind == "boat":
        d.rectangle([x, y, x+w, y+h], fill=SKY)
        d.rectangle([x, y+h-14, x+w, y+h], fill=SEA)
        cx, cy = x + w//2, y + h - 22
        d.polygon([(cx-26, cy), (cx+26, cy), (cx+16, cy+9), (cx-16, cy+9)], fill=(96, 62, 34))
        d.polygon([(cx, cy-2), (cx, cy-30), (cx+20, cy-2)], fill=(250, 248, 240))
        d.line([cx, cy, cx, cy-32], fill=(60, 44, 28), width=2)
    elif kind == "climate":
        d.rectangle([x, y, x+w, y+h], fill=(250, 244, 224))
        cols = [(232, 196, 92), (230, 160, 70), (222, 116, 52), (206, 64, 44)]
        bw = w // 6
        for i, c in enumerate(cols):
            bh = 16 + i * 15
            bx = x + 24 + i * (bw + 6)
            d.rectangle([bx, y+h-bh-4, bx+bw, y+h-4], fill=c)
    elif kind == "parliament":
        d.rectangle([x, y, x+w, y+h], fill=(238, 240, 244))
        cx = x + w//2
        d.arc([cx-52, y+8, cx+52, y+52], 180, 360, fill=NAVY2, width=3)
        d.line([cx-58, y+32, cx+58, y+32], fill=NAVY2, width=3)
        d.line([cx, y+6, cx, y+14], fill=NAVY2, width=3)
        for i in range(9):
            px = cx - 48 + i * 12
            d.ellipse([px-3, y+h-16, px+3, y+h-10], fill=(ORANGE if i % 3 == 0 else TEAL))
        d.line([cx-58, y+h-6, cx+58, y+h-6], fill=NAVY2, width=2)
    elif kind == "court":
        d.rectangle([x, y, x+w, y+h], fill=(244, 238, 226))
        cx = x + w//2
        d.polygon([(cx-56, y+16), (cx+56, y+16), (cx, y+2)], fill=(110, 84, 52))
        for i in range(5):
            px = cx - 44 + i * 22
            d.rectangle([px-4, y+18, px+4, y+h-10], fill=(150, 124, 88))
        d.rectangle([cx-58, y+h-10, cx+58, y+h-5], fill=(110, 84, 52))
    elif kind == "nepal":
        d.rectangle([x, y, x+w, y+h], fill=(226, 233, 240))
        d.polygon([(x+6, y+h), (x+w//3, y+10), (x+w//2, y+h)], fill=(96, 112, 130))
        d.polygon([(x+w//3, y+h), (x+2*w//3, y+6), (x+w-6, y+h)], fill=(72, 88, 108))
        d.polygon([(x+2*w//3-10, y+16), (x+2*w//3, y+6), (x+2*w//3+10, y+16)], fill=(252, 252, 252))
    elif kind == "gaza":
        d.rectangle([x, y, x+w, y+h], fill=(216, 222, 228))
        for i in range(3):
            bx = x + 16 + i * (w//3)
            d.polygon([(bx, y+h-6), (bx+26, y+16), (bx+52, y+h-6)], fill=(226, 220, 204), outline=(140, 132, 114))
        for i in range(8):
            px = x + 10 + i * (w//8)
            d.line([px, y+4, px-4, y+14], fill=SEA, width=1)
        d.rectangle([x, y+h-8, x+w, y+h], fill=(120, 150, 175))
    elif kind == "lebanon":
        d.rectangle([x, y, x+w, y+h], fill=(242, 240, 232))
        cx = x + w//2
        d.line([cx, y+8, cx, y+h-12], fill=(90, 84, 70), width=3)
        d.line([cx-52, y+16, cx+52, y+16], fill=(90, 84, 70), width=3)
        for s in (-1, 1):
            px = cx + s*52
            d.line([px, y+16, px-12, y+32], fill=(90, 84, 70), width=1)
            d.line([px, y+16, px+12, y+32], fill=(90, 84, 70), width=1)
            d.arc([px-14, y+26, px+14, y+40], 0, 180, fill=(150, 124, 60), width=3)
        d.line([cx-16, y+h-8, cx+16, y+h-8], fill=(90, 84, 70), width=3)
    elif kind == "chip":
        d.rectangle([x, y, x+w, y+h], fill=(236, 230, 214))
        cx, cy = x + w//2, y + h//2
        for i in range(-2, 3):
            d.line([cx+i*12, cy-22, cx+i*12, cy-30], fill=(120, 110, 88), width=2)
            d.line([cx+i*12, cy+22, cx+i*12, cy+30], fill=(120, 110, 88), width=2)
            d.line([cx-30, cy+i*10, cx-22, cy+i*10], fill=(120, 110, 88), width=2)
            d.line([cx+22, cy+i*10, cx+30, cy+i*10], fill=(120, 110, 88), width=2)
        d.rectangle([cx-22, cy-22, cx+22, cy+22], fill=(40, 46, 54))
        d.rectangle([cx-10, cy-10, cx+10, cy+10], fill=(90, 100, 112))
    elif kind == "hormuz":
        d.rectangle([x, y, x+w, y+h], fill=(200, 216, 228))
        d.rectangle([x, y+h-16, x+w, y+h], fill=SEA)
        cx = x + w//2
        d.rectangle([cx-58, y+h-30, cx+58, y+h-18], fill=(52, 58, 66))
        d.rectangle([cx+34, y+h-44, cx+52, y+h-30], fill=(200, 84, 52))
        d.rectangle([cx-50, y+h-36, cx+20, y+h-30], fill=(150, 70, 52))
        for dx in (-40, 0, 44):
            d.ellipse([cx+dx-4, y+h-12, cx+dx+4, y+h-4], fill=(30, 36, 44))
    elif kind == "famine":
        d.rectangle([x, y, x+w, y+h], fill=(246, 238, 220))
        cx = x + w//2
        d.arc([cx-46, y+18, cx+46, y+52], 0, 180, fill=(120, 90, 50), width=4)
        for i in range(3):
            px = cx - 24 + i * 24
            d.ellipse([px-5, y+12, px+5, y+22], fill=(222, 170, 60))
            d.line([px, y+22, px, y+34], fill=(120, 90, 50), width=2)
        tx = x + w - 34
        d.polygon([(tx, y+8), (tx+26, y+34), (tx-26, y+34)], fill=RED)
        d.text((tx-2, y+16), "!", font=F(FB, 15), fill=(255, 255, 255))
    elif kind == "train":
        d.rectangle([x, y, x+w, y+h], fill=(240, 234, 220))
        cx = x + w//2
        d.rectangle([cx-52, y+18, cx+52, y+38], fill=(64, 96, 76))
        for i in range(5):
            d.rectangle([cx-44+i*19, y+23, cx-32+i*19, y+32], fill=(220, 230, 220))
        d.line([x+8, y+44, x+w-8, y+44], fill=(90, 84, 70), width=2)
        for i in range(7):
            px = x + 14 + i * (w//7)
            d.line([px, y+44, px, y+49], fill=(90, 84, 70), width=2)
    elif kind == "haiti":
        d.rectangle([x, y, x+w, y+h], fill=(232, 238, 232))
        cx, cy = x + w//2, y + h//2
        d.polygon([(cx, cy-24), (cx+24, cy), (cx, cy+24), (cx-24, cy)], fill=TEAL)
        d.line([cx-10, cy+1, cx-3, cy+9], fill=(255, 255, 255), width=4)
        d.line([cx-3, cy+9, cx+12, cy-9], fill=(255, 255, 255), width=4)
    elif kind == "clipper":
        d.rectangle([x, y, x+w, y+h], fill=(16, 26, 44))
        cx, cy = x + w//2, y + h//2
        d.ellipse([cx-46, cy-16, cx+46, cy+16], outline=(150, 180, 210), width=2)
        d.ellipse([cx-13, cy-13, cx+13, cy+13], fill=(70, 130, 190))
        d.ellipse([cx-5, cy-6, cx+3, cy+2], fill=(90, 160, 110))
        d.rectangle([cx+34, cy-20, cx+44, cy-12], fill=(230, 200, 120))
        for dx, dy in ((-60, -14), (-30, 18), (56, 10), (20, -20)):
            d.ellipse([cx+dx-1, cy+dy-1, cx+dx+1, cy+dy+1], fill=(255, 255, 255))
    elif kind == "quake":
        d.rectangle([x, y, x+w, y+h], fill=(244, 236, 224))
        pts = [(x+8, y+h-16), (x+w//3, y+h-16), (x+w//2-10, y+12), (x+w//2+8, y+h-6), (x+2*w//3, y+h-16), (x+w-8, y+h-16)]
        d.line(pts, fill=RED, width=3)
        d.polygon([(x+w//2-16, y+16), (x+w//2+16, y+16), (x+w//2, y+2)], fill=RED)

def card(d, s, x, y, w, h, big=False):
    n, region, field, head, detail, keyn, keyl, status, source, sc = s
    d.rectangle([x, y, x+w, y+h], fill=PAPER, outline=LINE, width=1)
    hh = 20 if big else 17
    d.rectangle([x, y, x+w, y+hh], fill=NAVY)
    d.text((x+7, y+3), f"#{n}  {region.upper()} · {field.upper()}", font=F(FB, 11 if big else 9), fill=(255, 255, 255))
    kf = F(FB, 11 if big else 9)
    kw = tw(d, keyn, kf) + 10
    d.rectangle([x+w-kw-4, y+3, x+w-4, y+hh-3], fill=RED)
    d.text((x+w-kw+1, y+4), keyn, font=kf, fill=(255, 255, 255))
    sh = 74 if big else 48
    scene(d, sc, x+1, y+hh+1, w-2, sh)
    hy = y + hh + sh + 5
    hf = F(FB, 19 if big else 12)
    for ln in wrap(d, head, hf, w-14, 2):
        d.text((x+7, hy), ln, font=hf, fill=INK)
        hy += 21 if big else 14
    if big:
        d.text((x+7, hy+1), detail, font=F(FR, 11), fill=GREY)
    by = y + h - 20
    sf = F(FB, 9 if big else 7)
    bw = tw(d, status, sf) + 12
    d.rounded_rectangle([x+7, by, x+7+bw, by+14], radius=3, fill=STATUS_COLOR[status])
    d.text((x+13, by+2), status, font=sf, fill=(255, 255, 255))
    d.text((x+12+bw, by+2), source, font=F(FR, 9 if big else 7), fill=GREY)

def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # header
    d.rectangle([0, 0, W, 116], fill=NAVY)
    d.text((16, 10), "THE WORLD IN ONE DAY · WORLD EDITION", font=F(FB, 13), fill=GOLD)
    d.text((14, 30), "Thursday 3 December 2026", font=F(FB, 46), fill=(255, 255, 255))
    d.text((16, 86), "Events that happened or were first reported on Thu 3 Dec 2026, any time zone", font=F(FR, 13), fill=(190, 204, 218))
    d.rounded_rectangle([772, 12, 1008, 104], radius=6, outline=GOLD, width=2)
    d.text((788, 20), "48 STORIES", font=F(FB, 24), fill=(255, 255, 255))
    d.text((788, 52), "17 REGIONS · 27 FIELDS", font=F(FB, 14), fill=GOLD)
    d.text((788, 74), "15 DRAWN SCENES", font=F(FB, 14), fill=(255, 255, 255))
    # KPI strip
    d.rectangle([12, 124, 1012, 160], fill=PAPER, outline=LINE)
    kpis = [("25", "counted Thu · #1"), ("224", "feared dead* · #2"), ("+2.05°C", "Nov record · #3"), ("850", "seats backed · #4")]
    for i, (num, lab) in enumerate(kpis):
        x = 24 + i * 252
        if i:
            d.line([x-12, 130, x-12, 154], fill=LINE, width=1)
        d.text((x, 130), num, font=F(FB, 26), fill=RED)
        d.text((x + tw(d, num, F(FB, 26)) + 8, 140), lab, font=F(FR, 12), fill=GREY)
    # top cards
    for i in range(3):
        card(d, DRAWN[i], 12 + i*336, 166, 328, 196, big=True)
    # rows of 4
    rows = [(3, 368), (7, 494), (11, 620)]
    for start, y in rows:
        for i in range(4):
            card(d, DRAWN[start+i], 12 + i*252, y, 244, 120, big=False)
    # region strip
    d.rectangle([12, 748, 1012, 800], fill=(232, 238, 246), outline=LINE)
    d.text((20, 754), "STORIES BY REGION — 17 groups · counts sum to 48", font=F(FB, 12), fill=NAVY2)
    items = [f"{r} {c}" for r, c in REGIONS]
    fnt = F(FR, 11)
    for rowi, chunk in enumerate((items[:9], items[9:])):
        x = 20; y = 772 + rowi * 15
        for it in chunk:
            d.ellipse([x, y+3, x+7, y+10], fill=RED)
            d.text((x+10, y), it, font=fnt, fill=INK)
            x += tw(d, it, fnt) + 26
    # also list
    d.text((12, 806), "ALSO ON THURSDAY — #16–#48", font=F(FB, 15), fill=RED)
    d.text((812, 809), "source · status on every line", font=F(FR, 10), fill=GREY)
    lf = F(FR, 8)
    for ci in range(3):
        x = 12 + ci * 336
        for ri in range(11):
            n, head, source, status = ALSO[ci*11 + ri]
            y = 828 + ri * 11
            d.rectangle([x, y, x+17, y+9], fill=NAVY)
            d.text((x+2, y), str(n), font=F(FB, 7), fill=(255, 255, 255))
            d.text((x+21, y), f"{head} · {source} · {status}", font=lf, fill=INK)
    # footer
    d.rectangle([12, 952, 1012, 1012], fill=PAPER, outline=LINE)
    d.rectangle([12, 952, 92, 1012], fill=RED)
    d.text((22, 962), "DATE", font=F(FB, 14), fill=(255, 255, 255))
    d.text((22, 980), "CHECK", font=F(FB, 14), fill=(255, 255, 255))
    fy = 956
    for ln in wrap(d, DATE_CHECK, F(FR, 11), 900, 3):
        d.text((102, fy), ln, font=F(FR, 11), fill=INK)
        fy += 14
    d.text((102, 992), LEGEND, font=F(FR, 9), fill=GREY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)

if __name__ == "__main__":
    main()

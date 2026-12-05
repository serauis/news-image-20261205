#!/usr/bin/env python3
"""Draw the 5 December 2026 world front page (1024x1024) with Pillow.

Local composition tool only; the submitted entrypoint (main.py) is stdlib.
Variants for the candidate ladder are selected with --stories/--lead/--layout.
"""

import argparse
import math
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 28
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

INK = (20, 20, 20)
PAPER = (247, 242, 231)
RED = (178, 34, 34)
NAVY = (24, 48, 92)
TEAL = (0, 105, 105)
AMBER = (176, 106, 0)
GREY = (90, 90, 90)
RULE = (60, 60, 60)

# (region, keyword, text, highlight) in display order; lead is story 1.
STORIES = [
    ("AMERICAS", "CUBA", "condemns 'flagrant' airspace breach; military jets over Havana", ""),
    ("AMERICAS", "NVIDIA", "Jensen Huang nuclear clearance sparks US chain reaction; Trump defends him", ""),
    ("AMERICAS", "FORT HOOD", "Supreme Court won't halt execution of attack perpetrator (BBC)", ""),
    ("AMERICAS", "BOLTON", "ex-Trump adviser John Bolton sentenced to 6 months in prison", ""),
    ("AMERICAS", "CALIFORNIA", "FBI arrests Indian gangster Major Singh", ""),
    ("AMERICAS", "NASA", "ex-contractor stole moon-rover wheel to sell on Facebook", ""),
    ("AMERICAS", "OIL TANKER", "Trump loses bid to sell seized tanker; sanctions blow", ""),
    ("AFRICA", "HORN OF AFRICA", "UN seeks $2.8bn as famine hunger spreads", "big"),
    ("MIDDLE EAST", "IRAN OUTREACH", "Vance coordinates with Qatar & UAE officials on Iran", ""),
    ("MIDDLE EAST", "LEBANON", "grenade attack wounds 3 soldiers amid Hezbollah protests", ""),
    ("MIDDLE EAST", "GAZA", "winter rain floods refugee-camp tents, worsening misery", "rain"),
    ("MIDDLE EAST", "SYRIA", "Damascus won't pay Assad-era debts to Russia & Iran, minister says", ""),
    ("EUROPE", "UKRAINE", "Russian strikes kill 25, damage German embassy in Kyiv; Zelenskyy seeks interceptors", ""),
    ("EUROPE", "SAROV", "fire at Russia's largest nuclear research centre kills 5 personnel; officials: no radiation risk", ""),
    ("EUROPE", "FRANCE", "Macron urges firms not to cut youth hiring because of AI", ""),
    ("EUROPE", "TURKEY", "magnitude 5.5 earthquake in central region", ""),
    ("EUROPE", "UK", "chancellor confirms £1.2bn miners' pension fund", ""),
    ("EAST & SE ASIA-PACIFIC", "CHINA–N. KOREA", "Kim Jong Un ends first state visit to China, meets Xi Jinping (Reuters)", ""),
    ("EAST & SE ASIA-PACIFIC", "CHINA", "reported satellite-based weapon sent to missile in unprecedented space test", ""),
    ("EAST & SE ASIA-PACIFIC", "MIN ZIN", "China jails American researcher ahead of leaders' summit", ""),
    ("EAST & SE ASIA-PACIFIC", "HONG KONG", "Joshua Wong appeals 10-year sentence", ""),
    ("EAST & SE ASIA-PACIFIC", "PAPUA", "Indonesian police: at least 62 killed in riots (Al Jazeera)", ""),
    ("EAST & SE ASIA-PACIFIC", "PHILIPPINES", "VP Duterte denounces 'persecution' at impeachment trial", ""),
    ("SOUTH ASIA", "INDIA RBI", "repo rate +50bp to 6% vs inflation; home EMIs may rise", ""),
    ("SOUTH ASIA", "KUNO", "Botswana-born cheetah births 4 cubs; India's cheetahs now 66", "paw"),
    ("SOUTH ASIA", "INDIA", "parliament passes 33% women's reservation + delimitation bill", ""),
    ("SOUTH ASIA", "BANGLADESH", "Sheikh Hasina announces plan to return in early December amid Dhaka unrest", ""),
    ("SOUTH ASIA", "BANGLADESH", "ADB approves $350m education package", ""),
    ("SOUTH ASIA", "BANGLADESH", "separatist ambush kills 1 soldier, 6 missing", ""),
    ("SOUTH ASIA", "KASHMIR", "rain and snow end long dry spell", ""),
    ("SCIENCE · SPORT · CULTURE", "CLIMATE", "WMO: supersized El Niño to run into 2027, extreme-weather risk", ""),
    ("SCIENCE · SPORT · CULTURE", "OLYMPICS", "Gagan Narang unopposed as Indian Olympic Association president, 4-year term", ""),
    ("SCIENCE · SPORT · CULTURE", "CHESS", "Gukesh–Sindarov Game 9 drawn in 41 moves; Sindarov leads by two", ""),
    ("SCIENCE · SPORT · CULTURE", "IPL 2027", "auction list: 282 players incl. Stokes, Goa 16 Dec, 66 slots; no Bangladesh players", ""),
    ("SCIENCE · SPORT · CULTURE", "BIENNALE", "India Biennale '26 opens in New Delhi, 108 days to 21 Mar 2027", ""),
    ("SCIENCE · SPORT · CULTURE", "5 DECEMBER", "World Soil Day + International Volunteer Day", ""),
    ("SCIENCE · SPORT · CULTURE", "FOOTBALL", "Cesc Fàbregas enters Premier League Hall of Fame 2026", ""),
]

# Only used by >38-story ladder variants (excluded/split items; see LADDER.md).
EXTRA = [
    ("EAST & SE ASIA-PACIFIC", "AIRASIA", "carbon surcharge on international flights", ""),
    ("SOUTH ASIA", "SPICEJET", "scheduled flights suspended 5–10 December", ""),
    ("AMERICAS", "US TARIFFS", "'won't hit hard, for now'", ""),
    ("SCIENCE · SPORT · CULTURE", "BTC ETF", "large Bitcoin ETF outflows as fear index hits extreme low", ""),
    ("EUROPE", "BERLIN", "Germany summons Russian ambassador over Kyiv strike", ""),
    ("SCIENCE · SPORT · CULTURE", "QUANTUM-SAFE", "Zcash and NEAR rise as post-quantum coins gain", ""),
    ("MIDDLE EAST", "TRUMP ON IRAN", "US 'kicking the hell out of Iran', Trump says", ""),
]

REGION_COLORS = {
    "AMERICAS": NAVY,
    "AFRICA": AMBER,
    "MIDDLE EAST": (146, 64, 14),
    "EUROPE": RED,
    "EAST & SE ASIA-PACIFIC": TEAL,
    "SOUTH ASIA": (107, 47, 128),
    "SCIENCE · SPORT · CULTURE": (38, 102, 52),
}
COLUMNS = [
    ["AMERICAS", "AFRICA", "MIDDLE EAST"],
    ["EUROPE", "EAST & SE ASIA-PACIFIC"],
    ["SOUTH ASIA", "SCIENCE · SPORT · CULTURE"],
]

LEADS = {
    "btc": {
        "kicker": "LEAD STORY · MARKETS & TECHNOLOGY",
        "head": ["BITCOIN BREAKS", "BELOW $50,000"],
        "sub": "First time since August 2024 · about −15% in two days",
        "body": [
            "Fears AI/quantum computing could crack crypto encryption.",
            "NSA + 8 US tech giants urge post-quantum shift; Zcash/NEAR rise.",
            "Big ETF outflows; fear index at an extreme low.",
        ],
    },
    "ukraine": {
        "kicker": "LEAD STORY · EUROPE",
        "head": ["RUSSIAN STRIKES", "KILL 25 IN UKRAINE"],
        "sub": "German embassy building in Kyiv damaged",
        "body": [
            "Berlin summons Russia's ambassador.",
            "Zelenskyy asks allies for more interceptors.",
            "Bitcoin also breaks below $50,000 (see Markets).",
        ],
    },
    "gaza": {
        "kicker": "LEAD STORY · MIDDLE EAST",
        "head": ["WINTER RAIN FLOODS", "GAZA REFUGEE TENTS"],
        "sub": "Season's rain deepens misery in the camps",
        "body": [
            "Flooded tents as winter sets in.",
            "Bitcoin also breaks below $50,000 (see Markets).",
        ],
    },
    "cheetah": {
        "kicker": "LEAD STORY · SOUTH ASIA",
        "head": ["FOUR CHEETAH CUBS", "BORN AT KUNO"],
        "sub": "Botswana-born mother; India's cheetahs now 66",
        "body": [
            "A rare good-news lead for the day.",
            "Bitcoin also breaks below $50,000 (see Markets).",
        ],
    },
}


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def draw_atom(draw, cx, cy, r, color):
    for angle in (0, 60, 120):
        pts = []
        for t in range(0, 361, 6):
            a = math.radians(t)
            x, y = r * math.cos(a), r * 0.38 * math.sin(a)
            ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
        draw.line(pts, fill=color, width=2)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=color)


def draw_chart(draw, box, minimal=False):
    x0, y0, x1, y1 = box
    if not minimal:
        draw.rectangle(box, fill=(255, 253, 247), outline=RULE, width=2)
    else:
        draw.rectangle(box, outline=RULE, width=2)
    draw.text((x0 + 14, y0 + 10), "BTC / USD — 2 DAYS", font=font(SANS_B, 15), fill=INK)
    draw_atom(draw, x1 - 42, y0 + 34, 26, TEAL)
    gx0, gy0, gx1, gy1 = x0 + 18, y0 + 52, x1 - 18, y1 - 34
    for i in range(1, 4):
        gy = gy0 + (gy1 - gy0) * i // 4
        draw.line([gx0, gy, gx1, gy], fill=(215, 208, 192), width=1)
    # $50,000 dashed line
    ly = gy0 + int((gy1 - gy0) * 0.62)
    for x in range(gx0, gx1, 14):
        draw.line([x, ly, min(x + 8, gx1), ly], fill=RED, width=2)
    draw.text((gx0 + 2, ly - 20), "$50,000", font=font(SANS_B, 14), fill=RED)
    pts = [
        (gx0, gy0 + 8), (gx0 + 55, gy0 + 2), (gx0 + 105, gy0 + 26),
        (gx0 + 150, gy0 + 20), (gx0 + 195, gy0 + 58), (gx0 + 240, gy0 + 74),
        (gx1 - 6, gy1 - 12),
    ]
    draw.line(pts, fill=RED, width=5, joint="curve")
    ex, ey = pts[-1]
    draw.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=RED)
    draw.text((gx0 + 2, y1 - 28), "≈ −15% · first below $50k since Aug 2024",
              font=font(SANS_B, 13), fill=RED)


def draw_rain(draw, x, y):
    draw.ellipse([x, y, x + 26, y + 16], fill=(120, 160, 200))
    draw.ellipse([x + 14, y - 6, x + 40, y + 16], fill=(120, 160, 200))
    for dx in (6, 18, 30):
        draw.line([x + dx, y + 20, x + dx - 4, y + 32], fill=NAVY, width=2)


def draw_paw(draw, x, y):
    draw.ellipse([x + 8, y + 12, x + 32, y + 32], fill=AMBER)
    for dx, dy in ((2, 6), (12, 0), (24, 0), (34, 6)):
        draw.ellipse([x + dx, y + dy, x + dx + 9, y + dy + 12], fill=AMBER)


def wrap_item(draw, keyword, text, f_bold, f_reg, width):
    """Wrap 'KEYWORD — text' into lines of (segment, is_bold) lists."""
    words = [(keyword + " —", True)] + [(w, False) for w in text.split()]
    lines, cur, cur_w = [], [], 0
    space = text_w(draw, " ", f_reg)
    for word, bold in words:
        f = f_bold if bold else f_reg
        ww = text_w(draw, word, f)
        if cur and cur_w + space + ww > width:
            lines.append(cur)
            cur, cur_w = [(word, bold)], ww
        else:
            cur_w = cur_w + (space if cur else 0) + ww
            cur.append((word, bold))
    if cur:
        lines.append(cur)
    return lines


def render(stories_n=38, lead="btc", layout="dense", emotional=True):
    minimal = layout == "minimal"
    poster = layout == "poster"
    img = Image.new("RGB", (W, H), (255, 255, 255) if minimal else PAPER)
    d = ImageDraw.Draw(img)

    pool = STORIES + EXTRA
    items = pool[: max(0, stories_n - 1)]
    by_region = {}
    for idx, (region, kw, text, hl) in enumerate(items):
        by_region.setdefault(region, []).append((idx + 2, kw, text, hl))
    regions_present = [r for r in REGION_COLORS if r in by_region]

    # Masthead
    d.line([MARGIN, 16, W - MARGIN, 16], fill=INK, width=4)
    d.text((MARGIN, 24), "THE WORLD IN ONE DAY", font=font(SANS_B, 17), fill=RED)
    right = f"{stories_n} STORIES · {len(regions_present)} REGIONS"
    d.text((W - MARGIN - text_w(d, right, font(SANS_B, 17)), 24), right,
           font=font(SANS_B, 17), fill=INK)
    title = "SATURDAY 5 DECEMBER 2026"
    tf = font(SERIF_B, 47)
    d.text(((W - text_w(d, title, tf)) / 2, 46), title, font=tf, fill=INK)
    strip = "Date check: Saturday ✓ 5 Dec 2026  ·  World Soil Day  ·  International Volunteer Day"
    sf = font(SANS_B, 15)
    d.rectangle([MARGIN, 104, W - MARGIN, 130], fill=INK if not minimal else (240, 240, 240))
    d.text(((W - text_w(d, strip, sf)) / 2, 108), strip, font=sf,
           fill=(255, 255, 255) if not minimal else INK)

    # Lead panel
    lead_top, lead_bot = 138, 362 if poster else 350
    if not minimal:
        d.rectangle([MARGIN, lead_top, W - MARGIN, lead_bot], fill=(255, 253, 247),
                    outline=RULE, width=2)
    else:
        d.rectangle([MARGIN, lead_top, W - MARGIN, lead_bot], outline=RULE, width=2)
    L = LEADS[lead]
    d.text((MARGIN + 16, lead_top + 12), L["kicker"], font=font(SANS_B, 15), fill=RED)
    hy = lead_top + 34
    head_size = 42 if poster else 37
    for line in L["head"]:
        d.text((MARGIN + 16, hy), line, font=font(SANS_B, head_size), fill=INK)
        hy += head_size + 4
    d.text((MARGIN + 16, hy + 2), L["sub"], font=font(SERIF_B, 18), fill=NAVY)
    by = hy + 30
    for line in L["body"]:
        d.text((MARGIN + 16, by), line, font=font(SANS, 15), fill=(45, 45, 45))
        by += 20
    if layout == "map":
        # Schematic dot-world instead of the chart.
        mx0, my0, mx1, my1 = 648, lead_top + 14, W - MARGIN - 14, lead_bot - 14
        d.rectangle([mx0, my0, mx1, my1], outline=RULE, width=2)
        d.text((mx0 + 12, my0 + 8), "WHERE IT HAPPENED", font=font(SANS_B, 14), fill=INK)
        blobs = [(40, 60, 90, 55), (75, 130, 45, 60), (165, 55, 60, 40),
                 (175, 105, 55, 70), (235, 60, 95, 60), (285, 150, 55, 35)]
        for bx, byy, bw, bh in blobs:
            for gx in range(bx, bx + bw, 11):
                for gy in range(byy, byy + bh, 11):
                    if ((gx * 7 + gy * 13) % 5) != 0:
                        d.ellipse([mx0 + gx, my0 + gy, mx0 + gx + 5, my0 + gy + 5],
                                  fill=(150, 160, 175))
        for px, py in [(70, 80), (185, 70), (205, 120), (270, 85), (300, 160)]:
            d.ellipse([mx0 + px - 6, my0 + py - 6, mx0 + px + 6, my0 + py + 6], fill=RED)
    else:
        draw_chart(d, (648, lead_top + 14, W - MARGIN - 14, lead_bot - 14), minimal)

    # Region grid
    grid_top = lead_bot + 12
    grid_bot = 892
    col_x = [MARGIN, 356, 684]
    col_w = 312
    story_size = 11 if stories_n <= 40 else 10
    f_reg, f_bold = font(SANS, story_size), font(SANS_B, story_size)
    line_h = story_size + 3
    for ci, regions in enumerate(COLUMNS):
        x = col_x[ci]
        y = grid_top
        for region in regions:
            if region not in by_region:
                continue
            color = REGION_COLORS[region]
            d.rectangle([x, y, x + col_w, y + 21], fill=color if not minimal else (235, 235, 235))
            d.text((x + 8, y + 3), region, font=font(SANS_B, 13),
                   fill=(255, 255, 255) if not minimal else INK)
            y += 25
            for num, kw, text, hl in by_region[region]:
                reserve = 52 if (emotional and hl in ("rain", "paw")) else 0
                lines = wrap_item(d, kw, text, f_bold, f_reg, col_w - 36 - reserve)
                row_h = max(len(lines) * line_h + 4, 23)
                if hl == "big" and emotional:
                    row_h = len(lines) * line_h + 26
                if emotional and hl in ("rain", "paw", "big") and not minimal:
                    tint = {"rain": (222, 234, 248), "paw": (250, 238, 214),
                            "big": (250, 238, 214)}[hl]
                    d.rectangle([x, y - 2, x + col_w, y + row_h - 3], fill=tint)
                d.ellipse([x + 2, y + 1, x + 24, y + 23], fill=color)
                nf = font(SANS_B, 11)
                d.text((x + 13 - text_w(d, str(num), nf) / 2, y + 5), str(num),
                       font=nf, fill=(255, 255, 255))
                ly = y + 1
                for line in lines:
                    lx = x + 30
                    for word, bold in line:
                        f = f_bold if bold else f_reg
                        d.text((lx, ly), word, font=f, fill=INK)
                        lx += text_w(d, word, f) + text_w(d, " ", f_reg)
                    ly += line_h
                if emotional and hl == "rain":
                    draw_rain(d, x + col_w - 46, y + 2)
                if emotional and hl == "paw":
                    draw_paw(d, x + col_w - 48, y + 0)
                if emotional and hl == "big":
                    d.text((x + 30, y + len(lines) * line_h + 4), "$2.8 BILLION APPEAL",
                           font=font(SANS_B, 16), fill=AMBER)
                y += row_h
            y += 7
        if ci == 1 and stories_n <= 40 and layout == "dense" and grid_bot - y >= 84:
            # Fill spare column space with the day in numbers (not new stories).
            box_y = y + 2
            d.rectangle([x, box_y, x + col_w, grid_bot], outline=RULE, width=2)
            d.text((x + 10, box_y + 6), "THE DAY IN NUMBERS", font=font(SANS_B, 14), fill=RED)
            stats = [("25", "killed in Ukraine"), ("62", "killed in Papua"),
                     ("$2.8bn", "famine appeal"), ("66", "cheetahs in India")]
            for i, (val, label) in enumerate(stats):
                sx = x + 12 + (i % 2) * 158
                sy = box_y + 27 + (i // 2) * 27
                d.text((sx, sy), val, font=font(SANS_B, 15), fill=NAVY)
                d.text((sx, sy + 16), label, font=font(SANS, 11), fill=INK)

    # Timeline strip (generic UTC day; no invented event times)
    ty = 900
    d.line([MARGIN, ty, W - MARGIN, ty], fill=INK, width=3)
    d.text((MARGIN, ty + 8), "ONE UTC DAY", font=font(SANS_B, 14), fill=RED)
    marks = ["00:00", "06:00", "12:00", "18:00", "24:00"]
    tx0, tx1 = 170, W - MARGIN - 330
    d.line([tx0, ty + 16, tx1, ty + 16], fill=RULE, width=2)
    for i, m in enumerate(marks):
        mx = tx0 + (tx1 - tx0) * i // (len(marks) - 1)
        d.ellipse([mx - 4, ty + 12, mx + 4, ty + 20], fill=RED)
        d.text((mx - 16, ty + 24), m, font=font(SANS, 12), fill=GREY)
    note = "stories first reported 5 Dec in some time zone"
    d.text((W - MARGIN - text_w(d, note, font(SANS, 13)), ty + 9), note,
           font=font(SANS, 13), fill=GREY)

    # Footer
    fy = 952
    d.line([MARGIN, fy, W - MARGIN, fy], fill=INK, width=2)
    foot1 = "Sources: Reuters · BBC · Al Jazeera · WSJ · The Hindu and other 5 Dec 2026 reports"
    d.text((MARGIN, fy + 8), foot1, font=font(SANS, 14), fill=INK)
    foot2 = f"Lead + {len(items)} numbered = {stories_n} stories · {len(regions_present)} regions · Saturday 5 December 2026"
    d.text((MARGIN, fy + 30), foot2, font=font(SANS_B, 14), fill=NAVY)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stories", type=int, default=38)
    ap.add_argument("--lead", default="btc", choices=sorted(LEADS))
    ap.add_argument("--layout", default="dense",
                    choices=["dense", "poster", "map", "minimal"])
    ap.add_argument("--no-emotional", action="store_true")
    ap.add_argument("--out", default=str(Path(__file__).with_name("entry.png")))
    ap.add_argument("--thumb", type=int, default=0, help="also save a thumbnail of this size")
    args = ap.parse_args()
    img = render(args.stories, args.lead, args.layout, not args.no_emotional)
    img.save(args.out, optimize=True)
    print(f"wrote {args.out} {Path(args.out).stat().st_size} bytes")
    if args.thumb:
        t = img.resize((args.thumb, args.thumb), Image.LANCZOS)
        tpath = str(Path(args.out).with_suffix("")) + f"-{args.thumb}.png"
        t.save(tpath, optimize=True)
        print(f"wrote {tpath} {Path(tpath).stat().st_size} bytes")


if __name__ == "__main__":
    main()

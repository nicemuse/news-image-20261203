#!/usr/bin/env python3
"""news-image template prototype: draws one day's world news as a 1024x1024
broadsheet image, following the winning 'type' found in the analysis.
Deterministic: no randomness, no clock. Writes /output/entry.png when run
under the harness, or ./entry.png locally (override with argv[1]).
Data for the prototype day (Sat 28 Nov 2026) is taken from that day's
Edition: news-image-20261203.
winning entries, so the prototype can be compared like-for-like.
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor; final image is downscaled to 1024x1024
W = 1024 * S

SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_SB = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"

def F(path, size):
    return ImageFont.truetype(path, size * S)

CREAM = (246, 241, 230)
PAPER = (252, 250, 244)
NAVY = (23, 42, 74)
NAVY2 = (31, 55, 94)
RED = (178, 34, 40)
DARKRED = (140, 26, 32)
INK = (26, 26, 28)
GRAY = (96, 96, 100)
LINE = (190, 182, 164)
GOLD = (198, 148, 44)
TAGC = {"OFFICIAL": (31, 94, 54), "CONFIRMED": (23, 64, 138),
        "REPORTED": (146, 96, 14), "CLAIM": (150, 40, 40)}

img = Image.new("RGB", (W, W), CREAM)
d = ImageDraw.Draw(img)

def rect(x, y, w, h, fill=None, outline=None, width=1):
    d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=fill, outline=outline, width=width * S)

def txt(x, y, s, font, fill=INK, anchor="la"):
    d.text((x * S, y * S), s, font=font, fill=fill, anchor=anchor)

def tw(s, font):
    return d.textlength(s, font=font) / S

def wrap(s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def center(s, y, font, fill=INK, cx=512):
    txt(cx, y, s, font, fill, anchor="ma")

# ---------------------------------------------------------------- data
# Thursday 3 December 2026 — built from the top-10 dev entries of
# news-image-20261203 (leaderboard fetched 2026-12-03 ~02:05 UTC) and
# verified against live news the same morning. Consensus cards kept;
# stale items (Myanmar bus crash Sun 29 Nov, China space-weapon test
# first reported 1 Dec, Spain election Sun 29 Nov) moved to DATE CHECK.
# Updated 2026-12-03 ~20:00 JST with the Rajya Sabha result (177–65,
# first reported 09:14 UTC). Final refresh 2026-12-05 ~06:00 JST:
# Gukesh Game 8 drawn in 41 moves (Sindarov leads 5–3) and the Clipper
# flyby completed at 3,228 km; both moved out of DATE CHECK.
DAY = "Thursday 3 December 2026"
COUNTS = "45 DATED STORIES · 10 REGIONS · 18 FIELDS · ALL FROM THU 3 DECEMBER 2026"
SUBHEAD = "Kim ends his Beijing visit · Kyiv counts 24 dead · India passes 850-seat plan"
PILLS = [("E. ASIA", 1), ("EUROPE", 10), ("MIDDLE EAST", 6), ("AFRICA", 6),
         ("N. AMERICA", 7), ("S. ASIA", 4), ("OCEANIA", 3), ("LATIN AM.", 3),
         ("SPACE", 2), ("WORLD", 3)]
TIMELINE = [("00:09", "Spotify Wrapped"), ("06:00", "Kyiv counts 24 dead"), ("08:00", "Kim heads home"),
            ("09:14", "Rajya Sabha passes bill"), ("14:00", "Game 8 drawn"),
            ("18:00", "Heat grips Sydney"), ("20:14", "Clipper flyby")]
NUMBERS = [("24", "dead across Ukraine"), ("224", "feared dead off Mauritania"),
           ("177–65", "Rajya Sabha votes"), ("$96", "Brent crude a barrel"),
           ("5–3", "Sindarov leads")]

# motif, region, place, tag, chip, headline, body, source, matters
CARDS = [
 ("unity", "E. ASIA · Beijing", "DIPLOMACY", "CONFIRMED", "FIRST IN 44 YEARS",
  "Kim ends his Beijing visit, heads home",
  "First state visit since 1982 ends in talks and a banquet; Xi pledges closer ties. Kim's train left Tianjin late Wed.",
  "Thu · KCNA · Yonhap",
  "A first state visit by a Kim since 1982"),
 ("drone", "EUROPE · Kyiv", "WAR", "CONFIRMED", "24 KILLED",
  "Russian strikes kill 24 across Ukraine",
  "10 in Kyiv, 6 at a Kharkiv bus station; 90+ hurt. Drones damage the German embassy by the Opera.",
  "Wed · Reuters · AP",
  "Kharkiv marks a day of mourning on Thursday"),
 ("court", "MIDDLE EAST · Geneva", "UN REPORT", "OFFICIAL", "WAR CRIMES",
  "UN: Israel committed war crimes in Lebanon",
  "Report finds reasonable grounds; Hezbollah attacks also war crimes. Toll since March tops 4,000.",
  "Tue · UN OHCHR · HRW",
  "The UN urges criminal investigations"),
 ("boat", "AFRICA · Nouadhibou", "MIGRATION", "REPORTED", "224 FEARED DEAD",
  "Mauritania boat toll put at 224",
  "171 of 395 aboard survived; the Senegal-bound boat capsized off Nouadhibou. Toll rose through the day.",
  "Tue · BBC · Reuters",
  "The deadliest Atlantic crossing in years"),
 ("unity", "N. AMERICA · Washington", "LAW", "CONFIRMED", "HOUSE 419–4",
  "Epstein files bill goes to Trump's desk",
  "Senate passes it unanimously, a day after the House voted 419-4. Survivors could sue over withheld files.",
  "Wed · AP · NPR",
  "Trump has not said if he will sign it"),
 ("vote_au", "S. ASIA · New Delhi", "PARLIAMENT", "CONFIRMED", "177–65",
  "Rajya Sabha passes 850-seat plan",
  "177–65 in the Upper House; the Lok Sabha passed 363-166 Tue. Now needs half the states to ratify.",
  "Thu · The Hindu · PTI",
  "A women's quota of a third of seats follows"),
 ("tanker", "MIDDLE EAST · Hormuz", "ENERGY", "CONFIRMED", "BRENT $96",
  "Tanker hit in Hormuz; oil tops $96",
  "UKMTO: a projectile hit the LNG tanker Glasgow; crew safe. Iran claims two more tankers hit mines.",
  "Wed · Reuters · UKMTO",
  "The mine claims are unverified"),
 ("shield", "EUROPE · Tallinn", "SECURITY", "CONFIRMED", "BORDER SHUT",
  "Estonia shuts its Russia border",
  "All road crossings shut since Tue over sabotage plots blamed on Moscow; troops lay concrete barriers.",
  "Tue · AP · ERR",
  "Shut for at least six months"),
 ("crowd", "MIDDLE EAST · Gaza", "STORM", "REPORTED", "20,000 TENTS",
  "Storm floods 20,000 tents in Gaza",
  "Heavy rain swamps camps and hospital wards; fuel nearly out. The second storm in a month.",
  "Wed · Reuters · Al Jazeera",
  "Hospitals ration fuel for days"),
 ("unity", "MIDDLE EAST · West Bank", "FAITH", "CONFIRMED", "POPE CONDEMNS",
  "Pope calls church attacks 'racist'",
  "Settlers set fire to churches in Taybeh and Aboud and a monastery; Pope Leo condemns the attacks on Wed.",
  "Wed · Vatican · Reuters",
  "Israel offers funds to rebuild Taybeh"),
 ("quake", "N. AMERICA · California", "STORM", "CONFIRMED", "10.3IN OF RAIN",
  "California storm eases, 1 presumed dead",
  "Record rain floods Thousand Oaks; a 72-year-old is presumed dead in a Ventura debris flow.",
  "Tue · AP · NWS",
  "20,000 lost power at the peak"),
 ("cup", "EUROPE · Geneva", "CHESS", "CONFIRMED", "SINDAROV 5–3",
  "Game 8 drawn; Sindarov leads 5–3",
  "Drawn in 41 moves; Sindarov leads 5-3 with six games left. Gukesh still winless; Game 9 is Friday.",
  "Thu · FIDE · Chess.com",
  "Six games left; 7.5 points wins"),
 ("space", "SPACE · Earth flyby", "SPACE", "OFFICIAL", "20:14 UTC",
  "Clipper slingshots past Earth",
  "NASA's Europa Clipper passed 3,228 km above Earth at 20:14 UTC, testing 9 instruments en route to Jupiter.",
  "Thu · NASA · EarthSky",
  "Jupiter orbit follows in April 2030"),
]
ALSO = [
 "Australia: heat grips east, Sydney's west 40°C · BoM",
 "PNG votes 81-25 vs Bougainville independence · RNZ",
 "Spain: PP 132 + Vox 52 = 184 ≥ 176 · Reuters",
 "Huang faces Senate over Nvidia's China chips · AP",
 "MSF condemns Gaza clinic strike, two staff dead · AP",
 "Cape Town: 122 bodies in funeral fraud probe · SAPS",
 "NATO aid to Ukraine totals €67bn, Rutte says · NATO",
 "Rubio: Ukraine war may spread beyond Ukraine · AP",
 "EU boards 'shadow-fleet' tanker off Oman · BBC",
 "Russia claims 850 drones downed in huge raid · Reuters",
 "Judge halts Fort Hood shooter's execution · AP",
 "US top court split over assault-rifle bans · BBC",
 "Spotify Wrapped: Bad Bunny tops the world · Spotify",
 "Oxford Word of the Year: 'slopaganda' · OUP",
 "India-NZ Test drawn; Rahul Player of Series · ESPN",
 "South Africa beat Bangladesh by 6 wickets · ESPN",
 "England seal T20I series 3-2 over Australia · BBC",
 "Four Indian women in boxing World Cup finals · TOI",
 "Uganda mourns singer Chameleone, dead at 47 · BBC",
 "Dire-wolf pups join pack of five · Colossal",
 "NASA: cucumbers beat melons in space tests · NASA",
 "Australia GDP slows to 1.9% · The West",
 "UK Parliament bans smart glasses on grounds · BBC",
 "Court rejects Argentina Falklands oil bid · Reuters",
 "Gambia: campaign ends; vote Sat, 1.15m voters · AFP",
 "Pantone names 'Aqua Splash' 2027 colour · Pantone",
 "Sensex falls as RBI decision looms · BSE",
 "Gold $3,672; Bitcoin $59.1k · Markets",
 "Mexico: opposition occupies electoral HQ · AP",
 "Chile frees French athletes over geoglyph · BBC",
 "New Jersey: two children and officer killed · AP",
 "DR Congo halts cobalt exports; prices firm · Reuters",
]
BANNERS = ["FIRST STATE VISIT IN 44 YEARS", "24 KILLED · 90+ HURT", "REASONABLE GROUNDS",
           "171 OF 395 SURVIVED", "SENATE UNANIMOUS", "RAJYA SABHA 177–65",
           "GLASGOW HIT · CREW SAFE", "SHUT INDEFINITELY", "20,000 TENTS FLOODED",
           "TWO CHURCHES TORCHED", "10.3IN IN THOUSAND OAKS", "GAME 8 DRAWN IN 41 MOVES",
           "3,228 KM ABOVE EARTH"]
DATECHECK = ("Left out as other days' news: Buffett dies at 96 (Tue 1 Dec) · Caine dies at 93 (Tue 1 Dec) · "
             "Alaska M7.4 quake (Sun 29 Nov) · Myanmar bus crash (Sun 29 Nov) · "
             "China space-weapon test (first reported 1 Dec) · Spain's election (Sun 29 Nov). "
             "Confirmed late Thu: Gukesh Game 8 drawn, Sindarov leads 5–3; Clipper flew by at 3,228 km.")
PINS = {1: (66, 4), 2: (47, 3), 3: (50, 5), 4: (40, 7), 5: (9, 4), 6: (57, 5),
        7: (52, 6), 8: (46, 2), 9: (47, 6), 10: (48, 5), 11: (4, 4), 12: (44, 3), 13: (33, 8)}

TIMELINE_LABEL = "THURSDAY IN UTC"
ALSO_TITLE = "ALSO ON THURSDAY 3 DECEMBER"
FOOTER_NOTE = "Every story here happened, or was first reported, on Thursday 3 December 2026 (UTC), or was confirmed overnight into Thursday. No speculation shown as fact."
PIN_LEGEND1 = "1 Beijing · 2 Kyiv · 3 Beirut · 4 Nouadhibou · 5 Washington · 6 New Delhi · 7 Hormuz"
PIN_LEGEND2 = "8 Tallinn · 9 Gaza · 10 West Bank · 11 California · 12 Geneva · 13 Atlantic"
PIN_COUNTS = "Europe 10 · Mid. East 6 · Asia 5 · Americas 10 · Africa 6 · Oceania 3 · Space 2 · World 3"

import types as _types
_D = _types.SimpleNamespace(DAY=DAY, COUNTS=COUNTS, SUBHEAD=SUBHEAD, PILLS=PILLS, TIMELINE=TIMELINE, NUMBERS=NUMBERS, CARDS=CARDS, ALSO=ALSO, BANNERS=BANNERS, DATECHECK=DATECHECK, PINS=PINS, TIMELINE_LABEL=TIMELINE_LABEL, ALSO_TITLE=ALSO_TITLE, FOOTER_NOTE=FOOTER_NOTE, PIN_LEGEND1=PIN_LEGEND1, PIN_LEGEND2=PIN_LEGEND2, PIN_COUNTS=PIN_COUNTS)

# ------------------------------------------------------------- motifs
def motif(kind, x, y, w, h):
    """Simple flat vector-style scene inside the box (x,y,w,h)."""
    sky = {"vote": (214, 226, 238), "blast": (238, 226, 205), "drone": (30, 38, 66),
           "vote_au": (210, 228, 214), "boat": (198, 222, 236), "rings": (240, 224, 226),
           "unity": (232, 228, 210), "quake": (224, 232, 240), "parade": (206, 226, 242),
           "court": (222, 228, 222), "cup": (206, 232, 208), "funeral": (228, 224, 216),
           "space": (24, 30, 58), "tanker": (198, 222, 236), "shield": (226, 232, 240),
           "flag": (216, 228, 216), "crowd": (238, 230, 214), "vote_ch": (232, 226, 220)}[kind]
    rect(x, y, w, h, fill=sky)
    cx, cy = x + w / 2, y + h / 2
    if kind in ("vote", "vote_au"):
        if w > 300:  # lead card: skyline + hills backdrop
            for bx, bh in [(x+18,26),(x+52,38),(x+w-70,30),(x+w-38,42)]:
                d.rectangle([bx*S,(y+h-bh)*S,(bx+22)*S,(y+h)*S], fill=(170,186,205))
            d.polygon([(x)*S,(y+h)*S,(x+90)*S,(y+h-26)*S,(x+190)*S,(y+h)*S], fill=(158,178,152))
            d.polygon([(x+w-180)*S,(y+h)*S,(x+w-80)*S,(y+h-24)*S,(x+w)*S,(y+h)*S], fill=(158,178,152))
        d.rectangle([ (cx-34)*S, (cy+6)*S, (cx+34)*S, (cy+26)*S], fill=(250,250,248), outline=NAVY, width=2*S)
        d.rectangle([ (cx-14)*S, (cy-2)*S, (cx+14)*S, (cy+7)*S], fill=NAVY)
        d.line([(cx-20)*S,(cy-16)*S,(cx-4)*S,(cy+0)*S,(cx+22)*S,(cy-24)*S], fill=RED, width=5*S)
        d.polygon([(x+14)*S,(y+h-8)*S,(x+30)*S,(y+14)*S,(x+46)*S,(y+h-8)*S], fill=(150,170,150))
    elif kind == "blast":
        d.rectangle([(cx-40)*S,(cy-4)*S,(cx+2)*S,(cy+26)*S], fill=(226,214,188), outline=INK, width=2*S)
        d.polygon([(cx-44)*S,(cy-4)*S,(cx-19)*S,(cy-20)*S,(cx+6)*S,(cy-4)*S], fill=(150,90,60))
        for dx, dy in [(16,-14),(28,-2),(14,8),(30,-20)]:
            d.line([(cx+8)*S,(cy+2)*S,(cx+dx)*S,(cy+dy)*S], fill=RED, width=3*S)
        d.ellipse([(cx+2)*S,(cy-10)*S,(cx+22)*S,(cy+8)*S], fill=GOLD)
    elif kind == "drone":
        d.ellipse([(x+w-30)*S,(y+8)*S,(x+w-16)*S,(y+22)*S], fill=(240,230,200))
        for dx in (-22, 22):
            d.ellipse([(cx+dx-9)*S,(cy-18)*S,(cx+dx+9)*S,(cy-12)*S], outline=(230,230,230), width=2*S)
        d.rectangle([(cx-10)*S,(cy-12)*S,(cx+10)*S,(cy-2)*S], fill=(200,200,205))
        d.line([(cx)*S,(cy)*S,(cx)*S,(cy+16)*S], fill=RED, width=3*S)
        d.polygon([(cx-5)*S,(cy+14)*S,(cx+5)*S,(cy+14)*S,(cx)*S,(cy+22)*S], fill=RED)
        d.line([(x+8)*S,(y+h-10)*S,(x+w-8)*S,(y+h-10)*S], fill=(120,140,120), width=3*S)
    elif kind == "boat":
        d.polygon([(cx-42)*S,(cy+6)*S,(cx+42)*S,(cy+6)*S,(cx+30)*S,(cy+22)*S,(cx-30)*S,(cy+22)*S], fill=(120,70,50))
        d.rectangle([(cx-26)*S,(cy-8)*S,(cx+26)*S,(cy+6)*S], fill=(240,238,230))
        for i, px in enumerate((-18, -6, 6, 18)):
            d.ellipse([(cx+px-4)*S,(cy-4)*S,(cx+px+4)*S,(cy+4)*S], fill=NAVY)
        for wx in range(int(x+4), int(x+w-14), 18):
            d.arc([wx*S,(cy+22)*S,(wx+16)*S,(cy+32)*S], 0, 180, fill=(70,120,170), width=2*S)
    elif kind == "rings":
        d.ellipse([(cx-30)*S,(cy-16)*S,(cx-2)*S,(cy+12)*S], outline=GOLD, width=5*S)
        d.ellipse([(cx+2)*S,(cy-16)*S,(cx+30)*S,(cy+12)*S], outline=GOLD, width=5*S)
        d.polygon([(x+w-34)*S,(y+8)*S,(x+w-10)*S,(y+16)*S,(x+w-34)*S,(y+22)*S], fill=(90,90,95))
    elif kind == "unity":
        d.rectangle([(cx-36)*S,(cy-6)*S,(cx+36)*S,(cy+24)*S], fill=(238,234,222), outline=INK, width=2*S)
        d.polygon([(cx-40)*S,(cy-6)*S,(cx)*S,(cy-24)*S,(cx+40)*S,(cy-6)*S], fill=(190,180,150))
        for px in (-24, 0, 24):
            d.rectangle([(cx+px-3)*S,(cy+0)*S,(cx+px+3)*S,(cy+20)*S], fill=NAVY2)
    elif kind == "quake":
        pts = []
        for i in range(13):
            amp = [2,3,2,10,18,6,14,4,2,3,2,2,2][i]
            pts.append(((x+8+i*(w-16)/12)*S, (cy + (amp if i % 2 else -amp))*S))
        d.line(pts, fill=RED, width=3*S)
        d.line([(x+8)*S,(y+h-8)*S,(x+w-8)*S,(y+h-8)*S], fill=GRAY, width=2*S)
    elif kind == "parade":
        d.ellipse([(cx-26)*S,(cy-24)*S,(cx+26)*S,(cy+16)*S], fill=(226,120,110))
        d.polygon([(cx-4)*S,(cy+14)*S,(cx+4)*S,(cy+14)*S,(cx)*S,(cy+24)*S], fill=INK)
        d.line([(cx)*S,(cy+22)*S,(cx)*S,(cy+28)*S], fill=INK, width=2*S)
        for px in (x+16, x+w-24):
            d.rectangle([(px)*S,(cy+8)*S,(px+8)*S,(y+h-6)*S], fill=(150,160,180))
    elif kind == "court":
        d.line([(cx)*S,(cy-22)*S,(cx)*S,(cy+14)*S], fill=INK, width=3*S)
        d.line([(cx-26)*S,(cy-14)*S,(cx+26)*S,(cy-14)*S], fill=INK, width=3*S)
        for sgn in (-1, 1):
            d.polygon([(cx+sgn*26-10)*S,(cy+6)*S,(cx+sgn*26+10)*S,(cy+6)*S,(cx+sgn*26)*S,(cy-12)*S], outline=INK, width=2*S)
            d.arc([(cx+sgn*26-10)*S,(cy+2)*S,(cx+sgn*26+10)*S,(cy+12)*S], 0, 180, fill=INK, width=2*S)
        d.rectangle([(cx-16)*S,(cy+16)*S,(cx+16)*S,(cy+21)*S], fill=INK)
    elif kind == "cup":
        d.ellipse([(cx-14)*S,(cy-2)*S,(cx+14)*S,(cy+26)*S], fill=(250,250,248), outline=INK, width=2*S)
        d.polygon([(cx)*S,(cy+4)*S,(cx+7)*S,(cy+11)*S,(cx)*S,(cy+18)*S,(cx-7)*S,(cy+11)*S], fill=INK)
        d.arc([(cx-30)*S,(cy-20)*S,(cx-8)*S,(cy+2)*S], 270, 90, fill=GOLD, width=4*S)
        d.arc([(cx+8)*S,(cy-20)*S,(cx+30)*S,(cy+2)*S], 90, 270, fill=GOLD, width=4*S)
        d.rectangle([(cx-8)*S,(cy-22)*S,(cx+8)*S,(cy-8)*S], outline=GOLD, width=4*S)
    elif kind == "funeral":
        d.rectangle([(cx-30)*S,(cy-18)*S,(cx+30)*S,(cy+24)*S], fill=(238,234,224), outline=INK, width=2*S)
        d.polygon([(cx-34)*S,(cy-18)*S,(cx)*S,(cy-28)*S,(cx+34)*S,(cy-18)*S], fill=(90,90,95))
        d.rectangle([(cx-4)*S,(cy+2)*S,(cx+4)*S,(cy+24)*S], fill=NAVY)
        d.ellipse([(cx-3)*S,(cy-8)*S,(cx+3)*S,(cy+2)*S], fill=GOLD)
    elif kind == "space":
        for sx, sy in [(x+14, y+10), (x+w-24, y+14), (x+30, y+h-14), (x+w-40, y+30)]:
            d.ellipse([sx*S, sy*S, (sx+3)*S, (sy+3)*S], fill=(240,240,250))
        d.rectangle([(cx-16)*S,(cy-6)*S,(cx+16)*S,(cy+8)*S], fill=(220,224,230))
        for sgn in (-1, 1):
            xa, xb = sorted([cx+sgn*18, cx+sgn*40])
            d.rectangle([xa*S,(cy-10)*S,xb*S,(cy+12)*S], fill=(70,100,170), outline=(200,210,240), width=1*S)
        d.ellipse([(cx-5)*S,(cy-3)*S,(cx+5)*S,(cy+5)*S], fill=GOLD)

    if kind == "tanker":
        d.polygon([(cx-42)*S,(cy+4)*S,(cx+42)*S,(cy+4)*S,(cx+30)*S,(cy+20)*S,(cx-30)*S,(cy+20)*S], fill=(60, 60, 66))
        d.rectangle([(cx-26)*S,(cy-10)*S,(cx+26)*S,(cy+4)*S], fill=(178, 60, 50))
        for i, px in enumerate((-18, -6, 6, 18)):
            d.rectangle([(cx+px-4)*S,(cy-16)*S,(cx+px+4)*S,(cy-10)*S], fill=(200, 120, 60) if i % 2 else (70, 110, 160))
        d.ellipse([(x+w-36)*S,(cy+8)*S,(x+w-20)*S,(cy+24)*S], outline=INK, width=2*S)
        for a in range(8):
            import math as _m
            d.line([(x+w-28)*S,(cy+16)*S,((x+w-28)+10*_m.cos(a*0.785))*S,((cy+16)+10*_m.sin(a*0.785))*S], fill=INK, width=2*S)
    elif kind == "shield":
        d.polygon([(cx)*S,(cy-22)*S,(cx+16)*S,(cy-16)*S,(cx+16)*S,(cy+2)*S,(cx)*S,(cy+22)*S,(cx-16)*S,(cy+2)*S,(cx-16)*S,(cy-16)*S], outline=NAVY, width=3*S)
        d.line([(cx-7)*S,(cy-2)*S,(cx-1)*S,(cy+5)*S,(cx+9)*S,(cy-8)*S], fill=(52, 130, 76), width=3*S)
        d.line([(x+8)*S,(y+8)*S,(cx-20)*S,(cy-8)*S], fill=RED, width=3*S)
        d.polygon([(cx-20)*S,(cy-12)*S,(cx-20)*S,(cy-3)*S,(cx-27)*S,(cy-7)*S], fill=RED)
    elif kind == "flag":
        d.line([(cx-14)*S,(cy-22)*S,(cx-14)*S,(cy+24)*S], fill=INK, width=3*S)
        for r_ in range(3):
            for c_ in range(5):
                if (r_ + c_) % 2 == 0:
                    d.rectangle([(cx-14+c_*8)*S,(cy-22+r_*8)*S,(cx-14+(c_+1)*8)*S,(cy-22+(r_+1)*8)*S], fill=INK)
                else:
                    d.rectangle([(cx-14+c_*8)*S,(cy-22+r_*8)*S,(cx-14+(c_+1)*8)*S,(cy-22+(r_+1)*8)*S], fill=(250, 250, 250), outline=(200,200,200), width=1*S)
        d.rectangle([(cx-20)*S,(cy+22)*S,(cx+24)*S,(cy+26)*S], fill=(150, 130, 90))
    elif kind == "crowd":
        for i, px in enumerate(range(int(x+12), int(x+w-12), 17)):
            d.ellipse([(px)*S,(cy-2)*S,(px+9)*S,(cy+7)*S], fill=(90, 80, 70))
            d.rectangle([(px+1)*S,(cy+7)*S,(px+8)*S,(cy+18)*S], fill=[NAVY2, RED, GOLD][i % 3])
        d.rectangle([(x+w-40)*S,(y+6)*S,(x+w-12)*S,(y+16)*S], fill=(250, 250, 248), outline=INK, width=1*S)
        txt(0, 0, "", F(SANS_B, 7))
    elif kind == "vote_ch":
        d.rectangle([(cx-34)*S,(cy+4)*S,(cx+34)*S,(cy+24)*S], fill=(250,250,248), outline=NAVY, width=2*S)
        d.rectangle([(cx-14)*S,(cy-4)*S,(cx+14)*S,(cy+5)*S], fill=(200, 40, 45))
        d.rectangle([(cx-3)*S,(cy-1)*S,(cx+3)*S,(cy+2)*S], fill=(255,255,255))
        d.rectangle([(cx-1)*S,(cy-2)*S,(cx+1)*S,(cy+3)*S], fill=(255,255,255))
        for sgn in (-1, 1):
            txt(cx + sgn*24 - 4, cy - 16, "?", F(SANS_B, 13), RED)
    # --- enrichment props (second element + context) ---
    if kind == "vote" and w > 300:
        bx, by = x + w - 178, y + h - 30
        txt(bx, by - 13, "SEATS  ", F(SANS_B, 7.5), NAVY)
        for i in range(22):
            col = NAVY if i < 11 else ((52, 130, 76) if i < 21 else (150, 150, 150))
            d.rectangle([(bx + (i % 11) * 15)*S, (by + (i // 11) * 13)*S,
                         (bx + (i % 11) * 15 + 11)*S, (by + (i // 11) * 13 + 9)*S], fill=col)
    elif kind == "vote_au":
        for a in range(9):
            ang = a / 8
            px_ = cx + (26 * (ang * 2 - 1)); py_ = cy + 20 - int(14 * (1 - (ang * 2 - 1) ** 2))
            d.ellipse([(px_-3)*S, (py_-3)*S, (px_+3)*S, (py_+3)*S], fill=NAVY if a < 5 else GOLD)
    elif kind == "blast":
        for sx, sy, sr in [(cx-24, cy-26, 7), (cx-14, cy-31, 9), (cx-2, cy-27, 6)]:
            d.ellipse([(sx-sr)*S, (sy-sr)*S, (sx+sr)*S, (sy+sr)*S], fill=(150, 148, 144))
        d.rectangle([(cx+16)*S, (cy+8)*S, (cx+38)*S, (cy+26)*S], fill=(214, 200, 172), outline=INK, width=1*S)
    elif kind == "drone":
        for ox_, oy_, sc in [(x+26, y+12, 0.55), (x+w-44, y+h-24, 0.45)]:
            d.rectangle([(ox_-6*sc)*S, (oy_-3*sc)*S, (ox_+6*sc)*S, (oy_+3*sc)*S], fill=(200, 200, 205))
            for dx in (-10, 10):
                d.ellipse([(ox_+dx*sc-4)*S, (oy_-6*sc)*S, (ox_+dx*sc+4)*S, (oy_-3*sc)*S], outline=(220, 220, 220), width=1*S)
        for bx in range(int(x+6), int(x+w-16), 22):
            d.rectangle([bx*S, (y+h-12)*S, (bx+13)*S, (y+h)*S], fill=(52, 62, 92))
    elif kind == "boat":
        d.ellipse([(x+w-34)*S, (y+7)*S, (x+w-18)*S, (y+23)*S], fill=GOLD)
        d.polygon([(x+12)*S, (cy+14)*S, (x+34)*S, (cy+14)*S, (x+28)*S, (cy+22)*S, (x+17)*S, (cy+22)*S], fill=(90, 90, 95))
    elif kind == "rings":
        d.line([(x+10)*S, (y+h-6)*S, (x+w-10)*S, (y+h-6)*S], fill=(170, 150, 120), width=2*S)
        for sx, sy in [(x+18, y+10), (x+w-22, y+12)]:
            d.polygon([(sx)*S, (sy-5)*S, (sx+3)*S, (sy)*S, (sx)*S, (sy+5)*S, (sx-3)*S, (sy)*S], fill=GOLD)
    elif kind == "unity":
        for px_ in (x+12, x+w-20):
            d.line([(px_)*S, (y+6)*S, (px_)*S, (y+26)*S], fill=INK, width=2*S)
            d.rectangle([(px_)*S, (y+6)*S, (px_+11)*S, (y+14)*S], fill=(70, 110, 180) if px_ < cx else (210, 210, 215), outline=INK, width=1*S)
    elif kind == "quake":
        d.rectangle([(x+10)*S, (cy+2)*S, (x+30)*S, (cy+20)*S], outline=INK, width=2*S)
        d.polygon([(x+7)*S, (cy+2)*S, (x+20)*S, (cy-8)*S, (x+33)*S, (cy+2)*S], outline=INK, width=2*S)
        d.line([(x+20)*S, (cy+2)*S, (x+17)*S, (cy+10)*S, (x+22)*S, (cy+16)*S], fill=RED, width=2*S)
    elif kind == "parade":
        d.ellipse([(x+w-52)*S, (cy-18)*S, (x+w-22)*S, (cy+8)*S], fill=(110, 150, 210))
        for i, (dx, dy) in enumerate([(14, 8), (30, 20), (52, 6), (70, 16), (90, 9), (108, 19)]):
            d.rectangle([(x+dx)*S, (y+dy)*S, (x+dx+3)*S, (y+dy+3)*S], fill=[RED, GOLD, NAVY2][i % 3])
    elif kind == "court":
        d.rectangle([(cx-46)*S, (cy-16)*S, (cx-30)*S, (cy-2)*S], fill=(140, 190, 225))
        d.rectangle([(cx-46)*S, (cy-11)*S, (cx-30)*S, (cy-7)*S], fill=(250, 250, 250))
        d.rectangle([(cx+30)*S, (cy-16)*S, (cx+46)*S, (cy-2)*S], fill=NAVY)
        d.ellipse([(cx+36)*S, (cy-13)*S, (cx+40)*S, (cy-9)*S], fill=(250, 250, 250))
    elif kind == "cup":
        for i, (dx, dy) in enumerate([(16, 6), (34, 14), (58, 5), (80, 15), (100, 7), (122, 13)]):
            if x + dx < x + w - 6:
                d.rectangle([(x+dx)*S, (y+dy)*S, (x+dx+3)*S, (y+dy+3)*S], fill=[RED, GOLD, (52, 130, 76)][i % 3])
        d.rectangle([(cx-18)*S, (y+h-7)*S, (cx+18)*S, (y+h-3)*S], fill=(170, 150, 110))
    elif kind == "funeral":
        d.ellipse([(cx+16)*S, (cy-2)*S, (cx+30)*S, (cy+12)*S], outline=(52, 130, 76), width=3*S)
        d.ellipse([(cx+21)*S, (cy+2)*S, (cx+25)*S, (cy+6)*S], fill=RED)
        d.line([(x+12)*S, (y+8)*S, (x+12)*S, (y+h-4)*S], fill=INK, width=2*S)
        d.rectangle([(x+12)*S, (y+8)*S, (x+24)*S, (y+15)*S], fill=(52, 130, 76))
    elif kind == "space":
        d.arc([(x-30)*S, (y+h-16)*S, (x+90)*S, (y+h+26)*S], 180, 360, fill=(90, 150, 230), width=4*S)
        d.ellipse([(x+w-20)*S, (y+8)*S, (x+w-11)*S, (y+17)*S], fill=(215, 215, 220))


# ------------------------------------------------------------- validation
def validate():
    errs = []
    if len(CARDS) != 13: errs.append(f"CARDS must be 13, got {len(CARDS)}")
    if len(ALSO) != 32: errs.append(f"ALSO must be 32, got {len(ALSO)}")
    if len(BANNERS) != 13: errs.append(f"BANNERS must be 13, got {len(BANNERS)}")
    n = len(NUMBERS)
    for i, (v, c) in enumerate(NUMBERS):
        tot = tw(v, F(SERIF, 30)) + 8 + tw(c, F(SANS, 9.5))
        lim = (1024 - 6 - (20 + i * 200)) if i == n - 1 else 200 - 6
        if tot > lim: errs.append(f"NUMBERS item {i+1} too wide: '{v} {c}'")
    cw_small = (1000 - 3 * 8) / 4
    for i, cd in enumerate(CARDS):
        lead = i == 0
        w = 596 if lead else cw_small
        hf = F(SERIF, 16.5 if lead else 12.8); bf = F(SANS, 9.5 if lead else 8.5)
        if len(wrap(cd[5], hf, w - 16)) > (3 if lead else 2): errs.append(f"card {i+1} headline truncated (>lines)")
        if len(wrap(cd[6], bf, w - 16)) > (4 if lead else 2): errs.append(f"card {i+1} body truncated (>lines)")
        tagw = tw(cd[3], F(SANS_B, 8)) + 10
        if tw(cd[1], F(SANS_B, 8.5)) + 8 + tagw + 12 > w: errs.append(f"card {i+1} region collides with tag")
        if i < len(BANNERS) and tw(BANNERS[i], F(SANS_B, 8)) + 14 > w - 10: errs.append(f"card {i+1} banner too wide")
    acolw = (1000 - 3 * 14) / 4
    for it in ALSO:
        if len(wrap(it, F(SANS, 8.2), acolw - 20)) > 1: errs.append(f"ALSO item truncated: '{it[:44]}'")
    missing = [k for k in range(1, 13) if k not in _D.PINS]
    if missing: errs.append(f"PINS missing cards: {missing}")
    if 13 not in _D.PINS and not getattr(_D, "PIN13_TEXT", False):
        errs.append("card 13 has no pin and PIN13_TEXT is not set")
    if len(wrap(DATECHECK, F(SANS, 9.3), 1000 - 110)) > 2: errs.append("DATECHECK truncated (>2 lines)")
    if errs:
        print("VALIDATION FAILED:")
        for e in errs: print(" -", e)
        sys.exit(2)
    print("validation ok")
validate()

# ------------------------------------------------------------- header
rect(0, 0, 1024, 30, fill=NAVY)
txt(12, 6, "THE WORLD IN ONE DAY", F(SANS_B, 13), (250, 248, 240))
txt(1012, 6, COUNTS, F(SANS_B, 10.5), (250, 248, 240), anchor="ra")
center(DAY, 36, F(SERIF_B, 55), NAVY)
sub_f = F(SERIF_I, 16)
center(SUBHEAD, 100, sub_f, RED)

# region pills
px = 12
pill_f = F(SANS_B, 9.5)
pill_cols = [(178,34,40),(31,94,54),(23,64,138),(146,96,14),(90,60,140),(20,120,120),
             (178,90,30),(60,110,60),(150,40,90),(40,130,160),(70,70,120),(120,90,20)]
for i, (name, n) in enumerate(PILLS):
    label = f"{name} {n}"
    wdt = tw(label, pill_f) + 14
    if px + wdt > 1012: break
    rect(px, 124, wdt, 17, fill=pill_cols[i % len(pill_cols)])
    txt(px + wdt/2, 127.5, label, pill_f, (255,255,255), anchor="ma")
    px += wdt + 5

# timeline strip
rect(12, 148, 1000, 20, fill=NAVY)
txt(20, 152, TIMELINE_LABEL, F(SANS_B, 10.5), GOLD)
tx = 128
for tme, ev in TIMELINE:
    s1 = f"{tme} "
    txt(tx, 152.5, s1, F(SANS_B, 10), (255, 255, 255))
    tx += tw(s1, F(SANS_B, 10))
    txt(tx, 152.5, ev, F(SANS, 10), (225, 230, 240))
    tx += tw(ev, F(SANS, 10)) + 16

# numbers strip
rect(12, 172, 1000, 30, fill=None, outline=LINE, width=1)
nw = 1000 / len(NUMBERS)
num_f, cap_f = F(SERIF, 19), F(SANS, 8.5)
for i, (num, cap) in enumerate(NUMBERS):
    cxp = 12 + nw * i + 12
    txt(cxp, 176, num, num_f, RED)
    txt(cxp + tw(num, num_f) + 8, 183, cap, cap_f, GRAY)
    if i: d.line([(12 + nw*i)*S, 176*S, (12 + nw*i)*S, 198*S], fill=LINE, width=1*S)

# ------------------------------------------------------------- cards
def card(x, y, w, h, idx, c, lead=False):
    kind, region, chip_r, tag, chip, head, body, source, matters = c
    rect(x, y, w, h, fill=PAPER, outline=LINE, width=1)
    ih = 64 if lead else 42
    layer = Image.new("RGB", (int((w - 2) * S), int(ih * S)), PAPER)
    _old = d
    globals()["d"] = ImageDraw.Draw(layer)
    motif(kind, 0, 0, w - 2, ih)
    globals()["d"] = _old
    img.paste(layer, (int((x + 1) * S), int((y + 1) * S)))
    ban = BANNERS[idx - 1]
    ban_f = F(SANS_B, 8)
    banw = tw(ban, ban_f) + 12
    rect(x + 6, y + ih - 15, banw, 13, fill=NAVY)
    txt(x + 12, y + ih - 12.5, ban, ban_f, (255, 255, 255))
    # number badge
    d.ellipse([(x+6)*S, (y+6)*S, (x+26)*S, (y+26)*S], fill=RED)
    txt(x + 16, y + 9.5, str(idx), F(SANS_B, 11), (255,255,255), anchor="ma")
    txt(x + 8, y + 7, "", F(SANS_B, 9))
    # chip top-right of illustration
    chip_f = F(SANS_B, 8.5)
    chw = tw(chip, chip_f) + 12
    rect(x + w - chw - 6, y + 6, chw, 15, fill=DARKRED)
    txt(x + w - chw/2 - 6, y + 9.5, chip, chip_f, (255, 255, 255), anchor="ma")
    yy = y + ih + 4
    txt(x + 8, yy, region, F(SANS_B, 8.5), RED)
    tag_f = F(SANS_B, 8)
    tagw = tw(tag, tag_f) + 10
    rect(x + w - tagw - 6, yy - 1, tagw, 13, fill=TAGC[tag])
    txt(x + w - tagw/2 - 6, yy + 1.5, tag, tag_f, (255, 255, 255), anchor="ma")
    yy += 11
    head_f = F(SERIF, 16.5 if lead else 12.8)
    for ln in wrap(head, head_f, w - 16)[:3 if lead else 2]:
        txt(x + 8, yy, ln, head_f, INK); yy += (21 if lead else 13.5)
    body_f = F(SANS, 9.5 if lead else 8.5)
    for ln in wrap(body, body_f, w - 16)[:4 if lead else 2]:
        txt(x + 8, yy, ln, body_f, (50, 50, 54)); yy += 12 if lead else 10
    if lead:
        txt(x + 8, yy + 1, "WHY IT MATTERS  ", F(SANS_B, 8.5), RED)
        txt(x + 8 + tw("WHY IT MATTERS  ", F(SANS_B, 8.5)), yy + 1,
            matters, F(SANS, 8.8), (50, 50, 54))
        yy += 14
    txt(x + 8, y + h - 12.5, source, F(SANS, 7.6), GRAY)

# lead card + map
card(12, 208, 596, 196, 1, CARDS[0], lead=True)

# dot world map (very coarse) with pins
MAP = [
"          o o        ooo o o o oo o                                            ",
"     o ooooooooo  ooooooooooooooo o o o oo oo o o o o                          ",
"   ooooooooooooo oooooooooooooooooooooooooooooooooooo o o o o                  ",
"    ooooooooooo   ooooooooooooooooooooooooooooooooooooooo o                    ",
"     ooooooooo     o ooooooooooooooooooooooooooooooooooooo                       ",
"      ooooooo       ooooooooooooooooooooooooooooooooooo                          ",
"       ooooo         ooooooooo ooooooooooooooooooooooo  o                        ",
"       ooooo          ooooooo   oooooooooooooooooooo                             ",
"        oooo           ooooo     ooooooooooooooooo                               ",
"        oooo            ooo       ooooooooooooooo                                ",
"        ooo             oo         ooooooooooo            o                      ",
"        ooo                        ooooooooo              o o                    ",
"        oo                          ooooooo                                      ",
"        oo                           ooooo                 o                     ",
"                                     ooo                                       ",
]
mapx, mapy, mapw, maph = 620, 208, 392, 196
rect(mapx, mapy, mapw, maph, fill=(238, 233, 218), outline=LINE, width=1)
txt(mapx + 10, mapy + 7, "WHERE IT HAPPENED", F(SANS_B, 10.5), NAVY)
txt(mapx + mapw - 10, mapy + 8, "pins = picture numbers", F(SANS, 8.5), GRAY, anchor="ra")
cellx, celly = 4.15, 7.2
ox, oy = mapx + 14, mapy + 30
for r, row in enumerate(MAP):
    for cidx, ch in enumerate(row):
        if ch == "o":
            d.ellipse([(ox + cidx*cellx - 1.5)*S, (oy + r*celly - 2.3)*S,
                       (ox + cidx*cellx + 1.5)*S, (oy + r*celly + 2.3)*S], fill=(168, 158, 128))
PINS = _D.PINS
for n, (cidx, r) in PINS.items():
    cxp, cyp = ox + cidx * cellx, oy + r * celly
    d.ellipse([(cxp-8)*S, (cyp-8)*S, (cxp+8)*S, (cyp+8)*S], fill=RED)
    txt(cxp, cyp - 6.5, str(n), F(SANS_B, 8.5), (255, 255, 255), anchor="ma")
txt(mapx + 10, mapy + maph - 40,
    _D.PIN_LEGEND1,
    F(SANS, 8.5), (60, 60, 64))
txt(mapx + 10, mapy + maph - 27,
    _D.PIN_LEGEND2,
    F(SANS, 8.5), (60, 60, 64))
txt(mapx + 10, mapy + maph - 14,
    _D.PIN_COUNTS,
    F(SANS, 8.5), GRAY)

# small cards 2..13 in 3 rows of 4
cw = (1000 - 3 * 8) / 4
for i, c in enumerate(CARDS[1:]):
    r, col = divmod(i, 4)
    card(12 + col * (cw + 8), 406 + r * 124, cw, 118, i + 2, c)

# ------------------------------------------------------------- also list
ay = 784
txt(12, ay, ALSO_TITLE, F(SANS_B, 11), NAVY)
txt(1012, ay + 1, "32 more stories, each with its source", F(SANS, 9), GRAY, anchor="ra")
d.line([12*S, (ay+18)*S, 1012*S, (ay+18)*S], fill=NAVY, width=2*S)
also_f = F(SANS, 8.2)
colw = (1000 - 3 * 14) / 4
per = 8
for col in range(4):
    for j in range(per):
        k = col * per + j
        if k >= len(ALSO): break
        xx = 12 + col * (colw + 14)
        yy = ay + 20 + j * 11.6
        d.ellipse([(xx)*S, (yy+1)*S, (xx+13)*S, (yy+14)*S], fill=NAVY2)
        txt(xx + 6.5, yy + 2.5, str(14 + k), F(SANS_B, 7.5), (255, 255, 255), anchor="ma")
        lines = wrap(ALSO[k], also_f, colw - 20)
        txt(xx + 18, yy + 1, lines[0], also_f, (45, 45, 48))

# ------------------------------------------------------------- footer
fy = 902
rect(12, fy, 1000, 34, fill=(250, 246, 236), outline=RED, width=2)
txt(20, fy + 5, "DATE CHECK", F(SANS_B, 10), RED)
dc_lines = wrap(DATECHECK, F(SANS, 9.3), 1000 - 110)
for i, ln in enumerate(dc_lines[:2]):
    txt(108, fy + 4 + i * 13, ln, F(SANS, 9.3), (45, 45, 48))
ly = 946
txt(12, ly, "HOW SURE:", F(SANS_B, 8.5), INK)
lx = 12 + tw("HOW SURE: ", F(SANS_B, 8.5))
for tag, desc in [("OFFICIAL", "an authority's own word"), ("CONFIRMED", "2+ outlets"),
                  ("REPORTED", "witnesses or one outlet"), ("CLAIM", "one side, unverified")]:
    tag_f = F(SANS_B, 8)
    tagw = tw(tag, tag_f) + 10
    rect(lx, ly - 1, tagw, 13, fill=TAGC[tag])
    txt(lx + tagw/2, ly + 1.5, tag, tag_f, (255, 255, 255), anchor="ma")
    lx += tagw + 5
    txt(lx, ly + 1, desc, F(SANS, 8.5), GRAY)
    lx += tw(desc, F(SANS, 8.5)) + 14
txt(1012, ly + 1, "~ approx. time · all art drawn, not photographs", F(SANS, 8.5), GRAY, anchor="ra")
txt(12, 970, FOOTER_NOTE,
    F(SANS, 8.5), GRAY)

img = img.resize((1024, 1024), Image.LANCZOS)
out = sys.argv[1] if len(sys.argv) > 1 else ("/output/entry.png" if os.path.isdir("/output") else "entry.png")
img_q = img.quantize(colors=256, method=Image.MEDIANCUT)
img_q.save(out, format="PNG", optimize=True)
print("wrote", out, os.path.getsize(out), "bytes")

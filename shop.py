# The print shop — this is the file you edit.
#
# Everything the order panel offers, and every price it charges, is here.
# Nothing else in the project holds a number: build.py renders this into the
# pages and checkout_server.py charges from it, so the two can never
# disagree about what a print costs.
#
# Prices are in euros, as you would write them on a price list. They are
# converted to cents once, in cents(), so nobody has to think in cents.

import math
import os
import struct

import captions
import photos

CURRENCY = "eur"
SYMBOL = "€"

# Where an enquiry goes when the shop is switched off, or when a visitor
# would rather ask than buy.
ENQUIRY_EMAIL = "maximilien.bozon@gmail.com"

# The address checkout_server.py answers on.
#
# Relative by default, which is exactly right locally: checkout_server.py
# serves docs/ and answers /api/checkout from one process, so the page makes
# no cross-origin request and there is no CORS in the way.
#
# The published site is not that arrangement. GitHub Pages serves the
# photographs and Railway runs the checkout, so the panel has to call the
# other host by name. Name it in the environment when you build:
#
#     CHECKOUT_ENDPOINT=https://<your-service>.up.railway.app/api/checkout \
#         python3 build.py
#
# This address and SITE_ORIGIN on the Railway side are two halves of one
# fact. checkout_server.py lets exactly SITE_ORIGIN through CORS, so if
# these two disagree the browser blocks the call and the panel falls back
# to the enquiry email.
CHECKOUT_ENDPOINT = os.environ.get("CHECKOUT_ENDPOINT", "/api/checkout")

# Set False to build the site with no ordering at all — the plates go back
# to being just plates, and no order button is rendered anywhere.
#
# It is True, and the till behind it is real once two things are true:
# checkout_server.py is running somewhere with a Stripe key, and this build
# was made with CHECKOUT_ENDPOINT pointing at it. Until both hold, the panel
# still opens and prices correctly, and "Continue to payment" fails softly
# into ENQUIRY_EMAIL rather than into nothing.
OPEN = True


# ---------------------------------------------------------------- formats
#
# A format is a longest edge in centimetres, not a fixed rectangle. The
# photographs here are not all the same shape, so a 50x70 that fits a
# panorama would crop a portrait. Giving the long side and letting the
# short side follow the photograph means every print is the picture you
# actually looked at, uncropped — and the shop shows the buyer the real
# dimensions of the plate they chose, worked out from its own proportions.
#
#   id     used in the payment record; keep it stable once you have sold one
#   edge   longest side, in centimetres
#
# Nothing is priced here: what a print costs is worked out from its area,
# in PRICES below, because two photographs with the same long edge are not
# the same amount of print.
FORMATS = [
    {"id": "40",  "edge": 40},
    {"id": "60",  "edge": 60},
    {"id": "80",  "edge": 80},
    {"id": "100", "edge": 100},
]

# ---------------------------------------------------------------- supports
#
# How the photograph is printed. The note is the one line shown under the
# name in the shop — say what the material does to the picture, not what
# the process is called.
#
SUPPORTS = [
    {"id": "paper", "label": "Fine art paper",
     "note": "Hahnemühle cotton rag, pigment inks. Matte, deep blacks, no reflection."},
    {"id": "plexi", "label": "Acrylic facemount",
     "note": "Bonded face-down to 2 mm acrylic. Glossy, luminous, holds the darkness."},
]

# --------------------------------------------------------------- framing
#
# `supports` lists which of the above a framing may be combined with, so a
# combination you do not offer simply cannot be chosen.
#
# Framing is not priced here either: every (support, framing) pair has its
# own row in PRICES below, and a pair or a size with no row there is one
# the shop will not sell.
#
# The caisse is black: black-lacquered wood, which is what the shop draws.
#
# The cm figures are the thing itself, not decoration: the shop draws each
# finish to scale from them, so a 22 mm moulding is 22 mm on screen beside
# a 100 cm print. `min` is the narrowest it is ever cut and `edge` is its
# share of the long side — a mat grows with the picture it surrounds, the
# way a framer would cut it.
FRAMINGS = [
    {"id": "none", "label": "Unframed",
     "note": "Shipped flat, ready for your own framer.",
     "supports": ["paper", "plexi"]},
    {"id": "cadre", "label": "Framed, standard glass",
     "note": "Hand-cut mat, clear glass, black wood moulding.",
     "supports": ["paper"],
     "mat": {"min": 4.5, "edge": 0.06},
     "moulding": {"min": 2.0, "edge": 0.022}},
    {"id": "cadre-musee", "label": "Framed, museum glass",
     "note": "Hand-cut mat, museum glass, black wood moulding.",
     "supports": ["paper"],
     "mat": {"min": 4.5, "edge": 0.06},
     "moulding": {"min": 2.0, "edge": 0.022}},
    {"id": "caisse", "label": "Caisse américaine",
     "note": "Black floater frame, the print set back from the edge.",
     "supports": ["paper", "plexi"],
     "gap": {"min": 0.8, "edge": 0.009},
     "moulding": {"min": 1.8, "edge": 0.02}},
]

# -------------------------------------------------------------- finishes
#
# The six ways a photograph leaves here, in the order the shop lists them,
# which is what it asks first, because it is the only one of these choices
# anybody pictures.
#
# A finish is not a seventh thing to price. It is a (support, framing)
# pair under one name, and the price still comes from that pair's row in
# PRICES below — so nothing can be shown here that the till would refuse. Some
# are the same framing told apart by the print (a pigment print and an
# acrylic facemount are not the same object to look at, in a caisse or
# out of one), and two are the same frame told apart by its glass.
#
#   framing   which row of FRAMINGS this is
#   supports  which prints it may be made on; more than one and the shop
#             asks a second question, otherwise it states the answer
#   mount     which drawing the simulation uses — paper, frame, caisse,
#             plexi. Adding another needs a recipe in site.css and in
#             shop3d.js to match.
#   glass     on a frame: "standard" or "museum", which is how much the
#             glass is drawn reflecting the room
#   hanger    True where the piece hangs from a rail on its back; the shop
#             shows how it goes onto the nail
#   border    paper left round the image, in cm, on an unframed print
#   float     how far off the wall it stands, in cm, which is the shadow
#
FINISHES = [
    {"id": "print", "label": "Fine art print", "framing": "none",
     "supports": ["paper"], "mount": "paper",
     "note": "The sheet alone: Hahnemühle cotton rag, matte, with a margin to handle it by.",
     "border": {"min": 1.5, "edge": 0.03}, "float": 0.4},
    {"id": "caisse", "label": "Caisse américaine", "framing": "caisse",
     "supports": ["paper"], "mount": "caisse",
     "note": "Fine art paper in a black caisse, set back so it sits in its own shadow.",
     "float": 4.0},
    {"id": "frame-museum", "label": "Framed, museum glass", "framing": "cadre-musee",
     "supports": ["paper"], "mount": "frame", "glass": "museum",
     "note": "Hand-cut mat and black wood, under museum glass: next to no reflection, and it filters UV.",
     "float": 2.5},
    {"id": "frame", "label": "Framed, standard glass", "framing": "cadre",
     "supports": ["paper"], "mount": "frame", "glass": "standard",
     "note": "Hand-cut mat and black wood, under clear glass.",
     "float": 2.5},
    {"id": "plexi", "label": "Plexiglass", "framing": "none",
     "supports": ["plexi"], "mount": "plexi", "hanger": True,
     "note": "Face-mounted under acrylic, frameless, with a hanging rail on the back.",
     "float": 1.5},
    {"id": "plexi-caisse", "label": "Plexiglass, caisse américaine", "framing": "caisse",
     "supports": ["plexi"], "mount": "caisse",
     "note": "The acrylic facemount, set in the black caisse.",
     "float": 4.0},
]

# ----------------------------------------------------------------- prices
#
# A print is priced by the square metre, because the photographs are not
# one shape. At a 60 cm long edge a 3:2 is 60 x 40, 0.24 m2, while a nearly
# square plate is 60 x 58 and half as much print again, and a panorama is
# 60 x 21. Pricing by the long edge alone charged all three the same.
#
# PRICE is what you sell a 3:2 photograph for, finish by finish and size by
# size: the one table to edit. From each figure the shop works out a price
# per m2 — the figure over the area of a 3:2 at that long edge, which is
# what REFERENCE_RATIO says — and charges every photograph for its own area
# at that rate, rounded to the nearest ROUND_TO. A 3:2 sells for exactly the
# figure below, a squarer plate for more, a panorama for less.
#
# The rate is per size, not one per finish, because a print costs less per
# m2 as it grows — a small one carries the same handling, packing and frame
# corners as a big one — and the prices below follow that.
#
# A size missing from a row is a size the shop does not sell, in the menus
# and at the till both. A pair with no row at all is not sold either.
# Museum glass stops at 80 cm: Art Photo Lab makes the matted frame up to a
# 60 x 90 print and no larger.
#
# Set on 22 December 2026, against COST below.
ROUND_TO = 5
REFERENCE_RATIO = 1.5

PRICE = {
    ("paper", "none"):        {"40": 75,  "60": 100, "80": 150,  "100": 250},
    ("paper", "caisse"):      {"40": 300, "60": 400, "80": 600,  "100": 750},
    ("paper", "cadre-musee"): {"40": 400, "60": 600, "80": 1000},
    ("paper", "cadre"):       {"40": 250, "60": 350, "80": 450,  "100": 600},
    ("plexi", "none"):        {"40": 260, "60": 350, "80": 700,  "100": 900},
    ("plexi", "caisse"):      {"40": 400, "60": 550, "80": 850,  "100": 1150},
}

# COST is what the labs charge for the same 3:2 piece. It is kept here so the
# margin can be read beside the price, and nothing is computed from it.
# Public prices, TTC, carriage excluded, read on 22 December 2026 at
# 40 x 26.67, 60 x 40, 80 x 53.33 and 100 x 66.67. What each row is:
#
#   paper / none         Labophotos, Hahnemühle Photo Rag 308 g
#   paper / caisse       Labophotos, the same print mounted on Dibond 3 mm
#                        (the lab will not set paper in a caisse unmounted)
#                        in the black wood caisse américaine: print
#                        + 36,95 / 43,95 / 71,95 / 103,95 Dibond
#                        + 71,95 / 98,95 / 120,95 / 147,95 caisse
#   paper / cadre-musee  Art Photo Lab (art-photo-lab.com), since Labophotos
#                        sells no museum glass and no mat online: "Tirage
#                        Fine Art & Encadrement standard", Photo Rag 308,
#                        UltraChrome HDX inks, a white 1,4 mm window mat
#                        (outside 40 x 50, 50 x 70, 70 x 100), Nielsen Alpha
#                        anthracite wood veneer, True Color UV70 museum glass;
#                        140,23 / 221,96 / 383,17 HT. They recommend acrylic
#                        over glass from 60 x 80 for the journey, which the
#                        80 cm piece is past.
#   paper / cadre        Labophotos, the print in the black Nielsen Fortuna
#                        frame; glossy acrylic, the nearest thing to standard
#                        glass, is "on request", and there is no mat
#   plexi / none         Labophotos, Plexi'Collage 5 mm (the fine art print
#                        bonded under acrylic, Dibond behind) on the hidden
#                        aluminium hanging frame, the rail the shop draws:
#                        83,95 / 125,95 / 222,95 / 324,95 plexi
#                        + 23,95 / 35,95 / 49,95 / 62,95 hanging frame
#   plexi / caisse       Labophotos, the same Plexi'Collage in the black wood
#                        caisse, which hangs by itself
COST = {
    ("paper", "none"):        {"40": 29.95,  "60": 38.95,  "80": 67.95,  "100": 106.95},
    ("paper", "caisse"):      {"40": 138.85, "60": 181.85, "80": 260.85, "100": 358.85},
    ("paper", "cadre-musee"): {"40": 168.28, "60": 266.35, "80": 459.80},
    ("paper", "cadre"):       {"40": 85.90,  "60": 114.90, "80": 179.90, "100": 250.90},
    ("plexi", "none"):        {"40": 107.90, "60": 161.90, "80": 272.90, "100": 387.90},
    ("plexi", "caisse"):      {"40": 155.90, "60": 224.90, "80": 343.90, "100": 472.90},
}

# What is printed under the price. Say the true thing; leave it empty to
# show nothing.
EDITION = "Printed to order in Paris. Signed on the reverse."

# Roughly how long between the order and the parcel. Shown in the shop and
# repeated on the confirmation page.
LEAD_TIME = "Allow two to three weeks."

# Carriage, and the one combination that pays for it.
#
# Everything the shop sells carries its transport in the price already —
# except the bare paper print, which is the only thing cheap enough that a
# parcel would eat the margin. Labophotos ships free from 200 euros and
# charges 11,95 to 19,95 below that; a 40 cm 3:2 paper print sells for 75
# against 29,95 of printing, and absorbing the parcel would take a third
# of what is left. So that one combination adds the carriage at checkout
# and the rest do not.
#
# The band also decides where a parcel may go: checkout_server.py builds
# its allowed countries from this list, so France alone is what Stripe
# will accept an address in. To open another country, add its band here.
SHIPPING = [
    {"id": "fr", "label": "France", "price": 15, "countries": ["FR"]},
]

# The combinations that pay the carriage above rather than having it in the
# price already, as (support, framing) pairs. Anything not listed here is
# delivered included.
CARRIAGE_PAID_BY = [("paper", "none")]


# ------------------------------------------------------------------ logic
# Below here is machinery, not settings. You should not need to edit it.

# The shape of each photograph, which the price now depends on, is read
# from the web copy in docs/images — the same file the page shows, and one
# the checkout server carries too, so the price list and the till measure
# the same picture.
#
# Read, not measured: the width and height are written in the JPEG's own
# start-of-frame header a few hundred bytes in. sips can report the same
# thing but takes over a second per file, which is two minutes for this
# folder; this is four milliseconds for all of it.

IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "docs", "images")

_SOF = set(range(0xc0, 0xd0)) - {0xc4, 0xc8, 0xcc}


def jpeg_size(path):
    """(width, height) of a JPEG, or None if the file is not one.

    Only the first stretch of the file is read. Every marker before the
    start-of-frame carries its own length, so the header is walked segment
    by segment rather than scanned byte by byte."""
    try:
        with open(path, "rb") as fh:
            blob = fh.read(262144)
    except OSError:
        return None
    if blob[:2] != b"\xff\xd8":
        return None
    i, n = 2, len(blob)
    while i + 3 < n:
        if blob[i] != 0xff:
            i += 1
            continue
        marker = blob[i + 1]
        if marker == 0xff:                      # fill byte between markers
            i += 1
            continue
        if marker == 0x01 or 0xd0 <= marker <= 0xd9:
            i += 2                              # these carry no length
            continue
        length = struct.unpack(">H", blob[i + 2:i + 4])[0]
        if marker in _SOF and i + 9 <= n:
            h, w = struct.unpack(">HH", blob[i + 5:i + 9])
            return w, h
        i += 2 + length
    return None


_RATIOS = {}


def ratio_of(fname):
    """How wide this photograph is for its height, or None when its file
    cannot be read. Read once per process and kept — but a miss is not
    kept: build.py asks before it has made the web copies, and a new
    photograph must be measured once its copy exists."""
    key = fname[:6]
    if key not in _RATIOS:
        size = jpeg_size(os.path.join(IMAGES, fname.replace("~mv2", "")))
        if not size:
            return None
        _RATIOS[key] = size[0] / float(size[1])
    return _RATIOS[key]


def area_m2(edge, ar):
    """The printed area, in square metres, of a photograph of this shape
    whose long side is `edge` cm. Tall or wide makes no difference."""
    ar = ar or REFERENCE_RATIO
    return edge * edge / max(ar, 1.0 / ar) / 10000.0


def format_by_id(fid):
    for f in FORMATS:
        if f["id"] == fid:
            return f
    return None


def support_by_id(sid):
    for s in SUPPORTS:
        if s["id"] == sid:
            return s
    return None


def framing_by_id(gid):
    for g in FRAMINGS:
        if g["id"] == gid:
            return g
    return None


def catalogue():
    """Every photograph the shop will sell, keyed by the six-character id
    the browser sends.

    The series are the catalogue: a plate published in Shadow, Light or
    Monochrome is for sale, and a photograph that appears only in a study
    or in the pages of the book is not. The one exception is the golf
    project, which is sold whole: its photographs carry no title and no
    number, so each is named by the course it was taken on, and `numbered`
    tells the page and the till not to give it a plate number.

    One function, called by both sides,
    so the page offering a print and the till charging for it cannot
    disagree about what exists — build.py hides the order control for a
    photograph missing from here, and checkout_server.py refuses one.

    A photograph published in two series keeps the identity of the first,
    which is the same rule the plates themselves follow.
    """
    out = {}
    for files, series, caps in (
        (photos.SHADOW, "Shadow", captions.SHADOW),
        (photos.LIGHT, "Light", captions.LIGHT),
        (photos.MONOCHROME, "Monochrome", captions.MONOCHROME),
    ):
        for i, fname in enumerate(files):
            key = fname[:6]
            if key in out:
                continue
            title, brief = caps.get(key, ("", ""))
            out[key] = {
                "title": title or "Untitled",
                "brief": brief,
                "series": series,
                "plate": i + 1,
                "numbered": True,
                "file": fname.replace("~mv2", ""),
                # width over height, which is what it is priced on; a file
                # that cannot be read is priced as the 3:2 the lab quoted
                "ar": ratio_of(fname) or REFERENCE_RATIO,
            }
    for i, fname in enumerate(photos.GOLF):
        key = fname[:6]
        if key in out:
            continue
        out[key] = {
            "title": photos.GOLF_COURSE[key],
            "brief": "",
            "series": photos.GOLF_TITLE,
            # its place in the project, kept in the order's metadata so the
            # photograph can be found again; never shown to a buyer
            "plate": i + 1,
            "numbered": False,
            "file": fname,
            "ar": ratio_of(fname) or REFERENCE_RATIO,
        }
    return out


def finish_by_id(nid):
    for n in FINISHES:
        if n["id"] == nid:
            return n
    return None


def rate_m2(fid, sid, gid):
    """Your selling price per square metre for this finish at this size:
    its PRICE for a 3:2, spread over the 3:2 area. None where the shop does
    not sell it."""
    fmt, sup, frm = format_by_id(fid), support_by_id(sid), framing_by_id(gid)
    if not fmt or not sup or not frm:
        return None
    if sup["id"] not in frm["supports"]:
        return None
    asked = PRICE.get((sid, gid), {}).get(fid)
    if not asked:
        return None
    return asked / area_m2(fmt["edge"], REFERENCE_RATIO)


def price(fid, sid, gid, ar=None):
    """What one print of a photograph `ar` wide for its height costs, in
    euros, or None if that is not something you sell. Every price the site
    shows and every price Stripe charges comes through here. Left out, the
    shape is the 3:2 the lab was quoted at.

    None has three causes, and they are all the same answer to the buyer:
    an id nobody recognises, a print that framing does not take, and a size
    that framing is not made in — the last because its row in PRICE has a
    gap there."""
    rate = rate_m2(fid, sid, gid)
    if rate is None:
        return None
    raw = rate * area_m2(format_by_id(fid)["edge"], ar)
    # half up, not Python's round-half-even, so 97.50 is 100 and not 95
    return int(math.floor(raw / ROUND_TO + 0.5) * ROUND_TO)


def price_table(ar):
    """Every price of one photograph, as the page carries it: one list per
    entry of COMBOS, one price per format in FORMATS order, None where it
    is not sold. Short, because the page holds one for every photograph."""
    return [[price(f["id"], sid, gid, ar) for f in FORMATS]
            for sid, gid in COMBOS]


# the (support, framing) pairs, in a fixed order the page indexes by
COMBOS = [[s["id"], g["id"]] for s in SUPPORTS for g in FRAMINGS
          if s["id"] in g["supports"]]


def carriage(sid, gid, band=None):
    """What this combination adds for transport, in euros, on top of what
    price() returns. Zero for everything but the bare paper print.

    The panel shows this and checkout_server.py charges it, both from
    here, so the line the buyer reads and the line Stripe bills can never
    drift apart."""
    if (sid, gid) not in CARRIAGE_PAID_BY:
        return 0
    band = band or (SHIPPING[0] if SHIPPING else None)
    return band["price"] if band else 0


def carriage_included(sid, gid):
    """True when the price already covers the parcel. What the panel says
    under the total is written from this."""
    return (sid, gid) not in CARRIAGE_PAID_BY


def cents(euros):
    """Stripe charges in the currency's smallest unit."""
    return int(round(float(euros) * 100))


def describe(fid, sid, gid):
    """The one line that names this print on the invoice and in the
    dashboard, so an order can be filled without opening anything else."""
    fmt, sup, frm = format_by_id(fid), support_by_id(sid), framing_by_id(gid)
    if not fmt or not sup or not frm:
        return None
    # Nothing the shop will not sell gets a description either, so the two
    # answers can never disagree about whether an order is possible.
    if price(fid, sid, gid) is None:
        return None
    line = "%d cm long edge, %s" % (fmt["edge"], sup["label"].lower())
    if frm["id"] != "none":
        line += ", %s" % frm["label"].lower()
    return line


def priced():
    """True once at least one real price has been entered. The order button
    stays hidden until then, so a half-filled price list can never take a
    payment for nothing."""
    return any(price(f["id"], sid, gid) for f in FORMATS for sid, gid in COMBOS)


def config():
    """The shop as the browser needs it: options, geometry and copy, ready
    to be dropped into a page as JSON. The prices are not here: they depend
    on the photograph, so each one carries its own price_table() in the
    catalogue, indexed by `combos` and `formats` below. They are in euros —
    the page only displays them, and the server prices the order again from
    this same file before charging anything.

    The geometry travels with the options because the shop draws each
    finish to scale. A mat 6% of the long edge is a fact about the framing,
    and there is no second place for it to disagree with itself."""
    return {
        "currency": CURRENCY,
        "symbol": SYMBOL,
        "endpoint": CHECKOUT_ENDPOINT,
        "email": ENQUIRY_EMAIL,
        "edition": EDITION,
        "leadTime": LEAD_TIME,
        "formats": [{"id": f["id"], "edge": f["edge"]} for f in FORMATS],
        "combos": COMBOS,
        "supports": [{"id": s["id"], "label": s["label"], "note": s["note"]}
                     for s in SUPPORTS],
        "framings": [
            {"id": g["id"], "label": g["label"], "note": g["note"],
             "supports": g["supports"],
             # The cm the simulation is drawn from. Absent keys simply are
             # not part of that framing — "none" has no moulding at all.
             "mat": g.get("mat"), "moulding": g.get("moulding"),
             "gap": g.get("gap")}
            for g in FRAMINGS
        ],
        "finishes": [
            {"id": n["id"], "label": n["label"], "note": n["note"],
             "framing": n["framing"], "supports": n["supports"],
             "mount": n["mount"], "border": n.get("border"),
             "glass": n.get("glass"), "hanger": bool(n.get("hanger")),
             "float": n.get("float", 1.0)}
            for n in FINISHES
        ],
        "shipping": [{"id": s["id"], "label": s["label"], "price": s["price"]}
                     for s in SHIPPING],
        # What each combination adds for transport, so the shop can say
        # "shipping included" or name the sum without knowing the rule.
        "carriage": {
            s["id"]: {g["id"]: carriage(s["id"], g["id"]) for g in FRAMINGS}
            for s in SUPPORTS
        },
    }

# The print shop — this is the file you edit.
#
# Everything the order panel offers, and every price it charges, is here.
# Nothing else in the project holds a number: build.py renders this into the
# pages and checkout_server.py charges from it, so the two can never
# disagree about what a print costs.
#
# Prices are in euros, as you would write them on a price list. They are
# converted to cents once, in cents(), so nobody has to think in cents.

import os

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
#   paper  price on fine art paper
#   plexi  price face-mounted on plexiglass
#
# Framing is not priced here. Each entry in FRAMINGS below carries its own
# supplement per size, because the two frames this shop offers do not cost
# anything like the same thing and one of them is not made at every size.
#
# The numbers are WhiteWall's list price for the same piece, multiplied by
# 2.5 and rounded to the nearest five euros. Read from whitewall.com/fr on
# 18 September 2026, prices TTC, carriage excluded.
#
# A format here is a longest edge, but WhiteWall sells rectangles, so each
# row is priced against the smallest standard 3:2 size whose long side
# reaches this edge — 45x30, 60x40, 90x60, 105x70. The catalogue entries
# behind each column:
#
#   paper  Impression Fine Art, Hahnemuehle Photo Rag
#          24,95 / 33,95 / 68,95 / 91,95
#   plexi  Tirage photo sous Plexi — Fuji Crystal Archive brillant sous
#          verre acrylique 2 mm, 103,95 / 141,95 / 271,95 / 352,95
#
# One thing the 3:2 reference does not cover, worth knowing before you
# quote a plate that is not a 3:2: a square print is the same long edge but
# half again the area, and WhiteWall charges for area. A 100x100 under
# plexi in its frame is 538,95 against the 463,95 of the 105x70 this row is
# priced on. The 2.5 absorbs it — you would still be near 2.1 — but it is
# not free.
FORMATS = [
    {"id": "40",  "edge": 40,  "paper": 60,  "plexi": 260},
    {"id": "60",  "edge": 60,  "paper": 85,  "plexi": 355},
    {"id": "80",  "edge": 80,  "paper": 170, "plexi": 680},
    {"id": "100", "edge": 100, "paper": 230, "plexi": 880},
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
# `supplement` is what the framing adds, per format id, on top of the print.
# A size missing from it is a size that frame is not made in — and a
# combination with no price is one the shop will not sell, in the menus and
# at the till both, because price() returns None for it.
#
# Where these come from, same source and same 2.5 as the print prices:
#
#   caisse  the same tirage in a Bale 15 mm shadow-gap frame,
#           185,95 / 225,95 / 370,95 / 463,95, less the plexi print price
#           above — so 82 / 84 / 99 / 111 for the framing alone, which is
#           what is multiplied here. WhiteWall bills the frame separately
#           from the tirage it surrounds, so the same supplement is right
#           on paper and on acrylic.
#
#   cadre   conventional wood moulding with a passe-partout, under standard
#           clear glass, which is how WhiteWall frames fine art paper and
#           which costs far more: 156 at 60x40 and 201 at 90x60, and they
#           do not offer it beyond 90x60. Hence no 100 cm row — the shop
#           stops where the framer stops rather than quoting something
#           nobody will make.
#
#           The 45x30 price is NOT read from the catalogue; WhiteWall does
#           not list one. 145 is interpolated from the two prices above
#           against the Bale frame at the same sizes, which run 1.86x and
#           2.03x of it. Replace it with a real quote from your framer
#           before you lean on it.
#
#   cadre-musee
#           the same frame and mat under museum glass (anti-reflective,
#           UV-filtering). PROVISIONAL: these supplements are not read from
#           any catalogue. They are the standard-glass supplement plus about
#           300 euros a square metre of glass at the frame's outside size,
#           rounded to five euros (+60 / +115 / +195). Replace them with your
#           framer's quote before the shop goes live.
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
     "supports": ["paper", "plexi"],
     "supplement": {}},
    {"id": "cadre", "label": "Framed, standard glass",
     "note": "Hand-cut mat, clear glass, dark wood moulding.",
     "supports": ["paper"],
     "supplement": {"40": 365, "60": 390, "80": 505},
     "mat": {"min": 4.5, "edge": 0.06},
     "moulding": {"min": 2.0, "edge": 0.022}},
    {"id": "cadre-musee", "label": "Framed, museum glass",
     "note": "Hand-cut mat, museum glass, dark wood moulding.",
     "supports": ["paper"],
     # PROVISIONAL — see the note above; replace with a real quote.
     "supplement": {"40": 425, "60": 505, "80": 700},
     "mat": {"min": 4.5, "edge": 0.06},
     "moulding": {"min": 2.0, "edge": 0.022}},
    {"id": "caisse", "label": "Caisse américaine",
     "note": "Black floater frame, the print set back from the edge.",
     "supports": ["paper", "plexi"],
     "supplement": {"40": 205, "60": 210, "80": 250, "100": 280},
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
# pair under one name, and the price still comes from the two tables
# above — so nothing can be shown here that the till would refuse. Some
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
     "note": "Hand-cut mat and dark wood, under museum glass: next to no reflection, and it filters UV.",
     "float": 2.5},
    {"id": "frame", "label": "Framed, standard glass", "framing": "cadre",
     "supports": ["paper"], "mount": "frame", "glass": "standard",
     "note": "Hand-cut mat and dark wood, under clear glass.",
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
# parcel would eat the margin. A 40 cm paper print sells for 60 against
# 24,95 of printing; absorbing 15 of carriage would leave 20, a third of
# what every other row holds. So that one combination adds the carriage at
# checkout and the rest do not.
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
    or in the pages of the book is not. One function, called by both sides,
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
                "file": fname.replace("~mv2", ""),
            }
    return out


def finish_by_id(nid):
    for n in FINISHES:
        if n["id"] == nid:
            return n
    return None


def price(fid, sid, gid):
    """What one print costs, in euros, or None if that is not something
    you sell. Every price the site shows and every price Stripe charges
    comes through here.

    None has three causes, and they are all the same answer to the buyer:
    an id nobody recognises, a print that framing does not take, and a size
    that framing is not made in. The last one is why the supplement is a
    table with gaps rather than one number — the shop stops offering the
    mat-and-glass frame at 100 cm because the framer does."""
    fmt, sup, frm = format_by_id(fid), support_by_id(sid), framing_by_id(gid)
    if not fmt or not sup or not frm:
        return None
    if sup["id"] not in frm["supports"]:
        return None
    total = fmt.get(sup["id"])
    if total is None:
        return None
    if frm["id"] != "none":
        extra = frm.get("supplement", {}).get(fmt["id"])
        if extra is None:
            return None
        total += extra
    return total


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
    return any(f.get("paper") or f.get("plexi") for f in FORMATS)


def config():
    """The shop as the browser needs it: options, prices, geometry and copy,
    ready to be dropped into a page as JSON. Prices are in euros here — the
    page only displays them, and the server prices the order again from this
    same file before charging anything.

    The geometry travels with the prices because the shop draws each finish
    to scale. A mat 6% of the long edge is a fact about the framing, like
    its supplement, and there is no second place for it to disagree with
    itself."""
    return {
        "currency": CURRENCY,
        "symbol": SYMBOL,
        "endpoint": CHECKOUT_ENDPOINT,
        "email": ENQUIRY_EMAIL,
        "edition": EDITION,
        "leadTime": LEAD_TIME,
        "formats": [
            {"id": f["id"], "edge": f["edge"],
             "prices": {
                 s["id"]: {
                     g["id"]: price(f["id"], s["id"], g["id"])
                     for g in FRAMINGS
                 } for s in SUPPORTS
             }}
            for f in FORMATS
        ],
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

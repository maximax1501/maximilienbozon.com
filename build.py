#!/usr/bin/env python3
"""Builds the static site into ./docs.

Run:  python3 build.py
Edit photos.py to change which photographs appear and in what order.

Your full-size photographs live in ./images and stay on this machine. The
build makes the web copies in docs/images itself, capped at MAX_EDGE.
"""

import html
import os
import shutil
import subprocess
import json

import captions
import photos
import shop

# The published folder. Named "docs" because GitHub Pages will only serve
# the repository root or a folder called docs/ — nothing else.
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")

# Where images come from.
#   "wix"   -> served from Wix's CDN (works right now, before you cancel)
#   "local" -> served from ./images/<filename> in this folder
SOURCE = "local"

WIX_PREFIX = "https://static.wixstatic.com/media/7dafb7_"
SITE_URL = "https://maximilienbozon.com"
EMAIL = "maximilien.bozon@gmail.com"  # <-- change to your real address

WIDTHS = [720, 1200, 1800, 2400]

# Where the full-size photographs live, and how big a copy the site is
# allowed to serve. The widest plate in the layout is 76rem — about 1216
# CSS pixels — so 2000 covers even a high-density screen with room spare.
# Serving the 2400px masters would hand every visitor a print-quality file
# for nothing in return.
MASTERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
MAX_EDGE = 2000

# The index strip at the top of a series page draws each plate about
# 90px tall, so 400 covers a high-density screen and nothing more.
THUMB_EDGE = 400

# The copies that leave the site: the picture a link shows when it is
# shared, and the one on the Stripe payment page. The web copies keep the
# colour profile of the master — most of the golf project is Adobe RGB —
# which every browser applies, so a wide-gamut screen shows the whole of
# it. Platforms that recompress a picture often throw the profile away,
# and an Adobe RGB file read without one looks faded. These are converted
# to sRGB, the colour space a file without a profile is read in, so they
# look right wherever they end up. 1200 is the width link previews ask for.
SHARE_EDGE = 1200
SHARE_QUALITY = "high"
SRGB_PROFILE = "/System/Library/ColorSync/Profiles/sRGB Profile.icc"
COPYRIGHT = "© Maximilien Bozon"


def src(fname, width=1800):
    if SOURCE == "local":
        return "images/" + fname.replace("~mv2", "")
    return "%s%s/v1/fit/w_%d,h_%d,q_88/f.jpg" % (WIX_PREFIX, fname, width, width)


def srcset(fname):
    if SOURCE == "local":
        return ""
    parts = ["%s %dw" % (src(fname, w), w) for w in WIDTHS]
    return ' srcset="%s" sizes="(max-width: 900px) 100vw, 80vw"' % ", ".join(parts)


def thumb(fname):
    """The small copy used by the index at the top of a series page.

    A series index shows every plate at once, so it must never load the
    plates themselves — forty 2000px photographs above the fold would undo
    the whole point of lazy-loading the column below.
    """
    if SOURCE == "local":
        return "images/thumbs/" + fname.replace("~mv2", "")
    return src(fname, THUMB_EDGE)


def share(fname):
    """The full address of the sRGB copy a shared link shows. A link
    preview is fetched by another site, so it needs the whole address: a
    relative one is ignored and the link is shown without a picture."""
    if SOURCE == "local":
        return SITE_URL + "/images/share/" + fname.replace("~mv2", "")
    return src(fname, SHARE_EDGE)


# ---------------------------------------------------------- proportions
#
# The shop draws a print to scale, which it can only do if it knows the
# shape of each photograph. photos.py declares the ratios it knows, but it
# does not know them all — LIGHT_AR is empty and Monochrome has no table at
# all — so the shape is read from the file instead, which is never wrong
# about it.
#
# The reader lives in shop.py, because the price of a print depends on the
# same shape and the checkout server has to measure it the same way.

ratio_of = shop.ratio_of


ROMAN = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
    (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def roman(n):
    out = ""
    for value, sym in ROMAN:
        while n >= value:
            out += sym
            n -= value
    return out


# The shop earns its place in the masthead only when there is a shop. With
# OPEN off, or before a real price has been entered, prints.html is not
# built and the link is not rendered — the site goes back to being a
# portfolio with no loose ends in the navigation.
SELLING = shop.OPEN and shop.priced()

NAV = ([
    ("shadow.html", "Shadow"),
    ("light.html", "Light"),
    ("monochrome.html", "Monochrome"),
    ("projects.html", "Projects"),
] + ([("prints.html", "Prints")] if SELLING else []) + [
    ("about.html", "About"),
    ("contact.html", "Contact"),
])


def masthead(current):
    links = []
    for href, label in NAV:
        aria = ' aria-current="page"' if href == current else ""
        links.append('<a href="%s"%s>%s</a>' % (href, aria, label))
    return """<header class="masthead">
  <a class="masthead__mark" href="index.html">MB</a>
  <nav class="masthead__nav" aria-label="Primary">%s</nav>
</header>""" % "".join(links)


def colophon():
    return """<footer class="colophon shell">
  <span>&copy; Maximilien Bozon</span>
  <span>Wildlife photography &middot; Paris &amp; London</span>
  <a href="mailto:%s">%s</a>
</footer>""" % (EMAIL, EMAIL)


# The overture: the black panel that types the name in and then lifts, once
# per visit. It is armed in <head> so it never flashes the page behind it, and
# it is armed *only* if this browser both runs the snippet and has not already
# seen it this session. If site.js never arrives the failsafe timer drops the
# panel on its own.
OVERTURE_ARM = """
  <script>
    (function () {
      var d = document.documentElement;
      try { if (sessionStorage.getItem('mb-overture') === 'seen') return; } catch (e) {}
      d.classList.add('overture-armed');
      setTimeout(function () { d.classList.remove('overture-armed'); }, 4600);
    })();
  </script>"""

OVERTURE = """<div class="overture" data-overture>
  <div class="overture__glow" aria-hidden="true"></div>
  <div class="overture__inner">
    <p class="overture__mark">M B</p>
    <p class="overture__name">
      <span class="overture__line"><i>Maximilien</i></span>
      <span class="overture__line"><i>Bozon</i></span>
    </p>
    <p class="overture__sub">Wildlife photography &middot; Paris &amp; London</p>
  </div>
  <button class="overture__enter" type="button" data-enter>
    <span>Enter</span>
    <span class="overture__meter" aria-hidden="true"></span>
  </button>
</div>
"""


def shop_data():
    """The price list, handed to the page as data rather than markup.

    The order panel is built by script from this, so a change in shop.py
    reaches every plate on the site without a single template touching a
    number. When the shop is closed, or before any real price has been
    entered, this emits nothing at all — and with no data the panel never
    offers itself, which is the failure mode you want.
    """
    if not (shop.OPEN and shop.priced()):
        return ""
    payload = json.dumps(shop.config(), separators=(",", ":"), ensure_ascii=False)
    # </script> can only appear inside JSON as an escaped sequence, so this
    # is the one substitution needed to keep the block from closing early.
    payload = payload.replace("</", "<\\/")
    return '<script type="application/json" id="shop-data">%s</script>\n' % payload


def page(title, desc, body, current, hero_image=None, intro=False,
         extra=""):
    """One page. `extra` is dropped in beside the price list at the
    foot — the shop uses it for its catalogue, which only that page
    needs and every other page would carry for nothing."""
    og = ""
    if hero_image:
        og = '\n  <meta property="og:image" content="%s">' % share(hero_image)
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>%(title)s</title>
  <meta name="description" content="%(desc)s">
  <meta property="og:title" content="%(title)s">
  <meta property="og:description" content="%(desc)s">
  <meta property="og:type" content="website">%(og)s
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600&family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;0,6..96,500;1,6..96,400;1,6..96,500&family=Spectral:ital,wght@0,200;0,300;0,400;1,300&display=swap" rel="stylesheet">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' fill='%%2307080a'/><text x='16' y='23' font-family='Georgia,serif' font-size='19' fill='%%23e9e4d9' text-anchor='middle'>M</text></svg>">
  <link rel="stylesheet" href="assets/css/site.css">
  <script>
    /* Hide-then-reveal is only safe if the script that reveals actually loads.
       If it hasn't run within 2.5s, drop back to a plain, fully visible page. */
    document.documentElement.classList.add('js');
    setTimeout(function () {
      if (document.documentElement.dataset.enhanced !== '1') {
        document.documentElement.classList.remove('js');
      }
    }, 2500);
  </script>%(arm)s
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
%(overture)s%(masthead)s
<main id="main">
%(body)s
</main>
%(colophon)s
%(shop)s%(extra)s<script src="assets/js/site.js" defer></script>
</body>
</html>
""" % {
        "title": title, "desc": desc, "og": og,
        "arm": OVERTURE_ARM if intro else "",
        "overture": OVERTURE if intro else "",
        "masthead": masthead(current), "body": body, "colophon": colophon(),
        "shop": shop_data(), "extra": extra + "\n" if extra else "",
    }


# ---------------------------------------------------------------- plates

RHYTHM = ["full", "small", "mid", "wide", "right", "mid", "left", "full", "small", "wide"]


PORTRAIT_RHYTHM = ["small", "mid", "small", "left", "small", "right"]


def esc(text):
    """Safe inside both an attribute and a text node."""
    return html.escape(text, quote=True)


def plate(fname, index, series, ratios=None, caps=None, numeral=None, home=None,
          numbered=True):
    """One plate.

    `index` sets the layout rhythm and, normally, the plate number. A study
    passes `numeral` and `home` instead, so a photograph borrowed onto
    another page still shows the number and series it was published under
    and links back to it. A plate has exactly one identity wherever it
    appears.

    `numbered=False` shows the plate with no number at all — not under it,
    not in the viewer — for a project whose photographs are not plates in
    a portfolio. The rhythm still follows `index`.
    """
    ar_frame = ""
    ar_fig = ""
    ar_data = ""
    cls = RHYTHM[index % len(RHYTHM)]

    dims = (ratios or {}).get(fname[:6])
    if dims:
        w, h = dims
        ar_frame = ' style="aspect-ratio: %d / %d"' % (w, h)
        ar_fig = ' style="--ar: %.4f"' % (w / float(h))
        # The order panel turns a long edge into real centimetres, which it
        # can only do if it knows the shape of this particular photograph.
        ar_data = ' data-ar="%.4f"' % (w / float(h))
        if h > w:  # tall plates get the narrow rhythm, never a full-bleed slot
            cls = PORTRAIT_RHYTHM[index % len(PORTRAIT_RHYTHM)]

    numeral = numeral or roman(index + 1)
    title, brief = (caps or {}).get(fname[:6], ("", ""))

    # The page shows a plate by its number alone: no title, no note under
    # it. The caption still lives on as the alt text — the best description
    # of the picture there is — and in the viewer, which reads data-title
    # and data-brief. Plates without a caption fall back to the old wording.
    if title:
        alt = "%s — %s" % (title, brief)
        expand_label = "Expand plate %s, %s" % (numeral, title)
    elif not numbered:
        alt = "Photograph taken on the %s" % series
        expand_label = "Expand photograph, %s" % series
    else:
        alt = "%s photograph, plate %s" % (series, numeral)
        expand_label = "Expand plate %s" % numeral

    # Anchored on the id prefix rather than the number, so a link into a
    # plate survives the series being reordered.
    mark = ('<a class="plate__series" href="%s">%s &rarr;</a>' % (home, series)
            if home else '<span class="plate__series">%s</span>' % series)

    # Only a photograph the shop will actually sell gets an order link in
    # the viewer. A plate published only in a study is not in the
    # catalogue, and offering a print of it would walk the visitor into a
    # refusal at the till.
    sell = ' data-sell="1"' if fname[:6] in SELLABLE else ""

    return """  <figure class="plate plate--%(cls)s reveal" id="plate-%(anchor)s"%(ar_fig)s
    data-title="%(title)s" data-brief="%(brief)s" data-plate="%(plate_no)s"
    data-series="%(series)s" data-full="%(full)s" data-id="%(anchor)s"%(ar_data)s%(sell)s>
    <div class="plate__frame"%(ar_frame)s>
      <img src="%(src)s"%(srcset)s alt="%(alt)s" loading="lazy" decoding="async">
      <a class="plate__expand" href="%(full)s" data-expand aria-label="%(label)s">
        <span class="plate__expand-glyph" aria-hidden="true"></span>
        <span>Expand</span>
      </a>
    </div>
    <figcaption class="plate__caption">
      <span class="plate__rule" aria-hidden="true"></span>
      %(index)s%(mark)s
    </figcaption>
  </figure>""" % {
        "cls": cls, "ar_fig": ar_fig, "ar_frame": ar_frame, "ar_data": ar_data,
        "sell": sell,
        "src": src(fname), "srcset": srcset(fname), "full": src(fname, 2400),
        "alt": esc(alt), "label": esc(expand_label), "numeral": numeral,
        "series": series, "title": esc(title), "brief": esc(brief),
        "plate_no": numeral if numbered else "",
        "mark": mark,
        "anchor": fname[:6],
        "index": ('<p class="plate__index">Plate %s</p>\n      ' % numeral
                  if numbered else ""),
    }


# A grouped index is only worth the space when the series genuinely holds
# several kinds of animal. One group of twenty-two birds beside three
# groups of one is not a classification, it is a list with headings on it —
# so a series like that gets the same strip, ungrouped.
GROUP_MIN = 3
GROUPS_NEEDED = 2


def grouped(files):
    """The plates of a series arranged by animal group, or None for a flat
    index. Returns [(label, [(fname, plate number), ...]), ...] in the fixed
    order set by photos.GROUPS, so two series never disagree about it."""
    buckets = {}
    for i, f in enumerate(files):
        buckets.setdefault(photos.SPECIES.get(f[:6], "other"), []).append((f, i + 1))

    shown = []
    for keys, label in photos.GROUPS:
        if isinstance(keys, str):
            keys = (keys,)
        items = sorted((pair for k in keys for pair in buckets.get(k, [])),
                       key=lambda pair: pair[1])
        if items:
            shown.append((label, items))

    # The threshold is measured on the groups as they would appear, not on
    # the raw keys behind them — what matters is what the visitor sees.
    if len([1 for _label, items in shown if len(items) >= GROUP_MIN]) < GROUPS_NEEDED:
        return None
    return shown


def index_thumb(fname, number, ratios, caps, numbered=True):
    dims = (ratios or {}).get(fname[:6], (3, 2))
    if not numbered:
        # No numeral on the thumbnail and no tooltip; a screen reader is
        # still told where the link goes.
        return ('<a class="pindex__item" href="#plate-%s" style="--ar: %.4f">'
                '<img src="%s" alt="" loading="lazy" decoding="async">'
                '<span class="visually-hidden">Photograph %d</span></a>'
                % (fname[:6], dims[0] / float(dims[1]), thumb(fname), number))
    title = (caps or {}).get(fname[:6], ("", ""))[0]
    numeral = roman(number)
    label = "Plate %s%s" % (numeral, " — " + title if title else "")
    return ('<a class="pindex__item" href="#plate-%s" title="%s" '
            'style="--ar: %.4f">'
            '<img src="%s" alt="" loading="lazy" decoding="async">'
            '<span class="pindex__num">%s</span>'
            '<span class="visually-hidden">%s</span></a>'
            % (fname[:6], esc(label), dims[0] / float(dims[1]),
               thumb(fname), numeral, esc(label)))


def plate_index(files, ratios, caps, numbered=True):
    """The contact sheet above the plates.

    It is navigation and nothing else: every plate keeps its number and its
    place in the single run below, and the grouping exists only here, where
    it helps somebody find a picture rather than telling them what the
    series is about.
    """
    groups = grouped(files)

    if groups is None:
        strip = "".join(index_thumb(f, i + 1, ratios, caps, numbered)
                        for i, f in enumerate(files))
        blocks = '<div class="pindex__strip">%s</div>' % strip
    else:
        blocks = "\n".join(
            '<div class="pindex__group">'
            '<p class="pindex__label label">%s <span>%d</span></p>'
            '<div class="pindex__strip">%s</div></div>'
            % (esc(label), len(items),
               "".join(index_thumb(f, n, ratios, caps, numbered)
                       for f, n in items))
            for label, items in groups)

    return """<nav class="pindex shell reveal" aria-label="Plate index">
%s
</nav>""" % blocks


def gallery_page(slug, title, note, files, ratios=None, nxt=None, caps=None):
    plates = "\n".join(plate(f, i, title, ratios, caps) for i, f in enumerate(files))
    onward = ""
    if nxt:
        label = "Next series" if nxt[0].endswith(tuple(
            s[0] for s in SERIES)) else "Beyond the series"
        onward = """<div class="onward shell">
  <span class="label">%s</span>
  <a href="%s">%s &rarr;</a>
</div>""" % (label, nxt[0], nxt[1])

    # The note no longer shows on the page — the head is the name of the
    # series and nothing else — but it still describes the page to search
    # engines and link previews, below.
    body = """<section class="pagehead shell">
  <p class="label">Series</p>
  <h1 class="pagehead__title">%s</h1>
  <div class="pagehead__rule"><span class="label">%d plates</span><hr class="hairline"></div>
</section>

%s

<section class="plates shell">
%s
</section>

%s""" % (title, len(files), plate_index(files, ratios, caps),
         plates, onward)

    write(slug, page(
        "%s — Maximilien Bozon" % title,
        note, body, slug, files[0] if files else None))


def write(name, html):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(html)


# ---------------------------------------------------------------- content

SERIES = [
    ("shadow.html", "Shadow", photos.SHADOW,
     "Animals held in near-darkness, where a single light decides how much of a body we are allowed to see.",
     photos.SHADOW_AR, captions.SHADOW),
    ("light.html", "Light", photos.LIGHT,
     "The same subjects turned toward the source: form described by illumination rather than concealed by it.",
     photos.LIGHT_AR, captions.LIGHT),
    ("monochrome.html", "Monochrome", photos.MONOCHROME,
     "Colour removed, leaving line, texture and anatomy to carry the picture on their own.",
     None, captions.MONOCHROME),
]


# The three series above are one axis: how the light is handled. Every
# photograph sits at exactly one point on it, which is what keeps the
# navigation legible.
#
# Projects are the second tier, and deliberately a different kind of thing.
# A project can be an edition, a study, a commission — anything with its own
# reason to exist. To add one, append an entry here and nothing else: the
# index page, the home page band and the sitemap all read from this list.
#
#   slug   the page it builds
#   title  what it is called
#   kind   the small label above the title (Study, Limited edition, ...)
#   note   one sentence, used on the index and in the page description
#   cover  the photograph that stands for it
#   plates a list of photographs to build a study page from, drawn from the
#          series — or None, when the project brings its own page builder
#   build  a function writing the page itself, for projects that are not
#          simply a set of plates
#
PROJECTS = [
    ("notice-it.html", "Notice it", "Limited edition",
     "A hand-numbered edition of 100 pages of arthropod photography, made for "
     "anyone curious enough to look at the creatures most people look away from.",
     photos.BOOK[0], None, "build_book"),
    ("dragonflies.html", "Dragonflies", "Study",
     "Odonata: two pairs of wings held open in the dark, and the oldest flying "
     "design still in the air.",
     photos.ODONATA[0], photos.ODONATA, None),
    ("golf-biodiversity.html", photos.GOLF_TITLE, "Commission",
     "Roe deer, a hoopoe and dragonflies a few metres from the tee: one "
     "summer photographing the wildlife of French golf courses.",
     photos.GOLF_COVER, None, "build_golf"),
]


def home_of(fname):
    """Which series publishes this photograph, and as which plate.

    Returns (slug, series title, numeral, ratios, captions) so a study can
    borrow a plate without inventing a second number for it.
    """
    for slug, title, files, _note, ratios, caps in SERIES:
        for i, f in enumerate(files):
            if f[:6] == fname[:6]:
                return slug, title, roman(i + 1), ratios, caps
    return None


def study_page(slug, title, kind, note, files):
    """A project built from plates that already live in a series."""
    plates = []
    own = 0
    for i, fname in enumerate(files):
        found = home_of(fname)
        if found:
            home_slug, series, numeral, ratios, caps = found
            home = "%s#plate-%s" % (home_slug, fname[:6])
        else:
            # Published here and nowhere else. The study is this plate's only
            # home, so it numbers the picture itself instead of borrowing a
            # number — still exactly one identity, just not a series one.
            own += 1
            series, numeral, home = title, roman(own), None
            ratios, caps = photos.STUDY_AR, captions.STUDY
        plates.append(plate(fname, i, series, ratios, caps,
                            numeral=numeral, home=home))

    # Only claim the plates came from the series when all of them did.
    count = ("%d plates, drawn from the series" % len(plates) if not own
             else "%d plates" % len(plates))

    body = """<section class="pagehead shell">
  <p class="label">%s</p>
  <h1 class="pagehead__title">%s</h1>
  <div class="pagehead__rule">
    <span class="label">%s</span><hr class="hairline">
  </div>
</section>

<section class="plates shell">
%s
</section>

<div class="onward shell">
  <span class="label">More work</span>
  <a href="projects.html">All projects &rarr;</a>
</div>""" % (kind, title, count, "\n".join(plates))

    write(slug, page("%s — Maximilien Bozon" % title, note, body,
                     "projects.html", files[0] if files else None))


def build_golf():
    """golf-biodiversity.html — the ffgolf commission.

    A study with a few lines on top: what the project was and where it was
    shown. Every plate is the project's own, so it is numbered here, and
    none carries a title — on the page or in the viewer — because the
    photographs are meant to be shown untitled, and none carries a number
    either. What each one does carry, where a series plate names its
    series, is the course it was taken on.
    The index above them is the same contact sheet the series pages open on.
    """
    slug, title, kind, note = next(p[:4] for p in PROJECTS
                                   if p[6] == "build_golf")
    files, ratios = photos.GOLF, photos.GOLF_AR
    plates = "\n".join(plate(f, i, photos.GOLF_COURSE[f[:6]], ratios,
                             numbered=False)
                       for i, f in enumerate(files))

    body = """<section class="pagehead shell">
  <p class="label">%(kind)s</p>
  <h1 class="pagehead__title">Golf pour la<br>biodiversit&eacute;</h1>
  <div class="pagehead__rule">
    <span class="label">%(count)d plates</span><hr class="hairline">
  </div>
</section>

<section class="band shell">
  <div class="statement reveal">
    <p class="label">The project</p>
    <div class="statement__body">
      <p class="statement__lede">Are golf courses sterile ground, or rich in wildlife?</p>
      <p>What you see of a course is its greens and its fairways. But a course is also rough left to grow, ponds, hedges and copses &mdash; and on the courses carrying the <em>Golf pour la biodiversit&eacute;</em> label, the greenkeepers work to keep them alive.</p>
      <p>I spent the summer of 2026 on six of them &mdash; Deauville Barri&egrave;re, Saint-Julien, Les Yvelines, Gap-Bayard, Saint-Endr&eacute;ol and Sainte-Maxime &mdash; often lying for hours in the long grass, waiting for the right light. Roe deer, pheasants, a hoopoe, dragonflies: a few metres from a tee, at the edge of a fairway, sometimes on the green itself. The animals are everywhere; almost no one sees them.</p>
      <p>Thirty of these photographs were exhibited at the Jardin des Plantes on 10&nbsp;December 2026, for the tenth anniversary of the partnership between the ffgolf and the Mus&eacute;um national d&rsquo;Histoire naturelle. Next comes the Golf National, then a tour of courses across France.</p>
    </div>
  </div>
</section>

%(index)s

<section class="plates shell">
%(plates)s
</section>

<div class="onward shell">
  <span class="label">More work</span>
  <a href="projects.html">All projects &rarr;</a>
</div>""" % {"kind": kind, "count": len(files),
             "index": plate_index(files, ratios, None, numbered=False),
             "plates": plates}

    write(slug, page("%s — Maximilien Bozon" % title, note, body,
                     "projects.html", photos.GOLF_COVER))


def project_cards():
    """The project list, used on both the home page and the index."""
    items = []
    for i, (slug, title, kind, note, cover, _plates, _fn) in enumerate(PROJECTS):
        items.append("""  <a class="series__item reveal" href="%s">
    <span class="series__numeral">%s</span>
    <div>
      <p class="label">%s</p>
      <h3 class="series__title">%s</h3>
      <p class="series__note">%s</p>
    </div>
    <figure class="series__figure">
      <img src="%s" alt="From %s" loading="lazy" decoding="async">
    </figure>
  </a>""" % (slug, roman(i + 1), kind, title, note, src(cover, 1200), title))
    return "\n".join(items)


def build_projects():
    body = """<section class="pagehead shell">
  <p class="label">Beyond the series</p>
  <h1 class="pagehead__title">Projects</h1>
  <div class="pagehead__rule">
    <span class="label">%d projects</span><hr class="hairline">
  </div>
</section>

<section class="band shell" style="padding-top:0">
  <div class="series series--projects">
%s
  </div>
</section>

<div class="onward shell">
  <span class="label">Prints, commissions, enquiries</span>
  <a href="contact.html">Get in touch &rarr;</a>
</div>""" % (len(PROJECTS), project_cards())

    write("projects.html", page(
        "Projects — Maximilien Bozon",
        "Editions, studies and bodies of work by Maximilien Bozon, following a "
        "subject rather than a quality of light.",
        body, "projects.html", PROJECTS[0][4] if PROJECTS else None))


# ---- the homepage film -------------------------------------------------
# The hero is a clip scrubbed by the scroll wheel: docs/assets/film/hero/
# holds one JPEG per frame and the page swaps them as you scroll.

# How many screens of scrolling play the whole clip. Three is unhurried
# without stranding anyone who just wants to reach the work.
FILM_SCREENS = 3

# How unevenly the scroll is spent across the clip. 0 spends it evenly, and
# the opening pull-back then whips past in a fifth of the scroll while the
# settle at the end takes a third of it doing very little. 1 bends the
# mapping hard the other way, which starts the wind at a standstill and so
# strands the opening — the stretch where this clip moves fastest — across
# a quarter of the scroll. 0.55 gives the pull-back a quarter of the scroll
# and the last third of the clip under a quarter, at the cost of the opening
# holding for a ninth of a screen rather than a twentieth — a cost this clip
# barely pays, because it starts moving where the last one held still.
FILM_EASE = 0.55

FILM_DIR = os.path.join(OUT, "assets", "film", "hero")


def film_times():
    """Where each frame sits in the clip, 0 to 1, as film.py recorded it.

    The frames are not evenly spaced — film.py keeps more of them where the
    picture moves — so the page has to be told where each one belongs. If
    the list is missing, the frames are assumed to be evenly spaced, which
    is what they are if they came from somewhere else.
    """
    try:
        with open(os.path.join(FILM_DIR, "frames.json"), encoding="utf-8") as fh:
            times = json.load(fh)["times"]
    except (OSError, ValueError, KeyError):
        frames = sorted(f for f in os.listdir(FILM_DIR) if f.endswith(".jpg")) \
            if os.path.isdir(FILM_DIR) else []
        if len(frames) < 2:
            return ""
        times = [round(i / float(len(frames) - 1), 6) for i in range(len(frames))]

    # Trimmed of the noise in the last decimal place: this goes into the
    # markup of every visit, and three figures is finer than a pixel.
    return json.dumps([round(t, 4) for t in times], separators=(",", ""))


def build_home():
    hero = "12ad2e67eee04925be2658b93826a003~mv2.jpg"
    covers = {
        "Shadow": "daee257aaeb34d86b1129567e57f718b~mv2.jpg",
        "Light": "c1858d4ef6b741ba9b716e1027a61439~mv2.jpg",
        "Monochrome": "99cfbdae96ab4805b8a1b6f457069e85~mv2.jpg",
    }

    items = []
    for i, (slug, title, files, note, _, _caps) in enumerate(SERIES):
        items.append("""  <a class="series__item reveal" href="%s">
    <span class="series__numeral">%s</span>
    <div>
      <h3 class="series__title">%s</h3>
      <p class="series__note">%s</p>
      <span class="series__count">%d plates</span>
    </div>
    <figure class="series__figure">
      <img src="%s" alt="From the %s series" loading="lazy" decoding="async">
    </figure>
  </a>""" % (slug, roman(i + 1), title, note, len(files), src(covers[title], 1200), title))

    body = """<section class="hero hero--film" data-film
         data-film-path="assets/film/hero/" data-film-times='%(times)s'
         data-film-screens="%(screens)d" data-film-ease="%(ease)s">
  <div class="hero__stage">
    <div class="hero__bg">
      <img src="%(hero)s" alt="" aria-hidden="true" fetchpriority="high">
      <canvas class="hero__film" data-film-canvas aria-hidden="true"></canvas>
    </div>
    <div class="hero__inner">
      <h1 class="hero__name"><span>Maximilien</span><span>Bozon</span></h1>
      <div class="hero__meta">
        <p class="label">Wildlife photography &middot; Paris &amp; London</p>
        <p class="hero__line">Animals emerging from darkness, where light reveals form, structure and fragility.</p>
      </div>
    </div>
    <p class="hero__cue">Scroll</p>
  </div>
</section>

<section class="band shell">
  <div class="statement reveal">
    <p class="label">Statement</p>
    <div class="statement__body">
      <p class="statement__lede">Maximilien Bozon is a photographer and veterinarian based between Paris and London.</p>
      <p>Influenced by his scientific background, he approaches animal bodies both as living beings and as anatomical forms.</p>
      <p>Through minimal compositions and controlled light, his images oscillate between observation and abstraction. By isolating his subjects in shadow, he invites the viewer to reconsider the way we perceive animals &mdash; not only as species, but as physical presences.</p>
    </div>
  </div>
</section>

<section class="band shell" style="padding-top:0">
  <div class="pagehead__rule pagehead__rule--section reveal" style="margin-bottom:1rem">
    <span class="label">The work</span><hr class="hairline">
  </div>
  <div class="series">
%(items)s
  </div>
</section>

<section class="band shell" id="projects">
  <div class="pagehead__rule pagehead__rule--section reveal" style="margin-bottom:1rem">
    <span class="label">The projects</span><hr class="hairline">
  </div>
  <div class="series series--projects">
%(projects)s
  </div>
</section>

<div class="onward shell">
  <span class="label">Prints, commissions, enquiries</span>
  <a href="contact.html">Get in touch &rarr;</a>
</div>""" % {"hero": src(hero, 2400), "items": "\n".join(items),
             "projects": project_cards(),
             "times": film_times(), "screens": FILM_SCREENS,
             "ease": FILM_EASE}

    write("index.html", page(
        "Maximilien Bozon — Wildlife photography",
        "Wildlife photography by Maximilien Bozon, photographer and veterinarian based between Paris and London. Animals emerging from darkness.",
        body, "index.html", hero, intro=True))


def build_book():
    grid = "\n".join(
        '    <img src="%s" alt="A page from Notice it" loading="lazy" decoding="async">'
        % src(f, 1200) for f in photos.BOOK[1:])

    inclusions = [
        "100 pages of arthropod photography",
        "The matching &lsquo;Notice it&rsquo; clamshell box",
        "Fine art paper throughout",
        "A turning-page glove",
        "A magnifying glass, for the most subtle details",
        "A certificate of authenticity",
        "A hand-made signature with the number of the book",
        "Delivery worldwide",
    ]
    spec = "\n".join(
        "    <li><span>%02d</span>%s</li>" % (i + 1, t)
        for i, t in enumerate(inclusions))

    body = """<section class="pagehead shell">
  <p class="label">Limited edition</p>
  <div class="litany reveal">
    <p>Notice a world many see but very few perceive.</p>
    <p>Notice those dancing shapes and colours.</p>
    <p>Notice the grace that goes unnoticed.</p>
    <p>Notice this unexpected beauty.</p>
    <p>Notice what&rsquo;s hidden.</p>
    <p>Notice it.</p>
  </div>
</section>

<section class="shell">
  <figure class="plate plate--full reveal" style="margin:0 0 clamp(3rem,8vh,6rem)">
    <div class="plate__frame">
      <img src="%(cover)s" alt="The book Notice it" loading="lazy" decoding="async">
    </div>
  </figure>
</section>

<section class="band shell" style="padding-top:0">
  <div class="split reveal">
    <div>
      <h2 class="statement__lede">A new perspective on beauty</h2>
      <p>This book is for those with the curiosity to uncover a hidden world of beauty that most people miss.</p>
      <p>Arthropods often make people uncomfortable, but if you take the time to really look, there is so much to appreciate: colours, shapes and details that are impossible to notice with the naked eye.</p>
      <p>My goal is simple &mdash; to help you discover a side of these creatures you have never seen before. It is an invitation to step into a world that is unfamiliar, but full of wonder and subtle beauty.</p>
    </div>
    <div>
      <p class="label">What arrives</p>
      <ul class="spec">
%(spec)s
      </ul>
    </div>
  </div>

  <div class="bookgrid reveal">
%(grid)s
  </div>
</section>

<div class="onward shell">
  <span class="label">Editions are numbered and signed by hand</span>
  <a href="contact.html">Reach out to get one &rarr;</a>
</div>""" % {"cover": src(photos.BOOK[0], 2400), "spec": spec, "grid": grid}

    write("notice-it.html", page(
        "Notice it — a limited edition by Maximilien Bozon",
        "A hand-numbered limited edition of 100 pages of arthropod photography, with clamshell box, fine art paper and certificate of authenticity.",
        body, "projects.html", photos.BOOK[0]))


def build_about():
    body = """<section class="pagehead shell">
  <p class="label">About</p>
  <h1 class="pagehead__title">Maximilien<br>Bozon</h1>
</section>

<section class="band shell" style="padding-top:clamp(2rem,5vh,3rem)">
  <div class="about reveal">
    <figure class="about__portrait" style="margin:0">
      <img src="%(portrait)s" alt="Maximilien Bozon" loading="lazy" decoding="async">
    </figure>
    <div class="statement__body">
      <p class="statement__lede">A photographer and veterinarian based between Paris and London.</p>
      <p>His work explores the presence of animals emerging from darkness, where light reveals form, structure and fragility.</p>
      <p>Influenced by his scientific background, he approaches animal bodies both as living beings and as anatomical forms.</p>
      <p>Through minimal compositions and controlled light, his images oscillate between observation and abstraction.</p>
      <p>By isolating his subjects in shadow, he invites the viewer to reconsider the way we perceive animals &mdash; not only as species, but as physical presences.</p>
      <p style="margin-top:2rem"><a class="btn" href="contact.html">Get in touch</a></p>
    </div>
  </div>
</section>

<div class="onward shell">
  <span class="label">Start with</span>
  <a href="shadow.html">Shadow &rarr;</a>
</div>""" % {"portrait": src(photos.PORTRAIT, 1200)}

    write("about.html", page(
        "About — Maximilien Bozon",
        "Maximilien Bozon is a photographer and veterinarian based between Paris and London, working with animals emerging from darkness.",
        body, "about.html", photos.PORTRAIT))


def build_contact():
    body = """<section class="pagehead shell">
  <p class="label">Contact</p>
  <h1 class="pagehead__title">Get in<br><em>touch</em></h1>
  <p class="pagehead__note">Prints, the Notice it edition, exhibitions and commissions. Write directly, or leave a message below.</p>
</section>

<section class="band shell" style="padding-top:clamp(1rem,3vh,2rem)">
  <div class="split reveal">
    <div>
      <p class="label">By email</p>
      <p><a class="contact__mail" href="mailto:%(email)s">%(email)s</a></p>
      <p style="color:var(--ash);margin-top:2rem">Based between Paris and London. Replies usually within a few days.</p>
    </div>
    <div>
      <p class="label">Or leave a message</p>
      <!-- With action="" left empty this form opens the visitor's mail app,
           prefilled. To collect submissions instead, make a free endpoint at
           formspree.io (or formsubmit.co) and paste it into action="". -->
      <form action="" method="POST" data-mailto="%(email)s" style="margin-top:1.5rem">
        <div class="field">
          <label for="name">Name</label>
          <input id="name" name="name" type="text" autocomplete="name" required>
        </div>
        <div class="field">
          <label for="email">Email</label>
          <input id="email" name="email" type="email" autocomplete="email" required>
        </div>
        <div class="field">
          <label for="message">Message</label>
          <textarea id="message" name="message" rows="5" required></textarea>
        </div>
        <button class="btn" type="submit">Send message</button>
      </form>
    </div>
  </div>
</section>""" % {"email": EMAIL}

    write("contact.html", page(
        "Contact — Maximilien Bozon",
        "Contact Maximilien Bozon about prints, the Notice it edition, exhibitions and commissions.",
        body, "contact.html"))


# ------------------------------------------------------------------ shop
#
# The shop is a room, not a drawer. It was a panel that slid out of the
# lightbox once you had found the expand control and then the order button
# inside it — three guesses deep, which is no way to sell anything. So it
# is a page with a name in the masthead: pick a photograph off the contact
# sheet, watch it go up on a wall in whichever finish you are considering,
# and read the price of that exact thing.
#
# What the page is given is a catalogue and a price list, both as JSON, and
# nothing else. It holds no prices and no markup for the finishes — site.js
# draws those from shop.py, so a change to a number or a mat width there
# reaches this page without a template being touched.

SELLABLE = set(shop.catalogue())


def shop_catalogue():
    """Every photograph on offer, in series order, as the page needs it.

    The proportions travel with it: the simulation cannot draw a print to
    scale without knowing whether the picture is tall or wide, and reading
    that here means the page is never waiting on an image to load before
    it can show a size."""
    cat = shop.catalogue()
    order = {"Shadow": 0, "Light": 1, "Monochrome": 2, photos.GOLF_TITLE: 3}
    items = []
    for pid, rec in sorted(cat.items(),
                           key=lambda kv: (order.get(kv[1]["series"], 9),
                                           kv[1]["plate"])):
        items.append({
            "id": pid,
            "file": rec["file"],
            # the contact-sheet copy, which step II hangs first while the
            # full photograph loads — the visitor has just seen it, so it
            # is already in the cache
            "thumb": thumb(rec["file"]),
            "title": rec["title"],
            "brief": rec["brief"],
            "series": rec["series"],
            # empty for a photograph shown without a number, which the
            # page then names by its series alone
            "plate": roman(rec["plate"]) if rec["numbered"] else "",
            "ar": round(rec["ar"], 4),
            # this photograph's own prices, from its own area — the page
            # reads them as prices[combo][format], see shop.price_table()
            "prices": shop.price_table(rec["ar"]),
        })
    return items


def shop_catalogue_data(items):
    payload = json.dumps(items, separators=(",", ":"), ensure_ascii=False)
    payload = payload.replace("</", "<\\/")
    return ('<script type="application/json" id="shop-catalogue">%s</script>'
            % payload)


def shop_picker(items):
    """Step I: the contact sheet the photograph is chosen from.

    Each item is a real link to the plate where it is published, so with no
    JavaScript at all a visitor who clicks one is taken to the photograph
    rather than to nothing. site.js intercepts the click and moves on to
    step II with that photograph instead."""
    home = {}
    for slug, title, files, _note, _ratios, _caps in SERIES:
        for f in files:
            home.setdefault(f[:6], "%s#plate-%s" % (slug, f[:6]))
    # The golf project sells like a series but is published as a project,
    # so its photographs link back to the project page.
    golf_page = next(p[0] for p in PROJECTS if p[6] == "build_golf")
    for f in photos.GOLF:
        home.setdefault(f[:6], "%s#plate-%s" % (golf_page, f[:6]))

    # One shelf per series, then the golf project.
    shelves = [s[1] for s in SERIES] + [photos.GOLF_TITLE]

    groups = []
    for title in shelves:
        tiles = []
        for it in items:
            if it["series"] != title:
                continue
            # a photograph shown without a number gets none here either
            num = ('<span class="shoppick__num" aria-hidden="true">%s</span>'
                   % it["plate"] if it["plate"] else "")
            tiles.append(
                '<a class="shoppick__item" href="%s" data-photo="%s" '
                'style="--ar: %.4f">'
                '<img src="%s" alt="" loading="lazy" decoding="async">'
                '%s<span class="shoppick__cap">%s</span></a>'
                % (home.get(it["id"], "#"), it["id"], it["ar"],
                   thumb(it["file"]), num, esc(it["title"])))
        if tiles:
            groups.append(
                '<div class="shoppick__group" data-series="%s">'
                '<p class="pindex__label label">%s <span>%d</span></p>'
                '<div class="shoppick__strip">%s</div></div>'
                % (esc(title), esc(title), len(tiles), "".join(tiles)))

    tabs = "".join(
        '<button class="shopfilter__tab" type="button" data-series="%s"%s>%s</button>'
        % (esc(name), ' aria-pressed="true"' if name == "all" else
           ' aria-pressed="false"', esc(label))
        for name, label in ([("all", "All")] +
                            [(s, s) for s in shelves]))

    return """<div class="shopfilter" data-filter role="group" aria-label="Filter by series">
%s
</div>
<div class="shoppick" data-pick>
%s
</div>""" % (tabs, "\n".join(groups))


def build_shop():
    """prints.html — the shop.

    One page that never sends the visitor anywhere else. It opens on a
    contact sheet of every photograph for sale. Choosing one lifts it off
    the sheet and carries it, in one movement, onto a wall where it hangs
    large; the ways it can be made come in beside it. Each choice there is
    acted out on the wall — the frame is assembled round the print, the
    caisse rises out of the wall, the acrylic settles on the face — in a
    three-dimensional scene drawn by site.js and shop3d.js.

    All of that is built in the browser, so the page itself carries only
    the contact sheet and an empty place for the rest. Without JavaScript
    the sheet still works: every photograph is a link to its plate.

    The address holds the choice (?photo=), so the lightbox can open the
    shop on a photograph, and the back button lays it back on the sheet.

    Built only when there is something to sell. shop.OPEN off, or no price
    entered, and this page does not exist and nothing links to it.
    """
    items = shop_catalogue()

    body = """<section class="pagehead shell">
  <p class="label">Prints</p>
  <h1 class="pagehead__title pagehead__title--line">On your <em>wall</em></h1>
  <ol class="steps" aria-label="How it works">
    <li><span class="steps__num">I</span>Pick a photograph</li>
    <li><span class="steps__num">II</span>Dress it</li>
    <li><span class="steps__num">III</span>Size it</li>
    <li><span class="steps__num">IV</span>Hang it</li>
  </ol>
</section>

<section class="shop shell" data-shop aria-label="Prints">
  <div class="shop__pick" data-pick-view>
    <div class="pagehead__rule pagehead__rule--section">
      <span class="label">Choose a photograph</span>
      <hr class="hairline">
      <span class="label shop__count">%(count)d</span>
    </div>
    <noscript>
      <p class="shop__noscript">The shop previews and prices a print in the
      browser, which needs JavaScript. Tell me which photograph, which size
      and which finish through the <a href="contact.html">contact page</a>
      and I will quote it by hand.</p>
    </noscript>
%(picker)s
  </div>
  <div class="shop__make" data-make hidden></div>
</section>

<div class="onward shell">
  <span class="label">Commissions, exhibitions, anything else</span>
  <a href="contact.html">Get in touch &rarr;</a>
</div>""" % {
        "count": len(items),
        "picker": shop_picker(items),
    }

    write("prints.html", page(
        "Prints — Maximilien Bozon",
        "Photographic prints by Maximilien Bozon on fine art paper or "
        "acrylic, framed, in a caisse americaine or unframed, printed to "
        "order in Paris.",
        body, "prints.html",
        extra=shop_catalogue_data(items)))


def build_order_complete():
    """Where Stripe returns a buyer after a successful payment.

    It deliberately promises nothing the shop cannot keep: Stripe has
    already sent the receipt, so this page confirms the order exists and
    says when the parcel moves. The order reference is filled in by script
    from the session id Stripe puts in the address.
    """
    body = """<section class="pagehead shell" style="min-height:60svh">
  <p class="label">Order received</p>
  <h1 class="pagehead__title">Thank<br><em>you</em></h1>
  <p class="pagehead__note">Your print is in the queue. %(lead)s</p>
  <p class="order-done__ref" data-order-ref hidden>Reference <span></span></p>
  <p class="order-done__note">A receipt is on its way to the address you paid with.
  If anything about the order needs changing, reply to it or write to
  <a href="mailto:%(email)s">%(email)s</a>.</p>
  <p><a class="btn" href="index.html">Back to the work</a></p>
</section>""" % {"lead": esc(shop.LEAD_TIME), "email": esc(shop.ENQUIRY_EMAIL)}
    write("order-complete.html",
          page("Order received — Maximilien Bozon",
               "Your print order has been received.", body, "order-complete.html"))


def build_404():
    body = """<section class="pagehead shell" style="min-height:60svh">
  <p class="label">404</p>
  <h1 class="pagehead__title">Nothing<br><em>here</em></h1>
  <p class="pagehead__note">That page has gone dark. The work is still where you left it.</p>
  <p><a class="btn" href="index.html">Back to the beginning</a></p>
</section>"""
    write("404.html", page("Not found — Maximilien Bozon",
                           "This page could not be found.", body, "404.html"))


def build_extras():
    pages = (["", "shadow.html", "light.html", "monochrome.html",
              "projects.html"]
             + [p[0] for p in PROJECTS]
             + (["prints.html"] if SELLING else [])
             + ["about.html", "contact.html"])
    urls = "\n".join(
        "  <url><loc>%s/%s</loc></url>" % (SITE_URL, p) for p in pages)
    write("sitemap.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          "%s\n</urlset>\n" % urls)
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE_URL)

    # GitHub Pages reads the custom domain from this file. It lives in the
    # published folder, so writing it here means a rebuild can never drop
    # the domain and knock the site offline.
    write("CNAME", SITE_URL.split("//", 1)[1].rstrip("/") + "\n")

    # Tells GitHub Pages to publish these files exactly as they are instead
    # of running them through Jekyll. This site is written by hand, so Jekyll
    # has nothing to do here except invent surprises.
    write(".nojekyll", "")


def prepare_images():
    """Make the web copies in docs/images from the masters in ./images.

    Two things happen to every photograph: it is scaled so its longest side
    is MAX_EDGE, and a copyright field is written into its metadata.

    This does not stop anyone saving a picture — a browser cannot draw an
    image it has not been given, so the bytes are always on the visitor's
    machine. What it does is decide how good a copy that is. A screen-sized
    file is worth far less than a print-sized one, and it costs the page
    nothing, because the layout never displays more than this anyway.
    """
    dest = os.path.join(OUT, "images")
    os.makedirs(dest, exist_ok=True)

    if not os.path.isdir(MASTERS):
        print("  images: no ./images folder — leaving docs/images as it is")
        return

    if shutil.which("sips") is None:
        # sips ships with macOS. Elsewhere, publish the masters untouched
        # rather than silently serving nothing.
        print("  images: sips not found — copying masters at full size")
        for fname in _photographs(MASTERS):
            shutil.copy2(os.path.join(MASTERS, fname), os.path.join(dest, fname))
        return

    # A rebuild is forced when MAX_EDGE changes, otherwise the existing
    # copies would look current while being the wrong size.
    stamp = os.path.join(dest, ".max-edge")
    previous = None
    if os.path.exists(stamp):
        with open(stamp, encoding="utf-8") as fh:
            previous = fh.read().strip()
    forced = previous != str(MAX_EDGE)

    made = current = failed = 0
    for fname in _photographs(MASTERS):
        master = os.path.join(MASTERS, fname)
        target = os.path.join(dest, fname)

        if (not forced and os.path.exists(target)
                and os.path.getmtime(target) >= os.path.getmtime(master)):
            current += 1
            continue

        try:
            _run(["sips", "-Z", str(MAX_EDGE), master, "--out", target])
            _run(["sips", "-s", "copyright", COPYRIGHT, target])
            made += 1
        except subprocess.CalledProcessError:
            print("  images: FAILED %s" % fname)
            failed += 1

    with open(stamp, "w", encoding="utf-8") as fh:
        fh.write(str(MAX_EDGE) + "\n")

    print("  images: %d rebuilt, %d already current, capped at %dpx%s"
          % (made, current, MAX_EDGE, ", %d FAILED" % failed if failed else ""))

    _prepare_thumbs(dest)
    _prepare_share(dest)


def _prepare_share(dest):
    """The sRGB copies for link previews and Stripe, in docs/images/share."""
    out = os.path.join(dest, "share")
    os.makedirs(out, exist_ok=True)

    # the whole recipe, so changing any part of it remakes every copy
    recipe = "%d %s" % (SHARE_EDGE, SHARE_QUALITY)
    stamp = os.path.join(out, ".share-edge")
    previous = None
    if os.path.exists(stamp):
        with open(stamp, encoding="utf-8") as fh:
            previous = fh.read().strip()
    forced = previous != recipe

    made = current = 0
    for fname in _photographs(dest):
        source = os.path.join(dest, fname)
        target = os.path.join(out, fname)
        if (not forced and os.path.exists(target)
                and os.path.getmtime(target) >= os.path.getmtime(source)):
            current += 1
            continue
        # -m converts the colours from the file's own profile, not just the
        # label: the numbers are rewritten so the picture looks the same.
        # One pass: writing the copyright in a second call compresses the
        # JPEG again, a little lower, and dulls fine colour (measured: 1% of
        # saturation on a detailed photograph).
        _run(["sips", "-Z", str(SHARE_EDGE), "-m", SRGB_PROFILE,
              "-s", "formatOptions", SHARE_QUALITY, "-s", "copyright", COPYRIGHT,
              source, "--out", target])
        made += 1

    with open(stamp, "w", encoding="utf-8") as fh:
        fh.write(recipe + "\n")

    print("  share: %d rebuilt, %d already current, %dpx sRGB"
          % (made, current, SHARE_EDGE))


def _prepare_thumbs(dest):
    """The small copies behind the plate index, in docs/images/thumbs."""
    out = os.path.join(dest, "thumbs")
    os.makedirs(out, exist_ok=True)

    stamp = os.path.join(out, ".thumb-edge")
    previous = None
    if os.path.exists(stamp):
        with open(stamp, encoding="utf-8") as fh:
            previous = fh.read().strip()
    forced = previous != str(THUMB_EDGE)

    made = current = 0
    for fname in _photographs(dest):
        source = os.path.join(dest, fname)
        target = os.path.join(out, fname)
        if (not forced and os.path.exists(target)
                and os.path.getmtime(target) >= os.path.getmtime(source)):
            current += 1
            continue
        _run(["sips", "-Z", str(THUMB_EDGE), source, "--out", target])
        _run(["sips", "-s", "copyright", COPYRIGHT, target])
        made += 1

    with open(stamp, "w", encoding="utf-8") as fh:
        fh.write(str(THUMB_EDGE) + "\n")

    print("  thumbs: %d rebuilt, %d already current, %dpx"
          % (made, current, THUMB_EDGE))


def _photographs(folder):
    return sorted(f for f in os.listdir(folder)
                  if not f.startswith(".")
                  and f.lower().endswith((".jpg", ".jpeg")))


def _run(cmd):
    subprocess.run(cmd, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    os.makedirs(OUT, exist_ok=True)
    prepare_images()
    build_home()
    for i, (slug, title, files, note, ratios, caps) in enumerate(SERIES):
        nxt = None
        if i + 1 < len(SERIES):
            nxt = (SERIES[i + 1][0], SERIES[i + 1][1])
        else:
            nxt = ("projects.html", "Projects")
        gallery_page(slug, title, note, files, ratios, nxt, caps)

    build_projects()
    for slug, title, kind, note, _cover, plates, fn in PROJECTS:
        if plates:
            study_page(slug, title, kind, note, plates)
        else:
            globals()[fn]()
    build_about()
    build_contact()
    if SELLING:
        build_shop()
    build_order_complete()
    build_404()
    build_extras()
    print("Built %d pages into %s (image source: %s)"
          % (len(os.listdir(OUT)), OUT, SOURCE))


if __name__ == "__main__":
    main()

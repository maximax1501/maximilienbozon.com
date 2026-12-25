/* Maximilien Bozon — behaviour.
   Seven jobs: move the light, run the entrance, reveal on scroll, wind the
   hero film by the scroll wheel, light the plates, open a plate full
   screen, and run the shop — which means hanging the chosen photograph on
   a wall, to scale, in whichever finish is being considered.
   Everything degrades to a fully readable page without it. */

(function () {
  "use strict";

  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia("(pointer: fine)").matches;
  var root = document.documentElement;

  /* --- the lamp ------------------------------------------------------- */
  /* the position lives on <html> so the overture can borrow the same light */
  if (fine && !reduced) {
    var lamp = document.createElement("div");
    lamp.className = "lamp";
    document.body.appendChild(lamp);

    var tx = window.innerWidth / 2, ty = window.innerHeight * 0.38;
    var cx = tx, cy = ty, queued = false;

    window.addEventListener("pointermove", function (e) {
      tx = e.clientX; ty = e.clientY;
      if (!queued) { queued = true; requestAnimationFrame(step); }
    }, { passive: true });

    function step() {
      queued = false;
      cx += (tx - cx) * 0.12;
      cy += (ty - cy) * 0.12;
      root.style.setProperty("--mx", cx + "px");
      root.style.setProperty("--my", cy + "px");
      if (Math.abs(tx - cx) > 0.5 || Math.abs(ty - cy) > 0.5) {
        queued = true; requestAnimationFrame(step);
      }
    }
    step();
  }

  /* --- the overture --------------------------------------------------- */
  /* Armed in <head> so it never flashes. It lifts on its own after the name
     has settled, or the moment the visitor does anything at all. */
  var overture = document.querySelector("[data-overture]");
  if (overture && root.classList.contains("overture-armed")) {
    var lifted = false;
    var hold = window.setTimeout(lift, reduced ? 2400 : 3200);
    var enter = overture.querySelector("[data-enter]");

    if (enter) { try { enter.focus({ preventScroll: true }); } catch (e) { enter.focus(); } }

    overture.addEventListener("click", lift);
    window.addEventListener("keydown", onKey);
    window.addEventListener("wheel", lift, { passive: true });
    window.addEventListener("touchstart", lift, { passive: true });

    function onKey(e) {
      if (e.key === "Tab") return;         // let focus move without leaving
      lift();
    }

    function lift() {
      if (lifted) return;
      lifted = true;
      window.clearTimeout(hold);
      try { sessionStorage.setItem("mb-overture", "seen"); } catch (e) {}

      window.removeEventListener("keydown", onKey);
      window.removeEventListener("wheel", lift);
      window.removeEventListener("touchstart", lift);

      if (enter && document.activeElement === enter) { enter.blur(); }
      overture.classList.add("is-lifting");

      window.setTimeout(function () {
        root.classList.remove("overture-armed");
        if (overture.parentNode) { overture.parentNode.removeChild(overture); }
      }, reduced ? 320 : 1150);
    }
  }

  /* mark the page as enhanced so the failsafe in <head> stands down */
  document.documentElement.dataset.enhanced = "1";

  /* --- reveal on scroll ----------------------------------------------- */
  var revealables = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var revealer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-in");
        revealer.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });

    revealables.forEach(function (el) { revealer.observe(el); });
  } else {
    revealables.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* --- light the plates as they reach the middle of the frame --------- */
  var plates = document.querySelectorAll(".plate");
  if (plates.length && "IntersectionObserver" in window && !reduced) {
    var lighter = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        entry.target.classList.toggle("is-lit", entry.isIntersecting);
      });
    }, { rootMargin: "-18% 0px -18% 0px", threshold: 0 });

    plates.forEach(function (p) { lighter.observe(p); });
  } else {
    plates.forEach(function (p) { p.classList.add("is-lit"); });
  }

  /* --- the hero film: the scroll wheel is the transport ---------------- */
  /* The clip was cut into numbered stills by film.py. The section is made
     tall, its stage is pinned to the window, and how far the page has
     scrolled through the section decides which still is on the canvas. The
     effect is a film you wind by hand, forwards and backwards.

     Three things keep it honest. It only starts on a wide screen with
     motion allowed, because on a phone a landscape frame cropped to a
     portrait window is a sliver and eight megabytes is somebody's data
     plan. It never blocks: the still photograph underneath is the page
     until the first frame is decoded, and stays the page if the frames
     never arrive. And it draws on an animation frame, never straight from
     the scroll event, so a fast wheel cannot queue up work it has to
     finish. */
  var film = document.querySelector("[data-film]");
  var canvas = film && film.querySelector("[data-film-canvas]");

  /* Pixels, not rem: this is about how much window there is to fill, and
     the root font size on this site moves with the viewport. The aspect
     test keeps a landscape clip out of a portrait window, where cover
     would crop it to a sliver. */
  var wide = window.matchMedia("(min-width: 800px) and (min-aspect-ratio: 9/10)");

  if (film && canvas && canvas.getContext && !reduced) {
    /* Where each frame belongs in the clip, 0 to 1. They are not evenly
       spaced: film.py keeps every frame through the stretch where the
       camera pulls back and only a few through the still end, so the
       download buys smoothness where there is something to be smooth
       about. The timing of the piece is carried here rather than by the
       spacing of the files. */
    var times = [];
    try { times = JSON.parse(film.getAttribute("data-film-times") || "[]"); }
    catch (e) { times = []; }

    var count = times.length;
    var path = film.getAttribute("data-film-path") || "";
    var screens = parseInt(film.getAttribute("data-film-screens"), 10) || 3;
    var ease = parseFloat(film.getAttribute("data-film-ease"));
    if (!(ease >= 0 && ease <= 1)) { ease = 0; }

    // The name holds the opening screen and has cleared by this much of
    // the scroll, well before the camera starts to pull back.
    var FADE = 0.16;

    var ctx = canvas.getContext("2d", { alpha: false });
    var shots = new Array(count);       // the Image objects, once decoded
    var ready = 0;                      // how many have arrived, from the top
    var shown = -1;                     // which one is on the canvas now
    var started = false;
    var pending = false;
    var box = { w: 0, h: 0 };

    if (count > 0) {
      if (wide.matches) {
        load();
      } else if (wide.addEventListener) {
        // a window dragged wider, or a phone turned on its side
        wide.addEventListener("change", function once(e) {
          if (!e.matches) return;
          wide.removeEventListener("change", once);
          load();
        });
      }
    }

    /* Frames are asked for in order and the run of them that has arrived
       from the first is what we are allowed to draw, so the film is never
       missing a middle. Six at a time keeps the connection busy without
       starving the photographs further down the page. */
    function load() {
      var next = 0, open = 0;

      function pump() {
        while (open < 6 && next < count) { fetch(next++); }
      }

      function fetch(i) {
        open++;
        var img = new Image();
        img.decoding = "async";
        img.onload = function () { shots[i] = img; done(); };
        img.onerror = function () { done(); };   // a hole stops the run, not the page
        img.src = path + pad(i + 1) + ".jpg";
      }

      function done() {
        open--;
        while (ready < count && shots[ready]) { ready++; }
        if (ready > 0 && !started) { begin(); }
        draw();
        pump();
      }

      pump();
    }

    function pad(n) { return n < 100 ? ("00" + n).slice(-3) : String(n); }

    /* Nothing visible changes until there is a frame to show, so a failed
       or slow download leaves the still photograph in place. */
    function begin() {
      started = true;
      film.style.setProperty("--film-screens", screens);
      film.classList.add("is-film");
      size();
      window.addEventListener("scroll", request, { passive: true });
      window.addEventListener("resize", onResize, { passive: true });
    }

    /* The canvas is given real device pixels rather than CSS ones, or the
       frames would be drawn soft on the screens most likely to see them. */
    function size() {
      var rect = canvas.getBoundingClientRect();
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      box.w = Math.round(rect.width * dpr);
      box.h = Math.round(rect.height * dpr);
      if (canvas.width !== box.w || canvas.height !== box.h) {
        canvas.width = box.w;
        canvas.height = box.h;
        shown = -1;                    // resizing clears it: draw again

        /* Giving a canvas a size throws away everything the context was
           told, this included — so it is set here, after, and never once
           at the start. The frames are drawn larger than they were cut,
           and this is how the browser fills in between their pixels: the
           default is the cheapest filter it has. */
        ctx.imageSmoothingEnabled = true;
        ctx.imageSmoothingQuality = "high";
      }
    }

    function onResize() { size(); request(); }

    function request() {
      if (pending) return;
      pending = true;
      window.requestAnimationFrame(function () { pending = false; draw(); });
    }

    /* 0 while the film waits at the top of the window, 1 once the section
       has been scrolled all the way through. */
    function progress() {
      var top = film.getBoundingClientRect().top;
      var run = film.offsetHeight - window.innerHeight;
      if (run <= 0) return 0;
      return Math.min(1, Math.max(0, -top / run));
    }

    /* Scroll in, position in the clip out. A straight one-to-one spends as
       much scrolling on the still end of this clip as on the pull-back,
       which reads as a rush followed by a long nothing. Bending it towards
       p^2.2 spends more scroll where the picture is moving and less where
       it has settled. The bend is blended with the straight mapping rather
       than used on its own, because on its own it starts at a standstill,
       and this clip opens on its fastest motion, which would then crawl
       through the quarter of the scroll that has most to show. */
    function wind(p) {
      if (!ease) return p;
      return (1 - ease) * p + ease * Math.pow(p, 2.2);
    }

    /* The frame standing closest to this point in the clip. Binary search,
       because a thrown scroll can land anywhere and walking from where we
       were would make a long jump cost more than a short one. */
    function at(p) {
      var lo = 0, hi = count - 1;
      while (lo < hi) {
        var mid = (lo + hi) >> 1;
        if (times[mid] < p) { lo = mid + 1; } else { hi = mid; }
      }
      if (lo > 0 && p - times[lo - 1] < times[lo] - p) { lo -= 1; }
      return lo;
    }

    function draw() {
      if (!started) return;
      var p = progress();

      film.style.setProperty(
        "--film-fade", (1 - Math.min(1, p / FADE)).toFixed(3));

      // The wanted frame, held back to the last one that has arrived.
      var want = at(wind(p));
      if (want > ready - 1) { want = ready - 1; }
      if (want < 0 || want === shown) return;

      var img = shots[want];
      if (!img) return;
      shown = want;

      // cover: fill the window and lose the overflow, as the still does
      var scale = Math.max(box.w / img.naturalWidth, box.h / img.naturalHeight);
      var w = img.naturalWidth * scale, h = img.naturalHeight * scale;
      ctx.drawImage(img, (box.w - w) / 2, (box.h - h) / 2, w, h);
    }
  }

  /* --- hold layout steady: set the real ratio once each image loads ---- */
  Array.prototype.forEach.call(
    document.querySelectorAll(".plate__frame img"),
    function (img) {
      var frame = img.parentNode;
      var figure = frame.parentNode;
      function fix() {
        var w = img.naturalWidth, h = img.naturalHeight;
        if (!w || !h) return;
        frame.style.aspectRatio = w + " / " + h;
        figure.style.setProperty("--ar", (w / h).toFixed(4));
      }
      if (img.complete) { fix(); } else { img.addEventListener("load", fix, { once: true }); }
    }
  );

  /* --- a plate that failed to arrive gets one more chance -------------- */
  /* A dropped connection leaves the frame empty and the alt text bare.
     Ask again once, past the cache, rather than leave a hole on the wall. */
  Array.prototype.forEach.call(
    document.querySelectorAll(".plate__frame img"),
    function (img) {
      var retried = false;
      img.addEventListener("error", function () {
        if (retried) return;
        retried = true;
        var base = img.src.split("#")[0];
        window.setTimeout(function () {
          img.src = base + (base.indexOf("?") < 0 ? "?" : "&") + "retry=1";
        }, 600);
      });
    }
  );

  /* --- arriving on a link straight to a plate ------------------------- */
  /* Every plate is published with a measured ratio, but the block above
     replaces it with the image's real one as each photograph arrives, so
     the column keeps changing height for a second or two after load. A
     link to plate XXX would land wherever the page happened to be at that
     instant. So the scroll is re-asserted every frame until the target
     stops moving — or until the visitor takes over, which always wins.

     This is for links from elsewhere: the study pages point back here, and
     so does anyone who saved the address of a plate. The index at the top
     of the page no longer scrolls at all — it opens the picture. */
  if (document.querySelector(".plates")) {
    var frame = 0, release = null;

    function stop() {
      if (frame) { window.cancelAnimationFrame(frame); frame = 0; }
      if (release) { release(); release = null; }
    }

    function hold(target) {
      stop();

      // Smooth scrolling is right for a reading page and wrong for this:
      // the animation would restart from a new place on every reflow.
      var was = root.style.scrollBehavior;
      root.style.scrollBehavior = "auto";

      var deadline = Date.now() + 1800;
      var previous = -1, steady = 0;
      var taken = false;
      function surrender() { taken = true; }

      window.addEventListener("wheel", surrender, { passive: true });
      window.addEventListener("touchstart", surrender, { passive: true });
      window.addEventListener("keydown", surrender);

      release = function () {
        root.style.scrollBehavior = was;
        window.removeEventListener("wheel", surrender);
        window.removeEventListener("touchstart", surrender);
        window.removeEventListener("keydown", surrender);
      };

      (function tick() {
        frame = 0;
        if (taken) { stop(); return; }

        var margin = parseFloat(
          window.getComputedStyle(target).scrollMarginTop) || 0;
        var top = Math.max(
          0, target.getBoundingClientRect().top + window.pageYOffset - margin);

        window.scrollTo(0, top);
        steady = Math.abs(top - previous) < 1 ? steady + 1 : 0;
        previous = top;

        // Six still frames means the images above have finished arriving.
        if (steady < 6 && Date.now() < deadline) {
          frame = window.requestAnimationFrame(tick);
        } else {
          stop();
        }
      })();
    }

    if (window.location.hash) {
      var landing = document.querySelector(window.location.hash);
      if (landing && landing.classList.contains("plate")) {
        window.addEventListener("load", function () { hold(landing); });
      }
    }
  }

  /* --- open a plate full screen --------------------------------------- */
  /* The expand control is a plain link to the full-size file, so it still
     works with none of this. Here it becomes a viewer instead. */
  /* --- the shop --------------------------------------------------------
     The price list arrives as JSON written by build.py from shop.py, so
     nothing here knows what anything costs, how wide a moulding is, or
     which combinations exist. If that block is missing — the shop closed,
     or no price entered yet — `shop` stays null, the order link is never
     rendered and prints.html was never built either.

     Everything below is shared by two readers: the shop page, which
     prices and draws a print, and the lightbox, which only needs to know
     whether there is a shop to link to. */
  var shop = null;
  try {
    var raw = document.getElementById("shop-data");
    if (raw) { shop = JSON.parse(raw.textContent); }
  } catch (e) { shop = null; }

  function money(v) {
    if (v === null || v === undefined) return "";
    try {
      return new Intl.NumberFormat(undefined, {
        style: "currency", currency: (shop.currency || "eur").toUpperCase(),
        maximumFractionDigits: 0
      }).format(v);
    } catch (e) {
      return (shop.symbol || "") + Math.round(v);
    }
  }

  /* A format is a longest edge, not a rectangle, so the short side is the
     photograph's own. This is what lets one price list serve pictures of
     every shape without cropping any of them. */
  function spread(edge, ar) {
    if (!ar || !isFinite(ar) || ar <= 0) return null;
    return { w: ar >= 1 ? edge : edge * ar, h: ar >= 1 ? edge / ar : edge };
  }

  function sides(edge, ar) {
    var s = spread(edge, ar);
    return s ? Math.round(s.w) + " × " + Math.round(s.h) + " cm" : null;
  }

  function remembered(key, fallback) {
    try {
      return window.localStorage.getItem("mb-order-" + key) || fallback;
    } catch (e) { return fallback; }
  }

  function remember(key, value) {
    try { window.localStorage.setItem("mb-order-" + key, value); } catch (e) {}
  }

  function byId(list, id) {
    for (var i = 0; i < (list || []).length; i++) {
      if (list[i].id === id) return list[i];
    }
    return null;
  }

  /* A price belongs to a photograph, not to a size: shop.py prices each
     one on its own area, so a square plate costs more than a panorama at
     the same long edge. Each catalogue record carries its table as
     prices[combo][format], in the order of shop.combos and shop.formats. */
  function priceOf(fid, sid, gid, rec) {
    if (!rec || !rec.prices) return null;
    var i, ci = -1, fi = -1;
    for (i = 0; i < (shop.combos || []).length; i++) {
      if (shop.combos[i][0] === sid && shop.combos[i][1] === gid) { ci = i; break; }
    }
    for (i = 0; i < shop.formats.length; i++) {
      if (shop.formats[i].id === fid) { fi = i; break; }
    }
    if (ci < 0 || fi < 0 || !rec.prices[ci]) return null;
    var p = rec.prices[ci][fi];
    return (p === null || p === undefined) ? null : p;
  }

  function carriageOf(sid, gid) {
    var c = shop.carriage && shop.carriage[sid];
    return (c && c[gid]) || 0;
  }

  /* A length in centimetres from shop.py's {min, edge} pair: never
     narrower than `min`, and otherwise its share of the long side — a
     framer cuts a wider mat for a bigger picture. */
  function cm(spec, edge) {
    if (!spec) return 0;
    return Math.max(spec.min || 0, (spec.edge || 0) * edge);
  }

  /* --- the shop page --------------------------------------------------
     One page, and the visitor never leaves it. It opens on a contact
     sheet. Choosing a photograph lifts it off the sheet and carries it, in
     one movement, onto a wall where it hangs large, and the ways it can be
     made come in beside it. Each choice is then acted out on the wall: the
     frame is assembled round the print, the caisse rises out of the wall,
     the acrylic comes down onto the face.

     The wall is drawn by shop3d.js with three.js, loaded only here and
     only once the page is idle. Where WebGL is missing the same piece is
     drawn flat in CSS, to the same scale, so the shop never depends on it.

     The address holds the photograph (?photo=), so the lightbox can open
     the shop on one and the back button lays it back on the sheet. */
  var shopRoot = document.querySelector("[data-shop]");
  var shopScript = document.currentScript && document.currentScript.src;

  if (shop && shopRoot) {
    var catalogue = [];
    try {
      var cRaw = document.getElementById("shop-catalogue");
      if (cRaw) { catalogue = JSON.parse(cRaw.textContent); }
    } catch (e) { catalogue = []; }

    if (catalogue.length) { runShop(shopRoot, catalogue); }
  }

  /* How the plexiglass hangs, drawn in section: the wall on the left, a
     nail standing out of it, and the piece (aluminium back, print, acrylic
     face) with its rail. The rail is a plate with a short lip: it comes in
     above the nail, drops, and the lip settles between the wall and the
     nail head, the plate resting on the head. Drawn to that: the lip ends
     above the shank and below the top of the head, so it is caught. The
     movement is site.css's; this is only the drawing. */
  // a function, not a variable: runShop is called above this line
  function hangSvg() { return (
    '<svg class="hang__svg" viewBox="0 14 112 70" role="img" ' +
        'aria-label="Side view: the rail on the back of the print drops over a nail in the wall">' +
      '<defs><pattern id="hang-hatch" width="5" height="5" patternUnits="userSpaceOnUse" ' +
          'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="5" class="hang__hatch"/></pattern></defs>' +
      '<rect x="0" y="0" width="34" height="120" fill="url(#hang-hatch)"/>' +
      '<line x1="34" y1="0" x2="34" y2="120" class="hang__wallface"/>' +
      '<line x1="34" y1="44" x2="52" y2="44" class="hang__shank"/>' +
      '<line x1="52" y1="40.5" x2="52" y2="47.5" class="hang__head"/>' +
      '<g class="hang__piece">' +
        '<path d="M64 39.3 H46 V42.4" class="hang__rail"/>' +
        '<rect x="64" y="34" width="3" height="80" class="hang__back"/>' +
        '<rect x="67" y="34" width="2" height="80" class="hang__print"/>' +
        '<rect x="69" y="34" width="5" height="80" class="hang__acrylic"/>' +
        '<line x1="73.6" y1="35" x2="73.6" y2="113" class="hang__edge"/>' +
      "</g>" +
      '<text x="37" y="59" class="hang__tag">NAIL</text>' +
      '<text x="40" y="31" class="hang__tag">RAIL</text>' +
    "</svg>"); }

  function runShop(host, catalogue) {
    var pickView = host.querySelector("[data-pick-view]");
    var make = host.querySelector("[data-make]");
    var picker = host.querySelector("[data-pick]");
    var filter = host.querySelector("[data-filter]");
    var mast = document.querySelector(".masthead");
    var reduced = !!(window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    if (!pickView || !make || !picker) return;

    make.innerHTML =
      '<div class="make">' +
        '<div class="make__stage" data-work>' +
          '<div class="stage" data-stage>' +
            '<div class="stage__view" data-view></div>' +
            '<p class="stage__hint" data-hint>Drag to turn it</p>' +
          "</div>" +
          '<div class="stage__foot">' +
            '<p class="stage__dims" data-dims></p>' +
            '<button class="stage__tone" type="button" data-tone aria-pressed="false">Light wall</button>' +
          "</div>" +
          '<div class="hang" data-hang aria-hidden="true"><div class="hang__in"><div class="hang__box">' + hangSvg() +
            '<p class="hang__note"><span class="hang__label">How it hangs</span>' +
              "An aluminium rail is bonded to the back. It drops over a single nail, " +
              "and the print hangs level, standing clear of the wall.</p>" +
          "</div></div></div>" +
        "</div>" +
        '<form class="panel" data-form novalidate>' +
          '<button class="panel__back" type="button" data-back>&larr; All photographs</button>' +
          '<p class="panel__plate" data-plate></p>' +
          '<h2 class="panel__title" data-title></h2>' +
          '<fieldset class="panel__group">' +
            '<legend class="panel__legend">Finish</legend>' +
            '<div class="finishes" data-group="finish"></div>' +
            '<p class="panel__note" data-note></p>' +
          "</fieldset>" +
          '<div class="panel__fold" data-wrap="support"><div>' +
            '<fieldset class="panel__group">' +
              '<legend class="panel__legend">Print, inside the caisse</legend>' +
              '<div class="supports" data-group="support"></div>' +
            "</fieldset>" +
          "</div></div>" +
          '<fieldset class="panel__group">' +
            '<legend class="panel__legend">Size <span>long side</span></legend>' +
            '<div class="sizes" data-group="format"></div>' +
          "</fieldset>" +
          '<div class="panel__total">' +
            '<span class="panel__total-label">Total</span>' +
            '<span class="panel__total-sum" data-total></span>' +
          "</div>" +
          '<p class="panel__fine" data-fine></p>' +
          '<button class="panel__buy" type="submit" data-buy>Continue to payment</button>' +
          '<p class="panel__terms" lang="fr">En commandant, vous acceptez les ' +
            '<a href="conditions-de-vente.html">conditions de vente</a>. Vous avez ' +
            '14 jours après réception pour <a href="retractation.html">changer d\u2019avis</a>.</p>' +
          '<p class="panel__error" role="alert" data-error hidden></p>' +
          '<p class="panel__ask">Another size, another finish, or a photograph ' +
            'that is not here? <a href="mailto:' + shop.email + '">Write to me</a>.</p>' +
        "</form>" +
      "</div>";

    function q(sel) { return make.querySelector(sel); }
    var work = q("[data-work]"), stageEl = q("[data-stage]"), viewEl = q("[data-view]");
    var elHint = q("[data-hint]"), elTone = q("[data-tone]"), elDims = q("[data-dims]");
    var form = q("[data-form]"), elBack = q("[data-back]");
    var elPlate = q("[data-plate]"), elTitle = q("[data-title]"), elNote = q("[data-note]");
    var elTotal = q("[data-total]"), elFine = q("[data-fine]"), elError = q("[data-error]");
    var elBuy = q("[data-buy]"), supportWrap = q('[data-wrap="support"]');
    var elHang = q("[data-hang]");
    var slots = {
      finish: q('[data-group="finish"]'),
      support: q('[data-group="support"]'),
      format: q('[data-group="format"]')
    };

    var state = {
      photo: null,
      finish: remembered("finish", shop.finishes[0].id),
      support: remembered("support", shop.supports[0].id),
      format: remembered("format", (shop.formats[1] || shop.formats[0]).id)
    };
    if (!byId(shop.finishes, state.finish)) { state.finish = shop.finishes[0].id; }
    if (!byId(shop.formats, state.format)) { state.format = shop.formats[0].id; }

    function photo() { return byId(catalogue, state.photo); }
    function finish() { return byId(shop.finishes, state.finish); }
    function supportFor(n) {
      return n.supports.indexOf(state.support) > -1 ? state.support : n.supports[0];
    }
    function combo() {
      var n = finish();
      return { support: supportFor(n), framing: n.framing };
    }
    /* state.format is the size asked for; this is the size priced and
       drawn — the same wherever the finish is made in it, the nearest one
       where it is not. 100 cm, a look at the museum-glass frame (made to 80),
       back to the caisse: 100 cm again. */
    function edgeFor(n) {
      var want = (byId(shop.formats, state.format) || shop.formats[0]).edge;
      var sid = supportFor(n), best = null, gap = Infinity, rec = photo();
      shop.formats.forEach(function (f) {
        if (priceOf(f.id, sid, n.framing, rec) === null) return;
        var d = Math.abs(f.edge - want);
        if (d < gap) { gap = d; best = f.edge; }
      });
      return best === null ? want : best;
    }
    function formatNow() {
      var edge = edgeFor(finish());
      for (var i = 0; i < shop.formats.length; i++) {
        if (shop.formats[i].edge === edge) { return shop.formats[i]; }
      }
      return shop.formats[0];
    }
    function priceNow() {
      var c = combo();
      return priceOf(formatNow().id, c.support, c.framing, photo());
    }
    function from(n) {
      var best = null, rec = photo();
      shop.formats.forEach(function (f) {
        n.supports.forEach(function (sid) {
          var p = priceOf(f.id, sid, n.framing, rec);
          if (p !== null && (best === null || p < best)) { best = p; }
        });
      });
      return best;
    }

    /* ---- centimetres ---- */

    function shape(edge, n, rec) {
      var g = byId(shop.framings, n.framing) || {};
      var s = spread(edge, rec.ar) || { w: edge, h: edge };
      var padIn = 0, padOut = 0;
      if (n.mount === "paper") { padIn = cm(n.border, edge); }
      else if (n.mount === "frame") { padIn = cm(g.mat, edge); padOut = cm(g.moulding, edge); }
      else if (n.mount === "caisse") { padIn = cm(g.gap, edge); padOut = cm(g.moulding, edge); }
      return { w: s.w, h: s.h, padIn: padIn, padOut: padOut,
               ow: s.w + 2 * (padIn + padOut), oh: s.h + 2 * (padIn + padOut) };
    }

    // the largest piece the shop could make of this photograph: the ruler
    function rulerFor(rec) {
      var w = 0, h = 0;
      shop.finishes.forEach(function (n) {
        shop.formats.forEach(function (f) {
          var made = n.supports.some(function (sid) {
            return priceOf(f.id, sid, n.framing, rec) !== null;
          });
          if (!made) return;
          var g = shape(f.edge, n, rec);
          w = Math.max(w, g.ow); h = Math.max(h, g.oh);
        });
      });
      return { w: w || 100, h: h || 100 };
    }

    function spec() {
      var rec = photo(), n = finish(), c = combo(), fmt = formatNow();
      var g = byId(shop.framings, n.framing) || {};
      var s = spread(fmt.edge, rec.ar) || { w: fmt.edge, h: fmt.edge };
      return {
        rec: rec, finish: n, mount: n.mount, support: c.support, edge: fmt.edge,
        w: s.w, h: s.h,
        border: n.mount === "paper" ? cm(n.border, fmt.edge) : 0,
        mat: n.mount === "frame" ? cm(g.mat, fmt.edge) : 0,
        moulding: (n.mount === "frame" || n.mount === "caisse") ? cm(g.moulding, fmt.edge) : 0,
        gap: n.mount === "caisse" ? cm(g.gap, fmt.edge) : 0,
        glass: n.glass || null, hanger: !!n.hanger,
        "float": n["float"] || 1
      };
    }

    function thumbOf(rec) {
      var tile = tileFor(rec.id), img = tile && tile.querySelector("img");
      return rec.thumb || (img && (img.currentSrc || img.src)) || ("images/" + rec.file);
    }
    function fullOf(rec) { return "images/" + rec.file; }
    function tileFor(id) {
      return picker.querySelector('.shoppick__item[data-photo="' + id + '"]');
    }

    /* ---- the flat drawing: the menu's small pictures of each finish,
       and the whole wall where there is no WebGL ---- */

    function makePiece(into) {
      var fig = document.createElement("figure");
      fig.className = "piece";
      fig.innerHTML =
        '<div class="piece__outer"><div class="piece__inner">' +
          '<div class="piece__sheet">' +
            '<img class="piece__img" alt="" decoding="async">' +
            '<span class="piece__sheen" aria-hidden="true"></span>' +
          "</div>" +
          '<span class="piece__glass" aria-hidden="true"></span>' +
        "</div></div>";
      into.appendChild(fig);
      return { el: fig, img: fig.querySelector(".piece__img") };
    }

    function paint(view, rec, n, sid, edge, px, tiny) {
      var g = shape(edge, n, rec);
      var cls = ["piece", "piece--" + n.mount];
      if (n.mount === "caisse") { cls.push(sid === "plexi" ? "piece--on-plexi" : "piece--on-paper"); }
      if (n.glass) { cls.push("piece--glass-" + n.glass); }
      if (tiny) { cls.push("piece--tiny"); }
      view.el.className = cls.join(" ");
      var padIn = g.padIn * px, padOut = g.padOut * px;
      if (tiny) {
        if (g.padOut) { padOut = Math.max(2, padOut); }
        if (g.padIn) { padIn = Math.max(n.mount === "caisse" ? 1 : 2, padIn); }
      }
      var lift = tiny ? Math.max(1.5, (n["float"] || 1) * 0.8)
                      : Math.max(3, (n["float"] || 1) * px * 1.6);
      var st = view.el.style;
      st.setProperty("--img-w", (g.w * px).toFixed(1) + "px");
      st.setProperty("--img-h", (g.h * px).toFixed(1) + "px");
      st.setProperty("--pad-in", padIn.toFixed(1) + "px");
      st.setProperty("--pad-out", padOut.toFixed(1) + "px");
      st.setProperty("--lift", lift.toFixed(1) + "px");
      st.setProperty("--bevel", (tiny ? 1 : Math.max(2, 0.15 * px)).toFixed(1) + "px");
      st.setProperty("--acrylic", (tiny ? 1 : Math.max(2, 0.2 * px)).toFixed(1) + "px");
      return g;
    }

    function flatStage(el) {
      el.classList.add("stage__view--flat");
      var hang = document.createElement("div");
      hang.className = "shopwall__hang";
      el.appendChild(hang);
      var main = makePiece(hang), ruler = { w: 100, h: 100 }, last = null;
      function draw() {
        if (!last) return;
        var w = el.clientWidth, h = el.clientHeight;
        var fill = parseFloat(window.getComputedStyle(el).getPropertyValue("--fill")) || 0.82;
        var px = Math.min(w * fill / ruler.w, h * fill / ruler.h);
        if (px > 0) paint(main, last.rec, last.finish, last.support, last.edge, px, false);
      }
      window.addEventListener("resize", draw, { passive: true });
      return {
        setRuler: function (r) { ruler = r; },
        setPhoto: function (t, f) {
          main.img.src = t;
          var full = new Image();
          full.onload = function () { main.img.src = f; };
          full.src = f;
          return Promise.resolve();
        },
        prepare: function (s) {
          last = s; hang.classList.remove("is-set");
          main.el.style.opacity = "0"; draw();
        },
        reveal: function () {
          main.el.style.opacity = "1";
          window.requestAnimationFrame(function () { hang.classList.add("is-set"); });
        },
        hide: function () { main.el.style.opacity = "0"; },
        go: function (s) { last = s; draw(); },
        leave: function () { return Promise.resolve(); },
        photoRect: function () { return main.img.getBoundingClientRect(); },
        setTone: function (light) { el.classList.toggle("is-light", light); }
      };
    }

    /* ---- the stage: the 3D one if it can be had ---- */

    var stage = null, modReady = null;
    var importer = null;
    try { importer = new Function("u", "return import(u)"); } catch (e) { importer = null; }
    function moduleUrl() {
      try { return new URL("shop3d.js", shopScript || window.location.href).href; }
      catch (e) { return "assets/js/shop3d.js"; }
    }
    function loadModule() {
      if (!modReady) {
        modReady = importer ? importer(moduleUrl()).catch(function (err) {
          if (window.console) { window.console.warn("Prints: wall drawn flat.", err); }
          return null;
        }) : Promise.resolve(null);
      }
      return modReady;
    }
    function getStage() {
      if (stage) return Promise.resolve(stage);
      return loadModule().then(function (mod) {
        if (stage) return stage;
        if (mod) {
          try {
            stage = mod.createStage(viewEl, { reduced: reduced, onTurn: hideHint });
          } catch (err) {
            if (window.console) { window.console.warn("Prints: no WebGL, wall drawn flat.", err); }
            stage = null;
          }
        }
        if (!stage) { stage = flatStage(viewEl); stageEl.classList.add("is-flat"); }
        stage.setTone(LIGHT, true);
        return stage;
      });
    }
    (window.requestIdleCallback || function (f) { return window.setTimeout(f, 300); })(loadModule);

    /* ---- the menus ---- */

    var swatches = {};
    slots.finish.innerHTML = shop.finishes.map(function (f) {
      var least = from(f);
      return '<label class="finish">' +
        '<input type="radio" name="mb-finish" value="' + f.id + '">' +
        '<span class="finish__body">' +
          '<span class="finish__swatch" data-swatch="' + f.id + '" aria-hidden="true"></span>' +
          '<span class="finish__name">' + f.label + "</span>" +
          (least === null ? "" : '<span class="finish__from">from ' + money(least) + "</span>") +
        "</span></label>";
    }).join("");
    shop.finishes.forEach(function (f) {
      swatches[f.id] = makePiece(slots.finish.querySelector('[data-swatch="' + f.id + '"]'));
    });

    function drawHead() {
      var rec = photo();
      elPlate.textContent = "Plate " + rec.plate + " · " + rec.series;
      elTitle.textContent = rec.title;
      stageEl.setAttribute("role", "img");
    }

    var noteFor = null;
    function drawMenus() {
      var n = finish(), c = combo(), ar = photo().ar, fmt = formatNow();

      if (noteFor !== n.id) {
        noteFor = n.id;
        elNote.classList.remove("is-new");
        void elNote.offsetWidth;
        elNote.textContent = n.note;
        elNote.classList.add("is-new");
      }

      var hangs = !!n.hanger;
      if (hangs !== elHang.classList.contains("is-open")) {
        elHang.classList.toggle("is-open", hangs);
        elHang.setAttribute("aria-hidden", hangs ? "false" : "true");
        if (hangs) {
          elHang.classList.remove("is-playing");
          void elHang.offsetWidth;
          elHang.classList.add("is-playing");
        } else {
          // let it play while it folds away, then stop it: nothing to see
          setTimeout(function () {
            if (!elHang.classList.contains("is-open")) elHang.classList.remove("is-playing");
          }, 600);
        }
      }

      var choosing = n.supports.length > 1;
      supportWrap.classList.toggle("is-open", choosing);
      if (choosing) {
        slots.support.innerHTML = n.supports.map(function (sid) {
          var s = byId(shop.supports, sid);
          var p = priceOf(fmt.id, sid, n.framing, photo());
          return '<label class="choice">' +
            '<input type="radio" name="mb-support" value="' + sid + '">' +
            '<span class="choice__body">' +
              '<span class="choice__name">' + s.label + "</span>" +
              '<span class="choice__price">' + (p === null ? "" : money(p)) + "</span>" +
              '<span class="choice__note">' + s.note + "</span>" +
            "</span></label>";
        }).join("");
      } else {
        slots.support.innerHTML = "";
      }

      slots.format.innerHTML = shop.formats.map(function (f) {
        var p = priceOf(f.id, c.support, n.framing, photo());
        var off = p === null;
        return '<label class="size' + (off ? " is-off" : "") + '"' +
            (off ? ' title="Not made in this finish"' : "") + ">" +
          '<input type="radio" name="mb-format" value="' + f.id + '"' + (off ? " disabled" : "") + ">" +
          '<span class="size__body">' +
            '<span class="size__edge">' + f.edge + "<small>cm</small></span>" +
            '<span class="size__dims">' + (off ? "not made" : sides(f.edge, ar)) + "</span>" +
            '<span class="size__price">' + (off ? "—" : money(p)) + "</span>" +
          "</span></label>";
      }).join("");

      var shown = { finish: n.id, support: c.support, format: fmt.id };
      ["finish", "support", "format"].forEach(function (name) {
        var input = form.querySelector('input[name="mb-' + name + '"][value="' + shown[name] + '"]');
        if (input) { input.checked = true; }
      });
    }

    function drawSwatches() {
      var rec = photo();
      shop.finishes.forEach(function (f) {
        var view = swatches[f.id], box = view.el.parentNode;
        var w = box.clientWidth, h = box.clientHeight;
        if (!w || !h) return;
        var edge = edgeFor(f), g = shape(edge, f, rec);
        var px = Math.min((w - 14) / g.ow, (h - 14) / g.oh);
        paint(view, rec, f, supportFor(f), edge, px, true);
        var t = thumbOf(rec);
        if (view.img.getAttribute("src") !== t) { view.img.src = t; }
      });
    }

    var shownTotal = null, countRaf = 0;
    function showTotal(v) {
      window.cancelAnimationFrame(countRaf);
      if (v === null) { elTotal.textContent = "—"; shownTotal = null; return; }
      if (shownTotal === null || reduced) { shownTotal = v; elTotal.textContent = money(v); return; }
      var a = shownTotal, t0 = window.performance.now();
      (function step(t) {
        var p = Math.min(1, (t - t0) / 650), e = 1 - Math.pow(1 - p, 3);
        shownTotal = Math.round(a + (v - a) * e);
        elTotal.textContent = money(shownTotal);
        if (p < 1) { countRaf = window.requestAnimationFrame(step); }
      })(t0);
    }

    function drawTotal() {
      var n = finish(), c = combo(), total = priceNow();
      showTotal(total);
      elBuy.disabled = total === null;
      var due = carriageOf(c.support, n.framing);
      elFine.textContent = [shop.edition, shop.leadTime,
        due ? "Shipping " + money(due) + ", added at checkout." : "Shipping included."
      ].filter(Boolean).join(" ");
    }

    function drawDims() {
      var rec = photo(), n = finish(), fmt = formatNow();
      var g = shape(fmt.edge, n, rec);
      var parts = [Math.round(g.w) + " × " + Math.round(g.h) + " cm print"];
      if (g.ow - g.w > 0.5) {
        parts.push(Math.round(g.ow) + " × " + Math.round(g.oh) + " cm " +
                   (n.mount === "paper" ? "sheet" : "overall"));
      }
      elDims.textContent = parts.join(" · ");
      var what = [n.label];
      if (n.supports.length > 1) {
        var sup = byId(shop.supports, combo().support);
        if (sup) { what.push(sup.label.toLowerCase()); }
      }
      stageEl.setAttribute("aria-label", rec.title + ": " + what.join(", ") + ", " + parts.join(", "));
    }

    function drawPanel() {
      drawHead(); drawMenus(); drawTotal(); drawDims(); drawSwatches();
    }

    /* ---- moving between the sheet and the wall ---- */

    function mastH() { return mast ? mast.offsetHeight : 0; }
    function setAddress(id) {
      try {
        window.history.pushState(id ? { photo: id } : {}, "",
          window.location.pathname + (id ? "?photo=" + id : ""));
      } catch (e) {}
    }
    function photoFromAddress() {
      try {
        var id = new URLSearchParams(window.location.search).get("photo");
        return byId(catalogue, id) ? id : null;
      } catch (e) { return null; }
    }
    function toMake() {
      var top = make.getBoundingClientRect().top + window.pageYOffset - mastH() - 14;
      window.scrollTo(0, Math.max(0, top));
    }

    /* A copy of the photograph, laid over the page while the page changes
       under it. It is sized to where it is going and drawn back to where
       it starts, so it travels at the resolution it arrives at. */
    function ghost(src, at) {
      var g = document.createElement("img");
      g.className = "shopghost";
      g.alt = "";
      g.src = src;
      place(g, at);
      document.body.appendChild(g);
      return g;
    }
    function place(g, r) {
      g.style.left = r.left + "px"; g.style.top = r.top + "px";
      g.style.width = r.width + "px"; g.style.height = r.height + "px";
    }
    function fly(g, a, b, dur) {
      place(g, b);
      if (!g.animate || reduced) return Promise.resolve();
      var sx = a.width / b.width, sy = a.height / b.height;
      var dx = a.left - b.left, dy = a.top - b.top;
      var anim = g.animate([
        { transform: "translate(" + dx + "px," + dy + "px) scale(" + sx + "," + sy + ")" },
        { transform: "translate(" + dx * 0.42 + "px," + (dy * 0.42 - 26) + "px) scale(" +
            (sx + (1 - sx) * 0.58) + "," + (sy + (1 - sy) * 0.58) + ")", offset: 0.5 },
        { transform: "none" }
      ], { duration: dur, easing: "cubic-bezier(.72,0,.18,1)", fill: "both" });
      return new Promise(function (res) {
        anim.onfinish = res;
        window.setTimeout(res, dur + 400);
      });
    }
    function drop(g) {
      if (!g || !g.parentNode) return;
      if (!g.animate || reduced) { g.remove(); return; }
      var a = g.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 260, easing: "ease-out", fill: "forwards" });
      a.onfinish = function () { g.remove(); };
      window.setTimeout(function () { if (g.parentNode) g.remove(); }, 700);
    }

    var busy = false;
    function choose(id, how) {
      var rec = byId(catalogue, id);
      if (!rec || busy) return;
      busy = true;
      state.photo = id;
      hideError();
      if (how === "push") { setAddress(id); }

      var tile = how === "load" ? null : tileFor(id);
      var timg = tile && tile.querySelector("img");
      var r0 = timg && timg.getBoundingClientRect();
      var onScreen = r0 && r0.width > 4 && r0.bottom > 0 && r0.top < window.innerHeight;
      var g = onScreen && !reduced ? ghost(timg.currentSrc || timg.src, r0) : null;
      var full = new Image();
      full.src = fullOf(rec);
      full.onload = function () { if (g && g.parentNode) { g.src = full.src; } };

      Array.prototype.forEach.call(picker.querySelectorAll(".shoppick__item"), function (a) {
        var on = a.dataset.photo === id;
        a.classList.toggle("is-on", on);
        if (on) { a.setAttribute("aria-current", "true"); } else { a.removeAttribute("aria-current"); }
      });
      if (tile) { tile.classList.add("is-lifted"); }
      pickView.classList.add("is-leaving");

      var started = window.performance.now();
      getStage().then(function (st) {
        var wait = g ? Math.max(0, 240 - (window.performance.now() - started)) : 0;
        window.setTimeout(function () {
          pickView.hidden = true;
          pickView.classList.remove("is-leaving");
          if (tile) { tile.classList.remove("is-lifted"); }
          make.hidden = false;
          make.classList.remove("is-arriving");
          void make.offsetWidth;
          make.classList.add("is-arriving");
          drawPanel();
          toMake();
          st.setRuler(rulerFor(rec));
          st.prepare(spec());
          st.setPhoto(thumbOf(rec), fullOf(rec)).then(function () {
            function land() {
              st.reveal();
              st.go(spec(), "enter");
              drop(g);
              busy = false;
              checkStuck();
            }
            if (!g) { land(); return; }
            fly(g, r0, st.photoRect(), 980).then(land);
          }, function () { busy = false; });
        }, wait);
      }, function () { busy = false; });
    }

    function pickAgain(how) {
      if (busy) return;
      if (make.hidden) { pickView.hidden = false; return; }
      busy = true;
      if (how === "push") { setAddress(null); }
      var rec = photo(), tile = rec && tileFor(rec.id);

      function swap() {
        make.hidden = true;
        make.classList.remove("is-arriving", "is-leaving");
        pickView.hidden = false;
        if (tile && tile.scrollIntoView) { tile.scrollIntoView({ block: "center" }); }
      }
      if (!stage || !tile || reduced) { swap(); busy = false; return; }

      stage.leave().then(function () {
        var r1 = stage.photoRect();
        var g = ghost(fullOf(rec), r1);
        stage.hide();
        make.classList.add("is-leaving");
        window.setTimeout(function () {
          swap();
          var timg = tile.querySelector("img");
          var r0 = timg.getBoundingClientRect();
          fly(g, r1, r0, 820).then(function () {
            g.remove();
            tile.classList.add("is-landed");
            window.setTimeout(function () { tile.classList.remove("is-landed"); }, 900);
            try { tile.focus({ preventScroll: true }); } catch (e) {}
            busy = false;
          });
        }, 220);
      });
    }

    /* ---- what the visitor does ---- */

    picker.addEventListener("click", function (e) {
      var item = e.target.closest && e.target.closest(".shoppick__item");
      if (!item || !item.dataset.photo) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      e.preventDefault();
      choose(item.dataset.photo, "push");
    });
    // the full photograph starts loading the moment a pointer settles on it
    picker.addEventListener("pointerover", function (e) {
      var item = e.target.closest && e.target.closest(".shoppick__item");
      var rec = item && byId(catalogue, item.dataset.photo);
      if (rec && !item.dataset.warm) { item.dataset.warm = "1"; new Image().src = fullOf(rec); }
    });

    if (filter) {
      filter.addEventListener("click", function (e) {
        var tab = e.target.closest && e.target.closest(".shopfilter__tab");
        if (!tab) return;
        var want = tab.dataset.series;
        Array.prototype.forEach.call(filter.querySelectorAll(".shopfilter__tab"), function (t) {
          t.setAttribute("aria-pressed", t === tab ? "true" : "false");
        });
        Array.prototype.forEach.call(picker.querySelectorAll(".shoppick__group"), function (g) {
          g.hidden = want !== "all" && g.dataset.series !== want;
        });
      });
    }

    elBack.addEventListener("click", function () { pickAgain("push"); });

    window.addEventListener("popstate", function () {
      var id = photoFromAddress();
      if (id) { busy = false; choose(id, "pop"); } else { pickAgain("pop"); }
    });

    form.addEventListener("change", function (e) {
      var input = e.target;
      if (!input.name || input.name.indexOf("mb-") !== 0) return;
      var key = input.name.slice(3);
      var hadFocus = document.activeElement === input;
      state[key] = input.value;
      remember(key, input.value);
      hideError();
      drawPanel();
      if (stage) { stage.go(spec(), key === "format" ? "size" : key === "support" ? "support" : "swap"); }
      if (hadFocus && !document.body.contains(input)) {
        var again = form.querySelector('input[name="' + input.name + '"][value="' + input.value + '"]');
        if (again) { try { again.focus({ preventScroll: true }); } catch (err) { again.focus(); } }
      }
    });

    var LIGHT = false;
    try { LIGHT = window.localStorage.getItem("mb-wall") === "light"; } catch (e) {}
    function setTone(on, now) {
      LIGHT = on;
      stageEl.classList.toggle("is-light", on);
      form.classList.toggle("is-light", on);
      elTone.setAttribute("aria-pressed", on ? "true" : "false");
      try { window.localStorage.setItem("mb-wall", on ? "light" : "dark"); } catch (e) {}
      if (stage) { stage.setTone(on, now); }
    }
    setTone(LIGHT, true);
    elTone.addEventListener("click", function () { setTone(!LIGHT, false); });

    function hideHint() { elHint.classList.add("is-gone"); }

    /* On a phone the wall stays pinned under the masthead while the menus
       scroll beneath it, so every choice is seen as it is made. */
    var stuckQueued = false;
    function checkStuck() {
      if (stuckQueued) return;
      stuckQueued = true;
      window.requestAnimationFrame(function () {
        stuckQueued = false;
        work.classList.toggle("is-stuck",
          !make.hidden && work.getBoundingClientRect().top <= mastH() + 1);
      });
    }
    window.addEventListener("scroll", checkStuck, { passive: true });
    function measureMast() { host.style.setProperty("--mast", mastH() + "px"); }
    var resizing = null;
    window.addEventListener("resize", function () {
      window.clearTimeout(resizing);
      resizing = window.setTimeout(function () {
        measureMast();
        if (!make.hidden && photo()) { drawSwatches(); }
        checkStuck();
      }, 160);
    }, { passive: true });

    function hideError() { elError.hidden = true; elError.textContent = ""; }
    function fail(message) {
      elError.hidden = false;
      elError.innerHTML = message +
        ' You can also <a href="mailto:' + shop.email + '">order by email</a>.';
      elBuy.disabled = false;
      elBuy.textContent = "Continue to payment";
    }

    /* The browser shows the price; the server charges it, from shop.py,
       and is told only the choice. */
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      hideError();
      var rec = photo();
      if (!rec || priceNow() === null) return;
      elBuy.disabled = true;
      elBuy.textContent = "Opening checkout…";
      var c = combo();
      fetch(shop.endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          photo: rec.id, title: rec.title, plate: rec.plate, series: rec.series,
          format: formatNow().id, support: c.support, framing: c.framing,
          returnTo: window.location.href
        })
      }).then(function (r) {
        return r.json().then(function (data) {
          if (!r.ok) { throw new Error(data && data.error ? data.error : "Checkout is not answering."); }
          return data;
        });
      }).then(function (data) {
        if (!data.url) throw new Error("Checkout did not return an address.");
        window.location.href = data.url;
      }).catch(function (err) {
        fail(err.message || "Checkout is not answering.");
      });
    });

    measureMast();
    var first = photoFromAddress();
    if (first) { choose(first, "load"); }
  }

  var openable = Array.prototype.slice.call(
    document.querySelectorAll(".plate[data-full]"));

  if (openable.length) {
    var box = null, boxImg, boxIndex, boxTitle, boxBrief, boxCount, boxPrev, boxNext;
    var at = -1, opener = null;
    var loupe, loupeBtn, orderLink = null;

    openable.forEach(function (fig) {
      var link = fig.querySelector("[data-expand]");
      if (!link) return;
      link.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;  // let new-tab work
        e.preventDefault();
        opener = link;
        open(openable.indexOf(fig));
      });
    });

    /* The index at the top opens a plate outright rather than walking the
       visitor down to it. Choosing a thumbnail is already an act of
       choosing a picture; sending them scrolling to find it again would be
       asking them to choose it twice. Closing returns them to the
       thumbnail they came from, so the index keeps its place. */
    Array.prototype.forEach.call(
      document.querySelectorAll(".pindex__item"),
      function (link) {
        var fig = document.querySelector(link.getAttribute("href"));
        var i = openable.indexOf(fig);
        if (i < 0) return;                    // let the plain link do its job
        link.addEventListener("click", function (e) {
          if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
          e.preventDefault();
          opener = link;
          open(i);
        });
      }
    );

    function build() {
      box = document.createElement("div");
      box.className = "lightbox";
      box.setAttribute("role", "dialog");
      box.setAttribute("aria-modal", "true");
      box.setAttribute("aria-label", "Photograph, full screen");
      box.innerHTML =
        '<button class="lightbox__close" type="button" aria-label="Close">✕</button>' +
        '<button class="lightbox__nav lightbox__nav--prev" type="button" aria-label="Previous plate">←</button>' +
        '<button class="lightbox__nav lightbox__nav--next" type="button" aria-label="Next plate">→</button>' +
        '<div class="lightbox__stage">' +
          '<img class="lightbox__img" alt="">' +
          '<div class="lightbox__loupe" aria-hidden="true"></div>' +
        "</div>" +
        '<div class="lightbox__bar">' +
          '<p class="lightbox__index"></p>' +
          '<div class="lightbox__meta">' +
            '<p class="lightbox__count"></p>' +
            '<button class="lightbox__loupe-btn" type="button" aria-pressed="true">Loupe</button>' +
            (shop ? '<a class="lightbox__order-btn" href="prints.html" data-order-link>Order a print &rarr;</a>' : "") +
          "</div>" +
          '<p class="lightbox__title"></p>' +
          '<p class="lightbox__brief"></p>' +
        "</div>";
      document.body.appendChild(box);

      boxImg = box.querySelector(".lightbox__img");
      boxIndex = box.querySelector(".lightbox__index");
      boxTitle = box.querySelector(".lightbox__title");
      boxBrief = box.querySelector(".lightbox__brief");
      boxCount = box.querySelector(".lightbox__count");
      boxPrev = box.querySelector(".lightbox__nav--prev");
      boxNext = box.querySelector(".lightbox__nav--next");
      loupe = box.querySelector(".lightbox__loupe");
      loupeBtn = box.querySelector(".lightbox__loupe-btn");
      wireLoupe();

      orderLink = box.querySelector("[data-order-link]");

      box.querySelector(".lightbox__close").addEventListener("click", close);
      boxPrev.addEventListener("click", function () { open(at - 1); });
      boxNext.addEventListener("click", function () { open(at + 1); });
      box.addEventListener("click", function (e) {
        if (e.target !== box && !e.target.classList.contains("lightbox__stage")) return;
        close();
      });
      boxImg.addEventListener("load", function () { box.classList.add("is-ready"); });
      document.addEventListener("keydown", onBoxKey);
    }

    /* A magnifier held over the plate.
       `object-fit: contain` means the picture rarely fills its box, so the
       drawn rectangle is worked out first and the pointer is ignored outside
       it. The lens is a circle painted with the same file at a larger
       background-size, offset so that whatever is under the cursor stays
       under the cursor. Nothing is fetched that the viewer did not already
       have — this only shows detail the served file already carries. */
    var LOUPE_ON = true;
    try {
      LOUPE_ON = window.localStorage.getItem("mb-loupe") !== "off";
    } catch (e) {}

    var finePointer = !window.matchMedia ||
      window.matchMedia("(hover: hover) and (pointer: fine)").matches;

    function drawnRect() {
      var r = boxImg.getBoundingClientRect();
      var nw = boxImg.naturalWidth, nh = boxImg.naturalHeight;
      if (!nw || !nh) return null;
      var s = Math.min(r.width / nw, r.height / nh);
      var w = nw * s, h = nh * s;
      return { left: r.left + (r.width - w) / 2, top: r.top + (r.height - h) / 2,
               width: w, height: h, natural: nw };
    }

    function hideLoupe() { box.classList.remove("is-loupe"); }

    function moveLoupe(e) {
      if (!LOUPE_ON || !finePointer || !box.classList.contains("is-ready")) {
        return hideLoupe();
      }
      var d = drawnRect();
      if (!d) return hideLoupe();

      var x = e.clientX - d.left, y = e.clientY - d.top;
      if (x < 0 || y < 0 || x > d.width || y > d.height) return hideLoupe();

      // Enough to read past what the page itself shows, never so much that
      // the file runs out of detail and goes soft. A wide lens wants a
      // gentler magnification: it already covers far more of the picture.
      var zoom = Math.min(2.4, Math.max(1.6, (d.natural / d.width) * 1.05));
      var size = loupe.offsetWidth / 2;

      loupe.style.backgroundSize = (d.width * zoom) + "px " + (d.height * zoom) + "px";
      loupe.style.backgroundPosition = (size - x * zoom) + "px " + (size - y * zoom) + "px";
      loupe.style.left = (e.clientX - size) + "px";
      loupe.style.top = (e.clientY - size) + "px";
      box.classList.add("is-loupe");
    }

    function setLoupe(on) {
      LOUPE_ON = on;
      loupeBtn.setAttribute("aria-pressed", on ? "true" : "false");
      if (!on) hideLoupe();
      try { window.localStorage.setItem("mb-loupe", on ? "on" : "off"); } catch (e) {}
    }

    function wireLoupe() {
      loupeBtn.setAttribute("aria-pressed", LOUPE_ON ? "true" : "false");
      if (!finePointer) { loupeBtn.hidden = true; return; }
      var stage = box.querySelector(".lightbox__stage");
      stage.addEventListener("pointermove", moveLoupe);
      stage.addEventListener("pointerleave", hideLoupe);
      loupeBtn.addEventListener("click", function () { setLoupe(!LOUPE_ON); });
    }

    function open(i) {
      if (i < 0 || i >= openable.length) return;
      if (!box) { build(); }

      var fig = openable[i];
      at = i;

      box.classList.remove("is-ready");
      if (loupe) {
        hideLoupe();
        loupe.style.backgroundImage = 'url("' + fig.dataset.full + '")';
      }
      boxImg.src = fig.dataset.full;
      boxImg.alt = fig.querySelector("img") ? fig.querySelector("img").alt : "";
      boxIndex.textContent = "Plate " + fig.dataset.plate + " · " + fig.dataset.series;
      boxTitle.textContent = fig.dataset.title || "";
      boxBrief.textContent = fig.dataset.brief || "";
      boxCount.textContent = (i + 1) + " / " + openable.length;
      boxPrev.disabled = i === 0;
      boxNext.disabled = i === openable.length - 1;

      /* The shop opens on the photograph you were looking at. Plates the
         shop does not sell — published in a study rather than a series —
         carry no link, because the till would refuse the order. */
      if (orderLink) {
        var sells = fig.dataset.sell === "1";
        orderLink.hidden = !sells;
        if (sells) { orderLink.href = "prints.html?photo=" + fig.dataset.id; }
      }

      if (!root.classList.contains("lightbox-open")) {
        root.classList.add("lightbox-open");
        box.classList.add("is-open");
        window.requestAnimationFrame(function () {
          box.querySelector(".lightbox__close").focus();
        });
      }

      [i - 1, i + 1].forEach(function (n) {          // quietly fetch the neighbours
        if (n >= 0 && n < openable.length) { new Image().src = openable[n].dataset.full; }
      });
    }

    function close() {
      if (!box || !box.classList.contains("is-open")) return;
      box.classList.remove("is-open", "is-ready", "is-loupe");
      root.classList.remove("lightbox-open");
      if (opener) { opener.focus(); opener = null; }
    }

    var FOCUSABLE = "button, input, a[href], select, textarea";

    function onBoxKey(e) {
      if (!box || !box.classList.contains("is-open")) return;

      if (e.key === "Escape") { close(); }
      else if (e.key === "ArrowLeft") { open(at - 1); }
      else if (e.key === "ArrowRight") { open(at + 1); }
      else if (e.key === "Tab") {                     // keep focus inside the viewer
        var stops = Array.prototype.filter.call(
          box.querySelectorAll(FOCUSABLE), function (b) {
            return !b.disabled && b.offsetParent !== null;
          });
        if (!stops.length) return;
        var first = stops[0], last = stops[stops.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    }
  }

  /* --- the order reference on the confirmation page -------------------
     Stripe sends the buyer back with the session id in the address. The
     last stretch of it is enough to quote in an email, and short enough to
     read aloud, so that is what the page shows. */
  var refSlot = document.querySelector("[data-order-ref]");
  if (refSlot) {
    var sid = new URLSearchParams(window.location.search).get("session_id");
    if (sid) {
      refSlot.querySelector("span").textContent = sid.slice(-12).toUpperCase();
      refSlot.hidden = false;
    }
  }

  /* --- contact form: works with no back end, upgrades with one -------- */
  var form = document.querySelector("form[data-mailto]");
  if (form) {
    form.addEventListener("submit", function (e) {
      if (form.getAttribute("action")) return;   // a real endpoint is configured
      e.preventDefault();
      var name = (form.elements.name.value || "").trim();
      var from = (form.elements.email.value || "").trim();
      var msg = (form.elements.message.value || "").trim();
      var body = msg + "\n\n\u2014 " + name + " (" + from + ")";
      window.location.href = "mailto:" + form.dataset.mailto
        + "?subject=" + encodeURIComponent("Website enquiry from " + name)
        + "&body=" + encodeURIComponent(body);
    });
  }

  /* --- withdrawal: declare, check, confirm ----------------------------
     Two steps, as the law asks. With no mail service behind the site, the
     confirmation opens the buyer's own mail app with the declaration
     written; the page says plainly that it counts once it is sent. */
  var wForm = document.querySelector("form[data-withdraw]");
  if (wForm) {
    var wFill = wForm.querySelector("[data-withdraw-fill]");
    var wCheck = wForm.querySelector("[data-withdraw-check]");
    var wAfter = wForm.querySelector("[data-withdraw-after]");
    var wText = wForm.querySelector("[data-withdraw-text]");
    var declaration = function () {
      return "Je soussigné(e) " + wForm.elements.name.value.trim() +
        " vous notifie ma rétractation du contrat portant sur la commande suivante : " +
        wForm.elements.order.value.trim() +
        ". Accusé de réception à envoyer à : " + wForm.elements.email.value.trim() + ".";
    };
    wForm.addEventListener("submit", function (e) {
      e.preventDefault();
      if (wFill.hidden) return;
      wText.textContent = declaration();
      wFill.hidden = true;
      wCheck.hidden = false;
      wForm.querySelector("[data-withdraw-confirm]").focus();
    });
    wForm.querySelector("[data-withdraw-back]").addEventListener("click", function () {
      wCheck.hidden = true;
      wAfter.hidden = true;
      wFill.hidden = false;
    });
    wForm.querySelector("[data-withdraw-confirm]").addEventListener("click", function () {
      wAfter.hidden = false;
      window.location.href = "mailto:" + wForm.dataset.withdraw +
        "?subject=" + encodeURIComponent("Rétractation") +
        "&body=" + encodeURIComponent(declaration());
    });
  }

  /* Casual copying, discouraged.

     Right-click and drag are how a photograph gets taken by accident — a
     visitor admires it, saves it, posts it somewhere without a name on it.
     Blocking both handles that case and nothing harder: the developer
     tools, view-source, or a screenshot all still work, and no amount of
     JavaScript changes that. Treated as a speed bump, not a lock.

     Only the photographs are affected, so right-click still behaves
     normally on text and links. */
  var PROTECTED = ".plate img, .lightbox__img, .series__item img," +
                  " .about__portrait img, .bookgrid img";

  document.addEventListener("contextmenu", function (e) {
    if (e.target && e.target.closest && e.target.closest(PROTECTED)) {
      e.preventDefault();
    }
  });

  document.addEventListener("dragstart", function (e) {
    if (e.target && e.target.closest && e.target.closest(PROTECTED)) {
      e.preventDefault();
    }
  });
})();

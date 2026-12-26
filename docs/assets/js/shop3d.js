/* Maximilien Bozon — the print, made in three dimensions.

   Loaded by site.js on the Prints page only, once the page is idle. It
   draws one thing: the chosen photograph on a wall under one warm spot,
   made up as the finish being looked at, and it acts out every change —
   the mat grows out from the image and the four lengths of moulding are
   laid round it one after another, the caisse rises out of the wall, the
   acrylic comes down onto the face, a line of light runs over the glass.

   Everything is in centimetres. The camera is placed so that the largest
   piece the shop could make of this photograph fills the stage, which is
   the one ruler every other size is measured against: 40 beside 100 is a
   real difference, and the frame is as wide as the frame.

   Nothing here knows a price. site.js works out the centimetres from
   shop.py's figures and hands them over as a spec. */

import * as THREE from "./vendor/three.module.min.js";

/* ---- colour ----

   The photographs are not all sRGB files: nearly all of the golf project
   is in Adobe RGB, which holds stronger colours. A page applies a file's
   colour profile when it shows it, but three.js uploads a texture it is
   told is sRGB without asking the browser to convert it, so an Adobe RGB
   file reached the wall as if its numbers were sRGB: about a tenth of its
   colour gone and its shadows lifted, plainly flatter than the same
   picture on the page.

   So the photograph now always goes through the browser's colour
   management on its way to the wall, and on a screen that can show more
   than sRGB the room is drawn in that screen's gamut:

   - WIDE (a Display P3 screen, and a browser that can draw WebGL in P3
     and convert what it uploads): the scene works in linear Display P3
     and draws into a P3 canvas, and the browser converts each photograph
     from its own profile into P3 as it is uploaded. The colours that lie
     beyond sRGB, which a P3 screen shows on the page, reach the wall too.
   - otherwise: the photograph is first drawn onto an sRGB canvas, which
     applies its profile, and that canvas is what is uploaded.

   Every colour of the room is written in sRGB below and three.js converts
   it, so the room looks the same either way. */
var P3 = "display-p3", P3_LINEAR = "display-p3-linear";

var WIDE = (function () {
  try {
    var gl2 = window.WebGL2RenderingContext && window.WebGL2RenderingContext.prototype;
    return !!(gl2 && "drawingBufferColorSpace" in gl2 && "unpackColorSpace" in gl2 &&
              window.matchMedia && window.matchMedia("(color-gamut: p3)").matches);
  } catch (e) { return false; }
})();

if (WIDE) {
  // Display P3: the P3 primaries, the D65 white and the sRGB tone curve
  var p3Primaries = [0.68, 0.32, 0.265, 0.69, 0.15, 0.06];
  var p3ToXYZ = new THREE.Matrix3().set(
    0.4865709, 0.2656677, 0.1982173,
    0.2289746, 0.6917385, 0.0792869,
    0.0000000, 0.0451134, 1.0439444);
  var p3 = {
    primaries: p3Primaries, whitePoint: [0.3127, 0.329],
    toXYZ: p3ToXYZ, fromXYZ: p3ToXYZ.clone().invert(),
    luminanceCoefficients: [0.2289746, 0.6917385, 0.0792869],
    outputColorSpaceConfig: { drawingBufferColorSpace: P3 }
  };
  var spaces = {};
  spaces[P3] = Object.assign({ transfer: THREE.SRGBTransfer }, p3);
  spaces[P3_LINEAR] = Object.assign({ transfer: THREE.LinearTransfer,
    workingColorSpaceConfig: { unpackColorSpace: P3 } }, p3);
  THREE.ColorManagement.define(spaces);
  // before anything is made, so every colour below is converted into it
  THREE.ColorManagement.workingColorSpace = P3_LINEAR;
  // The matrix a shader converts its output with. In r170 it is built in
  // the wrong order, which never shows while everything is sRGB; here it
  // turned the neutral light of the studio the glass reflects (drawn into
  // a buffer of its own, which three.js always writes as linear sRGB)
  // magenta. In P3 nothing a shader writes is meant to be converted: the
  // canvas is P3, and the studio is read back as it was written.
  THREE.ColorManagement._getMatrix = function (m) { return m.identity(); };
}

/* The photograph with its profile applied, as sRGB values: used only when
   the room is drawn in sRGB, where three.js would otherwise take the
   file's numbers as they are. */
function inSRGB(img) {
  var w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
  if (!w || !h) return img;
  var c = document.createElement("canvas");
  c.width = w; c.height = h;
  var g = c.getContext("2d", { colorSpace: "srgb" });
  if (!g) return img;
  g.drawImage(img, 0, 0);
  return c;
}

var DEG = Math.PI / 180;

function clamp01(t) { return t < 0 ? 0 : t > 1 ? 1 : t; }
function lerp(a, b, t) { return a + (b - a) * t; }

var EASE = {
  linear: function (t) { return t; },
  in: function (t) { return t * t * t; },
  out: function (t) { var u = 1 - t; return 1 - u * u * u; },
  outQuint: function (t) { var u = 1 - t; return 1 - u * u * u * u * u; },
  inOut: function (t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  },
  // seated by hand: the faintest overshoot, then home
  seat: function (t) { var c = 0.7, u = t - 1; return 1 + (c + 1) * u * u * u + c * u * u; }
};

/* What the glass, the acrylic and the varnish reflect: a dark room with a
   large soft window behind the viewer and a strip of light overhead. */
function studio(renderer) {
  var env = new THREE.Scene();
  env.add(new THREE.Mesh(new THREE.BoxGeometry(20, 12, 20),
    new THREE.MeshBasicMaterial({ color: 0x0c0c0d, side: THREE.BackSide })));
  function panel(x, y, z, w, h, k) {
    var m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
    // neutral: what the glass gives back is light, not a colour
    m.material.color.setRGB(k, k, k);
    m.position.set(x, y, z); m.lookAt(0, 0, 0);
    env.add(m);
  }
  panel(-8.4, 4.6, 6.2, 5, 3, 2.6);
  panel(0, 5.8, 1.5, 12, 1.1, 2.0);
  panel(9.6, 0.8, -1, 5, 6, 0.45);
  var pm = new THREE.PMREMGenerator(renderer);
  var tex = pm.fromScene(env, 0.04).texture;
  pm.dispose();
  return tex;
}

/* ---- a ring: a profile swept round a rectangle, mitred at the corners ----
   A profile is a list of [inset from the outer edge, height off the back,
   material]. Each side is the profile laid along that side, its two ends
   on the diagonals, so four sides meet in a clean mitre whatever their
   width — the way a framer joins a moulding. Rebuilt in place each frame
   it changes; a few dozen triangles. */
function ring(sides, segs, materials) {
  var n = sides.length * segs * 6;
  var geo = new THREE.BufferGeometry();
  var pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2);
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2).setUsage(THREE.DynamicDrawUsage));
  var mesh = new THREE.Mesh(geo, materials);
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.frustumCulled = false;

  var A = [0, 0, 0, 0], B = [0, 0, 0, 0];
  function ends(s, hw, hh, u, o) {
    var x = hw - u, y = hh - u;
    if (s === 0) { o[0] = -x; o[1] = y; o[2] = x; o[3] = y; }
    else if (s === 1) { o[0] = x; o[1] = y; o[2] = x; o[3] = -y; }
    else if (s === 2) { o[0] = x; o[1] = -y; o[2] = -x; o[3] = -y; }
    else { o[0] = -x; o[1] = -y; o[2] = -x; o[3] = y; }
  }

  function set(hw, hh, prof) {
    var k = 0, kv = 0, vi = 0;
    geo.clearGroups();
    for (var si = 0; si < sides.length; si++) {
      var s = sides[si], along = (s === 0 || s === 2);
      var vAcc = 0;
      for (var j = 0; j < prof.length - 1; j++) {
        var a = prof[j], b = prof[j + 1];
        ends(s, hw, hh, a[0], A); ends(s, hw, hh, b[0], B);
        var p = [
          A[0], A[1], a[1], A[2], A[3], a[1], B[2], B[3], b[1],
          A[0], A[1], a[1], B[2], B[3], b[1], B[0], B[1], b[1]
        ];
        // one flat normal for the facet
        var ux = A[2] - A[0], uy = A[3] - A[1], uz = 0;
        var wx = B[2] - A[0], wy = B[3] - A[1], wz = b[1] - a[1];
        var nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
        var l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
        nx /= l; ny /= l; nz /= l;
        var dv = Math.sqrt((b[0] - a[0]) * (b[0] - a[0]) + (b[1] - a[1]) * (b[1] - a[1]));
        for (var q = 0; q < 6; q++) {
          pos[k] = p[q * 3]; pos[k + 1] = p[q * 3 + 1]; pos[k + 2] = p[q * 3 + 2];
          nor[k] = nx; nor[k + 1] = ny; nor[k + 2] = nz;
          k += 3;
          var isB = (q === 2 || q === 4 || q === 5);
          uv[kv] = (along ? p[q * 3] : p[q * 3 + 1]) / 24;
          uv[kv + 1] = (vAcc + (isB ? dv : 0)) / 3 + si * 0.37;
          kv += 2;
        }
        vAcc += dv;
        geo.addGroup(vi, 6, a[2] || 0);
        vi += 6;
      }
    }
    geo.setDrawRange(0, vi);
    geo.attributes.position.needsUpdate = true;
    geo.attributes.normal.needsUpdate = true;
    geo.attributes.uv.needsUpdate = true;
  }

  return { mesh: mesh, set: set };
}

/* ---- the stage ---- */

/* How the photograph is lit: PHOTO_LIT is how much of it comes from the
   spot (and so falls off with the light, and takes shadows), PHOTO_GLOW
   how much is its own. Together they bring the middle of the print, under
   the lamp, back to the brightness of the file. */
var PHOTO_LIT = 0.56, PHOTO_GLOW = 0.55;

/* How strong the halo behind the piece is on the dark wall, in screen
   values: 0 takes it away, 0.1 is a clear wash. */
var HALO = 0.15;

export function createStage(host, opts) {
  opts = opts || {};
  var pace = opts.reduced ? 0.001 : 1;

  var renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = WIDE ? P3 : THREE.SRGBColorSpace;
  // three.js r170 writes this as "drawingBufferColorspace" (sic), so the
  // canvas never learns it is P3 and shows the P3 numbers as sRGB
  if (WIDE) renderer.getContext().drawingBufferColorSpace = P3;
  // the neutral curve is the one made for showing products: it leaves
  // the photograph's own colours alone and only rounds off the highlights
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  var canvas = renderer.domElement;
  canvas.className = "stage__canvas";
  host.appendChild(canvas);
  var aniso = renderer.capabilities.getMaxAnisotropy();

  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x07080a);
  scene.environment = studio(renderer);
  var camera = new THREE.PerspectiveCamera(24, 1, 5, 20000);
  var target = new THREE.Vector3();

  /* materials */
  // charcoal, a shade cool rather than warm, so the light on it is grey
  // and never brown; the light wall is a plain pale grey
  var wallDark = new THREE.Color(0x1a1b1e), wallLight = new THREE.Color(0xc9c8c4);
  var lineDark = new THREE.Color(0x5f5d59), lineLight = new THREE.Color(0x77736b);
  // dithered, so the dark gradient of the light pool does not band
  var wallMat = new THREE.MeshStandardMaterial({ color: wallDark.clone(), roughness: 0.97, envMapIntensity: 0.06, dithering: true });
  var paperMat = new THREE.MeshStandardMaterial({ color: 0xf5f3ee, roughness: 0.94, envMapIntensity: 0.25 });
  var matFace = new THREE.MeshStandardMaterial({ color: 0xf2efe8, roughness: 0.97, envMapIntensity: 0.25, side: THREE.DoubleSide });
  var matCore = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, envMapIntensity: 0.3, side: THREE.DoubleSide });
  // the frame is black wood too, satin like the caisse, so its four faces
  // catch the light and the moulding reads against a dark wall
  var frameBlack = new THREE.MeshPhysicalMaterial({ color: 0x131315, roughness: 0.42, clearcoat: 0.55, clearcoatRoughness: 0.22, envMapIntensity: 1.1, side: THREE.DoubleSide });
  // the caisse is black lacquered wood: satin, so its edges and its top
  // catch the light and the box can be read as a box
  var boxBlack = new THREE.MeshPhysicalMaterial({ color: 0x111113, roughness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.2, envMapIntensity: 1.1, side: THREE.DoubleSide });
  var black = new THREE.MeshStandardMaterial({ color: 0x060607, roughness: 0.88, envMapIntensity: 0.12, side: THREE.DoubleSide });
  var alu = new THREE.MeshStandardMaterial({ color: 0x8e8e8b, metalness: 0.85, roughness: 0.36, envMapIntensity: 1 });
  /* Glass and acrylic add only what they reflect, on top of what is
     behind them — which is what a thin clear sheet does, and leaves the
     photograph under it as sharp as it is. */
  var glassMat = new THREE.MeshPhysicalMaterial({ color: 0x000000, roughness: 0.04, metalness: 0, envMapIntensity: 1.5, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
  var acrylicMat = new THREE.MeshPhysicalMaterial({ color: 0x000000, roughness: 0.02, metalness: 0, envMapIntensity: 1.3, clearcoat: 1, clearcoatRoughness: 0.02, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
  var blank = new THREE.DataTexture(new Uint8Array([40, 40, 42, 255]), 1, 1);
  blank.colorSpace = THREE.SRGBColorSpace; blank.needsUpdate = true;
  /* The photograph is pigment on matte cotton rag: it reflects nothing of
     the room (no specular at all, so a black stays black however the piece
     is turned; the shine of plexi or acrylic is the sheet's own, above it).
     Its colour is set against the lamp's, so the warm light lights the
     picture without browning it, and part of it is its own light, so it
     reads as the file does: the spot shades it — the caisse still drops a
     shadow on it — rather than repainting it. And it is left out of the
     tone curve the rest of the room goes through, whose toe would close up
     the shadows: on screen it has the tones of the file. */
  var photoMat = new THREE.MeshPhysicalMaterial({ map: blank, emissiveMap: blank, emissive: 0xffffff, emissiveIntensity: PHOTO_GLOW, roughness: 1, metalness: 0, specularIntensity: 0, envMapIntensity: 0, toneMapped: false });
  var lineMat = new THREE.MeshBasicMaterial({ color: lineDark.clone(), toneMapped: false });
  var shineMat = new THREE.ShaderMaterial({
    uniforms: { uPos: { value: -1 }, uAmp: { value: 0 } },
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: "uniform float uPos; uniform float uAmp; varying vec2 vUv;" +
      "void main(){ float d = (vUv.x * 0.8 + (1.0 - vUv.y) * 0.45) / 1.25 - uPos;" +
      " float b = exp(-d * d / 0.004) * 0.55 + exp(-d * d / 0.04) * 0.16;" +
      " gl_FragColor = vec4(vec3(1.0, 0.99, 0.97) * b * uAmp, 1.0); }",
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending
  });

  /* The halo: light washing the wall from behind the piece, so that a
     black caisse, a black moulding or the black edge of a print reads as an
     edge against a dark wall rather than melting into it. It follows the
     outside of whatever hangs there, at a soft falloff, and is drawn in
     screen values (no tone curve), dithered so the gradient never bands. */
  var haloMat = new THREE.ShaderMaterial({
    uniforms: { uSize: { value: new THREE.Vector2(60, 40) }, uSpread: { value: 14 },
                uAmp: { value: 0 }, uColor: { value: new THREE.Vector3(0.8, 0.84, 0.9) } },
    vertexShader: "varying vec2 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xy;" +
      " gl_Position = projectionMatrix * viewMatrix * w; }",
    fragmentShader: "uniform vec2 uSize; uniform float uSpread; uniform float uAmp; uniform vec3 uColor; varying vec2 vP;" +
      "void main(){ vec2 q = abs(vP) - uSize * 0.5;" +
      " float d = max(length(max(q, 0.0)) + min(max(q.x, q.y), 0.0), 0.0) / uSpread;" +
      " float g = 0.62 * exp(-d * d * 1.6) + 0.38 * exp(-d * 1.1);" +
      " float n = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;" +
      " gl_FragColor = vec4(uColor * g * uAmp + n / 255.0, 1.0); }",
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending
  });
  /* What standard glass gives back of the room, square on: a faint broad
     reflection across the frame. Museum glass is the absence of it. */
  var glareMat = new THREE.ShaderMaterial({
    uniforms: { uAmp: { value: 0 } },
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: "uniform float uAmp; varying vec2 vUv;" +
      "void main(){ float d = (vUv.x * 0.9 + (1.0 - vUv.y) * 0.55) / 1.45 - 0.34;" +
      " float b = exp(-d * d / 0.018) * 0.7 + exp(-d * d / 0.09) * 0.3;" +
      " float fade = smoothstep(0.0, 0.35, vUv.y) * (1.0 - 0.4 * vUv.x);" +
      " gl_FragColor = vec4(vec3(0.95, 0.97, 1.0) * b * fade * uAmp, 1.0); }",
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending
  });

  /* What the acrylic gives back of the room. A sheet of plexi is a mirror
     before it is anything else: the windows of the room lie across it in
     long panes of light, and as you move they slide over the face, a
     degree across it for each degree you turn, because each point is
     worked out from its true reflection. The studio the other materials
     see is mostly dark, so on its own the sheet went black at most
     angles; here the windows are spaced to the size of the piece
     (uPeriod, in degrees), so one is on the sheet at every angle the
     piece can be turned to, whatever its size, and never more than two —
     the second, when it slides in as the first goes, the paler. */
  var sheenMat = new THREE.ShaderMaterial({
    uniforms: { uAmp: { value: 0 }, uPeriod: { value: 20 }, uPhase: { value: 0.75 } },
    vertexShader: "varying vec3 vW; varying vec2 vUv; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vUv = uv;" +
      " gl_Position = projectionMatrix * viewMatrix * w; }",
    fragmentShader: "uniform float uAmp; uniform float uPeriod; uniform float uPhase; varying vec3 vW; varying vec2 vUv;" +
      "void main(){ vec3 r = reflect(normalize(vW - cameraPosition), vec3(0.0, 0.0, 1.0));" +
      " float a = degrees(atan(r.x, r.z)), e = degrees(asin(clamp(r.y, -1.0, 1.0)));" +
      " float t = (a * 0.82 - e * 0.57) / uPeriod + uPhase;" +
      " float k = floor(t), q = abs(fract(t) - 0.5);" +
      // a pane with soft edges, a shade brighter at its heart, and only
      // the faintest light round it
      " float pane = 1.0 - smoothstep(0.035, 0.065, q);" +
      " float b = pane * (1.0 - 0.25 * q / 0.065) + exp(-q * q / 0.004) * 0.15;" +
      // one window in two is the paler
      " float s = mod(k, 2.0) < 0.5 ? 1.0 : 0.62;" +
      // and each fades along its length toward the foot of the sheet,
      // as a window does toward the floor, however the piece is turned
      " float lift = 0.55 + 0.45 * smoothstep(0.0, 1.0, (vUv.x * 0.57 + vUv.y * 0.82) / 1.39);" +
      " gl_FragColor = vec4(vec3(0.96, 0.98, 1.0) * b * s * lift * uAmp, 1.0); }",
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending
  });

  /* meshes */
  var plane = new THREE.PlaneGeometry(1, 1), box = new THREE.BoxGeometry(1, 1, 1);
  function mesh(geo, mat, parent, shadow) {
    var m = new THREE.Mesh(geo, mat);
    m.castShadow = shadow !== false; m.receiveShadow = true;
    parent.add(m);
    return m;
  }
  var wall = mesh(new THREE.PlaneGeometry(8000, 8000), wallMat, scene, false);
  var halo = mesh(plane, haloMat, scene, false);
  halo.receiveShadow = false; halo.renderOrder = 1;

  var piece = new THREE.Group();
  scene.add(piece);
  var photo = mesh(plane, photoMat, piece);
  var sheet = mesh(box, paperMat, piece);
  var matRing = ring([0, 1, 2, 3], 2, [matFace, matCore]);
  piece.add(matRing.mesh);
  var bars = [0, 1, 2, 3].map(function (s) {
    var r = ring([s], 5, [frameBlack]); piece.add(r.mesh); return r;
  });
  var glass = mesh(plane, glassMat, piece, false);
  var glare = mesh(plane, glareMat, piece, false);
  glare.receiveShadow = false; glare.renderOrder = 2;
  var caisse = ring([0, 1, 2, 3], 6, [boxBlack, black]);
  piece.add(caisse.mesh);
  var panelEdge = ring([0, 1, 2, 3], 1, [black]);
  piece.add(panelEdge.mesh);
  var slab = mesh(box, acrylicMat, piece, false);
  var sheen = mesh(plane, sheenMat, piece, false);
  sheen.receiveShadow = false; sheen.renderOrder = 2;
  var backing = mesh(box, alu, piece);
  var shine = mesh(plane, shineMat, piece, false);
  shine.renderOrder = 3;
  var line = new THREE.Group();
  scene.add(line);
  var lineBar = mesh(plane, lineMat, line, false);
  var tickL = mesh(plane, lineMat, line, false);
  var tickR = mesh(plane, lineMat, line, false);

  /* light: one warm spot from above and to the left, as in a gallery */
  var hemi = new THREE.HemisphereLight(0xf2f3f5, 0x0a0a0b, 0.3);
  scene.add(hemi);
  // near white: a lamp, but no colour of its own on the wall or the mat
  var spot = new THREE.SpotLight(0xfff9f2, 3.4, 0, 0.42, 1, 0);
  spot.castShadow = true;
  spot.shadow.mapSize.set(2048, 2048);
  spot.shadow.radius = 5;
  spot.shadow.bias = -0.00025;
  spot.shadow.normalBias = 0.02;
  scene.add(spot, spot.target);

  // the photograph's colour is the lamp's turned round: lit by it, the
  // picture comes out neutral, its own colours and nothing of the bulb's
  var lamp = spot.color, low = Math.min(lamp.r, lamp.g, lamp.b);
  photoMat.color.setRGB(PHOTO_LIT * low / lamp.r, PHOTO_LIT * low / lamp.g, PHOTO_LIT * low / lamp.b);

  /* ---- state: every number the picture is drawn from ---- */
  var S = {
    w: 60, h: 40, photoZ: 0.6, show: 0,
    paper: 0, B: 0,
    matOn: 0, M: 0, W: 2, D: 3, m0: 0, m1: 0, m2: 0, m3: 0, glass: 0, museum: 0,
    caisse: 0, L: 1.8, G: 0.8, Dc: 4.5,
    slab: 0, backing: 0,
    cy: 0, cp: 0, shine: -1, shineOn: 0, tone: 0
  };
  var PARTS = ["paper", "matOn", "m0", "m1", "m2", "m3", "glass", "caisse", "slab", "backing"];
  var DIMS = { paper: ["B"], frame: ["M", "W", "D"], caisse: ["L", "G", "Dc"] };

  function targetFor(spec) {
    var T = { w: spec.w, h: spec.h, photoZ: 0.6, museum: spec.glass === "museum" ? 1 : 0 };
    PARTS.forEach(function (k) { T[k] = 0; });
    var glossy = spec.support === "plexi";
    if (spec.mount === "paper") {
      T.paper = 1; T.B = spec.border; T.photoZ = (spec["float"] || 0.4) + 0.05;
    } else if (spec.mount === "frame") {
      T.matOn = T.m0 = T.m1 = T.m2 = T.m3 = T.glass = 1;
      T.M = spec.mat; T.W = spec.moulding; T.D = Math.max(2.8, (spec["float"] || 2.5) + 0.3);
      T.photoZ = T.D - 1.3;
    } else if (spec.mount === "caisse") {
      T.caisse = 1; T.L = spec.moulding; T.G = spec.gap;
      T.Dc = Math.max(4.2, (spec["float"] || 4) + 0.5);
      T.photoZ = T.Dc - 0.9 - (glossy ? 0.5 : 0);
      if (glossy) { T.slab = 1; }
    } else if (spec.mount === "plexi") {
      T.slab = 1; T.backing = 1;
      T.photoZ = (spec["float"] || 1.5) + 0.3;
    }
    return T;
  }

  /* ---- tweens ---- */
  var tracks = [];
  function clearKey(k) { tracks = tracks.filter(function (t) { return t.k !== k; }); }
  function tween(k, to, delay, dur, ease, from) {
    tracks.push({ k: k, to: to, at: performance.now() + delay * pace,
                  dur: Math.max(1, dur * pace), ease: ease || EASE.inOut, from: from });
  }
  function stepTracks(now) {
    if (!tracks.length) return false;
    var keep = [];
    for (var i = 0; i < tracks.length; i++) {
      var tr = tracks[i];
      if (now < tr.at) { keep.push(tr); continue; }
      if (tr.from === undefined) tr.from = S[tr.k];
      var p = clamp01((now - tr.at) / tr.dur);
      S[tr.k] = tr.from + (tr.to - tr.from) * tr.ease(p);
      if (p < 1) keep.push(tr);
    }
    tracks = keep;
    return true;
  }

  /* ---- the view: a turn the choreography asks for, plus the visitor's
     own — a drag to look round the piece, and on a desk a slight drift
     with the pointer ---- */
  var look = { yaw: 0, pitch: 0, dYaw: 0, dPitch: 0, pYaw: 0, pPitch: 0, drag: null };
  var view = { W: 1, H: 1, visH: 100, dist: 400 };
  var ruler = { w: 120, h: 90 };

  function stepLook(dt) {
    var tYaw = look.drag ? look.dYaw : look.pYaw;
    var tPitch = look.drag ? look.dPitch : look.pPitch;
    var k = 1 - Math.exp(-dt * (look.drag ? 18 : 3.2));
    look.yaw += (tYaw - look.yaw) * k;
    look.pitch += (tPitch - look.pitch) * k;
    return Math.abs(tYaw - look.yaw) > 0.01 || Math.abs(tPitch - look.pitch) > 0.01;
  }

  function fit() {
    var W = host.clientWidth, H = host.clientHeight;
    if (!W || !H) return false;
    view.W = W; view.H = H;
    renderer.setSize(W, H, false);
    camera.aspect = W / H;
    var fill = parseFloat(window.getComputedStyle(host).getPropertyValue("--fill")) || 0.82;
    var room = ruler.h * 0.12;
    view.visH = Math.max((ruler.h + room) / fill, ruler.w / fill / camera.aspect);
    view.dist = view.visH / 2 / Math.tan(camera.fov * DEG / 2);
    target.set(0, -room / 2, 0);
    camera.near = view.dist * 0.05; camera.far = view.dist * 30;
    camera.updateProjectionMatrix();
    var R = Math.max(ruler.w, ruler.h);
    spot.position.set(-0.32 * R, 1.0 * R, 1.75 * R);
    spot.target.position.set(0.04 * R, -0.05 * R, 0);
    // a pool a little wider than the largest piece, falling off into the
    // dark well inside the stage, so the light is seen as a light
    spot.angle = Math.atan(0.78 * R / spot.position.distanceTo(spot.target.position));
    spot.shadow.camera.near = 0.4 * R;
    spot.shadow.camera.far = 5 * R;
    return true;
  }

  function placeCamera() {
    var yaw = (S.cy + look.yaw) * DEG, pitch = (S.cp + look.pitch) * DEG;
    camera.position.set(
      target.x + view.dist * Math.sin(yaw) * Math.cos(pitch),
      target.y + view.dist * Math.sin(pitch),
      target.z + view.dist * Math.cos(yaw) * Math.cos(pitch));
    camera.lookAt(target);
    camera.updateMatrixWorld();
  }

  function outer() {
    var mAvg = (S.m0 + S.m1 + S.m2 + S.m3) / 4;
    var e = Math.max(S.B * S.paper, S.M * S.matOn + S.W * mAvg,
                     (S.G + S.L) * Math.min(1, S.caisse * 5));
    return { w: S.w + 2 * e, h: S.h + 2 * e };
  }

  /* ---- lay everything out from S ---- */
  function layout() {
    var w = S.w, h = S.h, hw = w / 2, hh = h / 2, z = S.photoZ;
    piece.visible = line.visible = S.show > 0.5;

    photo.scale.set(w, h, 1);
    photo.position.set(0, 0, z);

    // the bare print: its sheet, and the margin it is handled by
    var b = S.B * S.paper;
    sheet.visible = S.paper > 0.002;
    sheet.scale.set(w + 2 * b, h + 2 * b, 0.05);
    sheet.position.set(0, 0, z - 0.03);

    // the mat, growing outward from the edge of the image
    var mw = S.M * S.matOn;
    matRing.mesh.visible = S.matOn > 0.002 && mw > 0.05;
    if (matRing.mesh.visible) {
      var bev = Math.min(0.2, mw * 0.5), zm = z + 0.17;
      matRing.set(hw + mw, hh + mw, [[0, zm, 0], [mw - bev, zm, 1], [mw, z + 0.004, 1]]);
    }

    // the moulding, one length at a time, swinging in from outside
    var W = S.W, D = S.D;
    var c1 = Math.min(0.32, W * 0.16), c2 = Math.min(0.42, W * 0.2);
    var zIn = Math.min(z + 0.19, D - c2 - 0.05);
    var prof = [[0, 0, 0], [0, D - c1, 0], [c1, D, 0], [W - c2, D, 0], [W, D - c2, 0], [W, zIn, 0]];
    var reach = Math.max(w, h) * 0.3;
    for (var i = 0; i < 4; i++) {
      var m = S["m" + i], bar = bars[i];
      bar.mesh.visible = m > 0.002;
      if (!bar.mesh.visible) continue;
      bar.set(hw + mw + W, hh + mw + W, prof);
      var off = 1 - m;
      var nx = i === 1 ? 1 : i === 3 ? -1 : 0, ny = i === 0 ? 1 : i === 2 ? -1 : 0;
      bar.mesh.position.set(nx * off * reach, ny * off * reach, off * 18);
      bar.mesh.rotation.set(-ny * off * 0.55, nx * off * 0.55, 0);
    }

    // the glass, lowered into the frame last; museum glass all but
    // gives nothing back, standard glass a little of the room
    glass.visible = S.glass > 0.002;
    glass.scale.set(w + 2 * mw, h + 2 * mw, 1);
    glass.position.set(0, 0, z + 0.36 + (1 - S.glass) * 10);
    glassMat.opacity = S.glass;
    glassMat.envMapIntensity = lerp(1.5, 0.1, S.museum);
    glare.visible = glass.visible && S.museum < 0.999;
    glare.scale.copy(glass.scale);
    glare.position.set(0, 0, glass.position.z + 0.01);
    glareMat.uniforms.uAmp.value = S.glass * S.glass * (1 - S.museum) * lerp(0.075, 0.03, S.tone);

    // the caisse, rising out of the wall round the print
    var showBox = S.caisse > 0.01;
    caisse.mesh.visible = panelEdge.mesh.visible = showBox;
    if (showBox) {
      var L = S.L, G = S.G, cc = Math.min(0.2, L * 0.12);
      var top = Math.max(S.Dc * S.caisse, 0.5);
      caisse.set(hw + G + L, hh + G + L, [
        [0, 0, 0], [0, top - cc, 0], [cc, top, 0], [L - cc, top, 0],
        [L, top - cc, 1], [L, 0.25, 1], [L + G, 0.25, 1]]);
      panelEdge.set(hw, hh, [[0, 0.25, 0], [0, Math.max(0.3, z - 0.003), 0]]);
    }

    // the acrylic, coming down onto the face
    slab.visible = S.slab > 0.002;
    slab.scale.set(w, h, 0.5);
    slab.position.set(0, 0, z + 0.252 + (1 - S.slab) * 11);
    acrylicMat.opacity = S.slab;
    // the room in it, on its face. The windows are spaced closer than the
    // piece is wide along their slant, as it is seen from here — turned,
    // it is narrower — so at every angle one pane lies well on the sheet
    sheen.visible = slab.visible;
    sheen.scale.set(w, h, 1);
    sheen.position.set(0, 0, slab.position.z + 0.26);
    sheenMat.uniforms.uAmp.value = S.slab * S.slab * lerp(0.12, 0.08, S.tone);
    var seenW = w * Math.cos((S.cy + look.yaw) * DEG), seenH = h * Math.cos((S.cp + look.pitch) * DEG);
    sheenMat.uniforms.uPeriod.value = Math.max(3, 0.75 * (0.82 * seenW + 0.57 * seenH) / view.dist / DEG);
    backing.visible = S.backing > 0.002;
    backing.scale.set(w, h, 0.3 * S.backing + 0.001);
    backing.position.set(0, 0, z - 0.15 * S.backing - 0.002);

    // a line of light run across whatever is glazed
    var onGlass = S.glass >= S.slab;
    shine.visible = S.shineOn > 0.01 && (glass.visible || slab.visible);
    shine.scale.set(onGlass ? w + 2 * mw : w, onGlass ? h + 2 * mw : h, 1);
    shine.position.set(0, 0, z + (onGlass ? 0.4 : 0.53));
    shineMat.uniforms.uPos.value = S.shine;
    shineMat.uniforms.uAmp.value = S.shineOn * (onGlass ? lerp(1, 0.12, S.museum) : 1);

    // the dimension line on the wall, the width of what you would hang
    var o = outer(), cmpp = view.visH / view.H;
    var ly = -o.h / 2 - Math.max(view.visH * 0.035, 3);
    lineBar.scale.set(o.w, cmpp, 1); lineBar.position.set(0, ly, 0.05);
    tickL.scale.set(cmpp, cmpp * 7, 1); tickL.position.set(-o.w / 2, ly, 0.05);
    tickR.scale.set(cmpp, cmpp * 7, 1); tickR.position.set(o.w / 2, ly, 0.05);

    // the halo behind it, the size of what hangs there
    halo.visible = piece.visible;
    var hs = Math.max(o.w, o.h), spread = 4 + hs * 0.2;
    haloMat.uniforms.uSize.value.set(o.w, o.h);
    haloMat.uniforms.uSpread.value = spread;
    haloMat.uniforms.uAmp.value = HALO * (1 - S.tone);
    halo.scale.set(o.w + spread * 9, o.h + spread * 9, 1);
    halo.position.set(0, 0, 0.03);

    // the wall itself
    wallMat.color.lerpColors(wallDark, wallLight, S.tone);
    lineMat.color.lerpColors(lineDark, lineLight, S.tone);
    spot.intensity = lerp(3.4, 2.3, S.tone);
    hemi.intensity = lerp(0.22, 0.85, S.tone);

    placeCamera();
  }

  /* ---- drawing on demand: frames only while something moves ---- */
  var raf = 0, last = 0, alive = true;
  function kick() { if (!raf && alive) raf = window.requestAnimationFrame(frame); }
  function frame(now) {
    raf = 0;
    var dt = last ? Math.min(0.05, (now - last) / 1000) : 0.016;
    last = now;
    var busy = stepTracks(now);
    busy = stepLook(dt) || busy;
    layout();
    renderer.render(scene, camera);
    if (busy) kick(); else last = 0;
  }
  function drawNow() { layout(); renderer.render(scene, camera); }

  /* ---- choreography ---- */
  var swing = 1;
  function present(g) {
    if (g === "paper") return S.paper > 0.002;
    if (g === "frame") return S.matOn > 0.002 || S.glass > 0.002 ||
      S.m0 > 0.002 || S.m1 > 0.002 || S.m2 > 0.002 || S.m3 > 0.002;
    return S.caisse > 0.002;
  }

  function go(spec, mode) {
    var T = targetFor(spec);
    mode = mode || "swap";

    Object.keys(DIMS).forEach(function (g) {
      DIMS[g].forEach(function (k) {
        if (T[k] === undefined) return;
        clearKey(k);
        if (present(g)) tween(k, T[k], 100, 900, EASE.inOut); else S[k] = T[k];
      });
    });

    var leaving = [], arriving = [];
    PARTS.forEach(function (k) {
      clearKey(k);
      if (T[k] < S[k] - 0.001) leaving.push(k);
      else if (T[k] > S[k] + 0.001) arriving.push(k);
      else S[k] = T[k];
    });
    function has(k) { return arriving.indexOf(k) > -1; }

    var t0 = mode === "enter" ? 140 : (leaving.length ? 360 : 60);
    leaving.forEach(function (k, i) { tween(k, 0, i * 28, 480, EASE.in); });

    /* The same frame, the other glass: the sheet in it comes out, and the
       other one goes in, with the light run across it to show the
       difference. With no glass on the wall the kind is simply set. */
    clearKey("museum");
    var reglaze = T.glass > 0 && S.glass > 0.5 && Math.abs(S.museum - T.museum) > 0.5;
    if (reglaze) {
      tween("glass", 0, 0, 440, EASE.in);
      tween("museum", T.museum, 470, 1, EASE.linear);
    } else if (T.glass > 0) {
      S.museum = T.museum;
    }

    var size = mode === "size";
    ["w", "h"].forEach(function (k) {
      clearKey(k);
      tween(k, T[k], size ? 0 : 120, size ? 900 : 1000, EASE.inOut);
    });
    clearKey("photoZ");
    tween("photoZ", T.photoZ, t0 * 0.5, 1000, EASE.inOut);

    var landed = t0;
    function arrive(k, delay, dur, ease) {
      tween(k, T[k], delay, dur, ease);
      landed = Math.max(landed, delay + dur);
    }
    if (has("paper")) arrive("paper", t0, 950, EASE.outQuint);
    if (has("matOn")) arrive("matOn", t0, 760, EASE.outQuint);
    for (var i = 0; i < 4; i++) {
      if (has("m" + i)) arrive("m" + i, t0 + 320 + i * 130, 880, EASE.seat);
    }
    if (has("glass")) arrive("glass", t0 + 320 + 4 * 130 + 260, 820, EASE.out);
    if (reglaze) arrive("glass", 520, 900, EASE.out);
    if (has("caisse")) arrive("caisse", t0, 1200, EASE.inOut);
    if (has("backing")) arrive("backing", t0, 600, EASE.out);
    if (has("slab")) arrive("slab", t0 + (has("caisse") ? 820 : 240), 900, EASE.outQuint);

    if (has("glass") || has("slab") || reglaze) {
      clearKey("shine"); clearKey("shineOn");
      var at = Math.max(0, landed - 160);
      tween("shineOn", 1, at, 1, EASE.linear, 1);
      tween("shine", 1.7, at, 1400, EASE.inOut, -0.7);
      tween("shineOn", 0, at + 1400, 1, EASE.linear);
    }

    // the turn, which is what shows the depth of the thing
    if (!size && !look.drag) {
      swing = -swing;
      var amp = mode === "enter" ? 17 : (T.paper ? 9 : 14);
      if (mode === "support") amp = 10;
      var back = Math.max(1300, landed - 250);
      clearKey("cy"); clearKey("cp");
      tween("cy", amp * swing, 0, 1150, EASE.inOut);
      tween("cy", 0, back, 1500, EASE.inOut);
      tween("cp", 4.5, 0, 1150, EASE.inOut);
      tween("cp", 0, back, 1500, EASE.inOut);
    }
    kick();
  }

  // everything off but the photograph, and the camera square to it
  function leave() {
    PARTS.forEach(function (k) {
      clearKey(k); if (S[k] > 0.001) tween(k, 0, 0, 420, EASE.in);
    });
    ["photoZ", "cy", "cp", "shineOn"].forEach(function (k) {
      clearKey(k); tween(k, k === "photoZ" ? 0.6 : 0, 0, 460, EASE.inOut);
    });
    look.pYaw = look.pPitch = 0;
    kick();
    return new Promise(function (res) { window.setTimeout(res, pace < 1 ? 0 : 520); });
  }

  function prepare(spec) {
    tracks = [];
    var T = targetFor(spec);
    PARTS.forEach(function (k) { S[k] = 0; });
    Object.keys(DIMS).forEach(function (g) {
      DIMS[g].forEach(function (k) { if (T[k] !== undefined) S[k] = T[k]; });
    });
    S.w = T.w; S.h = T.h; S.photoZ = 0.6; S.museum = T.museum;
    S.cy = S.cp = 0; S.shineOn = 0; S.show = 0;
    look.yaw = look.pitch = look.pYaw = look.pPitch = 0;
    fit();
    drawNow();
  }

  /* The photograph's rectangle on screen, square on — where the picture
     flying in from the contact sheet has to land. */
  var v3 = new THREE.Vector3();
  function photoRect() {
    var y0 = look.yaw, p0 = look.pitch, cy = S.cy, cp = S.cp;
    look.yaw = look.pitch = S.cy = S.cp = 0;
    placeCamera();
    var r = canvas.getBoundingClientRect();
    var x1 = Infinity, y1 = Infinity, x2 = -Infinity, y2 = -Infinity;
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(function (c) {
      v3.set(c[0] * S.w / 2, c[1] * S.h / 2, S.photoZ).project(camera);
      var x = r.left + (v3.x + 1) / 2 * r.width, y = r.top + (1 - v3.y) / 2 * r.height;
      x1 = Math.min(x1, x); x2 = Math.max(x2, x); y1 = Math.min(y1, y); y2 = Math.max(y2, y);
    });
    look.yaw = y0; look.pitch = p0; S.cy = cy; S.cp = cp;
    placeCamera();
    return { left: x1, top: y1, width: x2 - x1, height: y2 - y1 };
  }

  /* ---- the photograph ---- */
  var loader = new THREE.TextureLoader(), token = 0;
  function load(url) {
    return new Promise(function (res, rej) {
      loader.load(url, function (t) {
        // in P3 the browser converts the file as it uploads it; in sRGB it
        // would not, so the profile is applied here first (see the top)
        if (!WIDE) { t.image = inSRGB(t.image); t.needsUpdate = true; }
        t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; res(t);
      }, undefined, rej);
    });
  }
  function use(t) {
    var old = photoMat.map;
    photoMat.map = t; photoMat.emissiveMap = t;
    if (old && old !== blank) old.dispose();
    kick();
  }
  function setPhoto(thumbUrl, fullUrl) {
    var mine = ++token;
    return load(thumbUrl).then(function (t) {
      if (mine !== token) { t.dispose(); return; }
      use(t);
      load(fullUrl).then(function (f) {
        if (mine === token) use(f); else f.dispose();
      }, function () {});
    });
  }

  /* ---- the visitor's hands ---- */
  canvas.addEventListener("pointerdown", function (e) {
    if (e.button) return;
    look.drag = { x: e.clientX, y: e.clientY, yaw: look.yaw, pitch: look.pitch, id: e.pointerId };
    look.dYaw = look.yaw; look.dPitch = look.pitch;
    try { canvas.setPointerCapture(e.pointerId); } catch (err) {}
    if (opts.onTurn) opts.onTurn();
    kick();
  });
  canvas.addEventListener("pointermove", function (e) {
    if (look.drag) {
      var dx = e.clientX - look.drag.x, dy = e.clientY - look.drag.y;
      look.dYaw = Math.max(-40, Math.min(40, look.drag.yaw - dx * 0.22));
      look.dPitch = Math.max(-10, Math.min(16, look.drag.pitch + dy * 0.12));
      kick();
    } else if (e.pointerType === "mouse") {
      var r = canvas.getBoundingClientRect();
      look.pYaw = -((e.clientX - r.left) / r.width - 0.5) * 6;
      look.pPitch = ((e.clientY - r.top) / r.height - 0.5) * 3;
      kick();
    }
  });
  function release() {
    if (!look.drag) return;
    look.drag = null;
    kick();
  }
  canvas.addEventListener("pointerup", release);
  canvas.addEventListener("pointercancel", release);
  canvas.addEventListener("pointerleave", function () {
    if (!look.drag) { look.pYaw = look.pPitch = 0; kick(); }
  });

  var ro = window.ResizeObserver ? new window.ResizeObserver(function () {
    if (fit()) { drawNow(); }
  }) : null;
  if (ro) ro.observe(host);
  else window.addEventListener("resize", function () { if (fit()) drawNow(); });
  fit();

  return {
    canvas: canvas,
    setRuler: function (r) { ruler = r; fit(); },
    setPhoto: setPhoto,
    prepare: prepare,
    reveal: function () { S.show = 1; drawNow(); },
    hide: function () { S.show = 0; drawNow(); },
    go: go,
    leave: leave,
    photoRect: photoRect,
    setTone: function (light, now) {
      clearKey("tone");
      if (now) { S.tone = light ? 1 : 0; drawNow(); }
      else { tween("tone", light ? 1 : 0, 0, 700, EASE.inOut); kick(); }
    },
    resize: function () { if (fit()) drawNow(); },
    destroy: function () { alive = false; if (ro) ro.disconnect(); renderer.dispose(); }
  };
}

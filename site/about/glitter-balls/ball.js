/* The glitter ball in 3D: 82 clear cups, each lit by its pixel, and three pixels inside, to turn, open and step through as it's built. The cups'
   places, rows and wiring order come from pixelhome/glitterball.py, which the build writes to the figure's data-model.
   Model space is mm from the ball's centre, y up through the poles. load.js fetches three.js when the figure comes near
   the screen, and it renders only while it is on screen. */
(() => {
  const fig = document.getElementById('ball3d');
  if (!fig) return;
  const $ = id => document.getElementById(id);
  glitterFigure(fig, model, () => {
    $('gb-where').textContent = '3D unavailable';
    $('gb-what').textContent = 'The model did not load. Reload the page to try again.';
  });

function model(B) {
  const N = B.half.length, HALF = B.halves, TOP = HALF.indexOf('Top'), NI = B.inside.length, NH = (N - NI) / 2;     // halves in wiring order, each NH cups; NI pixels inside
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rim = B.cup.rim / 2, base = B.cup.base / 2, tall = B.cup.height, lip = B.cup.lip;
  const MA = 45.3 / 3, FUSE = 5.2;          // mA a channel at full, at 80% brightness (HARDWARE.md > Measured); a port's eFuse

  const R = B.radius;
  const stage = $('gb-stage'), canvas = $('gb-c');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x080706);
  scene.fog = new THREE.Fog(0x000000, 1, 10);       // set each frame: the far side of the ball is dimmer
  const camera = new THREE.PerspectiveCamera(32, 1, 5, 6000);
  const controls = new THREE.OrbitControls(camera, canvas);
  controls.enableDamping = true; controls.dampingFactor = 0.08; controls.enablePan = false;
  controls.minDistance = 260; controls.maxDistance = 2600;
  controls.autoRotate = !reduce; controls.autoRotateSpeed = 0.8;

  // ---------- each cup ----------
  const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0);
  const pixels = [];                              // in wiring order: a half's cups, the ones that hang inside, the other half's
  const seen = {};
  for (let k = 0; k < N; k++) {
    const d = V(B.dir[3 * k], B.dir[3 * k + 1], B.dir[3 * k + 2]), h = B.half[k], r = B.row[k];
    const key = h + '/' + r;
    seen[key] = (seen[key] || 0) + 1;
    pixels.push({ k, d, h, r, inside: r < 0, nth: seen[key], i: r < 0 ? k - NH : h * (k - NH - NI) + (1 - h) * k, q: new THREE.Quaternion().setFromUnitVectors(UP, d),
      lat: Math.asin(d.y), az: Math.atan2(d.x, d.z), seed: Math.abs(Math.sin(k * 127.1 + 3.7) * 43758.5453) % 1 });
  }

  // ---------- geometry: one cup, its base at 0 and its mouth up +y ----------
  const w = rim - 2;                              // the wall's radius under the lip
  const profile = [[0.01, 0], [base - 3, 0], [base, 2.5], [w, tall - lip], [rim, tall - lip], [rim, tall]];
  const cupGeo = new THREE.LatheGeometry(profile.map(p => new THREE.Vector2(...p)), 36);
  {                                               // how much of its pixel's light each part of the cup shows
    const y = cupGeo.attributes.position, c = new Float32Array(y.count * 3);
    for (let i = 0; i < y.count; i++) {
      const u = y.getY(i) / tall, v = u > 0.9 ? 0.34 : u < 0.05 ? 0.75 : 0.24 * (1 - u) ** 1.5 + 0.07;
      c.fill(v, 3 * i, 3 * i + 3);
    }
    cupGeo.setAttribute('color', new THREE.BufferAttribute(c, 3));
  }
  const add = { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false };
  const glassMat = new THREE.MeshPhongMaterial({ color: 0x2a3036, specular: 0x9fb0c0, shininess: 60, opacity: 0.22, side: THREE.DoubleSide, ...add });
  const glowMat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, ...add });
  const bulbMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const bodyMat = new THREE.MeshPhongMaterial({ color: 0x24211f, shininess: 20 });
  const bulbGeo = new THREE.SphereGeometry(6, 14, 10), bodyGeo = new THREE.CylinderGeometry(6, 6, 24, 12);
  const halo = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 64;
    const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = r; g.fillRect(0, 0, 64, 64);
    return new THREE.CanvasTexture(c);
  })();
  const label = n => {
    const c = document.createElement('canvas'); c.width = c.height = 64;
    const g = c.getContext('2d');
    g.fillStyle = 'rgba(11,10,9,.82)'; g.beginPath(); g.arc(32, 32, 30, 0, 7); g.fill();
    g.fillStyle = '#f2ebe2'; g.font = '600 32px system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(n, 32, 34);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), depthTest: false, fog: false, transparent: true }));
    s.scale.set(30, 30, 1); s.renderOrder = 5;
    return s;
  };

  scene.add(new THREE.AmbientLight(0xffffff, 0.35));
  const key = new THREE.DirectionalLight(0xaab8d8, 0.9); key.position.set(-500, 900, 700); scene.add(key);

  // ---------- two halves ----------
  const tint = new THREE.Color(), m4 = new THREE.Matrix4(), one = V(1, 1, 1);
  const halves = [0, 1].map(h => {
    const mine = pixels.filter(c => c.h === h), g = new THREE.Group();
    const inst = (geo, mat, n) => { const m = new THREE.InstancedMesh(geo, mat, n); m.frustumCulled = false; g.add(m); return m; };
    const glass = inst(cupGeo, glassMat, NH), glow = inst(cupGeo, glowMat, NH);
    const bulbs = inst(bulbGeo, bulbMat, NH), bodies = inst(bodyGeo, bodyMat, NH);
    mine.forEach((c, i) => {
      m4.compose(c.d.clone().multiplyScalar(B.baseAt), c.q, one);
      glass.setMatrixAt(i, m4); glow.setMatrixAt(i, m4);
      glow.setColorAt(i, tint.set(0));
    });
    for (let i = 0; i < NH; i++) bulbs.setColorAt(i, tint.set(0));
    const hg = new THREE.BufferGeometry();
    hg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NH * 3), 3));
    hg.setAttribute('color', new THREE.BufferAttribute(new Float32Array(NH * 3), 3));
    const halos = new THREE.Points(hg, new THREE.PointsMaterial({ size: 230, map: halo, vertexColors: true, opacity: 1, fog: false, ...add }));
    halos.frustumCulled = false; g.add(halos);
    // the wire, behind the pixels inside the ball; one stretch of tube per hop so it can stop at the chosen pixel
    const at = mine.map(c => c.d.clone().multiplyScalar(B.baseAt - 26));
    const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(at, false, 'centripetal'), (NH - 1) * 8, 2.6, 8),
      new THREE.MeshPhongMaterial({ color: 0x3f7bff, emissive: 0x16337a, shininess: 30 }));
    g.add(tube);
    const labels = mine.map(c => { const s = label(c.k + 1); g.add(s); return s; });
    scene.add(g);
    return { g, mine, glass, glow, bulbs, bodies, halos, tube, labels };
  });
  // ---------- the pixels inside: a loop of the string from one half's last cup to the other's first ----------
  const core = (() => {
    const g = new THREE.Group(), mine = pixels.filter(c => c.inside);
    const bulbs = mine.map(() => { const m = new THREE.Mesh(bulbGeo, new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false })); g.add(m); return m; });
    const halos = mine.map(() => {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, fog: false, ...add })); s.scale.setScalar(260); g.add(s); return s;
    });
    const tube = new THREE.Mesh(new THREE.BufferGeometry(), halves[0].tube.material); g.add(tube);
    const labels = mine.map(c => { const s = label(c.k + 1); g.add(s); return s; });
    scene.add(g);
    let was = null;
    const spread = gap => {                         // as the ball opens, the loop stretches with it
      if (gap === was) return;
      was = gap;
      const at = B.inside.map(([x, y, z], i) => V(x, y + gap * (2 * (i + 1) / (NI + 1) - 1), z));
      at.forEach((p, i) => { bulbs[i].position.copy(p); halos[i].position.copy(p); labels[i].position.copy(p).add(V(0, 24, 0)); });
      const end = (c, y) => c.d.clone().multiplyScalar(B.baseAt - 26).add(V(0, y, 0));
      const range = tube.geometry.drawRange.count;
      tube.geometry.dispose();
      tube.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([end(pixels[NH - 1], -gap), ...at, end(pixels[NH + NI], gap)], false, 'centripetal'), (NI + 1) * 8, 2.6, 8);
      tube.geometry.setDrawRange(0, range);
    };
    return { g, mine, bulbs, halos, tube, labels, spread };
  })();
  const labelOf = c => (c.inside ? core : halves[c.h]).labels[c.i];
  const ring = new THREE.Mesh(new THREE.TorusGeometry(rim, 1.8, 8, 48).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xff6a1f, fog: false }));

  // ---------- state ----------
  const S = { pat: reduce ? 'rows' : 'glitter', level: 1, open: 0, depth: B.pixel.lip_from_tip, k: 0, picked: false, view: 'ball' };

  const TIP = 7.8;                                // a bulb's middle to its tip
  function place() {                              // the pixels, for how far their tips stand in the cup
    for (const H of halves) {
      const p = H.halos.geometry.attributes.position;
      H.mine.forEach((c, i) => {
        const at = c.d.clone().multiplyScalar(B.baseAt + S.depth - TIP);
        H.bulbs.setMatrixAt(i, m4.compose(at, c.q, V(1, 1.3, 1)));
        H.bodies.setMatrixAt(i, m4.compose(at.clone().addScaledVector(c.d, -14), c.q, one));
        p.setXYZ(i, at.x, at.y, at.z);
      });
      H.bulbs.instanceMatrix.needsUpdate = H.bodies.instanceMatrix.needsUpdate = p.needsUpdate = true;
    }
  }

  // ---------- patterns: perceptual colour, 0..1, of pixel c at t seconds ----------
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  const ROWS = ['#ff3b2f', '#ffb02e', '#2fd05a', '#3f7bff'].map(hex);
  const GOLD = hex('#ffa826'), WARM = hex('#ffe9c8'), BLUE = hex('#2f5bff'), RED = hex('#ff2a1a'), EMBER = hex('#ff4a12'), GLOW = hex('#ff7a1e');
  const mul = (c, v) => [c[0] * v, c[1] * v, c[2] * v];
  const mix = (a, b, u) => [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * u);
  const hash = (a, b) => { const x = Math.sin(a * 91.7 + b * 47.3) * 43758.5453; return x - Math.floor(x); };
  const hue = h => [0, 2, 4].map(o => Math.min(1, Math.max(0, Math.abs(((h * 6 + o) % 6) - 3) - 1)));
  const PATS = {
    glitter: ['Glitter', (c, t) => {
      const s = t * 3 + c.seed * 9, n = Math.floor(s), f = s - n;      // each cup flashes on its own clock
      const flash = hash(c.k, n) > 0.72 ? Math.exp(-5 * f) : 0;
      return mix(mul(GOLD, 0.38 + 0.12 * Math.sin(t * 0.9 + c.seed * 6.3)), [1, 0.97, 0.9], flash);
    }],
    mirror: ['Mirror ball', (c, t) => {
      const a = Math.sin(3 * c.az - 1.5 * t + 4 * c.lat) * Math.sin(5 * c.lat + 0.7 * t), v = Math.max(0, a) ** 1.4;
      return mix(mul(BLUE, 0.28), hue((c.az / 6.2832 + t * 0.05 + 2) % 1).map(x => 0.35 + 0.65 * x), v);
    }],
    rainbow: ['Rainbow', (c, t) => mul(hue((c.az / 6.2832 + c.lat * 0.25 - t * 0.12 + 100) % 1), 0.85)],
    sweep: ['Sweep', (c, t) => {
      const n = Math.floor(t / 2.6), y = ((t / 2.6) % 1) * 2.8 - 1.4;
      return mul(ROWS[n % 4], 0.14 + 0.86 * Math.exp(-(((c.d.y - y) / 0.24) ** 2)));
    }],
    comet: ['Along the wire', (c, t) => {
      const head = (t * 18) % (N + 22), back = head - c.k;
      return c.k === 0 ? RED : mul(WARM, 0.08 + (back >= 0 ? 0.92 * Math.max(0, 1 - back / 14) ** 1.6 : 0));
    }],
    ember: ['Ember inside', (c, t) => c.inside ? mul(EMBER, 0.55 + 0.45 * Math.sin(t * 2.094)) : mul(BLUE, 0.28)],
    burst: ['Burst', (c, t) => {
      const u = t % 4;                                                // the inside swells and flashes, then the cups from pole to seam
      if (c.inside) return u < 1.6 ? mul(GLOW, (u / 1.6) ** 2) : mul([1, 1, 1], Math.exp(-(u - 1.6) * 2.5));
      const age = u - 1.6 - (B.rows.length - 1 - c.r) * 0.12;
      return age > 0 ? mul(mix(GOLD, [1, 0.97, 0.9], hash(c.k, Math.floor(t * 9)) > 0.85 ? 1 : 0), Math.exp(-age * 1.8)) : [0, 0, 0];
    }],
    inside: ['Inside only', c => c.inside ? WARM : [0, 0, 0]],
    rows: ['Rows', c => c.inside ? [1, 1, 1] : ROWS[c.r % 4]],
    test: ['R G B W test', (c, t) => [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1]][Math.floor(t / 1.5) % 4]],
    white: ['Full white', () => [1, 1, 1]],
    build: ['Build order', (c, t) => c.k < S.k ? mul(WARM, 0.45) : c.k > S.k ? [0, 0, 0] : reduce ? [1, 1, 1] : mul([1, 1, 1], 0.6 + 0.4 * Math.sin(t * 6))],
  };

  // ---------- controls ----------
  const press = (els, on) => els.forEach(b => b.setAttribute('aria-pressed', String(on(b))));
  const patBtns = Object.entries(PATS).map(([id, [name]]) => {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = name; b.dataset.pat = id; b.onclick = () => setPat(id);
    $('gb-pats').append(b);
    return b;
  });
  function setPat(id) { S.pat = id; press(patBtns, b => b.dataset.pat === id); paintSel(); }
  const slider = (id, show, set) => {
    const el = $(id), run = () => { set(+el.value); $(id + '-o').textContent = show(+el.value); };
    el.addEventListener('input', run); run();
  };
  slider('gb-level', v => v + '%', v => { S.level = v / 100; });
  slider('gb-open', v => v + ' mm', v => {
    camera.position.multiplyScalar((R + v * 0.45) / (R + S.open * 0.45));        // step back as it opens
    S.open = v;
  });
  slider('gb-depth', v => v + ' mm', v => { S.depth = v; place(); });
  $('gb-cups').addEventListener('change', e => halves.forEach(H => { H.glass.visible = H.glow.visible = e.target.checked; }));
  $('gb-wire').addEventListener('change', paintSel);

  $('gb-k').max = N;
  function choose(k, build) {
    S.k = Math.max(0, Math.min(N - 1, k)); S.picked = true;
    $('gb-k').value = S.k + 1;
    if (build) { $('gb-wire').checked = true; setPat('build'); face(pixels[S.k]); } else paintSel();
    // looking into one half, follow the wire across the seam to the other
    const c = pixels[S.k], want = c.inside ? S.view : HALF[c.h].toLowerCase();
    if ((S.view === 'top' || S.view === 'bottom') && S.view !== want) look(want);
  }
  function paintSel() {
    const c = pixels[S.k];
    const inside = S.view === 'top' || S.view === 'bottom';          // ring the end of the cup that faces the viewer
    if (c.inside) { ring.position.copy(core.bulbs[c.i].position); ring.quaternion.identity(); }
    else { ring.position.copy(c.d).multiplyScalar(inside ? B.baseAt : B.baseAt + tall); ring.quaternion.copy(c.q); }
    ring.scale.setScalar(c.inside ? 0.4 : inside ? base / rim : 1);
    ring.visible = S.picked || S.pat === 'build';
    (c.inside ? core : halves[c.h]).g.add(ring);
    core.g.visible = !inside || (c.inside && S.pat === 'build');     // looking into a half they'd hide the pole
    halves.forEach(x => x.labels.forEach((l, i) => l.position.copy(x.mine[i].d).multiplyScalar(B.baseAt + tall * 0.5)));
    pixels.forEach(x => {                                              // the chosen cup's number stands out
      const l = labelOf(x), on = ring.visible && x === c;
      l.material.color.set(on ? 0xff8a4a : 0xffffff); l.scale.setScalar(on ? 36 : 26); l.renderOrder = on ? 6 : 5;
    });
    const upto = first => S.pat !== 'build' ? NH + NI : Math.max(0, S.k - first);      // hops of wire shown from pixel `first`
    core.tube.visible = $('gb-wire').checked;
    core.tube.geometry.setDrawRange(0, Math.min(NI + 1, upto(NH - 1)) * 8 * 8 * 6);
    halves.forEach(x => {
      x.tube.visible = $('gb-wire').checked;
      x.tube.geometry.setDrawRange(0, Math.min(NH - 1, upto(x.mine[0].k)) * 8 * 8 * 6);
    });
    $('gb-where').textContent = `Pixel ${c.k + 1} of ${N}`;
    const where = c.inside ? `Hanging inside the ball, ${c.nth} of ${NI}.` : `${HALF[c.h]} half, row ${c.r + 1}${c.r === 0 ? ' (the seam)' : c.r === B.rows.length - 1 ? ' (the pole)' : ''}, cup ${c.nth} of ${B.rows[c.r]}.`;
    const ch = 3 * c.k + 1;
    const next = c.k === N - 1 ? 'The last one.' : `The next is ${Math.round(B.hops[c.k])} mm away${c.k === NH ? ', across the seam: the plug goes here' : ''}.`;
    $('gb-what').textContent = `${where} The ball's channels ${ch}–${ch + 2}. ${next}`;
  }
  $('gb-k').addEventListener('input', e => choose(+e.target.value - 1, true));
  $('gb-prev').addEventListener('click', () => choose(S.k - 1, true));
  $('gb-next').addEventListener('click', () => choose(S.k + 1, true));

  // ---------- camera ----------
  // Into a half: along the poles from its open side, the other half away. Turned as the wiring map is.
  const VIEWS = { ball: V(330, 260, 3.9 * R), pole: V(0, 4.1 * R, 8), top: V(0, -3.6 * R, 1), bottom: V(0, 3.6 * R, 1) };
  const viewBtns = [...fig.querySelectorAll('[data-view]')];
  let anim = null;
  function look(id) {
    S.view = id; controls.autoRotate = false;
    press(viewBtns, b => b.dataset.view === id);
    halves.forEach((H, h) => { H.g.visible = id === 'top' ? h === TOP : id === 'bottom' ? h !== TOP : true; });
    paintSel();
    const to = VIEWS[id].clone().multiplyScalar(fit() * (id === 'ball' ? (R + S.open * 0.45) / R : 1));
    if (reduce || id === 'top' || id === 'bottom') { anim = null; camera.position.copy(to); return; }
    anim = { from: new THREE.Spherical().setFromVector3(camera.position), to: new THREE.Spherical().setFromVector3(to), start: performance.now() };
  }
  function face(c) {                              // from outside, turn the ball so the chosen cup is in front
    if (c.inside || S.view === 'top' || S.view === 'bottom') return;
    S.view = 'ball'; press(viewBtns, b => b.dataset.view === 'ball'); controls.autoRotate = false;
    const from = new THREE.Spherical().setFromVector3(camera.position);
    const to = new THREE.Spherical(from.radius, Math.max(0.3, Math.min(Math.PI - 0.3, Math.PI / 2 - c.lat)), c.az);
    if (reduce) { anim = null; camera.position.setFromSpherical(to); } else anim = { from, to, start: performance.now() };
  }
  viewBtns.forEach(b => b.addEventListener('click', () => look(b.dataset.view)));
  const fit = () => Math.max(1, 1.15 / Math.max(0.4, stage.clientWidth / stage.clientHeight));     // farther back on a narrow screen

  function resize() {
    const cw = stage.clientWidth, ch = stage.clientHeight;
    if (!cw || !ch) return;
    renderer.setSize(cw, ch, false);
    camera.aspect = cw / ch; camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(stage); resize();
  camera.position.copy(VIEWS.ball).multiplyScalar(fit());

  // ---------- picking ----------
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  let down = null;
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; controls.autoRotate = false; anim = null; });
  canvas.addEventListener('wheel', () => { controls.autoRotate = false; anim = null; }, { passive: true });
  canvas.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(halves.filter(H => H.g.visible).map(H => H.glass), false)[0];
    if (hit) { const H = halves.find(x => x.glass === hit.object); choose(H.mine[hit.instanceId].k, false); }
  });

  // ---------- every frame ----------
  const col = new THREE.Color(), heart = new THREE.Color(), dirCam = V();
  let meter = 0, sum = 0, count = 0;
  function frame(now) {
    const t = now / 1000, pat = PATS[S.pat][1];
    if (anim) {
      const u = Math.min(1, (now - anim.start) / 700), e = 1 - (1 - u) ** 3, a = anim.from, b = anim.to;
      let dth = b.theta - a.theta; dth -= 2 * Math.PI * Math.round(dth / (2 * Math.PI));
      camera.position.setFromSphericalCoords(a.radius + (b.radius - a.radius) * e, a.phi + (b.phi - a.phi) * e, a.theta + dth * e);
      if (u >= 1) anim = null;
    }
    controls.update();
    const inside = S.view === 'top' || S.view === 'bottom', gap = inside ? 0 : S.open / 2;
    halves.forEach((H, h) => { H.g.position.y = h === TOP ? gap : -gap; });
    const dist = camera.position.length();
    scene.fog.near = dist - R * 0.6; scene.fog.far = dist + R * (inside ? 3 : 1.25) + gap;
    dirCam.copy(camera.position).normalize();
    core.spread(gap);
    let load = 0;
    const shown = c => {                            // a pixel's light on screen, added to the load
      const pwm = pat(c, t).map(v => Math.max(0, v) ** 2.2 * S.level);
      load += pwm[0] + pwm[1] + pwm[2];
      return col.setRGB(...pwm.map(v => v ** (1 / 2.2)));
    };
    heart.set(0);
    core.mine.forEach((c, i) => {
      shown(c);
      core.halos[i].material.color.copy(col).multiplyScalar(0.5);
      core.bulbs[i].material.color.copy(col).lerp(WHITE, 0.45 * Math.max(col.r, col.g, col.b)).addScalar(0.1);
      core.labels[i].visible = $('gb-nums').checked;
      heart.add(tint.copy(col).multiplyScalar(0.14 / NI));                // what reaches the cups from inside
    });
    for (const H of halves) {
      const hc = H.halos.geometry.attributes.color;
      H.mine.forEach((c, i) => {
        shown(c);
        const out = inside ? 0.8 : 0.5 + 1.3 * Math.max(0, c.d.dot(dirCam)) ** 1.5;      // a cup throws its light out of its mouth
        H.glow.setColorAt(i, tint.copy(col).add(heart).multiplyScalar(out));
        hc.setXYZ(i, col.r * out, col.g * out, col.b * out);
        H.bulbs.setColorAt(i, tint.copy(col).lerp(WHITE, 0.45 * Math.max(col.r, col.g, col.b)).addScalar(0.1));
        const l = H.labels[i];
        l.visible = $('gb-nums').checked && (inside || c.d.dot(dirCam) > 0.2);
      });
      H.glow.instanceColor.needsUpdate = H.bulbs.instanceColor.needsUpdate = hc.needsUpdate = true;
    }
    sum += load * MA / 1000; count++;
    if (now - meter > 250) {
      const full = N * 3 * MA / 1000, now1 = sum / count;
      $('gb-amps').textContent = now1.toFixed(1) + ' A';
      $('gb-full').textContent = full.toFixed(1) + ' A';
      $('gb-fuse').textContent = `One ball a port, behind its ${FUSE} A fuse, at the house's 80% brightness. All ${B.balls} balls: ${(B.balls * now1).toFixed(1)} A now, ${(B.balls * full).toFixed(1)} A at full white.`;
      meter = now; sum = count = 0;
    }
    renderer.render(scene, camera);
    if (onScreen) requestAnimationFrame(frame); else running = false;
  }
  const WHITE = new THREE.Color(1, 1, 1);
  let onScreen = true, running = true;
  new IntersectionObserver(([e]) => {
    onScreen = e.isIntersecting;
    if (onScreen && !running) { running = true; requestAnimationFrame(frame); }
  }).observe(stage);
  setPat(S.pat);
  requestAnimationFrame(frame);
}
})();

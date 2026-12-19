/* The glitter ball in 3D: 82 clear cups, each lit by its pixel, to turn, open and step through as it's built. The cups'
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
  const N = B.half.length, HALF = B.halves, TOP = HALF.indexOf('Top'), NH = N / 2;     // halves in wiring order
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
  const cups = [];
  const seen = {};
  for (let k = 0; k < N; k++) {
    const d = V(B.dir[3 * k], B.dir[3 * k + 1], B.dir[3 * k + 2]), h = B.half[k], r = B.row[k];
    const key = h + '/' + r;
    seen[key] = (seen[key] || 0) + 1;
    cups.push({ k, d, h, r, nth: seen[key], i: k - h * NH, q: new THREE.Quaternion().setFromUnitVectors(UP, d),
      lat: Math.asin(d.y), az: Math.atan2(d.x, d.z), side: V(0, 1, 0).cross(d).normalize(), seed: Math.abs(Math.sin(k * 127.1 + 3.7) * 43758.5453) % 1 });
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
    const mine = cups.filter(c => c.h === h), g = new THREE.Group();
    const inst = (geo, mat, n) => { const m = new THREE.InstancedMesh(geo, mat, n); m.frustumCulled = false; g.add(m); return m; };
    const glass = inst(cupGeo, glassMat, NH), glow = inst(cupGeo, glowMat, NH);
    const bulbs = inst(bulbGeo, bulbMat, 2 * NH), bodies = inst(bodyGeo, bodyMat, 2 * NH);
    mine.forEach((c, i) => {
      m4.compose(c.d.clone().multiplyScalar(B.baseAt), c.q, one);
      glass.setMatrixAt(i, m4); glow.setMatrixAt(i, m4);
      glow.setColorAt(i, tint.set(0));
    });
    for (let i = 0; i < 2 * NH; i++) bulbs.setColorAt(i, tint.set(0));
    const hg = new THREE.BufferGeometry();
    hg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(2 * NH * 3), 3));
    hg.setAttribute('color', new THREE.BufferAttribute(new Float32Array(2 * NH * 3), 3));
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
  const ring = new THREE.Mesh(new THREE.TorusGeometry(rim, 1.8, 8, 48).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xff6a1f, fog: false }));

  // ---------- state ----------
  const S = { pat: reduce ? 'rows' : 'glitter', level: 1, open: 0, depth: B.pixel.lip_from_tip, per: 1, k: 0, picked: false, view: 'ball' };

  const TIP = 7.8;                                // a bulb's middle to its tip
  function place() {                              // the pixels, for how far their tips stand in the cup and how many a cup
    for (const H of halves) {
      const p = H.halos.geometry.attributes.position;
      H.mine.forEach((c, i) => {
        for (let j = 0; j < 2; j++) {
          const n = 2 * i + j, off = S.per === 2 ? (j ? 13 : -13) : 0, size = j < S.per ? 1 : 0;
          const at = c.d.clone().multiplyScalar(B.baseAt + S.depth - TIP).addScaledVector(c.side, off);
          H.bulbs.setMatrixAt(n, m4.compose(at, c.q, V(size, size * 1.3, size)));
          H.bodies.setMatrixAt(n, m4.compose(at.clone().addScaledVector(c.d, -14), c.q, V(size, size, size)));
          p.setXYZ(n, at.x, at.y, at.z);
        }
      });
      H.bulbs.instanceMatrix.needsUpdate = H.bodies.instanceMatrix.needsUpdate = p.needsUpdate = true;
      H.halos.geometry.setDrawRange(0, 2 * NH);
    }
  }

  // ---------- patterns: perceptual colour, 0..1, of cup c at t seconds ----------
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  const ROWS = ['#ff3b2f', '#ffb02e', '#2fd05a', '#3f7bff'].map(hex);
  const GOLD = hex('#ffa826'), WARM = hex('#ffe9c8'), BLUE = hex('#2f5bff'), RED = hex('#ff2a1a');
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
    rows: ['Rows', c => ROWS[c.r % 4]],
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
  const perBtns = [...fig.querySelectorAll('[data-per]')];
  perBtns.forEach(b => b.addEventListener('click', () => { S.per = +b.dataset.per; press(perBtns, x => x === b); place(); paintSel(); }));
  $('gb-cups').addEventListener('change', e => halves.forEach(H => { H.glass.visible = H.glow.visible = e.target.checked; }));
  $('gb-wire').addEventListener('change', paintSel);

  $('gb-k').max = N;
  function choose(k, build) {
    S.k = Math.max(0, Math.min(N - 1, k)); S.picked = true;
    $('gb-k').value = S.k + 1;
    if (build) { $('gb-wire').checked = true; setPat('build'); face(cups[S.k]); } else paintSel();
    // looking into one half, follow the wire across the seam to the other
    const want = HALF[cups[S.k].h].toLowerCase();
    if ((S.view === 'top' || S.view === 'bottom') && S.view !== want) look(want);
  }
  function paintSel() {
    const c = cups[S.k], H = halves[c.h];
    const inside = S.view === 'top' || S.view === 'bottom';          // ring the end of the cup that faces the viewer
    ring.position.copy(c.d).multiplyScalar(inside ? B.baseAt : B.baseAt + tall); ring.quaternion.copy(c.q);
    ring.scale.setScalar(inside ? base / rim : 1);
    ring.visible = S.picked || S.pat === 'build';
    H.g.add(ring);
    halves.forEach(x => x.labels.forEach((l, i) => l.position.copy(x.mine[i].d).multiplyScalar(B.baseAt + tall * 0.5)));
    cups.forEach(x => {                                              // the chosen cup's number stands out
      const l = halves[x.h].labels[x.i], on = ring.visible && x === c;
      l.material.color.set(on ? 0xff8a4a : 0xffffff); l.scale.setScalar(on ? 36 : 26); l.renderOrder = on ? 6 : 5;
    });
    halves.forEach((x, h) => {
      x.tube.visible = $('gb-wire').checked;
      const hops = S.pat !== 'build' ? NH - 1 : h < c.h ? NH - 1 : h > c.h ? 0 : c.i;
      x.tube.geometry.setDrawRange(0, hops * 8 * 8 * 6);
    });
    $('gb-where').textContent = `Cup ${c.k + 1} of ${N}`;
    const where = `${HALF[c.h]} half, row ${c.r + 1}${c.r === 0 ? ' (the seam)' : c.r === B.rows.length - 1 ? ' (the pole)' : ''}, cup ${c.nth} of ${B.rows[c.r]}.`;
    const ch = 3 * S.per * c.k + 1;
    const next = c.k === N - 1 ? 'The last one.' : `The next is ${Math.round(B.hops[c.k])} mm away${c.k === NH - 1 ? ', across the seam: the plug goes here' : ''}.`;
    $('gb-what').textContent = `${where} The ball's channels ${ch}–${ch + 3 * S.per - 1}. ${next}`;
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
    if (S.view === 'top' || S.view === 'bottom') return;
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
  const col = new THREE.Color(), dirCam = V();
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
    let load = 0;
    for (const H of halves) {
      const hc = H.halos.geometry.attributes.color;
      H.mine.forEach((c, i) => {
        const p = pat(c, t), pwm = p.map(v => Math.max(0, v) ** 2.2 * S.level);
        load += pwm[0] + pwm[1] + pwm[2];
        col.setRGB(...pwm.map(v => v ** (1 / 2.2)));
        const out = inside ? 0.8 : 0.5 + 1.3 * Math.max(0, c.d.dot(dirCam)) ** 1.5;      // a cup throws its light out of its mouth
        H.glow.setColorAt(i, tint.copy(col).multiplyScalar(out));
        for (let j = 0; j < 2; j++) {
          hc.setXYZ(2 * i + j, ...(j < S.per ? [col.r * out, col.g * out, col.b * out] : [0, 0, 0]));
          H.bulbs.setColorAt(2 * i + j, tint.copy(col).lerp(WHITE, 0.45 * Math.max(col.r, col.g, col.b)).addScalar(0.1));
        }
        const l = H.labels[i];
        l.visible = $('gb-nums').checked && (inside || c.d.dot(dirCam) > 0.2);
      });
      H.glow.instanceColor.needsUpdate = H.bulbs.instanceColor.needsUpdate = hc.needsUpdate = true;
    }
    sum += load * MA * S.per / 1000; count++;
    if (now - meter > 250) {
      const full = N * 3 * MA * S.per / 1000;
      $('gb-amps').textContent = (sum / count).toFixed(1) + ' A';
      $('gb-full').textContent = full.toFixed(1) + ' A';
      $('gb-fuse').textContent = full > FUSE ? `Over a port's ${FUSE} A fuse at full white: it would need two ports, or power fed in separately.`
        : `A port's fuse is ${FUSE} A. At the house's 80% brightness.`;
      $('gb-fuse').classList.toggle('over', full > FUSE);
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

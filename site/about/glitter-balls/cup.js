/* One cup in 3D, with the holes made in it before it goes in the ball: the pixel's, the drains and the zip ties'. Sizes
   come from glitter-ball.json, by way of the build. Model space is mm: the base at y = 0, outside down, the mouth up. */
(() => {
  const fig = document.getElementById('cup3d');
  if (!fig) return;
  const $ = id => document.getElementById(id);
  glitterFigure(fig, draw, () => { $('gc-note').textContent = 'The 3D model did not load. Reload the page to try again.'; });

function draw(B) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rim = B.cup.rim / 2, base = B.cup.base / 2, tall = B.cup.height, lip = B.cup.lip, w = rim - 2;   // w: the wall, under the lip
  const { pixel, drain, tie, ties, drainAt } = B.holes, tip = B.pixel.lip_from_tip, body = B.pixel.diameter / 2 - 0.05;
  const css = getComputedStyle(fig), C = n => css.getPropertyValue('--' + n).trim();
  const V = (x, y, z) => new THREE.Vector3(x, y, z);

  const stage = $('gc-stage'), canvas = $('gc-c');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x080706);
  const camera = new THREE.PerspectiveCamera(32, 1, 2, 3000);
  const controls = new THREE.OrbitControls(camera, canvas);
  controls.enableDamping = true; controls.dampingFactor = 0.08; controls.enablePan = false;
  controls.minDistance = 60; controls.maxDistance = 900;
  controls.autoRotate = !reduce; controls.autoRotateSpeed = 0.8;
  scene.add(new THREE.AmbientLight(0xffffff, 0.5));
  const sun = new THREE.DirectionalLight(0xffffff, 0.8); sun.position.set(120, 200, 260); scene.add(sun);

  // ---------- the cup: clear plastic, brightest where it's seen edge on, lit by the pixel ----------
  const U = { glow: { value: new THREE.Color() }, cut: { value: 0 }, tip: { value: tip } };
  const clear = new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec3 n, v, p;
      void main() { p = position; vec4 m = modelViewMatrix * vec4(position, 1.); n = normalMatrix * normal; v = -m.xyz; gl_Position = projectionMatrix * m; }`,
    fragmentShader: `uniform vec3 glow; uniform float cut, tip; varying vec3 n, v, p;
      void main() {
        if (cut > .5 && p.z > 0.) discard;
        float f = pow(1. - abs(dot(normalize(n), normalize(v))), 2.2), d = distance(p, vec3(0., tip, 0.)) / 24.;
        gl_FragColor = vec4(vec3(.55, .66, .76) * (.075 + .6 * f) + glow * (.3 + .7 * f) * .8 / (1. + d * d), 1.);
      }`,
  });
  const cup = new THREE.Group(); scene.add(cup);
  const part = (geo, mat = clear, to = cup) => { const m = new THREE.Mesh(geo, mat); to.add(m); return m; };
  const lathe = pts => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), 96);
  const around = [...Array(drain.count).keys()].map(i => (i + 0.5) * 2 * Math.PI / drain.count);     // the drains, off the cutaway's line
  const floor = drained => {                                        // the base, with its holes really cut
    const s = new THREE.Shape().absarc(0, 0, base - 1, 0, 2 * Math.PI);
    const cutOut = (x, y, d) => s.holes.push(new THREE.Path().absarc(x, y, d / 2, 0, 2 * Math.PI, true));
    cutOut(0, 0, pixel.diameter);
    if (drained) around.forEach(a => cutOut(drainAt * Math.sin(a), drainAt * Math.cos(a), drain.diameter));
    return part(new THREE.ShapeGeometry(s, 48).rotateX(Math.PI / 2));
  };
  const floors = [floor(false), floor(true)];
  // the wall, with a band just under the lip that has the zip ties' holes: a small piece round each, plain between
  const slope = (w - base) / (tall - lip - 1), wallAt = y => base + slope * (y - 1), BAND = 6, tieY = tall - lip - BAND / 2;
  const pitch = 2 * Math.PI / ties, half = 3 / wallAt(tieY), low = tall - lip - BAND;      // evenly spaced here, by eye on a real cup
  part(lathe([[base - 1, 0], [base - 0.3, 0.3], [base, 1], [wallAt(low), low]]));
  part(lathe([[w, tall - lip], [rim, tall - lip]]));
  part(new THREE.CylinderGeometry(rim, rim, lip, 96, 1, true).translate(0, tall - lip / 2, 0));
  for (let i = 0; i < ties; i++) {
    const s = new THREE.Shape([[-3, 0], [3, 0], [3, BAND], [-3, BAND]].map(p => new THREE.Vector2(...p)));
    s.holes.push(new THREE.Path().absarc(0, BAND / 2, tie.diameter / 2, 0, 2 * Math.PI, true));
    const g = new THREE.ShapeGeometry(s, 16), p = g.attributes.position, n = g.attributes.normal;
    for (let j = 0; j < p.count; j++) {
      const a = i * pitch + p.getX(j) / wallAt(tieY), y = low + p.getY(j), r = wallAt(y);
      p.setXYZ(j, r * Math.sin(a), y, r * Math.cos(a)); n.setXYZ(j, Math.sin(a), -slope, Math.cos(a));
    }
    part(g);
    part(new THREE.LatheGeometry([[wallAt(low), low], [w, tall - lip]].map(p => new THREE.Vector2(...p)), 12, i * pitch + half, pitch - 2 * half));
  }

  // ---------- each hole's edge, in its colour ----------
  const solid = c => new THREE.MeshBasicMaterial({ color: new THREE.Color(c) });
  const edge = (r, t, mat, to) => part(new THREE.TorusGeometry(r, t, 10, 48), mat, to);
  edge(pixel.diameter / 2, 0.45, solid(C('hole')), cup).rotation.x = Math.PI / 2;
  const drains = new THREE.Group(), drainMat = solid(C('drain')), tieMat = solid(C('tie')); cup.add(drains);
  around.forEach(a => {
    const m = edge(drain.diameter / 2, 0.35, drainMat, drains); m.rotation.x = Math.PI / 2; m.position.set(drainAt * Math.sin(a), 0, drainAt * Math.cos(a));
  });
  const front = drains.children.filter(m => m.position.z > 0);       // gone with the front half in the cutaway
  const tieAt = i => V(wallAt(tieY) * Math.sin(i * pitch), tieY, wallAt(tieY) * Math.cos(i * pitch));
  for (let i = 0; i < ties; i++) { const m = edge(tie.diameter / 2, 0.3, tieMat, cup); m.position.copy(tieAt(i)); m.rotation.set(Math.atan(slope), i * pitch, 0, 'YXZ'); }

  // ---------- the cut edge, for the cutaway ----------
  const section = new THREE.Group(); scene.add(section);
  const line = (a, b, r, mat, to) => {
    const d = b.clone().sub(a), m = part(new THREE.CylinderGeometry(r, r, d.length(), 8), mat, to);
    m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
  };
  const cutMat = solid('#9fb4c4'), outline = [[pixel.diameter / 2, 0], [base - 1, 0], [base, 1], [w, tall - lip], [rim, tall - lip], [rim, tall]];
  for (const side of [-1, 1]) outline.slice(1).forEach((p, i) => line(V(side * outline[i][0], outline[i][1], 0), V(side * p[0], p[1], 0), 0.4, cutMat, section));

  // ---------- the pixel, snapped in: the base sits in the channel between its two lips ----------
  const px = new THREE.Group(); scene.add(px);
  const lens = new THREE.MeshPhongMaterial({ color: 0xd8d4cc, shininess: 60, transparent: true, opacity: 0.92 }), back = new THREE.MeshPhongMaterial({ color: 0x8d8a86, shininess: 30 });
  part(new THREE.CylinderGeometry(body, body, tip - body, 32, 1, true).translate(0, (tip - body) / 2, 0), lens, px);
  part(new THREE.SphereGeometry(body, 32, 16, 0, 2 * Math.PI, 0, Math.PI / 2).translate(0, tip - body, 0), lens, px);
  const lipMat = new THREE.MeshPhongMaterial({ color: 0xb9b5ae, shininess: 30 });
  part(new THREE.CylinderGeometry(body + 0.3, body + 1.1, 1.2, 32).translate(0, 1.2, 0), lipMat, px);        // the one that snaps through
  part(new THREE.CylinderGeometry(body + 1.3, body + 1.3, 1.2, 32).translate(0, -1.2, 0), lipMat, px);
  part(new THREE.CylinderGeometry(body, body, 18, 32).translate(0, -10.3, 0), back, px);
  for (const s of [-1, 1]) part(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(s * 2.5, -18, 0), V(s * 4, -27, 0), V(s * 16, -33, 0), V(s * 34, -34, 0)]), 30, 1.8, 10),
    new THREE.MeshPhongMaterial({ color: 0x3a3836, shininess: 30 }), px);
  const halo = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 64;
    const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    r.addColorStop(0, 'rgba(255,255,255,.8)'); r.addColorStop(0.3, 'rgba(255,255,255,.22)'); r.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = r; g.fillRect(0, 0, 64, 64);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), color: 0xb87a30, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending }));
    s.scale.set(95, 95, 1); s.position.y = tip - 4; px.add(s);
    return s;
  })();

  // ---------- dimensions: lines that turn to face the viewer, and a label on each ----------
  const dims = new THREE.Group(), dimMat = solid('#8d857b'); scene.add(dims);
  const dim = (a, b, tick) => {
    const g = new THREE.Group(), t = tick === 'x' ? V(2, 0, 0) : V(0, 2, 0); dims.add(g);
    line(a, b, 0.22, dimMat, g);
    for (const e of [a, b]) line(e.clone().sub(t), e.clone().add(t), 0.22, dimMat, g);
    return g;
  };
  const mm = v => +v.toFixed(1) + ' mm';
  const D = {
    rim: dim(V(-rim, tall + 7, 0), V(rim, tall + 7, 0)), base: dim(V(-base, -46, 0), V(base, -46, 0)),
    tall: dim(V(rim + 8, 0, 0), V(rim + 8, tall, 0), 'x'), tip: dim(V(11, 0, 0), V(11, tip, 0), 'x'),
  };
  const facing = p => dims.localToWorld(p.clone());
  const TAGS = {
    rim: [() => facing(V(0, tall + 9, 0)), mm(2 * rim)], base: [() => facing(V(0, -44, 0)), mm(2 * base)],
    tall: [() => facing(V(rim + 10, tall / 2, 0)), mm(tall)], tip: [() => facing(V(19, tip / 2 - 1, 0)), mm(tip)],
    hole: [() => V(0, 0, 0), mm(pixel.diameter), 'hole'],
    drain: [() => V(drainAt * Math.sin(around[0]), 0, drainAt * Math.cos(around[0])), `${mm(drain.diameter)} × ${drain.count}`, 'drain'],
    tie: [() => tieAt(0), mm(tie.diameter), 'tie'], gap: [() => V(w * Math.sin(pitch / 2), tieY - 12, w * Math.cos(pitch / 2)), 'roughly 1 inch, by eye', 'tie'],
  };
  const tags = Object.fromEntries(Object.entries(TAGS).map(([id, [at, text, c]]) => {
    const el = document.createElement('span');
    el.className = 'bx-tag gb-tag'; el.textContent = text; if (c) el.style.setProperty('--c', `var(--${c})`);
    $('gc-tags').append(el);
    return [id, { el, at }];
  }));

  // ---------- views ----------
  const VIEWS = {
    cup: { from: [125, 105, 250], at: [0, 20, 0], show: ['rim', 'base', 'tall'], pixel: true },
    hole: { from: [0, 30, 120], at: [2, -2, 0], show: ['tip'], pixel: true, cut: true },
    drain: { from: [10, -165, 40], at: [0, 12, 0], show: ['hole', 'drain'], pixel: false },
    tie: { from: [24, 130, 170], at: [0, tall - 18, 10], show: ['tie', 'gap'], pixel: true },
  };
  const btns = [...fig.querySelectorAll('[data-view]')], cards = [...fig.querySelectorAll('[data-hole]')];
  const S = { view: 'cup' };
  let anim = null;
  const fit = () => Math.max(1, 1.05 / Math.max(0.4, stage.clientWidth / stage.clientHeight));      // farther back on a narrow screen
  function paint() {
    px.visible = $('gc-pixel').checked; U.glow.value.set(px.visible ? 0xffa030 : 0x000000);
    const top = $('gc-top').checked;
    floors[0].visible = !top; floors[1].visible = drains.visible = top;
    const v = VIEWS[S.view];
    U.cut.value = v.cut ? 1 : 0; section.visible = !!v.cut; front.forEach(m => { m.visible = !v.cut; });
    for (const id in D) D[id].visible = v.show.includes(id) && (id !== 'tip' || px.visible);
    for (const id in tags) tags[id].el.hidden = !(v.show.includes(id) && (id !== 'drain' || top) && (id !== 'tip' || px.visible));
  }
  function look(id) {
    S.view = id; controls.autoRotate = false;
    btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.view === id)));
    cards.forEach(c => c.classList.toggle('on', c.dataset.hole === id || VIEWS[id].show.includes(c.dataset.hole)));
    const v = VIEWS[id], at = V(...v.at), to = V(...v.from).sub(at).multiplyScalar(fit()).add(at);
    $('gc-pixel').checked = v.pixel;
    if (id === 'drain') $('gc-top').checked = true;
    paint();
    if (reduce) { camera.position.copy(to); controls.target.copy(at); return; }
    anim = { p0: camera.position.clone(), t0: controls.target.clone(), to, at, start: performance.now() };
  }
  btns.forEach(b => b.addEventListener('click', () => look(b.dataset.view)));
  for (const id of ['gc-pixel', 'gc-top']) $(id).addEventListener('change', paint);
  const stop = () => { controls.autoRotate = false; anim = null; };
  canvas.addEventListener('pointerdown', stop);
  canvas.addEventListener('wheel', stop, { passive: true });

  function resize() {
    const cw = stage.clientWidth, ch = stage.clientHeight;
    if (!cw || !ch) return;
    renderer.setSize(cw, ch, false); camera.aspect = cw / ch; camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(stage); resize();
  controls.target.set(...VIEWS.cup.at);
  camera.position.set(...VIEWS.cup.from).sub(controls.target).multiplyScalar(fit()).add(controls.target);
  paint();

  const at = V();
  function frame(now) {
    if (anim) {
      const u = Math.min(1, (now - anim.start) / 700), e = 1 - (1 - u) ** 3;
      controls.target.lerpVectors(anim.t0, anim.at, e);
      // round the cup, not through it: turn the direction and change the distance
      const a = new THREE.Spherical().setFromVector3(anim.p0.clone().sub(anim.t0)), b = new THREE.Spherical().setFromVector3(anim.to.clone().sub(anim.at));
      let turn = b.theta - a.theta; turn -= 2 * Math.PI * Math.round(turn / (2 * Math.PI));
      camera.position.setFromSphericalCoords(a.radius + (b.radius - a.radius) * e, a.phi + (b.phi - a.phi) * e, a.theta + turn * e).add(controls.target);
      if (u >= 1) anim = null;
    }
    controls.update();
    dims.rotation.y = Math.atan2(camera.position.x - controls.target.x, camera.position.z - controls.target.z); dims.updateMatrixWorld();
    renderer.render(scene, camera);
    for (const id in tags) {
      const { el, at: where } = tags[id];
      if (el.hidden) continue;
      at.copy(where()).project(camera);
      el.style.left = (at.x + 1) / 2 * stage.clientWidth + 'px'; el.style.top = (1 - at.y) / 2 * stage.clientHeight - 8 + 'px';
    }
    if (onScreen) requestAnimationFrame(frame); else running = false;
  }
  let onScreen = true, running = true;
  new IntersectionObserver(([e]) => {
    onScreen = e.isIntersecting;
    if (onScreen && !running) { running = true; requestAnimationFrame(frame); }
  }).observe(stage);
  requestAnimationFrame(frame);
}
})();

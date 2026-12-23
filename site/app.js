(async function () {
  const $ = (id) => document.getElementById(id);
  const status = $('status');
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const CACHE_SIZE = 4;           // decoded sequences kept in memory (night loops are ~9 MB each)
  // Google Analytics events; a blocked or missing gtag never breaks the page
  const track = (name, params = {}) => { try { if (window.gtag) gtag('event', name, params); } catch (e) { /* analytics blocked */ } };
  // Every page is static HTML from the build. The library page (#groups) lists every sequence here, with filters;
  // a set, occasion or sequence page has its rows in the HTML (.list .item[data-id]) and the player plays them.
  const R = (p) => '/' + p;      // catalog paths are relative to the site's root; pages sit at any depth
  const FRESH = { cache: 'no-cache' };  // the data changes with every release: always revalidate (Pages caches 10 min)
  const page = document.querySelector('[data-home]');
  const isLibrary = !!$('groups');

  let CAT;
  try {
    CAT = await (await fetch(R('data/catalog.json'), FRESH)).json();
  } catch (e) {
    status.textContent = 'Could not load the sequence catalog. Reload the page to try again.';
    return;
  }
  const occasion = Object.fromEntries(CAT.occasions.map((o) => [o.id, o]));
  const playlist = Object.fromEntries(CAT.occasions.flatMap((o) => (o.playlists || []).map((p) => [p.id, p])));
  // an occasion shows its playlists by name when it has more than one, or when its one isn't its own
  const named = (o) => (o.playlists || []).length > 1 || (o.playlists || []).some((p) => p.id !== o.id);
  // Start the list at the next holiday (a holiday stays first through the day after it); undated ones last.
  {
    const d = new Date(Date.now() - 864e5);
    const today = `${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    const key = (o) => !o.date ? '2' : (o.date >= today ? '0' : '1') + o.date;
    CAT.occasions.sort((a, b) => key(a).localeCompare(key(b)));
  }

  // ---------- scene ----------
  const canvas = $('view');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x060504);
  const camera = new THREE.PerspectiveCamera(38, 16 / 9, 10, 40000);
  const ambient = new THREE.AmbientLight(0x2c3038, 0.55);
  scene.add(ambient);
  const moon = new THREE.DirectionalLight(0x7f90b8, 0.32);
  moon.position.set(-0.6, 1.4, 0.8);
  scene.add(moon);

  function glowTexture(stops) {
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const g = c.getContext('2d');
    const grad = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    stops.forEach(([o, a]) => grad.addColorStop(o, `rgba(255,255,255,${a})`));
    g.fillStyle = grad;
    g.fillRect(0, 0, 64, 64);
    return new THREE.CanvasTexture(c);
  }
  const GLOWS = [
    [150, glowTexture([[0, 0.5], [0.25, 0.18], [1, 0]]), 0.22],
    [40, glowTexture([[0, 1], [0.35, 0.35], [1, 0]]), 0.55],
    [8, glowTexture([[0, 1], [0.6, 0.9], [1, 0]]), 1],
  ];

  // Everything that depends on the home's layout lives in `H`, rebuilt when the home changes.
  let H = null;
  const target = new THREE.Vector3();
  const VIEWS = { street: { az: 0, el: 0.16, dist: 1.43 }, corner: { az: -0.62, el: 0.34, dist: 1.35 }, above: { az: 0, el: 1.4, dist: 1.55 } };

  function buildHouse(home, layout) {
    if (H) {
      scene.remove(H.group);
      H.group.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
    }
    const P = layout.pixels, N = P.length / 3;
    const group = new THREE.Group();
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, ySum = 0;
    for (let k = 0; k < N; k++) {
      x0 = Math.min(x0, P[k*3]); x1 = Math.max(x1, P[k*3]);
      z0 = Math.min(z0, P[k*3+2]); z1 = Math.max(z1, P[k*3+2]);
      ySum += P[k*3+1];
    }
    const span = Math.max(x1 - x0, z1 - z0, 1);
    target.set((x0 + x1) / 2, ySum / N - 40 * span / 1224, (z0 + z1) / 2 - 0.08 * (z1 - z0));
    scene.fog = new THREE.Fog(0x060504, 2.1 * span, 5.3 * span);

    const ground = new THREE.Mesh(new THREE.PlaneGeometry(span * 8, span * 8), new THREE.MeshLambertMaterial({ color: 0x0d0c0b }));
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(target.x, 0, target.z);
    group.add(ground);
    if (layout.meshVerts.length) {
      const hg = new THREE.BufferGeometry();
      hg.setAttribute('position', new THREE.Float32BufferAttribute(layout.meshVerts, 3));
      hg.setIndex(layout.meshTris);
      const geo = hg.toNonIndexed();
      geo.computeVertexNormals();
      group.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: 0x2b2521, side: THREE.DoubleSide })));
    }

    // light spill: one point light per run of pixels, coloured by that run's average
    const runs = [];
    let start = 0;
    for (let k = 1; k <= N; k++) {
      const gap = k === N ? Infinity : Math.hypot(P[k*3]-P[k*3-3], P[k*3+1]-P[k*3-2], P[k*3+2]-P[k*3-1]);
      if (gap > 30) {
        const mid = Math.floor((start + k - 1) / 2);
        const light = new THREE.PointLight(0x000000, 0, 650 * span / 1224, 1.4);
        light.position.set(P[mid*3], P[mid*3+1] - 25, P[mid*3+2] + 40);
        group.add(light);
        runs.push({ start, end: k, light });
        start = k;
      }
    }
    const pixelGeo = new THREE.BufferGeometry();
    pixelGeo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    const colors = new Float32Array(N * 3);
    pixelGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    for (const [size, map, opacity] of GLOWS) {
      const p = new THREE.Points(pixelGeo, new THREE.PointsMaterial({ size, map, vertexColors: true, transparent: true,
        opacity, blending: THREE.AdditiveBlending, depthWrite: false }));
      p.renderOrder = 2;
      group.add(p);
    }
    const offGeo = new THREE.BufferGeometry();
    offGeo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    group.add(new THREE.Points(offGeo, new THREE.PointsMaterial({ size: 3, color: 0x3a332c, transparent: true, opacity: 0.6, depthWrite: false })));
    const balls = layout.balls && layout.balls.places.length ? buildBalls(layout.balls, group) : null;
    scene.add(group);
    H = { home, N, channels: (N + (balls ? balls.count : 0)) * 3, span, group, runs, pixelGeo, colors, balls };
  }

  // The glitter balls, to scale where they hang. Their pixels follow the house's in every frame.
  function buildBalls(B, group) {
    const n = B.pixels.length / 3, pos = [], rims = [], lines = [];
    const v = (a, k) => new THREE.Vector3(a[k*3], a[k*3+1], a[k*3+2]);
    for (const p of B.places) {
      const at = new THREE.Vector3(...p.at);
      for (let k = 0; k < n; k++) pos.push(...v(B.pixels, k).add(at).toArray());
      for (let k = 0; k < B.dir.length / 3; k++) {            // each cup's rim
        const d = v(B.dir, k), a = new THREE.Vector3(0, 1, 0).cross(d).normalize(), b = d.clone().cross(a);
        const edge = (i) => d.clone().multiplyScalar(B.rimAt).addScaledVector(a, B.rim * Math.cos(i * Math.PI / 8))
          .addScaledVector(b, B.rim * Math.sin(i * Math.PI / 8)).add(at).toArray();
        for (let i = 0; i < 16; i++) rims.push(...edge(i), ...edge(i + 1));
      }
      if (p.hung) lines.push(...p.eaves, p.at[0], p.at[1] + B.radius, p.at[2]);
      else lines.push(p.at[0], p.at[1] + B.radius, p.at[2], p.at[0], p.at[1] + B.radius * 3, p.at[2]);   // up to a branch
    }
    const segments = (a, color, opacity) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3));
      group.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false })));
    };
    segments(rims, 0xb98a3c, 0.35);
    segments(lines, 0x8a8078, 0.8);
    const geo = new THREE.BufferGeometry(), count = pos.length / 3, colors = new Float32Array(count * 3);
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    for (const [size, map, opacity] of [[16, GLOWS[1][1], 0.45], [5, GLOWS[2][1], 1]]) {
      const p = new THREE.Points(geo, new THREE.PointsMaterial({ size, map, vertexColors: true, transparent: true, opacity,
        blending: THREE.AdditiveBlending, depthWrite: false }));
      p.renderOrder = 2;
      group.add(p);
    }
    return { geo, colors, count };
  }

  function paintBalls(d, base) {
    const { geo, colors, count } = H.balls;
    for (let i = 0, j = base + H.N * 3; i < count * 3; i++, j++) colors[i] = gammaLUT[d[j]];
    geo.attributes.color.needsUpdate = true;
  }

  // ---------- camera ----------
  const cam = { ...VIEWS.street };
  let goal = null;
  function placeCamera() {
    // narrow (portrait) stages pull back so the whole roofline still fits across
    const d = cam.dist * H.span * Math.max(1, (16 / 9) / camera.aspect);
    const c = Math.cos(cam.el);
    camera.position.set(target.x + d * c * Math.sin(cam.az), target.y + d * Math.sin(cam.el), target.z + d * c * Math.cos(cam.az));
    camera.lookAt(target);
  }
  const viewButtons = document.querySelectorAll('.views button');
  function setView(name) {
    goal = { ...VIEWS[name] };
    if (reduceMotion) { Object.assign(cam, goal); goal = null; }
    viewButtons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.view === name)));
  }
  viewButtons.forEach((b) => b.addEventListener('click', () => { setView(b.dataset.view); track('change_view', { view: b.dataset.view }); }));

  // Touch: horizontal drags orbit, vertical swipes scroll the page (touch-action: pan-y), pinch zooms.
  const stage = $('stage');
  const pointers = new Map();
  let pinch = 0;
  stage.addEventListener('pointerdown', (e) => {
    if (e.target.closest('button')) return;
    stage.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    goal = null;
    viewButtons.forEach((b) => b.setAttribute('aria-pressed', 'false'));
  });
  stage.addEventListener('pointermove', (e) => {
    const p = pointers.get(e.pointerId);
    if (!p) return;
    if (pointers.size === 1) {
      cam.az -= (e.clientX - p.x) * 0.006;
      cam.el = Math.min(1.5, Math.max(0.03, cam.el + (e.clientY - p.y) * 0.005));
    }
    p.x = e.clientX; p.y = e.clientY;
    if (pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      if (pinch) cam.dist = Math.min(3.7, Math.max(0.4, cam.dist * pinch / d));
      pinch = d;
    }
  });
  const release = (e) => { pointers.delete(e.pointerId); pinch = 0; };
  stage.addEventListener('pointerup', release);
  stage.addEventListener('pointercancel', release);
  stage.addEventListener('wheel', (e) => {
    if (!isLibrary && !e.ctrlKey && !e.metaKey) return;     // on a page that scrolls, the wheel scrolls; pinch still zooms
    e.preventDefault();
    goal = null;
    cam.dist = Math.min(3.7, Math.max(0.4, cam.dist * Math.exp(e.deltaY * 0.0012)));
  }, { passive: false });

  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight, r = renderer.getPixelRatio();
    if (canvas.width !== Math.round(w * r) || canvas.height !== Math.round(h * r)) {
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
  }

  // ---------- sequence data ----------
  const cache = new Map();         // url -> Uint8Array, least recently used first
  let seq = null;                  // { meta, data, channels, fps, frames }
  let t = 0, playing = false, scrubbing = false;
  let still = false;     // the paused still a page opens on: Play starts it from the top (and its intro)
  const exposure = $('exposure');

  // Each sequence ships as a lossless PNG: one row per frame, one image pixel per LED, channel order.
  async function loadPng(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(res.status);
    const bmp = await createImageBitmap(await res.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
    const c = document.createElement('canvas');
    c.width = bmp.width;
    c.height = bmp.height;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(bmp, 0, 0);
    bmp.close();
    const rgba = g.getImageData(0, 0, c.width, c.height).data;
    c.width = c.height = 0;
    const out = new Uint8Array(rgba.length / 4 * 3);
    for (let i = 0, j = 0; i < rgba.length; i += 4, j += 3) {
      out[j] = rgba[i]; out[j + 1] = rgba[i + 1]; out[j + 2] = rgba[i + 2];
    }
    return out;
  }
  async function cached(url) {
    let data = cache.get(url);
    if (data) cache.delete(url);
    else data = await loadPng(R(url));
    cache.set(url, data);
    while (cache.size > CACHE_SIZE) cache.delete(cache.keys().next().value);
    return data;
  }

  // ---------- library ----------
  const filters = { occasion: '', kind: '', q: '' };
  const cards = new Map();         // sequence id -> list row

  function fmt(s, tenths = true) {
    const m = Math.floor(s / 60), r = s - m * 60;
    return `${m}:${(tenths ? r.toFixed(1) : Math.round(r).toString()).padStart(tenths ? 4 : 2, '0')}`;
  }
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  // how long a set runs: its shows, and with their spoken intros (intros are 40 fps)
  function runtime(list) {
    const shows = list.filter((s) => s.kind === 'show');
    const bare = shows.reduce((t, s) => t + s.seconds, 0);
    const full = bare + shows.reduce((t, s) => t + (s.introFrames || 0) / 40, 0);
    const min = (x) => `${Math.max(1, Math.round(x / 60))} min`;
    const r = el('span', 'rt', full - bare >= 30 ? `${min(bare)} \u00b7 ${min(full)} w/ intros` : min(bare));
    r.title = `${shows.length} show${shows.length === 1 ? '' : 's'}`;
    return r;
  }

  function renderLibrary() {
    const home = H.home;
    cards.clear();
    const sel = $('occasions');
    sel.replaceChildren();
    const counts = {};
    home.sequences.forEach((s) => {
      counts['o:' + s.occasion] = (counts['o:' + s.occasion] || 0) + 1;
      counts['p:' + s.playlist] = (counts['p:' + s.playlist] || 0) + 1;
    });
    sel.append(new Option(`All occasions (${home.sequences.length})`, ''));
    CAT.occasions.filter((o) => counts['o:' + o.id]).forEach((o) => {
      sel.append(new Option(`${o.label} (${counts['o:' + o.id]})`, 'o:' + o.id));
      if (named(o)) {
        o.playlists.filter((p) => counts['p:' + p.id])
          .forEach((p) => sel.append(new Option(`\u2003${p.label} (${counts['p:' + p.id]})`, 'p:' + p.id)));
      }
    });

    const groups = $('groups');
    groups.replaceChildren();
    for (const o of CAT.occasions) {
      if (!home.sequences.some((s) => s.occasion === o.id)) continue;
      const g = el('div', 'group');
      g.dataset.occasion = o.id;
      g.style.setProperty('--c', o.accent);
      const h3 = el('h3', null, o.label);
      h3.append(runtime(home.sequences.filter((s) => s.occasion === o.id)));
      g.append(h3);
      for (const p of o.playlists || [{ id: o.id }]) {
        const list = home.sequences.filter((s) => s.occasion === o.id && (s.playlist || s.occasion) === p.id);
        if (!list.length) continue;
        const sub = el('div', 'sub');
        sub.style.setProperty('--c', p.accent || o.accent);
        if (named(o)) {
          const h4 = el('h4', null, p.label);
          h4.append(runtime(list));
          sub.append(h4);
        }
        if (p.desc) sub.append(el('p', 'pd', p.desc));
        g.append(sub);
        for (const s of list) {
          const b = el('button', 'item');
          b.type = 'button';
          const r1 = el('span', 'r1');
          r1.append(el('span', 'c', s.code), el('span', 't', s.title));
          if (s.kind === 'ambient') r1.append(el('span', 'k', 'All night'));
          if (s.kind === 'intermission') r1.append(el('span', 'k', 'Intermission'));
          if (s.introData) r1.append(Object.assign(el('span', 'k', 'Intro'), { title: 'Has a spoken intro' }));
          r1.append(el('span', 'dur', fmt(s.seconds, false)));
          b.append(r1, el('span', 'd', s.description));
          b.addEventListener('click', () => { choose(s); trackSeq('select_sequence', s, { source: 'card' }); });
          b._seq = s;
          cards.set(s.id, b);
          sub.append(b);
        }
      }
      groups.append(g);
    }
    applyFilters();
  }

  function applyFilters() {
    if (!isLibrary) return;
    const q = filters.q.trim().toLowerCase();
    let shown = 0;
    $('occasions').value = filters.occasion;
    document.querySelectorAll('#kinds button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.kind === filters.kind)));
    const f = filters.occasion;
    const inScope = (s) => !f || (f.startsWith('p:') ? (s.playlist || s.occasion) === f.slice(2) : s.occasion === f.slice(2));
    document.querySelectorAll('.group').forEach((g) => {
      let n = 0;
      g.querySelectorAll('.sub').forEach((sub) => {
        let m = 0;
        sub.querySelectorAll('.item').forEach((c) => {
          const s = c._seq;
          const ok = inScope(s) && (!filters.kind || s.kind === filters.kind) &&
            (!q || `${s.code} ${s.title} ${s.description}`.toLowerCase().includes(q));
          c.hidden = !ok;
          m += ok;
        });
        sub.hidden = !m;
        n += m;
      });
      g.hidden = !n;
      shown += n;
    });
    const total = H.home.sequences.length;
    $('count').textContent = shown === total ? `${total}` : `${shown} of ${total}`;
    $('empty').hidden = shown > 0;
  }
  document.querySelectorAll('#kinds button').forEach((b) => b.addEventListener('click', () => {
    filters.kind = b.dataset.kind;
    applyFilters();
    track('filter', { filter_type: 'kind', filter_value: b.dataset.kind || 'all' });
  }));
  if (isLibrary) $('occasions').addEventListener('change', (e) => {
    filters.occasion = e.target.value;
    applyFilters();
    track('filter', { filter_type: 'occasion', filter_value: e.target.value || 'all' });
  });
  let searchTimer;
  if (isLibrary) $('search').addEventListener('input', (e) => {
    filters.q = e.target.value;
    applyFilters();
    clearTimeout(searchTimer);
    const q = filters.q.trim();
    if (q.length >= 2) searchTimer = setTimeout(() => track('search', { search_term: q }), 1000);
  });

  // ---------- choosing / playing ----------
  // sequence events carry which one; an intro counts as its show
  function trackSeq(name, meta, params = {}) {
    const m = meta && (meta.introOf || meta);
    if (!m) return;
    track(name, { home: H.home.id, sequence_id: m.id, occasion: m.occasion, playlist: m.playlist, kind: m.kind, ...params });
  }
  const wide = matchMedia('(min-width: 760px)');     // sidebar layout: the list scrolls on its own
  function setAccent(meta) {
    const o = playlist[meta.playlist] || occasion[meta.occasion] || CAT.occasions[0] || { accent: '#ff6a1f' };
    document.documentElement.style.setProperty('--accent', o.accent);
  }

  function mark(meta) {
    cards.forEach((c, id) => c.setAttribute('aria-current', String(id === meta.id)));
    $('nowCode').textContent = meta.code;
    $('nowName').textContent = meta.title;
    $('nowDesc').textContent = meta.description || '';
    const row = cards.get(meta.id);
    if (row && isLibrary && wide.matches) row.scrollIntoView({ block: 'nearest' });
    else if (row && row.parentElement.scrollHeight > row.parentElement.clientHeight) {      // a page's scene list scrolls on its own
      const l = row.parentElement;
      l.scrollTop = Math.max(0, Math.min(l.scrollTop, row.offsetTop), row.offsetTop + row.offsetHeight - l.clientHeight);     // .list is the rows' offsetParent
    }
    const link = $('nowLink');
    if (link) {
      link.href = `/${meta.id}/`;
      link.hidden = location.pathname === link.getAttribute('href');
    }
    const dl = $('download');
    dl.hidden = !meta.fseq;
    if (meta.fseq) {
      dl.href = R(meta.fseq);
      dl.download = meta.fseqName;
      dl.innerHTML = `<span class="dlword">Download </span>.fseq · ${(meta.fseqBytes / 1e6).toFixed(1)} MB`;
    }
    const da = $('downloadAudio');
    da.hidden = !meta.audio;
    if (meta.audio) { da.href = R(meta.audio); da.download = meta.audioName; }
    $('sound').hidden = !meta.audio;
    $('intro').hidden = !meta.intro;
    $('intros').hidden = !H.home.sequences.some((x) => x.introData);
    if (meta.intro) {
      Object.assign($('introFseq'), { href: R(meta.intro), download: `${meta.introName}.fseq` });
      Object.assign($('introAudio'), { href: R(meta.introAudio), download: `${meta.introName}.mp3` });
    }
    setAccent(meta);
    if (isLibrary) document.title = `${meta.title} · Pixelhome`;
  }

  let loadToken = 0;
  // the spoken intro plays as a short sequence of its own, then hands over to the show
  async function playIntro(meta) {
    mark(meta);
    const token = ++loadToken;
    status.hidden = false;
    status.textContent = 'Loading intro…';
    try {
      const data = await cached(meta.introData);
      if (token !== loadToken) return;
      const im = { ...meta, kind: 'show', audio: meta.introAudio, introOf: meta };
      seq = { meta: im, data, channels: H.channels, fps: 40, frames: meta.introFrames };
      $('nowCode').textContent = `${meta.code} · INTRO`;
      exposure.value = 1;
      exposure.dispatchEvent(new Event('input'));
      t = 0;
      music.pause();
      music.src = R(meta.introAudio);
      status.hidden = true;
      setPlaying(true);
      trackSeq('intro_played', meta);
    } catch (e) {
      if (token === loadToken) status.textContent = 'The intro did not load. Check your connection and try again.';
    }
  }

  async function choose(meta, startAt = 0, autoplay = true, intro = true) {
    if (autoplay) still = false;
    if (intro && introsOn && meta.introData && startAt === 0 && autoplay && !reduceMotion) return playIntro(meta);
    mark(meta);
    const token = ++loadToken;
    status.hidden = false;
    status.textContent = 'Loading sequence…';
    try {
      const data = await cached(meta.data);
      if (token !== loadToken) return;
      seq = { meta, data, channels: H.channels, fps: meta.fps, frames: meta.frames };
      exposure.value = meta.kind === 'ambient' ? 4 : 1;
      exposure.dispatchEvent(new Event('input'));
      t = startAt;
      if (meta.audio) {
        if (music.getAttribute('src') !== R(meta.audio)) music.src = R(meta.audio);
      } else {
        music.pause();
        music.removeAttribute('src');
      }
      status.hidden = true;
      setPlaying(autoplay && !reduceMotion);
    } catch (e) {
      if (token === loadToken) status.textContent = 'This sequence did not load. Check your connection and pick it again.';
    }
  }

  function setPlaying(p) {
    playing = p && !!seq;
    $('play').setAttribute('aria-label', playing ? 'Pause' : 'Play');
    $('playIcon').innerHTML = playing ? '<path d="M6 4.5h4.5v15H6zM13.5 4.5H18v15h-4.5z"/>' : '<path d="M7 4.5v15l13-7.5z"/>';
    syncMusic();
  }
  // play/pause from the button or the space bar
  function togglePlay() {
    if (still && !playing && seq) {
      still = false;
      choose(seq.meta.introOf || seq.meta);
      trackSeq('play', seq.meta, { position_s: 0 });
      return;
    }
    setPlaying(!playing);
    trackSeq(playing ? 'play' : 'pause', seq && seq.meta, { position_s: Math.round(t) });
  }
  $('play').addEventListener('click', togglePlay);

  // ---------- music: when a show has a soundtrack and sound is on, the audio clock drives the lights ----------
  const music = new Audio();
  music.preload = 'auto';
  music.addEventListener('ended', () => { if (playing) advance(); });
  window.pixelhomeBusy = () => playing || !music.paused;    // update.js waits for a tap while a show plays
  let soundOn = false;
  try { soundOn = localStorage.getItem('pixelhome.sound') === '1'; } catch (e) { /* storage blocked */ }
  const hasMusic = () => !!(seq && seq.meta.audio && music.getAttribute('src'));
  function showSound() {
    const b = $('sound');
    b.setAttribute('aria-pressed', String(soundOn));
    b.textContent = soundOn ? 'Sound on' : 'Sound off';
  }
  function syncMusic() {
    if (playing && soundOn && hasMusic()) {
      if (music.paused) {
        music.currentTime = t;
        music.play().catch(() => { soundOn = false; showSound(); });   // autoplay blocked until the visitor taps
      }
    } else if (!music.paused) {
      music.pause();
    }
  }
  function seek(nt) {
    t = nt;
    if (!music.paused) music.currentTime = nt;
  }
  $('sound').addEventListener('click', () => {
    soundOn = !soundOn;
    try { localStorage.setItem('pixelhome.sound', soundOn ? '1' : '0'); } catch (e) { /* storage blocked */ }
    showSound();
    if (soundOn && !playing) togglePlay(); else syncMusic();
    trackSeq('toggle_sound', seq && seq.meta, { enabled: soundOn });
  });
  showSound();
  // intros: when on, a sequence with a spoken intro plays it first whenever it starts from the top (off by default)
  let introsOn = false;
  try { introsOn = localStorage.getItem('pixelhome.intros') === '1'; } catch (e) { /* storage blocked */ }
  function showIntros() {
    const b = $('intros');
    b.setAttribute('aria-pressed', String(introsOn));
    b.textContent = introsOn ? 'Intros on' : 'Intros off';
  }
  $('intros').addEventListener('click', () => {
    introsOn = !introsOn;
    try { localStorage.setItem('pixelhome.intros', introsOn ? '1' : '0'); } catch (e) { /* storage blocked */ }
    showIntros();
    trackSeq('toggle_intros', seq && seq.meta, { enabled: introsOn });
    const m = seq && (seq.meta.introOf || seq.meta);
    if (m && m.introData) choose(m, 0, true, introsOn);      // hear it now, or skip straight to the show
  });
  showIntros();
  document.addEventListener('keydown', (e) => {
    if (e.target.closest('input, select, a:not(.item)') || (e.target.closest('button') && !e.target.closest('.item'))) return;
    if (e.code === 'Space') { e.preventDefault(); togglePlay(); }
    if (e.code === 'KeyM' && seq && seq.meta.audio) $('sound').click();
    if (e.code === 'ArrowUp' || e.code === 'ArrowDown') {
      e.preventDefault();
      step(e.code === 'ArrowUp' ? -1 : 1, 'keyboard');
    }
    if (seq && (e.code === 'ArrowLeft' || e.code === 'ArrowRight')) {
      const dur = seq.frames / seq.fps;
      seek((t + (e.code === 'ArrowLeft' ? -5 : 5) + dur) % dur);
    }
  });

  // the sequence above or below the current one in the list as filtered, wrapping round
  function step(dir, source) {
    const rows = [...cards.values()].filter((c) => !c.hidden && !(c.closest('.group') || {}).hidden);
    if (!rows.length) return false;
    const i = rows.findIndex((c) => seq && c._seq.id === seq.meta.id);
    const next = rows[i < 0 ? 0 : (i + dir + rows.length) % rows.length]._seq;
    choose(next);
    trackSeq('select_sequence', next, { source });
    return true;
  }
  // at the end of a sequence, play the next one
  function advance() {
    if (seq.meta.introOf) { choose(seq.meta.introOf, 0, true, false); return; }
    trackSeq('sequence_complete', seq.meta);
    if (!step(1, 'auto')) { seek(0); syncMusic(); return; }
    setPlaying(false);
  }

  const scrub = $('scrub');
  scrub.addEventListener('input', () => { if (seq) seek(scrub.value * seq.frames / seq.fps); scrubbing = true; still = false; });
  scrub.addEventListener('change', () => { scrubbing = false; });
  // Exposure -2..8: 1 shows the lights as they are; above 1 multiplies them (up to 8×), below 1 halves them per
  // step (0 is 0.5×, -2 is 0.125×), for when a bright show glares on screen.
  const gain = () => { const v = +exposure.value; return v >= 1 ? v : 2 ** (v - 1); };
  exposure.addEventListener('input', () => {
    const g = gain();
    $('expOut').textContent = (g >= 1 ? g.toFixed(1) : g.toFixed(2)) + '×';
    buildLUT();
  });

  // downloads for FPP: the show's .fseq and .mp3, and its intro's
  const dlFile = (a) => a.getAttribute('download');
  $('download').addEventListener('click', (e) => trackSeq('download_fseq', seq && seq.meta, { file_name: dlFile(e.currentTarget) }));
  $('downloadAudio').addEventListener('click', (e) => trackSeq('download_audio', seq && seq.meta, { file_name: dlFile(e.currentTarget) }));
  $('introFseq').addEventListener('click', () => trackSeq('download_intro', seq && seq.meta, { format: 'fseq' }));
  $('introAudio').addEventListener('click', () => trackSeq('download_intro', seq && seq.meta, { format: 'mp3' }));

  // ---------- frame loop ----------
  // House brightness 0..4: the moonlight on the house and the ground, not the pixels (0 is a black house). Kept
  // for the next visit.
  const houseLight = $('houseLight');
  function setHouse() {
    const v = +houseLight.value;
    ambient.intensity = 0.55 * v;
    moon.intensity = 0.32 * v;
    $('houseOut').textContent = v.toFixed(1) + '×';
  }
  try { const v = localStorage.getItem('pixelhome.house'); if (v !== null) houseLight.value = v; } catch (e) { /* storage blocked */ }
  houseLight.addEventListener('input', () => {
    setHouse();
    try { localStorage.setItem('pixelhome.house', houseLight.value); } catch (e) { /* storage blocked */ }
  });
  houseLight.addEventListener('change', () => track('house_light', { value: +houseLight.value }));
  setHouse();

  const gammaLUT = new Float32Array(256);    // byte value -> display level at the current exposure
  let brightness = 0.8;
  function buildLUT() {
    const g = brightness * gain();
    for (let v = 0; v < 256; v++) gammaLUT[v] = Math.min(1, (v / 255) * g) ** (1 / 2.2);
  }

  let lastTime = '';
  function paint() {
    if (!seq) return;
    const { N, colors, runs, pixelGeo } = H;
    const f = Math.min(seq.frames - 1, Math.floor(t * seq.fps));
    const base = f * seq.channels;
    const d = seq.data;
    for (let i = 0; i < N * 3; i++) colors[i] = gammaLUT[d[base + i]];
    pixelGeo.attributes.color.needsUpdate = true;
    if (H.balls) paintBalls(d, base);
    for (const r of runs) {
      let R = 0, G = 0, B = 0;
      for (let k = r.start; k < r.end; k++) { R += colors[k*3]; G += colors[k*3+1]; B += colors[k*3+2]; }
      const n = r.end - r.start, I = Math.max(R, G, B) / n;
      r.light.color.setRGB(R / n / (I || 1), G / n / (I || 1), B / n / (I || 1));
      r.light.intensity = I * 2.2;
    }
    const dur = seq.frames / seq.fps;
    const label = `<b>${fmt(t)}</b> / ${fmt(dur, false)}`;
    if (label !== lastTime) { $('time').innerHTML = label; lastTime = label; }
    if (!scrubbing) scrub.value = t / dur;
  }

  let last = performance.now();
  function tick(now) {
    requestAnimationFrame(tick);
    if (!H) return;
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (playing && seq) {
      const dur = seq.frames / seq.fps;
      if (!music.paused && hasMusic()) t = Math.min(music.currentTime, dur);   // 'ended' moves on
      else if ((t += dt) >= dur) { t = dur; advance(); }
    }
    if (goal) {
      const k = 1 - Math.exp(-dt * 4);
      for (const key of ['az', 'el', 'dist']) cam[key] += (goal[key] - cam[key]) * k;
      if (Math.abs(goal.az - cam.az) + Math.abs(goal.el - cam.el) + Math.abs(goal.dist - cam.dist) < 0.001) goal = null;
    }
    resize();
    placeCamera();
    paint();
    renderer.render(scene, camera);
  }

  // ---------- homes ----------
  async function openHome(home, seqId) {
    status.hidden = false;
    status.textContent = 'Loading the house…';
    let layout;
    try {
      layout = await (await fetch(R(home.layout), FRESH)).json();
    } catch (e) {
      status.textContent = 'Could not load this home. Reload the page to try again.';
      return;
    }
    seq = null;
    buildHouse(home, layout);
    brightness = (home.controller && home.controller.brightness) || 1;
    buildLUT();
    const c = home.controller;
    $('homeSpec').textContent = `${home.name} · ${home.pixels} pixels · ${home.segments} runs` +
      (c ? ` · ${c.hardware || 'controller'} at ${Math.round(brightness * 100)}%` : '');
    if (c && $('ctrlNote')) $('ctrlNote').textContent = `${Math.round(brightness * 100)}% brightness and gamma ${c.gamma ?? 1}`;
    if (isLibrary) {
      $('homeSelect').value = home.id;
      renderLibrary();
    } else {
      pageRows(home);
    }
    const list = isLibrary ? home.sequences : [...cards.values()].map((c) => c._seq);
    if (!list.length) { status.textContent = 'This home has no sequences yet.'; return; }
    // nothing plays until the visitor asks: the page opens on a still of its sequence, paused
    const pick = list.find((s) => s.id === seqId);
    still = true;
    if (pick) choose(pick, pick.seconds * 0.3, false);
    else {
      const first = CAT.occasions.map((o) => list.find((s) => s.occasion === o.id)).find(Boolean) || list[0];
      choose(first, first.seconds * 0.3, false);
    }
  }

  // a page's rows are links to each sequence's page; a plain click plays it here instead
  function pageRows(home) {
    cards.clear();
    document.querySelectorAll('.list .item[data-id]').forEach((a) => {
      const s = home.sequences.find((x) => x.id === a.dataset.id);
      if (!s) return;
      a._seq = s;
      cards.set(s.id, a);
      a.addEventListener('click', (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
        e.preventDefault();
        choose(s);
        trackSeq('select_sequence', s, { source: 'card' });
      });
    });
  }

  const sel = $('homeSelect');
  if (sel) {
    CAT.homes.forEach((h) => sel.append(new Option(h.name, h.id)));
    sel.hidden = CAT.homes.length < 2;
    sel.addEventListener('change', () => { openHome(CAT.homes.find((h) => h.id === sel.value)); track('select_home', { home: sel.value }); });
  }

  if (!CAT.homes.length) { status.textContent = 'No homes yet.'; return; }
  const home = CAT.homes.find((h) => page && h.id === page.dataset.home) || CAT.homes[0];
  await openHome(home, page && page.dataset.seq);
  requestAnimationFrame(tick);
})();

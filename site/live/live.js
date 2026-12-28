// Live: the house as it is right now, for someone standing in front of it with a phone.
// The Pi tells live.pixelhome.app which file FPP is playing and how far in; this page already has every
// sequence and soundtrack, so it plays the same one from the same moment. Nothing is sent from here.
// With the music on, the lights follow the phone's own audio (so they match what you hear). The music is lined up
// with the house once, when a song starts, and never jumped mid-song: every seek is a gap in the sound on a phone,
// and a phone's audio drifts only milliseconds over a song.
(async function () {
  const $ = (id) => document.getElementById(id);
  const ROOT = '../';
  // the site's data changes with every release: always check with the server (a 304 when nothing changed), since
  // Pages lets a phone keep a copy for ten minutes and a home-screen page would show the old show times
  const FRESH = { cache: 'no-cache' };
  const HOUSE = 'cjimti';
  const RELAY = `wss://live.pixelhome.app/ws/${HOUSE}`;
  const track = (name, params = {}) => { try { if (window.gtag) gtag('event', name, params); } catch (e) { /* analytics blocked */ } };
  const msg = (text) => { $('msg').hidden = !text; $('msg').textContent = text || ''; };

  let CAT, home, layout;
  try {
    CAT = await (await fetch(ROOT + 'data/catalog.json', FRESH)).json();
    home = CAT.homes.find((h) => h.id === HOUSE);
    layout = await (await fetch(ROOT + home.layout, FRESH)).json();
  } catch (e) {
    msg('Could not load the house. Reload the page to try again.');
    return;
  }
  const accents = Object.fromEntries(CAT.occasions.map((o) => [o.id, o.accent]));
  const sets = Object.fromEntries(CAT.occasions.flatMap((o) => o.playlists.map((p) => [p.id, p])));
  // show times, worked out by the build from the house's schedule (the same times FPP plays at)
  let SCHED = null;
  try { SCHED = await (await fetch(`${ROOT}data/${HOUSE}/schedule.json`, FRESH)).json(); } catch (e) { /* no show times */ }

  // ---------- the house (the same scene as the main page, from the street, still) ----------
  const canvas = $('view');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x060504);
  const camera = new THREE.PerspectiveCamera(38, 16 / 9, 10, 40000);
  scene.add(new THREE.AmbientLight(0x2c3038, 0.55));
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
  const P = layout.pixels, N = P.length / 3;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, ySum = 0;
  for (let k = 0; k < N; k++) {
    x0 = Math.min(x0, P[k*3]); x1 = Math.max(x1, P[k*3]);
    z0 = Math.min(z0, P[k*3+2]); z1 = Math.max(z1, P[k*3+2]);
    ySum += P[k*3+1];
  }
  const span = Math.max(x1 - x0, z1 - z0, 1);
  const target = new THREE.Vector3((x0 + x1) / 2, ySum / N - 40 * span / 1224, (z0 + z1) / 2 - 0.08 * (z1 - z0));
  scene.fog = new THREE.Fog(0x060504, 2.1 * span, 5.3 * span);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(span * 8, span * 8), new THREE.MeshLambertMaterial({ color: 0x0d0c0b }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(target.x, 0, target.z);
  scene.add(ground);
  if (layout.meshVerts.length) {
    const hg = new THREE.BufferGeometry();
    hg.setAttribute('position', new THREE.Float32BufferAttribute(layout.meshVerts, 3));
    hg.setIndex(layout.meshTris);
    const geo = hg.toNonIndexed();
    geo.computeVertexNormals();
    scene.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: 0x312b26, side: THREE.DoubleSide })));
  }
  const runs = [];
  for (let k = 1, start = 0; k <= N; k++) {
    const gap = k === N ? Infinity : Math.hypot(P[k*3]-P[k*3-3], P[k*3+1]-P[k*3-2], P[k*3+2]-P[k*3-1]);
    if (gap > 30) {
      const mid = Math.floor((start + k - 1) / 2);
      const light = new THREE.PointLight(0x000000, 0, 650 * span / 1224, 1.4);
      light.position.set(P[mid*3], P[mid*3+1] - 25, P[mid*3+2] + 40);
      scene.add(light);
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
    scene.add(p);
  }
  const offGeo = new THREE.BufferGeometry();
  offGeo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  scene.add(new THREE.Points(offGeo, new THREE.PointsMaterial({ size: 3, color: 0x3a332c, transparent: true, opacity: 0.6, depthWrite: false })));

  const balls = layout.balls && layout.balls.places.length ? GlitterBalls.build(layout.balls, scene, GLOWS) : null;

  // the same three views as the main page (a little closer, for a phone); a tap eases between them
  const VIEWS = { street: { az: 0, el: 0.2, dist: 1.12 }, corner: { az: -0.62, el: 0.34, dist: 1.06 }, above: { az: 0, el: 1.4, dist: 1.21 } };
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cam = { ...VIEWS.street };
  let goal = null, last = performance.now();
  const viewButtons = document.querySelectorAll('.views button');
  viewButtons.forEach((b) => b.addEventListener('click', () => {
    goal = { ...VIEWS[b.dataset.view] };
    if (reduceMotion) { Object.assign(cam, goal); goal = null; }
    viewButtons.forEach((o) => o.setAttribute('aria-pressed', String(o === b)));
    track('live_view_change', { view: b.dataset.view });
  }));
  function placeCamera(now) {
    const w = canvas.clientWidth, h = canvas.clientHeight, r = renderer.getPixelRatio();
    if (canvas.width !== Math.round(w * r) || canvas.height !== Math.round(h * r)) {
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (goal) {
      const k = 1 - Math.exp(-dt * 4);
      for (const key of ['az', 'el', 'dist']) cam[key] += (goal[key] - cam[key]) * k;
      if (Math.abs(goal.az - cam.az) + Math.abs(goal.el - cam.el) + Math.abs(goal.dist - cam.dist) < 0.001) goal = null;
    }
    const d = cam.dist * span * Math.max(1, (16 / 9) / camera.aspect), c = Math.cos(cam.el);
    camera.position.set(target.x + d * c * Math.sin(cam.az), target.y + d * Math.sin(cam.el), target.z + d * c * Math.cos(cam.az));
    camera.lookAt(target);
  }

  const brightness = (home.controller && home.controller.brightness) || 1;
  function lut(exposure) {         // byte value -> displayed level, as the main page does at this exposure
    const out = new Float32Array(256);
    for (let v = 0; v < 256; v++) out[v] = Math.min(1, (v / 255) * brightness * exposure) ** (1 / 2.2);
    return out;
  }
  const LUT_SHOW = lut(1), LUT_NIGHT = lut(1 + 34 * 0.0875);   // night loops are dim on purpose; lift them like the main page

  // ---------- sequence data ----------
  const cache = new Map();
  function loadPng(url) {              // one download however many ask, and tried again if it failed
    if (cache.has(url)) return cache.get(url);
    const p = readPng(url);
    cache.set(url, p);
    p.catch(() => { if (cache.get(url) === p) cache.delete(url); });
    while (cache.size > 2) cache.delete(cache.keys().next().value);   // this song and the next
    return p;
  }
  async function readPng(url) {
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

  // FPP's file name -> what to play: the sequence, or its spoken intro
  function find(name) {
    for (const s of home.sequences) {
      if (s.fseqName === name)
        return { key: s.id, fseq: name, meta: s, data: ROOT + s.data, frames: s.frames, fps: s.fps, audio: s.audio && ROOT + s.audio, lut: s.kind === 'ambient' ? LUT_NIGHT : LUT_SHOW };
      if (s.introName && `${s.introName}.fseq` === name)
        return { key: s.id + ' intro', fseq: name, meta: s, intro: true, data: ROOT + s.introData, frames: s.introFrames, fps: 40, audio: ROOT + s.introAudio, lut: LUT_SHOW };
    }
    return null;
  }

  // What the house plays after w, worked out as the build and the player do (the set in catalog order, then the
  // schedule's next block), so it can be downloaded ahead. sure: it follows straight on, inside the same set.
  // null when it can't be known; a wrong guess only costs a download, since the house's own report always wins.
  function following(w) {
    if (w.intro) return { w: find(w.meta.fseqName), sure: true };
    const shows = (pl) => home.sequences.filter((s) => s.playlist === pl && s.kind === 'show' && s.audio);
    const open = (s) => s && find(s.introName ? `${s.introName}.fseq` : s.fseqName);
    const set = shows(w.meta.playlist), i = set.indexOf(w.meta), now = Date.now();
    const blocks = SCHED ? SCHED.nights.flatMap((n) => n.blocks) : [];
    const b = blocks.findIndex((x) => Date.parse(x.start) - 60e3 <= now && now < Date.parse(x.end));
    if (w.meta.kind === 'intermission') return { w: open(set[0]), sure: true };
    if (w.meta.kind !== 'show' || i < 0) return null;
    const alone = b >= 0 && blocks[b].kind === 'show' && blocks[b].fseqName === w.fseq;    // an opener, or on the clock
    if (!alone && i + 1 < set.length) return { w: open(set[i + 1]), sure: true };
    if (b < 0) return null;
    const secs = set.reduce((t, x) => t + x.frames / x.fps, 0);
    if (!alone && blocks[b].plays > 1 && Date.parse(blocks[b].end) - now > secs * 900) return { w: open(set[0]), sure: true };
    const x = blocks[b + 1];
    if (!x || Date.parse(x.start) - Date.parse(blocks[b].end) > 5e3) return null;
    return { w: x.kind === 'set' ? open(shows(x.playlist)[0]) : find(x.fseqName), sure: false };
  }

  // ---------- show times ----------
  const tz = SCHED ? SCHED.timezone : undefined;
  const clock = new Intl.DateTimeFormat([], { timeZone: tz, hour: 'numeric', minute: '2-digit' });
  const ymd = new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit' });
  const weekday = new Intl.DateTimeFormat([], { timeZone: tz, weekday: 'long', month: 'long', day: 'numeric' });
  const at = (iso) => clock.format(new Date(iso));
  const nights = SCHED ? SCHED.nights.filter((n) => n.blocks.length) : [];
  // the night whose shows aren't all over yet
  const thisNight = (now = Date.now()) => nights.find((n) => Date.parse(n.blocks[n.blocks.length - 1].end) > now);
  function nextSet(now = Date.now()) {
    for (const n of nights) for (const b of n.blocks) if (b.kind !== 'intermission' && Date.parse(b.start) > now) return { n, b };
    return null;
  }
  function whenNight(n, now = Date.now()) {
    const today = ymd.format(now), tomorrow = ymd.format(now + 864e5);
    if (n.date === today) return 'Tonight';
    if (n.date === tomorrow) return 'Tomorrow night';
    return weekday.format(new Date(`${n.date}T12:00:00Z`));
  }
  function nextLine(now = Date.now()) {
    const nx = nextSet(now);
    if (!nx) return '';
    const w = whenNight(nx.n, now);
    return `${w === 'Tonight' ? 'Next show' : `${w}’s shows start`}: ${nx.b.label} at ${at(nx.b.start)}.`;
  }
  // the week ahead, night by night, starting with the night whose shows aren't over yet, each set with what it is
  function renderTimes() {
    const now = Date.now(), first = thisNight(now);
    const week = first ? nights.filter((n) => n.date >= first.date && Date.parse(n.lightsOn) < now + 7 * 864e5) : [];
    $('times').hidden = !week.length;
    const box = $('timesWeek');
    box.textContent = '';
    for (const n of week) {
      const h = document.createElement('h3');
      h.className = 'when';
      h.textContent = whenNight(n, now);
      const list = document.createElement('ol');
      list.className = 'sets';
      for (const b of n.blocks) {
        if (b.kind === 'intermission') continue;           // sets, and a set's opener (a single show)
        const li = document.createElement('li');
        const s = Date.parse(b.start), e = Date.parse(b.end);
        li.className = e <= now ? 'past' : s <= now ? 'now' : '';
        li.style.setProperty('--dot', b.accent);
        const t = document.createElement('time');
        t.dateTime = b.start;
        t.textContent = at(b.start);
        const l = document.createElement('span');
        l.textContent = b.label;
        const extra = [b.note, li.className === 'now' ? 'on now' : ''].filter(Boolean).join(' \u00b7 ');
        if (extra) l.append(Object.assign(document.createElement('em'), { textContent: extra }));
        li.append(t, l);
        const desc = b.kind === 'set' && (sets[b.playlist] || {}).desc;
        if (desc) li.append(Object.assign(document.createElement('p'), { className: 'sdesc', textContent: desc }));
        list.append(li);
      }
      box.append(h, list);
    }
    const n = week[0];
    $('timesNote').textContent = n ? `Five-minute intermissions between sets. The lights are on day and night; the shows `
      + `start around ${at(n.blocks[0].start)}.` : '';
  }
  renderTimes();
  setInterval(renderTimes, 30e3);

  // ---------- what the house is doing ----------
  // the loops keep the house lit before and after the shows; say so before what the loop is
  function dayText(now = Date.now()) {
    const n = thisNight(now);
    const tonight = n && whenNight(n, now) === 'Tonight';
    if (tonight) return `Come back tonight for the shows: they start at ${at(n.blocks[0].start)}. Until then, something mellow.`;
    return `Something mellow for the daytime. ${nextLine(now)}`.trim();
  }
  function lateText(now = Date.now()) {
    const n = thisNight(now);
    if (n && Date.parse(n.blocks[0].start) > now && whenNight(n, now) === 'Tonight')
      return `The shows start at ${at(n.blocks[0].start)}. Until then, something gentle to keep the house lit.`;
    const next = nextLine(now);
    return 'You’re up late! Technically this isn’t a light show, just something to keep the house lit at night. '
      + (next || 'Come back tomorrow evening for the fun sequences.');
  }
  let state = null, anchor = null, recv = 0;   // the last report, and when it arrived here
  let cur = null;                              // what is loaded and showing: find() plus data
  let wanted = null;                           // what the house is on (may still be loading)
  let song = null;                             // the same, for the music, which doesn't wait for the lights
  let nxt = null;                              // the song after it, downloading ahead: { w, sure, lights, url }
  let turn = 0, turned = null;                 // the timer for the next song, and the last turn made: { from, to, at }
  const livePos = () => (anchor ? (anchor.ms + performance.now() - anchor.recv) / 1000 : 0);

  function setAccent(occ) {
    document.documentElement.style.setProperty('--accent', accents[occ] || '#ff6a1f');
  }
  function show(kicker, title, desc, on, set) {
    $('kicker').textContent = set ? `${kicker} \u00b7 ${set.label}` : kicker;
    $('title').textContent = title;
    $('setdesc').textContent = set ? set.desc || '' : '';
    $('setdesc').hidden = !(set && set.desc);
    $('desc').textContent = desc;
    $('onair').classList.toggle('off', !on);
    document.title = on ? `${title} · Live · Pixelhome` : 'Live · Pixelhome';
  }
  function dark(kicker, title, desc, on = false) {
    wanted = null;
    cur = null;
    song = null;
    clearTimeout(turn);
    colors.fill(0);
    pixelGeo.attributes.color.needsUpdate = true;
    if (balls) GlitterBalls.dark(balls);
    for (const r of runs) r.light.intensity = 0;
    $('bar').style.width = '0';
    show(kicker, title, desc, on);
    msg('');
    syncAudio();
  }

  // Download the next song's lights and music while this one plays, so it can start on its first note.
  function ahead() {
    if (!cur || !song || cur.key !== song.key) return;                                // this one comes first
    if (soundOn && song.audio && music.readyState < 4 && !music.ended) return;
    const f = following(song);
    if (!f || !f.w || f.w.key === song.key) return;
    if (!nxt || nxt.w.key !== f.w.key) {
      if (nxt && nxt.url && music.src !== nxt.url) URL.revokeObjectURL(nxt.url);
      nxt = { w: f.w, sure: f.sure, lights: false, url: '', asked: false };
      const n = nxt;
      loadPng(f.w.data).then(() => { n.lights = true; }, () => { if (nxt === n) nxt = null; });
    }
    const n = nxt;
    n.sure = f.sure;
    if (soundOn && n.w.audio && !n.asked) {
      n.asked = true;
      fetch(n.w.audio).then((res) => { if (!res.ok) throw new Error(res.status); return res.blob(); })
        .then((b) => { n.url = URL.createObjectURL(new Blob([b], { type: 'audio/mpeg' })); if (nxt !== n) URL.revokeObjectURL(n.url); })
        .catch(() => { n.asked = false; });
    }
  }
  // The house's report of a new song takes up to a second and a half to get here. When the next song is certain and
  // already here, start it when this one ends; the report then only confirms it.
  const GAP = 0.05;                            // the player's pause between songs: 0.04 s measured
  function planTurn() {
    clearTimeout(turn);
    if (!song) return;
    const from = song, left = from.frames / from.fps + GAP - livePos();
    if (left < -1 || left > 1200) return;
    turn = setTimeout(() => {
      if (song !== from || !nxt || !nxt.sure || !nxt.lights || (soundOn && nxt.w.audio && !nxt.url)) return;
      turned = { from: from.key, to: nxt.w.key, at: performance.now() };
      apply({ status: 'playing', seq: nxt.w.fseq, ms: 0 }, true);
    }, Math.max(0, left * 1000));
  }

  async function apply(st, guess = false) {
    if (!guess && turned && st.status === 'playing' && performance.now() - turned.at < 4000) {
      const said = find(st.seq);
      if (said && said.key === turned.from) return;      // sent just before the change
    }
    state = guess ? { ...st, age: state ? (state.age || 0) : 0 } : st;
    if (st.status === 'offline') return dark('Live', 'The house is offline', 'We can’t reach the lights right now. Keep this page open; it will join in when they’re back.');
    if (st.status !== 'playing') return dark('Live', 'The show is resting', `The lights are taking a break. Keep this page open; it will join in when the show starts again. ${nextLine()}`.trim());
    anchor = { ms: st.ms + (st.age || 0), recv: performance.now() };
    const w = find(st.seq);
    if (!w) return dark('Now playing', 'Something special', 'This one isn’t on the website yet, so just watch the house!', true);
    setAccent(w.meta.occasion);
    const kind = w.intro ? 'intro' : w.meta.kind;
    const desc = kind === 'ambient' ? `${w.meta.playlist === 'daytime' ? dayText() : lateText()} ${w.meta.description}`
      : kind === 'intermission' ? `${nextLine() || 'The next show starts when the lights meet in the middle.'} ${w.meta.description}`
      : w.meta.description;
    show(kind === 'intermission' ? 'Intermission' : 'Now playing', w.intro ? `${w.meta.title} Intro` : w.meta.title, desc, true,
      sets[w.meta.playlist]);
    if (!song || song.key !== w.key) song = w;
    planTurn();
    if (cur && cur.key === w.key) {
      // the first true report after a turn: if the guess was well out, line the music up once, while it is still starting
      if (!guess && turned && turned.to === w.key && performance.now() - turned.at < 4000) {
        turned = null;
        if (audioClock() && Math.abs(livePos() - music.currentTime) > 0.4) { lockOn(); return; }
      }
      syncAudio();
      return;
    }
    if (wanted && wanted.key === w.key) return;   // already loading
    wanted = w;
    if (nxt && nxt.w.key === w.key && nxt.lights) msg('');
    else msg('Loading the lights…');
    syncAudio();                                  // the music doesn't wait for the lights
    try {
      const data = await loadPng(w.data);
      if (wanted !== w) return;                   // the house moved on while this loaded
      cur = { ...w, bytes: data };
      msg('');
      syncAudio();
    } catch (e) {
      if (wanted === w) { wanted = null; msg('The lights didn’t load. They’ll try again with the next song.'); }
    }
  }

  // ---------- the music ----------
  const music = new Audio();
  music.preload = 'auto';
  window.pixelhomeBusy = () => !music.paused;               // update.js waits for a tap while the music plays
  let soundOn = false, wake = null, playing = '';   // playing: the downloaded song's blob address, freed when it is done
  // the one case a song is lined up again: the phone's own sound already cut out (a stalled download), so a seek
  // as it comes back costs no new gap
  let stalled = false;
  music.addEventListener('waiting', () => { stalled = true; });
  // A phone takes a moment to start sounding after a seek, so a seek aims this far ahead of the house.
  // Measured on each seek and remembered on this phone, so it is usually right first time. (Never muted while
  // measuring: an iPhone pauses music that a page unmutes without a tap.)
  let lead = 0.15, lockId = 0, locking = false;
  try { const v = parseFloat(localStorage.getItem('pixelhome.live.lead')); if (v >= 0 && v <= 1.5) lead = v; } catch (e) { /* no storage */ }
  const audioClock = () => soundOn && !locking && cur && music.dataset.key === cur.key && !music.paused && !music.seeking && music.readyState >= 2;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(ok, id, ms = 6000) {
    for (let t = 0; !ok(); t += 50) {
      if (t > ms || id !== lockId) return false;
      await sleep(50);
    }
    return id === lockId;
  }
  // how far the music is behind the house, in seconds: the middle of a few readings once it plays smoothly
  async function behind(id) {
    if (!(await until(() => !music.seeking && !music.paused && music.readyState >= 2, id))) return null;
    await sleep(250);
    const r = [];
    for (let i = 0; i < 5; i++) {
      r.push(livePos() - music.currentTime);
      await sleep(100);
    }
    return id === lockId ? r.sort((a, b) => a - b)[2] : null;
  }
  // Put the music in step: aim ahead by the lead and measure how late it came out. Every seek is a gap in the
  // sound on a phone, so what's left over is only learned for the next song, never corrected with another seek
  // (sound from the house's own speakers is ~90 ms late across a yard anyway, and the lights follow the phone).
  // Aim again only if the seek didn't take.
  async function lockOn() {
    const id = ++lockId;
    locking = true;
    if (music.readyState >= 1 || (await until(() => music.readyState >= 1, id, 10000))) {
      for (let i = 0; i < 2; i++) {
        const at = livePos() + lead;
        if (!isFinite(music.duration) || at >= music.duration) break;
        music.currentTime = at;
        if (music.paused) music.play().catch(blocked);   // the first time, still inside the tap
        const err = await behind(id);
        if (err === null) break;
        if (Math.abs(err) >= 1) continue;                // a seek that didn't take; nothing to learn
        lead = Math.min(1.5, Math.max(0, lead + err));
        try { localStorage.setItem('pixelhome.live.lead', lead.toFixed(3)); } catch (e) { /* no storage */ }
        break;
      }
    }
    if (id !== lockId) return;                           // sound turned off, or a newer song took over
    locking = false;
    stalled = false;
  }
  function syncAudio() {
    if (!soundOn || !song || !song.audio) {
      if (!music.paused) music.pause();
      return;
    }
    if (music.dataset.key !== song.key) {
      const here = nxt && nxt.w.key === song.key ? nxt.url : '';
      music.dataset.key = song.key;
      music.src = here || song.audio;
      if (playing) URL.revokeObjectURL(playing);
      playing = here;
      if (here) nxt.url = '';
      music.play().catch(blocked);
      lockOn();
      return;
    }
    if (locking) return;
    // stopped, or a loop that has come round again
    if (music.paused && (!music.ended || livePos() < music.duration - 5)) { lockOn(); return; }
    // mid-song, never a seek while the music is sounding: only once it has stalled and is playing again
    if (!stalled || music.seeking || music.readyState < 3) return;
    const at = livePos();
    if (!isFinite(music.duration) || at >= music.duration) return;
    if (Math.abs(music.currentTime - at) > 0.5) lockOn();
    else stalled = false;
  }
  function blocked() {
    soundOn = false;
    showSound();
    keepAwake(false);
  }
  const ICON_ON = '<path d="M3 9v6h4l5 4V5L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z"/>';
  const ICON_OFF = '<path d="M3 9v6h4l5 4V5L7 9H3zm13.6 3 2.7-2.7-1.4-1.4-2.7 2.7-2.7-2.7-1.4 1.4 2.7 2.7-2.7 2.7 1.4 1.4 2.7-2.7 2.7 2.7 1.4-1.4z"/>';
  function showSound() {
    $('sound').setAttribute('aria-pressed', String(soundOn));
    $('soundText').textContent = soundOn ? 'Music on · tap to mute' : 'Tap to hear the music';
    $('soundIcon').innerHTML = soundOn ? ICON_ON : ICON_OFF;
    $('note').textContent = soundOn ? 'Turn your phone’s volume up. The screen stays on while the music plays.'
      : 'The music plays from your phone, in time with the lights.';
  }
  async function keepAwake(on) {
    try {
      if (on && !wake && 'wakeLock' in navigator) {
        wake = await navigator.wakeLock.request('screen');
        wake.addEventListener('release', () => { wake = null; });
      } else if (!on && wake) {
        await wake.release();
      }
    } catch (e) { /* not allowed here; the phone may dim */ }
  }
  $('sound').addEventListener('click', () => {
    soundOn = !soundOn;
    showSound();
    keepAwake(soundOn);
    track(soundOn ? 'live_sound_on' : 'live_sound_off', { sequence_id: cur ? cur.meta.id : '' });
    if (!soundOn) { lockId++; locking = false; music.pause(); return; }
    // this tap is what lets the phone play sound: start the element now, even before there's a song
    if (song && song.audio) syncAudio();
    else {
      music.dataset.key = '';
      music.src = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=';
      music.play().catch(() => {});
    }
  });
  showSound();

  // ---------- about ----------
  const about = $('about');
  $('aboutOpen').addEventListener('click', () => { about.showModal(); track('live_about'); });
  $('aboutClose').addEventListener('click', () => about.close());
  about.addEventListener('click', (e) => { if (e.target === about) about.close(); });   // tap outside the card

  // ---------- the relay ----------
  let ws = null, retry = 2, timer = 0;
  function connect() {
    clearTimeout(timer);
    const sock = new WebSocket(RELAY);
    ws = sock;
    sock.onopen = () => { retry = 2; };
    sock.onmessage = (e) => {
      if (ws !== sock) return;
      recv = performance.now();
      try { apply(JSON.parse(e.data)); } catch (err) { /* not a state message */ }
    };
    sock.onclose = () => {
      if (ws !== sock) return;
      ws = null;
      msg('Reconnecting to the house…');
      timer = setTimeout(connect, retry * 1000);
      retry = Math.min(60, retry * 2);
    };
  }
  connect();
  track('live_view');
  // back from the lock screen or another app: reconnect at once if the phone dropped it, and catch up
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) return;
    if (!ws) connect();
    if (soundOn) keepAwake(true);
    syncAudio();
  });
  // start each song's music, and notice a Pi that has gone quiet (it reports every 30 s playing, every minute idle)
  setInterval(() => {
    syncAudio();
    ahead();
    if (!state || !recv || state.status === 'offline') return;
    const age = (state.age || 0) + performance.now() - recv;
    if (age > (state.status === 'playing' ? 90e3 : 180e3)) apply({ status: 'offline' });
  }, 3e3);

  // ---------- drawing ----------
  function paint() {
    if (!cur || (song && song.key !== cur.key)) return;      // hold the last frame while the next lights load
    const at = audioClock() ? music.currentTime : livePos();
    const f = Math.max(0, Math.min(cur.frames - 1, Math.floor(at * cur.fps)));
    const d = cur.bytes, L = cur.lut;
    const wide = d.length / cur.frames, base = f * wide;            // a frame is the house, then the glitter balls
    for (let i = 0; i < N * 3; i++) colors[i] = L[d[base + i]];
    pixelGeo.attributes.color.needsUpdate = true;
    if (balls && wide >= (N + balls.count) * 3) GlitterBalls.paint(balls, d, base + N * 3, L);
    for (const r of runs) {
      let R = 0, G = 0, B = 0;
      for (let k = r.start; k < r.end; k++) { R += colors[k*3]; G += colors[k*3+1]; B += colors[k*3+2]; }
      const n = r.end - r.start, I = Math.max(R, G, B) / n;
      r.light.color.setRGB(R / n / (I || 1), G / n / (I || 1), B / n / (I || 1));
      r.light.intensity = I * 2.2;
    }
    $('bar').style.width = `${Math.min(100, (100 * at * cur.fps) / cur.frames).toFixed(2)}%`;
  }
  function tick(now) {
    requestAnimationFrame(tick);
    placeCamera(now);
    paint();
    renderer.render(scene, camera);
  }
  requestAnimationFrame(tick);
})();

// The glitter balls, to scale where they stand: drawn and lit the same way in the player (app.js) and on the Live page
// (live/live.js). In every frame of a sequence their pixels follow the house's.
window.GlitterBalls = (function () {
  function build(B, group, GLOWS) {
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
      if (p.on === 'eaves') lines.push(...p.eaves, p.at[0], p.at[1] + B.radius, p.at[2]);
      else lines.push(p.at[0], p.at[1] - B.radius, p.at[2], p.at[0], 0, p.at[2]);   // its stake, down to the ground
    }
    const segments = (a, color, opacity) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3));
      group.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false })));
    };
    segments(rims, 0x4a4a50, 0.10);            // clear cups: their colour is the light's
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
    // and the light of each ball as a whole, which is what the street sees
    const halo = new THREE.BufferGeometry(), glow = new Float32Array(B.places.length * 3);
    halo.setAttribute('position', new THREE.Float32BufferAttribute(B.places.flatMap((p) => p.at), 3));
    halo.setAttribute('color', new THREE.BufferAttribute(glow, 3));
    for (const [size, map, opacity] of [[B.radius * 11, GLOWS[0][1], 1], [B.radius * 3.4, GLOWS[1][1], 1]]) {
      const p = new THREE.Points(halo, new THREE.PointsMaterial({ size, map, vertexColors: true, transparent: true, opacity,
        blending: THREE.AdditiveBlending, depthWrite: false }));
      p.renderOrder = 2;
      group.add(p);
    }
    return { geo, colors, count, halo, glow, each: n };
  }

  // colour them from a frame: d the bytes, base where the balls' pixels start in it, lut byte -> displayed level
  function paint(balls, d, base, lut) {
    const { geo, colors, count } = balls;
    for (let i = 0; i < count * 3; i++) colors[i] = lut[d[base + i]];
    geo.attributes.color.needsUpdate = true;
    const { halo, glow, each } = balls;
    for (let b = 0; b < glow.length / 3; b++) {
      const sum = [0, 0, 0];
      for (let k = b * each; k < (b + 1) * each; k++) for (let c = 0; c < 3; c++) sum[c] += d[base + k * 3 + c];
      const top = Math.max(...sum), level = lut[Math.min(255, Math.round(4 * top / each))];
      for (let c = 0; c < 3; c++) glow[b * 3 + c] = top ? level * sum[c] / top : 0;
    }
    halo.attributes.color.needsUpdate = true;
  }

  function dark(balls) {
    for (const [a, g] of [[balls.colors, balls.geo], [balls.glow, balls.halo]]) { a.fill(0); g.attributes.color.needsUpdate = true; }
  }

  return { build, paint, dark };
})();

/* What the page's two 3D figures (ball.js and cup.js) share: the model's numbers, three.js (r128, as the player and the
   box use) and its orbit controls, each fetched once, when a figure first comes near the screen. */
window.glitterFigure = (() => {
  const add = src => new Promise((ok, fail) => {
    const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = fail; document.body.appendChild(s);
  });
  let ready;
  const get = async src => {
    const data = fetch(src).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
    if (!window.THREE) await add('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js');
    await add('https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js');
    return data;
  };
  return (fig, draw, failed) => {
    const io = new IntersectionObserver(async ([e]) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      try { draw(await (ready = ready || get(fig.dataset.model))); } catch (err) { console.error(err); failed(); }
    }, { rootMargin: '400px' });
    io.observe(fig);
  };
})();

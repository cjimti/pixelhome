// Notice a new release. A page saved to a phone's home screen is restored from memory for days and never reloads,
// so each page checks /version.json (written by every build, fetched past every cache) against the release it was
// built from: when it opens, when it comes back to the foreground and every few minutes. On a new release an idle
// page reloads itself at a fresh URL (so no cache can hand back the old page); while sound or a show is playing it
// shows a bar to tap instead, so nobody's show is cut off.
(function () {
  var me = document.currentScript, mine = me && me.dataset.version;
  if (!mine || mine === 'dev') return;
  var bar = null, checking = false;

  function busy() {
    try { return !!(window.pixelhomeBusy && window.pixelhomeBusy()); } catch (e) { return false; }
  }

  function go(v) {
    var u = new URL(location.href);
    u.searchParams.set('v', v);
    location.replace(u.toString());
  }

  function offer(v) {
    if (bar) return;
    bar = document.createElement('button');
    bar.type = 'button';
    bar.textContent = 'A new version of Pixelhome is out. Tap to update.';
    bar.style.cssText = 'position:fixed;left:50%;bottom:calc(16px + env(safe-area-inset-bottom));transform:translateX(-50%);' +
      'z-index:9999;max-width:calc(100% - 32px);padding:12px 18px;border:0;border-radius:999px;font:600 15px/1.3 system-ui,sans-serif;' +
      'color:#0b0a09;background:var(--accent,#ff6a1f);box-shadow:0 6px 24px rgba(0,0,0,.5);cursor:pointer';
    bar.addEventListener('click', function () { go(v); });
    document.body.appendChild(bar);
  }

  function check() {
    if (checking || document.visibilityState === 'hidden') return;
    checking = true;
    fetch('/version.json?t=' + Date.now(), { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        var v = d && d.version;
        if (!v || v === mine) return;
        if (busy()) offer(v); else go(v);
      })
      .catch(function () { /* offline: try again later */ })
      .then(function () { checking = false; });
  }

  check();
  document.addEventListener('visibilitychange', check);
  window.addEventListener('pageshow', function (e) { if (e.persisted) check(); });
  setInterval(check, 5 * 60 * 1000);
})();

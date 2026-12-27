/* MIRA deck player. Every slide is a stack of layers exported from pen.dev at their exact positions;
   the player only adds motion. Keys: → / Space next, ← back, Home / End, R replay, F full screen,
   N notes, P presenter window. */
(() => {
  const DECK = window.DECK;
  const SLIDES = DECK.slides;
  const W = 1920, H = 1080;
  const EASE_OUT = 'cubic-bezier(.2,.8,.2,1)';
  const EASE_CAM = 'cubic-bezier(.65,0,.35,1)';
  const EASE_FALL = 'cubic-bezier(.55,0,.9,.6)';
  const EASE_FLY = 'cubic-bezier(.34,1.4,.44,1)';
  const PRESENTER = new URLSearchParams(location.search).has('presenter');

  const stage = document.getElementById('stage');
  const notesBox = document.getElementById('notes');
  const hint = document.getElementById('hint');
  let current = -1;
  let presenterWin = null;
  let scene = null;   // the live scene controller of the current slide, if any

  // ───────── helpers ─────────
  const el = (tag, cls, parent) => { const e = document.createElement(tag); if (cls) e.className = cls; if (parent) parent.appendChild(e); return e; };
  const img = (L, parent, cls = 'layer') => {
    const i = el('img', cls, parent);
    i.src = L.src; i.alt = ''; i.decoding = 'async'; i.draggable = false;
    Object.assign(i.style, { left: L.x + 'px', top: L.y + 'px', width: L.w + 'px', height: L.h + 'px' });
    return i;
  };
  const byId = (slide, id) => slide.layers.find((L) => L.id === id);
  const area = (L) => L.w * L.h;
  const isWash = (L) => area(L) > 0.3 * W * H;
  const anim = (node, frames, opts) => node.animate(frames, { fill: 'both', ...opts });
  const counterColor = (s) => (s.bg.toUpperCase() === '#FFFFFF' ? '#6B717C' : '#8FA3BF');

  function fit() {
    const s = Math.min(innerWidth / W, innerHeight / H);
    stage.style.transform = `translate(-50%, -50%) scale(${s})`;
  }

  function readingOrder(layers) {
    return [...layers].sort((a, b) => {
      const ra = Math.round(a.y / 48), rb = Math.round(b.y / 48);
      return ra - rb || a.x - b.x;
    });
  }

  // ───────── the default build: blur-slide in reading order ─────────
  function build(root, nodes, { delay = 80 } = {}) {
    const washes = nodes.filter(([L]) => isWash(L));
    const rest = readingOrder(nodes.filter(([L]) => !isWash(L)).map(([L]) => L))
      .map((L) => nodes.find(([M]) => M === L));
    washes.forEach(([, n]) => anim(n, [{ opacity: 0 }, { opacity: 1 }], { duration: 1100, delay, easing: 'ease-out' }));
    const step = Math.min(70, 1300 / Math.max(1, rest.length));
    rest.forEach(([, n], i) => anim(n, [
      { opacity: 0, transform: 'translateY(24px)', filter: 'blur(6px)' },
      { opacity: 1, transform: 'none', filter: 'blur(0)' },
    ], { duration: 650, delay: delay + 120 + i * step, easing: EASE_OUT }));
  }

  // ───────── render a slide (static), returning its root and layer nodes ─────────
  function render(s, parent = stage) {
    const root = el('div', 'slide', parent);
    root.style.background = s.bg;
    const nodes = s.layers.map((L) => [L, img(L, root)]);
    return { root, nodes };
  }

  function addCounter(root, s, i) {
    const c = el('div', '', root);
    c.textContent = `${String(i + 1).padStart(2, '0')} / ${SLIDES.length}`;
    Object.assign(c.style, {
      position: 'absolute', right: '120px', top: '1004px', font: '400 20px "Geist Mono", monospace',
      color: counterColor(s), letterSpacing: '.02em',
    });
    return c;
  }

  function addVideo(root, s) {
    const v = s.video; if (!v) return null;
    const vid = el('video', '', root);
    Object.assign(vid, { src: v.src, poster: v.poster, muted: true, playsInline: true, preload: 'auto' });
    vid.setAttribute('muted', ''); vid.setAttribute('playsinline', '');
    Object.assign(vid.style, { left: v.x + 'px', top: v.y + 'px', width: v.w + 'px', height: v.h + 'px' });
    setTimeout(() => { vid.currentTime = 0; vid.play().catch(() => {}); }, 900);
    return vid;
  }

  // ───────── slide 9: graze-face-tour ─────────
  const GRAZE = {
    title: ['l4f4E', 'SFpHi', 'U3JyE'],
    pieces: ['LGlEa', 'Ejldz', 'szLxk', 'e3O1M'], // 01 rule · 02 share · 03 suggestions · 04 still true
    drops: [0.2, 0.34, 0.52, 0.66],
    T: 4600, LIFT: 170,
  };
  function playGraze(s, root) {
    root.innerHTML = '';
    root.style.background = s.bg;
    root.style.perspective = '1300px';
    root.style.perspectiveOrigin = '50% 30%';
    const rig = el('div', 'rig', root);
    const titleNodes = [];
    s.layers.forEach((L) => {
      if (GRAZE.title.includes(L.id)) { titleNodes.push([L, img(L, root)]); return; }
      const k = GRAZE.pieces.indexOf(L.id);
      if (k < 0) {
        const n = img(L, rig);
        if (L.y < 0 || L.w > 1300) anim(n, [{ opacity: 0, filter: 'blur(3px)' }, { opacity: 1, filter: 'blur(0)' }], { duration: 1400, easing: 'ease-out' });
        return;
      }
      const shade = img(L, rig, 'layer shade');
      const lift = el('div', 'lift', rig);
      const piece = img({ ...L, x: 0, y: 0 }, lift);
      Object.assign(lift.style, { left: L.x + 'px', top: L.y + 'px', width: L.w + 'px', height: L.h + 'px' });
      const at = GRAZE.drops[k] * GRAZE.T, fall = 950;
      anim(lift, [
        { transform: `translateZ(${GRAZE.LIFT}px)`, offset: 0 },
        { transform: `translateZ(${GRAZE.LIFT}px)`, offset: at / (at + fall) },
        { transform: 'translateZ(26px)', offset: (at + fall * 0.82) / (at + fall), easing: EASE_OUT },
        { transform: 'translateZ(0)', offset: 1 },
      ], { duration: at + fall, easing: 'linear' });
      anim(piece, [{ filter: 'brightness(1.28)' }, { filter: 'brightness(1.28)', offset: at / (at + fall) }, { filter: 'brightness(1)' }],
        { duration: at + fall });
      anim(shade, [
        { opacity: 0.55, transform: 'translate(10px, 30px) scale(1.12)', filter: 'brightness(0) blur(26px)' },
        { opacity: 0.55, transform: 'translate(10px, 30px) scale(1.12)', filter: 'brightness(0) blur(26px)', offset: at / (at + fall) },
        { opacity: 0, transform: 'translate(0, 0) scale(1)', filter: 'brightness(0) blur(4px)' },
      ], { duration: at + fall, easing: EASE_FALL });
    });
    anim(rig, [
      { transform: 'translate3d(380px, 150px, 230px) rotateX(52deg) rotateZ(-7deg)' },
      { transform: 'translate3d(-90px, 90px, 160px) rotateX(36deg) rotateZ(4deg)', offset: 0.55 },
      { transform: 'none' },
    ], { duration: GRAZE.T, easing: 'cubic-bezier(.45,0,.2,1)' });
    titleNodes.forEach(([, n], i) => anim(n, [
      { opacity: 0, transform: 'translateY(24px)', filter: 'blur(8px)' },
      { opacity: 1, transform: 'none', filter: 'blur(0)' },
    ], { duration: 800, delay: GRAZE.T - 700 + i * 140, easing: EASE_OUT }));
  }

  // ───────── slide 35: outro-group-photo-launch ─────────
  const OUTRO = {
    fly: ['inCzr', 'Laxlt', 'QcEbv', 'yPhV1', 'jpRLV', 'fhYXG', 'U2qSK', 'qmK0N', 'EZrBa'],
    stage: 'bNbWk', mark: ['YjzCA', 'PktXH'], hero: 'rrsMO', rule: 'KUz8e', names: 'Ji4dv',
  };
  function playOutro(s, root) {
    root.innerHTML = '';
    root.style.background = s.bg;
    root.style.perspective = '1400px';
    const rig = el('div', 'rig', root);
    const sweep = el('div', 'sweep', root);
    const flyNodes = [];
    s.layers.forEach((L, i) => {
      const n = img(L, rig);
      const k = OUTRO.fly.indexOf(L.id);
      if (k >= 0) {
        flyNodes.push(n);
        const cx = L.x + L.w / 2 - W / 2, cy = L.y + L.h / 2 - H / 2;
        const len = Math.hypot(cx, cy) || 1, d = 380 + (k % 3) * 60;
        const dx = (cx / len) * d, dy = (cy / len) * d, rot = (k % 2 ? 1 : -1) * (8 + (k % 4) * 2);
        anim(n, [
          { opacity: 0, transform: `translate(${dx}px, ${dy}px) rotate(${rot}deg) scale(1.12)`, filter: 'blur(7px)' },
          { opacity: 1, transform: 'none', filter: 'blur(0)', offset: 0.9 },
          { opacity: 1, transform: 'none', filter: 'blur(0)' },
        ], { duration: 520, delay: 130 + k * 100, easing: EASE_FLY });
      } else if (L.id === OUTRO.stage) {
        anim(n, [{ opacity: 0 }, { opacity: 1, filter: 'brightness(1.45)', offset: 0.75 }, { opacity: 1, filter: 'brightness(1)' }],
          { duration: 1950, delay: 0, easing: 'ease-out' });
      } else if (OUTRO.mark.includes(L.id)) {
        anim(n, [{ opacity: 0 }, { opacity: 1 }], { duration: 700, delay: 250, easing: 'ease-out' });
      } else if (L.id === OUTRO.hero) {
        anim(n, [
          { opacity: 0, transform: 'scale(1.07)', filter: 'blur(12px)' },
          { opacity: 1, transform: 'scale(.995)', filter: 'blur(0)', offset: 0.7 },
          { opacity: 1, transform: 'none', filter: 'blur(0)' },
        ], { duration: 560, delay: 1400, easing: EASE_OUT });
      } else if (L.id === OUTRO.rule) {
        n.style.transformOrigin = '50% 50%';
        anim(n, [{ transform: 'scaleX(0)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 420, delay: 1930, easing: EASE_OUT });
      } else if (L.id === OUTRO.names) {
        anim(n, [
          { opacity: 0, transform: 'translateY(16px)', filter: 'blur(6px)' },
          { opacity: 1, transform: 'none', filter: 'blur(0)' },
        ], { duration: 700, delay: 2200, easing: EASE_OUT });
      } else {
        // dust specks and soft lights: deterministic fade-in, then a slow twinkle
        anim(n, [{ opacity: 0 }, { opacity: 1 }], { duration: 900, delay: 600 + (i % 12) * 60, easing: 'ease-out' });
        n.animate([{ opacity: 1 }, { opacity: 0.45 }, { opacity: 1 }],
          { duration: 2200 + (i % 5) * 380, delay: 1600 + (i % 7) * 170, iterations: Infinity, easing: 'ease-in-out' });
      }
    });
    // the group steps back a little while the title lands, then returns
    flyNodes.forEach((n) => n.animate([{ opacity: 1 }, { opacity: 0.86 }, { opacity: 1 }],
      { duration: 1400, delay: 1400, easing: 'ease-in-out', composite: 'replace' }));
    anim(rig, [{ transform: 'rotateX(4deg) scale(1.06)' }, { transform: 'none' }], { duration: 1330, easing: EASE_OUT });
    anim(sweep, [{ left: '-600px', opacity: 0 }, { opacity: 0.12, offset: 0.5 }, { left: '1920px', opacity: 0 }],
      { duration: 420, delay: 70, easing: 'ease-in-out' });
  }

  // ───────── the v7 camera: one window, matched between beats ─────────
  const viewportOf = (s) => s.layers.reduce((a, b) => (area(b) > area(a) ? b : a));
  function cameraMove(prev, s, outRoot, inNodes) {
    const a = prev.window, b = s.window;
    const vpL = viewportOf(s);
    const inVp = inNodes.find(([L]) => L === vpL)[1];
    const same = a.every((v, k) => Math.abs(v - b[k]) < 1);
    const sc = a[2] / b[2];
    inVp.style.transformOrigin = '0 0';
    if (same) {
      anim(inVp, [{ opacity: 0 }, { opacity: 1 }], { duration: 480, easing: 'ease-out' });
    } else {
      const tx = a[0] - b[0] * sc, ty = a[1] - b[1] * sc;
      anim(inVp, [
        { transform: `translate(${tx}px, ${ty}px) scale(${sc})`, opacity: 0 },
        { opacity: 1, offset: 0.45 },
        { transform: 'none', opacity: 1 },
      ], { duration: 900, easing: EASE_CAM });
      const outVp = [...outRoot.querySelectorAll('img')].find((n) => n.getAttribute('src') === viewportOf(prev).src);
      if (outVp) {
        const so = b[2] / a[2];
        outVp.style.transformOrigin = '0 0';
        anim(outVp, [{ transform: 'none' }, { transform: `translate(${b[0] - a[0] * so}px, ${b[1] - a[1] * so}px) scale(${so})` }],
          { duration: 900, easing: EASE_CAM });
      }
    }
    // narration and beat label: a short blur-slide
    build(null, inNodes.filter(([L]) => L !== vpL), { delay: 260 });
  }

  // ───────── navigation ─────────
  function show(i, { replay = false } = {}) {
    i = Math.max(0, Math.min(SLIDES.length - 1, i));
    if (i === current && !replay) return;
    const prev = current >= 0 ? SLIDES[current] : null;
    const s = SLIDES[i];
    const old = [...stage.querySelectorAll('.slide')];
    const camera = !replay && prev && prev.window && s.window && Math.abs(i - current) === 1;
    const { root, nodes } = render(s);
    root.style.zIndex = 2;

    if (scene) { scene.stop(); scene = null; }
    if (s.kind === 'scene') {
      scene = window.SCENES.mount(s.scene, root);
      if (prev && i < current) scene.go(scene.count() - 1, { instant: true }); else scene.go(0);
    } else if (s.kind === 'graze') playGraze(s, root);
    else if (s.kind === 'outro') playOutro(s, root);
    else if (camera) cameraMove(prev, s, old[old.length - 1], nodes);
    else build(root, nodes);
    addVideo(root, s);
    if (s.kind !== 'outro') addCounter(root, s, i);

    old.forEach((o) => {
      o.style.zIndex = 1;
      o.querySelectorAll('video').forEach((v) => v.pause());
      const a = o.animate([{ opacity: 1 }, { opacity: 0 }], { duration: camera ? 900 : 240, easing: 'ease-out', fill: 'forwards' });
      a.onfinish = () => o.remove();
    });
    if (camera) {
      // the outgoing narration leaves quickly; the window carries the move
      old.forEach((o) => [...o.querySelectorAll('img')].forEach((n) => {
        if (n.getAttribute('src') !== viewportOf(prev).src) n.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 220, fill: 'forwards' });
      }));
    }

    current = i;
    history.replaceState(null, '', `#${i + 1}`);
    notesBox.textContent = s.notes || '';
    preload(i + 1); preload(i + 2);
    syncPresenter();
  }

  function preload(i) {
    const s = SLIDES[i]; if (!s) return;
    s.layers.forEach((L) => { const p = new Image(); p.src = L.src; });
  }

  // ───────── presenter window ─────────
  function syncPresenter() {
    if (presenterWin && !presenterWin.closed) presenterWin.postMessage({ type: 'slide', i: current, cue: scene ? scene.at : -1, cues: scene ? scene.count() : 0 }, '*');
  }

  function presenterView() {
    document.body.classList.add('presenter');
    const pv = el('div', 'pv', document.body);
    const left = el('div', '', pv), right = el('div', '', pv);
    const meta = el('div', 'meta', left);
    const pos = el('span', '', meta), clock = el('span', '', meta);
    el('h2', '', left).textContent = 'Now';
    const now = el('div', 'now', left);
    el('h2', '', right).textContent = 'Next';
    const next = el('div', 'next', right);
    el('h2', '', right).style.marginTop = '24px';
    right.lastChild.textContent = 'Notes';
    const notes = el('div', 'notes', right);
    const t0 = Date.now();
    setInterval(() => {
      const t = Math.floor((Date.now() - t0) / 1000);
      clock.textContent = `${String(Math.floor(t / 60)).padStart(2, '0')}:${String(t % 60).padStart(2, '0')}`;
    }, 500);
    const thumb = (box, s) => {
      box.innerHTML = '';
      if (!s) return;
      const t = el('div', 'thumb', box);
      t.style.background = s.bg;
      s.layers.forEach((L) => img(L, t));
      if (s.kind === 'scene') { const m = el('div', '', t); m.textContent = 'Live scene · ' + s.scene; Object.assign(m.style, { position: 'absolute', left: '120px', top: '480px', font: '400 90px Newsreader', color: '#1B1E24' }); }
      const k = box.clientWidth / W;
      t.style.transform = `scale(${k})`;
    };
    let idx = 0;
    const draw = () => {
      pos.textContent = `${String(idx + 1).padStart(2, '0')} / ${SLIDES.length}` + (cue >= 0 ? `  ·  cue ${cue + 1} of ${cues}` : '');
      thumb(now, SLIDES[idx]); thumb(next, SLIDES[idx + 1]);
      notes.textContent = SLIDES[idx].notes || '';
    };
    let cue = -1, cues = 0;
    addEventListener('message', (e) => { if (e.data && e.data.type === 'slide') { idx = e.data.i; cue = e.data.cue; cues = e.data.cues; draw(); } });
    addEventListener('resize', draw);
    addEventListener('keydown', (e) => {
      const go = { ArrowRight: 1, ' ': 1, PageDown: 1, ArrowLeft: -1, PageUp: -1 }[e.key];
      if (go && window.opener) { e.preventDefault(); window.opener.postMessage({ type: 'go', d: go }, '*'); }
    });
    draw();
  }

  // ───────── boot ─────────
  if (PRESENTER) { presenterView(); return; }
  addEventListener('resize', fit); fit();
  const next = () => { if (scene && scene.at < scene.count() - 1) { scene.go(scene.at + 1); syncPresenter(); } else show(current + 1); };
  const back = () => { if (scene && scene.at > 0) { scene.go(scene.at - 1, { instant: true }); syncPresenter(); } else show(current - 1); };
  addEventListener('message', (e) => { if (e.data && e.data.type === 'go') (e.data.d > 0 ? next() : back()); });
  addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key;
    if (k === 'ArrowRight' || k === ' ' || k === 'PageDown' || k === 'Enter') { e.preventDefault(); next(); }
    else if (k === 'ArrowLeft' || k === 'PageUp' || k === 'Backspace') { e.preventDefault(); back(); }
    else if (k === 'Home') show(0);
    else if (k === 'End') show(SLIDES.length - 1);
    else if (k === 'r' || k === 'R') { if (scene) scene.replay(); else show(current, { replay: true }); }
    else if (k === 'f' || k === 'F') { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); }
    else if (k === 'n' || k === 'N') notesBox.hidden = !notesBox.hidden;
    else if (k === 'p' || k === 'P') { presenterWin = window.open('index.html?presenter', 'mira-presenter', 'width=1280,height=800'); setTimeout(syncPresenter, 600); }
  });
  stage.addEventListener('click', next);
  addEventListener('hashchange', () => {
    const n = parseInt(location.hash.slice(1), 10);
    if (Number.isFinite(n) && n - 1 !== current) show(n - 1, { replay: true });
  });
  setTimeout(() => { hint.style.opacity = 0; }, 4500);
  const start = parseInt(location.hash.slice(1), 10);
  show(Number.isFinite(start) ? start - 1 : 0);
})();

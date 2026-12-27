/* Live product scenes: the MIRA Mac app recreated in HTML (from the approved v7 pen.dev frames, real demo text),
   driven cue by cue. Each click plays one cue; going back jumps to the end of the previous cue instantly.
   Motion follows video-shotcraft cards: element-body-moves, list-reveal, cursor-flyover,
   chip-grid-single-select-blackout, glass-pill-dictation-typing, canvas-materialize-moves, scan-bracket-sweep,
   crash-zoom-punch, type-rhythm-sync, row-embed, pill-slot-cycle, scanline-annotate-focus, shot-transitions,
   grain-dissolve. */
(() => {
  const WIN_W = 1416, WIN_H = 766;            // the app window, in its own units
  const HOME = { x: 252, y: 214, s: 1 };       // where the window sits on the 1920×1080 stage at rest
  const C = { ink: '#1B1E24', ink2: '#5A606B', ink3: '#6B717C', line: '#E2E5EA', bg: '#F6F7F9', surf: '#FBFCFD',
    accent: '#3E5F8A', wash: '#E5ECF5', chip: '#E9ECF0' };
  const E = { out: 'cubic-bezier(.2,.8,.2,1)', cam: 'cubic-bezier(.65,0,.35,1)', spring: 'cubic-bezier(.34,1.4,.44,1)',
    fall: 'cubic-bezier(.55,0,.9,.6)', quint: 'cubic-bezier(.22,1,.36,1)' };

  // ───────── tiny DOM + motion kit ─────────
  let INSTANT = false;      // when true, every tween lands on its last frame at once
  let timers = [];
  const later = (ms, f) => { if (INSTANT) { f(); return; } timers.push(setTimeout(f, ms)); };
  const clearTimers = () => { timers.forEach(clearTimeout); timers = []; };
  const h = (tag, style = {}, parent, text) => {
    const e = document.createElement(tag);
    Object.assign(e.style, style);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  };
  const abs = (x, y, w, hgt, more = {}) => ({ position: 'absolute', left: x + 'px', top: y + 'px',
    ...(w != null ? { width: w + 'px' } : {}), ...(hgt != null ? { height: hgt + 'px' } : {}), ...more });
  const font = (size, weight = 400, family = 'Geist', color = C.ink) => ({
    fontFamily: `"${family}", system-ui, sans-serif`, fontSize: size + 'px', fontWeight: weight, color, lineHeight: 1.3 });
  const tw = (el, frames, { d = 600, delay = 0, e = E.out } = {}) =>
    el.animate(frames, { duration: INSTANT ? 0 : d, delay: INSTANT ? 0 : delay, easing: e, fill: 'forwards' });
  const show = (el, { d = 500, delay = 0, y = 16, blur = 6 } = {}) => tw(el, [
    { opacity: 0, transform: `translateY(${y}px)`, filter: `blur(${blur}px)` },
    { opacity: 1, transform: 'none', filter: 'blur(0)' }], { d, delay });
  const hide = (el, { d = 300, delay = 0 } = {}) => tw(el, [{ opacity: 1 }, { opacity: 0 }], { d, delay, e: 'ease-out' });
  const dim = (el, to = 0.35, d = 400) => tw(el, [{ opacity: to }], { d });

  const ICON = {
    check: '<path d="M4 9.5l3.2 3.2L14 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    arrowUp: '<path d="M9 14V4M4.5 8.5L9 4l4.5 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    plus: '<path d="M9 3.5v11M3.5 9h11" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
    doc: '<path d="M5 2.5h5.5L14 6v9.5H5z M10.5 2.5V6H14 M7.5 9.5h4 M7.5 12h4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>',
    building: '<path d="M3 15.5h12M4.5 15.5V7l4.5-3 4.5 3v8.5M7 15.5v-4h4v4M7 8.5h.01M11 8.5h.01" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>',
    scale: '<path d="M9 3v12M5 15.5h8M3.5 6h11M6 6l-2.5 5a2.5 2.5 0 005 0zM12 6l-2.5 5a2.5 2.5 0 005 0z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/>',
    chart: '<path d="M3 15h12M5 12l3-3 2.5 2L15 6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
    people: '<path d="M6.5 8.5a2.5 2.5 0 100-5 2.5 2.5 0 000 5zM2.5 15c0-2.2 1.8-4 4-4s4 1.8 4 4M12 8a2 2 0 100-4M13 11c1.6.3 2.8 1.8 2.8 3.5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>',
    dots: '<path d="M4.5 9h.01M9 9h.01M13.5 9h.01" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
    person: '<path d="M9 8.5a3 3 0 100-6 3 3 0 000 6zM3.5 15.5c0-3 2.5-5 5.5-5s5.5 2 5.5 5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
  };
  const icon = (name, size, color, parent, style = {}) => {
    const s = h('span', { display: 'inline-block', width: size + 'px', height: size + 'px', color, flex: 'none', ...style }, parent);
    s.innerHTML = `<svg viewBox="0 0 18 18" width="${size}" height="${size}">${ICON[name]}</svg>`;
    return s;
  };
  const caret = (parent, color = C.ink, hgt = '1.1em') => {
    const c = h('span', { display: 'inline-block', width: '2px', height: hgt, background: color, marginLeft: '2px',
      verticalAlign: 'text-bottom' }, parent);
    c.animate([{ opacity: 1 }, { opacity: 1, offset: .5 }, { opacity: 0, offset: .51 }, { opacity: 0 }], { duration: 1000, iterations: Infinity });
    return c;
  };
  // glass-pill-dictation-typing: caret leads, characters land at a steady rate
  const type = (el, text, { cps = 26, delay = 0, done } = {}) => {
    const t = h('span', {}, el); const c = caret(el);
    if (INSTANT) { t.textContent = text; c.remove(); done && done(); return; }
    let i = 0;
    const step = () => { i += 1; t.textContent = text.slice(0, i); if (i < text.length) timers.push(setTimeout(step, 1000 / cps * (text[i - 1] === ' ' ? 1.4 : 1))); else { done && done(); later(900, () => c.remove()); } };
    timers.push(setTimeout(step, delay));
  };
  // word-by-word stream (blur-slide per word)
  const stream = (el, text, { wps = 9, delay = 0, marks = [] } = {}) => {
    const words = text.split(' ');
    const spans = words.map((w, i) => { const s = h('span', { display: 'inline-block', whiteSpace: 'pre' }, el, w + (i < words.length - 1 ? ' ' : '')); return s; });
    spans.forEach((s, i) => tw(s, [{ opacity: 0, transform: 'translateY(6px)', filter: 'blur(4px)' }, { opacity: 1, transform: 'none', filter: 'blur(0)' }],
      { d: 380, delay: delay + i * (1000 / wps) }));
    return spans;
  };

  // ───────── the scene frame: narration, step label, world (camera), cursor ─────────
  function frame(root, title, total) {
    root.style.background = '#FFFFFF';
    const label = h('div', abs(120, 64, null, null, font(18, 400, 'Geist Mono', C.ink3)), root);
    const narr = h('div', abs(120, 96, 1500, null, { ...font(56, 400, 'Newsreader'), letterSpacing: '-1px', lineHeight: 1.1 }), root);
    const foot = h('div', abs(120, 1018, null, null, font(14, 400, 'Geist Mono', C.ink3)), root, "Recreated from the app's demo workspace");
    const view = h('div', abs(0, 0, 1920, 1080, { overflow: 'hidden', pointerEvents: 'none' }), root);
    const world = h('div', abs(0, 0, WIN_W, WIN_H, { transformOrigin: '0 0' }), view);
    const band = h('div', abs(0, 0, 1920, 250, { background: 'linear-gradient(#fff 0, #fff 175px, rgba(255,255,255,0) 250px)', pointerEvents: 'none', zIndex: 1 }), root);
    const bandB = h('div', abs(0, 990, 1920, 90, { background: 'linear-gradient(rgba(255,255,255,0), #fff 60%)', pointerEvents: 'none', zIndex: 1 }), root);
    view.style.zIndex = 0; narr.style.zIndex = label.style.zIndex = foot.style.zIndex = 2;
    let cam = { ...HOME };
    const place = (c) => `translate(${c.x}px, ${c.y}px) scale(${c.s})`;
    world.style.transform = place(cam);
    // focus a rect (window units) at stage point (cx, cy) with scale s
    const camTo = (rect, s, { cx = 960, cy = 640, d = 1100, e = E.cam, whip = false } = {}) => {
      const next = { s, x: cx - (rect[0] + rect[2] / 2) * s, y: cy - (rect[1] + rect[3] / 2) * s };
      const frames = whip
        ? [{ transform: place(cam), filter: 'blur(0)' }, { filter: 'blur(9px)', offset: .5 }, { transform: place(next), filter: 'blur(0)' }]
        : [{ transform: place(cam) }, { transform: place(next) }];
      tw(world, frames, { d, e });
      cam = next;
    };
    const camHome = (o = {}) => { tw(world, [{ transform: place(cam) }, { transform: place(HOME) }], { d: o.d || 1100, e: E.cam }); cam = { ...HOME }; };
    const setNarr = (text, i) => {
      label.textContent = `${title} · ${i + 1} of ${total}`;
      if (narr.dataset.t === text) return;
      narr.dataset.t = text;
      narr.textContent = text;
      show(narr, { d: 650, y: 18, blur: 8 });
    };
    // cursor-flyover: an arrow cursor that glides, presses, and leaves a ripple (lives in window units)
    const cursor = h('div', abs(0, 0, 26, 32, { opacity: 0, zIndex: 50, filter: 'drop-shadow(0 2px 3px rgba(0,0,0,.25))' }), world);
    cursor.innerHTML = '<svg viewBox="0 0 26 32" width="26" height="32"><path d="M3 2l19 15.5-8.6 1.2 5 9.7-3.6 1.8-5-9.8L3 25z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    let cur = { x: 1300, y: 760 };
    const point = (x, y, { d = 900, delay = 0 } = {}) => {
      tw(cursor, [{ opacity: 1, transform: `translate(${cur.x}px, ${cur.y}px)` }, { opacity: 1, transform: `translate(${x}px, ${y}px)` }], { d, delay, e: E.quint });
      cur = { x, y };
    };
    const click = (delay = 0, target) => {
      later(delay, () => {
        const r = h('div', abs(cur.x - 18, cur.y - 18, 36, 36, { borderRadius: '50%', border: `2px solid ${C.accent}`, zIndex: 49 }), world);
        tw(r, [{ opacity: .9, transform: 'scale(.3)' }, { opacity: 0, transform: 'scale(1.6)' }], { d: 520, e: 'ease-out' });
        later(560, () => r.remove());
        if (target) tw(target, [{ transform: 'scale(1)' }, { transform: 'scale(.97)' }, { transform: 'scale(1)' }], { d: 260 });
      });
    };
    const cursorAway = (delay = 0) => { tw(cursor, [{ opacity: 1 }, { opacity: 0 }], { d: 300, delay }); };
    return { root, world, view, camTo, camHome, setNarr, point, click, cursorAway, get cam() { return cam; } };
  }

  // the Mac window shell
  function windowShell(world, { sidebar = false } = {}) {
    const win = h('div', abs(0, 0, WIN_W, WIN_H, { background: C.bg, borderRadius: '14px', border: `1px solid ${C.line}`,
      boxShadow: '0 40px 90px rgba(15,23,42,.16), 0 8px 24px rgba(15,23,42,.08)', overflow: 'hidden' }), world);
    const chrome = h('div', abs(0, 0, WIN_W, 42), win);
    ['#FF6058', '#FFBD2F', '#29CA42'].forEach((c, i) => h('div', abs(15 + i * 20, 15, 12, 12, { borderRadius: '50%', background: c }), chrome));
    h('div', abs(81, 11, null, null, font(16.5, 650, 'Geist', '#46494E')), chrome, 'MIRA');
    const body = h('div', abs(0, 42, WIN_W, WIN_H - 42, { overflow: 'hidden' }), win);
    return { win, body };
  }

  // ═════════════════════════ ONBOARDING ═════════════════════════
  const ROLES = [
    ['building', 'Founder or executive', 'Deciding whether and how to enter'],
    ['scale', 'Legal or compliance', 'Working out what applies and what it takes'],
    ['chart', 'Investment or strategy', 'Assessing a market, a target or a deal'],
    ['people', 'Consultant or adviser', 'Researching for a client'],
    ['dots', 'Something else', 'Tell MIRA in a few words'],
  ];
  const GOAL = 'Buy a licensed sharia multifinance company in Indonesia';
  const EXAMPLES = [
    'Can a foreign company buy a licensed sharia multifinance company in Indonesia?',
    'What does OJK require before a sharia P2P lending platform can operate?',
    'How much paid-up capital does a sharia financing company need?',
  ];
  const RESTATE = ['So you want to know whether a foreign company', ' can buy ', 'a sharia multifinance company in Indonesia, what', ' ownership limits ',
    'apply, and what', ' OJK approval ', 'is required.'];
  const PLAN = [
    ['Can a foreign company own a sharia multifinance company in Indonesia?', 'This determines whether your planned market entry approach is even possible.'],
    ['What is the maximum foreign ownership allowed in a sharia multifinance company?', 'You need to know how much of the company you can acquire.'],
    ['What OJK approvals are required for foreign acquisition of a multifinance company?', 'You need to know what regulatory process to prepare for.'],
    ['What are the requirements to change ownership of a sharia multifinance company?', 'This affects what conditions you must meet to complete the purchase.'],
  ];
  const COL = 278, COLW = 860;

  function onboarding(root) {
    const F = frame(root, 'Onboarding', 11);
    const { world } = F;
    // hook: a lone empty prompt box, on the stage itself
    const hook = h('div', abs(660, 500, 600, 64, { borderRadius: '32px', background: '#F7F8FA', border: `1px solid ${C.line}`,
      boxShadow: '0 10px 30px rgba(15,23,42,.06)', display: 'flex', alignItems: 'center', padding: '0 26px', gap: '10px', zIndex: 3 }), root);
    caret(hook, C.ink3, '26px');
    h('span', font(22, 400, 'Geist', '#9AA1AC'), hook, 'Ask anything');
    const shell = windowShell(world);
    const body = shell.body;
    world.style.opacity = 0;

    const steps = (n, parent) => {
      const s = h('div', abs(COL, 32, 140, 3), parent);
      [0, 1, 2].forEach((i) => h('div', abs(i * 46, 0, 37, 3, { borderRadius: '2px', background: i < n ? C.ink : C.line }), s));
      return s;
    };
    const screen = () => h('div', abs(0, 0, WIN_W, WIN_H - 42), body);

    // screen 1: role + goal
    const s1 = screen();
    steps(1, s1);
    h('div', abs(COL, 57, null, null, font(34, 650)), s1, 'Who are you researching as?');
    h('div', abs(COL, 108, null, null, font(22, 400, 'Geist', C.ink2)), s1, 'This shapes the questions MIRA suggests. You can change it later.');
    const rows = ROLES.map(([ic, t, d], i) => {
      const r = h('div', abs(COL, 156 + i * 68, COLW, 58, { background: C.surf, border: `1px solid ${C.line}`, borderRadius: '10px', opacity: 0 }), s1);
      icon(ic, 23, C.ink, r, abs(20, 17));
      h('div', abs(60, 6, null, null, font(21.3, 600)), r, t);
      h('div', abs(60, 32, null, null, font(18.4, 400, 'Geist', C.ink2)), r, d);
      const radio = h('div', abs(COLW - 46, 18, 22, 22, { borderRadius: '50%', border: '1.5px solid #8792A2', background: '#fff' }), r);
      return { r, radio };
    });
    const goalLbl = h('div', abs(COL, 512, null, null, font(20.4, 600)), s1, 'Your goal, in one line');
    const goal = h('div', abs(COL, 547, COLW, 70, { background: C.surf, border: `1px solid ${C.line}`, borderRadius: '10px',
      ...font(21, 400), display: 'flex', alignItems: 'center', padding: '0 20px' }), s1);
    const goalHint = h('span', { color: '#9AA1AC' }, goal, "For example: enter Indonesia's sharia lending market by buying a licensed multifinance company");
    const cont1 = h('div', abs(COL + COLW - 121, 644, 121, 43, { background: '#B9BEC7', borderRadius: '22px', ...font(18.4, 600, 'Geist', '#fff'),
      display: 'flex', alignItems: 'center', justifyContent: 'center' }), s1, 'Continue');
    [goalLbl, goal, cont1].forEach((e) => { e.style.opacity = 0; });

    // screen 2: question
    const s2 = screen(); s2.style.opacity = 0;
    steps(2, s2);
    h('div', abs(COL, 57, null, null, font(34, 650)), s2, 'What do you want to know?');
    const qField = h('div', abs(COL, 112, COLW, 96, { background: '#fff', border: `1.5px solid ${C.ink}`, borderRadius: '10px', padding: '16px 20px', ...font(22, 400) }), s2);
    const qHint = h('span', { color: '#9AA1AC' }, qField, 'Ask in your own words');
    h('div', abs(COL, 232, null, null, font(17, 400, 'Geist', C.ink2)), s2, 'Or start from one of these');
    const ex = EXAMPLES.map((t, i) => h('div', abs(COL, 262 + i * 46, COLW, 38, { background: '#F0F2F5', borderRadius: '8px', ...font(17.5, 400),
      display: 'flex', alignItems: 'center', padding: '0 14px', opacity: 0 }), s2, t));
    h('div', abs(COL, 430, 74, 38, { border: `1px solid ${C.line}`, borderRadius: '20px', background: '#fff', ...font(17, 500), display: 'flex', alignItems: 'center', justifyContent: 'center' }), s2, 'Back');
    const cont2 = h('div', abs(COL + COLW - 112, 430, 112, 38, { background: '#B9BEC7', borderRadius: '20px', ...font(17, 600, 'Geist', '#fff'), display: 'flex', alignItems: 'center', justifyContent: 'center' }), s2, 'Continue');

    // screen 2b: reading
    const s3 = screen(); s3.style.opacity = 0;
    steps(2, s3);
    const readQ = h('div', abs(COL + 40, 250, 780, null, font(31, 500)), s3, EXAMPLES[0]);
    const track = h('div', abs(COL + 40, 352, 780, 1.5, { background: C.line, overflow: 'hidden' }), s3);
    const bar = h('div', abs(0, -1, 180, 3.5, { background: C.ink, borderRadius: '2px' }), track);
    h('div', abs(COL + 40, 380, 780, null, font(21, 400, 'Geist', C.ink2)), s3, 'MIRA is reading your question and checking what the regulations cover.');
    const sweep = h('div', abs(COL - 120, 220, 200, 130, { background: 'linear-gradient(90deg, transparent, rgba(62,95,138,.14), transparent)', opacity: 0 }), s3);

    // screen 3: where to start
    const s4 = screen(); s4.style.opacity = 0;
    steps(3, s4);
    h('div', abs(COL, 57, null, null, font(34, 650)), s4, 'Where to start');
    const restate = h('div', abs(COL, 112, COLW, null, { ...font(23, 400), lineHeight: 1.45 }), s4);
    const marks = [];
    RESTATE.forEach((part, i) => {
      if (i % 2 === 1) { h('span', {}, restate, ' '); const m = h('span', { position: 'relative', whiteSpace: 'nowrap' }, restate, part.trim()); marks.push(m); h('span', {}, restate, ' '); }
      else part.split(' ').filter(Boolean).forEach((w) => { h('span', { display: 'inline-block' }, restate, w); h('span', {}, restate, ' '); });
    });
    const restateWords = [...restate.children].filter((e) => e.textContent.trim());
    const planRows = PLAN.map(([q, why], i) => {
      const r = h('div', abs(COL, 236 + i * 72, COLW, 66, { borderBottom: `1px solid ${C.line}`, opacity: 0, transformOrigin: '50% 0' }), s4);
      const box = h('div', abs(14, 12, 20, 20, { borderRadius: '4px', background: C.ink, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }), r);
      icon('check', 15, '#fff', box);
      h('div', abs(50, 8, 800, null, font(18.4, 600)), r, q);
      const whyEl = h('div', abs(50, 34, null, null, font(16, 400, 'Geist', C.ink2)), r, why);
      const ul = h('div', abs(50, 56, 0, 1.5, { background: C.accent, opacity: .7 }), r);
      return { r, whyEl, ul };
    });
    const addOwn = h('div', abs(COL, 532, null, null, { ...font(18, 400), display: 'flex', alignItems: 'center', gap: '8px', opacity: 0 }), s4);
    icon('plus', 17, C.ink, addOwn); h('span', {}, addOwn, 'Add your own question');
    const foot4 = h('div', abs(COL, 580, COLW, 40, { opacity: 0 }), s4);
    h('div', abs(0, 0, 74, 38, { border: `1px solid ${C.line}`, borderRadius: '20px', background: '#fff', ...font(17, 500), display: 'flex', alignItems: 'center', justifyContent: 'center' }), foot4, 'Back');
    h('div', abs(COLW - 340, 0, 150, 38, { ...font(17, 500), display: 'flex', alignItems: 'center' }), foot4, 'Just Chat for Now');
    const start = h('div', abs(COLW - 168, 0, 168, 38, { background: C.ink, borderRadius: '20px', ...font(17, 600, 'Geist', '#fff'), display: 'flex', alignItems: 'center', justifyContent: 'center' }), foot4, 'Start with 4 Pages');

    // the app's sidebar, for the payoff
    const side = h('div', abs(-300, 0, 290, WIN_H - 42, { background: '#EEF0F3', borderRight: `1px solid ${C.line}` }), body);
    [['Ask', 22], ['Watch', 60], ['Regulations', 98]].forEach(([t, y]) => h('div', abs(34, y, null, null, font(18, 500)), side, t));
    h('div', abs(22, 146, null, null, font(17, 500, 'Geist', C.ink2)), side, 'Research');
    const slots = PLAN.map((_, i) => [14, 178 + i * 104, 262, 94]);

    // iPhone, for the persona contrast (on the stage)
    const phone = h('div', abs(1290, 250, 392, 800, { borderRadius: '58px', background: '#0E0F12', padding: '13px', opacity: 0, zIndex: 3,
      boxShadow: '0 40px 90px rgba(15,23,42,.25)' }), root);
    h('img', { width: '100%', height: '100%', borderRadius: '46px', objectFit: 'cover', display: 'block' }, phone).src = 'assets/ui/phone-investor.png';
    const chipBox = h('div', abs(1290, 196, 392, 40, { overflow: 'hidden', opacity: 0, zIndex: 4, display: 'flex', justifyContent: 'center' }), root);
    const chipRail = h('div', { display: 'flex', flexDirection: 'column', alignItems: 'center' }, chipBox);
    ['Legal & compliance', 'Investment & strategy'].forEach((t) => {
      const c = h('div', { height: '40px', flex: 'none', boxSizing: 'border-box', display: 'flex', alignItems: 'center', gap: '8px', padding: '0 16px', borderRadius: '20px',
        background: C.wash, ...font(18, 600, 'Geist', C.accent) }, chipRail);
      icon('person', 17, C.accent, c); h('span', {}, c, t);
    });

    const NARR = ['Most AI tools start with an empty box.', 'MIRA starts with you.', 'Tell it your role.', 'Tell it your role.',
      'And her goal, in one line.', 'Then what she wants to know.', 'MIRA reads before it answers.', 'It understood.',
      'Four questions, each with its reason.', 'One sentence in. A research plan out.', 'Someone else gets a different plan.'];

    const cues = [
      // 0 hook
      () => { show(hook, { d: 700, y: 10 }); },
      // 1 grain-dissolve the empty box
      () => {
        const r = hook.getBoundingClientRect ? null : null; void r;
        for (let i = 0; i < 70; i++) {
          const px = 660 + ((i * 97) % 600), py = 500 + ((i * 53) % 64);
          const g = h('div', abs(px, py, 3 + (i % 3), 3 + (i % 3), { borderRadius: '50%', background: '#9AA1AC', zIndex: 3, opacity: 0 }), root);
          const ang = (i * 137.5) * Math.PI / 180, dist = 60 + (i % 7) * 26;
          tw(g, [{ opacity: .9, transform: 'none' }, { opacity: 0, transform: `translate(${Math.cos(ang) * dist}px, ${Math.sin(ang) * dist - 40}px) scale(.4)` }],
            { d: 900, delay: (i % 10) * 25, e: 'ease-out' });
          later(1100, () => g.remove());
        }
        tw(hook, [{ opacity: 1, filter: 'blur(0)', transform: 'none' }, { opacity: 0, filter: 'blur(10px)', transform: 'scale(1.04)' }], { d: 450 });
      },
      // 2 the window lands (contact shadow lift), roles reveal
      () => {
        tw(world, [{ opacity: 0, transform: `translate(${HOME.x}px, ${HOME.y + 70}px) scale(.96)` }, { opacity: 1, transform: `translate(${HOME.x}px, ${HOME.y}px) scale(1)` }], { d: 950, e: E.quint });
        rows.forEach(({ r }, i) => tw(r, [{ opacity: 0, transform: 'translateY(18px) scale(.98)' }, { opacity: 1, transform: 'none' }], { d: 520, delay: 420 + i * 90, e: E.spring }));
        [goalLbl, goal, cont1].forEach((e, i) => show(e, { delay: 900 + i * 80 }));
      },
      // 3 pick the role: cursor flies in, press, select, others dim
      () => {
        F.camTo([COL - 30, 150, COLW + 60, 360], 1.18, { cy: 600 });
        F.point(COL + 380, 156 + 68 + 34, { d: 1000, delay: 250 });
        F.click(1250, rows[1].r);
        later(1330, () => {
          tw(rows[1].r, [{ borderColor: C.line, boxShadow: 'none' }, { borderColor: C.ink, boxShadow: '0 0 0 3px rgba(62,95,138,.16)' }], { d: 260 });
          rows[1].radio.style.border = 'none';
          tw(rows[1].radio, [{ background: '#fff' }, { background: C.ink }], { d: 200 });
          icon('check', 15, '#fff', rows[1].radio, abs(3.5, 3.5));
          rows.forEach(({ r }, i) => { if (i !== 1) dim(r, .4); });
        });
      },
      // 4 her goal: pan down, type the goal
      () => {
        F.cursorAway();
        F.camTo([COL - 30, 500, COLW + 60, 200], 1.32, { cy: 640 });
        later(700, () => {
          goalHint.remove();
          tw(goal, [{ borderColor: C.line }, { borderColor: C.ink, boxShadow: '0 0 0 3px rgba(62,95,138,.14)' }], { d: 240 });
          type(goal, GOAL, { cps: 24, done: () => {
            tw(cont1, [{ background: '#B9BEC7' }, { background: C.ink }], { d: 260 });
            tw(cont1, [{ transform: 'scale(1)' }, { transform: 'scale(1.06)' }, { transform: 'scale(1)' }], { d: 500, delay: 200 });
          } });
        });
      },
      // 5 the question: push to step 2, examples enter, pick one, it flows into the field
      () => {
        F.camHome({ d: 900 });
        F.point(COL + COLW - 60, 666, { d: 500 });
        F.click(520, cont1);
        later(650, () => {
          tw(s1, [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateX(-70px)' }], { d: 520, e: E.cam });
          tw(s2, [{ opacity: 0, transform: 'translateX(90px)' }, { opacity: 1, transform: 'none' }], { d: 620, e: E.cam });
          ex.forEach((e, i) => tw(e, [{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }], { d: 460, delay: 300 + i * 90, e: E.spring }));
        });
        F.point(COL + 300, 262 + 19, { d: 800, delay: 1300 });
        F.click(2150, ex[0]);
        later(2230, () => {
          tw(ex[0], [{ background: '#F0F2F5' }, { background: '#E3E8EF' }], { d: 200 });
          // canvas-materialize: a ghost of the row lifts into the field
          const ghost = h('div', abs(COL, 262, COLW, 38, { ...font(17.5, 400), display: 'flex', alignItems: 'center', padding: '0 14px',
            background: '#fff', borderRadius: '8px', boxShadow: '0 12px 30px rgba(15,23,42,.16)', zIndex: 5 }), s2, EXAMPLES[0]);
          tw(ghost, [{ transform: 'none', opacity: 1 }, { transform: 'translateY(-150px) scale(1.02)', opacity: 1, offset: .7 }, { transform: 'translateY(-150px)', opacity: 0 }], { d: 700, e: E.quint });
          later(560, () => { qHint.remove(); h('span', {}, qField, EXAMPLES[0]); tw(cont2, [{ background: '#B9BEC7' }, { background: C.ink }], { d: 260 }); });
          later(800, () => ghost.remove());
        });
      },
      // 6 it reads: the question centred, a light band sweeps it
      () => {
        F.point(COL + COLW - 56, 449, { d: 500 });
        F.click(520, cont2);
        later(640, () => {
          F.cursorAway();
          tw(s2, [{ opacity: 1 }, { opacity: 0, transform: 'translateX(-70px)' }], { d: 480, e: E.cam });
          tw(s3, [{ opacity: 0, transform: 'translateX(90px)' }, { opacity: 1, transform: 'none' }], { d: 600, e: E.cam });
          F.camTo([COL, 200, COLW, 260], 1.2, { cy: 600, d: 1200 });
        });
        if (!INSTANT) {
          bar.animate([{ transform: 'translateX(-180px)' }, { transform: 'translateX(780px)' }], { duration: 1400, delay: 900, iterations: Infinity, easing: 'ease-in-out' });
          sweep.animate([{ opacity: 0, transform: 'translateX(0)' }, { opacity: 1, offset: .2 }, { opacity: 1, offset: .8 }, { opacity: 0, transform: 'translateX(980px)' }],
            { duration: 1600, delay: 1000, iterations: 3, easing: 'ease-in-out' });
        }
      },
      // 7 it understood: push in on the restatement; words land; three phrases light up
      () => {
        tw(s3, [{ opacity: 1 }, { opacity: 0 }], { d: 400 });
        tw(s4, [{ opacity: 0 }, { opacity: 1 }], { d: 500, delay: 200 });
        planRows.forEach(({ r }) => { r.style.opacity = 0; });
        F.camTo([COL, 100, COLW, 130], 1.62, { cy: 600, d: 900, e: E.quint });
        restateWords.forEach((w, i) => tw(w, [{ opacity: 0, filter: 'blur(5px)' }, { opacity: 1, filter: 'blur(0)' }], { d: 360, delay: 500 + i * 70 }));
        marks.forEach((m, k) => {
          const ul = h('span', abs(6, null, null, 2, { left: '6px', right: '6px', bottom: '1px', background: C.accent, transform: 'scaleX(0)', transformOrigin: '0 50%' }), m);
          later(500 + restateWords.length * 70 + 300 + k * 380, () => {
            tw(m, [{ color: C.ink }, { color: C.accent }], { d: 300 });
            tw(ul, [{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { d: 420 });
          });
        });
      },
      // 8 the plan: pull back, questions drop in (row-embed), reasons underline
      () => {
        F.camTo([COL - 40, 100, COLW + 80, 540], 1.02, { cy: 640, d: 1000 });
        planRows.forEach(({ r, ul }, i) => {
          tw(r, [{ opacity: 0, transform: 'perspective(900px) translateY(-26px) rotateX(55deg)' }, { opacity: 1, transform: 'none' }], { d: 620, delay: 450 + i * 260, e: E.spring });
          tw(r, [{ boxShadow: `inset 0 -2px 0 ${C.accent}` }, { boxShadow: 'inset 0 -1px 0 rgba(0,0,0,0)' }], { d: 700, delay: 950 + i * 260 });
          tw(ul, [{ width: '0px' }, { width: '420px', opacity: .55 }], { d: 600, delay: 900 + i * 260 });
        });
        [addOwn, foot4].forEach((e, i) => show(e, { delay: 1600 + i * 120 }));
      },
      // 9 start: click, the four questions fly into the sidebar as pages
      () => {
        F.camHome({ d: 900 });
        F.point(COL + COLW - 84, 600, { d: 700, delay: 200 });
        F.click(950, start);
        later(1050, () => {
          F.cursorAway();
          tw(side, [{ transform: 'none' }, { transform: 'translateX(300px)' }], { d: 650, e: E.cam });
          tw(s4, [{ transform: 'none' }, { transform: 'translateX(150px)' }], { d: 650, e: E.cam });
          planRows.forEach(({ r }, i) => {
            const [sx, sy, sw, sh] = slots[i];
            const card = h('div', abs(COL, 236 + i * 72, COLW, 66, { background: '#fff', borderRadius: '10px', boxShadow: '0 16px 36px rgba(15,23,42,.18)',
              padding: '10px 16px', ...font(18, 600), zIndex: 6, transformOrigin: '0 0' }), body, PLAN[i][0]);
            const dx = sx - COL, dy = sy - (236 + i * 72), k = sw / COLW;
            tw(card, [
              { transform: 'translate(150px, 0)', opacity: 1 },
              { transform: `translate(${dx * .5 + 160}px, ${dy * .5 - 60}px) scale(${(1 + k) / 2})`, offset: .45 },
              { transform: `translate(${dx}px, ${dy}px) scale(${k})`, opacity: 1 }], { d: 820, delay: 250 + i * 130, e: E.quint });
            tw(card, [{ fontSize: '18px' }, { fontSize: '18px' }], { d: 1 });
            later(1250 + i * 130, () => {
              card.remove();
              const item = h('div', abs(sx, sy, sw, sh, { background: i === 0 ? '#fff' : 'transparent', borderRadius: '10px', padding: '9px 12px', ...font(15.5, 500), lineHeight: 1.28 }), side, PLAN[i][0]);
              tw(item, [{ opacity: 0 }, { opacity: 1 }], { d: 200 });
            });
            dim(r, 0, 200);
          });
        });
      },
      // 10 a different person: pull back, the role chip rolls, the iPhone slides in
      () => {
        tw(world, [{ transform: `translate(${HOME.x}px, ${HOME.y}px) scale(1)` }, { transform: 'translate(150px, 300px) scale(.72)' }], { d: 1000, e: E.cam });
        tw(world, [{ opacity: 1 }, { opacity: .45 }], { d: 900 });
        tw(chipBox, [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { d: 400, delay: 500 });
        tw(chipRail, [{ transform: 'translateY(0)' }, { transform: 'translateY(-40px)' }], { d: 650, delay: 1100, e: 'cubic-bezier(.22,1,.36,1)' });
        tw(phone, [{ opacity: 0, transform: 'translateX(220px) rotate(4deg)' }, { opacity: 1, transform: 'none' }], { d: 900, delay: 1200, e: E.spring });
      },
    ];
    return { cues, narr: NARR, F };
  }

  // ═════════════════════════ THE PAGE ═════════════════════════
  function page(root) {
    const F = frame(root, 'The page', 6);
    const { world } = F;
    const { body } = windowShell(world);
    h('div', abs(0, 0, 25, 725, { background: '#EEF0F3', borderRight: `1px solid ${C.line}` }), body);
    // page column (scrollable)
    const col = h('div', abs(26, 0, 785, 724, { overflow: 'hidden' }), body);
    const pg = h('div', abs(0, 0, 785, 1000), col);
    const X = 38;
    h('div', abs(X, 9, null, null, font(17.5, 640)), pg, 'Research Page');
    h('div', abs(X, 33, null, null, font(14.6, 400, 'Geist', C.ink2)), pg, 'Started 14 Nov · 1 regulation');
    h('div', abs(X, 70, 740, null, { ...font(34, 650), lineHeight: 1.15, letterSpacing: '-0.4px' }), pg, 'What OJK approvals are required for foreign acquisition of a multifinance company?');
    const bars = h('div', abs(X, 162, 60, 16), pg);
    [C.accent, C.accent, C.ink, C.ink, C.ink, '#fff'].forEach((c, i) => h('div', abs(i * 8.8, 0, 5, 16, { background: c, border: c === '#fff' ? `1px solid ${C.ink}` : 'none', borderRadius: '1px' }), bars));
    const meta = h('div', abs(X + 65, 161, null, null, { ...font(15.5, 400, 'Geist Mono', C.ink2), display: 'flex', whiteSpace: 'pre' }), pg);
    const roll = (parent, a, b) => {
      const w = h('span', { display: 'inline-block', height: '1.3em', overflow: 'hidden', verticalAlign: 'top' }, parent);
      const rail = h('span', { display: 'flex', flexDirection: 'column' }, w);
      h('span', {}, rail, a); h('span', {}, rail, b);
      return rail;
    };
    const r1 = roll(meta, '5', '6'); const fLabel = h('span', {}, meta, ' findings'); h('span', {}, meta, ' · 1 open · ');
    const r2 = roll(meta, '2', '3'); h('span', {}, meta, ' new');
    h('div', abs(X, 198, 4, 82, { background: C.accent }), pg);
    h('div', abs(X + 18, 195, 696, null, { ...font(19.4, 400), lineHeight: 1.33 }), pg,
      'Every ownership change in a financing company requires OJK approval, except for listed companies where approval is needed only when the controlling shareholder (PSP) changes. If a new PSP results, OJK conducts a fit and proper assessment.');
    const section = (y, title) => {
      const t = h('div', abs(X, y, null, null, font(21.3, 650)), pg, title);
      h('div', abs(X, y + 29, 716, 1, { background: C.line }), pg);
      return t;
    };
    const chip = (parent, x, y, text) => {
      const c = h('div', abs(x, y, null, 28, { background: C.chip, borderRadius: '4px', display: 'flex', alignItems: 'center', gap: '8px', padding: '0 10px',
        ...font(14.6, 400, 'Geist Mono') }), parent);
      h('span', { width: '3px', height: '16px', background: C.accent, display: 'inline-block' }, c);
      h('span', {}, c, text);
      return c;
    };
    const finding = (parent, x, y, text, cite) => {
      const g = h('div', abs(x, y, 700, 90), parent);
      h('div', abs(0, 0, 689, null, { ...font(18.4, 400), lineHeight: 1.3 }), g, text);
      chip(g, 0, 51, cite);
      return g;
    };
    section(301, 'Ownership change approval');
    finding(pg, X + 21, 333, 'Every change of ownership in a financing company (Perusahaan) must obtain OJK approval.', 'POJK 47/2020 · Pasal 71');
    section(411, 'Fit and proper assessment');
    finding(pg, X + 21, 448, 'If the ownership change results in a new PSP, OJK will conduct a fit and proper assessment of the candidate PSP.', 'POJK 47/2020 · Pasal 73');
    const tl = section(563, 'Timeline ');
    const tlCount = roll(tl, '1', '2'); tlCount.parentElement.style.color = C.ink2;
    const oldF = finding(pg, X + 21, 600, 'If approved, the company must hold the RUPS approving the ownership change within 60 working days of the approval letter.', 'POJK 47/2020 · Pasal 75');
    // brackets (scanline-annotate-focus)
    const SIDES = [['borderTopWidth', 'borderLeftWidth'], ['borderTopWidth', 'borderRightWidth'], ['borderBottomWidth', 'borderLeftWidth'], ['borderBottomWidth', 'borderRightWidth']];
    const brackets = [0, 1, 2, 3].map((k) => h('div', abs(0, 0, 22, 22, { borderColor: C.accent, borderStyle: 'solid', borderWidth: '0',
      [SIDES[k][0]]: '2.5px', [SIDES[k][1]]: '2.5px', opacity: 0 }), pg));
    const ring = (rect, delay = 0) => {
      const [x, y, w, hh] = rect;
      const pos = [[x, y], [x + w - 22, y], [x, y + hh - 22], [x + w - 22, y + hh - 22]];
      brackets.forEach((b, k) => {
        const [px, py] = pos[k];
        const ox = (k % 2 ? 1 : -1) * 26, oy = (k < 2 ? -1 : 1) * 26;
        tw(b, [{ opacity: 0, transform: `translate(${px + ox}px, ${py + oy}px)` }, { opacity: 1, transform: `translate(${px - 3}px, ${py - 3}px)`, offset: .75 },
          { opacity: 1, transform: `translate(${px}px, ${py}px)` }], { d: 560, delay, e: E.out });
      });
    };
    const unring = () => brackets.forEach((b) => tw(b, [{ opacity: 0 }], { d: 250 }));

    // chat column
    const chat = h('div', abs(811, 0, 605, 724, { background: '#FBFBFC', borderLeft: `1px solid ${C.line}`, overflow: 'hidden' }), body);
    const comp = h('div', abs(30, 632, 545, 70, { background: '#fff', border: `1px solid ${C.line}`, borderRadius: '16px' }), chat);
    const compText = h('div', abs(16, 12, 470, 26, font(19.4, 400, 'Geist', C.ink2)), comp, 'Ask about this page');
    icon('plus', 16, C.ink2, comp, abs(14, 44));
    const send = h('div', abs(504, 30, 28, 28, { borderRadius: '50%', background: '#CDD0D6', display: 'flex', alignItems: 'center', justifyContent: 'center' }), comp);
    icon('arrowUp', 15, '#fff', send);
    const bubble = h('div', abs(0, 0, null, null, { right: '30px', left: 'auto', background: '#ECEEF2', borderRadius: '18px', padding: '12px 18px', ...font(19.4, 400), opacity: 0 }), chat, 'How long does OJK have to decide?');
    bubble.style.top = '36px';
    const work = h('div', abs(30, 110, 545, null, { opacity: 0 }), chat);
    const workHead = h('div', { ...font(19, 600), display: 'flex', gap: '12px', alignItems: 'baseline' }, work);
    h('span', {}, workHead, 'Writing the answer');
    const timer = h('span', font(15, 400, 'Geist Mono', C.ink2), workHead, '0:00');
    const stepsData = [['Searching the regulations', 'perubahan kepemilikan perusahaan pembiayaan · 8 results'], ['Opening an article', 'POJK 47/POJK.05/2020 Pasal 74']];
    const stepEls = stepsData.map(([t, d], i) => {
      const s = h('div', { position: 'relative', marginTop: '16px', paddingLeft: '28px', opacity: 0 }, work);
      const ck = icon('check', 17, C.accent, s, abs(0, 3, null, null, { opacity: 0 }));
      h('div', font(18.4, 500), s, t);
      const det = h('div', { ...font(14.6, 400, 'Geist Mono', C.ink2), marginTop: '4px', minHeight: '19px' }, s);
      const tm = h('div', abs(510, 2, null, null, { ...font(14.6, 400, 'Geist Mono', C.ink2), opacity: 0 }), s, '1.4s');
      return { s, ck, det, d, tm };
    });
    const ans = h('div', abs(30, 110, 545, null, {}), chat);
    const a1 = h('div', { ...font(19, 400), lineHeight: 1.4 }, ans);
    const c1 = h('div', { marginTop: '8px', opacity: 0 }, ans); chip(c1, 0, 0, 'POJK 47/2020 · Pasal 74').style.position = 'relative';
    const a2 = h('div', { ...font(19, 400), lineHeight: 1.4, marginTop: '14px' }, ans);
    const c2 = h('div', { marginTop: '8px', opacity: 0 }, ans); chip(c2, 0, 0, 'POJK 47/2020 · Pasal 75').style.position = 'relative';
    const filed = h('div', { marginTop: '20px', background: '#fff', border: `1px solid ${C.line}`, borderRadius: '14px', padding: '16px 18px', opacity: 0,
      boxShadow: '0 10px 30px rgba(15,23,42,.08)' }, ans);
    const fh = h('div', { display: 'flex', alignItems: 'center', gap: '10px', ...font(19, 600) }, filed);
    icon('doc', 22, C.accent, fh); h('span', {}, fh, 'Filed to this page');
    h('div', { ...font(16.5, 400, 'Geist', C.ink2), margin: '6px 0 12px' }, filed, 'Added 1 finding');
    const fb = h('div', { display: 'flex', gap: '10px' }, filed);
    const showBtn = h('div', { background: C.ink, color: '#fff', borderRadius: '18px', padding: '7px 16px', ...font(16, 600, 'Geist', '#fff') }, fb, 'Show on Page');
    h('div', { border: `1px solid ${C.line}`, borderRadius: '18px', padding: '7px 16px', ...font(16, 500) }, fb, 'Undo');

    // the new finding (lands in Timeline)
    const newF = h('div', abs(X + 4, 600, 716, 96, { background: C.wash, borderRadius: '8px', opacity: 0, zIndex: 4 }), pg);
    h('div', abs(0, 0, 4, 96, { background: C.accent, borderRadius: '2px' }), newF);
    h('div', abs(17, 8, 600, null, { ...font(18.4, 500), lineHeight: 1.3 }), newF, 'OJK must approve or reject the application within 20 working days of receiving a complete application.');
    chip(newF, 17, 60, 'POJK 47/2020 · Pasal 74');
    h('div', abs(640, 10, null, null, { background: C.accent, color: '#fff', borderRadius: '10px', padding: '2px 9px', ...font(12.5, 600, 'Geist', '#fff') }), newF, 'New');

    const NARR = ['Every question gets its own page.', 'She asks beside it.', 'MIRA goes to the law.', 'And files the answer into the page.',
      'The finding lands under Timeline.', 'She never copied a thing.'];
    const CHAT_RECT = [811, 0, 605, 724];
    const cues = [
      // 0 the page settles; brackets lock on Timeline
      () => {
        tw(world, [{ opacity: 0, transform: `translate(${HOME.x}px, ${HOME.y + 60}px) scale(.97)` }, { opacity: 1, transform: `translate(${HOME.x}px, ${HOME.y}px)` }], { d: 900, e: E.quint });
        ring([X - 14, 552, 742, 148], 950);
      },
      // 1 she asks: pan to the chat, type, send, the bubble rises
      () => {
        unring();
        F.camTo(CHAT_RECT, 1.45, { cx: 1080, cy: 700 });
        tw(col, [{ opacity: 1 }, { opacity: .32 }], { d: 700 });
        later(900, () => {
          compText.textContent = ''; compText.style.color = C.ink;
          type(compText, 'How long does OJK have to decide?', { cps: 22, done: () => {
            tw(send, [{ background: '#CDD0D6' }, { background: C.ink }], { d: 200 });
            later(350, () => {
              tw(send, [{ transform: 'scale(1)' }, { transform: 'scale(.86)' }, { transform: 'scale(1)' }], { d: 260 });
              compText.textContent = 'Ask about this page'; compText.style.color = C.ink2;
              tw(send, [{ background: C.ink }, { background: '#CDD0D6' }], { d: 200, delay: 200 });
              tw(bubble, [{ opacity: 0, transform: 'translateY(560px) scale(.96)' }, { opacity: 1, transform: 'none' }], { d: 700, e: E.quint });
            });
          } });
        });
      },
      // 2 MIRA works: timer counts, steps tick
      () => {
        show(work, { d: 450 });
        compText.textContent = 'MIRA is answering. You can read your pages meanwhile.';
        let t = 0; const tick = () => { t += 1; timer.textContent = `0:0${Math.min(t, 3)}`; if (t < 3) later(700, tick); }; later(400, tick);
        stepEls.forEach(({ s, ck, det, d, tm }, i) => {
          show(s, { delay: 300 + i * 1100, y: 10 });
          later(400 + i * 1100, () => type(det, d, { cps: 48 }));
          tw(ck, [{ opacity: 0, transform: 'scale(.4)' }, { opacity: 1, transform: 'none' }], { d: 320, delay: 1100 + i * 1100, e: E.spring });
          show(tm, { delay: 1100 + i * 1100, y: 0, blur: 0 });
        });
      },
      // 3 the answer streams; chips pop; the Filed card springs up
      () => {
        tw(work, [{ opacity: 1 }, { opacity: 0, transform: 'translateY(-12px)' }], { d: 350 });
        tw(bubble, [{ opacity: 1 }, { opacity: 0 }], { d: 300 });
        compText.textContent = 'Ask about this page';
        F.camTo([811, 70, 605, 560], 1.45, { cx: 1080, cy: 640, d: 900 });
        const w1 = stream(a1, 'OJK has 20 working days to approve or reject the application, counted from the day it receives a complete application.', { wps: 16, delay: 350 });
        const t1 = 350 + w1.length * 62;
        tw(c1, [{ opacity: 0, transform: 'scale(.8)' }, { opacity: 1, transform: 'none' }], { d: 380, delay: t1, e: E.spring });
        const w2 = stream(a2, 'If it approves, the company must hold the RUPS approving the change within 60 working days of the approval letter.', { wps: 16, delay: t1 + 300 });
        const t2 = t1 + 300 + w2.length * 62;
        tw(c2, [{ opacity: 0, transform: 'scale(.8)' }, { opacity: 1, transform: 'none' }], { d: 380, delay: t2, e: E.spring });
        tw(filed, [{ opacity: 0, transform: 'translateY(26px) scale(.97)' }, { opacity: 1, transform: 'none' }], { d: 620, delay: t2 + 450, e: E.spring });
        tw(filed, [{ boxShadow: '0 0 0 0 rgba(62,95,138,0)' }, { boxShadow: '0 0 0 4px rgba(62,95,138,.22)' }], { d: 500, delay: t2 + 900 });
      },
      // 4 Show on Page: whip-pan back; the finding flies in and embeds; counts roll
      () => {
        const sb = { x: 811 + 30 + 18 + 60, y: 110 + 380 };
        F.point(sb.x, sb.y, { d: 700 });
        F.click(760, showBtn);
        later(900, () => {
          F.cursorAway();
          tw(pg, [{ transform: 'none' }, { transform: 'translateY(-110px)' }], { d: 700, e: E.cam });
          tw(col, [{ opacity: .32 }, { opacity: 1 }], { d: 500 });
          tw(chat, [{ opacity: 1 }, { opacity: .35 }], { d: 600 });
          F.camTo([26 + X, 480, 760, 250], 1.5, { cx: 960, cy: 650, d: 760, whip: true, e: 'cubic-bezier(.7,0,.2,1)' });
          tw(oldF, [{ transform: 'none' }, { transform: 'translateY(104px)' }], { d: 520, delay: 650, e: E.quint });
          tw(newF, [
            { opacity: 0, transform: 'translate(820px, -360px) rotate(-3deg) scale(.75)' },
            { opacity: 1, transform: 'translate(120px, -40px) rotate(-1deg) scale(.96)', offset: .6 },
            { opacity: 1, transform: 'perspective(900px) rotateX(18deg) translateY(-14px)', offset: .85 },
            { opacity: 1, transform: 'none' }], { d: 1050, delay: 500, e: E.quint });
          tw(newF, [{ boxShadow: `inset 0 -3px 0 ${C.accent}, 0 14px 30px rgba(15,23,42,.16)` }, { boxShadow: '0 4px 10px rgba(15,23,42,.06)' }], { d: 900, delay: 1500 });
          const rollUp = (rail, delay) => tw(rail, [{ transform: 'translateY(0)' }, { transform: 'translateY(-50%)' }], { d: 600, delay, e: E.quint });
          rollUp(tlCount, 1500);
          later(1750, () => { F.camTo([26, 80, 785, 560], 1.12, { cx: 960, cy: 630, d: 1000 }); });
          rollUp(r1, 2450); rollUp(r2, 2600);
          tw(fLabel.previousSibling, [{ color: C.ink2 }, { color: C.accent }], { d: 300, delay: 2450 });
        });
      },
      // 5 payoff: pull back to the whole window
      () => { F.camHome({ d: 1200 }); tw(chat, [{ opacity: .35 }, { opacity: 1 }], { d: 700 }); },
    ];
    return { cues, narr: NARR, F };
  }

  // ───────── controller used by the player ─────────
  function mount(kind, root) {
    const build = () => { root.innerHTML = ''; INSTANT = false; clearTimers(); return (kind === 'onboarding' ? onboarding : page)(root); };
    let S = build();
    let at = -1;
    const run = (k) => { S.F.setNarr(S.narr[k], k); S.cues[k](); };
    return {
      count: () => S.cues.length,
      get at() { return at; },
      // play cue k with motion (k must be at + 1), or jump instantly to the end of cue k
      go(k, { instant = false } = {}) {
        k = Math.max(0, Math.min(S.cues.length - 1, k));
        if (!instant && k === at + 1) { clearTimers(); INSTANT = false; run(k); at = k; return; }
        S = build();
        INSTANT = true;
        for (let j = 0; j <= k; j++) run(j);
        INSTANT = false;
        at = k;
      },
      replay() { const k = at; this.go(Math.max(0, k - 1), { instant: true }); if (k === 0) { S = build(); at = -1; } this.go(k); },
      stop() { clearTimers(); },
    };
  }
  window.SCENES = { mount };
})();

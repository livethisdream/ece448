/* ink.js -- handwriting on a frame page, in present mode.
 *
 * Neil, 2026-12-24: "it's important to try and have a way to annotate the
 * slides by hand. There's got to be a way to build another layer or something
 * to do that." Maj Ellis had asked the same of the slides: "a big part of EM
 * ... was struggling through the math and working out examples."
 *
 * The layer is one transparent <canvas> per frame, laid over the frame and
 * scrolling with it, so the ink on a slide stays on that slide. It is made
 * the first time the pen touches a frame. With the pen off the canvas takes
 * no pointer events and the page works as before; the ink stays visible.
 *
 *   W        pen on / off            E   eraser (removes whole strokes)
 *   1 2 3 4  ink, blue, purple, teal Z   undo the last stroke
 *   B        board: hide the slide   C   clear this slide's ink
 *            and write on a blank page (its ink is kept apart)
 *   X        export: the whole lesson, one slide a page, with the ink, to
 *            the browser's print dialog ("Save as PDF")
 *
 * A stroke is stored as points relative to the frame's content column, so a
 * resize or fullscreen redraws it in register with the slide, and as a color
 * NAME, so the light and the dark page each draw it in their own ink. Strokes
 * live in sessionStorage: they survive a reload and a walk to another lesson
 * and back, and go when the tab closes. Nothing is sent anywhere.
 *
 * A stylus draws and the hand resting beside it does not: once a pen pointer
 * has been seen, touch pointers stop drawing. The pen's eraser end erases.
 */
(function () {
  var deck = document.getElementById('deck');
  if (!deck || !window.PointerEvent) return;
  var root = document.documentElement;
  var frames = Array.prototype.slice.call(deck.querySelectorAll('.frame:not(.read-only)'));
  var btnInk = document.getElementById('btnInk');
  var btnTools = document.getElementById('btnTools');

  var COLORS = ['ink', 'blue', 'q1', 'q2'];
  var LABEL = { ink: 'black', blue: 'blue', q1: 'purple', q2: 'teal' };
  var on = false, erasing = false, board = false, color = 'ink', penSeen = false;
  var KEY = 'ece448-ink:' + location.pathname;
  var store = {};
  try { store = JSON.parse(sessionStorage.getItem(KEY) || '{}') || {}; } catch (err) { store = {}; }
  function save() { try { sessionStorage.setItem(KEY, JSON.stringify(store)); } catch (err) {} }

  /* ---- which frame, which set of strokes ----------------------------- */
  function current() {
    var n = parseInt((document.getElementById('cur') || {}).textContent, 10);
    return frames[(n || 1) - 1] || frames[0];
  }
  function key(f) { return f.id + (board ? '|board' : ''); }
  function strokes(f) { var k = key(f); return store[k] || (store[k] = []); }

  /* ---- colors: resolved when drawn, so a theme switch re-inks --------- */
  var probe = document.createElement('span');
  probe.style.cssText = 'position:absolute;visibility:hidden;pointer-events:none';
  document.body.appendChild(probe);
  function css(name) {
    if (name === 'q1' || name === 'q2') {
      probe.className = name;
      return getComputedStyle(probe).color;
    }
    return getComputedStyle(root).getPropertyValue('--' + name).trim() || '#1a1a1a';
  }

  /* ---- the canvas of one frame --------------------------------------- */
  function canvasOf(f, make) {
    var c = f._ink;
    if (!c && make) {
      c = f._ink = document.createElement('canvas');
      c.className = 'ink';
      c.setAttribute('aria-hidden', 'true');
      f.appendChild(c);
      c.addEventListener('pointerdown', down);
      c.addEventListener('pointermove', move);
      c.addEventListener('pointerup', up);
      c.addEventListener('pointercancel', up);
    }
    return c;
  }
  /* Points are kept in units of the content column's width, measured from
     its top left corner: the column is what the slide's type scales with. */
  function box(f) {
    var w = (f.querySelector('.wrap') || f).getBoundingClientRect();
    var r = f.getBoundingClientRect();
    return { x: w.left - r.left, y: w.top - r.top, w: w.width || 1, fw: r.width, fh: r.height };
  }
  function render(f) {
    var c = canvasOf(f, false);
    if (!c) return;
    var b = box(f), dpr = window.devicePixelRatio || 1;
    if (c.width !== Math.round(b.fw * dpr) || c.height !== Math.round(b.fh * dpr)) {
      c.width = Math.round(b.fw * dpr); c.height = Math.round(b.fh * dpr);
    }
    var g = c.getContext('2d');
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, b.fw, b.fh);
    g.lineCap = 'round'; g.lineJoin = 'round';
    (store[key(f)] || []).forEach(function (s) { draw(g, b, s); });
  }
  function draw(g, b, s) {
    var p = s.p, n = p.length / 2;
    if (!n) return;
    g.strokeStyle = g.fillStyle = css(s.c);
    g.lineWidth = Math.max(1.5, s.w * b.w);
    var X = function (i) { return b.x + p[2 * i] * b.w; };
    var Y = function (i) { return b.y + p[2 * i + 1] * b.w; };
    g.beginPath();
    if (n === 1) {                       /* a dot: the period of a sentence */
      g.arc(X(0), Y(0), g.lineWidth / 2, 0, 6.2832); g.fill(); return;
    }
    g.moveTo(X(0), Y(0));
    for (var i = 1; i < n - 1; i++) {    /* through the midpoints: a smooth line */
      g.quadraticCurveTo(X(i), Y(i), (X(i) + X(i + 1)) / 2, (Y(i) + Y(i + 1)) / 2);
    }
    g.lineTo(X(n - 1), Y(n - 1));
    g.stroke();
  }

  /* ---- drawing -------------------------------------------------------- */
  var live = null;                       /* { f, s, id, b } while a stroke is down */
  function at(e, f, b) {
    var r = f.getBoundingClientRect();
    return [(e.clientX - r.left - b.x) / b.w, (e.clientY - r.top - b.y) / b.w];
  }
  function down(e) {
    if (!on || live) return;
    if (e.pointerType === 'pen') penSeen = true;
    if (e.pointerType === 'touch' && penSeen) return;       /* a resting hand */
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    var f = e.currentTarget.parentNode, b = box(f), q = at(e, f, b);
    e.preventDefault();
    e.currentTarget.setPointerCapture(e.pointerId);
    /* button 5 / buttons 32 is the eraser end of a stylus */
    var rub = erasing || e.button === 5 || (e.buttons & 32);
    live = { f: f, id: e.pointerId, b: b, rub: rub, s: null };
    if (rub) { erase(f, q); return; }
    live.s = { c: color, w: 0.0034, p: [q[0], q[1]] };
    strokes(f).push(live.s);
    render(f);
  }
  function move(e) {
    if (!live || e.pointerId !== live.id) return;
    var evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [];
    if (!evs.length) evs = [e];
    for (var i = 0; i < evs.length; i++) {
      var q = at(evs[i], live.f, live.b);
      if (live.rub) { erase(live.f, q); continue; }
      var p = live.s.p, dx = q[0] - p[p.length - 2], dy = q[1] - p[p.length - 1];
      if (dx * dx + dy * dy < 1e-6) continue;               /* under a pixel */
      p.push(q[0], q[1]);
    }
    if (!live.rub) render(live.f);
  }
  function up(e) {
    if (!live || e.pointerId !== live.id) return;
    live = null; save();
  }
  function erase(f, q) {
    var list = strokes(f), r2 = 0.012 * 0.012, hit = false;
    for (var k = list.length - 1; k >= 0; k--) {
      var p = list[k].p;
      for (var i = 0; i < p.length; i += 2) {
        var dx = p[i] - q[0], dy = p[i + 1] - q[1];
        if (dx * dx + dy * dy < r2) { list.splice(k, 1); hit = true; break; }
      }
    }
    if (hit) render(f);
  }
  function undo() { var f = current(); strokes(f).pop(); render(f); save(); }
  function clear() { var f = current(); store[key(f)] = []; render(f); save(); }

  /* ---- the tool strip -------------------------------------------------- */
  var bar = document.createElement('div');
  bar.className = 'inkbar'; bar.hidden = true;
  bar.setAttribute('role', 'toolbar'); bar.setAttribute('aria-label', 'Pen');
  function button(cls, label, text, fn) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = cls; b.title = label; b.setAttribute('aria-label', label);
    if (text) b.textContent = text;
    b.addEventListener('click', fn);
    bar.appendChild(b);
    return b;
  }
  var dots = COLORS.map(function (c, i) {
    var b = button('ink-dot ink-' + c, LABEL[c] + ' ink (' + (i + 1) + ')', '', function () { pick(c); });
    b.setAttribute('aria-pressed', 'false');
    return b;
  });
  var bErase = button('ink-btn', 'Eraser (E)', 'erase', function () { erasing = !erasing; sync(); });
  button('ink-btn', 'Undo the last stroke (Z)', 'undo', undo);
  button('ink-btn', 'Clear this slide\u2019s ink (C)', 'clear', clear);
  button('ink-btn', 'Export the slides with their ink as a PDF (X)', 'export', exportSlides);
  var bBoard = button('ink-btn', 'Blank board: hide the slide and write on an empty page (B)', 'board',
                      function () { setBoard(!board); });
  /* A tablet has no arrow keys, and the ink layer takes the taps. */
  button('ink-btn ink-nav', 'Back', '\u2039', function () { nav('ArrowLeft'); });
  button('ink-btn ink-nav', 'Next', '\u203a', function () { nav('ArrowRight'); });
  button('ink-btn', 'Put the pen away (W)', 'done', function () { set(false); });
  document.body.appendChild(bar);
  function nav(k) { document.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true })); }
  function pick(c) { color = c; erasing = false; sync(); }

  function sync() {
    document.body.classList.toggle('inking', on);
    document.body.classList.toggle('ink-erasing', on && erasing);
    document.body.classList.toggle('ink-board', board);
    bar.hidden = !on;
    dots.forEach(function (d, i) { d.setAttribute('aria-pressed', !erasing && COLORS[i] === color); });
    bErase.setAttribute('aria-pressed', erasing);
    bBoard.setAttribute('aria-pressed', board);
    if (btnInk) btnInk.setAttribute('aria-pressed', on);
    if (btnTools && on) btnTools.setAttribute('data-active', 'true');
    else if (btnTools && !document.body.classList.contains('pointing')) btnTools.removeAttribute('data-active');
  }
  function set(v) {
    on = v;
    if (on) {
      /* The pen writes on a slide, and only present mode has slides. */
      if (root.getAttribute('data-mode') !== 'present') {
        var p = document.getElementById('btnPresent'); if (p) p.click();
      }
      frames.forEach(function (f) { canvasOf(f, true); });
      requestAnimationFrame(function () { frames.forEach(render); });
    } else { erasing = false; if (board) { board = false; frames.forEach(render); } }
    sync();
  }
  function setBoard(v) { board = v; sync(); frames.forEach(render); }

  if (btnInk) btnInk.addEventListener('click', function () {
    set(!on);
    var pop = document.getElementById('toolspop'); if (pop) pop.hidden = true;
    if (btnTools) btnTools.setAttribute('aria-expanded', 'false');
  });

  document.addEventListener('keydown', function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    var t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
    var k = e.key.toLowerCase();
    if (k === 'w') { e.preventDefault(); set(!on); return; }
    if (!on) return;
    if (k === 'escape') { set(false); }
    else if (k === 'e') { erasing = !erasing; sync(); }
    else if (k === 'z') { undo(); }
    else if (k === 'c') { clear(); }
    else if (k === 'b') { setBoard(!board); }
    else if (k === 'x') { exportSlides(); }
    else if (k >= '1' && k <= '4') { pick(COLORS[+k - 1]); }
    else return;
    e.preventDefault();
  });

  /* ---- export ----------------------------------------------------------- */
  /* Neil, 2026-12-24: "I want to export the annotated slides." The export is
     the browser's own print-to-PDF, set up so the sheet IS the screen: the
     page size is this window's size in CSS pixels, so every slide lays out
     on paper exactly as it does here and the ink needs no re-fitting. Each
     frame is one page with all its steps shown, and a slide's blank-board
     ink follows it on a page of its own. The export is drawn on the light
     page whatever the screen is using, since a PDF is read on white. */
  var exporting = null;
  function exportSlides() {
    if (exporting) return;
    if (root.getAttribute('data-mode') !== 'present') {
      var p = document.getElementById('btnPresent'); if (p) p.click();
    }
    var W = window.innerWidth, H = window.innerHeight;
    var ex = exporting = { theme: root.getAttribute('data-theme'), board: board, extra: [] };
    board = false;
    root.setAttribute('data-theme', 'light');
    ex.style = document.createElement('style');
    ex.style.textContent = '@page { size: ' + W + 'px ' + H + 'px; margin: 0; }';
    document.head.appendChild(ex.style);
    root.style.setProperty('--export-h', H + 'px');
    root.classList.add('slides-export');
    frames.forEach(function (f) {
      if ((store[f.id] || []).length) { canvasOf(f, true); }
      render(f);
      var bs = store[f.id + '|board'] || [];
      if (!bs.length) return;
      var page = document.createElement('section');
      page.className = 'frame ink-export-board';
      var c = document.createElement('canvas'), b = box(f);
      c.width = W * 2; c.height = H * 2;
      var g = c.getContext('2d');
      g.setTransform(2, 0, 0, 2, 0, 0); g.lineCap = 'round'; g.lineJoin = 'round';
      bs.forEach(function (s) { draw(g, b, s); });
      page.appendChild(c);
      f.parentNode.insertBefore(page, f.nextSibling);
      ex.extra.push(page);
    });
    /* No page break after the last sheet, or the PDF ends on a blank one. */
    var all = deck.querySelectorAll('.frame:not(.read-only)');
    ex.last = all[all.length - 1]; ex.last.classList.add('ink-last');
    sync();
    /* Let the light theme and the new canvases paint before the dialog. */
    setTimeout(function () { window.print(); }, 250);
  }
  function exportDone() {
    var ex = exporting; if (!ex) return;
    exporting = null;
    ex.extra.forEach(function (n) { n.parentNode && n.parentNode.removeChild(n); });
    ex.style.parentNode && ex.style.parentNode.removeChild(ex.style);
    root.classList.remove('slides-export');
    ex.last.classList.remove('ink-last');
    root.style.removeProperty('--export-h');
    if (ex.theme) root.setAttribute('data-theme', ex.theme); else root.removeAttribute('data-theme');
    board = ex.board;
    sync(); redraw();
  }
  window.addEventListener('afterprint', exportDone);

  /* ---- keep the ink in register ---------------------------------------- */
  var again = 0;
  function redraw() { cancelAnimationFrame(again); again = requestAnimationFrame(function () { frames.forEach(render); }); }
  window.addEventListener('resize', redraw);
  document.addEventListener('fullscreenchange', redraw);
  new MutationObserver(redraw).observe(root, { attributes: true, attributeFilter: ['data-theme', 'data-mode'] });
  if (window.matchMedia) {
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    if (mq.addEventListener) mq.addEventListener('change', redraw);
  }
  /* Ink from earlier in this tab: show it as soon as the page is laid out. */
  if (Object.keys(store).some(function (k) { return store[k] && store[k].length; })) {
    window.addEventListener('load', function () {
      frames.forEach(function (f) { if ((store[f.id] || []).length) canvasOf(f, true); });
      setTimeout(redraw, 300);
    });
  }
})();

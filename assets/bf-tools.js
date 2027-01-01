/* Beauty Feet Now: behaviour for the generic page tools drawn by site_build/toolkit.py.
   Everything runs in the browser. Nothing a reader enters is sent anywhere. */
(function () {
  'use strict';
  var all = function (r, s) { return Array.prototype.slice.call(r.querySelectorAll(s)); };
  var one = function (r, s) { return r.querySelector(s); };
  var on = function (b) { return b.getAttribute('aria-pressed') === 'true'; };
  var press = function (b, v) { b.setAttribute('aria-pressed', v ? 'true' : 'false'); };
  var el = function (tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  var num = function (n, d) { return Number(n).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: d }); };

  /* health flags: shared by every tool. extra = ids switched on by answers */
  function flags(root) {
    var notes = all(root, '.bf-t-stop[data-stop]'), chips = all(root, '.bf-t-flag'), extra = [];
    function draw() {
      var tapped = chips.filter(on).map(function (c) { return c.dataset.stop; }), ids = tapped.concat(extra), hard = false;
      notes.forEach(function (n) {
        var s = (n.dataset.chip ? tapped : ids).indexOf(n.dataset.stop) > -1; n.hidden = !s;
        if (s && n.classList.contains('bf-t-stop') && !n.classList.contains('bf-t-caution')) hard = true;
      });
      root.classList.toggle('stop', hard);
    }
    chips.forEach(function (c) { c.addEventListener('click', function () { press(c, !on(c)); draw(); }); });
    draw();
    return function (ids) { extra = ids; draw(); };
  }

  var kinds = {};

  kinds.sizer = function (root) {
    var d = JSON.parse(one(root, '.bf-t-data').textContent), form = one(root, '.bf-t-form');
    var res = one(root, '.bf-t-res'), empty = one(root, '.bf-t-empty'), trs = all(root, 'tbody tr');
    var gs = all(root, '.bf-t-group'), group = gs.length ? gs[0].dataset.g : '', slug = root.dataset.slug;
    var inputs = d.cols.filter(function (c) { return c.input; });
    function rows() { return d.rows.map(function (r, i) { return { r: r, i: i }; }).filter(function (x) { return !group || x.r.g === group; }); }
    function numField(c, val) {
      var w = el('div', 'bf-t-f'), id = 'bf-' + slug + '-' + c.key;
      w.innerHTML = '<label class="bf-pm-lh" for="' + id + '">' + c.label + '</label><div class="bf-sc-row"><input id="' + id + '" class="bf-sc-v" type="number" inputmode="decimal" min="0" step="' + (c.step || 'any') + '" data-k="' + c.key + '"></div>';
      var inp = one(w, 'input'); if (val != null) inp.value = val;
      var row = one(w, '.bf-sc-row');
      if (c.alt) { var s = el('select', 'bf-sc-u'); s.setAttribute('aria-label', 'Unit'); s.innerHTML = '<option value="1">' + c.unit + '</option><option value="' + c.alt.factor + '">' + c.alt.unit + '</option>'; row.appendChild(s); }
      else if (c.unit) row.appendChild(el('span', 'bf-t-unit', c.unit));
      return w;
    }
    function read(w) { var i = one(w, 'input'), u = one(w, 'select'); return i.value === '' ? null : parseFloat(i.value) * (u ? parseFloat(u.value) : 1); }
    function card(x, head, skip) {
      var h = '<p class="bf-sc-lab">' + head + '</p><div class="bf-t-cards">';
      d.cols.forEach(function (c) { if (c.key !== skip) { var v = x.r.c[c.key]; h += '<div class="bf-t-o' + (c.main ? ' bf-t-main' : ' bf-t-sub') + '"><p class="bf-sc-lab">' + c.label + '</p><p class="bf-t-val">' + v.t + (c.unit && v.t !== '–' && v.t !== '&ndash;' ? ' ' + c.unit : '') + '</p></div>'; } });
      return h + '</div>' + (x.r.n ? '<p class="bf-sc-help">' + x.r.n + '</p>' : '');
    }
    function mark(ids, html) {
      trs.forEach(function (t) { t.hidden = !!group && t.dataset.g !== group; t.classList.toggle('hit', ids.indexOf(+t.dataset.i) > -1); });
      res.innerHTML = html; empty.hidden = !!html;
    }
    function gap(v, c) { if (c.min != null) return v < c.min ? c.min - v : (v > c.max ? v - c.max : 0); return typeof c.v === 'number' ? Math.abs(c.v - v) : Infinity; }

    if (d.mode === 'ranges') {
      var fs = inputs.map(function (c) { var w = numField(c, c['default']); form.appendChild(w); return { c: c, w: w }; });
      var run = function () {
        var vals = fs.map(function (f) { return { c: f.c, v: read(f.w) }; }).filter(function (x) { return x.v != null && !isNaN(x.v); });
        if (!vals.length) return mark([], '');
        var fit = rows().filter(function (x) { return vals.every(function (q) { return gap(q.v, x.r.c[q.c.key]) === 0; }); });
        if (fit.length) return mark(fit.map(function (x) { return x.i; }), fit.map(function (x) { return card(x, 'Your match'); }).join(''));
        var near = rows().map(function (x) { return { x: x, n: vals.filter(function (q) { return gap(q.v, x.r.c[q.c.key]) === 0; }).length }; }).filter(function (q) { return q.n; }).sort(function (a, b) { return b.n - a.n; });
        mark(near.map(function (q) { return q.x.i; }), '<p>' + (near.length ? (d.between || 'Your measurements fall in more than one size. The rows that fit at least one measurement are marked below.') : (d.outside || 'No size in this chart fits that measurement.')) + '</p>');
      };
      form.addEventListener('input', run); form.addEventListener('change', run);
      gs.forEach(function (g) { g.addEventListener('click', function () { gs.forEach(function (x) { press(x, x === g); }); group = g.dataset.g; run(); }); });
      run(); return;
    }

    var wrap = el('div', 'bf-t-two'), colSel = null, vbox = el('div', 'bf-t-vbox'), cur = d.start.col;
    if (inputs.length > 1) {
      var f = el('div', 'bf-t-f'); f.innerHTML = '<label class="bf-pm-lh" for="bf-' + slug + '-col">I know my</label><select id="bf-' + slug + '-col" class="bf-sc-u"></select>';
      colSel = one(f, 'select'); inputs.forEach(function (c) { var o = el('option', '', c.label + (c.unit ? ' (' + c.unit + ')' : '')); o.value = c.key; o.selected = c.key === cur; colSel.appendChild(o); });
      wrap.appendChild(f);
    }
    wrap.appendChild(vbox); form.appendChild(wrap);
    function build(val) {
      var c = inputs.filter(function (x) { return x.key === cur; })[0]; vbox.innerHTML = '';
      if (c.input === 'number') { vbox.appendChild(numField(c, val)); }
      else {
        var w = el('div', 'bf-t-f'), seen = {}; w.innerHTML = '<label class="bf-pm-lh" for="bf-' + slug + '-v">' + c.label + '</label><select id="bf-' + slug + '-v" class="bf-sc-u"></select>';
        rows().forEach(function (x) { var v = x.r.c[c.key]; if (v.v == null || seen[v.v]) return; seen[v.v] = 1; var o = el('option', '', v.t); o.value = v.v; if (String(v.v) === String(val)) o.selected = true; one(w, 'select').appendChild(o); });
        vbox.appendChild(w);
      }
    }
    function go() {
      var c = inputs.filter(function (x) { return x.key === cur; })[0], hit = [], head;
      if (c.input === 'number') {
        var v = read(one(vbox, '.bf-t-f')); if (v == null || isNaN(v)) return mark([], '');
        var list = rows().filter(function (x) { return x.r.c[c.key].v != null || x.r.c[c.key].min != null; });
        var lo = Infinity, hi = -Infinity;
        list.forEach(function (x) { var q = x.r.c[c.key]; lo = Math.min(lo, q.min != null ? q.min : q.v); hi = Math.max(hi, q.max != null ? q.max : q.v); });
        var tol = list.length > 1 ? (hi - lo) / (list.length - 1) : 0;
        if (v < lo - tol || v > hi + tol) return mark([], '<p>' + (d.outside || 'That is outside this chart.') + '</p>');
        var best = null;
        list.forEach(function (x) {
          var q = x.r.c[c.key], g = gap(v, q);
          if (d.round === 'up' && g > 0 && v > (q.max != null ? q.max : q.v) + 1e-9) return;
          if (best === null || g < best.g - 1e-9) best = { g: g, x: x };
        });
        if (!best) return mark([], '<p>' + (d.outside || 'That is outside this chart.') + '</p>');
        hit = [best.x]; head = 'Closest match';
        if (best.g === 0) head = 'Your match';
      } else {
        var val = one(vbox, 'select').value; hit = rows().filter(function (x) { return String(x.r.c[c.key].v) === val; }); head = 'Your match';
      }
      mark(hit.map(function (x) { return x.i; }), hit.map(function (x) { return card(x, head, c.input === 'number' ? null : c.key); }).join(''));
    }
    if (colSel) colSel.addEventListener('change', function () { cur = colSel.value; build(null); go(); });
    vbox.addEventListener('input', go); vbox.addEventListener('change', go);
    gs.forEach(function (g) { g.addEventListener('click', function () { gs.forEach(function (x) { press(x, x === g); }); group = g.dataset.g; build(null); go(); }); });
    build(d.start.value); go();
  };

  kinds.calc = function (root) {
    var fn = (window.bfCalc || {})[root.dataset.slug]; if (!fn) return;
    var ins = all(root, '[data-k]');
    function val(x, d, f, pre, u) {
      if (!isFinite(x)) return '–';
      if (f === 'hm') { var m = Math.round(x); return (m >= 60 ? Math.floor(m / 60) + ' h ' : '') + (m % 60) + ' min'; }
      return pre + num(x, d) + (u ? ' ' + u : '');
    }
    function run() {
      var v = {}, ok = true;
      ins.forEach(function (i) {
        var n = parseFloat(i.value), u = one(root, '[data-unit="' + i.dataset.k + '"]');
        if (isNaN(n)) ok = false; v[i.dataset.k] = n * (u ? parseFloat(u.value) : 1);
      });
      var r = ok ? fn(v) : { o: {}, w: [] };
      all(root, '.bf-t-val').forEach(function (p) {
        var s = p.dataset, a = r.o[s.o];
        p.textContent = !ok ? '–' : (s.to ? val(a, +s.d, s.f, s.pre, '') + ' to ' + val(r.o[s.to], +s.d, s.f, '', s.u) : val(a, +s.d, s.f, s.pre, s.u));
      });
      all(root, '.bf-t-band').forEach(function (b) {
        var x = r.o[b.dataset.on], lo = b.dataset.lo, hi = b.dataset.hi;
        b.hidden = !ok || !((lo === '' || x > parseFloat(lo)) && (hi === '' || x <= parseFloat(hi)));
      });
      all(root, '.bf-t-when').forEach(function (w) { w.hidden = !ok || !r.w[+w.dataset.w]; });
    }
    all(root, '[data-unit]').forEach(function (u) {
      var prev = parseFloat(u.value), i = one(root, '[data-k="' + u.dataset.unit + '"]');
      u.addEventListener('change', function () { var n = parseFloat(i.value), f = parseFloat(u.value); if (!isNaN(n)) i.value = Math.round(n * prev / f * 100) / 100; prev = f; run(); });
    });
    root.addEventListener('input', run); root.addEventListener('change', run); run();
  };

  kinds.checker = function (root, flag) {
    var qs = all(root, '.bf-t-q'), rs = all(root, '.bf-t-r'), box = rs.length ? rs[0].parentNode : null, empty = one(root, '.bf-t-empty'), reset = one(root, '.bf-t-reset');
    var top = +root.dataset.top, min = +root.dataset.min;
    function run() {
      var score = {}, why = {}, done = 0, stops = [];
      qs.forEach(function (q) {
        var p = all(q, '.bf-t-opt').filter(on); if (p.length) done++;
        p.forEach(function (o) {
          var pts = JSON.parse(o.dataset.p); if (o.dataset.stop) stops.push(o.dataset.stop);
          Object.keys(pts).forEach(function (k) { score[k] = (score[k] || 0) + pts[k]; if (pts[k] > 0) (why[k] = why[k] || []).push(one(o, 'span').textContent); });
        });
      });
      flag(stops);
      var list = rs.filter(function (r) { return score[r.dataset.r] > 0; }).sort(function (a, b) { return score[b.dataset.r] - score[a.dataset.r]; });
      var cut = list.length ? list.slice(0, top) : [];
      if (cut.length) { var s = score[cut[cut.length - 1].dataset.r]; list.slice(top, top + 1).forEach(function (r) { if (score[r.dataset.r] === s) cut.push(r); }); }
      if (done < min) cut = [];
      rs.forEach(function (r) { r.hidden = cut.indexOf(r) < 0; });
      cut.forEach(function (r, i) {
        box.insertBefore(r, reset); var w = why[r.dataset.r] || [];
        one(r, '.bf-t-fit').textContent = i === 0 && cut.length > 1 ? 'Best fit' : '';
        one(r, '.bf-t-why').textContent = 'Because you picked: ' + w.join('; ') + '.';
      });
      empty.hidden = cut.length > 0;
      empty.textContent = done && done < min ? 'Answer ' + (min - done) + ' more question' + (min - done > 1 ? 's' : '') + ' to see your result.' : (done ? 'None of the listed results fits these answers. See the section on when to see a doctor.' : 'Answer the questions above to see your result.');
      reset.style.display = done ? 'inline-block' : 'none';
    }
    qs.forEach(function (q) {
      var os = all(q, '.bf-t-opt');
      os.forEach(function (o) { o.addEventListener('click', function () { var was = on(o); if (!q.dataset.multi) os.forEach(function (x) { press(x, false); }); press(o, !was); run(); }); });
    });
    reset.addEventListener('click', function () { all(root, '.bf-t-opt, .bf-t-flag').forEach(function (o) { press(o, false); }); run(); root.scrollIntoView({ behavior: 'smooth' }); });
    run();
  };

  kinds.planner = function (root) {
    var inp = one(root, '.bf-t-dt'), lines = all(root, '.bf-t-line'), vs = all(root, '.bf-t-var'), now = one(root, '.bf-t-now'), ics = one(root, '.bf-t-ics');
    var cur = lines[0].dataset.v, DAY = 864e5;
    var iso = function (d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
    var add = function (d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); };
    var fmt = function (d) { return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }); };
    var t0 = new Date(); inp.value = iso(t0);
    function start() { var p = inp.value.split('-'); return p.length === 3 && +p[0] > 1900 ? new Date(+p[0], +p[1] - 1, +p[2]) : null; }
    function run() {
      var s = start(), td = new Date(), today = new Date(td.getFullYear(), td.getMonth(), td.getDate()), n = s ? Math.round((today - s) / DAY) : null, here = '';
      lines.forEach(function (l) {
        l.hidden = l.dataset.v !== cur;
        all(l, 'li[data-from]').forEach(function (li) {
          var a = +li.dataset.from, b = li.dataset.to === '' ? null : +li.dataset.to;
          one(li, '.bf-t-date').textContent = s ? fmt(add(s, a)) + (b !== null && b !== a ? ' to ' + fmt(add(s, b)) : '') : '';
          var is = s && n >= a && n <= (b === null ? a : b); li.classList.toggle('now', !!is);
          if (is && !l.hidden && !here) here = one(li, '.bf-t-pt').textContent;
        });
      });
      now.textContent = !s ? 'Pick a date to see your timeline.' : (n < 0 ? 'That date is in the future. The timeline starts then.' : 'Today is day ' + n + '.' + (here ? ' You are in: ' + here + '.' : ''));
    }
    vs.forEach(function (v) { v.addEventListener('click', function () { vs.forEach(function (x) { press(x, x === v); }); cur = v.dataset.v; run(); }); });
    inp.addEventListener('input', run); inp.addEventListener('change', run);
    ics.addEventListener('click', function () {
      var s = start(); if (!s) return;
      var l = lines.filter(function (x) { return x.dataset.v === cur; })[0], day = function (d) { return iso(d).replace(/-/g, ''); };
      var out = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Beauty Feet Now//Planner//EN'];
      all(l, 'li[data-from]').forEach(function (li, i) {
        var d = add(s, +li.dataset.from);
        out.push('BEGIN:VEVENT', 'UID:' + root.dataset.slug + '-' + cur + '-' + i + '-' + day(s) + '@beautyfeetnow.com', 'DTSTAMP:' + day(new Date()) + 'T000000Z', 'DTSTART;VALUE=DATE:' + day(d),
          'SUMMARY:' + one(li, '.bf-t-pt').textContent.replace(/([,;\\])/g, '\\$1'), 'DESCRIPTION:Typical timing only. Follow your own clinician. beautyfeetnow.com/' + root.dataset.slug + '/', 'END:VEVENT');
      });
      out.push('END:VCALENDAR');
      var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([out.join('\r\n')], { type: 'text/calendar' })); a.download = root.dataset.slug + '.ics'; document.body.appendChild(a); a.click(); a.remove();
    });
    run();
  };

  kinds.hotmap = function (root) {
    var panels = all(root, '.bf-t-panel'), hits = all(root, '.bf-t-pt-g, .bf-pm-b'), empty = one(root, '.bf-pm-empty'), out = one(root, '.bf-pm-out'), hl = all(root, '.bf-t-hl');
    panels.forEach(function (p) { p.hidden = true; });
    function pick(id) {
      panels.forEach(function (p) { p.hidden = p.dataset.p !== id; }); empty.hidden = true;
      hits.forEach(function (h) { var s = h.dataset.p === id; h.classList.toggle('on', s); if (h.tagName === 'BUTTON') press(h, s); });
      var r = out.getBoundingClientRect(); if (r.top > window.innerHeight - 140 || r.top < 0) out.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    /* quiz: the page asks for a name, the reader taps it on the drawing */
    var go = one(root, '.bf-t-qgo'), ask = one(root, '.bf-t-qask'), quiz = null;
    function label(id) { return one(panels.filter(function (p) { return p.dataset.p === id; })[0], '.bf-pm-ph').lastChild.textContent; }
    function clear() { panels.forEach(function (p) { p.hidden = true; }); hits.forEach(function (h) { h.classList.remove('on', 'hl', 'dim'); if (h.tagName === 'BUTTON') press(h, false); }); }
    function next() {
      clear(); quiz.done = false; quiz.miss = false;
      if (quiz.i >= quiz.ids.length) { ask.textContent = 'You got ' + quiz.ok + ' of ' + quiz.ids.length + ' right on the first try.'; stop(); return; }
      ask.textContent = 'Question ' + (quiz.i + 1) + ' of ' + quiz.ids.length + '. Tap this on the drawing: ' + label(quiz.ids[quiz.i]);
    }
    function stop() { quiz = null; root.classList.remove('quizzing'); press(go, false); go.textContent = 'Quiz me'; empty.hidden = false; }
    function answer(id) {
      if (quiz.done) return;
      var want = quiz.ids[quiz.i];
      if (id !== want) { quiz.miss = true; ask.textContent = 'That is the ' + label(id).toLowerCase() + '. Try again: ' + label(want); return; }
      if (!quiz.miss) quiz.ok++;
      quiz.done = true; quiz.i++; pick(id); ask.textContent = 'Right: ' + label(id) + '. Next question in a moment.';
      setTimeout(function () { if (quiz) next(); }, 1800);
    }
    if (go) go.addEventListener('click', function () {
      if (quiz) { clear(); ask.textContent = ''; stop(); return; }
      var ids = panels.map(function (p) { return p.dataset.p; });
      for (var i = ids.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), x = ids[i]; ids[i] = ids[j]; ids[j] = x; }
      quiz = { ids: ids.slice(0, 10), i: 0, ok: 0 }; root.classList.add('quizzing'); press(go, true); go.textContent = 'Stop the quiz'; hl.forEach(function (x) { press(x, false); }); next();
    });
    hits.forEach(function (h) {
      function hit() { if (quiz) answer(h.dataset.p); else pick(h.dataset.p); }
      h.addEventListener('click', hit);
      if (h.tagName !== 'BUTTON') h.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); hit(); } });
    });
    hl.forEach(function (c) {
      c.addEventListener('click', function () {
        var v = !on(c); hl.forEach(function (x) { press(x, x === c && v); });
        hits.forEach(function (h) { var p = panels.filter(function (q) { return q.dataset.p === h.dataset.p; })[0]; var m = v && p.dataset.tags.split(' ').indexOf(c.dataset.tag) > -1; h.classList.toggle('hl', m); h.classList.toggle('dim', v && !m); });
      });
    });
  };

  kinds.builder = function (root) {
    var gs = all(root, '.bf-t-grp'), lis = all(root, '.bf-t-plan > li'), count = one(root, '.bf-t-count'), none = one(root, '.bf-t-none'), key = 'bf-' + root.dataset.slug;
    var saved = {}; try { saved = JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) { saved = {}; }
    function run() {
      var n = 0, mins = 0;
      lis.forEach(function (li) {
        var t = li.dataset.tags.split(' ');
        var ok = gs.every(function (g) { var p = all(g, '.bf-pm-chip').filter(on); return !p.length || t.indexOf(g.dataset.g + ':*') > -1 || p.some(function (o) { return t.indexOf(g.dataset.g + ':' + o.dataset.o) > -1; }); });
        li.hidden = !ok; if (ok) { n++; mins += +li.dataset.min; }
      });
      none.hidden = n > 0;
      count.textContent = n + (n === 1 ? ' step' : ' steps') + ' in your plan' + (mins ? ', about ' + num(mins, 0) + ' minutes' : '');
    }
    gs.forEach(function (g) { var os = all(g, '.bf-pm-chip'); os.forEach(function (o) { o.addEventListener('click', function () { var was = on(o); if (!g.dataset.multi) os.forEach(function (x) { press(x, false); }); press(o, !was); run(); }); }); });
    lis.forEach(function (li) { var c = one(li, 'input'); c.checked = !!saved[li.dataset.id]; c.addEventListener('change', function () { saved[li.dataset.id] = c.checked ? 1 : 0; try { localStorage.setItem(key, JSON.stringify(saved)); } catch (e) { /* private mode */ } }); });
    one(root, '.bf-t-print').addEventListener('click', function () {
      var w = window.open('', '_blank'); if (!w) return window.print();
      var items = lis.filter(function (l) { return !l.hidden; }).map(function (l) { var d = one(l, '.bf-t-dose'); return '<li><b>' + one(l, 'strong').textContent + '</b>' + (d ? ' (' + d.textContent + ')' : '') + one(l, '.bf-t-ih').innerHTML + '</li>'; }).join('');
      w.document.write('<!doctype html><title>My plan</title><style>body{font:16px/1.5 system-ui,sans-serif;max-width:700px;margin:30px auto;padding:0 20px}li{margin:0 0 12px}a{color:inherit;text-decoration:none}</style><h1>' + one(root, '.bf-tool-h').textContent + '</h1><p>' + count.textContent + '</p><ol>' + items + '</ol><p>beautyfeetnow.com/' + root.dataset.slug + '/ A general guide, not medical advice.</p>');
      w.document.close(); w.focus(); w.print();
    });
    run();
  };

  all(document, '.bf-t').forEach(function (root) {
    root.classList.add('js');
    var f = flags(root);
    try { kinds[root.dataset.kind](root, f); } catch (e) { root.classList.remove('js'); if (window.console) console.error(e); }
  });

  /* search box on compiled datasets */
  all(document, '.bf-dt-find').forEach(function (i) {
    var root = i.closest('.bf-dt'), rows = all(root, 'tbody tr'), count = one(root, '.bf-dt-count');
    i.addEventListener('input', function () {
      var q = i.value.trim().toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      rows.forEach(function (r) { var t = r.textContent.toLowerCase(), ok = q.every(function (w) { return t.indexOf(w) > -1; }); r.classList.toggle('nofind', !ok); if (ok && !r.hidden) n++; });
      count.textContent = q.length ? 'Showing ' + n + ' of ' + rows.length + ' rows' : 'Showing all ' + rows.length + ' rows';
    });
  });
})();

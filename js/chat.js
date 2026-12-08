// Free-estimate chat: a guided, step-by-step form in a friendly chat wrapper.
// No AI service is called (works on a static site, costs nothing, says nothing unexpected).
// Features: progress bar, validation, Back, review-before-send with Edit, saved draft (this tab only).
(function () {
  var C = window.WHL_CONFIG || {};
  var KEY = 'whl_estimate_draft';
  var SL = { design: 'Design', installation: 'Installation', maintenance: 'Maintenance', hardscapes: 'Hardscapes', native_plantings: 'Native & coastal plantings', not_sure: 'Not sure yet' };
  var STEPS = [
    { key: 'name', label: 'Name', q: "Hi! I can set up a free estimate in about a minute. What's your name?", type: 'text', ph: 'Your name', auto: 'name' },
    { key: 'email', label: 'Email', q: 'Nice to meet you, {name}. What email should we reach you at?', type: 'email', ph: 'you@example.com', auto: 'email' },
    { key: 'phone', label: 'Phone', q: 'And the best phone number?', type: 'tel', ph: '(508) 555-0123', auto: 'tel' },
    { key: 'property', label: 'Property', q: 'Where is the property? A street address or just the town is fine (Woods Hole, Falmouth and nearby Cape towns).', type: 'text', ph: 'Street address or town', auto: 'street-address' },
    { key: 'property_size', label: 'Size', q: 'About how big is the area you want to work on?', type: 'choice', opts: ['Small (under 5,000 sq ft)', 'Medium (up to 1/2 acre)', 'Large (over 1/2 acre)', 'Not sure'] },
    { key: 'sun_shade', label: 'Sun', q: 'How much sun does it get?', type: 'choice', opts: ['Mostly sun', 'Part sun / part shade', 'Mostly shade', 'A mix of areas'] },
    { key: 'exposure', label: 'Exposure', q: 'How exposed is it to the water and wind?', type: 'choice', opts: ['Waterfront / direct salt spray', 'Near the water, windy', 'Inland / sheltered', 'Not sure'] },
    { key: 'services', label: 'Services', q: 'Which services are you interested in? Tap all that apply, then press Done.', type: 'multi', opts: [['design', 'Design'], ['installation', 'Installation'], ['maintenance', 'Maintenance'], ['hardscapes', 'Hardscapes'], ['native_plantings', 'Native & coastal plantings'], ['not_sure', 'Not sure yet']] },
    { key: 'preferred_date', label: 'Visit date', q: 'When would you like us to visit? Pick a date, or choose a quick option.', type: 'date', opts: ['As soon as possible', 'Flexible'] },
    { key: 'notes', label: 'Notes', q: 'Anything else we should know? (Goals, problem spots, deer, drainage…) You can skip this.', type: 'text', ph: 'Optional notes', optional: true }
  ];
  var A = {}, i = -1, busy = false, built = false, fromReview = false, els = [];
  var root, log, ctl, fab, bar, lbl;

  function save() { try { sessionStorage.setItem(KEY, JSON.stringify(A)); } catch (e) {} }
  function load() { try { var d = JSON.parse(sessionStorage.getItem(KEY) || '{}'); if (d && typeof d === 'object') Object.assign(A, d); } catch (e) {} }
  function clearDraft() { try { sessionStorage.removeItem(KEY); } catch (e) {} Object.keys(A).forEach(function (k) { delete A[k]; }); }
  function el(t, c, txt) { var e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; return e; }

  function build() {
    if (built) return; built = true;
    fab = el('button', 'chat-fab'); fab.type = 'button'; fab.setAttribute('aria-haspopup', 'dialog');
    fab.innerHTML = '<span aria-hidden="true">💬</span> Free estimate'; document.body.appendChild(fab);
    root = el('div', 'chat'); root.setAttribute('role', 'dialog'); root.setAttribute('aria-modal', 'false'); root.setAttribute('aria-label', 'Free estimate chat');
    root.innerHTML = '<header><div class="top"><div><b>Free estimate</b><small>Woods Hole Landscape Co.</small></div><button type="button" class="x" aria-label="Close chat">×</button></div>' +
      '<div class="prog"><span class="lbl">Step 1 of ' + STEPS.length + '</span><span class="track" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span class="fill"></span></span></div></header>' +
      '<div class="log" role="log" aria-live="polite"></div><div class="ctl"></div>';
    document.body.appendChild(root);
    log = root.querySelector('.log'); ctl = root.querySelector('.ctl'); bar = root.querySelector('.fill'); lbl = root.querySelector('.lbl');
    fab.addEventListener('click', open); root.querySelector('.x').addEventListener('click', close);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && root.classList.contains('open')) close(); });
  }
  function open() { build(); root.classList.add('open'); fab.style.display = 'none'; document.body.style.overflow = window.innerWidth <= 600 ? 'hidden' : ''; if (i < 0) { load(); start(); } else focus(); }
  function close() { root.classList.remove('open'); fab.style.display = ''; document.body.style.overflow = ''; fab.focus(); }
  window.WHL_openChat = open;

  function say(t, who, keep) { var d = el('div', 'bub ' + (who || 'bot'), t); log.appendChild(d); log.scrollTop = log.scrollHeight; return d; }
  function fill(s) { return s.replace(/\{(\w+)\}/g, function (_, k) { return (A[k] || 'there').split(' ')[0]; }); }
  function focus() { var f = ctl.querySelector('input:not(.hp),button.chip,button'); if (f && window.innerWidth > 600) f.focus(); }
  function progress(n) { var pct = Math.round(Math.min(n, STEPS.length) / STEPS.length * 100); bar.style.width = pct + '%'; bar.parentNode.setAttribute('aria-valuenow', pct); lbl.textContent = n >= STEPS.length ? 'Review' : 'Step ' + (n + 1) + ' of ' + STEPS.length; }
  function show(val) { return Array.isArray(val) ? val.map(function (x) { return SL[x] || x; }).join(', ') : val; }

  function validate(s, v) {
    if (!s.optional && !v) return 'Please enter a value.';
    if (s.type === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) return "That email doesn't look right. Could you check it?";
    if (s.type === 'tel') { var d = v.replace(/\D/g, ''); if (d.length < 10 || d.length > 15) return 'Please enter a phone number with area code.'; }
    if (s.key === 'name' && v.length < 2) return 'Please enter your name.';
    if (s.key === 'property' && v.length < 3) return 'Please add a street address or a town.';
    if (s.type === 'date' && /^\d{4}-\d{2}-\d{2}$/.test(v) && v < new Date().toISOString().slice(0, 10)) return 'Please pick a date that is today or later.';
    return '';
  }

  function start() { i = -1; els = []; log.innerHTML = ''; fromReview = false; next(); }
  function typing(cb) { var t = el('div', 'bub bot typing'); t.innerHTML = '<i></i><i></i><i></i>'; log.appendChild(t); log.scrollTop = log.scrollHeight; ctl.style.visibility = 'hidden';
    setTimeout(function () { t.remove(); ctl.style.visibility = ''; cb(); }, window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 320); }

  function next() { i++; if (i >= STEPS.length) return review(); showStep(i); }
  function showStep(k) {
    i = k; var s = STEPS[k]; progress(k); ctl.innerHTML = '';
    var q = els[k] && els[k][0];
    var go = function () { if (!q) { q = say(fill(s.q)); els[k] = [q, null]; } renderInput(s, k); };
    if (q) go(); else typing(go);
  }
  function answer(k, v) {
    var s = STEPS[k]; A[s.key] = v; save();
    var a = say(show(v) || '(skipped)', 'me'); els[k][1] = a;
    if (fromReview) { fromReview = false; return review(); }
    next();
  }
  function back() {
    if (i <= 0) return;
    var cur = els[i] && els[i][0]; if (cur) { cur.remove(); els[i] = null; }
    i--; var prev = els[i]; if (prev && prev[1]) { prev[1].remove(); prev[1] = null; }
    els.length = i + 1; fromReview = false; showStep(i);
  }
  function renderInput(s, k) {
    ctl.innerHTML = '';
    var err = el('div', 'err'); err.setAttribute('role', 'alert');
    var row = el('div', 'row2'); var b = el('button', 'lnk', '← Back'); b.type = 'button'; b.hidden = (k === 0 || fromReview); b.onclick = back; row.appendChild(b);
    if (s.optional) { var sk = el('button', 'lnk', 'Skip'); sk.type = 'button'; sk.onclick = function () { answer(k, ''); }; row.appendChild(sk); }
    var prev = A[s.key];
    if (s.type === 'choice') {
      var w = el('div', 'chips'); s.opts.forEach(function (o) { var c = el('button', 'chip' + (prev === o ? ' on' : ''), o); c.type = 'button'; c.onclick = function () { answer(k, o); }; w.appendChild(c); }); ctl.appendChild(w);
    } else if (s.type === 'multi') {
      var w2 = el('div', 'chips'), sel = new Set(Array.isArray(prev) ? prev : []);
      var done = el('button', 'send', 'Done'); done.type = 'button'; done.style.padding = '12px 18px'; done.disabled = !sel.size;
      s.opts.forEach(function (o) { var c = el('button', 'chip' + (sel.has(o[0]) ? ' on' : ''), o[1]); c.type = 'button'; c.setAttribute('aria-pressed', sel.has(o[0]));
        c.onclick = function () { sel.has(o[0]) ? sel.delete(o[0]) : sel.add(o[0]); c.classList.toggle('on'); c.setAttribute('aria-pressed', sel.has(o[0])); done.disabled = !sel.size; }; w2.appendChild(c); });
      done.onclick = function () { if (sel.size) answer(k, Array.from(sel)); };
      ctl.appendChild(w2); ctl.appendChild(done);
    } else {
      var f = document.createElement('form'); f.noValidate = true; var inp = document.createElement('input');
      inp.type = s.type === 'date' ? 'date' : s.type; inp.placeholder = s.ph || ''; inp.value = typeof prev === 'string' && !(s.type === 'date' && !/^\d{4}/.test(prev)) ? prev : '';
      inp.setAttribute('aria-label', fill(s.q)); if (s.auto) inp.autocomplete = s.auto; if (s.type === 'tel') inp.inputMode = 'tel'; if (s.type === 'email') inp.inputMode = 'email'; inp.maxLength = s.key === 'notes' ? 1000 : 300;
      if (s.type === 'date') inp.min = new Date().toISOString().slice(0, 10);
      var sb = el('button', 'send', 'Send'); sb.type = 'submit'; f.appendChild(inp); f.appendChild(sb);
      f.onsubmit = function (e) { e.preventDefault(); var v = inp.value.trim(); var m = validate(s, v); if (m) { err.textContent = m; inp.setAttribute('aria-invalid', 'true'); inp.focus(); return; } answer(k, v); };
      inp.addEventListener('input', function () { err.textContent = ''; inp.removeAttribute('aria-invalid'); });
      ctl.appendChild(f);
      if (s.type === 'date') { var w3 = el('div', 'chips'); s.opts.forEach(function (o) { var c = el('button', 'chip', o); c.type = 'button'; c.onclick = function () { answer(k, o); }; w3.appendChild(c); }); ctl.appendChild(w3); }
    }
    ctl.appendChild(err); ctl.appendChild(row); focus();
  }

  function review() {
    progress(STEPS.length); ctl.innerHTML = ''; i = STEPS.length;
    var card = el('dl', 'review');
    STEPS.forEach(function (s, k) { var r = el('div'); r.appendChild(el('dt', null, s.label)); r.appendChild(el('dd', null, show(A[s.key]) || '—'));
      var e = el('button', null, 'Edit'); e.type = 'button'; e.setAttribute('aria-label', 'Edit ' + s.label); e.onclick = function () { edit(k); }; r.appendChild(e); card.appendChild(r); });
    var intro = say('Here is what I have. Please check it, then send.');
    log.appendChild(card); log.scrollTop = log.scrollHeight; els.review = [intro, card];
    var w = el('div', 'chips'); var y = el('button', 'send', 'Send my request'); y.type = 'button'; y.style.padding = '13px 18px'; y.onclick = submit;
    var r2 = el('button', 'lnk', 'Start over'); r2.type = 'button'; r2.onclick = function () { clearDraft(); start(); };
    var hp = document.createElement('input'); hp.className = 'hp'; hp.tabIndex = -1; hp.autocomplete = 'off'; hp.setAttribute('aria-hidden', 'true'); root._hp = hp;
    ctl.appendChild(y); ctl.appendChild(r2); ctl.appendChild(hp); y.focus();
  }
  function edit(k) {
    if (els.review) { els.review[0].remove(); els.review[1].remove(); els.review = null; }
    for (var j = els.length - 1; j >= k; j--) { if (els[j]) { els[j][0].remove(); if (els[j][1]) els[j][1].remove(); } }
    els.length = k; fromReview = true; showStep(k);
  }
  function submit() {
    if (busy) return; busy = true; ctl.innerHTML = ''; var wait = say('Sending…');
    window.WHL_submit(Object.assign({ action: 'estimate', source: 'chatbot', website: root._hp ? root._hp.value : '' }, A)).then(function () {
      wait.remove(); say('All set, ' + (A.name || '').split(' ')[0] + '! Your free-estimate request has been sent. We will contact you at ' + A.email + ' to confirm a time. Thank you!');
      progress(STEPS.length); clearDraft();
      var b = el('button', 'send', 'Close'); b.type = 'button'; b.onclick = function () { close(); i = -1; els = []; log.innerHTML = ''; }; ctl.appendChild(b); b.focus();
    }).catch(function (e) {
      wait.remove(); say(e.message || 'Something went wrong.'); var b = el('button', 'send', 'Try again'); b.type = 'button'; b.onclick = review; ctl.appendChild(b);
    }).then(function () { busy = false; });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();

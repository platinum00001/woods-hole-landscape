// Step-by-step free-estimate chat. No AI service is called: it is a guided form in chat clothing,
// so it works on a static site, costs nothing, and cannot say anything unexpected.
(function () {
  const C = window.WHL_CONFIG || {};
  const STEPS = [
    { key: 'name', q: "Hi! I can set up a free estimate in about a minute. First, what's your name?", type: 'text', ph: 'Your name', req: true },
    { key: 'email', q: "Thanks, {name}. What email should we reach you at?", type: 'email', ph: 'you@example.com', req: true },
    { key: 'phone', q: 'And the best phone number?', type: 'tel', ph: '(508) 555-0123', req: true },
    { key: 'property', q: 'What is the property address, or the town if you prefer? (Woods Hole, Falmouth and nearby Cape towns)', type: 'text', ph: 'Street address or town', req: true },
    { key: 'property_size', q: 'About how big is the area or lot?', type: 'choice', opts: ['Small (under 5,000 sq ft)', 'Medium (up to 1/2 acre)', 'Large (over 1/2 acre)', 'Not sure'] },
    { key: 'sun_shade', q: 'How much sun does the area get?', type: 'choice', opts: ['Mostly sun', 'Part sun / part shade', 'Mostly shade', 'A mix of areas'] },
    { key: 'exposure', q: 'How exposed is it to the water and wind?', type: 'choice', opts: ['Waterfront / direct salt spray', 'Near the water, windy', 'Inland / sheltered', 'Not sure'] },
    { key: 'services', q: 'Which services are you interested in? Tap all that apply, then press Done.', type: 'multi', opts: [['design', 'Design'], ['installation', 'Installation'], ['maintenance', 'Maintenance'], ['hardscapes', 'Hardscapes'], ['native_plantings', 'Native plantings'], ['mahonia', 'Mahonia & companions'], ['not_sure', 'Not sure yet']] },
    { key: 'preferred_date', q: 'When would you like us to visit? Pick a date, or tap Flexible.', type: 'date', opts: ['Flexible'] },
    { key: 'notes', q: 'Anything else we should know? (Goals, problem spots, deer, drainage…) You can skip this.', type: 'text', ph: 'Optional notes', optional: true }
  ];
  const A = {}; let i = -1, busy = false, built = false, root, log, ctl, fab;

  function build() {
    if (built) return; built = true;
    fab = document.createElement('button'); fab.className = 'chat-fab'; fab.type = 'button'; fab.setAttribute('aria-haspopup', 'dialog');
    fab.innerHTML = '<span aria-hidden="true">💬</span> Free estimate'; document.body.appendChild(fab);
    root = document.createElement('div'); root.className = 'chat'; root.setAttribute('role', 'dialog'); root.setAttribute('aria-label', 'Free estimate chat');
    root.innerHTML = '<header><div><b>Free estimate</b><small>Woods Hole Landscape Co.</small></div><button type="button" aria-label="Close chat">×</button></header><div class="log" role="log" aria-live="polite"></div><div class="ctl"></div>';
    document.body.appendChild(root);
    log = root.querySelector('.log'); ctl = root.querySelector('.ctl');
    fab.addEventListener('click', open); root.querySelector('header button').addEventListener('click', close);
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && root.classList.contains('open')) close(); });
  }
  function open() { build(); root.classList.add('open'); fab.style.display = 'none'; if (i < 0) next(); else focus(); }
  function close() { root.classList.remove('open'); fab.style.display = ''; fab.focus(); }
  window.WHL_openChat = open;
  const say = (t, who) => { const d = document.createElement('div'); d.className = 'bub ' + (who || 'bot'); d.textContent = t; log.appendChild(d); log.scrollTop = log.scrollHeight; };
  const fill = s => s.replace(/\{(\w+)\}/g, (_, k) => (A[k] || '').split(' ')[0]);
  const focus = () => { const f = ctl.querySelector('input,button'); f && f.focus(); };

  function validate(step, v) {
    if (step.req && !v) return 'Please enter a value.';
    if (step.type === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) return "That email doesn't look right. Could you check it?";
    if (step.type === 'tel' && v.replace(/\D/g, '').length < 7) return 'That phone number looks too short.';
    return '';
  }
  function answer(v, shown) {
    const step = STEPS[i]; A[step.key] = v; say(shown || (Array.isArray(v) ? v.map(x => (step.opts.find(o => o[0] === x) || [x, x])[1]).join(', ') : v) || '(skipped)', 'me'); next();
  }
  function next() {
    i++;
    if (i >= STEPS.length) return review();
    const step = STEPS[i]; say(fill(step.q)); ctl.innerHTML = '';
    if (step.type === 'choice') {
      const w = el('div', 'chips'); step.opts.forEach(o => { const b = el('button', 'chip', o); b.type = 'button'; b.onclick = () => answer(o); w.appendChild(b); }); ctl.appendChild(w);
    } else if (step.type === 'multi') {
      const w = el('div', 'chips'), sel = new Set();
      step.opts.forEach(([k, l]) => { const b = el('button', 'chip', l); b.type = 'button'; b.setAttribute('aria-pressed', 'false'); b.onclick = () => { sel.has(k) ? sel.delete(k) : sel.add(k); b.classList.toggle('on'); b.setAttribute('aria-pressed', sel.has(k)); }; w.appendChild(b); });
      const d = el('button', 'send', 'Done'); d.type = 'button'; d.style.padding = '.6rem 1rem'; d.onclick = () => { if (!sel.size) { say('Pick at least one, or choose "Not sure yet".'); return; } answer(Array.from(sel)); };
      ctl.appendChild(w); ctl.appendChild(d);
    } else {
      const f = document.createElement('form'); const inp = document.createElement('input');
      inp.type = step.type === 'date' ? 'date' : step.type; inp.placeholder = step.ph || ''; inp.setAttribute('aria-label', fill(step.q)); inp.autocomplete = { name: 'name', email: 'email', phone: 'tel' }[step.key] || 'off';
      if (step.type === 'date') inp.min = new Date().toISOString().slice(0, 10);
      const s = el('button', 'send', 'Send'); s.type = 'submit'; f.appendChild(inp); f.appendChild(s);
      f.onsubmit = e => { e.preventDefault(); const v = inp.value.trim(); const err = validate(step, v); if (err) { say(err); inp.focus(); return; } answer(v); };
      ctl.appendChild(f);
      if (step.type === 'date') { const w = el('div', 'chips'); const b = el('button', 'chip', 'Flexible'); b.type = 'button'; b.onclick = () => answer('Flexible'); w.appendChild(b); ctl.appendChild(w); }
      if (step.optional) { const k = el('button', 'skipb', 'Skip'); k.type = 'button'; k.onclick = () => answer(''); ctl.appendChild(k); }
    }
    focus();
  }
  function el(t, c, txt) { const e = document.createElement(t); if (c) e.className = c; if (txt) e.textContent = txt; return e; }
  const SL = { design: 'Design', installation: 'Installation', maintenance: 'Maintenance', hardscapes: 'Hardscapes', native_plantings: 'Native plantings', mahonia: 'Mahonia & companions', not_sure: 'Not sure yet' };
  function review() {
    say('Here is what I have:\n• ' + [
      'Name: ' + A.name, 'Email: ' + A.email, 'Phone: ' + A.phone, 'Property: ' + A.property, 'Size: ' + A.property_size, 'Sun: ' + A.sun_shade,
      'Exposure: ' + A.exposure, 'Services: ' + (A.services || []).map(s => SL[s]).join(', '), 'Preferred date: ' + (A.preferred_date || '—'), 'Notes: ' + (A.notes || '—')
    ].join('\n• ') + '\n\nShall I send it?');
    ctl.innerHTML = '';
    const w = el('div', 'chips'); const y = el('button', 'chip on', 'Send my request'); y.type = 'button'; const r = el('button', 'chip', 'Start over'); r.type = 'button';
    y.onclick = submit; r.onclick = () => { Object.keys(A).forEach(k => delete A[k]); i = -1; log.innerHTML = ''; next(); };
    w.appendChild(y); w.appendChild(r); ctl.appendChild(w);
    const hp = document.createElement('input'); hp.className = 'hp'; hp.tabIndex = -1; hp.autocomplete = 'off'; hp.setAttribute('aria-hidden', 'true'); hp.name = 'website'; ctl.appendChild(hp); root._hp = hp;
    y.focus();
  }
  async function submit() {
    if (busy) return; busy = true; ctl.innerHTML = ''; say('Sending…');
    try {
      await window.WHL_submit(Object.assign({ action: 'estimate', source: 'chatbot', website: root._hp ? root._hp.value : '' }, A));
      say('All set, ' + (A.name || '').split(' ')[0] + '! Your free-estimate request has been sent. We will contact you at ' + A.email + ' to confirm a time. Thank you!');
      const b = el('button', 'chip', 'Close'); b.type = 'button'; b.onclick = () => { close(); i = -1; Object.keys(A).forEach(k => delete A[k]); log.innerHTML = ''; }; ctl.appendChild(b); b.focus();
    } catch (e) {
      say(e.message || 'Something went wrong.');
      const b = el('button', 'chip on', 'Try again'); b.type = 'button'; b.onclick = () => { review(); }; ctl.appendChild(b);
    }
    busy = false;
  }
  // The floating button is available on every page.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();

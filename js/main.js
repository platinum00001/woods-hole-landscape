(function () {
  var C = window.WHL_CONFIG || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // nav toggle
  var mb = $('.menu-btn'), nav = $('#site-nav');
  if (mb && nav) {
    mb.addEventListener('click', function () { var o = nav.classList.toggle('open'); mb.setAttribute('aria-expanded', o); });
    $$('a', nav).forEach(function (a) { a.addEventListener('click', function () { nav.classList.remove('open'); mb.setAttribute('aria-expanded', 'false'); }); });
  }

  // config-driven bits
  $$('[data-phone]').forEach(function (el) {
    if (C.PHONE_DISPLAY) el.innerHTML = C.PHONE_TEL ? '<a href="tel:' + C.PHONE_TEL + '">' + C.PHONE_DISPLAY + '</a>' : C.PHONE_DISPLAY;
    else el.innerHTML = '<span class="placeholder">[Phone number placeholder: owner to add]</span>';
  });
  $$('[data-email]').forEach(function (el) { el.innerHTML = '<span class="placeholder">' + (C.EMAIL_DISPLAY || '[email placeholder]') + ' (placeholder)</span>'; });
  $$('[data-square]').forEach(function (el) {
    if (C.SQUARE_APPOINTMENTS_URL) { el.href = C.SQUARE_APPOINTMENTS_URL; el.target = '_blank'; el.rel = 'noopener'; el.textContent = 'Book on Square Appointments'; el.classList.remove('disabled'); el.removeAttribute('aria-disabled'); }
    else { el.removeAttribute('href'); el.setAttribute('aria-disabled', 'true'); el.classList.add('disabled'); el.title = 'Online booking is not connected yet. Use the free-estimate chat or the contact form.'; }
  });
  var soc = C.SOCIAL || {};
  $$('[data-social]').forEach(function (el) {
    var links = Object.keys(soc).filter(function (k) { return soc[k]; }).map(function (k) { return '<a href="' + soc[k] + '" rel="noopener" target="_blank">' + k.charAt(0).toUpperCase() + k.slice(1) + '</a>'; });
    el.innerHTML = links.join(' · '); if (!links.length) { var w = el.closest('[data-social-wrap]'); if (w) w.hidden = true; }
  });

  // gallery lightbox + filters
  var lb = document.createElement('div'); lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Image viewer');
  lb.innerHTML = '<button type="button" aria-label="Close">×</button><img alt=""><p></p>'; document.body.appendChild(lb);
  var closeLb = function () { lb.classList.remove('open'); };
  lb.addEventListener('click', function (e) { if (e.target !== lb.querySelector('img')) closeLb(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeLb(); });
  $$('a.shot').forEach(function (a) { a.addEventListener('click', function (e) {
    e.preventDefault(); var im = lb.querySelector('img'); im.src = a.href; im.alt = a.querySelector('img').alt;
    lb.querySelector('p').textContent = a.closest('figure').querySelector('figcaption').innerText.replace(/\n+/g, ' — ');
    lb.classList.add('open'); lb.querySelector('button').focus(); }); });
  $$('[data-filter-group]').forEach(function (g) {
    var items = $$(g.getAttribute('data-filter-group'));
    $$('.fbtn', g).forEach(function (b) { b.addEventListener('click', function () {
      $$('.fbtn', g).forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      var f = b.getAttribute('data-f'); items.forEach(function (it) { it.hidden = !(f === 'all' || (it.getAttribute('data-cat') || '').split(' ').indexOf(f) > -1); }); }); });
  });

  // submission helper (shared with chat.js)
  window.WHL_submit = function (payload) {
    var out = { stored: false, emailed: false };
    return fetch(C.API_URL, { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: C.SUPABASE_PUBLISHABLE_KEY }, body: JSON.stringify(payload) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { r: r, j: j }; }); })
      .then(function (x) {
        if (x.r.ok && x.j.ok) { out.stored = true; out.emailed = !!x.j.emailed; }
        else if (x.r.status === 400 || x.r.status === 429) throw new Error(x.j.error || 'Please check the form and try again.');
      }, function () { /* network error: try the email fallback below */ })
      .then(function () {
        if (out.emailed || !C.FORMSUBMIT_TO) return;
        var flat = {}; Object.keys(payload).forEach(function (k) { if (k !== 'website' && k !== 'action') flat[k] = Array.isArray(payload[k]) ? payload[k].join(', ') : payload[k]; });
        var subject = payload.action === 'estimate' ? 'Free estimate request: ' + payload.name : 'Website message from ' + payload.name;
        return fetch('https://formsubmit.co/ajax/' + encodeURIComponent(C.FORMSUBMIT_TO), { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify(Object.assign({ _subject: subject, _template: 'table', _captcha: 'false', _replyto: payload.email }, flat)) })
          .then(function (r) { if (r.ok) out.emailed = true; }, function () {});
      })
      .then(function () {
        if (!out.stored && !out.emailed) throw new Error('We could not send that just now. Please try again in a moment' + (C.PHONE_DISPLAY ? ' or call ' + C.PHONE_DISPLAY : '') + '.');
        return out;
      });
  };

  // contact form with inline validation
  $$('form[data-contact]').forEach(function (form) {
    var status = $('.status', form);
    var rules = { name: function (v) { return v.length < 2 ? 'Please enter your name.' : ''; },
      email: function (v) { return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v) ? '' : 'Please enter a valid email address.'; },
      phone: function (v) { return v && v.replace(/\D/g, '').length < 10 ? 'Please include the area code, or leave this blank.' : ''; },
      message: function (v) { return v.length < 5 ? 'Please tell us a little about what you need.' : ''; } };
    function check(inp) { var f = rules[inp.name]; if (!f) return true; var m = f(inp.value.trim()); var e = inp.parentNode.querySelector('.ferr'); if (e) e.textContent = m; if (m) inp.setAttribute('aria-invalid', 'true'); else inp.removeAttribute('aria-invalid'); return !m; }
    $$('input,textarea', form).forEach(function (inp) { inp.addEventListener('blur', function () { check(inp); }); inp.addEventListener('input', function () { if (inp.getAttribute('aria-invalid')) check(inp); }); });
    form.addEventListener('submit', function (ev) {
      ev.preventDefault(); var bad = null;
      $$('input,textarea', form).forEach(function (inp) { if (!check(inp) && !bad) bad = inp; });
      if (bad) { bad.focus(); status.className = 'status msg err'; status.textContent = 'Please fix the highlighted fields.'; return; }
      var fd = new FormData(form), btn = $('button[type=submit]', form), label = btn.textContent;
      status.className = 'status'; status.textContent = ''; btn.disabled = true; btn.textContent = 'Sending…';
      window.WHL_submit({ action: 'contact', name: fd.get('name'), email: fd.get('email'), phone: fd.get('phone'), message: fd.get('message'), website: fd.get('website'), page: location.pathname })
        .then(function () { form.reset(); status.className = 'status msg ok'; status.textContent = 'Thank you! Your message is on its way. We will reply by email as soon as we can.'; })
        .catch(function (e) { status.className = 'status msg err'; status.textContent = e.message; })
        .then(function () { btn.disabled = false; btn.textContent = label; });
    });
  });

  $$('[data-open-chat]').forEach(function (el) { el.addEventListener('click', function (e) { e.preventDefault(); if (window.WHL_openChat) window.WHL_openChat(); }); });
  if (location.hash === '#estimate') setTimeout(function () { if (window.WHL_openChat) window.WHL_openChat(); }, 400);
})();

(function () {
  const C = window.WHL_CONFIG || {};
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));

  // nav toggle
  const mb = $('.menu-btn'), nav = $('#site-nav');
  if (mb && nav) mb.addEventListener('click', () => { const o = nav.classList.toggle('open'); mb.setAttribute('aria-expanded', o); });

  // contact placeholders / config-driven bits
  $$('[data-phone]').forEach(el => {
    if (C.PHONE_DISPLAY) { el.innerHTML = C.PHONE_TEL ? `<a href="tel:${C.PHONE_TEL}">${C.PHONE_DISPLAY}</a>` : C.PHONE_DISPLAY; }
    else el.innerHTML = '<span class="placeholder">[Phone number placeholder: owner to add]</span>';
  });
  $$('[data-email]').forEach(el => {
    el.innerHTML = `<span class="placeholder">${C.EMAIL_DISPLAY || '[email placeholder]'} (placeholder)</span>`;
  });
  $$('[data-square]').forEach(el => {
    if (C.SQUARE_APPOINTMENTS_URL) { el.href = C.SQUARE_APPOINTMENTS_URL; el.target = '_blank'; el.rel = 'noopener'; el.textContent = 'Book on Square Appointments'; el.classList.remove('disabled'); el.removeAttribute('aria-disabled'); }
    else { el.removeAttribute('href'); el.setAttribute('aria-disabled', 'true'); el.classList.add('disabled'); el.title = 'Online booking is not connected yet. Use the free-estimate chat or contact form.'; }
  });
  const soc = C.SOCIAL || {};
  $$('[data-social]').forEach(el => {
    const links = Object.entries(soc).filter(([, v]) => v).map(([k, v]) => `<a href="${v}" rel="noopener" target="_blank">${k[0].toUpperCase() + k.slice(1)}</a>`);
    el.innerHTML = links.join(' · ');
    if (!links.length) el.closest('[data-social-wrap]')?.setAttribute('hidden', '');
  });

  // lightbox
  const lb = document.createElement('div'); lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Image viewer');
  lb.innerHTML = '<button type="button" aria-label="Close">×</button><img alt=""><p></p>';
  document.body.appendChild(lb);
  const close = () => lb.classList.remove('open');
  lb.addEventListener('click', e => { if (e.target !== lb.querySelector('img')) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  $$('a.shot').forEach(a => a.addEventListener('click', e => {
    e.preventDefault(); lb.querySelector('img').src = a.href; lb.querySelector('img').alt = a.querySelector('img').alt;
    lb.querySelector('p').textContent = a.closest('figure').querySelector('figcaption').innerText.replace(/\n+/g, ' — ');
    lb.classList.add('open'); lb.querySelector('button').focus();
  }));

  // ---- submission helper (shared with chat.js) ----
  window.WHL_submit = async function (payload) {
    const out = { stored: false, emailed: false };
    try {
      const r = await fetch(C.API_URL, { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: C.SUPABASE_PUBLISHABLE_KEY }, body: JSON.stringify(payload) });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j.ok) { if (r.status === 400 || r.status === 429) throw new Error(j.error || 'Please check the form and try again.'); }
      else { out.stored = true; out.emailed = !!j.emailed; }
    } catch (e) { if (e.message && !/fetch|network|load/i.test(e.message)) throw e; }
    // Email fallback through FormSubmit.co when the server did not email it.
    if (!out.emailed && C.FORMSUBMIT_TO) {
      try {
        const flat = {};
        Object.entries(payload).forEach(([k, v]) => { if (k !== 'website' && k !== 'action') flat[k] = Array.isArray(v) ? v.join(', ') : v; });
        const subject = payload.action === 'estimate' ? 'Free estimate request: ' + payload.name : 'Website message from ' + payload.name;
        const r = await fetch('https://formsubmit.co/ajax/' + encodeURIComponent(C.FORMSUBMIT_TO), {
          method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify(Object.assign({ _subject: subject, _template: 'table', _captcha: 'false', _replyto: payload.email }, flat))
        });
        if (r.ok) out.emailed = true;
      } catch (e) { /* ignore: stored copy is the source of truth */ }
    }
    if (!out.stored && !out.emailed) throw new Error('We could not send that just now. Please try again in a moment' + (C.PHONE_DISPLAY ? ' or call ' + C.PHONE_DISPLAY : '') + '.');
    return out;
  };

  // contact form
  $$('form[data-contact]').forEach(form => {
    const status = $('.status', form);
    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      const fd = new FormData(form); const btn = $('button[type=submit]', form);
      status.className = 'status'; status.textContent = '';
      btn.disabled = true; const label = btn.textContent; btn.textContent = 'Sending…';
      try {
        await window.WHL_submit({ action: 'contact', name: fd.get('name'), email: fd.get('email'), phone: fd.get('phone'), message: fd.get('message'), website: fd.get('website'), page: location.pathname });
        form.reset(); status.className = 'status msg ok'; status.textContent = 'Thank you! Your message is on its way. We will reply by email as soon as we can.';
      } catch (e) { status.className = 'status msg err'; status.textContent = e.message; }
      btn.disabled = false; btn.textContent = label;
    });
  });

  // open chat from any [data-open-chat]
  $$('[data-open-chat]').forEach(el => el.addEventListener('click', e => { e.preventDefault(); window.WHL_openChat && window.WHL_openChat(); }));
  if (location.hash === '#estimate') setTimeout(() => window.WHL_openChat && window.WHL_openChat(), 400);
})();

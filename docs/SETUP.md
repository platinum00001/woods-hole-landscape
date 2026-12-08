# Woods Hole Landscape Co. — setup & owner guide

Live site (GitHub Pages): https://platinum00001.github.io/woods-hole-landscape/
Repo: https://github.com/platinum00001/woods-hole-landscape
Built from plain HTML/CSS/JS, no build step needed to host. Visual style follows healthandwellnessmaps.com (Plus Jakarta Sans, teal/mint/navy, sand "fold-out map" panels). Content is generated from `tools/build.py` and `data/plants.json` (optional; you can also edit the HTML directly).

## 1. How the forms work today

Both forms (the **Contact form** on `contact.html` and the **free-estimate chat** that opens from the yellow button on every page) call one Supabase edge function, `woodshole-landscape-api`, in the shared Supabase project `james-sites` (ref `oiousqgzqcjanikglkxl`).

1. **Every submission is saved** in the new schema `woodshole_landscape` (tables `contact_messages`, `estimate_requests`). Row Level Security: the public can only insert; only admins can read. You do not need to expose the schema in the Data API settings because the function talks to the database directly.
2. **Email forwarding** works in two layers (see "Point leads at your inbox" below):
   - **Layer A, server email (Resend):** if the function secrets `RESEND_API_KEY` and `NOTIFY_TO` exist, the function emails each submission itself. *These secrets are NOT set yet.* A GET to the function URL shows `"email": false` until they are set.
   - **Layer B, FormSubmit.co fallback:** when the function did not email, the browser also posts the same data to `https://formsubmit.co/ajax/<FORMSUBMIT_TO>`. The address lives in ONE place: `config.js` → `FORMSUBMIT_TO`.
3. **The lead address is currently a placeholder:** `leads@healthandwellnessmaps.com`. That mailbox does not exist yet, so **nothing is delivered by email until you point it at a real inbox**. Nothing is lost: every lead is saved in Supabase either way.
4. **Reading submissions:** Supabase dashboard → Table Editor → schema `woodshole_landscape`. To let the owner read them with a login, sign up the owner in Supabase Auth, then run:
   ```sql
   insert into woodshole_landscape.admins (user_id, note)
   select id, 'owner' from auth.users where email = 'OWNER_EMAIL_HERE';
   ```
5. Spam protection: hidden honeypot field, 8 submissions/hour/connection and 120/hour overall limits in the database.

## Point leads at your inbox
Leads are always saved in Supabase. To also get them by email, use ONE of these. Nothing else in the site needs to change.

1. **FormSubmit (simplest, free):** edit `FORMSUBMIT_TO` in `config.js` (the only place the address is set; currently the placeholder `leads@healthandwellnessmaps.com`). Push. Submit the contact form once from the live site. FormSubmit emails an **activation link** to that address; click it once. After that every lead arrives by email. Until the address is a real, reachable inbox, nothing is delivered. If you later make `leads@` a catch-all that forwards to Gmail (see section 4), you do not need to change anything except the one-time activation click.
2. **Resend (most robust, server-side):** create a free Resend account, verify a sending domain, then in Supabase → Edge Functions → `woodshole-landscape-api` → Secrets add `RESEND_API_KEY`, `NOTIFY_TO` (the lead address, comma-separated for several) and `NOTIFY_FROM` (for example `Woods Hole Landscape Co. <estimates@your-domain>`). No code change. When these are set the function sends the email itself and the FormSubmit fallback is skipped automatically.
3. **Formspree (alternative):** create a form at https://formspree.io and replace the FormSubmit URL in `WHL_submit` in `js/main.js` with `https://formspree.io/f/<your-form-id>`.

Testing tip: automated tests in `tools/e2e.py` intercept the FormSubmit call so no activation email is ever triggered.

## 2. Phone number, email and placeholders
Open `config.js`. `PHONE_DISPLAY` and `PHONE_TEL` are blank, so the site shows a clearly marked **[Phone number placeholder]**. Fill them in and the whole site updates. `EMAIL_DISPLAY` is blank (no public email is shown until a real one exists). Also add the owner's real name/story, license and insurance info, and real project photos to `about.html` when available. None are invented on the site.

## 3. Custom domain: landscape.healthandwellnessmaps.com
**What we found (read-only checks):** `healthandwellnessmaps.com` is a GitHub Pages site (repo `platinum00001/healthandwellnessmaps.com`, `CNAME` file = `healthandwellnessmaps.com`, HTTPS enforced). Public DNS: apex A records `185.199.108.153 / .109.153 / .110.153 / .111.153`; `www` CNAME → `platinum00001.github.io`; nameservers `ns1.dns-parking.com` and `ns2.dns-parking.com` (SOA `dns.hostinger.com`), which means **DNS for this domain is managed at Hostinger**, not HostGator. No `landscape` or `woodshole` subdomain exists yet (NXDOMAIN). The Hostinger API timed out when asked to list the zone, so the zone itself was not read; I did not change DNS.

**Add this one DNS record at Hostinger (hPanel → Domains → healthandwellnessmaps.com → DNS / Nameservers → DNS records):**

| Type | Name / Host | Target / Value | TTL |
|--|--|--|--|
| CNAME | `landscape` | `platinum00001.github.io` | 3600 (or default) |

Do not add a trailing path; GitHub finds the repo from the CNAME file. Then:
1. After the record exists (check with `nslookup landscape.healthandwellnessmaps.com`), rename `CNAME.pending` in the repo root to `CNAME` (contents: `landscape.healthandwellnessmaps.com`). Do **not** add it before the DNS record exists, because GitHub redirects the `github.io/woods-hole-landscape/` address to the custom domain and it would break.
2. Rebuild with the new canonical URL so SEO tags/sitemap use it: `python3 tools/build.py --base https://landscape.healthandwellnessmaps.com`, commit, push.
3. GitHub → repo Settings → Pages → confirm the custom domain and tick **Enforce HTTPS** once the certificate is issued (can take up to an hour).
4. Optional: add `https://landscape.healthandwellnessmaps.com` to the Supabase function's allowed origins (already included: any `*.healthandwellnessmaps.com`).

Vercel equivalent (if you later move hosting to Vercel): CNAME `landscape` → `cname.vercel-dns.com` and add the domain in the Vercel project.

**Standalone domain availability (RDAP checks on 2026-12-08, "not found" = unregistered):** woodsholelandscape.com, woodshole-landscape.com, woodsholelandscapeco.com, woodsholelandscaping.com, woodsholelandscape.net, woodsholelandscape.org all appeared **unregistered**. Confirm at purchase time; RDAP is not a reservation.

## 4. Free email for the domain (info@your-domain → Gmail)
- **Cloudflare Email Routing (free, many addresses):** add the domain to Cloudflare, switch nameservers there, Email → Email Routing → create `leads@` (or `info@`) → forward to your Gmail, verify the destination. Then in Gmail → Settings → Accounts → **Send mail as** → add `info@your-domain` (use Gmail's SMTP with an app password, or a free SMTP relay like Brevo) so replies come from the business address.
- **ImprovMX (free for 1 domain):** add the domain, add the two MX records and an SPF TXT record it shows you at your DNS host, create the alias `info@` → your Gmail. Same Gmail "Send mail as" step.
- For a **subdomain** (`landscape.healthandwellnessmaps.com`) mail needs MX records on that subdomain; it is simpler to buy the standalone domain and route mail there.
- After email exists, update `EMAIL_DISPLAY` (and `FORMSUBMIT_TO` if you chose a different address) in `config.js`.

## 5. Square Appointments
1. Create a Square Appointments booking site (Square Dashboard → Appointments).
2. Copy the public booking link.
3. Paste it into `SQUARE_APPOINTMENTS_URL` in `config.js` and push. The grey "Book on Square Appointments" button on `contact.html` becomes a live link automatically.

## 6. Editing content
- **Text and layout:** edit the strings in `tools/build.py`, then run `python3 tools/build.py` (add `--base <url>` once on the final domain), commit and push. Or edit the generated `*.html` files directly.
- **Plant data:** `data/plants.json`.
- **Photos:** replace files in `img/` (keep names; each has `.jpg`, `.webp` and `-sm.webp` versions). Current images are AI-generated illustrations, labelled as such on the site; swap in real project photos when available and update captions.
- **Settings:** `config.js` (phone, email, FormSubmit address, Square link, social links).
- **Chat questions:** `js/chat.js` (`STEPS` array).
- A simple CMS (Sveltia) can be added later if a non-coder will edit content.

## 7. Botanical notes (so the copy stays accurate)
- The plant guide lists general Cape Cod native and coastal plantings (bayberry, beach plum, switchgrass, little bluestem, inkberry, mountain laurel, winterberry, Pennsylvania sedge, seaside goldenrod, Virginia rose). No single plant is promoted.
- Salt tolerance is qualitative (high / medium / low). Mountain laurel has low salt tolerance and is toxic if eaten. Winterberry and inkberry need a male pollinator nearby for berries.
- *Rosa rugosa* ("beach rose") is shown as a non-native caution; native Virginia rose is suggested.
- Not on the Massachusetts Prohibited Plant List when checked (2026 list); recheck before large plantings.

## 8. Not included on purpose
No logins or member accounts (this is a business brochure site), no reviews, license numbers, addresses, years-in-business claims or personal names. Social links are blank until real accounts exist.

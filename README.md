# Woods Hole Landscape Co.

Static website for a Woods Hole, MA landscaper: design, installation, maintenance, hardscapes and native/coastal plantings for Woods Hole, Falmouth and Cape Cod.

- Live: https://platinum00001.github.io/woods-hole-landscape/
- Pages: Home, Services, Plant guide, Gallery, Service area (illustrative map), About, Contact, Privacy, Terms
- Style: matches healthandwellnessmaps.com (Plus Jakarta Sans, teal/mint/navy, SVG coastline, compass rose, dotted trails, hand-drawn mini-map)
- Forms: contact form + 10-step free-estimate chat (progress bar, validation, review before send) -> Supabase schema `woodshole_landscape` via edge function `woodshole-landscape-api`
- Build: `python3 tools/build.py [--base https://landscape.healthandwellnessmaps.com]`
- Tests: `python3 tools/e2e.py <base-url>` (FormSubmit call is intercepted)

## Point leads at your inbox
Leads are always saved in Supabase. The lead email address is a **placeholder**: `leads@healthandwellnessmaps.com` in ONE place, `config.js` → `FORMSUBMIT_TO`. It does not receive mail yet.
- **FormSubmit:** change `FORMSUBMIT_TO`, push, submit once, click the activation email.
- **Resend:** set Supabase function secrets `RESEND_API_KEY`, `NOTIFY_TO`, `NOTIFY_FROM` (no code change).
- **Formspree:** swap the URL in `js/main.js` for `https://formspree.io/f/<form-id>`.

Full setup, domain, email and editing guide: [docs/SETUP.md](docs/SETUP.md) (also copied to `SETUP.md`).

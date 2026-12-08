# Woods Hole Landscape Co.

Static website for a Woods Hole, MA coastal landscaper, featuring Mahonia and Cape Cod native plants.
- Live: https://platinum00001.github.io/woods-hole-landscape/
- Pages: Home, Services, Mahonia guide, Plant guide, Gallery, About, Contact, Privacy, Terms
- Forms: contact form + free-estimate chat -> Supabase (schema `woodshole_landscape`) via edge function `woodshole-landscape-api` -> email (see docs/SETUP.md)
- Build: `python3 tools/build.py [--base https://landscape.healthandwellnessmaps.com]`
- Setup, domain, email and editing guide: [docs/SETUP.md](docs/SETUP.md) (also copied to `SETUP.md`)

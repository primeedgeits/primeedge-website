# Prime Edge Info Solutions — website

Static company website for **primeedge.in**. It is plain HTML, CSS and JavaScript with no backend, so it runs on GitHub Pages as is.

## Pages

| File | Page |
|---|---|
| `index.html` | Home |
| `about.html` | About, vision and mission, pillars, careers |
| `solutions.html` | Smart City, bus manufacturers, public and school transport, fleet, surveillance |
| `avls.html` | AVLS fleet platform |
| `mnvr.html` | MNVR on-board unit |
| `vision.html` | Vision Safety Suite: ADAS, DMS and 360° surround view |
| `contact.html` | Contact details, map and enquiry form |
| `404.html` | Page shown for broken links |

### Old addresses

The 24 `.html` files that aren't in the table above are redirects. They catch links to pages of the previous site (for example `reachus.html` or `fleet-management-systems.html`) and send visitors to the matching new page. They are generated from `REDIRECTS` in `build/build.py`.

## Editing content

The `.html` files in the root are **generated**. Don't edit them directly.

1. Edit the page body in `build/pages/<page>.html`. Edit the header, footer, menu, phone, e-mail or address in `build/build.py`.
2. Run `python3 build/build.py` (Python 3.8 or newer; no packages needed).
3. Commit both the source and the regenerated root `.html` files.

Inside page sources, `{{icon:name}}` inserts an icon from the `ICONS` list in `build/build.py`.

After changing CSS or JS, raise `VERSION` in `build/build.py` and rebuild, so visitors' browsers fetch the new files.

## How the theme works

- **Look:** light tech theme. A light canvas with soft colour glows and a faint grid (`.ambient`) and white frosted-glass cards (`.glass`). The home hero photo, photo bands (`.photo-band`), photo page heroes, the footer and the product animation panels stay deep navy: the dark-scope rule near the top of `assets/css/style.css` re-declares the colour variables for them. Each product page sets its own `--cyan` / `--cyan-2` on `<body>`; `--accent-text` (readable accent for text on white) is derived from it.
- **Shine:** `.shine` adds a diagonal light sweep. It loops on buttons and plays once when a card is hovered. `.spot` adds a soft highlight that follows the cursor on glass cards.
- **Logo:** `assets/img/logo-dark.png` (the supplied artwork with its white background removed, 2×) on light backgrounds; `assets/img/logo-light.png` on dark ones (footer, product devices).
- **Menus, mobile drawer, reveal-on-scroll, count-up numbers, tabs and the contact form:** `assets/js/main.js` (no libraries).
- Visitors who turn on "reduce motion" in their system settings get a still version.
- `assets/js/scene3d.js` and `assets/vendor/three/` are no longer used by the pages. They are kept only for `tools/render.html`, which regenerates the product images.

### Product images

`assets/img/renders/*.webp` are exported from the same 3D models. To regenerate one, serve the folder locally and screenshot `tools/render.html`, for example:

```
python3 -m http.server 8000
# then open http://localhost:8000/tools/render.html?model=mnvr&explode=0&w=900&h=700
```

`tools/og.html` is the source of `assets/img/og-image.png`, the preview image shown when the site is shared.

## Preview locally

```
python3 -m http.server 8000
```

Then open <http://localhost:8000>. You can also open `index.html` directly in a browser.

## Publish on GitHub Pages

1. Push this folder to a GitHub repository, for example `primeedgeits/primeedge-website`.
2. In the repository, open **Settings → Pages → Build and deployment**. Choose **Deploy from a branch**, branch `main`, folder `/ (root)`.
3. Wait a minute, then check the site at `https://<account>.github.io/<repo>/`.

The `.nojekyll` file tells GitHub to serve the files exactly as they are.

## Point the domain at GitHub Pages

When the preview looks right:

1. In **Settings → Pages → Custom domain**, enter `primeedge.in` and save. GitHub adds a `CNAME` file to the repository.
2. At the domain registrar, replace the current records for `primeedge.in` with:

   | Type | Name | Value |
   |---|---|---|
   | A | @ | 185.199.108.153 |
   | A | @ | 185.199.109.153 |
   | A | @ | 185.199.110.153 |
   | A | @ | 185.199.111.153 |
   | AAAA | @ | 2606:50c0:8000::153 |
   | AAAA | @ | 2606:50c0:8001::153 |
   | AAAA | @ | 2606:50c0:8002::153 |
   | AAAA | @ | 2606:50c0:8003::153 |
   | CNAME | www | `<account>.github.io` |

   Leave any MX (e-mail) records as they are, so `info@primeedge.in` keeps working.
3. When GitHub shows the domain as verified, tick **Enforce HTTPS**.

DNS changes can take from a few minutes to a day to reach everyone.

If the site will live at `www.primeedge.in` instead, set `SITE_URL` in `build/build.py` and rebuild, so the canonical links, sitemap and share image use that address.

## Contact form

GitHub Pages can't run server code, so the form opens the visitor's e-mail app with the message filled in, addressed to `info@primeedge.in`. To receive submissions without the visitor's mail app, connect a form service such as Formspree: change the form's `action` in `build/pages/contact.html` and remove the `#contact-form` submit handler in `assets/js/main.js`.

## Credits

three.js (MIT licence) is included in `assets/vendor/three/`. Fonts are Sora, Manrope and JetBrains Mono from Google Fonts.

### Photos and screenshots

- `assets/img/photos/` are free stock photos from Unsplash (Unsplash License, commercial use allowed): night bus by Kovács Aladár, highway light trails by Markus Spiske, city light trails by Benjamin Chambon, bus driver by Marjan Blan, bus terminal by Alfandri Fitrahadi.
- `assets/img/screens/` are AVLS screenshots from the product deck. Vehicle numbers, registration plates, IMEIs and the signed-in user are blurred. Blur any new screenshot the same way before adding it.
- `assets/img/logo.png` is the supplied original. `logo-dark.png` is it with the white background removed (header, product sheets). `logo-light.png` has PRIME and EDGE lifted to light colours for dark backgrounds.

### Product pages

- The 14 ITMS product pages (TPMS, AFC, LED boards and so on) are generated from `build/products.py`: copy, theme colours, the animated illustration (`ANIM`) and the product illustration (`SHOT`). Edit that file and rebuild.
- **Real product photos:** save a photo as `assets/img/products/<slug>.webp` (for example `assets/img/products/tpms.webp`, transparent or dark background, about 1400 px wide) and rebuild. It replaces the illustration in that page's hero automatically.
- **New MTC buses:** to use photos of the new low-floor and electric MTC buses, add them under `assets/img/photos/` and replace the stock photos in the page sources. Use only photos you own or have permission to use.

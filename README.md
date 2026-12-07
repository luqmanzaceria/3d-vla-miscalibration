# Learning 3D-VLAs with Noisy Miscalibrated Data — project website

Project page for the CMU MSCV Capstone (16-621 / 16-622), Fall 2026.
Harshil Bhatia, Luqman Zaceria.

Plain static site: no build step, no dependencies to install. KaTeX is vendored in `assets/vendor/`; only the web fonts load from Google Fonts (with system fallbacks).

## Layout

```
index.html              all page content, one section per nav item
assets/css/style.css    styles
assets/js/main.js       renders the equations
assets/img/             figures (currently cropped from the poster at 200 dpi)
assets/docs/            poster and slides
assets/videos/          capstone video and its poster frame
.nojekyll               tells GitHub Pages to serve files as-is
```

## Preview locally

```
python3 -m http.server 8000
# open http://localhost:8000
```

## Live

https://luqmanzaceria.github.io/3d-vla-miscalibration/ (GitHub Pages from `main`, root). Push to `main` to update; the build takes about a minute.

## Publish on GitHub Pages (how it was set up)

1. Create an empty repository on GitHub (for example `3d-vla-miscalibration`).
2. Push this folder:
   ```
   git remote add origin git@github.com:<user>/3d-vla-miscalibration.git
   git push -u origin main
   ```
3. On GitHub: Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
4. The site appears at `https://<user>.github.io/3d-vla-miscalibration/`.

## WordPress

`python3 tools/wp_export.py` writes `wordpress_export/`: one HTML file per page of the MSCV capstone site, the files to upload to its media library, and a README with the steps.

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
assets/docs/            PDFs (poster, later: report and slides)
.nojekyll               tells GitHub Pages to serve files as-is
```

## Preview locally

```
python3 -m http.server 8000
# open http://localhost:8000
```

## Publish on GitHub Pages

1. Create an empty repository on GitHub (for example `3d-vla-miscalibration`).
2. Push this folder:
   ```
   git remote add origin git@github.com:<user>/3d-vla-miscalibration.git
   git push -u origin main
   ```
3. On GitHub: Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
4. The site appears at `https://<user>.github.io/3d-vla-miscalibration/`.

## Still to fill in

Search `index.html` for `TODO`. Sections with nothing in them yet are commented out rather than shown empty:

- Title links: report, code, video
- Analysis: figure for the C-token collapse
- Videos section
- Team: team name, photos (`assets/img/team/`), bios with background, expertise, responsibilities
- Documents: final report, final and midterm presentations
- Rollout clips and the original figure PNGs (the figures here are crops of the poster PDF)

## Capstone requirements checklist

| Requirement (Project Website Guidelines, §III)   | Section                              | Status  |
|--------------------------------------------------|--------------------------------------|---------|
| Project summary with problem image               | Abstract, Motivation                 | done    |
| Technical report: related work                   | Related Work, References             | done    |
| Technical report: methods and experiments        | Method, Experiments, Analysis        | done (poster level) |
| Media: videos                                    | Videos (commented out)               | to do   |
| Media: images                                    | figures throughout                   | done    |
| Team page: name, photo, bio per member           | Team                                 | names only |
| Documents: presentations, reports                | Documents                            | poster only |

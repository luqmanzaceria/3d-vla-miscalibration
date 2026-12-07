#!/usr/bin/env python3
"""Export the sections of index.html as WordPress-ready HTML for the MSCV capstone site
(https://mscvprojects.ri.cmu.edu/2026teamf8/), following the conventions already used there:
raw HTML in a "Custom HTML" block, inline styles only, equations as latex.codecogs.com SVG images,
figures in the site's media library.

    python3 tools/wp_export.py [--out wordpress_export] [--upload-base URL]

Output: one .html file per WordPress page, an upload_these/ folder with the figures and the poster,
and a README with the paste steps. The figure URLs assume the files are uploaded to the media
library in the month given by --upload-base (default: this month).
"""
import argparse, datetime, html, re, shutil, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://mscvprojects.ri.cmu.edu/2026teamf8"
PAGES = {   # output file -> (WordPress page id, page title on the site, sections of index.html, intro)
    "1_background_page21.html": (21, "Background", ["teaser", "abstract", "motivation"]),
    "2_method_page8.html": (8, "Our Contribution (menu: Current Work)", ["method"]),
    "3_results_page57.html": (57, "Results & Conclusions", ["experiments", "analysis", "limitations"]),
    "4_related_page6.html": (6, "Related Works", ["related", "references"]),
    "5_resources_page9.html": (9, "Resources (media and documents)", ["media", "documents", "bibtex"]),
    "6_team_page10.html": (10, "Team", ["team"]),
}
# Inline-style replica of assets/css/style.css. WordPress strips <style> blocks for site editors on a multisite,
# but keeps style attributes, so every rule the page needs is put on the element itself.
FONT = "font-family:'Noto Sans',Helvetica,Arial,sans-serif"
COLUMN = 'style="max-width:780px;margin:0 auto;padding:0 20px;%s;font-size:16px;line-height:1.6;color:#222;text-align:left"' % FONT
H2 = "font-size:1.6rem;font-weight:700;line-height:1.3;margin:52px 0 14px;%s;color:#222" % FONT
H3 = "font-size:1.15rem;font-weight:600;line-height:1.35;margin:30px 0 8px;%s;color:#222" % FONT
P = "margin:0 0 14px"
LIST = "margin:0 0 14px;padding-left:24px"
LI = "margin-bottom:4px"
LINK = "color:#1a6fb5;text-decoration:none"
BUTTON = "display:inline-block;background:#363636;color:#fff;padding:7px 20px;margin:0 3px 6px;border-radius:20px;font-size:0.95rem;text-decoration:none"
FIGURE = "margin:22px 0;text-align:center"
FIGIMG = "display:block;margin:0 auto;width:100%%;max-width:%s;height:auto"
CAPTION = "font-size:0.9rem;color:#555;margin:10px auto 0;max-width:640px;line-height:1.5"
TABLE = "border-collapse:collapse;margin:22px auto;font-size:0.95rem;border-top:2px solid #222;border-bottom:2px solid #222"
TCAP = "caption-side:bottom;font-size:0.9rem;color:#555;padding-top:8px"
TH = "padding:6px 22px;text-align:center;border-bottom:1px solid #222;font-weight:600"
TD = "padding:6px 22px;text-align:center"
TH1 = "padding:6px 22px 6px 8px;text-align:left;border-bottom:1px solid #222;font-weight:600"
TD1 = "padding:6px 22px 6px 8px;text-align:left"
TEAM = "display:flex;flex-wrap:wrap;gap:20px 60px"
MEMBER = "flex:1 1 280px"
PHOTO = "width:140px;height:140px;object-fit:cover;border-radius:50%;display:block"
PRE = "background:#f5f5f5;padding:16px 18px;font-family:Menlo,Consolas,'Courier New',monospace;font-size:0.85rem;line-height:1.5;overflow-x:auto;margin:0;color:#222"


def codecogs(tex, display):
    url = "https://latex.codecogs.com/svg.image?" + urllib.parse.quote(tex, safe="")
    alt = html.escape(tex, quote=True)
    if display:
        return ('<div style="margin:1.25rem 0;text-align:center"><img src="%s" style="max-width:100%%;height:auto" alt="%s"></div>' % (url, alt))
    return '<img src="%s" style="height:1.1em;vertical-align:middle" alt="%s">' % (url, alt)


def section(src, sid):
    m = re.search(r'<section id="%s">(.*?)</section>' % sid, src, re.S)
    if not m:
        raise SystemExit("section not found: " + sid)
    return m.group(1)


def convert(body, upload_base, drop_h2=False, abstract=False, first_h2_tight=False):
    b = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    b = re.sub(r'<div class="math" data-tex="(.*?)"></div>', lambda m: codecogs(html.unescape(m.group(1)), True), b)
    b = re.sub(r'<span class="tex" data-tex="(.*?)"></span>', lambda m: codecogs(html.unescape(m.group(1)), False), b)
    b = re.sub(r'src="assets/img/([^"]+)"', lambda m: 'src="%s/%s"' % (upload_base, m.group(1).rsplit("/", 1)[-1]), b)
    b = re.sub(r'(href|src|poster)="assets/(?:docs|videos)/([^"]+)"', lambda m: '%s="%s/%s"' % (m.group(1), upload_base, m.group(2)), b)
    if drop_h2:
        b = re.sub(r"<h2>.*?</h2>\s*", "", b, count=1)
    # team grid (processed first so its images keep the circle style)
    def team(m):
        inner = m.group(1)
        inner = inner.replace("<div>", '<div style="%s">' % MEMBER)
        inner = re.sub(r"<img ", '<img style="%s" ' % PHOTO, inner)
        inner = inner.replace("<h3>", '<h3 style="%s">' % H3.replace("margin:30px 0 8px", "margin:6px 0 4px"))
        return '<div style="%s">%s</div>' % (TEAM, inner)
    b = re.sub(r'<div class="team">(.*?)\n  </div>', team, b, flags=re.S)
    # figures
    b = re.sub(r'<figure(?: class="teaser")?>', '<figure style="%s">' % FIGURE, b)
    b = re.sub(r'<img ([^>]*?)style="max-width:(\d+)px"', lambda m: '<img %sstyle="%s"' % (m.group(1), FIGIMG % (m.group(2) + "px")), b)
    b = re.sub(r'<img (?![^>]*style=)', '<img style="%s" ' % (FIGIMG % "100%"), b)
    b = b.replace("<figcaption>", '<figcaption style="%s">' % CAPTION)
    # tables: first cell of each row is left-aligned
    b = re.sub(r"<tr>\s*<th>", '<tr><th style="%s">' % TH1, b)
    b = re.sub(r"<tr>\s*<td>", '<tr><td style="%s">' % TD1, b)
    b = b.replace("<table>", '<table style="%s">' % TABLE).replace("<caption>", '<caption style="%s">' % TCAP)
    b = b.replace("<th>", '<th style="%s">' % TH).replace("<td>", '<td style="%s">' % TD)
    # text
    h2 = H2 + (";text-align:center" if abstract else "")
    b = b.replace("<h2>", '<h2 style="%s">' % h2).replace("<h3>", '<h3 style="%s">' % H3)
    b = b.replace("<p>", '<p style="%s">' % (P + (";text-align:justify" if abstract else "")))
    b = b.replace("<ul>", '<ul style="%s">' % LIST).replace("<ol>", '<ol style="%s">' % LIST)
    b = b.replace('<ol class="refs">', '<ol style="%s;font-size:0.92rem">' % LIST)
    b = b.replace("<li>", '<li style="%s">' % LI)
    b = re.sub(r'<a href=', '<a style="%s" href=' % LINK, b)
    b = b.replace("<pre>", '<pre style="%s">' % PRE)
    if first_h2_tight:
        b = b.replace("margin:52px 0 14px", "margin:8px 0 14px", 1)
    b = re.sub(r"\n{3,}", "\n\n", b).strip()
    return b


def front_header(upload_base):
    return ('<p style="text-align:center;font-size:1.25rem;margin:0 0 6px">Harshil Bhatia, &nbsp;Luqman Zaceria</p>\n'
            '<p style="text-align:center;font-size:1.1rem;margin:0">Carnegie Mellon University</p>\n'
            '<p style="text-align:center;color:#666;margin:2px 0 22px">MSCV Capstone, Fall 2026</p>\n'
            '<p style="text-align:center;margin:0 0 10px">'
            '<a style="%s" href="%s/poster.pdf">Poster</a> <a style="%s" href="%s/fall2026-presentation.pptx">Slides</a> '
            '<a style="%s" href="%s/resources/">Video</a></p>' % (BUTTON, upload_base, BUTTON, upload_base, BUTTON, SITE))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "wordpress_export"))
    ap.add_argument("--upload-base", default="%s/wp-content/uploads/sites/150/%s" % (SITE, datetime.date.today().strftime("%Y/%m")))
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    src = (ROOT / "index.html").read_text()
    teaser = re.search(r'<figure class="teaser">.*?</figure>', src, re.S).group(0)
    files = {}
    for fname, (pid, title, sids) in PAGES.items():
        parts = []
        if pid == 21:
            parts.append(front_header(a.upload_base))
        for i, sid in enumerate(sids):
            if sid == "teaser":
                parts.append(convert(teaser, a.upload_base)); continue
            parts.append(convert(section(src, sid), a.upload_base, drop_h2=(len(sids) == 1), abstract=(sid == "abstract"),
                                 first_h2_tight=(i == 0 and sid != "teaser")))
        body = "<div %s>\n%s\n</div>\n" % (COLUMN, "\n\n".join(parts))
        (out / fname).write_text(body)
        files[fname] = (pid, title, len(body))
    up = out / "upload_these"; up.mkdir(exist_ok=True)
    for p in sorted(list((ROOT / "assets/img").glob("*.png")) + list((ROOT / "assets/img/rollouts").glob("*.gif")) + list((ROOT / "assets/docs").glob("*")) + list((ROOT / "assets/videos").glob("*"))):
        dst = up / p.name
        if dst.exists():
            dst.chmod(0o644); dst.unlink()
        shutil.copyfile(p, dst)
    readme = ["# WordPress export for %s" % SITE, "",
              "Each file is one page, styled to match the standalone site (index.html) with inline styles, because the",
              "WordPress editor keeps style attributes but drops <style> blocks and scripts.", "",
              "Figure and PDF links point at `%s/<file>`, where WordPress puts files uploaded this month." % a.upload_base,
              "If you upload in a different month, search-and-replace `/%s/` in the files." % "/".join(a.upload_base.rsplit("/", 2)[-2:]), "",
              "## Steps", "",
              "1. Media > Add New Media File: drag everything in `upload_these/` into the library. Keep the filenames.",
              "2. For each page below: Pages > open it > select all blocks (click into the content, Cmd+A twice) > Delete.",
              "3. Add a **Group** block. In its toolbar set Align to **Wide width** (this gives the 780 px reading column; without it the page is still fine, just narrower).",
              "4. Inside the group, add a **Custom HTML** block and paste the whole file. Click **Update**, then **View page**.",
              "5. Optional: rename the pages to match the content (for example Background -> Overview, Our Contribution -> Method). The menu follows the titles.", "",
              "| file | WordPress page | page id | edit link |", "|---|---|---|---|"]
    for fname, (pid, title, n) in files.items():
        readme.append("| %s | %s | %d | %s/wp-admin/post.php?post=%d&action=edit |" % (fname, title, pid, SITE, pid))
    readme += ["", "The capstone video (capstone-video.mp4, 23 MB) is embedded with a <video> tag. If the media library refuses a file that size, put the video on YouTube instead and replace the <video> element in 5_resources_page9.html with a YouTube embed block.",
               "Team (page 10): the photos are the ones already on the site (hosted on ri.cmu.edu), so nothing to upload; fill in Harshil's background where the file says TODO.",
               "", "Everything here was generated by `tools/wp_export.py` from `index.html`; re-run it after editing the site."]
    (out / "README.md").write_text("\n".join(readme) + "\n")
    print("wrote %d pages + %d uploads to %s" % (len(files), len(list(up.iterdir())), out))
    for fname, (pid, title, n) in files.items():
        print("  %-28s -> page %2d  %-40s %6d chars" % (fname, pid, title, n))


if __name__ == "__main__":
    main()

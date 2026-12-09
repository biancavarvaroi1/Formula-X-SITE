"""Temporary public visibility: only Bianca's Romanian preparation is offered.
Run after release extraction and other installers, before uploading Pages.
No database, account, or lesson content is deleted.
"""
from pathlib import Path
import re

SUBJECTS = [
    ("mate", "Matematică", "matematica"),
    ("bio", "Biologie", "biologie"),
    ("fizica", "Fizică", "fizica"),
    ("chimie", "Chimie", "chimie"),
    ("geo", "Geografie", "geografie"),
    ("logica", "Logică", "logica"),
]
NAMES = re.compile(r"Marius Benga|Theodora Opris|Ioana Voinea|Ilaria Grigoraș|Stelea Aida|Niță Daniela Georgiana", re.I)
MARKER = 'id="fx-temporary-mentor-visibility"'
CSS = '''
<style id="fx-temporary-mentor-visibility">
''' + ",\n".join(f"#view-{key} > :not(.fx-paused-subject)" for key, _, _ in SUBJECTS) + '''{display:none!important}
#sectiune-materii .card-mat:not([onclick="schimbaPagina('romana')"]) .subject-card-photo,
#sectiune-materii .card-mat:not([onclick="schimbaPagina('romana')"]) .subject-mentor-name,
.home-free-session-mentors span[hidden]{display:none!important}
.fx-paused-subject{max-width:900px;margin:40px auto;padding:32px 24px;text-align:center;background:#fff;border:1px solid #e2e8f0;border-radius:20px;color:#0f172a}
.fx-paused-subject a{display:inline-block;margin:12px 6px;padding:12px 18px;background:#0b2a5b;color:white;border-radius:12px;text-decoration:none;font-weight:700}
</style>
'''

def update_home(html):
    # Remove unavailable choices from deployed forms, including iOS native selects.
    for select_id in ("quick-subject", "free-session-mentor"):
        pattern = rf'(<select\b[^>]*\bid="{select_id}"[^>]*>)(.*?)(</select>)'
        def choices(m):
            body = re.sub(r'<option\b[^>]*>[^<]*</option>',
                          lambda o: "" if NAMES.search(o.group()) else o.group(), m[2])
            assert "Bianca Varvaroi" in body, f"Bianca option missing: {select_id}"
            return m[1] + body + m[3]
        html, n = re.subn(pattern, choices, html, flags=re.S)
        assert n == 1, f"Missing or duplicated {select_id}"
    html = re.sub(r'(<div class="home-free-session-mentors"[^>]*>)(.*?)(</div>)',
                  lambda m: m[1] + re.sub(r'<span\b[^>]*>[^<]*</span>',
                                         lambda s: "" if NAMES.search(s.group()) else s.group(), m[2]) + m[3],
                  html, flags=re.S)
    if MARKER not in html:
        for key, label, slug in SUBJECTS:
            start = f'<div id="view-{key}" class="page-view">'
            assert start in html, f"Missing subject view {key}"
            links = f'<a href="/materii/{slug}/">Vezi resursele și testele →</a>'
            if key == "mate":
                links += ' <a href="/lectii/matematica/progresii.html">Lecție gratuită: Progresii →</a>'
            notice = f'<section class="fx-paused-subject"><h1>{label} – BAC</h1><p>Înscrierile la pregătire pentru această materie sunt momentan indisponibile. Poți continua să folosești resursele și testele Formula X.</p>{links}</section>'
            html = html.replace(start, start + "\n" + notice, 1)
        assert "</head>" in html
        html = html.replace("</head>", CSS + "</head>", 1)
    html = html.replace("Rezervă o ședință gratuită de 30 de minute cu unul dintre mentorii Formula X.", "Rezervă o ședință gratuită de 30 de minute la Limba Română cu Bianca Varvaroi.")
    html = html.replace("🎥 Câte un Meet lunar gratuit la fiecare materie, în grupul WhatsApp", "🎥 Meet gratuit la Limba Română, în grupul WhatsApp")
    html = html.replace("Mentorii Formula X construiesc programele astfel încât pregătirea să fie clară și ușor de urmărit. Pe pagina fiecărei materii găsești informațiile disponibile despre program și mentor.", "În această perioadă, înscrierile la pregătire sunt disponibile pentru Limba Română, cu Bianca Varvaroi. Resursele și testele pentru celelalte materii rămân accesibile.")
    assert html.count('class="fx-paused-subject"') == 6
    assert 'id="view-romana"' in html
    return html

pages = [Path(p) for p in ("index.html", "chimie/index.html", "geografie/index.html", "economie/index.html", "filosofie/index.html", "grup/index.html", "assets/index.html", "chimie/PREVIEW-MARIUS.html")]
for page in pages:
    if page.exists():
        html = page.read_text(encoding="utf-8")
        if 'id="quick-subject"' not in html and 'id="view-romana"' not in html and page != Path("index.html"):
            print(f"Skip dedicated non-home page: {page}")
            continue
        page.write_text(update_home(html), encoding="utf-8")
        print(f"Public mentor visibility verified: {page}")

# Keep the free maths lesson usable, without advertising the paused mentor.
for page in Path(".").rglob("progresii.html"):
    if ".git" in page.parts or ".github" in page.parts:
        continue
    html = page.read_text(encoding="utf-8")
    updated = (html.replace("← Înapoi la Marius", "← Înapoi la Matematică")
                   .replace("Lecție gratuită · Marius Benga", "Lecție gratuită · Formula X")
                   .replace("Acesta este tipul de lucru urmărit la pregătirea cu Marius:", "Acesta este tipul de lucru urmărit în această lecție:")
                   .replace("Vezi programul lui Marius →", "Vezi resursele la Matematică →"))
    if updated != html:
        page.write_text(updated, encoding="utf-8")


# Mathematics library navigation: after release extraction and the existing visibility rules.
library_link = '<a id="fx-math-library-link" href="/matematica/" style="display:inline-block;background:#086f75;color:#fff;padding:12px 18px;border-radius:12px;text-decoration:none;font-weight:750;margin:8px 0">Biblioteca de Matematică · Intră în lecții →</a>'
home = Path("index.html")
html = home.read_text(encoding="utf-8")
if 'id="fx-math-library-link"' not in html:
    anchor = '<div id="view-mate" class="page-view">'
    pos = html.index('</section>', html.index(anchor)) 
    html = html[:pos] + library_link + html[pos:]
if 'id="fx-math-home-link"' not in html:
    anchor = '<section id="sectiune-materii"'
    pos = html.index(anchor)
    html = html[:pos] + '<section id="fx-math-home-link" style="max-width:1100px;margin:24px auto;padding:24px;background:#eaf5f5;border:1px solid #bddddd;border-radius:20px"><h2 style="margin:0 0 8px;color:#0e2446">Biblioteca de Matematică</h2><p style="color:#334155">Lecții pe capitole și profiluri, exemple rezolvate, exerciții și progres în contul tău Formula X.</p><a href="/matematica/" style="display:inline-block;background:#086f75;color:#fff;padding:12px 18px;border-radius:12px;text-decoration:none;font-weight:750">Deschide biblioteca →</a></section>' + html[pos:]
if 'id="fx-math-account-link"' not in html:
    anchor = '<div id="view-cont" class="page-view">'
    assert anchor in html
    html = html.replace(anchor, anchor+'<div id="fx-math-account-link" style="max-width:1050px;margin:20px auto;padding:16px;text-align:center"><a href="/matematica/" style="display:inline-block;background:#086f75;color:white;padding:12px 18px;border-radius:12px;text-decoration:none;font-weight:750">Lecțiile mele de Matematică →</a></div>',1)
home.write_text(html, encoding="utf-8")
page=Path("materii/matematica/index.html")
html=page.read_text(encoding="utf-8")
if 'id="fx-math-library-link"' not in html:
    pos=html.index("</main>") if "</main>" in html else html.index("</body>")
    html=html[:pos]+'<div style="max-width:1000px;margin:20px auto;padding:16px;text-align:center">'+library_link+'</div>'+html[pos:]
    page.write_text(html,encoding="utf-8")
assert Path("matematica/index.html").is_file()
print("Mathematics library links installed.")


# Library links are added after the release and mentor-visibility transformations.
# The content itself is stored privately in Supabase; only the navigation is public.
math_link = '<a id="fx-math-library-link" href="/matematica/" style="display:inline-block;margin:12px 6px;padding:13px 20px;background:#086f75;color:#fff;border-radius:12px;text-decoration:none;font-weight:800">Biblioteca de matematică · Lecții în cont →</a>'
home = Path("index.html")
html = home.read_text(encoding="utf-8")
if 'id="fx-math-library-link"' not in html:
    anchor = '<section class="fx-paused-subject"><h1>Matematică – BAC</h1>'
    assert anchor in html, "Mathematics public navigation missing"
    html = html.replace(anchor, anchor + math_link, 1)
if 'id="fx-math-account-link"' not in html:
    # Within the existing authenticated account view; a public visitor sees the library gate.
    anchor = '<section id="fx-account-hero"'
    if anchor in html:
        match = re.search(r'<section id="fx-account-hero"[^>]*>', html)
        assert match is not None
        link = '<a id="fx-math-account-link" href="/matematica/" style="display:inline-block;align-self:center;background:#ffdf91;color:#17263d;padding:12px 18px;border-radius:11px;text-decoration:none;font-weight:800">Matematică · Biblioteca de lecții →</a>'
        html = html[:match.end()] + link + html[match.end():]
home.write_text(html, encoding="utf-8")
for filename in ("materii/matematica/index.html", "cursuri/index.html"):
    page = Path(filename)
    if not page.exists():
        continue
    html = page.read_text(encoding="utf-8")
    if 'id="fx-math-library-link"' not in html:
        match = re.search(r'<main(?:\s[^>]*)?>', html, re.I)
        assert match, f"Missing main in {filename}"
        panel = '<section style="margin:14px auto;padding:16px;background:#eaf6f5;border:1px solid #b1d7d4;border-radius:13px;color:#17263d"><strong>Matematică · Biblioteca de lecții</strong><p style="margin:6px 0">Învață pe capitole, rezolvă exemple și salvează progresul în contul Formula X.</p>' + math_link + '</section>'
        html = html[:match.end()] + panel + html[match.end():]
        page.write_text(html, encoding="utf-8")
# Verify that the JavaScript parses in the deployment environment.
import subprocess, tempfile
math_page = Path("matematica/index.html").read_text(encoding="utf-8")
script = re.search(r'<script>\s*([\s\S]*?)</script>', math_page)
assert script and "fx_math_lessons_v1" in script[1] and "fx_math_progress_v1" in script[1]
with tempfile.NamedTemporaryFile(suffix=".js", mode="w", encoding="utf-8") as file:
    file.write(script[1])
    file.flush()
    subprocess.run(["node", "--check", file.name], check=True)
print("Formula X mathematics library navigation and JavaScript verified.")

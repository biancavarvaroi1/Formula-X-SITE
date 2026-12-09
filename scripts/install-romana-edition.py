"""Build the multi-subject Formula X edition. Keep all stored data and access rules."""
from pathlib import Path
import re, subprocess, tempfile

STYLE='<link rel="stylesheet" href="/assets/fx-editorial.css?v=4">'
HUB='/biblioteca/'
ROM='/biblioteca/romana/'
MATH='/matematica/'
def read(p): return Path(p).read_text(encoding='utf-8')
def write(p,s):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def decorate(s, classes):
    s=re.sub(r'<link\b[^>]*href="/assets/fx-editorial\.css(?:\?[^"]*)?"[^>]*>','',s)
    s=s.replace('</head>',STYLE+'</head>',1)
    def body(m):
        tag=m.group()
        if 'class="' in tag:
            return re.sub(r'class="([^"]*)"',lambda n:'class="'+n[1]+' '+classes+'"',tag,count=1)
        return tag[:-1]+' class="'+classes+'">'
    return re.sub(r'<body\b[^>]*>',body,s,count=1,flags=re.I)
def add_before(s,anchor,fragment):
    if anchor not in s: raise RuntimeError('Missing integration anchor: '+anchor)
    return s.replace(anchor,fragment+anchor,1)

# Existing editorial component layouts, with a coherent blue / gold system.
css=read('assets/fx-editorial.css')
colors={'#f8f6f2':'#f4f7fc','#fffdfa':'#ffffff','#342b32':'#10284d','#70646b':'#53677f','#70465a':'#173d83','#e4dcd8':'#d9e3f2','#f1e8eb':'#e7effd','#a68248':'#b28627','#efe5e8':'#edf3fc','#f0e9e4':'#e7effd','#faf7f5':'#f4f7fc','#f7f1ee':'#edf3fc','#826779':'#305c9e'}
for old,new in colors.items(): css=css.replace(old,new)
css+="""
/* Formula X BAC: shared subject navigation and mobile layout. */
.fx-bac .hero-banner-section{min-height:0!important;padding:clamp(28px,5vw,70px) 5%!important}
.fx-bac .hero-main-title{font-family:system-ui,sans-serif!important;line-height:1.08!important}
.fx-bac .hero-logo-img{width:100%;max-width:220px;max-height:220px;object-fit:contain}
.fx-bac .logo-frame-wrapper{max-width:250px;max-height:250px;margin:auto}
.fx-bac .logo-nav{font-family:system-ui,sans-serif!important;font-weight:850!important;color:#173d83!important}
.fx-bac #sectiune-materii .grid-5{grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr))!important}
.fx-bac .fx-quick-library{max-width:1100px;width:calc(100% - 32px);margin:24px auto}
.fx-bac .fx-header-auth-actions{min-width:0;flex-wrap:wrap}
.fx-bac .hero-cta-row button,.fx-bac .hero-cta-row a{min-height:44px}
.fx-subject-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.fx-subject-card{background:white;border:1px solid #d9e3f2;border-radius:20px;padding:clamp(20px,4vw,36px);display:flex;flex-direction:column;align-items:flex-start;gap:12px;min-width:0;box-shadow:0 10px 32px #10284d0a}
.fx-subject-card h2{margin:0;color:#10284d;font-size:clamp(22px,3vw,30px);line-height:1.2}
.fx-subject-card p{color:#53677f;margin:0;line-height:1.65}
.fx-subject-card .fx-editorial-btn{margin-top:auto;width:100%;box-sizing:border-box;text-align:center;padding:13px 15px;min-height:44px}
.fx-subject-card .fx-subject-icon{display:grid;place-items:center;width:52px;height:52px;background:#e7effd;border-radius:12px;color:#173d83;font-size:27px;font-weight:800}
.fx-subject-card .fx-demo{color:#173d83;font-size:14px;font-weight:650}
@media(max-width:700px){.fx-subject-grid{grid-template-columns:1fr}.fx-bac header:has(#main-nav){flex-wrap:wrap!important;gap:8px!important;padding:10px 12px!important}.fx-bac .logo-nav{font-size:20px!important;white-space:nowrap;max-width:70%}.fx-bac .fx-header-auth-actions{max-width:100%;margin-left:auto;justify-content:flex-end;gap:6px!important}.fx-bac .fx-header-auth-actions button{font-size:12px!important;padding:9px 10px!important;min-height:40px}.fx-bac .hero-banner-section{padding:24px 16px!important}.fx-bac .hero-logo-img{max-width:140px;max-height:140px}.fx-bac .logo-frame-wrapper{max-width:160px;max-height:160px}.fx-bac .hero-cta-row button{width:100%;margin:0!important}.fx-bac .hero-main-title{font-size:clamp(32px,8vw,44px)!important}}
"""
write('assets/fx-editorial.css',css)

# Use the original release homepage, rather than filtering its tests and profile data.
home=decorate(read('index.html'),'fx-editorial fx-bac')
home=re.sub(r'<title>[^<]*</title>','<title>Formula X | Pregătire BAC 2027, lecții și teste</title>',home,count=1)
home=home.replace('Formula potrivită pentru BAC.','Viitorul tău începe cu Formula X.')
home=home.replace('Program de Pregătire</span>','BAC 2027 · Pregătire online</span>')
home=re.sub(r'<div class="hero-subjects-list">[\s\S]*?</div>','<div class="hero-subjects-list">Pregătire pentru Bacalaureat · Lecții, teste și progres personalizat</div>',home,count=1)
nav=re.search(r'<nav id="main-nav">[\s\S]*?</nav>',home)
assert nav,'Missing main navigation'
nav_html=re.sub(r'<a\b[^>]*href="(?:/cursuri/|/biblioteca/)"[^>]*>[^<]*</a>','',nav.group())
nav_html=nav_html.replace('</nav>','<a href="/biblioteca/">Lecții</a></nav>')
home=home[:nav.start()]+nav_html+home[nav.end():]
home=home.replace("onclick=\"deruleazaLaElement(document.getElementById('sectiune-materii'))\"","onclick=\"location.href='/biblioteca/'\"",1).replace('DESCOPERĂ PROGRAMUL &rarr;','Descoperă lecțiile →',1)
shortcut='<section class="fx-quick-library"><div><strong>Biblioteca Formula X</strong><p>Alege Română sau Matematică. Lecțiile sunt organizate pe subiecte și capitole.</p></div><a class="fx-editorial-btn" href="/biblioteca/">Accesează lecțiile →</a></section>'
home=re.sub(r'<section id="fx-math-home-link"[^>]*>[\s\S]*?</section>', '',home)
home=add_before(home,'<section class="home-program-section"',shortcut)
home=re.sub(r'<div id="fx-math-account-link"[^>]*>[\s\S]*?</div>','',home)
anchor='<div id="view-cont" class="page-view">'
assert anchor in home
home=home.replace(anchor,anchor+'<div style="text-align:center;padding:16px"><a class="fx-editorial-btn" href="/biblioteca/">Lecțiile mele →</a></div>',1)
home=re.sub(r'<section class="light-card fx-course-library"[^>]*>[\s\S]*?</section>','<section class="fx-quick-library"><div><strong>Biblioteca de Română</strong><p>Subiecte, capitole și opere literare.</p></div><a class="fx-editorial-btn" href="/biblioteca/romana/">Accesează lecțiile de Română →</a></section>',home,count=1)
write('index.html',home)

# The original Romanian catalogue is preserved, including its access RPC.
roman=read('biblioteca/index.html')
assert "fx_lesson_catalog" in roman and "l.subject==='romana'" in roman
roman=roman.replace('fx-editorial.css?v=3','fx-editorial.css?v=4').replace('fx-editorial.css?v=2','fx-editorial.css?v=4')
roman=roman.replace('<nav aria-label="Navigare">','<nav aria-label="Navigare"><a href="/biblioteca/">Toate materiile</a>',1)
roman=roman.replace("cr('Bibliotecă',()=>nav())","cr('Română',()=>nav())")
write('biblioteca/romana/index.html',roman)
hub='''<!doctype html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Biblioteca BAC · Formula X</title><link rel="stylesheet" href="/assets/fx-editorial.css?v=4"></head><body class="fx-editorial">
<header class="fx-sitebar"><a href="/" class="fx-wordmark">Formula <b>X</b></a><nav aria-label="Navigare"><a href="/">Acasă</a><a href="/#teste">Teste BAC</a><a href="/#cont">Contul meu</a></nav></header>
<main class="fx-library-shell"><div class="fx-editorial-head"><div class="fx-kicker">BAC 2027 · Biblioteca Formula X</div><h1>Alege materia.</h1><p>Pregătește-te în ritmul tău. Alege disciplina și explorează lecțiile organizate pe subiecte și capitole.</p></div>
<div class="fx-subject-grid"><article class="fx-subject-card"><span class="fx-subject-icon" aria-hidden="true">Aa</span><h2>Limba și literatura română</h2><p>Opere literare, eseuri, scheme, texte argumentative și exerciții.</p><p>Profesor: Bianca Varvaroi</p><a class="fx-editorial-btn" href="/biblioteca/romana/">Accesează lecțiile pentru BAC la Română →</a></article>
<article class="fx-subject-card"><span class="fx-subject-icon" aria-hidden="true">∑</span><h2>Matematică</h2><p>Lecții pe profiluri și capitole, formule, exemple rezolvate și exerciții interactive.</p><a class="fx-editorial-btn" href="/matematica/">Accesează lecțiile pentru BAC la Matematică →</a><a class="fx-demo" href="/lectii/matematica/progresii.html">Lecție gratuită: Progresii →</a></article></div>
<p class="fx-lib-status">Materialele private se deschid conform drepturilor de acces ale contului tău Formula X.</p></main><footer class="fx-lib-footer">Formula X · Pregătire pentru Bacalaureat</footer></body></html>'''
write('biblioteca/index.html',hub)

# Keep the teacher's editor and redirect students to the subject selector.
s=decorate(read('cursuri/index.html'),'fx-editorial fx-course-editorial')
s=s.replace('<h2>Biblioteca de cursuri</h2>','<h2>Administrarea bibliotecii</h2><p><a href="/biblioteca/">Biblioteca elevilor →</a></p>')
if 'fx-library-redirect.js' not in s:s=s.replace('</body>','<script defer src="/assets/fx-library-redirect.js?v=1"></script></body>',1)
write('cursuri/index.html',s)

# Existing protected lessons keep their contents, authentication and RPCs.
for p in Path('lectii/romana').glob('*.html'):
    if p.name=='index.html':continue
    s=decorate(read(p),'fx-editorial fx-lesson-editorial')
    if 'id="fx-editorial-return"' not in s:
        s=re.sub(r'(<body\b[^>]*>)',lambda m:m[1]+'<div id="fx-editorial-return" class="fx-editorial-return"><a href="/biblioteca/romana/">← Biblioteca de Română</a></div>',s,count=1,flags=re.I)
    write(p,s)
write('lectii/romana/index.html','<!doctype html><html lang="ro"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/biblioteca/romana/"><title>Biblioteca de Română · Formula X</title></head><body><a href="/biblioteca/romana/">Accesează biblioteca de Română</a></body></html>')

# Keep current math preview entitlement until its database policies are reviewed.
s=decorate(read('matematica/index.html'),'fx-editorial fx-math')
s=s.replace('<nav><a href="/#cont">','<nav><a href="/biblioteca/">Toate materiile</a> · <a href="/#cont">',1)
s=s.replace("status('Această secțiune este momentan indisponibilă.');return","status('Biblioteca completă de matematică nu este încă activată pentru acest cont. Lecția gratuită este disponibilă mai jos.');return")
s=s.replace('</main>','<section class="panel"><h2>Lecție gratuită · Progresii</h2><p>Explorează un exemplu de lecție pentru BAC la matematică.</p><a class="btn" href="/lectii/matematica/progresii.html">Deschide lecția gratuită →</a></section></main>',1)
write('matematica/index.html',s)

# No redirects of other subjects or test archives; no database mutations.
for p in [Path('materii/romana/index.html'),*Path('teste/romana').rglob('*.html')]:
    if p.exists():write(p,decorate(read(p),'fx-editorial fx-resource-editorial'))
assert 'id="nav-mate"' in home and 'id="nav-teste"' in home
assert 'fxOriginalCategoryTests().filter' not in home and 'fxOriginalAllTests().filter' not in home
assert 'href="/biblioteca/romana/"' in hub and 'href="/matematica/"' in hub
assert Path('lectii/matematica/progresii.html').is_file()
for p in ('biblioteca/romana/index.html','matematica/index.html'):
    for js in re.findall(r'<script>\s*([\s\S]*?)</script>',read(p)):
        with tempfile.NamedTemporaryFile(suffix='.js',mode='w',encoding='utf-8') as f:
            f.write(js);f.flush();subprocess.run(['node','--check',f.name],check=True)
print('Multi-subject Formula X BAC edition: blue palette, two library entries, all test archives preserved.')

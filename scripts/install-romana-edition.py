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


# Final visual pass: a scrolling navy / gold landing page, without appointment
# booking or inactive mentors. Keep the existing views and test archive intact.
home=read('index.html')
nav=re.search(r'<nav id="main-nav">[\s\S]*?</nav>',home)
assert nav
nav_html=nav.group()
for key in ('romana','mate','bio','fizica','chimie','geo','logica'):
    nav_html=re.sub(r'<a\b[^>]*id="nav-'+key+r'"[^>]*>[\s\S]*?</a>','',nav_html)
# Keep navigation IDs for legacy view switching, but never display inactive links.
# The two lesson departments are reachable through the library.
home=home[:nav.start()]+nav_html+home[nav.end():]
start=home.index('<div id="view-acasa"')
end=home.index('<div id="view-teste"',start)
part=home[start:end]
hero=re.search(r'<section class="hero-banner-section"[^>]*>[\s\S]*?</section>',part)
assert hero
logo=re.search(r'<img\b[^>]*class="hero-logo-img"[^>]*>',hero.group())
assert logo
newhero='''<section class="hero-banner-section fx-premium-hero">
<div class="fx-premium-inner"><div class="fx-premium-logo">'''+logo.group()+'''</div>
<p class="fx-premium-kicker">BAC 2027</p>
<h1>Pregătire pentru BAC,<br><em>într-un singur loc.</em></h1>
<p class="fx-premium-intro">Lecții, explicații, exerciții și teste de antrenament. Pregătește-te în ritmul tău.</p>
<div class="fx-premium-actions"><a class="fx-gold-action" href="/biblioteca/">Accesează lecțiile →</a><button type="button" class="fx-outline-action" onclick="schimbaPagina('teste')">Teste BAC</button></div>
<a class="fx-scroll" href="#fx-home-lessons">Descoperă platforma ↓</a></div></section>'''
part=part[:hero.start()]+newhero+part[hero.end():]
# Keep old sections in place but inert so legacy scripts can still find their IDs.
for selector in (r'<section\b[^>]*id="sedinta-gratuita"[^>]*>',r'<section\b[^>]*id="sectiune-materii"[^>]*>',r'<section\b[^>]*class="home-program-section"[^>]*>'):
    part=re.sub(selector,lambda m:m.group()[:-1]+' hidden inert aria-hidden="true">',part,count=1)
part=re.sub(r'<section class="fx-quick-library">[\s\S]*?</section>','',part,count=1)
lessons='''<section id="fx-home-lessons" class="fx-premium-section"><div class="fx-section-label">BIBLIOTECA FORMULA X</div><h2>Învață pentru BAC.</h2><p>Alege materia și explorează lecțiile organizate pe capitole.</p><div class="fx-premium-subjects"><a href="/biblioteca/romana/"><span class="fx-subject-symbol" aria-hidden="true">Aa</span><strong>Română</strong><small>Accesează lecțiile →</small></a><a href="/matematica/"><span class="fx-subject-symbol" aria-hidden="true">√x</span><strong>Matematică</strong><small>Accesează lecțiile →</small></a></div><a class="fx-text-link" href="/#romana">Pregătire la Română · Bianca Varvaroi →</a></section>'''
part=part.replace('</section>', '</section>'+lessons,1)
part=part.replace('În grup vei găsi, pentru fiecare materie, câte un Meet lunar gratuit.','')
part=part.replace('Primești anunțuri, materiale și, pentru fiecare materie, acces la câte un Meet gratuit în fiecare lună.','Primești anunțuri, materiale și noutăți pentru BAC.')
home=home[:start]+part+home[end:]
# Keep legacy IDs present for JavaScript, but hide any old subject/footer links
# outside the test view. Never hide subject filter controls in the archive.
home=home.replace('</head>','<meta name="theme-color" content="#0b1b2e"><link rel="stylesheet" href="/assets/fx-premium.css?v=1"></head>',1)
write('index.html',home)
premium="""/* Formula X — restrained academic navy, pale blue and brushed gold. */
:root{--fx-navy:#0b1b2e;--fx-navy2:#142c45;--fx-gold-premium:#d9b66d;--fx-blue-light:#a8c9e6;--fx-ink:#142c45;--fx-accent:#244d76;--fx-paper:#f4f7fb;--fx-line:#d8e2ed;--fx-muted:#52657a}
.fx-bac header:has(#main-nav){background:#0b1b2e!important;color:#fff!important;border-bottom:1px solid #ffffff20!important}
.fx-bac .logo-nav{font-family:Georgia,serif!important;font-style:italic;font-weight:700!important;color:#f8f2e6!important;letter-spacing:-.03em}
.fx-bac #main-nav a,.fx-bac .mobile-menu-toggle{color:#eaf1fa!important}
.fx-bac #main-nav a.active{color:#d9b66d!important}
.fx-bac #main-nav.mobile-open{background:#10263d!important}
.fx-bac .fx-header-auth-actions button{background:#18344e!important;border:1px solid #a8c9e666!important;color:#fff!important;box-shadow:none!important}
.fx-bac #fx-header-logout{background:transparent!important;border-color:#d9b66d!important;color:#f4d28e!important}
.fx-bac #view-acasa{background:#0b1b2e!important;color:#eef3f8}
.fx-bac #view-acasa [hidden],.fx-bac #view-acasa #sedinta-gratuita,.fx-bac #view-acasa #sectiune-materii,.fx-bac #view-acasa .home-program-section{display:none!important}
.fx-bac .hero-banner-section.fx-premium-hero{display:block!important;position:relative;overflow:hidden;text-align:center;background:radial-gradient(ellipse at 12% 12%,#254b6b55,transparent 58%),linear-gradient(150deg,#10263b,#0b1b2e 75%)!important;border:0!important;border-bottom:1px solid #d9b66d45!important;min-height:0!important;padding:clamp(34px,6vw,80px) 5%!important;color:#fff!important}
.fx-premium-hero:before{content:"";position:absolute;inset:-240px -100px auto;height:450px;transform:rotate(-13deg);border-bottom:1px solid #d9b66d44;border-radius:50%;pointer-events:none}
.fx-premium-inner{position:relative;max-width:850px;margin:auto}
.fx-premium-logo{width:clamp(126px,27vw,200px);aspect-ratio:1;margin:0 auto 24px;border:2px solid #d9b66d;border-radius:50%;overflow:hidden;background:#fff}
.fx-premium-logo img.hero-logo-img{display:block;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;object-fit:cover!important;border-radius:50%;margin:0!important}
.fx-premium-kicker,.fx-section-label{font:650 12px/1.4 system-ui,sans-serif;letter-spacing:.18em;color:#d9b66d;text-transform:uppercase}
.fx-premium-hero h1{font:700 clamp(34px,6vw,64px)/1.12 Georgia,serif!important;letter-spacing:-.035em;color:#faf8f3!important;margin:17px auto!important;text-transform:none!important}
.fx-premium-hero h1 em{color:#e2bf7a;font-weight:600}
.fx-premium-intro{font-size:clamp(15px,2vw,19px);line-height:1.6;color:#c5d6e5;max-width:570px;margin:18px auto 26px}
.fx-premium-actions{display:flex;justify-content:center;flex-wrap:wrap;gap:12px}
.fx-gold-action,.fx-outline-action{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:12px 22px;border-radius:9px;font:650 15px/1.4 system-ui,sans-serif;text-decoration:none;cursor:pointer}
.fx-gold-action{background:#d9b66d;color:#10243a!important;border:1px solid #d9b66d}
.fx-outline-action{background:transparent;color:#e8f0fa;border:1px solid #a8c9e680}
.fx-scroll{display:inline-block;margin-top:27px;color:#a8c9e6!important;font-size:13px;text-decoration:none}
.fx-premium-section{max-width:1080px;margin:auto;padding:45px 5%;text-align:left}
.fx-premium-section h2{color:#faf8f3;font:700 clamp(28px,4vw,40px)/1.15 Georgia,serif;margin:10px 0}
.fx-premium-section p{color:#c5d6e5;line-height:1.65}
.fx-premium-subjects{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:23px 0}
.fx-premium-subjects a{display:flex;flex-direction:column;align-items:flex-start;gap:10px;background:linear-gradient(135deg,#19344e,#10253b);border:1px solid #a8c9e64a;border-radius:14px;padding:clamp(16px,4vw,28px);text-decoration:none;color:#f5f2eb;min-width:0}
.fx-premium-subjects a:hover{border-color:#d9b66d}
.fx-subject-symbol{color:#d9b66d;font:600 28px Georgia,serif}
.fx-premium-subjects strong{font:700 clamp(19px,4vw,29px)/1.15 Georgia,serif;overflow-wrap:anywhere}
.fx-premium-subjects small,.fx-text-link{color:#b4d2ec!important;font-size:13px;line-height:1.5}
.fx-bac #view-acasa .home-tests-promo,.fx-bac #view-acasa .home-social-section,.fx-bac #view-acasa .home-bac-section,.fx-bac #view-acasa .bac-countdown{background:#10263d!important;color:#eaf0f6!important;border-top:1px solid #ffffff14!important}
.fx-bac #view-acasa .home-tests-promo-wrap,.fx-bac #view-acasa .home-social-wrap,.fx-bac #view-acasa .home-bac-wrap{background:transparent!important;box-shadow:none!important}
.fx-bac #view-acasa .home-tests-promo h2,.fx-bac #view-acasa .home-tests-promo h2 span,.fx-bac #view-acasa .home-social-head h2,.fx-bac #view-acasa .home-bac-section h2,.fx-bac #view-acasa .home-bac-section h2 span,.fx-bac #view-acasa .bac-countdown h3{color:#f5f2eb!important}
.fx-bac #view-acasa .home-tests-promo p,.fx-bac #view-acasa .home-social-head p,.fx-bac #view-acasa .bac-countdown p{color:#c5d6e5!important}
.fx-bac #view-acasa .home-tests-promo-btn{background:#d9b66d!important;color:#10243a!important;border-color:#d9b66d!important}
.fx-bac #view-acasa .home-tests-promo-meta span{background:#17334d!important;color:#c5d6e5!important;border:1px solid #ffffff20!important}
.fx-bac #view-acasa .home-tests-promo a{color:#a8c9e6!important}
.fx-bac #view-acasa .fx-bac27-announcement{background:#17334d!important;border-block:1px solid #d9b66d40}
.fx-bac .seo-site-footer{background:#0b1b2e!important;color:#c5d6e5!important;border-top:1px solid #ffffff20!important}
.fx-bac .seo-site-footer a,.fx-bac .seo-site-footer strong{color:#a8c9e6!important}
.fx-sitebar,.fx-editorial.fx-math .top,.fx-course-editorial>header,.fx-resource-editorial .top{background:#0b1b2e!important;color:#fff!important;border-color:#d9b66d55!important}
.fx-sitebar a,.fx-editorial.fx-math .top a,.fx-course-editorial>header a,.fx-resource-editorial .top a{color:#eef3fa!important}
.fx-wordmark b,.fx-math .brand b{color:#d9b66d!important}
.fx-editorial .fx-editorial-head{border-color:#d9b66d80}
.fx-editorial .fx-subject-card{border-color:#d8e2ed;box-shadow:none}
.fx-editorial .fx-subject-card .fx-subject-icon{color:#244d76;background:#e6eff9}
.fx-editorial .fx-editorial-btn{background:#17334d;border-color:#17334d;color:#fff}
.fx-editorial .fx-editorial-btn:hover{background:#244d76}
@media(max-width:700px){.fx-bac header:has(#main-nav){gap:7px!important;padding:10px!important}.fx-bac .logo-nav{font-size:19px!important;flex:0 0 auto}.fx-bac .fx-header-auth-actions{gap:5px!important}.fx-bac .fx-header-auth-actions button{font-size:11px!important;padding:8px!important}.fx-premium-actions>*{flex:1;min-width:130px}.fx-premium-section{padding:30px 5%}.fx-premium-subjects{gap:10px}.fx-premium-subjects a{padding:14px 12px}.fx-premium-subjects small{font-size:12px}}
"""
write('assets/fx-premium.css',premium)
# Apply the same chrome to study surfaces without darkening long reading text.
for p in [Path('biblioteca/index.html'),Path('biblioteca/romana/index.html'),Path('matematica/index.html'),Path('cursuri/index.html'),*Path('lectii/romana').glob('*.html'),*Path('lectii/matematica').glob('*.html'),*Path('materii').glob('*/index.html'),*Path('teste').rglob('*.html')]:
    if not p.exists():continue
    page=read(p)
    if 'fx-premium.css' not in page and '</head>' in page:
        page=page.replace('</head>','<link rel="stylesheet" href="/assets/fx-premium.css?v=1"></head>',1)
        write(p,page)
# The math backend has its own existing preview-only policy; do not bypass it.
assert 'fx-home-lessons' in home and 'fx-premium-hero' in home
assert 'id="nav-teste"' in home and 'id="view-cont"' in home
assert 'id="sedinta-gratuita" class="home-free-session"' in home
print('Premium Formula X landing and shared navigation installed.')

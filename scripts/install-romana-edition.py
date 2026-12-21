"""Build the multi-subject Formula X edition. Keep all stored data and access rules."""
from pathlib import Path
import re, subprocess, tempfile, json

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
<article class="fx-subject-card"><span class="fx-subject-icon" aria-hidden="true">∑</span><h2>Matematică</h2><p>Lecții pe profiluri și capitole, formule, exemple rezolvate și exerciții interactive.</p><a class="fx-editorial-btn" href="/matematica/">Accesează lecțiile pentru BAC la Matematică →</a></article></div>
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


# Final public presentation: calm navy, restrained pale blue and gold.
# Keep lesson reading surfaces light; use the same navigation and typography.
from html import escape
theme = """
:root{--fx-paper:#f6f8fc;--fx-white:#fff;--fx-ink:#10243e;--fx-muted:#526781;--fx-accent:#193b65;--fx-line:#d8e2ee;--fx-soft:#eaf1f9;--fx-gold:#b68b43;--fx-navy:#0b1c31;--fx-navy2:#132d49;--fx-lightblue:#a8c6e2;--fx-goldlight:#dfbc76}
body.fx-editorial{background:var(--fx-paper)!important}
body.fx-bac{background:var(--fx-navy)!important}
.fx-editorial header:has(#main-nav),.fx-editorial .fx-sitebar,.fx-editorial.fx-math .top,.fx-editorial.fx-resource-editorial .top,.fx-course-editorial>header{background:#0b1c31!important;color:#f8fafc!important;border-bottom:1px solid #ffffff20!important;box-shadow:none!important}
.fx-editorial #main-nav a,.fx-editorial .logo-nav,.fx-editorial .mobile-menu-toggle,.fx-editorial .fx-sitebar a,.fx-editorial.fx-math .top a,.fx-editorial.fx-resource-editorial .top a,.fx-course-editorial>header a{color:#eef4fb!important}
.fx-editorial #main-nav a.active,.fx-editorial #main-nav a:hover,.fx-editorial .fx-sitebar a:hover,.fx-editorial .fx-wordmark b,.fx-editorial .brand b{color:#dfbc76!important}
.fx-editorial #main-nav.mobile-open{background:#10243b!important}
.fx-bac .logo-nav{font:700 italic clamp(20px,3vw,30px)/1 Georgia,serif!important;letter-spacing:-.02em!important}
.fx-bac .logo-nav b{color:#dfbc76}
.fx-editorial .fx-header-auth-actions button{background:#142c47!important;border:1px solid #91b3d066!important;color:#fff!important;box-shadow:none!important;border-radius:8px!important}
.fx-editorial .fx-header-auth-actions #fx-header-logout{background:transparent!important;color:#e5c181!important;border-color:#c49c5977!important}
.fx-bac #view-acasa{color:#eaf0f8;background:radial-gradient(ellipse at 18% 0%,#1d426358 0,transparent 34%),radial-gradient(ellipse at 100% 24%,#23466d40 0,transparent 38%),#0b1c31!important;overflow:hidden}
.fx-bac #view-acasa .fx-premium-hero{position:relative;display:flex;flex-direction:column;align-items:center;text-align:center;padding:clamp(34px,6vw,82px) 20px 34px!important;isolation:isolate;border:0!important;background:transparent!important;min-height:0!important;box-shadow:none!important}
.fx-premium-hero:before,.fx-premium-hero:after{content:"";position:absolute;z-index:-1;pointer-events:none;width:110%;height:100px;border-radius:50%;border-top:1px solid #b89a5c50;transform:rotate(-10deg);left:-10%;top:32px}
.fx-premium-hero:after{border-color:#9bbfdf30;transform:rotate(12deg);left:20%;top:180px}
.fx-premium-logo{width:clamp(112px,27vw,178px);aspect-ratio:1;border-radius:50%;border:1px solid #d5b373;padding:3px;object-fit:cover;background:#fff;display:block;margin:0 auto 20px;box-shadow:0 6px 24px #0002}
.fx-premium-kicker{display:inline-flex;align-items:center;gap:12px;color:#dfbc76;font-size:12px;letter-spacing:.18em;font-weight:650;text-transform:uppercase}
.fx-premium-kicker:before,.fx-premium-kicker:after{content:"";height:1px;width:28px;background:#cda66588}
.fx-bac .fx-premium-hero .hero-main-title{color:#f8fafc!important;font:700 clamp(34px,6vw,64px)/1.12 Georgia,serif!important;letter-spacing:-.035em!important;max-width:820px;margin:17px auto 12px!important;text-align:center}
.fx-premium-hero .hero-main-title em{display:block;color:#dfbc76;font-weight:700}
.fx-premium-hero p{color:#bfcfe0!important;font-size:clamp(15px,2vw,18px);line-height:1.6;max-width:610px;margin:0 auto}
.fx-premium-home-library{max-width:880px;margin:0 auto;padding:0 20px 40px}
.fx-premium-home-library h2{color:#eff5fc;font:700 23px/1.3 Georgia,serif;margin:0 0 15px}
.fx-premium-subjects{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.fx-premium-subject{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:10px;min-width:0;background:linear-gradient(145deg,#193a56,#12273f);border:1px solid #89b1d448;border-radius:16px;padding:22px 10px 19px;text-decoration:none!important;color:#fff!important;transition:border-color .15s,background .15s}
.fx-premium-subject:hover{border-color:#dfbc76;background:#1a3b57}
.fx-premium-subject svg{width:36px;height:36px;color:#dfbc76;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
.fx-premium-subject small{color:#b8cce1;font-size:10px;letter-spacing:.15em;font-weight:650}
.fx-premium-subject strong{font:700 clamp(19px,4.7vw,32px)/1.15 Georgia,serif;overflow-wrap:anywhere}
.fx-premium-subject span{color:#e3c184;font-size:13px;font-weight:650;margin-top:3px}
.fx-premium-actions{display:flex;flex-wrap:wrap;justify-content:center;gap:12px;padding:18px 0 0}
.fx-premium-actions a{display:inline-flex;justify-content:center;align-items:center;min-height:44px;padding:10px 20px;border-radius:8px;border:1px solid #9ab9d555;color:#e5edf7!important;font-size:14px;font-weight:650;text-decoration:none!important}
.fx-premium-actions a:first-child{background:#dfbc76;color:#10243e!important;border-color:#dfbc76}
.fx-bac #view-acasa :is(.home-tests-promo,.home-bac-section,.home-social-section,.bac-countdown){background:transparent!important;color:#eaf0f8!important;border:0!important;box-shadow:none!important}
.fx-bac #view-acasa :is(.home-tests-promo-wrap,.home-bac-wrap,.home-social-wrap,.bac-countdown){background:#122940!important;color:#edf3fa!important;border:1px solid #9ab9d533!important;border-radius:16px!important;box-shadow:none!important}
.fx-bac #view-acasa :is(.home-tests-promo,.home-social-section,.bac-countdown) :is(h2,h3,strong){color:#f4f7fb!important}
.fx-bac #view-acasa :is(.home-tests-promo,.home-social-section,.bac-countdown) :is(p,small){color:#c1d0df!important}
.fx-bac #view-acasa .home-tests-promo h2 span,.fx-bac #view-acasa .home-social-kicker,.fx-bac #view-acasa .bac-countdown-kicker{color:#dfbc76!important}
.fx-bac #view-acasa :is(.home-tests-promo-meta span,.bac-countdown-box,.home-social-card){background:#1b3650!important;border:1px solid #91b3d033!important;color:#f2f6fb!important;box-shadow:none!important}
.fx-bac #view-acasa .home-social-copy span{color:#c1d0df!important}
.fx-bac #view-acasa .home-tests-promo-btn{background:#dfbc76!important;border-color:#dfbc76!important;color:#11243b!important}
.fx-bac #view-acasa .seo-resource-link a{color:#b1d0ec!important}
.fx-bac .seo-site-footer,.fx-editorial .fx-lib-footer{background:#0b1c31!important;color:#b9c9dc!important;border-top:1px solid #a8c6e233!important}
.fx-bac .seo-site-footer a,.fx-bac .seo-site-footer strong{color:#e5edf8!important}
.fx-bac #view-acasa .fx-bac27-announcement{background:#142c47!important}
.fx-bac .fx-header-auth-actions{flex-wrap:nowrap!important;gap:5px!important;min-width:0}
.fx-bac header:has(#main-nav){max-width:100%;gap:8px!important}
.fx-editorial .fx-editorial-btn,.fx-editorial .btn,.fx-editorial .fxl-btn{border-radius:8px}
.fx-editorial .fx-editorial-head h1,.fx-editorial .fx-math .hero h1{letter-spacing:-.035em}
.fx-editorial .fx-subject-card{border-radius:14px;box-shadow:none}
.fx-editorial .fx-subject-icon{background:#e8f0f9!important;color:#193b65!important}
.fx-editorial.fx-catalog-home{background:#0b1c31!important}
.fx-catalog-home .fx-library-shell{color:#f1f5fb}
.fx-catalog-home .fx-editorial-head{border-color:#a8c6e233}
.fx-catalog-home .fx-editorial-head h1,.fx-catalog-home .fx-kicker{color:#dfbc76}
.fx-catalog-home .fx-editorial-head p,.fx-catalog-home .fx-lib-status{color:#bfd0e1}
.fx-catalog-home .fx-subject-card{background:#142c47;border-color:#a8c6e23b}
.fx-catalog-home .fx-subject-card h2{color:#f5f8fc}
.fx-catalog-home .fx-subject-card p{color:#bfd0e1}
.fx-catalog-home .fx-subject-card .fx-subject-icon{background:#1d3b58!important;color:#dfbc76!important}
.fx-catalog-home .fx-subject-card .fx-editorial-btn{background:#dfbc76;color:#10243e;border-color:#dfbc76}
.fx-catalog-home .fx-subject-card .fx-demo{color:#b7d1eb}
.fx-bac :is(#view-teste,#view-cont,#view-camera-studiu,#view-romana){background:#f6f8fc!important}
.fx-bac :is(.simple-tests-title-band,.fx-account-hero,.fx-study-hero,.romana-hero-banner){background:#eaf1f9!important;color:#10243e!important;border-color:#d8e2ee!important}
.fx-bac :is(.simple-tests-title-band,.fx-account-hero,.fx-study-hero,.romana-hero-banner) h1{color:#193b65!important}
.fx-bac #sedinta-gratuita,.fx-bac .btn-free-session-home,.fx-bac #sectiune-materii,.fx-bac #nav-bio,.fx-bac #nav-fizica,.fx-bac #nav-chimie,.fx-bac #nav-geo,.fx-bac #nav-logica{display:none!important}
@media(max-width:700px){.fx-bac header:has(#main-nav){padding:11px 12px!important;gap:6px!important}.fx-bac .logo-nav{font-size:clamp(17px,4.4vw,23px)!important;max-width:100%}.fx-bac .mobile-menu-toggle{padding:6px!important;min-width:36px}.fx-bac .fx-header-auth-actions button{font-size:11px!important;min-height:36px;padding:7px 8px!important}.fx-bac .fx-premium-hero{padding:28px 16px 27px!important}.fx-premium-home-library{padding:0 16px 30px}.fx-premium-subjects{gap:10px}.fx-premium-subject{padding:18px 8px 15px;gap:8px}.fx-premium-subject span{font-size:12px}.fx-premium-subject svg{width:30px;height:30px}.fx-premium-actions a{flex:1;padding:10px 8px}.fx-bac #view-acasa .home-bac-section{margin:0 auto}.fx-bac #view-acasa .home-tests-promo-wrap{margin:0 12px}}
@media(prefers-reduced-motion:reduce){.fx-premium-subject{transition:none}}
"""
css=read('assets/fx-editorial.css')+theme
write('assets/fx-editorial.css',css)

home=read('index.html')
# The source still contains legacy forms for admin operations; do not expose the free-session booking form.
home,n=re.subn(r'<section id="sedinta-gratuita"[^>]*>[\s\S]*?</section>','',home,count=1)
assert n==1,'Expected the legacy booking section'
home,n=re.subn(r'<section class="home-program-section"[^>]*>[\s\S]*?</section>','',home,count=1)
assert n==1,'Expected the legacy program section'
home=re.sub(r'<section id="sectiune-materii"[^>]*>[\s\S]*?</section>','',home,count=1)
home=re.sub(r'<section class="fx-quick-library"><div><strong>Biblioteca Formula X</strong>[\s\S]*?</section>','',home,count=1)
home=re.sub(r'<a id="nav-(?:romana|mate|bio|fizica|chimie|geo|logica)"[^>]*>',lambda m:m.group()[:-1]+' hidden inert aria-hidden="true">',home)
home=home.replace('onclick="schimbaPagina(\'acasa\')">FORMULA X</div>','onclick="schimbaPagina(\'acasa\')">FORMULA <b>X</b></div>',1)
home=home.replace('>Teste</a>','>Teste BAC</a>',1)
# Keep other subjects only in the BAC test archive, not in preparation navigation.
home=re.sub(r'<a href="#teste" onclick="deschideTesteMaterie\(event, \'(?:romana|mate|bio|fizica|chimie|geografie|logica)\'\)">[^<]*</a>','',home)
home=home.replace('<nav aria-label="Navigare Formula X">','<nav aria-label="Navigare Formula X"><a href="/biblioteca/">Lecții</a>',1)
home=home.replace('În grup vei găsi, pentru fiecare materie, câte un Meet lunar gratuit. ','')
home=home.replace('Primești anunțuri, materiale și, pentru fiecare materie, acces la câte un Meet gratuit în fiecare lună.','Primești anunțuri, materiale și noutăți pentru BAC.')
home=home.replace('În grup vei găsi, pentru fiecare materie, câte un Meet lunar gratuit.','')
home=home.replace('Lecțiile mele →','Lecțiile mele →')
hero="""<section class="hero-banner-section fx-premium-hero" aria-labelledby="fx-premium-title">
<img class="fx-premium-logo" src="WhatsApp Image 2026-08-25 at 11.35.35.jpeg" alt="Logo Formula X" width="178" height="178">
<div class="fx-premium-kicker">BAC 2027</div>
<h1 id="fx-premium-title" class="hero-main-title">Pregătire pentru BAC,<em>într-un singur loc.</em></h1>
<p>Lecții, explicații și exerciții pentru Bacalaureat. Învață organizat, în ritmul tău.</p></section>
<section class="fx-premium-home-library" id="lectii-bac" aria-label="Biblioteca de lecții">
<h2>Alege materia</h2><div class="fx-premium-subjects">
<a class="fx-premium-subject" href="/biblioteca/romana/"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 8c-5-4-10-4-14-2v20c5-2 10-1 14 2 4-3 9-4 14-2V6c-4-2-9-2-14 2v20"/></svg><small>LECȚII BAC</small><strong>Română</strong><span>Accesează lecțiile →</span></a>
<a class="fx-premium-subject" href="/matematica/"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M2 17h4l5 11 7-24h12M21 13l8 13m0-13-8 13"/></svg><small>LECȚII BAC</small><strong>Matematică</strong><span>Accesează lecțiile →</span></a>
</div><div class="fx-premium-actions"><a href="/#teste" onclick="schimbaPagina('teste');return false">Teste și bareme BAC →</a><a href="/preinscriere-bianca.html">Înscriere la Română</a></div></section>"""
home,n=re.subn(r'<section class="hero-banner-section"[^>]*>[\s\S]*?</section>',lambda _:hero,home,count=1)
assert n==1,'Missing original hero'
# Legacy subject routes should remain recoverable in the archive, not advertise paused courses.
home=home.replace("function schimbaPagina(pagina, actualizeazaURL = true) {","function schimbaPagina(pagina, actualizeazaURL = true) {\n    if (['bio','fizica','chimie','geo','logica'].includes(pagina)) pagina='teste';",1)
home=re.sub(r'<meta name="theme-color"[^>]*>','<meta name="theme-color" content="#0b1c31">',home,count=1)
home=home.replace('fx-editorial.css?v=4','fx-editorial.css?v=5')
assert 'id="fx-premium-title"' in home and 'id="sedinta-gratuita"' not in home
assert re.search(r'<a id="nav-bio"[^>]* hidden inert',home) and 'id="nav-teste"' in home
assert 'href="/biblioteca/romana/"' in hero and 'href="/matematica/"' in hero
write('index.html',home)

# Use the new design tokens on the public hub, the reading pages and archive.
p=Path('biblioteca/index.html')
write(p,read(p).replace('class="fx-editorial"','class="fx-editorial fx-catalog-home"',1).replace('fx-editorial.css?v=4','fx-editorial.css?v=5'))
# Keep math demo visible even for unauthenticated learners. The protected catalogue retains its existing entitlement.
p=Path('matematica/index.html')
math=read(p).replace('<title>Bibliotecă privată | Formula X</title>','<title>Lecții BAC la Matematică | Formula X</title>')
math=math.replace('<section class="hero" hidden>','<section class="hero">')
math=math.replace("document.querySelector('.hero').hidden=true;","",1)
math=math.replace('Biblioteca completă de matematică nu este încă activată pentru acest cont. Lecția gratuită este disponibilă mai jos.','Biblioteca completă este momentan în pregătire pentru elevi. Poți accesa lecția gratuită de mai jos.')
write(p,math)
# Apply the shared shell to all test and subject resource pages, without touching their tests.
for p in [*Path('teste').rglob('*.html'),*Path('materii').rglob('*.html'),*Path('modele-2027').rglob('*.html'),*Path('lectii/matematica').rglob('*.html')]:
    content=read(p)
    if 'fx-editorial.css' not in content and '</head>' in content and re.search(r'<body\b',content,re.I):
        content=decorate(content,'fx-editorial fx-resource-editorial')
    if 'fx-editorial.css?v=4' in content:content=content.replace('fx-editorial.css?v=4','fx-editorial.css?v=5')
    write(p,content)
for p in [Path('biblioteca/romana/index.html'),Path('matematica/index.html'),Path('cursuri/index.html'),*Path('lectii/romana').glob('*.html')]:
    content=read(p).replace('fx-editorial.css?v=4','fx-editorial.css?v=5')
    write(p,content)
assert 'fx-catalog-home' in read('biblioteca/index.html')
assert 'fx_lesson_catalog' in read('biblioteca/romana/index.html')
assert 'fx_math_lessons_v1' in read('matematica/index.html')
print('Formula X premium edition: vertical homepage, navy/gold theme, two lesson entries, BAC archive and no free-session booking.')


# Restore the public links on the next Pages build when a group opens.
SHOW_BIANCA_ENROLLMENT = False
if not SHOW_BIANCA_ENROLLMENT:
    # The release adds the campaign both as HTML and via a script on pageshow.
    # Preserve the form itself, the teacher portal and the Romanian lessons.
    for page in ('index.html', 'materii/romana/index.html', 'biblioteca/romana/index.html'):
        content = read(page)
        content = re.sub(r'<div id="fx-bianca-preinscrieri"[^>]*>.*?</div>', '', content, flags=re.S)
        content = re.sub(r'<script\b[^>]*\bsrc="/assets/fx-bianca-home-link\.js(?:\?[^"]*)?"[^>]*>\s*</script>', '', content)
        content = re.sub(r'<a\b[^>]*\bhref="/(?:preinscriere-bianca\.html|#romana)"[^>]*>[^<]*</a>', '', content)
        assert 'preinscriere-bianca.html' not in content and 'fx-bianca-home-link.js' not in content, page
        assert 'href="/#romana"' not in content and 'id="fx-bianca-preinscrieri"' not in content, page
        write(page, content)

# Auth-aware demonstration placement and contrast. The public lesson is not a
# repeated marketing banner and the private lesson permissions are unchanged.
home=read('index.html')
home=re.sub(r'<section\b[^>]*class="fx-ha-promo"[^>]*>[\s\S]*?</section>','',home,count=1)
home=re.sub(r'<section\b[^>]*id="marius-lectie-gratuita"[^>]*>[\s\S]*?</section>','',home,count=1)
home=re.sub(r'<a\b[^>]*href="/lectii/matematica/progresii\.html"[^>]*>[\s\S]*?</a>','<a href="/matematica/">Biblioteca de matematică →</a>',home)
write('index.html',home)

p=Path('matematica/index.html')
math=read(p)
# Show the demo in precisely one place, and only after confirming no session.
demo='<div id="fx-math-public-demo" class="fx-demo-inline" hidden><h3>Încearcă lecțiile gratuite</h3><p>Progresii aritmetice și geometrice</p><a class="btn secondary" href="/lectii/matematica/progresii.html">Deschide lecția →</a><p>Numere complexe</p><a class="btn secondary" href="/lectii/matematica/numere-complexe.html">Deschide lecția →</a></div>'
gate_end='id="retry">Am intrat în cont</button></section>'
assert gate_end in math
math=math.replace(gate_end,'id="retry">Am intrat în cont</button>'+demo+'</section>',1)
# A logged-in student without entitlement sees a normal lesson entry, not a
# promotional card. Other lessons still require the existing server permission.
access='<div id="fx-math-request" hidden><section class="panel"><h2>Lecții disponibile</h2><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/progresii.html"><strong>Progresii aritmetice și geometrice</strong><span>Deschide →</span></a><h3>Restul bibliotecii</h3><p>Pentru celelalte lecții ai nevoie de acces acordat de Formula X.</p><a class="btn" href="mailto:formulax05@gmail.com?subject=Solicitare%20acces%20-%20Matematica%20BAC">Solicită acces</a></section><section class="panel fx-grade9-panel" aria-labelledby="fx-grade9-heading"><h2 id="fx-grade9-heading" class="fx-grade9-heading">Clasa a IX-a <span class="fx-grade9-specialization">Matematică-informatică</span></h2><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/progresii-aritmetice.html"><strong>Progresii aritmetice</strong><span>Deschide →</span></a><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/progresii-geometrice.html"><strong>Progresii geometrice</strong><span>Deschide →</span></a><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/radicali.html"><strong>Radicali și calcule cu numere reale</strong><span>Deschide →</span></a><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/functia-gradul-I.html"><strong>Funcția de gradul I</strong><span>Deschide →</span></a><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/functia-gradul-II.html"><strong>Funcția de gradul al II-lea</strong><span>Deschide →</span></a></section><section class="panel fx-grade9-panel" aria-labelledby="fx-grade10-heading"><h2 id="fx-grade10-heading" class="fx-grade9-heading">Clasa a X-a <span class="fx-grade9-specialization">Matematică-informatică</span></h2><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/numere-complexe.html"><strong>Numere complexe</strong><span>Deschide →</span></a><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/logaritmi.html"><strong>Logaritmi – calcule și proprietăți</strong><span>Deschide →</span></a><a class="lessonlink fx-normal-lesson" href="/lectii/matematica/functii-proprietati-generale.html"><strong>Funcții – proprietăți generale</strong><span>Deschide →</span></a></section></div>'
assert '<section id="catalog" hidden>' in math
math=math.replace('<section id="catalog" hidden>',access+'<section id="catalog" hidden>',1)
math=math.replace("const clear=()=>{","const clear=()=>{$('fx-math-public-demo').hidden=true;$('fx-math-request').hidden=true;",1)
math=math.replace("const {data,error}=await sb.auth.getUser();if(ticket!==epoch)return;\nif(error||!data?.user||data.user.is_anonymous){status('');$('gate').hidden=false;return}", """const {data:sessionData,error:sessionError}=await sb.auth.getSession();if(ticket!==epoch)return;
if(sessionError)throw sessionError;
if(!sessionData?.session||sessionData.session.user?.is_anonymous){status('');$('gate').hidden=false;$('fx-math-public-demo').hidden=false;return}
const {data,error}=await sb.auth.getUser();if(ticket!==epoch)return;
if(error||!data?.user){status('Nu am putut verifica sesiunea. Reîncearcă.');$('gate').hidden=false;return}
if(data.user.is_anonymous){status('');$('gate').hidden=false;$('fx-math-public-demo').hidden=false;return}""",1)
old="clear();status('Biblioteca completă este momentan în pregătire pentru elevi. Poți accesa lecția gratuită de mai jos.');return"
assert old in math
math=math.replace(old,"status('');$('fx-math-request').hidden=false;return",1)
math=math.replace("if(!lessons.length){status('Biblioteca de matematică este momentan în previzualizare privată. Accesul elevilor nu este încă disponibil.');$('catalog').hidden=true;return;}","if(!lessons.length){status('');$('catalog').hidden=true;$('fx-math-request').hidden=false;return;}",1)
math=math.replace("if(r.error||!r.data){status('Lecția nu a putut fi deschisă.');return}","if(r.error||!r.data){status('Lecția nu a putut fi deschisă. Verifică dacă ai acces sau solicită acces echipei Formula X.');return}",1)
math=math.replace("if(event==='SIGNED_OUT'){++epoch;clear();status('');$('gate').hidden=false}else if(event==='SIGNED_IN'&&session?.user?.id!==user?.id){setTimeout(init,0)}","if(event==='SIGNED_OUT'){++epoch;clear();status('');$('gate').hidden=false;$('fx-math-public-demo').hidden=false}else if(event==='SIGNED_IN'&&session?.user?.id!==user?.id){$('fx-math-public-demo').hidden=true;$('gate').hidden=true;setTimeout(init,0)}",1)
assert math.count('id="fx-math-public-demo"')==1
assert "$('fx-math-public-demo').hidden=false" in math
assert "fxPrivatePreviewStaff" in math and "fx_math_lessons_v1" in math
assert 'Lecție gratuită · Progresii' not in math
write(p,math)

# Give the standalone lesson an ordinary title; no promotion at the end.
p=Path('lectii/matematica/progresii.html')
lesson=read(p).replace('Progresii — lecție gratuită Formula X','Progresii | Formula X')
lesson=re.sub(r'Lecție gratuită · (?:Marius Benga|Formula X)','Matematică · Formula X',lesson)
lesson=lesson.replace('Material demonstrativ Formula X · Matematică · Progresii aritmetice și geometrice.','Formula X · Matematică · Progresii aritmetice și geometrice.')
lesson=lesson.replace('← Înapoi la Matematică','← Biblioteca de matematică')
write(p,lesson)

# For signed-in Romanian readers, a public lesson is displayed like an ordinary
# accessible lesson. Only presentation changes, not the underlying permissions.
p=Path('biblioteca/romana/index.html')
roman=read(p)
roman=roman.replace("loaded=false,subject=''","loaded=false,signedIn=false,subject=''",1)
roman=roman.replace("core.catalogMarkup(list,'romana',staff)","core.catalogMarkup(list.map(l=>signedIn&&l.access?.state==='demo'?{...l,access:{...l.access,state:'active'}}:l),'romana',staff)",1)
roman=roman.replace("try{await core.linkAccount();const result=await core.rpc('fx_lesson_catalog');","try{const {data:{session}}=await core.sb().auth.getSession();if(id!==request)return;signedIn=!!session?.user&&!session.user.is_anonymous;await core.linkAccount();const result=await core.rpc('fx_lesson_catalog');",1)
roman=roman.replace('Catalogul complet nu s-a putut încărca. Poți deschide lecția demonstrativă.','Catalogul complet nu s-a putut încărca. Reîncearcă mai târziu.',1)
assert 'signedIn=false' in roman and "state:'active'" in roman
write(p,roman)

# One consistent palette: dark-on-light for study surfaces, light-on-navy for
# dark sections. Gold is an accent, never light text on pale blue or white.
contrast="""
.fx-editorial{--fx-ink:#10243e;--fx-accent:#193b65;--fx-muted:#455b73;--fx-line:#d0dce9;--fx-soft:#eaf1f9;--fx-gold:#805c24}
.fx-editorial .fx-demo-inline{border-top:1px solid #d0dce9;margin-top:22px;padding-top:18px}
.fx-editorial .fx-demo-inline h3,.fx-editorial .fx-normal-lesson{color:#193b65}
.fx-editorial .fx-demo-inline p,.fx-editorial #fx-math-request p{color:#455b73}
.fx-editorial .fx-normal-lesson{text-decoration:none;box-sizing:border-box;align-items:center;gap:12px}
.fx-editorial .fx-normal-lesson span{font-size:13px;font-weight:650;color:#193b65}
.fx-editorial #fx-math-request .fx-grade9-panel{margin-top:24px}
.fx-editorial #fx-math-request .fx-grade9-heading{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 12px;font-weight:700}
.fx-editorial #fx-math-request .fx-grade9-specialization{font-family:inherit;font-size:1em;font-weight:inherit;letter-spacing:0;color:#42617e}
.fx-editorial #fx-math-request .fx-grade9-specialization:before{content:"·";margin-right:12px;color:#a38b5d}
@media(max-width:480px){.fx-editorial #fx-math-request .fx-grade9-heading{flex-direction:column;align-items:flex-start;gap:5px}.fx-editorial #fx-math-request .fx-grade9-specialization:before{content:none}}
.fx-editorial .fx-math .fx-study-tab,.fx-math .fx-study-tab{color:#334d68!important;background:#eaf1f9!important}
.fx-math .fx-study-steps{background:#e2ebf5!important}
.fx-math .fx-study-tab[aria-pressed=true]{background:#193b65!important;color:#fff!important;border-color:#193b65!important}
.fx-math .fx-study-tab[aria-pressed=true] small{color:#e3edf8!important}
.fx-math .fx-study-step-number{background:#d6e5f4!important;color:#193b65!important}
.fx-math .fx-study-tab[aria-pressed=true] .fx-study-step-number{background:#d9b66d!important;color:#10243e!important}
.fx-math .fx-study-tab small,.fx-math .fx-source-note,.fx-math .fx-lesson-number{color:#455b73!important}
.fx-math .formula,.fx-math .worked,.fx-math .fx-formula-card,.fx-math .fx-more-theory,.fx-math .fx-lesson-row{background:#f3f7fc!important;color:#10243e!important;border-color:#d0dce9!important}
.fx-math .formula{border-left-color:#193b65!important}
.fx-math .fx-catalog-tree h2,.fx-math .fx-chapter-tile strong,.fx-math .fx-tile-arrow,.fx-math .fx-live-progress,.fx-math .worked strong,.fx-math summary{color:#193b65!important}
.fx-math .fx-chapter-tile{background:#fff!important;color:#10243e!important;border-color:#d0dce9!important}
.fx-math .btn{background:#193b65!important;color:#fff!important}
.fx-math .btn.secondary{background:#eaf1f9!important;color:#193b65!important}
.fx-math .answer{background:#eaf3ed!important;color:#24543a!important;border-left-color:#47765a!important}
.fx-math .warning{background:#fcf4e3!important;color:#634619!important}
.fx-math .quiz .correct{background:#e5f3ea!important;color:#24543a!important}
.fx-math .quiz .incorrect{background:#fcebe8!important;color:#8b332c!important}
.fx-bac #view-acasa .home-bac-head h2,.fx-bac #view-acasa .home-bac-head h2 span,.fx-bac #view-acasa .home-bac-head p{color:#edf4fc!important}
.fx-bac #view-acasa .home-bac-eyebrow,.fx-bac #view-acasa .home-bac-head h2 span{color:#e4c384!important}
.fx-bac #view-acasa .home-bac-highlight,.fx-bac #view-acasa .home-bac-row,.fx-bac #view-acasa .home-bac-calendar{background:#17334d!important;border-color:#a8c6e240!important}
.fx-bac #view-acasa .home-bac-highlight-date,.fx-bac #view-acasa .home-bac-date{color:#e4c384!important}
.fx-bac #view-acasa .home-bac-highlight-title,.fx-bac #view-acasa .home-bac-event,.fx-bac #view-acasa .home-bac-event strong,.fx-bac #view-acasa .home-bac-footer{color:#edf4fc!important}
.fx-bac #view-acasa .home-bac-row.is-written{background:#23445f!important;border-color:#d9b66d70!important}
.fx-bac #view-acasa .bac-countdown-box strong,.fx-bac #view-acasa .bac-countdown-box span{color:#f2f6fb!important}
.fx-bac #view-acasa .home-tests-promo-badge{background:#1b3650!important;color:#e4c384!important;border-color:#a8c6e240!important}
.fx-bac :is(#view-teste,#view-cont,#view-camera-studiu) .simple-tests-title-band :is(h1,h2,p,span){color:#193b65!important}
.fx-bac .fx-account-hero :is(h1,h2,p),.fx-bac .fx-study-hero :is(h1,h2,p){color:#193b65!important}
.fx-catalog-home .fx-subject-card .fx-subject-icon{color:#dfbc76!important}
.fx-editorial a:focus-visible,.fx-editorial button:focus-visible{outline:2px solid #3873ac;outline-offset:3px}
"""
write('assets/fx-editorial.css',read('assets/fx-editorial.css')+contrast)
# Bust the old stylesheet cache, including on iPhone.
for p in [Path('index.html'),Path('biblioteca/index.html'),Path('biblioteca/romana/index.html'),Path('matematica/index.html'),Path('cursuri/index.html'),*Path('lectii').rglob('*.html'),*Path('teste').rglob('*.html'),*Path('materii').rglob('*.html'),*Path('modele-2027').rglob('*.html')]:
    content=read(p)
    if 'fx-editorial.css?v=5' in content:write(p,content.replace('fx-editorial.css?v=5','fx-editorial.css?v=6'))
for p in ('matematica/index.html','biblioteca/romana/index.html'):
    for js in re.findall(r'<script>\s*([\s\S]*?)</script>',read(p)):
        with tempfile.NamedTemporaryFile(suffix='.js',mode='w',encoding='utf-8') as f:
            f.write(js);f.flush();subprocess.run(['node','--check',f.name],check=True)
assert '/lectii/matematica/progresii.html' not in read('biblioteca/index.html')
assert '/lectii/matematica/progresii.html' not in read('index.html')
print('Single signed-out demo, neutral signed-in lesson, protected access preserved, contrast fixes.')

# The Pages build also supports the release-archive version of the account page.
home = read('index.html')
delete_account_script = '<script defer src="/assets/fx-delete-account.js?v=1"></script>'
if delete_account_script not in home:
    assert 'id="fx-logout"' in home and '</body>' in home
    before, end, after = home.rpartition('</body>')
    write('index.html', before + delete_account_script + '\n' + end + after)


# Approved Mate-Info lessons. Only the authenticated shell goes into Pages.
grade10_lessons = [(3, 'ecuatii-irationale', 'Ecuații iraționale'),
    (3, 'ecuatii-exponentiale', 'Ecuații exponențiale'),
    (3, 'ecuatii-logaritmice', 'Ecuații logaritmice'),
    (4, 'principiile-numararii', 'Principiul adunării și principiul înmulțirii'),
    (4, 'factorialul-si-permutarile', 'Factorialul și permutările'),
    (4, 'aranjamente', 'Aranjamente'),
    (4, 'combinari', 'Combinări'),
    (4, 'binomul-lui-newton', 'Binomul lui Newton'),
    (4, 'probabilitati', 'Probabilități'),
    (4, 'procente-scumpiri-si-reduceri', 'Procente, scumpiri și reduceri'),
    (4, 'dobanda-simpla-si-dobanda-compusa', 'Dobânda simplă și dobânda compusă'),
    (5, 'distanta-si-mijlocul-segmentului', 'Distanța dintre două puncte și mijlocul unui segment')]
for _, slug, _ in grade10_lessons:
    write('lectii/matematica/' + slug + '.html',
          read('assets/fx-math-private-shell.html').replace('__FX_SLUG__', slug))

# Final authorization gate: deny by default, including direct lesson URLs.
p=Path('matematica/index.html')
math=read(p)
old_check=re.compile(r"const fxPrivatePreviewStaff=await sb\.from\('staff_accounts'\).*?(?=try\{const saved=localStorage)",re.S)
assert len(old_check.findall(math))==1, 'Expected exactly one old math authorization check'
math=old_check.sub("""const accessCheck=await sb.rpc('fx_math_access_status');if(ticket!==epoch)return;
const rights=accessCheck.error?null:accessCheck.data;
const accessPanel=$('fx-math-request');accessPanel.hidden=false;
for(const link of accessPanel.querySelectorAll('a.lessonlink')){if(['/lectii/matematica/progresii.html','/lectii/matematica/numere-complexe.html'].includes(link.getAttribute('href')))continue;if(!rights?.allowed){link.removeAttribute('href');link.setAttribute('aria-disabled','true');link.style.cursor='not-allowed';link.querySelector('span').textContent='🔒 Acces necesar';}}

// Check only the available slugs under the signed-in student's existing RLS.
const gradePanel=accessPanel.querySelector('[aria-labelledby="fx-grade10-heading"]');
if(gradePanel){
  const entries=__LESSONS__;
  const renderExtra=(available)=>{
    if(ticket!==epoch||!gradePanel.isConnected)return;
    for(const [exercise,title] of [[3,'Ecuații'],[4,'Combinatorică, probabilități și matematici financiare'],[5,'Geometrie analitică']]){
      const group=entries.filter(([n,slug])=>n===exercise&&(!available||available.has(slug)));
      if(!group.length)continue;
      const heading=document.createElement('h3');
      heading.textContent='Subiectul I · Exercițiul '+exercise+' · '+title;
      gradePanel.append(heading);
      for(const [,slug,name] of group){
        const link=document.createElement('a');
        link.className='lessonlink fx-normal-lesson';
        const label=document.createElement('strong'),action=document.createElement('span');
        label.textContent=name;
        if(available){link.href='/lectii/matematica/'+slug+'.html';action.textContent='Deschide →';}
        else {link.setAttribute('aria-disabled','true');link.style.cursor='not-allowed';action.textContent='🔒 Acces necesar';}
        link.append(label,action);gradePanel.append(link);
      }
    }
  };
  if(rights?.allowed){
    Promise.resolve(sb.from('fx_math_private_pages_v1').select('slug').in('slug',entries.map(e=>e[1])))
      .then(({data,error})=>{if(error)throw error;renderExtra(new Set(data.map(row=>row.slug)));})
      .catch(()=>{if(ticket===epoch&&gradePanel.isConnected)console.warn('Lecțiile suplimentare nu au putut fi verificate.');});
  }else renderExtra(null);
}
const requestIntro=accessPanel.querySelector('section');
if(rights?.allowed){for(const node of requestIntro.querySelectorAll('h3,p,a.btn'))node.hidden=true;}
if(rights?.admin){const adminLink=document.createElement('a');adminLink.className='btn';adminLink.href='/matematica/acces.html';adminLink.textContent='Administrează accesul elevilor';accessPanel.prepend(adminLink);}
if(!rights?.allowed){status(accessCheck.error?'Accesul nu a putut fi verificat. Lecțiile private rămân blocate.':'');return}
""",math,count=1)
math=math.replace('__LESSONS__',json.dumps(grade10_lessons,ensure_ascii=False),1)
# Restore anchor href on subsequent in-page login by resetting the DOM from its initial copy.
math=math.replace("const clear=()=>{","const fxMathRequestOriginal=$('fx-math-request').innerHTML;\nconst clear=()=>{$('fx-math-request').innerHTML=fxMathRequestOriginal;",1)
# Retain the standalone authorized lessons even when the legacy catalogue is empty/unavailable.
math=math.replace("if(ls.error||ps.error)throw Error('Biblioteca nu este încă activată sau nu poate fi încărcată. Reîncearcă mai târziu.');","if(ls.error||ps.error){status('');$('catalog').hidden=true;return;}",1)
# Keep the standalone list visible with the legacy catalogue. Hide it while reading a legacy lesson.
math=math.replace("status('');active=l;$('catalog').hidden=true;","status('');active=l;$('fx-math-request').hidden=true;$('catalog').hidden=true;",1)
# Legacy back function may be different between releases; restore list when returning to catalogue.
math=math.replace("function back(){","function back(){$('fx-math-request').hidden=false;",1)
assert "sb.rpc('fx_math_access_status')" in math
write(p,math)
# Replace standalone paid HTML with authenticated loader, never ship the protected body.
for p in Path('.').rglob('*.html'):
    if p.parent.name!='matematica' or p.parent.parent.name!='lectii' or p.name in ('progresii.html','numere-complexe.html'): continue
    if p.name=='index.html': continue
    write(p,read('assets/fx-math-private-shell.html').replace('__FX_SLUG__',p.stem))
for js in re.findall(r'<script>\s*([\s\S]*?)</script>',read('matematica/index.html')):
    with tempfile.NamedTemporaryFile(suffix='.js',mode='w',encoding='utf-8') as f:
        f.write(js);f.flush();subprocess.run(['node','--check',f.name],check=True)
print('Math access defaults to denied; direct paid lessons use the RLS-protected database.')

# Verify the new public exception without weakening the remaining protected routes.
assert '/lectii/matematica/numere-complexe.html' in read('matematica/index.html')
assert 'fx_math_private_pages_v1' not in read('lectii/matematica/numere-complexe.html')
for slug in ('progresii-aritmetice','progresii-geometrice','radicali','logaritmi'):
    assert 'fx_math_private_pages_v1' in read(f'lectii/matematica/{slug}.html')

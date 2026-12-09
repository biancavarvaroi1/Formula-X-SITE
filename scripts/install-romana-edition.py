"""Romanian-only public edition. Applied to Pages output, never to stored lesson data."""
from pathlib import Path
import re, subprocess, tempfile
STYLE='<link rel="stylesheet" href="/assets/fx-editorial.css?v=2">'
LIB='<a class="fx-editorial-btn" href="/biblioteca/">Deschide biblioteca →</a>'
SHORTCUT='<section class="fx-quick-library"><div><strong>Biblioteca de Română</strong><p>Opere, eseuri, scheme și exerciții, organizate pe genuri literare.</p></div>'+LIB+'</section>'
PRIVATE='<a class="fx-editorial-btn" id="fx-bianca-math-preview" href="/matematica/" hidden>Previzualizare privată · Matematică →</a>'
SUBJECTS={'mate','matematica','bio','biologie','fizica','chimie','geo','geografie','logica','istorie','informatica','economie','filosofie','psihologie','sociologie'}
def require_replace(s,a,b):
    if a not in s: raise RuntimeError("Missing integration anchor: "+a[:100])
    return s.replace(a,b,1)
def decorate(s, classes):
    if STYLE not in s: s=s.replace('</head>',STYLE+'</head>',1)
    def body(m):
        tag=m.group()
        if 'class="' in tag:
            return re.sub(r'class="([^"]*)"',lambda n:'class="'+n[1]+' '+classes+'"',tag,count=1)
        return tag[:-1]+' class="'+classes+'">'
    if not re.search(r'<body[^>]*\bfx-editorial\b',s): s=re.sub(r'<body\b[^>]*>',body,s,count=1,flags=re.I)
    return s
def strip_link(m):
    s=m.group()
    if any(re.search(r"(?:schimbaPagina\('|deschideTesteMaterie\(event, '|data-subject=\"|id=\"nav-)"+re.escape(k)+r"['\"]",s) for k in SUBJECTS):return ''
    return s
def homepage(s):
    if 'id="fx-romana-only-edition"' in s:return s
    s=decorate(s,'fx-editorial fx-romana-only')
    s=re.sub(r'<title>[^<]*</title>','<title>Formula X · Română pentru BAC 2027</title>',s,count=1)
    s=re.sub(r'(<meta name="description" content=")[^"]*(">)',r'\1Pregătire la Limba și literatura română cu Bianca Varvaroi. Lecții, eseuri, teste și progres personal pentru BAC 2027.\2',s,count=1)
    s=re.sub(r'<a\b[^>]*(?:id="nav-[^"]+"|onclick="deschideTesteMaterie[^"]+")[^>]*>[^<]*</a>',strip_link,s)
    s=require_replace(s,'<a id="nav-teste" onclick="schimbaPagina(\'teste\')">Teste</a>','<a href="/biblioteca/">Lecții</a><a id="nav-teste" onclick="schimbaPagina(\'teste\')">Teste BAC</a>')
    s=re.sub(r'<div class="hero-subjects-list">[\s\S]*?</div>','<div class="hero-subjects-list">Limba și literatura română · cu Bianca Varvaroi</div>',s,count=1)
    s=s.replace('Formula potrivită pentru BAC.','Româna, pe înțelesul tău.').replace('Program de Pregătire</span>','BAC 2027 · Pregătire online</span>')
    s=s.replace('DESCOPERĂ PROGRAMUL &rarr;','Descoperă pregătirea →').replace('TRIMITE O CERERE','Trimite o cerere').replace('ȘEDINȚĂ GRATUITĂ 30 MIN','Ședință gratuită')
    s=s.replace("onclick=\"deruleazaLaElement(document.getElementById('sectiune-materii'))\"","onclick=\"schimbaPagina('romana')\"")
    s=s.replace('În această perioadă, înscrierile la pregătire sunt disponibile pentru Limba Română, cu Bianca Varvaroi. Resursele și testele pentru celelalte materii rămân accesibile.','Pregătire pentru proba scrisă de Limba și literatura română, cu Bianca Varvaroi.')
    s=s.replace('Completezi formularul de înscriere pentru materia dorită, iar echipa Formula X revine cu detaliile de organizare.','Completezi formularul de înscriere la Română, iar Bianca revine cu detaliile de organizare.')
    s=s.replace('Alegi materia</h3>','Descoperi cursul</h3>').replace('Selectezi disciplina la care ai nevoie de sprijin și intri direct în programul mentorului.','Vezi cum sunt organizate lecțiile, materialele și ședințele de pregătire.')
    s=s.replace('Toate materiile disponibile','Limba și literatura română').replace('după materie, profil, an și sesiune','după profil, an și sesiune').replace('Toate materiile</option>','Română</option>')
    s=s.replace('Alege Materia</h2>','Profesorul tău</h2>')
    s=re.sub(r'<div class="card-mat[^"]*" onclick="schimbaPagina\(\'(?!romana\')([^\'"]+)\'\)">[\s\S]*?</div>', '',s)
    # The old installer creates redundant mathematics links; hide/remove their entire wrappers.
    s=re.sub(r'<section id="fx-math-home-link"[^>]*>[\s\S]*?</section>','',s)
    s=re.sub(r'<div id="fx-math-account-link"[^>]*>[\s\S]*?</div>','',s)
    s=re.sub(r'<a id="fx-math-(?:account|library)-link"[^>]*>[\s\S]*?</a>','',s)
    s=require_replace(s,'function schimbaPagina(pagina, actualizeazaURL = true) {','function schimbaPagina(pagina, actualizeazaURL = true) {\n    if (["mate","bio","fizica","chimie","geo","logica"].includes(pagina)) pagina="romana";')
    s=require_replace(s,'function testeDinCategoriaCurenta() {',"function testeDinCategoriaCurenta() { return fxOriginalCategoryTests().filter(t=>t?.materie==='romana'); }\n  function fxOriginalCategoryTests() {")
    s=require_replace(s,"const materieTinta = materiiPermise.has(materie) ? materie : 'toate';","const materieTinta = 'romana';")
    # Keep stored test history, but expose only Romanian tests in public and student workflows.
    s=require_replace(s,'function allTests() {',"function allTests() { return fxOriginalAllTests().filter(t=>t?.materie==='romana'); }\n  function fxOriginalAllTests() {")
    s=require_replace(s,'function bacSubjectBuckets(relevantTests) {',"function bacSubjectBuckets(relevantTests) { return fxOriginalBuckets(relevantTests).filter(b=>b.matter==='romana'); }\n  function fxOriginalBuckets(relevantTests) {")
    s=s.replace('Configurează profilul, specializarea și proba E.d, apoi urmărește separat progresul la cele trei probe scrise relevante pentru examenul de bacalaureat. Toată arhiva rămâne disponibilă, iar rezultatele tale sunt păstrate în cont.','Alege profilul tău și urmărește progresul la Limba și literatura română. Rezultatele tale sunt păstrate în cont.')
    # Hide optional subject UI but preserve its value and existing profile validation.
    # Do not mutate historical profile data or change required-field behavior.
    s=s.replace("return [main, spec, optional, profile.bac_year", "return [main, spec, profile.bac_year")
    s=s.replace('Toate testele din arhivă rămân vizibile;','Toate testele de Română din arhivă rămân vizibile;')
    s=s.replace('579 variante organizate pe materie, an și sesiune','Variante de Română organizate pe an și sesiune')
    # replace stale static lesson cards with the one authoritative catalog
    pat=r'<section class="light-card fx-course-library"[^>]*>[\s\S]*?</section>'
    s,n=re.subn(pat,SHORTCUT,s,count=1)
    if n==0:
        # Some release builds already use a different catalogue wrapper.
        # Keep its access logic intact and provide the canonical library shortcut.
        anchor='<div id="view-romana" class="page-view">'
        s=require_replace(s,anchor,anchor+SHORTCUT)
    s=require_replace(s,'<section class="home-program-section"',SHORTCUT+'<section class="home-program-section"')
    anchor='<section id="fx-account-hero" class="fx-account-hero" hidden>'
    s=require_replace(s,anchor,anchor+'<div class="fx-account-library-actions">'+LIB+PRIVATE+'</div>')
    s=s.replace('href="/modele-2027/"','href="/#teste"').replace('href="modele-2027/"','href="/#teste"').replace('href="teste/"','href="/teste/romana/"')
    s=s.replace('</head>','<style id="fx-romana-only-edition">#view-mate,#view-bio,#view-fizica,#view-chimie,#view-geo,#view-logica,#fx-math-home-link,#fx-math-account-link,#fx-math-library-link,.tests-subject-side-btn:not([data-subject="romana"]):not([data-subject="toate"]){display:none!important}.fx-account-library-actions{display:flex;flex-direction:column;gap:8px;align-items:flex-start}</style></head>',1)
    s=s.replace('</body>','<script defer src="/assets/fx-private-preview-nav.js?v=1"></script></body>',1)
    return s

# Canonical homepage, plus legacy full-home copies if they remain reachable.
p=Path('index.html');p.write_text(homepage(p.read_text(encoding='utf-8')),encoding='utf-8')
# Old student course URL becomes the organized library. Preserve the teacher administration route.
redirect='<!doctype html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={url}"><title>Formula X</title></head><body><p><a href="{url}">Continuă către Formula X</a></p></body></html>'
def redirect_page(p,url):
    p.write_text(redirect.format(url=url),encoding='utf-8')
# Only public subject pages are redirected; source and PDF files remain in the repo.
for root in SUBJECTS-{'mate','bio','geo','matematica'}:
    folder=Path(root)
    if folder.is_dir():
        for p in folder.rglob('*.html'):redirect_page(p,'/#romana')
for base in ('materii','teste','lectii'):
    for root in SUBJECTS:
        folder=Path(base)/root
        if folder.is_dir():
            for p in folder.rglob('*.html'):redirect_page(p,'/#teste' if base=='teste' else '/#romana')
for filename in ('teste/index.html','modele-2027/index.html','romana/index.html','assets/index.html','lectii/romana/index.html'):
    p=Path(filename)
    if p.exists():redirect_page(p,'/biblioteca/' if filename=='lectii/romana/index.html' else '/#teste' if filename.startswith(('teste','modele-2027')) else '/#romana')
# Preserve separate generic course editor for staff; its public catalogue is Romanian only.
p=Path('cursuri/index.html');s=p.read_text(encoding='utf-8')
s=re.sub(r'<select id="subject">[\s\S]*?</select>','<select id="subject"><option value="romana">Română</option></select>',s,count=1)
s=re.sub(r'<section style="margin:14px auto;padding:16px;background:#eaf6f5[^>]*>[\s\S]*?</section>','',s)
s=decorate(s,'fx-editorial fx-course-editorial')
s=s.replace('</body>','<script defer src="/assets/fx-library-redirect.js?v=1"></script></body>',1)
s=s.replace('<h2>Biblioteca de cursuri</h2>','<h2>Administrarea bibliotecii</h2><p><a href="/biblioteca/">Biblioteca elevilor →</a></p>')
p.write_text(s,encoding='utf-8')
# Unified appearance and direct return navigation for protected literature lessons.
for p in Path('lectii/romana').glob('*.html'):
    if p.name=='index.html':continue
    s=p.read_text(encoding='utf-8')
    s=decorate(s,'fx-editorial fx-lesson-editorial')
    if 'id="fx-editorial-return"' not in s:
        s=re.sub(r'(<body\b[^>]*>)',lambda m:m[1]+'<div id="fx-editorial-return" class="fx-editorial-return"><a href="/biblioteca/">← Biblioteca de lecții</a></div>',s,count=1,flags=re.I)
    p.write_text(s,encoding='utf-8')
# Also unify the actual mathematics page; it remains private and unlinked publicly.
p=Path('matematica/index.html');s=p.read_text(encoding='utf-8')
s=decorate(s,'fx-editorial fx-math')
s=s.replace('<nav><a href="/#cont">Contul meu</a> · <a href="/#teste">Teste BAC</a></nav>','<nav><a href="/biblioteca/">Biblioteca</a> · <a href="/#cont">Contul meu</a></nav>')
s=s.replace('Lecțiile sunt disponibile în contul Formula X. Folosește contul pe care îl ai deja sau creează unul.','Secțiunea este rezervată previzualizării private. Conectează-te cu contul de profesor autorizat.')
s=s.replace('Conectare / înregistrare','Conectare')
anchor="user=data.user;try{"
if 'fxPrivatePreviewStaff' not in s:
    assert anchor in s, 'Mathematics private-preview gate anchor missing'
    s=s.replace(anchor,"user=data.user;const fxPrivatePreviewStaff=await sb.from('staff_accounts').select('user_id,display_name,subject').eq('user_id',user.id).maybeSingle();if(ticket!==epoch)return;if(fxPrivatePreviewStaff.error||fxPrivatePreviewStaff.data?.subject!=='romana'||String(fxPrivatePreviewStaff.data?.display_name||'').trim().toLowerCase()!=='bianca varvaroi'){clear();status('Această secțiune este momentan indisponibilă.');return}try{",1)
s=s.replace('const a=el(\'section\',undefined,\'chapter\');append(a,\'div\',','const a=el(\'details\',undefined,\'chapter\');a.open=!!q;const summary=append(a,\'summary\');append(summary,\'div\',')
s=s.replace("append(a,'h3',list[0].chapter);append(a,'p',list.length+' lecții','note');","append(summary,'h3',list[0].chapter);append(summary,'p',list.length+' lecții','note');")
p.write_text(s,encoding='utf-8')
# Redirect the older dynamic models shortcut to the Romanian archive.
p=Path('assets/bac2027-link.js')
if p.exists():
    s=p.read_text(encoding='utf-8').replace("a.href='/modele-2027/';","a.href='/teste/romana/';").replace('toate testele BAC 2027','testele de Română').replace('Teste BAC 2027 — subiecte și bareme PDF','Teste de Română · subiecte și bareme PDF')
    p.write_text(s,encoding='utf-8')
# Keep the subject resource entry and Romanian test pages in the same visual palette.
for p in [Path('materii/romana/index.html'),*Path('teste/romana').rglob('*.html')]:
    if p.exists():
        s=decorate(p.read_text(encoding='utf-8'),'fx-editorial fx-resource-editorial')
        s=s.replace('Toate testele</a>','Teste de Română</a>')
        p.write_text(s,encoding='utf-8')
# The separate catalogue page uses the shared style and existing authorized catalogue API.
p=Path('biblioteca/index.html');s=p.read_text(encoding='utf-8').replace('fx-editorial.css?v=1','fx-editorial.css?v=2')
# Specific lyric/drama matches must precede generic "roman" (e.g. romantism).
s=s.replace('for(const [g,r] of rules)if(r.test(s))return g;','for(const [g,r] of [rules[2],rules[1],rules[0]])if(r.test(s))return g;')
p.write_text(s,encoding='utf-8')
# Do not link other subjects in sitemap; retain PDFs and code in source.
p=Path('sitemap.xml')
if p.exists():
    import xml.etree.ElementTree as ET
    tree=ET.parse(p);root=tree.getroot()
    for node in list(root):
        loc=next((x.text or '' for x in node if x.tag.endswith('loc')),'')
        parts=loc.split('://',1)[-1].split('/')[1:]
        if any(x in SUBJECTS for x in parts) or 'modele-2027' in parts:root.remove(node)
    tree.write(p,encoding='utf-8',xml_declaration=True)
# Syntax verification for the new independent browser scripts and page code.
home=Path('index.html').read_text(encoding='utf-8')
assert 'id="nav-mate"' not in home and 'id="nav-bio"' not in home and 'fxOriginalCategoryTests().filter' in home
assert 'fxOriginalAllTests().filter' in home and 'fxOriginalBuckets(relevantTests).filter' in home
assert 'fxPrivatePreviewStaff' in Path('matematica/index.html').read_text(encoding='utf-8')
assert 'href="/biblioteca/"' in home
for p in ('biblioteca/index.html','matematica/index.html'):
    s=Path(p).read_text(encoding='utf-8')
    scripts=re.findall(r'<script>\s*([\s\S]*?)</script>',s)
    for js in scripts:
        with tempfile.NamedTemporaryFile(suffix='.js',mode='w',encoding='utf-8') as f:
            f.write(js);f.flush();subprocess.run(['node','--check',f.name],check=True)
subprocess.run(['node','--check','assets/fx-private-preview-nav.js'],check=True)
print('Romanian-only public edition and shared library styles installed.')

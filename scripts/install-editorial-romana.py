"""Romanian-only public navigation, applied to the deployed copy after all installers.
Source archives and lesson authorization remain intact."""
from pathlib import Path
import re, subprocess, tempfile
ROOT=Path(".")
CSS='<link rel="stylesheet" href="/assets/fx-editorial.css?v=1">'
OTHER=r'mate|matematica|bio|biologie|fizica|chimie|geo|geografie|logica|istorie|economie|filosofie|informatica|psihologie|sociologie'
def theme(s, cls=""):
    if CSS not in s:
        s=re.sub(r'</head\s*>',CSS+'</head>',s,count=1,flags=re.I)
    def body(m):
        tag=m.group()
        if 'class=' in tag:
            return re.sub(r'class=(["\'])(.*?)\1',lambda n:'class='+n[1]+n[2]+' fx-editorial '+cls+n[1],tag,count=1) if 'fx-editorial' not in tag else tag
        return tag[:-1]+' class="fx-editorial '+cls+'">'
    return re.sub(r'<body\b[^>]*>',body,s,count=1,flags=re.I)
def replace_once(s, old, new, required=False):
    if old not in s:
        if required: raise AssertionError("Missing anchor: "+old[:100])
        return s
    return s.replace(old,new,1)
def write(p,s):
    p.write_text(s,encoding="utf-8")
def redirect(target):
    return '<!doctype html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url='+target+'"><title>Formula X</title></head><body><p><a href="'+target+'">Continuă pe Formula X</a></p></body></html>'
def shortcut(text="Biblioteca de lecții"):
    return '<div class="fx-quick-library"><div><strong>'+text+'</strong><p>Găsește materialele de Română, ordonate pe genuri literare.</p></div><a class="fx-editorial-btn" href="/biblioteca/">Deschide biblioteca →</a></div>'
home=Path("index.html")
s=home.read_text(encoding="utf-8")
s=theme(s,"fx-home")
# Remove public links, including earlier mathematics shortcuts. Private teacher link is separate.
s=re.sub(r'<section id="fx-math-home-link"[^>]*>[\s\S]*?</section>','',s)
s=re.sub(r'<div id="fx-math-account-link"[^>]*>[\s\S]*?</div>','',s)
s=re.sub(r'<a\b[^>]*\bid="fx-math-(?:account|library)-link"[^>]*>[\s\S]*?</a>','',s)
s=re.sub(r'<a\b[^>]*\bid="nav-(?:'+OTHER+r')"[^>]*>[\s\S]*?</a>','',s)
s=replace_once(s,'<a id="nav-teste" onclick="schimbaPagina(\'teste\')">Teste</a>','<a href="/biblioteca/">Lecții</a><a id="nav-teste" onclick="schimbaPagina(\'teste\')">Teste BAC</a>')
s=re.sub(r'(<div class="hero-subjects-list">)[\s\S]*?(</div>)',r'\1<span>Limba și literatura română · Bianca Varvaroi</span>\2',s,count=1)
s=re.sub(r'<div class="card-mat[^"]*"\s+onclick="schimbaPagina\(\'(?:'+OTHER+r')\'\)"[^>]*>[\s\S]*?</div>','',s)
s=re.sub(r'<a\b[^>]*onclick="deschideTesteMaterie\(event,\s*\'(?:'+OTHER+r')\'\)"[^>]*>[\s\S]*?</a>','',s)
s=re.sub(r'<button\b[^>]*class="tests-subject-side-btn[^"]*"[^>]*data-subject="(?:'+OTHER+r')"[^>]*>[\s\S]*?</button>','',s)
s=replace_once(s,"function schimbaPagina(pagina, actualizeazaURL = true) {","function schimbaPagina(pagina, actualizeazaURL = true) {\n    if (['mate','bio','fizica','chimie','geo','logica','matematica','biologie','geografie','istorie','economie','filosofie','informatica','psihologie','sociologie'].includes(pagina)) pagina='romana';")
# Filter at the catalog data boundary, including the account and study room.
s=replace_once(s,"if (modBibliotecaTeste === 'istoric') return TESTE_ANTRENAMENT.filter(test => Number(test.an) <= 2026);\n    return TESTE_ANTRENAMENT;","const romana = TESTE_ANTRENAMENT.filter(test => test.materie === 'romana');\n    if (modBibliotecaTeste === 'istoric') return romana.filter(test => Number(test.an) <= 2026);\n    return romana;",True)
s=replace_once(s,"return Array.isArray(TESTE_ANTRENAMENT) ? TESTE_ANTRENAMENT : [];","return Array.isArray(TESTE_ANTRENAMENT) ? TESTE_ANTRENAMENT.filter(t=>t?.materie==='romana') : [];",True)
s=re.sub(r'const materieTinta = materiiPermise\.has\(materie\) \? materie : \'toate\';',"const materieTinta = 'romana';",s)
# Keep profile settings and saved records, but report only the Romanian exam bucket.
s=re.sub(r",\s*\{ key:'ec', probe:'Proba E\.c', label:compulsoryLabel, matter:compulsoryMatter, tests:compulsory \},\s*\{ key:'ed', probe:'Proba E\.d', label:optionalLabel, matter:profile\.optional_subject \|\| '', tests:optional \}","",s,count=1)
# Text changes only, not the content of existing course lessons.
for a,b in [
("Formula potrivită pentru BAC.","Româna pentru BAC, explicată cu sens."),
("Alege Materia","Pregătire la Română"),
("În această perioadă, înscrierile la pregătire sunt disponibile pentru Limba Română, cu Bianca Varvaroi. Resursele și testele pentru celelalte materii rămân accesibile.","Pregătește-te la Limba și literatura română cu Bianca Varvaroi, prin lecții structurate, exerciții și feedback."),
("Alegi materia","Descoperi cursul"),
("Selectezi disciplina la care ai nevoie de sprijin și intri direct în programul mentorului.","Explorezi programul de Română și lecțiile disponibile."),
("Completezi formularul de înscriere pentru materia dorită, iar echipa Formula X revine cu detaliile de organizare.","Completezi formularul de înscriere, iar Bianca revine cu detaliile de organizare."),
("Toate materiile disponibile","Limba și literatura română"),
("după materie, profil, an și sesiune","după profil, an și sesiune"),
("În grup vei găsi, pentru fiecare materie, câte un Meet lunar gratuit.","În grup vei găsi informații despre întâlnirile gratuite de Română."),
("Configurează profilul, specializarea și proba E.d, apoi urmărește separat progresul la cele trei probe scrise relevante pentru examenul de bacalaureat.","Configurează profilul tău și urmărește progresul la Limba și literatura română."),
("Monitorizezi progresul pe fiecare probă","Monitorizezi progresul la Română"),
("Toate materiile","Română"),
("Schimbă materia, profilul, anul, sesiunea sau termenul de căutare.","Schimbă profilul, anul, sesiunea sau termenul de căutare.")
]:
    s=s.replace(a,b)
# The previous catalog on the presentation page duplicated the actual library.
s=re.sub(r'<section class="light-card fx-course-library"[^>]*>[\s\S]*?</section>',shortcut(),s,count=1)
s=replace_once(s,'<div id="view-cont" class="page-view">','<div id="view-cont" class="page-view">'+shortcut("Lecțiile mele de Română"),True)
# Make the primary learning action prominent without removing signup and free session.
s=replace_once(s,'<div class="hero-cta-row">','<div class="hero-cta-row"><a class="fx-editorial-btn" href="/biblioteca/">Biblioteca de lecții</a>')
# hide legacy alternative catalog/subject blocks without disturbing their JS handlers.
s=replace_once(s,'</head>','<style id="fx-romana-only">#view-mate,#view-bio,#view-fizica,#view-chimie,#view-geo,#view-logica,#fx-math-home-link,#fx-math-account-link,#fx-math-library-link{display:none!important}.fx-editorial .tests-subject-side-btn[data-subject]:not([data-subject="toate"]):not([data-subject="romana"]){display:none!important}</style></head>')
write(home,s)
assert 'href="/biblioteca/"' in s and 'id="nav-mate"' not in s
assert 'const romana = TESTE_ANTRENAMENT.filter(test => test.materie' in s
# One canonical catalog for students. Existing lesson content and RPCs are unchanged.
write(Path("lectii/romana/index.html"),redirect("/biblioteca/"))
# Keep legacy course administration usable for staff, hide other subjects in student catalog.
p=Path("cursuri/index.html")
if p.exists():
    c=theme(p.read_text(encoding="utf-8"))
    c=re.sub(r'<section style="margin:14px auto;padding:16px;background:#eaf6f5[^>]*>[\s\S]*?</section>','',c)
    c=re.sub(r'(<select id="subject"[^>]*>)[\s\S]*?(</select>)',r'\1<option value="romana">Română</option>\2',c,count=1)
    c=replace_once(c,'<section id="librarySection">','<section id="librarySection">'+shortcut())
    write(p,c)
# Keep direct Romanian tests and other pages reachable through a single navigation.
p=Path("teste/index.html")
if p.exists():write(p,redirect("/#teste"))
# Non-Romanian HTML resources remain in git, but deployed landing/variant pages redirect.
subjects=["matematica","biologie","fizica","chimie","geografie","logica","istorie","economie","filosofie","informatica","psihologie","sociologie"]
for name in subjects:
    for folder in (Path("materii")/name,Path("teste")/name,Path("lectii")/name,Path(name)):
        if not folder.is_dir() or folder==Path("matematica"):continue
        for p in folder.rglob("*.html"):
            write(p,redirect("/#romana"))
# Other public mirrors of the homepage must not show other subjects.
for filename in ("assets/index.html","chimie/PREVIEW-MARIUS.html","geografie/index.html","chimie/index.html","economie/index.html","filosofie/index.html"):
    p=Path(filename)
    if p.exists():write(p,redirect("/#romana"))
p=Path("modele-2027/index.html")
if p.exists():
    c=p.read_text(encoding="utf-8")
    c=re.sub(r'<section class="subject-group" data-group="(?!Română")[^"]+"[^>]*>[\s\S]*?</section>','',c)
    c=re.sub(r'(<select id="subject"[^>]*>)[\s\S]*?(</select>)',r'\1<option value="Română">Română</option>\2',c,count=1)
    c=c.replace('Alege materia și profilul','Alege profilul').replace('Ex.: mate-info, fizică, real, logică…','Ex.: real, uman').replace('🎓 15 categorii de materii','Limba și literatura română').replace('id="total">35','id="total">2')
    c=theme(c,"fx-models")
    write(p,c)
# No public teacher preview links. The existing staff-account gate controls this link.
p=Path("profesori/index.html")
c=p.read_text(encoding="utf-8")
anchor=re.search(r'<button\b[^>]*\bid=["\']logoutBtn["\'][^>]*>',c)
assert anchor,"Missing professor toolbar"
c=c[:anchor.start()]+'<a id="fx-math-private-link" href="/matematica/" class="btn btn-soft" hidden style="display:none">Matematică · previzualizare</a>'+c[anchor.start():]
c=c.replace("</body>",'<script src="/assets/fx-math-private-nav.js" defer></script></body>',1)
write(p,c)
# Uniform lesson page typography and reliable return link, without touching lesson logic.
for p in list(Path("lectii/romana").glob("*.html")) + [Path("cursuri/lectie.html")]:
    if p.name=="index.html" or not p.exists():continue
    c=theme(p.read_text(encoding="utf-8"),"fx-lesson-editorial")
    if 'class="fx-editorial-return"' not in c:
        c=re.sub(r'(<body\b[^>]*>)',r'\1<div class="fx-editorial-return"><a href="/biblioteca/">← Biblioteca de lecții</a></div>',c,count=1,flags=re.I)
    write(p,c)
p=Path("matematica/index.html")
c=theme(p.read_text(encoding="utf-8"),"fx-math")
# Deny the interface to other users before any lesson query; SQL RLS is still required.
c=replace_once(c,"user=data.user;try{","user=data.user;const staffCheck=await sb.from('staff_accounts').select('display_name,subject').eq('user_id',user.id).maybeSingle();if(ticket!==epoch)return;if(staffCheck.error||staffCheck.data?.subject!=='romana'||String(staffCheck.data?.display_name||'').trim().toLowerCase()!=='bianca varvaroi'){clear();status('Acces indisponibil.');return;}try{",True)
c=c.replace("Lecțiile sunt disponibile în contul Formula X. Folosește contul pe care îl ai deja sau creează unul.","Această bibliotecă este în previzualizare privată.")
c=c.replace('Conectare / înregistrare','Conectare')
# Compact expandable chapters, first chapter open; search expands all matches.
c=c.replace("const a=el('section',undefined,'chapter');","const a=el('details',undefined,'chapter');a.open=!!q||groups.values().next().value===list;const heading=el('summary');a.append(heading);")
c=c.replace("append(a,'div','Clasa a ","append(heading,'div','Clasa a ")
c=c.replace("append(a,'h3',list[0].chapter);append(a,'p',list.length+' lecții','note');","append(heading,'h3',list[0].chapter);append(heading,'p',list.length+' lecții','note');")
write(p,c)

# Apply the editorial styling to the other Roman­ian entry points.
for name in ("materii/romana/index.html","teste/romana/index.html","preinscriere-bianca.html"):
    p=Path(name)
    if p.exists():
        c=theme(p.read_text(encoding="utf-8"),"fx-resource")
        write(p,c)
# Remove unavailable subject landing pages from the public sitemap, but keep the
# original repository content and all student progress untouched.
p=Path("sitemap.xml")
if p.exists():
    c=p.read_text(encoding="utf-8")
    c=re.sub(r'<url>(?:(?!</url>)[\s\S])*?<loc>https://formula-x\.ro/(?:materii/|teste/|lectii/)?(?:'+OTHER+r')(?:/[^<]*)?</loc>[\s\S]*?</url>','',c)
    write(p,c)

# Check every modified page's inline JavaScript where executable (ignore JSON-LD).
for p in [home,Path("biblioteca/index.html"),Path("matematica/index.html")]:
    html=p.read_text(encoding="utf-8")
    for m in re.finditer(r'<script\b([^>]*)>([\s\S]*?)</script>',html,re.I):
        attrs=m[1].lower()
        if 'src=' in attrs or ('type=' in attrs and not re.search(r'type=["\'](?:text/javascript|application/javascript)["\']',attrs)):continue
        if not m[2].strip():continue
        with tempfile.NamedTemporaryFile(suffix=".js",mode="w",encoding="utf-8") as f:
            f.write(m[2]);f.flush();subprocess.run(["node","--check",f.name],check=True)
print("Editorial UI, Romanian-only navigation, private math gate and JavaScript syntax verified.")

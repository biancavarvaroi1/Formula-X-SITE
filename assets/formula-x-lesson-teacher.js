(() => {
  'use strict';
  const FX=window.FormulaXLessons,e=FX.esc;
  let ctx=null,catalog={lessons:[],grants:[]},request=0,activeTarget=null,loadError='';
  const feedback=(text,error=false)=>{
    const node=document.getElementById('fxlt-feedback');
    if(node){node.textContent=text;node.className=`fxlt-feedback ${error?'error':'success'}`;}
  };
  function errorMessage(error={}) {
    const code=String(error.code||''),message=String(error.message||'');
    if(code==='PGRST202'||code==='42883')return 'Administrarea accesului nu este încă activată în Supabase. Rulează fișierul de activare, apoi reîncarcă portalul.';
    if(/^(Elevul |Permisiunea |Închiderea |Grupa |Nu poți |Autentificare |Acces profesor |Nu am putut confirma accesul salvat\.)/.test(message))return message;
    if(code==='42501')return 'Contul conectat nu are permisiunea de a administra această lecție sau grupă. Verifică autentificarea în contul profesorului.';
    if(code==='23505')return 'Există deja o regulă de acces pentru această selecție. Reîmprospătează portalul și reîncearcă.';
    if(error instanceof TypeError||/fetch|network|connection/i.test(message))return 'Conexiunea a fost întreruptă. Verifică internetul, apoi reîncearcă salvarea.';
    return `Salvarea accesului nu a reușit.${/^[A-Z0-9]{5,10}$/.test(code)?` Cod eroare: ${code}.`:''} Reîmprospătează portalul și reîncearcă.`;
  }
  function groupReadiness(group) {
    const ids=new Set(ctx.members.filter(m=>m.group_id===group.id).map(m=>m.enrollment_id));
    const members=ctx.students.filter(s=>ids.has(s.id));
    const active=members.filter(s=>s.status==='activ'&&!s.archived_at).length;
    return `<section class="fxlt-inherited"><strong>Elevii grupei: ${active} activi din ${members.length}.</strong>${!group.active?'<p>Grupa este inactivă. Elevii nu primesc acces printr-o grupă inactivă.</p>':''}${!members.length?'<p>Grupa nu are elevi. Adaugă elevii din butonul „Elevi” al grupei.</p>':''}${active<members.length?'<p>Elevii cu statut Nou, Inactiv sau Eliminat nu primesc acces prin grupă. Verifică statutul în fișa fiecărui elev.</p>':''}<details><summary>Verifică elevii și emailurile grupei</summary><ul>${members.map(s=>`<li>${e(s.full_name)} · ${e(s.email||'Email lipsă')} · ${s.archived_at?'Eliminat':s.status==='activ'?'Activ':s.status==='nou'?'Nou':'Inactiv'}</li>`).join('')}</ul></details><p>Elevul trebuie să folosească un cont cu emailul confirmat, identic cu emailul din fișa sa.</p></section>`;
  }
  function localTime(iso){
    if(!iso)return '';
    const d=new Date(iso);if(!Number.isFinite(d.getTime()))return '';
    return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}T${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`;
  }
  function groupCount(slug){return catalog.grants.filter(g=>g.lesson_slug===slug && g.group_id && g.enabled && ctx.groups.some(x=>x.id===g.group_id&&x.active)).length;}

  // Bulk operations reuse the existing server-enforced permissions and never alter
  // unrelated rules. Mathematics currently has a library-wide administrator RPC.
  let bulkState=null;
  const bulkLabel={romana:'Română',matematica:'Matematică'};
  function openBulk(prefill=''){
    if(!ctx)return;
    const subjects=['romana','matematica'].filter(s=>ctx.staff.role==='admin'||ctx.staff.subject===s);
    const subject=subjects.includes(prefill)?prefill:subjects.includes(ctx.subject)?ctx.subject:subjects[0];
    if(!subject)return;
    bulkState={subject,type:'group',targets:new Set(),lessons:new Set(),busy:false,context:ctx};
    ctx.openModal('Gestionare acces la lecții', '<div id="fxlt-bulk"></div>', '<button class="btn btn-soft" data-fx-action="closeModal">Închide</button>');
    renderBulk();
  }
  function bulkEntities(){
    const b=bulkState;
    return (b.type==='group'?ctx.groups:ctx.students).filter(x=>x.subject===b.subject&&(b.type==='group'?x.active:!x.archived_at));
  }
  function bulkLessons(){return catalog.lessons.filter(l=>l.subject===bulkState.subject);}
  function bulkMath(){return bulkState.subject==='matematica';}
  function renderBulk(){
    const b=bulkState,node=document.getElementById('fxlt-bulk');if(!node||!ctx||!b)return;
    const subjects=['romana','matematica'].filter(s=>ctx.staff.role==='admin'||ctx.staff.subject===s);
    const math=bulkMath();
    node.innerHTML='<style>.fxbulk-list{max-height:250px;overflow:auto;border:1px solid #d5dce5;border-radius:12px;padding:8px}.fxbulk-list label{display:flex;align-items:flex-start;gap:8px;padding:9px;border-bottom:1px solid #e7eaf0;cursor:pointer}.fxbulk-list label:last-child{border:0}.fxbulk-list input[type=checkbox]{width:auto;margin:4px 0;flex:none}.fxbulk-list small{display:block;color:#546176;font-size:12px}.fxbulk-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}.fxbulk-row input{min-width:0;flex:1}.fxbulk-note{padding:10px 12px;border-radius:10px;background:#f2f5fa;color:#233854}.fxbulk-progress{white-space:pre-wrap;overflow-wrap:anywhere;max-height:240px;overflow:auto}.fxbulk-disabled{opacity:.65}</style>'
      +'<div class="field"><label>1. Materia</label><select id="fxbulk-subject">'+subjects.map(s=>'<option value="'+s+'" '+(b.subject===s?'selected':'')+'>'+bulkLabel[s]+'</option>').join('')+'</select></div>'
      +(math?'<p class="fxbulk-note"><strong>Matematică · biblioteca privată completă</strong><br>Accesul se acordă de administrator pentru întreaga bibliotecă, nu pentru o singură lecție. Lecțiile gratuite rămân gratuite. Pentru grupe, operația se aplică elevilor activi existenți în momentul salvării; elevii adăugați ulterior nu preiau automat acest drept.</p>':'<p class="fxbulk-note">Selectează una sau mai multe grupe ori mai mulți elevi și lecțiile dorite. Accesul pe grupă se transmite automat membrilor eligibili, inclusiv celor adăugați ulterior. Se modifică numai selecția ta.</p>')
      +'<div class="field"><label>2. Cui îi modifici accesul?</label><select id="fxbulk-type"><option value="group" '+(b.type==='group'?'selected':'')+'>Grupe</option><option value="student" '+(b.type==='student'?'selected':'')+'>Elevi individuali</option></select></div>'
      +'<div class="fxbulk-row"><input id="fxbulk-target-search" type="search" placeholder="Caută nume sau email" aria-label="Caută beneficiari"><button class="btn btn-soft btn-sm" data-fxbulk="all-targets">Selectează rezultatele</button><button class="btn btn-soft btn-sm" data-fxbulk="clear-targets">Deselectează</button></div><div class="fxbulk-list" id="fxbulk-targets"></div>'
      +(math?'':'<div class="field"><label>3. Lecțiile</label></div><div class="fxbulk-row"><input id="fxbulk-lesson-search" type="search" placeholder="Caută lecții, opere, capitole" aria-label="Caută lecții"><button class="btn btn-soft btn-sm" data-fxbulk="all-lessons">Selectează rezultatele</button><button class="btn btn-soft btn-sm" data-fxbulk="clear-lessons">Deselectează</button></div><div class="fxbulk-list" id="fxbulk-lessons"></div>')
      +'<div class="field"><label>'+ (math?'3.':'4.') +' Acțiune</label><select id="fxbulk-mode"><option value="enabled">Acordă acces</option><option value="disabled">Retrage accesul</option>'+(!math&&b.type==='student'?'<option value="inherit">Elimină excepția individuală (preia accesul grupei)</option>':'')+'</select></div>'
      +(math?'':'<div class="fxlt-dates" id="fxbulk-dates"><label>De la (opțional)<input id="fxbulk-start" type="datetime-local"></label><label>Până la (opțional)<input id="fxbulk-end" type="datetime-local"></label></div>')
      +'<p id="fxbulk-summary" class="fxbulk-note" aria-live="polite"></p><button class="btn btn-primary" data-fxbulk="apply">Aplică selecția</button><p id="fxbulk-status" class="fxbulk-progress" role="status" aria-live="polite"></p>';
    drawBulkLists();
  }
  function bulkFiltered(kind){
    const q=(document.getElementById('fxbulk-'+(kind==='targets'?'target':'lesson')+'-search')?.value||'').trim().toLocaleLowerCase('ro');
    return (kind==='targets'?bulkEntities():bulkLessons()).filter(x=>[x.title,x.name,x.full_name,x.email,x.slug].filter(Boolean).join(' ').toLocaleLowerCase('ro').includes(q));
  }
  function drawBulkLists(){
    const b=bulkState;if(!b)return;
    const t=document.getElementById('fxbulk-targets'),l=document.getElementById('fxbulk-lessons');if(!t)return;
    t.innerHTML=bulkFiltered('targets').map(x=>{
      const members=ctx.members.filter(m=>m.group_id===x.id);
      const active=ctx.students.filter(s=>members.some(m=>m.enrollment_id===s.id)&&s.status==='activ'&&!s.archived_at).length;
      const note=b.type==='group'?active+' elevi activi din '+members.length:(x.email||'Email lipsă')+' · '+(x.status==='activ'?'Activ':x.status||'Statut necunoscut');
      return '<label><input type="checkbox" data-fxbulk-target="'+e(x.id)+'" '+(b.targets.has(x.id)?'checked':'')+'><span>'+e(x.name||x.full_name)+'<small>'+e(note)+'</small></span></label>';
    }).join('')||'<p>Niciun rezultat.</p>';
    if(l)l.innerHTML=bulkFiltered('lessons').map(x=>{
      const states=[...b.targets].map(id=>grantFor(x.slug,b.type,id));
      const n=states.filter(g=>g?.enabled).length;
      return '<label><input type="checkbox" data-fxbulk-lesson="'+e(x.slug)+'" '+(b.lessons.has(x.slug)?'checked':'')+'><span>'+e(x.title)+'<small>'+e(x.enabled?'Lecție activă':'Lecție oprită global')+(states.length?' · Reguli directe permise: '+n+'/'+states.length:'')+'</small></span></label>';
    }).join('')||'<p>Nicio lecție găsită.</p>';
    updateBulkSummary();
  }
  function updateBulkSummary(){
    const b=bulkState,n=document.getElementById('fxbulk-summary');if(!b||!n)return;
    n.textContent=b.targets.size+' '+(b.type==='group'?'grupe':'elevi')+' selectați'+(bulkMath()?' · Biblioteca privată completă':' · '+b.lessons.size+' lecții · '+b.targets.size*b.lessons.size+' reguli selectate');
  }
  function bulkStatus(text){const n=document.getElementById('fxbulk-status');if(n)n.textContent=text;}
  async function applyBulk(){
    const b=bulkState;if(!ctx||!b||b.busy)return;
    const c=ctx,math=bulkMath(),mode=document.getElementById('fxbulk-mode').value;
    const targets=bulkEntities().filter(x=>b.targets.has(x.id));
    const selected=math?[]:bulkLessons().filter(x=>b.lessons.has(x.slug));
    if(!targets.length||(!math&&!selected.length)){bulkStatus('Selectează beneficiarii și lecțiile.');return;}
    if(!['enabled','disabled','inherit'].includes(mode)||mode==='inherit'&&(math||b.type!=='student'))return;
    const start=document.getElementById('fxbulk-start')?.value,end=document.getElementById('fxbulk-end')?.value;
    const startsAt=mode==='enabled'&&start?new Date(start).toISOString():null,endsAt=mode==='enabled'&&end?new Date(end).toISOString():null;
    if(startsAt&&endsAt&&startsAt>=endsAt){bulkStatus('Data de final trebuie să fie după început.');return;}
    if(math&&c.staff.role!=='admin'){bulkStatus('Numai administratorul poate modifica accesul la biblioteca de matematică.');return;}
    let emails=[],skipped=0;
    if(math){
      const ids=new Set(c.members.filter(m=>targets.some(g=>g.id===m.group_id)).map(m=>m.enrollment_id));
      const pupils=b.type==='student'?targets:c.students.filter(s=>ids.has(s.id)&&s.subject==='matematica'&&s.status==='activ'&&!s.archived_at);
      emails=[...new Set(pupils.map(s=>String(s.email||'').trim().toLowerCase()).filter(x=>/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(x)))];
      skipped=pupils.filter(s=>!String(s.email||'').trim()||!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(s.email).trim())).length;
      if(!emails.length){bulkStatus('Nu există emailuri valide în selecție.');return;}
    }
    const count=math?emails.length:targets.length;
    const details=math?count+' conturi la matematica privată':targets.length+' beneficiari × '+selected.length+' lecții';
    const action=mode==='enabled'?'Acordare':mode==='disabled'?'Retragere':'Eliminare excepții individuale';
    if(!confirm(action+' · '+details+'. Confirmi?'+(math&&mode==='disabled'?' Accesul la matematică al acestor conturi va fi retras indiferent de alte grupe.':'')))return;
    b.busy=true;
    const controls=[...document.querySelectorAll('#fxlt-bulk input,#fxlt-bulk select,#fxlt-bulk button')];controls.forEach(x=>x.disabled=true);
    let ok=0,fail=[],stopped=false;
    try{
      if(math){
        const {data,error}=await c.sb.rpc('fx_math_access_status');
        if(error||!data?.admin)throw error||new Error('Acces administrator necesar.');
      }
      const jobs=math?emails:targets;
      for(const x of jobs){
        if(ctx!==c||bulkState!==b||!document.getElementById('fxlt-bulk')){stopped=true;break;}
        const name=math?x:x.name||x.full_name;
        try{
          const result=math?await c.sb.rpc('fx_math_set_access',{p_email:x,p_allowed:mode==='enabled'}):await c.sb.rpc('fx_save_lesson_access',{p_target_type:b.type,p_target_id:x.id,p_rules:selected.map(l=>({slug:l.slug,mode,startsAt,endsAt}))});
          if(result.error)throw result.error;
          ok++;
        }catch(error){fail.push(name+': '+errorMessage(error));}
        bulkStatus('Procesate '+(ok+fail.length)+' din '+jobs.length+'…');
      }
      if(!math&&ctx===c)await refresh();
      if(bulkState===b){
        drawBulkLists();
        bulkStatus('Salvate: '+ok+'/'+count+(math?' conturi.':' beneficiari.')+(skipped?' Emailuri invalide omise: '+skipped+'.':'')+(stopped?' Operație întreruptă.':'')+(fail.length?'\nNereușite ('+fail.length+'):\n'+fail.join('\n'):''));
      }
    }catch(error){bulkStatus('Operația a fost oprită: '+errorMessage(error));}
    finally{b.busy=false;controls.forEach(x=>x.disabled=false);}
  }
  document.addEventListener('change',event=>{
    const el=event.target,b=bulkState;if(!b||b.busy||!el.closest('#fxlt-bulk'))return;
    if(el.id==='fxbulk-subject'){b.subject=el.value;b.targets.clear();b.lessons.clear();renderBulk();return;}
    if(el.id==='fxbulk-type'){b.type=el.value;b.targets.clear();renderBulk();return;}
    if(el.id==='fxbulk-mode'){const dates=document.getElementById('fxbulk-dates');if(dates)dates.hidden=el.value!=='enabled';return;}
    if(el.hasAttribute('data-fxbulk-target')){const id=el.dataset.fxbulkTarget;el.checked?b.targets.add(id):b.targets.delete(id);drawBulkLists();}
    if(el.hasAttribute('data-fxbulk-lesson')){const id=el.dataset.fxbulkLesson;el.checked?b.lessons.add(id):b.lessons.delete(id);updateBulkSummary();}
  });
  document.addEventListener('input',event=>{if(['fxbulk-target-search','fxbulk-lesson-search'].includes(event.target.id)&&bulkState&&!bulkState.busy)drawBulkLists();});
  document.addEventListener('click',event=>{
    const button=event.target.closest('[data-fxbulk]'),b=bulkState;if(!button||!b||b.busy)return;
    event.preventDefault();
    const action=button.dataset.fxbulk;
    if(action==='apply'){void applyBulk();return;}
    const kind=action.endsWith('targets')?'targets':'lessons';
    const set=b[kind];
    if(action.startsWith('clear'))set.clear();
    else if(action.startsWith('all'))bulkFiltered(kind).forEach(x=>set.add(kind==='targets'?x.id:x.slug));
    drawBulkLists();
  });

  function renderShortcuts(target) {
    const current = ctx;
    const sub = current.staff.role==='mentor' ? current.staff.subject : current.subject;
    const root = document.createElement('section');
    root.className='fxlt-inherited';
    root.id='fx-lesson-quick';
    root.style.cssText='border:1px solid #d3dfeb;border-radius:18px;background:#f7faff;color:#183558;padding:18px;margin:0 0 16px';
    const title=document.createElement('h3');
    title.textContent='Lecțiile mele';
    title.style.margin='0 0 12px';
    const controls=document.createElement('div');
    controls.style.cssText='display:flex;flex-wrap:wrap;gap:8px;align-items:center';
    const add=document.createElement('a');
    add.className='btn btn-primary';add.target='_blank';add.rel='noopener';
    add.href='/profesori/studio.html'+(sub?'?materie='+encodeURIComponent(sub):'');
    add.textContent='+ Lecție nouă';
    const reload=document.createElement('button');
    reload.className='btn btn-soft';reload.type='button';reload.textContent='Actualizează lista';
    reload.onclick=()=>refresh();
    const label=document.createElement('p');
    label.textContent='Pentru lecțiile create în Studio, folosește „Studio vizual” pe cardul lecției. Accesul elevilor se acordă separat.';
    controls.append(add,reload);
    root.append(title,controls,label);
    target.prepend(root);
    if((sub && sub!=='matematica')||!['admin','mentor'].includes(current.staff.role))return;
    if(current.staff.role==='mentor' && current.staff.subject!=='matematica')return;
    const more=document.createElement('details');
    const summary=document.createElement('summary');
    summary.textContent='Matematică · Editează paginile private';
    summary.style.cssText='cursor:pointer;font-weight:700;padding:10px 0';
    const note=document.createElement('p');
    note.setAttribute('role','status');
    note.textContent='Se verifică paginile disponibile…';
    more.append(summary,note);
    root.append(more);
    let loaded=false;
    more.addEventListener('toggle',async()=>{
      if(!more.open||loaded)return;
      loaded=true;
      try{
        const {data,error}=await current.sb.from('fx_math_private_pages_v1').select('slug');
        if(ctx!==current||!root.isConnected)return;
        if(error)throw error;
        const names={
  "ecuatii-irationale": "Ecuații iraționale",
  "ecuatii-exponentiale": "Ecuații exponențiale",
  "ecuatii-logaritmice": "Ecuații logaritmice",
  "principiile-numararii": "Principiul adunării și principiul înmulțirii",
  "factorialul-si-permutarile": "Factorialul și permutările",
  "aranjamente": "Aranjamente",
  "combinari": "Combinări",
  "binomul-lui-newton": "Binomul lui Newton",
  "probabilitati": "Probabilități",
  "procente-scumpiri-si-reduceri": "Procente, scumpiri și reduceri",
  "dobanda-simpla-si-dobanda-compusa": "Dobânda simplă și dobânda compusă",
  "distanta-si-mijlocul-segmentului": "Distanța dintre două puncte și mijlocul unui segment",
  "functia-gradul-I": "Funcția de gradul I",
  "functia-gradul-II": "Funcția de gradul al II-lea",
  "functii-proprietati-generale": "Funcții – proprietăți generale",
  "progresii-aritmetice": "Progresii aritmetice",
  "progresii-geometrice": "Progresii geometrice",
  "logaritmi": "Logaritmi",
  "radicali": "Radicali"
};
        const available=new Set((data||[]).map(x=>x.slug));
        const items=Object.entries(names).filter(([key])=>available.has(key));
        note.textContent=items.length?'Alege o lecție pentru a corecta titluri, explicații sau formule. Grilele programate și graficele rămân intacte.':'Nu ai pagini disponibile. Verifică importul și accesul contului la biblioteca de Matematică.';
        if(!items.length)return;
        const row=document.createElement('div');
        row.style.cssText='display:flex;flex-wrap:wrap;gap:10px;align-items:center';
        const choice=document.createElement('select');
        choice.setAttribute('aria-label','Alege pagina privată');
        choice.style.cssText='flex:1 1 245px;min-width:0;max-width:100%;font:16px system-ui;padding:12px;border:1px solid #c5d5e6;border-radius:10px;background:white;color:#183558';
        items.forEach(([key,name])=>choice.add(new Option(name,key)));
        const link=document.createElement('a');
        link.className='btn btn-primary';link.target='_blank';link.rel='noopener';link.textContent='Editează pagina';
        function sync(){link.href='/lectii/matematica/'+encodeURIComponent(choice.value)+'.html?editor=1';}
        choice.onchange=sync;sync();row.append(choice,link);more.append(row);
      }catch(_){note.textContent='Lista nu a putut fi încărcată. Închide și redeschide secțiunea pentru a reîncerca.';loaded=false;}
    });
  }
  function render(){
    const target=document.getElementById('fxlt-content');if(!target||!ctx)return;
    const lessons=catalog.lessons.filter(l=>!ctx.subject||ctx.subject===l.subject);
    const bulkLink='<div class="fxlt-inherited"><h3>Gestionare acces la lecții</h3><p>Acordă sau retrage accesul pentru mai multe grupe, elevi și lecții într-o singură operație.</p><button class="btn btn-primary" data-fxlt-action="bulk">Gestionează accesul în masă →</button></div>';
    const importLink='<p class="fxlt-inherited"><strong>Lecții BAC 2027 pregătite:</strong> <a class="btn btn-soft btn-sm" href="/profesori/importa-literatura.html" target="_blank" rel="noopener">Importă „Luceafărul” și „Plumb”</a> · O singură instalare SQL, apoi lecții noi direct din Studio.</p>';
    if(!lessons.length){target.innerHTML=bulkLink+importLink+'<div class="empty">Nu sunt încă lecții disponibile pentru materia selectată.</div>';renderShortcuts(target);return;}
    target.innerHTML=bulkLink+importLink+`<div class="fxlt-cards">${lessons.map(l=>`<article class="fxlt-card"><span class="badge">${l.enabled?'Deschisă pentru elevii cu acces':'Accesul elevilor este oprit'}</span><h3>${e(l.title)}</h3><p>${FX.lessons.some(x=>x.slug===l.slug)?'Eseul 1 și eseul 2<br>':''}${groupCount(l.slug)} grupe cu lecția selectată${l.ready?'':'<br>Materialul este în curs de activare.'}</p><div class="actions"><a class="btn btn-soft btn-sm" href="${FX.lessonUrl(l.slug)}" target="_blank" rel="noopener">Vezi lecția</a><a class="btn btn-primary btn-sm" href="${FX.lessonUrl(l.slug)+(FX.lessonUrl(l.slug).includes("?")?"&":"?")+"editor=1"}" target="_blank" rel="noopener">Editează lecția</a>${!['harap-alb','moara-cu-noroc','ultima-noapte','ion','baltagul'].includes(l.slug)?`<a class="btn btn-soft btn-sm" href="/profesori/studio.html?slug=${encodeURIComponent(l.slug)}" target="_blank" rel="noopener">Studio vizual</a>`:''}<button class="btn btn-soft btn-sm" data-fxlt-action="choose" data-fxlt-slug="${e(l.slug)}">Acordă acces</button><button class="btn ${l.enabled?'btn-danger':'btn-primary'} btn-sm" data-fxlt-action="publication" data-fxlt-slug="${e(l.slug)}" data-fxlt-enabled="${l.enabled?'false':'true'}">${l.enabled?'Oprește pentru toți elevii':'Redeschide pentru elevi'}</button></div></article>`).join('')}</div><p class="fxlt-inherited">Folosește „Acces la lecții” din fișa elevului sau a grupei. Blocarea individuală are prioritate față de accesul grupei; „Preia accesul grupei” elimină excepția individuală.</p>`;
    renderShortcuts(target);
  }
  async function refresh(){
    if(!ctx)return false;
    const current=++request;
    try{
      const {data,error}=await ctx.sb.rpc('fx_teacher_lesson_catalog');
      if(error)throw error;
      if(current!==request)return false;
      loadError='';catalog=data||{lessons:[],grants:[]};render();return true;
    }catch(error){
      if(current!==request)return false;
      catalog={lessons:[],grants:[]};
      loadError=errorMessage(error);
      const target=document.getElementById('fxlt-content');
      if(target)target.innerHTML=`<div class="empty">${e(loadError)} Elevii și grupele existente pot fi gestionate în continuare.</div>`;
      return false;
    }
  }
  function grantFor(slug,type,id){
    return catalog.grants.find(g=>g.lesson_slug===slug && (type==='group'?g.group_id===id:(g.enrollment_ids||[]).includes(id)));
  }
  function inherited(slug,id){
    const groupIds=ctx.members.filter(m=>m.enrollment_id===id).map(m=>m.group_id);
    const rows=catalog.grants.filter(g=>g.lesson_slug===slug && g.enabled && groupIds.includes(g.group_id));
    const names=rows.map(row=>ctx.groups.find(g=>g.id===row.group_id)?.name).filter(Boolean);
    return names.length?`Grupă cu lecția selectată: ${names.join(', ')}.`:'Lecția nu este selectată în grupele acestui elev.';
  }
  function showTarget(type,id,focusSlug){
    const entity=(type==='group'?ctx.groups:ctx.students).find(x=>x.id===id);if(!entity)return;
    const lessons=catalog.lessons.filter(l=>l.subject===entity.subject);
    activeTarget={type,id};
    const title=type==='group'?entity.name:entity.full_name;
    const body=`<p>${type==='group'?'Alege lecțiile disponibile întregii grupe. Elevii adăugați ulterior preiau automat acest acces.':'Acordă acces direct sau lasă elevul să preia accesul grupei. Emailul contului trebuie să coincidă cu emailul din fișa elevului.'}</p>${type==='group'?groupReadiness(entity):`<p class="fxlt-inherited">Cont elev: ${e(entity.email||'Completează emailul în fișa elevului.')}${entity.status!=='activ'||entity.archived_at?'<br>Înscrierea nu este activă. Pentru acces prin grupă este necesar statutul Activ.':''}</p>`}${lessons.map(l=>{
      const grant=grantFor(l.slug,type,id);
      const mode=grant?(grant.enabled?'enabled':'disabled'):(type==='student'?'inherit':'disabled');
      return `<section class="fxlt-rule" data-fxlt-rule="${e(l.slug)}"><h3>${e(l.title)}</h3>${focusSlug===l.slug?'<span class="badge">Lecția selectată</span>':''}<label class="fxlt-mode">Acces<select data-fxlt-mode><option value="enabled" ${mode==='enabled'?'selected':''}>Permite accesul</option><option value="disabled" ${mode==='disabled'?'selected':''}>Blochează accesul</option>${type==='student'?`<option value="inherit" ${mode==='inherit'?'selected':''}>Preia accesul grupei</option>`:''}</select></label><div class="fxlt-dates"><label>Se deschide la<input type="datetime-local" data-fxlt-start value="${e(localTime(grant?.starts_at))}"></label><label>Se închide la<input type="datetime-local" data-fxlt-end value="${e(localTime(grant?.ends_at))}"></label></div>${type==='student'?`<p class="fxlt-inherited">${e(inherited(l.slug,id))}</p>`:''}<div class="actions"><button class="btn btn-primary btn-sm" data-fxlt-action="now" data-fxlt-slug="${e(l.slug)}">Dă acces acum</button><button class="btn btn-danger btn-sm" data-fxlt-action="stop" data-fxlt-slug="${e(l.slug)}">Oprește accesul</button></div></section>`;
    }).join('')}<p class="fxlt-inherited">Fără dată de deschidere = acces imediat. Fără dată de închidere = acces fără termen. Orele folosesc fusul dispozitivului tău (${e(Intl.DateTimeFormat().resolvedOptions().timeZone)}).</p><div id="fxlt-feedback" class="fxlt-feedback" role="status"></div>`;
    ctx.openModal(`Acces la lecții · ${title}`,body,`<button class="btn btn-soft" data-fx-action="closeModal">Închide</button><button class="btn btn-primary" data-fxlt-action="save" ${lessons.length?'':'disabled'}>Salvează accesul</button>`);
    if(!lessons.length)feedback('Nu sunt încă lecții pentru această materie.',true);
  }
  async function openTarget(type,id,focusSlug){
    if(!ctx)return;
    if(!await refresh()){ctx.openModal('Acces la lecții',`<p>${e(loadError||'Reîncarcă portalul și verifică autentificarea.')}</p>`,'<button class="btn btn-soft" data-fx-action="closeModal">Închide</button>');return;}
    showTarget(type,id,focusSlug);
  }
  function choose(slug){
    const lesson=catalog.lessons.find(l=>l.slug===slug);if(!lesson)return;
    const groups=ctx.groups.filter(g=>g.subject===lesson.subject&&g.active);
    const students=ctx.students.filter(s=>s.subject===lesson.subject&&!s.archived_at);
    ctx.openModal(`Acordă acces · ${lesson.title}`,`<div class="field"><label>Grupă</label><select id="fxlt-group"><option value="">Alege grupa</option>${groups.map(g=>`<option value="${e(g.id)}">${e(g.name)}</option>`).join('')}</select></div><div class="field"><label>Sau elev individual</label><select id="fxlt-student"><option value="">Alege elevul</option>${students.map(s=>`<option value="${e(s.id)}">${e(s.full_name)} · ${e(s.email)}</option>`).join('')}</select></div><div id="fxlt-feedback" class="fxlt-feedback" role="status"></div>`,`<button class="btn btn-soft" data-fx-action="closeModal">Închide</button><button class="btn btn-primary" data-fxlt-action="target" data-fxlt-slug="${e(slug)}">Alege lecțiile și perioada</button>`);
  }
  function createLesson(){
    ctx.openModal('Creează o lecție', '<p>Poți crea o lecție vizuală cu imagini, repere, casete, pași și chestionare sau poți folosi editorul text simplu.</p><p><strong>Recomandat:</strong> Studio vizual îți arată lecția exact cum o va vedea elevul.</p>', '<a class="btn btn-primary" href="/profesori/studio.html" target="_blank" rel="noopener">✦ Creează în Studio</a><button class="btn btn-soft" data-fxlt-action="simple-create">Lecție doar text</button><button class="btn btn-soft" data-fx-action="closeModal">Închide</button>');
  }
  function createSimpleLesson(){
    const subjects={romana:'Română',matematica:'Matematică',biologie:'Biologie',chimie:'Chimie',fizica:'Fizică',geografie:'Geografie',logica:'Logică'};
    const options=Object.entries(subjects).filter(([id])=>ctx.staff.role==='admin'||ctx.staff.subject===id);
    ctx.openModal('Adaugă o lecție',`<div class="field"><label>Materia</label><select id="fxlt-new-subject">${options.map(([id,label])=>`<option value="${id}">${label}</option>`).join('')}</select></div><div class="field"><label>Titlu</label><input id="fxlt-new-title" maxlength="200" required></div><div class="field"><label>Descriere scurtă</label><input id="fxlt-new-summary"></div><div class="field"><label>Conținut</label><textarea id="fxlt-new-body" rows="10" required></textarea></div><p class="fxlt-inherited">După salvare, alegi elevii sau grupele care primesc acces.</p><div id="fxlt-feedback" class="fxlt-feedback" role="status"></div>`,`<a class="btn btn-primary" href="/profesori/studio.html" target="_blank" rel="noopener">Deschide Studio vizual · recomandat</a><button class="btn btn-soft" data-fx-action="closeModal">Renunță</button><button class="btn btn-primary" data-fxlt-action="create-save">Salvează lecția text simplu</button>`);
  }
  function collectRules(){
    return [...document.querySelectorAll('[data-fxlt-rule]')].map(node=>{
      const mode=node.querySelector('[data-fxlt-mode]').value;
      const start=node.querySelector('[data-fxlt-start]').value,end=node.querySelector('[data-fxlt-end]').value;
      const startsAt=start?new Date(start).toISOString():null,endsAt=end?new Date(end).toISOString():null;
      if(startsAt&&endsAt&&endsAt<=startsAt)throw new Error('Închiderea trebuie să fie după deschidere.');
      return {slug:node.dataset.fxltRule,mode,startsAt,endsAt};
    });
  }
  async function save(rules,button){
    if(!activeTarget||!ctx)return;
    const target={...activeTarget};button.disabled=true;feedback('Se salvează accesul…');
    try{
      const {error}=await ctx.sb.rpc('fx_save_lesson_access',{p_target_type:target.type,p_target_id:target.id,p_rules:rules});if(error)throw error;
      if(!await refresh())throw new Error('Nu am putut confirma accesul salvat. Reîmprospătează portalul.');
      showTarget(target.type,target.id);feedback('Accesul a fost salvat.');
    }catch(error){feedback(errorMessage(error),true);}finally{button.disabled=false;}
  }
  document.addEventListener('click',async event=>{
    const button=event.target.closest('[data-fxlt-action]');if(!button||!ctx)return;
    event.preventDefault();const action=button.dataset.fxltAction,slug=button.dataset.fxltSlug;
    try{
      if(action==='student'||action==='group'){await openTarget(action,button.dataset.fxltId);return;}
      if(action==='bulk'){openBulk(ctx.subject);return;}
      if(action==='choose'){choose(slug);return;}
      if(action==='create'){createLesson();return;}
      if(action==='simple-create'){createSimpleLesson();return;}
      if(action==='create-save'){
        const title=document.getElementById('fxlt-new-title').value.trim(),body=document.getElementById('fxlt-new-body').value;
        if(title.length<2||!body.trim()){feedback('Completează titlul și conținutul lecției.',true);return;}
        button.disabled=true;
        const {error}=await ctx.sb.rpc('fx_create_lesson',{p_subject:document.getElementById('fxlt-new-subject').value,p_title:title,p_summary:document.getElementById('fxlt-new-summary').value.trim(),p_body:body});
        if(error)throw error;
        ctx.closeModal();await refresh();ctx.portalNotice?.('Lecția a fost creată. Alege acum elevii sau grupele care primesc acces.');return;
      }
      if(action==='target'){
        const group=document.getElementById('fxlt-group').value,student=document.getElementById('fxlt-student').value;
        if(Boolean(group)===Boolean(student)){feedback('Alege fie o grupă, fie un elev.',true);return;}
        showTarget(group?'group':'student',group||student,slug);return;
      }
      if(action==='save'){await save(collectRules(),button);return;}
      if(action==='now'||action==='stop'){await save([{slug,mode:action==='now'?'enabled':'disabled',startsAt:null,endsAt:null}],button);return;}
      if(action==='publication'){
        button.disabled=true;
        const {error}=await ctx.sb.rpc('fx_set_lesson_enabled',{p_slug:slug,p_enabled:button.dataset.fxltEnabled==='true'});if(error)throw error;
        await refresh();return;
      }
    }catch(error){const message=errorMessage(error);feedback(message,true);ctx.portalNotice?.(message);}finally{button.disabled=false;}
  });
  window.FormulaXLessonTeacher={
    mount(context){ctx=context;refresh();},refresh,
    reset(){bulkState=null;ctx=null;catalog={lessons:[],grants:[]};activeTarget=null;loadError='';request++;const node=document.getElementById('fxlt-content');if(node)node.replaceChildren();},
  };
})();

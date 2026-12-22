/* Formula X · Studio vizual pentru profesori — format structurat, continut verificat pe server */
(async function(){
"use strict";
const $=id=>document.getElementById(id);
const esc=v=>window.FormulaXStudioRenderer.escape(v);
const fmt=window.FormulaXStudioRenderer.FORMAT;
const types=[
  ["heading","§","Titlu / reper"],["text","¶","Text / explicație"],
  ["split","▣","Imagine + text"],["image","▧","Imagine mare"],
  ["callout","★","Relevanță / de reținut"],["steps","①","Pași / scene"],
  ["cards","▦","Fișe / idei"],["quote","❞","Citat"],
  ["quiz","☑","Întrebare grilă"],["video","▶","Video / link"],
  ["divider","—","Separator"]
];
const fields={
 heading:[["title","Titlu"],["text","Explicație scurtă","textarea"]],
 text:[["text","Textul lecției","textarea"]],
 split:[["eyebrow","Etichetă"],["title","Titlu"],["text","Explicație","textarea"],["image","Adresă imagine","image"],["side","Poziția imaginii","side"]],
 image:[["image","Adresă imagine","image"],["alt","Descriere pentru accesibilitate"],["caption","Legendă"]],
 callout:[["variant","Stilul casetei","variant"],["label","Etichetă"],["title","Titlu"],["text","Conținut","textarea"]],
 steps:[["title","Titlu"],["text","Un pas pe fiecare rând","textarea"]],
 cards:[["title","Titlu"],["text","O idee pe fiecare rând","textarea"]],
 quote:[["text","Citat","textarea"],["author","Autor / sursă"]],
 quiz:[["question","Întrebare"],["option0","Varianta A"],["option1","Varianta B"],["option2","Varianta C"],["option3","Varianta D"],["correct","Răspuns corect","correct"],["explanation","Explicație","textarea"]],
 video:[["title","Titlu"],["url","Link HTTPS"],["text","Descriere","textarea"]],divider:[]
};
const presets={
 heading:{title:"Reperul 1 — Contextul operei",text:"De ce este important?"},
 text:{text:"Explică noțiunea pe scurt. Poți evidenția cu **două steluțe** cuvintele importante."},
 split:{eyebrow:"SCENĂ REPREZENTATIVĂ",title:"Titlul scenei",text:"Explică ce se întâmplă și relevanța.",image:"",side:"left"},
 image:{image:"",alt:"Ilustrație sugestivă",caption:""},
 callout:{variant:"important",label:"RELEVANȚĂ",title:"De reținut",text:"Legătura dintre scenă și tema operei."},
 steps:{title:"Ideile în ordine",text:"Prima idee\nA doua idee\nA treia idee"},
 cards:{title:"Idei de învățat",text:"Ideea 1\nIdeea 2"},
 quote:{text:"Introdu un citat scurt din materialele pe care ai dreptul să le publici.",author:""},
 quiz:{question:"Ce ai reținut din lecție?",options:["Varianta A","Varianta B","Varianta C","Varianta D"],correct:0,explanation:"De ce este corect răspunsul?"},
 video:{title:"Material suplimentar",url:"",text:"Link către un video educativ sau o resursă."},
 divider:{}
};
const templates=[
["matebac","∑","Matematică BAC",[
 {type:"heading",title:"Teorie",text:"Ce trebuie să recunoști în enunț?"},
 {type:"callout",variant:"normal",label:"FORMULĂ",title:"Formula de lucru",text:"Scrie formula și condițiile în care se aplică."},
 {type:"callout",variant:"important",label:"CAPCANĂ",title:"Unde poți pierde puncte",text:"Explică o eroare și cum poate fi evitată."},
 {type:"heading",title:"Exemplu de Bac",text:"Completează anul, profilul, varianta și enunțul."},
 {type:"steps",title:"Rezolvare pas cu pas",text:"Identifică datele\nAplică formula\nVerifică răspunsul"},
 {type:"quiz",question:"Alege răspunsul corect.",options:["Varianta A","Varianta B","Varianta C","Varianta D"],correct:0,explanation:"Explică răspunsul corect."}
]],
["bac","📖","Eseu BAC",[
 {type:"heading",title:"REPERUL 1 — Context și particularități",text:"Încadrare, trăsături și tema operei"},
 {type:"split",eyebrow:"TRĂSĂTURA 1",title:"Prima trăsătură",text:"Explică și folosește un exemplu sugestiv.",image:"",side:"left"},
 {type:"split",eyebrow:"TRĂSĂTURA 2",title:"A doua trăsătură",text:"Prezintă elementele reprezentative.",image:"",side:"right"},
 {type:"callout",variant:"important",label:"RELEVANȚĂ",title:"Concluzia primului reper",text:"Cum demonstrează cele două trăsături apartenența operei?"},
 {type:"heading",title:"REPERUL 2 — Scene și structură",text:"Două scene semnificative"},
 {type:"split",eyebrow:"SCENA 1",title:"Prima scenă",text:"Prezintă evenimentul, apoi explică relevanța.",image:"",side:"left"},
 {type:"split",eyebrow:"SCENA 2",title:"A doua scenă",text:"Explică legătura scenei cu tema sau cu personajul.",image:"",side:"right"},
 {type:"quiz",question:"Ce idee este esențială pentru această operă?",options:["Completează A","Completează B","Completează C","Completează D"],correct:0,explanation:"Explică de ce acesta este răspunsul corect."}
]],
["stem","🧪","Științe / STEM",[
 {type:"heading",title:"REPERUL 1 — Ce învățăm?",text:"Obiectivele lecției"},
 {type:"text",text:"Explică mai întâi noțiunile esențiale, într-un limbaj accesibil."},
 {type:"split",eyebrow:"EXEMPLU VIZUAL",title:"Cum funcționează?",text:"Explică imaginea, graficul sau schema.",image:"",side:"left"},
 {type:"steps",title:"Rezolvare pas cu pas",text:"Identifică datele\nAlege metoda\nAplică formula\nVerifică rezultatul"},
 {type:"callout",variant:"success",label:"REȚINE",title:"Formula / principiul important",text:"Scrie regula de bază și când se folosește."},
 {type:"quiz",question:"Aplică regula într-un exemplu.",options:["Răspuns A","Răspuns B","Răspuns C","Răspuns D"],correct:0,explanation:"Prezintă rezolvarea."}
]],
["recap","🎯","Recapitulare",[
 {type:"heading",title:"Recapitulare — Ce trebuie să știi?",text:"Principalele noțiuni"},
 {type:"cards",title:"Cele mai importante 4 idei",text:"Prima idee\nA doua idee\nA treia idee\nA patra idee"},
 {type:"callout",variant:"important",label:"GREȘEALĂ FRECVENTĂ",title:"La ce să fii atent",text:"Explică o confuzie obișnuită."},
 {type:"quiz",question:"Întrebarea 1",options:["A","B","C","D"],correct:0,explanation:"Argumentează răspunsul."},
 {type:"quiz",question:"Întrebarea 2",options:["A","B","C","D"],correct:1,explanation:"Argumentează răspunsul."}
]]
];
const subjects={romana:"Română",matematica:"Matematică",biologie:"Biologie",chimie:"Chimie",fizica:"Fizică",geografie:"Geografie",logica:"Logică"};
const clone=x=>JSON.parse(JSON.stringify(x));
const params=new URLSearchParams(location.search);
const existingSlug=params.get("slug");
let state={doc:{fx_format:fmt,title:"Lecție nouă",subtitle:"Învață logic, vizual și interactiv.",subject:"romana",theme:"rose",blocks:[]},selected:-1,subject:"romana",staff:null,sb:null,loaded:false,saving:false,dirty:false,slug:existingSlug||null,viewer:"desktop",lastSavedHash:""};
const newId=()=>Math.random().toString(36).slice(2)+Date.now().toString(36);
let flashTimer;
const tell=(message,error=false)=>{
 const el=$("fxs-message");el.textContent=message;el.classList.toggle("fxs-error",error);
 const toast=$("fxs-flash");
 if(!toast)return;
 clearTimeout(flashTimer);
 toast.textContent=message;toast.classList.toggle("bad",error);
 toast.hidden=!error&&/^(Poți începe|Lecție încărcată)/.test(message);
 flashTimer=setTimeout(()=>{toast.hidden=true;},error?8500:4500);
};
const focusFields=()=>{if(matchMedia("(max-width:720px)").matches)$("fxs-fields").scrollIntoView({block:"start"});};
document.addEventListener("click",event=>{
 const menu=document.querySelector(".fxs-more[open]");
 if(menu&&!event.target.closest(".fxs-more summary"))menu.open=false;
});
function subjectStyle(){
 document.body.dataset.subject=state.doc.subject;
 const math=state.doc.subject==="matematica";
 const tpl=document.querySelector('[data-template="matebac"]');
 if(tpl)tpl.hidden=!math;
 const essay=document.querySelector('[data-template="bac"]');
 if(essay)essay.hidden=math;
}
function draftKey(){return "fx-studio-draft-"+(state.slug||"new")+"-"+(state.account||"pending")}
function readLocal(){
 try{return localStorage.getItem(draftKey())}catch(_){return null}
}
function saveLocal(){
 if(!state.account||!state.loaded)return;
 try{localStorage.setItem(draftKey(),JSON.stringify({doc:state.doc,imported:!!state.imported,when:new Date().toISOString()}));}catch(_){}
}
function mark(){
 $("fxs-confirm").hidden=true;
 $("fxs-count").textContent=state.doc.blocks.length+" blocuri";
 state.dirty=true;saveLocal();renderPreview();$("fxs-save").disabled=!state.loaded||state.saving;}
function newBlock(type){const b=clone(presets[type]||{});b.type=type;b.id=newId();return b}
function renderBlocks(){
 const target=$("fxs-items");
 target.innerHTML=state.doc.blocks.map((b,i)=>{
   const title=b.title||b.question||b.text||types.find(x=>x[0]===b.type)?.[2]||b.type;
   return '<article class="fxs-item '+(state.selected===i?"selected":"")+'"><div class="fxs-item-head">'+
    '<button type="button" class="fxs-item-select" data-select="'+i+'" title="Editează">'+esc((i+1)+". "+String(title).slice(0,65))+'</button>'+
    '<button type="button" data-up="'+i+'" title="Mută în sus" '+(i===0?"disabled":"")+'>↑</button>'+
    '<button type="button" data-down="'+i+'" title="Mută în jos" '+(i===state.doc.blocks.length-1?"disabled":"")+'>↓</button>'+
    '<button type="button" data-duplicate="'+i+'" title="Duplică">⧉</button>'+
    '<button type="button" data-remove="'+i+'" title="Șterge">×</button></div></article>';
 }).join("")||'<p class="fxs-muted">Nu există blocuri. Alege unul din panoul din stânga.</p>';
 renderForm();
}
function field(b,def){
 const [k,label,kind]=def;let value=k.startsWith("option")?b.options?.[Number(k.slice(6))]||"":b[k]??"";
 const name='data-field="'+esc(k)+'"';
 let control;
 if(kind==="textarea")control='<textarea '+name+' rows="5">'+esc(value)+'</textarea>';
 else if(kind==="side")control='<select '+name+'><option value="left" '+(value!=="right"?"selected":"")+'>Stânga</option><option value="right" '+(value==="right"?"selected":"")+'>Dreapta</option></select>';
 else if(kind==="variant")control='<select '+name+'>'+[["important","Important"],["normal","Normal"],["success","Concluzie"]].map(([v,l])=>'<option value="'+v+'" '+(value===v?"selected":"")+'>'+l+'</option>').join("")+'</select>';
 else if(kind==="correct")control='<select '+name+'>'+[0,1,2,3].map(i=>'<option value="'+i+'" '+(Number(value)===i?"selected":"")+'>'+String.fromCharCode(65+i)+'</option>').join("")+'</select>';
 else control='<input '+name+' value="'+esc(value)+'" '+(kind==="image"?'type="url" placeholder="https://... sau /assets/..."':'type="text"')+'>';
 return '<label class="fxs-field">'+esc(label)+control+'</label>'+(kind==="image"?'<button type="button" class="fxs-button" data-upload="'+esc(k)+'">Încarcă imagine (JPG/PNG/WEBP)</button>':"");
}
function renderForm(){
 const b=state.doc.blocks[state.selected];
 if(!b){$("fxs-fields").innerHTML='<p class="fxs-muted">Alege un bloc pentru a-l modifica. Previzualizarea din dreapta se actualizează automat.</p>';return}
 $("fxs-fields").innerHTML='<p class="fxs-muted">Bloc '+(state.selected+1)+' · '+esc(types.find(x=>x[0]===b.type)?.[2]||b.type)+'</p><div class="fxs-form">'+(fields[b.type]||[]).map(def=>field(b,def)).join("")+'</div>';
}
function renderPreview(){
 try{window.FormulaXStudioRenderer.render($("fxs-preview"),state.doc,{author:"Profesor Formula X"},{},{preview:true})}
 catch(err){tell("Previzualizarea a eșuat: "+err.message,true)}
}
function renderAll(){
 subjectStyle();
 $("fxs-title").value=state.doc.title||"";
 $("fxs-subtitle").value=state.doc.subtitle||"";
 $("fxs-subject").value=state.doc.subject||"romana";
 $("fxs-theme").value=state.doc.theme||"rose";
 $("fxs-count").textContent=state.doc.blocks.length+" blocuri";
 renderBlocks();renderPreview();
}
function select(i){state.selected=i;renderBlocks();focusFields()}
function mutateIndex(i,action){
 const a=state.doc.blocks;
 if(!a[i])return;
 if(action==="up"&&i>0){[a[i-1],a[i]]=[a[i],a[i-1]];state.selected=i-1}
 if(action==="down"&&i<a.length-1){[a[i+1],a[i]]=[a[i],a[i+1]];state.selected=i+1}
 if(action==="remove"){if(!confirm("Ștergi acest bloc din lecție?"))return;a.splice(i,1);state.selected=Math.min(i,a.length-1)}
 if(action==="duplicate"){const copy=clone(a[i]);copy.id=newId();a.splice(i+1,0,copy);state.selected=i+1}
 renderBlocks();mark();
}
function ensureValid(d=state.doc){
 if(d.subtitle?.length>2000)throw Error("Scurtează descrierea la cel mult 2.000 de caractere.");
 if(d.title.trim().length<2||d.title.length>190)throw Error("Titlul trebuie să aibă între 2 și 190 de caractere.");
 if(!Object.hasOwn(subjects,d.subject))throw Error("Materia nu este validă.");
 if(d.blocks.length<1||d.blocks.length>150)throw Error("Adaugă între 1 și 150 de blocuri.");
 for(const b of d.blocks){
   if(!Object.hasOwn(fields,b.type))throw Error("Tip de bloc invalid.");
   if(b.type==="quiz"){
     if(!b.question.trim()||b.options.some(x=>!String(x).trim())||b.options.length!==4)throw Error("Completează întrebarea și toate cele patru variante.");
     if(![0,1,2,3].includes(Number(b.correct)))throw Error("Răspuns corect invalid.");
   }
   if(["image","split"].includes(b.type)&&b.image){
     if(!window.FormulaXStudioRenderer.safeUrl(b.image))throw Error("Imaginea trebuie să aibă o adresă HTTPS sau /assets/.");
   }
 }
 const content=JSON.stringify(d);
 if(content.length>175000)throw Error("Lecția depășește limita de 175 KB. Folosește încărcarea de imagini, nu imagini introduse ca date base64.");
 return content;
}
// Importul pregătește o ciornă în Studio. Nu acceptă identități, drepturi sau destinații din conținut.
const importBox=$("fxs-import-dialog");
function parseStudioDraft(source){
 let d;
 try{d=JSON.parse(source.trim());}catch(_){throw Error("Verifică dacă ai copiat documentul JSON întreg, fără text suplimentar.")}
 const record=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
 const only=(o,keys)=>Object.keys(o).every(k=>keys.includes(k));
 const filled=v=>typeof v==="string"&&v.trim().length>0;
 if(!record(d)||d.fx_format!==fmt||!only(d,["fx_format","title","subtitle","subject","theme","blocks"]))
   throw Error("Folosește formatul Formula X Studio, fără setări de acces sau identificatori de lecție.");
 if(!filled(d.subject)||!Object.hasOwn(subjects,d.subject)||
   (state.staff.role!=="admin"&&state.staff.subject!==d.subject)||
   (state.slug&&state.doc.subject!==d.subject))throw Error("Nu poți importa lecția pentru această materie.");
 if(!filled(d.title)||d.title.trim().length<2||d.title.length>190||
    (d.subtitle!==undefined&&(typeof d.subtitle!=="string"||d.subtitle.length>2000)))
   throw Error("Verifică titlul și subtitlul lecției.");
 if(d.theme!==undefined&&!["rose","ocean","sage","sand"].includes(d.theme))throw Error("Paleta de culori nu există.");
 if(!Array.isArray(d.blocks)||!d.blocks.length||d.blocks.length>150)throw Error("Lecția trebuie să conțină între 1 și 150 de blocuri.");
 const ids=new Set();
 const next={fx_format:fmt,subject:d.subject,title:d.title.trim(),subtitle:d.subtitle||"",theme:d.theme||(d.subject==="matematica"?"ocean":"rose"),blocks:[]};
 next.blocks=d.blocks.map((input,i)=>{
   const fail=msg=>{throw Error("Blocul "+(i+1)+". "+msg);};
   if(!record(input)||!filled(input.type)||!Object.hasOwn(presets,input.type))fail("Tip de bloc necunoscut.");
   const type=input.type;
   const keys=Object.keys(presets[type]);
   if(!only(input,["type","id",...keys]))fail("Verifică numele câmpurilor.");
   const id=input.id===undefined?newId():input.id;
   if(typeof id!=="string"||!/^[a-zA-Z0-9_-]{1,120}$/.test(id)||ids.has(id))fail("Identificator invalid sau repetat.");
   ids.add(id);
   const item={id,type};
   for(const key of keys){
     if(key==="options"||key==="correct")continue;
     if(input[key]!==undefined&&typeof input[key]!=="string")fail("Pentru "+key+" este necesar un text.");
     item[key]=input[key]??"";
   }
   if(type==="quiz"){
     if(!filled(item.question)||!Array.isArray(input.options)||input.options.length!==4||!input.options.every(filled)||
       !Number.isInteger(input.correct)||input.correct<0||input.correct>3)fail("Grila cere o întrebare, patru variante și un răspuns corect numerotat de la 0 la 3.");
     item.options=input.options.slice();item.correct=input.correct;
   }
   if(type==="heading"&&!filled(item.title))fail("Completează titlul.");
   if(["text","steps","cards","quote","callout","split"].includes(type)&&!filled(item.text))fail("Completează textul.");
   if(type==="callout"){
     item.variant=item.variant||"normal";
     if(!["normal","important","success"].includes(item.variant))fail("Stil de casetă necunoscut.");
   }
   if(type==="split"){
     item.side=item.side||"left";
     if(!["left","right"].includes(item.side))fail("Poziție de imagine invalidă.");
   }
   if(type==="image"&&!filled(item.image))fail("Imaginea lipsește.");
   if(item.image){
     const path=window.FormulaXStudioRenderer.safeUrl(item.image);
     if(!path)fail("Adresă de imagine invalidă.");
     const url=new URL(path,location.origin);
     const local=url.origin===location.origin&&url.pathname.startsWith("/assets/");
     const media=url.origin===new URL(window.FX_SUPABASE_URL).origin&&url.pathname.startsWith("/storage/v1/object/public/fx-universal-lesson-media/");
     if(url.username||url.password||(!local&&!media))fail("Folosește o imagine din Formula X sau adaug-o în Studio după import.");
     item.image=path;
   }
   if(type==="video"&&(!/^https:\/\//i.test(item.url)||!window.FormulaXStudioRenderer.safeUrl(item.url)))fail("Resursa necesită o adresă HTTPS.");
   return item;
 });
 if(!next.blocks.some(b=>b.type!=="divider"))throw Error("Adaugă conținutul lecției.");
 ensureValid(next);
 return next;
}
$("fxs-import").onclick=()=>{
 if(!state.loaded||state.saving)return;
 $("fxs-import-error").hidden=true;importBox.showModal();$("fxs-paste").focus();
};
$("fxs-cancel-import").onclick=()=>importBox.close();
importBox.addEventListener("close",()=>{$("fxs-paste").value="";});
$("fxs-check-import").onclick=async()=>{
 if(!state.loaded||state.saving||!importBox.open)return;
 const btn=$("fxs-check-import"),out=$("fxs-import-error");
 btn.disabled=true;out.hidden=true;
 try{
   const next=parseStudioDraft($("fxs-paste").value);
   const {data,error}=await state.sb.auth.getSession();
   if(error||data?.session?.user?.id!==state.account)throw Error("Sesiunea s-a schimbat. Reconectează-te în portal.");
   if(!importBox.open||!state.loaded||state.saving)return;
   if((state.doc.blocks.length||state.dirty||state.slug)&&!confirm(state.slug
    ?"Înlocuiești conținutul din editor pentru „"+state.doc.title+"”? Modificarea se aplică lecției existente doar după salvare."
    :"Înlocuiești ciorna curentă cu lecția din chat?"))return;
   state.doc=next;state.selected=0;state.imported=true;
   renderAll();mark();importBox.close();
   if(matchMedia("(max-width:1260px)").matches)$("previzualizare").scrollIntoView({block:"start"});
   tell("Previzualizare pregătită. Verifică lecția înainte de salvare.");
 }catch(error){out.textContent=error.message||"Nu am putut pregăti lecția.";out.hidden=false;}
 finally{btn.disabled=false;}
};
async function checkNewTitle(){
 const {data,error}=await state.sb.rpc("fx_teacher_lesson_catalog");
 if(error||!Array.isArray(data?.lessons))throw Error("Catalogul nu a putut fi verificat. Încearcă din nou.");
 const clean=x=>String(x).normalize("NFC").trim().replace(/\s+/g," ").toLocaleLowerCase("ro");
 const found=data.lessons.some(l=>l.subject===state.doc.subject&&clean(l.title)===clean(state.doc.title));
 if(found)throw Error("Există deja o lecție cu acest titlu la aceeași materie. Deschide lecția din portal pentru editare sau schimbă titlul.");
}
async function confirmSaved(body){
 const slug=state.slug;
 if(!slug||!/^[a-z0-9-]{1,120}$/.test(slug))return false;
 try{
   const {data,error}=await state.sb.rpc("fx_open_lesson",{p_slug:slug});
   if(error||!data?.access?.allowed||data.body!==body||data.subject!==state.doc.subject||data.title!==state.doc.title)return false;
   if(!state.loaded||state.slug!==slug||state.dirty)return false;
   const link=$("fxs-confirm");
   link.href="/cursuri/lectie.html?slug="+encodeURIComponent(slug);
   link.textContent="Verifică lecția salvată ↗";link.hidden=false;
   return true;
 }catch(_){return false;}
}

async function save(){
 if(state.saving||!state.loaded)return;
 $("fxs-confirm").hidden=true;
 state.saving=true;$("fxs-save").disabled=true;tell("Se verifică și se salvează lecția…");
 const canLock=document.querySelector("main.fxs-layout");
 if(canLock)canLock.inert=true;
 try{
   state.doc.title=state.doc.title.trim();
   const body=ensureValid();
   const previousDraftKey=draftKey();
   const {data:sessionInfo,error:sessionError}=await state.sb.auth.getSession();
   if(sessionError||!state.account||sessionInfo?.session?.user?.id!==state.account)
     throw Error("Sesiunea s-a schimbat. Reconectează-te din portal.");
   if(!state.slug&&state.imported)await checkNewTitle();
   if(!state.loaded)throw Error("Sesiunea nu mai este activă.");
   const fields={p_title:state.doc.title,p_summary:state.doc.subtitle||"",p_body:body};
   if(state.slug){
     const {error}=await state.sb.rpc("fx_studio_update_lesson",{p_slug:state.slug,...fields});
     if(error)throw error;
   }else{
     const {data,error}=await state.sb.rpc("fx_create_lesson",{p_subject:state.doc.subject,...fields});
     if(error)throw error;
     const created=Array.isArray(data)?data[0]:data;
     // O lecție se identifică prin cheia ei. Titlurile se pot repeta.
     if(typeof created?.slug!=="string"||!/^[a-z0-9-]{1,120}$/.test(created.slug)){
       state.loaded=false;
       tell("Crearea a fost confirmată. Redeschide lecția din portal înainte de a continua editarea.");
       return;
     }
     state.slug=created.slug;
     $("fxs-subject").disabled=true;
     try{
       const u=new URL(location.href);
       u.searchParams.delete('materie');
       u.searchParams.set("slug",state.slug);
       history.replaceState(null,"",u);
     }catch(_){}
   }
   $("fxs-title").value=state.doc.title;
   if(body===JSON.stringify(state.doc)){
     try{localStorage.removeItem(previousDraftKey);}catch(_){}
     state.dirty=false;
     const verified=await confirmSaved(body);
     if(!state.loaded)return;
     tell(verified?"Lecție salvată și verificată. Accesul elevilor se gestionează separat în portal.":
       "Salvarea a fost acceptată. Verifică lecția în portal înainte de a continua.",!verified);
   }else{
     state.dirty=true;saveLocal();tell("Au apărut alte modificări între timp. Salvează-le înainte de a ieși.");
   }
 }catch(e){
   tell("Salvarea nu a fost confirmată. "+(e.code==="42883"||e.code==="PGRST202"?"Verifică funcțiile Studio în Supabase.":e.message||"Verifică lista din portal înainte de a încerca din nou."),true);
 }finally{
   state.saving=false;
   if(canLock)canLock.inert=false;
   $("fxs-save").disabled=!state.loaded;
 }
}
async function uploadImage(key){
 const b=state.doc.blocks[state.selected];
 if(!b||!state.loaded)return;
 const picker=document.createElement("input");picker.type="file";picker.accept="image/png,image/jpeg,image/webp";
 picker.onchange=async()=>{
   const file=picker.files?.[0];if(!file)return;
   if(!["image/png","image/jpeg","image/webp"].includes(file.type)||file.size>8*1024*1024){tell("Imaginea trebuie să fie PNG, JPG sau WEBP, maximum 8 MB.",true);return}
   const ext=file.type==="image/jpeg"?"jpg":file.type.split("/")[1];
   const directory=state.doc.subject+"/"+(state.slug||"draft")+"/";
   const name=directory+(crypto.randomUUID?.()||newId())+"."+ext;
   tell("Se încarcă imaginea…");
   try{
     const bucket=state.sb.storage.from("fx-universal-lesson-media");
     const {error}=await bucket.upload(name,file,{contentType:file.type,upsert:false});
     if(error)throw error;
     b[key]=bucket.getPublicUrl(name).data.publicUrl;
     renderForm();mark();tell("Imaginea a fost încărcată.");
   }catch(e){tell("Imaginea nu a fost încărcată: "+e.message,true)}
 };
 picker.click();
}
async function openLesson(){
 const {data:result,error}=await state.sb.rpc("fx_open_lesson",{p_slug:state.slug});
 if(error)throw error;
 if(!result?.access?.allowed)throw Error("Contul nu are permisiunea de a deschide această lecție.");
 if(result.format!=="text"||typeof result.body!=="string")throw Error("Lecția este într-un format protejat diferit. Folosește editorul existent.");
 let obj;
 try{obj=JSON.parse(result.body)}catch{obj=null}
 if(!obj||obj.fx_format!==fmt){
   throw Error("Lecția utilizează un format mai vechi. Pentru a o păstra intactă, se editează din editorul original. Studio este pentru lecțiile noi.");
 }
 if(result.subject&&result.subject!==obj.subject)throw Error("Materia nu coincide cu cea din catalog.");
 state.doc=obj;state.doc.title=result.title||obj.title;
 const draft=readLocal();
 if(draft){
   try{const parsed=JSON.parse(draft);
     if(parsed.doc?.fx_format===fmt&&parsed.doc.subject===state.doc.subject&&confirm("Am găsit o ciornă nesalvată pentru această lecție. Vrei să o recuperezi?"))state.doc=parsed.doc;
   }catch(_){}
 }
}
async function init(){
 try{
   if(!window.supabase?.createClient||!window.FX_SUPABASE_URL||!window.FX_SUPABASE_ANON_KEY)throw Error("Configurația Supabase lipsește.");
   const sb=state.sb=window.FormulaXAuthClient||window.supabase.createClient(window.FX_SUPABASE_URL,window.FX_SUPABASE_ANON_KEY);
   const {data:{session}}=await sb.auth.getSession();
   if(!session?.user?.id||session.user.is_anonymous)throw Error("Conectează-te în portalul profesorului înainte să deschizi Studio.");
   state.account=session.user.id;
   const {data,error}=await sb.rpc("get_my_staff_profile");
   if(error)throw error;
   const staff=state.staff=Array.isArray(data)?data[0]:data;
   if(!staff||!["mentor","admin"].includes(staff.role))throw Error("Doar profesorii și administratorii pot utiliza Studio.");
   if(!Object.hasOwn(subjects,staff.subject||"")&&staff.role!=="admin")throw Error("Materia profesorului nu este recunoscută.");
   const initialSubject=staff.role==="admin"?params.get("materie"):staff.subject;
   if(!state.slug&&Object.hasOwn(subjects,initialSubject||"")){
     state.doc.subject=initialSubject;
     if(initialSubject==="matematica")state.doc.theme="ocean";
   }
   if(staff.role!=="admin"||state.slug){if(staff.role!=="admin")state.doc.subject=staff.subject;$("fxs-subject").disabled=true}
   if(state.slug)await openLesson();
   else{
     const stored=readLocal();
     if(stored){
       try{const val=JSON.parse(stored);if(val.doc?.fx_format===fmt&&(staff.role==="admin"||val.doc.subject===staff.subject)&&confirm("Recuperezi ciorna nesalvată?"))state.doc=val.doc,state.imported=!!val.imported}catch(_){}
     }
     if(staff.role!=="admin")state.doc.subject=staff.subject;
   }
   if(staff.role!=="admin"&&state.doc.subject!==staff.subject)throw Error("Nu ai acces să editezi lecțiile acestei materii.");
   state.loaded=true;
   $("fxs-import").disabled=false;
   sb.auth.onAuthStateChange((event,next)=>{
     if(event!=="SIGNED_OUT"&&!(event==="SIGNED_IN"&&next?.user?.id!==state.account))return;
     state.loaded=false;state.dirty=false;
     if(importBox.open)importBox.close();
     $("fxs-import").disabled=true;$("fxs-save").disabled=true;
     $("fxs-user").textContent="Sesiune încheiată";
     document.querySelector("main.fxs-layout").hidden=true;
     const signIn=$("fxs-sign-in");signIn.hidden=false;
     document.querySelector("header.fxs-top").after(signIn);
     tell("Sesiunea s-a încheiat. Redeschide Studio din portal.",true);
   });
   const mathTemplate=document.querySelector('[data-template="matebac"]');
   if(mathTemplate)mathTemplate.hidden=staff.role!=="admin"&&staff.subject!=="matematica";
   $("fxs-save").disabled=false;
   $("fxs-user").textContent=session.user.email;
   renderAll();tell(state.slug?"Lecție încărcată. Poți modifica blocurile și salva.":"Poți începe o lecție nouă.");
 }catch(e){
   $("fxs-save").disabled=true;
   state.loaded=false;
   $("fxs-sign-in").hidden=false;
   $("fxs-import").disabled=true;
   $("fxs-user").textContent="Acces restricționat";
   tell(e.message,true);
   renderAll();
 }
}
$("fxs-templates").innerHTML=templates.map(([id,icon,label])=>'<button type="button" data-template="'+id+'"><span aria-hidden="true">'+icon+'</span>'+esc(label)+'</button>').join("");
$("fxs-templates").addEventListener("click",e=>{
 const button=e.target.closest("[data-template]");if(!button||!state.loaded)return;
 const template=templates.find(x=>x[0]===button.dataset.template);if(!template)return;
 if(state.doc.blocks.length&&!confirm("Acest șablon înlocuiește blocurile actuale. Continui?"))return;
 if(template[0]==="matebac"&&state.doc.subject!=="matematica"){
   if(state.slug||state.staff.role!=="admin"){tell("Alege o lecție de Matematică.",true);return}
   state.doc.subject="matematica";state.doc.theme="ocean";
 }
 state.doc.blocks=clone(template[3]).map(b=>({...b,id:newId()}));
 state.selected=0;renderAll();mark();tell("Șablonul a fost încărcat. Personalizează imaginile și explicațiile.");
});
$("fxs-palette").innerHTML=types.map(([id,icon,label])=>'<button type="button" data-add="'+id+'"><span aria-hidden="true">'+icon+'</span>'+esc(label)+'</button>').join("");
$("fxs-palette").addEventListener("click",e=>{
 const a=e.target.closest("[data-add]");if(!a||!state.loaded)return;
 if(state.doc.blocks.length>=150){tell("Ai atins limita de 150 de blocuri.",true);return}
 state.doc.blocks.push(newBlock(a.dataset.add));state.selected=state.doc.blocks.length-1;
 renderBlocks();mark();focusFields();
});
$("fxs-items").addEventListener("click",e=>{
 const a=e.target.closest("[data-select],[data-up],[data-down],[data-duplicate],[data-remove]");
 if(!a)return;
 for(const name of ["select","up","down","duplicate","remove"])if(a.hasAttribute("data-"+name)){
   const i=Number(a.dataset[name]);name==="select"?select(i):mutateIndex(i,name);return;
 }
});
$("fxs-fields").addEventListener("input",e=>{
 const el=e.target.closest("[data-field]");if(!el||!state.loaded)return;
 const b=state.doc.blocks[state.selected],key=el.dataset.field;if(!b)return;
 if(key.startsWith("option"))b.options[Number(key.slice(6))]=el.value;
 else b[key]=key==="correct"?Number(el.value):el.value;
 mark();
});
$("fxs-fields").addEventListener("change",e=>{
 const el=e.target.closest("[data-field]");if(!el)return;
 // Render form only for selects to preserve typing focus.
 if(["correct","side","variant"].includes(el.dataset.field))renderForm();
});
$("fxs-fields").addEventListener("click",e=>{
 const el=e.target.closest("[data-upload]");if(el)uploadImage(el.dataset.upload);
});
for(const [id,key] of [["fxs-title","title"],["fxs-subtitle","subtitle"],["fxs-subject","subject"],["fxs-theme","theme"]]){
 $(id).addEventListener("input",e=>{state.doc[key]=$(id).value;
   if(key==="subject"){
      state.doc.theme=state.doc.subject==="matematica"?"ocean":"rose";
      $("fxs-theme").value=state.doc.theme;subjectStyle();
   }
   mark()});
}
$("fxs-save").onclick=save;
$("fxs-print").onclick=()=>window.print();
$("fxs-screen").onclick=()=>{
 state.viewer=state.viewer==="desktop"?"mobile":"desktop";
 $("fxs-preview-stage").classList.toggle("mobile",state.viewer==="mobile");
 $("fxs-screen").textContent=state.viewer==="desktop"?"📱 Telefon":"🖥️ Calculator";
};
window.addEventListener("beforeunload",e=>{
 if(state.dirty){e.preventDefault();e.returnValue=""}
});
renderAll();await init();
})();
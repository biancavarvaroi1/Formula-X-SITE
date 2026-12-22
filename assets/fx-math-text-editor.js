/* Formula X · paginile HTML private. Corecturile rămân text, inclusiv formulele. */
(function () {
  'use strict';
  const table = 'fx_math_text_edits_v1';
  const selector = 'h1,h2,h3,h4,p,li,summary,blockquote,.formula-box,.notice,.topic-grid,.math-map,.comparison,.subtitle,.source,td,th';
  const skip = 'a,button,input,textarea,select,script,style,svg,dialog,form,.katex,.score-row,.test-actions,#quiz,#practice,[aria-live],[contenteditable]';

  async function load(db, slug, userId) {
    const requested = new URLSearchParams(location.search).get('editor') === '1';
    const result = await db.from(table).select('changes,revision').eq('slug', slug).maybeSingle();
    if (result.error) throw result.error;
    let edit = false;
    if (requested) {
      const me = await db.rpc('get_my_staff_profile');
      const s = Array.isArray(me.data) ? me.data[0] : me.data;
      edit = !me.error && !!s && (s.role === 'admin' || (s.role === 'mentor' && s.subject === 'matematica'));
    }
    const model = {
      db, slug, userId, edit, revision: result.data?.revision || 0,
      saved: result.data?.changes || {}, changes: Object.assign(Object.create(null), result.data?.changes || {})
    };
    return () => attach(model);
  }

  function attach(model) {
    const list = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode, parent = node.parentElement;
      if (!parent || !node.data.trim() || node.data.length > 12000 || parent.closest(skip) || !parent.closest(selector)) continue;
      list.push({node, original:node.data});
    }
    const unresolved = new Set(Object.keys(model.changes));
    list.forEach((v, index) => {
      const key = String(index), saved = model.changes[key];
      if (saved && saved.from === v.original && typeof saved.to === 'string') {
        v.node.data = saved.to;
        unresolved.delete(key);
      }
      if (!model.edit) return;
      const span = document.createElement('span');
      span.dataset.fxmField = key;
      span.title = 'Editează acest fragment';
      span.textContent = v.node.data;
      v.node.replaceWith(span);
      v.el = span;
    });
    if (model.edit) window.setTimeout(() => toolbar(model, list, unresolved), 0);
  }

  function toolbar(model, list, unresolved) {
    const css = document.createElement('style');
    css.textContent = [
      'body.fxm-active {padding-bottom:155px}',
      'body.fxm-active [data-fxm-field]{cursor:text;outline-offset:3px;border-radius:4px}',
      'body.fxm-active [data-fxm-field]:hover{outline:2px solid #759bca;background:#7fb1ff21}',
      'body.fxm-active [data-fxm-field].fxm-changed{background:#e2af3e42}',
      '#fxm-tools,#fxm-dialog{font:15px/1.45 system-ui;color:#172e49;background:#fff;border:1px solid #cfdae6;border-radius:18px;box-shadow:0 10px 40px #10254226;text-align:left}',
      '#fxm-tools{position:fixed;z-index:2147482000;left:50%;bottom:max(12px,env(safe-area-inset-bottom));transform:translateX(-50%);width:min(920px,94vw);padding:14px 18px;box-sizing:border-box;display:flex;align-items:center;gap:12px;flex-wrap:wrap}',
      '#fxm-tools .fxm-label{flex:1 1 270px}#fxm-tools small{display:block;color:#465c75;font-size:13px}',
      '#fxm-dialog{width:min(640px,92vw);box-sizing:border-box;padding:22px;margin:auto;max-height:88dvh;overflow:auto}',
      '#fxm-dialog::backdrop{background:#0e213b8f}#fxm-dialog h2{margin:0 0 12px;font:700 22px/1.3 system-ui}',
      '#fxm-tools button,#fxm-dialog button,#fxm-tools a{font:600 14px/1.2 system-ui;background:#f0f5fb;border:1px solid #d5dfeb;color:#173454;border-radius:10px;padding:12px 14px;cursor:pointer;text-decoration:none}',
      '#fxm-tools button.primary,#fxm-dialog button.primary{background:#173454;color:white;border-color:#173454}',
      '#fxm-tools button:disabled,#fxm-dialog button:disabled{opacity:.55;cursor:default}',
      '#fxm-dialog textarea,#fxm-dialog select{width:100%;box-sizing:border-box;font:16px/1.5 system-ui;border-radius:10px;border:1px solid #afc0d2;padding:11px;margin:6px 0 15px;color:#0f2542;background:white}',
      '#fxm-dialog footer{display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-end;padding:0;margin:12px 0 0}',
      '#fxm-dialog p{color:#455c76;font:14px/1.4 system-ui;margin:0 0 12px}',
      '@media(max-width:620px){#fxm-tools{gap:6px;padding:11px}#fxm-tools .fxm-label{flex-basis:100%}#fxm-tools button,#fxm-tools a{padding:10px;font-size:13px}body.fxm-active{padding-bottom:200px}}',
      '@media print{#fxm-tools,#fxm-dialog{display:none!important}}'
    ].join('\n');
    document.head.append(css);
    const tools = document.createElement('aside'), dialog = document.createElement('dialog');
    tools.id = 'fxm-tools';
    tools.setAttribute('aria-label','Editor de Matematică');
    tools.innerHTML = '<div class="fxm-label"><strong>Editează lecția</strong><small role="status" id="fxm-note"></small></div><button id="fxm-select">Fragmente</button><button id="fxm-save" class="primary" disabled>Salvează</button><a href="/profesori/">Portal</a>';
    dialog.id = 'fxm-dialog';
    dialog.setAttribute('aria-labelledby','fxm-heading');
    dialog.innerHTML = '<h2 id="fxm-heading">Modifică fragmentul</h2><label>Loc în lecție<select id="fxm-jump"></select></label><label>Text sau formulă<textarea id="fxm-text" maxlength="12000" rows="6"></textarea></label><p>Poți folosi notația matematică din lecție. Modificările devin vizibile după salvare, doar pentru cei care au acces.</p><footer><button id="fxm-original">Text inițial</button><button id="fxm-close">Anulează</button><button class="primary" id="fxm-apply">Aplică</button></footer>';
    document.body.append(tools,dialog);
    document.body.classList.add('fxm-active');
    const el = id => document.getElementById('fxm-'+id), note = s => { el('note').textContent=s; };
    let dirty=false, busy=false, current=-1, conflict=false;
    const value = i => model.changes[i]?.from === list[i].original ? model.changes[i].to : list[i].original;
    const label = i => (i+1)+'. '+value(i).trim().replace(/\s+/g,' ').slice(0,86);
    list.forEach((v,i)=>el('jump').add(new Option(label(i),String(i))));
    function status() {
      const keys = new Set([...Object.keys(model.changes), ...Object.keys(model.saved)]);
      const count = [...keys].filter(k=>model.changes[k]?.to !== model.saved[k]?.to || model.changes[k]?.from !== model.saved[k]?.from).length;
      dirty=count>0;
      el('save').disabled=!dirty||busy||conflict;
      el('select').disabled=busy||!list.length;
      note(conflict?'Între timp a salvat alt profesor. Copiază modificările și reîncarcă pagina.':
        dirty ? 'Modificări nesalvate în '+count+' fragmente.' :
        !list.length ? 'Această pagină nu conține fragmente compatibile.' :
        unresolved.size ? 'Unele fragmente s-au schimbat în original. Corecturile lor au fost omise.' :
        'Atinge un paragraf, un titlu sau o formulă pentru a-l modifica.');
    }
    function choose(i) {
      current=i;
      el('jump').value=String(i);
      el('text').value=value(i);
    }
    function open(i) {
      if(busy||!list[i])return;
      choose(i);
      dialog.showModal();
      el('text').focus();
    }
    document.addEventListener('click',ev=>{
      const target=ev.target.closest?.('[data-fxm-field]');
      if(!target||dialog.open)return;
      ev.preventDefault();ev.stopImmediatePropagation();
      open(Number(target.dataset.fxmField));
    },true);
    el('select').onclick=()=>open(0);
    el('jump').onchange=()=>{
      if(el('text').value!==value(current)&&!confirm('Renunți la textul pe care nu l-ai aplicat încă?')){
        el('jump').value=String(current);return;
      }
      choose(Number(el('jump').value));
    };
    el('original').onclick=()=>{el('text').value=list[current].original;};
    el('close').onclick=()=>dialog.close();
    el('apply').onclick=()=>{
      const v=list[current], next=el('text').value;
      if(!next.trim()||next.length>12000){el('text').focus();return;}
      if(next===v.original)delete model.changes[current];
      else model.changes[current]={from:v.original,to:next};
      unresolved.delete(String(current));
      v.el.textContent=next;
      if(typeof window.renderMathInElement==='function'){
        try{window.renderMathInElement(v.el,{trust:false,throwOnError:false,maxExpand:500,maxSize:20});}catch(_){}
      }
      v.el.classList.toggle('fxm-changed',model.changes[current]?.to!==model.saved[current]?.to);
      el('jump').options[current].textContent=label(current);
      dialog.close();status();v.el.scrollIntoView({block:'center'});
    };
    el('save').onclick=async()=>{
      if(busy||!dirty||conflict)return;
      busy=true;status();note('Se salvează…');
      let outcome='';
      try{
        const {data,error}=await model.db.auth.getUser();
        if(error||data?.user?.id!==model.userId)throw Error('session');
        const q=model.revision
          ? model.db.from(table).update({changes:model.changes}).eq('slug',model.slug).eq('revision',model.revision)
          : model.db.from(table).insert({slug:model.slug,changes:model.changes});
        const r=await q.select('revision').maybeSingle();
        if(r.error?.code==='23505'||(!r.error&&!r.data?.revision)){conflict=true;return;}
        if(r.error)throw r.error;
        model.revision=r.data.revision;
        model.saved={...model.changes};
        list.forEach(v=>v.el.classList.remove('fxm-changed'));
        outcome='Modificări salvate. Accesul elevilor a rămas neschimbat.';
      }catch(err){
        outcome=err.message==='session'?'Sesiunea s-a schimbat. Reconectează-te din portal.':
          err.code==='42501'?'Verifică rolul și accesul la pagina originală.':'Salvarea nu a fost confirmată. Păstrează pagina deschisă și verifică sesiunea.';
      }finally{busy=false;status();if(outcome)note(outcome);}
    };
    window.addEventListener('beforeunload',event=>{
      if(dirty||(dialog.open&&el('text').value!==value(current))){event.preventDefault();event.returnValue='';}
    });
    status();
  }
  window.FXMathTextEditor={load};
})();

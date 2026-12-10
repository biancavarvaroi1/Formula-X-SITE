(() => {
  const db = window.fxSupabaseClient;
  const logout = document.getElementById('fx-logout');
  if (!db || !logout) return;

  const openButton = document.createElement('button');
  openButton.type = 'button';
  openButton.className = 'fx-secondary-btn';
  openButton.textContent = 'Șterge contul';
  openButton.setAttribute('aria-haspopup', 'dialog');
  const contact = logout.parentElement.querySelector('a');
  if (contact) contact.textContent = 'Solicită informații despre datele tale';
  (contact || logout).after(openButton);

  const dialog = document.createElement('dialog');
  dialog.setAttribute('aria-labelledby', 'fx-delete-title');
  dialog.setAttribute('aria-describedby', 'fx-delete-description');
  dialog.style.cssText = 'box-sizing:border-box;width:min(28rem,calc(100% - 2rem));max-height:85dvh;overflow:auto;padding:1.5rem;border:1px solid #b6c8d8;border-radius:1rem;color:#172e47;background:white;margin:auto;box-shadow:0 12px 48px #132a4350';
  dialog.innerHTML = `
    <h2 id="fx-delete-title" style="font-size:1.4rem;margin:0 0 .75rem">Ștergi definitiv contul?</h2>
    <p id="fx-delete-description" style="line-height:1.5">Vei pierde profilul, rezultatele la teste și accesul la lecțiile din acest cont. Ștergerea este definitivă.</p>
    <p data-email style="margin:.75rem 0;font-weight:600;overflow-wrap:anywhere"></p>
    <p data-status role="status" style="margin:.75rem 0"></p>
    <a data-help hidden href="mailto:formulax05@gmail.com?subject=Cerere%20de%20%C8%99tergere%20a%20contului">Solicită ștergerea prin e-mail</a>
    <div style="display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.65rem;margin-top:1rem">
      <button type="button" class="fx-secondary-btn" data-cancel autofocus>Păstrează contul</button>
      <button type="button" class="fx-secondary-btn" data-confirm style="background:#8c2330;color:white;border-color:#8c2330" disabled>Șterge definitiv</button>
    </div>`;
  document.body.append(dialog);
  const cancel = dialog.querySelector('[data-cancel]');
  const confirm = dialog.querySelector('[data-confirm]');
  const status = dialog.querySelector('[data-status]');
  const help = dialog.querySelector('[data-help]');
  let owner = null;
  let request = 0;
  let submitting = false;
  const showError = message => {
    status.textContent = message;
    help.hidden = false;
  };

  cancel.onclick = () => dialog.close();
  dialog.addEventListener('cancel', event => { if (submitting) event.preventDefault(); });
  dialog.addEventListener('close', () => { request++; owner = null; });
  openButton.onclick = async () => {
    const current = ++request;
    owner = null;
    confirm.disabled = true;
    help.hidden = true;
    dialog.querySelector('[data-email]').textContent = '';
    status.textContent = 'Se verifică sesiunea…';
    dialog.showModal();
    cancel.focus();
    try {
      const { data, error } = await db.auth.getUser();
      if (current !== request) return;
      if (error || !data.user) throw new Error();
      const user = data.user;
      dialog.querySelector('[data-email]').textContent = user.email || '';
      const eligibility = await db.rpc('fx_delete_my_student_account', {expected_user: user.id, confirmed: false});
      if (current !== request) return;
      if (eligibility.error) throw new Error();
      if (eligibility.data !== true) {
        showError('Ștergerea din profil este disponibilă doar pentru conturile de elev.');
        return;
      }
      owner = user.id;
      confirm.disabled = false;
      status.textContent = '';
    } catch {
      if (current === request) showError('Ștergerea directă este momentan indisponibilă. Poți reveni sau ne poți scrie.');
    }
  };

  confirm.onclick = async () => {
    if (!owner || submitting) return;
    submitting = true;
    confirm.disabled = cancel.disabled = true;
    help.hidden = true;
    status.textContent = 'Se șterge contul…';
    try {
      const result = await db.rpc('fx_delete_my_student_account', {expected_user: owner, confirmed: true});
      if (result.error || result.data !== true) throw new Error();
    } catch {
      showError('Nu am putut confirma ștergerea. Verifică sesiunea și încearcă din nou.');
      submitting = false;
      cancel.disabled = false;
      confirm.disabled = false;
      return;
    }
    // Serverul a șters contul și sesiunile. Închide și sesiunea de pe acest dispozitiv.
    try {
      const { data } = await db.auth.getSession();
      if (data.session?.user.id === owner) await db.auth.signOut({scope:'local'});
    } catch { /* Reîncărcarea va verifica sesiunea din nou. */ }
    window.alert('Contul tău Formula X a fost șters.');
    window.location.replace('/#cont');
    window.location.reload();
  };
})();

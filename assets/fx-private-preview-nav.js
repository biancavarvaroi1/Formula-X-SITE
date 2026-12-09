/* Private preview shortcut; presentation only. Supabase RLS controls the data. */
(()=>{'use strict';
let client,version=0;
async function refresh(){
 const ticket=++version,link=document.getElementById('fx-bianca-math-preview');
 if(!link)return;link.hidden=true;
 try{
  client=window.FormulaXAuthClient||client;
  if(!client&&window.supabase)client=window.supabase.createClient('https://vooflhvdoutjplfbnahl.supabase.co','sb_publishable_iuJBis3q_83zNlYFER2AXQ_o8gzpDPA');
  if(!client)return;
  const {data,error}=await client.auth.getUser();if(error||!data?.user||ticket!==version)return;
  const staff=await client.from('staff_accounts').select('user_id,display_name,subject').eq('user_id',data.user.id).maybeSingle();
  if(ticket!==version||staff.error)return;
  link.hidden=!(staff.data?.subject==='romana'&&String(staff.data?.display_name||'').trim().toLowerCase()==='bianca varvaroi');
 }catch{}
}
async function start(){
 await refresh();if(client)client.auth.onAuthStateChange(()=>{const l=document.getElementById('fx-bianca-math-preview');if(l)l.hidden=true;setTimeout(refresh,0)});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
window.addEventListener('pageshow',refresh);
})();
/* Canonical library for students; retain staff course management. */
(()=>{'use strict';async function route(){
 const path=location.pathname;if(!/^\/cursuri\/(?:index\.html)?$/.test(path))return;
 try {
  if(!window.supabase||!window.FX_SUPABASE_URL||!window.FX_SUPABASE_ANON_KEY)return;
  const sb=window.FormulaXAuthClient||window.supabase.createClient(window.FX_SUPABASE_URL,window.FX_SUPABASE_ANON_KEY,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true,flowType:'pkce'}});
  const u=await sb.auth.getUser();
  if(!u.data?.user){location.replace('/biblioteca/');return}
  const p=await sb.rpc('get_my_staff_profile');
  if(!p.error&&!(Array.isArray(p.data)?p.data[0]:p.data))location.replace('/biblioteca/');
 }catch{/* Keep the existing page usable if auth service is unavailable. */}
}
route();
})();
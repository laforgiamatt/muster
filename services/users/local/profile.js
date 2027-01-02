export function page(signed,origin){
 return `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Muster · Player profile</title>
<style>
*{box-sizing:border-box}body{max-width:720px;margin:auto;padding:24px 16px 64px;background:#141416;color:#f6f1e9;font:16px/1.5 system-ui}header{border-bottom:1px solid #795d36;display:flex;align-items:center;justify-content:space-between;padding-bottom:16px}a,summary{color:#e7c182}header b{font:700 23px Georgia;letter-spacing:4px}h1,h2{font-family:Georgia;margin:.6em 0}h1{font-size:36px}h2{font-size:23px}p,small{color:#d1c7b7}section,details{border:1px solid #4d4437;padding:16px;border-radius:8px;background:#211f1f;margin:14px 0}summary{cursor:pointer;font-weight:600}input,button,.go{color:inherit;border-radius:5px;padding:11px;font:inherit}input{width:100%;background:#171719;border:1px solid #766247;margin:6px 0 14px}button,.go{display:inline-block;color:#181713;background:#ebc889;border:0;cursor:pointer;font-weight:650;text-decoration:none}button.minor{background:none;color:#f3cb8c;font-size:14px}#stats{padding:15px;background:#382d1b;border-left:3px solid #e7c182;font-weight:bold}#error{position:sticky;top:0;color:#ffd4bd;background:#482620}#error:not(:empty){padding:12px}div,pre,summary{overflow-wrap:anywhere}pre{white-space:pre-wrap;font:inherit}
[hidden]{display:none!important}button{min-height:44px}button:disabled{opacity:.6}#error{z-index:1}
h1{font-size:clamp(27px,6vw,40px);line-height:1.12;overflow-wrap:anywhere}
.kicker{font-size:12px;text-transform:uppercase;letter-spacing:2px;color:#efc885;font-weight:bold;margin:24px 0 6px}
#stats{background:linear-gradient(115deg,#493622,#221e19);border-radius:5px}
#stats strong{display:block;font:700 23px Georgia;margin:5px 0}
#stats small{font-weight:400}select{background:#171719;color:white;width:100%;padding:12px;font:inherit;margin:8px 0 15px}
#groups div{padding:12px 0;border-bottom:1px solid #544830}#groups span{display:block;color:#d6c9b5}
#lookup{margin-bottom:8px}#link{margin-top:16px}summary{min-height:32px}#settings{margin-top:28px}
</style>
<header><b>MUSTER</b><a href="/">Open builder</a></header>
<div class="kicker">Muster Local · Separate profile</div>
<div id="error" role="status"></div>
${signed ? `<div id="account" hidden>
<h1 id="name"></h1>
${origin?'<p id="liveStatus" role="status"></p><script>'+LIVE_CLIENT+'</script>':''}
<p id="welcome" hidden>Profile created. You can link a playgroup now or come back later with your passkey.</p>
<div id="stats"></div>
<details id="models"><summary>My collections</summary>
<p>In Muster, choose My collection → Save to account or Restore from account. Each army has a separate copy. Only model counts transfer.</p>
<div id="transfer" hidden><h2 id="transferTitle"></h2><p id="transferInfo"></p><ul id="previewCounts"></ul><button id="confirmTransfer">Save to profile</button></div>
<p id="collectionMessage" role="status"></p><div id="stored"></div></details>
<details id="campaign"><summary>Rosters &amp; Battle Honours</summary>
<p>Choose a file from Muster → Rosters → Share file. Only the roster name, faction and unit slots are stored. Awards are private campaign records and do not change matched-play rules.</p>
<form id="campaignAdd"><label>Roster name<input id="campaignName" required maxlength=64></label>
<label>Muster roster JSON<input type=file id="armyFile" required accept=".json"></label><button>Add roster</button></form>
<p id="awardStatus" role="status"></p><div id="awardList"></div></details>
<script>${HONOUR_CLIENT}</script>
<script>${MODEL_CLIENT}</script>
<section><h2>My groups</h2><div id="groups"></div>
<form id="link">
<label>Invite code<input id="code" maxlength="32" required autocomplete="off" spellcheck="false" autocapitalize="characters" placeholder="From Game history → Invite"></label>
<button type="button" id="lookup">Find group</button>
<div id="found" hidden>
<h3 id="group"></h3><p id="help"></p>
<label id="picker">My name in this group<select id="alias" required></select></label>
<button id="confirm">Link group</button>
</div>
</form>
<small>Choose your existing player name, even if it differs from your profile. Linking filters your results without reserving a name.</small>
</section>
<h2>Recent battles</h2><p>Latest 100 shared results. Device-only games stay in your browser.</p><div id="games"></div>
<details id="settings"><summary>Profile settings</summary>
<p id="tag"></p>
<form id="save"><label>Display name<input id="nickname" required maxlength="32" autocomplete="nickname"></label><button>Save name</button></form>
<p>Changing this name keeps your linked players and results. Keep access to your passkey to sign in again.</p>
<button class="minor" id="erase">Delete profile</button></details>
<button data-auth="logout">Sign out</button></div>
<script>
const el=id=>document.getElementById(id)
function line(parent,tag,text){
 const node=document.createElement(tag);node.textContent=text;parent.append(node);return node
}
const code=()=>{const c=el('code').value.trim();return c.length===32?c.toLowerCase():c.toUpperCase()}
let pending=false, foundCode=''
function reset(){
 foundCode='';el('found').hidden=true;el('alias').replaceChildren();el('alias').disabled=true
}
el('code').oninput=reset
el('code').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();el('lookup').click()}}
el('lookup').onclick=()=>{reset();update({action:'lookup',code:code()})}
let profileRevision
async function update(data){
 if(pending)return
 pending=true
 const buttons=document.querySelectorAll('#account button')
 buttons.forEach(b=>b.disabled=true)
 try{
 el('error').textContent=''
 const res=await fetch('/account',data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{cache:'no-store'})
 if(res.status===401)return location.replace('/profile')
 const r=await res.json()
 if(data?.action==='erase'&&res.ok)return location.replace('/profile')
 if(!res.ok)throw Error(r.error||'Could not load profile. Try signing in again.')
 if(data?.action==='lookup'){
  if(code()!==data.code)return
  foundCode=data.code
  el('group').textContent=r.name
  el('found').hidden=false
  el('confirm').hidden=el('picker').hidden=!r.members.length
  el('help').textContent=r.members.length?'Select the name used on your scorecards. If missing, use Game history → Add player first.':'Add a player in Game history, then find this group again.'
  el('alias').disabled=!r.members.length
  el('alias').add(new Option('Choose a player',''))
  for(const m of r.members)el('alias').add(new Option(m,m))
  el('alias').value=r.members.find(m=>m.toLowerCase()===el('nickname').value.trim().toLowerCase())||''
  el('group').scrollIntoView({block:'nearest'})
  return
 }
 if(r.live){profileRevision=r.live.revision;window.watchProfile(r.live)}
 el('account').hidden=false;el('nickname').value=r.name;el('name').textContent=r.name
 el('welcome').hidden=location.search!=='?created=1'||r.groups.length>0
 history.replaceState(null,'','/profile')
 el('tag').textContent='Player ID · '+r.tag
 el('code').value='';reset()
 el('groups').replaceChildren();el('games').replaceChildren()
 if(!r.groups.length)line(el('groups'),'p','Link an existing playgroup to see past battles. Get a private code from a friend or create a group in Game history.')
 let w=0,d=0,l=0,diff=0
 for(const g of r.groups){
  const row=line(el('groups'),'div',g.name+' · '+g.player+' ')
  const a=r.record.find(s=>s.membership===g.id)
  if(a){
   w+=a.wins;d+=a.draws;l+=a.losses;diff+=a.diff
   line(row,'span',a.wins+' W · '+a.draws+' D · '+a.losses+' L')
  }
  const remove=line(row,'button','Unlink');remove.className='minor';remove.onclick=()=>update({action:'unlink',id:g.id})
 }
 const stats=el('stats');stats.replaceChildren()
 line(stats,'small','All linked groups · '+(w+d+l)+(w+d+l===1?' battle':' battles'))
 line(stats,'strong',w+' W   /   '+d+' D   /   '+l+' L')
 line(stats,'small',(w+d+l?Math.round(100*w/(w+d+l))+'% wins · ':'')+(diff>0?'+':'')+diff+' VP difference')
 for(const game of r.games){
  const group=r.groups.find(g=>g.id===game.membership)
  let a=game.a,b=game.b;if(a.player!==group.player)[a,b]=[b,a]
  const card=line(el('games'),'details','')
  line(card,'summary',game.date+' · '+group.name+' · '+a.player+' '+a.vp+' – '+b.vp+' '+b.player)
  for(const v of [a,b])line(card,'pre',v.army+'\\n'+v.units)
 }
 if(!r.games.length)line(el('games'),'p','No shared games yet.')
 if(data?.action==='link')el('stats').scrollIntoView({block:'center'})
 }catch(e){el('error').textContent=e.message+' Reload to retry.'}
 finally{pending=false;buttons.forEach(b=>b.disabled=false)}
}
el('save').onsubmit=e=>{e.preventDefault();update({action:'save',revision:profileRevision,name:el('nickname').value})}
el('link').onsubmit=e=>{e.preventDefault();if(foundCode&&code()===foundCode&&el('alias').value)update({action:'link',code:foundCode,player:el('alias').value})}
el('erase').onclick=()=>{if(confirm('Remove your profile, cloud collections, honours and group links? Shared games will stay in the group.'))update({action:'erase'})}
update()
</script>` : `<h1>One record for all your playgroups</h1>
<p>See your results across groups and devices. Your group nicknames can be different.</p>
<button data-auth="signin">Sign in with a passkey</button>
<section><h2>New to Muster?</h2>
<label>Display name<input id="nick" maxlength="32" autocomplete="nickname" placeholder="Your nickname"></label>
<button data-auth="register">Create profile</button>
<p>Approve your device’s unlock prompt to save a passkey. Choose a synced passkey for other devices. There is no email reset.</p>
<small>You can link a group after signup. No code or ChatGPT account required.</small></section>
<a href="/">Continue as a guest</a>` }
<script>${AUTH_CLIENT}</script></html>`
}

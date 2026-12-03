const $ = id => document.getElementById(id);
let uid=1, users=[], doc=null, dirty=false, busy=false;
const status = msg => $('status').textContent=msg;
if(typeof Quill==='undefined') status('Editor failed to load. Check internet connection and refresh.');
const editor=new Quill('#editor',{theme:'snow',placeholder:'Start writing...',modules:{toolbar:[[{header:[1,2,3,false]}],['bold','italic','underline'],[{list:'ordered'},{list:'bullet'}],['clean']]},formats:['header','bold','italic','underline','list']});
async function api(path,method='GET',body){const headers={'X-User-ID':String(uid)};if(body && !(body instanceof FormData)){headers['Content-Type']='application/json';body=JSON.stringify(body);}const r=await fetch(path,{method,headers,body});const data=await r.json();if(!r.ok)throw Error(data.error||'Request failed');return data;}
async function run(fn){if(busy)return;busy=true;try{await fn();}catch(e){status('Error: '+e.message);}finally{busy=false;}}
const leave=()=>!dirty||confirm('Discard unsaved changes?');
function changed(){if(doc){dirty=true;status('Unsaved changes');}}
editor.on('text-change',(_,__,source)=>{if(source==='user')changed();});$('title').oninput=changed;
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue='';}});
async function list(){const docs=await api('/api/documents');for(const [id,access] of [['owned','owned'],['shared','shared']]){const el=$(id);el.replaceChildren();const items=docs.filter(d=>d.access===access);if(!items.length){el.textContent='No documents yet';continue;}for(const d of items){const b=document.createElement('button');b.textContent=d.title;b.classList.toggle('active',doc?.id===d.id);b.onclick=()=>run(async()=>{if(leave())await open(d.id);});el.append(b);}}}
async function open(id){const d=await api('/api/documents/'+id);editor.setContents(JSON.parse(d.content),'silent');doc=d;$('title').value=d.title;$('owner').textContent='Owner: '+(users.find(u=>u.id===d.owner_id)?.name||'Unknown');$('share').hidden=d.owner_id!==uid;$('welcome').hidden=true;$('panel').hidden=false;dirty=false;status('Document opened');await list();}
$('create').onclick=()=>run(async()=>{if(!leave())return;const d=await api('/api/documents','POST',{title:'Untitled document'});await open(d.id);$('title').focus();});
$('save').onclick=()=>run(async()=>{if(!doc)return;const title=$('title').value,content=JSON.stringify(editor.getContents());await api('/api/documents/'+doc.id,'PUT',{title,content});dirty=$('title').value!==title||JSON.stringify(editor.getContents())!==content;status(dirty?'Unsaved changes':'All changes saved');await list();});
$('user').onchange=()=>{const next=Number($('user').value);if(busy||!leave()){$('user').value=String(uid);return;}run(async()=>{uid=next;doc=null;dirty=false;$('panel').hidden=true;$('welcome').hidden=false;status('');await list();});};
$('import').onclick=()=>{if(!busy)$('file').click();};$('file').onchange=()=>run(async()=>{const f=$('file').files[0];$('file').value='';if(!f||!leave())return;const form=new FormData();form.append('file',f);const d=await api('/api/import','POST',form);await open(d.id);status('File imported successfully');});
$('share').onclick=()=>{if(busy||!doc)return;$('target').replaceChildren();for(const u of users.filter(u=>u.id!==uid))$('target').add(new Option(u.name,u.id));$('dialog').showModal();};$('cancel').onclick=()=>$('dialog').close();$('grant').onclick=()=>run(async()=>{await api('/api/documents/'+doc.id+'/share','POST',{user_id:Number($('target').value)});$('dialog').close();status('Document shared successfully');});
run(async()=>{users=await api('/api/users');for(const u of users)$('user').add(new Option(u.name,u.id));$('user').value=String(uid);await list();});

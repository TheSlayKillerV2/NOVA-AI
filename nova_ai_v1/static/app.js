const form=document.getElementById('chatForm');
const input=document.getElementById('prompt');
const messagesEl=document.getElementById('messages');
const welcome=document.getElementById('welcome');
const send=document.querySelector('.send');
let history=[];
function addMessage(role,text,extra=''){
  const node=document.createElement('div');
  node.className=`message ${role} ${extra}`;
  node.textContent=text;
  messagesEl.appendChild(node);
  node.scrollIntoView({behavior:'smooth',block:'end'});
  return node;
}
async function sendMessage(text){
  if(!text.trim())return;
  welcome.style.display='none';
  addMessage('user',text);
  history.push({role:'user',content:text});
  input.value='';input.style.height='auto';send.disabled=true;
  const typing=document.createElement('div');typing.className='typing';typing.textContent='NOVA is thinking…';messagesEl.appendChild(typing);
  try{
    const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({messages:history})});
    const data=await res.json();
    typing.remove();
    if(!res.ok)throw new Error(data.error||'Something went wrong.');
    history.push({role:'assistant',content:data.reply});
    addMessage('assistant',data.reply);
  }catch(err){typing.remove();addMessage('assistant',err.message,'error');}
  finally{send.disabled=false;input.focus();}
}
form.addEventListener('submit',e=>{e.preventDefault();sendMessage(input.value)});
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();form.requestSubmit()}});
input.addEventListener('input',()=>{input.style.height='auto';input.style.height=Math.min(input.scrollHeight,160)+'px'});
document.querySelectorAll('.suggestion').forEach(btn=>btn.addEventListener('click',()=>sendMessage(btn.dataset.prompt)));
document.getElementById('newChat').addEventListener('click',()=>{history=[];messagesEl.innerHTML='';welcome.style.display='block';input.focus()});

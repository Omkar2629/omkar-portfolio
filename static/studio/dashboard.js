const menu=document.querySelector('.menu'),sidebar=document.querySelector('aside');
function openNav(on){
  sidebar.classList.toggle('open',on);
  menu.setAttribute('aria-expanded',String(on));
}
if(menu){
  menu.onclick=()=>openNav(!sidebar.classList.contains('open'));
  document.addEventListener('keydown',event=>{if(event.key==='Escape')openNav(false)});
  document.addEventListener('click',event=>{if(!sidebar.contains(event.target)&&!menu.contains(event.target))openNav(false)});
}
const list=document.getElementById('order');
if(list){
  let dragged=null,busy=false;
  const result=document.getElementById('result');
  async function move(source,target,after){
    if(busy||!target||!source||source===target)return;
    busy=true;
    if(after)target.after(source);else target.before(source);
    result.textContent='Saving…';
    const data=new FormData();
    list.querySelectorAll('[data-id]').forEach(row=>data.append('order',row.dataset.id));
    try{
      const r=await fetch('/dashboard/projects/order/',{method:'POST',body:data,headers:{'X-CSRFToken':list.querySelector('input').value}});
      if(!r.ok||!(await r.json()).saved)throw Error();
      result.textContent='Order saved.';
    }catch{alert('Could not save order. Reloading the saved list.');location.reload()}
    finally{busy=false}
  }
  list.querySelectorAll('.row').forEach(row=>{
    row.draggable=matchMedia("(pointer:fine)").matches;
    row.querySelectorAll('img,a').forEach(el=>el.draggable=false);
    row.ondragstart=e=>{dragged=row;e.dataTransfer.setData('text/plain',row.dataset.id);row.classList.add('moving')};
    row.ondragend=()=>{dragged=null;row.classList.remove('moving')};
    row.ondragover=e=>e.preventDefault();
    row.ondrop=e=>{e.preventDefault();move(dragged,row,e.clientY>row.getBoundingClientRect().top+row.offsetHeight/2)};
    row.querySelectorAll('button').forEach(b=>b.onclick=()=>{
      const down=b.dataset.step==='1';
      const target=down?row.nextElementSibling:row.previousElementSibling;
      if(target?.dataset.id)move(row,target,down);
    });
  });
}

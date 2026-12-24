const menu=document.querySelector('.menu'), nav=document.querySelector('nav');
function expand(on){
  menu.setAttribute('aria-expanded',String(on));
  nav.classList.toggle('open',on);
}
menu.onclick=()=>expand(!nav.classList.contains('open'));
document.addEventListener('click',e=>{if(!menu.contains(e.target))expand(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){expand(false);menu.focus()}});
const links=[...nav.querySelectorAll('a')];
function active(){
  const current=links.filter(a=>document.querySelector(a.hash).getBoundingClientRect().top<150).pop()||links[0];
  links.forEach(a=>a.classList.toggle('active',a===current));
}
window.addEventListener('scroll',active,{passive:true});active();
document.querySelectorAll('[data-open]').forEach(a=>{
  const modal=document.getElementById(a.dataset.open);
  a.onclick=e=>{if(modal.showModal&&!e.ctrlKey&&!e.metaKey){e.preventDefault();modal.showModal()}};
});
const wave = document.querySelector('.wave');
const paths = Array.from({length:24},(_,i)=>
  '<path d="M 4 '+(410-i*6)+' C 135 '+(398-i*10)+' 205 '+(10+i*9)+' 362 '+(168+i*6)+' S 552 '+(22+i*11)+' 590 '+(35+i*7)+'"/>'
);
wave.innerHTML='<svg viewBox="0 0 595 448" preserveAspectRatio="none">'+paths.join('')+'</svg>';
document.querySelectorAll('dialog').forEach(dialog=>{
  const dismiss=()=>{
    if(matchMedia('(prefers-reduced-motion: reduce)').matches){dialog.close();return}
    if(dialog.classList.contains('closing'))return;
    dialog.classList.add('closing');
    setTimeout(()=>{dialog.close();dialog.classList.remove('closing')},165);
  };
  dialog.addEventListener('cancel',e=>{e.preventDefault();dismiss()});
  dialog.querySelector('form').onsubmit=e=>{e.preventDefault();dismiss()};
  dialog.onclick=e=>{
    const r=dialog.getBoundingClientRect();
    if(e.target===dialog && (e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom)) dismiss();
  };
});

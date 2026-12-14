(()=>{
const get=s=>document.querySelector(s),toc=get('#chapter'),dialog=get('#drawing');
const closeMenu=()=>{document.body.classList.remove('menu');get('#menu').setAttribute('aria-expanded','false')};
get('#inpage').onclick=()=>{closeMenu();toc.showModal()};
toc.addEventListener('click',e=>{if(e.target.closest('a')||e.target===toc)toc.close()});
document.querySelectorAll('.zoom').forEach(a=>a.onclick=e=>{if(e.ctrlKey||e.metaKey)return;e.preventDefault();const img=dialog.querySelector('img');img.src=a.href;img.alt=a.querySelector('img').alt;dialog.showModal();dialog.scrollTo(0,0)});
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
const links=[...document.querySelectorAll('.toc a')].slice(0,10);
const parts=links.map(item=>document.getElementById(item.hash.slice(1)));
let last=-2;
function mark(){const i=parts.reduce((k,item,index)=>item.getBoundingClientRect().top<154?index:k,-1);if(last!==i){links.forEach((item,index)=>item.classList.toggle('active',index===i));last=i}}
const landing=location.hash;
if(landing && landing.length>1) {
 const anchor=document.getElementById(decodeURIComponent(landing.slice(1)));
 if(anchor) {
  const pin=()=>{if(location.hash===landing)anchor.scrollIntoView({behavior:'instant',block:'start'})};
  pin();
  document.fonts.ready.then(()=>{if(Math.abs(anchor.getBoundingClientRect().top)<450)pin()})
 }
}
mark();document.addEventListener('scroll',mark,{passive:true});
document.querySelectorAll('.katex-display').forEach(el=>{el.setAttribute('tabindex','0')});
})();

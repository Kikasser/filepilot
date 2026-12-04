'use strict';
(()=>{
// Public contact link, translated and available without form or account.
const footer=document.querySelector('footer');
if(footer&&!footer.querySelector('a[href^="mailto:franvidalmartinezz@gmail.com"]')){
 const labels={"es": "Contacto por correo", "en": "Email contact", "fr": "Contact par e-mail", "de": "Kontakt per E-Mail", "pt": "Contacto por e-mail", "it": "Contatto via e-mail"};
 const a=document.createElement('a');a.href='mailto:franvidalmartinezz@gmail.com';a.textContent=labels[document.documentElement.lang]||labels.en;
 (footer.querySelector('nav:not(.locale-links)')||footer).append(a);
}
const menus=[...document.querySelectorAll('.fp-nav details')];
menus.forEach(menu=>menu.addEventListener('toggle',()=>{if(menu.open)menus.filter(m=>m!==menu).forEach(m=>m.open=false)}));
document.addEventListener('click',event=>{for(const m of menus)if(!m.contains(event.target))m.open=false});
document.addEventListener('keydown',event=>{if(event.key==='Escape')menus.forEach(m=>m.open=false)});
const sel=document.querySelector('#language');if(sel&&!sel.onchange)sel.addEventListener('change',()=>location.href=sel.value);
const groups=[...document.querySelectorAll('.fp-category')];if(!groups.length)return;
const buttons=[...document.querySelectorAll('[data-filter]')],search=document.querySelector('#search'),none=document.querySelector('#none');
let filter='all';
function update(){let count=0;for(const group of groups){let visible=0;for(const card of group.querySelectorAll('.card')){const show=(filter==='all'||card.dataset.kind===filter)&&card.textContent.toLocaleLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu,'').includes(search.value.toLocaleLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu,''));card.hidden=!show;if(show)visible++}group.hidden=!visible;count+=visible}none.hidden=count>0;buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter===filter)))}
buttons.forEach(b=>b.addEventListener('click',()=>{filter=b.dataset.filter;update()}));search.addEventListener('input',update);
function hash(){let key=decodeURIComponent(location.hash.slice(1));if(key.startsWith('cat-')){filter='all';search.value='';update();document.getElementById(key)?.scrollIntoView()}}
window.addEventListener('hashchange',hash);hash();
})();

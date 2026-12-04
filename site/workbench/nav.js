'use strict';
(()=>{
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

/* Author/contact navigation: direct links to a first-party page; no automatic mail client. */
;(()=>{const labels={"es": "Sobre mí y contacto", "en": "About me and contact", "fr": "À propos de moi et contact", "de": "Über mich und Kontakt", "pt": "Sobre mim e contacto", "it": "Chi sono e contatti"};const fix=()=>{const lang=document.documentElement.lang.split('-')[0],label=labels[lang]||labels.en,target=(lang==="es"?"/":"/"+lang+"/")+"contact/";if(location.pathname.replace(/\/$/,"")===target.replace(/\/$/,""))return;
const navs=[...document.querySelectorAll('header a,footer a,nav a,.nova-contact a')];for(const a of navs){const href=a.getAttribute('href')||"",txt=a.textContent.trim(),low=txt.toLowerCase();if((href.startsWith("mailto:franvidalmartinezz@gmail.com")&&!low.includes("@"))||(/\/(legal|aviso-legal)(?:\/|\.html)?$/.test(href)&&/contact|kontakt|contatt|corr[eé]o/i.test(low))||/\/contact\/$/.test(href)){a.setAttribute("href",target);a.textContent=label}}
const footer=document.querySelector("footer");if(footer&&!footer.querySelector('a[href="'+target+'"]')){const a=document.createElement("a");a.href=target;a.textContent=label;(footer.querySelector("nav:not(.locale-links):not(.language-links),.footlinks")||footer).append(a)}};
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",fix);else fix();window.addEventListener("load",fix);})();

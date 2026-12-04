'use strict';
/* Portfolio usage events: only trusted actions and affirmative consent; no inputs or result values. */
const portfolioEvent = (() => {
  const sent = new Set();
  return (name) => {
    try {
      if (!['calculator_used','result_generated','download_requested','comparison_completed','file_processed'].includes(name) || sent.has(name) || location.hostname !== 'fileilotfvm.pages.dev' || navigator.globalPrivacyControl === true  || !Array.isArray(window.dataLayer)) return;
      const fc = window.googlefc, statuses = fc?.ConsentModePurposeStatusEnum;
      if (!statuses || typeof statuses.CONSENT_MODE_PURPOSE_STATUS_GRANTED !== 'number' || fc.getGoogleConsentModeValues?.()?.analyticsStoragePurposeConsentStatus !== statuses.CONSENT_MODE_PURPOSE_STATUS_GRANTED) return;
      if (!window.google_tag_manager?.['GTM-K2ZHS7DB']) return;
      window.dataLayer.push({event:name}); sent.add(name);
    } catch (_) { /* Measurement must never interrupt a tool. */ }
  };
})();
/* Shared Google Tag Manager: load only on the production domain after affirmative analytics consent. */
(function () {
  if (location.hostname !== 'fileilotfvm.pages.dev' || !window.gtag || !window.dataLayer ||
      !document.querySelector('script[src*="pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"]')) return;
  window.googlefc = window.googlefc || {};
  window.googlefc.callbackQueue = window.googlefc.callbackQueue || [];
  window.googlefc.callbackQueue.push({CONSENT_MODE_DATA_READY: function () {
    var fc = window.googlefc;
    var statuses = fc.ConsentModePurposeStatusEnum;
    var consent = fc.getGoogleConsentModeValues && fc.getGoogleConsentModeValues();
    if (!statuses || !consent || consent.analyticsStoragePurposeConsentStatus !== statuses.CONSENT_MODE_PURPOSE_STATUS_GRANTED) return;
    if (document.getElementById('google-tag-manager') || document.querySelector('script[src*="googletagmanager.com/gtm.js?id=GTM-K2ZHS7DB"]')) return;
    window.gtag('consent', 'update', {analytics_storage: 'granted'});
    window.dataLayer.push({'gtm.start': Date.now(), event: 'gtm.js'});
    var tag = document.createElement('script');
    tag.id = 'google-tag-manager'; tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-K2ZHS7DB';
    document.head.appendChild(tag);
  }});
})();

const root=document.querySelector('main'),tool=root.dataset.tool;
const T=JSON.parse(document.querySelector('#dictionary').textContent),lang=document.documentElement.lang;
const $=id=>document.getElementById(id);
const select=$('language');select.onchange=()=>location.href=select.value;
if($('search')){
 let category='all';function filter(){let n=0;const q=$('search').value.trim().toLocaleLowerCase(lang);document.querySelectorAll('.card').forEach(a=>{a.hidden=(category!=='all'&&a.dataset.kind!==category)||!a.textContent.toLocaleLowerCase(lang).includes(q);if(!a.hidden)n++});$('none').hidden=!!n}
 $('search').oninput=filter;document.querySelectorAll('[data-filter]').forEach(b=>b.onclick=()=>{category=b.dataset.filter;document.querySelectorAll('[data-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));filter()});filter();
}
if($('form'))init();
function init(){
 const input=$('files'),form=$('form'),result=$('output'),submit=$('submit');
 let queue=[],urls=[],version=0;
 const size=n=>new Intl.NumberFormat(lang,{maximumFractionDigits:1}).format(n<1024?n:n<1048576?n/1024:n/1048576)+(n<1024?' B':n<1048576?' KB':' MB');
 function reset(){version++;urls.forEach(URL.revokeObjectURL);urls=[];result.replaceChildren();result.textContent=T.waiting}
 function finish(blob,name,count){let a=document.createElement('a');a.className='dl';a.href=URL.createObjectURL(blob);urls.push(a.href);a.download=name;a.textContent=T.download+' · '+name+' · '+size(blob.size)+(count?' · '+count+' '+T.pages:'');result.append(a);if (blob.size>0)portfolioEvent('file_processed');a.addEventListener('click',event=>{if(event.isTrusted)portfolioEvent('download_requested')})}
 function showQueue(){reset();$('list').replaceChildren();queue.forEach((f,i)=>{const item=document.createElement('div');item.className='queue';let title=document.createElement('span');title.textContent=(i+1)+'. '+f.name+' · '+size(f.size);item.append(title);
 for(const [name,symbol,action,disabled] of [[T.up,'↑',()=>{[queue[i-1],queue[i]]=[queue[i],queue[i-1]]},i===0],[T.down,'↓',()=>{[queue[i+1],queue[i]]=[queue[i],queue[i+1]]},i===queue.length-1],[T.remove,'×',()=>queue.splice(i,1),false]]){const b=document.createElement('button');b.type='button';b.textContent=symbol;b.setAttribute('aria-label',name+' '+f.name);b.disabled=disabled;b.onclick=()=>{action();showQueue()};if(input.multiple||symbol==='×')item.append(b)}$('list').append(item)});submit.disabled=queue.length<(tool==='unir'?2:1)}
 if(input){const add=files=>{if(!files.length)return;queue=input.multiple?[...queue,...files]:[files[0]];showQueue()};input.onchange=()=>{add([...input.files]);input.value=''};const drop=$('drop');['dragover','dragenter'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.add('over')}));drop.ondragleave=()=>drop.classList.remove('over');drop.ondrop=e=>{e.preventDefault();drop.classList.remove('over');add([...e.dataTransfer.files])};showQueue()}
 form.addEventListener('input',e=>{if(e.target!==input)reset()});
 if(tool==='texto')for(const k of ['left','right']){$(k+'file').onchange=async e=>{let f=e.target.files[0];if(!f)return;try{$(k).value=await f.text();reset()}catch{result.textContent=T.problem}}}
 async function pdf(batch){const {PDFDocument}=PDFLib;const doc=await PDFDocument.create();
 if(tool==='unir'){for(const f of batch){let src=await PDFDocument.load(await f.arrayBuffer());for(const pg of await doc.copyPages(src,src.getPageIndices()))doc.addPage(pg)}}
 else if(tool==='jpg-a-pdf'){for(const f of batch){const im=await doc.embedJpg(await f.arrayBuffer());const k=Math.min(1,842/Math.max(im.width,im.height));let w=im.width*k,h=im.height*k;doc.addPage([w,h]).drawImage(im,{x:0,y:0,width:w,height:h})}}
 else{const src=await PDFDocument.load(await batch[0].arrayBuffer());let len=src.getPageCount();const chunks=$('ranges').value.split(',').map(v=>{let m=/^(\d+)(?:\s*-\s*(\d+))?$/.exec(v.trim());if(!m)throw Error();let a=+m[1],b=+(m[2]||a);if(a<1||b<a||b>len)throw Error();return [a,b]});const outputs=[];
 for(const [i,[a,b]] of chunks.entries()){const part=tool==='dividir'?await PDFDocument.create():doc;const pages=await part.copyPages(src,Array.from({length:b-a+1},(_,j)=>a+j-1));pages.forEach(p=>part.addPage(p));if(tool==='dividir')outputs.push([new Blob([await part.save()],{type:'application/pdf'}),'filepilot-'+(i+1)+'_'+a+'-'+b+'.pdf',pages.length])}if(tool==='dividir')return outputs}
 return [[new Blob([await doc.save()],{type:'application/pdf'}),'filepilot.pdf',doc.getPageCount()]]}
 async function imageFile(f){let src=URL.createObjectURL(f);let im=new Image();try{im.src=src;await im.decode();const k=tool==='comprimir'?Math.min(1,Number($('width').value)/im.naturalWidth):1;const canvas=document.createElement('canvas');canvas.width=Math.max(1,Math.round(im.naturalWidth*k));canvas.height=Math.max(1,Math.round(im.naturalHeight*k));let ct=canvas.getContext('2d'),mime='image/'+$('format').value;if(mime==='image/jpeg'){ct.fillStyle='#fff';ct.fillRect(0,0,canvas.width,canvas.height)}ct.drawImage(im,0,0,canvas.width,canvas.height);const b=await new Promise(resolve=>canvas.toBlob(resolve,mime,$('quality')?Number($('quality').value)/100:.94));if(!b||b.type!==mime)throw Error();return b}finally{URL.revokeObjectURL(src)}}
 function textDiff(a,b){if(a===b)return T.identical;const aa=a?a.split(/\r\n|\n|\r/):[],bb=b?b.split(/\r\n|\n|\r/):[];if(Math.max(aa.length,bb.length)>1500)return T.warning;
 const dp=Array.from({length:aa.length+1},()=>new Uint16Array(bb.length+1));for(let i=aa.length-1;i>=0;i--)for(let j=bb.length-1;j>=0;j--)dp[i][j]=aa[i]===bb[j]?1+dp[i+1][j+1]:Math.max(dp[i+1][j],dp[i][j+1]);let i=0,j=0,lines=[];
 while(i<aa.length||j<bb.length){if(i<aa.length&&j<bb.length&&aa[i]===bb[j]){i++;j++}else if(i<aa.length&&(j===bb.length||dp[i+1][j]>=dp[i][j+1])){lines.push('− '+(i+1)+' │ '+aa[i++])}else{lines.push('+ '+(j+1)+' │ '+bb[j++])}}return lines.join('\n')||T.identical}
 form.onsubmit=async e=>{e.preventDefault();if(!form.reportValidity())return;reset();const token=version;result.textContent=T.busy;const batch=queue.slice();submit.disabled=true;try{
 if(tool==='texto'){result.textContent=textDiff($('left').value,$('right').value);return}
 if(['word-a-pdf','pdf-a-word'].includes(tool)){const item=await FilePilotOffice[tool==='word-a-pdf'?'wordToPdf':'pdfToWord'](batch[0]);if(version===token){result.textContent=T.officeDone+'\n';finish(...item)}}
 else if(['unir','dividir','extraer','jpg-a-pdf'].includes(tool)){const downloads=await pdf(batch);if(version===token){result.textContent='';downloads.forEach(item=>finish(...item))}}
 else{let b=await imageFile(batch[0]);if(version===token){result.textContent=T.original+' · '+size(batch[0].size)+'\n'+T.result+' · '+size(b.size)+' ('+new Intl.NumberFormat(lang,{style:'percent',signDisplay:'exceptZero',maximumFractionDigits:1}).format(b.size/batch[0].size-1)+')';finish(b,'filepilot.'+$('format').value.replace('jpeg','jpg'))}}
 }catch(e){if(version===token)result.textContent=(e.message==='noText'?T.noText:e.message==='unsupportedText'?T.unsupportedText:null)||T.problem}finally{submit.disabled=input?queue.length<(tool==='unir'?2:1):false}}
}

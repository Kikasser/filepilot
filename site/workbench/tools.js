'use strict';
// Pure helpers exported for deterministic tests; browser code below has no network requests.
const FP = (() => {
  const units={B:1,kB:1000,MB:1000000,GB:1000000000,TB:1000000000000,KiB:1024,MiB:1048576,GiB:1073741824,TiB:1099511627776};
  function convert(v,from,to){return v*units[from]/units[to]}
  function duration(bytes,mbps,efficiency=100){return bytes*8/(mbps*1e6*efficiency/100)}
  function base64encode(s){let bytes=new TextEncoder().encode(s),str='';for(let i=0;i<bytes.length;i+=8192)str+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(str)}
  function base64decode(s){return new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(atob(s.replace(/\s/g,'')),c=>c.charCodeAt(0)))}
  function parseCSV(s,sep=','){
    s=s.replace(/^\uFEFF/,'');if(!s)return [];
    let rows=[],row=[],v='',state=0; // 0 start/unquoted, 1 quoted, 2 closed quote
    function cell(){row.push(v);v='';state=0}
    function line(){cell();rows.push(row);row=[]}
    for(let i=0;i<s.length;i++){let c=s[i];if(state===1){if(c==='"'){if(s[i+1]==='"'){v+='"';i++}else state=2}else v+=c;continue}
      if(c===sep){cell();continue}
      if(c==='\r'||c==='\n'){line();if(c==='\r'&&s[i+1]==='\n')i++;continue}
      if(state===2)throw Error('csv');
      if(c==='"'){if(v.length)throw Error('csv');state=1}else v+=c
    }
    if(state===1)throw Error('csv');if(v.length||row.length||state===2||!/[\r\n]$/.test(s))line();
    return rows
  }
  function csv(rows,sep=','){return rows.map(row=>row.map(c=>{c=String(c??'');return c.includes(sep)||/["\r\n]/.test(c)?'"'+c.replace(/"/g,'""')+'"':c}).join(sep)).join('\r\n')}
  function safeName(s){return s.replace(/[<>:"/\\|?*\u0000-\u001f]/g,'_').replace(/[. ]+$/,'')||'file'}
  function stats(s){return {bytes:new TextEncoder().encode(s).length,chars:[...s].length,words:s.trim()?s.trim().split(/\s+/u).length:0,lines:s?s.split(/\r\n|\r|\n/).length:0}}
  return {units,convert,duration,base64encode,base64decode,parseCSV,csv,safeName,stats}
})();
if(typeof module!=='undefined')module.exports=FP;
if(typeof document!=='undefined')(()=>{
  const form=document.querySelector('#fp-form');if(!form)return;
  const lang=document.documentElement.lang,es=lang==='es', L=(a,b)=>es?a:b;
  const $=id=>document.getElementById(id), out=$('fp-output'), status=$('fp-status'), btn=$('fp-run');
  const f=(id='files')=>Array.from($(id)?.files||[]), value=id=>$(id)?.value??'';
  const num=id=>Number(value(id)), txt=()=>value('text'), fmt=new Intl.NumberFormat(lang,{maximumFractionDigits:4}), n=v=>fmt.format(v);
  const bytes=v=>n(v)+' B · '+n(v/1e6)+' MB · '+n(v/1048576)+' MiB';
  let urls=[],generation=0;
  const reset=()=>{generation++;urls.forEach(URL.revokeObjectURL);urls=[];out.replaceChildren();status.textContent=''};
  function add(tag,s,parent=out,cls=''){const e=document.createElement(tag);e.textContent=s;if(cls)e.className=cls;parent.append(e);return e}
  function message(s){add('div',s,out,'fp-result')}
  function metric(a,b){add('small',a);add('strong',b,out,'fp-kpi')}
  function table(headers,rows){const wrap=add('div','',out,'fp-result-table'),t=add('table','',wrap),head=add('thead','',t),r=add('tr','',head);headers.forEach(x=>add('th',x,r));const body=add('tbody','',t);rows.forEach(row=>{let tr=add('tr','',body);row.forEach(x=>add('td',String(x),tr))})}
  function download(blob,name){let a=add('a',L('Descargar ','Download ')+name,out,'dl'),u=URL.createObjectURL(blob);urls.push(u);a.href=u;a.download=name}
  function textOut(s,name='filepilot.txt',type='text/plain'){message(s.slice(0,40000)+(s.length>40000?L('\nVista parcial; descarga completa disponible.','\nPartial preview; full download available.'):''));download(new Blob([s],{type:type+';charset=utf-8'}),name)}
  function requireFiles(max=100*1048576){const files=f();if(!files.length)throw Error('files');if(files.length>100||files.reduce((a,b)=>a+b.size,0)>max)throw Error('limit');return files}
  function shape(rows){if(!rows.length)return [];if(rows.some(r=>r.length!==rows[0].length))throw Error('csv');return rows}
  function uniqueHeader(h){if(h.some(v=>!v.trim())||new Set(h).size!==h.length)throw Error('headers');return h}
  function cleanText(s){return s.split(/\r\n|\r|\n/).map(x=>x.trim()).filter(Boolean)}
  function time(s){if(!Number.isFinite(s)||s<0)throw Error('number');if(s<1)return n(s)+' s';return n(Math.floor(s/3600))+' h '+n(Math.floor(s%3600/60))+' min '+n(s%60)+' s'}
  async function canvas(file,width,format,quality,rotation=0){const url=URL.createObjectURL(file);try{let im=new Image();im.src=url;await im.decode();let iw=im.naturalWidth,ih=im.naturalHeight,ratio=Math.min(1,width/iw),w=Math.max(1,Math.round(iw*ratio)),h=Math.max(1,Math.round(ih*ratio));if(w*h>20000000)throw Error('limit');let c=document.createElement('canvas');let swap=rotation%180!==0;c.width=swap?h:w;c.height=swap?w:h;let ctx=c.getContext('2d');if(format==='jpeg'){ctx.fillStyle='#fff';ctx.fillRect(0,0,c.width,c.height)}ctx.translate(c.width/2,c.height/2);ctx.rotate(rotation*Math.PI/180);ctx.drawImage(im,-w/2,-h/2,w,h);let b=await new Promise(resolve=>c.toBlob(resolve,'image/'+format,quality));if(!b||b.type!=='image/'+format)throw Error('format');return [b,c.width,c.height]}finally{URL.revokeObjectURL(url)}}
  const errors={files:L('Selecciona al menos un archivo.','Select at least one file.'),limit:L('El archivo o resultado supera el límite local de esta herramienta.','The file or result exceeds this tool’s local limit.'),csv:L('CSV no válido: revisa comillas y número de columnas.','Invalid CSV: check quotes and column count.'),headers:L('La cabecera debe tener nombres únicos y no vacíos.','Headers must be unique and nonempty.'),format:L('Formato no disponible en este navegador.','Format not available in this browser.'),number:L('Introduce un valor válido.','Enter a valid value.'),json:L('Se esperaba un array de objetos JSON.','Expected an array of JSON objects.')};
  form.addEventListener('submit',async e=>{
    e.preventDefault();if(!form.reportValidity())return;
    reset();let token=generation;const controls=[...form.querySelectorAll('input,select,textarea,button')];controls.forEach(el=>el.disabled=true);status.textContent=L('Procesando…','Working…');
    try{
      const id=form.dataset.mode;
      if(id==='file-inventory'||id==='duplicate-files'){
        let files=requireFiles(id==='duplicate-files'?100*1048576:1024*1048576),rows=[],groups=new Map(),total=0;
        for(const file of files){total+=file.size;let sig='';if(id==='duplicate-files'){sig=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await file.arrayBuffer())),b=>b.toString(16).padStart(2,'0')).join('');let g=groups.get(sig)||[];g.push(file.name);groups.set(sig,g)}
          rows.push([file.name,file.size,file.type||L('No informado','Not reported'),...(sig?[sig]:[])])}
        if(id==='duplicate-files'){rows=[...groups].filter(([,g])=>g.length>1).map(([h,g])=>[g.join(' | '),g.length,h]);metric(L('Grupos de contenido idéntico','Identical-content groups'),n(rows.length));table([L('Archivos','Files'),L('Cantidad','Count'),'SHA-256'],rows)}
        else{metric(L('Peso total','Total size'),bytes(total));let h=[L('Nombre','Name'),'B','MIME'];table(h,rows);download(new Blob([FP.csv([h,...rows.map(r=>r.map(x=>typeof x==='string'&&/^[\s]*[=+\-@]/.test(x)?"'"+x:x))])],{type:'text/csv;charset=utf-8'}),'file-inventory.csv')}
      }else if(id==='size-converter'){let v=num('amount');if(!Number.isFinite(v)||v<0)throw Error('number');let b=FP.convert(v,value('unit'),'B');metric(L('Equivalencia en bytes','Equivalent bytes'),n(b)+' B');table([L('Unidad','Unit'),L('Valor','Value')],Object.keys(FP.units).map(u=>[u,n(b/FP.units[u])]))}
      else if(id==='transfer-time'){let b=FP.convert(num('amount'),value('unit'),'B'),s=FP.duration(b,num('speed'),num('efficiency'));metric(L('Tiempo estimado','Estimated time'),time(s));message(L('Tamaño: ','Size: ')+bytes(b)+'\n'+L('Velocidad efectiva: ','Effective speed: ')+n(num('speed')*num('efficiency')/100)+' Mbit/s')}
      else if(id==='attachment-budget'){let files=requireFiles(1024*1048576),total=files.reduce((a,b)=>a+b.size,0),cap=num('cap')*1e6,enc=files.reduce((a,b)=>a+4*Math.ceil(b.size/3),0);metric(L('Peso total','Total size'),bytes(total));table([L('Concepto','Item'),L('Peso','Size')],[[L('Límite introducido','Entered cap'),bytes(cap)],[L('Restante sin codificación','Remaining before encoding'),bytes(cap-total)],[L('Base64 sin cabeceras ni saltos','Base64 excluding headers and line breaks'),bytes(enc)]]);message(enc>cap?L('La carga Base64 sola supera el límite.','Base64 payload alone exceeds the cap.'):L('Aún pueden añadirse cabeceras y saltos; no garantiza la aceptación del correo.','Headers and line breaks may add more; this does not guarantee delivery.'))}
      else if(id==='image-weight'){let w=num('width'),h=num('height'),bpp=num('depth'),count=num('count');let b=w*h*bpp/8*count;metric(L('Datos de píxeles sin comprimir','Uncompressed pixel data'),bytes(b));message(n(w*h/1e6)+' MP × '+n(count)+' · '+n(bpp)+' bits/px\n'+L('No incluye cabeceras, relleno, perfil de color ni compresión.','Excludes headers, padding, color profiles and compression.'))}
      else if(id==='image-batch'||id==='image-rotate'){let files=requireFiles(80*1048576),rows=[],zip=new JSZip();for(let i=0;i<files.length;i++){let file=files[i],[b,w,h]=await canvas(file,num('width'),value('format'),num('quality')/100,id==='image-rotate'?num('angle'):0);let name=(i+1)+'-'+FP.safeName(file.name.replace(/\.[^.]+$/,'')||file.name)+'.'+value('format').replace('jpeg','jpg');zip.file(name,b);rows.push([file.name,w+' × '+h,bytes(file.size),bytes(b.size),file.size?n((1-b.size/file.size)*100)+'%':'—']);if(files.length===1)download(b,name)}
        table([L('Archivo','File'),'px',L('Original','Original'),L('Salida','Output'),L('Reducción','Reduction')],rows);if(files.length>1)download(await zip.generateAsync({type:'blob'}),'filepilot-images.zip')}
      else if(id==='zip-create'){let files=requireFiles(),zip=new JSZip();files.forEach((file,i)=>zip.file((i+1)+'-'+FP.safeName(file.name),file));let blob=await zip.generateAsync({type:'blob',compression:'DEFLATE',compressionOptions:{level:6}});metric('ZIP',bytes(blob.size));download(blob,'filepilot.zip')}
      else if(id==='zip-inspect'){let [file]=requireFiles(40*1048576),zip=await JSZip.loadAsync(file);let entries=Object.values(zip.files);metric(L('Entradas del archivo','Archive entries'),n(entries.length));table([L('Ruta','Path'),L('Tipo','Type')],entries.slice(0,1000).map(a=>[a.name,a.dir?L('Directorio','Folder'):L('Archivo','File')]));if(entries.length>1000)message(L('Vista limitada a 1.000 entradas.','Preview limited to 1,000 entries.'))}
      else if(id==='gzip'){let [file]=requireFiles(50*1048576);if(typeof CompressionStream==='undefined')throw Error('format');let b=await new Response(file.stream().pipeThrough(new CompressionStream('gzip'))).blob();metric('GZIP',bytes(b.size));download(b,FP.safeName(file.name)+'.gz')}
      else if(id==='gunzip'){let [file]=requireFiles(20*1048576);if(typeof DecompressionStream==='undefined')throw Error('format');const reader=file.stream().pipeThrough(new DecompressionStream('gzip')).getReader(),chunks=[];let total=0;try{while(true){const {done,value}=await reader.read();if(done)break;total+=value.length;if(total>100*1048576){await reader.cancel();throw Error('limit')}chunks.push(value)}}finally{reader.releaseLock()}let b=new Blob(chunks);metric(L('Descomprimido','Decompressed'),bytes(b.size));download(b,FP.safeName(file.name.replace(/\.gz$/i,''))||'filepilot.bin')}
      else if(id==='json-format'){const obj=JSON.parse(txt());let s=JSON.stringify(obj,null,num('indent'));metric(L('JSON válido','Valid JSON'),bytes(new TextEncoder().encode(s).length));textOut(s,'filepilot.json','application/json')}
      else if(id==='csv-to-json'){const rows=shape(FP.parseCSV(txt(),value('sep'))),h=uniqueHeader(rows.shift()||[]);if(!h.length)throw Error('headers');textOut(JSON.stringify(rows.map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]]))),null,2),'filepilot.json','application/json')}
      else if(id==='json-to-csv'){let obj=JSON.parse(txt());if(!Array.isArray(obj)||!obj.length||obj.some(r=>!r||typeof r!=='object'||Array.isArray(r)))throw Error('json');let h=[...new Set(obj.flatMap(Object.keys))];if(!h.length)throw Error('headers');let rows=obj.map(r=>h.map(k=>{let x=Object.hasOwn(r,k)?r[k]:'';return x===null?'':typeof x==='object'?JSON.stringify(x):String(x)}));if(value('safe')==='yes'){let protect=x=>/^[\s]*[=+\-@]/.test(x)?"'"+x:x;h=h.map(protect);rows=rows.map(r=>r.map(protect))}textOut(FP.csv([h,...rows],value('sep')),'filepilot.csv','text/csv')}
      else if(id==='csv-clean'){let rows=shape(FP.parseCSV(txt(),value('sep')));let h=value('header')==='yes'?rows.shift():null;let before=rows.length;rows=rows.map(r=>r.map(v=>v.trim()));rows=rows.filter(r=>r.some(Boolean));rows=[...new Map(rows.map(r=>[JSON.stringify(r),r])).values()];if(value('safe')==='yes'){let protect=x=>/^[\s]*[=+\-@]/.test(x)?"'"+x:x;rows=rows.map(r=>r.map(protect));if(h)h=h.map(protect)}metric(L('Filas eliminadas','Rows removed'),n(before-rows.length));textOut(FP.csv(h?[h,...rows]:rows,value('sep')),'filepilot.csv','text/csv')}
      else if(id==='text-stats'){let s=FP.stats(txt());table([L('Medida','Measure'),L('Valor','Value')],[[L('Bytes UTF-8','UTF-8 bytes'),s.bytes],[L('Puntos de código Unicode','Unicode code points'),s.chars],[L('Palabras aproximadas por espacios','Approximate whitespace-delimited words'),s.words],[L('Líneas','Lines'),s.lines]])}
      else if(id==='text-clean'){let a=cleanText(txt()),s=[...new Set(a)];if(value('sort')==='yes')s.sort((a,b)=>a.localeCompare(b,lang));metric(L('Líneas únicas no vacías','Unique nonempty lines'),n(s.length));textOut(s.join('\n'))}
      else if(id==='text-case'){let s=txt(),m=value('case');textOut(m==='upper'?s.toLocaleUpperCase(lang):m==='lower'?s.toLocaleLowerCase(lang):s.replace(/\p{L}+/gu,x=>x[0].toLocaleUpperCase(lang)+x.slice(1).toLocaleLowerCase(lang)))}
      else if(id==='base64'){let s=value('direction')==='encode'?FP.base64encode(txt()):FP.base64decode(txt());textOut(s)}
      else if(id==='url-code'){textOut(value('direction')==='encode'?encodeURIComponent(txt()):decodeURIComponent(txt()))}
      else if(id==='sha256'){let file=f()[0],data=file?(requireFiles(),await file.arrayBuffer()):new TextEncoder().encode(txt());let hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('');metric('SHA-256',hash);download(new Blob([hash]),'sha256.txt')}
      else if(id==='uuid'){if(typeof crypto.randomUUID!=='function')throw Error('format');textOut(Array.from({length:num('count')},()=>crypto.randomUUID()).join('\n'),'uuids.txt')}
      else if(id==='filename-plan'){let files=requireFiles(1024*1048576),prefix=FP.safeName(value('prefix')),rows=files.map((file,i)=>{let dot=file.name.lastIndexOf('.'),ext=dot>0?file.name.slice(dot):'';return [file.name,prefix+'-'+String(num('start')+i).padStart(4,'0')+FP.safeName(ext||'').replace(/^file$/,'')]});table([L('Original','Original'),L('Propuesto','Proposed')],rows);download(new Blob([FP.csv([['original','proposed'],...rows.map(r=>r.map(s=>/^[\s]*[=+\-@]/.test(s)?"'"+s:s))])],{type:'text/csv;charset=utf-8'}),'rename-plan.csv')}
      else if(id==='pdf-info'||id==='pdf-rotate'){let [file]=requireFiles(50*1048576),doc=await PDFLib.PDFDocument.load(await file.arrayBuffer()),pages=doc.getPages();metric(L('Páginas','Pages'),n(pages.length));if(id==='pdf-info'){table([L('Página','Page'),L('Ancho (pt)','Width (pt)'),L('Alto (pt)','Height (pt)'),L('Rotación','Rotation')],pages.slice(0,500).map((p,i)=>[i+1,n(p.getWidth()),n(p.getHeight()),p.getRotation().angle+'°']));message(bytes(file.size)+(pages.length>500?L('\nVista de las primeras 500 páginas.','\nShowing first 500 pages.'):''))}
        else{for(const p of pages)p.setRotation(PDFLib.degrees((p.getRotation().angle+num('angle'))%360));let b=new Blob([await doc.save()],{type:'application/pdf'});download(b,'filepilot-rotated.pdf')}}
      else throw Error('format');
      if(token===generation)status.textContent=L('Listo. El resultado se ha generado en este navegador.','Ready. Result generated in this browser.');
    }catch(err){if(token===generation){out.replaceChildren();status.textContent=errors[err.message]||L('No se pudo procesar. Revisa el formato, los datos y el tamaño.','Could not process. Check the format, data and size.');}}
    finally{controls.forEach(el=>el.disabled=false)}
  });
  $('fp-reset').addEventListener('click',()=>{form.reset();reset();status.textContent=L('Resultado borrado.','Result cleared.')});
  form.addEventListener('input',()=>{if(!btn.disabled)reset()});
  window.addEventListener('pagehide',()=>urls.forEach(URL.revokeObjectURL));
})();

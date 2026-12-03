from pathlib import Path
from html import escape as E
import re,json,xml.etree.ElementTree as ET
from catalog import TOOLS
from guides import GUIDES
P=Path(__file__).resolve().parents[1]/'site'; BASE='https://fileilotfvm.pages.dev'
LANGS={'es':'Español','en':'English','fr':'Français','de':'Deutsch','pt':'Português','it':'Italiano'}
CATS={'PDF':('PDF','PDF','PDF'), 'images':('Imágenes','Images','IMG'), 'size':('Pesos y tamaños','File sizes','B / MB'), 'data':('CSV y JSON','CSV & JSON','CSV'), 'archive':('Archivos y ZIP','Files & ZIP','ZIP'), 'text':('Texto','Text','TXT'), 'privacy':('Privacidad e integridad','Privacy & integrity','SHA'), 'developer':('Desarrollo','Developer','DEV')}
CAT_KEYS=list(CATS)
def tr(l,a,b): return a if l=='es' else b
def cat(l,k):return CATS[k][0 if l=='es' else 1]
def home(l): return '/' if l=='es' else '/'+l+'/'
def route(l,s):return home(l)+'tools/'+s+'/'
def blog(l,s=''):return home(l)+'blog/'+(s+'/' if s else '')
def rel(l,s):return home(l)+s+'/'
def write(path,s):
 p=P/path.strip('/')/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
def get(path):return (P/path.strip('/')/'index.html').read_text()
def link(path,label,cls=''):return f'<a href="{E(path)}"'+(f' class="{cls}"' if cls else '')+f'>{E(label)}</a>'
def catlink(l,k):return home(l)+'#cat-'+k
def nav(l):
 if l not in ('es','en'):
  n={'fr':('Outils','Guide (EN)','Taille (EN)'),'de':('Werkzeuge','Ratgeber (EN)','Dateigröße (EN)'),'pt':('Ferramentas','Guias (EN)','Tamanho (EN)'),'it':('Strumenti','Guide (EN)','Dimensioni (EN)')}[l]
  return f'<nav class="fp-nav" aria-label="{n[0]}">{link(home(l),n[0])}{link(blog("en"),n[1])}{link(route("en","size-converter"),n[2])}</nav>'
 a=lambda x,y:tr(l,x,y)
 groups=[(a('Documentos','Documents'),['PDF','images']),(a('Datos y archivos','Data & files'),['size','data','archive']),(a('Texto y código','Text & code'),['text','privacy','developer'])]
 choices=''.join(f'<details><summary>{E(name)}</summary><div>'+''.join(link(catlink(l,k),cat(l,k)) for k in keys)+'</div></details>' for name,keys in groups)
 return f'<nav class="fp-nav" aria-label="{a("Navegación principal","Main navigation")}">{choices}{link(blog(l),a("Blog y guías","Blog & guides"))}{link(rel(l,"laboratory"),a("Laboratorio","Lab"))}{link(rel(l,"resources"),a("Recursos","Resources"))}</nav>'
def footer(l):
 a=lambda x,y:tr(l,x,y)
 return f'<footer><div><b>FilePilot</b><p>{a("Herramientas independientes de archivos y productividad.","Independent file and productivity tools.")}</p><small style="color:inherit">© 2026 FilePilot</small></div><nav>{link(rel(l,"privacy") if False else rel(l,"privacidad"),a("Privacidad y cookies","Privacy & cookies"))}{link(rel(l,"aviso-legal"),a("Información del sitio","Site information"))}{link(rel(l,"editorial"),a("Metodología editorial","Editorial methodology"))}{link(blog(l),a("Guías","Guides"))}{link(rel(l,"resources"),a("Recursos","Resources"))}</nav><nav class="locale-links" aria-label="{a("Idiomas","Languages")}">'+''.join(f'<a href="{home(code)}" hreflang="{code}" lang="{code}">{name}</a>' for code,name in LANGS.items())+'</nav></footer>'
def selector(l,paths):
 return '<select id="language" aria-label="Idioma / Language">'+''.join(f'<option value="{E(path)}"'+(' selected' if code==l else '')+'>'+LANGS[code]+'</option>' for code,path in paths.items())+'</select>'
def header(l,paths):
 a=lambda x,y:tr(l,x,y)
 return f'<header><a class="fp-skip" href="#main">{a("Saltar al contenido","Skip to content")}</a><a class="brand" href="{home(l)}"><i></i>FilePilot</a>{nav(l)}{selector(l,paths)}</header>'
def shell(l,path,title,desc,content,paths=None,scripts='',ad=False):
 paths=paths or {'es':path if l=='es' else path[3:], 'en':path if l=='en' else '/en'+path}
 alt=''.join(f'<link rel="alternate" hreflang="{code}" href="{BASE+v}">' for code,v in paths.items())
 if 'es' in paths:alt+=f'<link rel="alternate" hreflang="x-default" href="{BASE+paths["es"]}">'
 # New working tools intentionally contain no external executable scripts. Editorial monetization is production-only.
 adcode='''<script>window.dataLayer=window.dataLayer||[];window.gtag=window.gtag||function(){window.dataLayer.push(arguments)};gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'});gtag('set','ads_data_redaction',true);if(location.hostname==='fileilotfvm.pages.dev'){const a=document.createElement('script');a.async=true;a.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2189538164956745';a.crossOrigin='anonymous';document.head.append(a)}</script>''' if ad else ''
 return f'''<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)} | FilePilot</title><meta name="description" content="{E(desc)}"><meta name="google-site-verification" content="vgr4swkWEp4TuCMp44hkgqN0ePCP_SUus3eub_D1yHg"><meta name="google-adsense-account" content="ca-pub-2189538164956745"><link rel="canonical" href="{BASE+path}">{alt}<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/workbench/identity.css"><link rel="icon" href="/workbench/favicon.svg" type="image/svg+xml">{adcode}</head><body class="FilePilot">{header(l,paths)}<main id="main">{content}</main>{footer(l)}<script src="/workbench/nav.js"></script>{scripts}{'<script src="/workbench/analytics.js"></script>' if ad else ''}</body></html>'''
def toolcard(l,t):
 slug,k,tes,ten,des,den,*_=t
 return f'<a class="card" data-kind="{k}" href="{route(l,slug)}"><b aria-hidden="true">{CATS[k][2]}</b><span>{E(tr(l,tes,ten))}<small>{E(tr(l,des,den))}</small></span></a>'
def guidecard(l,g):
 slug,k,*_=g;t=g[4 if l=='es' else 5]
 return f'<a class="fp-guide" href="{blog(l,slug)}"><span>{E(cat(l,k))}</span><strong>{E(t[0])}</strong><p>{E(t[1])}</p></a>'
def tile(path,label,title,desc):return f'<a class="fp-tile" href="{path}"><span>{E(label)}</span><strong>{E(title)}</strong><small>{E(desc)}</small></a>'
def head(l,title,desc='',href=None,label=None):
 return f'<div class="fp-head"><div><h2>{E(title)}</h2><p>{E(desc)}</p></div>'+ (link(href,label) if href else '')+'</div>'
def field(l,label,id,val='',kind='number',minimum=None,maximum=None,step='any',required=True,accept='',multi=False):
 if kind=='textarea':control=f'<textarea id="{id}" maxlength="1000000" spellcheck="false">{E(str(val))}</textarea>'
 else:control=f'<input id="{id}" type="{kind}"'+(f' value="{E(str(val))}"' if kind!='file' else '')+(f' min="{minimum}"' if minimum is not None else '')+(f' max="{maximum}"' if maximum is not None else '')+(f' step="{step}"' if kind=='number' else '')+(' required' if required else '')+(f' accept="{accept}"' if accept else '')+(' multiple' if multi else '')+'>'
 return f'<label>{E(label)}{control}</label>'
def choices(label,id,opts,default=None):
 return '<label>'+E(label)+f'<select id="{id}">'+''.join(f'<option value="{E(str(v))}"'+(' selected' if str(default)==str(v) else '')+'>'+E(str(name))+'</option>' for v,name in opts)+'</select></label>'
def inputs(l,id):
 a=lambda x,y:tr(l,x,y)
 N=lambda label,id,val,mn,mx,step='1':field(l,label,id,val,minimum=mn,maximum=mx,step=step)
 F=lambda multi=False,accept='',req=True:field(l,a('Selecciona archivos' if multi else 'Selecciona un archivo','Select files' if multi else 'Select a file'),'files',kind='file',required=req,accept=accept,multi=multi)
 T=lambda val='':field(l,a('Texto de entrada','Input text'),'text',val,kind='textarea')
 unit=choices(a('Unidad de entrada','Input unit'),'unit',[(v,v) for v in ['B','kB','MB','GB','TB','KiB','MiB','GiB','TiB']],'MB')
 yesno=lambda label,ident,default='yes':choices(label,ident,[('yes',a('Sí','Yes')),('no',a('No','No'))],default)
 sep=choices(a('Separador','Delimiter'),'sep',[(',',a('Coma (,)','Comma (,)')),(';',a('Punto y coma (;)','Semicolon (;)')),('\t',a('Tabulador','Tab'))],',')
 safe=yesno(a('Neutralizar posibles fórmulas al exportar','Neutralize possible formulas on export'),'safe')
 direction=choices(a('Dirección','Direction'),'direction',[('encode',a('Codificar','Encode')),('decode',a('Decodificar','Decode'))])
 angle=choices(a('Giro horario','Clockwise rotation'),'angle',[(90,'90°'),(180,'180°'),(270,'270°')])
 if id in ('file-inventory','duplicate-files','zip-create','attachment-budget','filename-plan'):
  result=F(True)
  if id=='attachment-budget':result+=N(a('Límite del proveedor (MB decimales)','Provider limit (decimal MB)'),'cap',25,.001,100000,'any')
  if id=='filename-plan':result+=field(l,a('Prefijo','Prefix'),'prefix',a('documento','document'),kind='text')+N(a('Número inicial','Start number'),'start',1,0,999999)
  return result
 if id in ('size-converter','transfer-time'):
  res=N(a('Cantidad','Amount'),'amount',100,0,1e12,'any')+unit
  if id=='transfer-time':res+=N(a('Velocidad nominal (Mbit/s)','Nominal speed (Mbit/s)'),'speed',20,.001,1000000,'any')+N(a('Eficiencia estimada (%)','Estimated efficiency (%)'),'efficiency',80,1,100)
  return res
 if id=='image-weight':return N(a('Ancho (px)','Width (px)'),'width',4000,1,100000)+N(a('Alto (px)','Height (px)'),'height',3000,1,100000)+choices(a('Bits por píxel','Bits per pixel'),'depth',[(8,'8'),(16,'16'),(24,'24 RGB'),(32,'32 RGBA'),(48,'48'),(64,'64')],24)+N(a('Cantidad','Count'),'count',1,1,10000)
 if id in ('image-batch','image-rotate'):
  res=F(id=='image-batch','image/jpeg,image/png,image/webp')+N(a('Ancho máximo (px, sin ampliar)','Maximum width (px, no upscale)'),'width',1600,1,10000)+choices(a('Formato de salida','Output format'),'format',[('webp','WebP'),('jpeg','JPEG'),('png','PNG')])+N(a('Calidad (%)','Quality (%)'),'quality',75,1,100)
  return res+(angle if id=='image-rotate' else '')
 if id=='zip-inspect':return F(False,'.zip,application/zip')
 if id=='gzip':return F()
 if id=='gunzip':return F(False,'.gz,application/gzip')
 if id=='json-format':return T('{"id":"0012","active":true}')+choices(a('Sangría','Indent'), 'indent',[(0,a('Compacto','Compact')),(2,'2'),(4,'4')],2)
 if id=='csv-to-json':return T(a('nombre,ciudad\n"Ana, Jr.",Madrid\nLuis,Barcelona','name,city\n"Anne, Jr.",London\nLuis,Barcelona'))+sep
 if id=='json-to-csv':return T('[{"id":"0012","city":"Madrid"},{"id":"0013","city":"Barcelona"}]')+sep+safe
 if id=='csv-clean':return T('id,city\n0012,Madrid\n0012,Madrid\n0013, Barcelona\n,')+sep+yesno(a('Primera fila como cabecera','First row is header'),'header')+safe
 if id=='text-stats':return T('Aé😀')
 if id=='text-clean':return T(a('Manzana\nPera\nManzana\n\n  Naranja  ','Apple\nPear\nApple\n\n  Orange  '))+yesno(a('Ordenar alfabéticamente','Sort alphabetically'),'sort','no')
 if id=='text-case':return T(a('mi texto de ejemplo','my sample text'))+choices(a('Transformación','Transformation'),'case',[('upper',a('Mayúsculas','Uppercase')),('lower',a('Minúsculas','Lowercase')),('title',a('Iniciales','Word initials'))])
 if id in ('base64','url-code'):return T('abc' if id=='base64' else 'a & b = 1')+direction
 if id=='sha256':return T('abc')+F(False,'',False)+'<p>'+a('Si eliges archivo, se ignora el texto.','If you choose a file, text is ignored.')+'</p>'
 if id=='uuid':return N(a('Cantidad de identificadores','Number of identifiers'),'count',5,1,1000)
 if id in ('pdf-info','pdf-rotate'):return F(False,'.pdf,application/pdf')+(angle if id=='pdf-rotate' else '')
 raise ValueError(id)
# Existing pages, preserve original tools and links.
legacy=json.loads(Path(__file__).with_name('legacy_cards.json').read_text())
# New bilingual landing, guide and resources pages.
for l in ('es','en'):
 a=lambda x,y:tr(l,x,y)
 for t in TOOLS:
  slug,k,st,et,sd,ed,sw,ew,sl,el,src=t;title=a(st,et);desc=a(sd,ed);path=route(l,slug)
  libraries=('<script src="/vendor/jszip.min.js"></script>' if k=='archive' and slug in ('zip-create','zip-inspect') or slug in ('image-batch','image-rotate') else '')+('<script src="/vendor/pdf-lib.min.js"></script>' if k=='PDF' else '')+'<script src="/workbench/tools.js"></script>'
  related=[x for x in TOOLS if x[1]==k and x[0]!=slug][:3];guides=[g for g in GUIDES if g[1]==k][:3]
  content=f'<section class="tooltitle"><a class="crumb" href="{home(l)}">{a("Todas las herramientas","All tools")}</a><span class="fp-eyebrow">{E(cat(l,k))} · {a("PROCESAMIENTO LOCAL","LOCAL PROCESSING")}</span><h1>{E(title)}</h1><p>{E(desc)}</p></section><div class="work"><form class="panel" id="fp-form" data-mode="{slug}"><h2>{a("Configura tus datos","Set your inputs")}</h2>{inputs(l,slug)}<button class="action" id="fp-run">{a("Procesar","Run tool")}</button> <button class="mini" type="button" id="fp-reset">{a("Restablecer","Reset")}</button><p class="caption">{a("Los datos se procesan en este navegador. Las descargas solo se crean cuando las solicitas.","Data is processed in this browser. Downloads are created only when requested.")}</p></form><aside class="res" aria-label="{a("Resultado","Result")}"><h2>{a("Resultado","Result")}</h2><p id="fp-status" role="status" aria-live="polite">{a("El resultado aparecerá aquí.","Your result will appear here.")}</p><div id="fp-output" aria-live="polite"></div></aside></div><details open><summary>{a("Cómo funciona y qué debes comprobar","How it works and what to check")}</summary><p>{E(a(sw,ew))}</p><p>{E(a(sl,el))}</p><p>{a("Referencia técnica","Technical reference")}: <a href="{src}" rel="noopener noreferrer">{E(src.split("/")[2])}</a></p></details>{head(l,a("Herramientas relacionadas","Related tools"))}<nav class="cards">{"".join(toolcard(l,x) for x in related)}</nav>'
  if guides:content+=head(l,a('Aprende con ejemplos','Learn with examples'))+'<div class="fp-grid">'+''.join(guidecard(l,g) for g in guides)+'</div>'
  write(path,shell(l,path,title,desc,content,{'es':route('es',slug),'en':route('en',slug)},libraries))
 for g in GUIDES:
  slug,k,related,src=g[:4];title,intro,steps,example,caveat=g[4 if l=='es' else 5];path=blog(l,slug);target=next(t for t in TOOLS if t[0]==related)
  body=f'<article class="fp-article"><a href="{blog(l)}">{a("Volver al blog","Back to blog")}</a><span class="fp-eyebrow" style="margin-top:18px">{E(cat(l,k))} · {a("GUÍA PRÁCTICA","PRACTICAL GUIDE")}</span><h1>{E(title)}</h1><p>{E(intro)}</p><h2>{a("Método paso a paso","Step-by-step method")}</h2><ol>'+''.join(f'<li>{E(x)}</li>' for x in steps)+f'</ol><div class="fp-callout"><b>{a("Ejemplo trabajado","Worked example")}</b><p>{E(example)}</p></div><h2>{a("Límites y comprobaciones","Limits and checks")}</h2><p>{E(caveat)}</p><h2>{a("Pruébalo tú mismo","Try it yourself")}</h2><p>{E(a(target[4],target[5]))}</p>{link(route(l,related),a("Abrir herramienta","Open tool"),"cta")}<h2>{a("Fuentes y metodología","Sources and methodology")}</h2><p>{a("Referencia técnica para contrastar conceptos. Los ejemplos son propios e ilustrativos.","Technical reference for checking concepts. Examples are original and illustrative.")}</p><p><a href="{src}" rel="noopener noreferrer">{E(src)}</a></p></article>'
  body+=head(l,a('Más guías de FilePilot','More FilePilot guides'))+'<div class="fp-grid">'+''.join(guidecard(l,x) for x in GUIDES if x[0]!=slug and x[1]==k)+'</div>'
  write(path,shell(l,path,title,intro,body,{'es':blog('es',slug),'en':blog('en',slug)},ad=True))
 blogtitle=a('Blog de archivos y productividad','File & productivity blog')
 body=f'<section class="tooltitle"><span class="fp-eyebrow">{a("FILEPILOT / BIBLIOTECA","FILEPILOT / LIBRARY")}</span><h1>{blogtitle}</h1><p>{a("Aprende a elegir formatos, reducir peso, organizar datos y trabajar con archivos. Cada guía incluye un ejemplo y una referencia técnica.","Learn to choose formats, reduce size, organize data and work with files. Each guide includes a worked example and technical reference.")}</p></section>'
 for k in CAT_KEYS:
  matches=[g for g in GUIDES if g[1]==k]
  if matches:body+=head(l,cat(l,k))+'<div class="fp-grid">'+''.join(guidecard(l,g) for g in matches)+'</div>'
 write(blog(l),shell(l,blog(l),blogtitle,a('Guías prácticas de archivos, pesos y datos.','Practical guides on files, sizes and data.'),body,{'es':blog('es'),'en':blog('en')},ad=True))
 # Practical size lab: genuine measured file tools and exact examples, never marketing metrics.
 labtitle=a('Laboratorio de pesos digitales','Digital file size lab')
 lab=f'<section class="tooltitle"><span class="fp-eyebrow">{a("MEDIR, NO ADIVINAR","MEASURE, DON’T GUESS")}</span><h1>{labtitle}</h1><p>{a("Explora la relación entre bytes, formato, resolución, compresión y tiempo de transferencia.","Explore bytes, format, resolution, compression and transfer time.")}</p></section><div class="fp-grid">'+''.join(tile(route(l,t[0]),cat(l,t[1]),a(t[2],t[3]),a(t[4],t[5])) for t in TOOLS if t[1]=='size')+'</div>'
 facts=[('1 MiB = 1.048.576 bytes','1 MiB = 1,048,576 bytes','Un MB decimal contiene 1.000.000. La diferencia no es una pérdida de datos.','A decimal MB contains 1,000,000. The difference is not data loss.'),('36 MB de píxeles','36 MB of pixels','4.000 × 3.000 × 3 bytes RGB. El archivo comprimido tendrá otro peso.','4,000 × 3,000 × 3 RGB bytes. A compressed file will have a different size.'),('Base64: 4 × techo(n/3)','Base64: 4 × ceiling(n/3)','9 MB se convierten en 12 MB antes de cabeceras. No es cifrado.','9 MB becomes 12 MB before headers. It is not encryption.'),('100 MB a 20 Mbit/s = 40 s','100 MB at 20 Mbit/s = 40 s','Con eficiencia del 100 %. Si es 80 %, se estiman 50 segundos.','At 100% efficiency. At 80%, the estimate is 50 seconds.'),('Aé😀 = 7 bytes UTF-8','Aé😀 = 7 UTF-8 bytes','Tres puntos de código. Los caracteres visibles no siempre son bytes.','Three code points. Visible characters are not always bytes.'),('ZIP puede pesar más','ZIP can be bigger','Un archivo ya comprimido puede ganar cabeceras sin ahorrar datos. Mide el resultado.','An already-compressed file can add headers without saving data. Measure the result.')]
 lab+=head(l,a('Curiosidades con números comprobables','Curiosities with verifiable numbers'),a('Ejemplos ilustrativos, no estadísticas de usuarios.','Illustrative examples, not user statistics.'))+'<div class="fp-grid">'+''.join(f'<article class="fp-guide"><strong>{E(a(x,y))}</strong><p>{E(a(d,e))}</p></article>' for x,y,d,e in facts)+'</div>'+head(l,a('Guías del laboratorio','Lab guides'))+'<div class="fp-grid">'+''.join(guidecard(l,g) for g in GUIDES if g[1]=='size')+'</div>'
 write(rel(l,'laboratory'),shell(l,rel(l,'laboratory'),labtitle,a('Convierte pesos, estima tiempos y mide archivos reales.','Convert sizes, estimate transfer times and measure real files.'),lab,{'es':rel('es','laboratory'),'en':rel('en','laboratory')},ad=True))
 # Resources: downloadable original datasets, practical workflows.
 resources=P/home(l).strip('/')/'resources';resources.mkdir(parents=True,exist_ok=True)
 samples=[
 ('sample-data.csv',a('CSV de prueba para limpieza','CSV cleaning practice'),a('Incluye duplicados, espacios y códigos con ceros.','Includes duplicates, spaces and leading zeroes.'),'id,city,qty\r\n0012,Madrid,3\r\n0012,Madrid,3\r\n0013, Barcelona,5\r\n,,\r\n'),
 ('sample-data.json',a('JSON de prueba para conversión','JSON conversion practice'),a('Ejemplo mínimo de registros con propiedades ausentes.','Minimal example of records with missing properties.'),'[{"id":"0012","city":"Madrid","qty":3},{"id":"0013","city":"Barcelona"}]\n'),
 ('file-inventory-template.csv',a('Plantilla de inventario','Inventory template'),a('Registra original, bytes y propósito; los datos se rellenan manualmente.','Record original, bytes and purpose; fill values yourself.'),'filename,bytes,purpose,notes\r\n'),
 ('compression-log.csv',a('Registro de compresión','Compression log'),a('Compara bytes antes y después y registra el formato de salida.','Compare bytes before and after and record output format.'),'filename,input_bytes,output_bytes,output_format,width_px,quality_setting\r\n'),
 ('rename-template.csv',a('Plan de renombrado','Renaming plan'),a('Correspondencia entre nombre original y propuesto.','Mapping from original to proposed file name.'),'original,proposed,reviewed\r\n'),
 ('unicode-example.txt',a('Muestra Unicode','Unicode sample'),a('Incluye acentos, emojis y texto multilínea.','Includes accents, emoji and multiline text.'),'Aé😀\nMadrid\nBarcelona\n'),
 ]
 for fname,_,__,data in samples:(resources/fname).write_text(data,encoding='utf-8')
 rtitle=a('Recursos, ideas y flujos de trabajo','Resources, ideas and workflows')
 body=f'<section class="tooltitle"><span class="fp-eyebrow">FILEPILOT / RESOURCES</span><h1>{rtitle}</h1><p>{a("Archivos de prueba propios, plantillas vacías y recorridos para resolver tareas reales.","Original sample files, empty templates and workflows for real tasks.")}</p></section><div class="fp-grid">'
 for fname,title,desc,_ in samples:body+=f'<article class="fp-guide"><strong>{E(title)}</strong><p>{E(desc)}</p><a href="{rel(l,"resources")+fname}" download>{a("Descargar","Download")} {E(fname)}</a></article>'
 body+='</div>'+head(l,a('Ideas para combinar herramientas','Ideas for combining tools'))+'<div class="fp-grid">'
 workflows=[
  (a('Preparar adjuntos de una candidatura','Prepare job application attachments'),a('Inventario → límite de adjuntos → PDF Studio. Comprueba que el resultado abre y conserva las páginas necesarias.','Inventory → attachment cap → PDF Studio. Check that the result opens and retains necessary pages.'),'attachment-budget'),
  (a('Catálogo para ecommerce','Ecommerce catalog'),a('Optimizar imágenes por lotes → inventario CSV. No borres originales antes de revisar nitidez.','Batch image optimization → CSV inventory. Do not delete originals before checking sharpness.'),'image-batch'),
  (a('Limpiar datos antes de importar','Clean data before importing'),a('Limpia CSV → convierte a JSON → valida. Mantén los códigos con ceros iniciales.','Clean CSV → convert JSON → validate. Preserve codes with leading zeroes.'),'csv-clean'),
  (a('Revisar archivos duplicados','Review duplicate files'),a('Compara SHA-256 → genera un inventario → conserva copias hasta verificar.','Compare SHA-256 → generate inventory → keep copies until verified.'),'duplicate-files'),
  (a('Preparar descarga de una entrega','Prepare a submission download'),a('Crea ZIP → inspecciona entradas → calcula tiempo de transferencia.','Create ZIP → inspect entries → estimate transfer time.'),'zip-create'),
  (a('Organizar un proyecto','Organize a project'),a('Genera propuesta de nombres → revisa colisiones → exporta registro.','Generate naming proposal → check collisions → export mapping.'),'filename-plan')]
 body+=''.join(tile(route(l,s),a('FLUJO DE TRABAJO','WORKFLOW'),t,d) for t,d,s in workflows)+'</div>'
 write(rel(l,'resources'),shell(l,rel(l,'resources'),rtitle,a('Plantillas, ejemplos y flujos de trabajo gratuitos.','Free templates, examples and workflows.'),body,{'es':rel('es','resources'),'en':rel('en','resources')},ad=True))
 editorial=a('Criterios editoriales y metodología','Editorial criteria and methodology')
 body=f'<article class="fp-article"><h1>{editorial}</h1><p>{a("FilePilot es una colección independiente de herramientas de archivos. Las utilidades nuevas usan API del navegador y bibliotecas incluidas en el sitio. No publicamos métricas de uso, porcentajes de compresión universales ni límites de proveedores sin verificarlos.","FilePilot is an independent collection of file tools. New utilities use browser APIs and libraries included on the site. We do not publish usage metrics, universal compression rates or provider limits without verification.")}</p><h2>{a("Cómo se preparan las guías","How guides are prepared")}</h2><p>{a("Cada guía explica una tarea, presenta un ejemplo reproducible o claramente hipotético, identifica limitaciones y enlaza una referencia técnica. Las conversiones decimales y binarias siguen las definiciones de NIST/IEC; la lectura de CSV considera comillas y separadores.","Each guide explains a task, gives a reproducible or clearly hypothetical example, identifies limits and links to a technical reference. Decimal and binary conversions follow NIST/IEC definitions; CSV parsing considers quotes and delimiters.")}</p><h2>{a("Privacidad y publicidad","Privacy and advertising")}</h2><p>{a("Las nuevas páginas de procesamiento no cargan scripts publicitarios ni envían los archivos. El alojamiento recibe solicitudes técnicas. Las páginas editoriales pueden incluir publicidad según la configuración y consentimiento; consulta nuestra política de privacidad. No se ofrece garantía de aprobación por Google.","New processing pages do not load advertising scripts or send files. Hosting receives technical requests. Editorial pages may include advertising depending on settings and consent; see our privacy policy. Google approval is not guaranteed.")}</p>{link(rel(l,"privacidad"),a("Privacidad y cookies","Privacy & cookies"))}<h2>{a("Alcance","Scope")}</h2><p>{a("Verifica las salidas antes de sustituir un original. La seguridad, el tamaño y la fidelidad dependen del formato, navegador y dispositivo; ningún resultado sustituye una auditoría o validación profesional.","Check outputs before replacing originals. Security, size and fidelity depend on format, browser and device; no result substitutes for professional auditing or validation.")}</p>{link(blog(l),a("Explorar guías","Explore guides"))}</article>'
 write(rel(l,'editorial'),shell(l,rel(l,'editorial'),editorial,a('Fuentes, criterios y límites de las herramientas.','Sources, criteria and tool limits.'),body,{'es':rel('es','editorial'),'en':rel('en','editorial')}))
 # Main homepage. Retain old tool markup and routes; PDF studio as a tool card.
 studio=f'<a class="card" data-kind="PDF" href="{rel(l,"pdf-studio")}"><b>PDF</b><span>{a("Estudio PDF","PDF studio")}<small>{a("Combina, ordena y rota páginas de documentos.","Combine, reorder and rotate document pages.")}</small></span></a>'
 hero=f'<section class="hero"><div><span class="fp-eyebrow">{a("TU MESA DE TRABAJO DIGITAL","YOUR DIGITAL WORKBENCH")}</span><h1>{a("Tus archivos.","Your files.")}<em>{a("Tus reglas.","Your rules.")}</em></h1><p>{a("Convierte, organiza y mide documentos, imágenes y datos. Un espacio de trabajo gratuito, sin cuenta y con procesamiento en tu navegador.","Convert, organize and measure documents, images and data. A free workbench, no account, with processing in your browser.")}</p><div class="fp-hero-actions"><a class="cta" href="#tools">{a("Explorar herramientas","Explore tools")}</a>{link(rel(l,"laboratory"),a("Laboratorio de pesos","File size lab"),"fp-secondary")}</div></div><div class="fp-hero-art"><div class="fp-art-top"><span class="fp-dots"><i></i><i></i><i></i></span>FILEPILOT / SIZE LAB</div><div class="fp-art-files"><div class="fp-art-file"><strong>PDF</strong><span>4 MB</span></div><div class="fp-art-file"><strong>PNG</strong><span>2 MB</span></div><div class="fp-art-file"><strong>CSV</strong><span>1 MB</span></div></div><div class="fp-art-meter"><small>{a("EJEMPLO ILUSTRATIVO · 7 MB","ILLUSTRATIVE EXAMPLE · 7 MB")}</small><b>7 / 10 MB</b><div class="fp-bar"><i style="width:70%"></i></div><small>{a("3 MB disponibles antes de codificación","3 MB remaining before encoding")}</small></div>{link(route(l,"attachment-budget"),a("Calcular con tus archivos","Calculate with your files"),"fp-secondary")}</div></section>'
 hero+=f'<div class="fp-strip"><div><strong>{11+len(TOOLS)} {a("herramientas","tools")}</strong><small>{a("incluyendo el estudio PDF","including PDF studio")}</small></div><div><strong>{len(GUIDES)} {a("guías prácticas","practical guides")}</strong><small>{a("ejemplos y fuentes técnicas","examples and technical sources")}</small></div><div><strong>{len(CATS)} {a("categorías","categories")}</strong><small>{a("archivos, datos, pesos y más","files, data, sizes and more")}</small></div></div>'
 start=[('pdf-studio',a('Estudio profesional','Document studio'),a('Estudio PDF','PDF studio'),a('Combina páginas, cambia el orden y gira documentos.','Combine pages, reorder and rotate documents.')),('tools/image-batch',a('Imágenes','Images'),a('Optimizar por lotes','Batch optimize'),a('Compara pesos de salida y descarga copias.','Compare output sizes and download copies.')),('tools/file-inventory',a('Pesos','File sizes'),a('Inventario de archivos','File inventory'),a('Mide bytes y descarga una tabla CSV.','Measure bytes and download a CSV table.'))]
 content=hero+head(l,a('Empieza por una tarea','Start with a task'),a('Tres recorridos para resolver trabajo real.','Three workflows for real work.'))+'<div class="fp-grid">'+''.join(tile(rel(l,s),k,t,d) for s,k,t,d in start)+'</div>'
 content+=f'<section id="tools">'+head(l,a('Biblioteca de herramientas','Tool library'),a('Filtra por categoría o busca una función.','Filter by category or search a function.'))+f'<div class="toolbar"><input id="search" type="search" placeholder="{a("Buscar herramientas…","Search tools…")}" aria-label="{a("Buscar herramientas","Search tools")}"><div><button class="mini" data-filter="all" aria-pressed="true">{a("Todas","All")}</button>'+''.join(f'<button class="mini" data-filter="{k}" aria-pressed="false">{E(cat(l,k))}</button>' for k in CAT_KEYS)+'</div></div>'
 # Group original tools by category, preserving legacy labels.
 old=re.findall(r'<a class="card" data-kind="([^"]+)"[^>]*>.*?</a>',legacy[l],re.S)
 oldcards=re.findall(r'<a class="card" data-kind="[^"]+"[^>]*>.*?</a>',legacy[l],re.S)
 for k in CAT_KEYS:
  cards=''.join(c for c,kind in zip(oldcards,old) if kind==k)+(studio if k=='PDF' else '')+''.join(toolcard(l,t) for t in TOOLS if t[1]==k)
  content+=f'<section class="fp-category" id="cat-{k}" data-group="{k}"><h2>{E(cat(l,k))}</h2><nav class="cards">{cards}</nav></section>'
 content+=f'<p id="none" hidden>{a("Sin resultados. Prueba otro término.","No matches. Try a different search.")}</p></section>'
 content+=head(l,a('Laboratorio: mide, compara, entiende','Lab: measure, compare, understand'),a('Curiosidades de peso, compresión y formatos con cifras reales calculables.','File size, compression and format facts with calculable figures.'),rel(l,'laboratory'),a('Abrir laboratorio','Open lab'))+'<div class="fp-grid">'+''.join(f'<article class="fp-guide"><strong>{E(a(x,y))}</strong><p>{E(a(d,e))}</p></article>' for x,y,d,e in facts[:3])+'</div>'
 content+=head(l,a('Blog y guías','Blog & guides'),a('Métodos prácticos con ejemplos y referencias.','Practical methods with examples and references.'),blog(l),a('Ver todas las guías','See all guides'))+'<div class="fp-grid">'+''.join(guidecard(l,g) for g in GUIDES[:6])+'</div>'
 content+=head(l,a('Recursos e ideas','Resources & ideas'),a('Descarga plantillas y aprende a combinar herramientas.','Download templates and learn to combine tools.'))+'<div class="fp-grid">'+''.join(tile(rel(l,'resources'),a('RECURSOS','RESOURCES'),a('Muestras, CSV y plantillas','Samples, CSV and templates'),a('Seis archivos gratuitos.','Six free files.')) if i==0 else tile(route(l,s),a('FLUJO DE TRABAJO','WORKFLOW'),t,d) for i,(t,d,s) in enumerate(workflows[:3]))+'</div>'
 write(home(l),shell(l,home(l),a('Herramientas de archivos, PDF, datos y pesos','File, PDF, data and size tools'),a('37 herramientas de archivos: convierte PDF, imágenes, CSV, JSON y calcula pesos.','37 file tools: convert PDF, images, CSV, JSON and calculate sizes.'),content,{k:home(k) for k in LANGS},ad=True))
# Retheme older pages and add localized navigation without changing their processing code.
for p in P.rglob('index.html'):
 s=p.read_text()
 if '/workbench/identity.css' in s:continue
 m=re.search(r'<html lang="([a-z]+)"',s)
 if not m:continue
 l=m.group(1)
 if l not in LANGS:continue
 s=s.replace('</head>','<link rel="stylesheet" href="/workbench/identity.css"><link rel="icon" href="/workbench/favicon.svg" type="image/svg+xml"></head>',1)
 if 'class="FilePilot"' in s:
  s=s.replace('<select aria-label="Idioma / Language" id="language">',nav(l)+'<select aria-label="Idioma / Language" id="language">',1)
  # For non-ES/EN landing pages explicitly label the expanded English library rather than mix localized tool strings.
  if p==P/l/'index.html':
   notes={'fr':'Nouveaux outils et articles disponibles en anglais.','de':'Neue Werkzeuge und Artikel auf Englisch verfügbar.','pt':'Novas ferramentas e artigos disponíveis em inglês.','it':'Nuovi strumenti e articoli disponibili in inglese.'}
   if l in notes:s=s.replace('</main>',f'<section class="ws-feature"><h2>{notes[l]}</h2>{link("/en/#tools","English · 37 tools")}</section></main>',1)
  s=s.replace('</body>','<script src="/workbench/nav.js"></script></body>')
 # legacy page privacy text still accurately describes processing; GTM remains untouched.
 p.write_text(s)
# Sitemap retains every original linked URL and adds new routes.
ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns)
tree=ET.parse(P/'sitemap.xml');root=tree.getroot();existing={x.text for x in root.findall(f'{{{ns}}}url/{{{ns}}}loc')}
for p in sorted(P.rglob('index.html')):
 url=BASE+'/'+str(p.relative_to(P)).removesuffix('index.html')
 if url not in existing:
  elem=ET.SubElement(root,f'{{{ns}}}url');ET.SubElement(elem,f'{{{ns}}}loc').text=url;existing.add(url)
ET.indent(tree);tree.write(P/'sitemap.xml',encoding='utf-8',xml_declaration=True)
print(f'{len(TOOLS)} new tools, {len(GUIDES)} guides per language, {len(existing)} sitemap URLs')

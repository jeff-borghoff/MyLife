const $=q=>document.querySelector(q), all=q=>[...document.querySelectorAll(q)]
const read=(key,fallback)=>{try{return JSON.parse(localStorage.getItem(key))??fallback}catch{return fallback}}
let noticeTimer
function notify(msg){clearTimeout(noticeTimer);$('.notice').textContent=msg;noticeTimer=setTimeout(()=>$('.notice').textContent='',2300)}
function write(key,value){try{localStorage.setItem(key,JSON.stringify(value));return true}catch{return false}}
function refresh(){
 const ids=read('saved',[])
 all('.save').forEach(b=>{const yes=ids.includes(b.dataset.id);b.setAttribute('aria-pressed',yes);b.setAttribute('aria-label',yes?'Remove from saved stories':'Save story');if(b.querySelector('span'))b.querySelector('span').textContent=yes?'Saved':'Save'})
 if($('.saved')){all('[data-row]').forEach(el=>el.classList.toggle('keep',ids.includes(el.dataset.row)));$('#empty').hidden=!!$('.keep')}
 if($('#size')){const big=read('large',false);$('.copy').classList.toggle('large',big);$('#size').setAttribute('aria-pressed',big)}
}
addEventListener('pageshow',refresh);addEventListener('storage',refresh);refresh()
all('.save').forEach(b=>b.onclick=()=>{
 const set=new Set(read('saved',[])),id=b.dataset.id
 const add=!set.has(id);if(add)set.add(id);else set.delete(id)
 if(!write('saved',[...set]))return notify('Browser storage is unavailable.')
 refresh();notify(add?'Story saved':'Removed from saved stories')
})
if($('#size'))$('#size').onclick=()=>{const big=$('.copy').classList.toggle('large');$('#size').setAttribute('aria-pressed',big);write('large',big)}
function menu(show){$('#nav').classList.toggle('open',show);$('.menu').setAttribute('aria-expanded',show)}
$('.menu').onclick=()=>menu(!$('#nav').classList.contains('open'))
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu(false)})
const light=$('#light')
all('.zoom').forEach(b=>b.onclick=()=>{
 const img=b.querySelector('img');$('#light img').src=img.src;$('#light img').alt=img.alt;$('#light a').href=img.src;light.showModal()
})
all('dialog').forEach(d=>d.addEventListener('click',e=>{if(e.target===d){let rect=d.getBoundingClientRect();if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)d.close()}}))
let idx
async function catalog(){
 if(!idx){let r=await fetch('/catalog.json');if(!r.ok)throw Error();idx=await r.json()}
 return idx
}
const norm=x=>x.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f'’]/g,'')
const match=(p,q)=>norm(q).trim().split(/\s+/).every(w=>norm([p.title,p.date,p.words].join(' ')).includes(w))
const query=$('#query'),results=$('.results')
async function search(){
 try{
 const data=await catalog(),q=query.value.trim()
 const found=q?data.filter(p=>match(p,q)):data.slice(0,5)
 results.replaceChildren()
 const note=document.createElement('p');note.textContent=q?(found.length?found.length+(found.length===1?' result':' results'):'No matches. Try another word.'):'Recent posts';results.append(note)
 found.forEach(p=>{let a=document.createElement('a'),m=document.createElement('small');a.href=p.path;a.textContent=p.title;m.textContent=p.date;a.append(m);results.append(a)})
 }catch{results.textContent='Search could not load. Try again or browse the archive.'}
}
$('.searchBtn').onclick=()=>{menu(false);$('#searchDialog').showModal();query.focus();search()}
query.oninput=search
if($('#filter')){
 const f=$('#filter'),year=$('#year')
 async function filter(){
 let data
 try{data=await catalog()}catch{data=all('[data-row]').map(el=>({id:el.dataset.row,title:el.innerText,year:el.dataset.year}))}
 const ids=new Set(data.filter(p=>(!year.value||p.year===year.value)&&match(p,f.value)).map(p=>String(p.id)))
 all('[data-row]').forEach(el=>el.hidden=!ids.has(el.dataset.row));$('#empty').hidden=!!ids.size
 }
 f.oninput=filter;year.onchange=filter;$('#reset').onclick=()=>{f.value='';year.value='';filter()};addEventListener('pageshow',filter)
}

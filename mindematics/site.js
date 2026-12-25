// EDIT HERE: the public email address. Until it is set, the contact form copies the note instead of sending it.
const EMAIL='';
{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
// header: a rule appears once the page moves; the menu on small screens
const head=$('.top'),menu=$('#menu');
const solid=()=>head.classList.toggle('solid',scrollY>12);addEventListener('scroll',solid,{passive:true});solid();
const open=o=>{menu.setAttribute('aria-expanded',o);menu.textContent=o?'Close':'Menu';head.classList.toggle('open',o)};
menu.onclick=()=>open(menu.getAttribute('aria-expanded')!=='true');
addEventListener('keydown',e=>{if(e.key==='Escape'&&head.classList.contains('open')){open(false);menu.focus()}});

// stages: tabs with arrow keys, and a link straight to one stage (ventures.html#build)
const tabs=$$('[role=tab]');
const pick=(i,f)=>{tabs.forEach((t,k)=>{const on=k===i;t.setAttribute('aria-selected',on);t.tabIndex=on?0:-1;$('#'+t.getAttribute('aria-controls')).hidden=!on});if(f)tabs[i].focus()};
tabs.forEach((t,i)=>{t.onclick=()=>pick(i);t.onkeydown=e=>{const d={ArrowDown:1,ArrowRight:1,ArrowUp:-1,ArrowLeft:-1}[e.key];if(d){e.preventDefault();pick((i+d+tabs.length)%tabs.length,true)}}});
const jump=()=>{const i=tabs.findIndex(t=>'#'+t.dataset.stage===location.hash);if(i>=0){pick(i);$('#stages').scrollIntoView()}};
if(tabs.length){jump();addEventListener('hashchange',jump)}

// the exchange: the two hands draw together as the section is read
const ex=$('#exchange');
if(ex&&!calm){
  let due=false;const move=()=>{due=false;const b=ex.getBoundingClientRect(),p=Math.max(0,Math.min(1,1-(b.top+b.height*.3)/innerHeight));ex.style.setProperty('--far',(1-Math.min(1,p*1.7)).toFixed(3))};
  addEventListener('scroll',()=>{if(!due){due=true;requestAnimationFrame(move)}},{passive:true});addEventListener('resize',move);move();
}
// the strip of scenes
const strip=$('#strip');
if(strip)$$('[data-go]').forEach(b=>b.onclick=()=>strip.scrollBy({left:b.dataset.go*strip.clientWidth*.7,behavior:calm?'auto':'smooth'}));

// contact form
const form=$('#note');
if(form){
  const f=form.elements,say=$('#said'),KEY='mindematics-note',names=['name','email','stage','idea','stuck'];
  try{const s=JSON.parse(sessionStorage.getItem(KEY)||'{}');names.forEach(n=>{if(s[n])f[n].value=s[n]})}catch{}
  const want=location.hash.slice(1);if([...f.stage.options].some(o=>o.value===want))f.stage.value=want;
  form.oninput=()=>{try{sessionStorage.setItem(KEY,JSON.stringify(Object.fromEntries(names.map(n=>[n,f[n].value]))))}catch{}};
  if(EMAIL)$('#send').textContent='Send my note';else $('#how').hidden=false;
  form.onsubmit=async e=>{
    e.preventDefault();
    const text=`Name: ${f.name.value}\nEmail: ${f.email.value}\nStage: ${f.stage.selectedOptions[0].text}\n\nThe idea:\n${f.idea.value}\n\nWhere I am stuck:\n${f.stuck.value||'(not said)'}`;
    if(EMAIL){location.href=`mailto:${EMAIL}?subject=${encodeURIComponent('A new idea from '+f.name.value)}&body=${encodeURIComponent(text)}`;say.textContent=`Your email app should open with the note ready to send. If it does not, write to ${EMAIL}.`;return}
    let ok=true;try{await navigator.clipboard.writeText(text)}catch{const a=document.createElement('textarea');a.value=text;document.body.append(a);a.select();ok=document.execCommand('copy');a.remove()}
    say.textContent=ok?'Copied. Nothing has been sent.':'We could not copy the note. Nothing has been sent.';
  };
}
}

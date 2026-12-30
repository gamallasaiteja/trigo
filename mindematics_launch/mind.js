// node mind.js   turns the logo (../mindematics_logo/animation.html) into pixels for the video, so the mind is the same everywhere. Writes build/mind*.png.
// mind_big: the head of the opening. mind_small: the head in the episodes. mind_w000.. and mind_t000..: the logo building itself, for the ending (wide and tall).
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),OUT=path.join(__dirname,'build/');
(async()=>{const b=await chromium.launch();
  const open=async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exitCode=1});await p.goto('file://'+path.join(__dirname,'../mindematics_logo/animation.html')+'#render');
    await p.evaluate(()=>{const PAL=['#021E35','#3B82CE','#2B62AB','#6DAA44','#FFD45C','#D8483F','#FFFFFF'].map(h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16))),q=5;
      window.pixels=async(t,w,h,cx,top,scale,only)=>{ // a w x h picture; unit x=500 lands on cx, unit y=top on the first row
        draw(t);const s=document.querySelector('svg').cloneNode(true),hide=k=>s.querySelectorAll(k).forEach(e=>e.remove());hide('#dark,#name,#caret,#tagline,#ventures,#originals,#glow,#halo');if(only)hide('#back,#tube,#city,#globe,#sparks,#plane');
        s.querySelectorAll('#sparks circle').forEach(e=>{e.setAttribute('fill','#FFD45C');e.setAttribute('r',e.getAttribute('r')*.5)});s.setAttribute('xmlns','http://www.w3.org/2000/svg');s.setAttribute('viewBox',`${500-cx/scale} ${top} ${w/scale} ${h/scale}`);s.setAttribute('width',w*q);s.setAttribute('height',h*q);
        const i=new Image();i.src='data:image/svg+xml,'+encodeURIComponent(new XMLSerializer().serializeToString(s));await i.decode();
        const c=document.createElement('canvas');c.width=w*q;c.height=h*q;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(i,0,0);const d=x.getImageData(0,0,w*q,h*q).data,o=new ImageData(w,h);
        for(let y=0;y<h;y++)for(let X=0;X<w;X++){const v=new Array(PAL.length).fill(0);let a=0;for(let j=0;j<q;j++)for(let k=0;k<q;k++){const m=((y*q+j)*w*q+X*q+k)*4;if(d[m+3]<128)continue;a++;let z=1e9,n=0;PAL.forEach((p,c)=>{const e=(p[0]-d[m])**2+(p[1]-d[m+1])**2+(p[2]-d[m+2])**2;if(e<z){z=e;n=c}});v[n]++}if(a<q*q*.45)continue;const n=PAL[v.indexOf(Math.max(...v))];o.data.set([...n,255],(y*w+X)*4)}
        const l=document.createElement('canvas');l.width=w;l.height=h;l.getContext('2d').putImageData(o,0,0);return l.toDataURL('image/png').split(',')[1]}});return p};
  const ps=await Promise.all([1,2,3,4].map(open)) /* each cell takes the colour that fills most of it */,jobs=[];
  jobs.push(['mind_big',11,480,270,240,430,.5,1],['mind_big_t',11,270,480,135,664-268/.55,.55,1],['mind_small',11,160,200,80,664-60/.3,.3,1]);
  const N=356,clock=t=>t<2.9?1.95+t*3.45/2.9:5.4+(t-2.9)*.3; // the world builds in 2.9 s, then keeps turning slowly until India faces us
  for(let i=0;i<N;i++){const n=String(i).padStart(3,'0'),t=clock(i/30);jobs.push(['mind_w'+n,t,240,270,110,-90,.25],['mind_t'+n,t,270,340,135,-90,.3])}
  const quick=t=>t<.12?1.95:t<.45?1.95+(t-.12)/.33*.6:t<1.5?2.55+(t-.45)/1.05*2.85:t<2.4?5.4+(t-1.5)/.9*2:7.4+t-2.4; // the same in 3 s, for the episode intro (episode_intro.js)
  for(let i=0;i<90;i++){const n=String(i).padStart(3,'0'),t=quick(i/30);jobs.push(['mind_iw'+n,t,240,270,110,-90,.25],['mind_it'+n,t,270,340,135,-90,.3])}
  // the opening: from the lit bulb, the camera pulls back while the thought becomes the world (3.9 s from C.flash in launch.js)
  const first=t=>t<.5?2.15+t*.9:t<2.6?2.6+(t-.5)/2.1*2.85:5.45+(t-2.6)*1.27,smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
  for(let i=0;i<120;i++){const n=String(i).padStart(3,'0'),t=i/30,z=smooth(t/.75);for(const [k,w,h,s0,s1,y0,y1] of [['w',480,270,.5,.25,117,188.5],['t',270,480,.55,.36,268,345]]){const s=s0*(s1/s0)**z,y=y0+(y1-y0)*z;jobs.push([`mind_o${k}${n}`,first(t),w,h,w/2,664-y/s,s])}}
  await Promise.all(ps.map(async p=>{for(let j;j=jobs.shift();)fs.writeFileSync(OUT+j[0]+'.png',Buffer.from(await p.evaluate(a=>pixels(...a),j.slice(1)),'base64'))}));await b.close();
})();

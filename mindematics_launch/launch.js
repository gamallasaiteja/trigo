// Season one launch video on a 480x270 grid. shot(t) draws the picture at t seconds. It reuses the drawing code of ../mindematics_intro.
// #tall in the address draws the same video on 270x480 for phones: V(wide,tall) picks a value for each.
// A bar of music is 3 s. sound.py and world.py read these times.
const C={type:.4,key:.062,burst:2.35,head:3.45,flash:3.6,name:5.75,hands:7.5,world:[12,21],seven:21,eps:24,ep:3,end:45,out:53.4,total:54};
const DATE='JANUARY 17';
const V=(a,b)=>TALL?b:a;
const EPS=['It All Began With a Thought','The Things We Want','The Battle for Your Attention','The Moment We Say Yes','The Promise','Where Did All the Money Go?','The Mind Behind the Machine'];
const SKY=rgb(171,219,243),SKY2=rgb(196,230,246),RED=rgb(216,72,63),BLUE=rgb(63,116,189),BLUE2=rgb(43,82,144),WHITE=HOT,NAVY=EDGE,GOLD=rgb(242,193,78);
const PAL=['#1D2D50','#6C7A88','#FFE38A','#F2C14E','#FFE9A8','#ffffff','#D3DCE6','#3F74BD','#2B5290','#D8483F','#A8332C','#3E8E41','#2E6E32','#8a4b2a','#d99a66','#5A3426'].map(h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)));
const px=(x,y,c)=>{x=Math.round(x);y=Math.round(y);if(x>=0&&y>=0&&x<W&&y<H)buf[y*W+x]=c},box=(x,y,w,h,c)=>{for(let j=0;j<h;j++)for(let i=0;i<w;i++)px(Math.round(x)+i,Math.round(y)+j,c)};
const disc=(x,y,r,c)=>{for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++)if(i*i+j*j<=r*r+r*.6)px(Math.round(x)+i,Math.round(y)+j,c)};

// The pictures are pixels; the words are drawn smooth on top of them, at K times the grid (K = 4 is 1080p, 8 is 4K).
const K=+(location.hash.match(/k(\d)/)||[0,4])[1],css=c=>`rgb(${c&255},${c>>8&255},${c>>16&255})`;let words2=[]; // the words of the current shot
// text: each letter as a list of cells, typed in from t0 when key is given
const glyph={};
function letters(s,font,track=0){
  const id=s+font+track;if(glyph[id])return glyph[id];
  const c=document.createElement('canvas');c.width=520;c.height=90;const x=c.getContext('2d',{willReadFrequently:true});x.font=font;let p=6;
  const o=[...s].map((ch,i)=>{p=6+x.measureText(s.slice(0,i+1)).width-x.measureText(ch).width+track*i;x.clearRect(0,0,520,90);x.fillText(ch,Math.round(p),60);const d=x.getImageData(0,0,520,90).data,l=[];for(let k=0;k<520*90;k++)if(d[k*4+3]>118)l.push([k%520-6,(k/520|0)-60]);p=6+x.measureText(s.slice(0,i+1)).width+track*(i+1);l.end=p-6;l.at=x.measureText(s.slice(0,i+1)).width-x.measureText(ch).width+track*i;return l});
  o.w=p-6-track;return glyph[id]=o;
}
const SERIF=n=>`600 ${n}px Newsreader`,ITAL=n=>`italic 600 ${n}px Newsreader`,SANS=n=>`700 ${n}px Figtree`;
function text(s,font,x,y,c,{t=1e9,key=0,track=0,left=false,caret=false}={}){
  const L=letters(s,font,track),X=Math.round(left?x:x-L.w/2),n=key?Math.max(0,Math.min(L.length,Math.floor(t/key)+1)):t>=0?L.length:0;
  if(n)words2.push([s,font,X,y,css(c===PAGE?WHITE:c),L,n]);
  if(caret&&t>-.3&&t<L.length*key+.25)box(X+(n?L[n-1].end:0)+1,y-22,2,25,c);
  return [X,L];
}
// vector drawing to pixels: flat colours only, with a one-cell navy edge
const COL={ink:'#1D2D50',rest:'#6C7A88',fire:'#FFE38A',bg:'#F2C14E',pale:'#FFE9A8',white:'#ffffff',cream:'#D3DCE6',blue:'#3F74BD',blue2:'#2B5290',red:'#D8483F',red2:'#A8332C',leaf:'#3E8E41',leaf2:'#2E6E32'};
async function sprite(svg,s,edge=true){
  const w=Math.ceil(176*s)+4,h=Math.ceil(150*s)+4,q=4,i=new Image(),ox=w/2,oy=Math.round(126*s)+2;
  i.src='data:image/svg+xml,'+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${w*q}" height="${h*q}"><g transform="translate(${ox*q} ${oy*q}) scale(${s*q})">${svg.replace(/var\(--(\w+)\)/g,(_,k)=>COL[k]||'#1D2D50')}</g></svg>`);await i.decode();
  const c=document.createElement('canvas');c.width=w*q;c.height=h*q;const x=c.getContext('2d');x.drawImage(i,0,0);const d=x.getImageData(0,0,w*q,h*q).data,o=new Uint32Array(w*h);
  for(let y=0;y<h;y++)for(let X=0;X<w;X++){let r=0,g=0,b=0,a=0;for(let j=0;j<q;j++)for(let k=0;k<q;k++){const m=((y*q+j)*w*q+X*q+k)*4,e=d[m+3];r+=d[m]*e;g+=d[m+1]*e;b+=d[m+2]*e;a+=e}if(a<255*q*q*.45)continue;r/=a;g/=a;b/=a;let z=1e9,n;for(const p of PAL){const e=(p[0]-r)**2+(p[1]-g)**2+(p[2]-b)**2;if(e<z){z=e;n=p}}o[y*w+X]=rgb(...n)}
  if(edge){const m=o.slice();for(let y=1;y<h-1;y++)for(let X=1;X<w-1;X++)if(!m[y*w+X]&&(m[y*w+X-1]||m[y*w+X+1]||m[y*w+X-w]||m[y*w+X+w]))o[y*w+X]=NAVY}
  return Object.assign(o,{w,h,ox:Math.round(ox),oy});
}
function stamp(o,x,y,z=1,flip=false,c=0){if(z<=.03)return;x=Math.round(x);y=Math.round(y);
  for(let j=Math.floor(-o.oy*z);j<(o.h-o.oy)*z;j++)for(let i=Math.floor(-o.w*z);i<o.w*z;i++){const X=Math.floor((i+.5)/z*(flip?-1:1)+o.ox),Y=Math.floor((j+.5)/z+o.oy);if(X>=0&&Y>=0&&X<o.w&&Y<o.h&&o[Y*o.w+X])px(x+i,y+j,c||o[Y*o.w+X])}}
const star=(x,y)=>{for(let p=-3;p<=3;p++)for(let q=-3;q<=3;q++){const d=Math.abs(p)+Math.abs(q);if(d<5)px(x+p,y+q,d<2?HOT:d<4?GLOW:GOLD)}};
const rays=(x,y,u,r0=14)=>{if(u<0||u>.4)return;const r=r0+u*24;for(let k=0;k<12;k++)for(let e=0;e<4;e+=.5)px(x+Math.cos(k*Math.PI/6)*(r+e),y+Math.sin(k*Math.PI/6)*(r+e),GLOW)};
const pops=(x,y,u,c=HOT)=>{if(u<0||u>.35)return;for(let k=0;k<12;k++){const e=8+u*70;box(x+Math.cos(k*.5236)*e,y+Math.sin(k*.5236)*e,2,2,k%2?c:GLOW)}};
let big=[],small,hand,MIND,RISE,W0=[],P={};
const smallHead=(x,y,flip)=>{for(const [a,b,c] of small)px(x+(flip&&!(Math.abs(a)<27&&b<27)?-a:a),y-71+b,c)}; // x is the bulb, which sits 71 above y; the M in it is never mirrored

function opening(t){
  buf.fill(PAGE);if(t>=C.flash){const m=RISE[Math.min(RISE.length-1,Math.round((t-C.flash)*30))],dx=V(Math.round(-130*ease(cl((t-5.2)/.6))),0);for(let i=0;i<m.length;i++)if(m[i])px(i%W+dx,i/W|0,m[i]);if(t<C.flash+.25)rays(W/2,V(117,268),t-C.flash,V(42,46));
    const x=V(222,18),y=V(150,46),n=t-C.name,L=text('Mindematics',SERIF(40),x,y,INK,{t:n,key:.045,left:true})[1],k=Math.max(0,Math.min(11,Math.floor(n/.045)+1));
    if(n>-.1&&n<.6)box(x+(k?L[k-1].end:0)+2,y-27,3,31,INK);text('ORIGINALS',SANS(15),x+2,y+V(26,21),BLUE,{track:4,left:true,t:n-.5,key:.015});return} // the thought becomes the world, then the name
  const lines=V([['It all began with a thought.',145]],[['It all began',96],['with a thought.',134]]),bx=0,by=0;
  let n=0;const set=lines.map(([s,y])=>{const L=letters(s,SERIF(34)),o={s,y,L,n,X:Math.round(W/2-L.w/2)};n+=s.length;return o}),z=set.at(-1),dot=[z.X+(z.L.at(-1).end+z.L.at(-2).end)/2,z.y-3];
  const gone=cl((t-C.burst)/.5);
  for(const {s,y,L,n,X} of set)if(!gone)text(s,SERIF(34),W/2,y,INK,{t:t-C.type-n*C.key,key:C.key,caret:!TALL||n>0||t<C.type+s.length*C.key-.25});
  else L.forEach((l,i)=>{for(const [a,b] of l){const r=rand(a*3.1+b*7.7+i);if(r>gone)px(X+a,y+b-gone*r*30,INK)}});
  const u=(t-C.burst)/(C.head-C.burst);
  if(u>0)for(let i=0;i<big.length;i++){const [x,y,c]=big[i],p=cl((u-rand(i)*.4)/.6);if(!p)continue;const e=ease(p),m=Math.sin(e*Math.PI);px(dot[0]+(x-bx-dot[0])*e+(rand(i+.3)-.5)*190*m,dot[1]+(y-by-dot[1])*e+(rand(i+.7)-.5)*150*m,c)}
}
function exchange(t){
  buf.fill(PAGE);const e=1-(1-cl(t/1.3))**3,lay=(d,dx,dy)=>{for(let i=0;i<SW*SH;i++)if(d[i])px(i%SW+dx-V(0,207),(i/SW|0)-V(30,-180)+dy,d[i])};
  lay(hand[0],0,0);const near=t>3?Math.round(7*ease(cl((t-3)/1.2))):0;
  lay(hand[1],Math.round(-250*(1-e))+near,Math.round(70*(1-e)));lay(hand[2],Math.round(230*(1-e))-near,Math.round(-60*(1-e)));
  ['What if I made','what you need,'].forEach((s,i)=>text(s,SERIF(V(25,31)),V(22,20),V(60,62)+i*V(27,34),INK,{t:t-.5-i*.55,key:.036,left:true}));
  ['and you made','what I need?'].forEach((s,i)=>text(s,ITAL(V(25,31)),V(22,20),V(126,140)+i*V(27,34),INK,{t:t-1.9-i*.5,key:.036,left:true}));
}
const WORDS=[['TRADE.',.3],['CIVILISATIONS.',2],['MONEY.',3.6],['MACHINES.',5],['INTELLIGENCE.',6.8]]; // times from the start of the shot; sound.py puts a hit on each
const YEARS=[[0,-10000],[1,-8000],[2,-3500],[3,-800],[3.2,-500],[4,1600],[5,1780],[6,1910],[7,1956],[8,1995],[8.6,2026]]; // the world's stage, then its year
function year(t){ // same clock as world.py
  const e=9.2*cl((t*30/(W0.length-1)-.03)/.84),i=Math.max(1,YEARS.findIndex(([a])=>a>=e));if(e>=8.6)return 'TODAY';
  const [a,p]=YEARS[i-1],[b,q]=YEARS[i],y=p+(q-p)*(e-a)/(b-a),r=y<1500?Math.round(y/10)*10||10:Math.round(y);return (r<0?(-r).toLocaleString('en-US'):r)+(r<0?' BCE':' CE');
}
function growing(t){
  buf.set(W0[Math.max(0,Math.min(W0.length-1,Math.round(t*30)))]);
  const k=WORDS.findLastIndex(([,a])=>t>=a);if(k>=0){ // one word on each hit of the music, over a dimmed world
    const [s,a]=WORDS[k],b=WORDS[k+1]?.[1]??8.8,u=t-a,on=Math.min(cl(u/.1),cl((b-.1-u-a)/.2)),d=1-.42*on;
    for(let i=0;i<buf.length;i++){const c=buf[i];buf[i]=(255<<24|((c>>16&255)*d)<<16|((c>>8&255)*d)<<8|(c&255)*d)>>>0}
    let z=V(52,46);while(letters(s,SANS(z),V(4,2)).w>W-V(48,28))z--;
    if(u<b-a-.12){const y=Math.round(H*V(.5,.46)+z*.36);text(s,SANS(z),W/2+2,y+2,INK,{track:V(4,2)});text(s,SANS(z),W/2,y,u<.1?GLOW:HOT,{track:V(4,2)})}
  }
  if(t>.25){const s=year(t),w=112,x=V(W-w,0),y=V(18,26);box(x,y,w,28,INK);text(s,SANS(16),x+V(13,14),y+20,GLOW,{track:1,left:true})}
}
function seven(t){
  buf.fill(INK);for(let i=0;i<7;i++){const z=t-.25-i*.12;if(z>0){const x=W/2+(i-3)*V(34,32),y0=V(96,180);star(x,Math.round(y0-Math.sin(cl(z/.35)*Math.PI)*12));rays(x,y0,z,7)}}
  text('Seven thoughts.',SERIF(V(38,36)),W/2,V(160,248),PAGE,{t:t-.5,key:.03});text('One season.',ITAL(V(38,36)),W/2,V(202,290),GLOW,{t:t-1.3,key:.03});
}
const beat=.75;
const VIG=[
 t=>{const GR=rgb(109,170,68),GD=rgb(78,130,54),at=V([[52,238],[150,238],[250,238],[346,238],[430,238]],[[72,250],[196,250],[72,350],[196,350],[135,450]]); // history: from a stall to a robot
   for(const y of V([238],[250,350,450])){box(0,y-2,W,V(34,12),GR);box(0,y-2,W,3,GD)}
   ['shop','boat','factory','bank','robot'].forEach((k,i)=>{const u=t-.25-i*.42,[x,y]=at[i];if(u>0&&u<.3)star(x,Math.round(y-158+120*(u/.3)**2));const z=back((u-.3)/.35);stamp(P[k],x,y,z*V(1,.84));pops(x,y-23,u-.3)})},
 t=>{const hx=V(120,94),hy=V(H-28,440),bx=V(304,172),by=V(150,236);smallHead(hx,hy); // a mind, and the things it wants, one after another
   const w=back((t-.2)/.4),y=Math.round(Math.sin(t*3)*2);V([[198,190,4],[214,178,7]],[[128,326,4],[140,306,7]]).forEach(([x,b,r],i)=>{if(t>.1+i*.08){disc(x,b+y,r+1,NAVY);disc(x,b+y,r,WHITE)}});
   for(let j=-52;j<=52;j++)for(let i=-78;i<=78;i++){const q=(i/77/w)**2+(j/50/w)**2;if(q<1.0)px(bx+i,by+y+j,q>.945?NAVY:WHITE)}
   const k=Math.floor((t-.4)/.42);if(t>.4){const u=(t-.4)%.42;stamp(P[['house','shoes','pencil','phone','book','people','coinbig'][k%7]],bx,by+28+y,back(u/.2));}rays(hx,hy-71,t%.42,26)},
 t=>{const hx=W/2,hy=V(H-28,436);// everything shouting at once
   V([[74,152,0],[50,208,0],[84,262,0],[406,152,1],[430,208,1],[396,262,1]],[[58,248,0],[40,318,0],[42,400,0],[212,248,1],[230,318,1],[228,400,1]]).forEach(([x,y,f],i)=>{const u=t-.15-i*.13;if(u<0)return;const hit=(t+i*.19)%.375,s=back(u/.3)*(1+.12*Math.max(0,1-hit/.12));stamp(P.mega,x+(f?-1:1)*Math.round(3*Math.max(0,1-hit/.1)),y,s,!!f);
     if(TALL&&y>300)return;for(let k=0;k<3;k++){const r=((t*1.6+k/3+i*.17)%1),d=36+r*V(70,46),cx=x+(f?-1:1)*8,cy=y-30,a0=Math.atan2(hy-80-cy,hx-cx);if(r<.8)for(let a=-.42;a<=.42;a+=.018)box(cx+Math.cos(a0+a)*d,cy+Math.sin(a0+a)*d,2,2,r<.45?WHITE:SKY2)}});
   smallHead(hx,hy);if(t%.375<.19)[[-1,-1],[0,-1],[1,-1]].forEach(([a,b])=>{for(let i=0;i<9;i++)box(hx+a*(20+i*.8)*1.6,hy-110+b*(4+i)+Math.abs(a)*12,2,2,RED)})},
 t=>{const go=1.0,on=t>go,u=t-go,sx=V(300,146),sy=V(250,430),ix=V(276,122),x0=V(70,-16),x1=V(20,-24); // the pause, then yes
   box(0,sy-2,W,H-sy+2,rgb(16,46,74));const b=on?Math.sin(cl(u/.3)*Math.PI)*.1:0;stamp(P.shopbig,sx,sy,1+b);
   const p=cl((t-.2)/.8);if(p<1&&t>.2)stamp(P.coin,x0+(ix-x0)*p,sy-32-Math.sin(p*Math.PI)*105,1);
   if(on){text('Yes.',ITAL(V(76,84)),V(118,130),Math.round(V(214,250)-(1-back(u/.35))*30),GLOW);pops(ix,sy-45,u);for(let k=0;k<4;k++){const v=u-.5-k*.35;if(v>0&&v<.7){const q=v/.7;stamp(P.coin,x1+k*8+(ix-x1)*q,sy-24-Math.sin(q*Math.PI)*(V(118,90)-k*8),1)}pops(ix,sy-45,v-.7)}}},
 t=>{const sea=V(214,372),d=sea-214,hx=V(424,212),px0=V(382,164),a=V(352,146),s0=V(40,-30),s1=V(232,96);box(0,sea,W,H-sea,BLUE);for(let k=0;k<V(26,40);k++){const x=((rand(k)*W+t*(14+k%3*8))%(W+30))-20;box(x,sea+6+k%V(6,11)*9,10+k%3*5,2,k%2?rgb(103,150,212):BLUE2)} // the promise crosses the sea and arrives
   for(let j=0;j<22;j++)box(a-j*2,206+d+j,160+j*2,1,j<7?rgb(109,170,68):rgb(227,200,142));stamp(P.house,hx,209+d,1,true);const q=ease(cl(t/2.1));
   stamp(P.ship,s0+q*s1,218+d+Math.round(Math.sin(t*4)*1.5),1);const f=cl((t-2.05)/.4),f0=s0+s1+V(28,20);if(f>0)stamp(P.parcel,f0+(px0-f0)*f,206+d-Math.sin(f*Math.PI)*46,1);if(t>2.45){text('Thank you!',SERIF(V(18,21)),V(424,204),128+d,NAVY);pops(px0,195+d,t-2.45)}
   stamp(P.cloud,V(90,60)-t*8,V(120,228),1);stamp(P.cloud,V(330,212)-t*8,V(112,196),1)},
 t=>{const gy=V(252,430),cx=W/2;box(0,gy-2,W,H-gy+2,rgb(16,46,74)); // coins pour out and fall away
   for(let k=0;k<V(64,72);k++){const u=t-.25-k*.042;if(u<0)continue;const a=(rand(k+.2)-.5)*V(330,210),x=cx+a*u,y=gy-102-(V(150,190)+rand(k+.6)*V(90,120))*u+230*u*u;if(y<H+10)stamp(rand(k)<.5?P.coin:P.coinside,x,y,1)}
   stamp(P.bankbig,cx,gy,1+.05*Math.max(0,1-(t%.375)/.1));},
 t=>{const hx=V(350,200),hy=V(H-28,440),rx=V(130,66),ry=V(H+4,430);if(TALL)box(0,ry-2,W,H,rgb(222,232,242));smallHead(hx,hy);stamp(P.robotbig,rx,ry,1); // mind and machine
   const n=Math.floor(t/beat),u=(t%beat)/beat,e=ease(cl(u*1.25)),p=n%2?1-e:e,[a,b]=[[hx,hy-86],[rx,ry-124]];rays(hx,hy-71,n%2?t%beat-.6:t%beat,26);
   for(let k=8;k>=0;k--){const q=n%2?Math.min(1,p+k*.022):Math.max(0,p-k*.022),x=a[0]+(b[0]-a[0])*q,y=a[1]+(b[1]-a[1])*q-Math.sin(q*Math.PI)*42;k?box(x,y,k<5?3:2,k<5?3:2,GOLD):star(Math.round(x),Math.round(y))}if(!(n%2))rays(rx,ry-109,t%beat-.6,20)}];
const SPLIT=[['It All Began','With a Thought'],['The Things','We Want'],['The Battle for','Your Attention'],['The Moment','We Say Yes'],['The Promise'],['Where Did All','the Money Go?'],['The Mind Behind','the Machine']];
const LOOK=[[PAGE,INK,SOFT],[SKY,INK,BLUE2],[SKY2,INK,BLUE2],[INK,PAGE,GLOW],[SKY2,INK,BLUE2],[INK,PAGE,GLOW],[PAGE,INK,SOFT]];
function episode(i,t){const [bg,fg,no]=LOOK[i];buf.fill(bg);VIG[i](t);text('EPISODE '+(i+1),SANS(13),W/2,V(34,58),no,{track:3});let n=0;for(const [k,s] of V([EPS[i]],SPLIT[i]).entries()){text(s,SERIF(V(33,letters(s,SERIF(34)).w>244?31:34)),W/2,V(68,96)+k*38,fg,{t:t-.08-n*.016,key:.016});n+=s.length}}
function finale(t){ // the logo builds itself (mind.js), then the season's name
  const m=MIND[Math.max(0,Math.min(MIND.length-1,Math.round(t*30)))],mx=V(Math.round(130*(1-ease(cl((t-2.95)/.85)))),0),my=V(0,140);buf.fill(PAGE);for(let i=0;i<m.length;i++)if(m[i])px(mx+i%m.w,my+(i/m.w|0),m[i]);
  const s=t-6,n=t-3.75,NX=V(222,18),NY=V(138,60); // the name types itself, as in the intro
  const nl=text('Mindematics',SERIF(40),NX,NY,INK,{t:n,key:.08,left:true})[1],nn=Math.max(0,Math.min(11,Math.floor(n/.08)+1));
  if(n>-.1&&(n<.88||n%.7<.35&&n<1.1))box(NX+(nn?nl[nn-1].end:0)+2,NY-27,3,31,INK);
  text('ORIGINALS',SANS(15),NX+2,NY+V(26,21),SOFT,{track:4,left:true,t:n-1.1,key:.04});
  const x=V(224,20),y=V(221,130);
  if(s>0){text("Let’s Get to",ITAL(27),x,y,INK,{t:s,key:.04,left:true});text('Business',ITAL(27),x+letters("Let’s Get to ",ITAL(27)).w,y,INK,{t:s-.5,key:.04,left:true})}
  if(t>5.6)text('SEASON ONE',SANS(13),V(225,21),V(195,104),SOFT,{track:3,left:true});
  if(t>7.8)text(DATE,SANS(16),x+1,y+V(27,23),INK,{track:3,left:true});
}
const SHOTS=[[0,opening],[C.hands,exchange],[C.world[0],growing],[C.seven,seven],...EPS.map((_,i)=>[C.eps+i*C.ep,t=>episode(i,t)]),[C.end,t=>finale(t+3)]]; // the world is already built when the ending starts
g.canvas.width=W;g.canvas.height=H;
const sheet=()=>{const c=document.createElement('canvas');c.width=W*K;c.height=H*K;const x=c.getContext('2d');x.imageSmoothingEnabled=false;return x},main=sheet(),prev=sheet(),low1=g.canvas;
const draw=(i,t,x)=>{ // one shot, at full size: pixels first, then its words
  ox=0;words2=[];SHOTS[i][1](t-SHOTS[i][0]);for(let k=0;k<buf.length;k++)if(buf[k]===PAGE)buf[k]=WHITE; // pages are white
  g.putImageData(img,0,0);x.setTransform(1,0,0,1,0,0);x.drawImage(low1,0,0,W*K,H*K);x.setTransform(K,0,0,K,0,0);
  for(const [s,f,X,y,c,L,n] of words2){x.font=f;x.fillStyle=c;for(let k=0;k<n;k++)x.fillText(s[k],X+L[k].at,y)}
};
function shot(t){
  let i=SHOTS.length-1;while(SHOTS[i][0]>t+1e-6)i--;const u=(t-SHOTS[i][0])/.27;
  if(i&&u<1){draw(i-1,t,prev);draw(i,t,main);main.save();main.beginPath();for(let y=0;y<H;y+=8)for(let x=0;x<W;x+=8)if(rand((x>>3)+(y>>3)*61+i*.37)>u*1.02)main.rect(x,y,8,8);main.clip();main.setTransform(1,0,0,1,0,0);main.drawImage(prev.canvas,0,0);main.restore()} // blocks swap one picture for the next
  else draw(i,t,main);
  const o=cl((t-C.out)/(C.total-C.out-.1));if(o){main.fillStyle='#fff';for(let y=0;y<H;y+=4)for(let x=0;x<W;x+=4)if(rand((x>>2)+(y>>2)*120+.9)<o*1.01)main.fillRect(x,y,4,4)}
}
const EXTRA={
 house:'<path fill="var(--leaf)" d="M-62 8a17 24 0 0 1 24-34a17 24 0 0 1 10 34z"/><rect x="-32" y="-44" width="64" height="52" fill="#fff"/><rect x="18" y="-44" width="14" height="52" fill="var(--cream)"/><path fill="var(--red)" d="M-42 -42L0 -80L42 -42z"/><path fill="var(--red2)" d="M0 -80L42 -42H22z"/><rect x="-8" y="-24" width="17" height="32" fill="var(--blue)"/><rect x="-26" y="-32" width="12" height="13" fill="var(--fire)"/>',
 parcel:'<rect x="-26" y="-40" width="52" height="46" fill="#d99a66"/><rect x="-6" y="-40" width="12" height="46" fill="var(--red)"/><path fill="none" stroke="var(--red)" stroke-width="8" d="M0 -42q-16 -20 -18 -4q4 8 18 4q16 -20 18 -4q-4 8 -18 4"/>',
 coin:'<circle cy="-40" r="34" fill="var(--bg)"/><circle cy="-40" r="22" fill="var(--fire)"/><rect x="-5" y="-54" width="10" height="28" fill="var(--bg)"/>',coinside:'<ellipse cy="-40" rx="15" ry="34" fill="var(--bg)"/><rect x="-5" y="-60" width="8" height="40" fill="var(--fire)"/>',
 phone:'<rect x="-28" y="-92" width="56" height="98" rx="9" fill="var(--ink)"/><rect x="-21" y="-82" width="42" height="72" fill="var(--blue)"/><rect x="-14" y="-74" width="12" height="12" fill="var(--fire)"/><rect x="3" y="-74" width="12" height="12" fill="#fff"/><rect x="-14" y="-55" width="12" height="12" fill="var(--red)"/><rect x="3" y="-55" width="12" height="12" fill="var(--fire)"/>',
 shoes:'<path fill="var(--red)" d="M-52 -46h28q6 22 34 26q34 4 38 20H-52z"/><rect x="-54" y="-2" width="104" height="10" fill="#fff"/><path stroke="#fff" stroke-width="6" d="M-20 -30l12 -8M-8 -20l12 -8"/>',
 cloud:'<path fill="#fff" d="M-60 0q0 -22 24 -22q8 -26 34 -20q22 -10 30 14q28 0 28 28z"/>'};
const ready2=(async()=>{
  await ready;ox=0;await Promise.all([SERIF(34),ITAL(27),SANS(13)].map(f=>document.fonts.load(f,'Mind')));
  const cells=(d,x0=0,y0=0)=>{const l=[];for(let i=0;i<d.length;i++)if(d[i])l.push([i%d.w-x0,(i/d.w|0)-y0,d[i]]);return l};
  big=cells(await load(V('build/mind_big.png','build/mind_big_t.png')));small=cells(await load('build/mind_small.png'),80,60);hand=await Promise.all(HANDS.map(load));
  RISE=await Promise.all(Array.from({length:120},(_,i)=>load(`build/mind_o${V('w','t')}${String(i).padStart(3,'0')}.png`)));
  MIND=await Promise.all(Array.from({length:356},(_,i)=>load(`build/mind_${V('w','t')}${String(i).padStart(3,'0')}.png`)));
  const D=DRAWN,S={shop:[D[3],.86],boat:[D[8],.72],factory:[D[4],.74],bank:[D[1],.86],robot:[D[7],.86],house:[EXTRA.house,.8],shoes:[EXTRA.shoes,.8],pencil:[D[5],.62],phone:[EXTRA.phone,.68],book:[D[10],.62],people:[D[9],.7],coinbig:[EXTRA.coin,.85],mega:[D[2],.66],shopbig:[D[3],1.3],coin:[EXTRA.coin,.24],coinside:[EXTRA.coinside,.24],ship:[D[8],1.0],parcel:[EXTRA.parcel,.42],bankbig:[D[1],1.25],robotbig:[D[7],1.35]};
  for(const k in S)P[k]=await sprite(...S[k]);P.cloud=await sprite(EXTRA.cloud,.5,false);
  const n=Math.round((C.world[1]-C.world[0])*30)+12;W0=await Promise.all(Array.from({length:n},(_,i)=>load(`build/${V('w','t')}${String(i).padStart(3,'0')}.png`)));
})();

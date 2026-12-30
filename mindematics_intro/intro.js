// The Mindematics video intro, drawn on a 480x270 grid (4x = 1920x1080). frame(t) draws the picture at t seconds.
// Open intro.html to watch it; render.js turns it into a video. sound.py uses the same times: change both together.
const T={spark:.25,head:.6,headEnd:1.9,fire:2.15,world:2.6,first:3.35,gap:.42,climb:.38,round:.42,pop:.35,slide:8.75,type:9.55,key:.08,sub:10.65,out:12.5,end:13.1};
const TALL=location.hash.includes('tall'),W=TALL?270:480,H=TALL?480:270,SW=480,SH=300,CX=331,CY=126,R=50,BULB=229,YO=TALL?-128:30,START=95,TURN=11,TILT=.3;
const rgb=(r,g,b)=>(255<<24|b<<16|g<<8|r)>>>0,PAGE=rgb(251,245,234),INK=rgb(2,30,53),GLOW=rgb(255,227,138),HOT=rgb(255,255,255),FOLD=rgb(159,176,204),EDGE=rgb(29,45,80),SOFT=rgb(86,107,132);
const LAND=[rgb(127,190,82),rgb(109,170,68),rgb(78,130,54)],WOOD=[rgb(98,165,64),rgb(84,146,56),rgb(62,112,46)],SEA=[rgb(56,140,204),rgb(47,127,184),rgb(35,98,148)],ICE=[rgb(255,255,255),rgb(228,238,246),rgb(186,204,220)];
const cl=x=>Math.max(0,Math.min(1,x)),ease=x=>x<.5?4*x*x*x:1-(2-2*x)**3/2,back=u=>u<=0?0:u>=1?1:1+2.4*(u-1)**3+1.4*(u-1)**2,rand=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
const g=document.getElementById('c').getContext('2d',{willReadFrequently:true}),img=g.createImageData(W,H),buf=new Uint32Array(img.data.buffer);
const low=rgb(196,230,247);let head=[],sky=[],earth,things,name,sub,ox=0;
const put=(x,y,c)=>{x=Math.round(x+ox);y=Math.round(y)-YO;if(x>=0&&y>=0&&x<W&&y<H)buf[y*W+x]=c};
async function load(u){
  const i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;const x=c.getContext('2d');x.drawImage(i,0,0);
  const d=new Uint32Array(x.getImageData(0,0,c.width,c.height).data.buffer);for(let k=0;k<d.length;k++)if(d[k]>>>24<128)d[k]=0;d.w=c.width;d.h=c.height;return d;
}
// words as pixels: draw the font small, keep only solid cells
function words(text,font,track=0){
  const c=document.createElement('canvas');c.width=320;c.height=80;const x=c.getContext('2d',{willReadFrequently:true});x.font=font;let p=4;
  return [...text].map((ch,i)=>{x.clearRect(0,0,320,80);x.fillText(ch,Math.round(p),56);const d=x.getImageData(0,0,320,80).data,o=[];for(let k=0;k<320*80;k++)if(d[k*4+3]>120)o.push([k%320-4,(k/320|0)-56]);
    p=4+x.measureText(text.slice(0,i+1)).width+track*(i+1);o.end=p-4;return o});
}
const spot=(i,u)=>{ // where thought i is, u seconds after it leaves the bulb
  if(u<T.climb)return [CX,BULB-12+(CY+R+4-BULB+12)*ease(cl(u/T.climb))];
  const d=((things[i][0]-180+540)%360)-180,q=(180+d*ease(cl((u-T.climb)/T.round)))*Math.PI/180;return [CX+Math.sin(q)*(R+4),CY-Math.cos(q)*(R+4)];
};
function flash(u){if(u<0||u>.33)return;const f=u/.33,r=12+f*7;for(let k=0;k<12;k++)for(let e=0;e<3;e+=.5)put(CX+Math.cos(k*Math.PI/6)*(r+e),BULB+Math.sin(k*Math.PI/6)*(r+e),GLOW)}
const dot=(x,y)=>{for(let p=-2;p<=2;p++)for(let q=-2;q<=2;q++)if(Math.abs(p)+Math.abs(q)<4)put(x+p,y+q,Math.abs(p)+Math.abs(q)<2?HOT:GLOW)};
const burst=(x,y,f)=>{for(let k=0;k<10;k++){const e=4+f*13;put(x+Math.cos(k*Math.PI/5)*e,y+Math.sin(k*Math.PI/5)*e,k%2?HOT:GLOW)}};
function frame(t){
  buf.fill(PAGE);ox=TALL?135-CX:240-CX-Math.round(114*ease(cl((t-T.slide)/.85)));
  // sky and Earth open from the tip of the stem
  const z=back((t-T.world)/.7),by=CY+R+4;
  if(t>=T.fire)for(const [x,y,c,stem] of sky)if(stem&&y>BULB-14-(BULB-by)*cl((t-T.fire)/(T.world-T.fire))*1.2)put(x,y,c);
  if(z>.02){
    const layer=new Uint32Array(SW*SH);for(const [x,y] of head)if((x-CX)**2+(y-CY-2)**2<7300)layer[y*SW+x]=low;for(const [x,y,c] of sky)layer[y*SW+x]=c;
    if(z>=1){for(const [x,y,c] of sky)put(x,y,c)}
    else for(let y=0;y<SH;y++)for(let x=200;x<462;x++){const X=Math.floor(CX+(x+.5-CX)/z),Y=Math.floor(by+(y+.5-by)/z);if(X>=0&&Y>=0&&X<SW&&Y<SH&&layer[Y*SW+X]&&!(Y>by&&Math.abs(X-CX)<4))put(x,y,layer[Y*SW+X])}
    things.forEach(([a,x0,y0,d],i)=>{
      const s0=back((t-T.first-T.gap*i-T.climb-T.round)/T.pop);if(s0<=.05)return;
      const q=a*Math.PI/180,bx=CX+Math.sin(q)*R,b=CY-Math.cos(q)*R,s=Math.max(1,s0);
      for(let y=Math.floor(b+(y0-b)*s);y<=b+(y0+d.h-b)*s;y++)for(let x=Math.floor(bx+(x0-bx)*s);x<=bx+(x0+d.w-bx)*s;x++){const X=Math.floor(bx+(x+.5-bx)/s0)-x0,Y=Math.floor(b+(y+.5-b)/s0)-y0;if(X>=0&&Y>=0&&X<d.w&&Y<d.h&&d[Y*d.w+X])put(x,y,d[Y*d.w+X])}
    });
    const r=R*z,cy=by-(by-CY)*z,ct=Math.cos(TILT),st=Math.sin(TILT),n=Math.ceil(r);
    for(let j=-n;j<n;j++)for(let i=-n;i<n;i++){
      const x=(i+.5)/r,y=(j+.5)/r,q=x*x+y*y;if(q>=1)continue;
      const w=Math.sqrt(1-q),up=-y*ct+w*st,lat=Math.asin(up)*180/Math.PI,lon=Math.atan2(x,w*ct+y*st)*180/Math.PI+START-TURN*(t-T.world),u=Math.floor((lon+540)%360+360)%360,v=Math.min(179,Math.floor(90-lat)),dry=earth[v*360+u];
      const k=x*.55+y*.75>.68?2:x*.55+y*.75>.4?1:0;put(CX+i,Math.floor(cy)+j,(dry&&(lat>74||lat<-66)?ICE:dry?(Math.abs(lat)<14?WOOD:LAND):SEA)[k]);
    }
  }
  // the paper plane comes out from behind the head and keeps circling; the head is drawn after it
  if(t>T.first){
    const q=Math.PI+(t-T.first)/5.2*2*Math.PI,ring=q=>[CX+Math.sin(q)*83,CY-Math.cos(q)*83],[x0,y0]=ring(q),ux=Math.cos(q),uy=Math.sin(q);
    const inside=(x,y)=>{const u=(x-x0)*ux+(y-y0)*uy,v=(y-y0)*ux-(x-x0)*uy;if(u>13||u<-12)return 0;const e=(13-u)*.27,i=u<-7?(-7-u)*1.25:0;return Math.abs(v)<=e&&Math.abs(v)>=i?(v>0?2:1):0};
    for(let k=1;k<5;k++)put(...ring(q-.17-k*.055),FOLD);
    for(let y=Math.floor(y0)-16;y<y0+16;y++)for(let x=Math.floor(x0)-16;x<x0+16;x++){const c=inside(x,y);if(c)put(x,y,c===2?FOLD:HOT);else if(inside(x+1,y)||inside(x-1,y)||inside(x,y+1)||inside(x,y-1))put(x,y,EDGE)}
  }
  // one spark, then the mind gathers round it
  if(t<T.fire){const u=t-T.spark;if(u>0){const r=2+Math.abs(Math.sin(u*5))*2;for(let y=-8;y<=8;y++)for(let x=-8;x<=8;x++){const d=Math.abs(x)+Math.abs(y);if(d<r+3)put(CX+x,BULB+y,d<r-1?HOT:d<r+2?GLOW:EDGE)}}}
  if(t>T.head)head.forEach(([x,y,c],i)=>{
    const u=cl(((t-T.head)/(T.headEnd-T.head)-rand(i)*.45)/.55);if(!u)return;if(u>=1)return put(x,y,c);
    const e=ease(u),a=rand(i+.3)*6.283,d=130+rand(i+.7)*170;put(x+Math.cos(a)*d*(1-e),y+Math.sin(a)*d*.7*(1-e),c);
  });
  // the first thought makes the Earth, the others make what stands on it
  flash(t-T.fire);if(t>=T.fire&&t<T.world)dot(...spot(0,(t-T.fire)/(T.world-T.fire)*T.climb*.99));if(t>=T.world&&t<T.world+.26)burst(CX,by,(t-T.world)/.26);
  things.forEach((_,i)=>{
    const u=t-T.first-T.gap*i,go=T.climb+T.round;if(u<0||u>go+.26)return;flash(u);
    if(u<go){for(let k=9;k>0;k--){const v=u-k*.012;if(v<0)continue;const [x,y]=spot(i,v),n=k<5?1:0;for(let p=0;p<=n;p++)for(let q=0;q<=n;q++)put(x+p,y+q,GLOW)}dot(...spot(i,u))}
    else burst(...spot(i,go),(u-go)/.26);
  });
  // the name types itself
  if(t>T.type-.1){
    ox=TALL?18:222;const n=Math.min(name.length,Math.max(0,Math.floor((t-T.type)/T.key)+1)),Y=(TALL?60:138)+YO;
    for(let i=0;i<n;i++)for(const [x,y] of name[i])put(x,y+Y,INK);
    const at=n?name[n-1].end:0;if(t<T.type+name.length*T.key||(t-T.type)%.7<.35&&t<T.sub)for(let y=-27;y<4;y++)for(let x=2;x<5;x++)put(at+x,y+Y,INK);
    sub.forEach((l,i)=>{if(t>T.sub+i*.04)for(const [x,y] of l)put(x+2,y+Y+(TALL?21:26),SOFT)});
  }
  // out: the page breaks up into navy, ready for the episode
  const o=cl((t-T.out)/(T.end-T.out-.1));if(o)for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(rand((x>>2)+(y>>2)*120+.9)<o*1.01)buf[y*W+x]=INK;
  g.putImageData(img,0,0);
}
window.ready=(async()=>{
  const m=await load(SCENES[2]);earth=await load(EARTH);things=await Promise.all(THINGS.map(async a=>[...a.slice(0,3),await load(a[3])]));
  // the picture holds the mind and the sky: a row belongs to the head between its first and last navy cell
  for(let y=0;y<SH;y++){let a=1e9,b=-1;if(y>=200)for(let x=0;x<SW;x++){const c=m[y*SW+x];if(c&&(c&255)<60&&(c>>>16&255)<110){a=Math.min(a,x);b=x}}
    for(let x=0;x<SW;x++){const c=m[y*SW+x];if(c)(x>=a&&x<=b||y>=200&&(c&255)<150&&Math.abs(x-CX)>3?head:sky).push([x,y,c,y>CY+R-4&&Math.abs(x-CX)<4&&(c&255)<150])}}
  await Promise.all([document.fonts.load('600 46px Newsreader','M'),document.fonts.load('700 15px Figtree','O')]);
  if(!document.fonts.check('600 46px Newsreader')||[...document.fonts].every(f=>f.status!=='loaded'))console.error('fonts did not load');
  name=words('Mindematics','600 40px Newsreader');sub=words('ORIGINALS','700 15px Figtree',4);window.info={w:name.at(-1).end,head:head.length,sky:sky.length};
})();
if(!location.hash)ready.then(()=>{const s=performance.now(),go=n=>{frame((n-s)/1000%(T.end+.6));requestAnimationFrame(go)};requestAnimationFrame(go)});

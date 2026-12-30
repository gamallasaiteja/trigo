// node banner.js   makes out/youtube_banner.png, 2560x1440. TVs show all of it, computers the middle strip (423 high), phones only the middle 1546x423.
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),http=require('http'),ROOT=path.join(__dirname,'..');
(async()=>{
  const type={'.html':'text/html','.js':'text/javascript','.png':'image/png'},srv=http.createServer((q,r)=>{const f=path.join(ROOT,path.normalize(decodeURI(q.url.split('?')[0])));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':type[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
  await new Promise(r=>srv.on('listening',r));const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exitCode=1});
  await p.goto(`http://127.0.0.1:${srv.address().port}/mindematics_launch/launch.html#render`);await p.evaluate(()=>ready2);
  const png=await p.evaluate(async()=>{
    const w=640,h=360,k=4,d=new ImageData(w,h),o=new Uint32Array(d.data.buffer);o.fill(WHITE);
    const at=(x,y,c)=>{if(x>=0&&y>=0&&x<w&&y<h)o[y*w+x]=c},put=(s,x,y)=>{for(let j=0;j<s.h;j++)for(let i=0;i<s.w;i++)if(s[j*s.w+i])at(x+i-s.ox,y+j-s.oy,s[j*s.w+i])};
    const G=224,sky=SKY2;for(const [x,y] of [[70,60],[250,38],[430,70],[585,44],[20,118],[618,112]]){const c=P.cloud;for(let j=0;j<c.h;j++)for(let i=0;i<c.w;i++)if(c[j*c.w+i])at(x+i-c.ox,y+j-c.oy,sky)}
    for(let y=G;y<h;y++)for(let x=0;x<w;x++)at(x,y,y<G+3?rgb(78,130,54):(y-G)%34<2&&y>G+12?rgb(92,150,60):rgb(109,170,68));
    put(P.shop,64,G);put(P.boat,171,G);put(P.factory,461,G);put(P.robot,580,G); // from a stall to a robot
    const l=document.createElement('canvas');l.width=w;l.height=h;l.getContext('2d').putImageData(d,0,0);
    const c=document.createElement('canvas');c.width=w*k;c.height=h*k;const x=c.getContext('2d');x.imageSmoothingEnabled=false;x.drawImage(l,0,0,w*k,h*k);x.scale(k,k);x.textAlign='center';
    x.fillStyle=css(INK);x.font=SERIF(36);x.fillText('Mindematics',320,168);x.fillStyle=css(BLUE);x.font=SANS(12);x.letterSpacing='4px';x.fillText('ORIGINALS',322,185);x.letterSpacing='0px';x.fillStyle=css(INK);x.font=`500 16px Newsreader`;x.fillText('Knowledge into stories.',320,206);
    return c.toDataURL('image/png').split(',')[1]});
  fs.writeFileSync(path.join(__dirname,'out/youtube_banner.png'),Buffer.from(png,'base64'));await b.close();srv.close();
})();

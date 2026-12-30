// node render.js [tall] [time,time...] [file]  tall: 1080x1920 for phones.  With times: stills only. Without: the whole video (run world.py and sound.py first).
const tall=process.argv[2]==='tall';if(tall)process.argv.splice(2,1);const GW=tall?270:480,GH=tall?480:270;
const {chromium}=require('playwright'),{spawn}=require('child_process'),path=require('path'),fs=require('fs'),http=require('http'),FPS=30,LOGO=[6,4.5],ROOT=path.join(__dirname,'..'),WORKERS=4;
(async()=>{
  const type={'.html':'text/html','.js':'text/javascript','.png':'image/png'},srv=http.createServer((q,r)=>{const f=path.join(ROOT,path.normalize(decodeURI(q.url.split('?')[0])));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':type[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
  await new Promise(r=>srv.on('listening',r));const b=await chromium.launch(),url=`http://127.0.0.1:${srv.address().port}/mindematics_launch/launch.html#render${tall?'tall':''}`;
  const open=async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exitCode=1});p.on('console',m=>m.type()==='error'&&!/favicon/.test(m.location().url)&&console.error(m.text(),m.location().url));await p.goto(url);await p.evaluate(()=>ready2);return p};
  const grab=(p,ts)=>p.evaluate(ts=>ts.map(t=>{shot(t);const u=img.data;let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)}),ts);
  const pick=process.argv[2],pages=await Promise.all(Array.from({length:pick?1:WORKERS},open)),end=await pages[0].evaluate(()=>C.total),times=pick?pick.split(',').map(Number):Array.from({length:Math.round(end*FPS)},(_,i)=>i/FPS);
  const raw=['-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',`${GW}x${GH}`,'-r',FPS,'-i','-'];
  const args=pick?[...raw,'-vf',`tile=${tall?8:4}x${Math.ceil(times.length/(tall?8:4))}:padding=6`,'-frames:v',1,process.argv[3]||'stills.png']
    :[...raw,'-i',path.join(__dirname,'build/sound.wav'),'-i',path.join(__dirname,`build/logo${tall?'_tall':''}.mkv`),'-filter_complex',`[0]scale=${GW*4}:${GH*4}:flags=neighbor:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[a];[2]fade=t=in:d=0.4:color=white,scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1[v]`,'-map','[v]','-map','1:a','-c:v','libx264','-preset','medium','-crf',16,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',path.join(__dirname,`out/mindematics_season_one_launch${tall?'_vertical':''}.mp4`)];
  // the last seconds: the Originals logo, from its own animation (from second LOGO[0], for LOGO[1] seconds), smooth instead of pixels
  const logo=path.join(__dirname,`build/logo${tall?'_tall':''}.mkv`),SZ=[GW*4,GH*4];
  const makeLogo=async()=>{const n=Math.round(LOGO[1]*FPS),ps=await Promise.all([0,1].map(async()=>{const p=await b.newPage({viewport:{width:SZ[0],height:SZ[1]}});p.on('pageerror',e=>{console.error(e);process.exitCode=1});await p.goto(url.split('/mindematics_launch')[0]+'/mindematics_logo/animation.html#render-originals');return p}));
    const g=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','png','-r',String(FPS),'-i','-','-c:v','ffv1','-pix_fmt','bgr0',logo],{stdio:['pipe','inherit','inherit']}),ok=new Promise((r,j)=>g.on('close',c=>c?j(new Error('logo '+c)):r()));
    for(let i=0;i<n;i+=2)for(const s of await Promise.all(ps.map(async(p,k)=>{if(i+k>=n)return;await p.evaluate(t=>draw(t),LOGO[0]+(i+k)/FPS);return p.screenshot({type:'png'})})))if(s)g.stdin.write(s);
    g.stdin.end();await ok;await Promise.all(ps.map(p=>p.close()))};
  if(!pick)await makeLogo();
  const f=spawn('ffmpeg',args.map(String),{stdio:['pipe','inherit','inherit']}),done=new Promise((r,j)=>f.on('close',c=>c?j(new Error('ffmpeg '+c)):r()));
  const parts=[];for(let i=0;i<times.length;i+=20)parts.push(times.slice(i,i+20));
  for(let i=0;i<parts.length;i+=pages.length)for(const list of await Promise.all(pages.map((p,k)=>parts[i+k]?grab(p,parts[i+k]):[])))for(const s of list)if(!f.stdin.write(Buffer.from(s,'base64')))await new Promise(r=>f.stdin.once('drain',r));
  f.stdin.end();await done;await b.close();srv.close();
})();

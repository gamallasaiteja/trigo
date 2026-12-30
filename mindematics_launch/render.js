// node render.js [tall] [time,time...] [file]  tall: 1080x1920 for phones.  With times: stills only. Without: the whole video (run world.py, mind.js, logo_frames.js and sound.py first).
const tall=process.argv[2]==='tall';if(tall)process.argv.splice(2,1);const GW=tall?270:480,GH=tall?480:270,K=tall||process.argv[2]?4:8; // K: size of one pixel block. The wide video is drawn in 4K and also saved in 1080p
const {chromium}=require('playwright'),{spawn}=require('child_process'),path=require('path'),fs=require('fs'),http=require('http'),FPS=30,ROOT=path.join(__dirname,'..'),WORKERS=4;
(async()=>{
  const type={'.html':'text/html','.js':'text/javascript','.png':'image/png'},srv=http.createServer((q,r)=>{const f=path.join(ROOT,path.normalize(decodeURI(q.url.split('?')[0])));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':type[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
  await new Promise(r=>srv.on('listening',r));const b=await chromium.launch(),url=`http://127.0.0.1:${srv.address().port}/mindematics_launch/launch.html#render${tall?'tall':''}-k${K}`;
  const open=async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exitCode=1});p.on('console',m=>m.type()==='error'&&!/favicon/.test(m.location().url)&&console.error(m.text(),m.location().url));await p.goto(url);await p.evaluate(()=>ready2);return p};
  const grab=(p,ts)=>p.evaluate(async ts=>{const o=[];for(const t of ts){await prep(t);shot(t);const u=new Uint8Array(await(await new Promise(r=>main.canvas.toBlob(r,'image/png'))).arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));o.push(btoa(s))}return o},ts);
  const pick=process.argv[2],pages=await Promise.all(Array.from({length:pick?1:WORKERS},open)),end=await pages[0].evaluate(()=>C.total),times=pick?pick.split(',').map(Number):Array.from({length:Math.round(end*FPS)},(_,i)=>i/FPS);
  const raw=['-y','-loglevel','error','-f','image2pipe','-c:v','png','-r',FPS,'-i','-'];
  const enc=crf=>['-map','1:a','-c:v','libx264','-preset','fast','-tune','animation','-crf',crf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart'];
  const args=pick?[...raw,'-vf',`scale=iw/${tall?4:3}:-1:flags=area,tile=${tall?8:4}x${Math.ceil(times.length/(tall?8:4))}:padding=6`,'-frames:v',1,process.argv[3]||'stills.png']
    :[...raw,'-i',path.join(__dirname,'build/sound.wav'),'-filter_complex',`[0]scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1${tall?'[v]':',split[v4][q];[q]scale=1920:1080:flags=area[v]'}`,...(tall?[]:['-map','[v4]',...enc(17),path.join(__dirname,'build/mindematics_season_one_launch_4k.mp4')]),'-map','[v]',...enc(14),path.join(__dirname,`out/mindematics_season_one_launch${tall?'_vertical':''}.mp4`)];
  const f=spawn('ffmpeg',args.map(String),{stdio:['pipe','inherit','inherit']}),done=new Promise((r,j)=>f.on('close',c=>c?j(new Error('ffmpeg '+c)):r()));
  const parts=[];for(let i=0;i<times.length;i+=4)parts.push(times.slice(i,i+4));
  for(let i=0;i<parts.length;i+=pages.length)for(const list of await Promise.all(pages.map((p,k)=>parts[i+k]?grab(p,parts[i+k]):[])))for(const s of list)if(!f.stdin.write(Buffer.from(s,'base64')))await new Promise(r=>f.stdin.once('drain',r));
  f.stdin.end();await done;await b.close();srv.close();
})();

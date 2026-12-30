// node episode_intro.js [tall] [time,time... file]   the 3 second intro for the start of every episode: 4K and 1080p wide, or 1080x1920. Run mind.js and episode_intro.py first.
const tall=process.argv[2]==='tall';if(tall)process.argv.splice(2,1);
const {chromium}=require('playwright'),{spawn}=require('child_process'),path=require('path'),fs=require('fs'),http=require('http'),ROOT=path.join(__dirname,'..'),pick=process.argv[2],K=tall||pick?4:8,FPS=30;
const scene=()=>{ // drawn with the tools of launch.js
  const intro=t=>{const m=MIND[Math.max(0,Math.min(89,Math.round(t*30)))],mx=V(Math.round(130*(1-ease(cl((t-.95)/.45)))),0),my=V(0,140);buf.fill(PAGE);for(let i=0;i<m.length;i++)if(m[i])px(mx+i%m.w,my+(i/m.w|0),m[i]);
    const x=V(222,18),y=V(150,72),n=t-1.35,L=text('Mindematics',SERIF(40),x,y,INK,{t:n,key:.055,left:true})[1],k=Math.max(0,Math.min(11,Math.floor(n/.055)+1));
    if(n>-.1&&n<.75)box(x+(k?L[k-1].end:0)+2,y-27,3,31,INK);text('ORIGINALS',SANS(15),x+2,y+V(26,23),BLUE,{track:4,left:true,t:t-2,key:.02})};
  SHOTS.length=0;SHOTS.push([0,intro]);C.out=99;C.total=100;
  return Promise.all(Array.from({length:90},(_,i)=>load(`build/mind_i${V('w','t')}${String(i).padStart(3,'0')}.png`))).then(l=>{MIND=l});
};
(async()=>{
  const type={'.html':'text/html','.js':'text/javascript','.png':'image/png'},srv=http.createServer((q,r)=>{const f=path.join(ROOT,path.normalize(decodeURI(q.url.split('?')[0])));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':type[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
  await new Promise(r=>srv.on('listening',r));const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exitCode=1});
  await p.goto(`http://127.0.0.1:${srv.address().port}/mindematics_launch/launch.html#render${tall?'tall':''}-k${K}`);await p.evaluate(()=>ready2);await p.evaluate(scene);
  const ts=pick?pick.split(',').map(Number):Array.from({length:90},(_,i)=>i/FPS),o=n=>path.join(__dirname,n),enc=crf=>['-map','1:a','-c:v','libx264','-preset','medium','-tune','animation','-crf',crf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart'],fx='scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1';
  const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','png','-r',FPS,'-i','-',...(pick?['-vf',`scale=iw/${tall?4:3}:-1:flags=area,tile=${tall?8:4}x${Math.ceil(ts.length/(tall?8:4))}:padding=6`,'-frames:v',1,process.argv[3]]:['-i',o('build/episode_intro.wav'),'-filter_complex',tall?`[0]${fx}[v]`:`[0]${fx},split[v4][q];[q]scale=1920:1080:flags=area[v]`,...(tall?[]:['-map','[v4]',...enc(15),o('out/episode_intro_4k.mp4')]),'-map','[v]',...enc(14),o(`out/episode_intro${tall?'_vertical':''}.mp4`)])].map(String),{stdio:['pipe','inherit','inherit']}),done=new Promise((r,j)=>f.on('close',c=>c?j(Error('ffmpeg '+c)):r()));
  for(const t of ts)f.stdin.write(Buffer.from(await p.evaluate(t=>{shot(t);return main.canvas.toDataURL('image/png').split(',')[1]},t),'base64'));
  f.stdin.end();await done;await b.close();srv.close();
})();

// node render.js [seconds,seconds...]  With times: stills only. Without: the whole video (needs out/sound.wav from sound.py).
const {chromium}=require('playwright'),{spawn}=require('child_process'),path=require('path'),FPS=30;
(async()=>{
  const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exitCode=1});p.on('console',m=>m.type()==='error'&&console.error(m.text()));
  await p.goto('file://'+path.join(__dirname,'intro.html')+'#render');await p.evaluate(()=>ready);console.log(await p.evaluate(()=>info));
  const grab=ts=>p.evaluate(ts=>ts.map(t=>{frame(t);const u=img.data;let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)}),ts);
  const pick=process.argv[2],end=await p.evaluate(()=>T.end),times=pick?pick.split(',').map(Number):Array.from({length:Math.round(end*FPS)},(_,i)=>i/FPS);
  const raw=['-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s','480x270','-r',FPS,'-i','-'];
  const args=pick?[...raw,'-vf',`tile=4x${Math.ceil(times.length/4)}:padding=6`,'-frames:v',1,process.argv[3]||'stills.png']
    :[...raw,'-i',path.join(__dirname,'out/sound.wav'),'-vf','scale=1920:1080:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf',14,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',path.join(__dirname,'out/mindematics_intro.mp4')];
  const f=spawn('ffmpeg',args.map(String),{stdio:['pipe','inherit','inherit']}),done=new Promise((r,j)=>f.on('close',c=>c?j(new Error('ffmpeg '+c)):r()));
  for(let i=0;i<times.length;i+=30)for(const s of await grab(times.slice(i,i+30)))if(!f.stdin.write(Buffer.from(s,'base64')))await new Promise(r=>f.stdin.once('drain',r));
  f.stdin.end();await done;await b.close();
})();

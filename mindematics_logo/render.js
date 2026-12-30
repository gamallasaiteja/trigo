// add the word tagline, ventures or originals at the end for the versions with a line under the name
// node render.js sound.wav   makes animation.mp4 (1920x1080) and animation-vertical.mp4 (1080x1920). With times and a file: stills only, as in node render.js 1,2 stills.png
const {chromium}=require('playwright'),{spawn}=require('child_process'),path=require('path'),FPS=60,tag=['tagline','ventures','originals'].find(k=>k==process.argv.at(-1)),name=v=>`animation${v}${tag?'-'+tag:''}.mp4`,here=f=>path.join(__dirname,f);
(async()=>{const b=await chromium.launch(),pick=process.argv[3]&&process.argv[3]!=tag&&process.argv[2].split(',').map(Number);
  const open=async(w,h)=>{const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>{console.error(e);process.exitCode=1});await p.goto('file://'+here('animation.html')+'#render'+(tag?'-'+tag:''));return p};
  const make=async(w,h,times,args)=>{const pages=await Promise.all([1,2,3].map(()=>open(w,h))),f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','png','-r',FPS,'-i','-',...args].map(String),{stdio:['pipe','inherit','inherit']}),done=new Promise((r,j)=>f.on('close',c=>c?j(Error('ffmpeg')):r()));
    for(let i=0;i<times.length;i+=3)for(const s of await Promise.all(times.slice(i,i+3).map(async(t,k)=>{await pages[k].evaluate(t=>draw(t),t);return pages[k].screenshot({type:'png'})})))f.stdin.write(s);
    f.stdin.end();await done};
  if(pick)await make(800,900,pick,['-vf','tile=5x'+Math.ceil(pick.length/5)+':padding=6','-frames:v',1,process.argv[3]]);
  else{const t=Array.from({length:(tag?10.5:9)*FPS},(_,i)=>i/FPS),v=['-i',process.argv[2],'-vf','scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf',16,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart'];
    await Promise.all([make(1920,1080,t,[...v,here(name(''))]),make(1080,1920,t,[...v,here(name('-vertical'))])])}
  await b.close()})();

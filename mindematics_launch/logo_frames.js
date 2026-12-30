// node logo_frames.js   the Originals logo building itself, for the opening of the launch video: build/logo_w000.png (4K) and logo_t000.png (phones), 30 a second from C.flash.
// It starts on the same head, size and place as the pixel head of the opening (mind_big), and, once the pixels have faded (0.2 s), the camera pulls back to the whole logo.
const {chromium}=require('playwright'),path=require('path'),N=171;
const clock=u=>u<.5?2.15+u*.9:u<2.6?2.6+(u-.5)/2.1*2.85:u<3.6?5.45+(u-2.6)*2.05:7.5+(u-3.6)*1.4; // seconds of the video to seconds of the animation
const VIEW={w:[480,270,8,.5,.15,117,117.5],t:[270,480,4,.55,.205,268,218]}; // grid, size of a pixel, scale and height of the bulb at the start and the end
(async()=>{const b=await chromium.launch(),jobs=[];for(let i=0;i<N;i++)for(const k of 'wt')jobs.push([k,i]);
  await Promise.all(['w','w','w','t'].map(async k=>{const [W,H,K,s0,s1,y0,y1]=VIEW[k],p=await b.newPage({viewport:{width:W*K,height:H*K}});p.on('pageerror',e=>{console.error(e);process.exitCode=1});await p.goto('file://'+path.join(__dirname,'../mindematics_logo/animation.html')+'#render-originals');
    for(let n;(n=jobs.findIndex(j=>j[0]===k))>=0;){const i=jobs.splice(n,1)[0][1],u=i/30,q=Math.max(0,Math.min(1,(u-.17)/.48)),z=q*q*(3-2*q),s=s0*(s1/s0)**z,y=y0+(y1-y0)*z;
      await p.evaluate(([t,v])=>{draw(t);document.querySelector('svg').setAttribute('viewBox',v)},[clock(u),`${500-W/2/s} ${664-y/s} ${W/s} ${H/s}`]);await p.screenshot({path:path.join(__dirname,`build/logo_${k}${String(i).padStart(3,'0')}.png`)})}}));await b.close()})();

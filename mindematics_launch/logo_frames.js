// node logo_frames.js   the pictures behind the opening of the launch video: build/logo_w000.png (4K) and logo_t000.png (phones), 30 a second from 0. The Originals logo animation on its own clock and camera:
// the M flickers on in the dark, the camera pulls back to the lit mind and waits there for the first line, then (from FLASH, C.flash in launch.js) the thought becomes the world and the logo.
const {chromium}=require('playwright'),path=require('path'),FLASH=4,N=294;
const rise=u=>u<.5?2.15+u*.9:u<2.6?2.6+(u-.5)/2.1*2.85:u<3.6?5.45+(u-2.6)*2.05:7.5+(u-3.6)*1.4; // seconds of the video to seconds of the animation
const clock=t=>t<1.1?t+.15:t<1.8?1.25+(t-1.1)/.7*.9:t<FLASH?2.15:rise(t-FLASH);
const VIEW={w:[480,270,8,[1.8,117],[.3,165],[.15,117.5]],t:[270,480,4,[2.2,230],[.36,300],[.205,218]]}; // grid, size of a pixel, then scale and height of the bulb: close, with the line, whole logo
const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
(async()=>{const b=await chromium.launch(),jobs=[];for(let i=0;i<N;i++)for(const k of 'wt')jobs.push([k,i]);
  await Promise.all(['w','w','w','t'].map(async k=>{const [W,H,K,A,B,C]=VIEW[k],p=await b.newPage({viewport:{width:W*K,height:H*K}});p.on('pageerror',e=>{console.error(e);process.exitCode=1});await p.goto('file://'+path.join(__dirname,'../mindematics_logo/animation.html')+'#render-originals');
    for(let n;(n=jobs.findIndex(j=>j[0]===k))>=0;){const i=jobs.splice(n,1)[0][1],t=i/30,late=t>FLASH,[F,G]=late?[B,C]:[A,B],z=ease(late?(t-FLASH-.1)/.5:(t-1.1)/.75),s=F[0]*(G[0]/F[0])**z,y=F[1]+(G[1]-F[1])*z;
      await p.evaluate(([t,v,wait])=>{draw(t);document.querySelector('svg').setAttribute('viewBox',v);document.querySelector('#sparks').style.display=wait?'none':''},[clock(t),`${500-W/2/s} ${664-y/s} ${W/s} ${H/s}`,t<FLASH]);await p.screenshot({path:path.join(__dirname,`build/logo_${k}${String(i).padStart(3,'0')}.png`)})}}));await b.close()})();

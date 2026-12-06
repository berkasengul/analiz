// TCL yeni site ağır çekim kaydı. Kullanım: OUTDIR=... [MOB=1] node rec_tcl.js <ad>
const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
const K=8, MOB=!!process.env.MOB, BASE=process.env.BASE||'http://127.0.0.1:8766/index.html';
(async()=>{const [,,name]=process.argv;const dir=process.env.OUTDIR;
const fd=dir+'/s_'+name; fs.rmSync(fd,{recursive:true,force:true}); fs.mkdirSync(fd,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']});
const VW=MOB?430:1600, VH=MOB?932:720;
const ctx=await b.newContext(MOB?{viewport:{width:VW,height:VH},isMobile:true,hasTouch:true,deviceScaleFactor:2}:{viewport:{width:VW,height:VH}});
await ctx.addInitScript((K)=>{try{localStorage.setItem('tcl-x-notice','1')}catch(e){}
 const S=1/K;const pn=performance.now.bind(performance);const t0=pn();performance.now=()=>t0+(pn()-t0)*S;
 const D=Date.now;const d0=D();Date.now=()=>d0+(D()-d0)*S;
 const raf=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=cb=>raf(()=>cb(performance.now()));
 const st=window.setTimeout.bind(window);window.setTimeout=(f,ms,...a)=>st(f,(ms||0)*K,...a);
 const si=window.setInterval.bind(window);window.setInterval=(f,ms,...a)=>si(f,(ms||0)*K,...a);},K);
const p=await ctx.newPage();
const cdp=await ctx.newCDPSession(p);
await cdp.send('Animation.enable'); await cdp.send('Animation.setPlaybackRate',{playbackRate:1/K});
const frames=[]; let rec=false;
cdp.on('Page.screencastFrame',async(f)=>{ if(rec){ const i=frames.length; fs.writeFileSync(`${fd}/${String(i).padStart(5,'0')}.jpg`,Buffer.from(f.data,'base64')); frames.push(f.metadata.timestamp);} cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{}); });
const real=ms=>new Promise(r=>setTimeout(r,ms));
const W=s=>real(s*1000*K);
const start=async()=>{ await cdp.send('Page.startScreencast',{format:'jpeg',quality:90,maxWidth:MOB?860:1600,maxHeight:MOB?1864:720,everyNthFrame:1}); rec=true; };
const go=async(h,wait=14000)=>{ await p.goto(BASE+h,{waitUntil:'domcontentloaded'}); await real(wait); await p.evaluate(()=>document.querySelectorAll('button').forEach(e=>{if(e.textContent.trim()==='OK')e.click()})); await real(1500); };
const ease=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
const scroll=async(y0,y1,sec,e=true)=>{ const n=Math.round(sec*30); for(let i=1;i<=n;i++){ const u=i/n; await p.evaluate(y=>window.scrollTo(0,y), y0+(y1-y0)*(e?ease(u):u)); await W(1/30);} };
const top=q=>p.evaluate(q=>{const e=document.querySelector(q);return e?Math.round(e.getBoundingClientRect().top+scrollY):0},q);
const click=async(q,i=0)=>p.evaluate(([q,i])=>{const e=document.querySelectorAll(q)[i]; if(e) e.click(); return !!e},[q,i]);
const clickText=async(t,i=0)=>p.evaluate(([t,i])=>{const e=[...document.querySelectorAll('button,a')].filter(e=>e.textContent.trim()===t)[i]; if(e) e.click(); return !!e},[t,i]);
const drag=async(x0,y,dx,sec)=>{ await p.mouse.move(x0,y); await p.mouse.down(); const n=Math.round(sec*30); for(let i=1;i<=n;i++){ await p.mouse.move(x0+dx*ease(i/n),y); await W(1/30);} await p.mouse.up(); };
if(name==='yeni_acilis'){ await go('#/'); const shop=await top('#x-shop');
  await start(); await W(1.2); await scroll(0,shop*0.55,10,false); await scroll(shop*0.55,shop,10,false); await W(1.0); await scroll(shop,shop+700,4); await W(2.0); }
if(name==='yeni_urun'){ await go('#/urun');
  await start(); await W(1.5); await drag(1150,330,-260,2.6); await W(1.0); await clickText('Side'); await W(2.2); await clickText('Back'); await W(2.4);
  await clickText('Front'); await W(2.0); await click('.x-uvc__z'); await W(2.6); await click('.x-uvc__z'); await W(1.5); await drag(1150,330,300,2.4); await W(1.5); }
if(name==='yeni_paket'){ await go('#/magaza/turk-kahvesi');
  await start(); await W(1.8); for(const t of ['Silky Mardin','Piney Aegean']){ await p.evaluate(t=>{const e=[...document.querySelectorAll('button')].find(e=>e.textContent.trim().startsWith(t)); if(e) e.click();},t); await W(2.2);} 
  await p.evaluate(()=>{const e=[...document.querySelectorAll('button')].find(e=>e.textContent.trim().startsWith('Bold Istanbul$')); if(e) e.click();}); await W(2.0);
  await drag(800,330,-420,3.2); await W(2.0); }
if(name==='yeni_gecis'){ await go('#/'); const shop=await top('#x-shop'); await p.evaluate(y=>scrollTo(0,y),shop); await real(6000);
  await start(); await W(1.5); for(let i=1;i<5;i++){ await click('.x-pick',i); await W(2.6);} await click('.x-pick',0); await W(2.4); }
if(name==='yeni_bolumler'){ await go('#/'); const shop=await top('#x-shop'), foot=await top('#x-foot'); await p.evaluate(y=>scrollTo(0,y),shop); await real(5000);
  await start(); await W(1.0); const secs=[await top('#x-ground'),await top('#x-holiday'),await top('#x-ten'),foot]; let y0=shop;
  for(const y1 of secs){ await scroll(y0,y1,1.6); await W(1.5); y0=y1; } }
if(name==='yeni_yilbasi'){ await go('#/'); const h=await top('#x-holiday'); await p.evaluate(y=>scrollTo(0,y),h-200); await real(6000);
  await start(); await scroll(h-200,h,2.5); await W(5.0); }
if(name==='yeni_menu'){ await go('#/'); 
  await start(); await W(0.8); const bx=await p.evaluate(()=>{const r=document.querySelector('.x-nav--drop').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]});
  await p.mouse.move(bx[0]+200,bx[1]+300); for(let i=1;i<=24;i++){ await p.mouse.move(bx[0]+200*(1-i/24),bx[1]+300*(1-i/24)); await W(1/30);} await W(1.2);
  if(!(await p.evaluate(()=>!!document.querySelector('.x-mega') && getComputedStyle(document.querySelector('.x-mega')).visibility!=='hidden'))) await click('.x-nav--drop'); await W(4.0); }
if(name==='yeni_mobil'){ await go('#/',16000); const shop=await top('#x-shop'), foot=await top('#x-foot');
  await start(); await W(1.0); await scroll(0,shop,12,false); await W(1.0); const secs=[await top('#x-ground'),await top('#x-holiday'),await top('#x-ten'),foot+400]; let y0=shop;
  for(const y1 of secs){ await scroll(y0,y1,2.0); await W(1.4); y0=y1; } }
if(name==='eski_site'){ await p.goto('https://turkishcoffelady.netlify.app/',{waitUntil:'domcontentloaded'}); await real(16000);
  const H=await p.evaluate(()=>document.documentElement.scrollHeight-innerHeight);
  await start(); await W(1.5); await scroll(0,H*0.5,14,false); await W(1.0); await scroll(H*0.5,H,9,false); await W(1.5); }
rec=false; await cdp.send('Page.stopScreencast').catch(()=>{}); await real(500); await b.close();
if(!frames.length){console.log(name,'KARE YOK');return;}
let lst=''; for(let i=0;i<frames.length;i++){ const d=i<frames.length-1?(frames[i+1]-frames[i])/K:1/30; lst+=`file '${fd}/${String(i).padStart(5,'0')}.jpg'\nduration ${d.toFixed(5)}\n`; }
lst+=`file '${fd}/${String(frames.length-1).padStart(5,'0')}.jpg'\n`; fs.writeFileSync(fd+'/list.txt',lst);
execSync(`ffmpeg -v error -y -f concat -safe 0 -i ${fd}/list.txt -vf "fps=30,scale=${MOB?'860:1864':'1600:720'}" -c:v libx264 -crf 17 -pix_fmt yuv420p ${dir}/${name}.mp4`);
const dur=(frames[frames.length-1]-frames[0])/K; fs.rmSync(fd,{recursive:true,force:true});
console.log(name,'kare',frames.length,'süre',dur.toFixed(1),'efektif fps',(frames.length/dur).toFixed(1));})();

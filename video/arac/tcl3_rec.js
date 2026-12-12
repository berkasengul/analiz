const {chromium}=require('playwright');const fs=require('fs');
const NEW='https://turkishcoffeladyy.netlify.app/', OLD1='https://turkishcoffelady.netlify.app/';
const VW=1920,VH=870;
const scroll=(p,from,to,ms)=>p.evaluate(([a,b,ms])=>new Promise(r=>{const t0=performance.now();scrollTo(0,a);
  const f=()=>{const k=Math.min(1,(performance.now()-t0)/ms);const e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;scrollTo(0,a+(b-a)*e);k<1?requestAnimationFrame(f):r();};requestAnimationFrame(f);}),[from,to,ms]);
const drag=async(p,x,y,dx,steps)=>{await p.mouse.move(x,y);await p.mouse.down();for(let i=1;i<=steps;i++){await p.mouse.move(x+dx*i/steps,y+Math.sin(i/steps*3)*8);await p.waitForTimeout(30);}await p.mouse.up();};
const JOBS={
 r_hero:{url:NEW,act:async p=>{await p.mouse.move(900,500);await p.waitForTimeout(11000);}},
 r_steps:{url:NEW,act:async p=>{await scroll(p,0,6300,16000);await p.waitForTimeout(800);}},
 r_cans:{url:NEW+'#/magaza/buzlu',act:async p=>{await p.waitForTimeout(1500);await scroll(p,0,1900,15000);}},
 r_story:{url:NEW+'#/hikaye',act:async p=>{await p.waitForTimeout(1500);await scroll(p,0,1300,13500);}},
 r_story2:{url:NEW+'#/hikaye',pre:1300,act:async p=>{await scroll(p,1300,4400,16000);}},
 r_shop:{url:NEW+'#/magaza',act:async p=>{await p.waitForTimeout(1200);await scroll(p,0,3700,14000);}},
 r_pbold:{url:NEW+'#/p/bold-istanbul',act:async p=>{await p.waitForTimeout(1200);await drag(p,1350,470,-420,40);await p.waitForTimeout(800);await drag(p,1000,470,380,40);await p.waitForTimeout(600);await scroll(p,0,2700,7500);await p.waitForTimeout(800);}},
 r_bag:{url:NEW+'#/p/bold-istanbul',act:async p=>{await p.waitForTimeout(1200);await p.locator('button:has-text("ADD TO BAG")').first().click();await p.waitForTimeout(5200);}},
 r_can:{url:NEW+'#/urun',act:async p=>{await p.waitForTimeout(1000);await drag(p,1300,450,-500,55);await p.waitForTimeout(700);await drag(p,900,450,520,55);await p.waitForTimeout(700);await p.mouse.move(1300,450);await p.mouse.wheel(0,0);await scroll(p,0,950,6000);await p.waitForTimeout(1000);}},
 r_bundle:{url:NEW+'#/p/brew-your-dream',act:async p=>{await p.waitForTimeout(1500);await scroll(p,0,1700,9000);}},
 r_gift:{url:NEW+'#/yilbasi',act:async p=>{await p.waitForTimeout(800);await scroll(p,0,1500,5000);}},
 r_bazaar:{url:NEW+'#/carsi',act:async p=>{await p.waitForTimeout(800);await scroll(p,0,1500,5000);}},
 r_hasan:{url:NEW+'#/hasan-kale',act:async p=>{await p.waitForTimeout(1200);await scroll(p,0,2300,9500);}},
 r_film:{url:NEW+'#/film',act:async p=>{await p.waitForTimeout(1200);await scroll(p,0,1200,5500);}},
 r_tr:{url:NEW+'#/magaza',act:async p=>{await p.waitForTimeout(1000);await p.locator('button:has-text("TR")').first().click();await p.waitForTimeout(3000);}},
 r_legal:{url:NEW+'#/yasal/kvkk',act:async p=>{await p.waitForTimeout(1200);await scroll(p,0,2500,11500);}},
 f_home:{url:OLD1,wait:2500,done:'.loader.is-done',act:async p=>{await p.waitForTimeout(1200);await scroll(p,0,2900,16500);}},
 f_finder:{url:OLD1+'#finder',wait:2500,done:'.loader.is-done',act:async p=>{await p.evaluate(()=>document.getElementById('finder').scrollIntoView());await p.waitForTimeout(1500);
   for(let i=0;i<3;i++){const opts=p.locator('#finder button');const n=await opts.count();if(!n)break;await opts.nth(Math.min(i,n-1)).click().catch(()=>{});await p.waitForTimeout(2600);}await p.waitForTimeout(2000);}},
 f_story:{url:OLD1+'#story',wait:2500,done:'.loader.is-done',act:async p=>{await p.evaluate(()=>document.getElementById('story').scrollIntoView());await p.waitForTimeout(500);await scroll(p,7834,8600,4500);}},
};
(async()=>{const want=process.argv.slice(2);const meta=fs.existsSync('meta.json')?JSON.parse(fs.readFileSync('meta.json')):{};
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
for(const [k,j] of Object.entries(JOBS)){ if(want.length&&!want.includes(k))continue;
 const ctx=await b.newContext({viewport:{width:VW,height:VH},recordVideo:{dir:'v/tmp',size:{width:VW,height:VH}}});const T0=Date.now();
 const p=await ctx.newPage();await p.goto(j.url,{waitUntil:'load',timeout:90000});if(j.done)await p.waitForSelector(j.done,{state:'attached',timeout:150000});await p.waitForTimeout(j.wait||6000);
 try{await p.locator('button:has-text("OK")').last().click({timeout:2000});}catch(e){}
 if(j.pre)await p.evaluate(y=>scrollTo(0,y),j.pre);
 await p.mouse.move(1700,820);await p.waitForTimeout(1200);
 const t0=(Date.now()-T0)/1000;await j.act(p);const t1=(Date.now()-T0)/1000;
 const vp=await p.video().path();await ctx.close();fs.renameSync(vp,`v/${k}.webm`);meta[k]={t0,t1};console.log(k,t0.toFixed(1),(t1-t0).toFixed(1));
 fs.writeFileSync('meta.json',JSON.stringify(meta,null,1));}
await b.close();})();

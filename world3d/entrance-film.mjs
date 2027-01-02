// Silent fallback film from the actual SOUL geometry/camera, never a painted flashlight overlay.
import {createRequire} from 'node:module';
import fs from 'node:fs'; import path from 'node:path'; import {spawnSync} from 'node:child_process';
import {serve,stage} from './test/server.mjs';
const {chromium}=createRequire(process.env.PLAYWRIGHT_FROM??'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/')('playwright');
const pub=path.resolve(import.meta.dirname,'../source/public'),out=pub+'/assets/wereld/beeld';
const s=await serve(pub,0,{'/_kijk':stage});
const fps=10, length=9.2, count=Math.round(fps*length)+1;
await Promise.all([[720,480,'liggend',false],[420,744,'staand',true]].map(async ([w,h,kind,low])=>{
 const frames=path.resolve(import.meta.dirname,'../film-frames-'+kind);fs.mkdirSync(frames,{recursive:true});
 const b=await chromium.launch({executablePath:process.env.CHROMIUM??'/usr/bin/chromium', args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:w,height:h}});await p.goto(s.url+'/_kijk');await p.evaluate(([w,h,low])=>open3d(w,h,low,false),[w,h,low]);
 for(let i=0;i<count;i++){const data=await p.evaluate(t=>shot('in='+t,'image/jpeg',.9),i/fps);fs.writeFileSync(path.join(frames,String(i).padStart(3,'0')+'.jpg'),Buffer.from(data.split(',')[1],'base64')); if(i%20===0) console.log(kind,i,count);}
 await b.close(); const result=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate',String(fps),'-i',frames+'/%03d.jpg','-vf','fps=20,format=yuv420p','-an','-c:v','libx264','-preset','medium','-crf','25','-movflags','+faststart',out+'/intro-'+kind+'.mp4'],{stdio:'inherit'});if(result.status!==0)throw new Error('Film encode failed');
 const webm=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-i',out+'/intro-'+kind+'.mp4','-an','-c:v','libvpx-vp9','-b:v','0','-crf','34','-deadline','good','-cpu-used','4',out+'/intro-'+kind+'.webm'],{stdio:'inherit'});if(webm.status!==0)throw new Error('WebM encode failed');
}));s.close();

// Extend the real torch film with the original map and genuine SOUL terrain emergence.
// First generate the 9.3 s torch clips using entrance-film.mjs. No mock/flat morph.
import {createRequire} from 'node:module';
import fs from 'node:fs'; import path from 'node:path'; import {spawnSync} from 'node:child_process';
import {serve,stage} from './test/server.mjs';
const {chromium}=createRequire(process.env.PLAYWRIGHT_FROM??'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/')('playwright');
const pub=path.resolve(import.meta.dirname,'../source/public'),out=pub+'/assets/wereld/beeld';
const s=await serve(pub,0,{'/_kijk':stage});const fps=10, hold=1.35, duration=7.2, count=Math.round((hold+duration)*fps)+1;
const call=(exe,args)=>{const x=spawnSync(exe,args,{stdio:'inherit'});if(x.status!==0)throw Error(exe+' failed');};
try {
 for(const [w,h,kind,low] of [[720,480,'liggend',false],[420,744,'staand',true]]){
  const base=out+'/intro-'+kind, sec=+spawnSync('ffprobe',['-v','error','-show_entries','format=duration','-of','csv=p=0',base+'.mp4'],{encoding:'utf8'}).stdout;
  if(!(sec>9&&sec<10))throw Error('Start from the 9.3s torch clip, not an already extended film');
  const frames=path.resolve(import.meta.dirname,'../film-map-'+kind);fs.mkdirSync(frames,{recursive:true});
  const b=await chromium.launch({executablePath:process.env.CHROMIUM??'/usr/bin/chromium',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  try {const p=await b.newPage({viewport:{width:w,height:h}});await p.goto(s.url+'/_kijk');await p.evaluate(([w,h,low])=>open3d(w,h,low,true),[w,h,low]);await p.evaluate(()=>{window.noFlies=true});
   for(let i=0;i<count;i++){
    const k=Math.max(0,Math.min(1,(i/fps-hold)/duration));const img=await p.evaluate(k=>shot('kaart='+k,'image/jpeg',.91),k);
    fs.writeFileSync(path.join(frames,String(i).padStart(3,'0')+'.jpg'),Buffer.from(img.split(',')[1],'base64')); if(i%20===0)console.log(kind,'map',i,count);
   }
  }finally{await b.close();}
  // Quick dark transition from the camp towards the map; the map itself is the exact source registration.
  const mp4=base+'.extended.mp4',webm=base+'.extended.webm';
  call('ffmpeg',['-hide_banner','-loglevel','error','-y','-i',base+'.mp4','-framerate',String(fps),'-i',frames+'/%03d.jpg','-filter_complex','[0:v]fps=20,setpts=PTS-STARTPTS,setsar=1,fade=t=out:st=9.0:d=0.3[a];[1:v]fps=20,setpts=PTS-STARTPTS,setsar=1,fade=t=in:st=0:d=0.3[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]','-map','[v]','-an','-c:v','libx264','-preset','medium','-crf','25','-movflags','+faststart',mp4]);
  call('ffmpeg',['-hide_banner','-loglevel','error','-y','-i',mp4,'-an','-c:v','libvpx-vp9','-b:v','0','-crf','34','-deadline','good','-cpu-used','4',webm]);
  fs.renameSync(mp4,base+'.mp4');fs.renameSync(webm,base+'.webm');console.log(kind,'extended',fs.statSync(base+'.mp4').size,fs.statSync(base+'.webm').size);
  // A separate sequential map clip avoids seeking into the torch film on
  // Safari/WebKit and fetches only the wanted segment. Same source frames.
  const kaart=out+'/kaart-'+kind;
  call('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate',String(fps),'-i',frames+'/%03d.jpg','-vf','fps=20,setpts=PTS-STARTPTS,setsar=1,fade=t=in:st=0:d=0.3,format=yuv420p','-an','-c:v','libx264','-preset','medium','-crf','25','-movflags','+faststart',kaart+'.mp4']);
  call('ffmpeg',['-hide_banner','-loglevel','error','-y','-i',kaart+'.mp4','-an','-c:v','libvpx-vp9','-b:v','0','-crf','34','-deadline','good','-cpu-used','4',kaart+'.webm']);
 }
}finally{s.close();}

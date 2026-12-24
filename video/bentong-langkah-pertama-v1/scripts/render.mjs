// Render bingkai demi bingkai (Chromium + FFmpeg).
//   node scripts/render.mjs stills 0.5,12,40      -> PNG pratonton dalam output/.../pratonton/
//   node scripts/render.mjs video [bil_pekerja]   -> MP4 penuh 180s (perlu audio/vo_master.wav)
import {createRequire} from 'module';import {spawn,execFileSync} from 'child_process';import fs from 'fs';import path from 'path';import {fileURLToPath,pathToFileURL} from 'url';
const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const ROOT=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const OUT=path.join(ROOT,'..','..','output','bentong-langkah-pertama-v1');fs.mkdirSync(OUT,{recursive:true});
const FPS=30,FRAMES=5400,mode=process.argv[2]||'video';
const browser=await chromium.launch({args:['--allow-file-access-from-files','--font-render-hinting=none']});
async function open(){const p=await browser.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(pathToFileURL(path.join(ROOT,'src','index.html')).href);await p.evaluate(()=>window.ready);if(errs.length)throw new Error(errs.join('\n'));return p;}
if(mode==='stills'){const dir=path.join(OUT,'pratonton');fs.mkdirSync(dir,{recursive:true});const p=await open();
 for(const s of process.argv[3].split(',')){await p.evaluate(t=>seek(t),+s);await p.screenshot({path:path.join(dir,`t${(+s).toFixed(2).padStart(6,'0')}.png`)});}
}else{const n=+(process.argv[3]||4),parts=[];const t0=Date.now();
 await Promise.all([...Array(n)].map(async(_,w)=>{const from=Math.floor(FRAMES*w/n),to=Math.floor(FRAMES*(w+1)/n);const f=path.join(OUT,`part${w}.mp4`);parts[w]=f;
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f],{stdio:['pipe','inherit','inherit']});
  const p=await open();for(let i=from;i<to;i++){await p.evaluate(t=>seek(t),i/FPS);const buf=await p.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
   if((i-from)%300===0)console.log(`pekerja ${w}: ${i-from}/${to-from}`);}
  ff.stdin.end();await new Promise((ok,no)=>ff.on('close',c=>c?no(new Error('ffmpeg '+c)):ok()));}));
 const list=path.join(OUT,'parts.txt');fs.writeFileSync(list,parts.map(f=>`file '${f}'`).join('\n'));
 const final=path.join(OUT,'terapi-tok-wan-bentong-langkah-pertama.mp4');
 execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i',list,'-i',path.join(ROOT,'audio','vo_master.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-t','180','-movflags','+faststart',final]);
 parts.forEach(f=>fs.unlinkSync(f));fs.unlinkSync(list);console.log('SIAP',final,((Date.now()-t0)/1000).toFixed(0)+'s');}
await browser.close();

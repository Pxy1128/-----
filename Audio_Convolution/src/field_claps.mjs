// Node 20+, FFmpeg on PATH or set FFMPEG. Execute from any directory.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const root=fileURLToPath(new URL('../',import.meta.url));
const out=path.join(root,'results/field_claps'), raw=path.join(root,'实践');
const cache=fs.mkdtempSync(path.join(os.tmpdir(),'field-claps-'));
const db=x=>20*Math.log10(Math.max(x,1e-10));
const max=a=>a.reduce((p,q)=>Math.max(p,q),-Infinity);
const med=a=>{let v=Array.from(a).sort((a,b)=>a-b);return (v[(v.length-1)>>1]+v[v.length>>1])/2};
const rms=a=>Math.sqrt(a.reduce((v,x)=>v+x*x,0)/a.length);
const energy=(a,w)=>Array.from({length:Math.floor(a.length/w)},(_,i)=>rms(a.subarray(i*w,(i+1)*w)));
const fmt=(n,k=2)=>+n.toFixed(k);
function read(file){
 const dest=path.join(cache,path.basename(file)+'.wav');
 execFileSync(process.env.FFMPEG||'ffmpeg',['-v','error','-y','-i',file,'-map','0:a:0','-c:a','pcm_f32le',dest]);
 const b=fs.readFileSync(dest); let rate,channels;
 for(let p=12;p+8<=b.length;){
  const id=b.toString('ascii',p,p+4),len=b.readUInt32LE(p+4);p+=8;
  if(id==='fmt '){channels=b.readUInt16LE(p+2);rate=b.readUInt32LE(p+4)}
  if(id==='data'){const n=len/(4*channels);return {rate,channels,x:Array.from({length:channels},(_,c)=>Float32Array.from({length:n},(_,i)=>b.readFloatLE(p+4*(i*channels+c))))}}
  p+=len+(len%2);
 }
 throw Error('Missing PCM');
}
function strongest(e,sep,k){
 let order=e.map((_,i)=>i).sort((i,j)=>e[j]-e[i]), picked=[];
 for(let i of order){if(picked.every(j=>Math.abs(j-i)>=sep))picked.push(i);if(picked.length===k)break}
 return picked;
}
function explore(){
 for(const file of fs.readdirSync(raw).filter(f=>f.endsWith('拍手.m4a'))){
  const {x,rate}=read(path.join(raw,file)),e=energy(x[0],rate/1000);
  const pulses=strongest(e,1000,3).sort((a,b)=>a-b);
  console.log(file,pulses,'floor',fmt(db(med(e.slice(100,500)))),fmt(db(med(e.slice(-500,-100)))));
  for(let p of pulses){let peaks=strongest(e.slice(p,p+350),10,10);
   console.log(peaks.map(i=>i+'@'+fmt(db(e[p+i]/e[p]),0)).join(' '));}
 }
}
if(process.argv.includes('--explore'))explore();

const ranges={
 '室外单面墙':[[60,82],[140,177],[196,226]],
 '地下车库':[[10,23],[75,93]],'地下车库电梯间':[[8,20],[68,87],[145,165]],
 '综合体南楼梯':[[29,44],[74,94],[100,124]],'走廊综合体':[[11,24],[32,46],[46,60]],
 '阶梯教室406':[[44,62],[62,78],[110,133]]
};
function peak(a,i=0,j=a.length){let k=i;for(let h=i+1;h<Math.min(j,a.length);h++)if(a[h]>a[k])k=h;return k}
function smooth(e,w){return e.map((_,i)=>rms(e.slice(Math.max(0,i-w),i+w+1)))}
function correlation(a,b){const ma=a.reduce((x,y)=>x+y)/a.length,mb=b.reduce((x,y)=>x+y)/b.length;
 let s=0,u=0,v=0;for(let i=0;i<a.length;i++){let x=a[i]-ma,y=b[i]-mb;s+=x*y;u+=x*x;v+=y*y}return s/Math.sqrt(u*v)}
function writeClip(file,x,lo,hi,rate){
 // Native stereo float32, interleaved, unity gain. FFmpeg emits a standard PCM WAV header.
 const buf=Buffer.alloc((hi-lo)*x.length*4);
 for(let i=lo,k=0;i<hi;i++)for(const a of x){buf.writeFloatLE(a[i],k);k+=4}
 execFileSync(process.env.FFMPEG||'ffmpeg',['-v','error','-y','-f','f32le','-ar',String(rate),'-ac',String(x.length),'-i','pipe:0','-c:a','pcm_f32le',file],{input:buf});
}
function scene(file){
 const name=file.replace('拍手.m4a',''),src=path.join(raw,file),{x,rate,channels}=read(src);
 const ms=rate/1000,n=x[0].length,dur=n/rate,dir=path.join(out,name);fs.mkdirSync(dir,{recursive:true});
 const env=x.map(a=>energy(a,ms)),qc=x.map((a,c)=>{
  const floor=(start,end)=>fmt(db(med(energy(a.subarray(start,end),10*ms))));
  const p=a.reduce((m,v)=>Math.max(m,Math.abs(v)),0);
  return {peak_dbfs:fmt(db(p)),over_fs:a.reduce((k,v)=>k+(Math.abs(v)>=1),0),near_fs:a.reduce((k,v)=>k+(Math.abs(v)>=0.999),0),
   pre_dbfs:floor(100*ms,600*ms),post_dbfs:floor(n-600*ms,n-100*ms)};
 });
 const c=qc[1].over_fs<qc[0].over_fs?1:0,e=env[c],a=x[c];
 const bursts=strongest(e,1000,3).sort((a,b)=>a-b);
 const starts=bursts.map(p=>{
  let i=p;const threshold=Math.max(med(e.slice(p-180,p-30))*4,e[p]*0.035);
  while(i>p-20 && (e[i-1]>threshold||e[i-2]>threshold))i--;return i;
 });
 const curves=[],clips=starts.map((s,k)=>{
  const p=bursts[k],end=k<2?starts[k+1]-100:Math.floor(n/ms);
  const pre=e.slice(s-200,s-30),floor=med(pre),ep=e.slice(s,end);
  // First sustained 120 ms below floor+6 dB, using 20 ms blocks.
  const t20=energy(a.subarray(s*ms,end*ms),20*ms);
  let quiet=t20.findIndex((_,j)=>j>=2&&j+6<=t20.length&&t20.slice(j,j+6).every(v=>v<2*floor));
  const tail=quiet<0?null:20*quiet,clipStart=s-30;
  // Retain the whole inter-clap interval after onset, including return to ambient.
  const clippath='clap'+(k+1)+'.wav';writeClip(path.join(dir,clippath),x,clipStart*ms,end*ms,rate);
  const curve=Array.from({length:70},(_,j)=>db(rms(ep.slice(10*j,10*j+10))/e[p]));curves.push(curve);
  const reflections=ranges[name].map(([lo,hi])=>{
   const i=peak(e,p+lo,p+hi+1),ratio=e[i]/e[p];
   const variation=[];
   for(const ch of env)for(const w of [0,1,2]){
    const area=ch.slice(p-12,p+hi+10),v=smooth(area,w),d=peak(v,6,19),r=peak(v,12+lo,13+hi);
    variation.push({delay:r-d,ratio:v[r]/v[d]});
   }
   const lower=(a)=>Math.min(...a),upper=(a)=>Math.max(...a);
   const span=(key)=>[lower(variation.map(v=>v[key])),upper(variation.map(v=>v[key]))].map(v=>fmt(v,3));
   return {window_ms:[lo,hi],delay_ms:i-p,a_rms:fmt(ratio,3),above_floor_db:fmt(db(e[i]/floor)),delay_span_ms:span('delay'),a_span:span('ratio')};
  });
  return {id:k+1,wav:name+'/'+clippath,start_s:clipStart/1000,end_s:end/1000,onset_s:s/1000,direct_peak_s:p/1000,pre_dbfs:fmt(db(floor)),direct_rms_dbfs:fmt(db(e[p])),headroom_to_floor_db:fmt(db(e[p]/floor)),visible_range_db:fmt(db(e[p]/floor)-6),quiet_ms:tail,reflections};
 });
 const pairs=[[0,1],[0,2],[1,2]].map(([i,j])=>({ids:[i+1,j+1],envelope_r:fmt(correlation(curves[i],curves[j]),3)}));
 const m={scene:name,source:'实践/'+file,sha256:createHash('sha256').update(fs.readFileSync(src)).digest('hex'),rate,channels,frames:n,duration_s:n/rate,analysis_channel:c?'R':'L',wav_format:'stereo float32 PCM, unity gain',qc,clips,pairs};
 drawScene(m,x[c],env[c],dir);
 return m;
}
<<<<<<< HEAD

=======

>>>>>>> fc6c4ea6f6283b0b2c720f21d634f49d376a9cd1
const colors=['#176c81','#c65320','#6748a5'];
function figure(file,title,width,height,render){
 let body='<rect width="100%" height="100%" fill="white"/>';
 function label(x,y,t,size=14,color='#182c38'){body+='<text x="'+x+'" y="'+y+'" fill="'+color+'" font-family="Arial,Microsoft YaHei,sans-serif" font-size="'+size+'">'+t+'</text>'}
 label(22,32,title,23);
 function panel(px,py,w,h,xmax,ymin,ymax,title,xunit){
  label(px,py-13,title,16);const X=t=>px+t*w/xmax,Y=v=>py+h-(Math.min(ymax,Math.max(ymin,v))-ymin)*h/(ymax-ymin);
  for(let j=0;j<=4;j++){const t=j*xmax/4,v=ymin+(ymax-ymin)*j/4;
   body+='<path d="M'+X(t)+' '+py+'v'+h+' M'+px+' '+Y(v)+'h'+w+'" stroke="#d9e1e5" fill="none"/>';
   label(X(t)-8,py+h+19,String(fmt(t,2)),12);label(px-47,Y(v)+4,String(fmt(v,2)),12)}
  label(px+w-45,py+h+36,xunit,12);
  function line(points,color,sw=1.3){body+='<path fill="none" stroke="'+color+'" stroke-width="'+sw+'" d="'+points.map(([t,v],i)=>(i?'L':'M')+X(t).toFixed(1)+' '+Y(v).toFixed(1)).join('')+'"/>'}
  function wave(a,rate,offset=0){
   const bins=Math.ceil(w*1.5),points=[];
   for(let j=0;j<bins;j++){let lo=Math.floor(j*a.length/bins),hi=Math.floor((j+1)*a.length/bins);if(hi<=lo)continue;
    let min=a[lo],max=min;for(let k=lo+1;k<hi;k++){min=Math.min(min,a[k]);max=Math.max(max,a[k])}
    points.push([offset+lo/rate,min],[offset+lo/rate,max])}line(points,colors[0],0.85)}
  return {line,wave,mark(t,txt){line([[t,ymin],[t,ymax]],'#c65320',0.9);label(X(t)+3,py+15,txt,12,'#a43b14')}};
 }
 render(panel,label);
 fs.writeFileSync(file,'<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="'+height+'" viewBox="0 0 '+width+' '+height+'">'+body+'</svg>');
}
function drawScene(m,a,e,dir){
 const {rate,clips,scene}=m,ms=rate/1000,peak=a.reduce((p,v)=>Math.max(p,Math.abs(v)),0);
 figure(path.join(dir,'overview.svg'),scene+' · 全段波形与短时能量 ('+m.analysis_channel+')',1240,630,(panel)=>{
  const w=panel(70,85,1110,170,m.duration_s,-peak,peak,'PCM amplitude / FS','s');w.wave(a,rate);
  const en=panel(70,365,1110,185,m.duration_s,-90,0,'10 ms RMS / dBFS','s');
  en.line(energy(a,10*ms).map((v,i)=>[(i+.5)/100,db(v)]),colors[0]);
  for(const c of clips){for(const p of [w,en])p.mark(c.onset_s,'#'+c.id)}
 });
 figure(path.join(dir,'responses.svg'),scene+' · 独立拍手与可辨衰减',1540,940,(panel)=>{
  for(const [j,c] of clips.entries()){
   const top=90+j*285,s=Math.round(c.start_s*rate),end=Math.round(c.end_s*rate),dur=c.end_s-c.start_s,t=c.onset_s-c.start_s;
   let p=panel(65,top,650,180,dur,-peak,peak,'#'+c.id+'   PCM amplitude / FS','s');p.wave(a.subarray(s,end),rate);
   p=panel(805,top,650,180,dur,-90,0,'5 ms RMS / dBFS    |    orange: ambient + 6 dB','s');
   p.line(energy(a.subarray(s,end),5*ms).map((v,i)=>[(i+.5)*.005,db(v)]),colors[0]);
   p.line([[0,c.pre_dbfs+6],[dur,c.pre_dbfs+6]],colors[1]);if(c.quiet_ms!==null)p.mark(t+c.quiet_ms/1000,'quiet');
  }
 });
 figure(path.join(dir,'aligned.svg'),scene+' · 三次按拍手起点对齐',1240,675,(panel,label)=>{
  let p=panel(68,90,1100,185,250,-52,5,'1 ms RMS / dB relative to direct peak','ms');
  clips.forEach((c,j)=>{let s=Math.round(c.onset_s*1000);p.line(e.slice(s,s+251).map((v,i)=>[i,db(v)-c.direct_rms_dbfs]),colors[j])});
  const T=Math.floor(Math.min(...clips.map(c=>c.end_s-c.onset_s))*1000/10)*10;
  p=panel(68,395,1100,190,T,-85,5,'10 ms RMS / dB relative to direct peak','ms');
  clips.forEach((c,j)=>{let s=Math.round(c.onset_s*rate);p.line(energy(a.subarray(s,s+T*ms),10*ms).map((v,i)=>[(i+.5)*10,db(v)-c.direct_rms_dbfs]),colors[j]);label(75+90*j,645,'#'+c.id,16,colors[j])});
 });
 if(scene==='室外单面墙')figure(path.join(dir,'model.svg'),'室外单面墙 · 录音与双冲激近似',1500,950,(panel)=>{
  clips.forEach((c,j)=>{const r=c.reflections[1],s=Math.round(c.direct_peak_s*rate)-5*ms,y=90+j*285;
   const p=panel(70,y,620,170,250,-peak,peak,'#'+c.id+'   measured PCM / FS (direct peak at 5 ms)','ms');p.wave(a.subarray(s,s+250*ms),ms);
   const q=panel(810,y,610,170,250,0,1,'ideal impulse weights (direct peak at 5 ms)','ms');
   for(const [t,v] of [[5,1],[5+r.delay_ms,r.a_rms]])q.line([[t,0],[t,v]],colors[1],3);
  });
 });
}
if(!process.argv.includes('--explore')){
 const scenes=fs.readdirSync(raw).filter(f=>f.endsWith('拍手.m4a')).map(scene);
 fs.writeFileSync(path.join(out,'measurements.json'),JSON.stringify(scenes,null,2));
 const rows=['scene,id,onset_s,clip_start_s,clip_end_s,direct_rms_dbfs,ambient_dbfs,visible_range_db,quiet_ms'];
 for(const m of scenes)for(const c of m.clips)rows.push([m.scene,c.id,c.onset_s,c.start_s,c.end_s,c.direct_rms_dbfs,c.pre_dbfs,c.visible_range_db,c.quiet_ms].join(','));
 fs.writeFileSync(path.join(out,'claps.csv'),'\ufeff'+rows.join('\n')+'\n');
 const choices={
  '室外单面墙':[1,'主回声与约71毫秒峰分离，主峰幅度比三次最高'],
  '地下车库':[3,'尾部连续，与另两次包络相关均高于0.93'],
  '地下车库电梯间':[2,'直达峰清楚，局部可辨范围最大'],
  '综合体南楼梯':[3,'长尾清楚，第2次较弱，第1次有明显能量回升'],
  '走廊综合体':[3,'短尾清楚，与第1次包络更接近'],
  '阶梯教室406':[1,'早期能量团明显，直达峰比第3次强']
 };
 const manifest=['source,wav,start_s,end_s,rate_hz,wav_channels,analysis_channel,gain,recommended,quality'];
 for(const m of scenes)for(const c of m.clips){
  const [id,reason]=choices[m.scene],selected=id===c.id;
  manifest.push([m.source,c.wav,c.start_s,c.end_s,m.rate,'L+R',m.analysis_channel,1,selected,selected?reason:'保留用于重复性对照，详见场景报告'].join(','));
 }
 fs.writeFileSync(path.join(out,'clips_manifest.csv'),'\ufeff'+manifest.join('\n')+'\n');
}
fs.rmSync(cache,{recursive:true});
<<<<<<< HEAD

=======

>>>>>>> fc6c4ea6f6283b0b2c720f21d634f49d376a9cd1

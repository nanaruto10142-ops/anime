import {prepareLayer,framePath} from './timing.mjs';
import { animate } from 'animejs';
import { createCanvas, loadImage } from '@napi-rs/canvas';
import { createNoise2D } from 'simplex-noise';
import ffmpeg from '@ffmpeg-installer/ffmpeg';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { readFileSync, readdirSync } from 'node:fs';

const {shots,fps,audio}=JSON.parse(readFileSync('reel.json','utf8'));
const preview=process.argv.includes('--preview'), W=preview?540:1080,H=W*16/9;
const canvas=createCanvas(W,H), ctx=canvas.getContext('2d');
let seed=87;
const rand=()=> (seed=seed*16807%2147483647)/2147483647;
const noise=createNoise2D(rand), tau=Math.PI*2;
const rect=(x,y,w,h,c)=>{ctx.fillStyle=c;ctx.fillRect(x,y,w,h)};
function oval(x,y,w,h,c,r=0){
 ctx.fillStyle=c;ctx.beginPath();ctx.ellipse(x,y,w,h,r,0,tau);ctx.fill()
}
function shape(c,points){
 ctx.fillStyle=c;ctx.beginPath();for(const p of points)ctx.lineTo(...p);ctx.closePath();ctx.fill()
}
const petals=Array.from({length:105},()=>[rand(),rand(),rand()]);
function scene(t){
 const sky=ctx.createLinearGradient(0,0,0,1550);
 ['#160f2d','#982039','#ff5734','#ffcd7e'].forEach((c,i)=>sky.addColorStop(i/3,c));
 rect(-300,-500,1700,3000,sky);
 const glow=ctx.createRadialGradient(540,560,220,540,560,600);
 glow.addColorStop(0,'#ff9426');glow.addColorStop(1,'#ff7f0000');
 rect(-80,-80,1240,1240,glow);
 oval(540,560,264,264,'#fff1b5');
 const eye=Math.max(0,Math.min(1,(t-1.68)*6,(2.6-t)*7),Math.min(1,(t-3)*3));
 oval(540,560,247,247,'#241126');
 if(eye>0){
   const edge=Array.from({length:81},(_,i)=>[320+i*5.5,Math.sin(i*Math.PI/80)*105*eye]);
   shape('#ffba59',[...edge.map(([x,y])=>[x,560-y]),...edge.reverse().map(([x,y])=>[x,560+y])]);
   oval(540,560,94*eye,102*eye,'#db3828');
   oval(540,560,28*eye,103*eye,'#160e21');
   oval(568,509,13*eye,13*eye,'#fff2aa');
 }
 for(let i=0;i<35;i++){
   const x=(i*341+t*25)%1700-340,y=115+((i*347)%870);
   oval(x,y,90+i*4,2+i%7,'#5c183446',-.06);
 }
 for(let k=0;k<5;k++){
   let pts=[[-100,2000]];
   for(let x=-100;x<=1200;x+=7)pts.push([x,935+k*132+noise(x/370,k)*118+noise(x/54,k)*21+noise(x/8,k)*10]);
   shape(['#ba3935','#85213a','#541632','#2c132b','#110e20'][k],[...pts,[1200,2000]])
 }
 const ink='#140e20';
 for(let j=0;j<4;j++){
   const y=895+j*123,w=124+j*29,x=733;
   rect(x-w*.49,y,w*.98,152,ink);
   for(let a=-3;a<=3;a++)rect(x+a*14-4,y+45,7,22,'#ff9147');
   for(let sign of [-1,1])shape(ink,[[x,y-81],[x+w*.76*sign,y-10],[x+w*sign,y-23],[x+w*.87*sign,y+9],[x,y+32]]);
 }
 rect(729,720,8,140,ink);
 for(let i=0;i<8;i++)oval(733,756+i*8,6+i*1.4,3,ink);
 for(let i=0;i<44;i++){
   let x=i*27,h=160+noise(i,1)*145,y=1570+noise(i/14,3)*120;
   for(let k=0;k<6;k++)shape('#100f1f',[[x,y-h+k*h*.15],[x-14-k*7,y-h+k*h*.15+100],[x+14+k*7,y-h+k*h*.15+100]]);
 }
 rect(-100,1620,1280,500,'#100f1f');
}
function fx(t){
 for(const [a,b,d] of petals){
   const x=(a*1400+t*(100+190*d))%1400-160,y=(b*2200+t*(85+d*90))%2200-140;
   oval(x,y+42*Math.sin(t*3+a*21),3+15*d,1+5*d*Math.abs(Math.cos(t*3+b*9)),d>.6?'#ff694b':'#ffce8a',t*4+a*17)
 }
}
if(!Number.isInteger(fps)||fps<1||fps>60||!shots.length)throw Error('Check fps and shots');
let total=0;
for(const s of shots){
 s.frames=Math.round(s.seconds*fps);
 if(!(s.frames>0))throw Error('Invalid shot length');
 total+=s.frames;
 for(const l of s.layers){
   if(l.mouthCues){
     prepareLayer(l,JSON.parse(readFileSync(l.mouthCues,'utf8')));
     continue;
   }
   l.files=l.folder?readdirSync(l.folder).filter(f=>/\.png$/i.test(f)).sort().map(f=>l.folder+'/'+f):[l.file];
   if(!l.files.length)throw Error('Empty animation folder');
 }
}
const output=preview?'preview.mp4':'reel.mp4';
const proc=spawn(process.env.FFMPEG_PATH||ffmpeg.path,['-n','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-r',String(fps),'-i','pipe:0',
 ...(audio?['-i',audio,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k']:[]),
 '-t',String(total/fps),'-c:v','libx264','-threads','4','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',output],{stdio:['pipe','inherit','inherit']});
const closed=once(proc,'close');
proc.stdin.on('error',e=>{console.error('Check encoder, audio and output name.',e.message);process.exitCode=1});
let frame=0;
for(const s of shots){
 const p={n:0}, anim=animate(p,{n:1,duration:1000,ease:s.ease||'outQuad',autoplay:false});
 for(let i=0;i<s.frames;i++){
   if(proc.stdin.destroyed)throw Error('Encoder stopped. Move any previous output before rendering.');
   const t=frame++/fps;anim.seek(i/Math.max(1,s.frames-1)*1000);
   const z=s.zoom[0]+p.n*(s.zoom[1]-s.zoom[0]);
   ctx.setTransform(W/1080,0,0,W/1080,0,0);rect(0,0,1080,1920,'#110e21');
   ctx.save();ctx.translate(540,960);ctx.scale(z,z);ctx.translate(-540,-(s.focusY??960));
   if(!s.layers.length)scene(t);
   for(const l of s.layers){
     const path=framePath(l,i/fps,t);
     if(path!==l.current){l.img=await loadImage(readFileSync(path));l.current=path}
     const img=l.img,scale=Math.max(1080/img.width,1920/img.height)*(l.scale||1),w=img.width*scale,h=img.height*scale;
     ctx.drawImage(img,540-w/2+(l.x||0)+p.n*(l.dx||0),960-h/2+(l.y||0)+p.n*(l.dy||0),w,h)
   }
   ctx.restore();
   if(s.particles!==false)fx(t);
   if(s.caption){
     ctx.textAlign='center';ctx.font='bold 78px sans-serif';ctx.lineWidth=12;ctx.strokeStyle='#140e20';ctx.fillStyle='#fff6df';
     const y=1450+32*Math.max(0,1-i/fps*9)**2;
     ctx.strokeText(s.caption,515,y,855);ctx.fillText(s.caption,515,y,855);
   }
   if(!proc.stdin.write(canvas.data()))await once(proc.stdin,'drain')
 }
}
proc.stdin.end();if((await closed)[0]!==0)throw Error('Export failed');
console.log(output,total,'frames');

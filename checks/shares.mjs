// fresh out of the box: how often each pack turns up, for each kind of thing and for a book as a whole
import {boot,skin} from './lib.mjs'; import fs from 'node:fs'; const k=await boot(); const s=skin(process.argv[2]),real=process.argv[3]==='real';
const V={wallpaper:'paperN',glass:'glassN',bookmark:'markN',cat:'catN',mouse:'mouseN',treat:'treatN',moth:'mothN'}; const std={},pack={}; let pk='';
for(const x of s.settings){let m; if(m=x.key.match(/^pack_(.+)/))pk=m[1]; if(m=x.key.match(/^theme_(\w+)_(\d+)$/))pack[m[1]+m[2]]=pk; else if((m=x.key.match(/^(\w+)_(\d+)$/))&&V[m[1]])std[m[1]]=Math.max(std[m[1]]||0,+m[2]+1)}
const e=new k.SkinEngine(JSON.stringify(s),1); if(e.error())throw e.error(); e.setVariables(Object.fromEntries(s.settings.map(x=>[x.key,+x.default]))); e.layout(412,915,52,24,0,0,1,false,true,false);
const T=real?JSON.parse(fs.readFileSync(new URL('titles.json',import.meta.url),'utf8')).slice(0,2500):[...Array(2500)].map((_,i)=>['The ','A ','','Mr '][i%4]+'Book '+i); const c={},n=Array(8).fill(0); let other=0;
const see=(by,al,i)=>{e.setText({title:'C',artist:by,album:al}); for(let j=0;j<2;j++){e.setPlayback({track:i+1,artId:i+1,position:1,duration:900,playing:0,queuePosition:1,queueLength:1}); const r=e.frame(.03,false,0,0); if(r)throw r} return Object.entries(V).map(([kd,v])=>{const x=e.value(v); return x<std[kd]?'standard':pack[kd+(x-std[kd])]})};
T.forEach((t,i)=>{let q=0; see('Nobody Special',t,i).forEach((p,j)=>{const kd=Object.keys(V)[j]; (c[kd]??={})[p]=(c[kd][p]||0)+1; if(p==='classics')q++; else if(p!=='standard')other++}); n[q]++});
console.log(real?'real titles':'made-up titles',T.length); for(const kd in c)console.log('  ',kd.padEnd(10),Object.entries(c[kd]).map(([p,x])=>p+' '+(100*x/T.length).toFixed(1)+'%').join('  ')); console.log('   books by how many classic things of 7:',n.map((x,i)=>i+': '+(100*x/T.length).toFixed(1)+'%').join('  '),'| from packs that are off:',other);
let i=9e4; for(const a of ['Brandon Sanderson','Matt Dinniman','Edgar Allan Poe'])console.log('  ',a,see(a,'Some Book',i++).join(', '));

console.log('wrong',other);

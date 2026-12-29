// is the moth moving? position second by second for some minutes, at different steady speeds and moods
import {boot,skin} from './lib.mjs'; const k=await boot(); const J=JSON.stringify(skin(process.argv[2])); const N=+(process.argv[3]||200);
let bad=0; const go=(name,fps,start)=>{const e=new k.SkinEngine(J,1); if(e.error())throw e.error(); e.setVariables({}); e.layout(412,915,52,24,0,0,1,false,true,false); e.setText({title:'Chapter 4',artist:'A',album:'Book'}); let lx=0,ly=0,line='',still=0,run=0,worst=0; for(let s=0;s<N;s++){let mv=0; for(let f=0;f<fps;f++){e.setPlayback({track:1,artId:1,position:start+s+f/fps,duration:1860,playing:1,queuePosition:1,queueLength:9}); const r=e.frame(1/fps,true,0,0); if(r)throw r; const x=e.value('mothX'),y=e.value('mothY'); mv+=Math.abs(x-lx)+Math.abs(y-ly); lx=x;ly=y} const m=mv>1.5; line+=m?'~':'.'; if(!m){still++;run++;worst=Math.max(worst,run)}else run=0} const share=still/N; if(share<.35||share>.6||worst>32)bad++; console.log(name,'\n ',line.replace(/(.{60})/g,'$1\n  '),'\n  still',still,'of',N,'s, longest',worst,'s')};
go('60 a second',60,10); go('30 a second',30,10);

console.log('wrong',bad);

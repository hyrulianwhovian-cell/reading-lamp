// On some Android phones a value that's worked out in a drawing and never used stops the whole screen being drawn. Nothing on a PC shows it.
import fs from 'node:fs'; import path from 'node:path'; const dir=path.join(process.argv[2],'shaders'); let bad=0,n=0;
for(const f of fs.readdirSync(dir)){const t=fs.readFileSync(path.join(dir,f),'utf8').replace(/\/\/.*/g,''); for(const m of t.matchAll(/\b(?:float|half|int|bool)[234]?\s+(\w+)\s*(?==[^=]|;|,)/g)){n++; if((t.match(new RegExp('\\b'+m[1]+'\\b','g'))||[]).length<2){bad++; if(bad<9)console.log('never used:',f,m[1])}}}
console.log(n,'values, wrong',bad);

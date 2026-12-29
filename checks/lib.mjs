import {createRequire} from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import {fileURLToPath} from 'node:url';
// the skins site's own engine, which skin-lint.mjs fetches (see README.md)
const C=fileURLToPath(new URL('engine/caldera-skins-lint/',import.meta.url));
export async function boot(){const init=createRequire(import.meta.url)(path.join(C,'canvaskit.cjs')); return init({locateFile:n=>path.join(C,n),print:()=>{},printErr:()=>{}})}
export function skin(dir){const s=JSON.parse(fs.readFileSync(path.join(dir,'skin.json'),'utf8')); s.shaders={}; for(const n of fs.readdirSync(path.join(dir,'shaders'))) s.shaders[n.replace('.sksl','')]=fs.readFileSync(path.join(dir,'shaders',n),'utf8'); return s}

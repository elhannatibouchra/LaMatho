import {writeFileSync} from 'node:fs';
import {avatarSvg,companionSvg,accessorySvg,shapes,palettes,expressions,accessories,companions} from '../src/characters.mjs';
const root=new URL('../',import.meta.url);const write=(p,s)=>writeFileSync(new URL(p,root),s);
shapes.forEach((s,i)=>write(`assets/avatars/${s}.svg`,avatarSvg({shape:s,color:Object.keys(palettes)[i],accessory_ids:i===0?['cap','backpack']:i===1?['bow']:i===2?['scarf']:i===3?['glasses']:[]})));
for(const c of companions)for(const e of expressions)write(`assets/companions/${c}-${e}.svg`,companionSvg({kind:c,expression:e}));
for(const a of accessories)write(`assets/accessories/${a}.svg`,accessorySvg(a));

// Exports timeline.json and writes cues.js from whatever vo/<id>.wav files exist.
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
const here=new URL('./',import.meta.url);
const window={};new Function('window',readFileSync(new URL('timeline.js',here),'utf8'))(window);
const cues={};
for(const l of window.TL.lines){
  const f=new URL(`vo/${l.id}.wav`,here);
  if(!existsSync(f)){console.log(l.id,'empty slot');continue}
  const b=readFileSync(f);
  if(b.toString('ascii',0,4)!=='RIFF'||b.toString('ascii',8,12)!=='WAVE')throw new Error(l.id+': not a WAV file');
  let p=12,rate=0,size=0;
  while(p+8<=b.length){const id=b.toString('ascii',p,p+4),n=b.readUInt32LE(p+4);
    if(id==='fmt '){if(b.readUInt16LE(p+8)!==1||b.readUInt16LE(p+22)!==16)throw new Error(l.id+': need 16-bit PCM WAV');rate=b.readUInt32LE(p+12)*b.readUInt16LE(p+10)*2}
    if(id==='data'){size=Math.min(n,b.length-p-8);break}
    p+=8+n+(n&1)}
  if(!rate||!size)throw new Error(l.id+': broken WAV');
  cues[l.id]=+(size/rate).toFixed(3);console.log(l.id,cues[l.id]+'s');
}
writeFileSync(new URL('cues.js',here),'window.CUES='+JSON.stringify(cues)+';\n');
writeFileSync(new URL('timeline.json',here),JSON.stringify(window.TL));

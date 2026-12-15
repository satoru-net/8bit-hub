const fs=require('fs'),vm=require('vm');global.window=global;const S='/var/www/sites/8bit-hub.satoru.net/';vm.runInThisContext(fs.readFileSync(S+'jsnes.min.js','utf8'));
const [romf,out]=process.argv.slice(2);const rom=fs.readFileSync(romf);const C=jsnes.Controller;let fb;const n=new jsnes.NES({onFrame:b=>{fb=b},onAudioSample(){}});
n.loadROM(rom.toString('binary'));
const save=(name)=>{const o=Buffer.alloc(61440*3);for(let i=0;i<61440;i++){const v=fb[i];o[i*3]=v&255;o[i*3+1]=v>>8&255;o[i*3+2]=v>>16&255}fs.writeFileSync(out+name+'.ppm',Buffer.concat([Buffer.from('P6\n256 240\n255\n'),o]))};
const fr=k=>{for(let i=0;i<k;i++)n.frame()};fr(120);n.buttonDown(1,C.BUTTON_START);fr(6);n.buttonUp(1,C.BUTTON_START);fr(120);
// 会話の 箱 (128 バイト、$64 で はじまり $65 で おわる) を ROM から さがす
const blocks=[];for(let i=16;i<16+0x8000-128;i++){if(rom[i]==0x64&&rom[i+31]==0x65&&rom[i+32]==0x64&&rom[i+63]==0x65&&rom[i+127]==0x65){blocks.push(i);i+=127}}
console.log('blocks',blocks.length);let k=0;
for(const b of blocks){const w=(a,v)=>n.cpu.mem[a]!==undefined&&n.mmap.write(a,v);
 n.mmap.write(0x2006,0x26);n.mmap.write(0x2006,0xa0);for(let j=0;j<128;j++)n.mmap.write(0x2007,rom[b+j]);n.mmap.write(0x2005,0);n.mmap.write(0x2005,0);
 n.frame();save('b'+String(k++).padStart(2,'0'));}

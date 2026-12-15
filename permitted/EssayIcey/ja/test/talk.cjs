const fs=require('fs'),vm=require('vm');global.window=global;const S='/var/www/sites/8bit-hub.satoru.net/';vm.runInThisContext(fs.readFileSync(S+'jsnes.min.js','utf8'));
const [rom,out,seq]=process.argv.slice(2);const C=jsnes.Controller;let fb;const n=new jsnes.NES({onFrame:b=>{fb=b},onAudioSample(){}});
n.loadROM(fs.readFileSync(rom).toString('binary'));
const save=(name)=>{const o=Buffer.alloc(61440*3);for(let i=0;i<61440;i++){const v=fb[i];o[i*3]=v&255;o[i*3+1]=v>>8&255;o[i*3+2]=v>>16&255}fs.writeFileSync(out+name+'.ppm',Buffer.concat([Buffer.from('P6\n256 240\n255\n'),o]))};
const fr=k=>{for(let i=0;i<k;i++)n.frame()};const press=(b,k=6)=>{n.buttonDown(1,C['BUTTON_'+b]);fr(k);n.buttonUp(1,C['BUTTON_'+b]);fr(8)};
fr(120);press('START');fr(120);let k=0;
for(const step of seq.split(',')){const [b,t]=step.split(':');press(b,+(t||6));const v=n.ppu.vramMem;let row='';for(let i=0;i<30;i++)row+=v[0x22a1+i].toString(16).padStart(2,'0');if(b=='A'){fr(30);save('s'+(k++));console.log(step,row.slice(0,20))}}

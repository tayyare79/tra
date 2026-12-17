// Input-only reproduction for the 22 m grass strip. Use with the t38 Chrome harness.
const assert = require('node:assert/strict');
module.exports=async ({p,play,state,wait,out,version})=>{
 await play();
 const keys=p.keyboard;
 out.trace=[];
 let held=false, xMax=-500,prev=0, drop=null, last=-1;
 await keys.down('w');
 const begin=performance.now();
 while(performance.now()-begin<10500){
  const s=await state();
  if(s[6]===last){await wait(6);continue}
  last=s[6];
  const x=s[7],y=s[8],speed=Math.abs(s[9])/10,yaw=s[28]/100;
  out.trace.push([last,x,y,speed,yaw,s[17]]);
  if(out.trace.length%12===0)console.log(out.trace.at(-1));
  const turn=y< -1270 && yaw< -11;
  if(turn!==held){await keys[turn?'down':'up']('d');held=turn}
  xMax=Math.max(x,xMax);
  if(x>1960 && x<2280 && prev>15 && speed<prev*.7){drop=[x,y,prev,speed];break}
  if(x>2600)break;
  prev=speed;
  await wait(6);
 }
 await keys.up('w');if(held)await keys.up('d');
 console.log({xMax,drop});
 if(version.startsWith('t41'))assert(drop && xMax<2200);
 else assert(!drop && xMax>2600);
};

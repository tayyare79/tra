import {actors} from './people.js';

export function cafe(scene,g){
  const guests=actors(scene,true);
  const fabrics=[0x496965,0xb1b2a8,0x995841,0x40586b,0xeee0c9,0x79524c,0x39434c,0xb59261];
  return (p,t)=>{
    guests.reset();
    for(const q of g.props.query(nearby(p,60))){
      if(q.type!=='terrace'||dist(q,p)>54)continue;
      const {angle:a,s,x,y}=q;
      for(const d of [-1,1]){
        const seed=Math.floor(Math.abs(37*x+11*y))+(d>0?3:0);
        const phase=t*(.13+.013*(seed%5))+d*x+y;
        const yaw=a-d*Math.PI/2+.047*Math.sin(phase*7);
        guests.put(seed%4,dist(q,p),phase,x+.92*d*s*Math.cos(a),q.deck||.04,
          y-.92*d*s*Math.sin(a),yaw,s,fabrics[Math.floor(seed/5)%fabrics.length]);
      }
    }
    guests.flush();
  };
}

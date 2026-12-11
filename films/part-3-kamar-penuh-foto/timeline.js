// PART 3 — Kamar Penuh Foto | Lemo Opuscar | horor 3D kartun | 1080x1920 @30fps
// Narasi: vo/narration.wav (satu file, 65.72 s). Timing adegan mengikuti jeda napas narasi.
(function(){
const W=window;
const P=(k,x,y,w,h,c,o)=>Object.assign({k,x,y,w,h,c},o||{});
const rnd=(i)=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};

// ---------- LORONG LANTAI 2 ----------
function corridor(){
  const a=[
    P('box',960,540,1600,1500,'#2b3b47',{z:-.9,d:.1}),
    P('box',960,1320,1600,600,'#3a2a22',{z:-.4,d:.3}),
    P('box',960,1008,1600,34,'#171c22',{z:-.8,d:.1}),
  ];
  for(let i=0;i<14;i++)a.push(P('box',380+i*110,500,34,1100,'#33485a',{z:-.88,d:.02,op:.55}));
  // jendela + cahaya bulan
  a.push(P('box',700,400,170,290,'#12161b',{z:-.8,d:.1}));
  a.push(P('box',700,400,140,260,'#8fa8e6',{z:-.72,d:.02,emi:1,op:.9}));
  a.push(P('box',700,400,10,260,'#12161b',{z:-.7,d:.02}));
  a.push(P('box',700,400,140,10,'#12161b',{z:-.7,d:.02}));
  a.push(P('ell',700,1030,300,40,'#8fa8e6',{z:-.3,emi:1,op:.18}));
  // lukisan wanita
  a.push(P('photo',1010,380,120,160,'#2a211a',{z:-.78,fig:'woman',fc:'#4a3320',fg:'#16151a'}));
  // lampu dinding berkedip
  a.push(P('ell',1250,330,90,90,'#ffbf6a',{z:-.7,emi:1,op:.55,fl:1}));
  a.push(P('ell',1250,330,220,220,'#ffbf6a',{z:-.72,emi:1,op:.14,fl:1}));
  return a;
}

// ---------- KAMAR PENUH FOTO ----------
function room(doorSwing,extra){
  const a=[
    P('box',960,540,1600,1500,'#43292f',{z:-.9,d:.1}),
    P('box',960,1320,1600,600,'#2a1d17',{z:-.4,d:.3}),
    P('box',960,1008,1600,34,'#1d1214',{z:-.8,d:.1}),
    // pintu kamar (kiri): lubang gelap + daun pintu
    P('box',720,905,150,236,'#2a1c12',{z:-.8,d:.06}),
    P('box',720,905,128,222,'#05070b',{z:-.7,d:.04}),
    P('box',720,905,128,222,'#4a3322',{z:-.5,d:.1,swing:doorSwing,hinge:'l',knob:1}),
    // halo lampu gantung
    P('box',960,40,4,160,'#111',{z:-.7,d:.03}),
    P('ell',960,150,70,70,'#ffb866',{z:-.6,emi:1,op:.6,fl:1}),
    P('ell',960,150,420,420,'#ffb866',{z:-.75,emi:1,op:.10,fl:1}),
  ];
  const tints=['#cfc7b4','#a9b3a2','#bfa98f','#b7c2c9','#d2c1b0'];
  const clothes=['#4a6a8a','#7a3b3b','#3f6a52','#6a5a8a','#8a6a3a'];
  let n=0;
  for(let r=0;r<3;r++)for(let c=0;c<9;c++){
    const i=r*9+c;n++;
    const kid=(i%5===2);
    a.push(P('photo',640+c*80+(rnd(i)-.5)*10,140+r*95+(rnd(i+50)-.5)*8,60,78,tints[i%5],
      {z:-.78,fig:kid?'kid':'man',fg:clothes[(i*3)%5],rot:(rnd(i+9)-.5)*.14}));
  }
  // tiga foto kunci
  a.push(P('photo',800,520,104,128,'#e0d6c4',{z:-.74,fig:'baby',fg:'#f2efe6',fc:'#f4f0e4'}));
  a.push(P('photo',960,520,104,128,'#b9c9d6',{z:-.74,fig:'kid',fg:'#2f4f8a',fc:'#f4f0e4'}));
  a.push(P('ell',1120,520,190,210,'#ff2a2a',{z:-.76,emi:1,op:.0,fade:{t0:26.8,t1:28.2,from:0,to:.4},fl:1}));
  a.push(P('photo',1120,520,116,128,'#1b2236',{z:-.74,fig:'sleep',fc:'#2c2c2c'}));
  return (extra||[]).reduce((q,e)=>q.concat(e),a);
}
function table(open){
  const a=[
    P('box',1240,905,230,22,'#3b2a1c',{z:-.3,d:.3}),
    P('box',1150,965,16,110,'#2b1e13',{z:-.3,d:.2}),
    P('box',1330,965,16,110,'#2b1e13',{z:-.3,d:.2}),
    P('ell',1240,830,220,220,'#ffb866',{z:-.5,emi:1,op:.16,fl:1}),
    P('box',1180,862,16,50,'#7a6a4a',{z:-.28,d:.08}),
    P('ell',1180,832,34,34,'#ffcf7a',{z:-.27,emi:1,op:.8,fl:1}),
  ];
  if(open){
    a.push(P('box',1256,860,64,92,'#e8dcc0',{z:-.26,d:.04,vis:[47.4,70]}));
    a.push(P('box',1306,860,64,92,'#efe3c8',{z:-.26,d:.04,vis:[47.4,70]}));
    for(let i=0;i<7;i++){
      a.push(P('box',1256,830+i*10,46,3,'#4a3a2a',{z:-.24,d:.01,vis:[47.4,70]}));
      a.push(P('box',1306,830+i*10,(i>3?30:46),3,i>3?'#8a1b1b':'#4a3a2a',{z:-.24,d:.01,vis:[47.4,70]}));
    }
    a.push(P('box',1281,860,5,96,'#3a1a12',{z:-.25,d:.05,vis:[47.4,70]}));
  }
  a.push(P('box',1256,860,76,100,'#5b2e22',{z:-.26,d:.08,vis:[0,47.4]}));
  a.push(P('ell',1256,860,28,28,'#d6b25e',{z:-.2,emi:0,vis:[0,47.4]}));
  return a;
}
function door(sw){return {t0:55.4,t1:55.62,from:1.4,to:sw}}
const open14={t0:0,t1:1,from:1.4,to:1.4};
const shut={t0:0,t1:1,from:0,to:0};
const fadeOut=P('box',960,540,2000,2000,'#000',{z:6,d:.1,fade:{t0:64.9,t1:65.9,from:0,to:1}});

W.TL={
 dur:66.0, theme:'horror',
 cam:[
  [0,700,720,1.0,1],[8.6,1100,720,1.15,1],[9.1,1130,780,1.3,1],
  [9.1,1130,780,1.3,1],[11,1180,800,1.5,1],[13.4,1190,820,1.6,1],[16.8,1230,850,2.0,1],[17.6,1250,860,2.2,1],
  [17.6,960,600,1.0,1],[20.0,960,330,1.7,1],[22.4,800,520,2.4,1],[24.6,800,520,2.5,1],[25.2,960,520,2.4,1],[27.0,960,520,2.5,1],[27.35,1120,520,2.5,1],[31.0,1120,540,3.0,1],
  [31.4,1120,560,3.0,1],[34.4,1000,700,1.5,1],[36.0,900,780,2.3,1],[42.7,900,770,2.6,1],
  [42.7,900,770,2.6,1],[45.0,1050,800,1.6,1],[46.8,1180,820,2.2,1],[53.7,1190,790,2.4,1],
  [53.7,1190,790,2.4,1],[55.0,1000,700,1.2,1],[55.4,900,640,1.0,1],
  [55.7,900,640,1.0,1],[58.5,860,700,1.4,1],[61.7,820,820,1.8,1],
  [61.7,820,820,1.8,1],[64.5,790,900,2.4,1],[66,790,930,2.8,0]
 ],
 shake:[[31.4,32.2,6],[34.4,35.2,3],[55.45,56.5,12],[61.8,62.2,3]],
 heads:[[0.3,3.6,'PART 3'],[3.6,8.6,'KAMAR PENUH FOTO']],
 subs:[[63.5,65.7,'"Daniel... jangan percaya wanita itu."']],
 cast:[{id:'daniel',who:'DANIEL',robe:'#3d4f63',rd:'#26303d',hair:'#2b211c'}],
 scenes:[
  {t:[0,9.1],night:true,bg:'#0c1018',fx:'dust',light:.9,key:1.5,keyC:'#9fb4ff',fogNear:300,fogFar:400,
   props:corridor(),actors:[{id:'daniel',pos:[620,1020],to:[1060,1020],t0:.8,t1:8.6,dir:1,h:320}]},
  {t:[9.1,17.6],night:true,bg:'#0c1018',fx:'dust',light:.9,key:1.5,keyC:'#9fb4ff',fogNear:300,fogFar:400,
   props:corridor().concat([
    P('box',1260,918,150,236,'#15110e',{z:-.7,d:.06}),
    P('box',1260,918,112,198,'#d9a35a',{z:-.6,d:.02,emi:1,op:0,fade:{t0:13.6,t1:16.2,from:0,to:.95}}),
    P('box',1260,918,112,198,'#4a3322',{z:-.5,d:.1,swing:{t0:13.6,t1:16.4,from:0,to:1.3},hinge:'l',knob:1}),
    P('box',1260,905,150,20,'#1a1a1a',{z:-.3,d:.06,vis:[0,13.5]}),
    P('box',1260,938,38,46,'#8a2a22',{z:-.28,d:.06,vis:[0,13.5]}),
   ]),
   actors:[{id:'daniel',pos:[1040,1020],to:[1110,1020],t0:9.4,t1:10.8,dir:1,h:320}]},
  {t:[17.6,31.4],night:true,bg:'#14090c',fx:'dust',light:1.0,key:1.4,keyC:'#ffb27a',fogNear:300,fogFar:400,
   props:room(open14),actors:[{id:'daniel',pos:[880,1020],to:[1120,1020],t0:22.0,t1:27.0,dir:1,h:320}]},
  {t:[31.4,42.7],night:true,bg:'#14090c',fx:'dust',light:.8,key:1.8,keyC:'#ff5a46',fogNear:300,fogFar:400,
   props:room(open14),actors:[{id:'daniel',pos:[1120,1020],to:[900,1020],t0:31.6,t1:34.2,dir:-1,h:320,face:'sad'}]},
  {t:[42.7,53.7],night:true,bg:'#14090c',fx:'dust',light:.9,key:1.5,keyC:'#ffb27a',fogNear:300,fogFar:400,
   props:room(open14,[table(true)]),actors:[{id:'daniel',pos:[900,1020],to:[1060,1020],t0:43.0,t1:46.5,dir:1,h:320}]},
  {t:[53.7,55.4],night:true,bg:'#14090c',fx:'dust',light:.8,key:1.2,keyC:'#ff7a5a',fogNear:300,fogFar:400,
   props:room(open14,[table(true)]),actors:[{id:'daniel',pos:[1060,1020],dir:1,h:320,face:'sad'}]},
  {t:[55.4,61.7],night:true,bg:'#0a0506',fx:'dust',light:.5,key:1.0,keyC:'#ff3a30',fogNear:300,fogFar:400,
   props:room(door(0),[table(true)]),actors:[{id:'daniel',pos:[1060,1020],to:[1000,1020],t0:57,t1:60.5,dir:-1,h:320,face:'sad'}]},
  {t:[61.7,66.0],night:true,bg:'#07080b',fx:'dust',light:.45,key:.9,keyC:'#ff5a40',fogNear:300,fogFar:400,
   props:room(shut,[table(true),[
     P('box',720,1013,112,5,'#ffcf7a',{z:-.45,d:.02,emi:1,op:.9,fl:1}),
     P('box',702,1013,20,9,'#050505',{z:-.4,d:.05}),
     P('box',742,1013,20,9,'#050505',{z:-.4,d:.05}),
     fadeOut]]),
   actors:[{id:'daniel',pos:[880,1020],dir:-1,h:320,face:'sad'}]}
 ],
 lines:[{id:'narration',who:'NARRATOR',voice:'manual',speed:1,t:0,max:66.0,text:''}],
 ev:[
  {t:0,type:'bed',kind:'hall',t1:66,g:1.2},
  {t:0,type:'bed',kind:'wind',t1:31,g:.7},
  {t:1.0,type:'steps',n:9,dt:.8,surface:'wood',g:.9},
  {t:13.6,type:'strain',g:.8},
  {t:14.8,type:'whoosh',dur:1.5,g:.7},
  {t:17.8,type:'swell',dur:3,g:.5},
  {t:27.3,type:'swell',dur:3.4,g:.7},
  {t:30.8,type:'toll',f:110,g:.8},
  {t:31.8,type:'steps',n:4,dt:.55,surface:'wood',g:.8},
  {t:43.2,type:'steps',n:6,dt:.6,surface:'wood',g:.8},
  {t:47.4,type:'cloth',g:.9},
  {t:49.2,type:'cloth',g:.7},
  {t:53.6,type:'swell',dur:1.8,g:.7},
  {t:55.45,type:'stone',g:2.0},
  {t:55.45,type:'toll',f:70,g:.6},
  {t:61.8,type:'toll',f:82,g:.7},
  {t:62.6,type:'swell',dur:2.8,g:.9}
 ],
 music:[
  {t0:0,t1:31,kind:'lament',root:45,mode:'aeolian'},
  {t0:31,t1:66,kind:'awe',root:43,mode:'aeolian'}
 ],
 silences:[]
};
})();

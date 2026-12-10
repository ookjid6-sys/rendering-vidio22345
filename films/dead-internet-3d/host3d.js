import * as T from 'https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js';
const R=new T.WebGLRenderer({antialias:true});R.setSize(1080,1920,false);
const S=new T.Scene();S.background=new T.Color('#1b1420');
const cam=new T.PerspectiveCamera(30,9/16,.1,60);
S.add(new T.HemisphereLight('#fff0ee','#3a2438',1.7));
const L=(c,i,x,y,z)=>{const l=new T.DirectionalLight(c,i);l.position.set(x,y,z);S.add(l)};
L('#ffe4d0',1.8,-2,3,6);L('#ff3355',2,-5,2,-1);L('#5577ff',2,5,2,-1);
const ramp=new T.DataTexture(new Uint8Array([110,180,255]),3,1,T.RedFormat);ramp.needsUpdate=true;
const M=c=>new T.MeshToonMaterial({color:c,gradientMap:ramp});
const ink=new T.MeshBasicMaterial({color:'#0a0508',side:T.BackSide});
function add(p,geo,c,x,y,z,sx=1,sy=1,sz=1,line=1){const o=new T.Mesh(geo,typeof c=='string'?M(c):c);o.position.set(x,y,z);o.scale.set(sx,sy,sz);p.add(o);if(line){const e=new T.Mesh(geo,ink);e.scale.setScalar(1.035);o.add(e)}return o}
const ball=new T.SphereGeometry(1,32,24),cube=new T.BoxGeometry(1,1,1);
const E=(p,c,x,y,z,a,b,d,l=1)=>add(p,ball,c,x,y,z,a,b,d,l),B=(p,c,x,y,z,a,b,d,l=1)=>add(p,cube,c,x,y,z,a,b,d,l);
function rod(p,c,a,b,r1,r2){const A=new T.Vector3(...a),V=new T.Vector3(...b).sub(A);const o=add(p,new T.CylinderGeometry(r2,r1,V.length(),20),c,0,0,0);o.position.copy(A).addScaledVector(V,.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),V.normalize());E(p,c,...b,r2,r2,r2,0);return o}
const skin='#f1cdbd',hair='#2c1218',coat='#1d1720',red='#7d1830';

// badan
const body=new T.Group();S.add(body);
rod(body,coat,[0,-1.7,0],[0,.45,0],.78,.7);E(body,coat,0,.42,0,.98,.36,.48);
rod(body,'#0e0b10',[0,-.7,.42],[0,.55,.38],.3,.32);
for(const s of[-1,1]){rod(body,red,[s*.34,-1.6,.78],[s*.3,.4,.66],.025,.025);const l=B(body,'#2a202c',s*.48,.22,.66,.3,.8,.08);l.rotation.z=-s*.35}
rod(body,skin,[0,.6,0],[0,1.05,0],.2,.19);rod(body,'#0e0b10',[0,.55,0],[0,.86,0],.28,.25);
rod(body,coat,[.85,.4,0],[1.2,-.75,.25],.26,.2);rod(body,coat,[1.2,-.75,.25],[.5,-1.25,.9],.2,.15);
rod(body,coat,[-.85,.4,0],[-1.15,-.65,.35],.26,.2);
const arm=new T.Group();arm.position.set(-1.15,-.65,.35);body.add(arm);
rod(arm,coat,[0,0,0],[.25,.28,.7],.2,.14);
const hand=new T.Group();hand.position.set(.28,.36,.8);arm.add(hand);
E(hand,skin,0,.06,0,.15,.17,.07);
for(let i=0;i<4;i++)rod(hand,skin,[-.1+i*.067,.17,0],[-.16+i*.1,.42-Math.abs(i-1.5)*.04,.08],.036,.028);
rod(hand,skin,[.11,0,0],[.28,.17,.06],.045,.03);

// kepala
const head=new T.Group();head.position.set(0,1.55,0);S.add(head);
const hg=new T.SphereGeometry(.66,48,36),P=hg.attributes.position;
for(let i=0;i<P.count;i++){const y=P.getY(i);if(y<0){const k=1-Math.pow(-y/.66,2)*.48;P.setX(i,P.getX(i)*k);P.setZ(i,P.getZ(i)*(.55+.45*k))}P.setY(i,y*1.12)}
hg.computeVertexNormals();add(head,hg,skin,0,0,0);
for(const s of[-1,1])E(head,skin,s*.66,-.05,0,.09,.17,.08);
const eyes=[];
for(const s of[-1,1]){const e=new T.Group();e.position.set(s*.25,-.03,.63);e.rotation.y=s*.3;head.add(e);
E(e,'#fff6f2',0,0,0,.15,.095,.03,0);E(e,'#a3122c',0,-.005,.025,.075,.085,.015,0);E(e,'#12060a',0,-.005,.04,.034,.045,.008,0);E(e,'#ffffff',.025,.03,.05,.018,.018,.006,0);
B(e,hair,0,.092,.035,.33,.035,.03,0).rotation.z=s*.07;eyes.push(e);
B(head,hair,s*.26,.2,.65,.28,.035,.03,0).rotation.z=s*.1}
rod(head,'#dba999',[0,-.12,.66],[0,-.23,.69],.012,.032);
const mouth=E(head,'#4a1420',0,-.42,.57,.11,.018,.03,0);

// rambut: kubah belakang + jambul runcing, mata tetap kelihatan
E(head,hair,0,.27,-.13,.76,.67,.7);
const cone=new T.ConeGeometry(1,1,12);
function tuft(a,b,r){const A=new T.Vector3(...a),V=new T.Vector3(...b).sub(A);const o=add(head,cone,hair,0,0,0,r,V.length(),r*.6);o.position.copy(A).addScaledVector(V,.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),V.normalize())}
[[-.55,.12],[-.38,.28],[-.2,.2],[-.04,.07],[.12,.27],[.32,.22],[.52,.14]].forEach(([x,y],i)=>tuft([x*.6+.08,.74,.4],[x+(i%2?-.05:.06),y,.69-x*x*.35],.17));
for(const s of[-1,1]){tuft([s*.55,.5,.2],[s*.72,-.38,.25],.17);tuft([s*.55,.4,-.1],[s*.82,-.5,-.1],.22)}
for(let i=0;i<11;i++){const a=(i-5)*.3;tuft([Math.sin(a)*.45,.7,-.1],[Math.sin(a)*1.0,.7+Math.cos(a)*.42+(i%2)*.1,-.05],.17)}

// studio
function label(lines,w,h,x,y,z,bg,cols,size){const c=document.createElement('canvas');c.width=w*300;c.height=h*300;const g=c.getContext('2d');g.fillStyle=bg;g.fillRect(0,0,c.width,c.height);g.font='bold '+size+'px Georgia';g.textAlign='center';lines.forEach((t,i)=>{g.fillStyle=cols[i];g.fillText(t,c.width/2,c.height/2+(i-(lines.length-1)/2)*size*1.1+size*.3)});const q=new T.CanvasTexture(c);q.colorSpace=T.SRGBColorSpace;add(S,new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:q}),x,y,z,1,1,1,0)}
label(['CONSPIRACY','THEORY'],1.9,1.2,1.35,2.75,-2.4,'#101638',['#fff','#ff2d4d'],78);
label(['QUESTION','EVERYTHING.'],1.3,.7,-1.55,.75,-2,'#171012',['#ffe9cf','#ffe9cf'],52);
const pins=[[-1.9,3.2],[-1.1,2.5],[-1.9,1.9],[-.6,3.5],[.1,2.8],[1.9,1.3],[1,.6]];
pins.forEach(([x,y],i)=>{B(S,'#b9a9a4',x,y,-3,.55,.65,.04);E(S,'#463a40',x,y+.08,-2.95,.11,.12,.02,0);B(S,'#463a40',x,y-.15,-2.95,.34,.2,.02,0);const n=pins[(i+3)%7];rod(S,'#c3142f',[x,y+.3,-2.9],[n[0],n[1]+.3,-2.9],.012,.012)});
B(S,'#120d14',0,.2,-.85,2.2,2.2,.2);
B(S,'#2b1a1c',0,-1.65,1,6,.18,1.7);
rod(S,'#222',[1.7,-1.55,1.2],[1.15,-.55,1.2],.04,.04);rod(S,'#15151a',[1.15,-.55,1.2],[.72,-.18,1.2],.13,.16);
rod(S,'#18121a',[-1.15,-1.55,1.3],[-1.15,-1.15,1.3],.18,.2);

window.H=t=>{const a=(window.A||[])[Math.floor(t*30)]||0;
mouth.scale.y=.015+a*.085;mouth.scale.x=.11-a*.025;
const k=t%3.7<.14?.12:1;eyes.forEach(e=>e.scale.y=k);
head.rotation.set(Math.sin(t*2.1)*.025+a*.03,Math.sin(t*.7)*.12,Math.sin(t*1.1)*.045);
body.position.y=Math.sin(t*1.8)*.015;
arm.rotation.set(-a*.12+Math.sin(t*1.3)*.06,Math.sin(t*.9)*.15,0);
const z=12.6-Math.sin(t*.12)*.8;cam.position.set(Math.sin(t*.23)*.5,1.1,z);cam.lookAt(0,.65,0);
R.render(S,cam);return R.domElement};
render(0);window.READY=true;

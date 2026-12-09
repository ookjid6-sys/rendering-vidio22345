(function(){
const IX=100;
const L=(id,t,e,text,who='NARATOR')=>({id,who,t,e,max:+(e+0.25).toFixed(2),text});
const NIGHT={set:'ext',bg:'#070b1c',fogN:12,fogF:75,hemiSky:'#5a68a8',hemiGnd:'#1a1a2c',hemiI:1.2,dirC:'#9fb4ff',dirI:1.4,lampI:0,kitI:0,winI:75,flashI:0,stars:1,sun:0};
const DUSK={set:'ext',bg:'#8c5a80',fogN:14,fogF:90,hemiSky:'#e2a8a2',hemiGnd:'#3c3244',hemiI:1.5,dirC:'#ffab6a',dirI:2.4,lampI:0,kitI:0,winI:40,flashI:0,stars:0,sun:1};
const INT1={set:'int',bg:'#0b0810',fogN:14,fogF:45,hemiSky:'#b09a8c',hemiGnd:'#4a3a34',hemiI:1.0,dirC:'#ffd5a6',dirI:0.7,lampI:60,kitI:0,winI:0,flashI:0,stars:0,sun:0};
const INT2={...INT1,hemiI:0.7,dirI:0.55,lampI:32,flashI:150};
const INT3={...INT2,hemiSky:'#6a7aa8',hemiI:0.65,dirC:'#b8c4ff',dirI:0.5,lampI:20,kitI:75};

window.TL={
 dur:83, ix:IX, theme:'horror',
 cast:[
  {id:'daniel',who:'DANIEL',robe:'#3f6fb8',rd:'#2a3f66',hair:'#2a1c14',skin:'#e8b088',sc:0.55,flash:true},
  {id:'warga1',who:'WARGA1',robe:'#7a5a38',rd:'#4e3820',hair:'#e6e6e6',beard:'#e6e6e6',cap:'#4a3a2a',skin:'#d9a07a',sc:0.5},
  {id:'warga2',who:'WARGA2',robe:'#8e3a52',rd:'#5a2234',hair:'#c8c8d0',skin:'#e0a888',dress:true,sc:0.5},
  {id:'wanita',who:'WANITA',robe:'#d8d4e6',rd:'#a8a4c0',hair:'#0a0a12',skin:'#cfd0e6',dress:true,longHair:true,ghost:true,glow:true,sc:0.55}
 ],
 env:[
  {t:0,...NIGHT},{t:7.36},{t:7.4,...DUSK},{t:21.4},{t:33.8,...NIGHT},{t:40.36},
  {t:40.42,...INT1},{t:50.38},{t:50.42,...INT2},{t:64},{t:67,...INT3},{t:83}
 ],
 cam:[
  {t:0,p:[-7,2.2,18],l:[0,3.2,-10]},
  {t:3.7,p:[-3.6,2.0,12],l:[1.0,3.4,-10]},
  {t:7.38,p:[-1.2,1.9,6.5],l:[2.0,3.5,-10]},
  {t:7.4,cut:1,p:[-2.0,1.65,2.4],l:[1.0,2.4,-6]},
  {t:11.18,p:[-1.9,1.62,1.7],l:[0.9,2.6,-6]},
  {t:11.2,cut:1,p:[-0.4,1.7,3.5],l:[-1.4,1.55,0.4]},
  {t:14.38,p:[-0.8,1.65,2.5],l:[-1.4,1.55,0.4]},
  {t:14.4,cut:1,p:[0.35,1.55,5.4],l:[0.35,1.3,0.8]},
  {t:27.68,p:[0.3,1.5,4.6],l:[0.3,1.3,0.8]},
  {t:27.7,cut:1,p:[0.4,1.65,2.1],l:[-0.6,1.55,0.5]},
  {t:34.38,p:[0.2,1.6,3.0],l:[-0.6,1.5,0.5]},
  {t:34.4,cut:1,p:[-2.6,1.7,2.0],l:[-0.4,1.2,-2.0]},
  {t:37.4,p:[-2.0,1.7,-2.3],l:[0,1.4,-6.3]},
  {t:39.0,p:[-1.4,1.8,-3.6],l:[0,1.5,-7.6]},
  {t:40.4,p:[-1.0,1.8,-4.8],l:[0,1.5,-8.4]},
  {t:40.42,cut:1,p:[IX-0.8,1.7,7.8],l:[IX-3.6,1.2,3.0]},
  {t:43.9,p:[IX+0.2,1.7,6.0],l:[IX-2.2,1.2,2.4]},
  {t:45.65,p:[IX+1.0,1.55,2.8],l:[IX,1.1,-1.0]},
  {t:50.4,p:[IX+0.3,1.45,1.6],l:[IX,1.1,-1.1]},
  {t:50.42,cut:1,p:[IX+0.5,1.7,5.6],l:[IX-2.2,1.3,2.5]},
  {t:54.0,p:[IX+1.6,1.7,4.8],l:[IX+2.0,1.3,1.8]},
  {t:58.4,p:[IX-1.0,1.7,4.4],l:[IX-3.0,1.3,0.9]},
  {t:60.4,p:[IX-2.8,1.9,3.6],l:[IX-6.0,1.3,0.0]},
  {t:63.4,p:[IX-3.2,2.6,0.9],l:[IX-6.0,2.3,-1.4]},
  {t:64.4,cut:1,p:[IX-4.3,2.75,-0.9],l:[IX-6,2.7,-1.5]},
  {t:67.38,p:[IX-4.8,2.72,-1.0],l:[IX-6,2.7,-1.5]},
  {t:67.4,cut:1,p:[IX-0.5,1.5,3.6],l:[IX+5,1.4,-3.4]},
  {t:77.73,p:[IX+1.8,1.5,0.6],l:[IX+5,1.5,-3.0]},
  {t:77.75,cut:1,p:[IX-4.9,2.78,-0.9],l:[IX-6,2.7,-1.5]},
  {t:79.33,p:[IX-5.0,2.76,-1.0],l:[IX-6,2.7,-1.5]},
  {t:79.35,cut:1,p:[IX+2.2,1.65,1.9],l:[IX+2.2,1.6,-0.6]},
  {t:83,p:[IX+2.2,1.62,0.5],l:[IX+2.2,1.6,-0.6]}
 ],
 tracks:{
  daniel:[
   {t:0,vis:0,x:-1.4,y:0,z:0.4,ry:3.1,arm:'idle',ex:'neutral',lk:null},
   {t:7.39},
   {t:7.4,vis:1,arm:'letter'},
   {t:10.4,ry:3.1},
   {t:11.1,ry:0.35,ex:'worry'},
   {t:14.39},
   {t:14.4,x:-0.6,z:0.5,ry:1.18,arm:'cross',ex:'smirk'},
   {t:27.69},
   {t:27.7,arm:'dismiss',ex:'laugh'},
   {t:33.6},
   {t:34.0,ex:'neutral',arm:'idle'},
   {t:34.39},
   {t:34.4,x:-0.5,z:-1.6,ry:3.05},
   {t:34.6},
   {t:37.4,x:0,z:-5.9,ry:3.05,ex:'worry'},
   {t:39.0},
   {t:40.3,z:-8.0},
   {t:40.41,x:IX-5,z:3.6,ry:1.98},
   {t:43.5,x:IX-2.2,z:2.4},
   {t:43.9,ry:2.5,lk:2.0},
   {t:45.0,lk:3.0},{t:46.5,lk:2.2},{t:48.4,lk:2.9},
   {t:49.4,x:IX-2.6,z:2.7,lk:2.7},
   {t:50.41},
   {t:50.42,arm:'light'},
   {t:50.7,ry:1.78,lk:1.3},
   {t:52.0,lk:2.2},{t:53.3,lk:1.5},
   {t:54.0,x:IX+2.4,z:1.8,lk:1.3},
   {t:54.6,ry:-1.72,lk:-2.2},
   {t:56.5,lk:-1.2},
   {t:58.2,x:IX-2.8,z:1.0,lk:-1.7},
   {t:60.0,x:IX-6,z:0.4,ry:-1.76},
   {t:60.4,z:0.3,ry:3.14,lk:null},
   {t:63.4,y:1.35,z:-1.5},
   {t:64.39},
   {t:64.4,lk:1.9},
   {t:66.0,ex:'scared'},
   {t:77.74},
   {t:77.75,arm:'scared'},
   {t:83}
  ],
  warga1:[
   {t:0,vis:0,x:0.6,y:0,z:1.0,ry:-1.97,arm:'idle',ex:'neutral',lk:null},
   {t:14.39},
   {t:14.4,vis:1,arm:'talk',ex:'worry'},
   {t:21.3},
   {t:21.7,ry:-3.1,arm:'point',lk:-1.97},
   {t:26.4},
   {t:26.8,ry:-1.97,arm:'talk',lk:null},
   {t:34.38},
   {t:34.4,vis:0},
   {t:83}
  ],
  warga2:[
   {t:0,vis:0,x:1.3,y:0,z:0.6,ry:-1.62,arm:'cross',ex:'worry',lk:null},
   {t:14.39},
   {t:14.4,vis:1},
   {t:21.3},
   {t:21.7,ex:'no'},
   {t:26.4},
   {t:26.8,ex:'worry'},
   {t:34.38},
   {t:34.4,vis:0},
   {t:83}
  ],
  wanita:[
   {t:0,vis:0,x:IX+5.2,y:0,z:-3.4,ry:-0.6,arm:'idle',ex:'blank',lk:null},
   {t:68.8},
   {t:70.6,vis:1},
   {t:74.4,ry:-0.5},
   {t:79.3,x:IX+2.2,z:-0.6,ry:0},
   {t:83,z:-0.35}
  ]
 },
 lines:[
  L('l1',0.0,3.2,'Ada sebuah rumah di ujung jalan yang selalu menyalakan lampunya setiap malam.'),
  L('l2',3.76,7.02,'Anehnya, rumah itu sudah kosong selama hampir 20 tahun.'),
  L('l3',7.84,13.75,'Seorang pria bernama Daniel baru saja mewarisi rumah tersebut dari kakeknya.'),
  L('l4',14.51,20.97,'Awalnya, dia tidak percaya dengan cerita warga sekitar.'),
  L('l5',21.71,26.24,'Katanya, jangan pernah masuk ke rumah itu setelah matahari terbenam.'),
  L('l6',27.77,33.6,'Namun, Daniel menganggap semua itu hanya takhayul.'),
  L('l7',34.49,38.55,'Pada malam pertamanya, dia menemukan sesuatu yang aneh.'),
  L('l8',40.4,41.7,'Semua perabotan tertata rapi.'),
  L('l9',42.07,44.39,'Tidak ada debu.'),
  L('l10',45.73,49.58,'Bahkan, makanan di atas meja masih terasa hangat.'),
  L('l11',50.54,52.4,'Daniel mulai merasa tidak nyaman.'),
  L('l12',52.5,54.91,'Sebelum tidur, dia memeriksa seluruh ruangan.'),
  L('l13',55.79,58.07,'Tidak ada siapa-siapa.'),
  L('l14',58.61,63.52,'Tapi ketika hendak naik ke lantai dua...'),
  L('l15',64.49,66.62,'Dia mendengar suara seseorang dari dapur.'),
  L('l16',67.41,69.72,'Suara seorang wanita.'),
  L('l17',70.69,73.12,'Berbisik pelan...'),
  L('l18',74.44,81.2,'"Kenapa kamu baru pulang?"','WANITA')
 ],
 ev:[
  {t:0.2,type:'bed',kind:'wind',t1:34.0,g:0.7},
  {t:2.0,type:'toll',f:98,g:0.5},
  {t:34.6,type:'steps',n:6,dt:0.5,surface:'stone',g:0.8},
  {t:37.4,type:'strain',g:0.55},
  {t:39.1,type:'steps',n:3,dt:0.5,surface:'stone',g:0.8},
  {t:40.4,type:'bed',kind:'hall',t1:83,g:0.9},
  {t:40.8,type:'steps',n:5,dt:0.6,surface:'stone',g:0.7},
  {t:50.8,type:'steps',n:6,dt:0.55,surface:'stone',g:0.7},
  {t:54.6,type:'steps',n:6,dt:0.6,surface:'stone',g:0.7},
  {t:58.3,type:'steps',n:3,dt:0.6,surface:'stone',g:0.7},
  {t:60.6,type:'steps',n:5,dt:0.6,surface:'stone',g:0.7},
  {t:62.0,type:'swell',dur:2.5,g:0.5},
  {t:67.2,type:'swell',dur:6,g:0.7},
  {t:73.8,type:'toll',f:73,g:0.6},
  {t:79.35,type:'clash',g:0.7},
  {t:79.35,type:'shatter',g:0.35}
 ],
 music:[
  {t0:0,t1:11,mode:'aeolian',root:45,kind:'awe'},
  {t0:11,t1:22,mode:'aeolian',root:45,kind:'awe'},
  {t0:22,t1:34,mode:'aeolian',root:43,kind:'awe'},
  {t0:34,t1:58,mode:'aeolian',root:43,kind:'lament'},
  {t0:58,t1:83,mode:'aeolian',root:41,kind:'lament'}
 ],
 silences:[[33.9,34.4],[73.5,74.4]]
};
})();

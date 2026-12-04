window.TL = {
  dur: 36,
  // Voice slots. Put vo/<id>.wav (PCM WAV) to fill one. t = start, max = latest end (seconds).
  lines: [
    { id:'l1', t:0.4,  max:5.8,  text:"Rule one: never answer the knocking." },
    { id:'l2', t:7.0,  max:13.6, text:"SCP-████ has not moved in nine years." },
    { id:'l3', t:14.6, max:20.2, text:"Wait... it was facing the wall." },
    { id:'l4', t:21.0, max:26.8, text:"Control? Control, the door is still locked!" },
    { id:'l5', t:32.4, max:35.8, text:"Shift complete. Nothing to report." }
  ],
  shots: { hook:0, walk:2.4, window:8, turn:14, dark:20.5, climax:27, after:31.5 },
  ev: [
    {t:0.15,type:'knock'},{t:0.75,type:'knock'},{t:1.35,type:'knock'},
    {t:2.4,type:'steps',n:9,dt:0.6},
    {t:8,type:'swell',dur:2},
    {t:17.2,type:'sting'},
    {t:20.5,type:'power'},{t:21.6,type:'zap'},{t:23.1,type:'zap'},{t:24.5,type:'zap'},{t:25.8,type:'zap'},
    {t:25,type:'swell',dur:2},
    {t:27,type:'scream'},{t:29.2,type:'scream'},
    {t:31.45,type:'power'},{t:34.2,type:'knock'},{t:34.7,type:'knock'},{t:35.2,type:'knock'}
  ]
};

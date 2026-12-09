// ===== Música (09/12/2026, pedido do dono: "feita no código") =====
// Tudo é tocado na hora pelo navegador (Web Audio): sem arquivo de som e sem direitos autorais.
// MUSI = instrumentos (flauta, harpa, baixo, tambor), MUSC = acordes, TEMAS = músicas.
// Cada tema tem seções (compassos de 6 colcheias, como uma balada de taverna em 6/8) e a ordem delas.
// Notação de uma faixa: notas separadas por espaço, "D5*2" dura 2 colcheias, "." é pausa de 1, "|" é só para ler.
// temaDe(id) diz que música toca num mapa (null = silêncio); a troca de mapa faz uma sumir e a outra entrar.
// A escolha (ligado/desligado e volume) fica no aparelho em valdoria_som, fora do save.
// O navegador só deixa tocar som depois do primeiro toque ou tecla (somToque).
const SOMKEY='valdoria_som';
let SOM={on:true,vol:.6};try{Object.assign(SOM,JSON.parse(localStorage.getItem(SOMKEY)||'{}'));}catch(e){}
const NOTA={C:0,D:2,E:4,F:5,G:7,A:9,B:11};
function nFreq(n){const m=/^([A-G])(#|b)?(-?\d)$/.exec(n);if(!m)return 0;const s=NOTA[m[1]]+(m[2]==='#'?1:m[2]==='b'?-1:0)+12*(+m[3]+1);return 440*Math.pow(2,(s-69)/12);}
// acordes: [baixo, quinta do baixo] e o arpejo da harpa (4 notas)
const MUSC={D:[['D2','A2'],['D3','A3','D4','F#4']],G:[['G2','D3'],['G2','D3','G3','B3']],Em:[['E2','B2'],['E3','B3','E4','G4']],
 A:[['A2','E2'],['A2','E3','A3','C#4']],C:[['C2','G2'],['C3','G3','C4','E4']],Am:[['A2','E2'],['A2','E3','A3','C4']],Bm:[['B2','F#2'],['B2','F#3','B3','D4']]};
function harpaDe(cs){return cs.map(c=>{const a=MUSC[c][1];return [a[0],a[1],a[2],a[3],a[2],a[1]].join(' ');}).join(' | ');}
function baixoDe(cs){return cs.map(c=>{const b=MUSC[c][0];return b[0]+'*3 '+b[1]+'*3';}).join(' | ');}
// ---- Tema de Valdor: "A Praça ao Entardecer" (original; clima de balada de marinheiro, flauta e harpa) ----
const VALDOR_C={A1:['D','G','Em','A','D','C','Em','A'],A2:['D','G','Em','A','D','C','A','D'],B1:['D','Em','C','Am','D','G','C','A'],B2:['D','Em','C','Am','D','G','A','D']};
const TEMAS={valdor:{bpm:100,passo:3,ordem:['A1','A2','B1','B2'],sec:{
 A1:{fl:'D5*2 A4 F#4*2 A4 | B4*2 A4 F#4 E4 D4 | E4*2 F#4 G4*2 A4 | F#4*3 E4*3 | D5*2 A4 F#4*2 A4 | B4*2 C5 D5 E5 F#5 | E5*2 D5 B4*2 G4 | A4*6'},
 A2:{fl:'D5*2 A4 F#4*2 A4 | B4*2 A4 F#4 E4 D4 | E4*2 F#4 G4*2 A4 | F#4*3 E4*3 | D5*2 A4 F#4*2 A4 | B4*2 C5 D5 E5 F#5 | E5 D5 B4 A4 F#4 E4 | D4*6'},
 B1:{fl:'F#5*2 E5 D5*2 F#5 | G5*2 F#5 E5*3 | D5*2 C5 B4*2 D5 | A4*4 B4 C5 | D5*2 F#5 A5*2 F#5 | G5 F#5 E5 D5*2 B4 | C5*2 B4 A4*2 E5 | F#5*3 E5*3',
  tb:'K . k K . k | K . k K . k | K . k K . k | K . k K k k | K . k K . k | K . k K . k | K . k K . k | K . . K k k'},
 B2:{fl:'F#5*2 E5 D5*2 F#5 | G5*2 F#5 E5*3 | D5*2 C5 B4*2 D5 | A4*4 B4 C5 | D5*2 F#5 A5*2 F#5 | G5 F#5 E5 D5*2 B4 | E5*2 F#5 E5 D5 C#5 | D5*6',
  tb:'K . k K . k | K . k K . k | K . k K . k | K . k K k k | K . k K . k | K . k K . k | K . k K . k | K . . . . .'}}}};
for(const s in VALDOR_C){const S=TEMAS.valdor.sec[s];S.hp=harpaDe(VALDOR_C[s]);S.bx=baixoDe(VALDOR_C[s]);}
// volume de cada instrumento
const MUSV={fl:.30,hp:.20,bx:.30,tb:.42};
// ---- monta a lista de notas de um tema: ev[passo] = [[instrumento, notas, duração em passos, força]] ----
function faixa(txt){const out=[];for(const tk of txt.split(/\s+/)){if(!tk||tk==='|')continue;if(tk==='.'){out.push(null);continue;}
 const [n,d]=tk.split('*'),k=+d||1;out.push([n,k]);for(let i=1;i<k;i++)out.push(0);}return out;}
function montaTema(T){const ev=[];let base=0;for(const s of T.ordem){const S=T.sec[s];let len=0;
 for(const ins in S){const f=faixa(S[ins]);len=Math.max(len,f.length);f.forEach((x,i)=>{if(!x)return;(ev[base+i]=ev[base+i]||[]).push([ins,x[0],x[1]]);});}base+=len;}
 T.len=base;T.ev=ev;return T;}
for(const k in TEMAS)montaTema(TEMAS[k]);
function temaDe(id){const M=MAPS[id];if(!M)return null;const c=M.city||id;return TEMAS[c]?c:null;}
// ---- instrumentos (ac = contexto de áudio, d = destino, t = início, f = frequência, du = duração em s, v = força) ----
function env(ac,t,a,v,du,rel){const g=ac.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+a);g.gain.setValueAtTime(v,t+Math.max(a,du-rel));g.gain.linearRampToValueAtTime(0,t+du);return g;}
const MUSI={
 fl(ac,d,t,f,du,v){const o=ac.createOscillator(),o2=ac.createOscillator(),g2=ac.createGain(),lf=ac.createOscillator(),lg=ac.createGain(),lp=ac.createBiquadFilter();
  o.type='triangle';o.frequency.value=f;o2.type='sine';o2.frequency.value=f*2;g2.gain.value=.18;lf.frequency.value=5.2;lg.gain.setValueAtTime(0,t);lg.gain.linearRampToValueAtTime(f*.006,t+Math.min(.35,du));
  lf.connect(lg);lg.connect(o.frequency);lg.connect(o2.frequency);lp.type='lowpass';lp.frequency.value=2600;const e=env(ac,t,.05,v,du+.06,.1);
  o.connect(lp);o2.connect(g2);g2.connect(lp);lp.connect(e);e.connect(d);for(const x of[o,o2,lf]){x.start(t);x.stop(t+du+.1);}},
 hp(ac,d,t,f,du,v){const o=ac.createOscillator(),o2=ac.createOscillator(),g=ac.createGain(),lp=ac.createBiquadFilter();o.type='triangle';o.frequency.value=f;o2.type='sine';o2.frequency.value=f*2.002;
  lp.type='lowpass';lp.frequency.setValueAtTime(3200,t);lp.frequency.exponentialRampToValueAtTime(700,t+.6);const L=1.4;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.004);g.gain.exponentialRampToValueAtTime(.001,t+L);
  const g2=ac.createGain();g2.gain.value=.25;o.connect(lp);o2.connect(g2);g2.connect(lp);lp.connect(g);g.connect(d);o.start(t);o2.start(t);o.stop(t+L);o2.stop(t+L);},
 bx(ac,d,t,f,du,v){const o=ac.createOscillator(),lp=ac.createBiquadFilter();o.type='triangle';o.frequency.value=f;lp.type='lowpass';lp.frequency.value=600;
  const g=ac.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.01);g.gain.exponentialRampToValueAtTime(v*.35,t+du*.8);g.gain.linearRampToValueAtTime(0,t+du+.05);
  o.connect(lp);lp.connect(g);g.connect(d);o.start(t);o.stop(t+du+.08);},
 tb(ac,d,t,n,du,v){const forte=n==='K',o=ac.createOscillator(),g=ac.createGain();o.type='sine';o.frequency.setValueAtTime(forte?130:190,t);o.frequency.exponentialRampToValueAtTime(forte?55:90,t+.14);
  const vv=v*(forte?1:.35);g.gain.setValueAtTime(vv,t);g.gain.exponentialRampToValueAtTime(.001,t+(forte?.32:.14));o.connect(g);g.connect(d);o.start(t);o.stop(t+.35);
  const nb=ac.createBufferSource(),b=ac.createBuffer(1,ac.sampleRate*.05|0,ac.sampleRate),c=b.getChannelData(0);for(let i=0;i<c.length;i++)c[i]=(Math.random()*2-1)*(1-i/c.length);
  nb.buffer=b;const bp=ac.createBiquadFilter();bp.type='bandpass';bp.frequency.value=forte?900:1800;const ng=ac.createGain();ng.gain.value=vv*.25;nb.connect(bp);bp.connect(ng);ng.connect(d);nb.start(t);}};
function eco(ac){const c=ac.createConvolver(),n=ac.sampleRate*1.8|0,b=ac.createBuffer(2,n,ac.sampleRate);let s=7;const r=()=>(s=(s*16807)%2147483647)/2147483647*2-1;
 for(let ch=0;ch<2;ch++){const x=b.getChannelData(ch);for(let i=0;i<n;i++)x[i]=r()*Math.pow(1-i/n,3);}c.buffer=b;return c;}
// toca o passo i do tema T no instante t (usado ao vivo e pela prévia)
function tocaPasso(ac,d,T,i,t){const sp=60/T.bpm/T.passo,evs=T.ev[i%T.len];if(!evs)return;
 for(const [ins,n,k] of evs){const v=MUSV[ins]*(.88+Math.random()*.24);if(ins==='tb')MUSI.tb(ac,d,t,n,sp,v);else{const f=nFreq(n);if(f)MUSI[ins](ac,d,t,f,k*sp*.95,v);}}}
// liga as saídas: tudo → mistura (com eco) → volume do tema (para trocar de música) → volume geral
function mesa(ac,out){const mix=ac.createGain(),ec=eco(ac),wet=ac.createGain();wet.gain.value=.22;mix.connect(out);mix.connect(ec);ec.connect(wet);wet.connect(out);return mix;}
// ---- ao vivo ----
const MUS={ac:null,master:null,tocando:null,ger:null,mix:null,passo:0,prox:0,tm:0};
function somVol(){return SOM.on?SOM.vol*.55:0;}
function somCria(){if(MUS.ac)return true;const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;
 try{MUS.ac=new AC();MUS.master=MUS.ac.createGain();MUS.master.gain.value=somVol();MUS.master.connect(MUS.ac.destination);}catch(e){MUS.ac=null;return false;}
 MUS.tm=setInterval(somTick,40);return true;}
function somTick(){const ac=MUS.ac;if(!ac||!MUS.tocando||ac.state!=='running')return;const T=TEMAS[MUS.tocando],sp=60/T.bpm/T.passo;
 if(MUS.prox<ac.currentTime)MUS.prox=ac.currentTime+.05;while(MUS.prox<ac.currentTime+.2){tocaPasso(ac,MUS.mix,T,MUS.passo,MUS.prox);MUS.passo=(MUS.passo+1)%T.len;MUS.prox+=sp;}}
// troca a música para o tema k (ou silêncio), sumindo a antiga em 1,5 s
function somTema(k){if(!MUS.ac){MUS.quer=k;return;}if(k===MUS.tocando)return;const ac=MUS.ac,t=ac.currentTime;
 if(MUS.ger){const g=MUS.ger;g.gain.cancelScheduledValues(t);g.gain.setValueAtTime(g.gain.value,t);g.gain.linearRampToValueAtTime(0,t+1.5);setTimeout(()=>g.disconnect(),1700);}
 MUS.tocando=k;MUS.ger=null;if(!k)return;const g=ac.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(1,t+2);g.connect(MUS.master);
 MUS.ger=g;MUS.mix=mesa(ac,g);MUS.passo=0;MUS.prox=t+.1;}
function somMapa(){const k=P&&!P.dead?temaDe(CUR):null;MUS.quer=k;if(MUS.ac)somTema(k);}
function somToque(){if(!SOM.on||!somCria())return;if(MUS.ac.state==='suspended')MUS.ac.resume();somTema(MUS.quer===undefined?temaDe(CUR):MUS.quer);}
function somSalva(){try{localStorage.setItem(SOMKEY,JSON.stringify({on:SOM.on,vol:SOM.vol}));}catch(e){}}
function setSom(on){SOM.on=on;somSalva();if(on)somToque();if(MUS.ac){const t=MUS.ac.currentTime;MUS.master.gain.cancelScheduledValues(t);MUS.master.gain.setValueAtTime(MUS.master.gain.value,t);MUS.master.gain.linearRampToValueAtTime(somVol(),t+.3);}somBtns();}
function setSomVol(v){SOM.vol=clamp(v,0,1);somSalva();if(MUS.ac)MUS.master.gain.setTargetAtTime(somVol(),MUS.ac.currentTime,.05);somBtns();}
function somBtns(){document.querySelectorAll('[data-som]').forEach(b=>b.classList.toggle('on',(b.dataset.som==='on')===SOM.on));const sb=$('somBtn');if(sb)sb.firstChild.textContent=SOM.on?'🔊':'🔇';
 const r=$('somVol');if(r)r.value=Math.round(SOM.vol*100);}
document.querySelectorAll('[data-som]').forEach(b=>b.onclick=()=>setSom(b.dataset.som==='on'));
if($('somVol'))$('somVol').oninput=e=>setSomVol(e.target.value/100);
if($('somBtn'))$('somBtn').onclick=()=>setSom(!SOM.on);
somBtns();
if(!/[?&]teste\b/.test(location.search)){addEventListener('pointerdown',somToque);addEventListener('keydown',somToque);}
document.addEventListener('visibilitychange',()=>{if(!MUS.ac)return;if(document.hidden)MUS.ac.suspend();else if(SOM.on)MUS.ac.resume();});
// a troca de mapa avisa a música
{const sw=switchMapNow;switchMapNow=function(id,from){const r=sw.apply(this,arguments);somMapa();return r;};}
// ---- prévia: grava os segundos pedidos do tema num OfflineAudioContext (usado pelo teste e para gerar o arquivo de prévia) ----
function somGrava(k,seg,sr=44100){const T=TEMAS[k],ac=new OfflineAudioContext(2,sr*seg|0,sr),out=ac.createGain();out.gain.value=.55;out.connect(ac.destination);
 const mix=mesa(ac,out),sp=60/T.bpm/T.passo;for(let i=0,t=.05;t<seg-.1;i++,t+=sp)tocaPasso(ac,mix,T,i,t);return ac.startRendering();}

// Ecos de Valdoria — clima de cartão-postal (etapa 3 do guia "Deixar o visual mais atrativo", 28/12/2026)
// 1) cor por região e hora: um filtro CSS no canvas (saturação, contraste, brilho e um toque de sépia), que segue a fase do dia
//    da 47 (mais quente e saturado no amanhecer e no entardecer, mais apagado de noite). Só no visual novo e fora do modo leve.
// 2) raios de sol: faixas diagonais claras na floresta, no pinhal, na serra e em Arcádia, no amanhecer.
// 3) troca de mapa: a tela de carregamento abre num círculo a partir do herói e fecha de volta nele no mapa novo (iris).
// 4) câmera que olha um pouco à frente do herói, para onde ele anda.
// GRADE[tema] = [saturação, contraste, brilho, sépia]: é o "tom" de cada região (para ajustar depois da prancha).
const GRADE={0:[1.08,1.04,1,0],1:[1.14,1.05,1,0],2:[.9,1.07,.98,.04],3:[.92,1.05,1,.08],4:[1.1,1.08,.98,0],5:[1.03,1.05,1.01,0],
 6:[1.1,1.04,1,.02],7:[1.04,1.08,1,0],8:[1.06,1.03,1,.03],10:[1.05,1.04,1,0],11:[1.1,1.05,1,.05],12:[1.04,1.08,1,.04],13:[1.12,1.03,1.01,0],
 14:[.96,1.06,1.02,0],15:[1.06,1.08,1,0],16:[1.06,1.08,1,0],17:[1.04,1.07,1,0]};
const RAIOS={1:1,5:.7,6:1}; // regiões com raios de sol de manhã (e Arcádia, pela Torre)
let climaK='';
function climaFiltro(){const cv=$('cv');if(!cv)return '';const M=MAPS[CUR];
 if(!ARTE.on||QUAL.leve||!P){if(climaK!=='-'){climaK='-';cv.style.filter='';}return '';}
 const z=P.zone!=null?P.zone:M.theme,G=GRADE[z]||GRADE[M.theme]||[1,1,1,0],F=M.cave||M.dark||M.interior?{n:0,g:0}:diaFase();
 // ouro do amanhecer e do entardecer: mais saturado, contraste e sépia; noite: menos saturação
 const s=G[0]*(1+F.g*.18)*(1-F.n*.22),c=G[1]*(1+F.g*.04),b=G[2]*(1+F.g*.02),p=G[3]+F.g*.14,
  f=`saturate(${s.toFixed(2)}) contrast(${c.toFixed(2)}) brightness(${b.toFixed(2)}) sepia(${p.toFixed(2)})`;
 if(f!==climaK){climaK=f;cv.style.filter=f;}return f;}
// raios de sol: só no amanhecer (minuto 0 a 15 do ciclo), mais fortes no meio dele
function climaRaios(tt){const M=MAPS[CUR];if(!ARTE.on||!P||M.cave||M.dark||M.interior)return;
 const z=P.zone!=null?P.zone:M.theme,k=RAIOS[z]||(CUR==='arcadia'?.8:0);if(!k)return;const F=diaFase(),a=k*sstep(0,3,F.m)*(1-sstep(11,15,F.m))*(1-F.n);if(a<.02)return;
 const n=QUAL.leve?3:6,w=VW,h=VH,dx=h*.55;ctx.save();ctx.globalCompositeOperation='lighter';
 for(let i=0;i<n;i++){const ph=(i*.61+.13)%1,x=((ph*1.4+tt*.006+CX*.0009)%1.4-.2)*w,lw=(30+((i*37)%5)*16)*S*.5,pu=.55+.45*Math.sin(tt*.4+i*2.1),
  g=ctx.createLinearGradient(0,0,0,h);g.addColorStop(0,`rgba(255,236,170,${.22*a*pu})`);g.addColorStop(.7,`rgba(255,226,160,${.08*a*pu})`);g.addColorStop(1,'rgba(255,226,160,0)');
  ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x+lw,0);ctx.lineTo(x+lw-dx,h);ctx.lineTo(x-dx,h);ctx.closePath();ctx.fill();}
 ctx.restore();}
const _clLuz=luzTela;luzTela=function(sx,sy,tt){_clLuz(sx,sy,tt);climaFiltro();climaRaios(tt||0);};
// troca de mapa em círculo: --ix/--iy é onde o herói está na tela; a classe 'iris' troca o esmaecer pelo recorte (css)
function irisPos(){const L=$('loading'),cv=$('cv');if(!L||!P||!cv)return;const r=cv.getBoundingClientRect(),vw=VW/S,vh=VH/S,MW=W*TILE,MH=H*TILE,cx=vw>=MW?(MW-vw)/2:clamp(P.x-vw/2,0,MW-vw),cy=vh>=MH?(MH-vh)/2:clamp(P.y-8-vh/2,0,MH-vh),x=(P.x-cx)*S,y=(P.y-10-cy)*S; // onde a câmera vai estar
 L.style.setProperty('--ix',Math.round(r.left+x)+'px');L.style.setProperty('--iy',Math.round(r.top+y)+'px');}
const _clChange=changeMap;changeMap=function(id,from){const L=$('loading'),ok=!loading&&MAPS[id];if(ok&&L){irisPos();L.classList.add('iris','ini');}
 _clChange(id,from);if(ok&&L){void L.offsetWidth;requestAnimationFrame(()=>L.classList.remove('ini'));
}};
// no mapa novo, o círculo fecha de volta onde o herói chegou (a classe fica até a próxima troca; escondida, não faz nada)
const _clSw=switchMapNow;switchMapNow=function(id,from){const r=_clSw(id,from),L=$('loading');if(L&&L.classList.contains('iris'))irisPos();return r;};
// câmera: um pouco à frente do herói (até 18 px na direção em que anda), chegando devagar
const CAMLA={x:0,y:0,px:null,py:null};
const _clUpd=update;update=function(dt){_clUpd(dt);if(!P||!dt)return;
 if(CAMLA.px==null||Math.abs(P.x-CAMLA.px)+Math.abs(P.y-CAMLA.py)>64){CAMLA.px=P.x;CAMLA.py=P.y;CAMLA.x=CAMLA.y=0;return;}
 const vx=(P.x-CAMLA.px)/dt,vy=(P.y-CAMLA.py)/dt,v=Math.hypot(vx,vy),k=Math.min(1,dt*2.2),tx=v>8?vx/v*18:0,ty=v>8?vy/v*12:0;
 CAMLA.x+=(tx-CAMLA.x)*k;CAMLA.y+=(ty-CAMLA.y)*k;CAMLA.px=P.x;CAMLA.py=P.y;};

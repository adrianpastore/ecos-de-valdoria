// ================== BORDA DE LEITURA NOS MONSTROS (29/12/2026, etapa 5 do guia "Deixar o visual mais atrativo") ==================
// A prancha da etapa 5 (previas/leitura/) mostrou que o chão não está agitado: o que atrapalha é o monstro ter o mesmo claro e
// escuro do chão (geleia na grama, aranha no Covil, os monstros do Arquivo e da Mina). Com o visual novo, cada monstro ganha uma
// borda de 1 pixel do desenho por fora do contorno, do lado oposto ao chão: clara no chão escuro e nas masmorras, escura na neve
// e na areia. Só monstros e chefes (não o herói nem a gente das cidades), nunca o Mímico disfarçado nem o quadro do golpe sofrido.
// O artDraw do 39 chama bordaLeit antes de desenhar; a borda de cada quadro é feita uma vez e guardada (BORDA.c).
const BORDA={c:new Map(),fd:null,fg:-1,CL:[255,244,222],ES:[27,19,32]};
// o claro do chão (0 a 1) debaixo do monstro, lido do mapa antigo (as mesmas cores-base do chão novo)
function bordaChao(x,y){if(BORDA.fg!==MAPGEN){BORDA.fd=mapC.getContext('2d').getImageData(0,0,MW,MH).data;BORDA.fg=MAPGEN;}
 x=clamp(x|0,0,MW-1);y=clamp(y|0,0,MH-1);const d=BORDA.fd,q=(y*MW+x)*4;return (d[q]*.3+d[q+1]*.59+d[q+2]*.11)/255;}
// o anel em volta do desenho (8 vizinhos), numa tela 2 pixels maior, na cor pedida
function bordaImg(a,i,clara){const k=a.g+'|'+a.x+'|'+a.y+'|'+i+(clara?'c':'e');let c=BORDA.c.get(k);if(c)return c;
 const q=arteQuadro(a,i,false);if(!q)return null;const w=a.w,h=a.h,W2=w+2,H2=h+2,s=q.getContext('2d').getImageData(0,0,w,h).data;
 c=cnv(W2,H2);const x=c.getContext('2d'),im=x.createImageData(W2,H2),o=im.data,cor=clara?BORDA.CL:BORDA.ES,A=(X,Y)=>X>=0&&Y>=0&&X<w&&Y<h&&s[(Y*w+X)*4+3]>40;
 for(let Y=0;Y<H2;Y++)for(let X=0;X<W2;X++){const sx=X-1,sy=Y-1;if(A(sx,sy))continue;let v=false;
  for(let dy=-1;dy<=1&&!v;dy++)for(let dx=-1;dx<=1;dx++)if(A(sx+dx,sy+dy)){v=true;break;}
  if(v){const p=(Y*W2+X)*4;o[p]=cor[0];o[p+1]=cor[1];o[p+2]=cor[2];o[p+3]=255;}}
 x.putImageData(im,0,0);if(BORDA.c.size>700)BORDA.c.clear();BORDA.c.set(k,c);return c;}
// quem ganha borda e de que cor: masmorra escura sempre clara; fora dela, pelo chão (à noite o chão escurece e a borda clareia)
function bordaDe(e){if(!e||e===P||!e.maxHp||!e.d||e.disguise||e.hp<=0)return null;const M=MAPS[CUR];if(M.dark)return {c:1,a:.85};
 const F=typeof diaFase==='function'&&!M.cave&&!M.interior?diaFase():{n:0},l=bordaChao(e.x,e.y+2)*(1-.6*(F.n||0));
 return l<.62?{c:1,a:.75}:{c:0,a:.8};}
function bordaLeit(a,i,X,Y,w,h){const b=bordaDe(ART_E);if(!b)return;const img=bordaImg(a,i,b.c);if(!img)return;
 const kx=w/a.w,ky=h/a.h;ctx.globalAlpha=b.a;ctx.drawImage(img,X-kx,Y-ky,w+2*kx,h+2*ky);ctx.globalAlpha=1;}

// Ecos de Valdoria — Cenário vivo (24/12/2026, passo 5 do plano do Blender)
'use strict';
// Três coisas pequenas que deixam o mapa respirando, nos dois visuais:
//  • árvores e palmeiras balançam com o vento (a copa anda, o pé fica parado; vivoArvore, chamada pelo render do 99 no lugar do drawS);
//    cada uma no seu ritmo (pela posição), com rajadas de vez em quando que passam pelo mapa como uma onda;
//  • a água brilha: riscos de luz que correm devagar sobre os tiles de água à vista (vivoAgua, logo depois do chão);
//  • as chaminés soltam fumaça (vivoFumo, depois de tudo o que fica em pé). A chaminé de cada casa é achada sozinha no desenho
//    (o ponto mais alto do lado direito do telhado, vivoChamine); casas sem chaminé ficam em VIVO_SEM. A ferraria solta mais.
// As chamas dos lampiões e braseiros já tremem à noite (fl, no noiteTela do 47). Modo leve (18): sem o balanço e com metade da fumaça.
const VIVO={fumo:[],cham:{},t:0};
const VIVO_SEM=/^(deserto|guilda4|arcCasa|ferrariaA)/,VIVO_ARV=/^(tree|palma)/,VIVO_FORJA=/^ferraria/;
const vivoT=()=>performance.now()/1000;
// vento: um balanço lento de cada árvore mais uma rajada que atravessa o mapa de oeste para leste
function vivoVento(x,y,t){const raj=Math.max(0,Math.sin(t*.35-x*.004))**6;return Math.sin(t*1.5+x*.05+y*.031)*.022+Math.sin(t*2.7+y*.07)*.008+raj*.05*(1+Math.sin(t*5+x*.1)*.3);}
function vivoArvore(o){if(!VIVO_ARV.test(o.spr)||QUAL.leve){drawS(o.spr,o.px,o.py);return;}
 const k=vivoVento(o.px,o.py,vivoT());ctx.save();ctx.transform(1,0,-k,1,k*o.py,0);drawS(o.spr,o.px,o.py);ctx.restore();}
// água: dois riscos de luz por tile, cada um no seu tempo
function vivoAgua(x0,y0,x1,y1){const t=vivoT(),tx0=Math.max(0,Math.floor(x0/TILE)),ty0=Math.max(0,Math.floor(y0/TILE)),tx1=Math.min(W-1,Math.floor(x1/TILE)),ty1=Math.min(H-1,Math.floor(y1/TILE));
 ctx.fillStyle='#e8f8ff';
 for(let ty=ty0;ty<=ty1;ty++)for(let tx=tx0;tx<=tx1;tx++){const i=ty*W+tx;if(ground[i]!==G.WATER)continue;
  for(let k=0;k<2;k++){const h=(i*7919+k*104729)%997,f=(t*.18+h/997)%1,a=Math.sin(f*Math.PI);if(a<.15)continue;
   ctx.globalAlpha=a*.32;ctx.fillRect(tx*TILE+((h%11)+f*6)%14,ty*TILE+3+(h%9)+k*3,2+(h%3),1);}}
 ctx.globalAlpha=1;}
// chaminé: o ponto mais alto do telhado no lado direito do desenho (procurado uma vez por desenho e visual)
function vivoChamine(o){const key=o.spr+(ARTE.on?'n':'v');if(key in VIVO.cham)return VIVO.cham[key];let r=null;
 const a=ARTE.on&&ARTE.spr[o.spr];let im=null,k=1,pe=0;
 if(a){if(!arteOk(a.g))return null;im=arteQuadro(a,0,false);k=1/(a.base||1)/2;pe=a.pe/(a.base||1);}else if(SPR[o.spr])im=SPR[o.spr].n;
 if(im){const w=im.width,h=im.height,d=im.getContext('2d').getImageData(0,0,w,h).data;
  for(let y=0;y<h&&!r;y++)for(let x=Math.floor(w*.62);x<Math.floor(w*.95);x++)if(d[(y*w+x)*4+3]>100){r=[(x-w/2)*k,pe-(h-y)*k];break;}}
 return VIVO.cham[key]=r;}
// fumaça: nasce nas chaminés à vista, sobe torta com o vento, cresce e some
function vivoFumo(dt,inView){if(!dt)return;const t=vivoT(),M=MAPS[CUR],F=VIVO.fumo,leve=QUAL.leve;
 if(!M.interior&&!M.cave)for(const o of vivoCasas()){if(!inView(o.px,o.py,80))continue;
  const c=vivoChamine(o);if(!c)continue;const forja=VIVO_FORJA.test(o.spr),taxa=(forja?5:2.2)*(leve?.5:1);
  if(R()<taxa*dt)F.push({x:o.px+c[0]+rf(-1,1),y:o.py+c[1]-1,vx:rf(1.5,4),vy:rf(-8,-5.5),t:0,max:rf(2.6,3.6),r:rf(2,2.8),g:forja?70:150});}
 if(F.length>140)F.splice(0,F.length-140);
 for(let i=F.length-1;i>=0;i--){const p=F[i];p.t+=dt;if(p.t>=p.max){F.splice(i,1);continue;}p.x+=(p.vx+vivoVento(p.x,p.y,t)*120)*dt;p.y+=p.vy*dt;p.vy*=1-dt*.15;
  const f=p.t/p.max,r=p.r+f*6;ctx.globalAlpha=(f<.08?f/.08:1-f)*.7;ctx.fillStyle=`rgb(${p.g+30},${p.g+30},${p.g+38})`;ctx.beginPath();ctx.arc(p.x,p.y,r,0,6.29);ctx.fill();
  ctx.globalAlpha*=.6;ctx.fillStyle=`rgb(${p.g+70},${p.g+70},${p.g+76})`;ctx.beginPath();ctx.arc(p.x-r*.3,p.y-r*.3,r*.6,0,6.29);ctx.fill();}
 ctx.globalAlpha=1;}
// as casas do mapa atual com chaminé (as de todas as listas houses dos mapas), guardadas por geração do mapa
let VIVO_CASAS=null;
function vivoCasas(){if(VIVO.gen===MAPGEN&&VIVO.cur===CUR)return VIVO.lista;VIVO.gen=MAPGEN;VIVO.cur=CUR;VIVO.fumo.length=0;
 if(!VIVO_CASAS){VIVO_CASAS=new Set();for(const id in MAPS)for(const h of MAPS[id].houses||[])if(!VIVO_SEM.test(h[2]))VIVO_CASAS.add(h[2]);}
 VIVO.lista=[];for(const r of objRows)for(const o of r)if(VIVO_CASAS.has(o.spr))VIVO.lista.push(o);return VIVO.lista;}

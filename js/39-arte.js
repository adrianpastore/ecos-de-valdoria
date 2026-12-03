// Ecos de Valdoria — Visual novo (Blender), decidido pelo dono em 03/12/2026
'use strict';
// Os desenhos novos são modelados no Blender (roteiros em arte/), renderizados com o dobro de detalhe e guardados
// em folhas de imagens dentro de img/arte/*.js (PNG em base64: abre com dois cliques em file:// e não "suja" o canvas).
// Cada folha chama ARTE.grupo(nome, imagem, {sprite: {w,h,pe,base,d,f,x,y,c}}):
//   w,h = tamanho de um quadro (pixels do dobro de detalhe), pe = pixels do mundo entre os pés e a borda de baixo,
//   base = escala do MDEF em que o desenho foi medido, d = direções (1 ou 8), f = quadros (1 ou 5: parado + 4 andando),
//   x,y = canto da primeira célula na folha, c = colunas por linha (quadro i = direção*f + passo).
// Por enquanto o visual novo é uma opção (ajuda ❓ → Visual), guardada no aparelho em valdoria_arte; ?arte liga só na hora.
// Se faltar o desenho novo de alguma coisa, o drawS (99) usa o desenho antigo do SPR, então nada some.
const AKEY='valdoria_arte',ARTE_DIRS=['S','SE','E','NE','N','NO','O','SO'];
let artePref='antigo';try{artePref=localStorage.getItem(AKEY)||'antigo';}catch(e){}
const ARTE={on:artePref==='novo'||/[?&]arte\b/.test(location.search),spr:{},img:{},cache:{},
 grupo(g,url,defs){const im=new Image();im.src=url;ARTE.img[g]=im;for(const k in defs)ARTE.spr[k]=Object.assign({g},defs[k]);}};
let ART_E=null; // entidade sendo desenhada agora (o render do 99 marca antes de cada drawS)
function setArte(p){artePref=p;try{localStorage.setItem(AKEY,p);}catch(e){}ARTE.on=p==='novo';arteBtns();}
function arteBtns(){document.querySelectorAll('[data-arte]').forEach(b=>b.classList.toggle('on',b.dataset.arte===(ARTE.on?'novo':'antigo')));}
document.querySelectorAll('[data-arte]').forEach(b=>b.onclick=()=>setArte(b.dataset.arte));arteBtns();
// direção (0 = sul/frente … 2 = leste … 6 = oeste) pelo movimento da entidade; parada, mantém a última
function arteDir(o,face){if(!o)return face<0?6:2;
 const lx=o._ax,ly=o._ay;o._ax=o.x;o._ay=o.y;
 if(lx!==undefined){const dx=o.x-lx,dy=o.y-ly;if(dx*dx+dy*dy>.04)o._ad=(Math.round(Math.atan2(dx,dy)/(Math.PI/4))+8)%8;}
 if(o._ad===undefined)o._ad=face<0?7:1;
 return o._ad;}
// um quadro recortado (e a versão branca, para o piscar de dano), guardado depois do primeiro uso
function arteOk(g){const im=ARTE.img[g];return !!(im&&im.complete&&im.naturalWidth);}
function arteQuadro(a,i,white){const k=a.g+'|'+a.x+'|'+a.y+'|'+i+(white?'w':'');let c=ARTE.cache[k];if(c)return c;
 const im=ARTE.img[a.g];if(!arteOk(a.g))return null;c=cnv(a.w,a.h);
 c.getContext('2d').drawImage(im,a.x+(i%a.c)*a.w,a.y+Math.floor(i/a.c)*a.h,a.w,a.h,0,0,a.w,a.h);
 if(white)c=whiteC(c);return ARTE.cache[k]=c;}
// chamado no começo do drawS (99): devolve true se desenhou com o visual novo
function artDraw(name,x,y,face,sc,white,sy){const a=ARTE.spr[name];if(!a||!arteOk(a.g))return false;
 const e=ART_E,o=e&&e.x!==undefined&&(e.type===name||e.disguise===name||(name==='hero'&&e===P))?e:null,d=a.d>1?arteDir(o,face):0;
 const step=a.f>1&&o&&o.moving?1+Math.floor((o.animT||0)*8)%4:0,i=d*a.f+Math.min(step,a.f-1);
 const img=arteQuadro(a,i,white);if(!img)return false;
 const k=(sc||1)/(a.base||1)/2,w=a.w*k,h=a.h*k*(sy||1);
 ctx.drawImage(img,Math.round(x-w/2),Math.round(y+a.pe*(sc||1)/(a.base||1)-h),Math.round(w),Math.round(h));return true;}

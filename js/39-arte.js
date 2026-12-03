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
function arteOk(g){const im=ARTE.img[g];return !!(im&&(im instanceof HTMLCanvasElement||im.complete&&im.naturalWidth));}
function arteQuadro(a,i,white){const k=a.g+'|'+a.x+'|'+a.y+'|'+i+(white?'w':'');let c=ARTE.cache[k];if(c)return c;
 const im=ARTE.img[a.g];if(!arteOk(a.g))return null;c=cnv(a.w,a.h);
 c.getContext('2d').drawImage(im,a.x+(i%a.c)*a.w,a.y+Math.floor(i/a.c)*a.h,a.w,a.h,0,0,a.w,a.h);
 if(white)c=whiteC(c);return ARTE.cache[k]=c;}
// chamado no começo do drawS (99): devolve true se desenhou com o visual novo
function artDraw(name,x,y,face,sc,white,sy){if(name==='hero'&&!arteHeroi())return false;const a=ARTE.spr[name];if(!a||!arteOk(a.g))return false;
 const e=ART_E,o=e&&e.x!==undefined&&(e.type===name||e.disguise===name||(name==='hero'&&e===P))?e:null,d=a.d>1?arteDir(o,face):0;
 const step=a.f>1&&o&&o.moving?1+Math.floor((o.animT||0)*8)%4:0,i=d*a.f+Math.min(step,a.f-1);
 const img=arteQuadro(a,i,white);if(!img)return false;
 const k=(sc||1)/(a.base||1)/2,w=a.w*k,h=a.h*k*(sy||1);
 ctx.drawImage(img,Math.round(x-w/2),Math.round(y+a.pe*(sc||1)/(a.base||1)-h),Math.round(w),Math.round(h));return true;}
// ================== HERÓI EM CAMADAS (etapa 1) ==================
// Cada classe tem uma folha (img/arte/herois_<classe>.js) com o corpo e cada peça em 8 direções × 5 quadros, renderizados
// com o corpo escondendo o que fica atrás dele. Aqui as camadas são empilhadas na hora (corpo, botas, peito, elmo, arma;
// a arma vai logo depois do corpo nas direções em que fica atrás dele, 'tr'), e as cores-chave viram as da raridade.
ARTE.cam={};ARTE.heroKey='';
ARTE.camadas=function(g,url,info,defs){const im=new Image();im.src=url;ARTE.img[g]=im;for(const k in defs)ARTE.cam[k]=Object.assign({g},info,defs[k]);};
const arteHex=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
const arteMix=(c,t,f)=>c.map((v,i)=>Math.round(v+(t[i]-v)*f));
// chave da camada de uma peça vestida
function arteCamKey(slot,it){if(slot==='arma')return 'arma:'+it.cls+':'+weapKind(it);const k=armKind(it);
 return slot+':'+(k>=4?'L':slot==='botas'?'any':CSTYLE[it.cls])+':'+(k>=4?k-4:k);}
// a camada inteira (40 quadros) já pintada com a raridade da peça
function arteCamada(key,pal){const a=ARTE.cam[key];if(!a||!arteOk(a.g))return null;const ck='cam|'+key+'|'+(pal?[pal.A,pal.a,pal.l,pal.g,pal.o].join():'');
 let c=ARTE.cache[ck];if(c)return c;c=cnv(a.w*a.c,a.h*8);const x=c.getContext('2d');x.drawImage(ARTE.img[a.g],a.x,a.y,c.width,c.height,0,0,c.width,c.height);
 if(pal){const g=arteHex(pal.g),o=arteHex(pal.o),K0=[0,0,0],K1=[255,255,255];
  const M={10:arteHex(pal.A),11:arteHex(pal.a),12:arteHex(pal.l),20:arteMix(g,K0,.3),21:g,22:arteMix(g,K1,.45),30:arteMix(o,K0,.35),31:o,32:arteMix(o,K1,.55)};
  const d=x.getImageData(0,0,c.width,c.height),p=d.data;
  for(let i=0;i<p.length;i+=4)if(p[i]===255&&p[i+1]===0&&p[i+3]){const m=M[p[i+2]];if(m){p[i]=m[0];p[i+1]=m[1];p[i+2]=m[2];}}x.putImageData(d,0,0);}
 return ARTE.cache[ck]=c;}
// monta a folha do herói com o equipamento atual (só quando o equipamento muda); false = usa o desenho antigo
function arteHeroi(){if(!P)return false;const k=lookKey;if(ARTE.heroKey===k)return !!ARTE.spr.hero;ARTE.heroKey=k;delete ARTE.spr.hero;
 const corpo=arteCamada('corpo:'+P.cls,null);if(!corpo)return false;const L=[];
 for(const slot of['botas','peito','elmo','arma']){const it=P.equip[slot];if(!it)continue;const key=arteCamKey(slot,it);if(!ARTE.cam[key])return false;
  const pal=slot==='arma'?weapPal(it,weapArt(it)):armPal(it,armArt(it)),c=arteCamada(key,pal);if(!c)return false;L.push([slot,c,ARTE.cam[key]]);}
 const a=ARTE.cam['corpo:'+P.cls],out=cnv(a.w*a.c,a.h*8),x=out.getContext('2d');
 for(let d=0;d<8;d++){const sy=d*a.h,ord=[corpo];const arma=L.find(l=>l[0]==='arma');
  if(arma&&arma[2].tr&&arma[2].tr[d])ord.push(arma[1]);for(const l of L)if(l[0]!=='arma')ord.push(l[1]);if(arma&&!(arma[2].tr&&arma[2].tr[d]))ord.push(arma[1]);
  for(const c of ord)x.drawImage(c,0,sy,out.width,a.h,0,sy,out.width,a.h);}
 for(const ck in ARTE.cache)if(ck.startsWith('heroi|'))delete ARTE.cache[ck];
 ARTE.img.heroi=out;ARTE.spr.hero={g:'heroi',w:a.w,h:a.h,pe:a.pe,base:1,d:8,f:5,x:0,y:0,c:a.c};return true;}

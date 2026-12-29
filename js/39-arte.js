// Ecos de Valdoria — Visual novo (Blender), decidido pelo dono em 03/12/2026
'use strict';
// Os desenhos novos são modelados no Blender (roteiros em arte/), renderizados com o dobro de detalhe e guardados
// em folhas de imagens dentro de img/arte/*.js (PNG em base64: abre com dois cliques em file:// e não "suja" o canvas).
// Cada folha chama ARTE.grupo(nome, imagem, {sprite: {w,h,pe,base,d,f,x,y,c}}):
//   w,h = tamanho de um quadro (pixels do dobro de detalhe), pe = pixels do mundo entre os pés e a borda de baixo,
//   base = escala do MDEF em que o desenho foi medido, d = direções (1 ou 8), f = quadros (1 ou 5: parado + 4 andando),
//   x,y = canto da primeira célula na folha, c = colunas por linha (quadro i = direção*f + passo).
// Desde 08/12/2026 o visual novo é o padrão; o clássico continua como opção (⚙ Configurações → Visual), guardada no aparelho em valdoria_arte.
// ?arte liga o novo só na hora e ?classico liga o clássico só na hora (usado pelo teste de fumaça).
// Se faltar o desenho novo de alguma coisa, o drawS (99) usa o desenho antigo do SPR, então nada some.
const AKEY='valdoria_arte',ARTE_DIRS=['S','SE','E','NE','N','NO','O','SO'];
let artePref='novo';try{artePref=localStorage.getItem(AKEY)||'novo';}catch(e){}
const ARTE={on:/[?&]classico\b/.test(location.search)?false:artePref==='novo'||/[?&]arte\b/.test(location.search),spr:{},img:{},cache:{},
 grupo(g,url,defs){const im=new Image();im.src=url;ARTE.img[g]=im;for(const k in defs)ARTE.spr[k]=Object.assign({g},defs[k]);}};
let ART_E=null,ART_A=null; // entidade sendo desenhada agora e a ação dela (a1, a2, h, d1, d2; 44), marcadas pelo render do 99 antes de cada drawS
const ARTE_AQ={a1:5,a2:6,h:7,d1:8,d2:9,s:10}; // quadro de cada ação nas folhas com 10 ou 11 quadros por direção (arte/modelos/acoes.py; s = rastro do golpe, 60)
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
 const step=ART_A&&a.f>=10?ARTE_AQ[ART_A==='s'&&a.f<11?'a2':ART_A]:a.f>1&&o&&o.moving?1+Math.floor((o.animT||0)*8)%4:0,i=a.npc?npcQuadro(name,x,y):arteResp(a,o,d*a.f+Math.min(step,a.f-1),step);
 const img=arteQuadro(a,i,white);if(!img)return false;
 const k=(sc||1)/(a.base||1)/2,w=a.w*k,h=a.h*k*(sy||1);
 const X=Math.round(x-w/2),Y=Math.round(y+a.pe*(sc||1)/(a.base||1)-h);if(!white&&ART_E&&ART_E.type===name)bordaLeit(a,i,X,Y,Math.round(w),Math.round(h)); // borda de leitura (59)
 ctx.drawImage(img,X,Y,Math.round(w),Math.round(h));
 if(REL.on&&!white&&relGr(a.g))REL.q.push({a,i,x:X,y:Y,w:Math.round(w),h:Math.round(h),m:ctx.getTransform()}); // relevo à noite (47)
 return true;}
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
// o cabelo comprido ou a barba da outra versão (54) vai entre o peitoral e o elmo
function arteHeroi(){if(!P)return false;const k=lookKey;if(ARTE.heroKey===k)return !!ARTE.spr.hero;ARTE.heroKey=k;delete ARTE.spr.hero;
 const ck0=heroCorpo(),corpo=arteCamada(ck0,null),hk=heroCabelo(),cab=hk&&arteCamada(hk,null);if(hk&&!cab)return false;if(!corpo)return false;const L=[];
 for(const slot of['botas','peito','elmo','arma']){const it=P.equip[slot];if(!it)continue;const key=arteCamKey(slot,it);if(!ARTE.cam[key])return false;
  const pal=slot==='arma'?weapPal(it,weapArt(it)):espPal(armPal(it,armArt(it)),slot),c=arteCamada(key,pal);if(!c)return false;L.push([slot,c,ARTE.cam[key]]);}
 const a=ARTE.cam[ck0],out=cnv(a.w*a.c,a.h*8),x=out.getContext('2d');
 for(let d=0;d<8;d++){const sy=d*a.h,ord=[corpo];const arma=L.find(l=>l[0]==='arma');
  if(arma&&arma[2].tr&&arma[2].tr[d])ord.push(arma[1]);let cp=!cab;for(const l of L)if(l[0]!=='arma'){if(l[0]==='elmo'&&!cp){ord.push(cab);cp=1;}ord.push(l[1]);}if(!cp)ord.push(cab);if(arma&&!(arma[2].tr&&arma[2].tr[d]))ord.push(arma[1]);
  for(const c of ord)x.drawImage(c,0,sy,out.width,a.h,0,sy,out.width,a.h);}
 for(const ck in ARTE.cache)if(ck.startsWith('heroi|'))delete ARTE.cache[ck];
 ARTE.img.heroi=out;ARTE.spr.hero={g:'heroi',w:a.w,h:a.h,pe:a.pe,base:1,d:8,f:a.f||5,x:0,y:0,c:a.c};return true;}
// retrato do HUD: com o visual novo, o herói de frente (com o equipamento) num quadro de até 34; sem ele, volta o desenho antigo (05).
// Chamado pelo hudExtra (04); só redesenha quando muda o equipamento ou o visual.
function arteRetrato(){const on=ARTE.on&&arteHeroi(),k=(on?'n':'v')+lookKey;if(ARTE.retK===k)return;const c=$('portrait'),old=ARTE.retK;ARTE.retK=k;
 if(!on){if(old&&old[0]==='n'&&SPR.hero){c.width=c.height=16;c.getContext('2d').drawImage(SPR.hero.n,HOX,HOY,16,16,0,0,16,16);}return;}
 const q=arteQuadro(ARTE.spr.hero,0,false);if(!q){ARTE.retK='';return;}const d=q.getContext('2d').getImageData(0,0,q.width,q.height).data;let x0=q.width,y0=q.height,x1=-1,y1=-1;
 for(let y=0;y<q.height;y++)for(let x=0;x<q.width;x++)if(d[(y*q.width+x)*4+3]>0){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
 if(x1<0)return;const h=y1-y0+1,S=Math.min(34,h+2),L=S,cx=(x0+x1+1)/2;c.width=c.height=S;const x=c.getContext('2d');x.imageSmoothingEnabled=false;
 x.drawImage(q,Math.round(cx-L/2),y0-1,L,L,0,0,S,S);} // em tamanho natural (o dobro de detalhe do antigo), do alto da cabeça para baixo
// ================== CHÃO COM O DOBRO DE DETALHE (etapa 3) ==================
// O chão continua pintado pelo genWorld (01) no mapC; aqui ele é ampliado 2× com bordas suavizadas (EPX: as diagonais
// ficam em degrau de meio pixel) e ganha grão fino e tufinhos na grama e pedrinhas na estrada, nas cores do próprio tema.
// Refeito só quando o mapa muda (MAPGEN); o render (99) desenha o mapC2 no lugar do mapC.
let mapC2=null,mapGen2=-1;
function arteChao(){if(mapGen2===MAPGEN&&mapC2)return mapC2;mapGen2=MAPGEN;
 const RF=typeof RUNAFX!=='undefined'&&RUNAFX&&RUNAFX.gen===MAPGEN?RUNAFX:null; // runas do chão (21): parte do chão sem elas, redesenhadas depois
 const s=(RF?RF.bak:mapC.getContext('2d').getImageData(0,0,MW,MH)).data,W2=MW*2,H2=MH*2;if(!mapC2)mapC2=cnv(W2,H2);
 const x2=mapC2.getContext('2d'),im=x2.createImageData(W2,H2),o=im.data,px=(x,y)=>{x=x<0?0:x>=MW?MW-1:x;y=y<0?0:y>=MH?MH-1:y;return (y*MW+x)*4;};
 const eq=(a,b)=>s[a]===s[b]&&s[a+1]===s[b+1]&&s[a+2]===s[b+2];let r=MAPGEN*9301+49297;const rnd=()=>(r=(r*1103515245+12345)&0x7fffffff)/0x7fffffff;
 const put=(X,Y,a)=>{const q=(Y*W2+X)*4;o[q]=s[a];o[q+1]=s[a+1];o[q+2]=s[a+2];o[q+3]=255;},setc=(X,Y,c)=>{const q=(Y*W2+X)*4;o[q]=c[0];o[q+1]=c[1];o[q+2]=c[2];};
 for(let y=0;y<MH;y++)for(let x=0;x<MW;x++){const P0=px(x,y),A=px(x,y-1),B=px(x+1,y),C=px(x-1,y),D=px(x,y+1);
  put(2*x,2*y,eq(C,A)&&!eq(C,D)&&!eq(A,B)?A:P0);put(2*x+1,2*y,eq(A,B)&&!eq(A,C)&&!eq(B,D)?B:P0);
  put(2*x,2*y+1,eq(D,C)&&!eq(D,B)&&!eq(C,A)?C:P0);put(2*x+1,2*y+1,eq(B,D)&&!eq(B,A)&&!eq(D,C)?D:P0);}
 // grão e tufos: só onde o chão é grama ou estrada (tipo do tile), nas cores do tema daquele tile
 for(let ty=0;ty<H;ty++)for(let tx=0;tx<W;tx++){const i=ty*W+tx,g=ground[i];if(g!==G.GRASS&&g!==G.PATH)continue;const z=zoneMap[i],gp=GPr[z],pc=PCr[z];if(!gp)continue;
  for(let k=0;k<(g===G.GRASS?22:8);k++){const X=tx*32+(rnd()*32|0),Y=ty*32+(rnd()*32|0),q=(Y*W2+X)*4;
   if(g===G.GRASS){let m=-1;for(let j=0;j<gp.length;j++)if(o[q]===gp[j][0]&&o[q+1]===gp[j][1]&&o[q+2]===gp[j][2])m=j;if(m<0)continue;
    const t=rnd();if(t<.82){setc(X,Y,gp[t<.25?2:m===0?1:0]);continue;}
    if(X<1||X>=W2-1||Y<2)continue;const dk=gp[2],lt=gp[3];setc(X,Y,dk);setc(X-1,Y-1,dk);setc(X+1,Y-1,dk);setc(rnd()<.5?X-1:X+1,Y-2,lt);}
   else{if(!pc)continue;let m=-1;for(let j=0;j<pc.length;j++)if(o[q]===pc[j][0]&&o[q+1]===pc[j][1]&&o[q+2]===pc[j][2])m=j;if(m<0)continue;setc(X,Y,pc[rnd()<.5?0:Math.min(pc.length-1,2)]);}}}
 if(ARTE.tex.grama)chaoNovo(s,o,W2,H2);
 x2.putImageData(im,0,0);if(RF)runas2x(x2,RF.ops);return mapC2;}
// runas e círculos mágicos no chão 2×: traço fino de 1 pixel (o dobro de detalhe), brilho em volta das acesas e um sulco escuro nas apagadas
function runas2x(x,ops){const d=(c,a,X,Y)=>{x.globalAlpha=a;x.fillStyle=c;x.fillRect(X,Y,1,1);};
 for(const o of ops){if(o[0]==='c'){const[,px,py,R]=o,PX=px*2,PY=py*2;
   for(const[r,c,a]of[[R*2+3,'#1e4a70',.55],[R*2+2,'#2a6a98',1],[R*2,'#4aa8d8',1],[R*2-1,'#9fe8ff',.45],[(R-9)*2+1,'#9fe8ff',.45],[(R-9)*2,'#4aa8d8',1],[(R-9)*2-1,'#2a6a98',.8]]){
    const n=Math.ceil(r*7);for(let k=0;k<n;k++){const t=k/n*6.2832;d(c,a,Math.round(PX+Math.cos(t)*r),Math.round(PY+Math.sin(t)*r*.8));}}
   const m=Math.max(6,Math.round(R/5))*2;for(let k=0;k<m;k+=2){const t=(k+1)/m*6.2832,r=(R-4.5)*2;const X=Math.round(PX+Math.cos(t)*r),Y=Math.round(PY+Math.sin(t)*r*.8); // losangos entre as runas
    d('#d8f8ff',1,X,Y);for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]])d('#6ad8ff',.8,X+a,Y+b);}
   continue;}
  const[,g,X0,Y0,c]=o,X=X0*2,Y=Y0*2,on=(i,j)=>g[j]&&g[j][i]==='#',acesa=c!=='#7a9ab8',L=[];
  for(let j=0;j<g.length;j++)for(let i=0;i<g[j].length;i++){if(!on(i,j))continue;L.push([2*i,2*j]);if(on(i+1,j))L.push([2*i+1,2*j]);if(on(i,j+1))L.push([2*i,2*j+1]);
   if(on(i+1,j+1)&&!on(i+1,j)&&!on(i,j+1))L.push([2*i+1,2*j+1]);if(on(i-1,j+1)&&!on(i-1,j)&&!on(i,j+1))L.push([2*i-1,2*j+1]);}
  const k=new Set(L.map(([a,b])=>a+','+b));
  if(acesa){for(const[a,b]of L)for(const[e,f]of[[1,0],[-1,0],[0,1],[0,-1]])if(!k.has((a+e)+','+(b+f)))d('#6ad8ff',.28,X+a+e,Y+b+f);}
  else for(const[a,b]of L)if(!k.has((a+1)+','+(b+1)))d('#4a4538',.45,X+a+1,Y+b+1);
  for(const[a,b]of L)d(acesa?(c==='#9fe8ff'?'#d8f8ff':'#8ae4ff'):'#8aa8c4',1,X+a,Y+b);}
 x.globalAlpha=1;}
// ================== ÍCONES DA BOLSA (etapa 5) ==================
// Com o visual novo, materiais e consumíveis aparecem na bolsa com o desenho novo (recortado, ampliado 2× e centrado num
// quadro de 64, como os ícones antigos); sem ele, ou antes da folha carregar, vale o ícone antigo (matIcon do 12, conIcon do 32).
function arteIcone(name){if(!ARTE.on)return null;const ck='ic|'+name;if(ARTE.cache[ck])return ARTE.cache[ck];
 const a=ARTE.spr[name];if(!a||!arteOk(a.g))return null;const q=arteQuadro(a,0,false);if(!q)return null;
 const d=q.getContext('2d').getImageData(0,0,q.width,q.height).data;let x0=q.width,y0=q.height,x1=-1,y1=-1;
 for(let y=0;y<q.height;y++)for(let x=0;x<q.width;x++)if(d[(y*q.width+x)*4+3]){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
 if(x1<0)return null;const w=x1-x0+1,h=y1-y0+1,k=Math.min(2,60/Math.max(w,h)),c=cnv(64,64),x=c.getContext('2d');x.imageSmoothingEnabled=false;
 x.drawImage(q,x0,y0,w,h,Math.round(32-w*k/2),Math.round(32-h*k/2),Math.round(w*k),Math.round(h*k));
 return ARTE.cache[ck]=c.toDataURL();}
// boneco da bolsa (99, renderBag): o herói de frente com o equipamento, inteiro, ampliado 3×
function arteBoneco(){if(!ARTE.on||!arteHeroi())return null;const ck='boneco|'+lookKey;if(ARTE.cache[ck])return ARTE.cache[ck];const q=arteQuadro(ARTE.spr.hero,0,false);if(!q)return null;
 const d=q.getContext('2d').getImageData(0,0,q.width,q.height).data;let x0=q.width,y0=q.height,x1=-1,y1=-1;
 for(let y=0;y<q.height;y++)for(let x=0;x<q.width;x++)if(d[(y*q.width+x)*4+3]>0){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
 if(x1<0)return null;const w=x1-x0+1,h=y1-y0+1,o=cnv(w*3,h*3),x=o.getContext('2d');x.imageSmoothingEnabled=false;x.drawImage(q,x0,y0,w,h,0,0,w*3,h*3);return ARTE.cache[ck]=o.toDataURL();}
// equipamento na bolsa (arma, elmo, peito, botas): a própria camada do herói, com as cores da raridade, na direção em que a peça
// aparece mais; recortada e ampliada por inteiro num quadro de 64. O anel não aparece no corpo: tem desenho próprio (arteAnel).
function arteEquipIcone(it){if(!ARTE.on||!it)return null;if(it.slot==='anel')return arteAnel(it);const key=arteCamKey(it.slot,it),a=ARTE.cam[key];if(!a)return null;
 const pal=it.slot==='arma'?weapPal(it,weapArt(it)):armPal(it,armArt(it)),ck='eic|'+key+'|'+[pal.A,pal.a,pal.l,pal.g,pal.o].join();if(ARTE.cache[ck])return ARTE.cache[ck];
 const c=arteCamada(key,pal);if(!c)return null;const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,W=c.width;let best=null;
 for(let r=0;r<8;r++){let n=0,x0=1e9,y0=1e9,x1=-1,y1=-1;for(let y=r*a.h;y<(r+1)*a.h;y++)for(let x=0;x<a.w;x++)if(d[(y*W+x)*4+3]>0){n++;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
  if(n&&(!best||n>best.n*1.15||(r===0&&n>=best.n*.85)))best={n,x0,y0,x1,y1};}
 if(!best)return null;const w=best.x1-best.x0+1,h=best.y1-best.y0+1,k=Math.max(1,Math.min(3,Math.floor(60/Math.max(w,h)))),o=cnv(64,64),x=o.getContext('2d');x.imageSmoothingEnabled=false;
 x.drawImage(c,best.x0,best.y0,w,h,Math.round(32-w*k/2),Math.round(32-h*k/2),w*k,h*k);return ARTE.cache[ck]=o.toDataURL();}
// anel na bolsa (10/12/2026): um desenho por anel-base e pelos 2 lendários (anel_0..5, pelo armKind do 05; folha construcoes_itens_aneis),
// com a pedra (cor-chave R_o) pintada na cor da raridade, como a gema das armas
function arteAnel(it){const k=armKind(it),n='anel_'+k,ck='anel|'+k+'|'+it.rar;if(ARTE.cache[ck])return ARTE.cache[ck];
 const a=ARTE.spr[n];if(!a||!arteOk(a.g))return null;const q=arteQuadro(a,0,false);if(!q)return null;const W=q.width,H=q.height,t=cnv(W,H),tx=t.getContext('2d');tx.drawImage(q,0,0);
 const d=tx.getImageData(0,0,W,H),p=d.data,o=arteHex(RARC[it.rar]),M={30:arteMix(o,[0,0,0],.35),31:o,32:arteMix(o,[255,255,255],.55)};let x0=W,y0=H,x1=-1,y1=-1;
 for(let i=0;i<p.length;i+=4){if(!p[i+3])continue;const j=i/4,x=j%W,y=(j-x)/W;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;
  if(p[i]===255&&p[i+1]===0){const m=M[p[i+2]];if(m){p[i]=m[0];p[i+1]=m[1];p[i+2]=m[2];}}}
 if(x1<0)return null;tx.putImageData(d,0,0);const w=x1-x0+1,h=y1-y0+1,s=Math.max(1,Math.min(3,Math.floor(60/Math.max(w,h)))),c=cnv(64,64),x=c.getContext('2d');x.imageSmoothingEnabled=false;
 x.drawImage(t,x0,y0,w,h,Math.round(32-w*s/2),Math.round(32-h*s/2),w*s,h*s);return ARTE.cache[ck]=c.toDataURL();}
// ================== CHÃO DE VERDADE (texturas do Blender) ==================
// arte/modelos/chao.py renderiza, visto de cima, pedaços de 4×4 tiles de grama, terra e água que se repetem sem emenda, guardando
// em cada pixel só um tom (0 a 5, do escuro ao claro; 6 em diante, flores e pedrinhas). Aqui o chão 2× troca a grama, a terra e a
// água do desenho antigo pela textura pintada com as cores do tema do lugar. Quem decide o que cada pixel é: a cor dele no desenho
// antigo (assim barrancos, pontes, cachoeiras, sombras de morro e runas continuam como estão). A divisa entre grama, terra e água
// fica ondulada (a cor é lida um pouco ao lado, com ruído), com espuma na beira da água e a terra molhada em volta.
// Vale nos temas de fora (CHAO_T); masmorras e interiores ficam com o chão de lajes e tábuas deles. Deserto usa areia e neve usa neve.
ARTE.tex={};const CHAO_T=new Set([0,1,2,3,4,5,6,11,13,14]);
ARTE.texturas=function(url,N,defs){const im=new Image();im.onload=()=>{const c=cnv(N,im.height),x=c.getContext('2d');x.drawImage(im,0,0);
 const d=x.getImageData(0,0,N,im.height).data;for(const k in defs){const t=new Uint8Array(N*N),y0=defs[k];for(let i=0;i<N*N;i++)t[i]=Math.round(d[((y0*N)+i)*4]/20);ARTE.tex[k]=t;}
 ARTE.texN=N;mapGen2=-1;};im.src=url;};
let CHAO_M=null;
// cor antiga -> o que ela é: tema | material<<8 (1 grama, 2 terra, 3 água) | alto (platô)<<11 | sombra<<12
function chaoMapa(){if(CHAO_M)return CHAO_M;const m=new Map(),key=c=>c[0]<<16|c[1]<<8|c[2],dk=(c,f)=>c.map(v=>v*f|0);
 for(const z of CHAO_T){const gp=GPr[z],pc=PCr[z],w=WCr[z];if(!gp)continue;const hi=gp[0].map((c,i)=>(c+gp[3][i]*3)>>2);
  for(const sh of[0,1]){const f=sh?.62:1;for(const c of gp)m.set(key(dk(c,f)),z|1<<8|sh<<12);m.set(key(dk(hi,f)),z|1<<8|1<<11|sh<<12);for(const c of pc)m.set(key(dk(c,f)),z|2<<8|sh<<12);}
  for(const c of w)m.set(key(c),z|3<<8);
  if(z<=1)for(const h of['#ffd84a','#ff6b8a','#ffffff','#b98cff','#ffe98a','#3a7a34'])m.set(key(hexRGB(h)),z|1<<8);} // flores e tufos antigos viram grama
 return CHAO_M=m;}
// tons de cada material no tema z
const CHAO_R={};function chaoRampa(z,mat){const k=z*4+mat;if(CHAO_R[k])return CHAO_R[k];const mix=(a,b,f)=>a.map((v,i)=>Math.round(v+(b[i]-v)*f)),K0=[20,16,24],K1=[255,255,255];
 const gp=GPr[z],pc=PCr[z],w=WCr[z],FX=['#ffd84a','#ff6b8a','#fff6e0','#7a7a74','#9a9a92','#bcbcb4'].map(hexRGB);let r;
 if(mat===1)r=[mix(gp[2],K0,.22),gp[2],gp[0],gp[1],gp[3],mix(gp[3],K1,.18),...FX];
 else if(mat===2)r=[mix(pc[1],K0,.3),pc[1],pc[0],pc[2],mix(pc[2],K1,.15),mix(pc[2],K1,.3),gp[0],gp[3]];
 else r=[mix(w[0],K0,.25),w[0],w[1],mix(w[1],w[2],.45),w[2],mix(w[2],K1,.6)];
 return CHAO_R[k]=r;}
function chaoNovo(s,o,W2,H2){const MP=chaoMapa(),N=ARTE.texN,T={1:ARTE.tex.grama,4:ARTE.tex.grama2,2:ARTE.tex.terra,3:ARTE.tex.agua,5:ARTE.tex.areia||ARTE.tex.grama2,6:ARTE.tex.neve||ARTE.tex.grama2};
 // ruído suave periódico para ondular as divisas (tabela 32×32, lida com interpolação)
 let sd=MAPGEN*7919+13;const rn=()=>(sd=(sd*1103515245+12345)&0x7fffffff)/0x7fffffff,NT=[new Float32Array(1024),new Float32Array(1024)];for(const t of NT)for(let i=0;i<1024;i++)t[i]=rn()-.5;
 const nz=(t,x,y)=>{const X=Math.floor(x),Y=Math.floor(y),fx=x-X,fy=y-Y,g=(a,b)=>t[((b&31)<<5)|(a&31)];const u=fx*fx*(3-2*fx),v=fy*fy*(3-2*fy);
  return (g(X,Y)*(1-u)+g(X+1,Y)*u)*(1-v)+(g(X,Y+1)*(1-u)+g(X+1,Y+1)*u)*v;};
 const info=(x,y)=>{x=x<0?0:x>=MW?MW-1:x;y=y<0?0:y>=MH?MH-1:y;const q=(y*MW+x)*4,v=MP.get(s[q]<<16|s[q+1]<<8|s[q+2]);return v===undefined?-1:v;};
 const MT=new Int32Array(W2*H2).fill(-1);
 for(let Y=0;Y<H2;Y++)for(let X=0;X<W2;X++){const x=X>>1,y=Y>>1,me=info(x,y);if(me<0)continue;
  const jx=Math.round(nz(NT[0],X/22,Y/22)*15+nz(NT[1],X/7+40,Y/7)*3),jy=Math.round(nz(NT[1],X/22,Y/22)*15+nz(NT[0],X/7,Y/7+40)*3),ot=info(x+jx,y+jy);
  MT[Y*W2+X]=ot>=0&&(ot>>12&1)===(me>>12&1)?(ot&0xfff)|(me&0x1000):me;}
 const mat=i=>MT[i]<0?0:MT[i]>>8&7;
 for(let Y=0;Y<H2;Y++)for(let X=0;X<W2;X++){const i=Y*W2+X,v=MT[i];if(v<0)continue;const z=v&255,m=v>>8&7,hi=v>>11&1,sh=v>>12&1,ti=(Y%N)*N+(X%N);
  let tt=m!==1?m:z===11?5:z===14?6:z>1||nz(NT[0],X/90+7,Y/90+3)<0?4:1;let tn=T[tt][ti],mm=m;
  // borda da água: espuma de 1 a 2 pixels; em volta, a terra e a grama ficam molhadas (mais escuras)
  if(m===3){const a=mat(i-1),b=mat(i+1),c=Y>0?mat(i-W2):3,d=Y<H2-1?mat(i+W2):3,a2=X>1?mat(i-2):3,b2=mat(i+2),c2=Y>1?mat(i-2*W2):3,d2=Y<H2-2?mat(i+2*W2):3;
   if((a&&a!==3)||(b&&b!==3)||(c&&c!==3)||(d&&d!==3))tn=5;else if(((a2&&a2!==3)||(b2&&b2!==3)||(c2&&c2!==3)||(d2&&d2!==3))&&(X+Y)%3)tn=4;}
  else if(m===2&&tn<6){const g=T[1][ti];if(g>=4&&g<6&&(mat(i-2)===1||mat(i+2)===1||mat(i-2*W2)===1||(Y<H2-2&&mat(i+2*W2)===1))){mm=1;tn=g;}} // grama passando por cima da beira da estrada
  let c=chaoRampa(z,mm)[hi&&tn<5?tn+1:tn]||chaoRampa(z,mm)[2];
  if(m!==3&&(mat(i-1)===3||mat(i+1)===3||mat(i-W2)===3||(Y<H2-1&&mat(i+W2)===3)))c=c.map(u=>u*.72|0);
  const q=i*4,f=sh?.62:1;o[q]=c[0]*f;o[q+1]=c[1]*f;o[q+2]=c[2]*f;}}

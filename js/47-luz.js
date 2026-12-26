// Ecos de Valdoria — luz e clima de cada região no visual novo (passo 3 do plano do Blender, 16/12/2026).
// Três camadas, só com o visual novo (no Clássico tudo fica como antes):
// 1) cor da luz: a camada #luz (CSS, mistura "multiply") tinge a tela com a cor da luz de cada região e uma luz que vem
//    do alto à esquerda (o mesmo lado da luz dos desenhos); o navegador compõe de graça, como a vinheta do 18;
// 2) sombras de nuvens passando com o vento nos mapas de fora (um desenho de nuvens que se repete, feito uma vez só);
// 3) o clima de cada lugar: pólen, vaga-lumes e névoa, poeira de areia, brasas, neve, maresia, pó nas masmorras.
// No modo leve (18) não há nuvens e o clima tem metade das partículas. luzTela é chamada pelo render do 99.
const LUZ={ // c: cor da luz (r,g,b; multiplica a tela, então perto do branco), n: nuvens, a: clima, q: quantos
 0:{c:'255,236,206',n:1,a:'polen',q:18},1:{c:'232,252,212',n:1,a:'polen',q:30},2:{c:'168,200,182',n:1,a:'vagalume',q:22,nv:1},
 3:{c:'255,222,186',n:1,a:'poeira',q:26},4:{c:'255,168,138',a:'brasa',q:34},5:{c:'226,236,255',n:1,a:'polen',q:16},
 6:{c:'255,236,206',n:1,a:'polen',q:20},7:{a:'po',q:16},8:{c:'255,226,190',a:'po',q:10},10:{c:'214,228,255',a:'arcano',q:14},
 11:{c:'255,226,176',n:1,a:'areia',q:44},12:{a:'po',q:16},13:{c:'226,244,255',n:1,a:'maresia',q:22},14:{c:'218,230,255',n:1,a:'neve',q:70},
 15:{a:'arcano',q:18},16:{a:'brasa',q:24},17:{a:'maresia',q:14}};
const AMB=[];let ambK='',nuvemP=null;
function luzDe(){const M=MAPS[CUR],z=P?P.zone:M.theme,L=LUZ[z]||LUZ[M.theme]||{};if(!M.cave&&!M.dark&&!M.interior&&diaFase().n>.5&&L.a==='polen')return{...L,n:0,a:'vagalume'};return L;} // de noite, os campos trocam o pólen por vaga-lumes
// a camada de cor: só muda quando muda a região ou o tamanho da tela
let luzKey='';
function luzCor(L){const M=MAPS[CUR],F=M.cave||M.dark||M.interior?{n:0,g:0}:diaFase(),k=(ARTE.on?L.c||'':'-')+VW+'|'+F.n.toFixed(2)+F.g.toFixed(2);if(k===luzKey)return;luzKey=k;const el=$('luz');if(!el)return;
 if(!ARTE.on||!L.c){el.style.background='none';return;}
 // a cor da região puxada para o dourado no entardecer e no amanhecer, e para o azul de noite
 const c=L.c.split(',').map(Number).map((v,i)=>Math.round(v*(1-F.g*.5)+[255,196,150][i]*F.g*.5)).map((v,i)=>Math.round(v*(1-F.n*.55)+[150,168,225][i]*F.n*.55)),d=c.map(v=>Math.round(v*.82)).join(',');L={c:c.join(',')}; // canto de baixo à direita, mais longe da luz, um pouco mais escuro
 el.style.background=`linear-gradient(135deg,rgb(255,252,246) 0%,rgb(${L.c}) 45%,rgb(${L.c}) 62%,rgb(${d}) 100%)`;}
// nuvens: manchas macias num quadrado de 256 que emenda dos quatro lados
function nuvens(){const c=cnv(256,256),x=c.getContext('2d'),rg=mulberry32(77);
 for(let i=0;i<8;i++){const cx=rg()*256,cy=rg()*256,r=28+rg()*45;
  for(const dx of[-256,0,256])for(const dy of[-256,0,256]){const g=x.createRadialGradient(cx+dx,cy+dy,0,cx+dx,cy+dy,r);g.addColorStop(0,'rgba(20,26,48,.55)');g.addColorStop(.6,'rgba(20,26,48,.25)');g.addColorStop(1,'rgba(20,26,48,0)');x.fillStyle=g;x.fillRect(cx+dx-r,cy+dy-r,r*2,r*2);}}
 return ctx.createPattern(c,'repeat');}
// partícula do clima, em coordenadas do mundo, nascida dentro do que se vê
function ambNova(a,x0,y0,w,h,topo){const p={a,x:x0+R()*w,y:topo?y0-4:y0+R()*h,f:R()*6.3,s:R()};
 if(a==='neve'){p.vx=rf(-6,6);p.vy=rf(14,26);}else if(a==='areia'||a==='poeira'){p.vx=rf(40,80)*(a==='areia'?1:.5);p.vy=rf(-3,3);}
 else if(a==='brasa'){p.vx=rf(-5,5);p.vy=-rf(10,22);}else{p.vx=rf(-4,4);p.vy=rf(-4,2);}return p;}
function luzTela(sx,sy,tt){tt=tt||0;const L=luzDe();luzCor(L);if(!ARTE.on)return;const M=MAPS[CUR],w=VW/S,h=VH/S,dt=Math.min(.05,tt-(luzTela.t||tt));luzTela.t=tt;
 // sombras de nuvens (fora de casa e de masmorra)
 if(L.n&&!QUAL.leve&&!M.cave&&!M.dark&&!M.interior){if(!nuvemP)nuvemP=nuvens();const e=S*3,ox=-(CX+tt*9)*S,oy=-(CY+tt*3)*S;
  nuvemP.setTransform(new DOMMatrix().translate(ox%(256*e),oy%(256*e)).scale(e));ctx.globalAlpha=.42;ctx.fillStyle=nuvemP;ctx.fillRect(0,0,VW,VH);ctx.globalAlpha=1;}
 // clima
 const k=CUR+'|'+(L.a||''),n=L.a?Math.round(L.q*(QUAL.leve?.5:1)*Math.min(1.6,VW*VH/330000)):0;if(k!==ambK){ambK=k;AMB.length=0;}
 while(AMB.length<n)AMB.push(ambNova(L.a,CX,CY,w,h));if(AMB.length>n)AMB.length=n;
 for(const p of AMB){p.f+=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;
  if(p.a==='vagalume'||p.a==='polen'||p.a==='arcano'||p.a==='po'||p.a==='maresia'){p.vx+=Math.sin(p.f*1.3+p.s*9)*dt*6;p.vy+=Math.cos(p.f*1.1+p.s*7)*dt*5;p.vx*=.99;p.vy*=.99;}
  if(p.a==='neve')p.x+=Math.sin(p.f*2+p.s*6)*dt*8;
  // saiu do que se vê: volta do outro lado (a neve volta por cima, a areia pela esquerda, as brasas por baixo)
  if(p.x<CX-8)p.x+=w+16;else if(p.x>CX+w+8)p.x-=w+16;if(p.y<CY-8)p.y+=h+16;else if(p.y>CY+h+8)p.y-=h+16;
  const X=sx(p.x),Y=sy(p.y),pi=.5+.5*Math.sin(p.f*3+p.s*20);
  if(p.a==='neve'){ctx.globalAlpha=.75;ctx.fillStyle='#fff';const r=(p.s>.7?2:1)*S*.55;ctx.fillRect(X,Y,r,r);}
  else if(p.a==='areia'){ctx.globalAlpha=.35;ctx.fillStyle='#f4d8a0';ctx.fillRect(X,Y,S*(3+p.s*5),S*.5);}
  else if(p.a==='poeira'){ctx.globalAlpha=.25;ctx.fillStyle='#e8c490';ctx.fillRect(X,Y,S*(2+p.s*3),S*.5);}
  else if(p.a==='brasa'){ctx.globalAlpha=.4+.6*pi;ctx.fillStyle=p.s>.5?'#ffb040':'#ff6a20';ctx.fillRect(X,Y,S*.7,S*.7);}
  else if(p.a==='vagalume'){const g=.15+.85*Math.max(0,Math.sin(p.f*1.7+p.s*30));ctx.globalAlpha=g*.3;ctx.fillStyle='#d8ff7a';ctx.beginPath();ctx.arc(X,Y,S*2.2,0,6.29);ctx.fill();ctx.globalAlpha=g;ctx.fillRect(X-S*.4,Y-S*.4,S*.8,S*.8);}
  else if(p.a==='arcano'){ctx.globalAlpha=.3+.5*pi;ctx.fillStyle=p.s>.5?'#8ad8ff':'#d8f8ff';ctx.fillRect(X,Y,S*.6,S*.6);}
  else if(p.a==='maresia'){ctx.globalAlpha=.25+.3*pi;ctx.fillStyle='#e8f8ff';ctx.fillRect(X,Y,S*.6,S*.6);}
  else {ctx.globalAlpha=(p.a==='po'?.18:.35)+.3*pi;ctx.fillStyle=p.a==='po'?'#e8dcc0':'#fff4b0';ctx.fillRect(X,Y,S*.5,S*.5);}}
 // névoa rasteira no pântano
 if(L.nv&&!QUAL.leve)for(let i=0;i<5;i++){const fx=((i*173+tt*6)%(w+120))-60+CX,fy=CY+h*(.15+i*.18);const X=sx(fx),Y=sy(fy),r=S*70;
  const g=ctx.createRadialGradient(X,Y,0,X,Y,r);g.addColorStop(0,'rgba(200,230,210,.14)');g.addColorStop(1,'rgba(200,230,210,0)');ctx.fillStyle=g;ctx.save();ctx.translate(X,Y);ctx.scale(1,.35);ctx.translate(-X,-Y);ctx.fillRect(X-r,Y-r,r*2,r*2);ctx.restore();}
 ctx.globalAlpha=1;}

// ===== dia e noite: ciclo próprio do jogo, de 60 minutos (decisão do dono, 16/12/2026) =====
// Quatro fases de 15 minutos: amanhecer (0 a 15), dia (15 a 30), entardecer (30 a 45) e noite (45 a 60). O ciclo segue o relógio
// do aparelho (minuto da hora), então é o mesmo em qualquer tela e não recomeça ao abrir o jogo. Só nos mapas de fora e no visual
// novo; dentro de casa e nas masmorras nada muda. ?ciclo=50 (ou DIA_H) fixa o minuto do ciclo, para testar.
let DIA_H=(location.search.match(/[?&]ciclo=(\d+(?:\.\d+)?)/)||[])[1];DIA_H=DIA_H==null?null:+DIA_H;
const sstep=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const DIA_FASES=['Amanhecer','Dia','Entardecer','Noite'];
function diaHora(){return DIA_H!=null?DIA_H%60:(Date.now()/60000)%60;}
function diaFase(){const m=diaHora(),n=m<30?1-sstep(0,8,m):sstep(39,45,m),g=Math.max(0,1-Math.abs(m-5)/5)*.8+Math.max(0,1-Math.abs(m-37)/7);
 return{n,g:Math.min(1,g)*(1-n*.6),m,f:DIA_FASES[Math.floor(m/15)]};}
// o que acende de noite: lampiões, braseiros, torres de vigia, o farol, o cristal; janelas das casas
const LUZOBJ={lampiao:[0,-22,62,1],braseiro:[0,-10,64,1],farol:[0,-70,120,1],cristal:[0,-26,60,.8,'120,210,255'],torreMagos:[0,-150,70,.8,'120,210,255'],grandeForja:[0,-30,90,1],bigornaG:[0,-8,30,.6]};
const LUZJAN=/^(house|casa|cabana|cabanaKaya|guilda|ferraria|deserto[0-9]|portoCasa|forjaCasa|arcCasa|tenda|torre[ADGM]?$)/;
let noiteL=[],noiteG=-1,noiteC=null;
function noiteLuzes(){if(noiteG===MAPGEN&&noiteL.cur===CUR)return noiteL;noiteG=MAPGEN;noiteL=[];noiteL.cur=CUR;
 for(const row of objRows)for(const o of row){const q=LUZOBJ[o.spr];if(q){noiteL.push({x:o.px+q[0],y:o.py+q[1],r:q[2],a:q[3],c:q[4]||'255,176,90'});continue;}
  if(LUZJAN.test(o.spr)){const im=SPR[o.spr]&&SPR[o.spr].n,w=im?im.width:32;noiteL.push({x:o.px,y:o.py-Math.min(18,w*.3),r:Math.max(26,w*.55),a:.55,c:'255,190,110',j:1});}}
 return noiteL;}
function noiteTela(sx,sy,tt){tt=tt||0;const M=MAPS[CUR];if(!ARTE.on||M.cave||M.dark||M.interior)return relevoFim();const F=diaFase();if(F.n<.02)return relevoFim();
 const dw=Math.ceil(VW/2),dh=Math.ceil(VH/2);if(!noiteC||noiteC.width!==dw||noiteC.height!==dh)noiteC=cnv(dw,dh);
 const d=noiteC.getContext('2d');d.setTransform(.5,0,0,.5,0,0);d.globalCompositeOperation='source-over';d.clearRect(0,0,VW,VH);d.fillStyle=`rgba(8,12,38,${(.68*F.n).toFixed(3)})`;d.fillRect(0,0,VW,VH);
 const L=noiteLuzes(),vis=(x,y,r)=>x>-r&&y>-r&&x<VW+r&&y<VH+r,fl=1+Math.sin(tt*6)*.03+Math.sin(tt*11)*.02;
 const hole=(x,y,r,a)=>{if(!vis(x,y,r))return;const g=d.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(0,0,0,${a})`);g.addColorStop(.5,`rgba(0,0,0,${a*.7})`);g.addColorStop(1,'rgba(0,0,0,0)');d.fillStyle=g;d.fillRect(x-r,y-r,r*2,r*2);};
 d.globalCompositeOperation='destination-out';
 if(P)hole(sx(P.x),sy(P.y-8),80*S*fl*(consOn('luz')?1.6:1),.9); // o herói enxerga em volta
 for(const l of L)hole(sx(l.x),sy(l.y),l.r*S*(l.j?1:fl),l.a);
 for(const to in M.portals){const p=portalPt(to);hole(sx(p.x),sy(p.y),30*S,.7);}
 for(const p of projs)hole(sx(p.x),sy(p.y),14*S,.6);for(const p of mproj)hole(sx(p.x),sy(p.y),10*S,.5);
 for(const f of fx)if(f.k==='boom')hole(sx(f.x),sy(f.y),(f.r||20)*1.5*S,.7);
 // o brilho quente das chamas e janelas, pintado por cima
 d.globalCompositeOperation='source-over';
 for(const l of L){const x=sx(l.x),y=sy(l.y),r=l.r*S*.8*(l.j?1:fl);if(!vis(x,y,r))continue;const g=d.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${l.c},${(.3*F.n).toFixed(3)})`);g.addColorStop(1,`rgba(${l.c},0)`);d.fillStyle=g;d.fillRect(x-r,y-r,r*2,r*2);}
 ctx.imageSmoothingEnabled=true;ctx.drawImage(noiteC,0,0,VW,VH);ctx.imageSmoothingEnabled=false;relevoTela(L,F);}
// ================== RELEVO À NOITE (23/12/2026, pedido do dono: "pode aplicar no jogo todo") ==================
// Heróis, monstros, chefes e a gente das cidades têm, além do desenho, o relevo de cada pixel (a normal vista pela câmera,
// renderizada no Blender: img/arte/relevo_<folha>.js, ARTE.relevoFolha). À noite, quem está perto de um lampião, braseiro
// ou janela acesa fica claro do lado virado para a chama e escuro do outro. Os arquivos do relevo só carregam na primeira
// noite, folha por folha (relevoCarrega). O artDraw (39) anota cada desenho em REL.q enquanto REL.on; o noiteTela pinta por cima da escuridão.
ARTE.nimg={};
ARTE.relevoFolha=function(g,url){const im=new Image();im.src=url;ARTE.nimg[g]=im;};
const REL={on:false,q:[],cache:new Map(),dados:new Map(),pedido:{},gr:{},heroK:''};
function relevoFim(){REL.on=false;REL.q.length=0;}
// só as folhas de personagens têm relevo; cada arquivo é pedido na primeira vez que alguém dessa folha aparece de noite
const relGr=g=>REL.gr[g]!==undefined?REL.gr[g]:(REL.gr[g]=/^(heroi$|herois_|monstros|gente$|montaria$)/.test(g));
function relevoCarrega(g){if(g==='heroi')g='herois_'+P.cls;if(REL.pedido[g])return;REL.pedido[g]=1;
 const s=document.createElement('script');s.src='img/arte/relevo_'+g+'.js';s.onerror=()=>s.remove();document.head.appendChild(s);}
const relOk=g=>{const im=ARTE.nimg[g];return !!(im&&(im instanceof HTMLCanvasElement||im.complete&&im.naturalWidth));};
// o relevo do herói, empilhado na mesma ordem das camadas do desenho (39), só quando muda o equipamento
function relevoHeroi(){if(REL.heroK===lookKey&&ARTE.nimg.heroi)return true;const a=ARTE.cam[heroCorpo()],hk=heroCabelo(),hc=hk&&ARTE.cam[hk];if(!a||hk&&!hc)return false;if(hc&&!relOk(hc.g)){relevoCarrega(hc.g);return false;}if(!relOk(a.g)){relevoCarrega(a.g);return false;}
 const L=[];for(const slot of['botas','peito','elmo','arma']){const it=P.equip[slot];if(!it)continue;const c=ARTE.cam[arteCamKey(slot,it)];if(!c)return false;if(!relOk(c.g)){relevoCarrega(c.g);return false;}L.push([slot,c]);}
 const out=cnv(a.w*a.c,a.h*8),x=out.getContext('2d'),arma=L.find(l=>l[0]==='arma'),cw=a.w*a.c;
 for(let d=0;d<8;d++){const sy=d*a.h,tr=arma&&arma[1].tr&&arma[1].tr[d],ord=[a];if(tr)ord.push(arma[1]);let cp=!hc;for(const l of L)if(l[0]!=='arma'){if(l[0]==='elmo'&&!cp){ord.push(hc);cp=1;}ord.push(l[1]);}if(!cp)ord.push(hc);if(arma&&!tr)ord.push(arma[1]);
  for(const c of ord)x.drawImage(ARTE.nimg[c.g],c.x,c.y+sy,cw,a.h,0,sy,cw,a.h);}
 for(const k of REL.dados.keys())if(k.startsWith('heroi|'))REL.dados.delete(k);for(const k of REL.cache.keys())if(k.startsWith('heroi|'))REL.cache.delete(k);
 ARTE.nimg.heroi=out;REL.heroK=lookKey;return true;}
// cor e relevo de um quadro, lidos uma vez
function relevoDados(a,i){const k=a.g+'|'+a.x+'|'+a.y+'|'+i;let r=REL.dados.get(k);if(r)return r;
 if(a.g==='heroi'?!relevoHeroi():!relOk(a.g))return null;const q=arteQuadro(a,i,false);if(!q)return null;
 const c=cnv(a.w,a.h),x=c.getContext('2d');x.drawImage(ARTE.nimg[a.g],a.x+(i%a.c)*a.w,a.y+Math.floor(i/a.c)*a.h,a.w,a.h,0,0,a.w,a.h);
 r={c:q.getContext('2d').getImageData(0,0,a.w,a.h).data,n:x.getImageData(0,0,a.w,a.h).data};if(REL.dados.size>300)REL.dados.clear();REL.dados.set(k,r);return r;}
// o quadro aceso por uma luz vinda do ângulo an (16 passos) e da altura el (3 passos), na cor da chama
function relevoAceso(a,i,an,el,cor){const k=a.g+'|'+a.x+'|'+a.y+'|'+i+'|'+an+'|'+el+'|'+cor;let c=REL.cache.get(k);if(c)return c;
 const r=relevoDados(a,i);if(!r)return null;const t=an/16*Math.PI*2,e=[.25,.55,.95][el],ce=Math.cos(e),lx=Math.cos(t)*ce,ly=Math.sin(t)*ce,lz=Math.sin(e),w=cor.split(',').map(v=>(v/255*.6+.4)*1.1);
 c=cnv(a.w,a.h);const x=c.getContext('2d'),im=x.createImageData(a.w,a.h),o=im.data,C=r.c,N=r.n;
 for(let p=0;p<o.length;p+=4){if(!C[p+3])continue;const df=Math.max(0,(N[p]/127.5-1)*lx+(N[p+1]/127.5-1)*ly+(N[p+2]/127.5-1)*lz),v=Math.min(1.35,.3+1.7*Math.pow(df,1.2));
  o[p]=Math.min(255,C[p]*w[0]*v);o[p+1]=Math.min(255,C[p+1]*w[1]*v);o[p+2]=Math.min(255,C[p+2]*w[2]*v);o[p+3]=C[p+3];}
 x.putImageData(im,0,0);if(REL.cache.size>400)REL.cache.clear();REL.cache.set(k,c);return c;}
// por cima da escuridão: cada desenho anotado, aceso pela luz mais forte por perto (a chama fica uns 22 px acima do chão)
function relevoTela(L,F){REL.on=true;const q=REL.q;REL.q=[];if(!q.length)return;const dpr=DPR;
 const H=P?{x:P.x,y:P.y-14,r:80*(consOn('luz')?1.6:1),a:.75,c:'255,236,205'}:null; // a luz em volta do herói também conta
 for(const e of q){const cx=e.x+e.w/2,cy=e.y+e.h*.55;let best=null,bv=0;
  for(const l of (H&&e.a.g!=='heroi'?L.concat(H):L)){const dx=l.x-cx,dy=l.y-cy,d=Math.hypot(dx,dy),R=l.r*1.3;if(d>=R)continue;const v=Math.pow(1-d/R,1.2)*l.a;if(v>bv){bv=v;best=[dx,dy,d,l.c];}}
  if(!best||bv<.03)continue;const[dx,dy,d,cor]=best,an=(Math.round(Math.atan2(-dy,dx)/(Math.PI*2)*16)+16)%16,el=Math.atan2(22,d)>.8?2:Math.atan2(22,d)>.4?1:0;
  const img=relevoAceso(e.a,e.i,an,el,cor);if(!img){relevoCarrega(e.a.g);continue;}const m=e.m;
  ctx.globalAlpha=Math.min(.85,bv*F.n*1.1);ctx.drawImage(img,(m.a*e.x+m.c*e.y+m.e)/dpr,(m.b*e.x+m.d*e.y+m.f)/dpr,m.a*e.w/dpr,m.d*e.h/dpr);}
 ctx.globalAlpha=1;}

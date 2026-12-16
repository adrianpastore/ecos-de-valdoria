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
function noiteTela(sx,sy,tt){tt=tt||0;const M=MAPS[CUR];if(!ARTE.on||M.cave||M.dark||M.interior)return;const F=diaFase();if(F.n<.02)return;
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
 ctx.imageSmoothingEnabled=true;ctx.drawImage(noiteC,0,0,VW,VH);ctx.imageSmoothingEnabled=false;}

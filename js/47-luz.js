// Ecos de Valdoria — luz e clima de cada região no visual novo (passo 3 do plano do Blender, 16/12/2026).
// Três camadas, só com o visual novo (no Clássico tudo fica como antes):
// 1) cor da luz: a camada #luz (CSS, mistura "multiply") tinge a tela com a cor da luz de cada região e uma luz que vem
//    do alto à esquerda (o mesmo lado da luz dos desenhos); o navegador compõe de graça, como a vinheta do 18;
// 2) sombras de nuvens passando com o vento nos mapas de fora (um desenho de nuvens que se repete, feito uma vez só);
// 3) o clima de cada lugar: pólen, vaga-lumes e névoa, poeira de areia, brasas, neve, maresia, pó nas masmorras.
// No modo leve (18) não há nuvens e o clima tem metade das partículas. luzTela é chamada pelo render do 99.
const LUZ={ // c: cor da luz (r,g,b; multiplica a tela, então perto do branco), n: nuvens, a: clima, q: quantos
 0:{c:'255,236,206',n:1,a:'polen',q:18},1:{c:'232,252,212',n:1,a:'polen',q:30},2:{c:'168,200,182',n:1,a:'vagalume',q:22},
 3:{c:'255,222,186',n:1,a:'poeira',q:26},4:{c:'255,168,138',a:'brasa',q:34},5:{c:'226,236,255',n:1,a:'polen',q:16},
 6:{c:'255,236,206',n:1,a:'polen',q:20},7:{a:'po',q:16},8:{c:'255,226,190',a:'po',q:10},10:{c:'214,228,255',a:'arcano',q:14},
 11:{c:'255,226,176',n:1,a:'areia',q:44},12:{a:'po',q:16},13:{c:'226,244,255',n:1,a:'maresia',q:22},14:{c:'218,230,255',n:1,a:'neve',q:70},
 15:{a:'arcano',q:18},16:{a:'brasa',q:24},17:{a:'maresia',q:14}};
const AMB=[];let ambK='',nuvemP=null;
function luzDe(){const M=MAPS[CUR],z=P?P.zone:M.theme;return LUZ[z]||LUZ[M.theme]||{};}
// a camada de cor: só muda quando muda a região ou o tamanho da tela
let luzKey='';
function luzCor(L){const k=(ARTE.on?L.c||'':'-')+VW;if(k===luzKey)return;luzKey=k;const el=$('luz');if(!el)return;
 if(!ARTE.on||!L.c){el.style.background='none';return;}
 const c=L.c.split(',').map(Number),d=c.map(v=>Math.round(v*.82)).join(','); // canto de baixo à direita, mais longe da luz, um pouco mais escuro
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
function luzTela(sx,sy,tt){const L=luzDe();luzCor(L);if(!ARTE.on)return;const M=MAPS[CUR],w=VW/S,h=VH/S,dt=Math.min(.05,tt-(luzTela.t||tt));luzTela.t=tt;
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
 if(L.a==='vagalume'&&!QUAL.leve)for(let i=0;i<5;i++){const fx=((i*173+tt*6)%(w+120))-60+CX,fy=CY+h*(.15+i*.18);const X=sx(fx),Y=sy(fy),r=S*70;
  const g=ctx.createRadialGradient(X,Y,0,X,Y,r);g.addColorStop(0,'rgba(200,230,210,.14)');g.addColorStop(1,'rgba(200,230,210,0)');ctx.fillStyle=g;ctx.save();ctx.translate(X,Y);ctx.scale(1,.35);ctx.translate(-X,-Y);ctx.fillRect(X-r,Y-r,r*2,r*2);ctx.restore();}
 ctx.globalAlpha=1;}

// Ecos de Valdoria — Brilho de verdade (28/12/2026, etapa 2 do guia "Deixar o visual mais atrativo"; pedido do dono)
'use strict';
// Luz que soma (globalCompositeOperation 'lighter') por cima de tudo, depois da noite e da escuridão das masmorras
// (embrulha o drawDark do 11, que o render do 99 chama por último): disparos do herói e dos monstros, explosões,
// loot Raro para cima (Épico solta faíscas que sobem, Lendário ganha uma coluna de luz), lampiões, braseiros e janelas
// à noite (noiteLuzes do 47) e a subida de nível (coluna dourada e anel que se abre, BR.lv). O loot que cai quica
// uma vez antes de parar. Cada brilho é um desenho de 64 px pronto, guardado por cor (brC). Modo leve: sem os
// brilhos fracos (loot Raro e janelas) e metade das faíscas.
const BR={lv:0,lvx:0,lvy:0,c:{}};
function brC(c){let g=BR.c[c];if(g)return g;g=cnv(64,64);const x=g.getContext('2d'),r=x.createRadialGradient(32,32,0,32,32,32);
 r.addColorStop(0,'rgba(255,255,255,.95)');r.addColorStop(.18,brA(c,1));r.addColorStop(.5,brA(c,.35));r.addColorStop(1,brA(c,0));x.fillStyle=r;x.fillRect(0,0,64,64);return BR.c[c]=g;}
function brA(c,a){if(c[0]==='#'){const n=c.length===4?c.slice(1).split('').map(h=>parseInt(h+h,16)):[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));return `rgba(${n},${a})`;}
 if(/^\d/.test(c))return `rgba(${c},${a})`;return c;}
function brGlow(X,Y,r,c,a){if(a<=0||r<=0||X<-r||Y<-r||X>VW+r||Y>VH+r)return;ctx.globalAlpha=Math.min(1,a);ctx.drawImage(brC(c),X-r,Y-r,r*2,r*2);}
function brilhoTela(sx,sy,tt){if(!P||!isFinite(sx(P.x)+sy(P.y)))return;const M=MAPS[CUR],noite=ARTE.on&&!M.cave&&!M.dark&&!M.interior?diaFase().n:0,esc=M.dark?1:noite,lv=QUAL.leve;
 ctx.save();ctx.globalCompositeOperation='lighter';try{
 for(const p of projs)brGlow(sx(p.x),sy(p.y),(p.arrow?6:10+(p.size||3)*2)*S*(1+esc*.5),p.color||'#ffe9a8',p.arrow?.35:.55);
 for(const p of mproj)brGlow(sx(p.x),sy(p.y),11*S*(1+esc*.5),p.c||'#9ad8ff',.5);
 for(const f of fx)if(f.k==='boom'){const k=f.t/f.max;brGlow(sx(f.x),sy(f.y),(f.r||20)*(1.2+k*.6)*S,f.color||'#ffb060',.7*(1-k));}
 for(const l of loots){if(l.kind!=='item'||l.item.rar<2||(lv&&l.item.rar<3))continue;const r=l.item.rar,c=RARC[r],X=sx(l.x),Y=sy(l.y-l.z-3),pu=.75+Math.sin(tt*4+l.x)*.25;
  brGlow(X,Y,(8+r*3)*S,c,(.25+r*.1)*pu);
  if(r>=4&&!lv){const h=70*S,w=5*S,g=ctx.createLinearGradient(0,Y-h,0,Y);g.addColorStop(0,brA(c,0));g.addColorStop(1,brA(c,.55*pu));ctx.globalAlpha=1;ctx.fillStyle=g;ctx.fillRect(X-w/2,Y-h,w,h);ctx.fillRect(X-w/6,Y-h*1.2,w/3,h*1.2);}
  if(r>=3&&l.z===0&&R()<(lv?.04:.09))parts.push({x:l.x+rf(-4,4),y:l.y-2,vx:rf(-4,4),vy:rf(-38,-22),g:-6,life:.9,max:.9,color:R()<.5?c:'#ffffff',s:1});}
 if(noite>.02){for(const l of noiteLuzes()){if(lv&&l.j)continue;brGlow(sx(l.x),sy(l.y),l.r*S*.45*(l.j?.7:1+Math.sin(tt*7+l.x)*.05),l.c||'255,190,110',(l.j?.12:.3)*noite);}}
 if(BR.lv>0){const k=1-BR.lv/1.4,X=sx(P.x),Y=sy(P.y),a=Math.min(1,BR.lv*1.5),h=110*S,w=12*S*(1-k*.4),g=ctx.createLinearGradient(0,Y-h,0,Y);
  g.addColorStop(0,'rgba(255,200,90,0)');g.addColorStop(.75,`rgba(255,200,90,${.3*a})`);g.addColorStop(1,`rgba(255,220,140,${.4*a})`);ctx.globalAlpha=1;ctx.fillStyle=g;ctx.fillRect(X-w/2,Y-h,w,h);ctx.fillRect(X-w,Y-h*.55,w*.25,h*.55);ctx.fillRect(X+w*.75,Y-h*.55,w*.25,h*.55);
  brGlow(X,Y-8*S,24*S,'#ffd86a',.35*a);ctx.strokeStyle=`rgba(255,225,140,${.8*a})`;ctx.lineWidth=2*S;ctx.beginPath();ctx.ellipse(X,Y,(10+k*50)*S,(5+k*25)*S,0,0,6.29);ctx.stroke();}
 }finally{ctx.restore();}}
const _brDark=drawDark;drawDark=function(sx,sy,tt){_brDark(sx,sy,tt);brilhoTela(sx,sy,tt);};
// subida de nível
const _brXp=gainXp;gainXp=function(x){const l0=P.lvl,r=_brXp(x);if(P.lvl>l0){BR.lv=1.4;burst(P.x,P.y-12,'#ffd86a',QUAL.leve?10:22,90);}return r;};
// loot que quica uma vez e o tempo da coluna do nível
const _brUpd=update;update=function(dt){_brUpd(dt);BR.lv=Math.max(0,BR.lv-dt);
 for(const l of loots){if(l.z>0)l.voa=1;else if(l.voa&&!l.bq&&l.vz===0){l.bq=1;l.vz=60;l.z=.01;l.vx=(l.vx||0)*.35;l.vy=(l.vy||0)*.35;}}};

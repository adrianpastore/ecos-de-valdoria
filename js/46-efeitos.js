// Ecos de Valdoria — efeitos das habilidades no visual novo (passo 2 do plano do Blender, 16/12/2026).
// Folha img/arte/efeitos.js (arte/modelos/efeitos.py): orbe de magia (4 quadros), explosão (7), corte (5) em tons de cinza,
// pintados aqui com a cor de cada habilidade (ou do disparo do monstro), e a flecha em 16 ângulos.
// O render do 99 (projéteis e fx) e o drawMProj do 09 perguntam primeiro aqui; sem o visual novo ou sem a folha, vale o desenho antigo.
const EFC={}; // folhas pintadas, por nome|cor
function efTinta(n,cor){const ck=n+'|'+cor;if(EFC[ck])return EFC[ck];const a=ARTE.spr[n];if(!a||!arteOk(a.g))return null;
 const c=cnv(a.w*a.c,a.h),x=c.getContext('2d');x.drawImage(ARTE.img[a.g],a.x,a.y,c.width,c.height,0,0,c.width,c.height);
 const[r,g,b]=arteHex(cor.length===4?'#'+cor[1]+cor[1]+cor[2]+cor[2]+cor[3]+cor[3]:cor),d=x.getImageData(0,0,c.width,c.height),p=d.data;
 for(let i=0;i<p.length;i+=4){if(!p[i+3])continue;const L=p[i]/255,au=!L&&p[i+3]<128?.8:1; // aura um pouco mais escura; claro e branco puxam para o branco
  p[i]=r*au*(1-L)+255*L;p[i+1]=g*au*(1-L)+255*L;p[i+2]=b*au*(1-L)+255*L;}
 x.putImageData(d,0,0);return EFC[ck]=c;}
function efQ(n,cor,i,cx,cy,w,flip){const a=ARTE.spr[n],c=cor?efTinta(n,cor):arteOk(a.g)&&ARTE.img[a.g];if(!c)return false;
 const h=w*a.h/a.w,sx=(cor?0:a.x)+i*a.w,sy=cor?0:a.y;
 if(flip){ctx.save();ctx.translate(cx,cy);ctx.scale(-1,1);ctx.drawImage(c,sx,sy,a.w,a.h,-w/2,-h/2,w,h);ctx.restore();}
 else ctx.drawImage(c,sx,sy,a.w,a.h,cx-w/2,cy-h/2,w,h);return true;}
function efOk(n){const a=ARTE.on&&ARTE.spr[n];return !!(a&&arteOk(a.g));}
// disparo: flecha (desenho da ponta em p.x,p.y) ou orbe de magia girando
function efProj(p,cor,sz){if(p.arrow){if(!efOk('ef_flecha'))return false;const sp=hyp(p.vx,p.vy)||1,an=Math.atan2(-p.vy,p.vx),i=((Math.round(an/(Math.PI/8))%16)+16)%16;
  return efQ('ef_flecha',null,i,p.x-p.vx/sp*4,p.y-p.vy/sp*4,11);}
 if(!efOk('ef_orbe'))return false;const i=(Math.floor(performance.now()/80)+((p.x*7+p.y*3)|0))&3;
 return efQ('ef_orbe',cor||'#9ad0ff',i,p.x,p.y,16*(sz+2)*1.1/4.6);}
// efeitos no chão e no ar: explosão (boom) e corte (slash); os anéis e o raio continuam no código
function efFx(f,k){if(f.k==='boom'){if(!efOk('ef_boom'))return false;const s=f.r/20;ctx.globalAlpha=k>.8?(1-k)*5:1;
  return efQ('ef_boom',f.color,Math.min(6,Math.floor(k*7)),f.x,f.y-2.57*s,64*s);}
 if(f.k==='slash'){if(!efOk('ef_corte'))return false;const r=f.big?14:10,s=r/12;ctx.globalAlpha=k>.8?(1-k)*5:1;
  return efQ('ef_corte',f.color,Math.min(4,Math.floor(k*5)),f.x-f.face*4,f.y,36*s,f.face<0);}
 return false;}
// ---- 28/12/2026 (pedido do dono: todas as habilidades no Blender): anel de choque, raio, meteoro, escudo, cura, maldição,
// adagas, flechas que caem, estandarte, armadilha e raízes; a Forma de Urso (folha urso.js) e as Nascentes (pool0/pool1)
// entram sozinhas pelo artDraw do 39, pelo nome. Os efeitos novos (cura, adaga, flechaQ) só nascem com o visual novo.
function efRaio(x0,y0,x1,y1,cor,i){const a=ARTE.spr.ef_raio,c=efTinta('ef_raio',cor);if(!c)return;const L=hyp(x1-x0,y1-y0);if(L<2)return;
 const w=a.w*Math.max(.35,Math.min(1,L/96));ctx.save();ctx.translate(x0,y0);ctx.rotate(Math.atan2(y1-y0,x1-x0)-Math.PI/2);ctx.drawImage(c,i*a.w,0,a.w,a.h,-w/2,0,w,L);ctx.restore();}
const efFx0=efFx;
efFx=function(f,k){if(efFx0(f,k))return true;
 if(f.k==='ring'){if(!efOk('ef_anel'))return false;const r=f.r0+(f.r1-f.r0)*k;ctx.globalAlpha=Math.min(1,(1-k)*2);return efQ('ef_anel',f.color,Math.min(5,Math.floor(k*6)),f.x,f.y,r*2.4);}
 if(f.k==='bolt'){if(!efOk('ef_raio'))return false;const i=Math.floor(f.t*18)&3;ctx.globalAlpha=k>.6?(1-k)*2.5:1;
  for(let j=1;j<f.pts.length;j++)efRaio(f.pts[j-1][0],f.pts[j-1][1],f.pts[j][0],f.pts[j][1],f.color,(i+j)&3);return true;}
 if(f.k==='cura'){if(!efOk('ef_cura'))return true;ctx.globalAlpha=1;return efQ('ef_cura',f.color,Math.min(5,Math.floor(k*6)),f.x,f.y-21,28);}
 if(f.k==='adaga'){if(!efOk('ef_adaga'))return true;const an=Math.atan2(-f.vy,f.vx),i=((Math.round(an/(Math.PI/8))%16)+16)%16;ctx.globalAlpha=k>.7?(1-k)*3.3:1;
  return efQ('ef_adaga',null,i,f.x+f.vx*f.t,f.y+f.vy*f.t,11);}
 if(f.k==='flechaQ'){if(!efOk('ef_flecha'))return true;ctx.globalAlpha=1;return efQ('ef_flecha',null,12,f.x,f.y+240*f.t,11);}
 return false;};
// meteoro caindo (aoeTarget 'meteor', no 99): a bola fica em mx,my e a cauda sobe para a direita
function efMeteoro(mx,my,cor){if(!efOk('ef_meteoro'))return false;return efQ('ef_meteoro',cor,Math.floor(performance.now()/90)&3,mx+8,my-7.5,40);}
// escudo (Escudo Divino, Muralha de Escudos) e estandarte (Cavaleiro), chamados pelo drawPlayerFx do 06; armadilhas pelo drawTraps do 07
function efEscudo(x,y,cor,tt){if(!efOk('ef_escudo'))return false;ctx.globalAlpha=.75+Math.sin(tt*6)*.15;efQ('ef_escudo',cor,Math.floor(tt*8)&3,x,y-12,30);ctx.globalAlpha=1;return true;}
function efEstandarte(b,tt){if(!efOk('ef_estandarte'))return false;return efQ('ef_estandarte',null,Math.floor(tt*7)&3,b.x+3,b.y-17.6,26);}
function efArmadilha(tr){if(!efOk('ef_armadilha'))return false;ctx.globalAlpha=tr.arm>0?.5:1;efQ('ef_armadilha',null,0,tr.x,tr.y-1.5,20);ctx.globalAlpha=1;return true;}
// raízes nos pés de quem está preso (drawStatus do 04): crescem nos primeiros quadros
function efRaizes(m){if(!efOk('ef_raizes'))return false;m.rzT=(m.rzT||0)+.016;const s=(m.r+2)/12;return efQ('ef_raizes',null,Math.min(3,Math.floor(m.rzT*12)),m.x,m.y-3.5*s,30*s);}
// no chão, antes das entidades (render do 99): o círculo de runas debaixo de quem está amaldiçoado ou marcado
function efChao(tt){if(!efOk('ef_maldicao'))return;for(const m of mons){if(m.dead||!m.curse||m.curse.t<=0)continue;
  ctx.globalAlpha=Math.min(1,m.curse.t)*.9;efQ('ef_maldicao',m.curse.c||'#b070ff',Math.floor(tt*6)&3,m.x,m.y,34*m.r*1.4/13);}ctx.globalAlpha=1;}

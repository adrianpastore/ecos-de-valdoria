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

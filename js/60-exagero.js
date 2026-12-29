// Ecos de Valdoria — animação com exagero (29/12/2026, etapa 6 do guia "Deixar o visual mais atrativo")
'use strict';
// Com o visual novo, as folhas renderizadas de novo têm 11 quadros por direção: o 11º (S) é o rastro do golpe, um quadro
// esticado entre a preparação e o golpe, com o rastro da arma, da garra ou do cajado no tom do material (arte/modelos/acoes.py).
// Aqui: o golpe abre no rastro (que é também o quadro parado no hit-stop do 55) e passa ao a2, que vai um pouco além do ponto;
// o Guerreiro (e a Forma de Urso) prepara o golpe (a1) antes de cada ataque automático; e quem está parado respira:
// o tronco desce 1 pixel do desenho e volta (RESP). Folha sem o 11º quadro mostra o a2 no lugar do rastro (artDraw do 39).
const RESP={per:2.4,base:1000,s:new Map()}; // quadro i + 1000 = o quadro i respirando (o tronco 1 pixel mais baixo)
// monstro: os primeiros 0,06 s do bote (lunge, 0,15 s) são o rastro
const _exMon=acaoMon;
acaoMon=function(m){const a=_exMon(m);return a==='a2'&&m.lunge>.09?'s':a;};
// herói: a Arqueira fica como está (o rastro dela é o próprio tiro); o Mago abre o golpe no rastro do cajado
const _exHer=acaoHeroi;
acaoHeroi=function(){if(P.dead||P.cls==='arqueira'&&!P.form)return _exHer();
 if(P.cls==='mago'&&!P.form){const a=_exHer();return a==='a2'&&P.swingT>.12?'s':a;}
 const t=P.target&&!P.target.dead?P.target:null;
 // o dano sai na hora do ataque: rastro logo nele (0,07 s), passagem do golpe e, antes do próximo ataque automático, a preparação
 if(P.swingT>-.08){if(t)dirPara(P,t.x,t.y);return P.swingT>.11?'s':'a2';}
 if(t&&P.auto&&!P.moving&&P.atkT>0&&P.atkT<.12&&hyp(t.x-P.x,t.y-P.y)<=basicRange()+t.r*.5){dirPara(P,t.x,t.y);return 'a1';}
 return P.hitT>0?'h':null;};
// ================== RESPIRAÇÃO NO PARADO ==================
// linha da cintura de um quadro: 45% da altura do que é opaco, de cima para baixo
function respCorte(a,i){const k=a.g+'|'+a.x+'|'+a.y+'|'+i+(a.g==='heroi'?'|'+ARTE.heroKey:'');let s=RESP.s.get(k);if(s!==undefined)return s;
 const q=_exQuadro(a,i,false);if(!q)return -1;const d=q.getContext('2d').getImageData(0,0,a.w,a.h).data;let t=-1,b=-1;
 for(let y=0;y<a.h;y++)for(let x=0;x<a.w;x++)if(d[(y*a.w+x)*4+3]>40){if(t<0)t=y;b=y;break;}
 s=t<0?-1:Math.round(t+(b-t)*.45);if(RESP.s.size>600)RESP.s.clear();RESP.s.set(k,s);return s;}
// p = pixels RGBA de largura w: as linhas de cima até a cintura descem uma (a linha da cintura some, a de cima fica vazia)
function respDesce(p,w,s){const r=w*4;p.copyWithin(r,0,s*r);p.fill(0,0,r);}
const _exQuadro=arteQuadro;
arteQuadro=function(a,i,white){if(i<RESP.base)return _exQuadro(a,i,white);
 const k=a.g+'|'+a.x+'|'+a.y+'|'+i+(white?'w':'');let c=ARTE.cache[k];if(c)return c;
 const j=i-RESP.base,q=_exQuadro(a,j,false),s=respCorte(a,j);if(!q||s<1)return _exQuadro(a,j,white);
 c=cnv(a.w,a.h);const x=c.getContext('2d');x.drawImage(q,0,0);const im=x.getImageData(0,0,a.w,a.h);respDesce(im.data,a.w,s);x.putImageData(im,0,0);
 if(white)c=whiteC(c);return ARTE.cache[k]=c;};
// o relevo da noite (47) respira junto, para a luz dos lampiões cair no mesmo lugar
const _exRel=relevoDados;
relevoDados=function(a,i){if(i<RESP.base)return _exRel(a,i);const k=a.g+'|'+a.x+'|'+a.y+'|'+i;let r=REL.dados.get(k);if(r)return r;
 const j=i-RESP.base,b=_exRel(a,j),s=respCorte(a,j);if(!b||s<1)return b;
 r={c:new Uint8ClampedArray(b.c),n:new Uint8ClampedArray(b.n)};respDesce(r.c,a.w,s);respDesce(r.n,a.w,s);REL.dados.set(k,r);return r;};
// chamada pelo artDraw (39): parado, sem ação, em pé no chão (não voa, não é a Geleia, não é o Mímico disfarçado), cada um no seu ritmo
function arteResp(a,o,i,step){if(step||ART_A||!o||o.moving||a.d<8||a.f<5||o.disguise||o.type==='slime'||o.d&&(o.d.fly||o.d.hover))return i;
 if(o._rf===undefined)o._rf=Math.abs(o.x*7.31+o.y*3.17)%RESP.per; // ritmo de cada um pelo lugar onde apareceu (sem gastar sorteio)
 return ((time+o._rf)%RESP.per)/RESP.per>.55?i+RESP.base:i;}

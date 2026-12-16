// Ecos de Valdoria — animações de combate (pedido do dono em 10/12/2026: "Pode começar por ela")
'use strict';
// Com o visual novo, cada herói, monstro e chefe tem 10 quadros por direção (arte/modelos/acoes.py): parado, 4 andando e
// as ações: a1 preparando o golpe, a2 o golpe, h golpe sofrido, d1 caindo e d2 caído. O render (99) pergunta aqui qual ação
// mostrar (ART_A, lido pelo artDraw do 39). Quem morre fica um pouco no chão e some aos poucos (CORPOS); no visual clássico,
// ou num desenho sem os quadros novos, o corpo tomba girando o desenho antigo.
const CORPOS=[];
const dirPara=(o,x,y)=>{const dx=x-o.x,dy=y-o.y;if(dx*dx+dy*dy>1)o._ad=(Math.round(Math.atan2(dx,dy)/(Math.PI/4))+8)%8;};
// monstro: o golpe (lunge, 0,15 s), a preparação logo antes dele, perto do alvo, e o recuo ao apanhar
function acaoMon(m){if(m.lunge>0){if(P)dirPara(m,P.x,P.y);return 'a2';}
 if(m.state==='chase'&&m.atkT>0&&m.atkT<.22&&P&&!P.dead&&hyp(P.x-m.x,P.y-m.y)<m.r+12){dirPara(m,P.x,P.y);return 'a1';}
 return m.hitT>0?'h':null;}
// herói: swingT começa em 0,18 (ataque) ou 0,2 (habilidade); os primeiros 0,06 s preparam, e o golpe fica um pouco depois do fim
function acaoHeroi(){if(P.dead)return time-(P._morteT||-9)<.18?'d1':'d2';
 const t=P.target&&!P.target.dead?P.target:null;
 // a Arqueira puxa a corda antes do tiro (a1, nos 0,25 s antes de o ataque voltar) e solta ao disparar (a2);
 // o Mago, do mesmo jeito, ergue o cajado carregando a magia e aponta para o alvo quando ela sai
 if((P.cls==='arqueira'||P.cls==='mago')&&!P.form){if(P.swingT>-.06){if(t)dirPara(P,t.x,t.y);return 'a2';}
  if(t&&P.auto&&!P.moving&&P.atkT>0&&P.atkT<.25&&hyp(t.x-P.x,t.y-P.y)<=basicRange()+t.r*.5){dirPara(P,t.x,t.y);return 'a1';}
  return P.hitT>0?'h':null;}
 if(P.swingT>-.08){if(t)dirPara(P,t.x,t.y);return P.swingT>.13?'a1':'a2';}
 return P.hitT>0?'h':null;}
// herói morto: com os quadros novos ele fica caído no chão (quase opaco); sem eles, o fantasminha transparente de antes
function heroiMortoA(){const a=ARTE.on&&ARTE.spr.hero;return a&&a.f>=10?.85:.35;}
// monstro derrotado: guarda o corpo (os servos sumidos de uma vez, os clones e quem some com fumaça não passam por aqui)
const _killMonster=killMonster;
killMonster=function(m,src){if(!m.d.clone){CORPOS.push({type:m.type,x:m.x,y:m.y,face:m.face,sc:m.sc,
 _ad:m._ad,_ax:m.x,_ay:m.y,t0:time,boss:m.boss,r:m.r});if(CORPOS.length>30)CORPOS.shift();}return _killMonster(m,src);};
const _die=die;die=function(m){P._morteT=time;return _die(m);};
// os corpos ficam no mapa onde caíram: somem ao trocar de mapa
const _swCorpos=switchMapNow;switchMapNow=function(...a){CORPOS.length=0;return _swCorpos.apply(this,a);};
function drawCorpo(c){const age=time-c.t0,hold=c.boss?4:.9,al=Math.max(0,Math.min(1,1-(age-hold)/.6));if(al<=0){CORPOS.splice(CORPOS.indexOf(c),1);return;}
 ctx.globalAlpha=al*.8;shadow(c.x,c.y,c.r*1.1);ctx.globalAlpha=al;
 const a=ARTE.on&&ARTE.spr[c.type];
 if(a&&a.f>=10&&arteOk(a.g)){ART_A=age<.16?'d1':'d2';drawS(c.type,c.x,c.y,c.face,c.sc,age<.1);}
 else{const k=Math.min(1,age/.28),rot=-c.face*k*k*1.45;ctx.save();ctx.translate(c.x,c.y);ctx.rotate(rot);drawS(c.type,0,0,c.face,c.sc,age<.1);ctx.restore();}
 ART_A=null;ctx.globalAlpha=1;}
// testes: as ações existem nas folhas novas e o número de quadros bate com a folha
function animOk(n){const a=ARTE.spr[n];return !!a&&a.f>=10;}

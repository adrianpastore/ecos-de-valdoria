// Ecos de Valdoria — A gente das cidades viva, cada um no seu lugar (16/12/2026, pedido do dono: "prefiro eles cada um no seu lugar")
'use strict';
// Com o visual novo, cada pessoa (folha img/arte/gente.js, arte/modelos/gente.py) tem 5 direções (S, SE, E, O, SO) × 6 quadros:
// 0 parado, 1 respirando, 2 e 3 conversando (a mão livre se abre), 4 e 5 o ofício (ergue e baixa o que tem na mão: o martelo
// bate, a caneca sobe; quem não leva nada olha para os lados). Ninguém sai do lugar: a pessoa só vira para o herói quando ele
// chega perto, respira, gesticula enquanto conversa (balão de fala ou janela de serviço aberta) e, de vez em quando, faz o ofício.
// O estado de cada pessoa fica em NPCV, pela posição no mapa (zerado ao trocar de mapa). artDraw (39) chama npcQuadro.
const NPCV={},NPC_JAN=['shop','smith','taverna','mentor','pedido','board'];
function npcJanela(){for(const id of NPC_JAN){const e=document.getElementById(id);if(e&&!e.classList.contains('hidden'))return true;}return false;}
function npcQuadro(name,x,y){const k=name+'|'+Math.round(x)+'|'+Math.round(y);
 const s=NPCV[k]||(NPCV[k]={ph:R()*6,of:time+rf(2,8),ofT:-9,d:0});
 const dx=P?P.x-x:0,dy=P?P.y-(y-8):0,dist=hyp(dx,dy),perto=P&&!P.dead&&dist<120;
 if(perto){const a=Math.round(Math.atan2(dx,dy)/(Math.PI/4));s.d=a===0?0:a===1?1:a===-1?4:a===-2?3:a===2?2:dx>=0?2:3;}else s.d=0;
 let st;const fala=TALK.some(q=>q.p&&q.p.id===name&&q.until>time&&hyp(q.x-x,q.y-y)<40);
 if(fala||perto&&dist<60&&npcJanela())st=2+Math.floor(time*2.5+s.ph)%2;
 else{if(time>s.of){s.ofT=time;s.of=time+rf(6,13);}
  st=time-s.ofT<1.6?4+Math.floor((time-s.ofT)*2.5)%2:Math.sin(time*1.6+s.ph)>.55?1:0;}
 return s.d*6+st;}
// trocar de mapa zera o estado (as posições de outro mapa não valem mais)
const _swMapNpc=switchMapNow;switchMapNow=function(){for(const k in NPCV)delete NPCV[k];return _swMapNpc.apply(this,arguments);};

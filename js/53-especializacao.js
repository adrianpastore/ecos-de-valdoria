// Ecos de Valdoria — Visual por especialização (24/12/2026, item 6 do roteiro)
'use strict';
// Cada caminho tem as suas cores na armadura (elmo, peito e botas), nos dois visuais (boneco do 05 e camadas do Blender no 39):
//  • aprendiz: a armadura puxa um terço para as cores do caminho (os detalhes já pegam a cor dele);
//  • promovido: a armadura fica toda nas cores do caminho (o Paladino de dourado, o Necromante de preto e verde…),
//    e uma aura leve na cor do caminho sobe do herói (lookFx do 05, embrulhada aqui).
// A gema da peça (o) continua na cor da raridade, e a arma não muda. espPal é chamada pelo composeGrid (05) e pelo arteHeroi (39);
// o lookKey do heroSpr (05) ganha espKey(), para o boneco ser refeito ao virar aprendiz ou ser promovido.
// ESPV[caminho] = {a: tom do meio, A: sombra, l: brilho, g: detalhe, au: cor da aura}
const ESPV={
 paladino:{a:'#e2bc4e',A:'#9a6c18',l:'#fff2b8',g:'#fffbe8',au:'#ffe58a'},
 berserker:{a:'#a5473a',A:'#561a16',l:'#e2826c',g:'#ff7a2a',au:'#ff5a3a'},
 cavaleiro:{a:'#b4bcca',A:'#626a80',l:'#f4f6fa',g:'#3a62d8',au:'#a8c4ff'},
 bruxo:{a:'#2a3470',A:'#141a40',l:'#5a8ae0',g:'#8af0ff',au:'#7fc8ff'},
 necro:{a:'#3a3a46',A:'#17171d',l:'#6e8f76',g:'#9dff9a',au:'#7dff9a'},
 druida:{a:'#5e8c3c',A:'#2e4a1e',l:'#acd474',g:'#d8f07a',au:'#b8e65a'},
 cacadora:{a:'#8e5c2c',A:'#4a2c12',l:'#d4a466',g:'#ffb444',au:'#ffc070'},
 patrulheira:{a:'#4a7444',A:'#233e1e',l:'#94bc7c',g:'#e0eca8',au:'#c8f0a0'},
 assassina:{a:'#3e2c50',A:'#1a1224',l:'#7e5ca0',g:'#c878ff',au:'#b070ff'}};
const espFase=()=>P&&P.spec&&ESPV[P.spec]?(P.promo>=2?2:1):0;
const espKey=()=>espFase()?P.spec+espFase():'';
const espHex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),espRgb=c=>'#'+c.map(v=>Math.round(v).toString(16).padStart(2,'0')).join('');
const espMix=(a,b,f)=>espRgb(espHex(a).map((v,i)=>v+(espHex(b)[i]-v)*f));
// paleta de uma peça vestida (não a arma) com as cores do caminho; sem caminho, a mesma
function espPal(pal,slot){const f=espFase();if(!f||slot==='arma')return pal;const v=ESPV[P.spec],o=Object.assign({},pal);
 if(f===2){o.a=v.a;o.A=v.A;o.l=v.l;o.g=v.g;}else{for(const k of['a','A','l'])if(pal[k])o[k]=espMix(pal[k],v[k],.35);o.g=v.g;}return o;}
// aura do promovido: faíscas na cor do caminho subindo devagar
const _espLook=lookFx;
lookFx=function(){_espLook();if(espFase()<2||P.form||R()>(QUAL.leve?.06:.14))return;const v=ESPV[P.spec];
 parts.push({x:P.x+rf(-7,7),y:P.y-rf(0,6),vx:rf(-3,3),vy:-rf(10,18),g:0,life:.9,max:.9,color:R()<.7?v.au:v.g,s:1});};

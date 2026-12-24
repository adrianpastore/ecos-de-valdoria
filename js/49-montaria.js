// Ecos de Valdoria — Montaria (24/12/2026, item 11 do roteiro: anda mais rápido fora de combate e desmonta para lutar)
'use strict';
// O mercador de qualquer cidade vende as Rédeas do Cavalo (nível de Base 10, 1500 de ouro), uma vez só; fica em P.ped.montaria
// (sem mudar a versão do save, como os pedidos). Tecla V ou o botão 🐴 do HUD montam e desmontam.
// Montado: 60% mais rápido. Desce sozinho ao atacar, usar habilidade ou levar um golpe, e ao entrar num interior ou masmorra.
// Não monta em combate (3 s depois do último golpe) nem dentro de casas, cavernas e lugares escuros.
// Desenho: o cavalo do Blender (arte/modelos/monstros.py --who cavalo, folha img/arte/montaria.js) e, no clássico, o 'cavalo' daqui.
const MONT={on:false,type:'cavalo',x:0,y:0,moving:false,animT:0},MONT_V=1500,MONT_LV=10,MONT_SPD=1.6;
const montTem=()=>!!(P&&P.ped&&P.ped.montaria);
const montPode=()=>{const M=MAPS[CUR];return!!M&&!(M.interior||M.cave||M.dark);};
const montOn=()=>MONT.on&&MONT.p===P&&montTem(); // MONT.p: o herói que montou (outro herói começa a pé)
const montMul=()=>montOn()?MONT_SPD:1; // chamado pelo update do 02
function montToggle(){if(!P||P.dead)return;if(montOn()){montDesce('Você desceu do cavalo.');return;}
 if(!montTem()){log('Você ainda não tem um cavalo. O mercador da cidade vende as rédeas.','#ffb347');return;}
 if(!montPode()){log('Aqui dentro não dá para montar.','#ffb347');return;}
 if(P.form){log('Volte à forma humana antes de montar.','#ffb347');return;}
 if(time-P.combatT<3){log('Em combate não dá para montar.','#ff6b6b');return;}
 MONT.on=true;MONT.p=P;P.stealth=null;log('Você montou no cavalo. Corra pelos campos!','#ffd24a');montHUD();}
function montDesce(msg,cor){if(!MONT.on)return;MONT.on=false;if(msg)log(msg,cor||'#cfc3a8');montHUD();}
// quem luta desce do cavalo
{const ba=basicAttack;basicAttack=function(){if(MONT.on)montDesce('Você desceu do cavalo para lutar.');return ba.apply(this,arguments);};
 const us=useSkill;useSkill=function(slot){if(MONT.on&&P&&P.bar[slot]&&!((P.cd[P.bar[slot]]||0)>0))montDesce('Você desceu do cavalo para lutar.');return us.apply(this,arguments);};
 const hp=hurtPlayer;hurtPlayer=function(){if(MONT.on&&P&&!P.dead)montDesce('O golpe derrubou você do cavalo!','#ff8a5a');return hp.apply(this,arguments);};
 const sm=switchMapNow;switchMapNow=function(){const r=sm.apply(this,arguments);if(MONT.on&&!montPode())montDesce('Você deixou o cavalo do lado de fora.');return r;};}
// desenho: o cavalo embaixo e o herói sentado na sela (o render do 99 chama no lugar do herói)
const MONT_SC=1.5,MONT_Y=11; // o cavalo 1,5× o desenho, para ficar do tamanho certo perto do herói; MONT_Y = altura da sela
function montDraw(){MONT.x=P.x;MONT.y=P.y;MONT.moving=P.moving;MONT.animT=P.animT*.8;
 const pa=ctx.globalAlpha,e0=ART_E,bob=P.moving&&Math.floor(P.animT*6.4)%2?1:0;shadow(P.x,P.y,14);
 ART_E=MONT;ART_A=null;drawS('cavalo',P.x,P.y,P.face,MONT_SC,P.hitT>0);
 ART_E=e0;const mv=P.moving;P.moving=false;ART_A=null;ctx.globalAlpha=pa*(P.stealth?.35:1);
 const fy=P.y-MONT_Y-bob;ctx.save();ctx.beginPath();ctx.rect(P.x-40,fy-80,80,78);ctx.clip(); // os pés ficam escondidos do outro lado do cavalo
 drawS(heroSpr(),P.x-P.face*1.5,fy,P.face,1,P.hitT>0);ctx.restore();P.moving=mv;ctx.globalAlpha=pa;}
// o cavalo do visual clássico (16×13, de lado, virado para a direita)
def('cavalo',["...........k.k..","..........kmHk..",".........kmHHHk.","........kmHHHkHk","........kmHHkkHn","..kk...kmHHk.kk.",".kmmkkkkSSSHk...",".km.kHHSSSSHk...","..k.kHHHHHHHk...","....khhhhhhHk...","....kHkk.kHkHk..","....kHk..kHk.kHk","....kn...kn...kn"],
 {H:'#9a6236',h:'#c89060',m:'#2e1c14',S:'#8a2a2a',n:'#3a2414'});
// loja: as rédeas ficam num bloco próprio (#shopMont), logo depois do bloco de Valdor (#shopSv, 40), em qualquer cidade
{const rs=renderShopSv;renderShopSv=function(){rs.apply(this,arguments);const sv=$('shopSv');if(!sv||!P)return;let el=$('shopMont');if(!el){el=document.createElement('div');el.id='shopMont';sv.after(el);}
 const tem=montTem(),nv=P.lvl>=MONT_LV;
 el.innerHTML=(`<div class="shoprow"><span><img src="${toURL(SPR.cavalo.n,2)}" alt="" class="pic"> Rédeas do Cavalo<br><small>${tem?'Seu cavalo está esperando. Monte com V ou 🐴 (fora de combate).':`Um cavalo só seu: corre bem mais rápido fora de combate${nv?'':` • a partir do nível ${MONT_LV}`}`}</small></span>${tem?'':`<button class="btn sm gold" data-mont${!nv||P.gold<MONT_V?' disabled':''}>${MONT_V}g</button>`}</div>`);
 const b=el.querySelector('[data-mont]');if(b)b.onclick=()=>{if(P.lvl<MONT_LV)return;if(P.gold<MONT_V){log('Ouro insuficiente.','#ff6b6b');return;}
  P.gold-=MONT_V;P.ped.montaria=1;log('Agora você tem um cavalo! Monte com V ou pelo botão 🐴.','#ffd24a');banner('Seu primeiro cavalo!','Tecla V ou 🐴 para montar');renderShopSv();montHUD();save();};};}
// botão 🐴 no HUD, só para quem tem cavalo
function montHUD(){const b=$('montBtn');if(!b)return;const t=montTem();b.classList.toggle('hidden',!t);b.classList.toggle('on',montOn());}
$('montBtn').onclick=()=>{montToggle();};
setInterval(montHUD,1000);

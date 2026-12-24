// Ecos de Valdoria — Cartas dos monstros (24/12/2026, item 3 do roteiro, "como no Ragnarok"; decidido pelo Claude, o dono pode trocar)
'use strict';
// Todo monstro (e chefe) pode deixar a carta dele: comum 0,4%, elite 3%, chefe 15% (vezes a Sorte, luckMul); servos de chefe e clones não.
// Cada carta dá um bônus que combina com o monstro (quem voa dá esquiva, quem atira de longe dá crítico, quem bate em área dá ataque…)
// e fica mais forte quanto mais alto o nível do lugar onde ele vive (CARTA_LV); carta de chefe vale 2,5×.
// Equipamentos têm espaços para cartas pela raridade (Comum 0, Incomum e Raro 1, Épico e Lendário 2; itSlots). Encaixar é para sempre,
// como no Ragnarok: a carta só vale no item vestido (cartaStats, somado no recalc pelo consStats do 32).
// As cartas soltas ficam em P.cartas ({tipo: quantidade}, sem peso; save sem o campo abre vazio, sem mudar a versão) e aparecem
// no começo da aba Itens da bolsa. Encaixadas ficam no próprio item (it.cards = [tipo, …]), salvo junto com ele.
const CART_EF={atk:['Ataque',.03,1],def:['Defesa',.04,1],hp:['Vida',.04,1],mp:['Mana',.05,1],crit:['Crítico',1.5,0],spd:['Velocidade',3,0],
 dodge:['Esquiva',.012,1],aspd:['Velocidade de ataque',.03,1],luck:['Sorte no saque',.05,1],leech:['Roubo de vida',.008,1],regen:['Recuperação de vida',.12,1],cdr:['Recarga',.015,1]};
const CART_SLOTS=[0,1,1,2,2];
const itSlots=it=>it?(it.slots??CART_SLOTS[it.rar]??0):0;
const cartas=()=>P.cartas||(P.cartas={});
// nível do lugar onde o monstro vive (o menor entre os mapas); chefe: o nível dele
const CARTA_LV={};
function cartaLv(t){if(CARTA_LV[t])return CARTA_LV[t];let lv=99;
 for(const id in MAPS){const M=MAPS[id];if(M.boss===t)lv=Math.min(lv,M.bossLv||M.lv?.[1]||1);if(M.mons&&M.lv&&M.mons.some(m=>m[0]===t))lv=Math.min(lv,M.lv[0]);}
 return CARTA_LV[t]=lv===99?1:lv;}
// o bônus: pelo jeito do monstro, senão por sorteio fixo pelo nome
function cartaEf(t){const d=MDEF[t]||{},h=[...t].reduce((a,c)=>(a*31+c.charCodeAt(0))%9973,7);
 const k=d.boss?['atk','hp','crit','def','aspd'][h%5]:d.steal||t==='mimico'?'luck':d.fly||d.hover?'dodge':d.ranged?'crit':d.slam?'atk':d.pack?'aspd':d.poison?'leech':
  ['hp','mp','regen','def','atk','crit','spd','cdr'][h%8];
 const E=CART_EF[k],tt=clamp((cartaLv(t)-1)/49,0,1),m=(1+2*tt)*(d.boss?2.5:1);let v=E[1]*m;v=E[2]?Math.round(v*1000)/1000:Math.round(v*10)/10;
 return{k,v,txt:`+${E[2]?Math.round(v*1000)/10+'%':v+(k==='crit'||k==='spd'?'%':'')} ${E[0]}`};}
const cartaN=t=>'Carta: '+(MDEF[t]?MDEF[t].n:t);
// soma os bônus das cartas encaixadas no que está vestido (o recalc do 03 chama o consStats, que chama este)
function cartaStats(st){if(!P)return;const pct={atk:0,def:0,hp:0,mp:0};
 for(const s in P.equip){const it=P.equip[s];if(!it||!it.cards)continue;for(const t of it.cards){if(!MDEF[t])continue;const e=cartaEf(t);if(e.k in pct)pct[e.k]+=e.v;else st[e.k]=(st[e.k]||0)+e.v;}}
 st.atk*=1+pct.atk;st.def*=1+pct.def;st.hp*=1+pct.hp;st.mp*=1+pct.mp;}
{const cs=consStats;consStats=function(st){cs.apply(this,arguments);cartaStats(st);};}
// queda
function dropCarta(m){if(!MDEF[m.type]||m.owner||m.d.clone)return;const ch=m.boss?.15:m.elite?.03:.004;
 if(R()<ch*luckMul())dropLoot(m.x,m.y,{kind:'carta',carta:m.type});}
{const dc=dropCons;dropCons=function(m){dc.apply(this,arguments);dropCarta(m);};}
function pegaCarta(l){const C=cartas();C[l.carta]=(C[l.carta]||0)+1;log(`Você pegou ${cartaN(l.carta)}!`,'#ffe08a');banner('Uma carta!',cartaN(l.carta)+' • '+cartaEf(l.carta).txt);
 if(!bagEl.classList.contains('hidden'))renderBag();}
// desenho: um cartão de pergaminho com o monstro dentro (24×32; no chão vai pela metade, nítido com a tela em dobro)
const CART_CV={};
function cartaCv(t){const k=t+(ARTE.on?'n':'v');if(CART_CV[k])return CART_CV[k];const c=cnv(24,32),x=c.getContext('2d');x.imageSmoothingEnabled=false;
 x.fillStyle='#1b1320';x.fillRect(0,0,24,32);x.fillStyle='#8a6a20';x.fillRect(1,1,22,30);x.fillStyle='#f0e2b8';x.fillRect(2,2,20,28);
 x.fillStyle='#d8c490';x.fillRect(2,24,20,6);x.fillStyle=MDEF[t]&&MDEF[t].boss?'#c8a040':'#7a5a9a';x.fillRect(2,2,20,2);
 let im=null;const a=ARTE.on&&ARTE.spr[t];if(a&&arteOk(a.g))im=arteQuadro(a,a.d>1?a.f:0,false); // de lado (SE): de frente, quem voa vira um riscoif(!im&&SPR[t])im=SPR[t].n;
 if(im){const b=cartaBox(im),s=Math.min(18/b[2],19/b[3],1),w=b[2]*s,h=b[3]*s;x.drawImage(im,b[0],b[1],b[2],b[3],Math.round(12-w/2),Math.round(24-h),Math.round(w),Math.round(h));}
 x.fillStyle='#8a6a20';for(let i=0;i<3;i++)x.fillRect(7+i*4,26,2,2);
 return CART_CV[k]=c;}
// o retângulo do desenho sem a folga transparente em volta
function cartaBox(im){const w=im.width,h=im.height,d=im.getContext?im.getContext('2d').getImageData(0,0,w,h).data:null;if(!d)return[0,0,w,h];let x0=w,y0=h,x1=-1,y1=-1;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(d[(y*w+x)*4+3]>20){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}return x1<0?[0,0,w,h]:[x0,y0,x1-x0+1,y1-y0+1];}
const cartaIcon=t=>toURL(cartaCv(t),2);
function drawCartaChao(l,y,tt){ctx.fillStyle=`rgba(255,220,120,${.2+Math.sin(tt*4+l.x)*.1})`;ctx.beginPath();ctx.ellipse(l.x,l.y-1,9,4,0,0,6.29);ctx.fill();shadow(l.x,l.y,3);
 ctx.drawImage(cartaCv(l.carta),Math.round(l.x-6),Math.round(y-16+Math.sin(tt*3+l.x)),12,16);}
// bolsa: as cartas no começo da aba Itens, e o encaixe pelo detalhe da carta
function cartaEntries(E){const C=cartas();for(const t of Object.keys(C).sort())if(C[t]>0)E.push({key:'car:'+t,img:cartaIcon(t),n:C[t],name:cartaN(t),border:'#c8a040'});}
function cartaLivres(){const L=[];for(const s of SLOTS_C){const it=P.equip[s];if(it&&(it.cards||[]).length<itSlots(it))L.push([it,1]);}
 for(const it of P.inv)if((it.cards||[]).length<itSlots(it))L.push([it,0]);return L;}
const SLOTS_C=['arma','elmo','peito','botas','anel'];
function cartaDetail(t){const n=cartas()[t];if(!n||!MDEF[t])return null;const e=cartaEf(t),L=cartaLivres();
 const h=`<h3 style="color:#c8a040">${cartaN(t)}</h3><div class="meta">Carta • ${n} na bolsa • sem peso • monstro de nível ${cartaLv(t)}</div><div class="pos">${e.txt}</div>`+
  `<div style="font-size:13px;margin-top:4px">Encaixe num equipamento com espaço livre. O bônus vale enquanto você o veste, e a carta fica nele para sempre.</div>`;
 const acts=L.length?L.slice(0,8).map(([it,eq],i)=>`<button class="btn sm${eq?' gold':''}" data-a="enc${i}">Encaixar em ${it.name}${eq?' (vestido)':''}</button>`).join('')
  :`<span style="color:var(--muted);font-size:13px">Nenhum equipamento com espaço livre. Itens Incomuns e Raros têm 1 espaço; Épicos e Lendários, 2.</span>`;
 return[h,acts];}
function cartaAction(a,t){if(!a.startsWith('enc'))return;const L=cartaLivres(),p=L[+a.slice(3)];if(!p||!(cartas()[t]>0))return;const it=p[0];
 if((it.cards||[]).length>=itSlots(it))return;it.cards=(it.cards||[]).concat(t);if(!--cartas()[t])delete cartas()[t];
 log(`${cartaN(t)} encaixada em ${it.name}.`,'#ffe08a');recalc();}
// detalhe de um equipamento (99): os espaços e as cartas dele
function cartaSlotsHTML(it){const n=itSlots(it);if(!n)return'';const C=it.cards||[];let h=`<div class="cartas">Espaços para cartas:`;
 for(let i=0;i<n;i++){const t=C[i];h+=t&&MDEF[t]?` <span class="carta" title="${cartaN(t)}"><img src="${cartaIcon(t)}" alt=""> ${cartaEf(t).txt}</span>`:` <span class="carta vazio">vazio</span>`;}
 return h+'</div>';}

// Ecos de Valdoria — Pedidos de quem presta serviço em Valdor (item 18 do roteiro; plano aprovado pelo dono em 14/10/2026, feito em 08/12/2026)
'use strict';
// Brígida (bar), Bento (mercador), Elara e Gorvan (ferreiro) também pedem ajuda, uma vez só, como os moradores (28). O pedido aparece no topo
// da janela de serviço da pessoa, com "!"/"?" sobre ela e entrada no diário (29). O prêmio, além de ouro e da XP de um nível, melhora o próprio
// serviço, e só em Valdor: Hidromel da Brígida no bar (+3 em todos os atributos por 10 min), Pergaminho de Retorno na banca do Bento (120g),
// resets pela metade com a Elara (não com a Selene nem com a Kaya) e, com o Gorvan, o item nunca quebra no refino.
// Estado em P.ped['sv_'+id] (1 aceito, 2 entregue), sem mudar a versão do save. Os itens que brilham no chão usam o COLD do 28.

// ================== ITENS DE PEDIDO ==================
Object.assign(COLD,{favo:{maps:{floresta:8},v:'Pegar'},caixote:{maps:{pantano:6},v:'Pegar'},diarioH:{maps:{ruinas:1},v:'Pegar'}});
for(const[k,n,c,d]of[['favo','Favo de Mel','#e8a830','Favo dourado das abelhas da Floresta Verdejante. A Brígida faz hidromel com ele.'],
 ['caixote','Caixote do Bento','#a8743c','Caixote da carroça do Bento, saqueada no Pântano Sombrio. Ainda tem a marca da banca.'],
 ['diarioH','Diário de Hálion','#3a5a9a','O caderno de capa azul do estudioso Hálion, perdido nas Ruínas Esquecidas.']])LOOTM[k]={n,c,w:1,v:0,q:1,d};
Object.assign(MATSHP,{
 favo:[["...dddddd...","..dCCcCCCd..",".dCcCdCcCCd.","dCCdCCdCCdCd","dCcCCcCCcCCd","dCCdCCdCCdCd","dCcCCcCCcCCd",".dCCdCCdCCd.","..dCCCCCCd..","...dddddd...","....e..e....",".....ee....."],{e:'#ffe080'}],
 caixote:[["dddddddddddd","dCCCCCCCCCCd","dCeeeeeeeeCd","dCeCCCCCCeCd","dCeCffffCeCd","dCeCffffCeCd","dCeCCCCCCeCd","dCeeeeeeeeCd","dCCCCCCCCCCd","dddddddddddd"],{e:'#6a4222',f:'#e8d090'}],
 diarioH:[["..dddddddd..",".dCCCCCCCCd.","dCcCCCCCCCd.","dCcCCeeCCCdf","dCcCeffeCCdf","dCcCCeeCCCdf","dCcCCCCCCCdf","dCcCCCCCCCdf","dCcCCCCCCCd.",".dddddddddd."],{e:'#e8c048',f:'#f0e8d0'}]});
for(const k of['favo','caixote','diarioH'])defMat(k);

// ================== O HIDROMEL DA BRÍGIDA (um consumível do 32) ==================
CONS.hidromel={n:'Hidromel da Brígida',c:'#e8a830',p:{e:'#f4ecd8',f:'#8a5a30'},e:{attr:3,t:600},
 s:["...ff...","..dCCd..","..dccd..",".dCCCCd.","dCeeeeCd","dCeccCCd","dCeCCCCd","dCeeeeCd","dCCCCCCd",".dddddd."]};
def('con_hidromel',olM(CONS.hidromel.s),Object.assign({C:'#e8a830',c:shadeHex('#e8a830',.45),d:shadeHex('#e8a830',-.35),w:'#ffffff'},CONS.hidromel.p));
const HIDRO_V=300,RET_V=120;
{const ae=attrEff;attrEff=function(){const a=ae();if(consOn('attr'))for(const k in a)a[k]+=CONS.hidromel.e.attr;return a;};
 const cd=consDesc;consDesc=e=>e.attr?`+${e.attr} em todos os atributos por ${ctf(e.t)}.`:cd(e);
 const ct=consDetail;consDetail=id=>{if(id!=='hidromel')return ct(id);const C=CONS[id],n=P.cons[id],t=P.consAt[id];if(!n)return null;
  return[`<h3>${C.n}</h3><div class="meta">Consumível • ${n} na bolsa • peso ${WCON} cada</div><div>${consDesc(C.e)} Só no bar da Brígida, em Valdor.</div>`+(t>0?`<div class="pos">Ativo: faltam ${mmss(t)}. Tomar outro renova o tempo.</div>`:''),
   `<button class="btn sm gold" data-a="use">Tomar</button><button class="btn sm" data-a="drop1">Descartar 1</button>`];};}

// ================== OS PEDIDOS ==================
// w = qual serviço (janela) mostra o pedido; lv = nível sugerido (XP de um nível inteiro nele); itens = [[material, quantos]]
const SERV=[
 {id:'brigida',w:'bar',n:'Brígida',c:'#ffb070',lv:6,t:'Mel para o hidromel',itens:[['favo',6]],g:200,
  pede:'Meu hidromel é famoso em Valdor, mas o mel acabou! Na Floresta Verdejante as abelhas fazem favos que brilham no meio do mato. Me traz 6? Eu guardo uma garrafa para você.',
  ok:'Que cheiro! Já vai para o barril. Agora o Hidromel da Brígida está no cardápio: um gole e você fica mais forte em tudo. Para você, sempre tem.',
  extra:'Prêmio extra: o Hidromel da Brígida passa a ser vendido no bar de Valdor (+3 em todos os atributos por 10 minutos).'},
 {id:'bento',w:'merc',n:'Mercador Bento',c:'#ffd24a',lv:13,t:'A carga roubada',itens:[['caixote',4]],g:400,
  pede:'Uma carroça minha atravessava o Pântano Sombrio e foi saqueada! Os caixotes ficaram espalhados no meio da lama. Recupere 4 para mim, e eu te conto um segredo do meu estoque.',
  ok:'Minhas mercadorias, e inteiras! O segredo: um mago de Arcádia me vende Pergaminhos de Retorno. Eu só guardava para os amigos, e agora você é um deles. 120 de ouro cada, aqui na banca.',
  extra:'Prêmio extra: a banca do Bento passa a vender o Pergaminho de Retorno (120g).'},
 {id:'elara',w:'elara',n:'Mestra Elara',c:'#d9a0ff',lv:17,t:'O diário de Hálion',itens:[['diarioH',1]],g:500,
  pede:'Um velho amigo, o estudioso Hálion, foi às Ruínas Esquecidas ler as inscrições antigas e nunca voltou. Os orcs falam de um caderno de capa azul no meio das pedras. Se encontrar o diário dele, traga para mim. Preciso saber o que ele descobriu.',
  ok:'O diário do Hálion... Obrigada. Veja a última página: "As inscrições não são dos reis antigos. São avisos. Quem ergueu estas ruínas também ouvia os ecos, e foi por isso que tudo caiu." Então não é a primeira vez que Vorhan sussurra para Valdoria. Como agradecimento, daqui em diante redistribuo seus pontos pela metade do preço.',
  extra:'Prêmio extra: com a Mestra Elara, redistribuir a árvore e os atributos passa a custar a metade.'},
 {id:'gorvan',w:'smith',n:'Ferreiro Gorvan',c:'#ff9a5a',lv:22,t:'Um martelo digno de Brannar',itens:[['wyrm',1],['golem',5]],g:800,
  pede:'Quero forjar um martelo digno de Brannar. Preciso de uma Escama Carmesim do Wyrm, que aguenta o calor da forja, e de 5 Núcleos de Pedra dos Golens das Ruínas. Traga isso e eu te faço uma promessa de ferreiro.',
  ok:'Olhe só este martelo... Brannar ficaria orgulhoso. E promessa de ferreiro se cumpre: daqui em diante, comigo o seu item nunca quebra no refino. Se der errado, você perde só o ouro e o minério.',
  extra:'Prêmio extra: com o Gorvan, o item nunca quebra no refino (se falhar, perde só o ouro e o material).'}];
const svQ=id=>SERV.find(q=>q.id===id);
const svS=q=>{const s=(P&&P.ped||{})['sv_'+q.id];return s===2?'feito':s===1?(q.itens.every(([m,n])=>(P.mats[m]||0)>=n)?'pronta':'aceita'):'livre';};
const svOk=id=>!!P&&!!P.ped&&P.ped['sv_'+id]===2;
const naValdor=()=>{const M=MAPS[CUR]||{};return(M.town?CUR:M.city)==='valdor';};
const svOnde=m=>COLD[m]?Object.keys(COLD[m].maps).map(k=>MAPS[k].n).join(' e '):'de '+MDEF[m].n;

// o cartão no topo da janela de serviço (some depois de entregue; o prêmio aparece no próprio serviço)
function svCard(w){if(!P||!naValdor())return '';const q=SERV.find(s=>s.w===w);if(!q)return '';const st=svS(q);if(st==='feito')return '';
 if(w==='elara'&&ecoQuer())return ''; // primeiro a conversa dos Ecos (38)
 return `<div class="mcard ${st}" style="border-left:5px solid ${q.c}"><div class="mt"><b>${q.t}</b><small>pedido de ${q.n} • nível sugerido ${q.lv}+</small></div><p>"${q.pede}"</p>`+
  q.itens.map(([m,n])=>`<div class="mr"><span><img src="${matIcon(m)}" alt="" class="pic"> <b>${n}× ${LOOTM[m].n}</b> <small class="muted">(${svOnde(m)})</small></span><span>${st==='livre'?'':Math.min(P.mats[m]||0,n)+'/'+n}</span></div>`).join('')+
  `<div class="mr"><span>Recompensa</span><span>💰 ${q.g}g • ✨ ${xpNeed(q.lv)} XP</span></div><p class="muted" style="margin:4px 0">${q.extra}</p><div class="acts">`+
  (st==='livre'?`<button class="btn sm gold" data-sv="aceitar">Aceitar</button>`:st==='pronta'?`<button class="btn sm gold" data-sv="entregar">Entregar</button>`
   :`<span class="muted">${q.itens.some(([m])=>COLD[m])?'Procure o brilho no chão e no minimapa.':'Os monstros deixam cair o que foi pedido.'}</span>`)+`</div></div>`;}
// põe o cartão no começo de um corpo de janela e liga os botões (re: função que redesenha a janela)
function svPoe(B,w,re){const h=svCard(w);if(!h)return;B.insertAdjacentHTML('afterbegin',h);B.querySelectorAll('[data-sv]').forEach(b=>b.onclick=()=>{svAction(w,b.dataset.sv);re();});}
function svAction(w,a){const q=SERV.find(s=>s.w===w);if(!q||!P)return;const k='sv_'+q.id,st=svS(q);P.ped=P.ped||{};
 if(a==='aceitar'&&st==='livre'){P.ped[k]=1;log(`Pedido aceito: ${q.t} (${q.n}).`,'#ffe3a0');save();}
 else if(a==='entregar'&&st==='pronta'){for(const[m,n]of q.itens){P.mats[m]-=n;if(!P.mats[m])delete P.mats[m];}P.ped[k]=2;const xp=xpNeed(q.lv);
  P.gold+=q.g;banner('Pedido cumprido!',q.t);log(`${q.n}: "${q.ok}"`,q.c);log(`+${q.g}g`,'#ffd24a');log(q.extra,'#ffd24a');addText(P.x,P.y-30,'+'+xp+' XP','#d6a8ff');gainXp(xp);save();}}
// quanto ainda falta juntar de um item (para o brilho do chão, 28)
function svFalta(mat){let f=0;if(P&&P.ped)for(const q of SERV)if(P.ped['sv_'+q.id]===1)for(const[m,n]of q.itens)if(m===mat)f=Math.max(f,n-(P.mats[m]||0));return f;}
{const cf=colFalta;colFalta=m=>Math.max(cf(m),svFalta(m));
 const pn=pedNote;pedNote=function(mat){pn(mat);if(!P||!P.ped)return;for(const q of SERV){if(P.ped['sv_'+q.id]!==1)continue;const it=q.itens.find(([m])=>m===mat);if(!it)continue;const n=P.mats[mat]||0;
  if(n<=it[1])log(`${q.t}: ${LOOTM[mat].n} ${n}/${it[1]}`,'#ffe3a0');if(n===it[1]&&svS(q)==='pronta')log(`Tudo pronto! Volte a Valdor e fale com ${q.n}.`,'#ffd24a');}};}

// ================== AS JANELAS DE SERVIÇO ==================
// Bar: o cartão e, depois do pedido, o hidromel (só no bar de Valdor)
{const rt=renderTaverna;renderTaverna=function(){rt();const B=$('tavernaBody');if(!P||!naValdor())return;
 if(svOk('brigida')){const n=P.cons.hidromel||0,t=P.consAt.hidromel;
  B.querySelector('.flav').insertAdjacentHTML('afterend',`<div class="shoprow ton"><img src="${conIcon('hidromel')}" alt=""><span><b>${CONS.hidromel.n}</b><br><small>+3 em todos os atributos por 10 minutos${n?` • você tem ${n}`:''}${t>0?` • ativo: ${mmss(t)}`:''}</small></span><button class="btn sm gold" data-hid${P.gold<HIDRO_V?' disabled':''}>${HIDRO_V}g</button></div>`);
  B.querySelector('[data-hid]').onclick=()=>{if(!canCarry(WCON)){heavyMsg();return;}if(P.gold<HIDRO_V){log('Ouro insuficiente.','#ff6b6b');return;}
   P.gold-=HIDRO_V;P.cons.hidromel=(P.cons.hidromel||0)+1;log('Comprou 1 Hidromel da Brígida. Tome pela bolsa (aba Consumíveis).','#ffd24a');renderTaverna();save();};}
 svPoe(B,'bar',renderTaverna);};}
// Mercador: a loja é fixa no index.html; o pedido e o pergaminho entram num bloco próprio, logo depois da fala (o openShop do 99 chama)
function renderShopSv(){let el=$('shopSv');if(!el){el=document.createElement('div');el.id='shopSv';shopEl.querySelector('.flav').after(el);}el.innerHTML='';
 if(!P||!naValdor())return;
 if(svOk('bento')){el.innerHTML=`<div class="shoprow"><span><img src="${conIcon('retorno')}" alt="" class="pic"> Pergaminho de Retorno<br><small>Leva você de volta à última cidade${P.cons.retorno?` • você tem ${P.cons.retorno}`:''}</small></span><button class="btn sm" data-ret>${RET_V}g</button></div>`;
  el.querySelector('[data-ret]').onclick=()=>{if(!canCarry(WCON)){heavyMsg();return;}if(P.gold<RET_V){log('Ouro insuficiente.','#ff6b6b');return;}
   P.gold-=RET_V;P.cons.retorno=(P.cons.retorno||0)+1;log('Comprou 1 Pergaminho de Retorno (aba Consumíveis).','#ffd24a');renderShopSv();save();};}
 svPoe(el,'merc',renderShopSv);}
// Elara: o cartão logo depois da conversa dos Ecos e, depois do pedido, os resets pela metade (só com ela)
const svMeia=()=>MENT_W==='elara'&&svOk('elara');
{const rm=renderMentor;renderMentor=function(){rm();const b=$('mentorBody');if(!P||MENT_W!=='elara')return;
 if(svMeia()){const r=b.querySelector('[data-act="respec"]'),a=b.querySelector('[data-act="attrReset"]');
  if(r)r.textContent=Math.ceil(respecCost()/2)+'g';if(a)a.textContent=Math.ceil(ATTR_RESET/2)+'g';}
 const h=svCard('elara');if(!h)return;const eco=b.querySelector('[data-act^="eco"]');
 if(eco)eco.insertAdjacentHTML('afterend',h);else b.insertAdjacentHTML('afterbegin',h);
 b.querySelectorAll('[data-sv]').forEach(x=>x.onclick=()=>{svAction('elara',x.dataset.sv);renderMentor();});};
 // metade do preço: devolve a outra metade antes, e a tira de novo se não deu
 const meia=(f,c)=>function(){if(!svMeia())return f();const d=c()-Math.ceil(c()/2);P.gold+=d;const r=f();if(r===false)P.gold-=d;return r;};
 respec=meia(respec,()=>respecCost());attrReset=meia(attrReset,()=>ATTR_RESET);}
// Gorvan: o cartão e, depois do pedido, o item não quebra mais (só com ele, em Valdor)
{const rs=renderSmith;renderSmith=function(){rs();const B=$('smithBody');if(!P||!naValdor())return;
 if(svOk('gorvan'))B.querySelectorAll('.neg').forEach(e=>{if(/quebrar/.test(e.textContent))e.outerHTML='<span class="pos">se falhar, o item não quebra (promessa do Gorvan)</span>';});
 svPoe(B,'smith',renderSmith);};
 const rf_=refine;refine=function(it,roll=R){if(svOk('gorvan')&&naValdor()){let n=0;const r0=roll;roll=()=>++n===2?1:r0();}return rf_(it,roll);};}

// ================== "!" E "?", DIÁRIO ==================
// sobre a pessoa, só quando ela está no mapa (chamada junto com o pedMarks do 28, pelo drawLabels do 04)
{const pm=pedMarks;pedMarks=function(lab,tt){pm(lab,tt);if(!P||!naValdor())return;
 for(const[w,o,dy]of[['bar',BAR,-58],['merc',NPC,-38],['elara',MENTOR,-31],['smith',SMITH,-42]]){if(o.x<0)continue;const q=SERV.find(s=>s.w===w),st=svS(q);if(st==='feito')continue;
  if(w==='elara'&&(ecoQuer()||mentorAlert('elara')))continue; // ela já tem o "!" dos Ecos ou da classe
  ctx.font='800 24px Cinzel,serif';lab(st==='livre'?'!':'?',o.x,o.y+dy+Math.sin(tt*4)*1.5,st==='aceita'?'#b8b0a0':'#ffd24a');ctx.font='700 13px "Alegreya Sans",sans-serif';}};}
{const da=diaAbertas;diaAbertas=function(){const L=da();for(const q of SERV){if(P.ped['sv_'+q.id]!==1)continue;const ok=svS(q)==='pronta';
  L.push({t:q.t,s:`${q.n} • Valdor`,p:ok?`Pronto! Volte a Valdor e fale com ${q.n}.`:q.pede,prog:q.itens.map(([m,n])=>[LOOTM[m].n+(COLD[m]?' ('+svOnde(m)+')':''),P.mats[m]||0,n]),ok,cor:q.c});}return L;};
 const df=diaFeitas;diaFeitas=function(){const L=df();for(const q of SERV)if(P.ped['sv_'+q.id]===2)L.push({t:q.t,s:`${q.n} • Valdor`,p:q.extra.replace('Prêmio extra: ',''),cor:q.c});return L;};
 const dn=diaNovos;diaNovos=function(){return dn()+SERV.filter(q=>!P.ped['sv_'+q.id]&&q.lv<=P.lvl+3).map(q=>`<li><b>${q.n}</b>, em Valdor, tem um pedido para você <small class="muted">(nível ${q.lv}+)</small></li>`).join('');};}

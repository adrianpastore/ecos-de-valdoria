// Ecos de Valdoria — Janelas da árvore de habilidades e da Mestra Elara
'use strict';
// ================== SPRITES NOVOS ==================
def('urso',["","","...kk......kk...","..kBBk....kBBk..","..kBbkkkkkkbBk..","...kbbbbbbbbk...","..kbbebbbbebbk..","..kbbbbnnbbbbk..","..kbbbnkknbbbk..","..kBbbbnnbbbBk..",".kBBbbbbbbbbBBk.",".kBbbbbbbbbbbBk.","kBBbbbbbbbbbbBBk","kBbbkbbbbbbkbbBk",".kbbk.kkkk.kbbk.",".kkkk......kkkk."],{b:'#8a5a32',B:'#5e3a1e',e:K,n:'#c89a6a'});
def('mentora',["......kkkk......",".....kVVVVk..o..","....kVvvvvVk.y..","....khhhhhhk.y..","....khsesehk.y..","....khssssshky..",".....kSSSSk..y..","....kvvvvvvksy..","...kvvvgvvvvky..","...kvvvgvvvvky..","..kvvvvgvvvvky..","..kVVVVVVVVVky..","...kkkkkkkkk.y.."],
{V:'#4a2a6a',v:'#7a4ab0',h:'#e8e0f0',s:'#f1c7a0',S:'#c8906c',e:K,g:'#e8b43c',o:'#d9a0ff',y:'#6a4526'});
function genPool(w1,w2){const c=cnv(16,10),x=c.getContext('2d');for(let y=0;y<10;y++)for(let i=0;i<16;i++){const d=hyp((i-7.5)/7.5,(y-5)/4.6);if(d>1)continue;x.fillStyle=d>.82?K:d>.62?'#8d8778':(y<4?w2:w1);x.fillRect(i,y,1,1);}return c;}
reg('pool0',genPool('#5a2a6a','#8a4aa0'));reg('pool1',genPool('#2f6fb0','#8cc8ff'));

// ================== DESENHO EXTRA ==================
function drawStatus(m,tt){if(!(m.rootT>0))m.rzT=0;if(m.rootT>0&&!efRaizes(m)){ctx.strokeStyle='#6ab03a';ctx.lineWidth=1;for(let i=-1;i<=1;i++){ctx.beginPath();ctx.moveTo(m.x+i*m.r*.6,m.y+1);ctx.quadraticCurveTo(m.x+i*m.r+Math.sin(tt*6+i)*2,m.y-6,m.x+i*m.r*.3,m.y-10);ctx.stroke();}}
 if(m.curse&&m.curse.t>0&&R()<.15)parts.push({x:m.x+rf(-m.r,m.r),y:m.y-rf(0,mh(m)),vx:0,vy:-15,g:0,life:.5,max:.5,color:'#b070ff',s:1});}
function drawExtra(e,tt){const o=e.o;
 if(e.t===6){ctx.fillStyle='rgba(120,255,140,.25)';ctx.beginPath();ctx.ellipse(o.x,o.y,7,3,0,0,6.29);ctx.fill();shadow(o.x,o.y,5);
  ctx.globalAlpha=o.temp&&o.temp<3?.5+Math.sin(tt*20)*.3:1;if(o.alpha){ctx.fillStyle='rgba(255,200,80,.3)';ctx.beginPath();ctx.ellipse(o.x,o.y,12,5,0,0,6.29);ctx.fill();}drawS(o.spr||'esqueleto',o.x,o.y-(o.moving&&Math.floor(o.animT*8)%2?1:0),o.face,o.sc||.9,o.hitT>0);ctx.globalAlpha=1;
  ctx.fillStyle='rgba(0,0,0,.7)';ctx.fillRect(o.x-7,o.y-17,14,2);ctx.fillStyle='#5dff7a';ctx.fillRect(o.x-7,o.y-17,14*Math.max(0,o.hp/o.maxHp),2);}
 else if(e.t===7){shadow(o.x,o.y,6);drawS('mentora',o.x,o.y);}
 else if(e.t===9)drawCol(o,tt);
 else if(e.t===8){drawS(o.state==='pure'?'pool1':'pool0',o.x,o.y);if(o.state!=='pure'&&R()<.25)parts.push({x:o.x+rf(-6,6),y:o.y-4,vx:0,vy:-18,g:0,life:.8,max:.8,color:'#b070ff',s:1});}}
// w: 'elara', 'selene' ou 'kaya' (só a mestra que cuida do herói, mentorOf no 03, mostra o "!"); sem w, qualquer uma
function mentorAlert(w){if(!P||!hasTree(P.cls)||(w&&mentorOf()!==w))return false;return(P.jlvl>=10&&!P.spec&&!P.quest)||(P.quest&&P.quest.done)||(P.spec&&P.promo<2&&P.jlvl>=25);}
function drawLabels(sx,sy,tt){ctx.font='700 13px "Alegreya Sans",sans-serif';ctx.lineWidth=3;ctx.strokeStyle='rgba(0,0,0,.85)';
 const lab=(t,x,y,c)=>{ctx.strokeText(t,sx(x),sy(y));ctx.fillStyle=c;ctx.fillText(t,sx(x),sy(y));};
 lab('Mestra Elara',MENTOR.x,MENTOR.y-24,'#d9a0ff');lab(cidP().bar[0],BAR.x,BAR.y-44,'#ffb070'); // taverneira do bar da Guilda (20)
 const bang=(x,y)=>{ctx.font='800 24px Cinzel,serif';lab('!',x,y+Math.sin(tt*4)*1.5,'#ffd24a');ctx.font='700 13px "Alegreya Sans",sans-serif';};
 if(mentorAlert('elara')||ecoQuer())bang(MENTOR.x,MENTOR.y-31);for(const q of TALK)if(MENTN[q.p.id]&&mentorAlert(q.p.id))bang(q.x,q.y-37); // mestres de classe (Selene, Kaya)
 portalLabels(lab);drawTalk(sx,sy,lab);pedMarks(lab,tt);seloMarks(lab,tt);for(const n of nascs)if(n.state!=='pure')lab('Nascente Corrompida',n.x,n.y-12,'#d9a0ff');}
function promptText(it){return it.kind==='smith'?`[E] Falar com ${cidP().smith[0].replace(/^(\S+) (.+)/,(m,c,n)=>n+' ('+c.toLowerCase()+')')}`:it.kind==='bar'?`[E] Falar com a taverneira ${cidP().bar[0]}`:it.kind==='col'?`[E] ${COLD[it.o.mat].v} ${LOOTM[it.o.mat].n}`:it.kind==='talk'?`[E] ${it.o.p.id===MENT_CLS[P.cls]||it.o.p.ped&&pedState(it.o.p)!=='feito'?'Falar':'Conversar'} com ${it.o.p.n}`:it.kind==='board'?'[E] Ver o mural de missões':it.kind==='npc'?'[E] Falar com o mercador':it.kind==='mentor'?'[E] Falar com a Mestra Elara':it.kind==='nasc'?'[E] Purificar a nascente':`[E] Abrir ${CHN[it.o.mimic?2:it.o.tier]}`;}
let hinted10=false;
function hudExtra(){arteRetrato();const q=P.quest,el=$('quest'),[mn,mw]=MENTN[mentorOf()];el.classList.toggle('hidden',!q);
 if(q)el.innerHTML=q.done?`<b>Prova concluída</b><br>Volte à ${mn}, ${mw}.`:`<b>${SPECS[q.spec].ap}</b><br>${SPECS[q.spec].trial.t}: ${q.prog}/${q.goal}`;
 const f=ptsFree(),fa=attrFree();$('treeBadge').textContent=f>0?f:'';$('attrBadge').textContent=fa>0?fa:'';
 if(!hinted10&&mentorAlert()&&!P.spec){hinted10=true;log(`A ${mn} quer falar com você sobre o seu futuro. ${mentorOf()==='elara'?'Ela atende':'Ela espera'} ${mw}${mentorOf()==='selene'?', ao norte de Valdor':''}.`,'#d9a0ff');}seloTick();ecoTick();diaBadge();} // selo do diário (29)

// ================== ÁRVORE ==================
let treeTab='mago',treeSel=null;
function toggleTree(){const el=$('tree'),show=el.classList.contains('hidden');el.classList.toggle('hidden',!show);if(show){if(!classTrees().includes(treeTab))treeTab=CT().base;if(P.spec&&treeTab===CT().base&&ptsFree()>0)treeTab=P.spec;renderTree();}}
function tierLabel(t,nodes){const s=SK[nodes[0]],base=s.tree===CT().base,lv=Math.min(...nodes.map(n=>SK[n].lvl))-(base?0:10);
 let r=`Andar ${t} • `+(base?`Classe ${lv}`:lv<=1?'ao entrar no caminho':`Classe ${lv} no caminho`);if(s.pts)r+=` e ${s.pts} pontos neste caminho`;if(s.promo)r+=' e promoção';return r;}
function renderTree(){const body=$('treeBody'),tabs=$('treeTabs'),det=$('treeDet');
 if(!hasTree(P.cls)){$('treePts').textContent='';tabs.innerHTML='';det.innerHTML='';body.innerHTML=`<p class="flav">A árvore do ${CL[P.cls].nome} ainda está sendo escrita. Por enquanto, só o Mago e o Guerreiro têm caminhos para evoluir.</p>`;return;}
 $('treePts').textContent=`${ptsFree()} ponto(s) livre(s)`;if(!classTrees().includes(treeTab)){treeTab=CT().base;treeSel=null;}
 tabs.innerHTML='';for(const t of classTrees()){const b=document.createElement('button');b.className='btn sm tab'+(t===treeTab?' on':'');
  const locked=t!==CT().base&&P.spec!==t;b.textContent=(t===CT().base?CT().ic+' ':SPECS[t].ic+' ')+TREES[t]+(locked?' 🔒':'');b.onclick=()=>{treeTab=t;treeSel=null;renderTree();};tabs.append(b);}
 const ids=Object.keys(SK).filter(id=>SK[id].tree===treeTab);let h='';
 if(treeTab!==CT().base&&P.spec!==treeTab)h+=`<p class="flav">${P.spec?'Você seguiu outro caminho.':`Complete a prova da ${MENTN[mentorOf()][0]} no nível de Classe 10 para abrir este caminho.`} ${SPECS[treeTab].d}</p>`;
 body.innerHTML=h;
 for(const t of[1,2,3]){const ns=ids.filter(id=>SK[id].tier===t);if(!ns.length)continue;const w=document.createElement('div');w.className='tier';w.innerHTML=`<h4>${tierLabel(t,ns)}</h4>`;const g=document.createElement('div');g.className='nodes';
  for(const id of ns){const s=SK[id],r=rk(id),b=document.createElement('button');b.className='node'+(r?' has':'')+(!canLearn(id)?' can':'')+(canLearn(id)&&!r?' lock':'')+(s.act?'':' pas')+(treeSel===id?' sel':'');
   b.innerHTML=`<span class="ni">${skIcHTML(id)}</span><span class="nn">${s.n}</span><span class="nr">${r}/${s.max}${s.act?'':' • passiva'}</span>`;b.onclick=()=>{treeSel=id;renderTree();};g.append(b);}
  w.append(g);body.append(w);}
 if(!treeSel){det.innerHTML='<span style="color:var(--muted)">Toque numa habilidade para ver o que ela faz. Contorno verde: pode aprender agora. Tracejado: passiva.</span>';return;}
 const id=treeSel,s=SK[id],r=rk(id);let d=`<h3>${skIcHTML(id)} ${s.n}</h3><div class="meta">${s.act?`Ativa • ${Math.round(s.mp*(1-P.st.mpCut))} de mana • recarga ${+(s.cd*(1-P.st.cdr)).toFixed(1)}s`:'Passiva'} • rank ${r}/${s.max}</div>`;
 if(r)d+=`<div><b>Atual:</b> ${s.d(eff(id,r))}</div>`;if(r<s.max)d+=`<div><b>${r?'Próximo rank':'Ao aprender'}:</b> ${s.d(eff(id,r+1))}</div>`;
 const why=canLearn(id);d+=why?`<div class="why">${why}</div>`:`<div class="acts"><button class="btn sm gold" id="learnBtn">${r?'Melhorar':'Aprender'} (1 ponto)</button></div>`;
 if(s.act&&r){d+=`<div class="slots">Na barra:`;for(let i=0;i<6;i++)d+=`<button class="btn sm${P.bar[i]===id?' on':''}" data-slot="${i}">${i+1}</button>`;d+=P.bar.includes(id)?`<button class="btn sm" data-slot="-1">Tirar</button>`:'';d+='</div>';}
 det.innerHTML=d;const lb=$('learnBtn');if(lb)lb.onclick=()=>{learn(id);renderTree();};
 det.querySelectorAll('[data-slot]').forEach(b=>b.onclick=()=>{assignSlot(id,+b.dataset.slot);renderTree();});}
function assignSlot(id,i){const j=P.bar.indexOf(id);if(i<0){if(j>=0)P.bar[j]=null;}else{const prev=P.bar[i];P.bar[i]=id;if(j>=0&&j!==i)P.bar[j]=prev;}buildHotbar();save();}

// ================== MENTORA ==================
// A mesma janela serve à Mestra Elara (w='elara') e aos mestres de classe (MENT_CLS, no 03): a Arquimaga Selene para o Mago,
// na Torre de Arcádia (21), e a Caçadora Kaya para a Arqueira, na cabana de Pinheiral (22). Cada um fala do seu jeito (FALA).
// A Elara manda essas classes ao mestre delas, mas continua redistribuindo a árvore e os atributos de todos.
let MENT_W='elara';
const FALA={
 elara:{cedo:c=>`Ainda é cedo, jovem ${c}. Volte quando alcançar o nível de Classe 10 e eu mostrarei os caminhos que se abrem a partir daqui.`,
  esc:'Chegou a hora de escolher. Cada caminho exige uma prova, e a escolha é para sempre.',cont:'Continue. A prova ainda não terminou.',
  done:S=>`Você provou seu valor. O caminho de ${S.n.toLowerCase()} está aberto.`,promo:S=>`Seu poder amadureceu. Aceite o título de ${S.n}.`,fim:S=>`Você dominou o caminho de ${S.n.toLowerCase()}. Pouco resta que eu possa ensinar.`},
 selene:{cedo:()=>'Ainda é cedo, jovem mago. Volte quando alcançar o nível de Classe 10, e eu lerei nas estrelas os caminhos que se abrem para você.',
  esc:'Em nome de Astrael, chegou a hora de escolher. Cada caminho exige uma prova, e a escolha é para sempre.',cont:'As estrelas são pacientes, e você também precisa ser. A prova ainda não terminou.',
  done:S=>`Astrael viu a sua prova. O caminho de ${S.n.toLowerCase()} está aberto para você.`,promo:S=>`Seu poder amadureceu. Em nome de Astrael, aceite o título de ${S.n}.`,fim:S=>`Você dominou o caminho de ${S.n.toLowerCase()}. Que a luz de Astrael siga com você, aonde quer que vá.`,
  rumo:'O caminho dos Magos agora passa pela Torre de Arcádia, ao norte de Valdor. A Arquimaga Selene, aprendiz de Astrael, vai conduzir',
  outra:'Sua prova começou com a Mestra Elara, e é com ela que deve terminar. Depois, volte à Torre: daqui em diante, é Astrael quem guia o seu caminho.'},
 kaya:{cedo:()=>'Ainda é cedo, filhote. Volte com o nível de Classe 10, e eu mostro as trilhas que Ilvara abriu para você.',
  esc:'Ilvara não dá a mesma trilha a todos. Escolha a sua. Cada uma pede uma prova, e não tem volta.',cont:'A caçada ainda não terminou. Volte quando terminar.',
  done:S=>`Boa caçada. Ilvara viu tudo. A trilha de ${S.n.toLowerCase()} é sua.`,promo:S=>`Você não é mais filhote. Em nome de Ilvara, aceite o título de ${S.n}.`,fim:S=>`Você domina a trilha de ${S.n.toLowerCase()}. Que Ilvara guie as suas flechas.`,
  rumo:'O caminho das Arqueiras passa pela floresta. A Caçadora Kaya, que caça em nome de Ilvara, vive numa cabana no canto nordeste de Pinheiral e vai conduzir',
  outra:'Sua prova começou com a Mestra Elara. Termine com ela. Depois, volte aqui: daqui em diante, quem guia a sua trilha é Ilvara.'}};
function openMentor(w){MENT_W=w||'elara';ecoPasso=0;ecoRever=false;$('mentor').querySelector('h2').textContent=MENTN[MENT_W][0];$('mentor').classList.remove('hidden');renderMentor();}
function renderMentor(){const b=$('mentorBody'),el=MENT_W==='elara',F=FALA[MENT_W],q_=t=>`<p class="flav">"${t}"</p>`;let h='';
 {// a conversa dos ecos (38) vai no topo; as ações de sempre continuam embaixo
 const icons=t=>Object.keys(SK).filter(id=>SK[id].tree===t).map(id=>SK[id].ic).join(' ');
 if(el&&mentorOf()!=='elara')h=q_(`${FALA[mentorOf()].rumo} a sua ${P.spec?'promoção':'prova'}. Mas, se precisar redistribuir seus pontos, ainda posso ajudar.`);
 else if(!el&&mentorOf()!==MENT_W)h=q_(F.outra);
 else if(!hasTree(P.cls))h=q_(`Sinto em você a força de um ${CL[P.cls].nome.toLowerCase()}, mas os segredos desse caminho ainda não me foram revelados. Volte em breve.`);
 else if(P.quest){const q=P.quest,S=SPECS[q.spec];
  h=q.done?q_(F.done(S))+`<button class="btn gold" data-act="done">Tornar-me ${S.ap}</button>`
   :q_(F.cont)+`<div class="spec"><h3 style="color:${S.cor}">${S.ic} ${S.ap}</h3><p>${S.trial.t}</p><div class="prog"><i style="width:${q.prog/q.goal*100}%"></i></div><p>${q.prog} de ${q.goal}</p></div><button class="btn sm" data-act="quit">Abandonar a prova</button>`;}
 else if(!P.spec){h=q_(P.jlvl<10?F.cedo(CL[P.cls].nome.toLowerCase()):F.esc);
  for(const k of CT().specs){const S=SPECS[k];h+=`<div class="spec"><h3 style="color:${S.cor}">${S.ic} ${S.ap}</h3><p>${S.d}</p><p style="font-size:20px">${icons(k)}</p><p><b>Prova:</b> ${S.trial.t}.</p>${P.jlvl>=10?`<button class="btn sm gold" data-act="take" data-spec="${k}">Aceitar a prova</button>`:''}</div>`;}}
 else{const S=SPECS[P.spec];
  h=P.promo>=2?q_(F.fim(S)):P.jlvl>=25?q_(F.promo(S))+`<button class="btn gold" data-act="promo">Receber a promoção</button>`
   :q_(`Siga treinando, ${S.ap.toLowerCase()}. No nível de Classe 25 você estará pronto para a promoção e para a sua habilidade suprema.`);}
 if(hasTree(P.cls))h+=`<div class="shoprow"><span>Redistribuir todos os pontos da árvore</span><button class="btn sm" data-act="respec">${respecCost()}g</button></div>`;
 if(el)h+=`<div class="shoprow"><span>Redefinir os atributos (todos voltam a 1 e os pontos voltam para você)</span><button class="btn sm" data-act="attrReset">${ATTR_RESET}g</button></div>`;
 if(el)h=ecoMentor()+h;}
 b.innerHTML=h;b.querySelectorAll('[data-act]').forEach(x=>x.onclick=()=>{const a=x.dataset.act;
  if(a==='take')acceptTrial(x.dataset.spec);else if(a==='quit')abandonTrial();else if(a==='done')completeTrial();else if(a==='promo')promote();else if(a==='respec')respec();else if(a==='attrReset')attrReset();else ecoAction(a);
  renderMentor();if(!$('tree').classList.contains('hidden'))renderTree();});}

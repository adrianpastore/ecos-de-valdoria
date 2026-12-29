// Ecos de Valdoria — Teste de fumaça
// Carregado pelo index.html quando a página é aberta com ?teste (veja tests/smoke.html).
// Percorre as 3 classes, habilidades, mapas, portais, chefes e save, e mostra o resultado na tela.
// O save do jogador é guardado antes e devolvido no final: rodar o teste não apaga o progresso.
'use strict';
(function(){
 const out=[];let falhas=0;
 const ok=m=>out.push('OK    '+m),info=m=>out.push('      '+m);
 const bad=(m,e)=>{falhas++;out.push('FALHA '+m+' :: '+(e&&e.stack?e.stack.split('\n').slice(0,3).join(' | '):e));};
 const t=(m,f)=>{try{f();ok(m);}catch(e){bad(m,e);}};
 const tick=n=>{for(let i=0;i<n;i++){if(P&&!P.dead)update(.05);render(.05,i*.05);}};
 const cura=()=>{P.dead=false;P.hp=P.st.hp;P.mp=P.st.mp;};
 const ehChefe=m=>m.boss||(MDEF[m.type]&&MDEF[m.type].boss);

 // Protege o save verdadeiro: o jogo salva sozinho em vários momentos
 const saveOriginal=localStorage.getItem(SAVEKEY),saveReal=save;save=()=>{};
 const mundoOriginal=localStorage.getItem(MUNDO_K),mundoTh={...MUNDO_TH}; // miniaturas do mapa do mundo (30), guardadas no aparelho

 try{
  t('mapa inicial: a Mestra Elara não está na praça de Valdor',()=>{if(MENTOR.x>0)throw 'Elara ainda na praça';});
  t('mapa inicial já tem a casa da Guilda (herói novo não troca de mapa)',()=>{if(!objRows.some(r=>r.some(o=>o.spr==='guilda')))throw 'Valdor foi gerada antes do 13';});
  for(const cls of Object.keys(CL)){
   t(cls+': criar herói',()=>enter({cls,name:'Teste'}));
   t(cls+': 200 quadros em Valdor',()=>tick(200));
   t(cls+': subir até o nível 30',()=>{for(let i=0;i<40&&P.lvl<30;i++)gainXp(xpNeed(P.lvl));if(P.lvl<30)throw 'parou no nível '+P.lvl;
    if(P.jlvl!==10||P.jxp!==0)throw 'Classe deveria parar no 10 antes do caminho: '+P.jlvl;if(ptsTotal()!==9)throw 'pontos da classe inicial: '+ptsTotal();
    P.attr[MAINAT[cls]]+=Math.min(94,attrFree());P.attr.vita+=attrFree();recalc();cura();}); // distribui como um jogador faria
   t(cls+': aprender habilidades da base',()=>{let n=0;for(let r=0;r<6;r++)for(const id in SK)if(!canLearn(id)&&learn(id))n++;
    if(!n)throw 'nenhuma habilidade aprendida';info(n+' ranks aprendidos, '+ptsFree()+' pontos livres, '+P.bar.filter(Boolean).length+' na hotbar');});
   t(cls+': especialização e promoção',()=>{const s=Object.keys(SPECS).find(k=>SPECS[k].cls===cls);if(!s)throw 'classe sem especialização';
    acceptTrial(s);if(!P.quest)throw 'não aceitou a prova na Classe 10';P.quest.prog=P.quest.goal;P.quest.done=true;completeTrial();
    if(P.spec!==s||P.jlvl!==1)throw 'o nível de Classe não recomeçou do 1';promote();if(P.promo>=2)throw 'promoveu antes da Classe 25';
    let base=P.lvl;for(let i=0;i<200&&P.jlvl<25;i++)gainXp(jobNeed(P.jlvl));promote();if(P.promo!==2)throw 'sem promoção na Classe 25';
    for(let r=0;r<6;r++)for(const id in SK)if(!canLearn(id))learn(id);recalc();info(SPECS[s].n+': Classe '+P.jlvl+', Base '+base+' → '+P.lvl+', '+ptsFree()+' pontos livres');});
   t(cls+': usar a hotbar 1 a 6 em campo',()=>{switchMapNow('floresta',null);cura();
    for(let r=0;r<3;r++){for(let s=0;s<6;s++){try{useSkill(s);}catch(e){throw 'tecla '+(s+1)+': '+e;}}tick(60);cura();}});
   t(cls+': salvar e carregar',()=>{saveReal();const s=loadSave();if(!s||s.cls!==cls||s.lvl!==P.lvl||s.map!==CUR)throw 'o save não bate com o herói';});
  }
  for(const id of Object.keys(MAPS))t('mapa '+id,()=>{cura();switchMapNow(id,null);tick(120);drawMini();updateHUD();});
  t('moeda do HUD é o desenho do jogo, sem emoji',()=>{const g=$('goldBox');if(/\p{Extended_Pictographic}/u.test(g.textContent))throw 'ainda tem emoji';if(!/^data:image/.test($('goldIc').src))throw 'sem desenho';});
  t('menu ⚙: abre Como jogar e Configurações, com os ajustes só nas Configurações',()=>{closeAll();const m=$('menu'),h=$('help'),c=$('config');$('helpBtn').click();if(m.classList.contains('hidden'))throw 'o menu não abriu';
   $('menuAjuda').click();if(h.classList.contains('hidden')||!m.classList.contains('hidden'))throw 'Como jogar não abriu';$('helpBtn').click();$('menuConfig').click();if(!h.classList.contains('hidden')||c.classList.contains('hidden'))throw 'Configurações não abriu';
   for(const q of['[data-som]','#somVol','[data-arte]','[data-qual]','[data-ctl]','#copiaBtn','#fullBtn']){if(!c.querySelector(q))throw q+' fora das Configurações';if(h.querySelector(q))throw q+' ainda em Como jogar';}
   $('helpBtn').click();$('cv').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));if(!m.classList.contains('hidden'))throw 'o menu não fecha ao tocar fora';closeAll();});
  t('todo monstro dos mapas tem dados e sprite',()=>{for(const id in MAPS)for(const[tp]of MAPS[id].mons||[]){if(!MDEF[tp])throw id+': '+tp+' sem MDEF';if(!SPR[tp])throw id+': '+tp+' sem sprite';}});
  t('morcegos nascem em bando',()=>{switchMapNow('caverna1',null);mons.length=0;for(let k=0;k<30&&!mons.some(m=>m.type==='morcego');k++)spawnMon(7,false);
   const b=mons.filter(m=>m.type==='morcego').length;if(b<3)throw 'só '+b+' morcego(s)';info('bando de '+b+' morcegos');});
  for(const id of Object.keys(MAPS).filter(k=>MAPS[k].cave))t('caverna '+id+': corredores e escuridão',()=>{switchMapNow(id,null);
   let f=0;for(let i=0;i<W*H;i++)if(REACH[i])f++;const pct=Math.round(f/(W*H)*100);if(pct<12||pct>60)throw 'o chão alcançável ocupa '+pct+'% do mapa';
   const tipos={};for(const m of mons)tipos[m.name]=(tipos[m.name]||0)+1;info(pct+'% de chão alcançável • '+Object.entries(tipos).map(([k,v])=>v+' '+k).join(', '));cura();tick(60);});
  const livre=(x,y)=>{const j=Math.floor(y/TILE)*W+Math.floor(x/TILE);return!solid[j]&&REACH[j];};
  for(const id of Object.keys(MAPS))for(const dest in MAPS[id].portals){
   t('portal '+id+' → '+dest,()=>{if(!MAPS[dest])throw 'destino não existe';if(!MAPS[dest].portals[id])throw 'não há portal de volta';
    switchMapNow(id,null);const p=portalPt(dest);if(!livre(p.x,p.y))throw 'o portal não é alcançável a pé';
    switchMapNow(dest,id);if(!livre(P.x,P.y))throw 'a chegada caiu em lugar bloqueado';const b=portalPt(id);if(hyp(P.x-b.x,P.y-b.y)>8*TILE)throw 'chegou longe do portal de volta';tick(5);});}
  for(const id of Object.keys(MAPS).filter(k=>MAPS[k].boss))
   t('chefe de '+id+' ('+MDEF[MAPS[id].boss].n+')',()=>{switchMapNow(id,null);const b=mons.find(ehChefe);if(!b)throw 'o chefe não apareceu';
    P.x=b.x+40;P.y=b.y;for(let i=0;i<300;i++){cura();update(.05);}render(.05,0);});
  t('Senhor dos Ossos: longe da escada, ergue servos que curam e somem com ele',()=>{switchMapNow('caverna3',null);const b=mons.find(ehChefe);if(!b||b.type!=='senhorOssos')throw 'o chefe não apareceu';
   const j=Math.floor(b.y/TILE)*W+Math.floor(b.x/TILE);if(solid[j]||!REACH[j])throw 'nasceu em lugar bloqueado';const e=portalPt('caverna2'),dist=hyp(b.x-e.x,b.y-e.y)/TILE;if(dist<25)throw 'perto demais da escada: '+dist.toFixed(0);
   P.x=b.x+40;P.y=b.y;P.stealth=0;b.sx=b.x;b.sy=b.y;b.state='chase';b.ai.call=0;cura();update(.05);const serv=mons.filter(c=>c.owner===b);if(serv.length<1)throw 'não ergueu esqueletos';
   b.hp=b.maxHp*.6;const h=b.hp;for(let i=0;i<10;i++){cura();update(.05);}if(b.hp<=h)throw 'os servos não curaram o chefe';
   b.hp=b.maxHp*.4;cura();update(.05);if(!b.ai.rage)throw 'não se enfureceu na metade da vida';
   killMonster(b);if(serv.some(c=>!c.dead))throw 'os servos não sumiram com o chefe';if(!LOOTM.senhorOssos)throw 'sem material';
   info(serv.length+' servos, a '+dist.toFixed(0)+' tiles da escada');});
  t('Rei Sethkar: ergue servos da tumba, puxa com as ataduras, tempestade de areia, maldição na metade da vida',()=>{switchMapNow('tumba3',null);const b=mons.find(ehChefe);if(!b||b.type!=='reiSethkar')throw 'o chefe não apareceu';
   const j=Math.floor(b.y/TILE)*W+Math.floor(b.x/TILE);if(solid[j]||!REACH[j])throw 'nasceu em lugar bloqueado';
   P.x=b.x+40;P.y=b.y;b.state='chase';b.ai.call=0;cura();update(.05);const serv=mons.filter(c=>c.owner===b);if(serv.length<1)throw 'não ergueu servos';
   b.ai.areia=0;const t0=teles.length;cura();update(.05);if(teles.length<t0+6)throw 'sem a fileira da tempestade de areia';teles.length=0;
   let x0=0;for(let k=0;k<30&&!x0;k++){const p={x:P.x+60,y:P.y};if(!blocked(p.x,p.y,4)){P.x=p.x;x0=1;}else P.x-=8;}
   const d0=hyp(P.x-b.x,P.y-b.y);b.state='chase';b.sx=b.x;b.sy=b.y;sethkarPull(b);for(let i=0;i<16;i++){cura();P.stealth=0;b.state='chase';update(.05);}if(hyp(P.x-b.x,P.y-b.y)>=d0-4)throw 'as ataduras não puxaram ('+d0.toFixed(0)+' px)';if(!teles.some(t=>t.m===b&&t.r>=50))throw 'sem o círculo depois do puxão';
   b.state='chase';b.sx=b.x;b.sy=b.y;b.hp=b.maxHp*.4;cura();update(.05);if(!b.ai.rage)throw 'não invocou Kharzen na metade da vida ('+b.state+')';b.ai.shot=0;mproj.length=0;cura();update(.05);if(!mproj.some(p=>p.curse))throw 'sem os orbes da maldição';
   killMonster(b);if(mons.some(c=>c.owner===b&&!c.dead))throw 'os servos não sumiram com o chefe';if(!LOOTM.reiSethkar||!SPR.mat_reiSethkar)throw 'sem material';
   if(MISS.filter(q=>q.city==='sahrem'&&/^tumba/.test(q.map)).length<3)throw 'sem missões da tumba';
   info(serv.length+' servos, puxou de '+d0.toFixed(0)+' px');});
  t('armaduras: cada elmo, peitoral e bota tem desenho próprio no corpo e na bolsa (e as lendárias)',()=>{
   for(const cls of Object.keys(CL))for(const slot of['elmo','peito','botas']){const vistos=new Set(),ics=new Set();
    for(let k=0;k<6;k++){const t=Math.min(k,3),rar=k<4?1:4,it={cls,ilvl:t*6+1,rar,slot,name:k<4?slot:LEG[slot][k-4]};
     if(armKind(it)!==k)throw slot+' '+k+': caiu no desenho '+armKind(it);const a=armArt(it);if(!a||a.r.some(r=>r.length!==16))throw cls+' '+slot+' '+k+': desenho faltando ou com largura errada';
     const eq={};eq[slot]=it;const g=composeHero(cls,eq).getContext('2d').getImageData(0,0,HGW,HGH).data.join(','),ic=armIcon(it);
     if(vistos.has(g))throw cls+' '+slot+' '+k+': igual a outra no corpo';if(ics.has(ic))throw cls+' '+slot+' '+k+': ícone repetido';vistos.add(g);ics.add(ic);}}
   const ref={cls:'mago',ilvl:19,rar:4,slot:'peito',name:LEG.peito[1]+' +2',base:LEG.peito[1]};if(armKind(ref)!==5)throw 'lendária refinada perdeu o desenho';
   for(const s of['elmo','peito','botas','anel'])if(!iconOf(genItem(8,0,s)).startsWith('data:image'))throw 'ícone de '+s;
   const ks=new Set();for(let k=0;k<6;k++){const it={cls:'mago',ilvl:Math.min(k,3)*6+1,rar:k<4?1:4,slot:'anel',name:k<4?'anel':LEG.anel[k-4]};ks.add(armKind(it));if(!ARTE.spr['anel_'+armKind(it)])throw 'anel '+k+' sem desenho novo';}
   if(ks.size!==6)throw 'anéis repetem desenho';});
  t('armas: cada arma tem desenho próprio na mão e na bolsa (4 de cada classe e as 2 lendárias)',()=>{for(const cls of Object.keys(CL)){const vistos=new Set(),ics=new Set();
   if(WART[cls].length!==6)throw cls+': '+WART[cls].length+' desenhos';
   for(let k=0;k<6;k++){const t=Math.min(k,3),rar=k<4?1:4,name=k<4?CL[cls].weapons[t]:LEG.arma[cls][k-4],it={cls,ilvl:t*6+1,rar,slot:'arma',name};
    if(weapKind(it)!==k)throw name+' caiu no desenho '+weapKind(it);const a=WART[cls][k];if(a.r.length>16||a.r.some(r=>r.length>16))throw name+' maior que 16';if(!a.r.some(r=>r.includes('+')))throw name+' sem empunhadura';
    const c=composeHero(cls,{arma:it});if(c.width!==HGW||c.height!==HGH)throw 'herói '+c.width+'×'+c.height;const g=c.getContext('2d').getImageData(0,0,HGW,HGH).data.join(',');
    if(vistos.has(g))throw name+' igual a outra arma';vistos.add(g);const ic=weapIcon(it);if(ics.has(ic))throw name+': ícone repetido';ics.add(ic);}
   const ref={cls,ilvl:19,rar:4,slot:'arma',name:LEG.arma[cls][1]+' +3',base:LEG.arma[cls][1]};if(weapKind(ref)!==5)throw 'lendária refinada perdeu o desenho';}
   const it=genItem(8,0,'arma');if(!iconOf(it).startsWith('data:image'))throw 'ícone da bolsa';});
  t('habilidades: ícones desenhados na barra e na árvore',()=>{for(const id in SKICON){if(!SK[id])throw id+' não é habilidade';const D=SKICON[id];if(D.s.length>12||D.s.some(r=>r.length>12))throw id+' maior que 12×12';
    if(!/^data:image\/png/.test(skIconURL(id)))throw id+' sem imagem';}
   enter({cls:'mago',name:'Icones'});P.ranks.fogo=1;P.bar[0]='fogo';buildHotbar();if(!document.querySelector('#hotbar .hs[data-k="1"] img.ski'))throw 'a barra não mostra o ícone da Bola de Fogo';
   treeSel='fogo';renderTree();if(!document.querySelector('#treeBody .node img.ski'))throw 'a árvore não mostra o ícone';if(!$('treeDet').querySelector('img.ski'))throw 'o detalhe não mostra o ícone';
   for(const id in SK)if(!SKICON[id])throw SK[id].n+' sem ícone desenhado';treeSel=null;info(Object.keys(SKICON).length+' ícones');});
  t('cenário: pontes, arcos nos portões e cachoeiras',()=>{enter({cls:'guerreiro',name:'Cena'});switchMapNow('pantano',null);if(!BRG.some(v=>v))throw 'o Pântano ficou sem ponte';
   const arcos=id=>{switchMapNow(id,null);let a=0;for(const r of objRows)for(const o of r)if(/^arco/.test(o.spr)){a++;if(solid[o.ty*W+o.tx])throw 'arco em cima de tile sólido em '+id;}return a;};
   const av=arcos('valdor'),ap=arcos('pinheiral'),aa=arcos('arcadia');if(av<4||ap<3||aa<4)throw `arcos: Valdor ${av}, Pinheiral ${ap}, Arcádia ${aa}`;
   let c=0;for(const id of['encosta2','encosta5']){switchMapNow(id,null);c+=FALLS.length;}if(!c)throw 'nenhuma cachoeira nas Encostas';
   switchMapNow('valdor',null);info(`arcos: ${av}+${ap}+${aa}, cachoeiras nas Encostas 02 e 05: ${c}`);});
  t('menu de testes: escondido e save de verdade sem ?dev',()=>{if(DEV||$('devBtn')||$('devm'))throw 'o menu de testes apareceu sem ?dev';if(SAVEKEY!=='valdoria_save_v1')throw 'a chave do save mudou: '+SAVEKEY;});
  // inventário em abas, peso e materiais
  t('inventário: todo monstro com material tem sprite',()=>{for(const k in LOOTM){if(!MDEF[k]&&!LOOTM[k].q)throw k+' sem monstro';if(!SPR['mat_'+k])throw k+' sem sprite';if(!MATSHP[k])throw k+' sem desenho próprio';if(MATSHP[k][0].some(r=>r.length>14))throw k+' mais largo que 14 (o contorno soma 2)';if(SPR['mat_'+k].n.width>16||SPR['mat_'+k].n.height>16)throw k+' passou de 16×16';}
   const vis=new Set(Object.keys(LOOTM).map(k=>MATSHP[k][0].join('/')));if(vis.size!==Object.keys(LOOTM).length)throw 'dois materiais com o mesmo desenho';info(Object.keys(LOOTM).length+' materiais');});
  t('Estrada do Sul: sem árvore ao lado da passagem do rio (clear)',()=>{genWorld('estrada');const ok=!(objRows[10]||[]).some(o=>o.tx===21)&&!solid[10*W+21];genWorld(CUR);if(!ok)throw 'ainda há algo no tile 21,10';});
  t('toque: modo toque, botões em arco e joystick anda',()=>{enter({cls:'arqueira',name:'Toque'});switchMapNow('valdor',null);cura();
   setTouchUI(true);const on=document.body.classList.contains('toque');buildHotbar();const atk=document.querySelector('#hotbar .hs[data-k="Espaço"]');
   if(innerWidth>innerHeight){toggle(bagEl,true);const col=getComputedStyle($('detail')).gridColumnStart;
    dollView('st');const vs=getComputedStyle(document.querySelector('.doll')).display+'/'+getComputedStyle($('statsBox')).display;dollView('eq');closeAll();
    if(vs.split('/')[0]!=='none'||vs.split('/')[1]==='none')throw 'no celular, "Status" não troca o boneco pelos status ('+vs+')';if(col!=='2')throw 'no toque deitado, os detalhes da bolsa não ficam ao lado da lista';}
   P.x=(TC.x+3)*TILE+8;P.y=TC.y*TILE+8;P.dest=null;P.target=null;P.auto=false;const x0=P.x,y0=P.y;Object.assign(JOY,{on:true,x:-.7,y:-.7});tick(10);
   const d=hyp(P.x-x0,P.y-y0),face=P.face;joyEnd();setTouchUI(false);const off=!document.body.classList.contains('toque');
   if(!on||!off)throw 'a classe toque não liga/desliga';if(!atk)throw 'botão de ataque sem data-k';if(d<10||P.y>=y0)throw 'joystick não moveu o herói ('+d.toFixed(1)+'px)';if(face!==-1)throw 'herói não virou para a esquerda';
   if(JOY.x||JOY.y)throw 'joystick não zerou ao soltar';info('andou '+d.toFixed(0)+' px em meio segundo');});
  t('desempenho: modo leve, partículas, vinheta em CSS e troca automática',()=>{const q0=localStorage.getItem(QKEY),p0=qualPref;
   setQual('leve');const d1=DPR;for(let i=0;i<300;i++)parts.push({x:0,y:0,vx:0,vy:0,g:0,life:1,max:1,color:'#fff',s:1});capParts();const n=parts.length;
   setQual('alta');const d2=DPR;vigKey='';vignette(2);const bg=$('vinheta').style.background;
   setQual('auto');perfW.skip=0;const was=loading;loading=false;for(let i=0;i<110;i++)perfTick(40);const auto=QUAL.leve;loading=was;
   qualPref=p0;if(q0===null)localStorage.removeItem(QKEY);else localStorage.setItem(QKEY,q0);setLeve(p0==='leve');qualBtns();
   if(d1!==1)throw 'o modo leve não baixou a resolução';if(n>90)throw 'partículas não foram limitadas ('+n+')';if(d2!==Math.min(devicePixelRatio||1,2))throw 'a qualidade alta não voltou';
   if(!bg.includes('radial-gradient'))throw 'vinheta sem degradê';if(!auto)throw 'quadros lentos não ligaram o modo leve';info('leve: 1×, até 90 partículas; vinheta em CSS; 25 quadros/s ligam o leve sozinho');});
  t('app: manifesto e ícones no index; service worker só em https (o teste completo é o tests\\testar-app.ps1)',()=>{
   if(!document.querySelector('link[rel="manifest"][href="manifest.json"]'))throw 'sem o link do manifesto';if(!document.querySelector('link[rel="apple-touch-icon"]'))throw 'sem ícone do iPhone';
   if(location.protocol==='file:'&&APP_OK)throw 'o service worker tentaria rodar em file://';const b=document.querySelectorAll('[data-inst]');if(!b.length||[...b].some(x=>!x.classList.contains('hidden')))throw 'botão de instalar deveria começar escondido';});
  t('Sahrem: dunas a oeste, leste e sul, com morros e monstros do deserto; missões da região',()=>{const des=['lagarto','abutre','cacto','chacal','escorpiao','serpente','escaravelho','saqueador','mumia','sentinela','sacerdote'];
   for(const id of['orla','dunasO','dunasL','dunasS']){for(const[tp]of MAPS[id].mons)if(!des.includes(tp))throw id+' ainda tem '+tp;if(id!=='orla'&&!MAPS.sahrem.portals[id])throw 'Sahrem sem saída para '+id;}
   switchMapNow('sahrem',null);const[a0,b0,a1,b1]=MAPS.sahrem.lago,[px,py]=MAPS.sahrem.piramide;let fur=0;
   for(let y=b0;y<=b1;y++)for(let x=a0;x<=a1;x++){if(x>a0+1&&x<a1-1&&y>b0+1&&y<b1-1)continue;if(ground[y*W+x]!==G.WATER)fur++;}
   if(fur!==6)throw 'o lago da pirâmide devia ter só a passagem da frente (3×2), achei '+fur+' tiles sem água';if(!REACH[(py+1)*W+px])throw 'a porta da pirâmide não se alcança a pé';
   if(!MAPS.sahrem.walls||MAPS.sahrem.wallStyle!=='arenito')throw 'Sahrem sem muralha de arenito';
   switchMapNow('dunasS',null);let alto=0;for(let i=0;i<W*H;i++)if(ground[i]===G.HIGH)alto++;if(alto<100)throw 'dunas sem morros ('+alto+' tiles altos)';
   const ms=MISS.filter(q=>q.city==='sahrem');if(ms.length<8)throw 'só '+ms.length+' missões em Sahrem';for(const q of ms)if(!des.includes(q.mat))throw q.id+' pede material de fora';info(ms.length+' missões em Sahrem');});
  t('Arquivo Selado: escada selada no salão da Torre até a missão da Selene; 3 andares escuros com monstros próprios',()=>{const arq=['grimorio','fagulha','sentinelaR','aprendiz','ecoF'];
   for(const id of['arquivo1','arquivo2','arquivo3']){const M=MAPS[id];if(!M.dark||M.mask!==arquivoMask||M.theme!==15)throw id+' não é andar escuro do Arquivo';for(const[tp]of M.mons)if(!arq.includes(tp))throw id+' tem '+tp;
    switchMapNow(id,null);const c={};for(const r of objRows)for(const o of r)c[o.spr]=(c[o.spr]||0)+1;if(!M.caveObj.some(k=>c[k]))throw id+' sem estantes, livros nem colunas';}
   if(MAPS.arquivo1.lv[0]!==20||MAPS.arquivo3.lv[1]!==30)throw 'a masmorra devia ir do nível 20 ao 30';
   switchMapNow('torreArcadia','arcadia');cura();P.ped={};P.lvl=19;if(seloQuer())throw 'a Selene pediu antes do nível 20';
   P.lvl=20;const p=portalPt('arquivo1'),j=Math.floor(p.y/TILE)*W+Math.floor(p.x/TILE);if(solid[j]||!REACH[j])throw 'a escada fica num lugar sem passagem';
   P.x=p.x;P.y=p.y;P.portalCD=0;loading=false;portalTick(.05);if(loading)throw 'desceu com o selo fechado';
   const sel=TALK.find(t=>t.p.id==='selene');P.cls='guerreiro';interact({kind:'talk',o:sel});if($('pedido').classList.contains('hidden'))throw 'a Selene não ofereceu a missão';
   seloAction('aceitar');if(P.ped.selo!==1||seloFecha('arquivo1'))throw 'aceitar não abriu o selo';$('pedido').classList.add('hidden');
   if(!diaAbertas().some(e=>e.t===SELO.t))throw 'a missão não aparece no diário';render(.05,0);});
  t('Mestre Ozren: devora magia, orbes do silêncio, ergue alunos, anéis do Vazio; derrotado, a Selene entrega a recompensa',()=>{switchMapNow('arquivo3',null);const b=mons.find(ehChefe);if(!b||b.type!=='ozren')throw 'o chefe não apareceu';
   const j=Math.floor(b.y/TILE)*W+Math.floor(b.x/TILE);if(solid[j]||!REACH[j])throw 'nasceu em lugar bloqueado';
   P.x=b.x+40;P.y=b.y;b.state='chase';b.ai.call=0;cura();b.ai.fomeT=0;update(.05);if(!b.ai.avOn||b.fome>0)throw 'a Fome Arcana veio sem aviso';for(let i=0;i<22&&!(b.fome>0);i++){cura();P.stealth=0;b.state='chase';b.sx=b.x;b.sy=b.y;update(.05);}if(!(b.fome>0))throw 'sem a Fome Arcana';
   b.hp=b.maxHp/2+50;const h0=b.hp;hitMonster(b,3);if(b.hp<=h0)throw 'o golpe não curou durante a fome';b.fome=0;const h1=b.hp;hitMonster(b,3);if(b.hp>=h1)throw 'o golpe não doeu depois da fome';
   b.ai.eco=0;cura();update(.05);if(!mons.some(c=>c.owner===b))throw 'não ergueu os alunos';
   cura();const m0=P.mp;mproj.push({x:P.x,y:P.y-8,vx:0,vy:0,life:1,m:b,c:'#6a3aa0',mult:.6,sil:1});update(.05);if(P.mp>=m0)throw 'o silêncio não tirou mana';
   b.state='chase';b.sx=b.x;b.sy=b.y;P.stealth=0;b.hp=b.maxHp*.4;b.ai.vazio=0;teles.length=0;cura();update(.05);update(.05);if(!b.ai.rage||!teles.some(t=>t.ring&&t.m===b))throw 'sem os anéis do Vazio abaixo da metade';teles.length=0;
   P.ped={selo:1};const g0=P.gold,i0=P.inv.length;killMonster(b);if(P.ped.selo!==2)throw 'derrotar Ozren não completou a missão';if(mons.some(c=>c.owner===b&&!c.dead))throw 'os alunos não sumiram';
   switchMapNow('torreArcadia','arcadia');openSelo();seloAction('entregar');if(P.ped.selo!==3||P.gold!==g0+SELO.g||P.inv.length!==i0+1||P.inv.at(-1).rar<3)throw 'recompensa errada';
   if(seloQuer()||!diaFeitas().some(e=>e.t===SELO.t))throw 'missão entregue continua aberta';seloTick();if(!GENTE.find(g=>g.id==='selene').f.includes(SELO.f[0]))throw 'a Selene não ganhou falas novas';
   info('Ozren nv '+b.lvl+', '+b.maxHp+' de vida');});
  t('Mina Selada: fechada até o nível 44 em Altaforja; 3 andares escuros; Korvath martela, chove escória, ergue escórias e abre fendas',()=>{const mina=['ratazana','mineiroA','besouroP','escoria','sentinelaF'];
   for(const id of['mina1','mina2','mina3']){const M=MAPS[id];if(!M.dark||M.mask!==minaMask||M.theme!==16)throw id+' não é andar escuro da mina';for(const[tp]of M.mons)if(!mina.includes(tp))throw id+' tem '+tp;
    switchMapNow(id,null);const c={};for(const r of objRows)for(const o of r)c[o.spr]=(c[o.spr]||0)+1;if(!M.caveObj.some(k=>c[k]))throw id+' sem carrinhos nem escoras';
    for(const to in M.portals){const p=portalPt(to),j=Math.floor(p.y/TILE)*W+Math.floor(p.x/TILE);if(solid[j]||!REACH[j])throw id+': escada para '+to+' sem passagem';}}
   for(const k of mina)if(!CONS[k]||!LOOTM[k]||!SPR['con_'+k])throw k+' sem material ou consumível';
   switchMapNow('altaforja',null);cura();P.lvl=43;const p=portalPt('mina1'),j=Math.floor(p.y/TILE)*W+Math.floor(p.x/TILE);if(solid[j]||!REACH[j])throw 'a porta da mina fica sem passagem';
   P.x=p.x;P.y=p.y;P.portalCD=0;loading=false;portalTick(.05);if(loading)throw 'entrou na mina antes do nível 44';
   P.lvl=44;if(minaFecha('mina1'))throw 'a mina não abriu no 44';switchMapNow('altaforja',null);if(!objRows.some(r=>r.some(o=>o.spr==='minaAberta')))throw 'a boca da mina continua fechada com tábuas';
   switchMapNow('mina3',null);const b=mons.find(ehChefe);if(!b||b.type!=='korvath')throw 'o chefe não apareceu';const jb=Math.floor(b.y/TILE)*W+Math.floor(b.x/TILE);if(solid[jb]||!REACH[jb])throw 'Korvath nasceu em lugar bloqueado';
   const vai=()=>{cura();P.stealth=0;b.state='chase';b.sx=b.x;b.sy=b.y;update(.05);};
   P.x=b.x+40;P.y=b.y;teles.length=0;b.ai.marte=0;b.ai.escor=99;b.ai.desp=99;vai();if(!teles.some(t=>t.ring&&t.m===b))throw 'sem o Martelo Sísmico';
   teles.length=0;b.ai.escor=0;vai();if(!teles.some(t=>t.fire&&t.m===b))throw 'sem a Chuva de Escória';
   b.ai.desp=0;vai();const sv=mons.filter(c=>c.owner===b&&!c.dead);if(!sv.length||sv.some(c=>c.type!=='escoria'))throw 'não ergueu as escórias';
   b.hp=b.maxHp*.4;teles.length=0;b.ai.fenda=0;vai();vai();if(!b.ai.rage||teles.filter(t=>t.fire&&t.m===b).length<6)throw 'sem a Fenda de Brasa abaixo da metade';teles.length=0;
   const pd=P.ped,e0=pd.eco_korvath;delete pd.eco_korvath;killMonster(b);if(mons.some(c=>c.owner===b&&!c.dead))throw 'as escórias não sumiram';if(!P.ped.eco_korvath)throw 'Korvath não deixou a pista dos Ecos';
   if(!MISS.some(q=>q.map==='mina1'))throw 'sem missões da mina';info('Korvath nv '+b.lvl+', '+b.maxHp+' de vida');switchMapNow('altaforja',null);});
  t('Gruta do Silente: fechada até o nível 33 nos Rochedos; 3 andares escuros; Morvane dispara canhões, lança a âncora, chama a tripulação e ergue a maré',()=>{const gru=['enguia','marujoF','coralV','eremita','corsario'];
   for(const id of['gruta1','gruta2','gruta3']){const M=MAPS[id];if(!M.dark||M.theme!==17)throw id+' não é andar escuro da gruta';for(const[tp]of M.mons)if(!gru.includes(tp))throw id+' tem '+tp;
    switchMapNow(id,null);const c={};for(const r of objRows)for(const o of r)c[o.spr]=(c[o.spr]||0)+1;if(!M.caveObj.some(k=>c[k]))throw id+' sem destroços nem corais';
    for(const to in M.portals){const p=portalPt(to),j=Math.floor(p.y/TILE)*W+Math.floor(p.x/TILE);if(solid[j]||!REACH[j])throw id+': escada para '+to+' sem passagem';}}
   for(const k of gru)if(!CONS[k]||!LOOTM[k]||!SPR['con_'+k])throw k+' sem material ou consumível';
   switchMapNow('rochedos',null);cura();if(!objRows.some(r=>r.some(o=>o.spr==='grutaMar')))throw 'sem a boca da gruta';P.lvl=32;const p=portalPt('gruta1'),j=Math.floor(p.y/TILE)*W+Math.floor(p.x/TILE);if(solid[j]||!REACH[j])throw 'a boca da gruta fica sem passagem';
   P.x=p.x;P.y=p.y;P.portalCD=0;loading=false;portalTick(.05);if(loading)throw 'entrou na gruta antes do nível 33';P.lvl=33;if(grutaFecha('gruta1'))throw 'a gruta não abriu no 33';
   switchMapNow('gruta3',null);const b=mons.find(ehChefe);if(!b||b.type!=='morvane')throw 'o chefe não apareceu';const jb=Math.floor(b.y/TILE)*W+Math.floor(b.x/TILE);if(solid[jb]||!REACH[jb])throw 'Morvane nasceu em lugar bloqueado';
   const vai=()=>{cura();P.stealth=0;b.state='chase';b.sx=b.x;b.sy=b.y;update(.05);};
   P.x=b.x+40;P.y=b.y;teles.length=0;b.ai.salva=0;b.ai.ancora=99;b.ai.trip=99;vai();if(!teles.some(t=>t.fire&&t.m===b))throw 'sem a Salva de Canhões';
   teles.length=0;b.ai.ancora=0;vai();if(!teles.some(t=>t.r>=38&&t.m===b))throw 'sem a Âncora';
   b.ai.trip=0;vai();const sv=mons.filter(c=>c.owner===b&&!c.dead);if(!sv.length||sv.some(c=>c.type!=='marujoF'))throw 'não chamou a tripulação';
   b.hp=b.maxHp*.4;teles.length=0;b.ai.onda=0;b.ai.salva=99;b.ai.ancora=99;vai();vai();if(!b.ai.rage||teles.filter(t=>t.m===b).length<7)throw 'sem a Maré Silente abaixo da metade';teles.length=0;
   delete P.ped.eco_morvane;killMonster(b);if(mons.some(c=>c.owner===b&&!c.dead))throw 'a tripulação não sumiu';if(!P.ped.eco_morvane)throw 'Morvane não deixou a pista dos Ecos';
   if(!MISS.some(q=>q.map==='gruta1'))throw 'sem missões da gruta';info('Morvane nv '+b.lvl+', '+b.maxHp+' de vida');switchMapNow('porto',null);});
  t('Os Ecos: a Elara conta o objetivo e os chefes deixam pistas',()=>{const ped0=P.ped,tab0=diaTab,w0=MENT_W,timer0=setTimeout,pend=[];
   try{for(const M of Object.values(MAPS))if(M.boss&&!ECOS.p[M.boss])throw 'chefe sem pista: '+M.boss;
    for(const[k,e]of Object.entries(ECOS.p))if(!MAPS[e.m]||MAPS[e.m].boss!==k)throw 'mapa da pista errado: '+k;
    P.ped=undefined;if(!ecoQuer()||ecoN()!==0)throw 'save antigo sem ped não funciona';P.ped={};
    if(!ecoQuer()||!diaAbertas().some(e=>e.t==='Os Ecos de Vorhan'))throw 'sem chamado da Elara';
    diaTab='ecos';renderDiario();if($('diarioBody').textContent.includes('???'))throw 'pistas expostas antes da conversa';
    openMentor('elara');for(const fala of ECOS.intro){if(!$('mentorBody').textContent.includes(fala))throw 'fala da Elara ausente';$('mentorBody').querySelector('[data-act="ecoAvanca"]').click();}
    if(P.ped.ecoIntro!==1||ecoQuer()||!$('mentorBody').querySelector('[data-act="ecoRever"]'))throw 'conversa não concluiu';
    $('mentorBody').querySelector('[data-act="ecoRever"]').click();for(let i=0;i<ECOS.intro.length;i++)$('mentorBody').querySelector('[data-act="ecoAvanca"]').click();
    if(P.ped.ecoIntro!==1||ecoRever)throw 'rever não voltou ao conteúdo normal';$('mentor').classList.add('hidden');
    setTimeout=(f,ms)=>{if(ms===2500)pend.push([f,ms]);return 0;};switchMapNow('encosta3',null);let b=mons.find(ehChefe);if(!b||b.dead){spawnBoss(false);b=mons.filter(ehChefe).at(-1);}killMonster(b);
    if(P.ped.eco_mestreMasc!==1||ecoN()!==1)throw 'chefe não deixou pista';killMonster(b);ecoPista(b);
    if(ecoN()!==1||pend.length!==1||pend[0][1]!==2500)throw 'pista ou banner duplicado';const morto=P.dead;cura();pend[0][0]();if($('bT').textContent!=='Pista encontrada!')throw 'sem banner da pista (morto antes: '+morto+')';
    const heroi=P;try{P=null;pend[0][0]();}finally{P=heroi;}
    renderDiario();if(!$('diarioTabs').textContent.includes('1/'+Object.keys(ECOS.p).length)||!$('diarioBody').textContent.includes('???')||!$('diarioBody').textContent.includes(ECOS.obj))throw 'aba Os Ecos incompleta';
   }finally{setTimeout=timer0;P.ped=ped0;diaTab=tab0;MENT_W=w0;ecoPasso=0;ecoRever=false;closeAll();}});
  t('Os Ecos: save antigo, resets da Elara, nove pistas e outras mestras',()=>{const p0=P,ped0=P.ped,tab0=diaTab,w0=MENT_W,passo0=ecoPasso,rever0=ecoRever,map0=CUR,estado0={...P},aliados0=allies.slice(),cam0=[cam.x,cam.y],aviso0=ecoAvisou,hint0=hinted10;
   try{const b={v:3,name:'Velho dos Ecos',cls:P.cls,lvl:1,xp:0,gold:10,inv:[],equip:{},pots:{hp:2,mp:1},x:(TC.x+.5)*TILE,y:(TC.y+2.5)*TILE,map:'valdor'};
    enter(b);if(!ecoQuer())throw 'save antigo carregado por enter não chama a Elara';openMentor('elara');
    if(!$('mentorBody').textContent.includes(ECOS.intro[0]))throw 'save antigo não abriu a conversa';
    if(!$('mentorBody').querySelector('[data-act="attrReset"]'))throw 'a conversa escondeu os serviços da Elara';
    if(mentorOf()==='elara'&&hasTree(P.cls)){P.quest={spec:CT().specs[0],prog:1,goal:1,done:true};openMentor('elara');
     if(!$('mentorBody').querySelector('[data-act="done"]'))throw 'a conversa escondeu a entrega da prova';P.quest=null;openMentor('elara');}
    for(let i=0;i<ECOS.intro.length;i++)$('mentorBody').querySelector('[data-act="ecoAvanca"]').click();
    if(P.ped.ecoIntro!==1||ecoQuer())throw 'save antigo não concluiu a conversa';openMentor('elara');
    if(hasTree(P.cls)&&!$('mentorBody').querySelector('[data-act="respec"]'))throw 'Elara perdeu o reset da árvore após a conversa';
    if(!$('mentorBody').querySelector('[data-act="attrReset"]'))throw 'Elara perdeu o reset de atributos após a conversa';
    if(Object.keys(ECOS.p).length!==9)throw 'esperadas nove pistas';for(const k of Object.keys(ECOS.p))P.ped['eco_'+k]=1;
    diaTab='ecos';renderDiario();if(!$('diarioTabs').querySelector('[data-d="ecos"]').textContent.includes('9/9'))throw 'aba não contou nove pistas';
    if($('diarioBody').textContent.includes('???'))throw 'pista desconhecida após encontrar todas';
    for(const e of Object.values(ECOS.p))if(!$('diarioBody').textContent.includes(e.x))throw 'pista completa ausente: '+e.t;
    openMentor('elara');if(!$('mentorBody').textContent.includes(ECOS.depois(9)))throw 'Elara não reconheceu as sete pistas';
    P.ped={};for(const w of ['selene','kaya']){if(!ecoQuer())throw 'pré-condição: conversa ainda não feita';openMentor(w);
     if($('mentorBody').querySelector('[data-act="ecoAvanca"],[data-act="ecoRever"]'))throw w+' mostrou botão dos Ecos';
     if(ECOS.intro.some(f=>$('mentorBody').textContent.includes(f)))throw w+' contou a introdução da Elara';}
   }finally{P=p0;P.ped=ped0;switchMapNow(map0,null);Object.assign(P,estado0);allies.splice(0,allies.length,...aliados0);[cam.x,cam.y]=cam0;diaTab=tab0;MENT_W=w0;ecoPasso=passo0;ecoRever=rever0;ecoAvisou=aviso0;hinted10=hint0;closeAll();}});
  t('Sahrem: a porta da pirâmide leva à tumba de 3 andares, com urnas, colunas e monstros próprios',()=>{const p=MAPS.sahrem.portals.tumba1,[px,py]=MAPS.sahrem.piramide;
   if(!p||p[0]!==px||p[1]!==py+1||p[2]!=='porta')throw 'a porta da pirâmide não leva à tumba';const tum=['besouroT','mumia','sentinela','sacerdote'];
   for(const id of['tumba1','tumba2','tumba3']){const M=MAPS[id];if(!M.dark||M.mask!==tumbaMask)throw id+' não é tumba escura';for(const[tp]of M.mons)if(!tum.includes(tp))throw id+' tem '+tp;
    switchMapNow(id,null);const c={};for(const r of objRows)for(const o of r)c[o.spr]=(c[o.spr]||0)+1;if(!c.urna&&!c.colunaT)throw id+' sem urnas nem colunas';}
   if(MAPS.tumba3.lv[1]!==40)throw 'o fundo devia ir até o nível 40';});
  t('Porto de Maresia: o mar a leste, dois cais com navios, o farol no quebra-mar; Costa, Praia e Rochedos com monstros do litoral',()=>{const lit=['caranguejo','gaivota','aguaviva','corsario','polvo'];
   if(!MAPS.encosta7.portals.costa||!MAPS.costa.portals.encosta7)throw 'a Encosta 07 não leva à Costa dos Ventos';
   for(const id of['costa','naufragios','rochedos']){for(const[tp]of MAPS[id].mons)if(!lit.includes(tp))throw id+' tem '+tp;}
   switchMapNow('porto',null);let mar=0,cais=0;for(let i=0;i<W*H;i++){if(ground[i]===G.WATER&&i%W>60)mar++;if(BRG[i])cais++;}if(mar<600)throw 'o Porto sem mar ('+mar+' tiles)';if(cais<16)throw 'sem cais de madeira ('+cais+')';
   const sp={};for(const r of objRows)for(const o of r)sp[o.spr]=(sp[o.spr]||0)+1;if((sp.navio||0)<2)throw 'faltam os navios';if(!sp.farol)throw 'sem o farol';
   for(const y0 of MAPS.porto.cais){const x=MAPS.porto.beira[y0]+8;if(!REACH[y0*W+x])throw 'o cais da linha '+y0+' não se alcança a pé';}
   const y=MAPS.porto.quebraMar;if(!REACH[y*W+MAPS.porto.beira[y]+8])throw 'o quebra-mar não se alcança a pé';
   for(const id of['naufragios','rochedos']){switchMapNow(id,null);let a=0,m=0;for(let i=0;i<W*H;i++){if(zoneMap[i]===11)a++;if(ground[i]===G.WATER&&zoneMap[i]===13)m++;}if(a<120||m<400)throw id+': praia '+a+', mar '+m;}
   const ms=MISS.filter(q=>q.city==='porto');if(ms.length<5)throw 'só '+ms.length+' missões no Porto';for(const q of ms)if(!lit.includes(q.mat)&&!['enguia','marujoF','coralV','eremita'].includes(q.mat))throw q.id+' pede material de fora';info(ms.length+' missões no Porto');});
  t('Altaforja: muralha de granito, a Grande Forja e a mina selada; Passo da Serra pelo norte do Covil; Picos e Geleira com monstros da neve',()=>{const nev=['cabra','loboN','ursoB','gaviao','nevasca'];
   if(!MAPS.covil.portals.passo||!MAPS.passo.portals.covil)throw 'o Covil não leva ao Passo da Serra';
   for(const id of['passo','picos','geleira']){for(const[tp]of MAPS[id].mons)if(!nev.includes(tp))throw id+' tem '+tp;if(MAPS[id].theme!==14)throw id+' sem neve';}
   switchMapNow('altaforja',null);if(MAPS.altaforja.wallStyle!=='granito')throw 'sem muralha de granito';const sp={};for(const r of objRows)for(const o of r)sp[o.spr]=(sp[o.spr]||0)+1;
   for(const k of['grandeForja','torreG','muroHG'])if(!sp[k])throw 'falta '+k;if(!sp.minaSelada&&!sp.minaAberta)throw 'falta a mina';const[fx,fy]=MAPS.altaforja.forja;if(!REACH[(fy+1)*W+fx])throw 'a frente da Grande Forja não se alcança';
   const L=mundoPos().pos;if(L.altaforja[0]<=L.arcadia[0]||L.altaforja[1]>=L.covil[1])throw 'Altaforja devia ficar acima do Covil e à direita de Arcádia';
   const ms=MISS.filter(q=>q.city==='altaforja');if(ms.length<5)throw 'só '+ms.length+' missões em Altaforja';for(const q of ms)if(!nev.includes(q.mat)&&!['ratazana','mineiroA','besouroP','escoria','sentinelaF'].includes(q.mat))throw q.id+' pede material de fora';info(ms.length+' missões em Altaforja');});
  t('Teleporte do menu de testes (?dev): apelidos achados e chegada na praça das cidades',()=>{for(const a in TPA)if(!MAPS[TPA[a]])throw a+' leva a um mapa que não existe';
   for(const[q,id]of[['sahrem','sahrem'],['sahrem_dungeon01','tumba1'],['sahrem_field04','dunasS'],['pinheiral_field07','encosta7'],['@x',null],['Pântano','pantano'],['torreArcadia','torreArcadia'],['porto_field02','naufragios'],['altaforja_field03','geleira']])if(tpFind(q)!==id)throw q+' achou '+tpFind(q);
   for(const c in TPREG){switchMapNow(c,'@centro');const j=Math.floor(P.y/TILE)*W+Math.floor(P.x/TILE);if(solid[j]||!REACH[j])throw 'em '+c+' o herói chega em lugar bloqueado';}
   switchMapNow('valdor',null);info(Object.keys(TPA).length+' apelidos');});
  t('Arcádia: fosso redondo, 4 pontes, a Torre no centro; Planalto com runas; portão norte em Valdor',()=>{switchMapNow('arcadia',null);const at=(x,y)=>y*W+x;
   let agua=0;for(let i=0;i<W*H;i++)if(ground[i]===G.WATER)agua++;if(agua<150)throw 'fosso pequeno: '+agua+' tiles';
   for(const[x,y,n]of[[TC.x,TC.y-17,'norte'],[TC.x,TC.y+17,'sul'],[TC.x-17,TC.y,'oeste'],[TC.x+17,TC.y,'leste']]){const i=at(x,y);if(solid[i]||ground[i]!==G.PATH)throw 'sem ponte ao '+n;if(!REACH[i])throw 'ponte ao '+n+' não se alcança a pé';}
   if(ground[at(TC.x+12,TC.y+12)]!==G.WATER||!solid[at(TC.x+12,TC.y+12)])throw 'fosso sem água fora das pontes';
   const c={};for(const r of objRows)for(const o of r)c[o.spr]=(c[o.spr]||0)+1;const muros=(c.muroH||0)+(c.muroV||0)+(c.muroHA||0);
   if(muros<60)throw 'muralha redonda com só '+muros+' trechos';if((c.torreA||0)<12)throw 'só '+(c.torreA||0)+' torres (8 nos portões + 4 nas diagonais)';
   if((c.cristal||0)<4||(c.paredeRuna||0)<4)throw 'praças rúnicas incompletas';
   for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(hyp(x+.5-(TC.x+.5),y+.5-(TC.y+.5))<14&&ground[at(x,y)]===G.GRASS)throw 'grama dentro da cidade em '+x+','+y;if((c.torreMagos||0)!==1||!solid[at(TC.x,TC.y)])throw 'a Torre não está no centro';
   switchMapNow('planalto',null);const runas=objRows.reduce((s,r)=>s+r.filter(o=>o.spr==='runa').length,0);if(runas<10)throw 'só '+runas+' pedras rúnicas';
   switchMapNow('valdor',null);const torres=objRows.reduce((s,r)=>s+r.filter(o=>o.spr==='torre'&&o.ty<TC.y-8).length,0);if(torres<4)throw 'portão norte de Valdor sem torres ('+torres+')';
   info(agua+' tiles de fosso, 4 pontes, '+runas+' pedras rúnicas');});
  t('campos novos: Vale dos Lenhadores entre a Estrada do Sul e Pinheiral, Bosque dos Sussurros entre o Planalto e Arcádia',()=>{const L=mundoPos().pos;
   for(const[a,m,b]of[['estrada','lenhadores','pinheiral'],['planalto','bosque','arcadia']]){if(!MAPS[a].portals[m]||!MAPS[b].portals[m]||MAPS[a].portals[b]||MAPS[b].portals[a])throw m+' não está entre '+a+' e '+b;
    if(!(L[a][1]<L[m][1]&&L[m][1]<L[b][1])&&!(L[a][1]>L[m][1]&&L[m][1]>L[b][1]))throw m+' fora de ordem no mapa do mundo';}
   let cam=0;for(const id of['lenhadores','bosque']){switchMapNow(id,null);for(const[x,y,s]of MAPS[id].deco){if((objRows[y]||[]).filter(o=>o.tx===x).length!==1)throw s+' em cima de outro objeto em '+id+' ('+x+','+y+')';if(!(objRows[y]||[]).some(o=>o.tx===x&&o.spr===s))throw 'sem '+s+' em '+id;}
    if(id==='bosque')for(let i=0;i<W*H;i++)if(ground[i]===G.PATH)cam++;}
   if(cam>60)throw 'o Bosque não devia ter estrada ('+cam+' tiles de caminho)';
   switchMapNow('bosque',null);if(!(passagem.rota||[]).length)throw 'o Bosque ficou sem passagem entre os portais';
   for(const i of passagem.rota){const x=i%W,y=(i/W)|0;if(y<3||y>H-4)continue;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const j=(y+dy)*W+x+dx;if(solid[j]&&ground[j]!==G.WATER&&ground[j]!==G.CLIFF&&!MAPS.bosque.deco.some(d=>d[1]*W+d[0]===j))throw 'árvore no meio da passagem do Bosque em '+(x+dx)+','+(y+dy);}}info('campos novos ligados; '+cam+' tiles de caminho no Bosque (só as pontas)');});
  t('clareiras: nenhum mapa de fora com chão grande preso entre as árvores',()=>{const ruim=[];for(const id in MAPS){const M=MAPS[id];if(M.interior||M.cave||M.town)continue;genWorld(id);
    let free=0,lock=0;for(let i=0;i<W*H;i++)if(!solid[i]){free++;if(!REACH[i])lock++;}if(lock/free>.08)ruim.push(id+' '+(100*lock/free|0)+'%');}genWorld(CUR);
   if(ruim.length)throw 'chão preso: '+ruim.join(', ');});
  t('copa transparente: árvore na frente do herói fica meio transparente e volta ao normal quando ele sai',()=>{genWorld('floresta');
    let o=null;for(let y=2;y<H-2&&!o;y++)for(const q of objRows[y])if(q.spr.startsWith('tree')){o=q;break;}if(!o)throw 'sem árvore';
    const px=P.x,py=P.y,ms=mons.splice(0);try{P.x=o.px;P.y=o.py-18;for(let k=0;k<30;k++)copaFade(o);if(!(o.fa<.5))throw 'não ficou transparente ('+o.fa+')';
     P.x=o.px+200;for(let k=0;k<30;k++)copaFade(o);if(!(o.fa>.95))throw 'não voltou ('+o.fa+')';P.x=o.px;P.y=o.py+8;o.fa=1;copaFade(o);if(o.fa<1)throw 'árvore atrás do herói ficou transparente';
     if(copaFade({spr:'fountain',px:P.x,py:P.y+18})!==1)throw 'objeto que não é árvore mudou';}finally{P.x=px;P.y=py;mons.push(...ms);genWorld(CUR);}});
  t('Torre dos Magos: no centro de Arcádia, porta ao sul, salão redondo com a Selene; ao sair, na frente da porta',()=>{switchMapNow('arcadia',null);
   const o=objRows.flat().find(o=>o.spr==='torreMagos');if(!o||o.label!=='Torre dos Magos')throw 'a Torre não tem o nome ao passar o mouse';
   if(SPR.torreMagos.n.height!==TORRE_H||SPR.torreMagos.n.width!==80)throw 'desenho da Torre com tamanho errado';
   const p=portalPt('torreArcadia');if(p.y<o.py)throw 'a porta não fica embaixo da Torre';
   switchMapNow('torreArcadia','arcadia');const M=MAPS.torreArcadia;if(!M.round||!solid[(TC.y-6)*W+TC.x-9])throw 'o salão não é redondo (o canto deveria ser parede)';
   if(TALK.length!==1||TALK[0].p.n!=='Arquimaga Selene')throw 'a Selene não está no salão';cura();P.x=TALK[0].x;P.y=TALK[0].y+6;const it=nearestInteract();
   if(!it||it.kind!=='talk')throw '[E] não conversa com a Selene';P.ped.selo=3;interact(it);if(!(TALK[0].until>time))throw 'a Selene não falou';
   for(const q of SALAO)if(q.id==='selene')throw 'a Selene entrou no salão da Guilda';
   switchMapNow('arcadia','torreArcadia');if(P.y<=p.y||hyp(P.x-p.x,P.y-p.y)>3*TILE)throw 'ao sair, o herói não ficou na frente da porta';render(.05,0);
   info('Torre de 80×'+TORRE_H+' px, salão com '+M.deco.filter(d=>d[2]==='estante').length+' estantes; Selene: '+GENTE[0].f.length+' falas');});
  // mestres de classe (Arcádia etapa 3 e a cabana da Kaya): prova e promoção com o mestre; a Elara manda até ele; save antigo termina com a Elara
  for(const[cls,w,casa,city,deus,lugar]of[['mago','selene','torreArcadia','arcadia','Astrael','Torre'],['arqueira','kaya','cabanaKaya','pinheiral','Ilvara','Pinheiral']])
  t(`mestre de classe: ${cls} faz a prova e a promoção com ${MENTN[w][0]}; a Elara manda até lá`,()=>{const N=MENTN[w][0];
   const acts=()=>[...$('mentorBody').querySelectorAll('[data-act]')].map(b=>b.dataset.act),clica=a=>$('mentorBody').querySelector(`[data-act="${a}"]`).click();
   const mestre=()=>{switchMapNow(casa,city);cura();const q=TALK.find(q=>q.p.id===w);if(!q)throw N+' não está em '+casa;P.x=q.x;P.y=q.y+6;return nearestInteract();};
   enter({cls,name:'Mestre'});P.ped.ecoIntro=1;for(let i=0;i<40&&P.jlvl<10;i++)gainXp(xpNeed(P.lvl));
   if(mentorOf()!==w||!mentorAlert(w)||mentorAlert('elara'))throw `o "!" na Classe 10 devia ficar em ${N}`;
   openMentor('elara');if(acts().includes('take')||!new RegExp(lugar).test($('mentorBody').textContent)||!acts().includes('attrReset'))throw `a Elara devia mandar para ${lugar} e continuar com os atributos`;
   let it=mestre();if(promptText(it)!=='[E] Falar com '+N)throw 'texto: '+promptText(it);interact(it);
   if($('mentor').querySelector('h2').textContent!==N||!new RegExp(deus).test($('mentorBody').textContent))throw 'a janela não é de '+N;
   if(acts().includes('attrReset'))throw 'o reset de atributos é só com a Elara';
   const s=$('mentorBody').querySelector('[data-act="take"]').dataset.spec;clica('take');if(!P.quest||P.quest.by!==w)throw 'a prova não ficou com '+N;
   P.quest.prog=P.quest.goal;questCheck();hudExtra();if(!$('quest').textContent.includes(N))throw 'o HUD não manda voltar a '+N;
   interact(mestre());clica('done');if(P.spec!==s)throw 'não virou aprendiz com '+N;for(let i=0;i<200&&P.jlvl<25;i++)gainXp(jobNeed(P.jlvl));
   if(!mentorAlert(w))throw 'sem "!" na promoção';renderMentor();clica('promo');if(P.promo!==2)throw 'sem promoção com '+N;$('mentor').classList.add('hidden');
   enter({cls,name:'Antigo'});P.ped.ecoIntro=1;for(let i=0;i<40&&P.jlvl<10;i++)gainXp(xpNeed(P.lvl));P.quest={spec:s,prog:1,goal:1,done:true}; // prova aceita com a Elara num save antigo
   if(mentorOf()!=='elara')throw 'prova antiga devia terminar com a Elara';interact(mestre());if(acts().includes('done'))throw N+' concluiu prova da Elara';
   openMentor('elara');if(!acts().includes('done'))throw 'a Elara não concluiu a prova antiga';clica('done');if(mentorOf()!==w)throw 'depois da prova antiga, a promoção devia ser com '+N;
   $('mentor').classList.add('hidden');enter({cls:'guerreiro',name:'Visita'});interact(mestre());const q=TALK.find(q=>q.p.id===w);
   if(!$('mentor').classList.contains('hidden')||!(q.until>time))throw 'com o Guerreiro, '+N+' devia só conversar';
   info(N+': prova "'+SPECS[s].trial.t+'" e promoção a '+SPECS[s].n);});
  t('cabana da Kaya: canto nordeste de Pinheiral, fora da paliçada, na mata, com trilha (sem portão novo) e dá para chegar',()=>{switchMapNow('pinheiral',null);
   const o=objRows.flat().find(o=>o.spr==='cabanaKaya'),p=portalPt('cabanaKaya');if(!o||o.label!=='Cabana da Caçadora Kaya')throw 'a cabana não tem o nome ao passar o mouse';
   const tx=Math.floor(p.x/TILE),ty=Math.floor(p.y/TILE);if(tx<56||ty>18)throw 'a cabana não está no canto nordeste ('+tx+','+ty+')';
   if(!REACH[ty*W+tx]&&!REACH[(ty+1)*W+tx])throw 'não dá para chegar na porta da cabana';
   const ob=objRows.flat(),n=s=>ob.filter(o=>o.spr===s).length;if(n('alvo')<2||n('lenha')<1||n('varalPeles')<1)throw 'faltam alvos, lenha ou varal';
   let arv=0,trilha=0;for(let y=ty-12;y<=ty+12;y++)for(let x=tx-12;x<=tx+12;x++){if(x<0||y<0||x>=W||y>=H)continue;if(ground[y*W+x]===G.PATH)trilha++;}
   arv=ob.filter(o=>/^tree/.test(o.spr)&&hyp(o.tx-tx,o.ty-ty)<12).length;if(arv<40)throw 'mata rala em volta da cabana: '+arv+' árvores';if(trilha<10)throw 'sem trilha perto da cabana';
   switchMapNow('cabanaKaya','pinheiral');const tem=s=>objRows.flat().some(o=>o.spr===s);if(!tem('lareira')||!tem('armeiro')||!tem('lobo'))throw 'falta lareira, armeiro ou o lobo Cinza';
   switchMapNow('pinheiral','cabanaKaya');if(hyp(P.x-p.x,P.y-p.y)>3*TILE)throw 'ao sair, o herói não ficou na frente da porta';
   info(arv+' árvores em volta, '+trilha+' tiles de trilha');});
  t('inventário: peso e capacidade',()=>{enter({cls:'guerreiro',name:'Peso'});P.mats={};const w=weightNow(),esp=(P.pots.hp+P.pots.mp)*WPOT+WT.arma+WT.peito;
   if(w!==esp)throw 'peso '+w+', esperado '+esp;if(capOf()!==725)throw 'capacidade nv1 '+capOf();info('herói novo: '+w+' / '+capOf());});
  t('inventário: elite deixa 2 materiais e o herói pega',()=>{switchMapNow('floresta',null);cura();loots.length=0;const m=makeMon('slime',P.x+30,P.y,3,{elite:true});mons.push(m);killMonster(m);
   const l=loots.find(x=>x.kind==='mat');if(!l||l.n!==2)throw 'material não caiu';for(let i=0;i<120&&loots.includes(l);i++){l.x=P.x;l.y=P.y;update(.05);}if(P.mats.slime!==2)throw 'não pegou: '+JSON.stringify(P.mats);});
  t('inventário: vender materiais',()=>{const g=P.gold;stackAction('sellAll','mat','slime');if(P.gold!==g+2*LOOTM.slime.v||P.mats.slime)throw 'venda errada';});
  t('inventário: acima de 50% não regenera',()=>{P.mats={golem:Math.ceil(capOf()*.6/10)};P.hp=P.st.hp/2;const h=P.hp;P.combatT=-99;for(let i=0;i<40;i++)update(.05);if(P.hp!==h)throw 'regenerou';});
  t('inventário: acima de 90% não ataca',()=>{P.mats={golem:Math.ceil(capOf()*.95/10)};const m=makeMon('slime',P.x+10,P.y,1);mons.push(m);P.target=m;const hp=m.hp;P.atkT=0;basicAttack();useSkill(0);tick(10);
   if(m.hp!==hp)throw 'atacou com peso demais';if(canCarry(WPOT))throw 'deveria recusar mais peso';P.mats={};P.target=null;});
  t('inventário: as 3 abas aparecem na bolsa',()=>{P.mats={esquilo:5,lobo:1};P.inv.push(genItem(5,0,'elmo'));for(const tb of['uso','equip','etc']){bagTab=tb;sel=null;renderBag();const E=bagEntries();if(!E.length)throw 'aba '+tb+' vazia';sel={key:E[0].key,eq:false};renderBag();}
   if($('invGrid').querySelector('.qt').textContent!=='5')throw 'pilha sem quantidade';bagTab='equip';sel=null;});
  t('inventário: save antigo, sem materiais, carrega',()=>{enter({v:1,name:'Antigo',cls:'mago',lvl:5,xp:0,gold:10,inv:[],equip:{},pots:{hp:2,mp:1},x:(TC.x+.5)*TILE,y:(TC.y+2.5)*TILE,map:'valdor'});
   if(!P.mats||Object.keys(P.mats).length)throw 'mats não iniciou vazio';if(!(weightNow()>0))throw 'peso inválido';saveReal();if(loadSave().v!==7||!loadSave().mats||!loadSave().miss||loadSave().jlvl!==5||!loadSave().tons)throw 'save novo sem v:7, mats, miss, jlvl ou tons';});
  t('atributos: herói novo começa com 5 em tudo e sem pontos',()=>{enter({cls:'guerreiro',name:'Atrib'});if(ATTR.some(([k])=>P.attr[k]!==5)||attrFree()!==0)throw JSON.stringify(P.attr)+' livres '+attrFree();});
  t('atributos: níveis dão pontos e a Força vira ataque',()=>{for(let i=0;i<20&&P.lvl<10;i++)gainXp(xpNeed(P.lvl));if(attrFree()!==27)throw 'nível 10 com '+attrFree()+' pontos (esperado 27)';
   const a0=P.st.atk,h0=P.st.hp,c0=capOf();toggleAttr();attrAdd('forca',5);attrAdd('forca',5);attrAdd('vita',5);if(P.attr.forca!==5)throw 'aplicou antes de confirmar';attrConfirm();toggleAttr();
   if(P.attr.forca!==15||P.attr.vita!==10||attrFree()!==12)throw 'distribuição errada: '+JSON.stringify(P.attr);if(!(P.st.atk>a0&&P.st.hp>h0&&capOf()===c0+100))throw 'ataque, vida ou peso não subiram';
   info('ataque '+a0+' → '+P.st.atk+', vida '+h0+' → '+P.st.hp);});
  t('atributos: nível 50 com o principal em 99 dá o ataque de antes',()=>{const out=[];for(const c of Object.keys(CL)){P.cls=c;P.lvl=50;P.attr=newAttr(ATTR_INI);P.attr[MAINAT[c]]=99;
    const at=attrStats(CL[c],49).atk,old=CL[c].atk+CL[c].g.atk*49;if(Math.abs(at-old)>old*.05)throw c+': '+at.toFixed(0)+' contra '+old.toFixed(0);out.push(c+' '+Math.round(at));}
   P.cls='guerreiro';P.lvl=10;P.attr={forca:15,agil:5,vita:10,inte:5,dest:5,sorte:5};recalc();info(out.join(', '));});
  t('atributos: metade no principal e metade em Vitalidade fica perto do herói de antes (nv 10, 30, 50)',()=>{const out=[],sv=[P.cls,P.lvl,P.attr];try{
   for(const c of Object.keys(CL))for(const L of[10,30,50]){P.cls=c;P.lvl=L;P.attr=newAttr(ATTR_INI);let f=attrFree();const m=Math.min(94,Math.ceil(f/2));P.attr[MAINAT[c]]+=m;f-=m;P.attr.vita+=Math.min(94,f);
    const s=attrStats(CL[c],L-1),g=CL[c].g,o={atk:CL[c].atk+g.atk*(L-1),def:CL[c].def+g.def*(L-1),hp:CL[c].hp+g.hp*(L-1)};
    for(const k in o){const r=s[k]/o[k];if(r<.75||r>1.25)throw c+' nv '+L+' '+k+': '+Math.round(s[k])+' contra '+Math.round(o[k]);}
    if(L===30)out.push(c+' nv30: ataque '+Math.round(s.atk)+'/'+Math.round(o.atk)+', defesa '+Math.round(s.def)+'/'+Math.round(o.def)+', vida '+Math.round(s.hp)+'/'+Math.round(o.hp));}
   }finally{[P.cls,P.lvl,P.attr]=sv;recalc();}info(out.join(' • '));});
  t('atributos: Mestra Elara redefine por 1000 (tudo volta a 1)',()=>{P.gold=500;if(attrReset())throw 'resetou sem ouro';P.gold=1500;if(!attrReset()||P.gold!==500)throw 'não cobrou 1000';
   if(ATTR.some(([k])=>P.attr[k]!==1)||attrFree()!==attrTotal()||attrTotal()!==24+27)throw 'depois do reset: '+JSON.stringify(P.attr)+' livres '+attrFree();
   const eco0=P.ped.ecoIntro;try{P.ped.ecoIntro=1;openMentor();if(!$('mentorBody').querySelector('[data-act="attrReset"]'))throw 'sem botão na Mestra Elara';}finally{if(eco0===undefined)delete P.ped.ecoIntro;else P.ped.ecoIntro=eco0;$('mentor').classList.add('hidden');}});
  t('atributos: Agilidade dá esquiva',()=>{P.attr.agil=99;recalc();if(!(P.st.dodge>.2))throw 'esquiva '+P.st.dodge;let z=0;for(let i=0;i<200;i++)if(preHurt(10,null,2)===0)z++;if(z<20)throw 'só esquivou '+z+' de 200';P.attr.agil=1;recalc();});
  t('níveis: save antigo ganha nível de Classe e mantém os pontos',()=>{const b={v:3,name:'Velho',cls:'guerreiro',xp:0,gold:10,inv:[],equip:{},pots:{hp:2,mp:1},x:(TC.x+.5)*TILE,y:(TC.y+2.5)*TILE,map:'valdor'};
   enter(Object.assign({},b,{lvl:20,spec:'paladino',promo:1,ranks:{giro:5,vigor:5,grito:5,pele:5}}));if(P.jlvl!==11||ptsFree()!==0||rk('pele')!==5)throw 'aprendiz nv 20: Classe '+P.jlvl+', livres '+ptsFree();
   enter(Object.assign({},b,{lvl:20,ranks:{giro:5,vigor:5,grito:5,pele:5}}));if(P.jlvl!==10||ptsFree()!==9||rk('pele'))throw 'sem caminho nv 20: Classe '+P.jlvl+', livres '+ptsFree();
   if(ATTR.some(([k])=>P.attr[k]!==5)||attrFree()!==attrTotal()-24)throw 'save antigo sem atributos: '+JSON.stringify(P.attr);
   info('aprendiz nv 20 → Classe 11; sem caminho nv 20 → Classe 10, pontos devolvidos; '+attrFree()+' pontos de atributo');});
  // Guilda de Valdor: interior e mural de missões
  t('guilda: entrar pela porta e achar o mural',()=>{switchMapNow('valdor',null);switchMapNow('guilda','valdor');cura();if(!(BOARD.x>0))throw 'mural sem posição';
   P.x=BOARD.x;P.y=BOARD.y+6;const it=nearestInteract();if(!it||it.kind!=='board')throw 'mural não é o objeto mais próximo';interact(it);
   if($('board').classList.contains('hidden'))throw 'painel não abriu';const n=$('boardBody').querySelectorAll('.mcard').length;if(n!==MISS.filter(q=>q.city==='valdor').length)throw n+' missões no painel';closeAll();});
  t('Valdor: muralha com portões e torres',()=>{switchMapNow('valdor',null);const c={};for(const r of objRows)for(const o of r)c[o.spr]=(c[o.spr]||0)+1;
   if(!c.muroH||!c.muroV)throw 'sem muro';const saidas=Object.values(MAPS.valdor.portals).filter(p=>p[2]!=='porta').length;if((c.torre||0)<4+2*saidas)throw 'só '+(c.torre||0)+' torres';
   info((c.muroH+c.muroV)+' trechos de muro, '+c.torre+' torres, '+((c.banca||0)+(c.banca2||0))+' bancas, '+(c.poco||0)+' poço, '+(c.lampiao||0)+' lampiões');});
  t('Pinheiral: paliçada de madeira e cabanas rústicas',()=>{switchMapNow('pinheiral',null);const c={};for(const r of objRows)for(const o of r)c[o.spr]=(c[o.spr]||0)+1;
   const saidas=Object.values(MAPS.pinheiral.portals).filter(p=>p[2]!=='porta').length;if(!c.paliH||!c.paliV)throw 'sem paliçada';if((c.torreM||0)<4+2*saidas)throw 'só '+(c.torreM||0)+' torres de vigia';
   if(c.muroH||c.torre)throw 'Pinheiral não devia ter muro de pedra';if(Object.keys(c).some(k=>/^house\d/.test(k)))throw 'ainda há casa de Valdor em Pinheiral';
   for(const s of['ferrariaR','guilda2'])if(!c[s])throw 'serviço sem cabana: '+s;if(c.casaElaraR)throw 'a casa da Elara devia ser só em Valdor';info(c.torreM+' torres de vigia, '+((c.cabana1||0)+(c.cabana2||0))+' cabanas comuns');});
  t('Valdor: casas comuns e o nome da Guilda ao passar o mouse',()=>{switchMapNow('valdor',null);let casas=0,g=null;for(const r of objRows)for(const o of r){if(/^house/.test(o.spr))casas++;if(o.spr==='guilda')g=o;}
   if(casas<6)throw 'só '+casas+' casas comuns';const h=houseAt(g.px,g.py-10);if(!h||h.label!=='Guilda de Valdor')throw 'mouse sobre a Guilda mostrou: '+(h&&h.label);
   const ht=houseAt(g.px,g.py-80);if(!ht||ht.label!=='Guilda de Valdor')throw 'mouse na torre da Guilda não mostrou o nome';
   // Guilda grande: 4×3 tiles sólidos, porta livre na frente, sem lampião dentro
   const gx=Math.round(g.px/TILE),gy=g.ty;for(let dy=0;dy<3;dy++)for(let dx=-2;dx<2;dx++)if(!solid[(gy-dy)*W+gx+dx])throw 'Guilda sem chão ocupado em '+(gx+dx)+','+(gy-dy);
   if(objRows.some(r=>r.some(o=>o.spr==='lampiao'&&o.tx>=gx-2&&o.tx<gx+2&&o.ty<=gy&&o.ty>gy-3)))throw 'lampião dentro da Guilda';
   const pd=MAPS.valdor.portals.guilda;if(blocked((pd[0]+.5)*TILE,(pd[1]+.5)*TILE,4))throw 'a porta da Guilda ficou bloqueada';
   if(houseAt((TC.x+.5)*TILE,(TC.y+.5)*TILE))throw 'a praça não devia ter nome';info(casas+' casas comuns + a Guilda');});
  t('casa da Mestra Elara: ela atende lá dentro',()=>{switchMapNow('valdor',null);if(MENTOR.x>0)throw 'Elara continua na praça de Valdor';
   let c=null;for(const r of objRows)for(const o of r)if(o.spr==='casaElara')c=o;if(!c||c.label!=='Casa da Mestra Elara')throw 'casa sem sprite ou nome';
   switchMapNow('casaElara','valdor');cura();if(!(MENTOR.x>0))throw 'Elara não está na casa';P.x=MENTOR.x;P.y=MENTOR.y+14;const it=nearestInteract();if(!it||it.kind!=='mentor')throw 'não dá para falar com ela';
   interact(it);if($('mentor').classList.contains('hidden'))throw 'janela da mentora não abriu';closeAll();
});
  t('cidades: mercador, Guilda e ferreiro em todas; a Elara só em Valdor; gente própria em cada uma',()=>{const cid=Object.keys(MAPS).filter(k=>MAPS[k].town);if(cid.length<2)throw 'cidades: '+cid;
   for(const c of cid){switchMapNow(c,null);if(!(NPC.x>0))throw c+': sem mercador na praça';if(MENTOR.x>0)throw c+': Elara devia estar dentro de casa';
    if(!CIDP[c])throw c+': sem gente própria (CIDP, 24)';if(cidP()!==CIDP[c])throw c+': a praça não usa a gente da cidade';
    const sp=new Set();for(const r of objRows)for(const o of r)if(o.label)sp.add(o.spr);if(![...sp].some(x=>x.startsWith('ferraria')))throw c+': sem ferreiro';
    const elara=[...sp].some(x=>x.startsWith('casaElara'));if(elara!==(c==='valdor'))throw c+(elara?': a casa da Elara devia ser só em Valdor':': Valdor sem a casa da Elara');
    if(![...sp].some(s=>/^guilda/.test(s)))throw c+': sem Guilda';
    openShop();if(shopEl.querySelector('h2').textContent!==CIDP[c].merc[0])throw c+': a loja não mostra o mercador da cidade';closeAll();
    for(const to in MAPS[c].portals){const I=MAPS[to];if(!I.interior)continue;switchMapNow(to,c);cura();
     if(I.mentorAt){P.x=MENTOR.x;P.y=MENTOR.y+14;if((nearestInteract()||{}).kind!=='mentor')throw to+': não fala com a Elara';}
     if(I.smith){P.x=SMITH.x;P.y=SMITH.y+4;if((nearestInteract()||{}).kind!=='smith')throw to+': não fala com o ferreiro';
      if(!I.deco.some(d=>d[2]===CIDP[c].smith[1]))throw to+': o ferreiro não é o da cidade';openSmith();if($('smith').querySelector('h2').textContent!==CIDP[c].smith[0])throw to+': janela com outro ferreiro';closeAll();}
     if(I.board){P.x=BOARD.x;P.y=BOARD.y+6;if((nearestInteract()||{}).kind!=='board')throw to+': não acha o mural';
      if(!I.deco.some(d=>d[2]===CIDP[c].bar[1]))throw to+': a taverneira não é a da cidade';if(TALK.map(q=>q.p.id).join()!==CIDP[c].salao.join())throw to+': o salão não tem a gente da cidade';}
     switchMapNow(c,to);}}
   // ninguém se repete entre as cidades
   const nomes=cid.flatMap(c=>[CIDP[c].merc[0],CIDP[c].smith[0],CIDP[c].bar[0],...CIDP[c].salao]);if(new Set(nomes).size!==nomes.length)throw 'gente repetida entre as cidades';
   info(cid.map(c=>MAPS[c].n+' ('+CIDP[c].merc[0]+')').join(', '));});
  t('ferreiro: casa, interior e conversa',()=>{switchMapNow('valdor',null);let c=null;for(const r of objRows)for(const o of r)if(o.spr==='ferraria')c=o;if(!c||c.label!=='Ferreiro')throw 'casa sem sprite ou nome';
   switchMapNow('ferraria','valdor');cura();if(!(SMITH.x>0))throw 'ferreiro sem posição';P.x=SMITH.x;P.y=SMITH.y+4;const it=nearestInteract();if(!it||it.kind!=='smith')throw 'não dá para falar com ele';
   interact(it);if($('smith').classList.contains('hidden'))throw 'painel não abriu';closeAll();});
  t('ferreiro: +1 a +5 sem risco, custo dobrando e material certo',()=>{const arma=genItem(10,0,'arma'),elmo=genItem(10,0,'elmo');P.inv.push(arma,elmo);P.gold=100000;P.mats={zumbi:5,golem:1};
   const atk0=arma.stats.atk,g0=P.gold,falha=()=>.99;for(let i=0;i<5;i++)refine(arma,falha);
   if(arma.ref!==5)throw 'chegou só a +'+arma.ref;if(P.gold!==g0-3100)throw 'custo errado: '+(g0-P.gold);if(P.mats.zumbi)throw 'não gastou 1 minério por vez';
   if(!(arma.stats.atk>atk0))throw 'ataque não subiu';if(!/ \+5$/.test(arma.name))throw 'nome sem +5: '+arma.name;
   refine(elmo,falha);if(elmo.ref!==1||P.mats.golem)throw 'elmo devia usar Núcleo de Pedra';
   refine(arma);if(arma.ref!==5)throw 'refinou sem minério';info(arma.name+': ataque '+atk0+' → '+arma.stats.atk);});
  t('ferreiro: do +6 em diante pode falhar e quebrar; limite +10',()=>{const a=genItem(10,0,'arma');a.ref=5;refStats(a);P.equip.arma=a;P.gold=10**7;P.mats={zumbi:20};
   const seq=v=>{let i=0;return()=>v[i++];};
   refine(a,seq([.99,.9]));if(a.ref!==5||P.equip.arma!==a)throw 'falhou mas devia resistir';
   refine(a,seq([.99,.1]));if(P.equip.arma)throw 'devia ter quebrado e saído do corpo';
   const b=genItem(10,0,'arma');P.inv.push(b);for(let i=0;i<12;i++)refine(b,()=>0);if(b.ref!==10)throw 'limite: +'+b.ref;recalc();});
  t('guilda de Pinheiral: casa, salão e missões da região',()=>{switchMapNow('pinheiral',null);if(!objRows.some(r=>r.some(o=>o.spr==='guilda2')))throw 'sem a casa da Guilda';switchMapNow('guildaPinheiral','pinheiral');cura();
   P.x=BOARD.x;P.y=BOARD.y+6;interact(nearestInteract());const cards=$('boardBody').querySelectorAll('.mcard').length,esp=MISS.filter(q=>q.city==='pinheiral').length;if(!esp||cards!==esp)throw cards+' de '+esp+' missões';
   for(const q of MISS)if(!MAPS[q.map]||!LOOTM[q.mat])throw q.id+': mapa ou material inexistente';info(MAPS.guildaPinheiral.n+': '+esp+' missões');closeAll();});
  t('guilda: aceitar, juntar e entregar uma missão',()=>{P.miss={on:[],cd:{}};P.mats={};const q=MISS[0],r=missRew(q);missAction('aceitar',q.id);if(missState(q)!=='aceita')throw 'não aceitou';
   P.mats[q.mat]=q.n+2;if(missState(q)!=='pronta')throw 'não ficou pronta';const g=P.gold;missAction('entregar',q.id);
   if(P.gold!==g+r.g)throw 'ouro errado';if(P.mats[q.mat]!==2)throw 'não tirou só '+q.n+' materiais';if(missState(q)!=='espera')throw 'não entrou em espera';
   missAction('aceitar',q.id);if(P.miss.on.length)throw 'aceitou em espera';info(q.t+': +'+r.g+'g, +'+r.xp+' XP');});
  t('bar da Guilda: Brígida em toda Guilda, tônico comprado, tomado, salvo e com fim',()=>{
   for(const id of Object.keys(MAPS).filter(k=>MAPS[k].interior&&MAPS[k].board)){if(!MAPS[id].bar)throw id+' sem bar';switchMapNow(id,null);if(BAR.x<0)throw id+': o bar não tem posição';
    const[bx,by]=MAPS[id].bar,j=(by+2)*W+bx;if(solid[j]||!REACH[j])throw id+': não dá para chegar na frente do balcão';
    cura();P.x=(bx+.5)*TILE;P.y=(by+2.5)*TILE;const it=nearestInteract();if(!it||it.kind!=='bar')throw id+': [E] não fala com a Brígida';}
   openTaverna();if($('taverna').classList.contains('hidden'))throw 'a janela do bar não abriu';closeAll();
   const k=MAINAT[P.cls];P.tons={};P.tonAt={};recalc();P.gold=1000;const w0=weightNow();buyTonic(k);
   if(P.tons[k]!==1||P.gold!==1000-TON_V)throw 'a compra não funcionou';if(weightNow()-w0!==WPOT)throw 'o tônico não pesa';
   bagTab='uso';if(!bagEntries().some(e=>e.key==='ton:'+k))throw 'o tônico não aparece na aba Consumíveis';bagTab='equip';
   const a0=P.st.atk;drinkTonic(k);const a1=P.st.atk;if(P.tons[k]||!(P.tonAt[k]>0))throw 'tomar não ativou o efeito';if(a1<=a0)throw 'o ataque não subiu com o tônico';
   saveReal();const s=loadSave();if(s.v!==7||!s.tonAt||!(s.tonAt[k]>0))throw 'o efeito não foi salvo';
   tonicTick(TON_T+1);if(P.tonAt[k])throw 'o efeito não acabou';if(P.st.atk!==a0)throw 'o ataque não voltou ao normal';
   info(`${TONN[k]}: ataque ${a0} → ${a1} por ${TON_T/60} min`);});
  t('salão da Guilda: Freya, Darian e Lexus conversam em toda Guilda',()=>{
   for(const id of Object.keys(MAPS).filter(k=>MAPS[k].interior&&MAPS[k].board)){switchMapNow(id,null);if(TALK.length!==SALAO.length)throw id+': '+TALK.length+' pessoas no salão';
    for(const q of TALK){let pe=null; // o chão livre mais perto de onde se conversa (o Darian fica atrás de uma mesa)
     for(let ty=0;ty<H;ty++)for(let tx=0;tx<W;tx++){const j=ty*W+tx,x=(tx+.5)*TILE,y=(ty+.5)*TILE;if(!solid[j]&&REACH[j]&&hyp(x-q.x,y-q.y)<26&&(!pe||hyp(x-q.x,y-q.y)<hyp(pe.x-q.x,pe.y-q.y)))pe={x,y};}
     if(!pe)throw id+': não dá para chegar perto de '+q.p.n;cura();P.x=pe.x;P.y=pe.y;const it=nearestInteract();if(!it||it.kind!=='talk'||it.o!==q)throw id+': [E] não conversa com '+q.p.n+' (pegou '+(it&&it.kind)+')';
     interact(it);const l1=q.line;if(!q.p.f.includes(l1)||!(q.until>time))throw q.p.n+' não falou';interact(it);if(q.line===l1)throw q.p.n+' repetiu a mesma fala';}
    render(.05,0);}
   info(SALAO.map(p=>p.n+' ('+p.f.length+' falas)').join(', '));});
  t('pedidos dos moradores: cada um alcançável, com "!" e janela',()=>{for(const q of PEDS){if(!MAPS[q.map].talk.some(t=>t[2]===q.id))throw q.id+' fora do mapa';
    for(const[m,n]of q.itens){if(!LOOTM[m]||!SPR['mat_'+m])throw q.id+': item '+m+' sem desenho';if(!COLD[m]&&!MDEF[m])throw q.id+': '+m+' não nasce no chão nem cai de monstro';
     if(COLD[m])for(const k in COLD[m].maps)if(!MAPS[k])throw m+': mapa '+k+' não existe';}}
   P.ped={};for(const cid of new Set(PEDS.map(q=>q.map))){switchMapNow(cid,null);for(const q of TALK.filter(t=>t.p.ped)){if(!SPR[q.p.id])throw q.p.n+' sem desenho';const[x,y]=q.p.at,j=(y+1)*W+x;if(solid[j]||!REACH[j]||ground[y*W+x]===G.PATH)throw q.p.n+': lugar ruim (na estrada ou sem passagem na frente)';
    cura();P.x=(x+.5)*TILE;P.y=(y+1.5)*TILE;const it=nearestInteract();if(!it||it.kind!=='talk'||it.o!==q)throw '[E] não fala com '+q.p.n;interact(it);if($('pedido').classList.contains('hidden'))throw 'a janela de '+q.p.n+' não abriu';closeAll();}}
   for(const c of Object.keys(MAPS).filter(k=>MAPS[k].town))if(PEDS.filter(q=>q.map===c).length<3)throw c+' com menos de 3 pedidos';
   render(.05,0);info(PEDS.map(q=>q.n+' ('+q.t+')').join(', '));});
  t('cópia do herói: exportar, importar, código pela metade e versão nova',()=>{
   saveReal();const s0=loadSave(),c=saveCode(s0);if(!c.startsWith('EV1.'))throw 'código sem o prefixo';
   const r=readCode(c);if(r.erro||JSON.stringify(r.s)!==JSON.stringify(s0))throw 'o código não volta igual: '+r.erro;
   if(readCode('  '+c.slice(0,40)+'\n'+c.slice(40)+' ').erro)throw 'quebra de linha no meio estragou o código';
   if(!readCode(c.slice(0,c.length-30)).erro)throw 'código pela metade foi aceito';
   const b=c.split('.');if(!readCode(b[0]+'.'+b[1].replace(/A/,'B')+'.'+b[2]).erro)throw 'código alterado foi aceito';
   if(readCode(JSON.stringify(s0)).erro)throw 'o save em texto puro não foi aceito';
   if(!readCode(saveCode(Object.assign({},s0,{v:SAVEV+1}))).erro)throw 'save de versão mais nova foi aceito';
   if(!readCode('olá').erro||!readCode(saveCode({a:1})).erro)throw 'texto qualquer foi aceito';
   const s1=Object.assign({},s0,{name:'Ção Ünico',gold:4321});openCopia();if($('copia').classList.contains('hidden')||$('cpCode').value!==c)throw 'a janela não mostrou o código';
   cpTry(saveCode(s1));if(!$('cpSim'))throw 'não perguntou antes de trocar';$('cpSim').onclick();
   if(P.name!=='Ção Ünico'||P.gold!==4321||loadSave().name!=='Ção Ünico'||!$('copia').classList.contains('hidden'))throw 'o herói importado não entrou';
   cpTry('EV1.xyz');if(!$('cpMsg').querySelector('.neg'))throw 'erro não aparece';closeAll();
   localStorage.setItem(SAVEKEY,JSON.stringify(s0));enter(loadSave());info(`código de ${c.length} letras`);});
  t('consumíveis: um próprio para cada monstro, desenho, cai de monstro e de baú, efeitos e save',()=>{
   const tipos=Object.keys(MDEF).filter(k=>!MDEF[k].boss&&!MDEF[k].clone),nomes=new Set();
   for(const k of tipos){const C=CONS[k];if(!C)throw MDEF[k].n+' sem consumível';if(LOOTM[k]&&LOOTM[k].n===C.n)throw C.n+' tem o nome do material';}
   for(const id in CONS){const C=CONS[id];if(nomes.has(C.n))throw 'nome repetido: '+C.n;nomes.add(C.n);if(!SPR['con_'+id])throw C.n+' sem desenho';if(C.s.some(r=>r.length>14))throw C.n+' passa de 14 colunas';if(!consDesc(C.e).length)throw C.n+' sem texto';}
   if(CONCH[1]!==.1||CONCH[2]!==.15||CONCH[3]!==.2||CONCH[4]!==.25)throw 'chance dos baús errada';
   switchMapNow('floresta','valdor');cura();P.cons={};P.consAt={};recalc();
   // cai do monstro
   const m=mons.find(x=>CONS[x.type]&&!x.owner&&!x.boss&&!x.d.clone);let n0=loots.length;for(let k=0;k<600&&!loots.slice(n0).some(l=>l.kind==='con');k++)dropCons(m); // a carta (50) também pode cair antesif(!loots.slice(n0).some(l=>l.kind==='con'&&l.con===m.type))throw 'monstro não deixou o consumível ('+[m&&m.type,m&&m.owner,luckMul(),mons.length].join(' ')+')';
   // cai do baú
   n0=loots.length;for(let k=0;k<600&&loots.length===n0;k++)chestCons({x:P.x,y:P.y,tier:1});if(!loots.slice(n0).some(l=>l.kind==='con'))throw 'baú não deixou consumível';
   // pegar do chão, aparece na bolsa e pesa
   const w0=weightNow();loots.length=0;dropLoot(P.x,P.y,{kind:'con',con:'esquilo'});for(const l of loots)l.z=0,l.vz=0;for(let k=0;k<20&&!P.cons.esquilo;k++)update(.05);
   if(P.cons.esquilo!==1)throw 'não pegou do chão';if(weightNow()-w0!==WCON)throw 'não pesa';bagTab='uso';if(!bagEntries().some(e=>e.key==='con:esquilo'))throw 'não aparece na aba Consumíveis';bagTab='equip';
   // bônus com tempo
   const s0=P.st.spd;useCons('esquilo');if(P.st.spd!==s0+25||!(P.consAt.esquilo>0))throw 'a velocidade não subiu';
   saveReal();const s=loadSave();if(s.v!==7||!(s.consAt.esquilo>0))throw 'o efeito não foi salvo';
   consTick(200);if(P.consAt.esquilo||P.st.spd!==s0)throw 'o efeito não acabou';
   // todos funcionam fora da cidade (menos o pergaminho, que leva para a cidade)
   for(const id in CONS){if(id==='retorno')continue;P.cons[id]=1;cura();P.hp=P.st.hp*.5;P.mp=P.st.mp*.5;if(!useCons(id))throw CONS[id].n+' não funcionou';}
   P.consAt={};P.shield=null;P.stealth=null;recalc();
   // o olho não funciona na cidade
   switchMapNow('valdor',null);P.cons.slime=1;if(useCons('slime')||P.cons.slime!==1)throw 'o Olho de Geleia funcionou na cidade';
   consTick(.1);if(P.lastTown!=='valdor')throw 'não guardou a última cidade';
   const sv=loadSave();delete sv.cons;delete sv.consAt;enter(sv);if(!P.cons||!P.consAt)throw 'save antigo sem consumíveis não abre';
   info(`${Object.keys(CONS).length} consumíveis`);});
  t('pedidos de quem presta serviço em Valdor: cartão na janela, colher, entregar e o serviço melhorado',()=>{P.ped={};P.lvl=25;recalc();cura();P.gold=99999;
   const bt=n=>[...document.querySelectorAll(`[data-sv="${n}"]`)].find(e=>e.offsetParent),q=svQ('brigida'),[m,n]=q.itens[0];delete P.mats[m];
   switchMapNow('guilda',null);openTaverna();if(!bt('aceitar'))throw 'o bar não mostrou o pedido da Brígida';if(document.querySelector('[data-hid]'))throw 'hidromel antes do pedido';
   bt('aceitar').onclick();if(svS(q)!=='aceita')throw 'não aceitou';closeAll();
   switchMapNow('floresta',null);if(COL.filter(c=>c.mat===m).length!==COLD[m].maps.floresta)throw 'favos no chão: '+COL.length;
   for(let k=0;k<n;k++){const c=COL.find(c=>c.mat===m);P.x=c.x;P.y=c.y;const it=nearestInteract();if(!it||it.kind!=='col')throw '[E] não pega o favo';interact(it);}
   if(P.mats[m]!==n||COL.some(c=>c.mat===m))throw 'juntou '+P.mats[m];if(!diaAbertas().some(e=>e.t===q.t&&e.ok))throw 'o diário não mostra o pedido pronto';
   switchMapNow('guilda',null);const g=P.gold,lv=P.lvl;openTaverna();bt('entregar').onclick();if(svS(q)!=='feito'||P.mats[m]||P.gold!==g+q.g)throw 'não entregou direito';
   if(bt('aceitar')||bt('entregar'))throw 'o cartão não sumiu';const hb=document.querySelector('[data-hid]');if(!hb)throw 'o bar não vende o hidromel';
   hb.onclick();if(P.cons.hidromel!==1)throw 'não comprou o hidromel';const f0=attrEff().forca;if(!useCons('hidromel')||attrEff().forca!==f0+3||attrEff().sorte!==P.attr.sorte+3)throw 'hidromel sem +3';
   delete P.consAt.hidromel;recalc();if(!diaFeitas().some(e=>e.t===q.t))throw 'o diário não mostra o pedido entregue';closeAll();
   switchMapNow('pinheiral',null);P.x=NPC.x;P.y=NPC.y+8;openShop();if($('shopSv').innerHTML)throw 'pedido do Bento fora de Valdor';closeAll();
   const ed=(id)=>{P.ped['sv_'+id]=2;};
   switchMapNow('valdor',null);openShop();if(!bt('aceitar'))throw 'a banca do Bento não mostrou o pedido';if(document.querySelector('[data-ret]'))throw 'pergaminho antes do pedido';
   ed('bento');openShop();const rb=document.querySelector('[data-ret]');if(!rb)throw 'a banca não vende o pergaminho';const r0=P.cons.retorno||0;rb.onclick();if(P.cons.retorno!==r0+1)throw 'não comprou o pergaminho';closeAll();
   switchMapNow('casaElara',null);P.ped.ecoIntro=1;openMentor('elara');if(!bt('aceitar'))throw 'a Elara não mostrou o pedido';
   ed('elara');openMentor('elara');let g1=P.gold;attrReset();if(g1-P.gold!==Math.ceil(ATTR_RESET/2))throw 'reset dos atributos não saiu pela metade: '+(g1-P.gold);
   P.gold=Math.ceil(ATTR_RESET/2)-1;if(attrReset()!==false||P.gold!==Math.ceil(ATTR_RESET/2)-1)throw 'reset sem ouro mexeu no ouro';P.gold=99999;
   MENT_W='selene';g1=P.gold;respec();if(g1-P.gold!==respecCost())throw 'metade do preço valeu fora da Elara';closeAll();
   switchMapNow('ferraria',null);openSmith();if(!bt('aceitar'))throw 'o Gorvan não mostrou o pedido';P.mats.zumbi=9;const it=genItem(10,0,'arma',0,1);it.ref=7;refStats(it);P.inv.push(it);
   let k=0;refine(it,()=>[.99,.1][k++%2]);if(P.inv.includes(it))throw 'sem o pedido, o teste devia quebrar o item';
   ed('gorvan');P.inv.push(it);k=0;refine(it,()=>[.99,.1][k++%2]);if(!P.inv.includes(it))throw 'o item quebrou mesmo com a promessa do Gorvan';
   switchMapNow('ferrariaPinheiral',null);k=0;refine(it,()=>[.99,.1][k++%2]);if(P.inv.includes(it))throw 'a promessa do Gorvan valeu fora de Valdor';
   P.inv=P.inv.filter(x=>x!==it);closeAll();saveReal();const s=loadSave();if(s.ped.sv_brigida!==2)throw 'pedido não foi salvo';delete s.ped;enter(s);if(svS(q)!=='livre')throw 'save antigo sem ped não abre';});
  t('pedidos dos moradores: aceitar, colher no chão, entregar e salvar',()=>{const q=PEDS.find(p=>p.id==='jamila'),[m,n]=q.itens[0],mp=Object.keys(COLD[m].maps)[0];P.ped={};delete P.mats[m];
   switchMapNow(mp,null);if(COL.length)throw 'item brilhando sem pedido aceito';switchMapNow('sahrem',null);openPedido(q);pedAction('aceitar');if(pedState(q)!=='aceita')throw 'não aceitou';
   switchMapNow(mp,null);if(COL.length!==COLD[m].maps[mp])throw COL.length+' itens no chão';for(const c of COL)if(solid[Math.floor(c.y/TILE)*W+Math.floor(c.x/TILE)])throw 'item em lugar bloqueado';
   cura();for(let k=0;k<n;k++){const c=COL[0];P.x=c.x;P.y=c.y;const it=nearestInteract();if(!it||it.kind!=='col')throw '[E] não pega o item';interact(it);}
   if(P.mats[m]!==n)throw 'juntou '+P.mats[m];if(COL.length)throw 'sobrou item no chão depois de juntar tudo';render(.05,0);
   switchMapNow('sahrem',null);if(pedState(q)!=='pronta')throw 'não ficou pronto';const g=P.gold,ph=P.pots.hp;openPedido(q);pedAction('entregar');
   if(pedState(q)!=='feito'||P.mats[m])throw 'não entregou';if(P.gold!==g+q.rew.g||P.pots.hp!==ph+q.rew.pots.hp)throw 'recompensa errada';
   const q2=PEDS.find(p=>p.rew.item),i0=P.inv.length;P.ped[q2.id]=1;for(const[a,b]of q2.itens)P.mats[a]=b;openPedido(q2);pedAction('entregar');if(P.inv.length!==i0+1||P.inv.at(-1).rar!==q2.rew.item[1])throw 'sem o equipamento';
   const tk=TALK.find(t=>t.p===q);interact({kind:'talk',o:tk});if(!$('pedido').classList.contains('hidden')||!q.f.includes(tk.line))throw 'depois de entregue devia só conversar';
   P.mats.florD=2;sellAllMats();if(P.mats.florD!==2)throw 'vendeu item de pedido';
   saveReal();const s=loadSave();if(s.v!==7||s.ped.jamila!==2)throw 'pedido não foi salvo';delete s.ped;enter(s);if(!P.ped||pedState(q)!=='livre')throw 'save antigo sem ped não abre';
   info(q.n+': +'+q.rew.g+'g; '+q2.n+': '+P.inv.at(-1).name);});
  t('diário de missões: abre no J, mostra o que está aberto e o que foi feito',()=>{switchMapNow('sahrem',null);cura();P.miss={on:[],cd:{}};P.ped={};P.mats={};
   const m=MISS.find(x=>x.city==='sahrem'),r=PEDS[1];missAction('aceitar',m.id);P.ped[r.id]=1;
   dispatchEvent(new KeyboardEvent('keydown',{key:'j'}));if($('diario').classList.contains('hidden'))throw 'J não abriu o diário';
   const tx=()=>$('diarioBody').textContent;if(!tx().includes(m.t)||!tx().includes(r.t))throw 'faltou missão ou pedido em andamento';if(!tx().includes(PEDS[0].n))throw 'faltou quem precisa de ajuda';
   diaBadge();const n0=+$('diaBadge').textContent||0;P.mats[m.mat]=m.n;diaBadge();if(+$('diaBadge').textContent!==n0+1)throw 'selo não contou a missão pronta';
   missAction('entregar',m.id);P.ped[r.id]=2;diaTab='feitas';renderDiario();if(!tx().includes(m.t)||!tx().includes(r.t)||!tx().includes('1 vez'))throw 'faltou o que foi concluído';
   diaTab='abertas';P.miss=JSON.parse(JSON.stringify({on:[],cd:{}}));renderDiario();closeAll();info('diário: '+diaAbertas().length+' abertas, '+diaFeitas().length+' concluídas');});
  t('mapa do mundo: abre no M, todo mapa de fora tem um quadro e o herói aparece no lugar certo',()=>{const L=mundoPos(),cel={};
   for(const id in MAPS){const M=MAPS[id];if(M.interior||!(M.town||M.lv))continue;if(id.startsWith('tumba')||id.startsWith('arquivo')||id.startsWith('mina')||id.startsWith('gruta'))continue;if(!L.pos[id])throw id+' fora do mapa do mundo';const k=L.pos[id]+'';if(cel[k])throw id+' no mesmo quadro de '+cel[k];cel[k]=id;}
   switchMapNow('tumba2',null);if(mundoOnde()[0]!=='sahrem')throw 'na tumba, o herói devia aparecer em Sahrem';
   const gi=Object.keys(MAPS).find(k=>MAPS[k].interior&&MAPS[k].city==='pinheiral');if(gi){switchMapNow(gi,null);if(mundoOnde()[0]!=='pinheiral')throw 'num interior de Pinheiral, o herói devia aparecer em Pinheiral';}
   switchMapNow('orla',null);delete MUNDO_TH.orla;dispatchEvent(new KeyboardEvent('keydown',{key:'m'}));if($('mundo').classList.contains('hidden'))throw 'M não abriu o mapa do mundo';
   if(!MUNDO_TH.orla)throw 'não guardou a miniatura do lugar atual';if(!$('mundoInfo').textContent.includes('você está aqui'))throw 'faltou "você está aqui"';
   const pin=$('mundoPin').style;if(!pin.left||!pin.top)throw 'sem a marca do herói';closeAll();info('mapa do mundo: '+L.ids.length+' quadros, '+L.cols+'×'+L.rows);});
  t('música (43): temas montados, notas válidas, tema por mapa e botão de som',()=>{for(const k in TEMAS){const T=TEMAS[k];if(!T.len)throw k+' sem notas';
   for(const s of T.ordem){const S=T.sec[s];let L=null;for(const i in S){if(!MUSV[i])throw k+'/'+s+': instrumento '+i+' sem volume';const f=faixa(S[i]);if(L===null)L=f.length;else if(f.length!==L)throw k+'/'+s+'/'+i+': '+f.length+' passos, esperado '+L;
    for(const x of f)if(x&&!MUSPC[i]&&x[0].split('+').some(n=>!nFreq(n)))throw k+'/'+s+'/'+i+': nota inválida '+x[0];}}}
   if(temaDe('valdor')!=='valdor')throw 'Valdor sem música';for(const id in MAPS)if(MAPS[id].town&&!temaDe(id))throw 'cidade '+id+' sem música';for(const id in MAPS)if(!MAPS[id].interior&&!temaDe(id))throw 'mapa '+id+' sem música';if(temaDe('caverna1')!=='masmorra'||temaDe('floresta')!=='campos')throw 'região errada';const gi=Object.keys(MAPS).find(id=>MAPS[id].interior&&MAPS[id].city==='valdor');if(gi&&temaDe(gi)!=='valdor')throw 'interior de Valdor sem a música da vila';
   if(temaDe('floresta')!==null&&!TEMAS[temaDe('floresta')])throw 'tema da floresta não existe';
   const ant=localStorage.getItem(SOMKEY),on=SOM.on;try{setSom(false);if(JSON.parse(localStorage.getItem(SOMKEY)).on!==false)throw 'não guardou desligado';if($('somBtn').textContent.indexOf('🔇')<0)throw 'botão não mostrou 🔇';setSom(true);if($('somBtn').textContent.indexOf('🔊')<0)throw 'botão não mostrou 🔊';}
   finally{SOM.on=on;if(ant===null)localStorage.removeItem(SOMKEY);else localStorage.setItem(SOMKEY,ant);somBtns();}
   info('música: '+Object.keys(TEMAS).length+' tema(s), Valdor com '+(TEMAS.valdor.len*60/TEMAS.valdor.bpm/TEMAS.valdor.passo).toFixed(0)+' s');});
  t('visual novo (Blender): todo desenho novo substitui um existente e desenha sem erro',()=>{const ant=ARTE.on;
   for(const k in ARTE.spr){const ar=/^arco([HV])_(\w+)_(\d)$/.exec(k);if(ar&&!SPR[k])reg(k,ar[1]==='H'?genArchH(+ar[3],ar[2]):genArchV(+ar[3],ar[2]==='madeira',ar[2])); // arcos dos portões: gerados com o mapa (14)
    if(!SPR[k]&&!k.startsWith('anel_')&&!k.startsWith('ef_'))throw k+' não existe no desenho antigo (SPR)';const a=ARTE.spr[k];if(!ARTE.img[a.g])throw 'folha '+a.g+' não carregou';
    if(!(a.w>0&&a.h>0&&(a.d===1||a.d===8||a.npc&&a.d===5)&&a.f>=1))throw k+' com tamanho ou quadros errados';}
   ARTE.on=true;try{switchMapNow('floresta',null);cura();for(let i=0;i<30;i++){update(1/60);render();}
    const prontas=Object.keys(ARTE.img).every(arteOk);if(prontas){for(const k in ARTE.spr)if(!artDraw(k,100,100,1,1))throw k+' não desenhou';if(!artDraw('wyrm',100,100,-1,1.6,true))throw 'wyrm não piscou';}else info('visual novo: folhas ainda abrindo, desenho não conferido');}
   finally{ARTE.on=ant;}
   for(const cls in CL){if(!ARTE.cam['corpo:'+cls])continue;const st=CSTYLE[cls],falta=[];
    for(let k=0;k<6;k++){if(!ARTE.cam['arma:'+cls+':'+k])falta.push('arma '+k);for(const sl of['elmo','peito','botas']){const key=sl+':'+(k>=4?'L':sl==='botas'?'any':st)+':'+(k>=4?k-4:k);if(!ARTE.cam[key])falta.push(key);}}
    if(falta.length)throw 'herói '+cls+' sem camada: '+falta.join(', ');}
  info('visual novo: '+Object.keys(ARTE.spr).length+' desenhos em '+Object.keys(ARTE.img).length+' folhas');});
  t('animações de combate (44): heróis, monstros e chefes com preparar, golpe, golpe sofrido, caindo e caído; o corpo some aos poucos',()=>{const ant=ARTE.on,falta=[];
   for(const k in MDEF)if(ARTE.spr[k]&&!animOk(k))falta.push(k);for(const c in CL)if(ARTE.cam['corpo:'+c]&&!(ARTE.cam['corpo:'+c].f>=10))falta.push('herói '+c);if(falta.length)throw 'sem os quadros de ação: '+falta.join(', ');
   for(const vis of[true,false]){ARTE.on=vis;ARTE.heroKey='';try{switchMapNow('floresta',null);cura();cam.x=P.x-100;cam.y=P.y-80;
    const m=makeMon('orc',P.x+12,P.y,5);mons.push(m);m.state='chase';m.atkT=.1;if(acaoMon(m)!=='a1')throw 'orc não prepara o golpe';m.lunge=.14;if(acaoMon(m)!=='s')throw 'orc não abre o golpe no rastro';m.lunge=.05;if(acaoMon(m)!=='a2')throw 'orc não golpeia';m.lunge=0;m.atkT=5;m.hitT=.1;if(acaoMon(m)!=='h')throw 'orc não recua';
    P.target=m;P.swingT=.18;if(acaoHeroi()!==(P.cls==='arqueira'?'a2':'s'))throw 'herói não abre o golpe no rastro';P.swingT=.05;if(acaoHeroi()!=='a2')throw 'herói não golpeia';P.swingT=-1;P.auto=true;P.moving=false;P.atkT=.1;if(acaoHeroi()!=='a1')throw 'herói não prepara';P.auto=false;P.atkT=0;P.hitT=.1;if(acaoHeroi()!=='h')throw 'herói não recua';P.hitT=0;
    for(let i=0;i<5;i++){update(1/60);render(1/60,1);}const n=CORPOS.length;killMonster(m);if(CORPOS.length!==n+1)throw 'sem corpo';for(let i=0;i<20;i++){update(1/60);render(1/60,1);}
    if(vis&&animOk('orc')&&!artDraw('orc',100,100,1,1))throw 'orc caído não desenhou';
    for(let i=0;i<120;i++){update(1/60);render(1/60,1);}if(CORPOS.some(c=>c.type==='orc'&&c.x===m.x&&c.y===m.y))throw 'o corpo não sumiu';
    switchMapNow('floresta',null);if(CORPOS.length)throw 'corpos não somem ao trocar de mapa';}finally{ART_A=null;}}
   ARTE.on=ant;ARTE.heroKey='';});
  t('gente viva (45): toda pessoa com 5 direções × 6 quadros, vira para o herói, respira, conversa e faz o ofício sem sair do lugar',()=>{
   const g=Object.keys(ARTE.spr).filter(k=>ARTE.spr[k].g==='gente'),ruim=g.filter(k=>{const a=ARTE.spr[k];return !(a.npc&&a.d===5&&a.f===6&&a.c===30);});
   if(g.length<50)throw 'só '+g.length+' pessoas na folha';if(ruim.length)throw 'sem os quadros novos: '+ruim.join(', ');
   const x=P.x,y=P.y,nx=x+300,ny=y+300;if(npcQuadro('freya',nx,ny)>=6)throw 'longe do herói, não ficou de frente';
   const dir=(px,py)=>{P.x=px;P.y=py;return Math.floor(npcQuadro('freya',nx,ny)/6);};
   try{if(dir(nx+40,ny-8)!==2)throw 'não vira para o leste';if(dir(nx-40,ny-8)!==3)throw 'não vira para o oeste';if(dir(nx,ny+40)!==0)throw 'não fica de frente com o herói embaixo';
    if(dir(nx+30,ny+22)!==1)throw 'não vira para o sudeste';
    TALK.push({x:nx,y:ny,p:{id:'freya'},until:time+5});const q=npcQuadro('freya',nx,ny)%6;TALK.pop();if(q!==2&&q!==3)throw 'não gesticula ao conversar ('+q+')';
    const s=NPCV['freya|'+nx+'|'+ny];s.of=time-1;const o=npcQuadro('freya',nx,ny)%6;if(o!==4&&o!==5)throw 'não faz o ofício ('+o+')';
    switchMapNow(CUR,null);if(Object.keys(NPCV).length)throw 'o estado não zera ao trocar de mapa';}finally{P.x=x;P.y=y;}});
  t('habilidades no Blender (46, 28/12/2026): raio, meteoro, escudo, cura, maldição, adagas, flechas, estandarte, armadilha, raízes, nascentes e urso',()=>{
   const q={ef_anel:6,ef_raio:4,ef_meteoro:4,ef_escudo:4,ef_cura:6,ef_maldicao:4,ef_adaga:16,ef_estandarte:4,ef_armadilha:1,ef_raizes:4,pool0:1,pool1:1};
   for(const n in q){const a=ARTE.spr[n];if(!a||a.f!==q[n])throw n+' sem os '+q[n]+' quadros';}if(!ARTE.spr.urso||ARTE.spr.urso.d!==8)throw 'a Forma de Urso não tem desenho novo';
   const ant=ARTE.on,im=ARTE.img.efeitos;if(!arteOk('efeitos'))ARTE.img.efeitos=cnv(896,1024);const m={x:60,y:60,r:6,rootT:1,curse:{t:3,c:'#ff9a4a'},dead:false},m0=mons.slice();
   try{ARTE.on=true;if(!efFx({k:'bolt',pts:[[0,0],[40,10],[80,0]],t:0,color:'#aee6ff'},.2))throw 'raio';if(!efMeteoro(50,50,'#ff5020'))throw 'meteoro';
    if(!efEscudo(50,50,'#ffe07a',1))throw 'escudo';if(!efEstandarte({x:50,y:50},1))throw 'estandarte';if(!efArmadilha({x:50,y:50,arm:0}))throw 'armadilha';if(!efRaizes(m))throw 'raízes';
    for(const k of['cura','adaga','flechaQ'])if(!efFx({k,x:50,y:50,vx:100,vy:0,t:.1,color:'#7dff7a'},.3))throw k;
    mons.length=0;mons.push(m);efChao(1);if(!EFC['ef_maldicao|#ff9a4a'])throw 'a maldição não ficou na cor da habilidade';
    ARTE.on=false;if(efMeteoro(1,1,'#fff')||efEscudo(1,1,'#fff',1)||efArmadilha({x:1,y:1,arm:0})||efRaizes(m))throw 'no clássico devia usar o desenho antigo';}
   finally{ARTE.on=ant;ARTE.img.efeitos=im;mons.length=0;mons.push(...m0);for(const k in EFC)delete EFC[k];ctx.globalAlpha=1;}});
  t('efeitos (46): orbe, explosão, corte e flecha do Blender no visual novo; no clássico, o desenho antigo',()=>{
   const q={ef_orbe:4,ef_boom:7,ef_corte:5,ef_flecha:16};for(const n in q){const a=ARTE.spr[n];if(!a||a.f!==q[n])throw n+' sem os '+q[n]+' quadros';}
   const ant=ARTE.on,im=ARTE.img.efeitos,a=ARTE.spr.ef_boom;if(!arteOk('efeitos')){const c=cnv(896,1024);ARTE.img.efeitos=c;} // a imagem pode não ter carregado ainda
   try{ARTE.on=true;if(!efProj({x:50,y:50,vx:100,vy:-100,arrow:1},'#fff',2))throw 'flecha não desenhada';if(!efProj({x:50,y:50,vx:1,vy:0},'#c060ff',3))throw 'orbe não desenhado';
    if(!efFx({k:'boom',x:50,y:50,r:20,color:'#ff6a20'},.3)||!efFx({k:'slash',x:50,y:50,face:-1,color:'#ffe0b0'},.5))throw 'explosão ou corte não desenhados';
    if(!efFx({k:'ring',x:0,y:0,r0:4,r1:30,color:'#9fe8ff'},.1))throw 'o anel de choque não foi desenhado';if(!EFC['ef_orbe|#c060ff'])throw 'a cor da habilidade não pintou o orbe';
    ARTE.on=false;if(efProj({x:1,y:1,vx:1,vy:0},'#fff',2)||efFx({k:'boom',x:1,y:1,r:9,color:'#fff'},.2))throw 'no clássico devia usar o desenho antigo';}
   finally{ARTE.on=ant;ARTE.img.efeitos=im;for(const k in EFC)delete EFC[k];ctx.globalAlpha=1;}});
  t('luz (47): cor, nuvens e clima de cada região no visual novo; nada no clássico',()=>{
   for(const z of[0,1,2,3,4,5,6,11,13,14])if(!LUZ[z]||!LUZ[z].c||!LUZ[z].a)throw 'tema '+z+' sem luz ou clima';
   const ant=ARTE.on,lv=QUAL.leve,el=$('luz');try{ARTE.on=true;luzKey='';QUAL.leve=false;luzTela(x=>x,y=>y,10);luzTela(x=>x,y=>y,10.03);
    if(!el||el.style.background.indexOf('gradient')<0)throw 'a camada de cor não foi pintada';const L=luzDe();if(L.a&&!AMB.length)throw 'sem partículas do clima';
    const n=AMB.length;QUAL.leve=true;luzTela(x=>x,y=>y,10.06);if(L.a&&AMB.length>=n&&n>1)throw 'o modo leve não reduziu o clima';
    ARTE.on=false;luzKey='';luzTela(x=>x,y=>y,10.1);if(el.style.background!=='none')throw 'no clássico a cor devia sumir';}
   finally{ARTE.on=ant;QUAL.leve=lv;luzKey='';ctx.globalAlpha=1;}});
  t('noite (47): ciclo de 60 minutos (amanhecer, dia, entardecer, noite); lampiões e herói acendem só fora de casa',()=>{const h0=DIA_H,ant=ARTE.on,m0=CUR;
   try{const fs=[2,20,35,52].map(m=>(DIA_H=m,diaFase().f)).join();if(fs!=='Amanhecer,Dia,Entardecer,Noite')throw 'fases: '+fs;DIA_H=22;if(diaFase().n>.01||diaFase().g>.01)throw 'o dia não está claro';DIA_H=37;if(diaFase().g<.5)throw 'sem o dourado do entardecer';DIA_H=52;if(diaFase().n<.99)throw 'a noite está clara';DIA_H=8;if(diaFase().n>.01)throw 'o amanhecer não clareia';
    ARTE.on=true;switchMapNow('valdor',null);noiteTela(x=>x,y=>y,1);const L=noiteLuzes();if(!L.some(l=>!l.j))throw 'os lampiões de Valdor não acendem';if(!L.some(l=>l.j))throw 'as janelas das casas não acendem';
    DIA_H=52;P.zone=MAPS.valdor.theme;if(luzDe().a!=='vagalume')throw 'de noite a cidade devia ter vaga-lumes';}finally{DIA_H=h0;ARTE.on=ant;luzKey='';ctx.globalAlpha=1;if(CUR!==m0)switchMapNow(m0,null);}});
  t('venda: item refinado vale mais e não sai na venda em lote',()=>{const it=genItem(10,0,'arma');it.rar=0;const v0=sellVal(it);it.ref=7;refStats(it);if(!(sellVal(it)>v0*10))throw 'o +7 vale só '+sellVal(it)+' (sem refino '+v0+')';
   const inv=P.inv,g=P.gold;P.inv=[it];try{document.querySelector('[data-sell="1"]').click();if(P.inv.length!==1)throw 'o refinado foi vendido no lote';}finally{P.inv=inv;P.gold=g;}});
  t('mudança de endereço (48): o link leva o herói e o endereço novo pergunta antes de trocar',()=>{saveReal();const l=mudaLink(),c=(l.split('#heroi=')[1]||'');
   if(l.indexOf(MUDA_URL)!==0)throw 'link errado: '+l.slice(0,60);if(!readCode(c).s)throw 'o código no link não abre';
   if(mudaChega('#outra'))throw 'leu um link sem herói';if(!mudaChega('#heroi='+c))throw 'não leu o herói do link';try{if(!cpNovo||cpNovo.name!==readCode(c).s.name)throw 'a janela não ficou com o herói';if(!$('cpSim'))throw 'não perguntou antes de trocar';}finally{cpNovo=null;$('copia').classList.add('hidden');}});
  t('relevo à noite (47): o lado virado para a chama fica mais claro que o outro',()=>{const g='_tRel',c=cnv(2,1),n=cnv(2,1),cx=c.getContext('2d'),nx=n.getContext('2d');
   cx.fillStyle='#808080';cx.fillRect(0,0,2,1);nx.fillStyle='rgb(0,128,128)';nx.fillRect(0,0,1,1);nx.fillStyle='rgb(255,128,128)';nx.fillRect(1,0,1,1); // esquerda virada para a esquerda, direita para a direita
   ARTE.img[g]=c;ARTE.nimg[g]=n;const a={g,w:2,h:1,c:1,x:0,y:0};try{const im=relevoAceso(a,0,0,0,'255,255,255');if(!im)throw 'não acendeu';const d=im.getContext('2d').getImageData(0,0,2,1).data;
    if(!(d[4]>d[0]+40))throw 'a luz vinda da direita não clareou o lado direito ('+d[0]+' / '+d[4]+')';}finally{delete ARTE.img[g];delete ARTE.nimg[g];REL.cache.clear();REL.dados.clear();}
   if(!ARTE.relevoFolha||typeof relevoTela!=='function')throw 'sem o relevo';});
  t('montaria (49): rédeas no mercador, mais rápido a cavalo, desce ao lutar e ao entrar em casa',()=>{const m0=CUR,g0=P.gold,l0=P.lvl,c0=P.combatT;
   try{delete P.ped.montaria;MONT.on=false;switchMapNow('floresta',null);if(montMul()!==1)throw 'sem cavalo já está mais rápido';
    P.lvl=Math.max(P.lvl,MONT_LV);P.gold=MONT_V+5;openShop();const b=document.querySelector('[data-mont]');if(!b||b.disabled)throw 'as rédeas não estão à venda';b.click();
    if(!montTem()||P.gold!==5)throw 'a compra não deu o cavalo';shopEl.classList.add('hidden');
    P.combatT=time-10;montToggle();if(!montOn()||montMul()<=1)throw 'não montou';
    const mon=mons.find(x=>!x.dead)||makeMon('slime',P.x+20,P.y,1);render(.016,1);
    ARTE.on=!ARTE.on;render(.016,1.1);ARTE.on=!ARTE.on;
    P.hp=P.st.hp;hurtPlayer(1,mon);if(montOn())throw 'o golpe não derrubou do cavalo';
    P.combatT=time-10;montToggle();if(!montOn())throw 'não montou de novo';P.combatT=time;montDesce();montToggle();if(montOn())throw 'montou em combate';
    P.combatT=time-10;montToggle();const gi=Object.keys(MAPS).find(k=>MAPS[k].interior);switchMapNow(gi,null);if(montOn())throw 'entrou em casa a cavalo';
    if(!SPR.cavalo||!ARTE.spr.cavalo)throw 'sem o desenho do cavalo';}
   finally{MONT.on=false;P.gold=g0;P.lvl=l0;P.combatT=c0;delete P.ped.montaria;if(CUR!==m0)switchMapNow(m0,null);}});
  t('cartas (50): todo monstro tem carta com bônus; cai, encaixa no espaço do item, soma no herói e fica no save',()=>{const eq0=P.equip.arma,c0=P.cartas,inv0=P.inv.slice();
   try{for(const t in MDEF){const e=cartaEf(t);if(!CART_EF[e.k]||!(e.v>0))throw 'carta sem bônus: '+t;if(!cartaCv(t))throw 'carta sem desenho: '+t;}
    if(cartaLv('slime')>cartaLv('wyrm'))throw 'nível das cartas';
    P.cartas={};pegaCarta({carta:'lobo'});if(P.cartas.lobo!==1)throw 'não pegou a carta';
    const it=genItem(10,0,'arma');it.rar=3;delete it.cards;P.equip.arma=it;recalc();const e=cartaEf('lobo'),k=e.k,a0=P.st[k]||0;
    if(itSlots(it)!==2)throw 'épico devia ter 2 espaços';const r=cartaDetail('lobo');if(!r||r[1].indexOf('enc0')<0)throw 'sem botão de encaixar';
    cartaAction('enc0','lobo');if(!it.cards||it.cards[0]!=='lobo'||P.cartas.lobo)throw 'não encaixou';recalc();if(!((P.st[k]||0)>a0))throw 'o bônus não entrou ('+k+')';
    if(cartaSlotsHTML(it).indexOf('vazio')<0)throw 'o detalhe não mostra o espaço vazio';
    const m=makeMon('slime',P.x,P.y,1);const n0=loots.length,l0=P.st.luck;P.st.luck=1e6;try{dropCarta(m);}finally{P.st.luck=l0;}if(!loots.slice(n0).some(l=>l.kind==='carta'))throw 'não caiu a carta';loots.length=n0;
    P.cartas={orc:2};saveReal();const s=loadSave();if(!s.cartas||s.cartas.orc!==2)throw 'cartas fora do save';if(!s.equip.arma.cards)throw 'carta encaixada fora do save';}
   finally{P.equip.arma=eq0;P.cartas=c0;P.inv=inv0;recalc();}});
  t('retratos (51): toda pessoa que conversa tem retrato; aparece no balão e nas janelas de quem atende',()=>{const ids=new Set([...SALAO,...GENTE].map(p=>p.id));
   for(const c in CIDP){const C=CIDP[c];for(const k of['merc','smith','bar'])if(C[k])ids.add(C[k][1]);}for(const k in MENT_SPR)ids.add(MENT_SPR[k]);
   const sem=[...ids].filter(id=>!RET_D['ret_'+id]);if(sem.length)throw 'sem retrato novo: '+sem.join(', ');
   const semV=[...ids].filter(id=>!SPR[id]);if(semV.length)throw 'sem desenho antigo: '+semV.join(', ');
   const m0=CUR;try{switchMapNow('valdor',null);P.x=NPC.x;P.y=NPC.y+8;openShop();const im=$('shop').querySelector('h2 img.retrato');if(!im||!im.src)throw 'o mercador não tem retrato na janela';closeAll();
    openMentor('elara');if(!$('mentor').querySelector('h2 img.retrato'))throw 'a Elara não tem retrato';closeAll();
    const q={p:GENTE[0],x:P.x,y:P.y,line:'Olá!',until:time+5};TALK.push(q);drawTalk(x=>x,y=>y,()=>{});TALK.splice(TALK.indexOf(q),1);}
   finally{closeAll();if(CUR!==m0)switchMapNow(m0,null);}});
  t('cenário vivo (52): árvores balançam, a água brilha e as chaminés de Valdor soltam fumaça',()=>{const m0=CUR;
   try{if(vivoVento(100,100,1)===vivoVento(100,100,2.3))throw 'o vento não muda com o tempo';
    switchMapNow('valdor',null);const cs=vivoCasas();if(!cs.length)throw 'Valdor sem casas com chaminé';if(!vivoChamine(cs[0]))throw 'não achou a chaminé de '+cs[0].spr;
    VIVO.fumo.length=0;for(let i=0;i<120;i++)vivoFumo(1/30,()=>true);if(!VIVO.fumo.length)throw 'as chaminés não soltaram fumaça';
    const tr={spr:'tree1_0',px:P.x,py:P.y};vivoArvore(tr);vivoAgua(0,0,MW,MH);if(VIVO.fumo.length>140)throw 'fumaça demais';}
   finally{ctx.globalAlpha=1;if(CUR!==m0)switchMapNow(m0,null);}});
  t('visual por especialização (53): cada caminho pinta a armadura; promovido inteiro, aprendiz em parte; arma não muda',()=>{const s0=P.spec,p0=P.promo;
   try{for(const k in SPECS)if(!ESPV[k])throw 'caminho sem cores: '+k;
    const it=P.equip.peito||{cls:P.cls,ilvl:12,rar:2,slot:'peito'},base=armPal(it,armArt(it));P.spec=null;P.promo=0;
    if(espPal(base,'peito')!==base)throw 'sem caminho a paleta mudou';
    const sp=Object.keys(SPECS).find(k=>SPECS[k].cls===P.cls);P.spec=sp;P.promo=1;const ap=espPal(base,'peito');if(ap.a===base.a||ap.a===ESPV[sp].a)throw 'aprendiz não puxou em parte';
    P.promo=2;const pr=espPal(base,'peito');if(pr.a!==ESPV[sp].a||pr.o!==base.o)throw 'promovido sem as cores do caminho ou perdeu a gema';
    if(espPal(base,'arma')!==base)throw 'a arma mudou';const k1=lookKey;heroSpr();if(lookKey===k1&&!lookKey.endsWith(sp+'2'))throw 'boneco não refeito';
   }finally{P.spec=s0;P.promo=p0;heroSpr();}});
  t('gênero do herói (54): Ele/Ela na tela inicial, nomes da classe e dos caminhos, boneco e save',()=>{const c0=P.cls,s0=P.sexo;
   try{for(const c in CL)if(!GEN_CL[c])throw 'classe sem os dois nomes: '+c;for(const k in SPECS)if(!GEN_SP[k])throw 'caminho sem os dois nomes: '+k;
    if(sexo0('arqueira')!=='f'||sexo0('mago')!=='m')throw 'padrão de save antigo mudou';
    P.sexo='f';P.cls='guerreiro';generoAplica();if(CL.guerreiro.nome!=='Guerreira'||SPECS.paladino.n!=='Paladina'||SPECS.paladino.ap!=='Aprendiz de Paladina')throw 'nomes femininos errados';
    if(CL.mago.nome!=='Mago')throw 'outra classe mudou de nome';
    const gm=JSON.stringify(composeGrid('guerreiro',{},'m')),gf=JSON.stringify(composeGrid('guerreiro',{},'f'));if(gm===gf)throw 'o boneco clássico não muda com o gênero';
    if(ARTE.on){for(const k of['corpo:guerreiro:f','corpo:mago:f','corpo:arqueira:m','cabelo:guerreiro:f','cabelo:mago:f','cabelo:arqueira:m'])if(!ARTE.cam[k])throw 'falta o desenho novo '+k;
     if(heroCorpo()!=='corpo:guerreiro:f'||heroCabelo()!=='cabelo:guerreiro:f')throw 'corpo do visual novo não segue o gênero';}
    const so=save;let txt=null;const sk=localStorage.getItem(SAVEKEY);saveReal();txt=localStorage.getItem(SAVEKEY);if(sk!==null)localStorage.setItem(SAVEKEY,sk);
    if(JSON.parse(txt).sexo!=='f')throw 'o save não guarda o gênero';
    if(!document.querySelector('.sexos')||document.querySelectorAll('.sexos button').length!==2)throw 'faltam os botões Ele/Ela na tela inicial';
   }finally{P.cls=c0;P.sexo=s0;generoAplica();lookKey='';heroSpr();}
   if(CL.guerreiro.nome!=='Guerreiro'&&P.cls!=='guerreiro')throw 'nome não voltou';});
  t('golpe com peso (55): hit-stop, empurrão, tremor por trauma, número com pop e opção nas Configurações',()=>{const p0=impPref;
   try{setImpacto('normal');IMP.para=true;IMP.stop=IMP.folga=IMP.tr=0;mons.length=0;let bx=P.x,by=P.y;for(let k=0;k<3000;k++){const x=ri(3,W-4)*TILE+8,y=ri(3,H-4)*TILE+8;if(![0,10,20,30,40].some(d=>blocked(x+d,y,5))){bx=x;by=y;break;}}P.x=bx;P.y=by;const m=makeMon('slime',P.x+20,P.y,P.lvl);m.hp=m.mhp=1e6;m.rootT=99;m.spd=0;m.state='idle';mons.push(m);const x0=m.x,n0=parts.length;
    dealMonster(m,50,true,{src:'basic'});if(!(IMP.stop>0))throw 'sem hit-stop';if(!(IMP.tr>0))throw 'sem trauma';if(parts.length<=n0)throw 'sem faíscas';
    const tx=texts[texts.length-1];if(tx.pop!==0)throw 'número sem pop';
    const s=IMP.stop;dealMonster(m,50,false,{src:'skill'});if(IMP.stop>s)throw 'hit-stop somou';
    for(let i=0;i<8;i++)update(.03);if(!(m.x>x0))throw 'monstro não foi empurrado';if(m.kb)throw 'empurrão não terminou';if(!(tx.sc>=1))throw 'escala do número';
    shake(6);if(!(shakeA>0)&&!(IMP.tr>0))throw 'shake antigo não vira trauma';for(let i=0;i<40;i++)update(.05);if(IMP.tr>0)throw 'trauma não cai';
    setImpacto('off');shake(9);update(.02);if(shakeA!==0)throw 'Desligado ainda treme';
    if(document.querySelectorAll('#config [data-imp]').length!==3)throw 'faltam os botões nas Configurações';
    const rows=[...document.querySelectorAll('#config .ctlrow')];if(!rows[rows.length-1].querySelector('[data-imp]'))throw 'Tremor da tela não é o último ajuste';
   }finally{setImpacto(p0);IMP.para=false;mons.length=0;IMP.stop=IMP.folga=IMP.tr=0;}});
  t('brilho (56): halo aditivo, coluna de nível e loot que quica',()=>{const a0=ARTE.on;
   try{const g=brC('#ffd86a');if(!g||g.width!==64||brC('#ffd86a')!==g)throw 'halo não fica guardado';if(brA('255,200,90',.5)!=='rgba(255,200,90,0.5)'||!brA('#fff',1).startsWith('rgba(255,255,255'))throw 'cor do brilho errada';
    const l0=P.lvl,x0=P.xp;BR.lv=0;gainXp(xpNeed(P.lvl)-P.xp+1);if(P.lvl<=l0||!(BR.lv>0))throw 'subir de nível não acende a coluna';
    loots.length=0;const it=genItem(10,0,null,0,4);dropLoot(P.x,P.y+30,{kind:'item',item:it});const l=loots[loots.length-1];for(let k=0;k<90;k++)update(.03);if(!l.bq)throw 'o loot não quicou ao cair';
    for(const on of [true,false]){ARTE.on=on;BR.lv=1;fx.push({k:'boom',x:P.x,y:P.y,r:30,t:0,max:.35,color:'#ff8040'});render(.016,5);}
    if(ctx.globalCompositeOperation!=='source-over'||ctx.globalAlpha!==1)throw 'o brilho não devolveu o modo de pintura';
   }finally{ARTE.on=a0;BR.lv=0;loots.length=0;fx.length=0;}});
  t('clima (57): cor por região e hora, raios de sol, troca de mapa em círculo e câmera à frente',()=>{const a0=ARTE.on,h0=DIA_H,l0=QUAL.leve,m0=CUR,x0=P.x,y0=P.y;
   try{ARTE.on=true;QUAL.leve=false;switchMapNow('floresta',CUR);loading=false;DIA_H=8;climaK='';const f=climaFiltro();if(!/saturate\(/.test(f)||$('cv').style.filter!==f)throw 'sem filtro de cor no visual novo';
    DIA_H=52;climaK='';if(climaFiltro()===f)throw 'a cor não muda com a hora';DIA_H=8;render(.016,5);if(ctx.globalCompositeOperation!=='source-over')throw 'os raios não devolveram o modo de pintura';
    ARTE.on=false;climaFiltro();if($('cv').style.filter)throw 'o Clássico ficou com o filtro';
    for(const k of Object.keys(LUZ))if(!GRADE[k])throw 'região sem tom: '+k;
    CAMLA.px=null;update(.03);const bx=P.x;for(let i=0;i<15;i++){P.x+=3;update(.03);}if(!(CAMLA.x>2))throw 'a câmera não olha à frente';
    const L=$("loading");irisPos();if(!L.style.getPropertyValue('--ix'))throw 'sem a posição do círculo';
   }finally{ARTE.on=a0;DIA_H=h0;QUAL.leve=l0;climaK='';climaFiltro();if(CUR!==m0){switchMapNow(m0,CUR);loading=false;}P.x=x0;P.y=y0;CAMLA.px=null;CAMLA.x=CAMLA.y=0;}});
  t('interface (58): moldura, ouro contando, raros marcados e cartão do chefe',()=>{const g0=P.gold,inv0=P.inv,m0=CUR,x0=P.x,y0=P.y;
   try{const st=getComputedStyle($('bag'));if(!/url\(/.test(st.borderImageSource))throw 'janela sem moldura';if(!/^data:image\/png/.test(molduraURL(1)))throw 'moldura escura não desenhou';
    OUROV.v=P.gold;ouroHUD();P.gold+=500;ouroHUD();if(!document.body.classList.contains('calmo')&&+$('gold').textContent!==g0)throw 'o ouro pulou sem contar';
    ouroConta(performance.now()+80);OUROV.t=0;for(let i=0;i<200&&OUROV.v!==P.gold;i++)ouroConta(OUROV.t+50);if(+$('gold').textContent!==P.gold)throw 'o ouro não chegou ao valor: '+$('gold').textContent;
    P.inv=[genItem(10,0,'arma',4,4),genItem(10,0,'elmo',3,3),genItem(10,0,'botas',0,0)];bagTab='equip';renderBag();raroMarca($('bag'));
    if(!$('bag').querySelector('.slot.rg4')||!$('bag').querySelector('.slot.rg3'))throw 'Épico ou Lendário sem brilho';if($('invGrid').querySelectorAll('.rg3,.rg4').length!==2)throw 'brilho em item comum';
    switchMapNow('covil',CUR);loading=false;const b=mons.find(m=>m.boss);if(!b)throw 'covil sem chefe';chefeCartao(b);const el=$('chefeCard');
    if(!el||el.classList.contains('hidden')||el.querySelector('b').textContent!==b.name)throw 'sem o cartão do chefe';if(!chefeCv(b.type).getContext('2d').getImageData(0,0,64,64).data.some(v=>v>0))throw 'retrato do chefe vazio';
    if(!cartaCv('slime').getContext('2d').getImageData(4,4,16,18).data.some((v,i)=>i%4===0&&v<120))throw 'carta sem o desenho do monstro';
   }finally{P.gold=g0;OUROV.v=null;P.inv=inv0;renderBag();if(CUR!==m0){switchMapNow(m0,CUR);loading=false;}P.x=x0;P.y=y0;const el=$('chefeCard');if(el)el.classList.add('hidden');}});
  t('bolsa (58): dois toques equipam e tiram, arrastar até o boneco equipa',()=>{const inv0=P.inv,eq0=Object.assign({},P.equip),tab0=bagTab;
   try{toggle(bagEl,true);bagTab='equip';const a=genItem(10,0,'elmo',2,2),c=genItem(10,0,'anel',1,1);P.inv=[a,c];delete P.equip.elmo;delete P.equip.anel;renderBag();BAGT.k=null;BAGT.solto=0;
    if(bagToque(a.id,false))throw 'um toque só já equipou';if(!bagToque(a.id,false)||P.equip.elmo!==a)throw 'dois toques não equiparam';
    BAGT.k=null;bagToque(a.id,true);if(!bagToque(a.id,true)||P.equip.elmo)throw 'dois toques no boneco não tiraram';
    const r=$('bagLeft').getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/3;
    bagArrasta({button:0,clientX:0,clientY:0,pointerType:'mouse'},{key:c.id,img:''},null);arrMove({clientX:20,clientY:20});if(!ARR.on)throw 'o arrasto não começou';
    arrMove({clientX:x,clientY:y});arrSolta({clientX:x,clientY:y});if(P.equip.anel!==c)throw 'soltar no boneco não equipou';if(document.getElementById('arrFan'))throw 'o ícone do arrasto ficou na tela';
    renderBag();if(!$('detail').querySelector('.acts')&&sel)throw 'sem os botões no detalhe';
   }finally{arrFim();P.inv=inv0;P.equip=eq0;bagTab=tab0;sel=null;BAGT.solto=0;recalc();renderBag();toggle(bagEl,false);}});
  t('leitura (59): borda clara ou escura em volta dos monstros, nunca no herói nem no Mímico disfarçado',()=>{const cur=CUR,px=P.x,py=P.y;
   try{const m=makeMon('lobo',P.x+20,P.y,5);if(bordaDe(P))throw 'o herói ganhou borda';if(!bordaDe(m))throw 'o monstro ficou sem borda';
    const mi=makeMon('mimico',P.x,P.y,5);if(mi.disguise&&bordaDe(mi))throw 'o Mímico disfarçado ganhou borda';const morto=makeMon('lobo',P.x,P.y,5);morto.hp=0;if(bordaDe(morto))throw 'monstro morto ganhou borda';
    switchMapNow('caverna1',CUR);const b=bordaDe(makeMon('morcego',P.x,P.y,20));if(!b||!b.c)throw 'na masmorra a borda devia ser clara';
    switchMapNow('picos',CUR);const dh=DIA_H;DIA_H=22;let esc=0,cla=0;for(let i=0;i<300;i++){const x=ri(2,W-3),y=ri(2,H-3);if(solid[y*W+x]||!REACH[y*W+x])continue;const q=bordaDe(makeMon('loboN',x*TILE+8,y*TILE+8,43));q.c?cla++:esc++;}DIA_H=dh;if(!esc)throw 'na neve nenhuma borda saiu escura';
    const a=ARTE.spr.lobo;if(a&&arteOk(a.g)){const r=bordaImg(a,0,1),q=arteQuadro(a,0,false);if(r.width!==a.w+2)throw 'borda sem a margem';
     const R=r.getContext('2d').getImageData(0,0,r.width,r.height).data,Q=q.getContext('2d').getImageData(0,0,a.w,a.h).data;let n=0;
     for(let y=0;y<a.h;y++)for(let x=0;x<a.w;x++){const ar=R[((y+1)*r.width+x+1)*4+3];if(ar){n++;if(Q[(y*a.w+x)*4+3]>40)throw 'a borda cobre o desenho';}}if(n<20)throw 'borda vazia ('+n+')';}
   }finally{switchMapNow(cur,CUR);P.x=px;P.y=py;}});
  t('exagero (60): o golpe abre no rastro, o Guerreiro prepara antes do ataque e quem está parado respira 1 pixel',()=>{const a=ARTE.spr.lobo,t0=time;
   if(!a||!arteOk(a.g)){info('exagero: sem a folha do lobo carregada');return;}
   try{const q=arteQuadro(a,0,false),r=arteQuadro(a,RESP.base,false);if(!r||r===q||r.width!==a.w||r.height!==a.h)throw 'sem o quadro respirando';
    const Q=q.getContext('2d').getImageData(0,0,a.w,a.h).data,Rr=r.getContext('2d').getImageData(0,0,a.w,a.h).data,topo=d=>{for(let y=0;y<a.h;y++)for(let x=0;x<a.w;x++)if(d[(y*a.w+x)*4+3]>40)return y;};
    if(topo(Rr)!==topo(Q)+1)throw 'o tronco não desceu 1 pixel';if(!bordaImg(a,RESP.base,1))throw 'a borda de leitura não acompanha a respiração';
    const m=makeMon('lobo',P.x,P.y,5);m.moving=false;ART_A=null;let n=0;for(let k=0;k<24;k++){time+=.1;if(arteResp(a,m,3,0)>=RESP.base)n++;}if(!n||n===24)throw 'o lobo não respira no ritmo ('+n+'/24)';
    if(arteResp(a,m,3,1)!==3)throw 'respira andando';m.moving=true;if(arteResp(a,m,3,0)!==3)throw 'respira andando';m.moving=false;ART_A='a1';if(arteResp(a,m,3,0)!==3)throw 'respira golpeando';
    const mi=makeMon('mimico',P.x,P.y,5);ART_A=null;if(mi.disguise&&arteResp(a,mi,0,0)!==0)throw 'o Mímico disfarçado respira';
    ART_A='s';ART_E=m;if(!artDraw('lobo',100,100,1,1))throw 'o quadro do rastro não desenhou';
    info('exagero: lobo com '+a.f+' quadros por direção'+(a.f>=11?' (com o rastro)':' (o rastro cai no golpe)'));
   }finally{time=t0;ART_A=null;ART_E=null;}});
  t('guilda: no máximo '+MISS_MAX+' missões aceitas',()=>{P.miss={on:[],cd:{}};for(const q of MISS)missAction('aceitar',q.id);if(P.miss.on.length!==MISS_MAX)throw P.miss.on.length+' aceitas';P.miss={on:[],cd:{}};});
 }catch(e){bad('teste interrompido',e);}

 // Devolve o save original e volta para a tela inicial
 try{if(saveOriginal===null)localStorage.removeItem(SAVEKEY);else localStorage.setItem(SAVEKEY,saveOriginal);}catch(e){}
 try{MUNDO_TH=mundoTh;if(mundoOriginal===null)localStorage.removeItem(MUNDO_K);else localStorage.setItem(MUNDO_K,mundoOriginal);}catch(e){}
 P=null;$('hud').classList.add('hidden');$('start').classList.remove('hidden');

 const errs=window.__errs||[];falhas+=errs.length;
 const txt=['=== TESTE DE FUMAÇA: '+(falhas?falhas+' PROBLEMA(S)':'TUDO OK')+' ===',...out,'=== ERROS NO CONSOLE ('+errs.length+') ===',...errs.slice(0,30)].join('\n');
 document.title=falhas?'SMOKE FALHOU':'SMOKE OK';
 const pre=document.createElement('pre');pre.id='smoke';pre.textContent=txt;
 pre.style.cssText='position:fixed;inset:0;z-index:9999;margin:0;padding:16px;overflow:auto;background:#1b1320;color:'+(falhas?'#ff9a7a':'#b8f0a0')+';font:13px/1.45 monospace;white-space:pre-wrap';
 document.body.append(pre);
})();

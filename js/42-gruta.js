// Ecos de Valdoria — A Gruta do Navio Silente, a masmorra do Porto de Maresia, com o Capitão Morvane no fundo (08/12/2026)
'use strict';
// Nos Rochedos da Maré, uma boca de pedra perto do mar engole a água na maré cheia. Lá embaixo, numa enseada escondida, está ancorado o
// Silente: o navio que levava um culto de Vorhan para o mar aberto e que Varek afundou numa tempestade. A tripulação nunca descansou.
// Abre no nível de Base 33 (grutaFecha, chamada pelo portalTick do 08). Três andares escuros de cavernas molhadas, com poças da maré,
// destroços de navio e corais (tema 17, pintado no 01).

// ================== TEMA 17: A GRUTA DO MAR ==================
GP[17]=['#3a4a50','#34444a','#26343a','#4e6268'];PC[17]=['#5a6a66','#4a5a56','#6a7a74'];WC[17]=['#1e4a5e','#2a5e74','#3a7a90'];
for(const[o,r]of[[GP,GPr],[PC,PCr],[WC,WCr]])r[17]=o[17].map(hexRGB);
CLFT[17]=['#3e4c52','#2c383e','#1c2428','#5a6c72','#4a5a60','#10181a','#0a1012'].map(hexRGB);MINIC.obj[17]='#6a9aa0';
{const box=(w,h,fn)=>{const c=cnv(w,h),x=c.getContext('2d');fn((col,a,b,ww,hh)=>{x.fillStyle=col;x.fillRect(a,b,ww,hh);});return c;};
 // coral (16×16): galhos de coral rosado sobre uma pedra, com conchas
 reg('coral',outlineK(box(16,16,f=>{f('#4a5a60',2,11,12,5);f('#6a7a80',3,11,8,1);
  for(const[x,h,c]of[[4,8,'#e86a7a'],[7,11,'#ff8a8a'],[10,7,'#e86a7a'],[12,5,'#c84a6a']]){f(c,x,12-h,2,h);f('#ffb0b0',x,12-h,1,1);}
  f('#ff8a8a',5,6,2,1);f('#ff8a8a',9,4,2,1);f('#f0e8d0',2,13,2,2);f('#e8c048',12,13,2,2);})));
 // destroços de navio (20×14): tábuas quebradas do casco, um barril e um pedaço de corda
 reg('destrocos',outlineK(box(20,14,f=>{f('#5a3a22',1,6,14,4);f('#7a4e2c',1,6,14,1);f('#4a2e18',1,9,14,1);for(const x of[4,8,12])f('#3a2410',x,6,1,4);
  f('#6a4426',3,2,3,6);f('#8a5a30',3,2,1,6);f('#7a4e2c',14,4,5,8);f('#9a6a3a',14,4,5,1);f('#3a3a42',14,7,5,1);f('#3a3a42',14,10,5,1);
  f('#c8b078',2,11,8,1);f('#c8b078',9,12,4,1);})));
 // a boca da gruta (48×40): rochedo escuro com alga e cracas, o arco negro por onde a maré entra e uma luz verde lá no fundo
 reg('grutaMar',box(48,40,f=>{for(let y=0;y<40;y++){const hw=Math.round(24-Math.max(0,9-y)*1.5);for(let i=24-hw;i<24+hw;i++)f((i*5+y*7)%11===0?'#26343a':i<14?'#6a7a80':'#4e5e64',i,y,1,1);}
  for(let i=6;i<42;i++)if((i*3)%5<2)f('#3a7a5a',i,Math.round(6+Math.abs(i-24)*.35),1,2);
  f('#06100e',13,14,22,26);f('#0e2420',16,18,16,22);f('#3aff9a',23,30,2,2);f('#c8ffe0',23,30,1,1);
  for(const[x,y]of[[10,16],[36,20],[11,26],[37,30],[9,34],[38,36]]){f('#d8d0c0',x,y,2,2);f('#8a8478',x,y+1,2,1);}
  f('#2a5a4a',12,13,24,2);f('#3a7a5a',13,13,4,4);f('#3a7a5a',30,13,5,5);}));}

// ================== OS MONSTROS DA GRUTA ==================
// Enguia Faiscante (atira faíscas de longe), Marujo Fantasma (tripulação do Silente: atravessa o medo e tira mana), Golem de Coral
// (lento, golpe em área) e Caranguejo-Eremita (em bando, dentro de uma concha); o Corsário Afogado (35) também mora aqui
defMon('enguia',["...........yy...","..........yYYy..","...cccc..yYwYy..","..cCCCCc.yYYYy..",".cCCwCCCc.yyy...",".cCCCCCCCc......","..ccCCCCCCcc....","....ccCCCCCCcc..","......ccCCCCCCc.",".........cccCCc.","............cc.."],
 {c:'#1a4a6a',C:'#2a8ab0',w:'#ffffff',y:'#7ae8ff',Y:'#d8f8ff'});
defMon('marujoF',["....hhhhhh......","...hHHHHHHh.....","..hhhhhhhhhh....","....ggggggg.....","....gwgggwg.....","....ggggggg.....",".....gaaag......","...cCCCCCCc.....","..cCCbCCbCCc..s.","..gCCCCCCCCg.ss.","..g.CCCCCC.gs...","....CCCCCC......","....CC..CC......","...gg....gg....."],
 {h:'#1a2a2a',H:'#2a3a3a',g:'#a8e0d8',w:'#ffffff',a:'#5a9a98',C:'#3a6a6a',b:'#c8e8e0',s:'#8ab0b0'});
defMon('coralV',["...pp....pp.....","..pPPp..pPPp....","...pp.pp.pp.....","....ppPPpp......","...kRRRRRRk.....","..kRRwRRwRRk....","..kRRRRRRRRk....","..kRpRRRRpRk....","kkRRRRRRRRRRkk..","kRRk.RRRR.kRRk..","kRk..RRRR..kRk..",".k...RR.RR..k...","....kRk.kRk....."],
 {p:'#ff8a8a',P:'#ffb0b0',R:'#e86a7a',w:'#3a1a2a'});
defMon('eremita',["......ssss......","....sSSSSSs.....","...sSsSSsSSs....","...sSSSsSSSs....","....ssssssss....",".rr.rRRRRRr.rr..","rRRrRwRRwRRrRRr.",".rr.rRRRRRr.rr..","....r.r.r.r....."],
 {s:'#c8b078',S:'#e8d8a8',r:'#a83a2a',R:'#d85a3a',w:'#1b1320'});
Object.assign(MDEF,{
 enguia:{n:'Enguia Faiscante',hp:150,atk:28,def:8,spd:60,xp:56,r:7,aggro:130,cd:1.6,ranged:120,projC:'#7ae8ff',hover:1},
 marujoF:{n:'Marujo Fantasma',hp:180,atk:30,def:9,spd:50,xp:58,r:8,aggro:120,cd:1.3,hover:1,mpdr:.04},
 coralV:{n:'Golem de Coral',hp:300,atk:32,def:18,spd:30,xp:68,r:10,aggro:80,cd:1.6,slam:{every:6,r:30,mult:1.6,delay:.9}},
 eremita:{n:'Caranguejo-Eremita',hp:110,atk:26,def:12,spd:70,xp:44,r:7,aggro:110,cd:.9,pack:[3,4]}});
for(const[k,n,c]of[['enguia','Pele Faiscante','#2a8ab0'],['marujoF','Brinco de Marujo','#e8c048'],['coralV','Galho de Coral','#e86a7a'],['eremita','Concha Espiral','#e8d8a8']])
 LOOTM[k]={n,c,w:1,v:clamp(Math.round(MDEF[k].xp/3),2,15)};
Object.assign(MATSHP,{
 enguia:[["......cCCd..","....cCCCd...","..cCeCCd....",".cCeCCd.....","cCeCCd......","cCCCd.......",".dCCd.......","..dd........"],{e:'#7ae8ff'}],
 marujoF:[["....cCd.....","...cCdCd....","...cd.cd....","....cCd.....","....cCd.....","...cCeCd....","...cCCCd....","....ddd....."],{e:'#fff0a0'}],
 coralV:[["c.cd..cd....","Cd.cCdcCd...","cCdcCCCd.d..",".cCCeCd.cd..","..cCCCCCd...","...cCCCd....","...cCCd.....","...dddd....."],{e:'#ffb0b0'}],
 eremita:[["....cCCCd...","..cCCeCCCd..",".cCeCCCeCCd.","cCCCeeeCCCd.","cCeCCCCCeCd.",".cCCeeeCCd..","..cCCCCCd...","...ddddd...."],{e:'#a8986a'}]});
for(const k of['enguia','marujoF','coralV','eremita'])defMat(k);
Object.assign(CONS,{
 enguia:{n:'Faísca Engarrafada',c:'#7ae8ff',p:{e:'#c8e0f0',f:'#8a6a4a'},e:{aspd:.2,t:120},s:["...ff...","...ee...","..cCCd..",".cCwwCd.","cCwwwwCd","cCCwwCCd",".cCCCCd.","..dddd.."]},
 marujoF:{n:'Rum do Marujo',c:'#a86a2a',p:{e:'#5a3a22',f:'#e8c048'},e:{atk:.15,def:.1,t:120},s:["...ee...","...ff...","..cCCd..",".cCCCCd.","cCwCCCCd","cCCCCCCd","cCCCCCCd",".dddddd."]},
 coralV:{n:'Coral Calmante',c:'#e86a7a',p:{e:'#ffb0b0'},e:{regen:.015,t:20},s:["c..e..c.","Cd.Cd.Cd",".CdCdCd.","..CCCC..","..CwCC..","...CC...","..dddd.."]},
 eremita:{n:'Concha do Eremita',c:'#e8d8a8',p:{e:'#a8986a'},e:{shield:.18,t:20},s:["...cCCd...","..cCeCCd..",".cCeCCeCd.","cCCCeeCCCd","cCeCCCCeCd",".cCCeeCCd.","..dddddd.."]}});
for(const id of['enguia','marujoF','coralV','eremita']){const C=CONS[id];def('con_'+id,olM(C.s),Object.assign({C:C.c,c:shadeHex(C.c,.45),d:shadeHex(C.c,-.35),w:'#ffffff'},C.p));}

// ================== OS ANDARES ==================
const GRUTA={cave:1,dark:1,theme:17,caveObj:['destrocos','coral']};
Object.assign(MAPS,{
 gruta1:{...GRUTA,n:'Gruta do Silente • Cavernas da Maré',s:'Nível 33 a 35 • escuridão',seed:1701,color:'#0e1e22',lv:[33,35],home:'rochedos',
  portals:{rochedos:[40,6],gruta2:[70,50]},count:26,chests:5,tier:3,mons:[['eremita',.35],['enguia',.65],['corsario',1]]},
 gruta2:{...GRUTA,n:'Gruta do Silente • Cemitério de Navios',s:'Nível 35 a 37 • escuridão',seed:1702,color:'#0e1a20',lv:[35,37],home:'gruta1',
  portals:{gruta1:[70,50],gruta3:[10,12]},count:26,chests:5,tier:4,mons:[['marujoF',.3],['coralV',.55],['enguia',.8],['eremita',1]]},
 gruta3:{...GRUTA,n:'Gruta do Silente • Ancoradouro Silente',s:'Nível 36 a 38 • escuridão',seed:1703,color:'#0a1418',lv:[36,38],home:'gruta2',
  portals:{gruta2:[10,12]},count:20,chests:4,tier:4,elite:.12,mons:[['marujoF',.35],['coralV',.6],['enguia',.8],['corsario',1]]}});
// a entrada: um rochedo com uma boca escura nos Rochedos da Maré, perto da água; a porta fica no tile da frente
const GRUTA_AT=[44,14],GRUTA_LV=33;
{const[gx,gy]=GRUTA_AT;MAPS.rochedos.portals.gruta1=[gx,gy+1,'porta'];MAPS.rochedos.gruta=GRUTA_AT;
 const g0=MAPS.rochedos.gen;MAPS.rochedos.gen=function(M,road){g0(M,road);const tira=(X,Y)=>{const r=objRows[Y];for(let k=r.length-1;k>=0;k--)if(r[k].tx===X)r.splice(k,1);};
  for(let y=gy-1;y<=gy;y++)for(let x=gx-1;x<=gx+1;x++){tira(x,y);ground[y*W+x]=G.GRASS;solid[y*W+x]=1;}
  for(let y=gy+1;y<=gy+2;y++)for(let x=gx-1;x<=gx+1;x++){tira(x,y);ground[y*W+x]=G.GRASS;solid[y*W+x]=0;}
  objRows[gy].push({tx:gx-1,ty:gy,spr:'grutaMar',px:(gx+.5)*TILE,py:(gy+1)*TILE,label:'Gruta do Silente'});};}
TPREG.porto.d=['gruta1','gruta2','gruta3'];tpReg('porto',TPREG.porto);
const grutaFecha=to=>to==='gruta1'&&CUR==='rochedos'&&!(P&&P.lvl>=GRUTA_LV);
let grutaMsgT=0;
function grutaAviso(){if(time<grutaMsgT)return;grutaMsgT=time+3;addText(P.x,P.y-32,'A maré não deixa','#8ad8e8');log(`A água da gruta sobe e puxa para dentro. Lá no fundo, um sino toca sozinho. Volte quando tiver o nível de Base ${GRUTA_LV}.`,'#8ad8e8');}

// ================== CAPITÃO MORVANE, DO NAVIO SILENTE ==================
// O capitão afogado do Silente: casaco azul-marinho encharcado, chapéu de três pontas, pele verde-pálida de fantasma, uma lanterna de luz
// fria numa mão e o sabre na outra. No peito do casaco, o broche do culto: um círculo vazio.
defMon('morvane',[
"......kkkkkkkkk.......",
".....kHHHHHHHHHk......",
"...kkHHHHHHHHHHHkk....",
"..kHHHHHHHgHHHHHHHk...",
"...kkkkkkkkkkkkkkk....",
"......kGGGGGGGk.......",
"......kGwGGGwGk.......",
"......kGGGGGGGk.......",
"......kGsssssGk.......",
".......kssssssk.......",
"....kkkkCCCCCkkkkk....",
"...kCCCCCbCCCCCCCCk...",
"..kCCCkCCCCCCCkCCCCk..",
".kCCCkCCCCVCCCCkCCCkLk",
".kGGkCCCCVnVCCCCkCCkLLk",
".kGGkCCCCCVCCCCCkGGkLk",
"..kakCCCCCCCCCCCk.kk..",
"..kaakCCCCCCCCCCk.....",
"..kaa.kCCCkkCCCCk.....",
"...k..kCCk..kCCCk.....",
"......kBBk..kBBBk.....",
".....kkkkk..kkkkkk...."],
 {H:'#1a1a24',g:'#e8c048',G:'#a8e0d8',w:'#7affe8',s:'#3a7a6a',C:'#1e2e48',b:'#e8c048',V:'#8a4ad8',n:'#06040a',a:'#8ab0b0',L:'#7affe8',B:'#2a2a34'});
MDEF.morvane={n:'Capitão Morvane, do Silente',hp:620,atk:30,def:15,spd:34,xp:2200,r:13,aggro:150,cd:1.5,scale:1.5,boss:true,ai:'morvane'};
Object.assign(MAPS.gruta3,{boss:'morvane',bossLv:38});MAPS.gruta3.s+=' • chefe no navio afundado';
LOOTM.morvane={n:'Lanterna do Silente',c:'#7affe8',w:1,v:150};
MATSHP.morvane=[["...cCCd....","..eeeeee...",".e.cCCd.e..","e.cCwwCd.e.","e.cCwwCd.e.","e..cCCd..e.",".e......e..","..eeeeee...","....ee....."],{e:'#3a3e48'}];
defMat('morvane');

// ---------- Golpes (chamados pelo bossAI, em 10) ----------
// Salva de Canhões: o navio afundado dispara em fila sobre o herói. Âncora: um círculo grande e forte onde o herói está. Tripulação: ergue
// dois Marujos Fantasmas (meia vida, no máximo 3). Abaixo da metade da vida, a Maré Silente: uma onda de círculos atravessando o caminho.
function morvaneAI(m,dt,dP,a){const serv=mons.filter(c=>c.owner===m&&!c.dead);if(a.salva===undefined){a.salva=3;a.ancora=6;a.trip=7;a.onda=3;}
 if(!a.rage&&m.hp<m.maxHp*.5){a.rage=true;a.trip=0;banner('O sino do Silente toca!','A maré fria sobe pela gruta.');}
 if(a.salva<=0&&dP<230){a.salva=a.rage?5:7;const b=R()*6.28;for(let k=0;k<5;k++){const r=k?rf(18,60):0,an=b+k*1.3;teles.push({x:P.x+Math.cos(an)*r,y:P.y+Math.sin(an)*r*.6,r:20,t:0,delay:.9+k*.25,m,mult:1.1,fire:true});}
  addText(m.x,m.y-mh(m)-8,'Salva de Canhões!','#ffb040',true);shake(2);}
 if(a.ancora<=0&&dP<200){a.ancora=a.rage?7:9;teles.push({x:P.x,y:P.y,r:38,t:0,delay:1.2,m,mult:1.8});addText(m.x,m.y-mh(m)-8,'Âncora!','#8ab0b0',true);}
 if(a.trip<=0&&dP<230){a.trip=a.rage?11:15;if(serv.length<3){raiseMarujos(m,Math.min(2,3-serv.length));addText(m.x,m.y-mh(m)-8,'Todos ao convés!','#a8e0d8',true);}}
 if(a.rage&&a.onda<=0&&dP<230){a.onda=8;const b=Math.atan2(P.y-m.y,P.x-m.x)+Math.PI/2;
  for(let k=-3;k<=3;k++){const x=P.x+Math.cos(b)*k*26,y=P.y+Math.sin(b)*k*26*.7;teles.push({x,y,r:20,t:0,delay:1+Math.abs(k)*.12,m,mult:1.2});burst(x,y-4,'#7ae8ff',8,40);}
  addText(m.x,m.y-mh(m)-8,'Maré Silente!','#7ae8ff',true);}
 if(a.shot<=0&&dP<200){a.shot=a.rage?1.8:2.4;const b=Math.atan2(P.y-8-(m.y-mh(m)/2),P.x-m.x);for(const o of[-.18,0,.18])shootAt(m,b+o,120,'#7affe8',1);}
 if(R()<.25)parts.push({x:m.x+rf(-8,8),y:m.y-mh(m)*.4,vx:rf(-10,10),vy:rf(-30,-10),g:0,life:.6,max:.6,color:pick(['#7affe8','#a8e0d8']),s:1.5});
 return false;}
function raiseMarujos(m,n){for(let k=0;k<n;k++)for(let t=0;t<20;t++){const an=R()*6.28,r=rf(26,52),x=m.x+Math.cos(an)*r,y=m.y+Math.sin(an)*r;if(blocked(x,y,5))continue;
  const c=makeMon('marujoF',x,y,Math.max(1,m.lvl-4),{state:'chase',zone:9});c.owner=m;c.maxHp=c.hp=Math.round(c.maxHp*.5);mons.push(c);burst(x,y-8,'#a8e0d8',16,50);break;}}

// ================== A 9ª PISTA DOS ECOS (38) ==================
ECOS.p.morvane={m:'gruta3',t:'O navio do silêncio',d:'Vorhan, o Silenciado',c:'#7ae8ff',
 x:'No diário de bordo do Silente, a última página: "Levamos os fiéis do círculo vazio para onde o mar não faz barulho." Varek afundou o navio antes de chegar. Seja lá onde fica esse lugar, alguém ainda quer ir até lá.'};

// ================== MISSÕES DA GUILDA DO PORTO ==================
MISS.push({city:'porto',id:'enguias',t:'Choque na maré',map:'gruta1',mat:'enguia',n:10,lv:34,txt:'Enguias Faiscantes saem da gruta dos rochedos e dão choque em quem pesca por perto. Traga 10 Peles Faiscantes.'},
 {city:'porto',id:'eremitas',t:'Conchas que andam',map:'gruta1',mat:'eremita',n:12,lv:34,txt:'Caranguejos-Eremitas em bando roubam a isca dos pescadores. Traga 12 Conchas Espirais e deixe a praia em paz.'},
 {city:'porto',id:'marujos',t:'A tripulação que não descansa',map:'gruta2',mat:'marujoF',n:8,lv:36,txt:'De noite, marujos de um navio afundado sobem até o cais pedindo rum. Traga 8 Brincos de Marujo para a Guilda devolver ao mar com uma prece a Varek.'});

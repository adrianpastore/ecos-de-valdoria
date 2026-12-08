// Ecos de Valdoria — A Mina Selada de Altaforja: masmorra de 3 andares com Korvath, o Colosso de Escória, no fundo (08/12/2026)
'use strict';
// A mina antiga, ao norte da praça de Altaforja, foi fechada com tábuas quando os mineiros cavaram fundo demais e ouviram "uma coisa batendo
// do outro lado". Dela saiu o ferro das correntes que os deuses forjaram para selar Vorhan. Alguém arrancou as tábuas por dentro:
// Korvath, o colosso de escória que os mineiros antigos ergueram para cavar, voltou a trabalhar, agora ouvindo os ecos.
// Abre no nível de Base 44 (antes disso as tábuas não cedem; minaFecha, chamada pelo portalTick do 08). Três andares escuros de galerias
// retas escoradas com toras (minaMask), chão de terra batida com veios de brasa (tema 16, pintado no 01).

// ================== TEMA 16: A MINA ==================
GP[16]=['#4e4238','#483d34','#3a3029','#5e5045'];PC[16]=['#6a5440','#5a4636','#7a6450'];WC[16]=WC[7].slice();
for(const[o,r]of[[GP,GPr],[PC,PCr],[WC,WCr]])r[16]=o[16].map(hexRGB);
CLFT[16]=['#4a4038','#363029','#241f1b','#6a5e52','#5a4f45','#151210','#0f0d0b'].map(hexRGB);MINIC.obj[16]='#9a7a5a';
{const box=(w,h,fn)=>{const c=cnv(w,h),x=c.getContext('2d');fn((col,a,b,ww,hh)=>{x.fillStyle=col;x.fillRect(a,b,ww,hh);});return c;};
 // escora de toras (16×26): dois esteios e a viga, com uma lamparina pendurada
 reg('escora',outlineK(box(16,26,f=>{f('#6a4426',1,4,3,22);f('#8a5a30',1,4,1,22);f('#6a4426',12,4,3,22);f('#8a5a30',12,4,1,22);f('#7a4e2c',0,1,16,4);f('#9a6a3a',0,1,16,1);f('#4a2e18',0,4,16,1);
  f('#3a3a42',7,5,1,3);f('#2a2a30',6,8,3,4);f('#ffb040',7,9,1,2);f('#fff0a0',7,9,1,1);})));
 // carrinho de mina cheio de minério (18×14)
 reg('carrinho',outlineK(box(18,14,f=>{f('#5a5e6a',1,4,16,7);f('#7a7e8a',1,4,16,1);f('#3a3e48',1,10,16,1);f('#4a4e5a',4,5,1,5);f('#4a4e5a',13,5,1,5);
  f('#5a4a3a',3,1,12,4);f('#7a6450',4,1,4,2);f('#e8862a',9,2,2,2);f('#ffd060',9,2,1,1);f('#c8d0dc',12,1,2,2);
  f('#2a2a30',3,11,4,3);f('#2a2a30',11,11,4,3);f('#6a6e7a',4,12,2,1);f('#6a6e7a',12,12,2,1);})));
 // a boca da mina aberta: as tábuas arrancadas por dentro (48×40, o mesmo desenho da selada, do 36)
 reg('minaAberta',box(48,40,f=>{for(let y=0;y<40;y++){const hw=Math.round(24-Math.max(0,8-y)*1.6);for(let i=24-hw;i<24+hw;i++)f((i*7+y*5)%13===0?'#44444e':i<12?'#8a8e9c':'#6a6e7a',i,y,1,1);}
  for(let i=4;i<44;i++)if((i*3)%7<3)f('#eef4fa',i,Math.round(Math.abs(i-24)*.4),1,2);
  f('#0a0a0c',14,14,20,26);f('#5a3a22',12,12,24,3);f('#5a3a22',12,12,3,28);f('#5a3a22',33,12,3,28);f('#7a4e2c',12,12,24,1);
  f('#8a5a30',13,18,6,3);f('#8a5a30',29,25,5,3);f('#5a3a22',13,20,6,1);f('#8a5a30',6,36,10,2);f('#7a4e2c',30,37,12,2);f('#ff9a3a',22,30,2,2);f('#ffd060',22,30,1,1);}));}

// ================== OS MONSTROS DA MINA ==================
// Ratazana das Galerias (bando rápido), Mineiro Assombrado (fantasma de lamparina, tira mana), Besouro Perfurador (casco duro, golpe em área),
// Escória Viva (lava que atira brasas de longe) e Sentinela de Ferro (autômato antigo da forja, besta de longe)
defMon('ratazana',["..............","...kk.....kk..","..kppk...kppk.","..kpRRRRRRRpk.",".kRRRRRRRRRRk.","kRwRRRRRRRRRRk","kRRRRRRRRRRRRk",".kRnRRRRRRRRk.","..kkRRRRRRRk..","...kRk..kRk..t","....k....kttt."],{R:'#6a5e58',p:'#d89a9a',w:'#ff4a3a',n:'#d89a9a',t:'#a87a7a'});
defMon('mineiroA',["......yyyy......",".....yYYYYy.....","....yYYlYYYy....","....gggggggg....","....gwgggwgg....",".....gggggg.....","...ggGGGGGGgg...","..ggGGGGGGGGgg..",".ggaGGGGGGGGgg..",".gaaaGGGGGGGgL..","..a.aGGGGGGgLLL.","....aGGGGGGg.L..","....gGGGGGGg....",".....gGGGGg.....","......gggg......"],
 {y:'#8a7a3a',Y:'#c8b048',l:'#fff0a0',g:'#7ab0a8',G:'#a8d8d0',w:'#ffffff',a:'#8a8e9c',L:'#ffd060'});
defMon('besouroP',["......aaaa........",".....aAAAAa.......","......aAAa........","...ssssssssss.....","..sSSSSSSSSSSs....",".sSSoSSSSSSoSSs...","sSSSSSSSSSSSSSSs..","sSSSSSSSSSSSSSSs..","sSSSSSSSSSSSSSSs..",".sSSSSSSSSSSSSs...","..ssssssssssss....",".l.l.l....l.l.l..."],
 {a:'#6a6e7a',A:'#c8d0dc',s:'#3a2a1a',S:'#7a5a2a',o:'#e8862a',l:'#2a1a10'});
defMon('escoria',[".....ff.........","....fFFf..f.....","...fFWWFf.Ff....","..fFWWWWFfFf....",".fFFWWWWFFFFf...","fFFFFFFFFFFFFf..","fFdFFFFFFFdFFf..","fFFdddFFdddFFFf.","fFFFFFFFFFFFFFf.",".fffFFFFFFFfff..","...fffffffff...."],{f:'#6a2a1a',F:'#c84a1a',W:'#ffd060',d:'#2a1410'});
defMon('sentinelaF',["....aaaaaaa.....","...aAAAAAAAa....","...aAooAooAa....","...aAAAAAAAa....",".....aaaaa......","..aaaAAAAAaaa...",".aAAaAAOAAaAAa..","aAAAaAOOOAaAAAbb","aAA.aAAOAAa.Abbb","aa..aAAAAAa..bb.","....aAAaAAa.....","....aAa.aAa.....","...aaAa.aAaa...."],
 {a:'#3a3e48',A:'#7a7e8a',o:'#ff9a3a',O:'#e8862a',b:'#5a3a22'});
Object.assign(MDEF,{
 ratazana:{n:'Ratazana das Galerias',hp:120,atk:28,def:7,spd:84,xp:48,r:7,aggro:110,cd:.8,pack:[3,4]},
 mineiroA:{n:'Mineiro Assombrado',hp:200,atk:34,def:10,spd:44,xp:66,r:8,aggro:120,cd:1.5,hover:1,mpdr:.05},
 besouroP:{n:'Besouro Perfurador',hp:340,atk:36,def:22,spd:34,xp:78,r:10,aggro:80,cd:1.6,slam:{every:6,r:32,mult:1.7,delay:.9}},
 escoria:{n:'Escória Viva',hp:170,atk:34,def:9,spd:40,xp:64,r:8,aggro:140,cd:1.8,ranged:120,projC:'#ff7a2a'},
 sentinelaF:{n:'Sentinela de Ferro',hp:260,atk:38,def:18,spd:30,xp:74,r:9,aggro:150,cd:2,ranged:150,arrow:1,projC:'#c8c8d0'}});
for(const[k,n,c]of[['ratazana','Rabo de Ratazana','#a87a7a'],['mineiroA','Lamparina Fria','#7ab0a8'],['besouroP','Mandíbula de Aço','#7a5a2a'],['escoria','Escória Quente','#c84a1a'],['sentinelaF','Engrenagem Antiga','#7a7e8a']])
 LOOTM[k]={n,c,w:1,v:clamp(Math.round(MDEF[k].xp/3),2,15)};
Object.assign(MATSHP,{
 ratazana:[["..........cd","........cCd.","......cCCd..","....cCCd....","..cCCCd.....",".cCd........","cCd.........","dd.........."]],
 mineiroA:[["....dddd....","...dCCCCd...","...deeeed...","..cCffffCd..","..cCfwwfCd..","..cCfwwfCd..","..cCffffCd..","...dCCCCd...","....dddd...."],{e:'#5a5e6a',f:'#c8f0e8'}],
 besouroP:[["cCd......cCd","cCCd....cCCd",".cCCd..cCCd.","..cCCddCCd..","...cCeeCd...","...cCeeCd...","....cCCd....","....dddd...."],{e:'#e8862a'}],
 escoria:[["...cCCd.....","..cCeeCCd...",".cCefeeCCd..","cCCeeeCCCCd.","cCCCCCCeCCd.",".dCCCeCCCd..","..ddCCCdd...","....ddd....."],{e:'#ffb040',f:'#fff0a0'}],
 sentinelaF:[["...cCCCCd...","..cCdCCdCd..",".cCCCeeCCCd.","cCdCeffeCdCd","cCCCeffeCCCd",".cCCCeeCCCd.","..cCdCCdCd..","...ddddd...."],{e:'#5a5e6a',f:'#2a2a30'}]});
for(const k of['ratazana','mineiroA','besouroP','escoria','sentinelaF'])defMat(k);
// os consumíveis deles (sistema do 32)
Object.assign(CONS,{
 ratazana:{n:'Queijo Roído',c:'#e8c048',p:{e:'#a8862a'},e:{heal:.3},s:["....cCCd.","..cCCCCCd","cCCeCCCeCd","CCCCCeCCCd","CeCCCCCCCd","CCCCeCCCCd","dddddddddd"]},
 mineiroA:{n:'Óleo de Lamparina',c:'#ffd060',p:{e:'#5a5e6a',f:'#8a6a3a'},e:{luz:1,crit:6,t:180},s:["...ee...","..cCCd..",".cCwwCd.","cCwwwwCd","cCCwwCCd",".eeeeee.","..ffff.."]},
 besouroP:{n:'Casco Perfurador',c:'#7a5a2a',p:{e:'#e8862a'},e:{def:.25,t:120},s:["..cCCCd..",".cCCCCCd.","cCCeCeCCd","cCCCeCCCd","cCCeCeCCd","cCCCCCCCd",".cCCCCCd.","..ddddd.."]},
 escoria:{n:'Brasa Engarrafada',c:'#ff7a2a',p:{e:'#c8e0f0',f:'#8a6a4a'},e:{atk:.18,t:120},s:["...ff...","...ee...","..cCCd..",".cCwwCd.","cCwwwwCd","cCCwwCCd",".cCCCCd.","..dddd.."]},
 sentinelaF:{n:'Mola de Ferro',c:'#9aa4b0',p:{e:'#5a5e6a'},e:{aspd:.15,spd:15,t:120},s:["cCCCCCCd","..ceed..",".cCCCCd.","..ceed..",".cCCCCd.","..ceed..","cCCCCCCd"]}});
for(const id of['ratazana','mineiroA','besouroP','escoria','sentinelaF']){const C=CONS[id];def('con_'+id,olM(C.s),Object.assign({C:C.c,c:shadeHex(C.c,.45),d:shadeHex(C.c,-.35),w:'#ffffff'},C.p));}

// ================== OS ANDARES ==================
// galerias retas de 3 tiles (horizontais e verticais, em L) ligando câmaras retangulares (árvore mínima + 3 atalhos), e uma câmara em cada escada
function minaMask(M,rng){const C=new Uint8Array(W*H),n=a=>Math.floor(rng()*a);
 const box=(x0,y0,x1,y1)=>{for(let y=Math.max(2,Math.min(y0,y1));y<=Math.min(H-3,Math.max(y0,y1));y++)for(let x=Math.max(2,Math.min(x0,x1));x<=Math.min(W-3,Math.max(x0,x1));x++)C[y*W+x]=1;};
 const hall=(a,b)=>{if(rng()<.5){box(a.x,a.y-1,b.x,a.y+1);box(b.x-1,a.y,b.x+1,b.y);}else{box(a.x-1,a.y,a.x+1,b.y);box(a.x,b.y-1,b.x,b.y+1);}};
 const rooms=[];for(let k=0;k<400&&rooms.length<11;k++){const w=4+n(5),h=3+n(4),x=6+w+n(W-12-2*w),y=6+h+n(H-12-2*h);
  if(rooms.some(o=>Math.abs(o.x-x)<o.w+w+4&&Math.abs(o.y-y)<o.h+h+4))continue;rooms.push({x,y,w,h});}
 for(const p of Object.values(M.portals))rooms.push({x:clamp(Math.round(p[0]),5,W-6),y:clamp(Math.round(p[1]),4,H-5),w:2,h:2});
 for(const o of rooms)box(o.x-o.w,o.y-o.h,o.x+o.w,o.y+o.h);
 const inT=[rooms[0]],out=rooms.slice(1);
 while(out.length){let best=null;for(const a of inT)for(const b of out){const d=Math.abs(a.x-b.x)+Math.abs(a.y-b.y);if(!best||d<best.d)best={a,b,d};}
  hall(best.a,best.b);inT.push(best.b);out.splice(out.indexOf(best.b),1);}
 for(let k=0;k<3;k++)hall(rooms[n(rooms.length)],rooms[n(rooms.length)]);
 return C;}
const MINA={cave:1,dark:1,mask:minaMask,theme:16,caveObj:['carrinho','escora']};
Object.assign(MAPS,{
 mina1:{...MINA,n:'Mina Selada • Galerias Abandonadas',s:'Nível 44 a 46 • escuridão',seed:1601,color:'#1a1612',lv:[44,46],home:'altaforja',
  portals:{altaforja:[40,6],mina2:[70,52]},count:26,chests:5,tier:4,mons:[['ratazana',.4],['mineiroA',.75],['sentinelaF',1]]},
 mina2:{...MINA,n:'Mina Selada • Veios de Brasa',s:'Nível 46 a 48 • escuridão',seed:1602,color:'#1e140e',lv:[46,48],home:'mina1',
  portals:{mina1:[70,52],mina3:[10,10]},count:26,chests:5,tier:4,mons:[['escoria',.3],['besouroP',.55],['mineiroA',.8],['ratazana',1]]},
 mina3:{...MINA,n:'Mina Selada • Fornalha Profunda',s:'Nível 48 a 50 • escuridão',seed:1603,color:'#200e08',lv:[48,50],home:'mina2',
  portals:{mina2:[10,10]},count:20,chests:4,tier:4,elite:.12,mons:[['escoria',.3],['sentinelaF',.55],['besouroP',.8],['mineiroA',1]]}});
// a entrada: a boca da mina, ao norte da praça de Altaforja (M.mina, 36); a porta fica no tile da frente
{const[mx,my]=MAPS.altaforja.mina;MAPS.altaforja.portals.mina1=[mx,my+1,'porta'];
 const g0=MAPS.altaforja.gen;MAPS.altaforja.gen=function(M,road){g0(M,road);const o=objRows[M.mina[1]].find(o=>o.spr==='minaSelada');if(o&&minaAberta()){o.spr='minaAberta';o.label='Mina Selada (aberta)';}};}
TPREG.altaforja.d=['mina1','mina2','mina3'];tpReg('altaforja',TPREG.altaforja);
// fechada até o nível de Base 44 (chamada pelo portalTick do 08)
const MINA_LV=44,minaAberta=()=>!!P&&P.lvl>=MINA_LV;
const minaFecha=to=>to==='mina1'&&CUR==='altaforja'&&!minaAberta();
let minaMsgT=0;
function minaAviso(){if(time<minaMsgT)return;minaMsgT=time+3;addText(P.x,P.y-32,'As tábuas não cedem','#e8c080');log(`As tábuas da mina antiga não cedem. Lá dentro algo bate, bate... Volte quando tiver o nível de Base ${MINA_LV}.`,'#e8c080');}

// ================== KORVATH, O COLOSSO DE ESCÓRIA ==================
// Colosso que os mineiros antigos ergueram de escória e ferro para cavar o fundo da montanha. Corpo de pedra escura com rachaduras de brasa,
// braços enormes de ferro, um martelo de minerador no lugar da mão direita e, no peito, um lingote negro com o círculo vazio de Vorhan.
defMon('korvath',[
"........kkkkkkk..........",
".......kGGGGGGGk.........",
"......kGgGGGGgGGk........",
"......kGoGGGGoGGk........",
"......kGGGfffGGGk........",
".......kGGGGGGGk.........",
"...kkkkkGGGGGGGkkkkk.....",
"..kGGGGkGGGGGGGkGGGGk....",
".kGgGGGkGGfGGGGkGGgGGk...",
".kGGGGkGGVVVVGGGkGGGGk.aa",
"kGGfGGkGVnnnnVGGkGGfGkaAA",
"kGGGGkGGVnnnnVGGGkGGGkaAA",
"kGGGGkGGGVVVVGGfGkGGGGkaa",
".kaakGGfGGGGGGGGGkGGGGk..",
".kAAakGGGGGGfGGGGkkGGk...",
".kAAAkGGGGGGGGGGGk.kk....",
"..kaakGGGfGGGGGGGk.......",
"......kGGGGkkGGGGk.......",
"......kGGGk..kGGGk.......",
".....kGGGGk..kGGGGk......",
".....kfGGGk..kGGGfk......",
"....kGGGGGk..kGGGGGk.....",
"....kkkkkkk..kkkkkkk....."],
 {G:'#4a3e38',g:'#7a6a5e',o:'#ffb040',f:'#e8602a',V:'#2a2a30',n:'#06040a',a:'#5a5e6a',A:'#9aa4b0'});
MDEF.korvath={n:'Korvath, o Colosso de Escória',hp:700,atk:34,def:20,spd:30,xp:3200,r:15,aggro:150,cd:1.7,scale:1.6,boss:true,ai:'korvath'};
Object.assign(MAPS.mina3,{boss:'korvath',bossLv:50});MAPS.mina3.s+=' • chefe na câmara mais funda';
LOOTM.korvath={n:'Lingote Silenciado',c:'#3a3a44',w:1,v:150};
MATSHP.korvath=[["..cCCCCCCd...",".cCCCCCCCCd..","cCCeeeeeCCCd.","cCeCffffeCCd.","cCeCffffeCCd.","cCCeeeeeCCCd.",".dCCCCCCCCd..","..ddddddddd.."],{e:'#8a4ad8',f:'#06040a'}];
defMat('korvath');

// ---------- Golpes (chamados pelo bossAI, em 10) ----------
// Martelo Sísmico: três anéis em volta dele. Chuva de Escória: círculos de fogo em volta do herói. Despertar: ergue duas Escórias Vivas
// (meia vida, no máximo 3). Abaixo da metade da vida, o peito racha: tudo vem mais rápido e ele abre fendas de fogo em linha até o herói.
function korvathAI(m,dt,dP,a){const serv=mons.filter(c=>c.owner===m&&!c.dead);if(a.marte===undefined){a.marte=4;a.escor=3;a.desp=8;a.fenda=3;}
 if(!a.rage&&m.hp<m.maxHp*.5){a.rage=true;a.desp=0;banner('O peito de Korvath racha!','A brasa lá dentro ruge.');}
 if(a.marte<=0&&dP<170){a.marte=a.rage?7:9;[[40,1],[78,1.6],[116,2.2]].forEach(([r,dl])=>teles.push({x:m.x,y:m.y,r,t:0,delay:dl,m,mult:1.3,ring:true}));addText(m.x,m.y-mh(m)-8,'Martelo Sísmico!','#ffb040',true);shake(2);}
 if(a.escor<=0&&dP<220){a.escor=a.rage?4.5:6.5;for(let k=0;k<(a.rage?5:4);k++){const an=R()*6.28,r=k?rf(22,55):0;teles.push({x:P.x+Math.cos(an)*r,y:P.y+Math.sin(an)*r*.6,r:22,t:0,delay:1+k*.15,m,mult:1.1,fire:true});}
  addText(m.x,m.y-mh(m)-8,'Chuva de Escória!','#ff7a2a',true);}
 if(a.desp<=0&&dP<230){a.desp=a.rage?12:16;if(serv.length<3){raiseEscoria(m,Math.min(2,3-serv.length));addText(m.x,m.y-mh(m)-8,'Acordem, escórias!','#ff9a4a',true);}}
 if(a.rage&&a.fenda<=0&&dP<220){a.fenda=8;const b=Math.atan2(P.y-m.y,P.x-m.x);
  for(let k=0;k<6;k++){const r=26+k*26,x=m.x+Math.cos(b)*r,y=m.y+Math.sin(b)*r;teles.push({x,y,r:22,t:0,delay:.9+k*.15,m,mult:1.3,fire:true});burst(x,y-4,'#ff7a2a',10,40);}
  addText(m.x,m.y-mh(m)-8,'Fenda de Brasa!','#ff5a2a',true);}
 if(a.shot<=0&&dP<200){a.shot=a.rage?2:2.6;const b=Math.atan2(P.y-8-(m.y-mh(m)/2),P.x-m.x);for(const o of[-.2,0,.2])shootAt(m,b+o,115,'#ff7a2a',1);}
 if(a.rage&&R()<.4)parts.push({x:m.x+rf(-8,8),y:m.y-mh(m)*.55,vx:rf(-20,20),vy:rf(-50,-20),g:0,life:.5,max:.5,color:pick(['#ff7a2a','#ffd060']),s:2});
 return false;}
function raiseEscoria(m,n){for(let k=0;k<n;k++)for(let t=0;t<20;t++){const an=R()*6.28,r=rf(26,52),x=m.x+Math.cos(an)*r,y=m.y+Math.sin(an)*r;if(blocked(x,y,5))continue;
  const c=makeMon('escoria',x,y,Math.max(1,m.lvl-4),{state:'chase',zone:9});c.owner=m;c.maxHp=c.hp=Math.round(c.maxHp*.5);mons.push(c);burst(x,y-8,'#ff7a2a',16,50);break;}}

// ================== A 8ª PISTA DOS ECOS (38) ==================
ECOS.p.korvath={m:'mina3',t:'O ferro do selo',d:'Vorhan, o Silenciado',c:'#e8862a',
 x:'No peito do Colosso, um lingote de ferro negro com o círculo vazio gravado. Os velhos de Altaforja contam que as correntes do selo de Vorhan foram forjadas com o ferro desta mina. Korvath não cavava à toa: alguém mandou buscar o que sobrou desse ferro.'};

// ================== MISSÕES DA GUILDA DE ALTAFORJA ==================
MISS.push({city:'altaforja',id:'ratazanas',t:'Dentes no escuro',map:'mina1',mat:'ratazana',n:12,lv:45,txt:'Ratazanas das Galerias saem da mina e roem as cordas dos elevadores. Traga 12 Rabos de Ratazana.'},
 {city:'altaforja',id:'lamparinas',t:'Luz que não esquenta',map:'mina1',mat:'mineiroA',n:8,lv:46,txt:'Os mineiros que nunca voltaram ainda andam pelas galerias com as lamparinas acesas. Traga 8 Lamparinas Frias para a Irmã Clotilde abençoar.'},
 {city:'altaforja',id:'escorias',t:'Fogo sem forja',map:'mina2',mat:'escoria',n:10,lv:48,txt:'A Escória Viva escorre dos Veios de Brasa e esquenta a montanha por dentro. Traga 10 Escórias Quentes antes que a neve da cidade derreta.'});

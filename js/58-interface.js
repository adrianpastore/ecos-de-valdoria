// 58-interface.js — Interface com cara de jogo (28/12/2026, etapa 4 do guia "Deixar o visual mais atrativo").
// Molduras de pixel art nas janelas (9-slice: border-image feito aqui num canvas, pergaminho no tema claro e couro no escuro, `molduraURL`),
// janelas que abrem com mola e botões que afundam ao tocar (só CSS, no fim do estilo.css), ouro que sobe contando e pula (`OUROV`, `ouroHUD`, chamado
// pelo `updateHUD` do 99), barra de XP que brilha ao ganhar (embrulhando `gainXp`), moldura com brilho girando nos ícones Épicos e Lendários (`raroMarca`,
// por um observador da bolsa e do ferreiro, `RAROB`) e o cartão de entrada do chefe (`chefeCartao`: faixa com retrato, nome e nível por 2,4 s ao entrar
// num mapa com chefe vivo; embrulha `switchMapNow`). Com "Tremor da tela" Desligado (55) ou "reduzir movimento" no aparelho, o body ganha
// `calmo` e nada disso se mexe (o cartão aparece parado).
function molduraURL(esc){const d=Math.max(1,Math.round(window.devicePixelRatio||1)),n=24,c=cnv(n*d,n*d),x=c.getContext('2d');x.scale(d,d);
 const [A,B,I,G,g]=esc?['#5e4120','#9a7238','#140d07','#e8c479','#8a5a14']:['#6e4e24','#b48a48','#3a2812','#f4d27a','#9a6a1c'],px=(cor,a,b,w,h)=>{x.fillStyle=cor;x.fillRect(a,b,w,h);};
 // bordas de fora para dentro: contorno k, couro, luz, couro, filete dourado, couro, linha escura (a 8ª linha fica vazia e mostra o fundo da janela)
 for(const[cor,i]of[['#1b1320',0],[A,1],[B,2],[A,3],[G,4],[A,5],[I,6]]){px(cor,i,i,n-2*i,1);px(cor,i,n-1-i,n-2*i,1);px(cor,i,i,1,n-2*i);px(cor,n-1-i,i,1,n-2*i);}
 // cantos: placa de metal 8×8 com rebite, canto de fora cortado
 for(const[a,b]of[[0,0],[n-8,0],[0,n-8],[n-8,n-8]]){px('#1b1320',a,b,8,8);px(g,a+1,b+1,6,6);px(G,a+1,b+1,5,1);px(G,a+1,b+1,1,5);px('#5a3a0c',a+2,b+6,5,1);px('#5a3a0c',a+6,b+2,1,5);
  px('#1b1320',a+3,b+3,2,2);px('#fff4c8',a+3,b+3,1,1);x.clearRect(a+(a?7:0),b+(b?7:0),1,1);}
 return c.toDataURL();}
function molduraPoe(){const r=document.documentElement.style;r.setProperty('--molduraC',`url(${molduraURL(0)})`);r.setProperty('--molduraE',`url(${molduraURL(1)})`);}
molduraPoe();matchMedia('(resolution: 2dppx)').addEventListener?.('change',molduraPoe);
// calmo: sem mola, sem brilho girando, sem o ouro pulando
const CALMQ=matchMedia('(prefers-reduced-motion: reduce)');
function calmoTick(){document.body.classList.toggle('calmo',impPref==='off'||CALMQ.matches);}
// ouro que sobe contando (o updateHUD do 99 chama ouroHUD a cada 0,1 s; a contagem anda por quadro, sozinha, até chegar)
const OUROV={v:null,t:0,raf:0};
function ouroHUD(){calmoTick();if(OUROV.v==null||document.body.classList.contains('calmo')||Math.abs(P.gold-OUROV.v)>1e6)OUROV.v=P.gold;
 if(OUROV.v!==P.gold&&!OUROV.raf){if(P.gold>OUROV.v)ouroPula();OUROV.t=performance.now();OUROV.raf=requestAnimationFrame(ouroConta);}
 $('gold').textContent=Math.round(OUROV.v);}
function ouroConta(now){OUROV.raf=0;if(!P)return;const dt=Math.min(.1,(now-OUROV.t)/1000),d=(P.gold-OUROV.v)*Math.min(1,dt*7);OUROV.t=now;
 OUROV.v+=Math.abs(d)<1?Math.sign(P.gold-OUROV.v):d;if(Math.abs(P.gold-OUROV.v)<1)OUROV.v=P.gold;$('gold').textContent=Math.round(OUROV.v);
 if(OUROV.v!==P.gold)OUROV.raf=requestAnimationFrame(ouroConta);}
function ouroPula(){const b=$('goldBox');b.classList.remove('pula');void b.offsetWidth;b.classList.add('pula');}
// barra de XP que brilha ao ganhar
const _uiXp=gainXp;gainXp=function(x){const r=_uiXp.apply(this,arguments);if(x>0)for(const s of['.bar.xp','.bar.jxp']){const b=document.querySelector('#pframe '+s);if(b){b.classList.remove('ganho');void b.offsetWidth;b.classList.add('ganho');}}return r;};
// Épicos e Lendários: brilho girando em volta do ícone
const RARN=[];{const t=document.createElement('i');for(const r of[3,4]){t.style.borderColor=RARC[r];RARN[r]=t.style.borderColor;}}
function raroMarca(root){if(!root)return;root.querySelectorAll('.slot,[data-eq]').forEach(b=>{const c=b.style.borderColor;b.classList.toggle('rg3',!!c&&c===RARN[3]);b.classList.toggle('rg4',!!c&&c===RARN[4]);});}
// a bolsa (99) e o ferreiro (15) refazem os ícones a todo momento: um observador marca os raros depois de cada mudança
const RAROB=new MutationObserver(()=>{raroMarca($('bag'));raroMarca($('smith'));});
for(const el of[$('bag'),$('smith')])if(el)RAROB.observe(el,{subtree:true,childList:true,attributes:true,attributeFilter:['style']});
// cartão de entrada do chefe
const CHEFE={el:null,t:0,cv:{}};
function chefeCv(t){const k=t+(ARTE.on?'n':'v');if(CHEFE.cv[k])return CHEFE.cv[k];const c=cnv(64,64),x=c.getContext('2d');x.imageSmoothingEnabled=false;
 let im=null;const a=ARTE.on&&ARTE.spr[t];if(a&&arteOk(a.g))im=arteQuadro(a,a.d>1?a.f:0,false);
 if(!im&&SPR[t])im=SPR[t].n;
 if(im){const b=cartaBox(im),s=Math.min(60/b[2],60/b[3]),w=b[2]*s,h=b[3]*s;x.drawImage(im,b[0],b[1],b[2],b[3],Math.round(32-w/2),Math.round(62-h),Math.round(w),Math.round(h));}
 return CHEFE.cv[k]=c;}
function chefeCartao(b){$('banner').classList.remove('show'); // o cartão já diz o nome do mapa: entra no lugar da faixa de chegada (08)
 let el=CHEFE.el;if(!el){el=CHEFE.el=document.createElement('div');el.id='chefeCard';el.className='hidden';el.innerHTML='<div class="cfx"><div class="cfr"></div><div class="cft"><small>MVP</small><b></b><span></span></div></div>';$('game').append(el);}
 const r=el.querySelector('.cfr');r.innerHTML='';const cv=chefeCv(b.type),im=new Image();im.src=cv.toDataURL();im.alt='';r.append(im);
 el.querySelector('b').textContent=b.name;el.querySelector('span').textContent=`Nível ${b.lvl||MAPS[CUR].bossLv||''} · ${MAPS[CUR].n}`;
 el.classList.remove('hidden','vai');void el.offsetWidth;el.classList.add('vai');clearTimeout(CHEFE.t);CHEFE.t=setTimeout(()=>el.classList.add('hidden'),2600);}
const _uiSw=switchMapNow;switchMapNow=function(id,from){const r=_uiSw.apply(this,arguments);const M=MAPS[CUR];
 if(M&&M.boss){const b=mons.find(m=>m.boss&&!m.dead&&!m.owner);if(b)setTimeout(()=>{if(MAPS[CUR]===M&&!b.dead)chefeCartao(b);},700);}
 return r;};
// Trocar de equipamento mais fácil (29/12/2026, pedido do dono): dois toques (ou clique duplo) num equipamento da bolsa equipa, dois toques
// num espaço do boneco tira; arrastar um equipamento até o boneco (o lado esquerdo da bolsa) equipa. No mouse o arrasto começa ao mexer;
// no toque, segurando o dedo parado por um instante (senão o dedo rola a bolsa). O renderBag do 99 chama bagToque e bagArrasta.
// O "Equipar" fica sempre à vista no pé do detalhe, que rola por cima dele (CSS no fim do estilo.css).
const BAGT={k:null,t:0,solto:0};
function bagToque(key,eq){const now=performance.now();if(now<BAGT.solto)return true; // o clique que vem logo depois de soltar um arrasto
 const duplo=BAGT.k===key+(eq?'e':'')&&now-BAGT.t<400;BAGT.k=key+(eq?'e':'');BAGT.t=now;if(!duplo)return false;BAGT.k=null;
 if(eq){const it=Object.values(P.equip).find(x=>x&&x.id===key);if(it){itemAction('un',it);return true;}}
 else if(bagTab==='equip'){const it=P.inv.find(x=>x.id===key);if(it){itemAction('eq',it);return true;}}
 return false;}
const ARR={on:false,e:null,x0:0,y0:0,t:0,fan:null,toque:false};
function bagArrasta(ev,e,b){if(bagTab!=='equip'||ev.button>0)return;arrFim();
 Object.assign(ARR,{e,x0:ev.clientX,y0:ev.clientY,toque:ev.pointerType!=='mouse',img:e.img,on:false});
 if(ARR.toque)ARR.t=setTimeout(()=>arrComeca(ARR.x0,ARR.y0),280);
 addEventListener('pointermove',arrMove);addEventListener('pointerup',arrSolta);addEventListener('pointercancel',arrFim);}
function arrComeca(x,y){ARR.on=true;const f=ARR.fan=new Image();f.src=ARR.img;f.id='arrFan';f.alt='';document.body.append(f);arrPoe(x,y);
 const it=P.inv.find(i=>i.id===ARR.e.key);const s=it&&document.querySelector(`[data-eq="${it.slot}"]`);if(s)s.classList.add('alvo');$('bagLeft').classList.add('alvo');}
function arrPoe(x,y){if(ARR.fan){ARR.fan.style.left=x+'px';ARR.fan.style.top=y+'px';}if(ARR.on)$('bagLeft').classList.toggle('sobre',arrDentro(x,y));}
function arrDentro(x,y){const r=$('bagLeft').getBoundingClientRect();return r.width>0&&x>=r.left&&x<=r.right&&y>=r.top&&y<=r.bottom;}
function arrMove(ev){if(!ARR.e)return;const dx=ev.clientX-ARR.x0,dy=ev.clientY-ARR.y0;
 if(!ARR.on){if(ARR.toque){if(dx*dx+dy*dy>100)arrFim();return;}if(dx*dx+dy*dy>36)arrComeca(ev.clientX,ev.clientY);else return;}
 arrPoe(ev.clientX,ev.clientY);}
function arrSolta(ev){const on=ARR.on,e=ARR.e,dentro=on&&arrDentro(ev.clientX,ev.clientY);arrFim();if(!on)return;BAGT.solto=performance.now()+250;
 const it=e&&P.inv.find(i=>i.id===e.key);if(dentro&&it)itemAction('eq',it);}
function arrFim(){clearTimeout(ARR.t);ARR.on=false;ARR.e=null;if(ARR.fan){ARR.fan.remove();ARR.fan=null;}
 document.querySelectorAll('.alvo,.sobre').forEach(x=>x.classList.remove('alvo','sobre'));
 removeEventListener('pointermove',arrMove);removeEventListener('pointerup',arrSolta);removeEventListener('pointercancel',arrFim);}
// com o dedo arrastando, a bolsa não rola
$('bag').addEventListener('touchmove',ev=>{if(ARR.on)ev.preventDefault();},{passive:false});
$('bag').addEventListener('contextmenu',ev=>{if(ARR.e)ev.preventDefault();});

// Ecos de Valdoria — Golpe com peso (28/12/2026, etapa 1 do guia "Deixar o visual mais atrativo"; pedido do dono)
'use strict';
// Hit-stop: o mundo para um instante no acerto (45 ms no golpe comum, 90 no crítico, 70 ao derrubar, 110 em chefe).
// Nunca soma: vale o maior pedido, e depois de uma parada há 0,15 s sem outra, para a Arqueira rápida não ficar travando.
// Empurrão: o monstro acertado anda 3 a 6 px para trás com ease-out (chefe não), sem atravessar parede (step do 02).
// Tremor por "trauma" (0 a 1, cai sozinho; tremor = trauma²), no lugar do shake fixo do 02: golpe fraco quase não treme.
// Números de dano com pop (nascem 1,4× e encolhem; crítico 1,7×, sobe um pouco mais devagar) e faíscas na direção do golpe,
// com a cor do monstro. Na ajuda (⚙ Configurações), "Tremor da tela": Normal, Suave ou Desligado (no aparelho, valdoria_impacto).
const IKEY='valdoria_impacto';let impPref='normal';try{impPref=localStorage.getItem(IKEY)||'normal';}catch(e){}
// Com ?teste ou ?medir o hit-stop fica desligado (os testes contam com cada update rodando); o teste dele liga na hora.
const IMP={stop:0,folga:0,tr:0,para:!/[?&](teste|medir)/.test(location.search)};
const impMul=()=>impPref==='off'?0:impPref==='suave'?.35:1;
function impStop(s){if(!IMP.para||IMP.folga>0)return;IMP.stop=s;IMP.folga=s+.15;}
function impTrauma(a){IMP.tr=Math.min(1,IMP.tr+a);}
// cor das faíscas pelo jeito do monstro
const IMPC=[[/esquel|osso|ossos|mumia|sentinela/i,'#efe6cc'],[/slime|geleia|agua|polvo/i,'#8dffb0'],[/golem|pedra|escar|besouro|caranguejo|ferro|escoria/i,'#ffd27a'],
 [/espirito|lanterna|fagulha|eco|grimorio|nevasca|fantasma/i,'#a8e8ff'],[/wyrm|brasa|korvath/i,'#ff8a3a']];
function impCor(m){const t=m.type+' '+(m.d.n||'');for(const[r,c]of IMPC)if(r.test(t))return c;return '#ffe2a8';}
function impFaiscas(m,crit){let n=crit?8:5;if(QUAL.leve)n=Math.ceil(n/2);const a0=Math.atan2(m.y-P.y,m.x-P.x),c=impCor(m),y=m.y-mh(m)*.55;
 for(let i=0;i<n;i++){const a=a0+rf(-.7,.7),v=rf(50,crit?130:95);parts.push({x:m.x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v-20,g:120,life:rf(.15,.32),max:.32,color:i%3?c:'#ffffff',s:rf(1,1.8)});}}
// embrulha o dano no monstro (03)
const _impDeal=dealMonster;
dealMonster=function(m,d,crit,o={}){const vivo=!m.dead,n0=texts.length,f=_impDeal(m,d,crit,o);
 if(!vivo||!f||['ally','dot','thorns'].includes(o.src))return f;
 const t=texts[n0];if(t&&t.t===String(f)){t.pop=0;t.cr=!!crit;}
 impStop(m.dead?(m.boss?.14:.07):m.boss?.11:crit?.09:.045);impTrauma(m.dead&&m.boss?.6:crit?.22:m.boss?.12:.07);
 impFaiscas(m,crit);
 if(!m.boss&&!m.dead){const a=Math.atan2(m.y-P.y,m.x-P.x),k=crit?6:3.5;m.kb={vx:Math.cos(a)*k,vy:Math.sin(a)*k,t:0};}
 return f;};
// golpe no herói: trauma pela parte da vida perdida
const _impHurt=hurtPlayer;
hurtPlayer=function(atk,m,mult=1){const h0=P.hp,r=_impHurt(atk,m,mult);const per=(h0-P.hp)/Math.max(1,P.st.hp);if(per>0){impTrauma(Math.min(.5,.08+per*1.6));if(per>.12)impStop(.06);}return r;};
// o shake antigo (chefes, explosões) vira trauma
const _impShake=shake;shake=function(a){impTrauma(Math.min(.6,a/9));};
const IMP_KB=.12;
const _impUpd=update;
update=function(dt){IMP.folga-=dt;
 if(IMP.stop>0){IMP.stop-=dt;impTick(dt);return;} // mundo parado; só o tremor e os números continuam
 _impUpd(dt);
 for(const m of mons){const k=m.kb;if(!k||m.dead){if(k)m.kb=null;continue;}const t0=k.t;k.t=Math.min(IMP_KB,k.t+dt);
  const e=x=>1-(1-x/IMP_KB)**3,p=e(k.t)-e(t0);step(m,k.vx*p,k.vy*p,m.r>6?5:4);if(k.t>=IMP_KB)m.kb=null;}
 impTick(dt);};
function impTick(dt){IMP.tr=Math.max(0,IMP.tr-dt*1.5);const a=IMP.tr*IMP.tr*7*impMul();shakeA=a;shakeT=a>.05?1:0;
 for(const t of texts)if(t.pop!==undefined){t.pop+=dt;t.sc=1+(t.cr?.7:.4)*Math.max(0,1-t.pop/.16);}}
// opção nas Configurações
function setImpacto(p){impPref=p;try{localStorage.setItem(IKEY,p);}catch(e){}impBtns();}
function impBtns(){document.querySelectorAll('[data-imp]').forEach(b=>b.classList.toggle('on',b.dataset.imp===impPref));}
document.querySelectorAll('[data-imp]').forEach(b=>b.onclick=()=>setImpacto(b.dataset.imp));impBtns();

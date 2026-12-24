// Ecos de Valdoria — Retratos nas conversas (24/12/2026, passo 4 do plano do Blender)
'use strict';
// Cada pessoa das cidades tem um retrato de cabeça e ombros, de 3/4, com o quádruplo de detalhe (arte/modelos/gente.py --who <pessoa>
// --retrato, que de perto ganha branco dos olhos, sobrancelhas, nariz e boca; folha img/arte/retratos.js por empacotar.py --retratos,
// sprites ret_<pessoa>). Aparece no balão de fala (drawTalk, 20) e no título das janelas de quem atende: mercador, ferreiro, bar,
// mestras (Elara, Selene, Kaya) e pedidos dos moradores. No visual clássico, o retrato é o alto do desenho antigo, ampliado.
// Pessoa nova: receita no GENTE do gente.py, render com --retrato e empacotar.py --retratos.
const RET_C={},RET_U={},RET_D={};
// a folha chama ARTE.retratos (e não ARTE.grupo): os retratos não trocam nenhum desenho antigo, então ficam fora do ARTE.spr
ARTE.retratos=function(g,url,defs){const im=new Image();im.src=url;ARTE.img[g]=im;for(const k in defs)RET_D[k]=Object.assign({g},defs[k]);};
const MENT_SPR={elara:'mentora',selene:'selene',kaya:'kaya'};
function retratoCv(spr){if(!spr)return null;const k=spr+(ARTE.on?'n':'v');if(RET_C[k])return RET_C[k];
 const a=ARTE.on&&RET_D['ret_'+spr];if(a){if(!arteOk(a.g))return null;return RET_C[k]=arteQuadro(a,0,false);}
 const s=SPR[spr];if(!s)return null;const c=cnv(16,16);c.getContext('2d').drawImage(s.n,0,0,16,13,0,3,16,13);return RET_C[k]=c;}
function retratoURL(spr){const c=retratoCv(spr);if(!c)return null;const k=spr+(ARTE.on?'n':'v');return RET_U[k]||(RET_U[k]=toURL(c,c.width>20?2:6));}
// no título de uma janela (o h2), antes do nome
function retratoPoe(win,spr){const h=$(win)&&$(win).querySelector('h2');if(!h)return;let im=h.querySelector('img.retrato');const u=retratoURL(spr);
 if(!u){if(im)im.remove();return;}if(!im){im=document.createElement('img');im.className='retrato';im.alt='';h.prepend(im);}if(im.getAttribute('src')!==u)im.src=u;}
{const rs=renderShopSv;renderShopSv=function(){rs.apply(this,arguments);retratoPoe('shop',cidP().merc[1]);};
 const sm=renderSmith;renderSmith=function(){sm.apply(this,arguments);retratoPoe('smith',cidP().smith[1]);};
 const tv=renderTaverna;renderTaverna=function(){tv.apply(this,arguments);retratoPoe('taverna',cidP().bar[1]);};
 const mt=renderMentor;renderMentor=function(){mt.apply(this,arguments);retratoPoe('mentor',MENT_SPR[MENT_W]);};
 const pd=renderPedido;renderPedido=function(){pd.apply(this,arguments);if(PED_Q)retratoPoe('pedido',PED_Q.id);};}
// no balão de fala: o retrato à esquerda do texto (chamado pelo drawTalk do 20); devolve a largura que ele ocupa
function retratoBalao(q,x,y,h){const c=retratoCv(q.p&&q.p.id);if(!c)return 0;const S=Math.max(36,Math.min(44,h-8));
 ctx.imageSmoothingEnabled=false;ctx.fillStyle='#e8d8b0';ctx.fillRect(x,y,S,S);ctx.drawImage(c,x,y,S,S);ctx.strokeStyle='#8a6a20';ctx.lineWidth=1.5;ctx.strokeRect(x+.5,y+.5,S-1,S-1);return S+6;}

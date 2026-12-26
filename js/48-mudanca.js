// Ecos de Valdoria — Mudança de endereço: do GitHub Pages para a Vercel (24/12/2026, pedido do dono)
'use strict';
// O dono quer fechar o código do jogo (repositório privado), e o GitHub Pages grátis só publica repositório público.
// O jogo passa a morar na Vercel (MUDA_URL). O save fica no aparelho, preso ao endereço, então quem joga no endereço antigo
// precisa levar o herói junto: na tela inicial do endereço antigo aparece o aviso #mudou, e o botão abre o endereço novo
// com o herói no fim do link (#heroi=<código da cópia do herói, 33>). O que vem depois do # não sai do aparelho.
// No endereço novo, mudaChega lê esse código e mostra a janela da cópia do herói, que pergunta antes de trocar.
const MUDA_URL='https://ecos-de-valdoria-omega.vercel.app/';
const mudaVelho=()=>/\.github\.io$/.test(location.hostname);
function mudaLink(){const s=loadSave();return MUDA_URL+(s&&CL[s.cls]?'#heroi='+saveCode(s):'');}
function mudaChega(h){const m=(h||'').match(/^#heroi=(EV1\.[A-Za-z0-9+/=]+\.[a-z0-9]+)$/);if(!m)return false;
 try{history.replaceState(null,'',location.pathname+location.search);}catch(e){}
 openCopia();$('cpIn').value=m[1];cpTry(m[1]);return true;}
if(mudaVelho()){$('mudou').classList.remove('hidden');$('mudouBtn').onclick=()=>{location.href=mudaLink();};}
addEventListener('load',()=>{if(!/[?&]teste\b/.test(location.search))mudaChega(location.hash);});

// Ecos de Valdoria — Escolher o gênero do herói (24/12/2026, item 14 do roteiro)
'use strict';
// Cada classe nas duas versões: Guerreiro/Guerreira, Mago/Maga, Arqueiro/Arqueira. A escolha fica na tela inicial
// (botões "Ele" e "Ela" em cima das classes, generoBotoes, chamado pelo buildStart do 99) e no save (P.sexo, 'm' ou 'f';
// sem mudar a versão: save antigo abre com o visual de sempre, sexo0 = Guerreiro e Mago 'm', Arqueira 'f').
// O que muda: o nome da classe e dos caminhos (generoAplica troca CL[cls].nome e SPECS[..].n/ap da classe do herói,
// então todo texto que já usa esses nomes acompanha), o cabelo e o rosto do boneco (composeGrid do 05, cabelo comprido
// ou sem o rabo de cavalo) e, no visual novo, o corpo (heroCorpo: a camada corpo:<cls>:<sexo> de img/arte/herois_<cls>_<sexo>.js,
// feita por arte/modelos/herois.py --sexo; as peças de armadura e as armas são as mesmas, porque o corpo tem o mesmo tamanho).
const sexo0=cls=>cls==='arqueira'?'f':'m';
const sexoDe=p=>p&&p.sexo||sexo0(p&&p.cls);
const GEN_CL={guerreiro:{m:'Guerreiro',f:'Guerreira'},mago:{m:'Mago',f:'Maga'},arqueira:{m:'Arqueiro',f:'Arqueira'}};
const GEN_SP={paladino:['Paladino','Paladina'],berserker:['Berserker','Berserker'],cavaleiro:['Cavaleiro','Cavaleira'],bruxo:['Bruxo','Bruxa'],necro:['Necromante','Necromante'],
 druida:['Druida','Druida'],cacadora:['Caçador','Caçadora'],patrulheira:['Patrulheiro','Patrulheira'],assassina:['Assassino','Assassina']};
const nomeCl=(cls,sx)=>(GEN_CL[cls]||{})[sx||sexo0(cls)]||CL[cls].nome;
// põe os nomes da classe do herói (e dos caminhos dela) no gênero escolhido; as outras classes voltam ao nome de sempre
function generoAplica(){for(const c in GEN_CL)CL[c].nome=GEN_CL[c][c===(P&&P.cls)?sexoDe(P):sexo0(c)];
 for(const k in GEN_SP){const s=SPECS[k];if(!s)continue;const n=GEN_SP[k][(s.cls===(P&&P.cls)?sexoDe(P):sexo0(s.cls))==='f'?1:0];s.n=n;s.ap='Aprendiz de '+n;}}
// corpo do visual novo: a versão do gênero, se o desenho existe; senão o de sempre
function heroCorpo(){const sx=sexoDe(P),k='corpo:'+P.cls+':'+sx;return sx!==sexo0(P.cls)&&ARTE.cam[k]?k:'corpo:'+P.cls;}
// a camada do cabelo comprido (ou da barba) dessa versão, que vai por cima do peitoral; null = não tem
function heroCabelo(){const k=heroCorpo().replace('corpo:','cabelo:');return k!==heroCorpo()&&ARTE.cam[k]?k:null;}
// escolha na tela inicial
let chosenSexo=null;
function generoBotoes(box){const sx=chosenSexo||sexo0(chosen),d=document.createElement('div');d.className='sexos';
 for(const[v,t]of[['m','♂ Ele'],['f','♀ Ela']]){const b=document.createElement('button');b.className='btn sm'+(v===sx?' gold':'');b.textContent=t;
  b.onclick=()=>{chosenSexo=v;buildStart();};d.append(b);}
 box.before(d);}

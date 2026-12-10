// ===== Música (09/12/2026, pedido do dono: "feita no código") =====
// Tudo é tocado na hora pelo navegador (Web Audio): sem arquivo de som e sem direitos autorais.
// MUSI = instrumentos (flauta, harpa, baixo, cordas de fundo, tambor), MUSC = acordes, TEMAS = músicas.
// Cada tema tem seções (compassos de 6 colcheias, como uma balada de taverna em 6/8) e a ordem delas.
// Notação de uma faixa: notas separadas por espaço, "D5*2" dura 2 colcheias, "." é pausa de 1, "|" é só para ler.
// temaDe(id) diz que música toca num mapa (null = silêncio); a troca de mapa faz uma sumir e a outra entrar.
// A escolha (ligado/desligado e volume) fica no aparelho em valdoria_som, fora do save.
// O navegador só deixa tocar som depois do primeiro toque ou tecla (somToque).
const SOMKEY='valdoria_som';
let SOM={on:true,vol:.6};try{Object.assign(SOM,JSON.parse(localStorage.getItem(SOMKEY)||'{}'));}catch(e){}
const NOTA={C:0,D:2,E:4,F:5,G:7,A:9,B:11};
function nFreq(n){const m=/^([A-G])(#|b)?(-?\d)$/.exec(n);if(!m)return 0;const s=NOTA[m[1]]+(m[2]==='#'?1:m[2]==='b'?-1:0)+12*(+m[3]+1);return 440*Math.pow(2,(s-69)/12);}
// acordes: [baixo, quinta do baixo] e o arpejo da harpa (4 notas)
const MUSC={D:[['D2','A2'],['D3','A3','D4','F#4']],G:[['G2','D3'],['G2','D3','G3','B3']],Em:[['E2','B2'],['E3','B3','E4','G4']],
 A:[['A2','E2'],['A2','E3','A3','C#4']],C:[['C2','G2'],['C3','G3','C4','E4']],Am:[['A2','E2'],['A2','E3','A3','C4']],Bm:[['B2','F#2'],['B2','F#3','B3','D4']],
 Dm:[['D2','A2'],['D3','A3','D4','F4']],F:[['F2','C3'],['F2','C3','F3','A3']],E:[['E2','B2'],['E3','B3','E4','G#4']],Bb:[['Bb1','F2'],['Bb2','F3','Bb3','D4']],
 Gm:[['G2','D3'],['G2','D3','G3','Bb3']],F7M:[['F2','C3'],['F3','C4','E4','A4']],Dm7:[['D2','A2'],['D3','A3','C4','F4']]};
// harpa: o arpejo de cada compasso segue o desenho arp (índices das 4 notas do acorde, '.' = pausa)
function harpaDe(cs,arp){return cs.map(c=>{const a=MUSC[c][1];return arp.map(i=>i==='.'?'.':a[i]).join(' ');}).join(' | ');}
function fundoDe(cs){return cs.map(c=>MUSC[c][1].slice(1).join('+')+'*6').join(' | ');}// cordas de fundo: o acorde inteiro no compasso
// baixo: o ritmo de cada tema (b = [nota do acorde, quinta])
const BXR={balada:b=>b[0]+'*3 '+b[1]+'*3',jiga:b=>b[0]+'*2 '+b[1]+' '+b[0]+'*2 '+b[1],longo:b=>b[0]+'*6',caravana:b=>b[0]+'*2 '+b[0]+' '+b[1]+'*2 '+b[0]};
function baixoDe(cs,r){return cs.map(c=>BXR[r](MUSC[c][0])).join(' | ');}
// ---- os temas (todos originais). c = acordes de cada seção (8 compassos); a harpa, o baixo e as cordas de fundo saem deles ----
const TEMAS={
 // Valdor: "A Praça ao Entardecer" (clima de balada de marinheiro, flauta e harpa)
 valdor:{bpm:100,passo:3,ordem:['A1','A2','B1','B2'],arp:[0,1,2,3,2,1],bx:'balada',
  c:{A1:['D','G','Em','A','D','C','Em','A'],A2:['D','G','Em','A','D','C','A','D'],B1:['D','Em','C','Am','D','G','C','A'],B2:['D','Em','C','Am','D','G','A','D']},sec:{
 A1:{fl:'D5*2 A4 F#4*2 A4 | B4*2 A4 F#4 E4 D4 | E4*2 F#4 G4*2 A4 | F#4*3 E4*3 | D5*2 A4 F#4*2 A4 | B4*2 C5 D5 E5 F#5 | E5*2 D5 B4*2 G4 | A4*6'},
 A2:{fl:'D5*2 A4 F#4*2 A4 | B4*2 A4 F#4 E4 D4 | E4*2 F#4 G4*2 A4 | F#4*3 E4*3 | D5*2 A4 F#4*2 A4 | B4*2 C5 D5 E5 F#5 | E5 D5 B4 A4 F#4 E4 | D4*6'},
 B1:{fl:'F#5*2 E5 D5*2 F#5 | G5*2 F#5 E5*3 | D5*2 C5 B4*2 D5 | A4*4 B4 C5 | D5*2 F#5 A5*2 F#5 | G5 F#5 E5 D5*2 B4 | C5*2 B4 A4*2 E5 | F#5*3 E5*3',
  tb:'K . k K . k | K . k K . k | K . k K . k | K . k K k k | K . k K . k | K . k K . k | K . k K . k | K . . K k k'},
 B2:{fl:'F#5*2 E5 D5*2 F#5 | G5*2 F#5 E5*3 | D5*2 C5 B4*2 D5 | A4*4 B4 C5 | D5*2 F#5 A5*2 F#5 | G5 F#5 E5 D5*2 B4 | E5*2 F#5 E5 D5 C#5 | D5*6',
  tb:'K . k K . k | K . k K . k | K . k K . k | K . k K k k | K . k K . k | K . k K . k | K . k K . k | K . . . . .'}}},
 // Pinheiral: "Sob os Pinheiros" (aldeia da floresta: flauta calma e harpa, sem tambor)
 pinheiral:{bpm:84,passo:3,ordem:['A1','A2','B1','B2'],arp:[0,1,2,3,2,1],bx:'balada',
  c:{A1:['Em','C','G','D','Em','C','Am','Bm'],A2:['Em','C','G','D','Em','Am','Bm','Em'],B1:['C','G','D','Em','C','G','Am','D'],B2:['C','G','D','Em','C','D','Bm','Em']},sec:{
 A1:{fl:'B4*3 E5*2 F#5 | G5*3 E5*3 | D5*2 B4 G4*2 B4 | A4*4 F#4*2 | B4*3 E5*2 F#5 | G5*2 A5 B5*2 G5 | A5*2 G5 E5*2 C5 | F#5*6'},
 A2:{fl:'B4*3 E5*2 F#5 | G5*3 E5*3 | D5*2 B4 G4*2 B4 | A4*4 F#4*2 | B4*3 E5*2 F#5 | A5*2 G5 E5*2 C5 | D5*2 B4 F#4*2 A4 | E5*6'},
 B1:{fl:'E5*2 G5 C6*2 B5 | B5*2 A5 G5*3 | A5*2 F#5 D5*2 F#5 | G5*3 E5*3 | C6*2 B5 A5*2 G5 | B5*2 G5 D5*3 | E5*2 C5 A4*2 C5 | D5*3 F#5*3'},
 B2:{fl:'E5*2 G5 C6*2 B5 | B5*2 A5 G5*3 | A5*2 F#5 D5*2 F#5 | G5*3 E5*3 | C6*2 B5 A5*2 G5 | F#5*2 E5 D5*2 F#5 | D5*2 B4 F#4*2 A4 | E5*6'}}},
 // Arcádia: "Runas sob as Estrelas" (cidade mística: sinos de cristal, flauta e acordes suspensos)
 arcadia:{bpm:72,passo:3,ordem:['A1','A2','B1','B2'],arp:[0,1,2,3,2,1],bx:'balada',
  c:{A1:['F7M','G','Em','Am','F7M','G','Em','Am'],A2:['F7M','G','Em','Am','Dm7','G','Am','Am'],B1:['Dm7','Am','F7M','C','Dm7','Am','G','G'],B2:['Dm7','Am','F7M','C','Dm7','G','Am','Am']},sec:{
 A1:{sn:'A5*2 E5 C5*2 E5 | B5*3 D5*3 | G5*2 B4 E5*3 | A4*6 | A5*2 C6 B5*2 A5 | B5*2 D6 G5*3 | E5*2 G5 B5*3 | A5*6'},
 A2:{sn:'A5*2 E5 C5*2 E5 | B5*3 D5*3 | G5*2 B4 E5*3 | A4*6 | F5*2 A5 C6*3 | B5*2 A5 G5*2 D5 | E5*6 | . . . A4*3'},
 B1:{fl:'D5*3 F5*2 A5 | C6*3 B5*2 A5 | E5*3 F5*2 A5 | G5*6 | A5*2 F5 D5*2 F5 | E5*3 C5*3 | D5*2 E5 G5*2 B5 | B5*6',
  sn:'. . . E6*3 | . . . C6*3 | . . . A5*3 | . . . G5*3 | . . . E6*3 | . . . C6*3 | . . . B5*3 | . . . D6*3'},
 B2:{fl:'D5*3 F5*2 A5 | C6*3 B5*2 A5 | E5*3 F5*2 A5 | G5*6 | A5*2 F5 D5*2 F5 | G5*2 B5 D6*3 | C6*2 B5 A5*3 | A5*6',
  sn:'. . . E6*3 | . . . C6*3 | . . . A5*3 | . . . G5*3 | . . . E6*3 | . . . D6*3 | . . . C6*3 | . . . A5*3'}}},
 // Sahrem: "Caravana de Fenna" (deserto: alaúde, escala com sabor oriental e tambor de caravana)
 sahrem:{bpm:96,passo:3,ordem:['A1','A2','B1','B2'],arp:[0,2,1,3,2,1],bx:'caravana',
  c:{A1:['Am','Am','Dm','E','Am','F','E','Am'],A2:['Am','Am','Dm','E','F','E','Am','Am'],B1:['Dm','Am','E','Am','Dm','Am','F','E'],B2:['Dm','Am','E','Am','F','E','Am','Am']},sec:{
 A1:{ld:'A4*2 B4 C5*2 B4 | A4 C5 E5*2 D5 C5 | D5*2 F5 E5*2 D5 | E5*3 G#4*3 | A4*2 B4 C5*2 E5 | F5*2 E5 D5*2 C5 | B4*2 C5 B4 A4 G#4 | A4*6',
  tb:'K . k K k . | K . k K k . | K . k K k . | K . k K k k | K . k K k . | K . k K k . | K . k K k . | K . k K . .'},
 A2:{ld:'A4*2 B4 C5*2 B4 | A4 C5 E5*2 D5 C5 | D5*2 F5 E5*2 D5 | E5*3 G#4*3 | A5*2 G#5 F5*2 E5 | E5*2 D5 C5 B4 G#4 | A4*2 C5 E5*3 | A5*6',
  tb:'K . k K k . | K . k K k . | K . k K k . | K . k K k k | K . k K k . | K . k K k . | K . k K k . | K . k K k k'},
 B1:{fl:'D5*2 E5 F5*2 A5 | B5*2 A5 E5*3 | G#5*2 F5 E5*2 D5 | C5*2 B4 A4*3 | F5*2 E5 D5*2 F5 | E5*2 C5 A4*2 C5 | D5*2 C5 A4*2 C5 | B4*3 G#4*3',
  tb:'K k k K . k | K k k K . k | K k k K . k | K k k K k k | K k k K . k | K k k K . k | K k k K . k | K k k K k k'},
 B2:{fl:'D5*2 E5 F5*2 A5 | B5*2 A5 E5*3 | G#5*2 F5 E5*2 D5 | C5*2 B4 A4*3 | F5*2 A5 C6*2 A5 | G#5*2 F5 E5*2 D5 | C5 B4 A4 B4 C5 E5 | A5*6',
  tb:'K k k K . k | K k k K . k | K k k K . k | K k k K k k | K k k K . k | K k k K . k | K k k K . k | K . . . . .'}}},
 // Porto de Maresia: "Ventos de Maresia" (jiga de cais: assobio ligeiro e tambor)
 porto:{bpm:116,passo:3,ordem:['A1','A2','B1','B2'],arp:[0,1,2,3,2,1],bx:'jiga',
  c:{A1:['G','C','G','D','G','C','D','G'],A2:['G','C','G','D','Em','C','D','G'],B1:['Em','C','G','D','Em','C','D','D'],B2:['Em','C','G','D','C','D','G','G']},sec:{
 A1:{fl:'G5*2 B5 D6*2 B5 | C6*2 A5 G5*2 E5 | D5 G5 B5 D6*2 B5 | A5*2 F#5 D5*3 | G5*2 B5 D6*2 B5 | C6*2 A5 E5*2 G5 | F#5*2 A5 D6 C6 A5 | G5*3 D5*3',
  tb:'K . k K . k | K . k K . k | K . k K . k | K . k K k k | K . k K . k | K . k K . k | K . k K . k | K . k K k k'},
 A2:{fl:'G5*2 B5 D6*2 B5 | C6*2 A5 G5*2 E5 | D5 G5 B5 D6*2 B5 | A5*2 F#5 D5*3 | E5 G5 B5 E6*2 B5 | C6*2 B5 A5*2 G5 | F#5 E5 D5 F#5 A5 F#5 | G5*6',
  tb:'K . k K . k | K . k K . k | K . k K . k | K . k K k k | K . k K . k | K . k K . k | K . k K . k | K . . K . .'},
 B1:{fl:'B5*3 G5*3 | E5*2 G5 C6*3 | B5*2 A5 G5*2 D5 | F#5*3 A5*3 | G5 F#5 E5 B5*2 E5 | E5 G5 C6 E6*2 C6 | D6*2 C6 B5*2 A5 | A5*3 D5*3',
  tb:'K . k K . k | K . k K . k | K . k K . k | K . k K k k | K . k K . k | K . k K . k | K . k K . k | K k k K k k'},
 B2:{fl:'B5*3 G5*3 | E5*2 G5 C6*3 | B5*2 A5 G5*2 D5 | F#5*3 A5*3 | C6*2 B5 A5*2 G5 | F#5*2 E5 D5*2 F#5 | G5*2 B5 D6*3 | G5*6',
  tb:'K . k K . k | K . k K . k | K . k K . k | K . k K k k | K . k K . k | K . k K . k | K . k K . k | K . . . . .'}}},
 // Altaforja: "A Forja de Brannar" (montanha: trompa grave, bigorna e passos lentos)
 altaforja:{bpm:66,passo:3,ordem:['A1','A2','B1','B2'],arp:[0,'.',1,2,'.',3],bx:'longo',
  c:{A1:['Dm','C','Bb','C','Dm','C','Gm','A'],A2:['Dm','C','Bb','C','Dm','Bb','A','Dm'],B1:['Bb','F','C','Dm','Bb','F','Gm','A'],B2:['Bb','F','C','Dm','Gm','A','Dm','Dm']},sec:{
 A1:{tp:'D4*3 F4*2 A4 | G4*3 E4*3 | F4*2 D4 Bb3*3 | C4*4 E4 G4 | A4*3 F4*2 D4 | E4*2 G4 C5*3 | Bb4*2 A4 G4*3 | A4*3 E4*3',
  tb:'K . . . . . | . . . . . . | K . . . . . | . . . K . . | K . . . . . | . . . . . . | K . . . . . | . . . K . k',
  bg:'X . . . . . | . . . . . . | . . . X . . | . . . . . . | X . . . . . | . . . . . . | . . . X . . | . . . . . .'},
 A2:{tp:'D4*3 F4*2 A4 | G4*3 E4*3 | F4*2 D4 Bb3*3 | C4*4 E4 G4 | A4*3 F4*2 D4 | F4*2 D4 Bb3*3 | E4*2 C#4 A3*3 | D4*6',
  tb:'K . . . . . | . . . . . . | K . . . . . | . . . K . . | K . . . . . | . . . . . . | K . . . . . | K . . . . .',
  bg:'X . . . . . | . . . . . . | . . . X . . | . . . . . . | X . . . . . | . . . . . . | . . . X . . | X . . . . .'},
 B1:{fl:'D5*3 F5*2 D5 | C5*3 A4*3 | G4*2 C5 E5*3 | D5*6 | F5*3 D5*2 Bb4 | C5*2 A4 F4*3 | G4*2 Bb4 D5*3 | C#5*3 E5*3',
  tb:'K . . K . . | K . . K . . | K . . K . . | K . . K . k | K . . K . . | K . . K . . | K . . K . . | K . k K . k',
  bg:'X . . . . . | X . . . . . | X . . . . . | X . . . . . | X . . . . . | X . . . . . | X . . . . . | X . . X . .'},
 B2:{fl:'D5*3 F5*2 D5 | C5*3 A4*3 | G4*2 C5 E5*3 | D5*6 | G5*3 D5*2 Bb4 | C#5*2 E5 A5*3 | F5*2 E5 D5*3 | D5*6',
  tb:'K . . K . . | K . . K . . | K . . K . . | K . . K . k | K . . K . . | K . . K . . | K . . K . . | K . . . . .',
  bg:'X . . . . . | X . . . . . | X . . . . . | X . . . . . | X . . . . . | X . . . . . | X . . X . . | X . . . . .'}}}};
// ---- temas dos campos e das masmorras (10/12/2026): um por região, e a música continua igual ao passar de um campo a outro da mesma região ----
Object.assign(TEMAS,{
 // campos claros (floresta, estrada, encostas, planalto): "Trilha do Aventureiro"
 campos:{bpm:92,passo:3,ordem:['A','B'],arp:[0,1,2,3,2,1],bx:'balada',c:{A:['G','D','Em','C','G','D','C','D'],B:['Em','C','G','D','Em','C','D','G']},sec:{
  A:{fl:'D5*2 G5 B5*2 G5 | A5*3 F#5*3 | G5*2 E5 B4*2 E5 | E5*4 D5 C5 | B4*2 D5 G5*2 B5 | A5*2 F#5 D5*2 F#5 | E5*2 G5 C6*2 B5 | A5*6'},
  B:{fl:'B5*3 G5*2 E5 | E5*2 G5 C6*3 | B5*2 A5 G5*2 D5 | F#5*3 A5*3 | G5*2 F#5 E5*2 B4 | C5*2 E5 G5*3 | F#5*2 E5 D5*2 A4 | G4*6',
   tb:'K . . K . k | K . . K . k | K . . K . k | K . . K k k | K . . K . k | K . . K . k | K . . K . k | K . . K . .'}}},
 // terras sombrias (pântano, ruínas, covil): "Terras Sombrias"
 sombrio:{bpm:76,passo:3,ordem:['A','B'],arp:[0,'.',1,2,'.',1],bx:'longo',c:{A:['Dm','Dm','Bb','A','Dm','Gm','A','Dm'],B:['Gm','Dm','Bb','A','Gm','Dm','A','A']},sec:{
  A:{tp:'D4*3 A3*3 | F4*2 E4 D4*3 | F4*3 D4*3 | E4*4 C#4*2 | A4*3 F4*2 D4 | Bb4*2 A4 G4*3 | A4*2 G4 E4*3 | D4*6',
   tb:'K . . . . . | . . . K . . | K . . . . . | . . . K . k | K . . . . . | . . . K . . | K . . . . . | . . . K . k'},
  B:{sn:'Bb5*3 D6*3 | A5*3 F5*3 | D6*3 F5*3 | E5*3 C#6*3 | G5*2 Bb5 D6*3 | F5*2 E5 D5*3 | C#5*3 E5*3 | A5*6',
   tb:'K . . . . . | . . . K . . | K . . . . . | . . . K . k | K . . . . . | . . . K . . | K . . . . . | . . . K . k'}}},
 // dunas: "Areias Sem Fim"
 dunas:{bpm:88,passo:3,ordem:['A','B'],arp:[0,2,1,3,2,1],bx:'caravana',c:{A:['Am','Am','Bb','Am','Dm','Bb','E','Am'],B:['Dm','Am','Bb','Am','Dm','Bb','E','E']},sec:{
  A:{ld:'A4*2 Bb4 C5*2 A4 | E5*3 D5 C5 Bb4 | D5*2 C5 Bb4*2 A4 | A4*6 | F5*2 E5 D5*2 A4 | Bb4*2 C5 D5*3 | E5*2 D5 C5 B4 G#4 | A4*6',
   tb:'K . . K k . | K . . K k . | K . . K k . | K . . K k k | K . . K k . | K . . K k . | K . . K k . | K . . K k k'},
  B:{fl:'A5*3 F5*2 D5 | E5*3 C5*3 | D5*2 F5 Bb5*3 | A5*6 | F5*2 E5 D5*2 C5 | Bb4*2 D5 F5*3 | E5*2 F5 G#5*3 | E5*6',
   tb:'K . . K k . | K . . K k . | K . . K k . | K . . K k k | K . . K k . | K . . K k . | K . . K k . | K k k K k k'}}},
 // litoral: "Brisa da Costa"
 litoral:{bpm:96,passo:3,ordem:['A','B'],arp:[0,1,2,3,2,1],bx:'balada',c:{A:['Am','F','C','G','Am','F','G','Am'],B:['F','C','G','Am','F','C','G','G']},sec:{
  A:{fl:'E5*2 A5 C6*2 B5 | A5*3 F5*3 | G5*2 E5 C5*2 E5 | D5*4 B4*2 | C5*2 E5 A5*2 G5 | F5*2 E5 C5*2 A4 | B4*2 D5 G5*3 | A5*6'},
  B:{fl:'C6*3 A5*3 | G5*2 E5 C5*3 | D5*2 G5 B5*3 | A5*2 G5 E5*3 | F5*2 A5 C6*3 | E6*2 D6 C6*3 | B5*2 A5 G5*2 D5 | D5*6',
   tb:'K . k . . k | K . k . . k | K . k . . k | K . k . k k | K . k . . k | K . k . . k | K . k . . k | K . k K k k'}}},
 // neve: "Picos Brancos"
 neve:{bpm:64,passo:3,ordem:['A','B'],arp:[0,1,2,3,2,1],bx:'longo',c:{A:['Dm','Bb','F','C','Dm','Bb','C','C'],B:['Gm','Dm','Bb','C','Gm','Dm','A','Dm']},sec:{
  A:{sn:'A5*3 D6*3 | F5*3 D5*3 | C6*3 A5*3 | G5*6 | F5*2 E5 D5*3 | D5*2 F5 Bb5*3 | C6*3 G5*3 | E5*6'},
  B:{fl:'G5*3 Bb5*2 A5 | F5*3 D5*3 | D5*2 F5 Bb5*3 | C6*3 G5*3 | Bb5*2 A5 G5*3 | F5*2 E5 D5*3 | E5*2 C#5 A4*3 | D5*6'}}},
 // masmorras (cavernas, tumba, arquivo, mina, gruta): "Profundezas" (pouca melodia, coração batendo)
 masmorra:{bpm:60,passo:3,ordem:['A','B'],arp:[0,'.','.',2,'.','.'],bx:'longo',c:{A:['Am','Am','Bb','Am','Am','Am','Bb','E'],B:['Dm','Am','Bb','Am','Dm','Bb','E','Am']},sec:{
  A:{sn:'. . . . . . | . . . E6*3 | . . . . . . | . . . F5*3 | . . . . . . | . . . C6*3 | . . . . . . | . . . G#5*3',
   tb:'K . k . . . | K . k . . . | K . k . . . | K . k . . . | K . k . . . | K . k . . . | K . k . . . | K . k . . .'},
  B:{ld:'D4*3 F4*3 | E4*6 | F4*3 D4*3 | C4*2 B3 A3*3 | A4*3 F4*3 | D4*2 F4 Bb3*3 | G#3*3 B3*3 | A3*6',
   tb:'K . k . . . | K . k . . . | K . k . . . | K . k . . . | K . k . . . | K . k . . . | K . k . . . | K . k . . .'}}}});
// região de cada mapa de fora, pelo tema do chão; masmorras (cave ou escuras) pela região "masmorra"
const MUSG={0:'campos',1:'campos',5:'campos',2:'sombrio',3:'sombrio',4:'sombrio',11:'dunas',13:'litoral',14:'neve'};
for(const k in TEMAS){const T=TEMAS[k];for(const s in T.c){const S=T.sec[s],cs=T.c[s];S.hp=harpaDe(cs,T.arp);S.bx=baixoDe(cs,T.bx);S.pd=fundoDe(cs);}}
// volume de cada instrumento; MUSPC = os de percussão (sem nota)
const MUSV={fl:.30,hp:.34,bx:.42,tb:.32,pd:.075,ld:.40,sn:.16,tp:.22,bg:.10};
const MUSPC={tb:1,bg:1};
// ---- monta a lista de notas de um tema: ev[passo] = [[instrumento, notas, duração em passos, força]] ----
function faixa(txt){const out=[];for(const tk of txt.split(/\s+/)){if(!tk||tk==='|')continue;if(tk==='.'){out.push(null);continue;}
 const [n,d]=tk.split('*'),k=+d||1;out.push([n,k]);for(let i=1;i<k;i++)out.push(0);}return out;}
function montaTema(T){const ev=[];let base=0;for(const s of T.ordem){const S=T.sec[s];let len=0;
 for(const ins in S){const f=faixa(S[ins]);len=Math.max(len,f.length);f.forEach((x,i)=>{if(!x)return;(ev[base+i]=ev[base+i]||[]).push([ins,x[0],x[1]]);});}base+=len;}
 T.len=base;T.ev=ev;return T;}
for(const k in TEMAS)montaTema(TEMAS[k]);
function temaDe(id){const M=MAPS[id];if(!M)return null;const c=M.city||id;if(TEMAS[c])return c;if(M.interior)return null;
 const g=M.cave||M.dark?'masmorra':MUSG[M.theme];return g&&TEMAS[g]?g:null;}
// ---- instrumentos (ac = contexto de áudio, d = destino, t = início, f = frequência, du = duração em s, v = força) ----
// 09/12/2026, pedido do dono ("8bit demais"): cordas simuladas de verdade (Karplus-Strong: um ruído curto que ecoa
// num laço do tamanho da onda e vai perdendo o brilho, como uma corda beliscada), flauta com sopro, cordas de fundo.
const SOMC=new WeakMap();// cache por contexto: cordas já calculadas, forma de onda da flauta e ruído
function somC(ac){let c=SOMC.get(ac);if(!c){c={corda:{},ruido:null,onda:null};SOMC.set(ac,c);}return c;}
// corda beliscada: f = frequência, seg = duração do buffer, bri = brilho do belisco (0 a 1), t60 = tempo para sumir
function corda(ac,f,seg,bri,t60){const C=somC(ac),key=f.toFixed(2)+'/'+bri+'/'+t60;if(C.corda[key])return C.corda[key];
 const sr=ac.sampleRate,n=sr*seg|0,b=ac.createBuffer(1,n,sr),y=b.getChannelData(0),D=sr/f-.5,P=Math.ceil(D)+2,rho=Math.pow(.001,1/(sr*t60));
 let s=Math.round(f*7)|1;const r=()=>(s=(s*16807)%2147483647)/2147483647*2-1;
 const x=new Float32Array(P);let lp=0;for(let i=0;i<P;i++){lp+=(r()-lp)*bri;x[i]=lp;}// belisco: ruído, mais escuro com bri baixo
 const pk=Math.max(1,Math.round(D*.14));for(let i=P-1;i>=pk;i--)x[i]-=x[i-pk]*.9;// ponto do belisco (perto da ponta da corda)
 const rd=p=>{if(p<0)return 0;const i0=p|0,fr=p-i0;return y[i0]*(1-fr)+(y[i0+1]||0)*fr;};let pico=0;
 for(let i=0;i<n;i++){const v=(i<P?x[i]:0)+rho*.5*(rd(i-D)+rd(i-D-1));y[i]=v;const a=Math.abs(v);if(a>pico)pico=a;}
 const fim=Math.min(n,sr*.08|0);for(let i=0;i<n;i++){y[i]/=pico||1;if(i>n-fim)y[i]*=(n-i)/fim;}return C.corda[key]=b;}
function ruido(ac){const C=somC(ac);if(C.ruido)return C.ruido;const n=ac.sampleRate*2|0,b=ac.createBuffer(1,n,ac.sampleRate),x=b.getChannelData(0);
 let s=99;for(let i=0;i<n;i++)x[i]=(s=(s*16807)%2147483647)/2147483647*2-1;return C.ruido=b;}
function ondaFl(ac){const C=somC(ac);if(!C.onda){const re=new Float32Array([0,0,0,0,0,0]),im=new Float32Array([0,1,.42,.16,.07,.03]);C.onda=ac.createPeriodicWave(re,im);}return C.onda;}
const MUSP={fl:.18,hp:-.28,bx:0,tb:.1,pd:0,ld:.16,sn:.22,tp:-.12,bg:-.3};// posição de cada instrumento entre os dois lados
function saida(ac,d,ins){if(!ac.createStereoPanner||!MUSP[ins])return d;const p=ac.createStereoPanner();p.pan.value=MUSP[ins];p.connect(d);return p;}
function toca(ac,buf,t,ate,g,d){const b=ac.createBufferSource();b.buffer=buf;b.connect(g);g.connect(d);b.start(t);if(ate)b.stop(ate);}
const MUSI={
 // flauta de madeira: onda suave, entrada com sopro ("chiff"), sopro baixinho por baixo e vibrato que chega devagar
 fl(ac,d,t,f,du,v){d=saida(ac,d,'fl');const o=ac.createOscillator(),lf=ac.createOscillator(),lg=ac.createGain(),lp=ac.createBiquadFilter(),e=ac.createGain(),L=du+.12;
  o.setPeriodicWave(ondaFl(ac));o.frequency.setValueAtTime(f*.988,t);o.frequency.exponentialRampToValueAtTime(f,t+.06);
  lf.frequency.value=4.6+Math.random()*.6;lg.gain.setValueAtTime(0,t);lg.gain.setValueAtTime(0,t+Math.min(.22,du*.5));lg.gain.linearRampToValueAtTime(f*.0045,t+Math.min(.7,du));lf.connect(lg);lg.connect(o.frequency);
  lp.type='lowpass';lp.frequency.value=3800;e.gain.setValueAtTime(0,t);e.gain.linearRampToValueAtTime(v,t+.07);e.gain.linearRampToValueAtTime(v*.85,t+Math.max(.08,du*.6));e.gain.linearRampToValueAtTime(0,t+L);
  o.connect(lp);lp.connect(e);e.connect(d);o.start(t);lf.start(t);o.stop(t+L+.02);lf.stop(t+L+.02);
  const bp=ac.createBiquadFilter(),bg=ac.createGain();bp.type='bandpass';bp.frequency.value=f*1.6;bp.Q.value=1.4;bg.gain.setValueAtTime(0,t);bg.gain.linearRampToValueAtTime(v*.5,t+.03);bg.gain.linearRampToValueAtTime(v*.07,t+.12);bg.gain.linearRampToValueAtTime(0,t+L);
  const nb=ac.createBufferSource();nb.buffer=ruido(ac);nb.connect(bp);bp.connect(bg);bg.connect(d);nb.start(t,Math.random()*1.5);nb.stop(t+L+.02);},
 // harpa: corda beliscada que soa até sumir
 hp(ac,d,t,f,du,v){d=saida(ac,d,'hp');const g=ac.createGain(),lp=ac.createBiquadFilter();lp.type='lowpass';lp.frequency.value=5200;g.gain.value=v;g.connect(lp);lp.connect(d);
  toca(ac,corda(ac,f,2.6,.55,2.6),t,0,ac.createGain(),g);},
 // baixo de cordas (dedilhado grave, como um contrabaixo de taverna), abafado ao fim da nota
 bx(ac,d,t,f,du,v){d=saida(ac,d,'bx');const g=ac.createGain(),lp=ac.createBiquadFilter();lp.type='lowpass';lp.frequency.value=900;
  g.gain.setValueAtTime(v,t);g.gain.setValueAtTime(v,t+du);g.gain.linearRampToValueAtTime(0,t+du+.18);g.connect(lp);lp.connect(d);
  toca(ac,corda(ac,f,1.8,.3,1.6),t,t+du+.2,ac.createGain(),g);
  const o=ac.createOscillator(),og=ac.createGain();o.type='sine';o.frequency.value=f;og.gain.setValueAtTime(0,t);og.gain.linearRampToValueAtTime(v*.35,t+.02);og.gain.exponentialRampToValueAtTime(v*.08,t+du);og.gain.linearRampToValueAtTime(0,t+du+.18);
  o.connect(og);og.connect(d);o.start(t);o.stop(t+du+.2);},
 // cordas de fundo: acorde de serras levemente desafinadas, abafadas, que entram e saem devagar (f = lista de frequências)
 pd(ac,d,t,fs,du,v){d=saida(ac,d,'pd');const lp=ac.createBiquadFilter(),e=ac.createGain(),L=du+.9;lp.type='lowpass';lp.frequency.value=1150;lp.Q.value=.4;
  e.gain.setValueAtTime(0,t);e.gain.linearRampToValueAtTime(v,t+.55);e.gain.setValueAtTime(v,t+du);e.gain.linearRampToValueAtTime(0,t+L);lp.connect(e);e.connect(d);
  const k=1/fs.length;for(const f of fs)for(const c of[-7,6]){const o=ac.createOscillator(),og=ac.createGain();o.type='sawtooth';o.frequency.value=f;o.detune.value=c+Math.random()*3;og.gain.value=k*.5;o.connect(og);og.connect(lp);o.start(t);o.stop(t+L+.05);}},
 // alaúde (Sahrem): corda beliscada mais brilhante e curta, com um toque de caixa de madeira
 ld(ac,d,t,f,du,v){d=saida(ac,d,'ld');const g=ac.createGain(),bp=ac.createBiquadFilter(),lp=ac.createBiquadFilter();bp.type='peaking';bp.frequency.value=900;bp.gain.value=5;bp.Q.value=1;
  lp.type='lowpass';lp.frequency.value=4800;g.gain.setValueAtTime(v,t);g.gain.setValueAtTime(v,t+du);g.gain.linearRampToValueAtTime(0,t+du+.35);g.connect(bp);bp.connect(lp);lp.connect(d);
  toca(ac,corda(ac,f,1.6,.85,1.3),t,t+du+.4,ac.createGain(),g);},
 // sino de cristal (Arcádia): parciais de sino, que somem devagar
 sn(ac,d,t,f,du,v){d=saida(ac,d,'sn');for(const [m,a,L] of[[1,1,2.4],[2.76,.35,1.2],[5.4,.12,.6],[2,.2,1.8]]){const o=ac.createOscillator(),g=ac.createGain();o.type='sine';o.frequency.value=f*m;
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v*a,t+.004);g.gain.exponentialRampToValueAtTime(.0005,t+L);o.connect(g);g.connect(d);o.start(t);o.stop(t+L+.05);}},
 // trompa (Altaforja): metal macio, que abre o som ao entrar e tem um vibrato lento
 tp(ac,d,t,f,du,v){d=saida(ac,d,'tp');const lp=ac.createBiquadFilter(),e=ac.createGain(),L=du+.25,lf=ac.createOscillator(),lg=ac.createGain();lp.type='lowpass';lp.Q.value=.8;
  lp.frequency.setValueAtTime(350,t);lp.frequency.linearRampToValueAtTime(1500,t+.18);lp.frequency.linearRampToValueAtTime(1100,t+Math.max(.2,du));
  e.gain.setValueAtTime(0,t);e.gain.linearRampToValueAtTime(v,t+.12);e.gain.setValueAtTime(v,t+du);e.gain.linearRampToValueAtTime(0,t+L);lp.connect(e);e.connect(d);
  lf.frequency.value=4.2;lg.gain.setValueAtTime(0,t);lg.gain.linearRampToValueAtTime(f*.004,t+Math.min(.8,du));lf.connect(lg);lf.start(t);lf.stop(t+L+.05);
  for(const [ty,c,a] of[['sawtooth',-4,.5],['sawtooth',5,.5],['triangle',0,.6]]){const o=ac.createOscillator(),g=ac.createGain();o.type=ty;o.frequency.value=f;o.detune.value=c;lg.connect(o.frequency);g.gain.value=a;o.connect(g);g.connect(lp);o.start(t);o.stop(t+L+.05);}},
 // bigorna (Altaforja): martelada metálica que tine
 bg(ac,d,t,n,du,v){d=saida(ac,d,'bg');for(const [f,a,L] of[[1180,1,1.1],[2870,.6,.7],[4130,.35,.4],[6200,.2,.25]]){const o=ac.createOscillator(),g=ac.createGain();o.type='sine';o.frequency.value=f;
  g.gain.setValueAtTime(v*a,t);g.gain.exponentialRampToValueAtTime(.0005,t+L);o.connect(g);g.connect(d);o.start(t);o.stop(t+L+.05);}
  const nb=ac.createBufferSource(),hp=ac.createBiquadFilter(),ng=ac.createGain();nb.buffer=ruido(ac);hp.type='highpass';hp.frequency.value=2500;ng.gain.setValueAtTime(v*.8,t);ng.gain.exponentialRampToValueAtTime(.001,t+.05);
  nb.connect(hp);hp.connect(ng);ng.connect(d);nb.start(t,Math.random()*1.5);nb.stop(t+.06);},
 // tambor de pele (bodhrán): batida grave com pele e um toque leve na borda
 tb(ac,d,t,n,du,v){d=saida(ac,d,'tb');const forte=n==='K',vv=v*(forte?1:.4);
  const o=ac.createOscillator(),g=ac.createGain();o.type='sine';o.frequency.setValueAtTime(forte?115:210,t);o.frequency.exponentialRampToValueAtTime(forte?58:120,t+.18);
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vv,t+.004);g.gain.exponentialRampToValueAtTime(.001,t+(forte?.45:.16));o.connect(g);g.connect(d);o.start(t);o.stop(t+.5);
  const nb=ac.createBufferSource(),f2=ac.createBiquadFilter(),ng=ac.createGain();nb.buffer=ruido(ac);f2.type=forte?'lowpass':'bandpass';f2.frequency.value=forte?500:1400;f2.Q.value=forte?.7:1.2;
  ng.gain.setValueAtTime(vv*(forte?.5:.6),t);ng.gain.exponentialRampToValueAtTime(.001,t+(forte?.12:.07));nb.connect(f2);f2.connect(ng);ng.connect(d);nb.start(t,Math.random()*1.5);nb.stop(t+.15);}};
// sala: eco de ~2,8 s que vai escurecendo, com um respiro de 25 ms antes
function eco(ac){const c=ac.createConvolver(),sr=ac.sampleRate,n=sr*2.8|0,pre=sr*.025|0,b=ac.createBuffer(2,n,sr);
 for(let ch=0;ch<2;ch++){let s=7+ch*13;const r=()=>(s=(s*16807)%2147483647)/2147483647*2-1,x=b.getChannelData(ch);let lp=0;
  for(let i=pre;i<n;i++){const q=(i-pre)/(n-pre);lp+=(r()-lp)*(.9-.75*q);x[i]=lp*Math.pow(1-q,2.4)*(i<pre+sr*.01?(i-pre)/(sr*.01):1);}}c.buffer=b;return c;}
// toca o passo i do tema T no instante t (usado ao vivo e pela prévia)
function tocaPasso(ac,d,T,i,t){const sp=60/T.bpm/T.passo,evs=T.ev[i%T.len];if(!evs)return;
 for(const [ins,n,k] of evs){const v=MUSV[ins]*(.88+Math.random()*.24);if(MUSPC[ins]){MUSI[ins](ac,d,t,n,sp,v);continue;}const tt=t+Math.random()*.012;// um tiquinho fora do tempo, como gente tocando
  if(ins==='pd'){const fs=n.split('+').map(nFreq).filter(x=>x);if(fs.length)MUSI.pd(ac,d,tt,fs,k*sp,v);}else{const f=nFreq(n);if(f)MUSI[ins](ac,d,tt,f,k*sp*.95,v);}}}
// liga as saídas: tudo → mistura (com eco) → volume do tema (para trocar de música) → volume geral
function mesa(ac,out){const mix=ac.createGain(),ec=eco(ac),wet=ac.createGain(),cp=ac.createDynamicsCompressor();cp.threshold.value=-20;cp.ratio.value=3;cp.attack.value=.02;cp.release.value=.3;
 cp.connect(out);wet.gain.value=.34;mix.connect(cp);mix.connect(ec);ec.connect(wet);wet.connect(cp);return mix;}
// ---- ao vivo ----
const MUS={ac:null,master:null,tocando:null,ger:null,mix:null,passo:0,prox:0,tm:0};
function somVol(){return SOM.on?SOM.vol*.55:0;}
function somCria(){if(MUS.ac)return true;const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;
 try{MUS.ac=new AC();MUS.master=MUS.ac.createGain();MUS.master.gain.value=somVol();MUS.master.connect(MUS.ac.destination);}catch(e){MUS.ac=null;return false;}
 MUS.tm=setInterval(somTick,40);return true;}
function somTick(){const ac=MUS.ac;if(!ac||!MUS.tocando||ac.state!=='running')return;const T=TEMAS[MUS.tocando],sp=60/T.bpm/T.passo;
 if(MUS.prox<ac.currentTime)MUS.prox=ac.currentTime+.05;while(MUS.prox<ac.currentTime+.2){tocaPasso(ac,MUS.mix,T,MUS.passo,MUS.prox);MUS.passo=(MUS.passo+1)%T.len;MUS.prox+=sp;}}
// troca a música para o tema k (ou silêncio), sumindo a antiga em 1,5 s
function somTema(k){if(!MUS.ac){MUS.quer=k;return;}if(k===MUS.tocando)return;const ac=MUS.ac,t=ac.currentTime;
 if(MUS.ger){const g=MUS.ger;g.gain.cancelScheduledValues(t);g.gain.setValueAtTime(g.gain.value,t);g.gain.linearRampToValueAtTime(0,t+1.5);setTimeout(()=>g.disconnect(),1700);}
 MUS.tocando=k;MUS.ger=null;if(!k)return;const g=ac.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(1,t+2);g.connect(MUS.master);
 MUS.ger=g;MUS.mix=mesa(ac,g);MUS.passo=0;MUS.prox=t+.1;}
function somMapa(){const k=P&&!P.dead?temaDe(CUR):null;MUS.quer=k;if(MUS.ac)somTema(k);}
function somToque(){if(!SOM.on||!somCria())return;if(MUS.ac.state==='suspended')MUS.ac.resume();somTema(MUS.quer===undefined?temaDe(CUR):MUS.quer);}
function somSalva(){try{localStorage.setItem(SOMKEY,JSON.stringify({on:SOM.on,vol:SOM.vol}));}catch(e){}}
function setSom(on){SOM.on=on;somSalva();if(on)somToque();if(MUS.ac){const t=MUS.ac.currentTime;MUS.master.gain.cancelScheduledValues(t);MUS.master.gain.setValueAtTime(MUS.master.gain.value,t);MUS.master.gain.linearRampToValueAtTime(somVol(),t+.3);}somBtns();}
function setSomVol(v){SOM.vol=clamp(v,0,1);somSalva();if(MUS.ac)MUS.master.gain.setTargetAtTime(somVol(),MUS.ac.currentTime,.05);somBtns();}
function somBtns(){document.querySelectorAll('[data-som]').forEach(b=>b.classList.toggle('on',(b.dataset.som==='on')===SOM.on));const sb=$('somBtn');if(sb)sb.firstChild.textContent=SOM.on?'🔊':'🔇';
 const r=$('somVol');if(r)r.value=Math.round(SOM.vol*100);}
document.querySelectorAll('[data-som]').forEach(b=>b.onclick=()=>setSom(b.dataset.som==='on'));
if($('somVol'))$('somVol').oninput=e=>setSomVol(e.target.value/100);
if($('somBtn'))$('somBtn').onclick=()=>setSom(!SOM.on);
somBtns();
if(!/[?&]teste\b/.test(location.search)){addEventListener('pointerdown',somToque);addEventListener('keydown',somToque);}
document.addEventListener('visibilitychange',()=>{if(!MUS.ac)return;if(document.hidden)MUS.ac.suspend();else if(SOM.on)MUS.ac.resume();});
// a troca de mapa avisa a música
{const sw=switchMapNow;switchMapNow=function(id,from){const r=sw.apply(this,arguments);somMapa();return r;};}
// ---- prévia: grava os segundos pedidos do tema num OfflineAudioContext (usado pelo teste e para gerar o arquivo de prévia) ----
function somGrava(k,seg,sr=44100){const T=TEMAS[k],ac=new OfflineAudioContext(2,sr*seg|0,sr),out=ac.createGain();out.gain.value=.55;out.connect(ac.destination);
 const mix=mesa(ac,out),sp=60/T.bpm/T.passo;for(let i=0,t=.05;t<seg-.1;i++,t+=sp)tocaPasso(ac,mix,T,i,t);return ac.startRendering();}

/** The places a reader can be and what can be reached from there. Plain data: the pictures for devices without 3D use it too. */
export interface Spot { id: string; name: string; say: string; up?: string; kind: 'plek' | 'prent' | 'kaart' | 'boek'; to: string[]; eye?: number[]; aim?: number[]; fly?: number[]; fov?: number; night?: number; dusk?: number; plain?: number; close?: boolean; /** for a tall screen */ tall?: { eye: number[]; aim: number[]; fov: number } }
export const FRIEND_PREVIEW = typeof location!=='undefined' && new URLSearchParams(location.search).get('vrienden')==='proef';
const PLACES = ['kamp', 'spar', 'heelal', 'koningsboom', 'borealis', 'telios', 'berg-en-dal', 'runevaar', 'moeras', 'grus', 'sculptor', 'eloria', 'tualu'];
const plek = (id: string, name: string, say: string, eye: number[], aim: number[], fly: number[], hour: { night?: number; dusk?: number; plain?: number; close?: boolean; tall?: Spot['tall'] } = {}, to: string[] = [], fov = 50): Spot => ({ id, name, say, up: 'wereld', kind: 'plek', eye, aim, fly, to, fov, ...hour });
const prent = (id: string, name: string, up: string, say: string): Spot => ({ id, name, say, up, kind: 'prent', to: [] });
/** eye and aim: where one stands and looks; fly: where the butterfly of this place hovers, seen from above, and how far the place reaches around it */
export const SPOTS: Spot[] = [
  { id: 'kamp', name: 'Kamp Otterstroom', say: 'Hoor je het bruisende water? Misschien duikt Otis zo tussen de rotsen op.', kind: 'plek', to: ['boek', 'otis', 'wereld', 'vrienden', 'kaart'], fly: [-25, 8.5, 22, 9] },
  { id: 'wereld', name: 'De hele wereld', say: 'Achter elke gouden vlinder wacht een nieuwe plek. Welke volg jij?', up: 'kamp', kind: 'plek', to: PLACES },
  plek('spar', 'Spar van Uliya', 'Tussen de takken gloeit een warm licht. Kijk omhoog, daar woont Uliya.', [-5, 6, 15.5], [-16, 6.6, 1.7], [-16.3, 21, 1.8, 6], { close: true }, ['uliya']),
  plek('koningsboom', 'Koningsboom', 'Onder de brede kroon van de Koningsboom is het even stil. Kijk eens hoe ver de takken reiken.', [6.4, 4.7, 15], [9.3, 4.1, -6], [11.4, 14, -5.7, 7], { close: true }, ['lio']),
  plek('borealis', 'Vlaktes van Borealis', 'De laatste zonnestralen raken het gras terwijl de sterren verschijnen. Kun jij de Melkweg vinden?', [17.621, 1.921, 1.641], [12.746, 4.532, -38.06], [17, 5, -18, 9], { night: 1, plain: 1, close: true, tall: { eye: [17.18, 1.95, 2.11], aim: [7.2, 6.0, -36.8], fov: 64 } }, ['heelal'], 50),
  {...plek('heelal','Het heelal','Kijk tussen de sterren. Draai rustig om je heen en volg de lichte band van de Melkweg.',[17.621,2.4,1.641],[14.5,35,-20],[17,70,-18,0],{night:1,plain:1,close:true},[],64),up:'borealis',to:['borealis']},
  plek('telios', 'Telios', 'De aarde gloeit rood aan de voet van Telios. Blijf op afstand en volg de stroom van lava met je ogen.', [32, 15, 44], [48, 7, 17], [48.6, 17, 16.8, 15]),
  plek('berg-en-dal', 'Berg en Dal', 'Hoog tussen de bergen schittert het water. Waar zal het naartoe stromen?', [52, 20, -12], [68, 10, -50], [66, 23, -38, 20]),
  plek('runevaar', 'Runevaar', 'Tussen de rode rotswanden klinkt de stilte. Boven het ravijn lichten de eerste sterren op.', [13, 9, -36], [18, 5, -62], [18, 12, -61, 20], { night: .84 }),
  plek('moeras', 'Vergeten Moeras', 'Op het donkere water liggen spiegelingen. Durf jij verder te kijken, tussen de kromme bomen?', [-9, 5.5, -22], [-11, 1.5, -38], [-10.8, 9, -36.4, 11]),
  plek('grus', 'Rotsbogen van Grus', 'Door het gat in de rotsen zie je licht. Wat zou er achter die stenen bogen liggen?', [-40, 7, -19], [-45, 4.5, -37], [-44.5, 14, -34.6, 8], { close: true }),
  plek('sculptor', 'Gletsjer van Sculptor', 'Sneeuw ligt op de bergkammen. Kijk waar de witte sneeuw overgaat in donkere rotsen.', [-57, 13, -25], [-54, 6, -50], [-56, 18, -52, 15]),
  plek('eloria', 'Nevelwouden van Eloria', 'De mist schuift tussen de boomtoppen. Welke boom verdwijnt als eerste uit het zicht?', [-50, 17, -58], [-62, 7, -90], [-62, 16, -82, 20]),
  plek('tualu', 'Tualu', 'Golven rollen het warme zand op. Tussen de schelpen glinstert het laatste licht van de zon.', [-39.23, 0.849, 23.01], [-50.255, 0.178, 61.46], [-49.4, 10, 42.3, 8], { dusk: 1, tall: { eye: [-38.82, 1.02, 21.57], aim: [-51.0, -2.2, 59.69], fov: 76 } }, ['stoffel']),
  {...prent('vrienden', 'De vier vrienden', 'kamp', 'Vier vrienden, vier verschillende werelden. Toch kijken ze allemaal naar dezelfde gouden vlinder.'),to:['otis','uliya','lio','stoffel']},
  {...prent('stoffel','Stoffel','tualu','Stoffel draagt een bijzonder schild. Herken jij de zon en de acht planeten?'),dusk:1},
  prent('otis', 'Otis', 'kamp', 'Otis is dol op water en heeft zijn lievelingssteen altijd dichtbij. Waar zou hij vandaag naartoe willen zwemmen?'),
  prent('uliya', 'Uliya', 'spar', 'Tussen de veren draagt Uliya een roze bloem. Ze kijkt aandachtig om zich heen. Wat zie jij dat zij misschien ook ziet?'),
  {...prent('lio', 'Lio', 'koningsboom', 'Lio kijkt naar de sterren. Daarboven lijkt de wereld opeens veel groter. Welke ster zou jij kiezen?'),to:['heelal']},
  { id: 'kaart', name: 'De kaart', say: '', up: 'kamp', kind: 'kaart', to: [] },
  { id: 'boek', name: 'Het prentenboek', say: '', up: 'kamp', kind: 'boek', to: [] },
];
export const spot = (id: string) => SPOTS.find(s => s.id === id);

// The menu is a direct route from every resting scene; butterflies remain local.
export const menuPlaces=(id:string)=>[...new Set(['boek','vrienden','otis','uliya','lio','stoffel','wereld',...PLACES,'kaart'])].filter(x=>x!==id);

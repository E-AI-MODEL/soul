/** The places a reader can be and what can be reached from there. Plain data: the pictures for devices without 3D use it too. */
export interface Spot { id: string; name: string; say: string; up?: string; kind: 'plek' | 'prent' | 'kaart' | 'boek'; to: string[]; eye?: number[]; aim?: number[]; fly?: number[]; fov?: number; night?: number; dusk?: number; plain?: number; close?: boolean; /** for a tall screen */ tall?: { eye: number[]; aim: number[]; fov: number } }
const PLACES = ['kamp', 'spar', 'koningsboom', 'borealis', 'telios', 'berg-en-dal', 'runevaar', 'moeras', 'grus', 'sculptor', 'eloria', 'tualu'];
const plek = (id: string, name: string, say: string, eye: number[], aim: number[], fly: number[], hour: { night?: number; dusk?: number; plain?: number; close?: boolean; tall?: Spot['tall'] } = {}, to: string[] = [], fov = 50): Spot => ({ id, name, say, up: 'wereld', kind: 'plek', eye, aim, fly, to, fov, ...hour });
const prent = (id: string, name: string, up: string, say: string): Spot => ({ id, name, say, up, kind: 'prent', to: [] });
/** eye and aim: where one stands and looks; fly: where the butterfly of this place hovers, seen from above, and how far the place reaches around it */
export const SPOTS: Spot[] = [
  { id: 'kamp', name: 'Kamp Otterstroom', say: 'Hier spelen de otters in het water.', kind: 'plek', to: ['boek', 'vrienden', 'otis', 'kaart', 'wereld'], fly: [-25, 8.5, 22, 9] },
  { id: 'wereld', name: 'De hele wereld', say: 'Dit is de wereld van SOUL. Waar vlieg je heen?', up: 'kamp', kind: 'plek', to: PLACES },
  plek('spar', 'Spar van Uliya', 'Hoog in de boom brandt licht. Hier woont Uliya.', [-5, 6, 15.5], [-16, 6.6, 1.7], [-16.3, 21, 1.8, 6], { close: true }, ['uliya']),
  plek('koningsboom', 'Koningsboom', 'Een grote boom staat midden in de vlakte, vlak bij de rivier.', [6.4, 4.7, 15], [9.3, 4.1, -6], [11.4, 14, -5.7, 7], { close: true }, ['lio']),
  plek('borealis', 'Vlaktes van Borealis', 'Hier is alles open en wijd. Kijk omhoog: daar is de Melkweg.', [17.621, 1.921, 1.641], [12.746, 4.532, -38.06], [17, 5, -18, 9], { night: 1, plain: 1, close: true, tall: { eye: [17.18, 1.95, 2.11], aim: [7.2, 6.0, -36.8], fov: 64 } }, [], 50),
  plek('telios', 'Telios', 'Een vulkaan die rookt. Kijk hoe de lava naar beneden stroomt.', [32, 15, 44], [48, 7, 17], [48.6, 17, 16.8, 15]),
  plek('berg-en-dal', 'Berg en Dal', 'Tussen de bergen liggen meren. Volg het water maar naar beneden.', [52, 20, -12], [68, 10, -50], [66, 23, -38, 20]),
  plek('runevaar', 'Runevaar', 'Diepe, rode ravijnen. Boven de rotsen staan de sterren.', [13, 9, -36], [18, 5, -62], [18, 12, -61, 20], { night: .84 }),
  plek('moeras', 'Vergeten Moeras', 'Het is stil in het moeras. De bomen zijn kaal.', [-9, 5.5, -22], [-11, 1.5, -38], [-10.8, 9, -36.4, 11]),
  plek('grus', 'Rotsbogen van Grus', 'Een boog van steen tussen de bergen. Wat ligt er aan de andere kant?', [-40, 7, -19], [-45, 4.5, -37], [-44.5, 14, -34.6, 8], { close: true }),
  plek('sculptor', 'Gletsjer van Sculptor', 'Witte toppen van ijs en sneeuw. Brr, wat een kou.', [-57, 13, -25], [-54, 6, -50], [-56, 18, -52, 15]),
  plek('eloria', 'Nevelwouden van Eloria', 'Mist hangt tussen de bomen. Hoe ver kun je kijken?', [-50, 17, -58], [-62, 7, -90], [-62, 16, -82, 20]),
  plek('tualu', 'Tualu', 'De zon gaat onder bij het eiland. Hoeveel schelpen zie je in het zand?', [-39.23, 0.849, 23.01], [-50.255, 0.178, 61.46], [-49.4, 10, 42.3, 8], { dusk: 1, tall: { eye: [-38.82, 1.02, 21.57], aim: [-51.0, -2.2, 59.69], fov: 76 } }),
  prent('vrienden', 'De vier vrienden', 'kamp', 'Stoffel, Otis, Uliya en Lio kijken naar een gouden vlinder.'),
  prent('otis', 'Otis', 'kamp', 'Otis is een otter. Hij springt het liefst meteen in het water.'),
  prent('uliya', 'Uliya', 'spar', 'Uliya is de kleine uil met de roze bloem.'),
  prent('lio', 'Lio', 'koningsboom', 'Lio is een jonge leeuw. Hij kijkt graag naar de sterren.'),
  { id: 'kaart', name: 'De kaart', say: '', up: 'kamp', kind: 'kaart', to: [] },
  { id: 'boek', name: 'Het prentenboek', say: '', up: 'kamp', kind: 'boek', to: [] },
];
export const spot = (id: string) => SPOTS.find(s => s.id === id);

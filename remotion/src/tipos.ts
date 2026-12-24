// Formato de la edicion que genera Antigravity para cada video.
// Todos los tiempos de salida ("t") estan en segundos del VIDEO FINAL.

export type Corte = {inicio: number; fin: number}; // rango en el video ORIGINAL

export type Zoom = {
  t: number;
  dur: number;
  x: number; // centro del zoom 0..1 (relativo al ancho)
  y: number; // 0..1 (relativo al alto)
  escala: number; // 1.5 = 150%
};

export type Palabra = {w: string; t: number; fin: number};

export type Capitulo = {t: number; titulo: string; dur?: number};

export type Meme = {
  t: number;
  tipo: 'sfx' | 'imagen' | 'clip';
  archivo: string; // ruta dentro de remotion/public (ej: memes/sfx/vine_boom.mp3)
  dur?: number;
  volumen?: number;
  posicion?: 'centro' | 'esquina' | 'pantalla';
  croma?: boolean; // clip con pantalla verde
};

export type Callout = {
  t: number;
  dur: number;
  x: number; y: number; w: number; h: number; // 0..1
  texto?: string;
};

export type Edicion = {
  fuente: string; // ruta dentro de remotion/public (ej: grabaciones/video.mp4)
  anchoFuente: number;
  altoFuente: number;
  fps: number;
  cortes: Corte[];
  zooms: Zoom[];
  palabras: Palabra[];
  capitulos: Capitulo[];
  memes: Meme[];
  callouts: Callout[];
  intro: boolean;
  outro: boolean;
  // Solo Shorts: zona del video original que se muestra en vertical (0..1)
  encuadreShort?: {x: number; y: number};
};

export const INTRO_SEG = 2;
export const OUTRO_SEG = 5;

export const duracionCortes = (e: Edicion) =>
  e.cortes.reduce((acc, c) => acc + (c.fin - c.inicio), 0);

export const duracionTotal = (e: Edicion) =>
  duracionCortes(e) + (e.intro ? INTRO_SEG : 0) + (e.outro ? OUTRO_SEG : 0);

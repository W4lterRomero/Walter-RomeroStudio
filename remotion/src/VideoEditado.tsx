import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {loadFont as loadRajdhani} from '@remotion/google-fonts/Rajdhani';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {brand} from './brand';
import {Edicion, INTRO_SEG, OUTRO_SEG, duracionCortes} from './tipos';

const {fontFamily: titulo} = loadRajdhani('normal', {weights: ['600', '700']});
const {fontFamily: texto} = loadInter('normal', {weights: ['600', '800']});
const C = brand.colores;

/* ---------- Video con cortes + zoom ---------- */
const Grabacion: React.FC<{e: Edicion; vertical: boolean}> = ({e, vertical}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = frame / fps;

  // zoom activo (con entrada/salida suave)
  let escala = 1, cx = 0.5, cy = 0.5;
  for (const z of e.zooms) {
    if (t >= z.t && t <= z.t + z.dur) {
      const ent = Math.min(0.4, z.dur / 3);
      const k = interpolate(t, [z.t, z.t + ent, z.t + z.dur - ent, z.t + z.dur], [0, 1, 1, 0], {
        extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
      });
      const eased = k * k * (3 - 2 * k);
      escala = 1 + (z.escala - 1) * eased;
      cx = 0.5 + (z.x - 0.5) * eased;
      cy = 0.5 + (z.y - 0.5) * eased;
    }
  }

  // En vertical, el video se escala para llenar el alto y se encuadra
  const base = vertical ? height / e.altoFuente : width / e.anchoFuente;
  const vw = e.anchoFuente * base;
  const vh = e.altoFuente * base;
  const enc = vertical ? e.encuadreShort?.x ?? 0.5 : 0.5;
  const offX = vertical ? width / 2 - vw * enc : 0;

  let acc = 0;
  return (
    <AbsoluteFill style={{backgroundColor: C.fondo, overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute', left: offX, top: (height - vh) / 2, width: vw, height: vh,
          transform: `scale(${escala})`,
          transformOrigin: `${cx * 100}% ${cy * 100}%`,
        }}
      >
        {e.cortes.map((c, i) => {
          const desde = Math.round(acc * fps);
          const dur = Math.max(1, Math.round((c.fin - c.inicio) * fps));
          acc += c.fin - c.inicio;
          return (
            <Sequence key={i} from={desde} durationInFrames={dur} layout="none">
              <OffthreadVideo
                src={staticFile(e.fuente)}
                startFrom={Math.round(c.inicio * fps)}
                style={{width: '100%', height: '100%'}}
              />
            </Sequence>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Subtitulos dinamicos ---------- */
const Subtitulos: React.FC<{e: Edicion; vertical: boolean}> = ({e, vertical}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const POR_LINEA = vertical ? 3 : 7;

  const idx = e.palabras.findIndex((p) => t >= p.t && t < p.fin + 0.25);
  if (idx < 0) return null;
  const inicio = Math.floor(idx / POR_LINEA) * POR_LINEA;
  const grupo = e.palabras.slice(inicio, inicio + POR_LINEA);

  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: vertical ? 520 : 70}}>
      <div style={{
        fontFamily: texto, fontWeight: 800, fontSize: vertical ? 78 : 50, textAlign: 'center',
        maxWidth: '86%', lineHeight: 1.15, textTransform: vertical ? 'uppercase' : 'none',
        background: vertical ? 'transparent' : 'rgba(10,11,18,0.72)', padding: vertical ? 0 : '10px 22px',
        borderRadius: 14, borderBottom: vertical ? 'none' : `3px solid ${C.dorado}`,
      }}>
        {grupo.map((p, i) => {
          const activa = t >= p.t && t < p.fin + 0.05;
          return (
            <span key={i} style={{
              color: activa ? C.cian : C.texto,
              textShadow: `0 4px 14px ${C.sombra}${vertical ? ', 0 0 4px #000, 0 0 4px #000' : ''}`,
              marginRight: '0.28em', display: 'inline-block',
              transform: activa ? 'scale(1.08)' : 'scale(1)',
            }}>{p.w}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Titulo de capitulo ---------- */
const Capitulo: React.FC<{titulo: string; vertical: boolean}> = ({titulo: tit, vertical}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const ent = spring({frame, fps, config: {damping: 18}});
  const sal = interpolate(frame, [durationInFrames - 10, durationInFrames], [1, 0], {extrapolateLeft: 'clamp'});
  return (
    <AbsoluteFill style={{justifyContent: vertical ? 'flex-start' : 'flex-start', alignItems: 'flex-start', padding: vertical ? '220px 60px' : 60}}>
      <div style={{
        opacity: sal, transform: `translateX(${(1 - ent) * -120}%)`,
        display: 'flex', alignItems: 'stretch', boxShadow: `0 10px 30px ${C.sombra}`,
      }}>
        <div style={{width: 10, background: C.cian}} />
        <div style={{
          background: C.fondo, color: C.dorado, fontFamily: titulo, fontWeight: 700,
          fontSize: vertical ? 64 : 46, padding: '12px 28px', letterSpacing: 1.5, textTransform: 'uppercase',
          border: `2px solid ${C.dorado}`, borderLeft: 'none',
        }}>{tit}</div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Callout (recuadro de resaltado) ---------- */
const CalloutBox: React.FC<{x: number; y: number; w: number; h: number; texto?: string}> = (c) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 14}});
  return (
    <AbsoluteFill>
      <div style={{
        position: 'absolute', left: `${c.x * 100}%`, top: `${c.y * 100}%`, width: `${c.w * 100}%`, height: `${c.h * 100}%`,
        border: `5px solid ${C.cian}`, borderRadius: 12, boxShadow: `0 0 24px ${C.cian}`,
        transform: `scale(${0.8 + 0.2 * s})`, opacity: s,
      }} />
      {c.texto && (
        <div style={{
          position: 'absolute', left: `${c.x * 100}%`, top: `calc(${(c.y + c.h) * 100}% + 12px)`,
          background: C.dorado, color: C.fondo, fontFamily: titulo, fontWeight: 700, fontSize: 36,
          padding: '4px 16px', borderRadius: 8, opacity: s,
        }}>{c.texto}</div>
      )}
    </AbsoluteFill>
  );
};

/* ---------- Meme ---------- */
const MemeCapa: React.FC<{m: Edicion['memes'][number]}> = ({m}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 10, stiffness: 180}});
  if (m.tipo === 'sfx') return <Audio src={staticFile(m.archivo)} volume={m.volumen ?? 0.8} />;

  const pos: React.CSSProperties =
    m.posicion === 'pantalla' ? {inset: 0, width: '100%', height: '100%'}
      : m.posicion === 'esquina' ? {right: '4%', bottom: '14%', width: '30%'}
      : {left: '25%', top: '20%', width: '50%'};
  const estilo: React.CSSProperties = {
    position: 'absolute', ...pos, objectFit: 'contain',
    transform: `scale(${m.posicion === 'pantalla' ? 1 : pop})`,
    filter: `drop-shadow(0 10px 30px ${C.sombra})`,
  };
  if (m.tipo === 'imagen') return <AbsoluteFill><Img src={staticFile(m.archivo)} style={estilo} /></AbsoluteFill>;
  return (
    <AbsoluteFill>
      <OffthreadVideo
        src={staticFile(m.archivo)}
        volume={m.volumen ?? 0.9}
        transparent={!!m.croma}
        style={estilo}
      />
    </AbsoluteFill>
  );
};

/* ---------- Intro / Outro ---------- */
const Intro: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 12}});
  const brillo = interpolate(frame, [10, 40], [-100, 200], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: C.fondo, justifyContent: 'center', alignItems: 'center', gap: 24}}>
      <Img src={staticFile(brand.logo)} style={{width: 280, borderRadius: '50%', transform: `scale(${s})`, boxShadow: `0 0 60px ${C.cian}55`}} />
      <div style={{
        fontFamily: titulo, fontWeight: 700, fontSize: 84, letterSpacing: 6, textTransform: 'uppercase',
        backgroundImage: `linear-gradient(100deg, ${C.dorado} ${brillo - 30}%, #fff ${brillo}%, ${C.dorado} ${brillo + 30}%)`,
        WebkitBackgroundClip: 'text', color: 'transparent', opacity: s,
      }}>{brand.nombre}</div>
    </AbsoluteFill>
  );
};

const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 14}});
  return (
    <AbsoluteFill style={{background: C.fondo, justifyContent: 'center', alignItems: 'center', gap: 30}}>
      <Img src={staticFile(brand.logo)} style={{width: 200, borderRadius: '50%', opacity: s}} />
      <div style={{fontFamily: titulo, fontWeight: 700, fontSize: 70, color: C.dorado, textTransform: 'uppercase', transform: `translateY(${(1 - s) * 40}px)`}}>
        Gracias por ver
      </div>
      <div style={{
        fontFamily: texto, fontWeight: 800, fontSize: 40, color: C.fondo, background: C.cian,
        padding: '14px 40px', borderRadius: 12, transform: `scale(${s})`,
      }}>SUSCRÍBETE</div>
    </AbsoluteFill>
  );
};

/* ---------- Composicion principal ---------- */
export const VideoEditado: React.FC<{edicion: Edicion; vertical: boolean}> = ({edicion: e, vertical}) => {
  const {fps} = useVideoConfig();
  const f = (s: number) => Math.round(s * fps);
  const off = e.intro ? INTRO_SEG : 0;
  const cuerpo = duracionCortes(e);

  return (
    <AbsoluteFill style={{background: C.fondo}}>
      {e.intro && <Sequence durationInFrames={f(INTRO_SEG)}><Intro /></Sequence>}

      <Sequence from={f(off)} durationInFrames={f(cuerpo)}>
        <Grabacion e={e} vertical={vertical} />
        {e.callouts.map((c, i) => (
          <Sequence key={`c${i}`} from={f(c.t)} durationInFrames={f(c.dur)}><CalloutBox {...c} /></Sequence>
        ))}
        <Subtitulos e={e} vertical={vertical} />
        {e.capitulos.map((c, i) => (
          <Sequence key={`k${i}`} from={f(c.t)} durationInFrames={f(c.dur ?? 3)}><Capitulo titulo={c.titulo} vertical={vertical} /></Sequence>
        ))}
        {e.memes.map((m, i) => (
          <Sequence key={`m${i}`} from={f(m.t)} durationInFrames={f(m.dur ?? 2)}><MemeCapa m={m} /></Sequence>
        ))}
        {!vertical && (
          <Img src={staticFile(brand.logo)} style={{position: 'absolute', right: 30, top: 30, width: 70, borderRadius: '50%', opacity: 0.55}} />
        )}
      </Sequence>

      {e.outro && <Sequence from={f(off + cuerpo)} durationInFrames={f(OUTRO_SEG)}><Outro /></Sequence>}
    </AbsoluteFill>
  );
};

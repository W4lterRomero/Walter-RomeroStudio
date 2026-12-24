import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {VideoEditado} from './VideoEditado';
import {Edicion, duracionTotal} from './tipos';
import ejemplo from './ediciones/ejemplo.json';

const Root: React.FC = () => {
  const props = {edicion: ejemplo as Edicion, vertical: false};
  const calc = ({props: p}: {props: {edicion: Edicion}}) => ({
    durationInFrames: Math.max(1, Math.round(duracionTotal(p.edicion) * p.edicion.fps)),
    fps: p.edicion.fps,
  });
  return (
    <>
      <Composition
        id="Youtube"
        component={VideoEditado}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={300}
        defaultProps={props}
        calculateMetadata={calc}
      />
      <Composition
        id="Short"
        component={VideoEditado}
        width={1080}
        height={1920}
        fps={30}
        durationInFrames={300}
        defaultProps={{...props, vertical: true}}
        calculateMetadata={calc}
      />
    </>
  );
};

registerRoot(Root);

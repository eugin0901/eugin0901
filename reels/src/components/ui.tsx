import React from 'react';
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  getStaticFiles,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {C, FONT, Z} from '../theme';

export type Subtitle = {text: string; start: number; end: number};

export const useIn = (delay = 0, damping = 14) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - delay, fps, config: {damping, mass: 0.7}});
};

/** Slow Ken-Burns background from an AI image, dimmed for legibility. */
export const ImageBg: React.FC<{src: string; dim?: number; zoom?: [number, number]}> = ({
  src,
  dim = 0.55,
  zoom = [1.05, 1.15],
}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const s = interpolate(frame, [0, durationInFrames], zoom);
  return (
    <AbsoluteFill style={{backgroundColor: C.navy}}>
      <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${s})`}} />
      <AbsoluteFill style={{backgroundColor: C.navy, opacity: dim}} />
    </AbsoluteFill>
  );
};

/** Big headline caption, pops in with a spring. */
export const BigCaption: React.FC<{text: string; top?: number; size?: number; color?: string; delay?: number}> = ({
  text,
  top = Z.captionTop,
  size = 96,
  color = C.yellow,
  delay = 0,
}) => {
  const p = useIn(delay);
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: 60,
        right: 60,
        textAlign: 'center',
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: size,
        lineHeight: 1.2,
        color,
        letterSpacing: -2,
        opacity: p,
        transform: `translateY(${(1 - p) * 40}px) scale(${0.9 + 0.1 * p})`,
        textShadow: '0 6px 30px rgba(0,0,0,0.45)',
        whiteSpace: 'pre-line',
      }}
    >
      {text}
    </div>
  );
};

/** Narration subtitles timed from Whisper word timestamps. */
export const Subtitles: React.FC<{subs: Subtitle[]; offset?: number}> = ({subs, offset = 0}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps - offset;
  const cur = subs.find((s) => t >= s.start && t < s.end);
  if (!cur) return null;
  const local = (t - cur.start) * fps;
  const o = interpolate(local, [0, 4], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top: Z.subtitleY, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
      <div
        style={{
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 56,
          color: C.ivory,
          background: 'rgba(11,20,40,0.78)',
          border: `2px solid ${C.mist}`,
          padding: '16px 34px',
          borderRadius: 22,
          opacity: o,
          transform: `translateY(${(1 - o) * 10}px)`,
          maxWidth: 940,
          textAlign: 'center',
        }}
      >
        {cur.text}
      </div>
    </div>
  );
};

/** Persistent series badge: DAY 01 / 33 with progress bar. */
export const DayBadge: React.FC<{day: number; total?: number}> = ({day, total = 33}) => {
  const p = useIn(0, 20);
  return (
    <div
      style={{
        position: 'absolute',
        top: Z.badgeY,
        left: 60,
        display: 'flex',
        alignItems: 'center',
        gap: 18,
        fontFamily: FONT,
        opacity: p,
      }}
    >
      <div style={{fontSize: 34, fontWeight: 800, color: C.yellow, letterSpacing: 1}}>
        ☾ DAY {String(day).padStart(2, '0')}
        <span style={{color: C.moon, fontWeight: 400}}> / {total}</span>
      </div>
      <div style={{width: 200, height: 8, background: C.mist, borderRadius: 4, overflow: 'hidden'}}>
        <div style={{width: `${(day / total) * 100 * p}%`, height: '100%', background: C.yellow}} />
      </div>
    </div>
  );
};

/**
 * Slot for the creator's own screen recording. Drop a file at public/<dir>/footage/<name>
 * and re-render; until then a labelled placeholder (with optional mock content) is shown.
 */
export const FootageSlot: React.FC<{
  dir: string;
  file?: string;
  label: string;
  children?: React.ReactNode;
}> = ({dir, file, label, children}) => {
  const p = useIn(2, 16);
  const path = file ? `${dir}/footage/${file}` : '';
  const has = !!file && getStaticFiles().some((f) => f.name === path);
  return (
    <div
      style={{
        position: 'absolute',
        top: Z.footageTop,
        left: 90,
        width: 900,
        height: Z.footageH,
        borderRadius: 48,
        overflow: 'hidden',
        background: C.blue,
        border: has ? `3px solid ${C.mist}` : `4px dashed ${C.yellow}`,
        boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
        opacity: p,
        transform: `translateY(${(1 - p) * 60}px)`,
      }}
    >
      {has ? (
        <OffthreadVideo src={staticFile(path)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      ) : (
        <>
          {children}
          <div
            style={{
              position: 'absolute',
              top: 24,
              left: 24,
              padding: '10px 20px',
              borderRadius: 14,
              background: C.yellow,
              color: C.navy,
              fontFamily: FONT,
              fontWeight: 800,
              fontSize: 28,
            }}
          >
            🎥 촬영본 삽입 · {label}
          </div>
        </>
      )}
    </div>
  );
};

/** Generic assistant card (no third-party logos: monogram only). */
export const AssistantCard: React.FC<{name: string; role: string; delay: number; highlight?: boolean; scale?: number}> = ({
  name,
  role,
  delay,
  highlight,
  scale = 1,
}) => {
  const p = useIn(delay, 13);
  return (
    <div
      style={{
        width: 420 * scale,
        height: 300 * scale,
        borderRadius: 36 * scale,
        background: highlight ? C.yellow : C.blue,
        border: `3px solid ${highlight ? C.yellow : C.mist}`,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 14 * scale,
        fontFamily: FONT,
        opacity: p,
        transform: `scale(${0.6 + 0.4 * p}) rotate(${(1 - p) * -6}deg)`,
      }}
    >
      <div
        style={{
          width: 96 * scale,
          height: 96 * scale,
          borderRadius: '50%',
          background: highlight ? C.navy : C.mist,
          color: highlight ? C.yellow : C.ivory,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: 48 * scale,
          fontWeight: 800,
        }}
      >
        {name.slice(0, 1)}
      </div>
      <div style={{fontSize: 56 * scale, fontWeight: 800, color: highlight ? C.navy : C.ivory}}>{name}</div>
      <div style={{fontSize: 34 * scale, fontWeight: 700, color: highlight ? C.navy : C.moon}}>{role}</div>
    </div>
  );
};

import React from 'react';
import {AbsoluteFill, Audio, Series, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import data from './data/day01.json';
import {C, FONT, FPS, SERIF} from './theme';
import {AssistantCard, BigCaption, DayBadge, FootageSlot, ImageBg, Subtitles, useIn} from './components/ui';

type Word = {word: string; start: number; end: number};
type Scene = (typeof data.scenes)[number] & {words: Word[]};

const DIR = 'day01';
const PAD = 0.4; // seconds of air after each line
const EXTRA: Record<string, number> = {s8: 1.6}; // hold for the prediction reveal
const END_SEC = 3.2;

export const sceneFrames = (s: Scene) => Math.ceil((s.audioDuration + PAD + (EXTRA[s.id] ?? 0)) * FPS);
export const day01Duration = () =>
  (data.scenes as Scene[]).reduce((a, s) => a + sceneFrames(s), 0) + Math.ceil(END_SEC * FPS);

/** Frame at which the narrator says a word (falls back to a fraction of the line). */
const at = (s: Scene, needles: string[], fallback: number) => {
  const w = s.words.find((x) => needles.some((n) => x.word.includes(n)));
  return Math.round((w ? w.start : fallback * s.audioDuration) * FPS);
};

// ---------- scenes ----------

const Hook: React.FC<{s: Scene}> = ({s}) => {
  const frame = useCurrentFrame();
  const shake = frame > 8 && frame < 20 ? Math.sin(frame * 2.2) * 6 : 0;
  const p = useIn(4, 9);
  return (
    <AbsoluteFill style={{backgroundColor: C.night}}>
      <div style={{position: 'absolute', top: 560, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <svg width="260" height="230" viewBox="0 0 26 23" style={{opacity: p, transform: `scale(${0.7 + 0.3 * p})`}}>
          <path
            d="M3 1h20a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H10l-5 5v-5H3a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2z"
            fill="none"
            stroke={C.moon}
            strokeWidth="1.2"
          />
          <text x="13" y="12.2" textAnchor="middle" fontSize="8" fontWeight="800" fill={C.yellow} fontFamily="Pretendard">
            0
          </text>
        </svg>
      </div>
      <div style={{transform: `translateX(${shake}px)`}}>
        <BigCaption text={s.caption} top={860} size={170} color={C.ivory} />
      </div>
    </AbsoluteFill>
  );
};

const Apps: React.FC<{s: Scene}> = ({s}) => (
  <AbsoluteFill style={{backgroundColor: C.navy}}>
    <BigCaption text={s.caption} />
    <FootageSlot dir={DIR} file={s.footage} label={s.footageLabel ?? ''}>
      <div style={{display: 'flex', flexWrap: 'wrap', gap: 50, justifyContent: 'center', padding: '260px 60px'}}>
        {[0, 1, 2, 3, 4].map((i) => (
          <AppIcon key={i} i={i} />
        ))}
      </div>
    </FootageSlot>
  </AbsoluteFill>
);

const AppIcon: React.FC<{i: number}> = ({i}) => {
  const p = useIn(8 + i * 5, 11);
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, opacity: p, transform: `scale(${p})`}}>
      <div
        style={{
          width: 190,
          height: 190,
          borderRadius: 46,
          background: i % 2 ? C.mist : C.navy,
          border: `3px solid ${C.yellow}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: 90,
          color: C.yellow,
        }}
      >
        {['☾', '✦', '✎', '◷', '✉'][i]}
      </div>
      <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 32, color: C.moon}}>앱 {i + 1}</div>
    </div>
  );
};

const Tasks: React.FC<{s: Scene}> = ({s}) => {
  const frame = useCurrentFrame();
  const tasks = (s as any).tasks as string[];
  return (
    <AbsoluteFill>
      <ImageBg src={`${DIR}/img/desk.png`} dim={0.62} />
      <div
        style={{
          position: 'absolute',
          top: 380,
          left: 140,
          right: 140,
          padding: '50px 60px',
          borderRadius: 40,
          background: 'rgba(36,51,79,0.92)',
          border: `3px solid ${C.mist}`,
          fontFamily: FONT,
        }}
      >
        <div style={{fontSize: 40, fontWeight: 800, color: C.moon, marginBottom: 26}}>이번 주 반복 업무</div>
        {tasks.map((t, i) => {
          const start = 6 + i * 16;
          const strike = interpolate(frame, [start, start + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          return (
            <div key={t} style={{position: 'relative', fontSize: 60, fontWeight: 700, color: C.ivory, margin: '18px 0', opacity: 1 - strike * 0.55}}>
              <span style={{color: C.yellow, marginRight: 22}}>□</span>
              {t}
              <div style={{position: 'absolute', left: 70, top: '52%', height: 7, width: `${strike * 82}%`, background: C.yellow, borderRadius: 4}} />
            </div>
          );
        })}
      </div>
      <BigCaption text={s.caption} top={1240} size={84} delay={Math.round(s.audioDuration * 0.55 * FPS)} />
    </AbsoluteFill>
  );
};

const Cards: React.FC<{s: Scene}> = ({s}) => {
  const cards = (s as any).cards as {name: string; role: string}[];
  const delays = [
    at(s, ['피클'], 0.3),
    at(s, ['뮤즈', '류제'], 0.55),
    at(s, ['듀엣'], 0.78),
    Math.round((s.audioDuration - 0.4) * FPS),
  ];
  return (
    <AbsoluteFill style={{backgroundColor: C.navy}}>
      <BigCaption text={s.caption} size={84} />
      <div style={{position: 'absolute', top: 480, left: 0, right: 0, display: 'flex', flexWrap: 'wrap', gap: 40, justifyContent: 'center', padding: '0 70px'}}>
        {cards.map((c, i) => (
          <AssistantCard key={c.name} name={c.name} role={c.role} delay={delays[i]} highlight={c.name === '닷'} />
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Dot: React.FC<{s: Scene}> = ({s}) => {
  const bullets = (s as any).bullets as string[];
  const bDelays = [at(s, ['일정'], 0.45), at(s, ['확인'], 0.6), at(s, ['맥락'], 0.75)];
  return (
    <AbsoluteFill>
      <ImageBg src={`${DIR}/img/desk.png`} dim={0.7} zoom={[1.12, 1.02]} />
      <BigCaption text={s.caption} size={92} />
      <div style={{position: 'absolute', top: 460, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <AssistantCard name="닷" role="계속 챙기는 AI 비서" delay={4} highlight scale={1.5} />
      </div>
      <div style={{position: 'absolute', top: 1000, left: 150, right: 150, fontFamily: FONT}}>
        {bullets.map((b, i) => (
          <Bullet key={b} text={b} delay={bDelays[i]} />
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Bullet: React.FC<{text: string; delay: number}> = ({text, delay}) => {
  const p = useIn(delay);
  return (
    <div style={{fontSize: 54, fontWeight: 700, color: C.ivory, margin: '22px 0', opacity: p, transform: `translateX(${(1 - p) * -40}px)`}}>
      <span style={{color: C.yellow, marginRight: 20}}>✓</span>
      {text}
    </div>
  );
};

const Setup: React.FC<{s: Scene}> = ({s}) => {
  const steps = (s as any).steps as string[];
  const d = [at(s, ['목록'], 0.55), at(s, ['형식'], 0.7), at(s, ['건드리'], 0.85)];
  return (
    <AbsoluteFill style={{backgroundColor: C.navy}}>
      <BigCaption text={s.caption} size={110} top={230} />
      <FootageSlot dir={DIR} file={s.footage} label={s.footageLabel ?? ''}>
        <MockChat lines={['나는 대학강사이자 연구원이야.', '매주 반복하는 업무 목록을 줄게.', '결과는 표로 정리해 줘.']} />
      </FootageSlot>
      <div style={{position: 'absolute', top: 1180, left: 120, right: 120, display: 'flex', flexDirection: 'column', gap: 18}}>
        {steps.map((t, i) => (
          <Step key={t} n={i + 1} text={t} delay={d[i]} />
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Step: React.FC<{n: number; text: string; delay: number}> = ({n, text, delay}) => {
  const p = useIn(delay, 12);
  return (
    <div
      style={{
        alignSelf: 'flex-start',
        display: 'flex',
        alignItems: 'center',
        gap: 20,
        padding: '14px 30px 14px 16px',
        borderRadius: 60,
        background: C.yellow,
        color: C.navy,
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: 44,
        opacity: p,
        transform: `translateX(${(1 - p) * 80}px)`,
        boxShadow: '0 10px 30px rgba(0,0,0,0.4)',
      }}
    >
      <span style={{width: 58, height: 58, borderRadius: '50%', background: C.navy, color: C.yellow, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 34}}>
        {n}
      </span>
      {text}
    </div>
  );
};

const MockChat: React.FC<{lines: string[]}> = ({lines}) => (
  <div style={{position: 'absolute', top: 130, left: 50, right: 50, display: 'flex', flexDirection: 'column', gap: 26, fontFamily: FONT}}>
    {lines.map((l, i) => (
      <ChatBubble key={l} text={l} delay={10 + i * 18} />
    ))}
  </div>
);

const ChatBubble: React.FC<{text: string; delay: number}> = ({text, delay}) => {
  const p = useIn(delay);
  return (
    <div style={{alignSelf: 'flex-end', maxWidth: 680, padding: '24px 32px', borderRadius: 34, background: C.mist, color: C.ivory, fontSize: 40, fontWeight: 600, opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
      {text}
    </div>
  );
};

const Rule: React.FC<{s: Scene}> = ({s}) => {
  const p = useIn(at(s, ['삭제'], 0.3), 8);
  return (
    <AbsoluteFill style={{backgroundColor: C.navy}}>
      <BigCaption text="학생 과제 메일" size={80} color={C.ivory} />
      <FootageSlot dir={DIR} file={s.footage} label={s.footageLabel ?? ''}>
        <div style={{position: 'absolute', top: 200, left: 60, right: 60, fontFamily: FONT, color: C.ivory, fontSize: 42, lineHeight: 1.7}}>
          <div style={{color: C.moon, fontWeight: 700}}>[일하는 규칙]</div>
          <div>· 외부 발송은 내 승인 후</div>
          <div style={{background: 'rgba(245,215,138,0.18)', borderRadius: 12, padding: '0 12px', margin: '0 -12px'}}>· 학생 과제 메일은 절대 삭제하지 말 것</div>
          <div>· 확인 안 된 내용은 '확인 필요'</div>
        </div>
      </FootageSlot>
      <div
        style={{
          position: 'absolute',
          top: 980,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          opacity: p,
          transform: `scale(${2.2 - 1.2 * p}) rotate(-7deg)`,
        }}
      >
        <div style={{border: `10px solid ${C.yellow}`, color: C.yellow, background: 'rgba(17,29,54,0.92)', borderRadius: 26, padding: '18px 50px', fontFamily: FONT, fontWeight: 800, fontSize: 104, letterSpacing: 4}}>
          {s.caption}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Alarm: React.FC<{s: Scene}> = ({s}) => {
  const frame = useCurrentFrame();
  const days = ['월', '화', '수', '목', '금', '토', '일'];
  const blockAt = at(s, ['목'], 0.4);
  const revealAt = Math.round((s.audioDuration - 0.2) * FPS);
  const reveal = useIn(revealAt, 10);
  const ring = frame < 40 ? Math.sin(frame * 1.6) * 8 * (1 - frame / 40) : 0;
  const pred = (s as any).prediction as string;
  return (
    <AbsoluteFill style={{backgroundColor: C.night}}>
      <BigCaption text={s.caption} size={88} />
      <div style={{position: 'absolute', top: 430, left: 0, right: 0, textAlign: 'center', fontFamily: FONT}}>
        <div style={{fontSize: 46, color: C.moon, fontWeight: 700}}>⏰ 내일 오전</div>
        <div style={{fontSize: 230, fontWeight: 800, color: C.ivory, letterSpacing: -6, transform: `rotate(${ring}deg)`}}>08:00</div>
      </div>
      <div style={{position: 'absolute', top: 900, left: 90, right: 90, display: 'flex', gap: 14}}>
        {days.map((d, i) => {
          const blocked = i === 3 || i === 4;
          const bp = blocked ? interpolate(frame, [blockAt + (i - 3) * 6, blockAt + (i - 3) * 6 + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
          return (
            <div
              key={d}
              style={{
                flex: 1,
                height: 200,
                borderRadius: 22,
                background: C.blue,
                border: `3px solid ${bp > 0.5 ? C.yellow : C.mist}`,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: FONT,
                position: 'relative',
                overflow: 'hidden',
              }}
            >
              <div style={{fontSize: 46, fontWeight: 800, color: C.ivory, position: 'relative', zIndex: 2}}>{d}</div>
              {blocked && (
                <div style={{position: 'absolute', inset: 0, background: `repeating-linear-gradient(45deg, ${C.mist} 0 14px, transparent 14px 28px)`, opacity: bp * 0.7, display: 'flex', alignItems: 'flex-end', justifyContent: 'center', paddingBottom: 18}}>
                  <span style={{fontSize: 30, fontWeight: 800, color: C.yellow}}>막힘</span>
                </div>
              )}
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', top: 1180, left: 0, right: 0, textAlign: 'center', fontFamily: FONT, opacity: reveal, transform: `scale(${0.8 + 0.2 * reveal})`}}>
        <span style={{fontSize: 56, fontWeight: 700, color: C.moon}}>연구 시간 제 예측 </span>
        <span style={{fontSize: 96, fontWeight: 800, color: C.yellow}}>{pred}시간</span>
      </div>
    </AbsoluteFill>
  );
};

const Cta: React.FC<{s: Scene}> = ({s}) => {
  const frame = useCurrentFrame();
  const show = at(s, ['수화기', '수학'], 0.75);
  const p = useIn(show, 10);
  const pulse = 1 + 0.08 * Math.sin((frame - show) / 4);
  return (
    <AbsoluteFill style={{backgroundColor: C.navy}}>
      <BigCaption text={s.caption} size={80} delay={show} />
      <FootageSlot dir={DIR} file={s.footage} label={s.footageLabel ?? ''}>
        <div style={{position: 'absolute', top: 330, left: 0, right: 0, textAlign: 'center', fontFamily: FONT, color: C.moon, fontSize: 44, fontWeight: 700}}>
          닷 화면
        </div>
      </FootageSlot>
      <div style={{position: 'absolute', top: 1180, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: p, transform: `scale(${p * pulse})`}}>
        <div style={{width: 220, height: 220, borderRadius: '50%', background: C.yellow, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 0 ${18 * pulse}px rgba(245,215,138,0.25)`}}>
          <svg width="110" height="110" viewBox="0 0 24 24" fill={C.navy}>
            <path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const EndCard: React.FC = () => {
  const p = useIn(4, 20);
  const p2 = useIn(22, 20);
  return (
    <AbsoluteFill>
      <ImageBg src={`${DIR}/img/moon.png`} dim={0.15} zoom={[1.0, 1.06]} />
      <div style={{position: 'absolute', top: 760, left: 60, right: 60, textAlign: 'center', fontFamily: SERIF, fontWeight: 600, color: C.ivory, fontSize: 64, lineHeight: 1.55, opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
        당신의 여유로운 내일을 위해,
        <br />
        <span style={{color: C.yellow}}>오늘도 새벽에 개발합니다.</span>
      </div>
      <div style={{position: 'absolute', top: 1060, left: 0, right: 0, textAlign: 'center', fontFamily: FONT, opacity: p2}}>
        <div style={{fontSize: 40, fontWeight: 800, color: C.yellow, letterSpacing: 2}}>🌙 시간선물 | TIMEGIFT.AI</div>
        <div style={{fontSize: 36, fontWeight: 700, color: C.moon, marginTop: 24}}>DAY 02 · 내일 오전 8시</div>
      </div>
    </AbsoluteFill>
  );
};

const VIEWS: Record<string, React.FC<{s: Scene}>> = {
  hook: Hook,
  apps: Apps,
  tasks: Tasks,
  cards: Cards,
  dot: Dot,
  setup: Setup,
  rule: Rule,
  alarm: Alarm,
  cta: Cta,
};

const SceneWrap: React.FC<{s: Scene}> = ({s}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const View = VIEWS[s.kind];
  const fade = interpolate(frame, [0, 5, durationInFrames - 4, durationInFrames], [0, 1, 1, 0.85], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{opacity: fade}}>
      <View s={s} />
      {s.id !== 's1' && <DayBadge day={1} />}
      <Subtitles subs={s.subtitles} offset={0.05} />
      <Audio src={staticFile(s.audio)} />
    </AbsoluteFill>
  );
};

export const Day01: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: C.navy}}>
    <Series>
      {(data.scenes as Scene[]).map((s) => (
        <Series.Sequence key={s.id} durationInFrames={sceneFrames(s)}>
          <SceneWrap s={s} />
        </Series.Sequence>
      ))}
      <Series.Sequence durationInFrames={Math.ceil(END_SEC * FPS)}>
        <EndCard />
      </Series.Sequence>
    </Series>
  </AbsoluteFill>
);


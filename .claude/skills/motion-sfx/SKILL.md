---
name: motion-sfx
description: Choose and synchronize local UI, kinetic typography and cinematic SFX for motion graphics, Remotion and commercial edits. Use for ses tasarımı and beat-synced edits.
---

## Motion SFX 1.1

> This install holds only the 22 recommended sounds (`picks`), not the full 414. The rest are at https://github.com/katsudc/motion-sfx.

Resolve paths relative to this file. This is an audio skill, not a visual template or a substitute for art direction. It does not guarantee premium results. With cinematic-ui-motion keep its actual engine and cues. Do not copy a previous brand's sonic identity into another.

## Tools and workflow

Use Python 3.10+ without third-party packages:
- Search: `python scripts/sfx.py search click --picks --max-ms 500`.
- Validate library: `python scripts/sfx.py verify`.
- Build timing plan: `python scripts/sfx.py plan examples/cues.json --out plan.json`.
Commands resolve audio relative to this skill, even when called from another working directory. Output plans use relative asset paths; join them to this skill folder. Planning does NOT render or mix audio. Use the user's existing audio engine or established tools for rendering. Never start with all 414 sounds loaded into context.

The cue schema is illustrated in examples/cues.json. event_seconds is the visual contact, speed is playback rate (default 1, changes pitch), gain_db is ADDITIONAL mix gain, align is sync or end. Negative start becomes a source trim. Interpret start_seconds as placement after trimming. Output refuses to overwrite existing files.

## Direction before effects
Ask what the action should feel like: precise, soft, elastic, heavy, resonant or quiet. Begin with a small palette that fits the material and music. A beat does not automatically need an added effect. For one hero interaction design anticipation/contact/release rather than loudness. Do not add every component to every action.

1. Inspect music and image first. Read picks.json, then filter catalog.json by tags, duration_ms and category. Select individual WAV files, never the demo. These are not authentic brand notifications. Preserve user-supplied cues.
2. Mark hero beats first. Select by physical action: a dry contact for press, a little card friction for a fold, tuned body for type. Vary repeated gestures; leave ordinary camera travel silent. Start with whooshes muted; use 0–2 in 20 seconds only when direction needs emphasis.
3. Place file start at event_seconds minus sync_ms / 1000, accounting for speed changes. For negative starts trim the audio head. sync_ms estimates onset, or strongest 5 ms for swishes and lifts. Align a reverse swell by its end if needed. Check timing manually. gain_db is ALREADY applied. Do not normalize every file again.
4. Copy only selected WAVs into Remotion public/sfx and reference with staticFile, or mix a sample-accurate stereo WAV stem at 48 kHz and include it once. Start details 8–14 dB below local music, then audition. Keep vocals intelligible. Avoid adding sub under heavy kicks. For a hero accent try anticipation, short contact and a pitched tail. Verify encoded mix peaks; leave at least 1 dB true peak headroom.
5. Save cue sheet with file id, source, event, start, gain, speed, processing and reason. Keep music and FX stems. Deliver a sound-on preview before final. Never claim listening based only on meters.

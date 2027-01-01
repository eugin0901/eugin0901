# 설치한 스킬 출처 (2027-01-01)

| 스킬 | 원본 저장소 | 커밋 | 라이선스 |
|---|---|---|---|
| remotion-best-practices | https://github.com/remotion-dev/skills | 82b4a2d | Remotion License (개인·3인 이하 기업·비영리 무료) |
| explainer-video, animated-infographic, chart-animation, animation-principles, motion-art-direction, javascript-animation, lower-thirds, talking-head-b-roll | https://github.com/iart-ai/motion-skills | eaa7341 | MIT |
| bang-motion | https://github.com/bangtutorial/bang-motion | 2383b22 | MIT |
| yt-audit, yt-chapters, yt-comment, yt-edit, yt-package, yt-plan, yt-retention, yt-script, yt-seo, yt-shorts, yt-viral | https://github.com/Jakeschincariol/youtube-agent-skill | a2feb21 | MIT |
| youtube | https://github.com/AgriciDaniel/claude-youtube | 22bd7fe | MIT |
| video-editing-skill | https://github.com/social-media-skills/video-editing-skill | f94d051 | MIT |
| ai-dubbing-skill | https://github.com/social-media-skills/ai-dubbing-skill | 37a1a85 | MIT |
| tts | https://github.com/captjt/skill-tts | 51ff049 | MIT |
| korean-tts-script | https://github.com/ko9ma7/korean-tts-skill | 8d29fda | MIT |
| text-to-speech, speech-to-text, dubbing, voice-changer, voice-isolator, sound-effects, music, setup-api-key | https://github.com/elevenlabs/skills | 0b96c47 | MIT |
| sfx | https://github.com/latentastronaut/la-sfx-skill | e62c3e9 | MIT (일부 Apache-2.0, `THIRD_PARTY.md` 참고) |
| soundexpert | https://github.com/atomcut/soundexpert | f08dfeb | MIT |
| video-edit-sound-director | https://github.com/00vchannel/video-edit-sound-director-00vchannel | 760a964 | MIT |
| short-film-sfx | https://github.com/mastas3/short-film-sfx | 4ddd655 | MIT |
| motion-sfx | https://github.com/katsudc/motion-sfx | f933395 | CC0 1.0 (음원 출처는 `CREDITS.md`) |

## 원본에서 바꾼 점
- tts: 묻지 않고 실행하게 하는 `allowed-tools` 줄을 뺐다 (유료 음성 호출 전에 확인을 받기 위해).
- video-editing-skill, ai-dubbing-skill: 예시 영상 폴더 `examples/`를 뺐다 (용량).
- motion-sfx: 원본 음원 414개(226MB) 중 추천 음원 22개만 넣고, `catalog.json`과 `SHA256.txt`도 그에 맞게 줄였다.
- short-film-sfx: 예시 영상과 이미지, 테스트를 뺐다 (용량).

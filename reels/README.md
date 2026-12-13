# 시간선물 릴스 제작 (Remotion)

33번의 실험 릴스를 코드로 만드는 프로젝트입니다. 브랜드 컬러·폰트·DAY 배지·자막·엔딩 카드가 템플릿으로 들어 있어 회차마다 대본만 바꿔 다시 렌더링합니다.

## 흐름

1. `scenes/dayXX.json`에 장면별 자막과 내레이션을 씁니다. TTS 발음 보정이 필요하면 `tts` 필드를 씁니다.
2. `npm run generate:day01` 실행
   - 내레이션: OpenAI `gpt-4o-mini-tts`
   - 자막 타이밍: `whisper-1` 단어 타임스탬프
   - 배경 이미지: `gpt-image-2`
   - 결과 저장 위치: `public/day01/`, `src/data/day01.json`
3. `npm run render:day01` → `out/day01.mp4` (1080×1920, 30fps)

미리보기와 수정은 `npm run studio`로 할 수 있습니다.

## 직접 촬영한 영상 넣기

아래 이름으로 `public/day01/footage/`에 넣고 다시 렌더링하면, 점선 자리표시가 실제 영상으로 바뀝니다. 자막·배지·스티커는 영상 위에 그대로 남습니다.

| 파일 | 장면 | 내용 |
| --- | --- | --- |
| `s2.mp4` | 3~8초 | 직접 만든 앱 5개 화면 |
| `s6.mp4` | 닷 세팅 | 닷 세팅 화면 녹화 |
| `s7.mp4` | 규칙 | 규칙 입력 화면 (확대) |
| `s9.mp4` | 마지막 CTA | 닷 화면 · 수화기 버튼 |

- 세로 화면 녹화(9:16 근처)를 권장합니다. 영상 소리는 꺼지고 내레이션만 나갑니다.
- 촬영본은 개인정보 보호를 위해 git에 올리지 않습니다(`.gitignore`).

## 예측 시간(○시간) 바꾸기

`scenes/day01.json`의 `s8`에서 `prediction` 값과 `narration`의 ○를 숫자로 바꿉니다. 내레이션도 숫자를 말하게 하려면 `tts` 끝의 "제 예측은..."을 "제 예측은 세 시간입니다."처럼 고친 뒤 실행합니다.

```bash
python3 scripts/generate.py scenes/day01.json --force-tts --only s8
```

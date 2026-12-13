import 'pretendard/dist/web/static/Pretendard-Regular.css';
import 'pretendard/dist/web/static/Pretendard-Bold.css';
import 'pretendard/dist/web/static/Pretendard-ExtraBold.css';
import '@fontsource/noto-serif-kr/600.css';

// 시간선물 공식 브랜드 컬러 (노션 · 02. 공식 브랜드 컬러)
export const C = {
  navy: '#111D36', // 새벽 네이비 · 메인 배경
  yellow: '#F5D78A', // 달빛 옐로우 · 강조
  ivory: '#FAF5E8', // 온기 아이보리 · 텍스트
  blue: '#24334F', // 새벽 블루 · 카드
  moon: '#C8D1E1', // 은은한 달빛 · 보조 텍스트
  mist: '#35435C', // 새벽 안개 · 테두리
  night: '#0B1428', // 고요한 밤 · 보조 배경
};

export const FONT = "'Pretendard', 'Noto Sans KR', sans-serif";
export const SERIF = "'Noto Serif KR', serif";

export const W = 1080;
export const H = 1920;
export const FPS = 30;

// Layout zones that stay clear of Instagram's own UI (top bar, bottom caption/buttons).
export const Z = {
  badgeY: 130,
  captionTop: 250,
  footageTop: 430,
  footageH: 1040,
  subtitleY: 1520,
};

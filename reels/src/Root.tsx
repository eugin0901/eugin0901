import React from 'react';
import {Composition} from 'remotion';
import {Day01, day01Duration} from './Day01';
import {FPS, H, W} from './theme';

export const Root: React.FC = () => (
  <Composition id="Day01" component={Day01} durationInFrames={day01Duration()} fps={FPS} width={W} height={H} />
);

import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
// Use the pre-installed headless shell in this environment when present.
const shell = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
try {
  // eslint-disable-next-line @typescript-eslint/no-var-requires
  if (require('fs').existsSync(shell)) Config.setBrowserExecutable(shell);
} catch {}

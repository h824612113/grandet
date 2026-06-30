#!/usr/bin/env node
const { getDefaultMode } = require('./grandet-config');
const { clearMode, setMode, writeHookOutput } = require('./grandet-runtime');
const { getGrandetInstructions } = require('./grandet-instructions');

try {
  const mode = getDefaultMode();
  if (mode === 'off') {
    clearMode();
    writeHookOutput('SessionStart', 'off', '');
    process.exit(0);
  }

  setMode(mode);
  writeHookOutput('SessionStart', mode, getGrandetInstructions(mode));
} catch (e) {
  process.exit(0);
}

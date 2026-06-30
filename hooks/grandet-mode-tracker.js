#!/usr/bin/env node
const { commandMode, isDeactivationCommand } = require('./grandet-config');
const { clearMode, readMode, setMode, writeHookOutput } = require('./grandet-runtime');
const { getGrandetInstructions } = require('./grandet-instructions');

let input = '';
process.stdin.on('data', chunk => {
  input += chunk;
});

process.stdin.on('end', () => {
  try {
    const data = JSON.parse(input.replace(/^\uFEFF/, '') || '{}');
    const prompt = data.prompt || '';

    if (isDeactivationCommand(prompt)) {
      clearMode();
      writeHookOutput('UserPromptSubmit', 'off', 'GRANDET MODE OFF');
      return;
    }

    const requested = commandMode(prompt);
    if (requested) {
      const mode = setMode(requested);
      if (mode === 'off') {
        writeHookOutput('UserPromptSubmit', 'off', 'GRANDET MODE OFF');
      } else {
        writeHookOutput('UserPromptSubmit', mode, getGrandetInstructions(mode));
      }
      return;
    }

    const active = readMode();
    if (active) {
      writeHookOutput('UserPromptSubmit', active, getGrandetInstructions(active));
    }
  } catch (e) {
    process.exit(0);
  }
});

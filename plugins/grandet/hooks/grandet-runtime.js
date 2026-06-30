const fs = require('fs');
const path = require('path');
const { getClaudeDir, normalizeMode } = require('./grandet-config');

const STATE_FILE = '.grandet-active';
const isCodex = Boolean(process.env.PLUGIN_DATA);

const stateDir = isCodex ? process.env.PLUGIN_DATA : getClaudeDir();
const statePath = path.join(stateDir, STATE_FILE);

function setMode(mode) {
  const normalized = normalizeMode(mode);
  if (!normalized || normalized === 'off') {
    clearMode();
    return 'off';
  }
  fs.mkdirSync(path.dirname(statePath), { recursive: true });
  try {
    const stat = fs.lstatSync(statePath);
    if (stat.isSymbolicLink()) return normalized;
  } catch (e) {}
  const tmp = `${statePath}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, normalized, { encoding: 'utf8', mode: 0o600 });
  fs.renameSync(tmp, statePath);
  return normalized;
}

function clearMode() {
  try {
    fs.unlinkSync(statePath);
  } catch (e) {}
}

function readMode() {
  try {
    return normalizeMode(fs.readFileSync(statePath, 'utf8').trim());
  } catch (e) {
    return null;
  }
}

function writeHookOutput(event, mode, context = '') {
  if (isCodex) {
    const output = { systemMessage: `GRANDET:${String(mode || 'off').toUpperCase()}` };
    if (context) {
      output.hookSpecificOutput = {
        hookEventName: event,
        additionalContext: context,
      };
    }
    process.stdout.write(JSON.stringify(output));
    return;
  }
  process.stdout.write(context);
}

module.exports = {
  clearMode,
  isCodex,
  readMode,
  setMode,
  writeHookOutput,
};

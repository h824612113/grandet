const { DEFAULT_MODE, normalizeMode } = require('./grandet-config');

function getGrandetInstructions(mode) {
  const effective = normalizeMode(mode) || DEFAULT_MODE;
  const levels = {
    lite: 'concise but friendly; search before broad reads; keep final answer short.',
    full: 'targeted reads, smallest correct implementation, compact output, concise handoff when work may continue.',
    ultra: 'only decisive evidence; minimal edits; strict output shape; no narration unless it prevents ambiguity.',
  };

  return [
    `GRANDET MODE ACTIVE: ${effective}.`,
    `Rule: spend no token twice; ${levels[effective] || levels.full}`,
    'Preserve correctness, exact file paths, commands, errors, decisions, and verification.',
    'Avoid generated/vendor/build/cache/lock/coverage/log noise unless the task requires it.',
    'Turn off only when user says /grandet off, stop grandet, normal mode, or 关闭葛朗台.',
  ].join('\n');
}

module.exports = { getGrandetInstructions };

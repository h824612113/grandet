const fs = require('fs');
const path = require('path');
const os = require('os');

const DEFAULT_MODE = 'full';
const RUNTIME_MODES = ['off', 'lite', 'full', 'ultra'];

function normalizeMode(mode) {
  if (typeof mode !== 'string') return null;
  const normalized = mode.trim().toLowerCase();
  return RUNTIME_MODES.includes(normalized) ? normalized : null;
}

function getClaudeDir() {
  return process.env.CLAUDE_CONFIG_DIR || path.join(os.homedir(), '.claude');
}

function getConfigDir() {
  if (process.env.XDG_CONFIG_HOME) return path.join(process.env.XDG_CONFIG_HOME, 'grandet');
  if (process.platform === 'win32') {
    return path.join(process.env.APPDATA || path.join(os.homedir(), 'AppData', 'Roaming'), 'grandet');
  }
  return path.join(os.homedir(), '.config', 'grandet');
}

function getConfigPath() {
  return path.join(getConfigDir(), 'config.json');
}

function getDefaultMode() {
  const envMode = normalizeMode(process.env.GRANDET_DEFAULT_MODE);
  if (envMode) return envMode;

  try {
    const config = JSON.parse(fs.readFileSync(getConfigPath(), 'utf8').replace(/^\uFEFF/, ''));
    return normalizeMode(config.defaultMode) || DEFAULT_MODE;
  } catch (e) {
    return DEFAULT_MODE;
  }
}

function isDeactivationCommand(text) {
  const t = String(text || '').trim().toLowerCase().replace(/[.!?\s]+$/, '');
  return (
    t === '/grandet off' ||
    t === 'stop grandet' ||
    t === 'normal mode' ||
    t === '关闭葛朗台' ||
    t === '关掉葛朗台' ||
    t === '停止葛朗台' ||
    t === '关闭grandet'
  );
}

function commandMode(prompt) {
  const raw = String(prompt || '').trim();
  const lower = raw.toLowerCase();

  if (/^[/@$]grandet\b/.test(lower)) {
    const parts = lower.split(/\s+/);
    const first = parts[0].replace(/^[@$]/, '/');
    if (first !== '/grandet') return null;
    return normalizeMode(parts[1]) || getDefaultMode();
  }

  if (/^(开|开启|启动)葛朗台/.test(raw) || lower.includes('grandet mode')) {
    if (lower.includes('ultra') || raw.includes('极限')) return 'ultra';
    if (lower.includes('lite') || raw.includes('轻量')) return 'lite';
    return getDefaultMode();
  }

  return null;
}

module.exports = {
  DEFAULT_MODE,
  RUNTIME_MODES,
  commandMode,
  getClaudeDir,
  getConfigPath,
  getDefaultMode,
  isDeactivationCommand,
  normalizeMode,
};

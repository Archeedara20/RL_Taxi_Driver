/**
 * ui.js
 * All DOM update helpers: stat panels, metrics, notification toasts,
 * event log, and control event listeners.
 */

// ── Notification toast ───────────────────────────────────────────────────
let notifTimer = null;

/**
 * Flash a notification banner.
 * @param {string} msg
 * @param {'good'|'bad'|'info'|'warn'} type
 */
function showNotif(msg, type = 'info') {
  const el = document.getElementById('notification');
  el.textContent = msg;
  el.className   = `show ${type}`;
  if (notifTimer) clearTimeout(notifTimer);
  notifTimer = setTimeout(() => { el.className = ''; }, 2000);
}

// ── Event log ────────────────────────────────────────────────────────────
let logLines = [];

/**
 * Append a line to the event log panel.
 * @param {string} msg
 * @param {string} type  CSS class: 'good' | 'bad' | 'info' | 'warn' | ''
 */
function log(msg, type = '') {
  logLines.push({ msg, type });
  if (logLines.length > 80) logLines.shift();
  const container     = document.getElementById('logContainer');
  container.innerHTML = logLines
    .map(l => `<div class="log-line ${l.type}">${l.msg}</div>`)
    .join('');
  container.scrollTop = container.scrollHeight;
}

// ── Stat panel (left) ────────────────────────────────────────────────────
function updateStatPanel() {
  document.getElementById('statSteps').textContent   = state.episodeSteps;
  document.getElementById('statReward').textContent  = state.episodeReward.toFixed(1);
  document.getElementById('statBest').textContent    = state.bestReward !== null ? state.bestReward.toFixed(1) : '—';
  document.getElementById('statStatus').textContent  = state.passengerPickedUp ? 'Delivering' : 'Seeking';

  if (state.passengerPos) {
    document.getElementById('statPassenger').textContent = `(${state.passengerPos.r},${state.passengerPos.c})`;
    document.getElementById('statDest').textContent      = `(${state.destinationPos.r},${state.destinationPos.c})`;
  }
  document.getElementById('statExplore').textContent = (state.epsilon * 100).toFixed(1) + '%';

  // Traffic count
  let heavy = 0, mild = 0;
  state.trafficMap.forEach(row => row.forEach(v => { if (v === 2) heavy++; else if (v === 1) mild++; }));
  document.getElementById('statTraffic').textContent = `${heavy} heavy, ${mild} mild`;
}

// ── Header stats ─────────────────────────────────────────────────────────
function updateHeaderStats() {
  document.getElementById('hEpisode').textContent = state.episode;
  document.getElementById('hReward').textContent  = state.episodeReward.toFixed(1);
  document.getElementById('hBest').textContent    = state.bestReward !== null ? state.bestReward.toFixed(1) : '—';
  document.getElementById('hEpsilon').textContent = state.epsilon.toFixed(3);

  if (state.stepHistory.length >= 5) {
    const avg = state.stepHistory.slice(-10).reduce((a, b) => a + b, 0) /
                Math.min(state.stepHistory.length, 10);
    document.getElementById('hAvgSteps').textContent = avg.toFixed(1);
  }

  // Phase badge
  const badge = document.getElementById('phaseBadge');
  if (state.epsilon > 0.5) {
    badge.textContent = '🎲 Exploring';
    badge.className   = 'phase-badge exploring';
  } else {
    badge.textContent = '🎯 Exploiting';
    badge.className   = 'phase-badge exploiting';
  }
}

// ── Right-panel metrics ──────────────────────────────────────────────────
function updateMetrics() {
  document.getElementById('metEpisodes').textContent = state.episode;
  document.getElementById('metSuccess').textContent  = state.successCount;
  document.getElementById('metTimeouts').textContent = state.timeoutCount;
  document.getElementById('metQEntries').textContent = Object.keys(state.Q).length;
  document.getElementById('metAlgo').textContent     = state.useSARSA ? 'SARSA' : 'Q-Learning';

  const epsilonPct = Math.round(state.epsilon * 100);
  document.getElementById('epsilonPct').textContent      = epsilonPct + '%';
  document.getElementById('epsilonBar').style.width      = epsilonPct + '%';

  if (state.stepHistory.length >= 5) {
    const avg = state.stepHistory.slice(-10).reduce((a, b) => a + b, 0) /
                Math.min(state.stepHistory.length, 10);
    document.getElementById('metAvgSteps').textContent = avg.toFixed(1);
  }

  if (state.rewardHistory.length >= 10) {
    const recent     = state.rewardHistory.slice(-10).reduce((a, b) => a + b, 0) / 10;
    const normalized = Math.max(0, Math.min(100, (recent + 30) / 50 * 100));
    document.getElementById('avgRewPct').textContent      = recent.toFixed(1);
    document.getElementById('avgRewBar').style.width      = normalized + '%';
  }

  updateHeaderStats();
}

// ── Control event listeners ──────────────────────────────────────────────
document.getElementById('btnStart').addEventListener('click', () => {
  if (state.running) return;
  if (!state.passengerPos) startEpisode();
  state.running   = true;
  state.lastTime  = performance.now();
  state.stepTimer = 0;
  state.animFrame = requestAnimationFrame(gameLoop);
  document.getElementById('statStatus').textContent = 'Training';
  log('Training started.', 'info');
  showNotif('Training Started', 'info');
});

document.getElementById('btnPause').addEventListener('click', () => {
  state.running = !state.running;
  if (state.running) {
    state.lastTime  = performance.now();
    state.stepTimer = 0;
    state.animFrame = requestAnimationFrame(gameLoop);
    document.getElementById('btnPause').textContent = '⏸ Pause';
    log('Resumed.', 'info');
  } else {
    if (state.animFrame) cancelAnimationFrame(state.animFrame);
    document.getElementById('btnPause').textContent = '▶ Resume';
    log('Paused.', 'warn');
  }
});

document.getElementById('btnReset').addEventListener('click', () => {
  state.running = false;
  if (state.animFrame) cancelAnimationFrame(state.animFrame);

  // Reset all mutable state
  state.Q             = {};
  state.episode       = 0;
  state.totalSteps    = 0;
  state.successCount  = 0;
  state.timeoutCount  = 0;
  state.epsilon       = 1.0;
  state.episodeReward = 0;
  state.episodeSteps  = 0;
  state.bestReward    = null;
  state.rewardHistory = [];
  state.stepHistory   = [];
  state.passengerPos  = null;
  state.destinationPos= null;
  state.agentPos      = { r: 0, c: 0 };
  state.animAgentPos  = { r: 0, c: 0 };
  state.trafficMap    = Array.from({ length: GRID }, () => Array(GRID).fill(0));

  // Clear saved session from localStorage
  clearSession();

  logLines = [];
  document.getElementById('logContainer').innerHTML = '';
  document.getElementById('btnPause').textContent   = '⏸ Pause';

  updateHeaderStats(); updateStatPanel(); updateMetrics();
  drawRewardChart(); drawQValueMap();

  const c = document.getElementById('gridCanvas');
  const x = c.getContext('2d');
  x.fillStyle = '#0d1018'; x.fillRect(0, 0, c.width, c.height);

  log('System reset. Ready to train.', 'info');
  showNotif('Reset Complete', 'info');
});

document.getElementById('btnStep').addEventListener('click', () => {
  if (state.running) return;
  if (!state.passengerPos) startEpisode();
  const done = step();
  render();
  drawQValueMap();
  if (done) { endEpisode(); render(); }
  updateMetrics();
  drawRewardChart();
});

// ── Parameter sliders ────────────────────────────────────────────────────
document.getElementById('speedSlider').addEventListener('input', e => {
  state.simSpeed = +e.target.value;
  document.getElementById('speedVal').textContent = state.simSpeed;
});

document.getElementById('alphaSlider').addEventListener('input', e => {
  state.alpha = +e.target.value / 100;
  document.getElementById('alphaVal').textContent = state.alpha.toFixed(2);
});

document.getElementById('gammaSlider').addEventListener('input', e => {
  state.gamma = +e.target.value / 100;
  document.getElementById('gammaVal').textContent = state.gamma.toFixed(2);
});

document.getElementById('decaySlider').addEventListener('input', e => {
  state.epsilonDecay = +e.target.value / 1000;
  document.getElementById('decayVal').textContent = state.epsilonDecay.toFixed(3);
});

// ── Toggle switches ──────────────────────────────────────────────────────
document.getElementById('algoToggle').addEventListener('click', function () {
  state.useSARSA = !state.useSARSA;
  this.classList.toggle('on', state.useSARSA);
  document.getElementById('algoLabel').textContent =
    state.useSARSA ? 'Current: SARSA (on-policy)' : 'Current: Q-Learning (off-policy)';
  document.getElementById('metAlgo').textContent =
    state.useSARSA ? 'SARSA' : 'Q-Learning';
  log(`Algorithm switched to ${state.useSARSA ? 'SARSA' : 'Q-Learning'}`, 'info');
  showNotif(`Switched to ${state.useSARSA ? 'SARSA' : 'Q-Learning'}`, 'info');
});

document.getElementById('qToggle').addEventListener('click', function () {
  state.showQValues = !state.showQValues;
  this.classList.toggle('on', state.showQValues);
  render();
});

document.getElementById('trafficToggle').addEventListener('click', function () {
  state.trafficEnabled = !state.trafficEnabled;
  this.classList.toggle('on', state.trafficEnabled);
  log(`Traffic events ${state.trafficEnabled ? 'enabled' : 'disabled'}`, 'info');
});

// ── Quick gamma (discount factor) setters ────────────────────────────────
/**
 * Set gamma to a predefined value via quick-set buttons
 * @param {number} value  The gamma value (0.70, 0.90, 0.99)
 */
function setGamma(value) {
  const sliderValue = Math.round(value * 100);
  document.getElementById('gammaSlider').value = sliderValue;
  state.gamma = value;
  document.getElementById('gammaVal').textContent = value.toFixed(2);
  log(`Discount factor (γ) set to ${value.toFixed(2)}`, 'info');
  showNotif(`Gamma set to ${value.toFixed(2)}`, 'info');
}

/**
 * main.js
 * Application entry point.
 * Wires together the game loop, episode lifecycle, and idle animation.
 */

// ── Episode lifecycle ────────────────────────────────────────────────────

/**
 * Called at the end of every episode (drop-off or timeout).
 * Records history, decays epsilon, increments counter, starts next episode.
 */
function endEpisode() {
  state.rewardHistory.push(state.episodeReward);
  state.stepHistory.push(state.episodeSteps);

  // Keep history bounded so charts stay readable
  if (state.rewardHistory.length > 200) {
    state.rewardHistory.shift();
    state.stepHistory.shift();
  }

  if (state.bestReward === null || state.episodeReward > state.bestReward) {
    state.bestReward = state.episodeReward;
  }

  // ε-greedy decay
  state.epsilon = Math.max(state.epsilonMin, state.epsilon * state.epsilonDecay);
  state.episode++;

  updateHeaderStats();
  updateMetrics();
  drawRewardChart();
  drawQValueMap();

  // Save session to localStorage so data persists across page reloads
  saveSession();

  startEpisode(); // immediately begin next episode
}

// ── Main training loop ───────────────────────────────────────────────────

/**
 * rAF-based game loop.
 * Advances simulation at the configured steps-per-second and
 * smoothly animates the taxi between cells.
 * @param {number} ts  DOMHighResTimeStamp from requestAnimationFrame
 */
function gameLoop(ts) {
  if (!state.running) return;

  const dt = ts - state.lastTime;
  state.lastTime = ts;

  // ── Smooth agent animation ─────────────────────────────────────────
  if (state.animT < 1) {
    state.animT = Math.min(1, state.animT + dt / 120);
    state.animAgentPos.r += (state.animTargetPos.r - state.animAgentPos.r) * 0.25;
    state.animAgentPos.c += (state.animTargetPos.c - state.animAgentPos.c) * 0.25;
  } else {
    state.animAgentPos = { ...state.agentPos };
  }

  // ── Advance simulation at configured speed ─────────────────────────
  const sps = STEPS_PER_SECOND[state.simSpeed - 1];
  state.stepTimer += dt;

  if (state.stepTimer >= 1000 / sps) {
    state.stepTimer = 0;
    const done = step();
    if (done) endEpisode();
  }

  render();
  state.animFrame = requestAnimationFrame(gameLoop);
}

// ── Idle animation loop ──────────────────────────────────────────────────
// Keeps the canvas live (pulsing icons etc.) even when paused.
function idleLoop() {
  if (!state.running) {
    if (state.animT < 1) {
      state.animT += 16 / 120;
      state.animAgentPos.r += (state.animTargetPos.r - state.animAgentPos.r) * 0.25;
      state.animAgentPos.c += (state.animTargetPos.c - state.animAgentPos.c) * 0.25;
    }
    render();
  }
  requestAnimationFrame(idleLoop);
}

// ── Initialise ───────────────────────────────────────────────────────────
(function init() {
  initChartSizes();

  state.trafficMap = Array.from({ length: GRID }, () => Array(GRID).fill(0));
  
  // Load saved session from localStorage (if any)
  const sessionLoaded = loadSession();
  if (sessionLoaded) {
    log(`Restored session: ${state.episode} episodes completed`, 'info');
  }
  
  startEpisode();

  updateHeaderStats();
  updateStatPanel();
  updateMetrics();
  drawRewardChart();
  drawQValueMap();
  render();

  // Start idle loop (separate from training loop)
  requestAnimationFrame(idleLoop);

  log('RL Taxi Driver initialised. Press [Start Training] to begin.', 'info');
  log('The agent will learn to pick up and deliver passengers via Q-Learning.', '');
  log('Watch the Q-value heatmap evolve as the agent explores!', '');
})();

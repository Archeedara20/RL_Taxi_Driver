/**
 * environment.js
 * Handles the stochastic city grid environment:
 *   - Traffic zone generation (randomised each episode)
 *   - Episode initialisation (agent / passenger / destination placement)
 *   - Transition function (applyAction)
 *   - Reward calculation
 */

// ── Helpers ─────────────────────────────────────────────────────────────
function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }

/**
 * Pick a random grid cell that does not clash with any excluded positions.
 * @param {Array<{r,c}>} exclude
 * @returns {{r:number, c:number}}
 */
function randomPos(exclude = []) {
  let r, c, ok;
  do {
    r = Math.floor(Math.random() * GRID);
    c = Math.floor(Math.random() * GRID);
    ok = !exclude.some(e => e.r === r && e.c === c);
  } while (!ok);
  return { r, c };
}

/**
 * Build a traffic map for a new episode.
 * Returns a GRID×GRID array: 0=clear, 1=mild traffic, 2=heavy traffic.
 * Layout is randomised so the agent cannot memorise a fixed map.
 */
function generateTraffic() {
  const map = Array.from({ length: GRID }, () => Array(GRID).fill(0));
  if (!state.trafficEnabled) return map;

  // 2-4 heavy-traffic clusters
  const heavyCount = 2 + Math.floor(Math.random() * 3);
  for (let i = 0; i < heavyCount; i++) {
    const cr = Math.floor(Math.random() * GRID);
    const cc = Math.floor(Math.random() * GRID);
    for (let dr = -1; dr <= 1; dr++) {
      for (let dc = -1; dc <= 1; dc++) {
        const rr = cr + dr, cc2 = cc + dc;
        if (rr >= 0 && rr < GRID && cc2 >= 0 && cc2 < GRID) map[rr][cc2] = 2;
      }
    }
  }

  // 3-6 mild-traffic individual cells
  const mildCount = 3 + Math.floor(Math.random() * 4);
  for (let i = 0; i < mildCount; i++) {
    const r = Math.floor(Math.random() * GRID);
    const c = Math.floor(Math.random() * GRID);
    if (map[r][c] < 2) map[r][c] = 1;
  }

  return map;
}

/**
 * Initialise (or re-initialise) a new episode.
 * Randomises traffic, agent position, passenger, and destination.
 */
function startEpisode() {
  state.trafficMap        = generateTraffic();

  state.agentPos          = randomPos([]);
  state.passengerPos      = randomPos([state.agentPos]);

  // Ensure destination is at least Manhattan distance 3 away from pickup
  let dest;
  do {
    dest = randomPos([state.agentPos, state.passengerPos]);
  } while (
    Math.abs(dest.r - state.passengerPos.r) +
    Math.abs(dest.c - state.passengerPos.c) < 3
  );
  state.destinationPos = dest;

  // Move agent off a heavy-traffic start cell if possible
  if (state.trafficMap[state.agentPos.r][state.agentPos.c] === 2) {
    state.agentPos = randomPos([state.passengerPos, state.destinationPos]);
  }

  state.passengerPickedUp = false;
  state.stepsLeft         = MAX_STEPS;
  state.episodeReward     = 0;
  state.episodeSteps      = 0;

  // Snap animation to new agent position
  state.animAgentPos  = { ...state.agentPos };
  state.animTargetPos = { ...state.agentPos };
  state.animT         = 1.0;

  updateStatPanel();
  log(
    `Episode ${state.episode + 1} start | ` +
    `pickup(${state.passengerPos.r},${state.passengerPos.c}) → ` +
    `dest(${state.destinationPos.r},${state.destinationPos.c})`,
    'info'
  );
}

/**
 * Apply action to a position and return the resulting position (clamped).
 * @param {number} r - row
 * @param {number} c - column
 * @param {number} action - 0=up, 1=down, 2=left, 3=right
 * @returns {{r:number, c:number}}
 */
function applyAction(r, c, action) {
  if (action === 0) return { r: clamp(r - 1, 0, GRID - 1), c };
  if (action === 1) return { r: clamp(r + 1, 0, GRID - 1), c };
  if (action === 2) return { r, c: clamp(c - 1, 0, GRID - 1) };
  return { r, c: clamp(c + 1, 0, GRID - 1) };
}

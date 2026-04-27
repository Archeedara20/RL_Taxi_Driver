/**
 * agent.js
 * The RL agent: Q-table management, action selection, and
 * both Q-Learning (off-policy) and SARSA (on-policy) update rules.
 */

// ── State key ────────────────────────────────────────────────────────────
/**
 * Encode the full MDP state as a string key for the Q-table.
 * State = (agent row, agent col, passenger row, passenger col,
 *          dest row, dest col, passenger_picked_up)
 */
function stateKey(r, c, pR, pC, dR, dC, picked) {
  return `${r},${c},${pR},${pC},${dR},${dC},${picked ? 1 : 0}`;
}

// ── Q-table helpers ──────────────────────────────────────────────────────

/** Return the Q-value array for a key, initialising to zeros if missing. */
function getQ(key) {
  if (!state.Q[key]) state.Q[key] = [0, 0, 0, 0];
  return state.Q[key];
}

/** Greedy action for a given state key. */
function bestAction(key) {
  const qs = getQ(key);
  let best = 0;
  for (let i = 1; i < 4; i++) if (qs[i] > qs[best]) best = i;
  return best;
}

/**
 * ε-greedy action selection.
 * With probability ε → random (explore); otherwise → greedy (exploit).
 */
function chooseAction(key) {
  if (Math.random() < state.epsilon) {
    return Math.floor(Math.random() * 4);
  }
  return bestAction(key);
}

// ── One environment step ─────────────────────────────────────────────────
/**
 * Execute one step of the simulation:
 *   1. Choose action (ε-greedy)
 *   2. Transition to next state
 *   3. Compute reward (including stochastic traffic spike)
 *   4. Update Q-table (Q-Learning or SARSA)
 *   5. Mutate shared `state`
 *
 * @returns {boolean} true if the episode is done (drop-off or timeout)
 */
function step() {
  const { r, c }       = state.agentPos;
  const { r: pR, c: pC } = state.passengerPos;
  const { r: dR, c: dC } = state.destinationPos;
  const s = stateKey(r, c, pR, pC, dR, dC, state.passengerPickedUp);
  const a = chooseAction(s);

  const next   = applyAction(r, c, a);
  let   reward = R_STEP;

  // ── Traffic penalty (with stochastic spike) ──────────────────────────
  const baseTraffic  = (state.trafficMap[next.r] || [])[next.c] || 0;
  const trafficSpike = state.trafficEnabled && Math.random() < 0.05; // 5 % surprise
  const effectiveTraffic = trafficSpike ? 2 : baseTraffic;

  if (effectiveTraffic === 2) {
    reward += R_TRAFFIC_HEAVY;
    if (trafficSpike) {
      log('⚡ Surprise traffic spike!', 'warn');
      showNotif('⚡ Traffic Spike!', 'warn');
    }
  } else if (effectiveTraffic === 1) {
    reward += R_TRAFFIC_MED;
  }

  // ── Pickup ───────────────────────────────────────────────────────────
  let pickedUpNow = state.passengerPickedUp;
  if (!state.passengerPickedUp && next.r === pR && next.c === pC) {
    pickedUpNow = true;
    reward += R_PICKUP;
    log('🟢 Passenger picked up! +10', 'good');
    showNotif('🟢 Passenger Picked Up! +10', 'good');
  }

  // ── Drop-off ─────────────────────────────────────────────────────────
  let done = false;
  if (pickedUpNow && next.r === dR && next.c === dC) {
    // Efficiency bonus: reward fast delivery (up to +15 instead of +10)
    const efficiencyBonus = Math.max(0, Math.floor((MAX_STEPS - state.episodeSteps) / 8));
    reward += R_DROPOFF + efficiencyBonus;
    done = true;
    state.successCount++;
    const msg = efficiencyBonus > 0
      ? `🏁 Drop-off! +${30 + efficiencyBonus} (efficiency bonus +${efficiencyBonus}!)`
      : '🏁 Drop-off! +30';
    log(msg, 'good');
    showNotif(efficiencyBonus > 0 ? `🏁 Delivered! +${30 + efficiencyBonus}` : '🏁 Delivered! +30', 'good');
  }

  // ── Timeout ──────────────────────────────────────────────────────────
  state.stepsLeft--;
  if (state.stepsLeft <= 0 && !done) {
    reward += R_TIMEOUT;
    done = true;
    state.timeoutCount++;
    log('⏱ Timeout! -20', 'bad');
    showNotif('⏱ Time Out! –20', 'bad');
  }

  // ── Q-table update ───────────────────────────────────────────────────
  const ns  = stateKey(next.r, next.c, pR, pC, dR, dC, pickedUpNow);
  const qs  = getQ(s);
  const nqs = getQ(ns);
  let target;

  if (state.useSARSA) {
    // SARSA (on-policy): next action is chosen by the current policy
    const na = chooseAction(ns);
    target = reward + state.gamma * nqs[na];
  } else {
    // Q-Learning (off-policy): greedy max over next state
    target = reward + state.gamma * Math.max(...nqs);
  }

  qs[a] += state.alpha * (target - qs[a]);

  // ── Commit state changes ─────────────────────────────────────────────
  state.agentPos          = next;
  state.passengerPickedUp = pickedUpNow;
  state.episodeReward    += reward;
  state.episodeSteps++;
  state.totalSteps++;

  // Trigger smooth animation toward new position
  state.animTargetPos = { ...next };
  state.animT = 0;

  updateStatPanel();
  return done;
}

/**
 * storage.js
 * Handles persistence of episode data and Q-table to browser localStorage.
 * Allows episode history to survive page reloads.
 */

const STORAGE_KEY = 'rlTaxiSession';
const SESSION_VERSION = 1;

/**
 * Save current session data (episode history, Q-table, counters) to localStorage.
 * Called after each episode ends.
 */
function saveSession() {
  try {
    const sessionData = {
      version: SESSION_VERSION,
      timestamp: new Date().toISOString(),
      episode: state.episode,
      bestReward: state.bestReward,
      successCount: state.successCount,
      timeoutCount: state.timeoutCount,
      rewardHistory: state.rewardHistory,
      stepHistory: state.stepHistory,
      totalSteps: state.totalSteps,
      Q: state.Q,
      epsilon: state.epsilon,
    };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(sessionData));
  } catch (e) {
    console.warn('Failed to save session:', e);
  }
}

/**
 * Load session data from localStorage and restore it to state.
 * Called during initialization.
 * @returns {boolean} true if data was loaded, false if no saved session
 */
function loadSession() {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (!stored) return false;

    const sessionData = JSON.parse(stored);
    if (sessionData.version !== SESSION_VERSION) return false;

    // Restore session data
    state.episode = sessionData.episode || 0;
    state.bestReward = sessionData.bestReward;
    state.successCount = sessionData.successCount || 0;
    state.timeoutCount = sessionData.timeoutCount || 0;
    state.rewardHistory = sessionData.rewardHistory || [];
    state.stepHistory = sessionData.stepHistory || [];
    state.totalSteps = sessionData.totalSteps || 0;
    state.Q = sessionData.Q || {};
    state.epsilon = sessionData.epsilon || 1.0;

    console.log(`Restored session: ${state.episode} episodes, best reward: ${state.bestReward}`);
    return true;
  } catch (e) {
    console.warn('Failed to load session:', e);
    return false;
  }
}

/**
 * Clear all saved session data from localStorage.
 * Called when user clicks Reset.
 */
function clearSession() {
  try {
    localStorage.removeItem(STORAGE_KEY);
    console.log('Session cleared from storage');
  } catch (e) {
    console.warn('Failed to clear session:', e);
  }
}

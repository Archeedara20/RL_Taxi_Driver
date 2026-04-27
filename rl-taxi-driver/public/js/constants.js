/**
 * constants.js
 * All game-wide constants and shared state for the RL Taxi simulation.
 */

// ── Grid & Canvas ───────────────────────────────────────────────────────
const GRID        = 8;          // Grid dimension (GRID × GRID)
const CELL        = 68;         // Pixels per cell
const CANVAS_SIZE = GRID * CELL;
const MAX_STEPS   = 120;        // Steps allowed per episode before timeout

// ── Action indices ──────────────────────────────────────────────────────
const ACTIONS = ['up', 'down', 'left', 'right']; // index 0-3

// ── Reward values ───────────────────────────────────────────────────────
const R_PICKUP        =  15;    // Increased from 10 to encourage seeking behavior
const R_DROPOFF       =  30;    // Increased from 20 to strongly incentivize delivery
const R_STEP          =  -0.5;  // Reduced from -1 to allow longer exploration
const R_TRAFFIC_HEAVY =  -5;
const R_TRAFFIC_MED   =  -2;
const R_TIMEOUT       = -20;

// ── Simulation speed table (steps-per-second per speed level 1-10) ──────
const STEPS_PER_SECOND = [1, 2, 4, 6, 8, 12, 18, 25, 40, 80];

// ── Mutable global simulation state ─────────────────────────────────────
// These are read/written by multiple modules; kept here for a single
// source of truth instead of scattered globals.
const state = {
  // Q-table: stateKey → [q0, q1, q2, q3]
  Q: {},

  // Training counters
  episode:       0,
  totalSteps:    0,
  episodeReward: 0,
  episodeSteps:  0,
  bestReward:    null,
  successCount:  0,
  timeoutCount:  0,

  // Hyper-parameters (updated live from sliders)
  epsilon:      1.0,
  alpha:        0.10,
  gamma:        0.90,
  epsilonDecay: 0.995,
  epsilonMin:   0.05,

  // Algorithm & display flags
  useSARSA:     false,
  showQValues:  true,
  trafficEnabled: true,
  simSpeed:     5,

  // Episode variables
  agentPos:          { r: 0, c: 0 },
  passengerPos:      null,
  destinationPos:    null,
  passengerPickedUp: false,
  trafficMap:        [],          // GRID×GRID: 0=clear, 1=mild, 2=heavy
  stepsLeft:         MAX_STEPS,

  // Animation (smooth movement)
  animAgentPos:  { r: 0, c: 0 },
  animTargetPos: { r: 0, c: 0 },
  animT:         1.0,

  // History for charts
  rewardHistory: [],
  stepHistory:   [],

  // Loop control
  running:    false,
  animFrame:  null,
  stepTimer:  0,
  lastTime:   0,
};

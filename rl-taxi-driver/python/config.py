"""
config.py
=========
Global configuration for the RL Taxi Driver environment.
Mirrors the constants.js configuration from the frontend.
"""

# ─── ENVIRONMENT CONFIGURATION ─────────────────────────────────────────────
GRID_SIZE = 8                   # 8×8 city grid
MAX_STEPS_PER_EPISODE = 120     # Maximum steps before timeout

# ─── ACTION SPACE ─────────────────────────────────────────────────────────
ACTIONS = {
    0: 'up',
    1: 'down',
    2: 'left',
    3: 'right'
}
NUM_ACTIONS = len(ACTIONS)

# ─── REWARD FUNCTION ──────────────────────────────────────────────────────
REWARDS = {
    'pickup': 15,               # +15 for successful passenger pickup (increased from 10)
    'dropoff': 30,              # +30 for successful passenger drop-off (increased from 20)
    'step': -0.5,               # -0.5 per step (reduced from -1 to allow longer exploration)
    'traffic_heavy': -5,        # -5 for entering heavy traffic zone
    'traffic_mild': -2,         # -2 for entering mild traffic zone
    'timeout': -20,             # -20 for episode timeout
    'efficiency_bonus_max': 15  # Up to +15 bonus for fast delivery (increased from 10)
}

# ─── HYPERPARAMETERS ──────────────────────────────────────────────────────
DEFAULT_ALPHA = 0.10            # Learning rate (0.01 - 0.20 typical)
DEFAULT_GAMMA = 0.90            # Discount factor (0.50 - 0.99 typical)
DEFAULT_EPSILON = 1.0           # Initial exploration rate
DEFAULT_EPSILON_DECAY = 0.995   # Epsilon decay factor per episode
MIN_EPSILON = 0.05              # Minimum exploration rate

# ─── TRAFFIC GENERATION ───────────────────────────────────────────────────
# Randomness ensures the agent cannot memorise a fixed map
TRAFFIC_HEAVY_CLUSTERS = (2, 4)  # 2-4 heavy traffic clusters per episode
TRAFFIC_HEAVY_CLUSTER_SIZE = 3   # 3×3 cluster radius for heavy traffic
TRAFFIC_MILD_CELLS = (3, 6)      # 3-6 mild traffic cells per episode
TRAFFIC_SPIKE_PROBABILITY = 0.05 # 5% chance of surprise traffic spike

# ─── MINIMUM DESTINATION DISTANCE ─────────────────────────────────────────
MIN_MANHATTAN_DISTANCE = 3       # Passenger and destination must be ≥ 3 apart

print("✓ Config loaded: GRID_SIZE={}x{}, MAX_STEPS={}, NUM_ACTIONS={}".format(
    GRID_SIZE, GRID_SIZE, MAX_STEPS_PER_EPISODE, NUM_ACTIONS
))

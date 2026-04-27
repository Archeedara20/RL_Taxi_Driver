"""
environment.py
==============
The RL Taxi Driver environment implementation.

This module defines:
- State space: (agent_row, agent_col, passenger_row, passenger_col, 
                dest_row, dest_col, passenger_picked_up)
- Action space: {0: up, 1: down, 2: left, 3: right}
- Stochastic environment: Traffic zones are randomised per episode
- Reward function: Multi-component with traffic penalties, delivery bonuses, etc.

This is a Markov Decision Process (MDP) suitable for RL algorithms.
"""

import random
import numpy as np
from config import (
    GRID_SIZE, MAX_STEPS_PER_EPISODE, REWARDS, ACTIONS, 
    TRAFFIC_HEAVY_CLUSTERS, TRAFFIC_HEAVY_CLUSTER_SIZE, TRAFFIC_MILD_CELLS,
    TRAFFIC_SPIKE_PROBABILITY, MIN_MANHATTAN_DISTANCE, NUM_ACTIONS
)


class TaxiEnvironment:
    """
    A stochastic 2D grid environment for the taxi driver RL problem.
    
    ────────────────────────────────────────────────────────────────
    PROBLEM FORMULATION (MDP)
    ────────────────────────────────────────────────────────────────
    
    STATE SPACE (S):
      - Agent position: (row, col) ∈ [0, GRID_SIZE)²
      - Passenger position: (row, col) ∈ [0, GRID_SIZE)²
      - Destination position: (row, col) ∈ [0, GRID_SIZE)²
      - Passenger picked up: Boolean flag
      
      Total state dimension: ~8×8 × 8×8 × 8×8 × 2 ≈ 32,768 unique states
      (Much smaller than continuous state spaces!)
    
    ACTION SPACE (A):
      - 4 discrete actions: UP, DOWN, LEFT, RIGHT
      - Deterministic transitions (environment confirms movement)
    
    REWARD FUNCTION (R):
      - +10: Successful passenger pickup
      - +20: Successful passenger drop-off
      - -1:  Per step (encourages efficiency)
      - ±N:  Traffic penalties (-2 mild, -5 heavy)
      - +N:  Efficiency bonus (up to +10 for fast delivery)
      - -20: Episode timeout
    
    TRANSITIONS (T):
      - Deterministic movement with grid boundary clamping
      - Stochastic traffic (5% chance of surprise traffic spike)
      - Episode termination: successful drop-off OR timeout
    """
    
    def __init__(self):
        """Initialize the environment."""
        self.grid_size = GRID_SIZE
        self.max_steps = MAX_STEPS_PER_EPISODE
        
        # State variables
        self.agent_pos = None
        self.passenger_pos = None
        self.destination_pos = None
        self.passenger_picked_up = False
        self.traffic_map = None
        
        # Episode tracking
        self.steps_remaining = 0
        self.episode_reward = 0
        self.episode_steps = 0
        self.episode_num = 0
        
        # Reset to initialize first episode
        self.reset()
    
    def reset(self):
        """
        Reset the environment for a new episode.
        Randomises:
          - Agent position
          - Passenger pickup location
          - Drop-off destination
          - Traffic map
        """
        self.episode_num += 1
        
        # Generate stochastic traffic map
        self.traffic_map = self._generate_traffic()
        
        # Random positions (no collisions)
        self.agent_pos = self._random_position()
        self.passenger_pos = self._random_position(exclude=[self.agent_pos])
        
        # Ensure destination is far enough from pickup
        self.destination_pos = self._random_destination()
        
        # Move agent off heavy traffic if necessary
        if self.traffic_map[self.agent_pos[0]][self.agent_pos[1]] == 2:
            self.agent_pos = self._random_position(
                exclude=[self.passenger_pos, self.destination_pos]
            )
        
        self.passenger_picked_up = False
        self.steps_remaining = self.max_steps
        self.episode_reward = 0
        self.episode_steps = 0
        
        return self.get_state()
    
    def _generate_traffic(self):
        """
        Generate a randomised traffic map for the episode.
        
        Returns:
            2D list where:
              0 = clear road
              1 = mild traffic
              2 = heavy traffic
        """
        traffic_map = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        
        # Heavy traffic clusters (2-4 clusters, 3×3 radius each)
        num_heavy = random.randint(*TRAFFIC_HEAVY_CLUSTERS)
        for _ in range(num_heavy):
            center_r = random.randint(0, self.grid_size - 1)
            center_c = random.randint(0, self.grid_size - 1)
            
            # Create 3×3 cluster around center
            for dr in range(-TRAFFIC_HEAVY_CLUSTER_SIZE, TRAFFIC_HEAVY_CLUSTER_SIZE + 1):
                for dc in range(-TRAFFIC_HEAVY_CLUSTER_SIZE, TRAFFIC_HEAVY_CLUSTER_SIZE + 1):
                    r = center_r + dr
                    c = center_c + dc
                    if 0 <= r < self.grid_size and 0 <= c < self.grid_size:
                        traffic_map[r][c] = 2
        
        # Mild traffic individual cells (3-6 cells)
        num_mild = random.randint(*TRAFFIC_MILD_CELLS)
        for _ in range(num_mild):
            r = random.randint(0, self.grid_size - 1)
            c = random.randint(0, self.grid_size - 1)
            if traffic_map[r][c] < 2:  # Don't overwrite heavy traffic
                traffic_map[r][c] = 1
        
        return traffic_map
    
    def _random_position(self, exclude=None):
        """Pick a random grid position, excluding specified cells."""
        exclude = exclude or []
        while True:
            r = random.randint(0, self.grid_size - 1)
            c = random.randint(0, self.grid_size - 1)
            if (r, c) not in exclude:
                return (r, c)
    
    def _random_destination(self):
        """Pick destination that is ≥ MIN_MANHATTAN_DISTANCE from pickup."""
        while True:
            dest = self._random_position(exclude=[self.agent_pos, self.passenger_pos])
            manhattan = (
                abs(dest[0] - self.passenger_pos[0]) + 
                abs(dest[1] - self.passenger_pos[1])
            )
            if manhattan >= MIN_MANHATTAN_DISTANCE:
                return dest
    
    def get_state(self):
        """
        Return the current state as a tuple for use in RL algorithms.
        State = (agent_r, agent_c, pass_r, pass_c, dest_r, dest_c, picked_up)
        """
        return (
            self.agent_pos[0],
            self.agent_pos[1],
            self.passenger_pos[0],
            self.passenger_pos[1],
            self.destination_pos[0],
            self.destination_pos[1],
            1 if self.passenger_picked_up else 0
        )
    
    def step(self, action):
        """
        Execute one environment step.
        
        Args:
            action (int): 0=up, 1=down, 2=left, 3=right
        
        Returns:
            (next_state, reward, done, info)
        """
        self.episode_steps += 1
        self.steps_remaining -= 1
        
        # Apply action (deterministic movement with boundary clamping)
        next_pos = self._apply_action(self.agent_pos, action)
        
        # Calculate reward
        reward = REWARDS['step']  # Base: -1 per step
        
        # ── TRAFFIC PENALTIES ──────────────────────────────────────────
        traffic_level = self.traffic_map[next_pos[0]][next_pos[1]]
        
        # Stochastic traffic spike
        if random.random() < TRAFFIC_SPIKE_PROBABILITY:
            traffic_level = 2  # Surprise spike
        
        if traffic_level == 2:
            reward += REWARDS['traffic_heavy']
        elif traffic_level == 1:
            reward += REWARDS['traffic_mild']
        
        # ── PASSENGER PICKUP ───────────────────────────────────────────
        picked_up_this_step = False
        if not self.passenger_picked_up and next_pos == self.passenger_pos:
            picked_up_this_step = True
            reward += REWARDS['pickup']
        
        # ── DROP-OFF (EPISODE TERMINATION) ─────────────────────────────
        done = False
        if self.passenger_picked_up and next_pos == self.destination_pos:
            # Efficiency bonus: faster = better (up to +15)
            steps_used = self.episode_steps
            efficiency_bonus = max(0, (self.max_steps - steps_used) // 8)
            reward += REWARDS['dropoff'] + efficiency_bonus
            done = True
        
        # ── TIMEOUT (EPISODE TERMINATION) ──────────────────────────────
        if self.steps_remaining <= 0 and not done:
            reward += REWARDS['timeout']
            done = True
        
        # Update state
        self.agent_pos = next_pos
        if picked_up_this_step:
            self.passenger_picked_up = True
        
        self.episode_reward += reward
        
        next_state = self.get_state()
        return next_state, reward, done, {
            'episode': self.episode_num,
            'steps': self.episode_steps,
            'total_reward': self.episode_reward,
            'done_reason': 'drop_off' if done and self.passenger_picked_up else 'timeout' if done else 'ongoing'
        }
    
    def _apply_action(self, pos, action):
        """Apply action to position, clamping to grid boundaries."""
        r, c = pos
        if action == 0:  # up
            r = max(0, r - 1)
        elif action == 1:  # down
            r = min(self.grid_size - 1, r + 1)
        elif action == 2:  # left
            c = max(0, c - 1)
        elif action == 3:  # right
            c = min(self.grid_size - 1, c + 1)
        return (r, c)
    
    def render(self, show_traffic=True):
        """
        Print ASCII representation of the environment.
        """
        grid = [['.' for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        
        # Mark traffic
        if show_traffic:
            for r in range(self.grid_size):
                for c in range(self.grid_size):
                    if self.traffic_map[r][c] == 2:
                        grid[r][c] = 'H'  # Heavy
                    elif self.traffic_map[r][c] == 1:
                        grid[r][c] = 'M'  # Mild
        
        # Mark positions
        grid[self.agent_pos[0]][self.agent_pos[1]] = 'A'  # Agent
        if not self.passenger_picked_up:
            grid[self.passenger_pos[0]][self.passenger_pos[1]] = 'P'  # Passenger
        grid[self.destination_pos[0]][self.destination_pos[1]] = 'D'  # Destination
        
        print("\nEpisode {}, Steps: {}/{}, Reward: {:.1f}".format(
            self.episode_num, self.episode_steps, self.max_steps, self.episode_reward
        ))
        print("Legend: A=Agent, P=Passenger, D=Destination, H=Heavy traffic, M=Mild traffic")
        for row in grid:
            print(' '.join(row))


# ──────────────────────────────────────────────────────────────────────────
# Example usage
# ──────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    env = TaxiEnvironment()
    state = env.reset()
    print("Initial state:", state)
    env.render()
    
    # Take a random action
    next_state, reward, done, info = env.step(random.randint(0, 3))
    print("\nAfter action:")
    print("  Next state:", next_state)
    print("  Reward:", reward)
    print("  Done:", done)
    env.render()

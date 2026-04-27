"""
rl_algorithms.py
================
Base class for Reinforcement Learning algorithms.

This module provides the abstract interface that all RL algorithms
(Q-Learning, SARSA, etc.) must implement.

CORE CONCEPTS:
──────────────
- State (S): Current configuration of the environment
- Action (A): Decision the agent takes
- Reward (R): Feedback from the environment
- Q-value: Estimated cumulative future reward for action in state
- Policy: Strategy for choosing actions (deterministic or stochastic)
"""

import random
from abc import ABC, abstractmethod
from config import DEFAULT_ALPHA, DEFAULT_GAMMA, DEFAULT_EPSILON, DEFAULT_EPSILON_DECAY, MIN_EPSILON, NUM_ACTIONS


class RLAlgorithm(ABC):
    """
    Abstract base class for Reinforcement Learning algorithms.
    
    All RL algorithms must implement:
    1. choose_action(state) - Select action using current policy
    2. update_q_table(state, action, reward, next_state, done) - Update Q-values
    3. decay_epsilon() - Reduce exploration over time
    """
    
    def __init__(self, alpha=DEFAULT_ALPHA, gamma=DEFAULT_GAMMA, epsilon=DEFAULT_EPSILON, 
                 epsilon_decay=DEFAULT_EPSILON_DECAY, epsilon_min=MIN_EPSILON):
        """
        Initialize the RL algorithm with hyperparameters.
        
        Args:
            alpha (float): Learning rate [0, 1]
              Controls how much new information overrides old Q-values
              Higher α = faster learning (but potentially unstable)
              Lower α = conservative learning
            
            gamma (float): Discount factor [0, 1]
              Determines importance of future rewards
              γ=0: Only immediate rewards matter (myopic)
              γ=1: Future rewards are as important as immediate (farsighted)
            
            epsilon (float): Initial exploration rate [0, 1]
              Probability of taking random action (exploration)
              ε=1.0: Always explore (random actions)
              ε=0.0: Never explore (greedy exploitation)
            
            epsilon_decay (float): Decay factor per episode [0.9, 0.999]
              How quickly exploration decreases
              Higher = slower decay (more exploration time)
              Lower = faster decay (quicker shift to exploitation)
            
            epsilon_min (float): Minimum exploration rate
              Prevents exploration from dropping to zero
              Ensures occasional exploration even after convergence
        """
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        
        # Q-table: maps state → [Q(s,a0), Q(s,a1), Q(s,a2), Q(s,a3)]
        self.q_table = {}
        
        # Statistics
        self.update_count = 0
        self.episode_count = 0
    
    def _state_to_key(self, state):
        """Convert state tuple to Q-table key (for hashability)."""
        return str(state)
    
    def _get_q_values(self, state):
        """
        Get Q-value array for a state, initializing to zeros if new.
        """
        key = self._state_to_key(state)
        if key not in self.q_table:
            self.q_table[key] = [0.0] * NUM_ACTIONS
        return self.q_table[key]
    
    def choose_action(self, state, use_epsilon_greedy=True):
        """
        Select an action using ε-greedy policy.
        
        ε-Greedy strategy:
          - With probability ε: choose random action (EXPLORE)
          - With probability 1-ε: choose best known action (EXPLOIT)
        
        Args:
            state: Current state
            use_epsilon_greedy (bool): If False, use pure greedy (no randomness)
        
        Returns:
            int: Action index (0-3)
        """
        if use_epsilon_greedy and random.random() < self.epsilon:
            # EXPLORATION: random action
            return random.randint(0, NUM_ACTIONS - 1)
        else:
            # EXPLOITATION: greedy action
            q_values = self._get_q_values(state)
            max_q = max(q_values)
            # In case of tie, pick randomly among max-Q actions
            best_actions = [a for a in range(NUM_ACTIONS) if q_values[a] == max_q]
            return random.choice(best_actions)
    
    def get_best_action(self, state):
        """Get the greedy (best known) action for a state."""
        q_values = self._get_q_values(state)
        max_q = max(q_values)
        best_actions = [a for a in range(NUM_ACTIONS) if q_values[a] == max_q]
        return random.choice(best_actions)
    
    @abstractmethod
    def update_q_table(self, state, action, reward, next_state, done):
        """
        Update Q-values based on experience (state, action, reward, next_state).
        
        This is the core of the RL algorithm - must be implemented by subclasses.
        
        Args:
            state: Current state before action
            action: Action taken
            reward: Reward received
            next_state: State after action
            done: Whether episode ended
        """
        pass
    
    def decay_epsilon(self):
        """
        Reduce exploration rate (epsilon) over time.
        Called at the end of each episode to gradually shift from exploration to exploitation.
        """
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
        self.episode_count += 1
    
    def get_stats(self):
        """Return algorithm statistics."""
        return {
            'q_table_size': len(self.q_table),
            'epsilon': self.epsilon,
            'alpha': self.alpha,
            'gamma': self.gamma,
            'episode_count': self.episode_count,
            'update_count': self.update_count
        }
    
    def reset(self):
        """Reset Q-table for fresh training."""
        self.q_table = {}
        self.update_count = 0
        self.episode_count = 0
        self.epsilon = DEFAULT_EPSILON


# ──────────────────────────────────────────────────────────────────────────
# Example / Test
# ──────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Base RL Algorithm class - see q_learning.py and sarsa.py for implementations")

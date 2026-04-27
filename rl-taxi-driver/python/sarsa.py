"""
sarsa.py
========
SARSA: ON-POLICY Reinforcement Learning Algorithm

ALGORITHM: SARSA (State-Action-Reward-State-Action)
════════════════════════════════════════════════════════════════════════════

DEFINITION:
───────────
SARSA is an ON-POLICY value-based RL algorithm that learns the action-value
function Q(s,a) by following an exploration policy. The name comes from the
algorithm's tuple: (State, Action, Reward, State, Action).

KEY CHARACTERISTIC: ON-POLICY
──────────────────────────────
SARSA learns the value of the policy being followed.
This means:
  • The agent explores using ε-greedy
  • Q-table is updated assuming the SAME action selection policy
  • The next action to evaluate is the one ACTUALLY taken (not the best one)
  • This makes SARSA more conservative but stable

COMPARISON WITH Q-LEARNING:
────────────────────────────
The critical difference in the update rule:

Q-Learning (OFF-POLICY):
  Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]
  Looks at BEST possible next action (ignores exploration)

SARSA (ON-POLICY):
  Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]
  Looks at ACTUAL next action (a' is really selected)

UPDATE RULE:
────────────
Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]

Breaking this down:
  • Q(s,a):        Current estimate of action value
  • α:             Learning rate
  • r:             Immediate reward
  • γ·Q(s',a'):    Discounted value of NEXT ACTION ACTUALLY TAKEN
  • [r + γ·Q(s',a') - Q(s,a)]: Temporal Difference (TD) error

Why "a'" (next action) matters in SARSA:
──────────────────────────────────────────
In SARSA, we must know the next action BEFORE we can update:
  1. Agent is in state s
  2. Agent takes action a (ε-greedy)
  3. Receives reward r, moves to s'
  4. Agent chooses next action a' (using same ε-greedy policy)
  5. NOW we can update Q(s,a) using the value of Q(s',a')

This is different from Q-Learning where we don't need step 4 - we can just
look at the best possible Q(s',·) value.

TAXI DRIVER EXAMPLE:
────────────────────
State: (taxi_position, passenger_position, destination)

SARSA approach:
  "I'm at (0,0). I'll take a RANDOM action because I'm exploring.
   I move Right to (0,1). Now I look at what action I would take next
   if I'm in (0,1)... maybe it's also random. I use that ACTION's Q-value
   to update my Q(0,0,Right)."

CONVERGENCE GUARANTEE:
──────────────────────
SARSA converges to the optimal policy for the ε-greedy exploration strategy
(not necessarily the globally optimal policy). Conditions:
  • All (state, action) pairs visited infinitely often
  • Exploration doesn't decay to zero entirely (maintain ε > 0)
  • α decreases appropriately

PRACTICAL ADVANTAGES:
──────────────────────
✓ Stable during learning (no overestimation)
✓ Safe in cliff environments (doesn't take risky shortcuts)
✓ Learns policy-specific value (what YOU will actually get)
✓ Simple to understand and implement

PRACTICAL DISADVANTAGES:
─────────────────────────
✗ Slower convergence than Q-Learning
✗ Less sample efficient
✗ Can converge to suboptimal policies if exploration is poor
✗ Biased toward the exploration policy used

REAL-WORLD ANALOGY:
────────────────────
Imagine learning to drive with a nervous instructor:

Q-Learning: "I'll learn based on the BEST possible driving decisions,
             regardless of what I actually do while learning."
  → You might practice reckless moves because you know the best outcome
  
SARSA: "I'll learn based on the ACTUAL decisions I make while learning,
        with my nervous instructor."
  → You're cautious during learning, so you learn cautious driving habits
  → You might miss that cutting across the grass is actually faster

WHEN TO USE:
─────────────
Q-Learning:
  ✓ When you want the optimal policy regardless of learning process
  ✓ When sample efficiency is critical
  ✓ For offline learning from previous data

SARSA:
  ✓ When safety during learning matters
  ✓ For on-policy evaluation
  ✓ When the exploration policy reflects actual operating conditions
"""

from rl_algorithms import RLAlgorithm
from config import NUM_ACTIONS


class SARSA(RLAlgorithm):
    """
    SARSA implementation (Rummery & Niranjan, 1994).
    
    An on-policy temporal difference learning algorithm that learns
    the value of the policy being followed.
    """
    
    def __init__(self, alpha=0.1, gamma=0.9, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.05):
        """
        Initialize SARSA agent.
        
        Args:
            alpha: Learning rate
            gamma: Discount factor
            epsilon: Exploration rate
            epsilon_decay: Decay factor per episode
            epsilon_min: Minimum exploration rate
        """
        super().__init__(alpha, gamma, epsilon, epsilon_decay, epsilon_min)
        self.algorithm_name = "SARSA (On-Policy)"
    
    def update_q_table(self, state, action, reward, next_state, next_action, done):
        """
        Update Q-table using SARSA update rule.
        
        Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]
        
        Note: Unlike Q-Learning, SARSA requires the NEXT ACTION that was taken.
        
        Args:
            state: Current state
            action: Action taken (0-3)
            reward: Reward received
            next_state: Resulting state
            next_action: Action to be taken in next_state (CRITICAL for SARSA)
            done: Whether episode terminated
        """
        # Get Q-values
        current_q_values = self._get_q_values(state)
        next_q_values = self._get_q_values(next_state)
        
        # SARSA: Use Q-value of ACTUAL next action (not max)
        # This is what makes it on-policy
        if done:
            # Episode ended - no future value
            next_q_value = 0.0
        else:
            # On-policy: Use the Q-value of the action we ACTUALLY will take
            next_q_value = next_q_values[next_action]
        
        # Compute temporal difference (TD) error
        old_q = current_q_values[action]
        td_target = reward + self.gamma * next_q_value
        td_error = td_target - old_q
        
        # Update Q-value: Q ← Q + α·TD_error
        current_q_values[action] += self.alpha * td_error
        
        self.update_count += 1
    
    def update_q_table_simple(self, state, action, reward, next_state, done):
        """
        Simple update method that selects next action internally.
        
        This is an alternative interface for SARSA where the algorithm
        chooses the next action itself using the current policy.
        """
        next_action = self.choose_action(next_state, use_epsilon_greedy=True)
        self.update_q_table(state, action, reward, next_state, next_action, done)
    
    def get_algorithm_info(self):
        """Return information about this algorithm."""
        return {
            'name': 'SARSA (On-Policy)',
            'policy_type': 'On-Policy',
            'value_type': 'Action-Value (Q-function)',
            'update_rule': 'Q(s,a) ← Q(s,a) + α[r + γ·Q(s\',a\') - Q(s,a)]',
            'temporal_difference': 'TD-Learning',
            'exploration': 'ε-Greedy',
            'paper': 'Rummery & Niranjan (1994)'
        }


# ──────────────────────────────────────────────────────────────────────────
# Example usage and testing
# ──────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from environment import TaxiEnvironment
    import random
    
    print("═" * 80)
    print("SARSA EXAMPLE TRAINING")
    print("═" * 80)
    
    env = TaxiEnvironment()
    agent = SARSA(alpha=0.1, gamma=0.9, epsilon=1.0, epsilon_decay=0.995)
    
    print(f"\nAlgorithm: {agent.algorithm_name}")
    print(f"Info: {agent.get_algorithm_info()}")
    
    # Train for a few episodes
    num_episodes = 10
    episode_rewards = []
    
    for episode in range(num_episodes):
        state = env.reset()
        episode_reward = 0
        done = False
        steps = 0
        
        # SARSA-specific: get initial action
        action = agent.choose_action(state)
        
        while not done and steps < 200:
            # Environment transitions
            next_state, reward, done, info = env.step(action)
            
            # SARSA-specific: must choose next action BEFORE updating
            next_action = agent.choose_action(next_state) if not done else 0
            
            # Agent learns (SARSA update)
            agent.update_q_table(state, action, reward, next_state, next_action, done)
            
            episode_reward += reward
            state = next_state
            action = next_action  # Critical: use next_action in next iteration
            steps += 1
        
        # Decay exploration at end of episode
        agent.decay_epsilon()
        episode_rewards.append(episode_reward)
        
        print(f"Episode {episode+1:2d} | Reward: {episode_reward:6.1f} | "
              f"ε: {agent.epsilon:.4f} | Q-table size: {len(agent.q_table)}")
    
    print(f"\nAverage reward (last 5): {sum(episode_rewards[-5:]) / 5:.1f}")
    print(f"Q-table entries: {len(agent.q_table)}")
    print(f"Total updates: {agent.update_count}")

"""
q_learning.py
==============
Q-Learning: OFF-POLICY Reinforcement Learning Algorithm

ALGORITHM: Q-LEARNING (Watkins & Dayan, 1992)
════════════════════════════════════════════════════════════════════════════

DEFINITION:
───────────
Q-Learning is an OFF-POLICY value-based RL algorithm that learns the optimal
action-value function Q*(s,a) - the maximum expected cumulative reward when
taking action a in state s and following the optimal policy thereafter.

KEY CHARACTERISTIC: OFF-POLICY
────────────────────────────────
Q-Learning learns the optimal policy while following an exploration policy.
This means:
  • The agent explores using ε-greedy (random + greedy mix)
  • But Q-table is updated assuming the BEST possible next action
  • This allows learning of optimal policy faster than on-policy methods

UPDATE RULE:
────────────
Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]

Breaking this down:
  • Q(s,a):          Current estimate of action value
  • α:               Learning rate (how much to update)
  • r:               Immediate reward received
  • γ·max(Q(s',a')): Discounted maximum future reward
  • [r + γ·max(Q(s',a')) - Q(s,a)]: Temporal Difference (TD) error
  
INTUITION:
──────────
The agent keeps track of how valuable each (state, action) pair is.
When it discovers a better route, it updates its beliefs about future rewards.
Over time, the Q-table converges to the optimal action-value function.

CONVERGENCE GUARANTEE:
──────────────────────
Under certain conditions (exploration + bounded rewards), Q-Learning converges
to the optimal policy:
  • Must visit all (state, action) pairs infinitely often
  • α decreases over time (or constant α with sufficient exploration)

TAXI DRIVER EXAMPLE:
────────────────────
State: (taxi_position, passenger_position, destination)
Actions: Up, Down, Left, Right
Rewards: +10 (pickup), +20 (dropoff), -1 (step), -5 (traffic)

The agent learns: "When passenger is at (2,3) and I'm at (0,0),
                   moving RIGHT is worth -1 now but leads to better future states"

After many episodes, the Q-table encodes an implicit policy:
  "Always pick the action with highest Q-value in current state"

COMPARISON WITH SARSA:
──────────────────────
Q-Learning vs SARSA - the key difference:
  
  Q-Learning (OFF-POLICY):
    Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]
    Uses MAXIMUM next Q-value (ignores exploration)
    Learns faster but less stable during learning
    
  SARSA (ON-POLICY):
    Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]
    Uses ACTUAL next action chosen by policy
    Learns slower but more cautious during learning

PRACTICAL ADVANTAGES:
──────────────────────
✓ Faster convergence than SARSA
✓ Can learn from demonstrations
✓ Works well when exploration policy is random
✓ Sample efficient in many domains

PRACTICAL DISADVANTAGES:
─────────────────────────
✗ Can overestimate Q-values (addressed by Double Q-Learning)
✗ High variance in early learning
✗ May fail with function approximation
"""

from rl_algorithms import RLAlgorithm
from config import NUM_ACTIONS


class QLearning(RLAlgorithm):
    """
    Q-Learning implementation (Watkins & Dayan, 1992).
    
    An off-policy temporal difference learning algorithm that learns
    the optimal action-value function.
    """
    
    def __init__(self, alpha=0.1, gamma=0.9, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.05):
        """
        Initialize Q-Learning agent.
        
        Args:
            alpha: Learning rate
            gamma: Discount factor
            epsilon: Exploration rate
            epsilon_decay: Decay factor per episode
            epsilon_min: Minimum exploration rate
        """
        super().__init__(alpha, gamma, epsilon, epsilon_decay, epsilon_min)
        self.algorithm_name = "Q-Learning (Off-Policy)"
    
    def update_q_table(self, state, action, reward, next_state, done):
        """
        Update Q-table using Q-Learning update rule.
        
        Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]
        
        Args:
            state: Current state
            action: Action taken (0-3)
            reward: Reward received
            next_state: Resulting state
            done: Whether episode terminated
        """
        # Get Q-values for current and next state
        current_q_values = self._get_q_values(state)
        next_q_values = self._get_q_values(next_state)
        
        # Q-LEARNING: Use MAXIMUM Q-value of next state (greedy)
        # This is what makes it off-policy
        if done:
            # Episode ended - no future value
            max_next_q = 0.0
        else:
            # Off-policy: Assume we'll take the BEST action in next state
            max_next_q = max(next_q_values)
        
        # Compute temporal difference (TD) error
        old_q = current_q_values[action]
        td_target = reward + self.gamma * max_next_q
        td_error = td_target - old_q
        
        # Update Q-value: Q ← Q + α·TD_error
        current_q_values[action] += self.alpha * td_error
        
        self.update_count += 1
    
    def get_algorithm_info(self):
        """Return information about this algorithm."""
        return {
            'name': 'Q-Learning (Off-Policy)',
            'policy_type': 'Off-Policy',
            'value_type': 'Action-Value (Q-function)',
            'update_rule': 'Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s\',a\')) - Q(s,a)]',
            'temporal_difference': 'TD-Learning',
            'exploration': 'ε-Greedy',
            'paper': 'Watkins & Dayan (1992)'
        }


# ──────────────────────────────────────────────────────────────────────────
# Example usage and testing
# ──────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from environment import TaxiEnvironment
    import random
    
    print("═" * 80)
    print("Q-LEARNING EXAMPLE TRAINING")
    print("═" * 80)
    
    env = TaxiEnvironment()
    agent = QLearning(alpha=0.1, gamma=0.9, epsilon=1.0, epsilon_decay=0.995)
    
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
        
        while not done and steps < 200:
            # Agent chooses action using ε-greedy
            action = agent.choose_action(state)
            
            # Environment transitions
            next_state, reward, done, info = env.step(action)
            
            # Agent learns (Q-Learning update)
            agent.update_q_table(state, action, reward, next_state, done)
            
            episode_reward += reward
            state = next_state
            steps += 1
        
        # Decay exploration at end of episode
        agent.decay_epsilon()
        episode_rewards.append(episode_reward)
        
        print(f"Episode {episode+1:2d} | Reward: {episode_reward:6.1f} | "
              f"ε: {agent.epsilon:.4f} | Q-table size: {len(agent.q_table)}")
    
    print(f"\nAverage reward (last 5): {sum(episode_rewards[-5:]) / 5:.1f}")
    print(f"Q-table entries: {len(agent.q_table)}")
    print(f"Total updates: {agent.update_count}")

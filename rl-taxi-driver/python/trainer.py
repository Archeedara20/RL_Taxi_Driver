"""
trainer.py
==========
Training script for RL agents on the Taxi Driver environment.

This module provides:
  • Training loop for Q-Learning and SARSA agents
  • Performance comparison between algorithms
  • Learning curve analysis
  • Q-table persistence
"""

import json
import pickle
from environment import TaxiEnvironment
from q_learning import QLearning
from sarsa import SARSA
from config import MAX_STEPS_PER_EPISODE


class RLTrainer:
    """Trainer for RL agents on the Taxi environment."""
    
    def __init__(self, agent, env=None):
        """
        Initialize trainer.
        
        Args:
            agent: RL algorithm instance (QLearning or SARSA)
            env: TaxiEnvironment instance (creates new if None)
        """
        self.agent = agent
        self.env = env or TaxiEnvironment()
        
        self.episode_rewards = []
        self.episode_lengths = []
        self.success_count = 0
        self.timeout_count = 0
    
    def train(self, num_episodes=100, verbose=True):
        """
        Train the agent for specified episodes.
        
        Args:
            num_episodes: Number of episodes to train
            verbose: Print progress every 10 episodes
        
        Returns:
            dict: Training statistics
        """
        print(f"\n{'='*80}")
        print(f"Training {self.agent.algorithm_name}")
        print(f"{'='*80}")
        print(f"Episodes: {num_episodes}")
        print(f"Alpha (α): {self.agent.alpha}")
        print(f"Gamma (γ): {self.agent.gamma}")
        print(f"Initial Epsilon (ε): {self.agent.epsilon}")
        print(f"Epsilon Decay: {self.agent.epsilon_decay}")
        
        for episode in range(num_episodes):
            state = self.env.reset()
            episode_reward = 0
            done = False
            steps = 0
            
            # SARSA needs special handling for action selection
            if isinstance(self.agent, SARSA):
                action = self.agent.choose_action(state)
                
                while not done and steps < MAX_STEPS_PER_EPISODE:
                    next_state, reward, done, info = self.env.step(action)
                    next_action = self.agent.choose_action(next_state) if not done else 0
                    
                    self.agent.update_q_table(state, action, reward, next_state, next_action, done)
                    
                    episode_reward += reward
                    state = next_state
                    action = next_action
                    steps += 1
            else:
                # Q-Learning uses simpler update
                while not done and steps < MAX_STEPS_PER_EPISODE:
                    action = self.agent.choose_action(state)
                    next_state, reward, done, info = self.env.step(action)
                    
                    self.agent.update_q_table(state, action, reward, next_state, done)
                    
                    episode_reward += reward
                    state = next_state
                    steps += 1
            
            # Track statistics
            self.episode_rewards.append(episode_reward)
            self.episode_lengths.append(steps)
            
            if info['done_reason'] == 'drop_off':
                self.success_count += 1
            elif info['done_reason'] == 'timeout':
                self.timeout_count += 1
            
            # Decay exploration
            self.agent.decay_epsilon()
            
            # Print progress
            if verbose and (episode + 1) % max(1, num_episodes // 10) == 0:
                avg_reward = sum(self.episode_rewards[-10:]) / min(10, len(self.episode_rewards))
                success_rate = self.success_count / (episode + 1)
                print(f"Episode {episode+1:4d} | Avg Reward: {avg_reward:7.1f} | "
                      f"Success: {success_rate*100:5.1f}% | ε: {self.agent.epsilon:.4f}")
        
        return self.get_training_stats()
    
    def evaluate(self, num_episodes=10, use_greedy=True):
        """
        Evaluate agent performance after training.
        
        Args:
            num_episodes: Number of evaluation episodes
            use_greedy: Use greedy policy (no exploration)
        
        Returns:
            dict: Evaluation metrics
        """
        print(f"\n{'='*80}")
        print(f"Evaluating {self.agent.algorithm_name} (Greedy: {use_greedy})")
        print(f"{'='*80}")
        
        eval_rewards = []
        eval_lengths = []
        eval_successes = 0
        
        for episode in range(num_episodes):
            state = self.env.reset()
            episode_reward = 0
            done = False
            steps = 0
            
            while not done and steps < MAX_STEPS_PER_EPISODE:
                action = self.agent.get_best_action(state) if use_greedy else self.agent.choose_action(state)
                next_state, reward, done, info = self.env.step(action)
                
                episode_reward += reward
                state = next_state
                steps += 1
                
                if info['done_reason'] == 'drop_off':
                    eval_successes += 1
            
            eval_rewards.append(episode_reward)
            eval_lengths.append(steps)
        
        avg_reward = sum(eval_rewards) / len(eval_rewards)
        avg_steps = sum(eval_lengths) / len(eval_lengths)
        success_rate = eval_successes / num_episodes
        
        print(f"Average Reward: {avg_reward:.1f}")
        print(f"Average Steps: {avg_steps:.1f}")
        print(f"Success Rate: {success_rate*100:.1f}%")
        
        return {
            'avg_reward': avg_reward,
            'avg_steps': avg_steps,
            'success_rate': success_rate
        }
    
    def get_training_stats(self):
        """Get training statistics."""
        avg_reward = sum(self.episode_rewards) / len(self.episode_rewards)
        avg_steps = sum(self.episode_lengths) / len(self.episode_lengths)
        success_rate = self.success_count / len(self.episode_rewards)
        
        return {
            'algorithm': self.agent.algorithm_name,
            'episodes_trained': len(self.episode_rewards),
            'total_updates': self.agent.update_count,
            'q_table_size': len(self.agent.q_table),
            'avg_reward': avg_reward,
            'avg_steps': avg_steps,
            'best_reward': max(self.episode_rewards),
            'success_count': self.success_count,
            'success_rate': success_rate,
            'timeout_count': self.timeout_count,
            'final_epsilon': self.agent.epsilon
        }
    
    def save_agent(self, filename):
        """Save trained agent Q-table."""
        with open(filename, 'wb') as f:
            pickle.dump(self.agent.q_table, f)
        print(f"Agent saved to {filename}")
    
    def load_agent(self, filename):
        """Load trained agent Q-table."""
        with open(filename, 'rb') as f:
            self.agent.q_table = pickle.load(f)
        print(f"Agent loaded from {filename}")


def compare_algorithms():
    """Compare Q-Learning and SARSA on the same environment."""
    
    print("\n" + "="*80)
    print("ALGORITHM COMPARISON: Q-Learning vs SARSA")
    print("="*80 + "\n")
    
    # Create shared environment
    env = TaxiEnvironment()
    
    # Train Q-Learning
    qlearn_agent = QLearning(alpha=0.1, gamma=0.9, epsilon=1.0, epsilon_decay=0.995)
    qlearn_trainer = RLTrainer(qlearn_agent, env)
    qlearn_stats = qlearn_trainer.train(num_episodes=100, verbose=True)
    qlearn_eval = qlearn_trainer.evaluate(num_episodes=20, use_greedy=True)
    
    # Reset environment
    env = TaxiEnvironment()
    
    # Train SARSA
    sarsa_agent = SARSA(alpha=0.1, gamma=0.9, epsilon=1.0, epsilon_decay=0.995)
    sarsa_trainer = RLTrainer(sarsa_agent, env)
    sarsa_stats = sarsa_trainer.train(num_episodes=100, verbose=True)
    sarsa_eval = sarsa_trainer.evaluate(num_episodes=20, use_greedy=True)
    
    # Print comparison
    print("\n" + "="*80)
    print("COMPARISON RESULTS")
    print("="*80 + "\n")
    
    print("Q-LEARNING (OFF-POLICY)")
    print("-" * 40)
    print(f"  Training Avg Reward: {qlearn_stats['avg_reward']:.1f}")
    print(f"  Success Rate: {qlearn_stats['success_rate']*100:.1f}%")
    print(f"  Q-table Size: {qlearn_stats['q_table_size']}")
    print(f"  Evaluation Avg Reward: {qlearn_eval['avg_reward']:.1f}")
    print(f"  Evaluation Success: {qlearn_eval['success_rate']*100:.1f}%")
    
    print("\nSARSA (ON-POLICY)")
    print("-" * 40)
    print(f"  Training Avg Reward: {sarsa_stats['avg_reward']:.1f}")
    print(f"  Success Rate: {sarsa_stats['success_rate']*100:.1f}%")
    print(f"  Q-table Size: {sarsa_stats['q_table_size']}")
    print(f"  Evaluation Avg Reward: {sarsa_eval['avg_reward']:.1f}")
    print(f"  Evaluation Success: {sarsa_eval['success_rate']*100:.1f}%")
    
    print("\nKEY OBSERVATIONS")
    print("-" * 40)
    if qlearn_eval['avg_reward'] > sarsa_eval['avg_reward']:
        print("✓ Q-Learning achieved higher evaluation reward (faster convergence)")
    else:
        print("✓ SARSA achieved higher evaluation reward (more conservative)")
    
    print("\n" + "="*80 + "\n")


# ──────────────────────────────────────────────────────────────────────────
# Main execution
# ──────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Run comparison
    compare_algorithms()
    
    # Or train single agent:
    # env = TaxiEnvironment()
    # agent = QLearning(alpha=0.1, gamma=0.9, epsilon=1.0, epsilon_decay=0.995)
    # trainer = RLTrainer(agent, env)
    # trainer.train(num_episodes=200)
    # trainer.evaluate(num_episodes=50, use_greedy=True)

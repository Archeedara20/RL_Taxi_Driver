"""
visualize_algorithms.py
=======================
Comprehensive visualization script for SARSA and Q-Learning algorithms.

This script:
1. Trains both algorithms independently
2. Generates individual algorithm graphs
3. Creates comparative analysis graphs
4. Exports visualizations and data
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import seaborn as sns
import pandas as pd
from pathlib import Path

from environment import TaxiEnvironment
from q_learning import QLearning
from sarsa import SARSA
from trainer import RLTrainer
from config import DEFAULT_ALPHA, DEFAULT_GAMMA, DEFAULT_EPSILON, DEFAULT_EPSILON_DECAY


class AlgorithmComparator:
    """Compares SARSA and Q-Learning algorithms."""
    
    def __init__(self, num_episodes=500):
        self.num_episodes = num_episodes
        self.results = {}
        self.output_dir = Path(__file__).parent.parent / "graphs"
        self.output_dir.mkdir(exist_ok=True)
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (14, 10)
        plt.rcParams['font.size'] = 10
    
    def train_algorithms(self):
        """Train both algorithms and store results."""
        print("\n" + "="*80)
        print("TRAINING ALGORITHMS")
        print("="*80)
        
        # Train Q-Learning
        print("\n[1/2] Training Q-Learning...")
        env_ql = TaxiEnvironment()
        ql_agent = QLearning(
            alpha=DEFAULT_ALPHA,
            gamma=DEFAULT_GAMMA,
            epsilon=DEFAULT_EPSILON,
            epsilon_decay=DEFAULT_EPSILON_DECAY
        )
        ql_trainer = RLTrainer(ql_agent, env_ql)
        ql_trainer.train(num_episodes=self.num_episodes, verbose=False)
        
        self.results['q_learning'] = {
            'trainer': ql_trainer,
            'agent': ql_agent,
            'rewards': ql_trainer.episode_rewards,
            'lengths': ql_trainer.episode_lengths,
            'success_count': ql_trainer.success_count,
            'timeout_count': ql_trainer.timeout_count
        }
        
        # Train SARSA
        print("[2/2] Training SARSA...")
        env_sarsa = TaxiEnvironment()
        sarsa_agent = SARSA(
            alpha=DEFAULT_ALPHA,
            gamma=DEFAULT_GAMMA,
            epsilon=DEFAULT_EPSILON,
            epsilon_decay=DEFAULT_EPSILON_DECAY
        )
        sarsa_trainer = RLTrainer(sarsa_agent, env_sarsa)
        sarsa_trainer.train(num_episodes=self.num_episodes, verbose=False)
        
        self.results['sarsa'] = {
            'trainer': sarsa_trainer,
            'agent': sarsa_agent,
            'rewards': sarsa_trainer.episode_rewards,
            'lengths': sarsa_trainer.episode_lengths,
            'success_count': sarsa_trainer.success_count,
            'timeout_count': sarsa_trainer.timeout_count
        }
        
        print(f"\n✓ Training completed for both algorithms ({self.num_episodes} episodes each)")
        self._print_summary()
    
    def _print_summary(self):
        """Print training summary statistics."""
        print("\n" + "="*80)
        print("TRAINING SUMMARY")
        print("="*80)
        
        for algo_name, data in self.results.items():
            print(f"\n{algo_name.upper()}:")
            print(f"  Total Episodes: {self.num_episodes}")
            print(f"  Successful Deliveries: {data['success_count']} ({100*data['success_count']/self.num_episodes:.1f}%)")
            print(f"  Timeouts: {data['timeout_count']} ({100*data['timeout_count']/self.num_episodes:.1f}%)")
            print(f"  Avg Reward: {np.mean(data['rewards']):.2f}")
            print(f"  Avg Episode Length: {np.mean(data['lengths']):.2f}")
            print(f"  Best Reward: {np.max(data['rewards']):.2f}")
            print(f"  Worst Reward: {np.min(data['rewards']):.2f}")
    
    def plot_individual_graphs(self):
        """Generate individual graphs for each algorithm."""
        print("\n" + "="*80)
        print("GENERATING INDIVIDUAL ALGORITHM GRAPHS")
        print("="*80)
        
        for algo_name, data in self.results.items():
            print(f"\nGenerating graphs for {algo_name.upper()}...")
            self._create_individual_dashboard(algo_name, data)
    
    def _create_individual_dashboard(self, algo_name, data):
        """Create a 2x2 dashboard for individual algorithm."""
        fig = plt.figure(figsize=(16, 12))
        fig.suptitle(f'{algo_name.upper()} - Learning Performance Dashboard', 
                     fontsize=18, fontweight='bold', y=0.995)
        
        gs = GridSpec(3, 2, figure=fig, hspace=0.3, wspace=0.3)
        
        rewards = data['rewards']
        lengths = data['lengths']
        success_rate = data['success_count'] / len(rewards) * 100
        timeout_rate = data['timeout_count'] / len(rewards) * 100
        
        # 1. Episode Rewards Over Time
        ax1 = fig.add_subplot(gs[0, :])
        episodes = range(len(rewards))
        ax1.plot(episodes, rewards, linewidth=1, alpha=0.6, label='Raw Reward')
        
        # Add moving average
        window = min(50, len(rewards)//5)
        moving_avg = np.convolve(rewards, np.ones(window)/window, mode='valid')
        ax1.plot(range(window-1, len(rewards)), moving_avg, linewidth=2.5, 
                label=f'{window}-Episode Moving Average', color='red')
        
        ax1.set_xlabel('Episode', fontsize=11, fontweight='bold')
        ax1.set_ylabel('Total Reward', fontsize=11, fontweight='bold')
        ax1.set_title('Episode Rewards Over Time', fontsize=12, fontweight='bold')
        ax1.legend(loc='best', fontsize=10)
        ax1.grid(True, alpha=0.3)
        ax1.axhline(y=0, color='k', linestyle='-', linewidth=0.5, alpha=0.3)
        
        # 2. Episode Length Distribution
        ax2 = fig.add_subplot(gs[1, 0])
        ax2.hist(lengths, bins=30, color='skyblue', edgecolor='black', alpha=0.7)
        ax2.axvline(np.mean(lengths), color='red', linestyle='--', linewidth=2.5, label=f'Mean: {np.mean(lengths):.1f}')
        ax2.set_xlabel('Steps per Episode', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Frequency', fontsize=11, fontweight='bold')
        ax2.set_title('Episode Length Distribution', fontsize=12, fontweight='bold')
        ax2.legend(fontsize=10)
        ax2.grid(True, alpha=0.3, axis='y')
        
        # 3. Episode Success Rate Over Time
        ax3 = fig.add_subplot(gs[1, 1])
        window = min(50, len(rewards)//5)
        success_indicators = [1 if r > np.mean(rewards) else 0 for r in rewards]
        rolling_success = np.convolve(success_indicators, np.ones(window)/window, mode='valid')
        ax3.plot(range(window-1, len(rewards)), rolling_success * 100, linewidth=2, color='green')
        ax3.fill_between(range(window-1, len(rewards)), rolling_success * 100, alpha=0.3, color='green')
        ax3.set_xlabel('Episode', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Success Rate (%)', fontsize=11, fontweight='bold')
        ax3.set_title(f'{window}-Episode Rolling Success Rate', fontsize=12, fontweight='bold')
        ax3.set_ylim([0, 100])
        ax3.grid(True, alpha=0.3)
        
        # 4. Performance Metrics Bar Chart
        ax4 = fig.add_subplot(gs[2, 0])
        metrics = ['Success\nRate', 'Timeout\nRate', 'Avg Reward\n(normalized)']
        values = [
            success_rate,
            timeout_rate,
            (np.mean(rewards) - np.min(rewards)) / (np.max(rewards) - np.min(rewards)) * 100 if np.max(rewards) != np.min(rewards) else 50
        ]
        colors_bar = ['#2ecc71', '#e74c3c', '#3498db']
        bars = ax4.bar(metrics, values, color=colors_bar, edgecolor='black', linewidth=1.5, alpha=0.8)
        ax4.set_ylabel('Percentage / Score', fontsize=11, fontweight='bold')
        ax4.set_title('Overall Performance Metrics', fontsize=12, fontweight='bold')
        ax4.set_ylim([0, 100])
        ax4.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height,
                    f'{value:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=10)
        
        # 5. Statistics Summary Table
        ax5 = fig.add_subplot(gs[2, 1])
        ax5.axis('off')
        
        stats_text = f"""
        ╔════════════════════════════════════════╗
        ║    ALGORITHM STATISTICS                ║
        ╠════════════════════════════════════════╣
        ║  Total Episodes:        {self.num_episodes:>18} ║
        ║  Successful Deliveries: {data['success_count']:>18} ║
        ║  Timeouts:              {data['timeout_count']:>18} ║
        ║                                        ║
        ║  Average Reward:        {np.mean(rewards):>18.2f} ║
        ║  Std Dev (Reward):      {np.std(rewards):>18.2f} ║
        ║  Max Reward:            {np.max(rewards):>18.2f} ║
        ║  Min Reward:            {np.min(rewards):>18.2f} ║
        ║                                        ║
        ║  Average Episode Length: {np.mean(lengths):>17.2f} ║
        ║  Max Episode Length:     {np.max(lengths):>17.0f} ║
        ║  Min Episode Length:     {np.min(lengths):>17.0f} ║
        ╚════════════════════════════════════════╝
        """
        ax5.text(0.5, 0.5, stats_text, transform=ax5.transAxes,
                fontsize=10, verticalalignment='center', horizontalalignment='center',
                fontfamily='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))
        
        plt.tight_layout()
        
        # Save figure
        filename = self.output_dir / f"{algo_name.lower()}_dashboard.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: {filename.name}")
        plt.close()
    
    def plot_comparison_graphs(self):
        """Generate comparison graphs between algorithms."""
        print("\n" + "="*80)
        print("GENERATING COMPARISON GRAPHS")
        print("="*80)
        
        self._create_comparison_dashboard()
        self._create_learning_curve_comparison()
        self._create_convergence_analysis()
        self._create_efficiency_comparison()
    
    def _create_comparison_dashboard(self):
        """Create comprehensive comparison dashboard."""
        print("\nGenerating main comparison dashboard...")
        
        fig = plt.figure(figsize=(18, 12))
        fig.suptitle('SARSA vs Q-Learning: Comprehensive Comparison', 
                     fontsize=20, fontweight='bold', y=0.995)
        
        gs = GridSpec(2, 3, figure=fig, hspace=0.35, wspace=0.3)
        
        ql_data = self.results['q_learning']
        sarsa_data = self.results['sarsa']
        
        # 1. Rewards Comparison
        ax1 = fig.add_subplot(gs[0, 0])
        episodes = range(len(ql_data['rewards']))
        ax1.plot(episodes, ql_data['rewards'], linewidth=1, alpha=0.5, label='Q-Learning', color='#3498db')
        ax1.plot(episodes, sarsa_data['rewards'], linewidth=1, alpha=0.5, label='SARSA', color='#e74c3c')
        
        # Moving averages
        window = min(50, len(ql_data['rewards'])//5)
        ql_avg = np.convolve(ql_data['rewards'], np.ones(window)/window, mode='valid')
        sarsa_avg = np.convolve(sarsa_data['rewards'], np.ones(window)/window, mode='valid')
        ax1.plot(range(window-1, len(ql_data['rewards'])), ql_avg, linewidth=2.5, color='#3498db')
        ax1.plot(range(window-1, len(sarsa_data['rewards'])), sarsa_avg, linewidth=2.5, color='#e74c3c')
        
        ax1.set_xlabel('Episode', fontsize=11, fontweight='bold')
        ax1.set_ylabel('Total Reward', fontsize=11, fontweight='bold')
        ax1.set_title('Episode Rewards Comparison', fontsize=12, fontweight='bold')
        ax1.legend(loc='best', fontsize=10)
        ax1.grid(True, alpha=0.3)
        ax1.axhline(y=0, color='k', linestyle='-', linewidth=0.5, alpha=0.3)
        
        # 2. Episode Length Comparison
        ax2 = fig.add_subplot(gs[0, 1])
        window_len = min(50, len(ql_data['lengths'])//5)
        ql_len_avg = np.convolve(ql_data['lengths'], np.ones(window_len)/window_len, mode='valid')
        sarsa_len_avg = np.convolve(sarsa_data['lengths'], np.ones(window_len)/window_len, mode='valid')
        
        ax2.plot(range(window_len-1, len(ql_data['lengths'])), ql_len_avg, linewidth=2.5, label='Q-Learning', color='#3498db')
        ax2.plot(range(window_len-1, len(sarsa_data['lengths'])), sarsa_len_avg, linewidth=2.5, label='SARSA', color='#e74c3c')
        
        ax2.set_xlabel('Episode', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Average Episode Length', fontsize=11, fontweight='bold')
        ax2.set_title('Episode Length Comparison (Smoothed)', fontsize=12, fontweight='bold')
        ax2.legend(loc='best', fontsize=10)
        ax2.grid(True, alpha=0.3)
        
        # 3. Success Rate Comparison
        ax3 = fig.add_subplot(gs[0, 2])
        algorithms = ['Q-Learning', 'SARSA']
        success_rates = [
            ql_data['success_count'] / self.num_episodes * 100,
            sarsa_data['success_count'] / self.num_episodes * 100
        ]
        timeout_rates = [
            ql_data['timeout_count'] / self.num_episodes * 100,
            sarsa_data['timeout_count'] / self.num_episodes * 100
        ]
        
        x = np.arange(len(algorithms))
        width = 0.35
        
        bars1 = ax3.bar(x - width/2, success_rates, width, label='Success Rate', color='#2ecc71', edgecolor='black', alpha=0.8)
        bars2 = ax3.bar(x + width/2, timeout_rates, width, label='Timeout Rate', color='#e74c3c', edgecolor='black', alpha=0.8)
        
        ax3.set_ylabel('Percentage (%)', fontsize=11, fontweight='bold')
        ax3.set_title('Success vs Timeout Rate', fontsize=12, fontweight='bold')
        ax3.set_xticks(x)
        ax3.set_xticklabels(algorithms, fontsize=10, fontweight='bold')
        ax3.legend(fontsize=10)
        ax3.set_ylim([0, 100])
        ax3.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax3.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        # 4. Reward Distribution Box Plot
        ax4 = fig.add_subplot(gs[1, 0])
        bp = ax4.boxplot([ql_data['rewards'], sarsa_data['rewards']], 
                          labels=['Q-Learning', 'SARSA'],
                          patch_artist=True,
                          medianprops=dict(color='red', linewidth=2),
                          boxprops=dict(facecolor='lightblue', edgecolor='black'),
                          whiskerprops=dict(linewidth=1.5),
                          capprops=dict(linewidth=1.5))
        
        colors = ['#3498db', '#e74c3c']
        for patch, color in zip(bp['boxes'], colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.6)
        
        ax4.set_ylabel('Episode Reward', fontsize=11, fontweight='bold')
        ax4.set_title('Reward Distribution Comparison', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='y')
        
        # 5. Learning Speed (First 100 episodes)
        ax5 = fig.add_subplot(gs[1, 1])
        first_episodes = min(100, self.num_episodes)
        
        ql_first = np.mean(ql_data['rewards'][:first_episodes])
        ql_mid = np.mean(ql_data['rewards'][first_episodes:2*first_episodes]) if 2*first_episodes < len(ql_data['rewards']) else np.mean(ql_data['rewards'][first_episodes:])
        
        sarsa_first = np.mean(sarsa_data['rewards'][:first_episodes])
        sarsa_mid = np.mean(sarsa_data['rewards'][first_episodes:2*first_episodes]) if 2*first_episodes < len(sarsa_data['rewards']) else np.mean(sarsa_data['rewards'][first_episodes:])
        
        phases = ['Early\n(Episodes 1-100)', 'Mid\n(Episodes 101-200)']
        ql_vals = [ql_first, ql_mid]
        sarsa_vals = [sarsa_first, sarsa_mid]
        
        x_pos = np.arange(len(phases))
        width = 0.35
        
        ax5.bar(x_pos - width/2, ql_vals, width, label='Q-Learning', color='#3498db', edgecolor='black', alpha=0.8)
        ax5.bar(x_pos + width/2, sarsa_vals, width, label='SARSA', color='#e74c3c', edgecolor='black', alpha=0.8)
        
        ax5.set_ylabel('Average Reward', fontsize=11, fontweight='bold')
        ax5.set_title('Learning Speed Comparison', fontsize=12, fontweight='bold')
        ax5.set_xticks(x_pos)
        ax5.set_xticklabels(phases, fontsize=10)
        ax5.legend(fontsize=10)
        ax5.grid(True, alpha=0.3, axis='y')
        ax5.axhline(y=0, color='k', linestyle='-', linewidth=0.5, alpha=0.3)
        
        # 6. Comparison Statistics Table
        ax6 = fig.add_subplot(gs[1, 2])
        ax6.axis('off')
        
        ql_std = np.std(ql_data['rewards'])
        sarsa_std = np.std(sarsa_data['rewards'])
        
        comparison_text = f"""
        ┌─────────────────────────────────────┐
        │  COMPARATIVE METRICS                │
        ├─────────────────────────────────────┤
        │                                     │
        │  AVERAGE REWARD                     │
        │  Q-Learning:  {np.mean(ql_data['rewards']):>10.2f}        │
        │  SARSA:       {np.mean(sarsa_data['rewards']):>10.2f}        │
        │  Winner: {'Q-Learning' if np.mean(ql_data['rewards']) > np.mean(sarsa_data['rewards']) else 'SARSA':>15}    │
        │                                     │
        │  STABILITY (Lower = Better)         │
        │  Q-Learning:  {ql_std:>10.2f}        │
        │  SARSA:       {sarsa_std:>10.2f}        │
        │  Winner: {'SARSA' if sarsa_std < ql_std else 'Q-Learning':>15}    │
        │                                     │
        │  SUCCESS RATE                       │
        │  Q-Learning:  {ql_data['success_count']/self.num_episodes*100:>9.1f}%     │
        │  SARSA:       {sarsa_data['success_count']/self.num_episodes*100:>9.1f}%     │
        │  Winner: {'Q-Learning' if ql_data['success_count'] > sarsa_data['success_count'] else 'SARSA':>15}    │
        │                                     │
        └─────────────────────────────────────┘
        """
        ax6.text(0.5, 0.5, comparison_text, transform=ax6.transAxes,
                fontsize=9.5, verticalalignment='center', horizontalalignment='center',
                fontfamily='monospace', bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.4))
        
        plt.tight_layout()
        
        filename = self.output_dir / "comparison_dashboard.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: {filename.name}")
        plt.close()
    
    def _create_learning_curve_comparison(self):
        """Create detailed learning curve comparison."""
        print("Generating learning curve comparison...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        fig.suptitle('Learning Curves: SARSA vs Q-Learning', fontsize=16, fontweight='bold')
        
        ql_data = self.results['q_learning']
        sarsa_data = self.results['sarsa']
        
        # Smoothing windows
        windows = [10, 25, 50]
        
        for idx, (ax, window) in enumerate(zip(axes.flat[:3], windows)):
            ql_avg = np.convolve(ql_data['rewards'], np.ones(window)/window, mode='valid')
            sarsa_avg = np.convolve(sarsa_data['rewards'], np.ones(window)/window, mode='valid')
            
            ax.plot(range(window-1, len(ql_data['rewards'])), ql_avg, linewidth=2.5, 
                   label='Q-Learning', color='#3498db', marker='o', markersize=3, markevery=20)
            ax.plot(range(window-1, len(sarsa_data['rewards'])), sarsa_avg, linewidth=2.5, 
                   label='SARSA', color='#e74c3c', marker='s', markersize=3, markevery=20)
            
            ax.set_xlabel('Episode', fontsize=10, fontweight='bold')
            ax.set_ylabel('Average Reward', fontsize=10, fontweight='bold')
            ax.set_title(f'{window}-Episode Moving Average', fontsize=11, fontweight='bold')
            ax.legend(fontsize=9)
            ax.grid(True, alpha=0.3)
            ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5, alpha=0.3)
        
        # Final subplot: Cumulative reward comparison
        ax = axes.flat[3]
        ql_cumsum = np.cumsum(ql_data['rewards'])
        sarsa_cumsum = np.cumsum(sarsa_data['rewards'])
        
        ax.plot(ql_cumsum, linewidth=2.5, label='Q-Learning', color='#3498db')
        ax.plot(sarsa_cumsum, linewidth=2.5, label='SARSA', color='#e74c3c')
        
        ax.set_xlabel('Episode', fontsize=10, fontweight='bold')
        ax.set_ylabel('Cumulative Reward', fontsize=10, fontweight='bold')
        ax.set_title('Cumulative Reward Over Time', fontsize=11, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        filename = self.output_dir / "learning_curves_comparison.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: {filename.name}")
        plt.close()
    
    def _create_convergence_analysis(self):
        """Analyze and visualize convergence behavior."""
        print("Generating convergence analysis...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        fig.suptitle('Convergence Analysis: SARSA vs Q-Learning', fontsize=16, fontweight='bold')
        
        ql_data = self.results['q_learning']
        sarsa_data = self.results['sarsa']
        
        # 1. Variance over time (stability)
        ax = axes[0, 0]
        window = 50
        ql_var = pd.Series(ql_data['rewards']).rolling(window).std()
        sarsa_var = pd.Series(sarsa_data['rewards']).rolling(window).std()
        
        ax.plot(ql_var, label='Q-Learning', color='#3498db', linewidth=2)
        ax.plot(sarsa_var, label='SARSA', color='#e74c3c', linewidth=2)
        ax.set_xlabel('Episode', fontsize=10, fontweight='bold')
        ax.set_ylabel('Reward Std Dev (50-ep window)', fontsize=10, fontweight='bold')
        ax.set_title('Stability Over Time (Lower = More Stable)', fontsize=11, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        
        # 2. Reward growth rate
        ax = axes[0, 1]
        window = 50
        ql_growth = np.gradient(np.convolve(ql_data['rewards'], np.ones(window)/window, mode='valid'))
        sarsa_growth = np.gradient(np.convolve(sarsa_data['rewards'], np.ones(window)/window, mode='valid'))
        
        ax.plot(ql_growth, label='Q-Learning', color='#3498db', linewidth=1.5, alpha=0.7)
        ax.plot(sarsa_growth, label='SARSA', color='#e74c3c', linewidth=1.5, alpha=0.7)
        ax.set_xlabel('Episode', fontsize=10, fontweight='bold')
        ax.set_ylabel('Reward Gradient', fontsize=10, fontweight='bold')
        ax.set_title('Learning Rate Over Time', fontsize=11, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5, alpha=0.3)
        
        # 3. Convergence metrics (moving average distances)
        ax = axes[1, 0]
        window = 50
        ql_avg = np.convolve(ql_data['rewards'], np.ones(window)/window, mode='valid')
        sarsa_avg = np.convolve(sarsa_data['rewards'], np.ones(window)/window, mode='valid')
        
        # Find which algorithm converges faster
        final_ql = np.mean(ql_avg[-50:]) if len(ql_avg) >= 50 else ql_avg[-1]
        final_sarsa = np.mean(sarsa_avg[-50:]) if len(sarsa_avg) >= 50 else sarsa_avg[-1]
        
        ax.fill_between(range(len(ql_avg)), ql_avg, final_ql, alpha=0.3, label=f'Q-Learning (Final: {final_ql:.2f})', color='#3498db')
        ax.fill_between(range(len(sarsa_avg)), sarsa_avg, final_sarsa, alpha=0.3, label=f'SARSA (Final: {final_sarsa:.2f})', color='#e74c3c')
        ax.plot(ql_avg, linewidth=2, color='#3498db')
        ax.plot(sarsa_avg, linewidth=2, color='#e74c3c')
        
        ax.set_xlabel('Episode', fontsize=10, fontweight='bold')
        ax.set_ylabel('Moving Average Reward', fontsize=10, fontweight='bold')
        ax.set_title('Convergence to Final Performance', fontsize=11, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        
        # 4. Episode reward percentiles
        ax = axes[1, 1]
        
        # Calculate percentiles
        ql_percentiles = [np.percentile(ql_data['rewards'], p) for p in range(0, 101, 10)]
        sarsa_percentiles = [np.percentile(sarsa_data['rewards'], p) for p in range(0, 101, 10)]
        
        percentile_labels = [f'{p}%' for p in range(0, 101, 10)]
        x_pos = np.arange(len(percentile_labels))
        
        ax.plot(x_pos, ql_percentiles, marker='o', linewidth=2, markersize=8, label='Q-Learning', color='#3498db')
        ax.plot(x_pos, sarsa_percentiles, marker='s', linewidth=2, markersize=8, label='SARSA', color='#e74c3c')
        ax.fill_between(x_pos, ql_percentiles, sarsa_percentiles, alpha=0.2)
        
        ax.set_xlabel('Percentile', fontsize=10, fontweight='bold')
        ax.set_ylabel('Reward', fontsize=10, fontweight='bold')
        ax.set_title('Reward Distribution by Percentile', fontsize=11, fontweight='bold')
        ax.set_xticks(x_pos)
        ax.set_xticklabels(percentile_labels, fontsize=9)
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        filename = self.output_dir / "convergence_analysis.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: {filename.name}")
        plt.close()
    
    def _create_efficiency_comparison(self):
        """Analyze efficiency metrics."""
        print("Generating efficiency comparison...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        fig.suptitle('Efficiency Analysis: SARSA vs Q-Learning', fontsize=16, fontweight='bold')
        
        ql_data = self.results['q_learning']
        sarsa_data = self.results['sarsa']
        
        # 1. Reward per step (efficiency metric)
        ax = axes[0, 0]
        ql_efficiency = np.array(ql_data['rewards']) / np.array(ql_data['lengths'])
        sarsa_efficiency = np.array(sarsa_data['rewards']) / np.array(sarsa_data['lengths'])
        
        window = 50
        ql_eff_avg = np.convolve(ql_efficiency, np.ones(window)/window, mode='valid')
        sarsa_eff_avg = np.convolve(sarsa_efficiency, np.ones(window)/window, mode='valid')
        
        ax.plot(range(window-1, len(ql_efficiency)), ql_eff_avg, linewidth=2, label='Q-Learning', color='#3498db')
        ax.plot(range(window-1, len(sarsa_efficiency)), sarsa_eff_avg, linewidth=2, label='SARSA', color='#e74c3c')
        ax.set_xlabel('Episode', fontsize=10, fontweight='bold')
        ax.set_ylabel('Reward per Step', fontsize=10, fontweight='bold')
        ax.set_title('Efficiency Over Time (Reward/Step)', fontsize=11, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5, alpha=0.3)
        
        # 2. Success ratio in last N episodes
        ax = axes[0, 1]
        window = 50
        ql_success_window = [np.mean([1 if ql_data['rewards'][i] > 0 else 0 for i in range(j, min(j+window, len(ql_data['rewards'])))]) 
                            for j in range(len(ql_data['rewards']) - window)]
        sarsa_success_window = [np.mean([1 if sarsa_data['rewards'][i] > 0 else 0 for i in range(j, min(j+window, len(sarsa_data['rewards'])))]) 
                               for j in range(len(sarsa_data['rewards']) - window)]
        
        ax.plot(range(len(ql_success_window)), np.array(ql_success_window)*100, linewidth=2, label='Q-Learning', color='#3498db')
        ax.plot(range(len(sarsa_success_window)), np.array(sarsa_success_window)*100, linewidth=2, label='SARSA', color='#e74c3c')
        ax.set_xlabel('Episode', fontsize=10, fontweight='bold')
        ax.set_ylabel('Success Rate in Window (%)', fontsize=10, fontweight='bold')
        ax.set_title(f'{window}-Episode Window Success Rate', fontsize=11, fontweight='bold')
        ax.set_ylim([0, 100])
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        
        # 3. Performance categories
        ax = axes[1, 0]
        
        ql_excellent = len([r for r in ql_data['rewards'] if r > np.percentile(ql_data['rewards'], 75)])
        ql_good = len([r for r in ql_data['rewards'] if np.percentile(ql_data['rewards'], 50) <= r <= np.percentile(ql_data['rewards'], 75)])
        ql_poor = len([r for r in ql_data['rewards'] if r < np.percentile(ql_data['rewards'], 50)])
        
        sarsa_excellent = len([r for r in sarsa_data['rewards'] if r > np.percentile(sarsa_data['rewards'], 75)])
        sarsa_good = len([r for r in sarsa_data['rewards'] if np.percentile(sarsa_data['rewards'], 50) <= r <= np.percentile(sarsa_data['rewards'], 75)])
        sarsa_poor = len([r for r in sarsa_data['rewards'] if r < np.percentile(sarsa_data['rewards'], 50)])
        
        categories = ['Excellent\n(Top 25%)', 'Good\n(25-50%)', 'Poor\n(Bottom 50%)']
        ql_vals = [ql_excellent, ql_good, ql_poor]
        sarsa_vals = [sarsa_excellent, sarsa_good, sarsa_poor]
        
        x_pos = np.arange(len(categories))
        width = 0.35
        
        ax.bar(x_pos - width/2, ql_vals, width, label='Q-Learning', color='#3498db', edgecolor='black', alpha=0.8)
        ax.bar(x_pos + width/2, sarsa_vals, width, label='SARSA', color='#e74c3c', edgecolor='black', alpha=0.8)
        
        ax.set_ylabel('Number of Episodes', fontsize=10, fontweight='bold')
        ax.set_title('Performance Distribution', fontsize=11, fontweight='bold')
        ax.set_xticks(x_pos)
        ax.set_xticklabels(categories, fontsize=9)
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3, axis='y')
        
        # 4. Key insights text
        ax = axes[1, 1]
        ax.axis('off')
        
        ql_mean_eff = np.mean(ql_efficiency)
        sarsa_mean_eff = np.mean(sarsa_efficiency)
        ql_final = np.mean(ql_data['rewards'][-50:])
        sarsa_final = np.mean(sarsa_data['rewards'][-50:])
        
        insights = f"""
        ╔════════════════════════════════════════╗
        ║    KEY PERFORMANCE INSIGHTS            ║
        ╠════════════════════════════════════════╣
        ║                                        ║
        ║  EFFICIENCY (Reward/Step)              ║
        ║  Q-Learning:  {ql_mean_eff:>10.4f}        ║
        ║  SARSA:       {sarsa_mean_eff:>10.4f}        ║
        ║  Better: {'Q-Learning' if ql_mean_eff > sarsa_mean_eff else 'SARSA':>20}║
        ║                                        ║
        ║  FINAL PERFORMANCE (Last 50 eps)       ║
        ║  Q-Learning:  {ql_final:>10.2f}        ║
        ║  SARSA:       {sarsa_final:>10.2f}        ║
        ║  Better: {'Q-Learning' if ql_final > sarsa_final else 'SARSA':>20}║
        ║                                        ║
        ║  BEST EPISODE REWARD                   ║
        ║  Q-Learning:  {max(ql_data['rewards']):>10.2f}        ║
        ║  SARSA:       {max(sarsa_data['rewards']):>10.2f}        ║
        ║  Better: {'Q-Learning' if max(ql_data['rewards']) > max(sarsa_data['rewards']) else 'SARSA':>20}║
        ║                                        ║
        ╚════════════════════════════════════════╝
        """
        
        ax.text(0.5, 0.5, insights, transform=ax.transAxes,
               fontsize=9, verticalalignment='center', horizontalalignment='center',
               fontfamily='monospace', bbox=dict(boxstyle='round', facecolor='lightcyan', alpha=0.4))
        
        plt.tight_layout()
        
        filename = self.output_dir / "efficiency_analysis.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: {filename.name}")
        plt.close()
    
    def export_results(self):
        """Export results to JSON."""
        print("\n" + "="*80)
        print("EXPORTING RESULTS")
        print("="*80)
        
        export_data = {
            'num_episodes': self.num_episodes,
            'q_learning': {
                'mean_reward': float(np.mean(self.results['q_learning']['rewards'])),
                'std_reward': float(np.std(self.results['q_learning']['rewards'])),
                'max_reward': float(np.max(self.results['q_learning']['rewards'])),
                'min_reward': float(np.min(self.results['q_learning']['rewards'])),
                'success_count': int(self.results['q_learning']['success_count']),
                'success_rate': float(self.results['q_learning']['success_count'] / self.num_episodes),
                'mean_episode_length': float(np.mean(self.results['q_learning']['lengths'])),
            },
            'sarsa': {
                'mean_reward': float(np.mean(self.results['sarsa']['rewards'])),
                'std_reward': float(np.std(self.results['sarsa']['rewards'])),
                'max_reward': float(np.max(self.results['sarsa']['rewards'])),
                'min_reward': float(np.min(self.results['sarsa']['rewards'])),
                'success_count': int(self.results['sarsa']['success_count']),
                'success_rate': float(self.results['sarsa']['success_count'] / self.num_episodes),
                'mean_episode_length': float(np.mean(self.results['sarsa']['lengths'])),
            }
        }
        
        json_file = self.output_dir / "comparison_results.json"
        with open(json_file, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"\n✓ Exported results to: {json_file.name}")
        print(f"\nOutput directory: {self.output_dir}")
        print(f"Total files generated: 5 graphs + 1 JSON results file")


def main():
    """Main execution function."""
    print("\n" + "="*80)
    print("RL ALGORITHM COMPARISON: SARSA vs Q-Learning")
    print("="*80)
    
    # Initialize comparator
    comparator = AlgorithmComparator(num_episodes=500)
    
    # Run analysis pipeline
    comparator.train_algorithms()
    comparator.plot_individual_graphs()
    comparator.plot_comparison_graphs()
    comparator.export_results()
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE!")
    print("="*80)
    print(f"\n✓ All visualizations saved to: {comparator.output_dir}")
    print("\nGenerated files:")
    print("  1. q_learning_dashboard.png - Individual Q-Learning performance")
    print("  2. sarsa_dashboard.png - Individual SARSA performance")
    print("  3. comparison_dashboard.png - Side-by-side algorithm comparison")
    print("  4. learning_curves_comparison.png - Detailed learning curves")
    print("  5. convergence_analysis.png - Convergence behavior analysis")
    print("  6. efficiency_analysis.png - Efficiency and performance metrics")
    print("  7. comparison_results.json - Detailed statistics export")


if __name__ == "__main__":
    main()

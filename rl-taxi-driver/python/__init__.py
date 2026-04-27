"""
RL Taxi Driver — Python Module

Complete implementation of Q-Learning and SARSA algorithms for the
interactive Reinforcement Learning taxi driver simulation.

Modules:
  • config: Global configuration and constants
  • environment: TaxiEnvironment (MDP definition)
  • rl_algorithms: Base RLAlgorithm class
  • q_learning: Q-Learning implementation (off-policy)
  • sarsa: SARSA implementation (on-policy)
  • trainer: Training and evaluation loops

Quick Start:
  from environment import TaxiEnvironment
  from q_learning import QLearning
  from trainer import RLTrainer
  
  env = TaxiEnvironment()
  agent = QLearning()
  trainer = RLTrainer(agent, env)
  trainer.train(num_episodes=100)
"""

from environment import TaxiEnvironment
from rl_algorithms import RLAlgorithm
from q_learning import QLearning
from sarsa import SARSA
from trainer import RLTrainer

__version__ = "1.0.0"
__all__ = [
    'TaxiEnvironment',
    'RLAlgorithm',
    'QLearning',
    'SARSA',
    'RLTrainer'
]

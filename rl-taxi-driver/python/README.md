# 🧠 Reinforcement Learning Algorithms — RL Taxi Driver

Complete standalone Python implementation of the RL algorithms used in the **RL Taxi Driver** interactive web game.

---

## 📦 Module Structure

```
python/
├── config.py           ← Global configuration & constants
├── environment.py      ← TaxiEnvironment (MDP definition)
├── rl_algorithms.py    ← Base RLAlgorithm class
├── q_learning.py       ← Q-Learning (OFF-POLICY)
├── sarsa.py            ← SARSA (ON-POLICY)
├── trainer.py          ← Training & evaluation loops
└── README.md           ← This file
```

---

## 🎯 Quick Start

### Prerequisites
- Python 3.7+
- NumPy (for numerical operations)

### Installation
```bash
cd python/
pip install numpy
```

### Run Training Comparison
```bash
python trainer.py
```

This will:
1. Train Q-Learning for 100 episodes
2. Train SARSA for 100 episodes
3. Evaluate both on 20 test episodes
4. Print detailed comparison metrics

### Train Single Agent
```python
from environment import TaxiEnvironment
from q_learning import QLearning
from trainer import RLTrainer

env = TaxiEnvironment()
agent = QLearning(alpha=0.1, gamma=0.9, epsilon=1.0)
trainer = RLTrainer(agent, env)
trainer.train(num_episodes=200)
trainer.evaluate(num_episodes=50, use_greedy=True)
```

---

## 🧠 RL Algorithms Implemented

### 1️⃣ Q-Learning (OFF-POLICY)

**File:** `q_learning.py`

**Update Rule:**
```
Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]
```

**Key Characteristics:**
- ✅ Learns **optimal** policy
- ✅ **Faster** convergence
- ✅ Off-policy: learns best action even if not taking it
- ⚠️ Can overestimate Q-values (base version)

**When to Use:**
- When you want the best possible policy
- Maximum sample efficiency matters
- Learning from historical data

**Example:**
```python
from q_learning import QLearning
agent = QLearning(alpha=0.1, gamma=0.9, epsilon=1.0)
```

---

### 2️⃣ SARSA (ON-POLICY)

**File:** `sarsa.py`

**Update Rule:**
```
Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]
```

**Key Characteristics:**
- ✅ **Stable** during learning
- ✅ Learns actual policy being followed
- ✅ Safe: won't learn risky shortcuts
- ⚠️ Slower convergence

**When to Use:**
- Safety during learning is critical
- Want policy-specific performance
- Learning while deployed

**Example:**
```python
from sarsa import SARSA
agent = SARSA(alpha=0.1, gamma=0.9, epsilon=1.0)
```

---

## 📊 Environment Details

**File:** `environment.py`

### State Space
```
State = (agent_row, agent_col, passenger_row, passenger_col, 
         destination_row, destination_col, passenger_picked_up)
```
- Total possible states: ~32,768 unique states
- 7-dimensional: 3 positions × 2 (passenger picked up or not)

### Action Space
```
Actions = [UP, DOWN, LEFT, RIGHT]
```
- 4 discrete actions
- Deterministic: action always results in intended move
- Boundary clamping: can't move outside grid

### Reward Function

| Event | Reward |
|-------|--------|
| Passenger pickup | +10 |
| Successful drop-off | +20 |
| Efficiency bonus (fast delivery) | +0 to +10 |
| Per step | -1 |
| Heavy traffic | -5 |
| Mild traffic | -2 |
| Timeout | -20 |

### Stochasticity
- ✅ **Randomised traffic**: Changes every episode
- ✅ **Stochastic traffic spikes**: 5% chance of surprise heavy traffic
- ✅ **Random destinations**: Not memorizable
- ✅ Ensures agent must learn general strategy, not rote routes

---

## 🔧 Hyperparameters

```python
# Learning rate: how much Q-values change
alpha = 0.10        # Typical range: 0.01 - 0.30

# Discount factor: importance of future rewards
gamma = 0.90        # Typical range: 0.50 - 0.99

# Exploration rate: probability of random action
epsilon = 1.0       # Start: 1.0, Min: 0.05

# Epsilon decay: how fast exploration decreases
epsilon_decay = 0.995  # Typical range: 0.98 - 0.999
```

---

## 📈 Comparison: Q-Learning vs SARSA

### Learning Curve
```
Reward ↑
        │     Q-Learning ╱────────
        │              ╱
        │    SARSA ────╱
        │ ╱
        └────────────────► Episodes
```

### Convergence Speed
| Algorithm | Speed | Stability |
|-----------|-------|-----------|
| Q-Learning | 🚀 Fast | ⚠️ Can overestimate |
| SARSA | 🐢 Slow | ✅ Stable |

### Risk During Learning
```
Q-Learning: Might learn risky policy during learning
            but converges to optimal

SARSA: Conservative during learning
       converges to safe policy
```

---

## 🎮 Running the Web Interface

The Python algorithms are mirrored in JavaScript for the interactive web game.

### Start the Server
```bash
npm install
npm start
```

### Open in Browser
```
http://localhost:3000
```

### Use Same Hyperparameters
The web interface sliders allow you to:
- Toggle Q-Learning ↔ SARSA
- Adjust learning rate (α)
- Adjust discount factor (γ)
- Adjust exploration rate (ε)

**Tip:** Use the Python scripts to find good hyperparameters, then use the same values in the web UI!

---

## 📚 Educational Resources

### Understanding the Update Rules

**Q-Learning is answering:** "What's the best I could possibly do?"
```
Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]
                           └─ max over ALL actions
```

**SARSA is answering:** "What will I actually do?"
```
Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]
                           └─ uses ACTUAL next action
```

### Why This Matters

Imagine a taxi at a cliff:

**Q-Learning:**
- Learns: "I could jump over the cliff and reach the goal faster"
- Updates Q(cliff, jump) even if it never actually jumps while learning
- Risky!

**SARSA:**
- Learns: "I'm scared to jump, so I never update that Q-value highly"
- Only values actions it actually tries while learning
- Safe!

---

## 🔍 Debugging & Analysis

### Print Training Progress
```python
trainer = RLTrainer(agent, env)
stats = trainer.train(num_episodes=100, verbose=True)
```

Output:
```
Episode   10 | Avg Reward:   -5.2 | Success:  10.0% | ε: 0.9950
Episode   20 | Avg Reward:   2.1 | Success:  30.0% | ε: 0.9900
Episode   30 | Avg Reward:   8.5 | Success:  60.0% | ε: 0.9851
```

### Inspect Q-Table
```python
print(f"Total states visited: {len(agent.q_table)}")
for state, q_values in list(agent.q_table.items())[:5]:
    print(f"State {state}: Q-values {q_values}")
```

### Evaluate Agent
```python
eval_stats = trainer.evaluate(num_episodes=50, use_greedy=True)
print(f"Average Reward: {eval_stats['avg_reward']:.1f}")
print(f"Success Rate: {eval_stats['success_rate']*100:.1f}%")
```

---

## 💾 Save & Load Trained Agents

### Save Q-Table
```python
trainer.save_agent('my_agent.pkl')
```

### Load Q-Table
```python
trainer = RLTrainer(agent)
trainer.load_agent('my_agent.pkl')
trainer.evaluate(num_episodes=20)
```

---

## 🚀 Advanced Usage

### Custom Agent
```python
from rl_algorithms import RLAlgorithm

class MyAlgorithm(RLAlgorithm):
    def update_q_table(self, state, action, reward, next_state, done):
        # Your custom update rule here
        pass
```

### Experiment with Hyperparameters
```python
for alpha in [0.05, 0.10, 0.20]:
    for gamma in [0.70, 0.85, 0.95]:
        agent = QLearning(alpha=alpha, gamma=gamma)
        trainer = RLTrainer(agent)
        stats = trainer.train(num_episodes=100, verbose=False)
        print(f"α={alpha}, γ={gamma}: Reward={stats['avg_reward']:.1f}")
```

---

## 📖 References

- **Q-Learning:** Watkins & Dayan (1992) - "Q-learning"
- **SARSA:** Rummery & Niranjan (1994) - "On-line Q-learning using connectionist systems"
- **RL Survey:** Sutton & Barto (2018) - "Reinforcement Learning: An Introduction"

---

## 📝 License

MIT — Use freely in education and projects!

---

**Questions?** See the comments in each `.py` file for detailed explanations!

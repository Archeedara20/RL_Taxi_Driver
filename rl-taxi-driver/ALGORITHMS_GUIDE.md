# 🧠 RL Algorithms Used in This Project

## Overview

This project implements two foundational Reinforcement Learning algorithms:

1. **Q-Learning** (Off-Policy)
2. **SARSA** (On-Policy)

Both are **Temporal Difference (TD)** algorithms that learn from one-step prediction errors.

---

## 1. Q-LEARNING (OFF-POLICY)

### Core Concept
Q-Learning learns the **optimal action-value function** Q*(s,a), which represents the maximum expected cumulative reward from taking action *a* in state *s*.

### Algorithm Overview
```
┌─────────────────────────────────────────────────────────────┐
│ FOR each episode:                                           │
│   1. Initialize state s                                     │
│   2. FOR each step:                                         │
│      a) Choose action a using ε-greedy(s)                  │
│      b) Execute action, observe reward r and next state s' │
│      c) UPDATE: Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',·)) - Q(s,a)]
│      d) Set s ← s'                                          │
│      e) IF terminal: break                                  │
│   3. Decay ε                                                │
└─────────────────────────────────────────────────────────────┘
```

### Update Rule (Mathematical)
```
Q(s,a) ← Q(s,a) + α[r + γ·max_a'(Q(s',a')) - Q(s,a)]
         └──────────────────────────────────────────┘
                    Temporal Difference Error
```

### Breaking It Down

**Q(s,a)**: Current Q-value estimate for state-action pair

**α (Learning Rate)**: How much the new information overrides old knowledge
- High α (0.5): Learn fast but be unstable
- Low α (0.01): Learn slow but stable
- Common range: 0.01-0.30

**r**: Immediate reward from taking action *a*

**γ (Discount Factor)**: How much you value future rewards
- γ=0: Only immediate rewards matter (myopic)
- γ=1: All future rewards matter equally (farsighted)
- Common range: 0.50-0.99

**max_a'(Q(s',a'))**: **KEY DIFFERENCE** - Best possible next Q-value
- This is what makes Q-Learning OFF-POLICY
- We assume we'll take the BEST action next, even if we explore randomly

**[r + γ·max_a'(Q(s',a')) - Q(s,a)]**: TD-error (prediction error)
- How wrong was our previous estimate?
- Update proportional to this error

### Example Trace

**State**: Taxi at (0,0), Passenger at (3,0), Destination at (3,3)

**Actions**: 0=UP, 1=DOWN, 2=LEFT, 3=RIGHT

**Q-Table (initial)**:
```
State = (0,0,3,0,3,3,0):
  Q = [0, 0, 0, 0]  (all actions equally unknown)
```

**Step 1: Take action 1 (DOWN)**
```
Action taken:      DOWN
New position:      (1,0)
Reward received:   r = -1 (per-step penalty)
Next state:        (1,0,3,0,3,3,0)
Next state Q-vals: Q' = [0, -1.5, 0, 0.2]  (some learned)
Max Q' value:      0.2

Update:
  Q(s,a) ← 0 + 0.1 × [-1 + 0.9×0.2 - 0]
  Q(s,a) ← 0 + 0.1 × [-1 + 0.18]
  Q(s,a) ← 0 + 0.1 × [-0.82]
  Q(s,a) ← -0.082

New Q-table:
  Q = [0, -0.082, 0, 0]
```

### Key Characteristics

| Property | Value |
|----------|-------|
| **Policy Type** | Off-Policy |
| **Learns** | Optimal policy |
| **Convergence** | Guaranteed (under conditions) |
| **Stability** | Can be unstable (overestimation) |
| **Sample Efficiency** | High (sample efficient) |
| **Learning Speed** | Fast |

### Advantages
✅ Learns **optimal** action-value function  
✅ **Fast convergence** to optimal policy  
✅ **Sample efficient** - learns from fewer experiences  
✅ Can learn from **suboptimal trajectories**  
✅ **Off-policy**: Can learn from any exploration policy

### Disadvantages
⚠️ **Overestimation bias**: max() can overestimate Q-values  
⚠️ Unstable during learning (can diverge)  
⚠️ High variance in early learning  
⚠️ May learn risky behavior if exploring dangerously

### When to Use
- ✓ Want the **best possible policy**
- ✓ Limited **sample budget** (need efficiency)
- ✓ **Offline learning** from logs/demonstrations
- ✓ Learning from **suboptimal explorers**

### Real-World Example: Taxi Driver

```
Agent thinking: "I could go through the park (risky, faster) 
                 or on the highway (safe, slower).
                 Let me explore both, but my Q-table will learn
                 that the park is better even if I rarely try it."
```

Result: Agent eventually prefers the risky shortcut.

---

## 2. SARSA (ON-POLICY)

### Core Concept
SARSA learns the **value of the current policy**, not an optimal policy. It only updates Q-values based on actions actually taken, making it more conservative.

Name breakdown: **S**tate → **A**ction → **R**eward → **S**tate → **A**ction

### Algorithm Overview
```
┌─────────────────────────────────────────────────────────────┐
│ FOR each episode:                                           │
│   1. Initialize state s                                     │
│   2. Choose action a using ε-greedy(s)                     │
│   3. FOR each step:                                         │
│      a) Execute action a, observe reward r and next state s'
│      b) Choose next action a' using ε-greedy(s')           │
│      c) UPDATE: Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]
│      d) Set s ← s', a ← a'                                 │
│      e) IF terminal: break                                 │
│   4. Decay ε                                                │
└─────────────────────────────────────────────────────────────┘
```

### Update Rule (Mathematical)
```
Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]
         └──────────────────────────────────┘
           Temporal Difference Error
```

### Breaking It Down

The update rule looks similar to Q-Learning, but the critical difference is **Q(s',a')**:

- **Q-Learning**: Uses **max_a'(Q(s',a'))** - best possible action
- **SARSA**: Uses **Q(s',a')** - actual action taken

This means SARSA must look ahead: "What action will I ACTUALLY take next?"

### Example Trace

**Same scenario as Q-Learning example**

**State**: Taxi at (0,0), Passenger at (3,0), Destination at (3,3)

**Step 1: Current action = 1 (DOWN)**
```
Action taken:      DOWN
New position:      (1,0)
Reward received:   r = -1
Next state:        (1,0,3,0,3,3,0)
Next state Q-vals: Q' = [0, -1.5, 0, 0.2]

SARSA-specific:
  Choose next action: a' = ε-greedy(s') → let's say we pick action 2 (LEFT)
  Q(s',a') = Q[2] = 0 (value of LEFT from here)

Update:
  Q(s,a) ← 0 + 0.1 × [-1 + 0.9×0 - 0]
  Q(s,a) ← 0 + 0.1 × [-1]
  Q(s,a) ← -0.1

Compare to Q-Learning: -0.082 vs -0.100
SARSA is more pessimistic (smaller update)
```

### Key Characteristics

| Property | Value |
|----------|-------|
| **Policy Type** | On-Policy |
| **Learns** | Value of current policy |
| **Convergence** | Guaranteed (to policy-optimal) |
| **Stability** | Very stable |
| **Sample Efficiency** | Lower (needs more samples) |
| **Learning Speed** | Slower |

### Advantages
✅ **Stable** during learning (no overestimation)  
✅ **Safe** - doesn't learn risky shortcuts  
✅ Learns **actual performance** of your policy  
✅ Low variance - conservative updates  
✅ Works well with **function approximation**

### Disadvantages
⚠️ **Slower convergence** to optimal policy  
⚠️ Less **sample efficient** (more samples needed)  
⚠️ Can converge to **suboptimal policies**  
⚠️ Biased toward **exploration policy used**  
⚠️ Must **choose next action** before updating

### When to Use
- ✓ **Safety matters** during learning (deployed systems)
- ✓ Want **stable, predictable** learning
- ✓ Need policy-specific **performance guarantees**
- ✓ **Real-time learning** where mistakes are costly

### Real-World Example: Taxi Driver

```
Agent thinking: "I'm scared to take risky shortcuts.
                 I'll only value actions I actually try,
                 and I'm exploration rate is low, so
                 I learn conservative behavior."
```

Result: Agent learns safe, reliable routes.

---

## Q-LEARNING vs SARSA: Detailed Comparison

### 1. Learning Speed

**Q-Learning**: 🚀 FAST
```
Reward ↑
        │  ╱────  (steep rise)
        │╱
        └──────→ Episodes
```

**SARSA**: 🐢 SLOW
```
Reward ↑
        │   ╱─── (gentle rise)
        │ ╱
        └──────→ Episodes
```

### 2. The Cliff Example

Imagine a 4×12 grid with a cliff:

```
Agent starts here    Goal
      ↓              ↓
    ┌─────────────────┐
    │S . . . . . . . .G│  Safe route (along edge)
    │. . . . . . . . .│
    │.C C C C C C C C .│  Cliff
    └─────────────────┘
```

**Q-Learning thinks**: "I should go down the cliff! It's faster!"
- Updates cliff cells highly even though it rarely explores them
- Risky during learning but optimal eventually

**SARSA thinks**: "I haven't explored that cliff much in my learning runs..."
- Only values what it actually tries
- Stays safe because it follows ε-greedy exploration
- Never learns the cliff shortcut if exploration is cautious

### 3. Update Targets

```
Q-Learning:
  target = r + γ·max(Q(s',a'))
           └─ Maximum Q-value (optimistic)

SARSA:
  target = r + γ·Q(s',a')
           └─ Actual Q-value (realistic)
```

### 4. Policy Learning

**Q-Learning**:
- Learns: "What's the best policy?"
- Updates: Assumes next best action
- Result: Optimal policy (but risky during learning)

**SARSA**:
- Learns: "How well is my current policy doing?"
- Updates: Uses actual next action
- Result: Good policy (but not necessarily optimal)

### 5. Convergence Guarantees

Both converge under conditions:

**Q-Learning** converges to:
- π* (optimal policy) 
- If all (s,a) visited infinitely often
- Q-values converge to Q* (optimal Q-values)

**SARSA** converges to:
- π_ε (policy-optimal, given ε-greedy exploration)
- If all (s,a) visited infinitely often  
- Q-values converge to Q^π_ε (Q-values of exploration policy)

### Hyperparameter Sensitivity

| Algorithm | Parameter | Sensitivity |
|-----------|-----------|-------------|
| Both | α (learning rate) | High - controls learning speed |
| Both | γ (discount factor) | Medium - affects long-term planning |
| Q-Learning | ε (exploration) | High - overestimation bias |
| SARSA | ε (exploration) | Lower - learns policy-specific value |

---

## Mathematical Convergence Comparison

### Q-Learning Convergence
```
Under assumptions:
1. All (s,a) visited infinitely often
2. Decreasing learning rate: Σα_t = ∞, Σα_t² < ∞

Then: Q(s,a) → Q*(s,a) with probability 1
      π_greedy(Q) → π* (optimal policy)
```

### SARSA Convergence
```
Under same assumptions as Q-Learning:
Then: Q(s,a) → Q^π_ε(s,a) with probability 1
      Where π_ε is the ε-greedy policy used

Important: If ε > 0 always, π_ε is not optimal
           But Q-values accurately reflect this policy's value
```

---

## Implementation in This Project

### JavaScript Frontend
- **File**: `public/js/agent.js`
- **Functions**: `chooseAction()`, `step()`
- Toggle algorithm with: `state.useSARSA` flag

### Python Backend
- **Q-Learning**: `python/q_learning.py`
- **SARSA**: `python/sarsa.py`
- **Base Class**: `python/rl_algorithms.py`

### How They're Used

**JavaScript**:
```javascript
// In step() function of agent.js
if (state.useSARSA) {
  // SARSA: use actual next action
  const na = chooseAction(ns);
  target = reward + state.gamma * nqs[na];
} else {
  // Q-Learning: use best action
  target = reward + state.gamma * Math.max(...nqs);
}
```

**Python Q-Learning**:
```python
# From q_learning.py
max_next_q = max(next_q_values) if not done else 0.0
current_q_values[action] += self.alpha * (reward + self.gamma * max_next_q - current_q_values[action])
```

**Python SARSA**:
```python
# From sarsa.py  
next_q_value = next_q_values[next_action] if not done else 0.0
current_q_values[action] += self.alpha * (reward + self.gamma * next_q_value - current_q_values[action])
```

---

## Decision Matrix: Which Algorithm?

### Use Q-Learning If:
✅ Need **optimal** policy performance  
✅ Have **limited** samples/episodes  
✅ Learning **offline** from logs  
✅ **Speed** to convergence matters  
✅ Can accept **risky behavior** during learning

### Use SARSA If:
✅ **Safety** during learning is critical  
✅ Running **live/deployed** system  
✅ **Stability** more important than optimality  
✅ Have **ample** training time/samples  
✅ Want **predictable** learning curves

### For This Taxi Project:
We implement **BOTH** because:
1. **Educational**: See the difference visually
2. **Fair comparison**: Same environment, different algorithms
3. **Flexibility**: Users can experiment and learn

---

## Advanced: Extensions

### Double Q-Learning
Solves Q-Learning's overestimation:
```
Q1(s,a) ← Q1(s,a) + α[r + γ·Q2(s',argmax_a' Q1(s',a')) - Q1(s,a)]
```

### Expected SARSA
Middle ground between Q-Learning and SARSA:
```
Q(s,a) ← Q(s,a) + α[r + γ·E[Q(s',a')] - Q(s,a)]
```

### Q(λ): Eligibility Traces
Uses multi-step returns for faster learning:
```
Uses traces of recent states to update them retroactively
```

---

## Summary Table

| Aspect | Q-Learning | SARSA |
|--------|-----------|-------|
| **Policy** | Off-Policy | On-Policy |
| **Learns** | Optimal Q* | Policy-specific Q^π |
| **Update** | Uses max | Uses actual action |
| **Speed** | 🚀 Fast | 🐢 Slow |
| **Stability** | ⚠️ Can overestimate | ✅ Stable |
| **Sample Efficiency** | 🏆 Best | ⚠️ Lower |
| **Learning Curve** | Steep then plateau | Gentle curve |
| **Convergence** | To π* (optimal) | To π_ε (policy-optimal) |
| **Use Case** | Simulation/Offline | Real-time/Safe |

---

## References

1. **Watkins, C. J., & Dayan, P.** (1992). Q-learning. Machine Learning, 8(3-4), 279-292.

2. **Rummery, G. A., & Niranjan, M.** (1994). On-line Q-learning using connectionist systems.

3. **Sutton, R. S., & Barto, A. G.** (2018). Reinforcement learning: An introduction (2nd ed.). MIT Press.

4. **Singh, S. P.** (1992). Learning to solve Markov decision processes.

---

**Next**: Explore the Python code in `python/q_learning.py` and `python/sarsa.py` for implementation details!

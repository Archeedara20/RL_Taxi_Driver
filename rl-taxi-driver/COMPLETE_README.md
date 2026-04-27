# 🚕 RL Taxi Driver — Complete Reinforcement Learning Simulation

An **interactive, educational Reinforcement Learning project** demonstrating **Q-Learning** and **SARSA** algorithms through an engaging web-based simulation.

The agent learns to pick up and drop off passengers efficiently in a dynamic 8×8 city grid with randomized traffic patterns.

---

## 🎮 Live Demo

### Interactive Web Interface
```
http://localhost:3000
```

### Features
- 🎯 Real-time agent learning visualization
- 📊 Live reward tracking and performance metrics
- 🧠 Q-value heatmap showing learned preferences
- 🔄 Switch between Q-Learning (off-policy) and SARSA (on-policy)
- ⚡ Adjustable speed (1× to 80×)
- 🎚️ Live hyperparameter tuning (α, γ, ε)
- 📈 Learning curves and statistics

---

## 🏗️ Project Structure

```
rl-taxi-driver/
├── README.md                    ← You are here
├── package.json
├── server.js                    ← Express server (port 3000)
│
├── public/                      ← Frontend (JavaScript)
│   ├── index.html
│   ├── css/
│   │   └── style.css           ← Modern sci-fi UI styling
│   └── js/
│       ├── constants.js        ← Config & shared state
│       ├── environment.js      ← Episode init, transitions, rewards
│       ├── agent.js            ← Q-Learning & SARSA logic
│       ├── main.js             ← Game loop & episode lifecycle
│       ├── renderer.js         ← Canvas drawing (grid, taxi, icons)
│       ├── charts.js           ← Real-time charts
│       └── ui.js               ← DOM updates, controls
│
└── python/                      ← Backend RL Algorithms (Standalone)
    ├── README.md               ← Python module documentation
    ├── config.py               ← Configuration & constants
    ├── environment.py          ← MDP environment definition
    ├── rl_algorithms.py        ← Base RL algorithm class
    ├── q_learning.py           ← Q-Learning implementation
    ├── sarsa.py                ← SARSA implementation
    ├── trainer.py              ← Training & evaluation
    ├── requirements.txt
    └── __init__.py
```

---

## 🚀 Getting Started

### Prerequisites
- **Node.js** v14+ (for web server)
- **Python** 3.7+ (optional, for Python RL module)

### 1️⃣ Installation

```bash
# Clone or download the project
cd rl-taxi-driver

# Install Node dependencies
npm install

# (Optional) Install Python dependencies
cd python
pip install -r requirements.txt
```

### 2️⃣ Run Web Interface

```bash
# Start Express server
npm start
```

Then open: **http://localhost:3000** in your browser

### 3️⃣ (Optional) Run Python Training

```bash
cd python

# Train and compare Q-Learning vs SARSA
python trainer.py

# Or train a single agent:
python q_learning.py
python sarsa.py
```

---

## 🧠 RL Algorithms Explained

### Q-Learning (OFF-POLICY)

**How it works:**
- Agent learns the **best possible policy** regardless of what it explores
- Uses ε-greedy exploration but updates Q-values assuming optimal behavior

**Update Rule:**
```
Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]
                           └─ Always uses BEST next action
```

**Characteristics:**
- ✅ Converges to optimal policy faster
- ✅ Can learn from suboptimal exploration
- ⚠️ Might overestimate Q-values during learning

**File:** `python/q_learning.py` | `public/js/agent.js`

---

### SARSA (ON-POLICY)

**How it works:**
- Agent learns the value of the **policy it's actually following**
- Only updates Q-values based on actions it actually takes

**Update Rule:**
```
Q(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]
                           └─ Uses ACTUAL next action taken
```

**Characteristics:**
- ✅ Stable and conservative
- ✅ Learns cautious behavior
- ⚠️ Slower convergence

**File:** `python/sarsa.py` | `public/js/agent.js`

---

## 🎯 RL Problem Definition

### State Space
```
State = (agent_position, passenger_position, destination, picked_up)
      = (8×8 × 8×8 × 8×8 × {0,1}) ≈ 32,768 possible states
```

### Action Space
```
Actions = {UP, DOWN, LEFT, RIGHT}
```

### Reward Function
| Event | Reward |
|-------|--------|
| Pickup passenger | +10 |
| Dropoff passenger | +20 |
| Fast delivery (efficiency bonus) | +0 to +10 |
| Per step cost | -1 |
| Heavy traffic penalty | -5 |
| Mild traffic penalty | -2 |
| Timeout penalty | -20 |

### Stochasticity
- ✅ **Dynamic traffic**: Randomly generated each episode
- ✅ **Stochastic spikes**: 5% chance of surprise heavy traffic
- ✅ **Random destinations**: Not memorizable
- Ensures agent learns general strategy, not fixed routes

---

## 🎮 Using the Web Interface

### Controls

**Training:**
- **Start Training** → Begin continuous episodes
- **Pause / Resume** → Freeze simulation
- **Step Once** → Execute single RL step
- **Reset All** → Clear Q-table and restart

**Parameters:**
- **Sim Speed** → 1× to 80× simulation speed
- **Learning Rate (α)** → How fast Q-values update (0.01-0.20)
- **Discount (γ)** → Future reward importance (0.50-0.99)
- **ε Decay** → How fast exploration decreases (0.980-0.999)
- **Algorithm Toggle** → Switch Q-Learning ↔ SARSA
- **Show Q-values** → Toggle heatmap visualization
- **Traffic Events** → Enable/disable stochastic traffic

### Visualization

**Grid Elements:**
- 🟡 **Yellow**: Taxi agent
- 🟢 **Green**: Passenger pickup location
- 🟠 **Orange**: Drop-off destination
- 🔴 **Red zone**: Heavy traffic (-5 penalty)
- 🟡 **Yellow zone**: Mild traffic (-2 penalty)
- 🔵 **Cyan heatmap**: Q-value overlay (bright = agent prefers this cell)

**Indicators:**
- **Episode counter**: Total training episodes
- **Reward tracker**: Current episode & best reward
- **ε (epsilon)**: Exploration rate (1.0 = random, 0.0 = greedy)
- **Phase badge**: Shows "Exploring" (high ε) or "Exploiting" (low ε)
- **Learning curves**: Real-time charts

---

## 💡 How to Learn

### Beginner
1. Start web interface: `npm start`
2. Press **Start Training**
3. Watch the agent learn (10-20 episodes)
4. Notice:
   - ✅ Successful deliveries increasing
   - ✅ Rewards improving
   - ✅ Episode completion time decreasing
   - ✅ Q-value heatmap lighting up

### Intermediate
1. Adjust hyperparameters while training:
   - ⬆️ Increase α (faster learning but unstable)
   - ⬇️ Decrease α (slower but stable)
   - ⬆️ Increase γ (values long-term rewards)
   - ⬇️ Decrease γ (values immediate rewards)

2. Compare algorithms:
   - **Q-Learning**: Faster but riskier
   - **SARSA**: Slower but safer
   - Switch mid-training to see difference

3. Toggle Q-value heatmap:
   - Watch cyan overlay evolve
   - Bright cells = learned important locations
   - Should be near passenger & destination

### Advanced
1. Read Python implementations:
   - `python/q_learning.py`: Q-Learning algorithm
   - `python/sarsa.py`: SARSA algorithm
   - `python/environment.py`: MDP definition

2. Run Python training:
   ```bash
   cd python
   python trainer.py  # Compare both algorithms
   ```

3. Experiment with:
   - Different reward structures
   - Grid sizes (8×8, 10×10)
   - Discount factors
   - Custom traffic patterns

---

## 📊 Expected Learning Curves

### Q-Learning
```
Reward
   ↑    ╱─────────  (converges to optimal)
   │  ╱
   │╱
   └─────────────→ Episodes
```

### SARSA
```
Reward
   ↑  ╱────────────  (converges slower)
   │╱
   │
   └─────────────→ Episodes
```

### Convergence Metrics
- **Episode 0-20**: High variance (random exploration)
- **Episode 20-50**: Learning phase (improving faster)
- **Episode 50+**: Convergence (stable rewards)

---

## 🔧 Configuration

### Frontend (JavaScript)

Edit `public/js/constants.js`:
```javascript
const GRID = 8;                    // 8×8 grid
const MAX_STEPS = 120;             // Steps per episode
const R_PICKUP = 10;               // Pickup reward
const R_DROPOFF = 20;              // Dropoff reward
```

### Backend (Python)

Edit `python/config.py`:
```python
GRID_SIZE = 8
MAX_STEPS_PER_EPISODE = 120
REWARDS = {
    'pickup': 10,
    'dropoff': 20,
    ...
}
```

---

## 🧪 Testing & Comparison

### Run Algorithm Comparison
```bash
cd python
python trainer.py
```

Output:
```
Training Q-Learning...
Episode 100 | Avg Reward: 8.5 | Success: 85.0% | ε: 0.0500

Training SARSA...
Episode 100 | Avg Reward: 7.2 | Success: 78.0% | ε: 0.0500

COMPARISON RESULTS
───────────────────
Q-Learning: Evaluation Avg Reward: 12.3
SARSA:      Evaluation Avg Reward: 10.8

✓ Q-Learning achieved higher evaluation reward
```

---

## 📚 Educational Materials

### Included Documentation
- `python/README.md` - Detailed Python module guide
- `python/config.py` - Heavily commented configuration
- `python/rl_algorithms.py` - Base class with explanations
- `python/q_learning.py` - Q-Learning with theory
- `python/sarsa.py` - SARSA with theory
- `python/environment.py` - Environment MDP definition

### Key Concepts
1. **State Space**: What the agent knows
2. **Action Space**: What the agent can do
3. **Reward Function**: Feedback signal
4. **Temporal Difference**: Learning from one-step prediction error
5. **ε-Greedy Policy**: Balance exploration vs exploitation
6. **Off-Policy vs On-Policy**: When algorithms differ

---

## 🎓 Learning Outcomes

After using this project, you'll understand:

- ✅ How RL agents learn from experience
- ✅ Q-Learning algorithm (off-policy)
- ✅ SARSA algorithm (on-policy)
- ✅ Difference between exploration and exploitation
- ✅ How to tune hyperparameters (α, γ, ε)
- ✅ MDP problem formulation
- ✅ Temporal difference learning
- ✅ Value iteration in practice

---

## 🐛 Troubleshooting

### Port 3000 already in use
```bash
# Use different port
PORT=8080 npm start
```

### Node modules not installing
```bash
rm -rf node_modules package-lock.json
npm install
```

### Python import errors
```bash
cd python
pip install -r requirements.txt
python -c "import config; print('OK')"
```

### Agent not improving
1. Check epsilon decay (should be 0.990-0.999)
2. Increase learning rate α (try 0.15)
3. Run more episodes (try 500)
4. Disable traffic events temporarily

---

## 📖 References

### Papers
- **Q-Learning**: Watkins & Dayan (1992) - "Q-learning"
- **SARSA**: Rummery & Niranjan (1994) - "On-line Q-learning"
- **Taxi Domain**: Dietterich (2000) - "The TAXI Problem"

### Books
- Sutton & Barto (2018) - "Reinforcement Learning: An Introduction"
- Russell & Norvig (2020) - "Artificial Intelligence: A Modern Approach"

### Online Resources
- [DeepMind RL Course](https://deepmind.com/)
- [OpenAI Gym](https://gym.openai.com/)
- [Stanford CS234](https://web.stanford.edu/class/cs234/)

---

## 📝 License

MIT License - Use freely for educational purposes!

---

## 🤝 Contributing

Contributions welcome! Ideas:
- [ ] Double Q-Learning (addresses overestimation)
- [ ] Function approximation (neural networks)
- [ ] Policy gradient methods
- [ ] Multi-agent scenarios
- [ ] Custom environment themes
- [ ] Analytics dashboard

---

## 🎯 Next Steps

1. **Beginner**: Run the web interface and watch it learn
2. **Intermediate**: Adjust hyperparameters and observe effects
3. **Advanced**: Read the Python code and modify the algorithms
4. **Expert**: Implement new algorithms (DQN, Policy Gradient, Actor-Critic)

---

**Happy Learning!** 🚀

Questions? Open the Python files - they're heavily documented!

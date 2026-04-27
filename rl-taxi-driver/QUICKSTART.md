# 🚀 Quick Start Guide

Get the RL Taxi Driver simulation running in **5 minutes**!

---

## ⚡ 60 Seconds to Running

### 1. Install Node.js
If not already installed: https://nodejs.org/

### 2. Navigate to Project
```bash
cd rl-taxi-driver
```

### 3. Install & Start
```bash
npm install
npm start
```

### 4. Open Browser
```
http://localhost:3000
```

✅ **Done!** Watch the agent learn in real-time.

---

## 🎮 First Steps

### What You'll See
- **8×8 grid**: City layout
- **🟡 Yellow dot**: Taxi agent
- **🟢 Green dot**: Passenger location
- **🟠 Orange dot**: Drop-off destination

### Basic Controls

1. **Click "▶ Start Training"**
   - Agent begins learning
   - Watch reward counter increase

2. **Observe for 30 seconds**
   - Notice green delivery icon appears
   - Agent successfully navigating
   - Rewards improving

3. **Adjust "Sim Speed"**
   - Speed up to 5x to see faster learning
   - Up to 80x for bulk training

4. **Watch the Phase Badge**
   - 🎲 Exploring (yellow): Agent trying random things
   - 🎯 Exploiting (blue): Agent using learned knowledge

### Key Indicators
- **EPISODE**: How many training runs
- **REWARD**: Current episode score
- **BEST**: Best score achieved
- **ε (EPSILON)**: Exploration rate (1.0 = random, 0.0 = greedy)

---

## 🧠 Understand the Difference

### Q-Learning vs SARSA

**Toggle Algorithm**:
1. Look for "Algorithm: Q-Learning / SARSA" toggle
2. Click to switch
3. Hit "Reset All" to compare fresh

**Observe**:
- **Q-Learning** (OFF-POLICY): Learns faster, riskier
- **SARSA** (ON-POLICY): Learns slower, safer

---

## 📊 Real-Time Metrics

### Left Panel
- **Episode Stats**: Steps, rewards, passenger status
- **Event Log**: Real-time messages of agent actions

### Center
- **City Grid**: Visual simulation
- **Phase Badge**: Exploring vs Exploiting

### Right Panel
- **Reward History Chart**: Performance over time
- **Q-Value Heatmap**: Where agent prefers to go (cyan = high value)
- **RL Metrics**: Epsilon decay and average rewards

---

## 🎛️ Adjust Hyperparameters

Try changing these while training:

**Learning Rate (α)**
- Current: 0.10
- Try: 0.05 (slower) or 0.20 (faster)
- Effect: How quickly Q-values update

**Discount (γ)**
- Current: 0.90
- Try: 0.70 (immediate rewards) or 0.99 (future rewards)
- Effect: How much agent values future vs immediate

**ε Decay**
- Current: 0.995
- Try: 0.98 (fast decay) or 0.999 (slow decay)
- Effect: How quickly agent stops exploring

---

## 🔍 Understand the Learning

### Episode Progression

**Episodes 0-10**: Random behavior
```
Reward: -20 to -5 (mostly failing)
Pattern: Agent wanders randomly
```

**Episodes 10-30**: Improving
```
Reward: -5 to +5 (occasional successes)
Pattern: Better navigation emerging
```

**Episodes 30+**: Convergence
```
Reward: +5 to +15 (mostly successful)
Pattern: Efficient routes learned
```

### Watch Q-Value Evolution

The cyan heatmap (Q-value visualization) shows:
- **Brighter cells**: Agent learned these are good to visit
- **Darker cells**: Agent avoids these

You'll see it light up around passenger and destination areas.

---

## 🐍 Python Mode (Optional)

Train the algorithms faster with Python:

```bash
cd python
pip install numpy
python trainer.py
```

This runs:
- 100 training episodes of Q-Learning
- 100 training episodes of SARSA
- 20 evaluation episodes each
- Detailed comparison statistics

---

## 🎯 Common Experiments

### Experiment 1: Impact of α (Learning Rate)

1. Create 3 separate browser tabs
2. In each, set different α values:
   - Tab 1: α = 0.05 (conservative)
   - Tab 2: α = 0.10 (default)
   - Tab 3: α = 0.20 (aggressive)
3. Start training in all simultaneously
4. Compare convergence speed

**Expected**: Tab 3 learns fastest, Tab 1 most stable

### Experiment 2: Q-Learning vs SARSA

1. Train Q-Learning for 50 episodes, note final reward
2. Click "Reset All"
3. Switch to SARSA
4. Train for 50 episodes, compare

**Expected**: Q-Learning slightly higher, SARSA more stable

### Experiment 3: Impact of Exploration

1. Reduce ε Decay to 0.98 (fast decay)
2. Train 50 episodes
3. Note final epsilon (should be near 0.05)
4. Reset and try 0.999 (slow decay)
5. Compare results

**Expected**: Slower decay explores longer, finds better solutions

---

## 📈 Interpreting the Charts

### Reward History
```
Reward
  ↑
  │ ╱──────────  (converges over time)
  │╱
  └─────────────► Episodes
```

- Horizontal line = converged
- Rising line = still learning  
- Flat line = plateaued

### Q-Value Heatmap
```
Cyan brightness represents learned preferences:
  Bright = agent learned to value this cell
  Dark = agent avoids this cell
```

---

## 🐛 If Something Goes Wrong

### Agent Not Learning
- Increase α (try 0.15)
- Ensure ε Decay is 0.99+ (too much decay means stops exploring)
- Run more episodes (wait 100+)

### Traffic Disabled Accidentally  
- Toggle "Traffic events" in Parameters

### Performance Stuck
- Hit "Reset All" to clear Q-table
- Try different hyperparameters
- Switch to SARSA (more stable)

### Port 3000 Already Used
```bash
PORT=3001 npm start
```

---

## 📚 Learn More

After the quick start, explore:

1. **Read ALGORITHMS_GUIDE.md**
   - Deep dive into Q-Learning vs SARSA
   - Mathematical foundations
   - When to use each

2. **Check Python Code**
   - `python/q_learning.py`: Algorithm with comments
   - `python/environment.py`: MDP formulation
   - `python/trainer.py`: Full training loops

3. **Read Online Resources**
   - OpenAI Gym: https://gym.openai.com/
   - DeepMind RL: https://deepmind.com/
   - Sutton & Barto book: Gold standard RL textbook

---

## 💡 Tips for Best Results

✅ **Do this**:
- Start with default parameters
- Run at least 100 episodes before judging
- Compare algorithms side-by-side  
- Take screenshots of learning curves
- Experiment with one parameter at a time

❌ **Avoid this**:
- Changing too many parameters at once
- Judging after only 10 episodes
- Expecting perfect convergence
- Ignoring the traffic effects

---

## 🎓 What You're Learning

By observing the simulation, you're seeing:
- ✅ How RL agents explore unknown environments
- ✅ How they exploit learned knowledge
- ✅ The exploration-exploitation tradeoff
- ✅ How Q-values guide decision-making
- ✅ Why off-policy (Q-L) vs on-policy (SARSA) matters

---

**Ready to dive deeper?** Check out the COMPLETE_README.md and ALGORITHMS_GUIDE.md!

**Have questions?** The code is heavily commented - read the Python files!

**Next**: Try running the Python trainer to compare algorithms in bulk!

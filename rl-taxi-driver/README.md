# 🚕 RL Taxi Driver — Q-Learning Simulation

A fully interactive Reinforcement Learning simulation where a taxi agent learns to pick up and drop off passengers using **Q-Learning** (or **SARSA**) on a dynamic 8×8 city grid.

---

## 🚀 Quick Start (VS Code)

### Prerequisites
- [Node.js](https://nodejs.org/) v14 or higher installed on your machine

### Steps

1. **Open the project folder in VS Code**
   ```
   File → Open Folder → select `rl-taxi-driver`
   ```

2. **Open the integrated terminal**
   ```
   Terminal → New Terminal   (or Ctrl + `)
   ```

3. **Install dependencies**
   ```bash
   npm install
   ```

4. **Start the server**
   ```bash
   npm start
   ```

5. **Open in browser**
   ```
   http://localhost:3000
   ```

---

## 📁 Project Structure

```
rl-taxi-driver/
├── server.js              ← Express server (serves /public)
├── package.json
├── README.md
└── public/
    ├── index.html         ← Main HTML layout
    ├── css/
    │   └── style.css      ← All visual styling
    └── js/
        ├── constants.js   ← Grid config, rewards, shared state object
        ├── environment.js ← Traffic generation, episode init, transitions
        ├── agent.js       ← Q-table, ε-greedy policy, Q-Learning & SARSA
        ├── renderer.js    ← Canvas drawing (grid, taxi, passenger, arrows)
        ├── charts.js      ← Reward history chart + Q-value heatmap
        ├── ui.js          ← DOM updates, sliders, toggles, event log
        └── main.js        ← Game loop, episode lifecycle, app init
```

---

## 🎮 Controls

| Control | Description |
|---|---|
| **Start Training** | Begin continuous episode training |
| **Pause / Resume** | Freeze and inspect the current state |
| **Reset All** | Clear Q-table and all statistics |
| **Step Once** | Execute a single RL step manually |
| **Sim Speed** | 1× – 80× simulation speed |
| **Learning Rate (α)** | How fast Q-values update (0.01 – 0.20) |
| **Discount (γ)** | How much future rewards are valued (0.50 – 0.99) |
| **ε Decay** | How quickly exploration reduces (0.980 – 0.999) |
| **Q-Learning / SARSA** | Toggle between off-policy and on-policy RL |
| **Show Q-values** | Toggle cyan heatmap overlay on the grid |
| **Traffic events** | Enable / disable dynamic traffic zones |

---

## 🧠 Reinforcement Learning Details

### State Space
`(agent_row, agent_col, passenger_row, passenger_col, dest_row, dest_col, passenger_picked_up)`

### Action Space
`UP | DOWN | LEFT | RIGHT` (4 discrete actions)

### Reward Function
| Event | Reward |
|---|---|
| Successful pickup | **+10** |
| Successful drop-off | **+20** |
| Efficiency bonus (fast delivery) | **up to +10** |
| Per step | **–1** |
| Entering heavy traffic | **–5** |
| Entering mild traffic | **–2** |
| Surprise traffic spike (5% chance) | **–5** (stochastic) |
| Episode timeout | **–20** |

### Algorithms
- **Q-Learning** (default): Off-policy TD control — updates toward greedy max of next state
- **SARSA**: On-policy TD control — updates toward the action actually taken next

### Stochasticity
- Traffic zones **randomise every episode** (agent cannot memorise a fixed map)
- 5% per-step chance of a **surprise traffic spike** in the next cell

---

## 📊 What to Watch

1. **Reward History chart** — should trend upward as the agent learns
2. **Q-Value heatmap** — cells "light up" cyan as the agent builds knowledge
3. **Phase badge** — transitions from "🎲 Exploring" to "🎯 Exploiting" as ε decays
4. **Avg steps (last 10)** — should decrease over time (more efficient routes)
5. **Successful Drops vs Timeouts** — success rate should rise dramatically

---

## 🛠 Extending the Project

- **Increase grid size**: Change `GRID` in `constants.js` (try 10×10)
- **Add obstacles/walls**: Modify `applyAction` in `environment.js`
- **Multiple passengers**: Extend the state space in `agent.js`
- **Deep Q-Network (DQN)**: Replace the Q-table with a neural network

---

## 📄 License
MIT — free to use, modify, and share.

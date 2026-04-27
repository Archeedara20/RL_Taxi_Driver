/**
 * charts.js
 * Draws the Reward History line chart and the Q-Value heatmap.
 * Both canvases are in the right panel.
 */

// ── Canvas setup ─────────────────────────────────────────────────────────
const rewardCanvas = document.getElementById('rewardChart');
const rctx         = rewardCanvas.getContext('2d');

const qCanvas = document.getElementById('qValueCanvas');
const qctx    = qCanvas.getContext('2d');

// Size canvases after DOM is ready (called from main.js)
function initChartSizes() {
  rewardCanvas.width  = rewardCanvas.parentElement.clientWidth - 16 || 260;
  rewardCanvas.height = 120;
  qCanvas.width       = qCanvas.parentElement.clientWidth - 16 || 260;
  qCanvas.height      = 220;
}

// ── Reward History chart ─────────────────────────────────────────────────
function drawRewardChart() {
  const w = rewardCanvas.width, h = rewardCanvas.height;
  rctx.clearRect(0, 0, w, h);
  rctx.fillStyle = 'rgba(10,12,20,0.4)';
  rctx.fillRect(0, 0, w, h);

  const data = state.rewardHistory;
  if (data.length < 2) return;

  const minR  = Math.min(...data);
  const maxR  = Math.max(...data);
  const range = maxR - minR || 1;
  const pad   = { l: 30, r: 8, t: 10, b: 20 };
  const pw    = w - pad.l - pad.r;
  const ph    = h - pad.t - pad.b;

  // Zero baseline
  const zeroY = pad.t + ph - (0 - minR) / range * ph;
  rctx.strokeStyle = 'rgba(74,85,120,0.5)';
  rctx.lineWidth   = 1;
  rctx.setLineDash([3, 4]);
  rctx.beginPath();
  rctx.moveTo(pad.l, zeroY); rctx.lineTo(w - pad.r, zeroY);
  rctx.stroke();
  rctx.setLineDash([]);

  // Gradient fill under the curve
  const grad = rctx.createLinearGradient(0, pad.t, 0, h - pad.b);
  grad.addColorStop(0, 'rgba(0,229,255,0.3)');
  grad.addColorStop(1, 'rgba(0,229,255,0)');

  rctx.beginPath();
  data.forEach((v, i) => {
    const x = pad.l + (i / (data.length - 1)) * pw;
    const y = pad.t + ph - (v - minR) / range * ph;
    i === 0 ? rctx.moveTo(x, y) : rctx.lineTo(x, y);
  });
  rctx.lineTo(w - pad.r, h - pad.b);
  rctx.lineTo(pad.l, h - pad.b);
  rctx.closePath();
  rctx.fillStyle = grad;
  rctx.fill();

  // Main line
  rctx.beginPath();
  data.forEach((v, i) => {
    const x = pad.l + (i / (data.length - 1)) * pw;
    const y = pad.t + ph - (v - minR) / range * ph;
    i === 0 ? rctx.moveTo(x, y) : rctx.lineTo(x, y);
  });
  rctx.strokeStyle = '#00e5ff';
  rctx.lineWidth   = 1.5;
  rctx.stroke();

  // 10-episode moving average (orange)
  if (data.length >= 10) {
    rctx.beginPath();
    let first = true;
    for (let i = 9; i < data.length; i++) {
      const avg = data.slice(i - 9, i + 1).reduce((a, b) => a + b, 0) / 10;
      const x   = pad.l + (i / (data.length - 1)) * pw;
      const y   = pad.t + ph - (avg - minR) / range * ph;
      if (first) { rctx.moveTo(x, y); first = false; } else rctx.lineTo(x, y);
    }
    rctx.strokeStyle = '#ff6b35';
    rctx.lineWidth   = 2;
    rctx.stroke();
  }

  // Y-axis labels
  rctx.fillStyle  = '#4a5578';
  rctx.font       = '9px "Share Tech Mono", monospace';
  rctx.textAlign  = 'right';
  rctx.fillText(maxR.toFixed(0), pad.l - 3, pad.t + 4);
  rctx.fillText(minR.toFixed(0), pad.l - 3, h - pad.b);

  // Legend
  rctx.textAlign  = 'left';
  rctx.fillStyle  = '#00e5ff'; rctx.fillText('reward', pad.l + 2,  h - 3);
  rctx.fillStyle  = '#ff6b35'; rctx.fillText('avg10',  pad.l + 52, h - 3);
}

// ── Q-Value heatmap ──────────────────────────────────────────────────────
function drawQValueMap() {
  const w = qCanvas.width, h = qCanvas.height;
  qctx.clearRect(0, 0, w, h);
  qctx.fillStyle = 'rgba(10,12,20,0.4)';
  qctx.fillRect(0, 0, w, h);

  if (!state.passengerPos) return;

  const cellW = w / GRID, cellH = h / GRID;

  for (let r = 0; r < GRID; r++) {
    for (let c = 0; c < GRID; c++) {
      const key = stateKey(
        r, c,
        state.passengerPos.r, state.passengerPos.c,
        state.destinationPos.r, state.destinationPos.c,
        state.passengerPickedUp
      );
      const qs  = state.Q[key];
      const x   = c * cellW, y = r * cellH;

      if (qs) {
        const maxv = Math.max(...qs);
        const norm = Math.min(1, Math.max(0, (maxv + 5) / 30));

        // Interpolate cyan (high) ↔ purple (low)
        const red   = Math.floor(norm * 0   + 124 * (1 - norm));
        const green = Math.floor(norm * 229 + 58  * (1 - norm));
        const blue  = Math.floor(norm * 255 + 237 * (1 - norm));

        qctx.fillStyle   = `rgb(${red},${green},${blue})`;
        qctx.globalAlpha = 0.15 + norm * 0.7;
        qctx.fillRect(x + 1, y + 1, cellW - 2, cellH - 2);
        qctx.globalAlpha = 1;

        // Best-action micro-arrow
        const best = qs.indexOf(Math.max(...qs));
        const cx = x + cellW / 2, cy = y + cellH / 2;
        const len = cellW * 0.3;
        let adx = 0, ady = 0;
        if (best === 0) ady = -1;
        else if (best === 1) ady = 1;
        else if (best === 2) adx = -1;
        else adx = 1;

        qctx.strokeStyle = `rgb(${red},${green},${blue})`;
        qctx.lineWidth   = 1;
        qctx.globalAlpha = 0.5 + norm * 0.5;
        qctx.beginPath();
        qctx.moveTo(cx, cy);
        qctx.lineTo(cx + adx * len, cy + ady * len);
        qctx.stroke();
        qctx.globalAlpha = 1;
      } else {
        qctx.fillStyle = '#0d1018';
        qctx.fillRect(x, y, cellW, cellH);
      }

      // Cell border
      qctx.strokeStyle = '#1a2035';
      qctx.lineWidth   = 0.5;
      qctx.strokeRect(x + 0.5, y + 0.5, cellW - 1, cellH - 1);
    }
  }

  // Highlight agent's current cell
  if (state.agentPos) {
    const x = state.agentPos.c * cellW, y = state.agentPos.r * cellH;
    qctx.strokeStyle = '#FFD700';
    qctx.lineWidth   = 2;
    qctx.strokeRect(x + 1, y + 1, cellW - 2, cellH - 2);
  }
}

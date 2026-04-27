/**
 * renderer.js
 * All Canvas 2D drawing for the main city grid.
 * Reads from `state` (constants.js) but never mutates it.
 */

const canvas = document.getElementById('gridCanvas');
const ctx    = canvas.getContext('2d');
canvas.width  = CANVAS_SIZE;
canvas.height = CANVAS_SIZE;

// ── Main render entry point ──────────────────────────────────────────────
function render() {
  ctx.clearRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);

  // Background
  ctx.fillStyle = '#0d1018';
  ctx.fillRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);

  drawGrid();
  if (state.destinationPos) drawDestination();
  if (state.passengerPos && !state.passengerPickedUp) drawPassenger();
  drawAgent();
  if (state.showQValues && state.passengerPos) drawPolicyArrow();
  drawHUD();
}

// ── Grid cells ───────────────────────────────────────────────────────────
function drawGrid() {
  for (let r = 0; r < GRID; r++) {
    for (let c = 0; c < GRID; c++) {
      const x = c * CELL, y = r * CELL;
      const t = (state.trafficMap[r] || [])[c] || 0;

      // Base fill
      ctx.fillStyle = t === 2
        ? 'rgba(255,51,102,0.18)'
        : t === 1
          ? 'rgba(255,200,0,0.10)'
          : 'rgba(19,25,38,0.8)';
      ctx.fillRect(x, y, CELL, CELL);

      // Q-value heat overlay
      if (state.showQValues && state.passengerPos) {
        const key = stateKey(
          r, c,
          state.passengerPos.r, state.passengerPos.c,
          state.destinationPos.r, state.destinationPos.c,
          state.passengerPickedUp
        );
        const qs = state.Q[key];
        if (qs) {
          const maxv       = Math.max(...qs);
          const normalized = Math.min(1, Math.max(0, (maxv + 5) / 30));
          ctx.fillStyle = `rgba(0,229,255,${normalized * 0.18})`;
          ctx.fillRect(x, y, CELL, CELL);
        }
      }

      // Grid lines
      ctx.strokeStyle = '#151b2e';
      ctx.lineWidth   = 1;
      ctx.strokeRect(x + 0.5, y + 0.5, CELL - 1, CELL - 1);

      // Traffic visual decoration
      if (t === 2) {
        ctx.strokeStyle = 'rgba(255,51,102,0.4)';
        ctx.lineWidth   = 1.5;
        ctx.strokeRect(x + 2, y + 2, CELL - 4, CELL - 4);
        ctx.fillStyle = 'rgba(255,51,102,0.6)';
        [[3,3],[CELL-7,3],[3,CELL-7],[CELL-7,CELL-7]].forEach(([dx,dy]) => {
          ctx.fillRect(x + dx, y + dy, 4, 4);
        });
      } else if (t === 1) {
        ctx.strokeStyle = 'rgba(255,200,0,0.25)';
        ctx.lineWidth   = 1;
        ctx.strokeRect(x + 3, y + 3, CELL - 6, CELL - 6);
      }

      // Coordinate label
      ctx.fillStyle = 'rgba(74,85,120,0.6)';
      ctx.font      = '8px "Share Tech Mono", monospace';
      ctx.fillText(`${r},${c}`, x + 3, y + 10);
    }
  }
}

// ── Destination flag ─────────────────────────────────────────────────────
function drawDestination() {
  const { r, c } = state.destinationPos;
  const x = c * CELL, y = r * CELL;
  ctx.fillStyle = 'rgba(255,107,53,0.2)';
  ctx.fillRect(x + 1, y + 1, CELL - 2, CELL - 2);
  drawDestIcon(x + CELL / 2, y + CELL / 2, '#FF6B35');
}

function drawDestIcon(x, y, color) {
  ctx.save();
  ctx.fillStyle   = color;
  ctx.shadowColor = color;
  ctx.shadowBlur  = 12;

  // Flag pole
  ctx.beginPath();
  ctx.moveTo(x - 4, y + 12);
  ctx.lineTo(x - 4, y - 12);
  ctx.lineWidth   = 2.5;
  ctx.strokeStyle = color;
  ctx.stroke();

  // Flag triangle
  ctx.beginPath();
  ctx.moveTo(x - 4, y - 12);
  ctx.lineTo(x + 12, y - 6);
  ctx.lineTo(x - 4, y);
  ctx.closePath();
  ctx.fill();

  // Pulsing base ring
  const t = (Date.now() / 800) % 1;
  ctx.strokeStyle  = `rgba(255,107,53,0.4)`;
  ctx.lineWidth    = 1.5;
  ctx.globalAlpha  = 1 - t;
  ctx.beginPath();
  ctx.arc(x, y + 12, 4 + t * 6, 0, Math.PI * 2);
  ctx.stroke();
  ctx.globalAlpha = 1;
  ctx.restore();
}

// ── Passenger icon ───────────────────────────────────────────────────────
function drawPassenger() {
  const { r, c } = state.passengerPos;
  const x = c * CELL, y = r * CELL;
  ctx.fillStyle = 'rgba(0,255,136,0.15)';
  ctx.fillRect(x + 1, y + 1, CELL - 2, CELL - 2);
  drawPassengerIcon(x + CELL / 2, y + CELL / 2, '#00FF88');
}

function drawPassengerIcon(x, y, color) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.lineWidth   = 2;
  ctx.shadowColor = color;
  ctx.shadowBlur  = 10;

  // Stick figure
  ctx.fillStyle = color;
  ctx.beginPath(); ctx.arc(x, y - 10, 5, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath();
  ctx.moveTo(x, y - 5); ctx.lineTo(x, y + 5);
  ctx.moveTo(x - 7, y); ctx.lineTo(x + 7, y);
  ctx.moveTo(x, y + 5); ctx.lineTo(x - 5, y + 12);
  ctx.moveTo(x, y + 5); ctx.lineTo(x + 5, y + 12);
  ctx.stroke();

  // Pulsing ring
  const t = (Date.now() / 600) % 1;
  ctx.strokeStyle  = `rgba(0,255,136,${1 - t})`;
  ctx.lineWidth    = 1.5;
  ctx.beginPath(); ctx.arc(x, y, 16 + t * 8, 0, Math.PI * 2); ctx.stroke();
  ctx.restore();
}

// ── Taxi agent ───────────────────────────────────────────────────────────
function drawAgent() {
  const ar = state.animAgentPos.r;
  const ac = state.animAgentPos.c;
  const ax = ac * CELL + CELL / 2;
  const ay = ar * CELL + CELL / 2;
  drawTaxiIcon(ax, ay, state.passengerPickedUp);
}

function drawTaxiIcon(x, y, hasPassenger) {
  ctx.save();
  // Glow
  const grd = ctx.createRadialGradient(x, y, 2, x, y, 24);
  grd.addColorStop(0, hasPassenger ? 'rgba(0,255,136,0.4)' : 'rgba(255,215,0,0.35)');
  grd.addColorStop(1, 'transparent');
  ctx.fillStyle = grd;
  ctx.beginPath(); ctx.arc(x, y, 22, 0, Math.PI * 2); ctx.fill();

  // Car body
  ctx.fillStyle = hasPassenger ? '#00e070' : '#FFD700';
  ctx.beginPath();
  ctx.roundRect(x - 14, y - 8, 28, 16, 4);
  ctx.fill();

  // Roof
  ctx.fillStyle = hasPassenger ? '#00bb55' : '#cc9900';
  ctx.beginPath();
  ctx.roundRect(x - 8, y - 14, 16, 8, 3);
  ctx.fill();

  // Windows
  ctx.fillStyle = 'rgba(10,12,20,0.8)';
  ctx.fillRect(x - 6, y - 12, 5, 5);
  ctx.fillRect(x + 1, y - 12, 5, 5);

  // Wheels
  ctx.fillStyle = '#1a1a2e';
  [x - 9, x + 9].forEach(wx => {
    ctx.beginPath(); ctx.arc(wx, y + 8, 4, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#444'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(wx, y + 8, 4, 0, Math.PI * 2); ctx.stroke();
  });

  // Lights
  ctx.fillStyle = 'rgba(255,255,200,0.9)';
  ctx.fillRect(x + 13, y - 3, 3, 5);
  ctx.fillStyle = 'rgba(255,50,50,0.9)';
  ctx.fillRect(x - 16, y - 3, 3, 5);

  ctx.restore();
}

// ── Policy arrow on agent cell ───────────────────────────────────────────
function drawPolicyArrow() {
  const { r, c } = state.agentPos;
  const key = stateKey(
    r, c,
    state.passengerPos.r, state.passengerPos.c,
    state.destinationPos.r, state.destinationPos.c,
    state.passengerPickedUp
  );
  const qs = state.Q[key];
  if (!qs) return;

  const maxv = Math.max(...qs);
  if (maxv < -10) return;
  const bestA    = qs.indexOf(maxv);
  const intensity = Math.min(1, Math.max(0.1, (maxv + 10) / 30));

  ctx.save();
  ctx.globalAlpha  = intensity * 0.7;
  ctx.strokeStyle  = '#00e5ff';
  ctx.fillStyle    = '#00e5ff';
  ctx.lineWidth    = 2;

  const x  = c * CELL + CELL / 2;
  const y  = r * CELL + CELL / 2;
  const len = 12;
  let dx = 0, dy = 0;
  if (bestA === 0) dy = -1;
  else if (bestA === 1) dy = 1;
  else if (bestA === 2) dx = -1;
  else dx = 1;

  const ex = x + dx * len, ey = y + dy * len;
  ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(ex, ey); ctx.stroke();

  // Arrowhead
  const ax = -dy * 5, ay = dx * 5;
  ctx.beginPath();
  ctx.moveTo(ex, ey);
  ctx.lineTo(ex - dx * 6 + ax, ey - dy * 6 + ay);
  ctx.lineTo(ex - dx * 6 - ax, ey - dy * 6 - ay);
  ctx.closePath(); ctx.fill();

  ctx.restore();
}

// ── HUD overlay at bottom of canvas ─────────────────────────────────────
function drawHUD() {
  ctx.fillStyle = 'rgba(10,12,20,0.7)';
  ctx.fillRect(0, CANVAS_SIZE - 22, CANVAS_SIZE, 22);
  ctx.fillStyle = '#4a5578';
  ctx.font      = '10px "Share Tech Mono", monospace';
  ctx.fillText(
    `Steps: ${state.episodeSteps}/${MAX_STEPS}   ` +
    `Reward: ${state.episodeReward.toFixed(1)}   ` +
    `ε: ${state.epsilon.toFixed(3)}`,
    8, CANVAS_SIZE - 8
  );
}

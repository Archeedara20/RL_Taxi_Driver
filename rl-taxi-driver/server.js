const express = require('express');
const path = require('path');

const app = express();
const PORT = 3000;

// Serve all static files from the /public folder
app.use(express.static(path.join(__dirname, 'public')));

// Fallback: always serve index.html for any unmatched routes
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

app.listen(PORT, () => {
  console.log('');
  console.log('  ██████╗ ██╗      ████████╗ █████╗ ██╗  ██╗██╗');
  console.log('  ██╔══██╗██║      ╚══██╔══╝██╔══██╗╚██╗██╔╝██║');
  console.log('  ██████╔╝██║         ██║   ███████║ ╚███╔╝ ██║');
  console.log('  ██╔══██╗██║         ██║   ██╔══██║ ██╔██╗ ██║');
  console.log('  ██║  ██║███████╗    ██║   ██║  ██║██╔╝ ██╗██║');
  console.log('  ╚═╝  ╚═╝╚══════╝    ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝');
  console.log('');
  console.log('  🚕  RL Taxi Driver — Q-Learning Simulation');
  console.log(`  ✅  Server running at: http://localhost:${PORT}`);
  console.log('');
  console.log('  Open the URL above in your browser to start.');
  console.log('  Press Ctrl+C to stop the server.');
  console.log('');
});

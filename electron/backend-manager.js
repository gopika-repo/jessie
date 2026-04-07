const { spawn, execSync } = require('child_process');
const path = require('path');
const http = require('http');

const activeProcesses = [];

function killProcessOnWindows(pid) {
  try {
    execSync(`taskkill /F /PID ${pid} /T`, { stdio: 'ignore' });
  } catch (e) {}
}

function healthCheck(port) {
  return new Promise((resolve) => {
    http.get(`http://localhost:${port}/health`, (res) => {
      resolve(res.statusCode === 200);
    }).on('error', () => resolve(false));
  });
}

function spawnService(name, command, args, cwd, port, retries = 3) {
  console.log(`Starting ${name}...`);
  
  const proc = spawn(command, args, { cwd, detached: false, windowsHide: true });
  activeProcesses.push(proc);

  proc.stdout.on('data', () => {}); // ignoring output
  proc.stderr.on('data', () => {});

  proc.on('close', (code) => {
    console.log(`${name} exited with code ${code}`);
    activeProcesses.splice(activeProcesses.indexOf(proc), 1);
    
    if (retries > 0) {
      console.log(`Restarting ${name}... (${retries} retries left)`);
      setTimeout(() => {
        spawnService(name, command, args, cwd, port, retries - 1);
      }, 2000);
    }
  });

  // Health check loop
  if(port) {
    const check = setInterval(async () => {
      const ok = await healthCheck(port);
      if(!ok) console.log(`Warning: ${name} health check failed`);
    }, 10000);
  }
}

function spawnBackend() {
  const backendDir = path.join(__dirname, '../backend');
  
  // Choose python executable based on platform/packaged
  // 'pythonw' hides console on windows
  const pythonCmd = 'pythonw'; // Assume available in PATH or inside venv
  
  // 1. Start FastAPI Core 
  // Should ideally use the venv python if available, but for generic packaging standard PATH is used
  // User asked for "pythonw" explicitly.
  spawnService('FastAPI Core', pythonCmd, ['-m', 'uvicorn', 'main:app', '--host', '0.0.0.0', '--port', '8000'], backendDir, 8000);
  
  // 2. Start 6 MCP Servers
  const mcpServers = [
    { name: 'browser', port: 8001 },
    { name: 'whatsapp', port: 8002 },
    { name: 'notes', port: 8003 },
    { name: 'files', port: 8004 },
    { name: 'system', port: 8005 },
    { name: 'calendar', port: 8006 },
  ];

  mcpServers.forEach(server => {
    spawnService(`MCP ${server.name}`, pythonCmd, ['-m', `mcp_servers.${server.name}.server`], backendDir, server.port);
  });
}

function killAllBackends() {
  console.log('Shutting down all backend subprocesses...');
  activeProcesses.forEach((proc) => {
    if (proc.pid) {
      // Use standard Taskkill to forcefully clean process tree on Windows
      killProcessOnWindows(proc.pid);
    }
  });
}

module.exports = {
  spawnBackend,
  killAllBackends
};

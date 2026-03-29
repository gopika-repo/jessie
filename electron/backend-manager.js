const { spawn } = require('child_process');
const path = require('path');
const os = require('os');
const fs = require('fs');

let mainBackendProcess = null;
let mcpProcesses = [];
let healthCheckInterval = null;

const PYTHON_BIN = os.platform() === 'win32' ? path.join(__dirname, '../.venv/Scripts/python.exe') : path.join(__dirname, '../.venv/bin/python');
const FALLBACK_PYTHON = os.platform() === 'win32' ? 'python' : 'python3';
const BACKEND_DIR = path.join(__dirname, '../backend');
const MCP_DIR = path.join(__dirname, '..'); // Run from root
const VENV_BIN = fs.existsSync(PYTHON_BIN) ? PYTHON_BIN : FALLBACK_PYTHON;

const SERVERS = [
    { name: 'browser', script: 'mcp_servers.browser.server', port: 8001 },
    { name: 'whatsapp', script: 'mcp_servers.whatsapp.server', port: 8002 },
    { name: 'notes', script: 'mcp_servers.notes.server', port: 8003 },
    { name: 'files', script: 'mcp_servers.files.server', port: 8004 },
    { name: 'system', script: 'mcp_servers.system.server', port: 8005 },
    { name: 'memory', script: 'mcp_servers.memory.server', port: 8006 },
];

function spawnProcess(name, script, cwd) {
    console.log(`[Manager] Spawning process: ${name} with module ${script}`);
    const proc = spawn(VENV_BIN, ['-m', script], { 
        cwd: cwd, 
        stdio: 'pipe',
        env: { ...process.env, PYTHONUNBUFFERED: '1' }
    });
    
    proc.stdout.on('data', data => console.log(`[${name}] ${data.toString().trim()}`));
    proc.stderr.on('data', data => console.error(`[${name} ERR] ${data.toString().trim()}`));
    proc.on('close', code => {
        console.log(`[${name}] Exited with code ${code}`);
    });
    
    return proc;
}

async function startBackend() {
    console.log("[Manager] Starting Python Backend & MCP Ecosystem...");

    // Spawn 6 MCP Servers
    SERVERS.forEach(srv => {
        const proc = spawnProcess(srv.name, srv.script, MCP_DIR);
        mcpProcesses.push({ name: srv.name, script: srv.script, proc, port: srv.port });
    });

    // Spawn Main Orchestrator Backend (FastAPI on 8000)
    mainBackendProcess = spawn(VENV_BIN, ['-m', 'uvicorn', 'main:app', '--host', '127.0.0.1', '--port', '8000'], {
        cwd: BACKEND_DIR,
        stdio: 'pipe',
        env: { ...process.env, PYTHONUNBUFFERED: '1' }
    });
    
    mainBackendProcess.stdout.on('data', data => console.log(`[NOVA BACKEND] ${data.toString().trim()}`));
    mainBackendProcess.stderr.on('data', data => console.error(`[NOVA BACKEND ERR] ${data.toString().trim()}`));
    mainBackendProcess.on('close', code => console.log(`[NOVA BACKEND] Exited with code ${code}`));

    // Start Health Check Loop
    healthCheckInterval = setInterval(healthCheck, 15000);
}

async function isAlive(url) {
    try {
        // Use node-fetch or similar logic. In Electron main, we can use net.request or just a simple fetch
        const res = await fetch(url).catch(() => ({ ok: false }));
        return res.ok || res.status === 404; // 404 means the server is up but the specific doc/route isn't there
    } catch {
        return false;
    }
}

async function healthCheck() {
    // Check main backend
    const backendAlive = await isAlive('http://127.0.0.1:8000/api/health');
    if (!backendAlive) {
        console.warn("[Manager] Main backend is unresponsive. Restarting...");
        mainBackendProcess?.kill();
        mainBackendProcess = spawn(VENV_BIN, ['-m', 'uvicorn', 'main:app', '--host', '127.0.0.1', '--port', '8000'], { cwd: BACKEND_DIR });
    }

    // Check MCPs (Quick check if process is still running)
    mcpProcesses.forEach(srv => {
        if (srv.proc.exitCode !== null) {
            console.warn(`[Manager] MCP ${srv.name} has died. Restarting...`);
            srv.proc = spawnProcess(srv.name, srv.script, MCP_DIR);
        }
    });
}

function stopBackend() {
    console.log("[Manager] Stopping all backend processes gently...");
    if (healthCheckInterval) clearInterval(healthCheckInterval);
    
    if (mainBackendProcess) mainBackendProcess.kill();
    mcpProcesses.forEach(srv => {
        if (srv.proc) srv.proc.kill();
    });
}

module.exports = { startBackend, stopBackend };

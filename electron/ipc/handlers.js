/**
 * NOVA — IPC Channel Handlers
 * Handles communication between the Electron main process and the renderer.
 */

module.exports = function registerHandlers(ipcMain, getMainWindow) {
    // ── Window Controls ─────────────────────────────────────────
    ipcMain.on('window:minimize', () => {
        const win = getMainWindow();
        if (win) win.minimize();
    });

    ipcMain.on('window:maximize', () => {
        const win = getMainWindow();
        if (win) {
            win.isMaximized() ? win.unmaximize() : win.maximize();
        }
    });

    ipcMain.on('window:close', () => {
        const win = getMainWindow();
        if (win) win.close();
    });

    // ── Backend URL ─────────────────────────────────────────────
    ipcMain.handle('backend:url', () => {
        return process.env.BACKEND_URL || 'http://localhost:8000';
    });

    // ── Voice Commands ──────────────────────────────────────────
    ipcMain.handle('voice:start', async () => {
        // TODO: Signal backend to start listening
        return { status: 'listening' };
    });

    ipcMain.handle('voice:stop', async () => {
        // TODO: Signal backend to stop listening
        return { status: 'stopped' };
    });

    // ── Command Execution ─────────────────────────────────────
    ipcMain.handle('command:send', async (_event, command) => {
        // TODO: Forward command to FastAPI backend via HTTP/WebSocket
        return { status: 'received', command };
    });

    // ── Memory Queries ────────────────────────────────────────
    ipcMain.handle('memory:get', async (_event, query) => {
        // TODO: Query backend memory endpoint
        return { results: [], query };
    });
};

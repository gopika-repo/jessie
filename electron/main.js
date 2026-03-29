const { app, BrowserWindow, ipcMain, globalShortcut, Tray, Menu } = require('electron');
const path = require('path');
const { startBackend, stopBackend } = require('./backend-manager');

let mainWindow;
let tray;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 440,
    height: 700,
    show: false,
    frame: false,
    resizable: true,
    alwaysOnTop: true,
    transparent: true,
    backgroundColor: '#00000000',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
    },
  });

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:5173');
  } else {
    mainWindow.loadFile(path.join(__dirname, '../frontend/dist/index.html'));
  }

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

function createTray() {
  const iconPath = path.join(__dirname, '../public/icon.png');
  // Handle missing icon gracefully
  try {
    tray = new Tray(iconPath);
  } catch (e) {
    console.warn("Tray icon not found at", iconPath);
    // Fallback or empty tray if needed
    return;
  }
  
  const contextMenu = Menu.buildFromTemplate([
    { label: 'NOVA Assistant', enabled: false },
    { type: 'separator' },
    { label: 'Toggle NOVA (Ctrl+Space)', click: toggleWindow },
    { type: 'separator' },
    { label: 'Quit', click: () => app.quit() },
  ]);
  tray.setToolTip('NOVA: Hey Nova is listening');
  tray.setContextMenu(contextMenu);
}

function toggleWindow() {
  if (!mainWindow) return;
  if (mainWindow.isVisible()) {
    mainWindow.hide();
  } else {
    mainWindow.show();
    mainWindow.focus();
  }
}

app.whenReady().then(() => {
  createWindow();
  createTray();
  startBackend();

  // Global Shortcut: Ctrl+Space
  globalShortcut.register('Control+Space', () => {
    toggleWindow();
  });

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

// IPC Handlers
ipcMain.on('nova:minimize', () => mainWindow?.minimize());
ipcMain.on('nova:maximize', () => {
  if (!mainWindow) return;
  if (mainWindow.isMaximized()) mainWindow.unmaximize();
  else mainWindow.maximize();
});
ipcMain.on('nova:close', () => mainWindow?.hide());
ipcMain.on('nova:always-on-top', (event, toggle) => {
  mainWindow?.setAlwaysOnTop(toggle);
});

// Auto-launch Logic (Basic)
app.setLoginItemSettings({
  openAtLogin: true,
  path: app.getPath('exe'),
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    stopBackend();
    app.quit();
  }
});

app.on('will-quit', () => {
  globalShortcut.unregisterAll();
  stopBackend();
});

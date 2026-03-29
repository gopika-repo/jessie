const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  nova: {
    // Window Management
    minimize: () => ipcRenderer.send('nova:minimize'),
    maximize: () => ipcRenderer.send('nova:maximize'),
    close: () => ipcRenderer.send('nova:close'),
    toggleAlwaysOnTop: (toggle) => ipcRenderer.send('nova:always-on-top', toggle),
    
    // Core Logic Handlers (Renderer to Main)
    sendMessage: (msg) => ipcRenderer.invoke('nova:send-message', msg),
    toggleMic: () => ipcRenderer.invoke('nova:toggle-mic'),
    getStatus: () => ipcRenderer.invoke('nova:get-status'),

    // Listeners (Main to Renderer)
    onSettings: (callback) => ipcRenderer.on('nav-settings', (_, data) => callback(data)),
  }
});

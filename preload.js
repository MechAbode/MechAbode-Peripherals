const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('peripherals', Object.freeze({
  invoke: (command, payload) => ipcRenderer.invoke('peripherals:invoke', command, payload),
  chooseOpen: (options) => ipcRenderer.invoke('peripherals:dialog-open', options),
  chooseSave: (options) => ipcRenderer.invoke('peripherals:dialog-save', options),
  confirm: (message) => ipcRenderer.invoke('peripherals:confirm', message),
  openExternal: (url) => ipcRenderer.invoke('peripherals:external', url),
  onEvent: (listener) => {
    if (typeof listener !== 'function') return () => {};
    const handler = (_event, name, data) => listener(name, data);
    ipcRenderer.on('backend:event', handler);
    return () => ipcRenderer.removeListener('backend:event', handler);
  },
  onBackendError: (listener) => {
    if (typeof listener !== 'function') return () => {};
    const handler = (_event, message) => listener(String(message));
    ipcRenderer.on('backend:error', handler);
    return () => ipcRenderer.removeListener('backend:error', handler);
  }
}));

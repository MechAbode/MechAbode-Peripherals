const { app, BrowserWindow, ipcMain, dialog, shell } = require('electron');
const { spawn } = require('node:child_process');
const path = require('node:path');
const readline = require('node:readline');

let mainWindow = null;
let backend = null;
let sequence = 0;
const pending = new Map();
const backendPath = app.isPackaged
  ? path.join(process.resourcesPath, 'app', 'peripherals', 'backend.py')
  : path.join(__dirname, 'peripherals', 'backend.py');
const pythonPath = app.isPackaged
  ? path.join(process.resourcesPath, 'python', 'python.exe')
  : (process.env.MECHABODE_PYTHON || path.join(__dirname, '..', 'shared', 'runtime', 'python.exe'));

function sendBackend(command, payload = {}, timeout = 12000) {
  if (!backend || backend.killed) return Promise.reject(new Error('The local service is not running.'));
  const id = String(++sequence);
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => { pending.delete(id); reject(new Error('Local service request timed out.')); }, timeout);
    pending.set(id, { resolve, reject, timer });
    try { backend.stdin.write(JSON.stringify({ id, command, payload }) + '\n'); }
    catch (error) { clearTimeout(timer); pending.delete(id); reject(error); }
  });
}

function startBackend() {
  backend = spawn(pythonPath, ['-u', backendPath], {
    windowsHide: true,
    stdio: ['pipe', 'pipe', 'pipe'],
    cwd: app.isPackaged ? path.join(process.resourcesPath, 'app') : __dirname,
    env: { ...process.env, PYTHONUTF8: '1', PYTHONIOENCODING: 'utf-8' }
  });
  const lines = readline.createInterface({ input: backend.stdout });
  lines.on('line', (line) => {
    let message;
    try { message = JSON.parse(line); } catch { return; }
    if (message.type === 'event') {
      if (mainWindow && !mainWindow.isDestroyed()) mainWindow.webContents.send('backend:event', message.event, message.data);
      return;
    }
    if (message.type !== 'response') return;
    const item = pending.get(String(message.id));
    if (!item) return;
    pending.delete(String(message.id)); clearTimeout(item.timer);
    if (message.ok) item.resolve(message.result);
    else item.reject(new Error(message.error || 'Local service request failed.'));
  });
  backend.stderr.on('data', (chunk) => console.error('[peripherals backend]', String(chunk).trim()));
  backend.on('error', (error) => {
    for (const item of pending.values()) { clearTimeout(item.timer); item.reject(error); }
    pending.clear();
    if (mainWindow && !mainWindow.isDestroyed()) mainWindow.webContents.send('backend:error', error.message);
  });
  backend.on('exit', (code) => {
    for (const item of pending.values()) { clearTimeout(item.timer); item.reject(new Error(`Local service stopped (${code ?? 'unknown'}).`)); }
    pending.clear(); backend = null;
    if (mainWindow && !mainWindow.isDestroyed()) mainWindow.webContents.send('backend:error', 'Local service stopped. Restart the application to reconnect.');
  });
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1220, height: 900, minWidth: 760, minHeight: 620,
    backgroundColor: '#eef3f7', show: false, autoHideMenuBar: true,
    title: 'MechAbode Peripherals · 美科博得外设',
    icon: path.join(__dirname, 'assets', 'peripherals.ico'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: true }
  });
  mainWindow.loadFile(path.join(__dirname, 'renderer', 'index.html'));
  mainWindow.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  mainWindow.once('ready-to-show', () => mainWindow && mainWindow.show());
  mainWindow.on('closed', () => { mainWindow = null; });
}

function assertTrusted(event) {
  if (!mainWindow || event.sender !== mainWindow.webContents) throw new Error('Untrusted application window.');
}

app.whenReady().then(() => {
  app.setAppUserModelId('com.mechabode.peripherals');
  startBackend();
  createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});

ipcMain.handle('peripherals:invoke', async (event, command, payload) => {
  assertTrusted(event);
  const allowed = /^(ping|gamepad\.(activate|stop|state|subscribe|slot|enabled|auto_enable|profile\.(select|save|save_as|delete|import|export)|binding|settings|drift\.start|rumble)|mobile_mouse\.(state|enable|disable|refresh_pairing|unpair|open_usb))$/;
  if (typeof command !== 'string' || !allowed.test(command)) throw new Error('Unsupported operation.');
  return sendBackend(command, payload && typeof payload === 'object' ? payload : {});
});
ipcMain.handle('peripherals:dialog-open', async (event, options) => {
  assertTrusted(event);
  const result = await dialog.showOpenDialog(mainWindow, { properties: ['openFile'], filters: options?.filters || [] });
  return result.canceled ? null : result.filePaths[0];
});
ipcMain.handle('peripherals:dialog-save', async (event, options) => {
  assertTrusted(event);
  const result = await dialog.showSaveDialog(mainWindow, { defaultPath: options?.defaultPath, filters: options?.filters || [] });
  return result.canceled ? null : result.filePath;
});
ipcMain.handle('peripherals:confirm', async (event, message) => {
  assertTrusted(event);
  const result = await dialog.showMessageBox(mainWindow, { type: 'warning', buttons: ['Cancel', 'Delete'], defaultId: 0, cancelId: 0, title: 'MechAbode Peripherals', message: String(message || 'Continue?') });
  return result.response === 1;
});
ipcMain.handle('peripherals:external', async (event, value) => {
  assertTrusted(event);
  let url;
  try { url = new URL(String(value)); } catch { throw new Error('Invalid address.'); }
  if (url.protocol !== 'http:' || !['127.0.0.1', 'localhost', '::1'].includes(url.hostname) && !/^192\.168\.|^10\.|^172\.(1[6-9]|2\d|3[01])\./.test(url.hostname)) throw new Error('Only local network phone pages can be opened.');
  await shell.openExternal(url.toString());
});

app.on('before-quit', async (event) => {
  if (!backend || backend.killed) return;
  event.preventDefault();
  try { await sendBackend('app.close', {}, 2500); } catch { /* Continue shutdown. */ }
  if (backend && !backend.killed) backend.kill();
  app.exit(0);
});

app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });

const { app, BrowserWindow, Menu, ipcMain } = require('electron')
const path = require('path')
const { spawn } = require('child_process')
const fs = require('fs')
const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged

// 保持对窗口对象的全局引用，如果不这样做，窗口将自动关闭
let mainWindow
let workflowProc = null

function createWindow() {
  // 全局缩放比例（例如1.15=放大15%，可按需调节）
  const UI_SCALE_FACTOR = 1.2

  // 创建浏览器窗口（按比例放大）
  mainWindow = new BrowserWindow({
    width: Math.round(950 * UI_SCALE_FACTOR),
    height: Math.round(600 * UI_SCALE_FACTOR),
    minWidth: Math.round(800 * UI_SCALE_FACTOR),
    minHeight: Math.round(500 * UI_SCALE_FACTOR),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    show: false,
    frame: false,
    transparent: false,
    backgroundColor: '#1C1C1E',
    center: true,
    resizable: true
  })

  // 等比例放大渲染内容（内部所有元素比例增大）
  mainWindow.webContents.on('did-finish-load', () => {
    try {
      mainWindow.webContents.setZoomFactor(UI_SCALE_FACTOR)
    } catch (e) {
      console.error('设置页面缩放失败:', e)
    }
  })

  // 加载应用
  if (isDev) {
    // 开发环境 - 等待Vite服务器启动后再加载
    const loadDevServer = () => {
      mainWindow.loadURL('http://127.0.0.1:3000')
      // 在开发环境中打开开发者工具
      mainWindow.webContents.openDevTools()
    }
    
    // 等待一下确保Vite服务器已启动
    setTimeout(loadDevServer, 1000)
  } else {
    // 生产环境
    mainWindow.loadFile(path.join(__dirname, '../../dist-renderer/index.html'))
  }

  // 窗口准备显示时显示窗口
  mainWindow.once('ready-to-show', () => {
    mainWindow.show()
  })

  // 当窗口关闭时触发
  mainWindow.on('closed', () => {
    mainWindow = null
  })
  
  // 设置窗口状态监听
  setupWindowListeners(mainWindow)
}

// Electron 会在初始化后并准备创建浏览器窗口时，调用这个函数
app.whenReady().then(createWindow)

// 当全部窗口关闭时退出应用
app.on('window-all-closed', () => {
  // 在 macOS 上，除非用户用 Cmd + Q 确定地退出，否则绝大部分应用及其菜单栏会保持激活
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

app.on('activate', () => {
  // 在macOS上，当单击dock图标并且没有其他窗口打开时，通常在app中重新创建一个窗口
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow()
  }
})

// 设置应用菜单
function setApplicationMenu() {
  const template = [
    {
      label: '文件',
      submenu: [
        {
          label: '新建项目',
          accelerator: 'CmdOrCtrl+N',
          click: () => {
            // 新建项目功能
          }
        },
        {
          label: '打开项目',
          accelerator: 'CmdOrCtrl+O',
          click: () => {
            // 打开项目功能
          }
        },
        { type: 'separator' },
        {
          label: '退出',
          accelerator: process.platform === 'darwin' ? 'Cmd+Q' : 'Ctrl+Q',
          click: () => {
            app.quit()
          }
        }
      ]
    },
    {
      label: '编辑',
      submenu: [
        { label: '撤销', accelerator: 'CmdOrCtrl+Z', role: 'undo' },
        { label: '重做', accelerator: 'Shift+CmdOrCtrl+Z', role: 'redo' },
        { type: 'separator' },
        { label: '剪切', accelerator: 'CmdOrCtrl+X', role: 'cut' },
        { label: '复制', accelerator: 'CmdOrCtrl+C', role: 'copy' },
        { label: '粘贴', accelerator: 'CmdOrCtrl+V', role: 'paste' }
      ]
    },
    {
      label: '查看',
      submenu: [
        { label: '重新加载', accelerator: 'CmdOrCtrl+R', role: 'reload' },
        { label: '强制重新加载', accelerator: 'CmdOrCtrl+Shift+R', role: 'forceReload' },
        { label: '开发者工具', accelerator: 'F12', role: 'toggleDevTools' },
        { type: 'separator' },
        { label: '实际大小', accelerator: 'CmdOrCtrl+0', role: 'resetZoom' },
        { label: '放大', accelerator: 'CmdOrCtrl+Plus', role: 'zoomIn' },
        { label: '缩小', accelerator: 'CmdOrCtrl+-', role: 'zoomOut' },
        { type: 'separator' },
        { label: '全屏', accelerator: 'F11', role: 'togglefullscreen' }
      ]
    },
    {
      label: '帮助',
      submenu: [
        {
          label: '关于 Refbook',
          click: () => {
            // 显示关于对话框
          }
        }
      ]
    }
  ]

  const menu = Menu.buildFromTemplate(template)
  Menu.setApplicationMenu(menu)
}

// IPC handlers for window controls - 注册在app ready之前
ipcMain.handle('window-minimize', () => {
  console.log('IPC: 收到最小化请求')
  const window = BrowserWindow.getFocusedWindow() || mainWindow
  if (window) {
    window.minimize()
    console.log('IPC: 窗口已最小化')
  } else {
    console.error('IPC: 未找到可操作的窗口')
  }
})

ipcMain.handle('window-maximize', () => {
  console.log('IPC: 收到最大化请求')
  const window = BrowserWindow.getFocusedWindow() || mainWindow
  if (window) {
    window.maximize()
    console.log('IPC: 窗口已最大化')
  } else {
    console.error('IPC: 未找到可操作的窗口')
  }
})

ipcMain.handle('window-restore', () => {
  console.log('IPC: 收到还原请求')
  const window = BrowserWindow.getFocusedWindow() || mainWindow
  if (window) {
    window.restore()
    console.log('IPC: 窗口已还原')
  } else {
    console.error('IPC: 未找到可操作的窗口')
  }
})

ipcMain.handle('window-close', () => {
  console.log('IPC: 收到关闭请求')
  const window = BrowserWindow.getFocusedWindow() || mainWindow
  if (window) {
    window.close()
    console.log('IPC: 窗口已关闭')
  } else {
    console.error('IPC: 未找到可操作的窗口')
  }
})

ipcMain.handle('window-is-maximized', () => {
  const window = BrowserWindow.getFocusedWindow() || mainWindow
  const isMaximized = window ? window.isMaximized() : false
  console.log('IPC: 查询窗口最大化状态:', isMaximized)
  return isMaximized
})

// 应用准备就绪时设置菜单
app.whenReady().then(() => {
  setApplicationMenu()
  console.log('应用已就绪，IPC handlers已注册')
})

// 监听窗口状态变化
function setupWindowListeners(window) {
  console.log('设置窗口状态监听器')
  
  window.on('maximize', () => {
    console.log('窗口已最大化，发送状态变化事件')
    window.webContents.send('window-state-changed', true)
  })
  
  window.on('unmaximize', () => {
    console.log('窗口已取消最大化，发送状态变化事件')
    window.webContents.send('window-state-changed', false)
  })
  
  window.on('restore', () => {
    console.log('窗口已还原，发送状态变化事件')
    window.webContents.send('window-state-changed', false)
  })
} 

// ============ 工作流对接（JSON 行流式桥接） ============
function findExecutableInPath(candidates) {
  const pathEnv = process.env.PATH || ''
  const pathDirs = pathEnv.split(path.delimiter).filter(Boolean)
  const extraDirs = []
  if (process.platform === 'darwin' || process.platform === 'linux') {
    extraDirs.push('/opt/homebrew/bin', '/usr/local/bin', '/usr/bin', '/bin')
  }
  const allDirs = [...pathDirs, ...extraDirs]
  for (const dir of allDirs) {
    for (const base of candidates) {
      const full = path.join(dir, base)
      try {
        if (fs.existsSync(full)) return full
      } catch (_) {
        // 忽略不可访问的 PATH 项，继续尝试下一个候选路径。
      }
    }
  }
  return null
}

function resolvePythonCommand() {
  // 1. 优先检查项目内 openai-agents-python-main 2/.venv 下的 Python
  //    注意：Mac/Linux 是 .venv/bin/python，Windows 是 .venv/Scripts/python.exe
  const root = path.resolve(__dirname, '../../')
  const venvPath = path.join(root, 'openai-agents-python-main 2', '.venv')
  const venvPythonUnix = path.join(venvPath, 'bin', 'python')
  const venvPythonWin = path.join(venvPath, 'Scripts', 'python.exe')

  if (fs.existsSync(venvPythonUnix)) {
    console.log('[resolvePythonCommand] Using venv python:', venvPythonUnix)
    return venvPythonUnix
  }
  if (fs.existsSync(venvPythonWin)) {
    console.log('[resolvePythonCommand] Using venv python:', venvPythonWin)
    return venvPythonWin
  }

  // 2. 检查环境变量 PYTHON
  const envPy = process.env.PYTHON
  if (envPy && envPy.trim()) {
    const candidate = envPy.trim()
    if (path.isAbsolute(candidate)) {
      if (fs.existsSync(candidate)) return candidate
    } else {
      const foundEnv = findExecutableInPath([candidate])
      if (foundEnv) return foundEnv
    }
  }
  const foundPy3 = findExecutableInPath(['python3'])
  if (foundPy3) return foundPy3
  const foundPy = findExecutableInPath(['python'])
  if (foundPy) return foundPy
  return null
}

function ensureKillWorkflow() {
  if (workflowProc) {
    try {
      workflowProc.kill('SIGTERM')
    } catch (e) {
      // 子进程可能已经退出，确保本地引用仍会被清理。
    }
    workflowProc = null
  }
}

ipcMain.handle('workflow-start', async (_e, { problem }) => {
  try {
    ensureKillWorkflow()

    // 解析 Python 可执行与 bridge 脚本路径
    const root = path.resolve(__dirname, '../../')
    const bridgePath = path.join(root, 'openai-agents-python-main 2', 'workflows', 'pipeline', 'bridge_json.py')

    // 解析 Python 可执行（优先 python3，尊重环境变量 PYTHON）
    const pythonCmd = resolvePythonCommand()
    if (!pythonCmd) {
      const message = '未找到可用的 Python 解释器。请安装 Python 3 并确保其在 PATH 中，或设置环境变量 PYTHON 指向可执行文件（如 /usr/bin/python3 或 /opt/homebrew/bin/python3）。'
      console.error(message)
      if (mainWindow && !mainWindow.isDestroyed()) {
        mainWindow.webContents.send('workflow-event', { type: 'error', message })
      }
      return { ok: false, message }
    }

    workflowProc = spawn(pythonCmd, [bridgePath, problem], {
      cwd: path.join(root, 'openai-agents-python-main 2'),
      env: { ...process.env },
      stdio: ['ignore', 'pipe', 'pipe']
    })

    workflowProc.on('error', (err) => {
      const msg = `工作流进程启动失败: ${err && err.message ? err.message : String(err)}`
      console.error('[workflow:error]', err)
      if (mainWindow && !mainWindow.isDestroyed()) {
        mainWindow.webContents.send('workflow-event', { type: 'error', message: msg })
      }
    })

    workflowProc.stdout.setEncoding('utf-8')
    workflowProc.stdout.on('data', (chunk) => {
      const lines = chunk.toString().split(/\r?\n/).filter(Boolean)
      for (const line of lines) {
        try {
          const payload = JSON.parse(line)
          if (mainWindow && !mainWindow.isDestroyed()) {
            mainWindow.webContents.send('workflow-event', payload)
          }
        } catch (_) {
          // 非 JSON 行，忽略
        }
      }
    })

    workflowProc.stderr.setEncoding('utf-8')
    workflowProc.stderr.on('data', (chunk) => {
      const msg = chunk.toString()
      // 过滤无关紧要的提示
      if (/OPENAI_API_KEY is not set,\s*skipping trace export/i.test(msg)) {
        return
      }
      console.error('[workflow:stderr]', msg)
      if (mainWindow && !mainWindow.isDestroyed()) {
        mainWindow.webContents.send('workflow-event', { type: 'error', message: msg })
      }
    })

    workflowProc.on('close', (code) => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        mainWindow.webContents.send('workflow-event', { type: 'done', code })
      }
      workflowProc = null
    })

    return { ok: true }
  } catch (e) {
    console.error('启动工作流失败:', e)
    return { ok: false, message: String(e) }
  }
})
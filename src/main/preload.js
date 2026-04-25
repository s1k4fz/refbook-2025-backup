const { contextBridge, ipcRenderer } = require('electron')

console.log('Preload 脚本开始执行')

// 安全地暴露 API 给渲染进程
contextBridge.exposeInMainWorld('electronAPI', {
  // 窗口控制方法
  minimizeWindow: () => {
    console.log('Preload: 调用 minimizeWindow')
    return ipcRenderer.invoke('window-minimize')
  },
  maximizeWindow: () => {
    console.log('Preload: 调用 maximizeWindow')
    return ipcRenderer.invoke('window-maximize')
  },
  restoreWindow: () => {
    console.log('Preload: 调用 restoreWindow')
    return ipcRenderer.invoke('window-restore')
  },
  closeWindow: () => {
    console.log('Preload: 调用 closeWindow')
    return ipcRenderer.invoke('window-close')
  },
  isMaximized: () => {
    console.log('Preload: 调用 isMaximized')
    return ipcRenderer.invoke('window-is-maximized')
  },
  
  // 窗口状态监听
  onWindowStateChange: (callback) => {
    console.log('Preload: 注册窗口状态变化监听器')
    ipcRenderer.on('window-state-changed', (event, isMaximized) => {
      console.log('Preload: 收到窗口状态变化事件:', isMaximized)
      callback(isMaximized)
    })
  },
  
  // 移除窗口状态监听
  removeWindowStateListener: (callback) => {
    console.log('Preload: 移除窗口状态变化监听器')
    ipcRenderer.removeListener('window-state-changed', callback)
  },

  // --- 工作流对接（低耦合 IPC） ---
  startWorkflow: (problem) => {
    return ipcRenderer.invoke('workflow-start', { problem })
  },
  onWorkflowEvent: (callback) => {
    const handler = (_event, payload) => callback(payload)
    ipcRenderer.on('workflow-event', handler)
    return () => ipcRenderer.removeListener('workflow-event', handler)
  }
})

console.log('Preload 脚本执行完成，electronAPI 已暴露') 
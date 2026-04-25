<template>
  <div class="window-controls-container">
    <div class="window-controls">
      <button class="control-btn minimize" title="最小化" @click="minimize">
        <el-icon><Minus /></el-icon>
      </button>
      <button class="control-btn maximize" title="最大化/还原" @click="toggleMaximize">
        <el-icon><FullScreen v-if="!isMaximized" /><Grid v-else /></el-icon>
      </button>
      <button class="control-btn close" title="关闭" @click="close">
        <el-icon><Close /></el-icon>
      </button>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue'

export default {
  name: 'WindowControls',
  setup() {
    const isMaximized = ref(false)

    // 最小化窗口
    const minimize = () => {
      console.log('点击最小化按钮')
      if (window.electronAPI && window.electronAPI.minimizeWindow) {
        window.electronAPI.minimizeWindow()
        console.log('调用最小化API')
      } else {
        console.error('electronAPI.minimizeWindow 不可用')
      }
    }

    // 切换最大化状态
    const toggleMaximize = () => {
      console.log('点击最大化按钮，当前状态:', isMaximized.value)
      if (window.electronAPI) {
        if (isMaximized.value) {
          if (window.electronAPI.restoreWindow) {
            window.electronAPI.restoreWindow()
            console.log('调用还原API')
          }
        } else {
          if (window.electronAPI.maximizeWindow) {
            window.electronAPI.maximizeWindow()
            console.log('调用最大化API')
          }
        }
        // 注意：不要立即更新状态，等待窗口事件回调
      } else {
        console.error('electronAPI 不可用')
      }
    }

    // 关闭窗口
    const close = () => {
      console.log('点击关闭按钮')
      if (window.electronAPI && window.electronAPI.closeWindow) {
        window.electronAPI.closeWindow()
        console.log('调用关闭API')
      } else {
        console.error('electronAPI.closeWindow 不可用')
      }
    }

    // 监听窗口状态变化
    const handleWindowStateChange = (maximized) => {
      isMaximized.value = maximized
    }

    onMounted(() => {
      console.log('WindowControls 组件挂载，检查 electronAPI:', !!window.electronAPI)
      if (window.electronAPI) {
        console.log('可用的 electronAPI 方法:', Object.keys(window.electronAPI))
        
        // 获取初始窗口状态
        if (window.electronAPI.isMaximized) {
          window.electronAPI.isMaximized().then((maximized) => {
            console.log('初始窗口最大化状态:', maximized)
            isMaximized.value = maximized
          }).catch((error) => {
            console.error('获取窗口状态失败:', error)
          })
        }
        
        // 监听窗口状态变化
        if (window.electronAPI.onWindowStateChange) {
          window.electronAPI.onWindowStateChange(handleWindowStateChange)
          console.log('已注册窗口状态变化监听器')
        } else {
          console.error('onWindowStateChange 方法不可用')
        }
      } else {
        console.error('electronAPI 不可用，可能是 preload 脚本未正确加载')
      }
    })

    onUnmounted(() => {
      if (window.electronAPI && window.electronAPI.removeWindowStateListener) {
        window.electronAPI.removeWindowStateListener(handleWindowStateChange)
      }
    })

    return {
      isMaximized,
      minimize,
      toggleMaximize,
      close
    }
  }
}
</script>

<style scoped>
.window-controls-container {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
  pointer-events: none;
}

.window-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px 6px 10px;
  background: rgba(44, 44, 46, 0.85);
  backdrop-filter: blur(12px);
  border-radius: 20px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15), 0 2px 4px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  pointer-events: auto;
}

.window-controls:hover {
  background: rgba(44, 44, 46, 0.95);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2), 0 3px 6px rgba(0, 0, 0, 0.15);
}

.control-btn {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(4px);
  color: #A2A2A2;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}

.control-btn::after {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 50%;
  background: radial-gradient(circle, transparent 50%, rgba(255, 255, 255, 0.1) 100%);
  opacity: 0;
  transform: scale(0);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.control-btn:hover::after {
  opacity: 1;
  transform: scale(1);
}

.control-btn:active {
  transform: scale(0.95);
}

.control-btn .el-icon {
  font-size: 14px;
  transition: all 0.2s ease;
}

/* 最小化按钮悬停效果 */
.control-btn.minimize:hover {
  background: rgba(88, 76, 228, 0.2);
  color: #584CE4;
}

.control-btn.minimize:hover .el-icon {
  transform: rotate(45deg);
}

/* 最大化按钮悬停效果 */
.control-btn.maximize:hover {
  background: rgba(0, 120, 212, 0.2);
  color: #0078D4;
}

.control-btn.maximize:hover .el-icon {
  transform: rotate(90deg);
}

/* 关闭按钮悬停效果 */
.control-btn.close:hover {
  background: rgba(255, 59, 48, 0.2);
  color: #FF3B30;
}

.control-btn.close:hover .el-icon {
  transform: rotate(90deg);
}

/* 点击波纹效果 */
@keyframes ripple {
  0% {
    transform: scale(0);
    opacity: 1;
  }
  100% {
    transform: scale(2);
    opacity: 0;
  }
}

.control-btn:active::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  animation: ripple 0.6s linear;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .window-controls-container {
    top: 15px;
    right: 15px;
  }
  
  .window-controls {
    gap: 6px;
    padding: 5px 12px 5px 8px;
  }
  
  .control-btn {
    width: 26px;
    height: 26px;
  }
}
</style> 
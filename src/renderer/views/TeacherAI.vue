<template>
  <div class="teacherai">
    <!-- 窗口控制组件 -->
    <WindowControls />
    
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <!-- 上部区域：头像和导航按钮 -->
      <div class="sidebar-top">
        <!-- 用户头像 -->
        <div class="user-avatar">
          <div class="avatar-circle">
            <el-icon><User /></el-icon>
          </div>
        </div>
        
        <!-- 主要导航按钮 -->
        <div class="nav-buttons-main">
          <div class="sidebar-icon" :class="{ active: currentPage === 'dashboard' }" @click="$router.push('/')">
            <el-icon><DataLine /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'refbook' }" @click="$router.push('/refbook')">
            <el-icon><Document /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'bookshelf' }" @click="$router.push('/bookshelf')">
            <el-icon><CollectionTag /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'teacherai' }">
            <el-icon><Edit /></el-icon>
          </div>
        </div>
      </div>
      
      
      <!-- 底部用户资料按钮 -->
      <div class="nav-buttons-bottom">
        <div class="sidebar-icon" :class="{ active: currentPage === 'profile' }" @click="$router.push('/profile')">
          <el-icon><Setting /></el-icon>
        </div>
      </div>
    </aside>

    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 头部区域 -->
      <header class="header">
        <div class="page-title">自由画板</div>
        <div class="subtitle">交互白板 · 后续承载RDSL场景与增量应用</div>
      </header>
      
      <!-- 主要布局容器 -->
      <div class="main-layout">
        <!-- 左侧：自由画板画布容器（直接嵌入 Mafs 渲染） -->
        <div class="canvas-container">
          <div class="canvas-content">
            <div ref="mafsMount" class="mafs-mount"></div>
          </div>
        </div>
        
        <!-- 右侧功能面板（合并为一个长卡片，作为对话卡片） -->
        <div class="side-panels">
          <div class="panel workbench-panel">
            <!-- 聊天消息区域（已从左侧迁移到此处） -->
            <div class="chat-messages" ref="chatMessages">
              
              <!-- 动态聊天消息列表 -->
              <div 
                v-for="message in messages" 
                :key="message.id" 
                class="chat-message" 
                :class="{ 'user-message': message.sender === 'user', 'ai-message': message.sender === 'ai', 'tool-item': message.kind === 'tool' }"
              >
                <!-- 工具组专属展示 -->
                <div v-if="message.kind === 'tool-group'" class="tool-block" :class="{ 'tool-collapsed': toolStates[message.id]?.collapsed }">
                  <!-- 工具组头部（始终显示） -->
                  <div class="tool-header" @click="toggleToolGroup(message.id)">
                    <span class="tool-summary">调用了 {{ toolStates[message.id]?.toolCount || message.tools?.length || 0 }} 个工具</span>
                    <button class="expand-button" :class="{ 'expanded': toolStates[message.id]?.expanded }">
                      <svg width="10" height="10" viewBox="0 0 10 10" fill="none">
                        <path d="M3 4L5 6L7 4" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
                      </svg>
                    </button>
                  </div>
                  <!-- 可展开的工具详情 -->
                  <div v-if="toolStates[message.id]?.expanded" class="tool-details">
                    <div v-for="(toolCall, index) in message.tools" :key="index" class="tool-item">
                      <div class="tool-title">工具 · {{ toolCall.tool || 'unknown' }}</div>
                      <div v-if="toolCall.output" class="tool-body">{{ toolCall.output }}</div>
                    </div>
                  </div>
                </div>
                
                <!-- 单个工具事件展示（向后兼容） -->
                <div v-else-if="message.kind === 'tool'" class="tool-block">
                  <div class="tool-title">工具 · {{ message.tool || 'unknown' }}</div>
                  <div v-if="message.output" class="tool-body">{{ message.output }}</div>
                </div>

                <!-- 普通对话/思考合并成单层气泡（用户/AI均共用），文本不自带背景 -->
                <div v-else class="message-bubble" :class="{ 'thinking': message.kind === 'thinking', 'thinking-collapsed': message.kind === 'thinking' && thinkingStates[message.id]?.collapsed, 'answer-live': message.kind === 'answer' && message.id === activeAnswerId, 'answer': message.kind === 'answer' && message.id !== activeAnswerId }" :data-msg-id="message.id">
                  <!-- 思考气泡内容包装 -->
                  <div v-if="message.kind === 'thinking' && thinkingStates[message.id]?.collapsed" class="thinking-wrapper">
                    <!-- 折叠头部（始终显示） -->
                    <div class="thinking-header" @click="toggleThinking(message.id)">
                      <span class="thinking-time">思考了 {{ thinkingStates[message.id]?.thinkingTime?.toFixed(1) || '0.0' }} 秒</span>
                      <button class="expand-button" :class="{ 'expanded': thinkingStates[message.id]?.expanded }">
                        <svg width="10" height="10" viewBox="0 0 10 10" fill="none">
                          <path d="M3 4L5 6L7 4" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                      </button>
                    </div>
                    <!-- 可展开的内容区域 -->
                    <div v-if="thinkingStates[message.id]?.expanded" class="thinking-content">
                  <div class="message-text" v-html="formatMessage(message.content)"></div>
                    </div>
                  </div>
                  <!-- 非折叠状态的正常内容 -->
                  <div v-else>
                    <div class="message-text" v-html="formatMessage(message.content)"></div>
                  </div>
                </div>
              </div>
              
              <!-- AI输入状态指示器 -->
              <div v-if="isAiTyping" class="chat-message ai-message typing-indicator">
                <div class="typing-animation">
                  <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 悬浮输入框（已从左侧迁移到此处） -->
            <div class="floating-input-container">
              <div class="messageBox" :class="{ 'focused': isInputFocused }">
                <input 
                  required="" 
                  placeholder="" 
                  type="text" 
                  id="messageInput"
                  v-model="userInput"
                  @focus="isInputFocused = true"
                  @blur="isInputFocused = false"
                  @keydown.enter="handleSendMessage"
                  :disabled="isAiTyping"
                />
                <button id="sendButton" @click="handleSendMessage" :disabled="!userInput.trim() || isAiTyping">
                  <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 664 663">
                    <path
                      fill="none"
                      d="M646.293 331.888L17.7538 17.6187L155.245 331.888M646.293 331.888L17.753 646.157L155.245 331.888M646.293 331.888L318.735 330.228L155.245 331.888"
                    ></path>
                    <path
                      stroke-linejoin="round"
                      stroke-linecap="round"
                      stroke-width="33.67"
                      stroke="#6c6c6c"
                      d="M646.293 331.888L17.7538 17.6187L155.245 331.888M646.293 331.888L17.753 646.157L155.245 331.888M646.293 331.888L318.735 330.228L155.245 331.888"
                    ></path>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, reactive, onMounted, nextTick } from 'vue'
import WindowControls from '../components/WindowControls.vue'
// 引入 Mafs 核心样式（提供 CSS 变量、touch-action: none 等）
import 'mafs/core.css'

export default {
  name: 'TeacherAI',
  components: {
    WindowControls
  },
  setup() {
    const currentPage = ref('teacherai')
    const userInput = ref('')
    const isAiTyping = ref(false)
    const chatMessages = ref(null)
    const isInputFocused = ref(false)
    
    // 聊天消息列表
    const messages = reactive([])
    let activeThinkingId = null
    const activeAnswerId = ref(null)
    
    // Mafs 渲染相关状态
    const mafsMount = ref(null)
    const renderStatus = ref('准备中...')
    const renderError = ref(false)
    let reactRoot = null
    let compileAiFragment = null
    let React = null
    let mafs = null
    let derivative = null
    let depsPromise = null
    let depsLoaded = false

    // 完全按照本地依赖加载（避免多份 React），仅保留编译器 fetch 使用 /mafs-main 映射
    const loadDependencies = async () => {
      try {
        renderStatus.value = '加载依赖中...'
        renderError.value = false

        // 1) 本地 node_modules 动态导入，确保唯一 React 实例
        const ReactMod = await import('react')
        const ReactDOMClientMod = await import('react-dom/client')
        const mathjsMod = await import('mathjs')
        const mafsMod = await import('mafs-local')

        // 2) 赋值到全局/局部
        window.React = ReactMod.default
        window.ReactDOMClient = ReactDOMClientMod
        React = ReactMod.default
        derivative = mathjsMod.derivative
        mafs = mafsMod

        renderStatus.value = '加载编译器中...'

        // 3) 从源码加载编译器（由 /mafs-main 中间件提供）
        const response = await fetch('/mafs-main/src/dsl/compiler.ts')
        if (!response.ok) {
          throw new Error(`无法加载编译器: ${response.status}`)
        }

        const tsSource = await response.text()
        const tsPatched = tsSource.replace(/^export\s+/gm, '')
        const transpiled = window.Babel.transform(tsPatched, {
          filename: 'compiler.ts',
          presets: [['typescript', { onlyRemoveTypeImports: true }]]
        }).code

        const getFn = new Function(`${transpiled}\nreturn compileAiFragment;`)
        compileAiFragment = getFn()

        renderStatus.value = '就绪'
        depsLoaded = true
        return true
      } catch (error) {
        console.error('加载依赖失败:', error)
        renderStatus.value = `加载失败: ${error.message}`
        renderError.value = true
        return false
      }
    }

    const ensureDependencies = async () => {
      if (depsLoaded && compileAiFragment && React && mafs) return true
      if (!depsPromise) {
        // 确保 Babel 存在再加载依赖
        depsPromise = (async () => {
          if (!window.Babel) {
            const script = document.createElement('script')
            script.src = 'https://unpkg.com/@babel/standalone/babel.min.js'
            document.head.appendChild(script)
            await new Promise((resolve) => { script.onload = resolve })
          }
          const ok = await loadDependencies()
          return ok
        })()
      }
      const ok = await depsPromise
      return ok
    }
     
     // 辅助函数：加载脚本
     const loadScript = (src) => {
       return new Promise((resolve, reject) => {
         if (document.querySelector(`script[src="${src}"]`)) {
           resolve()
           return
         }
         const script = document.createElement('script')
         script.src = src
         script.onload = resolve
         script.onerror = reject
         document.head.appendChild(script)
       })
     }
    
     // 完全按照 playground-lite 的渲染方式
    const compileAndRender = async (dslCode) => {
      if (!compileAiFragment || !React || !mafs) {
        const ok = await ensureDependencies()
        if (!ok) {
          console.warn('依赖未加载完成，跳过渲染')
          return
        }
      }
      if (!mafsMount.value) {
        await nextTick()
        if (!mafsMount.value) {
          console.warn('挂载点未就绪，跳过渲染')
          return
        }
      }
       
       try {
         renderStatus.value = '编译中...'
         renderError.value = false
         
        // 自适应高度：将 <Mafs.Config /> 的 height 设置为挂载容器实际高度
        const mountEl = mafsMount.value
        const heightPx = mountEl && mountEl.clientHeight ? mountEl.clientHeight : 360
        let dslToCompile = dslCode
        if (/<\s*Mafs\.Config\b/.test(dslToCompile)) {
          dslToCompile = dslToCompile.replace(/<\s*Mafs\.Config\b([^\/>]*)\/>/, (_m, attrs) => {
            const cleaned = String(attrs)
              .replace(/\sheight=\{[^}]*\}/, '')
              .replace(/\sheight="[^"]*"/, '')
            return `<Mafs.Config height={${heightPx}}${cleaned} />`
          })
        } else {
          dslToCompile = `<Mafs.Config height={${heightPx}} pan zoom />\n` + dslToCompile
        }
        console.info(`[DSL] 应用自适应高度: ${heightPx}px`)

        const name = 'MafsExample'
        const { code, warnings } = compileAiFragment(dslToCompile, { componentName: name })
        console.groupCollapsed('[DSL] 编译结果')
        console.log('输入 DSL(修正前):\n', dslCode)
        console.log('输入 DSL(修正后):\n', dslToCompile)
        console.log('输出 TSX:\n', code)
        if (warnings.length) console.warn('编译警告:', warnings)
        console.groupEnd()
         
         if (warnings.length) {
           console.warn('DSL 编译警告:', warnings.join(' | '))
         }

         // Strip imports/exports for runtime（与 playground-lite 完全相同）
         const fnNameMatch = code.match(/export default function\s+([A-Za-z0-9_]+)/)
         const fnName = fnNameMatch ? fnNameMatch[1] : 'Example'
         const runtime = code
           .replace(/^import[^\n]*\n/gm, '')
           .replace(/export default function\s+([A-Za-z0-9_]+)/, 'function $1')

        const withScope = `\nconst { Mafs, Coordinates, labelPi, Plot, Line, Debug, Transform, Point, Circle, Ellipse, Polygon, Polyline, Vector, Text, Image, LaTeX, MovablePoint, MovablePointDisplay, useMovable, useMovablePoint, useStopwatch, vec, Theme } = mafs;\n${runtime}`

        // 额外防护：若仍有裸的 sqrt/sin/... 调用，这里再次强制前缀为 Math.*
        const qualifyMathFns = (src) => {
          const ids = ['sin','cos','tan','asin','acos','atan','exp','log','sqrt','pow','abs','floor','ceil','min','max']
          let out = src
          for (const id of ids) {
            const re = new RegExp(`(^|[^.A-Za-z0-9_])${id}\\s*\\(`, 'g')
            out = out.replace(re, (_m, p1) => `${p1}Math.${id}(`)
          }
          out = out.replace(/(^|[^.A-Za-z0-9_])(pi|Pi|π)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.PI`)
          out = out.replace(/(^|[^.A-Za-z0-9_])(PI)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.PI`)
          out = out.replace(/(^|[^.A-Za-z0-9_])(e)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.E`)
          out = out.replace(/(^|[^.A-Za-z0-9_])(E)(?![A-Za-z0-9_])/g, (_m, p1) => `${p1}Math.E`)
          return out
        }
        const withScopeGuarded = qualifyMathFns(withScope)
        if (withScope !== withScopeGuarded) {
          console.info('[DSL] 运行期 Math 前缀修正已应用')
        }
        const transpiled = window.Babel.transform(withScopeGuarded, {
           filename: 'runtime.tsx',
           presets: [['react', { runtime: 'classic' }], ['typescript', { onlyRemoveTypeImports: true }]]
         }).code
        console.groupCollapsed('[DSL] Babel 转译结果')
        console.log('注入作用域后的源码(修正前):\n', withScope)
        console.log('注入作用域后的源码(修正后):\n', withScopeGuarded)
        console.log('Babel 输出 JS:\n', transpiled)
        console.groupEnd()

         const factory = new Function('React', 'mafs', 'derivative', `return (function(){\n${transpiled}\nreturn ${fnName};\n})();`)
         const Component = factory(React, mafs, derivative)

         if (reactRoot) reactRoot.unmount()
         reactRoot = window.ReactDOMClient.createRoot(mafsMount.value)
         reactRoot.render(React.createElement(Component))
         
         renderStatus.value = '已渲染'
         
       } catch (error) {
         console.error('DSL 编译/渲染失败:', error)
         renderStatus.value = `错误: ${error && error.message ? error.message : error}`
         renderError.value = true
       }
    }
    
    // 格式化消息内容
    const formatMessage = (content) => {
      return content.replace(/\n/g, '<br>')
    }
    
    // 滚动到底部
    const scrollToBottom = () => {
      nextTick(() => {
        if (chatMessages.value) {
          chatMessages.value.scrollTop = chatMessages.value.scrollHeight
        }
      })
    }
    
    // DSL 缓冲与消息合并工具（避免"刷屏"）
    const dslBuffer = ref('')
    
     // 思考气泡展开/折叠状态管理
     const thinkingStates = reactive({})
     
     // 工具调用状态管理
     const toolStates = reactive({})
     let activeToolGroupId = null
     const toolCallsBuffer = []
    
    const appendMessage = (sender, content, extra = {}) => {
      messages.push({ id: Date.now() + Math.random(), sender, content, timestamp: new Date(), ...extra })
      scrollToBottom()
    }
    
    const ensureActiveBubble = (kind) => {
      if (kind === 'thinking') {
        if (!activeThinkingId) {
          const id = Date.now() + Math.random()
          const startTime = Date.now()
          messages.push({ id, sender: 'ai', kind: 'thinking', content: '', timestamp: new Date(), startTime })
          activeThinkingId = id
          // 初始化思考状态
          thinkingStates[id] = {
            collapsed: false,
            expanded: false,
            thinkingTime: 0
          }
        }
        return activeThinkingId
      } else if (kind === 'answer') {
        if (!activeAnswerId.value) {
          const id = Date.now() + Math.random()
          messages.push({ id, sender: 'ai', kind: 'answer', content: '', timestamp: new Date() })
          activeAnswerId.value = id
        }
        return activeAnswerId.value
      }
      return null
    }
    
    const appendDeltaToBubble = (id, delta) => {
      const idx = messages.findIndex(m => m.id === id)
      if (idx >= 0) {
        messages[idx] = { ...messages[idx], content: (messages[idx].content || '') + (delta || '') }
        // 若是思考/回答气泡，仅在该气泡内滚动（不拖动列表）
        nextTick(() => {
          let bubbleEl = document.querySelector(`.message-bubble.thinking[data-msg-id="${id}"]`)
          if (!bubbleEl) bubbleEl = document.querySelector(`.message-bubble.answer-live[data-msg-id="${id}"]`)
          if (bubbleEl) bubbleEl.scrollTop = bubbleEl.scrollHeight
        })
      }
    }
    
    // 结束思考并折叠
    const finishThinking = (id) => {
      const idx = messages.findIndex(m => m.id === id)
      if (idx >= 0 && messages[idx].startTime) {
        const thinkingTime = (Date.now() - messages[idx].startTime) / 1000
        messages[idx].thinkingTime = thinkingTime
        if (thinkingStates[id]) {
          thinkingStates[id].collapsed = true
          thinkingStates[id].thinkingTime = thinkingTime
        }
      }
    }
    
     // 切换思考气泡的展开/折叠状态
     const toggleThinking = (id) => {
       if (thinkingStates[id]) {
         thinkingStates[id].expanded = !thinkingStates[id].expanded
       }
     }
     
     // 切换工具调用气泡的展开/折叠状态
     const toggleToolGroup = (id) => {
       if (toolStates[id]) {
         toolStates[id].expanded = !toolStates[id].expanded
       }
     }
     
     // 开始工具调用组
     const startToolGroup = () => {
       const id = Date.now() + Math.random()
       activeToolGroupId = id
       toolCallsBuffer.length = 0
       
       messages.push({ 
         id, 
         sender: 'ai', 
         kind: 'tool-group', 
         tools: [], 
         timestamp: new Date() 
       })
       
       // 初始化工具组状态
       toolStates[id] = {
         collapsed: true,
         expanded: false,
         toolCount: 0
       }
       
       return id
     }
     
     // 添加工具调用到当前组
     const addToolToGroup = (toolName, toolOutput) => {
       if (!activeToolGroupId) {
         startToolGroup()
       }
       
       const idx = messages.findIndex(m => m.id === activeToolGroupId)
       if (idx >= 0) {
         messages[idx].tools.push({ tool: toolName, output: toolOutput })
         toolStates[activeToolGroupId].toolCount = messages[idx].tools.length
       }
     }
     
     // 结束工具调用组
     const finishToolGroup = () => {
       activeToolGroupId = null
     }
    
    // 将 DSL 推送到画板（直接编译渲染）
    const postDSLToCanvas = () => {
      if (dslBuffer.value.trim()) {
        compileAndRender(dslBuffer.value)
      }
    }

    const clearCanvas = () => {
      dslBuffer.value = ''
      if (reactRoot) {
        reactRoot.unmount()
        reactRoot = null
      }
      renderStatus.value = '已清空'
    }

    // 处理发送消息（不再触发解析流程）
    const handleSendMessage = async () => {
      const message = userInput.value.trim()
      if (!message || isAiTyping.value) return

      appendMessage('user', message)
      userInput.value = ''

      // 启动工作流（保留已有 DSL 与画布，不清空）
      try {
        isAiTyping.value = true
        activeThinkingId = null
        activeAnswerId.value = null
        if (window.electronAPI?.startWorkflow) {
          await window.electronAPI.startWorkflow(message)
        }
      } catch (e) {
        appendMessage('ai', `启动工作流失败：${String(e)}`)
        isAiTyping.value = false
      }
    }
    
    onMounted(async () => {
      // 统一走 ensureDependencies，避免竞态
      await ensureDependencies()

      // 订阅工作流事件（低耦合 JSON 事件）
      if (window.electronAPI?.onWorkflowEvent) {
        window.electronAPI.onWorkflowEvent((evt) => {
          const t = evt?.type
          if (!t) return
          // 模型增量输出
          if (t === 'response.output_text.delta') {
              // 开始输出正文，折叠当前思考气泡和工具组
              if (activeThinkingId) {
                finishThinking(activeThinkingId)
                activeThinkingId = null
              }
              if (activeToolGroupId) {
                finishToolGroup()
              }
            const id = ensureActiveBubble('answer')
            appendDeltaToBubble(id, evt.delta || '')
          } else if (t === 'response.reasoning_text.delta' || t === 'response.reasoning_summary_text.delta') {
            const id = ensureActiveBubble('thinking')
            appendDeltaToBubble(id, evt.delta || '')
          } else if (t === 'response.function_call_arguments.delta') {
            const id = ensureActiveBubble('thinking')
            appendDeltaToBubble(id, evt.delta || '')
          } else if (t === 'tool_called') {
            // 思考结束，折叠当前思考气泡
            if (activeThinkingId) {
              finishThinking(activeThinkingId)
            }
            // 添加工具调用到工具组
            addToolToGroup((evt.tool || '').toString(), evt.output || '')
          } else if (t === 'tool_output') {
            // 累积 DSL 片段并推送至画布
            const frag = evt.output || ''
            if (frag) {
              // 若首次追加，注入最小头部
              if (!dslBuffer.value) {
                dslBuffer.value = '<Mafs.Config height={360} pan zoom />\n<Coordinates.Cartesian />\n'
              }
              dslBuffer.value += (frag.endsWith('\n') ? frag : frag + '\n')
              postDSLToCanvas()
            }
            // 工具输出结束后，开启新的思考气泡（下次思考增量会进入新泡）
            activeThinkingId = null
          } else if (t === 'response.completed') {
            if (evt.final) {
              // 可按需追加整段 final，当前保持增量合并后的结果
            }
            isAiTyping.value = false
            activeThinkingId = null
            activeAnswerId.value = null
          } else if (t === 'error') {
            appendMessage('ai', `【错误】${evt.message || ''}`)
          } else if (t === 'done') {
            // 流程结束，明确关闭“输入中”状态
            isAiTyping.value = false
          }
        })
      }
    })
    
    return {
      currentPage,
      userInput,
      isAiTyping,
      chatMessages,
      isInputFocused,
      messages,
      formatMessage,
      handleSendMessage,
      mafsMount,
      renderStatus,
      renderError,
      thinkingStates,
      toggleThinking,
      toolStates,
      toggleToolGroup,
      dslBuffer,
      postDSLToCanvas,
      clearCanvas,
      activeAnswerId
    }
  }
}
</script>

<style scoped>
.teacherai {
  display: flex;
  height: 100vh;
  background-color: #1C1C1E;
  color: #FFFFFF;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  font-size: 13px; /* 全局字体缩小 */
  border-radius: 12px;
  overflow: hidden;
}

/* 侧边栏样式 */
.sidebar {
  width: 60px;
  background-color: #1C1C1E;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
  padding: 20px 0;
  border-right: 1px solid #3A3A3C;
  border-top-left-radius: 12px;
  border-bottom-left-radius: 12px;
}

/* 侧边栏上部区域 */
.sidebar-top {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 35px;
}

.sidebar-icon {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.sidebar-icon:hover {
  background-color: #2C2C2E;
}

.sidebar-icon.active {
  background-color: #2C2C2E;
}

.sidebar-icon.active::before {
  content: '';
  position: absolute;
  left: -8px;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 20px;
  background-color: #A2A2A2;
  border-radius: 2px;
}

.sidebar-icon .el-icon {
  font-size: 20px;
  color: #8E8E93;
}

.sidebar-icon.active .el-icon {
  color: #FFFFFF;
}

/* 用户头像样式 */
.user-avatar {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.avatar-circle {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: linear-gradient(135deg, #2C2C2E 0%, #3A3A3C 100%);
  border: 2px solid rgba(162, 162, 162, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.avatar-circle:hover {
  border-color: rgba(162, 162, 162, 0.4);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.avatar-circle .el-icon {
  font-size: 22px;
  color: #A2A2A2;
}

/* 导航按钮组样式 */
.nav-buttons-main {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.nav-buttons-bottom {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 6px;
}

.nav-buttons-bottom .sidebar-icon {
  transform: translateY(-4px);
}

/* 移除进度条样式，保持与仪表盘一致 */

/* 主内容区域 */
.main-content {
  flex: 1;
  padding: 20px 16px;
  overflow: hidden;
  background-color: #1C1C1E;
  border-top-right-radius: 12px;
  border-bottom-right-radius: 12px;
  display: flex;
  flex-direction: column;
  position: relative;
}

/* 头部样式 */
.header {
  padding: 6px 0 8px 0;
  margin-bottom: 16px;
  margin-top: 8px;
  flex-shrink: 0;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0 0 6px 0;
}

.subtitle {
  font-size: 14px;
  color: #8E8E93;
  margin: 0;
}

/* 主要布局容器 */
.main-layout {
  flex: 1;
  display: grid;
  grid-template-columns: 1.2fr 0.5fr; /* 左侧更宽，右侧更宽以展示更多内容 */
  gap: 16px;
  overflow: hidden;
  height: 100%;
}

/* 左侧自由画板容器（空画布卡片） */
.canvas-container {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 0.5rem; /* shadcn rounded-lg 标准 (8px) */
  border: 1px solid rgba(162, 162, 162, 0.08);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  height: 100%;
  display: flex;
  flex-direction: column;
}
.canvas-container .canvas-frame {
  width: 100%;
  height: 100%;
  display: block;
}

/* 画板内容区域 */
.canvas-content {
  flex: 1;
  overflow: hidden;
  position: relative;
  height: 100%;
}

.mafs-mount {
  width: 100%;
  height: 100%;
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
}

.mafs-mount svg {
  max-width: 100%;
  max-height: 100%;
}

/* 右侧对话卡片容器需相对定位以承载悬浮输入框 */
.workbench-panel {
  position: relative;
  display: flex;
  flex-direction: column;
}

/* 聊天容器 */
.chat-container {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 0.5rem; /* shadcn rounded-lg 标准 (8px) */
  border: 1px solid rgba(162, 162, 162, 0.08);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  height: 100%;
  position: relative;
}

/* 聊天消息区域 */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px 20px 80px 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.chat-messages::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track {
  background: transparent;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: rgba(162, 162, 162, 0.3);
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: rgba(162, 162, 162, 0.5);
}

/* 聊天消息样式 */
.chat-message {
  margin-bottom: 4px; /* shadcn标准间距 */
}

.chat-message.user-message {
  display: flex;
  justify-content: flex-end;
}

.chat-message.ai-message {
  display: flex;
  justify-content: flex-start;
}

.message-text {
  width: 100%; /* 填满父容器，避免右侧空白 */
  color: #E5E5EA;
  line-height: 1.4;
  word-wrap: break-word;
}

/* 避免用户消息出现“双层气泡”：外层由 .message-bubble 渲染，内层文本不再设置背景/边框 */
.user-message .message-text {
  background: transparent;
  border: none;
  padding: 0;
}

.message-bubble {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border: 1px solid rgba(162, 162, 162, 0.15);
  border-radius: 0.5rem; /* shadcn rounded-lg 标准 (8px) */
  padding: 8px 12px;
  max-width: 88%;
  width: fit-content; /* 按内容伸展 */
  overflow-y: visible; /* 回答气泡不固定尺寸 */
}

.message-bubble.thinking {
  max-height: 200px; /* 仅思考气泡固定最大尺寸 */
  overflow-y: auto;
  border-style: dashed;
}

/* 折叠的思考气泡 */
.message-bubble.thinking-collapsed {
  padding: 5px 10px;
  max-height: none;
  overflow: visible;
  width: 100%;
  max-width: 88%;
}

.thinking-wrapper {
  width: 100%;
}

.thinking-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  cursor: pointer;
  padding: 2px 0;
  user-select: none;
}

.thinking-header:hover {
  opacity: 0.8;
}

.thinking-time {
  font-size: 12px;
  color: #A2A2A2;
  line-height: 18px;
}

.expand-button {
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  color: #8E8E93;
  transition: transform 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  pointer-events: none;
}

/* 箭头向右（折叠状态） */
.expand-button svg {
  transform: rotate(-90deg);
  transition: transform 0.2s ease;
}

/* 箭头向下（展开状态） */
.expand-button.expanded svg {
  transform: rotate(0deg);
}

.thinking-content {
  margin-top: 6px;
  animation: expandContent 0.2s ease-out;
}

@keyframes expandContent {
  from {
    opacity: 0;
    max-height: 0;
  }
  to {
    opacity: 1;
    max-height: 200px;
  }
}

.thinking-content .message-text {
  font-size: 12px;
  color: #A2A2A2;
  max-height: 180px;
  overflow-y: auto;
}

/* 思考内容滚动条样式 */
.thinking-content .message-text::-webkit-scrollbar {
  width: 4px;
}

.thinking-content .message-text::-webkit-scrollbar-track {
  background: transparent;
}

.thinking-content .message-text::-webkit-scrollbar-thumb {
  background: rgba(162, 162, 162, 0.2);
  border-radius: 2px;
}

.thinking-content .message-text::-webkit-scrollbar-thumb:hover {
  background: rgba(162, 162, 162, 0.3);
}

/* 工具块：统一宽度和配色，虚线样式 */
.tool-block {
  display: flex;
  flex-direction: column;
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border: 1px dashed rgba(162, 162, 162, 0.15);
  border-radius: 0.5rem; /* shadcn rounded-lg 标准 (8px) */
  padding: 6px 10px;
  width: 100%;
  max-width: 88%;
}

.tool-title { font-size: 12px; color: #A2A2A2; }
.tool-body { font-size: 13px; color: #E5E5EA; }

/* 工具组头部样式 */
.tool-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  cursor: pointer;
  padding: 2px 0;
  user-select: none;
}

.tool-header:hover {
  opacity: 0.8;
}

.tool-summary {
  font-size: 12px;
  color: #A2A2A2;
  line-height: 18px;
}

/* 工具详情区域 */
.tool-details {
  margin-top: 6px;
  animation: expandContent 0.2s ease-out;
}

.tool-item {
  padding: 6px 0;
  border-bottom: 1px solid rgba(162, 162, 162, 0.1);
}

.tool-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.tool-item .tool-title {
  font-size: 11px;
  color: #8E8E93;
  margin-bottom: 2px;
}

.tool-item .tool-body {
  font-size: 12px;
  color: #A2A2A2;
  line-height: 1.4;
  word-wrap: break-word;
}

/* AI输入指示器 */
.typing-indicator {
  display: flex;
  justify-content: flex-start;
}

.typing-animation {
  display: flex;
  align-items: center;
  height: 20px;
}

.typing-dots {
  display: flex;
  gap: 4px;
}

.typing-dots span {
  width: 6px;
  height: 6px;
  background-color: #A2A2A2;
  border-radius: 50%;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-dots span:nth-child(1) { animation-delay: -0.32s; }
.typing-dots span:nth-child(2) { animation-delay: -0.16s; }

@keyframes typing {
  0%, 80%, 100% { 
    transform: scale(0.8);
    opacity: 0.5;
  }
  40% { 
    transform: scale(1);
    opacity: 1;
  }
}

/* 悬浮输入框样式 */
.floating-input-container {
  position: absolute;
  bottom: 20px;
  left: 20px;
  right: 20px;
  z-index: 100;
}

.messageBox {
  width: 100%;
  height: 50px;
  display: flex;
  align-items: center;
  background-color: #2d2d2d;
  padding: 0 15px;
  border-radius: 0.5rem; /* shadcn rounded-lg 标准 (8px) */
  border: 1px solid rgb(63, 63, 63);
  transition: all 0.3s ease;
}

.messageBox.focused {
  border: 1px solid rgb(110, 110, 110);
}

#messageInput {
  flex: 1;
  height: 100%;
  background-color: transparent;
  outline: none;
  border: none;
  padding: 0;
  color: white;
  font-size: 14px;
  font-family: inherit;
}

#messageInput::placeholder {
  color: #8E8E93;
}

#messageInput:focus ~ #sendButton svg path,
#messageInput:valid ~ #sendButton svg path {
  fill: #3c3c3c;
  stroke: white;
}

#sendButton {
  width: 40px;
  height: 40px;
  background-color: transparent;
  outline: none;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
  flex-shrink: 0;
  margin-left: 8px;
}

#sendButton:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

#sendButton svg {
  height: 18px;
  width: 18px;
  transition: all 0.3s;
}

#sendButton svg path {
  transition: all 0.3s;
}

#sendButton:hover:not(:disabled) svg path {
  fill: #3c3c3c;
  stroke: white;
}

/* 右侧功能面板 */
.side-panels {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  overflow: hidden;
}

.panel {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 0.5rem; /* shadcn rounded-lg 标准 (8px) */
  border: 1px solid rgba(162, 162, 162, 0.08);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100%;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .main-layout {
    grid-template-columns: 1fr 0.5fr;
  }
}

@media (max-width: 768px) {
  .main-layout {
    grid-template-columns: 1fr;
    grid-template-rows: 1fr auto;
  }
  
  .side-panels {
    flex-direction: row;
    height: 200px;
  }
  
  .main-content {
    padding: 14px;
  }
  
  .chat-messages {
    padding: 14px 14px 70px 14px;
  }
  
  .floating-input-container {
    left: 14px;
    right: 14px;
    bottom: 14px;
  }
}
</style> 

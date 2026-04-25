<template>
  <div class="refbook">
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
          <div class="sidebar-icon" :class="{ active: currentPage === 'refbook' }">
            <el-icon><Document /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'bookshelf' }" @click="$router.push('/bookshelf')">
            <el-icon><CollectionTag /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'teacherai' }" @click="$router.push('/teacherai')">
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
        <div class="page-title">个性化参考书生成</div>
        <div class="subtitle">通过多智能体协作，为您量身定制"参考书"级别的学习资料</div>
      </header>
      
      <!-- 聊天界面容器 -->
      <div class="chat-layout" :class="{ 'with-progress': showProgressPanel }">
        <!-- 聊天窗口 -->
        <div class="chat-container">
          <!-- 聊天消息区域 -->
          <div class="chat-messages" ref="chatMessages">
            <!-- 空白状态 -->
            <div v-if="messages.length === 0" class="empty-chat-state">
              <div class="empty-icon">
                <el-icon><ChatDotRound /></el-icon>
              </div>
              <div class="empty-title">开始对话</div>
              <div class="empty-description">请描述您的学习需求，我将为您生成专属的参考书</div>
            </div>
            
            <!-- 动态聊天消息列表 -->
            <div 
              v-for="message in messages" 
              :key="message.id" 
              class="chat-message" 
              :class="{ 'user-message': message.sender === 'user', 'ai-message': message.sender === 'ai' }"
            >
              <div class="message-text" v-html="formatMessage(message.content)"></div>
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
        </div>
        
        <!-- 智能体工作进度面板 (后续显示) -->
        <div v-if="showProgressPanel" class="progress-panel">
          <div class="progress-header">
            <h3 class="progress-title">
              <el-icon><Tools /></el-icon>
              智能体协作进度
            </h3>
          </div>
          <div class="progress-content">
            <!-- 进度内容将在后续开发 -->
            <div class="progress-placeholder">
              <el-icon><Loading /></el-icon>
              <span>智能体正在协作中...</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 悬浮输入框 -->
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
    </main>
  </div>
</template>

<script>
import { ref, reactive, onMounted, nextTick } from 'vue'
import WindowControls from '../components/WindowControls.vue'

export default {
  name: 'Refbook',
  components: {
    WindowControls
  },
  setup() {
    const currentPage = ref('refbook')
    const userInput = ref('')
    const isAiTyping = ref(false)
    const showProgressPanel = ref(false) // 后续当问卷完成时设为true
    const chatMessages = ref(null)
    const isInputFocused = ref(false)
    
    // 聊天消息列表
    const messages = reactive([])
    
    // 当前时间
    const currentTime = ref('')
    
    // 更新当前时间
    const updateCurrentTime = () => {
      const now = new Date()
      currentTime.value = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`
    }
    
    // 格式化时间
    const formatTime = (timestamp) => {
      const date = new Date(timestamp)
      return `${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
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
    
    // 处理发送消息
    const handleSendMessage = () => {
      const message = userInput.value.trim()
      if (!message || isAiTyping.value) return
      
      // 添加用户消息
      messages.push({
        id: Date.now(),
        sender: 'user',
        content: message,
        timestamp: new Date()
      })
      
      userInput.value = ''
      scrollToBottom()
      
      // 模拟AI响应（后续替换为真实API调用）
      setTimeout(() => {
        // 这里后续会调用后端API
        // handleAiResponse(message)
      }, 500)
    }
    
    // 组件挂载时初始化
    onMounted(() => {
      updateCurrentTime()
      // 每分钟更新一次时间
      setInterval(updateCurrentTime, 60000)
    })
    
    return {
      currentPage,
      userInput,
      isAiTyping,
      showProgressPanel,
      chatMessages,
      isInputFocused,
      messages,
      currentTime,
      formatTime,
      formatMessage,
      handleSendMessage
    }
  }
}
</script>

<style scoped>
.refbook {
  display: flex;
  height: 100vh;
  background-color: #1C1C1E;
  color: #FFFFFF;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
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

/* 聊天布局容器 */
.chat-layout {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
  overflow: hidden;
}

.chat-layout.with-progress {
  grid-template-columns: 3fr 1fr;
}

/* 聊天容器 */
.chat-container {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 12px;
  border: 1px solid rgba(162, 162, 162, 0.08);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  height: 100%;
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

/* 空白状态样式 */
.empty-chat-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
  gap: 16px;
}

.empty-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(162, 162, 162, 0.1), rgba(162, 162, 162, 0.05));
  border: 1px solid rgba(162, 162, 162, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 8px;
}

.empty-icon .el-icon {
  font-size: 32px;
  color: #8E8E93;
}

.empty-title {
  font-size: 18px;
  font-weight: 600;
  color: #FFFFFF;
  margin-bottom: 4px;
}

.empty-description {
  font-size: 14px;
  color: #8E8E93;
  line-height: 1.4;
  max-width: 300px;
}

/* 聊天消息样式 */
.chat-message {
  margin-bottom: 8px;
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
  max-width: 70%;
  color: #E5E5EA;
  line-height: 1.4;
  word-wrap: break-word;
}

.user-message .message-text {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border: 1px solid rgba(162, 162, 162, 0.15);
  border-radius: 12px;
  padding: 8px 12px;
}

.ai-message .message-text {
  background: transparent;
  border: none;
  padding: 0;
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

/* 进度面板 */
.progress-panel {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 12px;
  border: 1px solid rgba(162, 162, 162, 0.08);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.progress-header {
  padding: 16px 20px;
  border-bottom: 1px solid rgba(162, 162, 162, 0.08);
  background: linear-gradient(145deg, #1A1A1C 0%, #1C1C1E 100%);
}

.progress-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #FFFFFF;
  display: flex;
  align-items: center;
  gap: 8px;
}

.progress-title .el-icon {
  font-size: 18px;
  color: #A2A2A2;
}

.progress-content {
  flex: 1;
  padding: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.progress-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: #8E8E93;
  font-size: 14px;
}

.progress-placeholder .el-icon {
  font-size: 32px;
  animation: spin 2s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 悬浮输入框样式 */
.floating-input-container {
  position: absolute;
  bottom: 30px;
  left: 26px;
  right: 26px;
  z-index: 100;
}

.messageBox {
  width: 100%;
  height: 50px;
  display: flex;
  align-items: center;
  background-color: #2d2d2d;
  padding: 0 15px;
  border-radius: 12px;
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

/* 响应式设计 */
@media (max-width: 1024px) {
  .chat-layout.with-progress {
    grid-template-columns: 2fr 1fr;
  }
}

@media (max-width: 768px) {
  .chat-layout.with-progress {
    grid-template-columns: 1fr;
    grid-template-rows: 1fr auto;
  }
  
  .progress-panel {
    height: 200px;
  }
  
  .main-content {
    padding: 14px;
  }
  
  .chat-messages {
    padding: 14px 14px 70px 14px;
  }
  
  .floating-input-container {
    left: 20px;
    right: 20px;
    bottom: 21px;
  }
}
</style> 
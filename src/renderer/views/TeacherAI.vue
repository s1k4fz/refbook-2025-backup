<template>
  <div class="teacherai">
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <div class="sidebar-icon" :class="{ active: currentPage === 'dashboard' }" @click="$router.push('/')">
        <el-icon><DataLine /></el-icon>
      </div>
      <div class="sidebar-icon" :class="{ active: currentPage === 'refbook' }" @click="$router.push('/refbook')">
        <el-icon><Document /></el-icon>
      </div>
      <div class="sidebar-icon" :class="{ active: currentPage === 'teacherai' }">
        <el-icon><Edit /></el-icon>
      </div>
      <div class="sidebar-icon" :class="{ active: currentPage === 'profile' }" @click="$router.push('/profile')">
        <el-icon><User /></el-icon>
      </div>
    </aside>

    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 头部区域 -->
      <header class="header">
        <div class="page-title">AI题目教学</div>
        <div class="subtitle">多轮审校机制，提供高准确度的互动式题目讲解</div>
      </header>
      
      <!-- 主要布局容器 -->
      <div class="main-layout">
        <!-- 左侧对话窗口 -->
        <div class="chat-container">
          <!-- 聊天消息区域 -->
          <div class="chat-messages" ref="chatMessages">
            <!-- 空白状态 -->
            <div v-if="messages.length === 0" class="empty-chat-state">
              <div class="empty-icon">
                <el-icon><Edit /></el-icon>
              </div>
              <div class="empty-title">开始解题</div>
              <div class="empty-description">请输入题目内容或拍照上传，我将为您提供详细的解题步骤</div>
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
        </div>
        
        <!-- 右侧功能面板 -->
        <div class="side-panels">
          <!-- 近期题目解析记录 -->
          <div class="panel recent-records">
            <div class="panel-header">
              <h3 class="panel-title">近期解析记录</h3>
            </div>
            <div class="panel-content">
              <div class="record-item">
                <div class="record-subject">数学 · 二次函数</div>
                <div class="record-title">求函数f(x)=x²-2x+1的最值</div>
                <div class="record-time">2分钟前</div>
              </div>
              <div class="record-item">
                <div class="record-subject">物理 · 力学</div>
                <div class="record-title">质量为2kg的物体在水平面上运动</div>
                <div class="record-time">15分钟前</div>
              </div>
              <div class="record-item">
                <div class="record-subject">化学 · 有机化学</div>
                <div class="record-title">苯环的取代反应机理分析</div>
                <div class="record-time">1小时前</div>
              </div>
            </div>
          </div>
          
          <!-- 当前解析过程 -->
          <div class="panel analysis-process">
            <div class="panel-header">
              <h3 class="panel-title">解析过程</h3>
            </div>
            <div class="panel-content">
              <div v-if="!currentAnalysis" class="empty-state">
                <el-icon><Edit /></el-icon>
                <span>暂无正在进行的解析</span>
              </div>
              <div v-else class="analysis-steps">
                <div class="analysis-step" v-for="step in analysisSteps" :key="step.id" :class="{ 'active': step.status === 'active', 'completed': step.status === 'completed' }">
                  <div class="step-icon">
                    <el-icon v-if="step.status === 'completed'"><Check /></el-icon>
                    <el-icon v-else-if="step.status === 'active'"><Loading /></el-icon>
                    <el-icon v-else><Clock /></el-icon>
                  </div>
                  <div class="step-content">
                    <div class="step-title">{{ step.title }}</div>
                    <div class="step-description">{{ step.description }}</div>
                  </div>
                </div>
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

export default {
  name: 'TeacherAI',
  setup() {
    const currentPage = ref('teacherai')
    const userInput = ref('')
    const isAiTyping = ref(false)
    const chatMessages = ref(null)
    const isInputFocused = ref(false)
    const currentAnalysis = ref(false)
    
    // 聊天消息列表
    const messages = reactive([])
    
    // 解析步骤
    const analysisSteps = reactive([
      { id: 1, title: 'Agent A: 题目理解', description: '分析题目类型和要求', status: 'waiting' },
      { id: 2, title: 'Agent B: 解题思路', description: '制定解题策略', status: 'waiting' },
      { id: 3, title: 'Agent C: 步骤验证', description: '验证解题过程', status: 'waiting' },
      { id: 4, title: 'Agent D: 最终审核', description: '确保答案准确性', status: 'waiting' }
    ])
    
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
      
      // 模拟开始解析过程
      currentAnalysis.value = true
      simulateAnalysisProcess()
    }
    
    // 模拟解析过程
    const simulateAnalysisProcess = () => {
      analysisSteps.forEach(step => step.status = 'waiting')
      
      let currentStep = 0
      const processStep = () => {
        if (currentStep < analysisSteps.length) {
          if (currentStep > 0) {
            analysisSteps[currentStep - 1].status = 'completed'
          }
          analysisSteps[currentStep].status = 'active'
          
          setTimeout(() => {
            currentStep++
            processStep()
          }, 2000)
        } else {
          analysisSteps[analysisSteps.length - 1].status = 'completed'
          currentAnalysis.value = false
          
          // 添加AI回复
          messages.push({
            id: Date.now(),
            sender: 'ai',
            content: '解析完成！根据多轮审校，这道题的解题步骤如下...',
            timestamp: new Date()
          })
          scrollToBottom()
        }
      }
      
      setTimeout(processStep, 500)
    }
    
    return {
      currentPage,
      userInput,
      isAiTyping,
      chatMessages,
      isInputFocused,
      currentAnalysis,
      messages,
      analysisSteps,
      formatMessage,
      handleSendMessage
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
  padding: 24px 0;
  gap: 16px;
  border-right: 1px solid #3A3A3C;
  border-top-left-radius: 12px;
  border-bottom-left-radius: 12px;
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
  grid-template-columns: 1fr 0.43fr;
  gap: 16px;
  overflow: hidden;
  height: 100%;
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
  border-radius: 12px;
  border: 1px solid rgba(162, 162, 162, 0.08);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 0;
}

.panel-header {
  padding: 16px 20px 12px 20px;
  flex-shrink: 0;
}

.panel-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #FFFFFF;
}

.panel-content {
  flex: 1;
  padding: 0 20px 20px 20px;
  overflow-y: auto;
  min-height: 0;
}

/* 解析记录样式 */
.record-item {
  padding: 12px;
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border: 1px solid rgba(162, 162, 162, 0.15);
  border-radius: 8px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.record-item:hover {
  background: linear-gradient(145deg, #3A3A3C 0%, #2C2C2E 100%);
  border-color: rgba(162, 162, 162, 0.25);
}

.record-item:last-child {
  margin-bottom: 0;
}

.record-subject {
  font-size: 11px;
  color: #A2A2A2;
  margin-bottom: 4px;
}

.record-title {
  font-size: 13px;
  color: #E5E5EA;
  margin-bottom: 4px;
  line-height: 1.3;
}

.record-time {
  font-size: 10px;
  color: #8E8E93;
}

/* 解析过程样式 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #8E8E93;
  font-size: 14px;
  gap: 12px;
}

.empty-state .el-icon {
  font-size: 32px;
}

.analysis-steps {
  display: flex;
  flex-direction: column;
  gap: 12px;
  height: 100%;
  overflow-y: auto;
}

.analysis-step {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  padding: 12px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.analysis-step.active {
  background: rgba(255, 159, 10, 0.1);
  border: 1px solid rgba(255, 159, 10, 0.3);
}

.analysis-step.completed {
  background: rgba(52, 199, 89, 0.1);
  border: 1px solid rgba(52, 199, 89, 0.3);
}

.step-icon {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 2px;
}

.step-icon .el-icon {
  font-size: 16px;
}

.analysis-step.active .step-icon .el-icon {
  color: #FF9F0A;
  animation: spin 2s linear infinite;
}

.analysis-step.completed .step-icon .el-icon {
  color: #34C759;
}

.step-content {
  flex: 1;
}

.step-title {
  font-size: 13px;
  font-weight: 600;
  color: #FFFFFF;
  margin-bottom: 2px;
}

.step-description {
  font-size: 11px;
  color: #8E8E93;
  line-height: 1.3;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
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